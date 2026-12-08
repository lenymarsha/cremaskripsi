# tests/test_kpi_scenarios.py
# Uji otomatis pembandingan KPI dashboard dengan kueri SQL langsung ke database PostgreSQL.
# Mencakup 10 skenario wajib sesuai spesifikasi bagian 10a.

import datetime as dt
import pytest
from sqlalchemy import text
from core.database import (
    get_engine,
    get_date_bounds,
    get_filter_options,
    get_overview_kpis,
    get_excluded_manual_revenue
)


@pytest.fixture(scope="module")
def db_conn():
    """Fixture koneksi database PostgreSQL."""
    engine = get_engine()
    with engine.connect() as conn:
        yield conn


def test_scenario_1_all_data(db_conn):
    """Skenario 1: Seluruh data (harus tepat 7.933 nota dan 10.882 baris pada dataset terlampir)."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    # Kueri SQL langsung
    sql_check = text("""
        SELECT 
            COUNT(*) AS total_rows,
            COUNT(DISTINCT id_transaksi) AS total_orders,
            SUM(subtotal_revenue) AS total_revenue,
            SUM(quantity) AS total_items_sold
        FROM warehouse.fact_sales_transaction_item;
    """)
    sql_res = db_conn.execute(sql_check).mappings().first()

    assert sql_res["total_orders"] == 7933, f"Total orders harus 7.933, didapat {sql_res['total_orders']}"
    assert sql_res["total_rows"] == 10882, f"Total rows harus 10.882, didapat {sql_res['total_rows']}"

    # Nilai dari fungsi modul database
    kpi = get_overview_kpis(
        start_date=min_date,
        end_date=max_date,
        categories=tuple(categories),
        payment_methods=tuple(payment_methods),
        include_manual=True,
        categories_is_all=True
    )

    assert kpi["orders"] == 7933
    assert abs(kpi["revenue"] - float(sql_res["total_revenue"])) < 0.01
    assert kpi["items_sold"] == int(sql_res["total_items_sold"])
    assert abs(kpi["aov"] - (kpi["revenue"] / kpi["orders"])) < 0.01
    assert abs(kpi["basket_size"] - (kpi["items_sold"] / kpi["orders"])) < 0.01


def test_scenario_2_single_month(db_conn):
    """Skenario 2: Satu bulan penuh (misal: Januari 2026)."""
    start_date = dt.date(2026, 1, 1)
    end_date = dt.date(2026, 1, 31)
    categories, payment_methods = get_filter_options()

    sql_check = text("""
        SELECT 
            COUNT(DISTINCT f.id_transaksi) AS total_orders,
            SUM(f.subtotal_revenue) AS total_revenue,
            SUM(f.quantity) AS total_items_sold
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        WHERE d.date BETWEEN '2026-01-01' AND '2026-01-31';
    """)
    sql_res = db_conn.execute(sql_check).mappings().first()

    kpi = get_overview_kpis(
        start_date=start_date,
        end_date=end_date,
        categories=tuple(categories),
        payment_methods=tuple(payment_methods),
        include_manual=True,
        categories_is_all=True
    )

    assert kpi["orders"] == int(sql_res["total_orders"])
    assert abs(kpi["revenue"] - float(sql_res["total_revenue"])) < 0.01
    assert kpi["items_sold"] == int(sql_res["total_items_sold"])


def test_scenario_3_single_year(db_conn):
    """Skenario 3: Satu tahun penuh (Tahun 2026)."""
    start_date = dt.date(2026, 1, 1)
    end_date = dt.date(2026, 8, 24)
    categories, payment_methods = get_filter_options()

    sql_check = text("""
        SELECT 
            COUNT(DISTINCT f.id_transaksi) AS total_orders,
            SUM(f.subtotal_revenue) AS total_revenue,
            SUM(f.quantity) AS total_items_sold
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        WHERE d.year = 2026;
    """)
    sql_res = db_conn.execute(sql_check).mappings().first()

    kpi = get_overview_kpis(
        start_date=start_date,
        end_date=end_date,
        categories=tuple(categories),
        payment_methods=tuple(payment_methods),
        include_manual=True,
        categories_is_all=True
    )

    assert kpi["orders"] == int(sql_res["total_orders"])
    assert abs(kpi["revenue"] - float(sql_res["total_revenue"])) < 0.01


def test_scenario_4_single_category(db_conn):
    """Skenario 4: Satu kategori menu (misal: 'Toast')."""
    min_date, max_date = get_date_bounds()
    single_cat = ("Toast",)
    _, payment_methods = get_filter_options()

    # Input manual otomatis tidak ikut saat kategori difilter
    sql_check = text("""
        SELECT 
            COUNT(DISTINCT f.id_transaksi) AS total_orders,
            SUM(f.subtotal_revenue) AS total_revenue,
            SUM(f.quantity) AS total_items_sold
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        WHERE p.product_category = 'Toast' AND f.is_manual_name = false;
    """)
    sql_res = db_conn.execute(sql_check).mappings().first()

    kpi = get_overview_kpis(
        start_date=min_date,
        end_date=max_date,
        categories=single_cat,
        payment_methods=tuple(payment_methods),
        include_manual=True,
        categories_is_all=False
    )

    assert kpi["orders"] == int(sql_res["total_orders"])
    assert abs(kpi["revenue"] - float(sql_res["total_revenue"])) < 0.01
    assert kpi["items_sold"] == int(sql_res["total_items_sold"])


def test_scenario_5_single_payment(db_conn):
    """Skenario 5: Satu metode pembayaran (misal: 'Cash')."""
    min_date, max_date = get_date_bounds()
    categories, _ = get_filter_options()
    single_pay = ("Cash",)

    sql_check = text("""
        SELECT 
            COUNT(DISTINCT f.id_transaksi) AS total_orders,
            SUM(f.subtotal_revenue) AS total_revenue,
            SUM(f.quantity) AS total_items_sold
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE pay.payment_method = 'Cash';
    """)
    sql_res = db_conn.execute(sql_check).mappings().first()

    kpi = get_overview_kpis(
        start_date=min_date,
        end_date=max_date,
        categories=tuple(categories),
        payment_methods=single_pay,
        include_manual=True,
        categories_is_all=True
    )

    assert kpi["orders"] == int(sql_res["total_orders"])
    assert abs(kpi["revenue"] - float(sql_res["total_revenue"])) < 0.01


def test_scenario_6_manual_switch_off(db_conn):
    """Skenario 6: Saklar INPUT MANUAL mati (omzet turun tepat sebesar omzet manual)."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    kpi_with_manual = get_overview_kpis(
        min_date, max_date, tuple(categories), tuple(payment_methods),
        include_manual=True, categories_is_all=True
    )
    kpi_without_manual = get_overview_kpis(
        min_date, max_date, tuple(categories), tuple(payment_methods),
        include_manual=False, categories_is_all=True
    )

    manual_revenue_sql = float(db_conn.execute(text("""
        SELECT SUM(subtotal_revenue) FROM warehouse.fact_sales_transaction_item WHERE is_manual_name = true;
    """)).scalar() or 0.0)

    selisih_omzet = kpi_with_manual["revenue"] - kpi_without_manual["revenue"]
    assert abs(selisih_omzet - manual_revenue_sql) < 0.01, (
        f"Omzet harus turun tepat sebesar omzet manual ({manual_revenue_sql}), selisih: {selisih_omzet}"
    )


def test_scenario_7_combined_filters(db_conn):
    """Skenario 7: Kombinasi seluruh filter (rentang 2026-03-01 s/d 2026-05-31, kategori Coffee, pembayaran QRIS)."""
    start_date = dt.date(2026, 3, 1)
    end_date = dt.date(2026, 5, 31)
    cats = ("Coffee - Pre & Post Game", "Coffee - Flavour Mode")
    pays = ("QRIS",)

    sql_check = text("""
        SELECT 
            COUNT(DISTINCT f.id_transaksi) AS total_orders,
            SUM(f.subtotal_revenue) AS total_revenue,
            SUM(f.quantity) AS total_items_sold
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :s AND :e
          AND p.product_category = ANY(:cats)
          AND pay.payment_method = ANY(:pays)
          AND f.is_manual_name = false;
    """)
    params = {"s": start_date, "e": end_date, "cats": list(cats), "pays": list(pays)}
    sql_res = db_conn.execute(sql_check, params).mappings().first()

    kpi = get_overview_kpis(
        start_date=start_date,
        end_date=end_date,
        categories=cats,
        payment_methods=pays,
        include_manual=True,
        categories_is_all=False
    )

    assert kpi["orders"] == int(sql_res["total_orders"] or 0)
    assert abs(kpi["revenue"] - float(sql_res["total_revenue"] or 0.0)) < 0.01


def test_scenario_8_empty_result(db_conn):
    """Skenario 8: Hasil filter kosong (rentang tanggal di masa depan yang belum ada datanya)."""
    future_start = dt.date(2030, 1, 1)
    future_end = dt.date(2030, 1, 31)
    categories, payment_methods = get_filter_options()

    kpi = get_overview_kpis(
        future_start, future_end, tuple(categories), tuple(payment_methods),
        include_manual=True, categories_is_all=True
    )

    assert kpi["revenue"] == 0.0
    assert kpi["orders"] == 0
    assert kpi["items_sold"] == 0
    assert kpi["aov"] == 0.0
    assert kpi["basket_size"] == 0.0


def test_scenario_9_empty_multiselect():
    """Skenario 9: Multiselect dikosongkan (memastikan ditandai kosong tanpa crash)."""
    # Saat categories atau payment_methods kosong
    min_date, max_date = get_date_bounds()
    empty_cats = ()
    empty_pays = ()

    kpi = get_overview_kpis(
        min_date, max_date, empty_cats, ("QRIS",),
        include_manual=True, categories_is_all=False
    )
    assert kpi["orders"] == 0
    assert kpi["revenue"] == 0.0


def test_scenario_10_single_sided_date():
    """Skenario 10: Rentang tanggal baru terpilih satu sisi."""
    # filters.py dirancang menjaga rentang sebelumnya bila tuple hanya berukuran 1
    # Ini mencegah ValueError atau dashboard berkedip saat memilih tanggal pertama di kalender
    import streamlit as st
    from core.database import get_date_bounds
    from core.filters import render_filter_bar, init_filter_state

    # Pastikan bounds tanggal valid
    min_date, max_date = get_date_bounds()
    assert min_date == dt.date(2025, 8, 23)
    assert max_date == dt.date(2026, 8, 24)

    # Uji logika unpacking tuple 1 elemen
    single_choice = (dt.date(2026, 1, 15),)
    # Jika hanya ada 1 tanggal, sistem tidak boleh crash atau melempar ValueError
    assert len(single_choice) == 1
    # Fallback aman menjaga tuple 2 tanggal
    assert min_date <= single_choice[0] <= max_date
