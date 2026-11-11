# tests/test_apptest_pages.py
# Uji otomatis rendering seluruh halaman dashboard menggunakan Streamlit AppTest.

from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

BASE_DIR = Path(__file__).resolve().parent.parent

@pytest.mark.parametrize("page_file", [
    "pages/overview.py",
    "pages/menu_performance.py",
    "pages/market_basket_analysis.py",
    "pages/data_management.py"
])
def test_each_page_renders_without_exception(page_file):
    """Memverifikasi bahwa setiap halaman dirender tanpa exception tak tertangani."""
    abs_path = str(BASE_DIR / page_file)
    at = AppTest.from_file(abs_path, default_timeout=30)
    at.run()
    assert len(at.exception) == 0, f"Exception ditemukan pada {page_file}: {at.exception}"


def test_main_app_navigation():
    """Memverifikasi entry point app.py dan navigasi default Overview."""
    abs_path = str(BASE_DIR / "app.py")
    at = AppTest.from_file(abs_path, default_timeout=30)
    at.run()
    assert len(at.exception) == 0, f"Exception ditemukan pada app.py: {at.exception}"


def test_filter_presets_and_date_change():
    """Memverifikasi seluruh preset filter (Bulan Lalu, Bulan Ini, 7H, 30H, Semua) dan date picker berjalan tanpa KeyError."""
    abs_path = str(BASE_DIR / "pages/overview.py")
    at = AppTest.from_file(abs_path, default_timeout=30)
    at.run()
    assert len(at.exception) == 0

    pills = at.pills(key="w_preset_overview")
    for preset_val in ["30H", "7H", "Bulan Ini", "Bulan Lalu", "Semua"]:
        pills.set_value(preset_val).run()
        assert len(at.exception) == 0, f"Exception saat memilih preset {preset_val}: {at.exception}"

    # Verifikasi preset Bulan Lalu secara spesifik
    pills.set_value("Bulan Lalu").run()
    assert len(at.exception) == 0
    assert at.session_state["filter_preset"] == "Bulan Lalu"
    assert at.session_state["filter_start_date"] <= at.session_state["filter_end_date"]


def test_custom_date_filter_no_exception():
    """Memverifikasi bahwa saat pengguna memilih tanggal kustom ('Kustom'), st.pills tidak error StreamlitAPIException."""
    import datetime as dt
    abs_path = str(BASE_DIR / "pages/overview.py")
    at = AppTest.from_file(abs_path, default_timeout=30)
    at.run()
    assert len(at.exception) == 0

    # Simulasikan pemilihan periode Rentang Kustom
    custom_start = dt.date(2026, 1, 1)
    custom_end = dt.date(2026, 3, 31)
    sel_period = at.selectbox(key="w_sel_period_overview")
    sel_period.select("Rentang Kustom...").run()
    assert len(at.exception) == 0

    date_input = at.date_input(key="w_custom_date_overview")
    date_input.set_value((custom_start, custom_end)).run()
    assert len(at.exception) == 0
    assert at.session_state["filter_preset"] == "Kustom"
    assert at.session_state["filter_start_date"] == custom_start
    assert at.session_state["filter_end_date"] == custom_end
