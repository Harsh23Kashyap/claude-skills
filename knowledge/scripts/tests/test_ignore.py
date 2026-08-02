"""Ignore matching tests."""

import pytest
from pathlib import Path

from mavis_knowledge.ignore import IgnoreMatcher, list_patterns


def test_builtin_default_ignores_git(tmp_path: Path):
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("x")
    m = IgnoreMatcher(tmp_path)
    assert m.is_ignored(tmp_path / ".git" / "config")


def test_builtin_default_ignores_node_modules(tmp_path: Path):
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "lodash.js").write_text("x")
    m = IgnoreMatcher(tmp_path)
    assert m.is_ignored(tmp_path / "node_modules" / "lodash.js")


def test_builtin_default_ignores_pycache(tmp_path: Path):
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "foo.pyc").touch()
    m = IgnoreMatcher(tmp_path)
    assert m.is_ignored(tmp_path / "__pycache__" / "foo.pyc")


def test_keeps_normal_files(tmp_path: Path):
    (tmp_path / "src").mkdir()
    f = tmp_path / "src" / "main.py"
    f.write_text("print('hi')")
    m = IgnoreMatcher(tmp_path)
    assert not m.is_ignored(f)


def test_ignore_txt_added_pattern(tmp_path: Path):
    from mavis_knowledge.storage import ignore_path

    p = ignore_path(tmp_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("**/vendor/**\n")
    (tmp_path / "vendor").mkdir()
    (tmp_path / "vendor" / "lib.py").write_text("x")
    m = IgnoreMatcher(tmp_path)
    assert m.is_ignored(tmp_path / "vendor" / "lib.py")


def test_gitignore_respected(tmp_path: Path):
    (tmp_path / ".gitignore").write_text("build/\n")
    (tmp_path / "build").mkdir()
    (tmp_path / "build" / "out.bin").write_text("x")
    m = IgnoreMatcher(tmp_path)
    assert m.is_ignored(tmp_path / "build" / "out.bin")


def test_extra_patterns(tmp_path: Path):
    f = tmp_path / "secret.env"
    f.write_text("KEY=val")
    m = IgnoreMatcher(tmp_path, extra=("*.env",))
    assert m.is_ignored(f)


def test_list_patterns_returns_three_sources(tmp_path: Path):
    from mavis_knowledge.storage import ignore_path

    ignore_path(tmp_path).parent.mkdir(parents=True, exist_ok=True)
    ignore_path(tmp_path).write_text("custom_pattern\n")
    (tmp_path / ".gitignore").write_text("foo\n")
    sources = list_patterns(tmp_path)
    assert "builtin" in sources
    assert "gitignore" in sources
    assert "ignore_txt" in sources
    assert "custom_pattern" in sources["ignore_txt"]
    assert "foo" in sources["gitignore"]


def test_comments_and_blanks_stripped(tmp_path: Path):
    (tmp_path / ".gitignore").write_text("\n# comment\n\n*.log\n")
    (tmp_path / "debug.log").write_text("x")
    m = IgnoreMatcher(tmp_path)
    assert m.is_ignored(tmp_path / "debug.log")
    # And a non-ignored file is still not ignored
    (tmp_path / "keep.txt").write_text("ok")
    assert not m.is_ignored(tmp_path / "keep.txt")
