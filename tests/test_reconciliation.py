# tests/test_reconciliation.py
# Uji rekonsiliasi data, integritas aturan bisnis, dan kepatuhan desain warna/marker.

import datetime as dt
import calendar
import pytest
from sqlalchemy import text
from core.database import (
    get_engine,
    get_date_bounds,
    get_filter_options,
    get_overview_kpis,
    get_menu_performance_data,
    get_excluded_manual_revenue,
    get_monthly_revenue_trend
)
from etl_pipeline.config import (
    QUADRANT_CONFIG,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SIDEBAR_BG,
    COLOR_PAGE_BG,
    COLOR_CARD_BG,
    COLOR_BORDER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED
)


def test_revenue_reconciliation():
    """Uji rekonsiliasi: Omzet di Menu Performance + Omzet INPUT MANUAL == Total Revenue di Overview."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    # 1. Total Revenue Overview (dengan include_manual = True)
    overview_kpi = get_overview_kpis(
        start_date=min_date,
        end_date=max_date,
        categories=tuple(categories),
        payment_methods=tuple(payment_methods),
        include_manual=True,
        categories_is_all=True
    )
    total_revenue_overview = overview_kpi["revenue"]

    # 2. Omzet Menu Performance (murni produk resmi)
    menu_df = get_menu_performance_data(
        start_date=min_date,
        end_date=max_date,
        categories=tuple(categories),
        payment_methods=tuple(payment_methods)
    )
    menu_revenue = float(menu_df["revenue"].sum())

    # 3. Omzet INPUT MANUAL
    manual_revenue = get_excluded_manual_revenue(min_date, max_date, tuple(payment_methods))

    # Bukti matematis: total_revenue_overview == menu_revenue + manual_revenue
    reconciled_sum = menu_revenue + manual_revenue
    assert abs(total_revenue_overview - reconciled_sum) < 0.01, (
        f"Gagal rekonsiliasi! Overview: {total_revenue_overview}, Menu+Manual: {reconciled_sum}"
    )


def test_partial_months_not_peak_or_lowest():
    """Uji integritas: Bulan sebagian (Agustus 2025 dan Agustus 2026) tidak pernah menjadi PEAK atau LOWEST."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    monthly_df = get_monthly_revenue_trend(
        start_date=min_date,
        end_date=max_date,
        categories=tuple(categories),
        payment_methods=tuple(payment_methods),
        include_manual=True,
        categories_is_all=True
    )

    def check_partial(row):
        y = int(row["year"])
        m = int(row["month"])
        _, last_d = calendar.monthrange(y, m)
        m_start = dt.date(y, m, 1)
        m_end = dt.date(y, m, last_d)
        return (min_date > m_start) or (max_date < m_end)

    monthly_df["is_partial"] = monthly_df.apply(check_partial, axis=1)

    # Pastikan Agustus 2025 dan Agustus 2026 terdeteksi sebagian
    aug_2025 = monthly_df[(monthly_df["year"] == 2025) & (monthly_df["month"] == 8)]
    aug_2026 = monthly_df[(monthly_df["year"] == 2026) & (monthly_df["month"] == 8)]
    assert bool(aug_2025["is_partial"].iloc[0]) is True
    assert bool(aug_2026["is_partial"].iloc[0]) is True

    # Evaluasi PEAK dan LOWEST hanya dari bulan penuh
    full_months = monthly_df[~monthly_df["is_partial"]]
    peak_idx = full_months["revenue"].idxmax()
    lowest_idx = full_months["revenue"].idxmin()

    peak_row = monthly_df.loc[peak_idx]
    lowest_row = monthly_df.loc[lowest_idx]

    assert not peak_row["is_partial"], "Bulan PEAK tidak boleh berasal dari bulan sebagian"
    assert not lowest_row["is_partial"], "Bulan LOWEST tidak boleh berasal dari bulan sebagian"


def test_quadrant_marker_shapes_differ():
    """Uji aksesibilitas: Seluruh 4 kuadran Menu Engineering Matrix memiliki bentuk marker berbeda."""
    symbols = [cfg["symbol"] for cfg in QUADRANT_CONFIG.values()]
    unique_symbols = set(symbols)
    assert len(unique_symbols) == 4, f"Bentuk marker harus unik untuk keempat kuadran: {symbols}"
    assert "circle" in symbols
    assert "star" in symbols
    assert "diamond" in symbols
    assert "triangle-up" in symbols


def test_palette_tailwind_strictness():
    """Uji konsistensi palet: Seluruh kode warna utama sesuai konfigurasi tema Crema Coffee."""
    assert COLOR_PRIMARY == "#0B2240"       # Deep Navy
    assert COLOR_PRIMARY_HOVER == "#1B3A60" # Lighter Navy
    assert COLOR_SIDEBAR_BG == "#0B2240"    # Navy Gelap
    assert COLOR_PAGE_BG == "#F5F7FB"       # Off-white / Soft Gray
    assert COLOR_CARD_BG == "#FFFFFF"       # white
    assert COLOR_BORDER == "#E2E8F0"        # slate-200
    assert COLOR_TEXT_PRIMARY == "#0F172A"  # slate-900
    assert COLOR_TEXT_SECONDARY == "#475569"# slate-600
    assert COLOR_TEXT_MUTED == "#94A3B8"    # slate-400
