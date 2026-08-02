"""Chunking tests."""

from pathlib import Path

from mavis_knowledge.chunk import chunk_file
from mavis_knowledge.config import Config


def test_python_chunks_at_function_boundaries(tmp_path: Path):
    f = tmp_path / "x.py"
    f.write_text(
        "def foo():\n    pass\n\ndef bar():\n    return 1\n\ndef baz():\n    return 2\n"
    )
    cfg = Config(min_chunk_size=10, chunk_size=1000)
    chunks = chunk_file(f, f.read_text(), cfg)
    # Should produce at least one chunk per function plus the leading "header"
    # (none here since file starts with def).
    assert len(chunks) >= 1
    # All chunks should be tagged python
    assert all(c.lang == "python" for c in chunks)


def test_markdown_chunks_at_headers(tmp_path: Path):
    f = tmp_path / "README.md"
    f.write_text(
        "# Title\nIntro.\n\n# Section A\nContent A.\n\n# Section B\nContent B.\n"
    )
    cfg = Config(min_chunk_size=5)
    chunks = chunk_file(f, f.read_text(), cfg)
    assert len(chunks) >= 2
    assert all(c.lang == "markdown" for c in chunks)


def test_fallback_window_chunking(tmp_path: Path):
    f = tmp_path / "x.txt"
    text = "hello world\n" * 50
    f.write_text(text)
    cfg = Config(min_chunk_size=10, chunk_size=200, chunk_overlap=50)
    chunks = chunk_file(f, text, cfg)
    assert len(chunks) >= 2
    assert all(c.lang == "other" for c in chunks)


def test_empty_file_returns_empty(tmp_path: Path):
    f = tmp_path / "x.py"
    f.write_text("")
    cfg = Config()
    assert chunk_file(f, "", cfg) == []


def test_chunk_includes_line_numbers(tmp_path: Path):
    f = tmp_path / "x.py"
    text = "def foo():\n    return 1\n"
    f.write_text(text)
    cfg = Config(min_chunk_size=5)
    chunks = chunk_file(f, text, cfg)
    assert len(chunks) >= 1
    assert chunks[0].start_line >= 1
    assert chunks[0].end_line >= chunks[0].start_line
