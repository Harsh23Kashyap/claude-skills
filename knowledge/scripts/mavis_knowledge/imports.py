"""Import extraction.

Cheap regex / tree-sitter based extraction of import statements. Returns
a list of (module, line) tuples per file.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from mavis_knowledge.chunk import _lang_for, _load_parser


@dataclass(frozen=True)
class Import:
    module: str
    line: int


# Per-language regex fallback
_PY_IMPORT = re.compile(r"^(?:from\s+([\w.]+)|import\s+([\w.]+))", re.MULTILINE)
_RS_USE = re.compile(r"^use\s+([\w:]+)", re.MULTILINE)
_JS_IMPORT = re.compile(r"""(?:from\s+['"]([^'"]+)['"]|import\s+['"]([^'"]+)['"])""", re.MULTILINE)
_GO_IMPORT = re.compile(r'"([^"]+)"')


def _line_for_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _python_imports(text: str) -> list[Import]:
    out: list[Import] = []
    for m in _PY_IMPORT.finditer(text):
        module = m.group(1) or m.group(2)
        if module:
            out.append(Import(module=module, line=_line_for_offset(text, m.start())))
    return out


def _rust_imports(text: str) -> list[Import]:
    out: list[Import] = []
    for m in _RS_USE.finditer(text):
        out.append(Import(module=m.group(1), line=_line_for_offset(text, m.start())))
    return out


def _js_imports(text: str) -> list[Import]:
    out: list[Import] = []
    for m in _JS_IMPORT.finditer(text):
        module = m.group(1) or m.group(2)
        if module:
            out.append(Import(module=module, line=_line_for_offset(text, m.start())))
    return out


def _go_imports(text: str) -> list[Import]:
    """Go: find import blocks (single or grouped). For simplicity, pick all
    double-quoted strings inside `import (...)` or standalone `import "x"`."""
    out: list[Import] = []
    # Single imports
    for m in re.finditer(r'import\s+"([^"]+)"', text):
        out.append(Import(module=m.group(1), line=_line_for_offset(text, m.start())))
    # Grouped imports
    for block in re.finditer(r"import\s*\(([^)]+)\)", text, re.DOTALL):
        for m in _GO_IMPORT.finditer(block.group(1)):
            out.append(Import(module=m.group(1), line=_line_for_offset(text, block.start() + m.start())))
    return out


_REGEX_FN = {
    "python": _python_imports,
    "rust": _rust_imports,
    "javascript": _js_imports,
    "typescript": _js_imports,
    "tsx": _js_imports,
    "go": _go_imports,
}


def extract(path: Path, text: str) -> list[Import]:
    """Return all import statements in the file."""
    lang = _lang_for(path)
    fn = _REGEX_FN.get(lang)
    if fn:
        return fn(text)
    return []
