# dashboard/app.py
# Kompatibilitas mundur: meneruskan eksekusi ke entry point utama root (app.py).

import runpy
from pathlib import Path

root_app = Path(__file__).resolve().parent.parent / "app.py"
runpy.run_path(str(root_app), run_name="__main__")
