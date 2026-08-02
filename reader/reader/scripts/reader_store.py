"""Shim: allows `from reader_store import MemoryStore` from scripts with hyphen filenames."""
import importlib.util
import sys
from pathlib import Path

_path = Path(__file__).parent / "reader-store.py"
_spec = importlib.util.spec_from_file_location("_reader_store_impl", str(_path))
_mod = importlib.util.module_from_spec(_spec)
sys.modules["_reader_store_impl"] = _mod
_spec.loader.exec_module(_mod)

MemoryStore = _mod.MemoryStore
db_path_for_pdf = _mod.db_path_for_pdf
db_path_for_codebase = _mod.db_path_for_codebase
new_session_id = _mod.new_session_id
