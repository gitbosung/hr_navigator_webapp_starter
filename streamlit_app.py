"""Default entry when running `streamlit run` with no script path (Streamlit looks for streamlit_app.py)."""

from __future__ import annotations

import runpy
from pathlib import Path

_root = Path(__file__).resolve().parent
runpy.run_path(str(_root / "app.py"), run_name="__main__")
