"""Scanner tests."""

from pathlib import Path

from mavis_knowledge.scanner import count, scan


def test_scan_returns_python_files(tmp_path: Path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hi')")
    (tmp_path / "src" / "lib.rs").write_text("fn main() {}")
    files = scan(tmp_path)
    rels = {f.rel_path for f in files}
    assert "src/main.py" in rels
    assert "src/lib.rs" in rels


def test_scan_skips_git_dir(tmp_path: Path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "HEAD").write_text("ref: refs/heads/main")
    (tmp_path / "main.py").write_text("x")
    files = scan(tmp_path)
    rels = {f.rel_path for f in files}
    assert "main.py" in rels
    assert not any(".git" in r for r in rels)


def test_scan_skips_oversize(tmp_path: Path):
    (tmp_path / "huge.bin").write_bytes(b"x" * 600_000)
    (tmp_path / "small.py").write_text("x")
    files = scan(tmp_path, max_size_kb=500)
    rels = {f.rel_path for f in files}
    assert "small.py" in rels
    assert "huge.bin" not in rels


def test_scan_returns_metadata(tmp_path: Path):
    f = tmp_path / "x.py"
    f.write_text("hello")
    info = scan(tmp_path)[0]
    assert info.size == 5
    assert info.mtime > 0
    assert info.rel_path == "x.py"


def test_count_helper(tmp_path: Path):
    (tmp_path / "a.py").write_text("x")
    (tmp_path / "b.py").write_text("y")
    assert count(tmp_path) == 2


def test_scan_empty_workspace(tmp_path: Path):
    assert scan(tmp_path) == []
