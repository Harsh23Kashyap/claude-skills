"""Config load/save tests."""

import json
from pathlib import Path

from mavis_knowledge import config


def test_load_missing_returns_defaults(tmp_path: Path):
    cfg = config.load(tmp_path)
    assert cfg.embedding_model == "all-MiniLM-L6-v2"
    assert cfg.chunk_size == 1000
    assert cfg.embedding_dim == 384


def test_save_and_reload(tmp_path: Path):
    cfg = config.Config(embedding_model="bge-small", chunk_size=500)
    config.save(tmp_path, cfg)
    loaded = config.load(tmp_path)
    assert loaded.embedding_model == "bge-small"
    assert loaded.chunk_size == 500
    # Defaults preserved
    assert loaded.embedding_dim == 384


def test_load_invalid_json_returns_defaults(tmp_path: Path):
    p = config.config_path(tmp_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{ not valid json")
    cfg = config.load(tmp_path)
    assert cfg.embedding_model == "all-MiniLM-L6-v2"


def test_load_partial_config_fills_defaults(tmp_path: Path):
    p = config.config_path(tmp_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"chunk_size": 250}))
    cfg = config.load(tmp_path)
    assert cfg.chunk_size == 250
    # Other fields default
    assert cfg.embedding_model == "all-MiniLM-L6-v2"


def test_config_dataclass_round_trips(tmp_path: Path):
    cfg = config.Config()
    config.save(tmp_path, cfg)
    raw = json.loads(config.config_path(tmp_path).read_text())
    assert raw["version"] == 1
    assert "default_glob" in raw
