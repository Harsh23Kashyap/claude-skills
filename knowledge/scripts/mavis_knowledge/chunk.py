"""Tree-sitter chunking.

Splits a source file into AST-aware chunks. Each chunk covers a top-level
function, class, impl, or section of code. Falls back to character-window
chunking for files we can't parse (unsupported languages, syntax errors).

Languages handled:
  - python, rust, javascript, typescript, tsx, go, markdown

Other files: window-based chunking by character count, respecting
chunk_size / chunk_overlap from config.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from mavis_knowledge.config import Config


@dataclass
class Chunk:
    """A single chunk of a file."""
    start_line: int     # 1-indexed
    end_line: int       # 1-indexed, inclusive
    text: str
    lang: str


# Tree-sitter node kinds that mark a "definition" boundary. Different per
# language. We use these to find chunk boundaries.
_PY_DEF_KINDS = frozenset({"function_definition", "class_definition", "decorated_definition"})
_RS_DEF_KINDS = frozenset({"function_item", "struct_item", "enum_item", "impl_item", "trait_item", "mod_item"})
_JS_DEF_KINDS = frozenset({"function_declaration", "class_declaration", "export_statement", "method_definition"})
_TS_DEF_KINDS = frozenset({"function_declaration", "class_declaration", "export_statement", "method_definition",
                           "interface_declaration", "type_alias_declaration", "enum_declaration"})
_GO_DEF_KINDS = frozenset({"function_declaration", "method_declaration", "type_declaration", "func_literal"})

_LANG_KINDS: dict[str, frozenset[str]] = {
    "python": _PY_DEF_KINDS,
    "rust": _RS_DEF_KINDS,
    "javascript": _JS_DEF_KINDS,
    "typescript": _TS_DEF_KINDS,
    "tsx": _TS_DEF_KINDS,
    "go": _GO_DEF_KINDS,
}


def _lang_for(path: Path) -> str:
    ext = path.suffix.lower()
    return {
        ".py": "python",
        ".rs": "rust",
        ".js": "javascript",
        ".jsx": "javascript",
        ".ts": "typescript",
        ".tsx": "tsx",
        ".go": "go",
        ".md": "markdown",
        ".mdx": "markdown",
    }.get(ext, "other")


def _load_treesitter() -> Optional[object]:
    """Try to import tree-sitter. Return None if missing."""
    try:
        import tree_sitter  # noqa: F401
        return tree_sitter
    except ImportError:
        return None


def _load_parser(lang: str):
    """Build a tree-sitter Parser for `lang`. Return None on any failure."""
    try:
        import tree_sitter as ts
    except ImportError:
        return None

    pkg_map = {
        "python": "tree_sitter_python",
        "rust": "tree_sitter_rust",
        "javascript": "tree_sitter_javascript",
        "typescript": "tree_sitter_typescript",
        "tsx": "tree_sitter_typescript",
        "go": "tree_sitter_go",
    }
    if lang not in pkg_map:
        return None
    try:
        mod = __import__(pkg_map[lang])
        # The modern (>=0.21) API: each grammar exports `language()` returning
        # a PyCapsule. tree-sitter 0.25+ requires wrapping it in a Language.
        if hasattr(mod, "language"):
            capsule = mod.language()
        elif hasattr(mod, "LANGUAGE"):
            capsule = mod.LANGUAGE
        else:
            return None
        language = ts.Language(capsule)
        parser = ts.Parser(language)
        return parser
    except (ImportError, AttributeError, Exception):
        return None


def _markdown_chunks(text: str, cfg: Config) -> list[Chunk]:
    """Split markdown by top-level headers. Cheap — no tree-sitter needed."""
    lines = text.splitlines()
    chunks: list[Chunk] = []
    start = 1
    buf: list[str] = []
    for i, line in enumerate(lines, start=1):
        if line.startswith("# ") and buf:
            joined = "\n".join(buf)
            if len(joined) >= cfg.min_chunk_size:
                chunks.append(Chunk(start, i - 1, joined, "markdown"))
            buf = [line]
            start = i
        else:
            buf.append(line)
    if buf:
        joined = "\n".join(buf)
        if joined.strip():
            chunks.append(Chunk(start, len(lines), joined, "markdown"))
    return chunks


def _window_chunks(text: str, lang: str, cfg: Config) -> list[Chunk]:
    """Plain text fallback: chunk by character count, using newlines as
    natural break points."""
    lines = text.splitlines()
    if not lines:
        return []
    chunks: list[Chunk] = []
    start = 1
    buf: list[str] = []
    size = 0
    for i, line in enumerate(lines, start=1):
        if size + len(line) + 1 > cfg.chunk_size and buf:
            joined = "\n".join(buf)
            if len(joined) >= cfg.min_chunk_size:
                chunks.append(Chunk(start, i - 1, joined, lang))
            # Keep some overlap from the tail
            overlap_lines: list[str] = []
            overlap_size = 0
            for prev in reversed(buf):
                if overlap_size + len(prev) + 1 > cfg.chunk_overlap:
                    break
                overlap_lines.insert(0, prev)
                overlap_size += len(prev) + 1
            buf = overlap_lines
            start = i - len(overlap_lines)
            size = overlap_size
        buf.append(line)
        size += len(line) + 1
    if buf:
        joined = "\n".join(buf)
        if joined.strip():
            chunks.append(Chunk(start, len(lines), joined, lang))
    return chunks


def _ast_chunks(parser, text: str, lang: str, cfg: Config) -> list[Chunk]:
    """Chunk using tree-sitter boundaries. Finds top-level definitions and
    groups them. Falls back to window chunking if the parse fails or
    produces no chunks."""
    try:
        tree = parser.parse(bytes(text, "utf-8"))
    except Exception:
        return _window_chunks(text, lang, cfg)
    root = tree.root_node
    lines = text.splitlines()

    kinds = _LANG_KINDS.get(lang, frozenset())

    # Find definition boundaries: (start_line, end_line) inclusive
    defs: list[tuple[int, int]] = []
    for child in root.children:
        if child.type in kinds:
            s = child.start_point[0] + 1
            e = child.end_point[0] + 1
            defs.append((s, e))

    if not defs:
        return _window_chunks(text, lang, cfg)

    # Add the leading "imports" block as a separate chunk if it's substantial
    if defs and defs[0][0] > 1:
        head_end = defs[0][0] - 1
        head_text = "\n".join(lines[:head_end])
        if len(head_text) >= cfg.min_chunk_size:
            defs.insert(0, (1, head_end))

    # Group consecutive defs until chunk_size is exceeded
    chunks: list[Chunk] = []
    i = 0
    while i < len(defs):
        s, _ = defs[i]
        e = defs[i][1]
        # Greedily extend
        j = i + 1
        while j < len(defs) and (defs[j][1] - s + 1) * 60 < cfg.chunk_size:  # ~60 chars/line
            e = defs[j][1]
            j += 1
        text_chunk = "\n".join(lines[s - 1 : e])
        if len(text_chunk) >= cfg.min_chunk_size:
            chunks.append(Chunk(s, e, text_chunk, lang))
        i = j if j > i else i + 1

    # Tail: anything after the last def
    if defs:
        last_e = defs[-1][1]
        if last_e < len(lines):
            tail_text = "\n".join(lines[last_e:])
            if len(tail_text) >= cfg.min_chunk_size:
                chunks.append(Chunk(last_e + 1, len(lines), tail_text, lang))
    return chunks


def chunk_file(path: Path, text: str, cfg: Config) -> list[Chunk]:
    """Top-level entry. Returns a list of chunks for the given file."""
    lang = _lang_for(path)
    if lang == "markdown":
        return _markdown_chunks(text, cfg)
    if lang == "other":
        return _window_chunks(text, lang, cfg)
    parser = _load_parser(lang)
    if parser is None:
        return _window_chunks(text, lang, cfg)
    return _ast_chunks(parser, text, lang, cfg)
