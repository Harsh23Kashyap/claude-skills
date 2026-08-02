"""Register / pointer tests."""

from pathlib import Path

from mavis_knowledge.register import POINTER_MARKER, _ensure_pointer


def test_creates_agents_md_if_missing(tmp_path: Path):
    target = tmp_path / "AGENTS.md"
    action = _ensure_pointer(target)
    assert action == "created"
    assert target.exists()
    assert POINTER_MARKER in target.read_text()


def test_appends_to_existing_file(tmp_path: Path):
    target = tmp_path / "AGENTS.md"
    target.write_text("# Project notes\n\nExisting content here.\n")
    action = _ensure_pointer(target)
    assert action == "updated"
    text = target.read_text()
    assert "Existing content here." in text
    assert POINTER_MARKER in text


def test_updates_existing_pointer(tmp_path: Path):
    target = tmp_path / "AGENTS.md"
    target.write_text(f"# Notes\n\n{POINTER_MARKER}\nold block\n")
    action = _ensure_pointer(target)
    assert action == "updated"
    text = target.read_text()
    assert "old block" not in text
    assert POINTER_MARKER in text


def test_does_not_duplicate_pointer(tmp_path: Path):
    target = tmp_path / "AGENTS.md"
    _ensure_pointer(target)
    _ensure_pointer(target)
    text = target.read_text()
    assert text.count(POINTER_MARKER) == 1


def test_pointer_moves_to_top_when_existing_is_at_bottom(tmp_path: Path):
    """Re-running register should move the pointer to the top, not leave it
    at the bottom."""
    target = tmp_path / "HANDOFF.md"
    # Pre-populate with H1 + a long body, then append the pointer at the end
    body = "# Handoff\n\n"
    body += "\n\n".join(f"## Section {i}\n\nContent for section {i}.\n" for i in range(20))
    body += f"\n{POINTER_MARKER}\n## Knowledge graph (auto)\n\nOld content.\n"
    target.write_text(body)
    _ensure_pointer(target)
    text = target.read_text()
    # Pointer should be near the top, not at the bottom
    assert text.find(POINTER_MARKER) < 1000  # within first ~1000 chars
    # Marker should appear exactly once
    assert text.count(POINTER_MARKER) == 1


def test_pointer_appears_after_h1(tmp_path: Path):
    target = tmp_path / "AGENTS.md"
    target.write_text("# H1 title\n\n> blockquote\n\nExisting content.\n")
    _ensure_pointer(target)
    text = target.read_text()
    # Pointer should come after the H1 but before the existing content
    h1_idx = text.find("# H1 title")
    pointer_idx = text.find(POINTER_MARKER)
    content_idx = text.find("Existing content.")
    assert h1_idx < pointer_idx < content_idx
