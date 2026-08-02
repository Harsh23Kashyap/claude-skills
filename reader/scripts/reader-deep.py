#!/usr/bin/env python3
"""reader-deep.py — Deep PDF processor for /reader --deep.

Chunks a PDF using the 4-level decision tree, builds extraction prompts
for each chunk, parses Claude's structured JSON responses, and stores
everything in the MemoryStore SQLite DB.

Usage (invoked by SKILL.md workflow, not directly by user):
  python3 reader-deep.py chunk --pdf report.pdf --db /tmp/reader-deep-abc.sqlite
  python3 reader-deep.py prompt --db /tmp/reader-deep-abc.sqlite --chunk-id 3
  python3 reader-deep.py store  --db /tmp/reader-deep-abc.sqlite --chunk-id 3 --json '...'
  python3 reader-deep.py status --db /tmp/reader-deep-abc.sqlite
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Reader skill root
_SKILL = Path(__file__).parent

sys.path.insert(0, str(_SKILL))
from reader_store import MemoryStore, db_path_for_pdf


# ── Token estimation ───────────────────────────────────────────────────────

def _tokens(text: str) -> int:
    return max(1, len(text) // 4)


# ── Raw text extraction (reuses reader-convert.py) ────────────────────────

def extract_pdf_text(pdf_path: str) -> tuple[list[str], list[dict]]:
    """
    Returns (pages, toc) where pages[i] is the text of page i+1.
    Reuses convert_pdf() and extract_toc() from existing reader scripts.
    """
    import importlib.util
    # Load reader-ingest for TOC extraction
    spec = importlib.util.spec_from_file_location("reader_ingest", _SKILL / "reader-ingest.py")
    ingest = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ingest)

    try:
        import fitz
        doc = fitz.open(pdf_path)
        pages = [page.get_text() for page in doc]
        toc_raw = ingest.extract_toc(pdf_path, "pdf")
        return pages, toc_raw
    except ImportError:
        return [], []


# ── Chunking strategies ────────────────────────────────────────────────────

def _chunk_by_toc(pages: list[str], toc: list[dict], max_tokens: int) -> list[dict]:
    if len(toc) < 5:
        return []
    full_text = "\n\n".join(f"[PAGE {i+1}]\n{p}" for i, p in enumerate(pages))
    chunks = []
    for idx, entry in enumerate(toc):
        start_page = max(0, entry["line"] - 1) if "line" in entry else 0
        end_page = toc[idx + 1]["line"] - 2 if idx + 1 < len(toc) and "line" in toc[idx + 1] else len(pages) - 1
        content = "\n\n".join(pages[start_page:end_page + 1])
        tok = _tokens(content)
        if tok > max_tokens:
            sub = _split_large_section(content, entry["title"], start_page + 1, end_page + 1, max_tokens)
            for i, s in enumerate(sub):
                s["chunk_type"] = "toc_section"
                chunks.append(s)
        else:
            chunks.append({
                "chunk_type": "toc_section",
                "title": entry.get("title", f"Section {idx+1}"),
                "content": content,
                "start_page": start_page + 1,
                "end_page": end_page + 1,
                "token_count_approx": tok,
            })
    return chunks


def _chunk_by_headings(pages: list[str], max_tokens: int) -> list[dict]:
    heading_re = re.compile(
        r'^(#{1,6}\s+.+|'            # markdown headings
        r'\d+(?:\.\d+)*\.?\s+[A-Z].+|'  # numbered: "1.2 Title"
        r'[A-Z][A-Z\s]{4,}$)',        # ALL CAPS
        re.MULTILINE,
    )
    full_text = "\n\n".join(pages)
    lines = full_text.split("\n")
    chunks, current, current_title, start_line = [], [], "Introduction", 1

    for i, line in enumerate(lines):
        if heading_re.match(line.strip()) and current:
            content = "\n".join(current).strip()
            if content and _tokens(content) >= 200:
                chunks.append({
                    "chunk_type": "heading_window",
                    "title": current_title,
                    "content": content,
                    "token_count_approx": _tokens(content),
                })
            current_title = line.strip()
            current = [line]
        else:
            current.append(line)

    if current:
        content = "\n".join(current).strip()
        if content:
            chunks.append({
                "chunk_type": "heading_window",
                "title": current_title,
                "content": content,
                "token_count_approx": _tokens(content),
            })

    # Split oversized heading chunks
    result = []
    for c in chunks:
        if c["token_count_approx"] > max_tokens:
            result.extend(_split_by_paragraphs(c, max_tokens))
        else:
            result.append(c)
    return result


def _chunk_by_page_window(pages: list[str], window: int = 3, max_tokens: int = 3000) -> list[dict]:
    chunks = []
    i = 0
    while i < len(pages):
        group = pages[i:i + window]
        content = "\n\n---\n\n".join(
            f"[Page {i + j + 1}]\n{p}" for j, p in enumerate(group) if p.strip()
        )
        if content.strip():
            chunks.append({
                "chunk_type": "page_window",
                "title": f"Pages {i+1}–{min(i+window, len(pages))}",
                "content": content,
                "start_page": i + 1,
                "end_page": min(i + window, len(pages)),
                "token_count_approx": _tokens(content),
            })
        # 0.5-page overlap: advance by window-0.5 pages, round to whole page
        i += max(1, window - 1)
    return chunks


def _chunk_by_token_overlap(text: str, window: int = 1500, overlap: int = 200) -> list[dict]:
    # Split at sentence boundaries
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    chunks, buf, buf_tokens = [], [], 0

    for sent in sentences:
        t = _tokens(sent)
        if buf_tokens + t > window and buf:
            content = " ".join(buf)
            chunks.append({
                "chunk_type": "token_overlap",
                "title": f"Passage {len(chunks)+1}",
                "content": content,
                "token_count_approx": _tokens(content),
            })
            # Keep overlap sentences
            overlap_buf, overlap_tokens = [], 0
            for s in reversed(buf):
                ot = _tokens(s)
                if overlap_tokens + ot > overlap:
                    break
                overlap_buf.insert(0, s)
                overlap_tokens += ot
            buf, buf_tokens = overlap_buf, overlap_tokens
        buf.append(sent)
        buf_tokens += t

    if buf:
        content = " ".join(buf)
        chunks.append({
            "chunk_type": "token_overlap",
            "title": f"Passage {len(chunks)+1}",
            "content": content,
            "token_count_approx": _tokens(content),
        })
    return chunks


def _split_large_section(content: str, title: str, start_page: int,
                          end_page: int, max_tokens: int) -> list[dict]:
    paragraphs = re.split(r'\n\s*\n', content)
    chunks, buf, buf_tok = [], [], 0
    for para in paragraphs:
        t = _tokens(para)
        if buf_tok + t > max_tokens and buf:
            chunks.append({
                "title": f"{title} (part {len(chunks)+1})",
                "content": "\n\n".join(buf),
                "start_page": start_page,
                "end_page": end_page,
                "token_count_approx": buf_tok,
            })
            buf, buf_tok = [], 0
        buf.append(para)
        buf_tok += t
    if buf:
        chunks.append({
            "title": f"{title} (part {len(chunks)+1})",
            "content": "\n\n".join(buf),
            "start_page": start_page,
            "end_page": end_page,
            "token_count_approx": buf_tok,
        })
    return chunks


def _split_by_paragraphs(chunk: dict, max_tokens: int) -> list[dict]:
    subs = _split_large_section(
        chunk["content"], chunk["title"],
        chunk.get("start_page", 0), chunk.get("end_page", 0), max_tokens
    )
    for s in subs:
        s["chunk_type"] = chunk["chunk_type"]
    return subs


# ── Main chunking entry point ──────────────────────────────────────────────

def chunk_pdf(pdf_path: str, max_tokens: int = 2000,
              strategy: str = "auto") -> list[dict]:
    pages, toc = extract_pdf_text(pdf_path)
    if not pages:
        return []

    full_text = "\n\n".join(pages)
    chunks: list[dict] = []

    if strategy == "toc" or (strategy == "auto" and len(toc) >= 5):
        chunks = _chunk_by_toc(pages, toc, max_tokens)

    if not chunks and (strategy in ("auto", "heading")):
        heading_re = re.compile(r'^(#{1,6}\s|[A-Z][A-Z\s]{4,}$|\d+\.\d+)', re.MULTILINE)
        if len(heading_re.findall(full_text)) >= 3:
            chunks = _chunk_by_headings(pages, max_tokens)

    if not chunks and (strategy in ("auto", "page")):
        chunks = _chunk_by_page_window(pages, window=3, max_tokens=max_tokens)

    if not chunks:
        chunks = _chunk_by_token_overlap(full_text, window=max_tokens, overlap=200)

    # Assign final chunk_index and estimate page numbers
    for i, c in enumerate(chunks):
        c["chunk_index"] = i
        if "start_page" not in c:
            # Approximate page from position in text
            fraction = i / max(1, len(chunks))
            c["start_page"] = max(1, int(fraction * len(pages)) + 1)
            c["end_page"] = min(len(pages), c["start_page"] + 2)

    return chunks


# ── Extraction prompt builder ──────────────────────────────────────────────

EXTRACTION_PROMPT_TEMPLATE = """\
You are extracting structured information from a section of a document.

Document: "{doc_title}"
Section: "{chunk_title}" (pages {start_page}–{end_page})
Context: Follows "{prev_title}" | Precedes "{next_title}"
Total pages in document: {total_pages}

---
{content}
---

Extract the following as valid JSON (no markdown fences):

{{
  "facts": [
    {{
      "content": "<concise factual claim>",
      "type": "fact | definition | constraint | requirement | decision | procedure",
      "importance": "HIGH | MEDIUM | LOW",
      "confidence": 0.0-1.0,
      "evidence_quote": "<exact text from the section above>",
      "page_numbers": [<list of page numbers>],
      "tags": ["keyword1", "keyword2"]
    }}
  ],
  "definitions": [
    {{"term": "<term>", "definition": "<definition>", "page_number": <int>}}
  ],
  "constraints": [
    {{"constraint": "<text>", "scope": "<what it applies to>", "severity": "MUST | SHOULD | MAY", "page_number": <int>}}
  ],
  "cross_references": [
    {{"from_context": "<surrounding text>", "target": "Section X | Table Y | Figure Z", "ref_type": "section | table | figure | external"}}
  ],
  "summary": "<2-3 sentence summary of this section's main contribution>",
  "skip_reason": null
}}

Rules:
- HIGH importance: definitions, MUST/SHALL constraints, numerical thresholds, key decisions
- MEDIUM: procedures, SHOULD requirements, relationships between concepts
- LOW: examples, historical context, optional notes
- If this section is boilerplate (table of contents, index, copyright page, blank), set skip_reason to "boilerplate" and return empty arrays
- evidence_quote must be a verbatim substring of the content above
- If unsure about a fact, lower confidence (< 0.6) rather than omitting it
"""


def build_extraction_prompt(chunk: dict, doc_meta: dict, all_chunks: list[dict]) -> str:
    idx = chunk["chunk_index"]
    prev_title = all_chunks[idx - 1]["title"] if idx > 0 else "Beginning of document"
    next_title = all_chunks[idx + 1]["title"] if idx + 1 < len(all_chunks) else "End of document"
    return EXTRACTION_PROMPT_TEMPLATE.format(
        doc_title=doc_meta.get("title", doc_meta.get("filename", "Document")),
        chunk_title=chunk.get("title", f"Section {idx + 1}"),
        start_page=chunk.get("start_page", "?"),
        end_page=chunk.get("end_page", "?"),
        prev_title=prev_title,
        next_title=next_title,
        total_pages=doc_meta.get("page_count", "?"),
        content=chunk["content"][:8000],  # safety cap
    )


# ── Extraction response parser ─────────────────────────────────────────────

def parse_extraction_response(response: str) -> dict | None:
    # Strip markdown fences if present
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", response.strip(), flags=re.MULTILINE)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to extract JSON object
        m = re.search(r"\{[\s\S]+\}", cleaned)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                pass
    return None


def store_extraction(store: MemoryStore, chunk_id: int, extraction: dict) -> int:
    if extraction.get("skip_reason"):
        return 0

    memories_to_add = []

    for fact in extraction.get("facts", []):
        memories_to_add.append({
            "content": fact.get("content", ""),
            "type": fact.get("type", "fact"),
            "importance": fact.get("importance", "MEDIUM"),
            "confidence": fact.get("confidence", 0.8),
            "evidence_quote": fact.get("evidence_quote"),
            "page_numbers": fact.get("page_numbers", []),
            "tags": fact.get("tags", []),
        })

    for defn in extraction.get("definitions", []):
        memories_to_add.append({
            "content": f"DEFINITION — {defn.get('term', '')}: {defn.get('definition', '')}",
            "type": "definition",
            "importance": "HIGH",
            "confidence": 0.95,
            "page_numbers": [defn.get("page_number")] if defn.get("page_number") else [],
            "tags": [defn.get("term", "")],
        })

    for con in extraction.get("constraints", []):
        memories_to_add.append({
            "content": f"[{con.get('severity','MUST')}] {con.get('constraint','')}",
            "type": "constraint",
            "importance": "HIGH" if con.get("severity") == "MUST" else "MEDIUM",
            "confidence": 0.9,
            "page_numbers": [con.get("page_number")] if con.get("page_number") else [],
            "tags": ["constraint", con.get("severity", "").lower()],
        })

    if memories_to_add:
        store.add_memories(chunk_id, memories_to_add)

    return len(memories_to_add)


# ── CLI ───────────────────────────────────────────────────────────────────

def cmd_chunk(args: argparse.Namespace) -> int:
    chunks = chunk_pdf(args.pdf, max_tokens=args.max_tokens, strategy=args.strategy)
    if not chunks:
        print("ERROR: No chunks produced — check PDF is text-based", file=sys.stderr)
        return 1

    import hashlib
    file_hash = hashlib.sha256(Path(args.pdf).read_bytes()).hexdigest()[:16]

    with MemoryStore(args.db) as store:
        doc_id = store.add_document(
            path=args.pdf,
            file_type="pdf",
            file_hash=file_hash,
            page_count=chunks[-1].get("end_page"),
        )
        chunk_ids = store.add_chunks(doc_id, chunks)

    result = {
        "document_id": doc_id,
        "chunk_count": len(chunks),
        "chunk_ids": chunk_ids,
        "strategy": chunks[0]["chunk_type"] if chunks else "none",
        "db": args.db,
    }
    print(json.dumps(result, indent=2))
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    with MemoryStore(args.db) as store:
        chunks = store.conn.execute(
            "SELECT * FROM chunks WHERE id=?", (args.chunk_id,)
        ).fetchone()
        if not chunks:
            print(f"Chunk {args.chunk_id} not found", file=sys.stderr)
            return 1
        chunk = dict(chunks)
        doc = store.get_document(chunk["document_id"])
        all_chunks = store.get_chunks(chunk["document_id"])

    prompt = build_extraction_prompt(chunk, doc or {}, all_chunks)
    print(prompt)
    return 0


def cmd_store(args: argparse.Namespace) -> int:
    extraction = parse_extraction_response(args.json)
    if not extraction:
        print("ERROR: Could not parse JSON response", file=sys.stderr)
        return 1

    with MemoryStore(args.db) as store:
        count = store_extraction(store, args.chunk_id, extraction)

    print(json.dumps({"stored_memories": count, "chunk_id": args.chunk_id}))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    with MemoryStore(args.db) as store:
        stats = store.get_stats()
    print(json.dumps(stats, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Deep PDF chunker and extractor")
    sub = parser.add_subparsers(dest="cmd")

    p_chunk = sub.add_parser("chunk", help="Chunk a PDF and store in DB")
    p_chunk.add_argument("--pdf", required=True)
    p_chunk.add_argument("--db", required=True)
    p_chunk.add_argument("--max-tokens", type=int, default=2000)
    p_chunk.add_argument("--strategy", choices=["auto", "toc", "heading", "page", "token"],
                         default="auto")

    p_prompt = sub.add_parser("prompt", help="Build extraction prompt for a chunk")
    p_prompt.add_argument("--db", required=True)
    p_prompt.add_argument("--chunk-id", type=int, required=True)

    p_store = sub.add_parser("store", help="Parse and store extraction JSON")
    p_store.add_argument("--db", required=True)
    p_store.add_argument("--chunk-id", type=int, required=True)
    p_store.add_argument("--json", required=True, help="Extraction JSON string")

    p_status = sub.add_parser("status", help="Show DB stats")
    p_status.add_argument("--db", required=True)

    args = parser.parse_args()

    if args.cmd == "chunk":
        return cmd_chunk(args)
    elif args.cmd == "prompt":
        return cmd_prompt(args)
    elif args.cmd == "store":
        return cmd_store(args)
    elif args.cmd == "status":
        return cmd_status(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
