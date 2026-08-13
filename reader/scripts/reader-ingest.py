#!/usr/bin/env python3
"""Reader skill ingestion: detect type, extract TOC, ingest via Interlinked, search via Knowledge."""

import argparse
import hashlib
import json
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


def file_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8192), b""):
            h.update(block)
    return h.hexdigest()


def is_binary(path: str) -> bool:
    with open(path, "rb") as f:
        chunk = f.read(8192)
    return b"\x00" in chunk


def detect_type(path: str) -> str:
    ext = Path(path).suffix.lower()
    type_map = {
        ".md": "markdown", ".markdown": "markdown",
        ".txt": "text", ".log": "text", ".csv": "text",
        ".html": "html", ".htm": "html",
        ".pdf": "pdf",
        ".rst": "rst",
    }
    return type_map.get(ext, "text")


# --- TOC extraction (local, no model needed) ---

def extract_toc_markdown(text: str) -> list[dict]:
    toc = []
    lines = text.split("\n")
    prev_blank = True
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped:
            prev_blank = True
            continue
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            toc.append({"level": len(m.group(1)), "title": m.group(2).strip(), "line": i})
            prev_blank = False
            continue
        m_bold = re.match(r"^\*\*(.+?)\*\*$|^__(.+?)__$", stripped)
        if m_bold and prev_blank:
            title = m_bold.group(1) or m_bold.group(2)
            toc.append({"level": 2, "title": title, "line": i})
        prev_blank = False
    return toc


def extract_toc_rst(text: str) -> list[dict]:
    toc = []
    lines = text.split("\n")
    underline_chars = {"=": 1, "-": 2, "~": 3, "^": 4}
    for i in range(len(lines) - 1):
        next_line = lines[i + 1].strip()
        if next_line and len(set(next_line)) == 1 and next_line[0] in underline_chars:
            if len(next_line) >= len(lines[i].strip()) and lines[i].strip():
                level = underline_chars.get(next_line[0], 4)
                toc.append({"level": level, "title": lines[i].strip(), "line": i + 1})
    return toc


class _HTMLTOCParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.toc = []
        self._in_heading = False
        self._level = 0
        self._title = ""
        self._line = 0

    def handle_starttag(self, tag, attrs):
        if re.match(r"^h[1-6]$", tag):
            self._in_heading = True
            self._level = int(tag[1])
            self._title = ""
            self._line = self.getpos()[0]

    def handle_endtag(self, tag):
        if self._in_heading and re.match(r"^h[1-6]$", tag):
            self.toc.append({"level": self._level, "title": self._title.strip(), "line": self._line})
            self._in_heading = False

    def handle_data(self, data):
        if self._in_heading:
            self._title += data


def extract_toc_html(text: str) -> list[dict]:
    parser = _HTMLTOCParser()
    parser.feed(text)
    return parser.toc


class _HTMLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def get_text(self):
        return " ".join(self.parts)


def strip_html(text: str) -> str:
    s = _HTMLStripper()
    s.feed(text)
    return s.get_text()


def extract_toc_pdf(path: str) -> list[dict]:
    try:
        import fitz
    except ImportError:
        return []
    doc = fitz.open(path)
    toc = doc.get_toc()
    if toc:
        return [{"level": entry[0], "title": entry[1], "line": entry[2]} for entry in toc]
    return []


def extract_text_pdf(path: str) -> str:
    try:
        import fitz
    except ImportError:
        print("ERROR: pymupdf not installed. Run:", file=sys.stderr)
        print("  pip install pymupdf", file=sys.stderr)
        sys.exit(1)
    doc = fitz.open(path)
    pages = []
    for page in doc:
        pages.append(page.get_text())
    return "\n\n".join(pages)


def extract_toc_text(text: str) -> list[dict]:
    """Heuristic TOC for plain text: numbered sections, bold-as-heading, ALL CAPS."""
    toc = []
    lines = text.split("\n")
    prev_blank = True
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            prev_blank = True
            continue
        # Numbered headings (tab/space separated, with optional trailing period)
        m = re.match(r"^(\d+(?:\.\d+)*)\.?[\s\t]+(.+)", stripped)
        if m:
            depth = m.group(1).count(".") + 1
            toc.append({"level": min(depth, 6), "title": stripped, "line": i + 1})
            prev_blank = False
            continue
        # Bold-as-heading on its own line after a blank line
        m_bold = re.match(r"^\*\*(.+?)\*\*$|^__(.+?)__$", stripped)
        if m_bold and prev_blank:
            title = m_bold.group(1) or m_bold.group(2)
            toc.append({"level": 2, "title": title, "line": i + 1})
            prev_blank = False
            continue
        # ALL CAPS lines
        if stripped.isupper() and 3 < len(stripped) < 80:
            toc.append({"level": 1, "title": stripped, "line": i + 1})
            prev_blank = False
            continue
        prev_blank = False
    return toc


def extract_toc(path: str, file_type: str, text: str = None) -> list[dict]:
    """Extract TOC for any supported file type."""
    if file_type == "pdf":
        return extract_toc_pdf(path)
    if text is None:
        with open(path, "r", errors="replace") as f:
            text = f.read()
    extractors = {
        "markdown": extract_toc_markdown,
        "html": extract_toc_html,
        "rst": extract_toc_rst,
        "text": extract_toc_text,
    }
    return extractors.get(file_type, extract_toc_text)(text)


# --- Interlinked ingestion and search ---


def extract_references(text: str) -> list[dict]:
    """Detect cross-references in document text."""
    refs = []
    patterns = [
        (r"(?:see|refer\s+to|as\s+(?:specified|described|defined)\s+in)\s+"
         r"(?:clause|section|subclause)\s+(\d+(?:\.\d+)*)", "section"),
        (r"Table\s+(\d+(?:\.\d+)*(?:-\d+)?)", "table"),
        (r"Figure\s+(\d+(?:\.\d+)*(?:-\d+)?)", "figure"),
        (r"\[([^\]]+)\]\(#([^)]+)\)", "anchor"),
        (r"(?:see|refer\s+to)\s+(?:the\s+)?['\"]([^'\"]+)['\"]", "named"),
        (r"(?:see|refer\s+to)\s+(?:TS|TR)\s+(\d+\.\d+)", "spec"),
    ]
    for line_num, line in enumerate(text.split("\n"), 1):
        for pattern, ref_type in patterns:
            for m in re.finditer(pattern, line, re.IGNORECASE):
                refs.append({
                    "type": ref_type,
                    "ref": m.group(1),
                    "raw": m.group(0),
                    "line": line_num,
                })
    return refs

def ingest(file_content: str, source_id: str, metadata: dict = None):
    """Ingest file content via Interlinked AI.learn into ephemeral in-memory Qdrant."""
    from interlinked import AI
    from interlinked.core.clients.qdrantclient import QdrantClient

    store = QdrantClient(in_memory=True)
    AI.learn(
        from_=file_content,
        store_client=store,
        knowledge_source_id=source_id,
        metadata=metadata or {},
    )
    return store


def search(query: str, store, limit: int = 10, min_score: float = 0.3) -> list:
    """Search ingested content via Interlinked Knowledge.search."""
    from interlinked import Knowledge

    results = Knowledge.search(
        query=query,
        limit=limit,
        min_score=min_score,
        store_client=store,
    )
    return [{"content": k.content, "score": getattr(k, "score", 0.0)} for k in results]


# --- CLI entry point ---

def main():
    parser = argparse.ArgumentParser(description="Reader skill: TOC extraction + Interlinked ingestion")
    parser.add_argument("file", nargs="?", help="File to process")
    parser.add_argument("--toc-only", action="store_true", help="Extract TOC only, skip ingestion")
    parser.add_argument("--refs", action="store_true", help="Extract cross-references from document")
    parser.add_argument("--ingest", action="store_true", help="Ingest file into Interlinked and return store info")
    parser.add_argument("--search", metavar="QUERY", help="Search ingested content (requires prior --ingest in same process)")
    args = parser.parse_args()

    if not args.file:
        parser.error("file is required")

    fpath = os.path.abspath(os.path.expanduser(args.file))
    if not os.path.isfile(fpath):
        print(json.dumps({"status": "error", "message": f"File not found: {fpath}"}))
        sys.exit(1)

    file_type = detect_type(fpath)

    if is_binary(fpath) and file_type != "pdf":
        print(json.dumps({"status": "error", "message": "Binary file detected. Only text-based files and PDFs are supported."}))
        sys.exit(1)

    file_size = os.path.getsize(fpath)
    fhash = file_hash(fpath)
    source_id = f"reader:{fhash[:8]}"

    # Read content
    if file_type == "pdf":
        text = extract_text_pdf(fpath)
        line_count = text.count("\n") + 1
    else:
        with open(fpath, "r", errors="replace") as f:
            text = f.read()
        line_count = text.count("\n") + 1

    # Extract TOC
    toc = extract_toc(fpath, file_type, text)

    base_info = {
        "file": fpath,
        "file_type": file_type,
        "file_size_bytes": file_size,
        "line_count": line_count,
        "source_id": source_id,
        "toc": toc,
    }

    if args.toc_only:
        print(json.dumps({"status": "toc_only", **base_info}, indent=2))
        return

    if args.refs:
        refs = extract_references(text)
        print(json.dumps({"status": "refs", "references": refs, **base_info}, indent=2))
        return

    if args.ingest:
        if not text.strip():
            print(json.dumps({"status": "empty", "message": "No content extracted.", **base_info}, indent=2))
            return

        try:
            store = ingest(text, source_id, metadata={"file_path": fpath, "file_type": file_type})
            print(json.dumps({"status": "ingested", **base_info}, indent=2))
        except ImportError:
            print(json.dumps({
                "status": "error",
                "message": "interlinked not installed. Run: pip install interlinked",
                **base_info,
            }, indent=2))
            sys.exit(1)
        return

    # Default: just return file info + TOC (no ingestion unless --ingest)
    print(json.dumps({"status": "info", **base_info}, indent=2))


if __name__ == "__main__":
    main()



