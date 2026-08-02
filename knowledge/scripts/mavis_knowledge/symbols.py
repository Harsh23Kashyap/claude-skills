"""Symbol extraction from tree-sitter ASTs.

Returns a list of (name, kind, line, sig) tuples for top-level definitions
in supported languages. Used to populate the `symbols` table.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from mavis_knowledge.chunk import _load_parser, _lang_for


@dataclass(frozen=True)
class Symbol:
    name: str
    kind: str
    line: int
    sig: str  # short signature, best-effort


def _first_line(node) -> str:
    """Return the first line of the node as text."""
    s = node.start_point[0]
    e = node.end_point[0]
    # Re-parse the source — node.text is bytes; we'd need to decode.
    # Cheaper: caller passes source lines and we index by start_point row.
    raise NotImplementedError("call _first_line_from_source instead")


def _signature_python(node, source_lines: list[str]) -> str:
    s = node.start_point[0]
    e = min(node.end_point[0], s + 4)
    out = []
    for i in range(s, e + 1):
        line = source_lines[i] if i < len(source_lines) else ""
        if i == e and not line.rstrip().endswith(":"):
            break
        out.append(line)
        if line.rstrip().endswith(":") and i > s:
            break
    return "\n".join(out).rstrip()


def _signature_other(node, source_lines: list[str]) -> str:
    s = node.start_point[0]
    e = min(node.end_point[0], s + 2)
    out = []
    for i in range(s, e + 1):
        line = source_lines[i] if i < len(source_lines) else ""
        out.append(line)
        if line.rstrip().endswith("{") and i > s:
            break
    return "\n".join(out).rstrip()


def _extract_from_node(node, kind: str, source_lines: list[str]) -> Optional[Symbol]:
    """Find the identifier child of a definition node and build a Symbol."""
    name = None
    for child in node.children:
        if child.type in ("identifier", "name", "type_identifier", "property_identifier"):
            name = source_lines[child.start_point[0]][child.start_point[1]:child.end_point[1]]
            break
    if not name:
        return None
    line = node.start_point[0] + 1
    if kind == "function_definition" or kind == "function_item" or kind == "function_declaration" \
            or kind == "method_definition":
        sig = _signature_python(node, source_lines) if kind == "function_definition" else _signature_other(node, source_lines)
        return Symbol(name=name, kind="function", line=line, sig=sig)
    if kind in ("class_definition", "class_declaration"):
        return Symbol(name=name, kind="class", line=line,
                      sig=source_lines[node.start_point[0]])
    if kind in ("struct_item", "impl_item", "trait_item", "interface_declaration",
                "enum_item", "type_declaration", "type_alias_declaration", "enum_declaration"):
        return Symbol(name=name, kind="type", line=line,
                      sig=source_lines[node.start_point[0]])
    if kind in ("mod_item",):
        return Symbol(name=name, kind="module", line=line,
                      sig=source_lines[node.start_point[0]])
    return None


def extract(path: Path, text: str) -> list[Symbol]:
    """Return all top-level symbols in the file. Returns [] if the language
    isn't supported or the parse fails."""
    lang = _lang_for(path)
    parser = _load_parser(lang)
    if parser is None:
        return []
    try:
        tree = parser.parse(bytes(text, "utf-8"))
    except Exception:
        return []
    source_lines = text.splitlines()
    out: list[Symbol] = []
    # Kinds that contain a name we want to surface
    interesting = {
        "function_definition", "function_item", "function_declaration", "method_definition",
        "class_definition", "class_declaration",
        "struct_item", "impl_item", "trait_item", "interface_declaration",
        "enum_item", "type_declaration", "type_alias_declaration", "enum_declaration",
        "mod_item",
    }
    for child in tree.root_node.children:
        if child.type in interesting:
            sym = _extract_from_node(child, child.type, source_lines)
            if sym:
                out.append(sym)
    return out
