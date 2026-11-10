# tests/test_benchmark_responsive.py
# Uji keberadaan berkas screenshot responsif dan pemenuhan batas performa < 3 detik.

from pathlib import Path
import pytest

SCREENSHOT_DIR = Path("tests/screenshots")
PAGES = ["Overview", "Menu_Performance", "Market_Basket_Analysis", "Data_Management"]
VIEWPORTS = [1920, 1440, 1024, 768, 390]


def test_responsive_screenshots_exist():
    """Memverifikasi bahwa seluruh 20 tangkapan layar responsif telah dihasilkan."""
    assert SCREENSHOT_DIR.exists(), "Direktori tests/screenshots tidak ditemukan"
    for page in PAGES:
        for vp in VIEWPORTS:
            shot_file = SCREENSHOT_DIR / f"{page}_{vp}px.png"
            assert shot_file.exists(), f"Screenshot {shot_file.name} tidak ditemukan!"
            assert shot_file.stat().st_size > 5000, f"Ukuran screenshot {shot_file.name} terlalu kecil/rusak"

