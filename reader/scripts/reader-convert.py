#!/usr/bin/env python3
"""reader-convert.py — Universal file converter for /reader skill.

Usage: python3 reader-convert.py <file_path> [--output-dir /tmp/...]
Output: JSON {original_path, converted_path, was_converted, converter_used, error}

Run via the skill's venv:
  ~/.claude/skills/reader/.venv/bin/python3 reader-convert.py <file>
"""

from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

VENV_PYTHON = Path(__file__).parent.parent / ".venv" / "bin" / "python3"

# ---------------------------------------------------------------------------
# Group A: Pass-through (reader already handles these natively)
# ---------------------------------------------------------------------------
PASSTHROUGH = {
    ".txt", ".md", ".rst", ".org", ".csv", ".json", ".jsonl", ".xml",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".env", ".properties",
    ".log", ".sql", ".html", ".htm", ".svg", ".graphql", ".proto",
    ".diff", ".patch", ".puml", ".drawio", ".har",
    # Subtitle/caption formats — plain text, reader handles natively
    ".srt", ".vtt", ".sbv", ".sub", ".ass", ".ssa",
    # code
    ".py", ".js", ".ts", ".jsx", ".tsx", ".swift", ".m", ".mm",
    ".c", ".cpp", ".h", ".hpp", ".java", ".kt", ".go", ".rs",
    ".sh", ".bash", ".zsh", ".rb", ".php", ".r", ".lua", ".pl",
    ".scala", ".ex", ".exs", ".clj", ".hs", ".ml", ".f90", ".f",
    ".vhd", ".vhdl", ".v", ".sv",
    # Apple dev XML (already XML)
    ".storyboard", ".xib", ".pbxproj", ".entitlements", ".xcconfig",
}

# Files that require MCP tools — converter returns a signal, not content.
# The skill's SKILL.md instructs Claude to use Bandicoot MCP directly.
MCP_REQUIRED = {
    ".acp":    {"mcp": "bandicoot_trace",  "tool": "bct_trace_import_files",   "mode": 10},
    ".ips":    {"mcp": "bandicoot_crash",  "tool": "bct_crash_load_crash_dump", "mode": "10a"},
    ".crash":  {"mcp": "bandicoot_crash",  "tool": "bct_crash_load_crash_dump", "mode": "10a"},
}


# ---------------------------------------------------------------------------
# Group B: PDF
# ---------------------------------------------------------------------------
def convert_pdf(path: Path) -> str:
    try:
        import fitz
        doc = fitz.open(str(path))
        pages = []
        for i, page in enumerate(doc, 1):
            text = page.get_text()
            if text.strip():
                pages.append(f"## Page {i}\n\n{text}")
        if pages:
            return "\n\n---\n\n".join(pages)
    except Exception:
        pass
    # Fallback: pandoc
    result = subprocess.run(
        ["pandoc", str(path), "-t", "markdown"],
        capture_output=True, text=True, timeout=30,
    )
    return result.stdout or "(PDF: no extractable text)"


# ---------------------------------------------------------------------------
# Group C: Images
# ---------------------------------------------------------------------------
def convert_heic(path: Path) -> str:
    tmp = Path(tempfile.mkdtemp()) / (path.stem + ".jpg")
    subprocess.run(
        ["sips", "-s", "format", "jpeg", str(path), "--out", str(tmp)],
        capture_output=True, check=True,
    )
    return convert_image(tmp)


def convert_image(path: Path) -> str:
    try:
        from PIL import Image, ExifTags
        img = Image.open(str(path))
        md = f"# Image: {path.name}\n\n"
        md += f"**Format:** {img.format}  **Mode:** {img.mode}  **Size:** {img.size[0]}×{img.size[1]}\n\n"
        exif_data = {}
        if hasattr(img, "_getexif") and img._getexif():
            exif_data = {ExifTags.TAGS.get(k, k): str(v) for k, v in img._getexif().items()
                         if len(str(v)) < 200}
        if exif_data:
            md += "## EXIF Metadata\n\n"
            for k, v in list(exif_data.items())[:20]:
                md += f"- **{k}:** {v}\n"
        md += f"\n\n_Original image path for visual inspection: `{path}`_\n"
        return md
    except Exception as e:
        return f"# Image: {path.name}\n\n_Could not read image metadata: {e}_\n\n_Path: `{path}`_\n"


# ---------------------------------------------------------------------------
# Group D: Office Documents
# ---------------------------------------------------------------------------
def convert_docx(path: Path) -> str:
    from docx import Document
    doc = Document(str(path))
    lines = []
    for para in doc.paragraphs:
        style = para.style.name
        if style.startswith("Heading"):
            try:
                level = int(re.search(r"\d+", style).group())
            except Exception:
                level = 2
            if para.text.strip():
                lines.append(f"{'#' * min(level, 6)} {para.text}")
        elif para.text.strip():
            lines.append(para.text)
    for i, table in enumerate(doc.tables):
        lines.append(f"\n**Table {i+1}:**")
        if table.rows:
            header = " | ".join(c.text.strip() for c in table.rows[0].cells)
            lines.append(f"| {header} |")
            lines.append("|" + "|".join(["---"] * len(table.rows[0].cells)) + "|")
            for row in table.rows[1:]:
                lines.append("| " + " | ".join(c.text.strip() for c in row.cells) + " |")
    return "\n\n".join(lines)


def convert_xlsx(path: Path) -> str:
    import openpyxl
    wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
    sections = [f"# Spreadsheet: {path.name}\n"]
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        sections.append(f"## Sheet: {sheet_name}\n")
        header = " | ".join(str(c or "") for c in rows[0])
        sections.append(f"| {header} |")
        sections.append("|" + "|".join(["---"] * len(rows[0])) + "|")
        for row in rows[1:100]:
            sections.append("| " + " | ".join(str(c or "") for c in row) + " |")
        if len(rows) > 101:
            sections.append(f"\n_...{len(rows) - 101} more rows truncated_")
    wb.close()
    return "\n".join(sections)


def convert_pptx(path: Path) -> str:
    from pptx import Presentation
    prs = Presentation(str(path))
    slides = []
    for i, slide in enumerate(prs.slides, 1):
        parts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    if para.text.strip():
                        parts.append(para.text)
        slides.append(f"## Slide {i}\n\n" + "\n".join(parts))
    return "\n\n---\n\n".join(slides) or "(Presentation: no text content)"


def convert_legacy_office(path: Path) -> str:
    result = subprocess.run(
        ["textutil", "-convert", "txt", "-stdout", str(path)],
        capture_output=True, text=True, timeout=30,
    )
    return result.stdout or f"(Could not extract text from {path.name})"


# ---------------------------------------------------------------------------
# Group E: Apple iWork + RTF
# ---------------------------------------------------------------------------
def _iwork_export(path: Path, app: str, export_format: str, suffix: str) -> Path:
    tmp = Path(tempfile.mkdtemp()) / f"output{suffix}"
    script = (
        f'tell application "{app}"\n'
        f'  open POSIX file "{path}"\n'
        f"  delay 2\n"
        f'  export front document to POSIX file "{tmp}" as {export_format}\n'
        f"  close front document saving no\n"
        f"end tell"
    )
    subprocess.run(["osascript", "-e", script], capture_output=True, timeout=30)
    return tmp


def convert_pages(path: Path) -> str:
    tmp = _iwork_export(path, "Pages", "Microsoft Word", ".docx")
    if tmp.exists():
        return convert_docx(tmp)
    return convert_legacy_office(path)


def convert_keynote(path: Path) -> str:
    tmp = _iwork_export(path, "Keynote", "PDF", ".pdf")
    if tmp.exists():
        return convert_pdf(tmp)
    return f"# Keynote: {path.name}\n\n_Could not export (Keynote must be installed)_"


def convert_numbers(path: Path) -> str:
    tmp = _iwork_export(path, "Numbers", "Microsoft Excel", ".xlsx")
    if tmp.exists():
        return convert_xlsx(tmp)
    return convert_legacy_office(path)


def convert_rtf(path: Path) -> str:
    result = subprocess.run(
        ["textutil", "-convert", "txt", "-stdout", str(path)],
        capture_output=True, text=True, timeout=30,
    )
    return result.stdout or f"(Could not extract text from {path.name})"


# ---------------------------------------------------------------------------
# Group F: Archives
# ---------------------------------------------------------------------------
def convert_archive(path: Path) -> str:
    extract_dir = Path(tempfile.mkdtemp()) / path.stem
    extract_dir.mkdir(parents=True, exist_ok=True)
    try:
        sfx = path.suffix.lower()
        name_lower = path.name.lower()
        if sfx in (".zip", ".ipa", ".apk", ".jar", ".whl", ".egg"):
            import zipfile
            with zipfile.ZipFile(str(path)) as zf:
                zf.extractall(str(extract_dir))
        elif sfx in (".tgz",) or (sfx == ".gz" and ".tar." in name_lower):
            import tarfile
            with tarfile.open(str(path)) as tf:
                tf.extractall(str(extract_dir))
        elif sfx == ".tar":
            import tarfile
            with tarfile.open(str(path)) as tf:
                tf.extractall(str(extract_dir))
        elif sfx == ".bz2":
            import bz2, tarfile
            try:
                with tarfile.open(str(path), "r:bz2") as tf:
                    tf.extractall(str(extract_dir))
            except tarfile.TarError:
                out = extract_dir / path.stem
                out.write_bytes(bz2.decompress(path.read_bytes()))
        elif sfx in (".gz",):
            import gzip, tarfile
            try:
                with tarfile.open(str(path), "r:gz") as tf:
                    tf.extractall(str(extract_dir))
            except tarfile.TarError:
                import gzip
                out = extract_dir / path.stem
                with gzip.open(str(path)) as gz:
                    out.write_bytes(gz.read())
        elif sfx == ".xz":
            import lzma, tarfile
            try:
                with tarfile.open(str(path), "r:xz") as tf:
                    tf.extractall(str(extract_dir))
            except tarfile.TarError:
                out = extract_dir / path.stem
                out.write_bytes(lzma.decompress(path.read_bytes()))
        elif sfx == ".7z":
            import py7zr
            with py7zr.SevenZipFile(str(path)) as zf:
                zf.extractall(str(extract_dir))
        elif sfx == ".gz":
            import gzip
            out = extract_dir / path.stem
            with gzip.open(str(path)) as gz, open(str(out), "wb") as f:
                f.write(gz.read())
    except Exception as e:
        return f"# Archive: {path.name}\n\n_Extraction failed: {e}_"

    manifest = [f"# Archive: {path.name}\n\n## Contents\n"]
    all_files = sorted(f for f in extract_dir.rglob("*") if f.is_file())
    for f in all_files:
        rel = f.relative_to(extract_dir)
        manifest.append(f"- `{rel}` ({f.stat().st_size:,} bytes)")

    manifest.append("\n\n## File Contents\n")
    for f in all_files[:30]:  # cap at 30 inner files
        if f.stat().st_size > 500_000:
            continue
        sfx2 = f.suffix.lower()
        if sfx2 in PASSTHROUGH or sfx2 in CONVERTERS:
            try:
                inner = _convert_content(f)
                if inner:
                    manifest.append(f"\n### `{f.relative_to(extract_dir)}`\n\n{inner[:2000]}")
            except Exception:
                pass
    return "\n".join(manifest)


# ---------------------------------------------------------------------------
# Group G: Structured Data
# ---------------------------------------------------------------------------
def convert_sqlite(path: Path) -> str:
    import sqlite3
    conn = sqlite3.connect(str(path))
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    sections = [f"# SQLite: {path.name}\n\n**Tables:** {', '.join(tables)}\n"]
    for table in tables:
        cur.execute(f"PRAGMA table_info(\"{table}\")")
        cols = cur.fetchall()
        sections.append(f"\n## Table: {table}\n\n**Schema:**")
        for col in cols:
            sections.append(
                f"- `{col[1]}` {col[2]} {'NOT NULL' if col[3] else ''} {'PK' if col[5] else ''}"
            )
        cur.execute(f"SELECT * FROM \"{table}\" LIMIT 5")
        rows = cur.fetchall()
        if rows and cols:
            header = " | ".join(c[1] for c in cols)
            sections.append(f"\n**Sample rows:**\n| {header} |")
            sections.append("|" + "|".join(["---"] * len(cols)) + "|")
            for row in rows:
                sections.append("| " + " | ".join(str(v or "") for v in row) + " |")
    conn.close()
    return "\n".join(sections)


def convert_ipynb(path: Path) -> str:
    nb = json.loads(path.read_text(errors="replace"))
    cells = [f"# Notebook: {path.name}\n"]
    for i, cell in enumerate(nb.get("cells", []), 1):
        ct = cell.get("cell_type", "code")
        src = "".join(cell.get("source", []))
        if ct == "markdown":
            cells.append(src)
        elif ct == "code":
            cells.append(f"```python\n{src}\n```")
            for out in cell.get("outputs", []):
                text = out.get("text") or out.get("data", {}).get("text/plain", [])
                if text:
                    cells.append("**Output:**\n```\n" + "".join(text) + "\n```")
        elif ct == "raw":
            cells.append(f"```\n{src}\n```")
    return "\n\n".join(cells)


def convert_plist(path: Path) -> str:
    import plistlib
    with open(str(path), "rb") as f:
        data = plistlib.load(f)
    return f"# Plist: {path.name}\n\n```json\n{json.dumps(data, indent=2, default=str)}\n```"


def convert_epub(path: Path) -> str:
    import zipfile
    from html.parser import HTMLParser

    class Stripper(HTMLParser):
        def __init__(self):
            super().__init__()
            self.text: list[str] = []
        def handle_data(self, d: str) -> None:
            self.text.append(d)

    sections = [f"# eBook: {path.name}\n"]
    with zipfile.ZipFile(str(path)) as zf:
        names = sorted(n for n in zf.namelist() if n.endswith((".html", ".xhtml", ".htm")))
        for name in names[:20]:
            content = zf.read(name).decode("utf-8", errors="ignore")
            s = Stripper()
            s.feed(content)
            text = " ".join(s.text).strip()
            if text:
                sections.append(f"## {name}\n\n{text[:3000]}")
    return "\n\n---\n\n".join(sections)


# ---------------------------------------------------------------------------
# Group G extra: Xcode / Apple developer formats
# ---------------------------------------------------------------------------
def convert_xcodeproj(path: Path) -> str:
    pbx = path / "project.pbxproj"
    if pbx.exists():
        return f"# Xcode Project: {path.name}\n\n```\n{pbx.read_text(errors='replace')[:5000]}\n```"
    return f"# Xcode Project: {path.name}\n\n_project.pbxproj not found_"


def convert_xcworkspace(path: Path) -> str:
    contents = path / "contents.xcworkspacedata"
    if contents.exists():
        return f"# Xcode Workspace: {path.name}\n\n```xml\n{contents.read_text(errors='replace')}\n```"
    return f"# Xcode Workspace: {path.name}\n\n_contents.xcworkspacedata not found_"


def convert_mobileprovision(path: Path) -> str:
    result = subprocess.run(
        ["security", "cms", "-D", "-i", str(path)],
        capture_output=True, text=True, timeout=10,
    )
    if result.stdout:
        return f"# Provisioning Profile: {path.name}\n\n```xml\n{result.stdout}\n```"
    return f"# Provisioning Profile: {path.name}\n\n_Could not decode (security cms failed)_"


def convert_dsym(path: Path) -> str:
    lines = [f"# dSYM: {path.name}\n\n## Contents\n"]
    for f in sorted(path.rglob("*")):
        if f.is_file():
            lines.append(f"- `{f.relative_to(path)}` ({f.stat().st_size:,} bytes)")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Group H: Media → Whisper transcription (small model) + mdls metadata
# ---------------------------------------------------------------------------

# Audio-only extensions (pass directly to Whisper)
_AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma"}
# Video extensions (extract audio track first via ffmpeg, then Whisper)
_VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".m4v", ".wmv"}

_WHISPER_MODEL_NAME = "small"
# Bundled model ships inside the reader skill directory (no separate download needed)
_SKILL_MODEL = Path(__file__).parent.parent / "models" / "whisper" / "small.pt"
# Fallback: system cache location used by openai-whisper
_CACHE_MODEL = Path.home() / ".cache" / "whisper" / "small.pt"

# Resolved model file: bundled takes priority, then system cache
_WHISPER_MODEL_FILE: Path = _SKILL_MODEL if _SKILL_MODEL.exists() else _CACHE_MODEL
_WHISPER_CACHE_DIR: Path = _WHISPER_MODEL_FILE.parent
_WHISPER_DOWNLOAD_URL = (
    "https://openaipublic.azureedge.net/main/whisper/models/"
    "9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt"
)

_whisper_model = None  # lazy-loaded singleton


def _get_whisper():
    global _whisper_model
    if _whisper_model is None:
        import whisper
        if not _WHISPER_MODEL_FILE.exists():
            raise FileNotFoundError(
                f"Whisper small model not found.\n"
                f"Bundled path checked: {_SKILL_MODEL}\n"
                f"Cache path checked:   {_CACHE_MODEL}\n\n"
                f"Download it (outside Apple internal network):\n\n"
                f"  mkdir -p ~/.cache/whisper\n"
                f"  curl -L '{_WHISPER_DOWNLOAD_URL}' -o ~/.cache/whisper/small.pt\n\n"
                f"Or copy small.pt into: {_SKILL_MODEL}"
            )
        _whisper_model = whisper.load_model(
            _WHISPER_MODEL_NAME, download_root=str(_WHISPER_CACHE_DIR)
        )
    return _whisper_model


def _mdls_metadata(path: Path) -> str:
    result = subprocess.run(
        ["mdls", str(path)], capture_output=True, text=True, timeout=10,
    )
    return result.stdout or ""


def _extract_audio_track(video_path: Path) -> Path:
    """Extract audio from video to a temp .wav using ffmpeg."""
    tmp = Path(tempfile.mkdtemp()) / (video_path.stem + ".wav")
    result = subprocess.run(
        ["ffmpeg", "-i", str(video_path), "-ar", "16000", "-ac", "1",
         "-vn", str(tmp), "-y", "-loglevel", "error"],
        capture_output=True, timeout=300,
    )
    if result.returncode != 0 or not tmp.exists():
        raise RuntimeError(f"ffmpeg failed: {result.stderr.decode()[:200]}")
    return tmp


def convert_media(path: Path) -> str:
    """Transcribe audio/video with Whisper small + prepend mdls metadata."""
    sfx = path.suffix.lower()
    meta = _mdls_metadata(path)

    md = f"# Media: {path.name}\n\n"
    if meta:
        md += f"## File Metadata\n```\n{meta.strip()}\n```\n\n"

    # Attempt Whisper transcription
    try:
        model = _get_whisper()

        if sfx in _VIDEO_EXTS:
            audio_path = _extract_audio_track(path)
        else:
            audio_path = path

        result = model.transcribe(str(audio_path), fp16=False)
        text = result.get("text", "").strip()
        language = result.get("language", "unknown")

        if text:
            md += f"## Transcript\n**Detected language:** {language}\n\n{text}\n"

            # Per-segment timestamps if available
            segments = result.get("segments", [])
            if segments:
                md += "\n## Segments (with timestamps)\n"
                for seg in segments[:100]:  # cap at 100 segments
                    start = seg.get("start", 0)
                    end = seg.get("end", 0)
                    md += f"[{start:.1f}s → {end:.1f}s] {seg.get('text', '').strip()}\n"
        else:
            md += "## Transcript\n_(no speech detected)_\n"

    except FileNotFoundError as e:
        if "small.pt" in str(e):
            md += f"## Transcript\n_{e}_\n"
        else:
            md += "## Transcript\n_ffmpeg not found — install with `brew install ffmpeg` for video transcription._\n"
    except ImportError:
        md += "## Transcript\n_Whisper not installed in reader venv. Run `/reader --setup` to install._\n"
    except Exception as e:
        md += f"## Transcript\n_Transcription failed: {e}_\n"

    return md


# ---------------------------------------------------------------------------
# Group H+: Webex recordings and transcripts
# ---------------------------------------------------------------------------

def convert_webex_recording(path: Path) -> str:
    """
    Webex .mp4 recordings: transcribe with Whisper.
    Also look for a sidecar .vtt or .srt transcript next to the file.
    """
    # Check for sidecar transcript first (faster, no model needed)
    for ext in (".vtt", ".srt", ".txt"):
        sidecar = path.with_suffix(ext)
        if sidecar.exists():
            raw = sidecar.read_text(errors="replace")
            md = f"# Webex Recording: {path.name}\n\n"
            md += f"## Transcript (from {sidecar.name})\n\n"
            # Strip VTT/SRT timing lines for cleaner reading
            if ext in (".vtt", ".srt"):
                lines = []
                for line in raw.splitlines():
                    # Skip timing lines (00:00:01.000 --> 00:00:03.000) and numeric cue IDs
                    if re.match(r"^\d{2}:\d{2}|^WEBVTT|^\d+$|^-->", line.strip()):
                        continue
                    if line.strip():
                        lines.append(line.strip())
                md += "\n".join(lines)
            else:
                md += raw
            meta = _mdls_metadata(path)
            if meta:
                md += f"\n\n## Recording Metadata\n```\n{meta.strip()}\n```\n"
            return md

    # No sidecar — fall back to Whisper transcription
    return convert_media(path)


# ---------------------------------------------------------------------------
# Dispatch table
# ---------------------------------------------------------------------------
CONVERTERS: dict[str, object] = {
    # B: PDF
    ".pdf": convert_pdf,
    # C: Images
    ".png": convert_image, ".jpg": convert_image, ".jpeg": convert_image,
    ".gif": convert_image, ".tiff": convert_image, ".tif": convert_image,
    ".bmp": convert_image, ".webp": convert_image, ".ico": convert_image,
    ".heic": convert_heic, ".heif": convert_heic,
    # D: Office
    ".docx": convert_docx, ".xlsx": convert_xlsx, ".pptx": convert_pptx,
    ".doc": convert_legacy_office, ".ppt": convert_legacy_office,
    ".xls": convert_legacy_office,
    # E: Apple iWork
    ".pages": convert_pages, ".key": convert_keynote, ".numbers": convert_numbers,
    ".rtf": convert_rtf, ".rtfd": convert_rtf,
    # F: Archives
    ".zip": convert_archive, ".tar": convert_archive,
    ".gz": convert_archive, ".tgz": convert_archive,
    ".bz2": convert_archive, ".xz": convert_archive,
    ".7z": convert_archive, ".ipa": convert_archive,
    ".apk": convert_archive, ".jar": convert_archive,
    ".whl": convert_archive, ".egg": convert_archive,
    # G: Structured
    ".db": convert_sqlite, ".sqlite": convert_sqlite, ".sqlite3": convert_sqlite,
    ".ipynb": convert_ipynb, ".plist": convert_plist, ".epub": convert_epub,
    # G extra: Xcode / Apple
    ".xcodeproj": convert_xcodeproj, ".xcworkspace": convert_xcworkspace,
    ".mobileprovision": convert_mobileprovision, ".dsym": convert_dsym,
    # H: Media — Whisper transcription (small model) + mdls metadata
    # Video: sidecar .vtt/.srt checked first, then Whisper, then mdls
    ".mp4": convert_webex_recording, ".mov": convert_webex_recording,
    ".avi": convert_webex_recording, ".mkv": convert_webex_recording,
    ".m4v": convert_webex_recording, ".wmv": convert_webex_recording,
    # Audio: Whisper transcription directly
    ".mp3": convert_media, ".wav": convert_media, ".m4a": convert_media,
    ".aac": convert_media, ".flac": convert_media, ".ogg": convert_media,
    ".opus": convert_media, ".wma": convert_media,
    # H+: Webex proprietary format
    ".webex": convert_webex_recording,
}


def _convert_content(path: Path) -> str:
    sfx = path.suffix.lower()
    if sfx in PASSTHROUGH:
        return path.read_text(errors="replace")
    fn = CONVERTERS.get(sfx)
    if fn:
        return fn(path)
    return ""


def convert(file_path: str, output_dir: str | None = None) -> dict:
    path = Path(file_path).resolve()
    if not path.exists():
        return {"original_path": str(path), "converted_path": None,
                "was_converted": False, "converter_used": None,
                "error": f"File not found: {path}"}

    sfx = path.suffix.lower()

    # MCP-required formats — return a signal; Claude calls Bandicoot directly
    if sfx in MCP_REQUIRED:
        info = MCP_REQUIRED[sfx]
        return {
            "original_path": str(path),
            "converted_path": None,
            "was_converted": False,
            "converter_used": None,
            "requires_mcp": info["mcp"],
            "mcp_tool": info["tool"],
            "reader_mode": info["mode"],
            "error": None,
        }

    # Directory types (Xcode bundles)
    if path.is_dir():
        sfx = path.suffix.lower()
        fn = CONVERTERS.get(sfx)
        if fn:
            try:
                content = fn(path)
                out_dir = Path(output_dir) if output_dir else Path(tempfile.mkdtemp(prefix="reader-convert-"))
                out_dir.mkdir(parents=True, exist_ok=True)
                out_file = out_dir / (path.name + ".md")
                out_file.write_text(content)
                return {"original_path": str(path), "converted_path": str(out_file),
                        "was_converted": True, "converter_used": fn.__name__, "error": None}
            except Exception as e:
                return {"original_path": str(path), "converted_path": None,
                        "was_converted": False, "converter_used": None, "error": str(e)}
        return {"original_path": str(path), "converted_path": None,
                "was_converted": False, "converter_used": None,
                "error": f"Directory type not supported: {sfx}"}

    # Pass-through
    if sfx in PASSTHROUGH:
        return {"original_path": str(path), "converted_path": str(path),
                "was_converted": False, "converter_used": "passthrough", "error": None}

    fn = CONVERTERS.get(sfx)
    if fn is None:
        # Unknown extension — check if it's text
        try:
            path.read_text(errors="strict")
            return {"original_path": str(path), "converted_path": str(path),
                    "was_converted": False, "converter_used": "passthrough_unknown_text", "error": None}
        except Exception:
            return {"original_path": str(path), "converted_path": None,
                    "was_converted": False, "converter_used": None,
                    "error": f"Unsupported binary format: {sfx}"}

    try:
        content = fn(path)
        out_dir = Path(output_dir) if output_dir else Path(tempfile.mkdtemp(prefix="reader-convert-"))
        out_dir.mkdir(parents=True, exist_ok=True)
        # Use hash to avoid collisions
        h = hashlib.md5(str(path).encode()).hexdigest()[:8]
        out_file = out_dir / f"{path.stem}_{h}.md"
        out_file.write_text(content, encoding="utf-8")
        return {"original_path": str(path), "converted_path": str(out_file),
                "was_converted": True, "converter_used": fn.__name__, "error": None}
    except Exception as e:
        return {"original_path": str(path), "converted_path": None,
                "was_converted": False, "converter_used": None, "error": str(e)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Universal file converter for /reader skill")
    parser.add_argument("file", help="File to convert")
    parser.add_argument("--output-dir", help="Directory for converted output (default: /tmp/reader-convert-*)")
    args = parser.parse_args()
    result = convert(args.file, args.output_dir)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
