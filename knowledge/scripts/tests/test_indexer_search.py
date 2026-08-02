"""End-to-end indexer + search tests. Skipped if sentence-transformers isn't
installed (so dev install without [all] still passes)."""

import pytest

torch = pytest.importorskip("torch")
st = pytest.importorskip("sentence_transformers")

from pathlib import Path

from mavis_knowledge import indexer
from mavis_knowledge.config import Config
from mavis_knowledge.search import search


def _make_repo(tmp_path: Path) -> Path:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "auth.py").write_text(
        "def login(username, password):\n"
        "    \"\"\"Authenticate a user by username and password.\"\"\"\n"
        "    return True\n"
    )
    (tmp_path / "src" / "payments.py").write_text(
        "def process_payment(amount, card):\n"
        "    \"\"\"Process a credit card payment.\"\"\"\n"
        "    return True\n"
    )
    return tmp_path


def test_index_and_search_round_trip(tmp_path: Path):
    repo = _make_repo(tmp_path)
    stats = indexer.run_index(repo, full=True)
    assert stats["files"] == 2
    assert stats["chunks"] >= 2

    hits = search(repo, "authenticate a user", top_k=3)
    assert len(hits) >= 1
    assert "auth.py" in hits[0].file
    assert hits[0].start_line >= 1


def test_search_keyword_fallback(tmp_path: Path):
    """Even if vector search is empty, FTS should find keyword matches."""
    repo = _make_repo(tmp_path)
    indexer.run_index(repo, full=True)
    hits = search(repo, "process_payment", top_k=3)
    assert len(hits) >= 1
    assert "payments.py" in hits[0].file


def test_refresh_is_idempotent(tmp_path: Path):
    repo = _make_repo(tmp_path)
    indexer.run_index(repo, full=True)
    stats1 = indexer.run_index(repo, full=False)
    # No file changed, so 0 files to reindex
    assert stats1["files"] == 0 or stats1["chunks"] == 0
