"""Shared fixtures and a simple discovery helper."""
import sys
from pathlib import Path

# Make `src/` importable without a full install (handy for `pytest tests/`).
SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
