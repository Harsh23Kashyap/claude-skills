#!/usr/bin/env python3
"""reader-index.py — Codebase indexer for /reader --index.

Parses source files using tree-sitter (languages already in reader venv),
extracts symbols and call edges, stores everything in MemoryStore SQLite.

Usage:
  python3 reader-index.py index <dir_or_file> --db proj/.reader-index/codebase.sqlite
  python3 reader-index.py index <dir_or_file> --db <db> --incremental
  python3 reader-index.py status --db <db>
  python3 reader-index.py resolve --db <db>       # link callee_name → symbol_id
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
from reader_store import MemoryStore, db_path_for_codebase

# Language → tree-sitter language name mapping
LANG_MAP: dict[str, str] = {
    ".py": "python", ".pyx": "python", ".pyi": "python",
    ".c": "c", ".h": "c",
    ".cpp": "cpp", ".hpp": "cpp", ".cc": "cpp", ".cxx": "cpp", ".hxx": "cpp",
    ".swift": "swift",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".java": "java",
    ".kt": "kotlin", ".kts": "kotlin",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".sql": "sql",
    ".xml": "xml",
}

# Regex fallback patterns per language
REGEX_FALLBACKS: dict[str, str] = {
    "python": r"^(?:async\s+)?def\s+(\w+)|^class\s+(\w+)",
    "c": r"^\w[\w\s\*]+\s+(\w+)\s*\([^;]*\)\s*\{",
    "cpp": r"^\w[\w\s\*:<>]+\s+(\w+)\s*\([^;]*\)\s*(?:const\s*)?\{",
    "perl": r"^sub\s+(\w+)",
    "ruby": r"^\s*def\s+(?:self\.)?(\w+)",
    "go": r"^func\s+(?:\(\w+\s+\*?\w+\)\s+)?(\w+)",
    "rust": r"^(?:pub\s+)?(?:async\s+)?fn\s+(\w+)",
}

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "vendor",
             "third_party", "external", "build", "dist", "target", ".build",
             ".reader-index"}

SKIP_EXTENSIONS = {".pyc", ".pyo", ".class", ".o", ".so", ".dylib",
                   ".a", ".lib", ".exe", ".bin", ".lock"}


@dataclass
class Symbol:
    name: str
    qualified_name: str | None
    kind: str
    language: str
    line_start: int
    line_end: int
    signature: str | None = None
    docstring: str | None = None
    visibility: str | None = None
    is_entry_point: bool = False


@dataclass
class CallEdge:
    caller_name: str
    callee_name: str
    call_line: int
    call_type: str = "call"


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _tokens(text: str) -> int:
    return max(1, len(text) // 4)


# ── Tree-sitter symbol extraction ─────────────────────────────────────────

def _try_treesitter(source: bytes, language_name: str) -> tuple[Any, bool]:
    """Return (tree, success). Falls back gracefully."""
    try:
        import tree_sitter_languages as tsl
        lang = tsl.get_language(language_name)
        from tree_sitter import Parser
        parser = Parser()
        parser.set_language(lang)
        return parser.parse(source), True
    except Exception:
        pass
    try:
        from tree_sitter import Parser, Language
        import importlib
        mod = importlib.import_module(f"tree_sitter_{language_name}")
        # Modern tree-sitter-* packages split typescript into
        # language_typescript / language_tsx; older ones exposed .language().
        lang_obj = None
        for attr in ("language", f"language_{language_name}"):
            obj = getattr(mod, attr, None)
            if obj is not None:
                lang_obj = obj
                break
        if lang_obj is None:
            raise AttributeError(
                f"tree_sitter_{language_name} exposes no language() or "
                f"language_{language_name}()"
            )
        lang = Language(lang_obj())
        parser = Parser(lang)
        return parser.parse(source), True
    except Exception:
        return None, False


def _node_text(node: Any, source: bytes) -> str:
    return source[node.start_byte:node.end_byte].decode("utf-8", errors="replace")


def _extract_symbols_ts(tree: Any, source: bytes, language: str) -> list[Symbol]:
    """Generic tree-sitter symbol extraction for common patterns."""
    symbols = []
    root = tree.root_node

    def _kind_for_type(t: str) -> str | None:
        if t in ("function_definition", "function_declaration", "function_item",
                 "method_definition", "method_declaration"):
            return "function"
        if t in ("class_definition", "class_declaration", "struct_item", "impl_item"):
            return "class"
        if "method" in t:
            return "method"
        if t in ("variable_declaration", "let_declaration", "const_item"):
            return "variable"
        return None

    def _walk(node: Any, class_name: str | None = None) -> None:
        kind = _kind_for_type(node.type)
        if kind:
            name_node = node.child_by_field_name("name")
            if name_node:
                name = _node_text(name_node, source)
                qname = f"{class_name}.{name}" if class_name else name
                sig = _node_text(node, source)[:200].split("\n")[0]
                symbols.append(Symbol(
                    name=name,
                    qualified_name=qname,
                    kind="method" if kind == "function" and class_name else kind,
                    language=language,
                    line_start=node.start_point[0] + 1,
                    line_end=node.end_point[0] + 1,
                    signature=sig,
                    is_entry_point=(name in ("main", "__main__", "app", "run", "start")),
                ))
                if kind == "class":
                    for child in node.children:
                        _walk(child, class_name=name)
                    return
        for child in node.children:
            _walk(child, class_name)

    _walk(root)
    return symbols


def _extract_calls_ts(tree: Any, source: bytes, language: str) -> list[CallEdge]:
    """Extract function call edges from tree-sitter parse tree."""
    calls = []
    root = tree.root_node

    def _walk(node: Any) -> None:
        if node.type in ("call_expression", "call", "function_call", "method_call",
                          "method_invocation", "invocation_expression"):
            func_node = (node.child_by_field_name("function") or
                         node.child_by_field_name("method") or
                         (node.children[0] if node.children else None))
            if func_node:
                name = _node_text(func_node, source).split(".")[-1].strip("(")
                if re.match(r"^\w+$", name):
                    calls.append(CallEdge(
                        caller_name="",  # filled by caller context
                        callee_name=name,
                        call_line=node.start_point[0] + 1,
                    ))
        for child in node.children:
            _walk(child)

    _walk(root)
    return calls


# ── Regex fallback symbol extraction ──────────────────────────────────────

def _extract_symbols_regex(content: str, language: str, path: Path) -> list[Symbol]:
    pattern = REGEX_FALLBACKS.get(language)
    if not pattern:
        # Generic: 200-line windows with no symbols
        return []

    symbols = []
    lines = content.splitlines()
    for i, line in enumerate(lines):
        m = re.match(pattern, line)
        if m:
            name = next((g for g in m.groups() if g), None)
            if not name:
                continue
            # Find end: next same-level def/class or EOF (simple heuristic)
            end = i + 1
            while end < len(lines) and (not lines[end].strip() or lines[end][0] in " \t{"):
                end += 1
            symbols.append(Symbol(
                name=name,
                qualified_name=name,
                kind="function",
                language=language,
                line_start=i + 1,
                line_end=min(end + 1, len(lines)),
                signature=line.strip()[:200],
                is_entry_point=(name in ("main",)),
            ))
    return symbols


def _extract_calls_regex(content: str, language: str) -> list[CallEdge]:
    """Simple call extraction: find identifier followed by ( """
    calls = []
    lines = content.splitlines()
    call_re = re.compile(r'\b(\w+)\s*\(')
    skip = {"if", "while", "for", "return", "print", "len", "range",
            "str", "int", "float", "bool", "list", "dict", "set"}
    for i, line in enumerate(lines):
        for m in call_re.finditer(line):
            name = m.group(1)
            if name not in skip and len(name) > 2:
                calls.append(CallEdge(
                    caller_name="", callee_name=name,
                    call_line=i + 1, call_type="call",
                ))
    return calls


# ── SQL entity extraction ──────────────────────────────────────────────────

def _extract_sql_entities(content: str) -> list[dict]:
    entities = []
    stmt_re = re.compile(
        r'(CREATE|ALTER|DROP|INSERT|UPDATE|DELETE|SELECT)\s+'
        r'(?:OR\s+REPLACE\s+)?(?:TABLE|VIEW|INDEX|TRIGGER|PROCEDURE|FUNCTION)?\s*'
        r'(?:IF\s+(?:NOT\s+)?EXISTS\s+)?(\w+)',
        re.IGNORECASE
    )
    table_re = re.compile(r'\bFROM\s+(\w+)|\bJOIN\s+(\w+)|\bINTO\s+(\w+)|\bUPDATE\s+(\w+)', re.IGNORECASE)

    for i, line in enumerate(content.splitlines()):
        m = stmt_re.match(line.strip())
        if m:
            op, name = m.group(1).upper(), m.group(2)
            entities.append({
                "entity_type": "table" if "TABLE" in line.upper() else "statement",
                "name": name,
                "line_start": i + 1,
                "line_end": i + 1,
                "operation": op,
            })
    return entities


# ── XML entity extraction ──────────────────────────────────────────────────

def _extract_xml_entities(content: str) -> list[dict]:
    entities = []
    tag_re = re.compile(r'<(\w[\w:.-]*)[\s>]')
    seen = set()
    for i, line in enumerate(content.splitlines()):
        for m in tag_re.finditer(line):
            tag = m.group(1)
            if tag not in seen and not tag.startswith("/"):
                seen.add(tag)
                entities.append({
                    "entity_type": "element",
                    "name": tag,
                    "xpath": f"//{tag}",
                    "line_start": i + 1,
                    "line_end": i + 1,
                })
    return entities[:50]  # cap


# ── File indexer ───────────────────────────────────────────────────────────

def index_file(store: MemoryStore, path: Path, incremental: bool = True) -> dict:
    try:
        content = path.read_text(errors="replace")
    except Exception as e:
        return {"path": str(path), "status": "error", "error": str(e)}

    fhash = _file_hash(path)
    ext = path.suffix.lower()
    language = LANG_MAP.get(ext, "generic")

    if incremental and store.document_exists(str(path), fhash):
        return {"path": str(path), "status": "skipped"}

    lines = content.splitlines()
    doc_id = store.add_document(
        path=str(path), file_type=language, file_hash=fhash,
        line_count=len(lines),
    )

    source_bytes = content.encode("utf-8", errors="replace")
    tree, ts_ok = _try_treesitter(source_bytes, language)

    if language == "sql":
        sql_ents = _extract_sql_entities(content)
        for e in sql_ents:
            store.conn.execute(
                "INSERT OR IGNORE INTO documents(path,filename,file_hash,file_type,line_count) "
                "VALUES(?,?,?,?,?)", (str(path), path.name, fhash, language, len(lines))
            )
        # Store as a single chunk
        chunk_id_list = store.add_chunks(doc_id, [{
            "chunk_index": 0, "chunk_type": "sql_file",
            "title": path.name, "content": content,
            "start_line": 1, "end_line": len(lines),
            "token_count_approx": _tokens(content),
        }])
        store.conn.commit()
        return {"path": str(path), "status": "indexed", "symbols": len(sql_ents), "language": language}

    if language == "xml":
        xml_ents = _extract_xml_entities(content)
        chunk_id_list = store.add_chunks(doc_id, [{
            "chunk_index": 0, "chunk_type": "xml_file",
            "title": path.name, "content": content[:8000],
            "start_line": 1, "end_line": len(lines),
            "token_count_approx": _tokens(content),
        }])
        store.conn.commit()
        return {"path": str(path), "status": "indexed", "entities": len(xml_ents), "language": language}

    # Code: extract symbols
    if ts_ok and tree:
        symbols = _extract_symbols_ts(tree, source_bytes, language)
        calls = _extract_calls_ts(tree, source_bytes, language)
    else:
        symbols = _extract_symbols_regex(content, language, path)
        calls = _extract_calls_regex(content, language)

    if not symbols:
        # Fallback: 200-line window chunks
        window = 200
        for i in range(0, len(lines), window - 20):
            block = "\n".join(lines[i:i + window])
            store.add_chunks(doc_id, [{
                "chunk_index": i // (window - 20),
                "chunk_type": "block",
                "title": f"{path.name}:L{i+1}",
                "content": block,
                "start_line": i + 1,
                "end_line": min(i + window, len(lines)),
                "token_count_approx": _tokens(block),
            }])
    else:
        # One chunk per symbol. Use an incrementing per-file index for
        # chunk_index (NOT sym.line_start) so two symbols sharing a start
        # line don't collide on the UNIQUE(document_id, chunk_index) key
        # and silently get IGNOREd.
        for sym_idx, sym in enumerate(symbols):
            sym_lines = lines[max(0, sym.line_start - 1):sym.line_end]
            content_block = "\n".join(sym_lines)
            chunk_ids = store.add_chunks(doc_id, [{
                "chunk_index": sym_idx,
                "chunk_type": sym.kind,
                "title": sym.qualified_name or sym.name,
                "content": content_block,
                "start_line": sym.line_start,
                "end_line": sym.line_end,
                "token_count_approx": _tokens(content_block),
            }])
            if chunk_ids and chunk_ids[0]:
                cid = chunk_ids[0]
                store.add_symbols(doc_id, cid, [vars(sym)])
                # Add call edges with caller context
                sym_calls = [c for c in calls
                             if sym.line_start <= c.call_line <= sym.line_end]
                if sym_calls:
                    # Get the symbol id we just inserted
                    sym_row = store.conn.execute(
                        "SELECT id FROM symbols WHERE chunk_id=? AND name=?",
                        (cid, sym.name)
                    ).fetchone()
                    if sym_row:
                        store.add_call_edges([{
                            "caller_symbol_id": sym_row["id"],
                            "callee_name": c.callee_name,
                            "call_line": c.call_line,
                            "call_type": c.call_type,
                        } for c in sym_calls])

    store.conn.commit()
    return {
        "path": str(path),
        "status": "indexed",
        "language": language,
        "symbols": len(symbols),
        "ts_used": ts_ok,
    }


def index_directory(store: MemoryStore, root: Path,
                    incremental: bool = True) -> dict:
    results = {"indexed": 0, "skipped": 0, "errors": 0, "files": []}
    extensions = set(LANG_MAP.keys())

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        # Skip dirs
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in SKIP_EXTENSIONS:
            continue
        if path.suffix.lower() not in extensions:
            continue
        if path.stat().st_size > 5_000_000:  # skip >5MB files
            continue

        r = index_file(store, path, incremental=incremental)
        status = r.get("status", "error")
        if status == "indexed":
            results["indexed"] += 1
        elif status == "skipped":
            results["skipped"] += 1
        else:
            results["errors"] += 1
        results["files"].append(r)

    # Resolution pass
    resolved = store.resolve_call_edges()
    results["call_edges_resolved"] = resolved
    return results


# ── CLI ───────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description="Codebase symbol indexer for /reader --index")
    sub = parser.add_subparsers(dest="cmd")

    p_idx = sub.add_parser("index", help="Index a file or directory")
    p_idx.add_argument("path", help="File or directory to index")
    p_idx.add_argument("--db", required=True)
    p_idx.add_argument("--incremental", action="store_true",
                        help="Skip files unchanged since last index")
    p_idx.add_argument("--language", help="Force language (default: detect from extension)")

    p_st = sub.add_parser("status", help="Show index stats")
    p_st.add_argument("--db", required=True)

    p_res = sub.add_parser("resolve", help="Link callee_name to symbol IDs")
    p_res.add_argument("--db", required=True)

    args = parser.parse_args()

    if args.cmd == "index":
        target = Path(args.path)
        with MemoryStore(args.db) as store:
            if target.is_dir():
                results = index_directory(store, target, incremental=args.incremental)
            else:
                results = index_file(store, target, incremental=args.incremental)
        print(json.dumps(results, indent=2))

    elif args.cmd == "status":
        with MemoryStore(args.db) as store:
            stats = store.get_stats()
        print(json.dumps(stats, indent=2))

    elif args.cmd == "resolve":
        with MemoryStore(args.db) as store:
            n = store.resolve_call_edges()
        print(json.dumps({"resolved": n}))

    else:
        parser.print_help()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())


<!-- BEGIN OFFICE ADDITIONS office:/Users/harshkashyap/Downloads/skills @ 2026-08-13 (reader-index.py) -->
        lang = Language(mod.language())
        # One chunk per symbol
        for sym in symbols:
                "chunk_index": sym.line_start,
<!-- END OFFICE ADDITIONS -->
