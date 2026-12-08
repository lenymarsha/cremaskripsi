import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

# Ensure root directory is first in sys.path so root modules take precedence
for p in [str(ROOT_DIR / "core"), str(ROOT_DIR / "etl_pipeline"), str(ROOT_DIR)]:
    if p in sys.path:
        sys.path.remove(p)
    sys.path.insert(0, p)

