"""Repo map generator tests."""

from pathlib import Path

from mavis_knowledge.map import _language, _top_dirs, generate


def test_language_detection():
    assert _language(Path("foo.py")) == "python"
    assert _language(Path("foo.rs")) == "rust"
    assert _language(Path("foo.ts")) == "typescript"
    assert _language(Path("foo.md")) == "markdown"
    assert _language(Path("foo.unknown")) == "other"


def test_top_dirs_groups_by_first_part(tmp_path: Path):
    from mavis_knowledge.scanner import FileInfo

    files = [
        FileInfo(tmp_path / "src" / "a.py", "src/a.py", 10, 0.0),
        FileInfo(tmp_path / "src" / "b.py", "src/b.py", 20, 0.0),
        FileInfo(tmp_path / "tests" / "t.py", "tests/t.py", 5, 0.0),
        FileInfo(tmp_path / "README.md", "README.md", 1, 0.0),
    ]
    dirs = _top_dirs(files)
    # src has 2, tests has 1, (root) has 1
    assert dirs[0] == ("src", 2, 30)
    assert ("tests", 1, 5) in dirs
    assert ("(root)", 1, 1) in dirs


def test_generate_empty_workspace(tmp_path: Path):
    md = generate(tmp_path)
    assert "Repo map" in md
    assert "(empty workspace)" in md


def test_generate_includes_languages(tmp_path: Path):
    (tmp_path / "a.py").write_text("x = 1\ny = 2\n")
    (tmp_path / "b.py").write_text("x = 1\n")
    (tmp_path / "c.rs").write_text("fn main() {}\n")
    md = generate(tmp_path)
    assert "python" in md
    assert "rust" in md
    assert "Total lines" in md


def test_generate_shows_largest_files(tmp_path: Path):
    (tmp_path / "small.py").write_text("x = 1\n")
    (tmp_path / "big.py").write_text("x = 1\n" * 100)
    md = generate(tmp_path)
    assert "big.py" in md
    assert "small.py" in md
