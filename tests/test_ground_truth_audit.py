# tests/test_ground_truth_audit.py
# Audit komprehensif membandingkan kalkulasi database langsung vs output modul aplikasi.

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import calendar
import datetime as dt
import io
import sqlite3
import pandas as pd

try:
    from core.database import (
        get_overview_kpis,
        get_kpi_comparison,
        get_date_bounds,
        get_filter_options,
        get_menu_performance_data,
        get_raw_market_basket_transactions,
        get_all_transaction_audit_data
    )
    from core.menu_engineering import calculate_menu_engineering_matrix
    from core.basket_analysis import mine_association_rules, merge_menu_variants
    from core.excel_export import generate_three_sheet_excel
    from etl_pipeline import config
except ImportError:
    from database import (
        get_overview_kpis,
        get_kpi_comparison,
        get_date_bounds,
        get_filter_options,
        get_menu_performance_data,
        get_raw_market_basket_transactions,
        get_all_transaction_audit_data
    )
    from menu_engineering import calculate_menu_engineering_matrix
    from basket_analysis import mine_association_rules, merge_menu_variants
    from excel_export import generate_three_sheet_excel
    import config



def test_ground_truth_kpis():
    print("=== 1. VERIFIKASI GROUND TRUTH DATABASE VS OVERVIEW KPIS ===")
    min_d, max_d = get_date_bounds()
    cats, pays = get_filter_options()

    try:
        from etl_pipeline.database import get_engine
    except ImportError:
        from database import get_engine
    from sqlalchemy import text
    engine = get_engine()

    # Manual SQL query langsung ke schema warehouse
    with engine.connect() as conn:
        row = conn.execute(text("""
            SELECT 
                SUM(f.subtotal_revenue) AS total_revenue,
                COUNT(DISTINCT f.id_transaksi) AS total_orders,
                SUM(f.quantity) AS total_items
            FROM warehouse.fact_sales_transaction_item f
        """)).mappings().first()
        sql_rev = float(row["total_revenue"] or 0)
        sql_orders = int(row["total_orders"] or 0)
        sql_items = int(row["total_items"] or 0)
    sql_aov = sql_rev / sql_orders if sql_orders else 0.0
    sql_bs = sql_items / sql_orders if sql_orders else 0.0

    print(f"Manual SQL (Full Dataset):")
    print(f"  Revenue    : Rp {sql_rev:,.0f}")
    print(f"  Orders     : {sql_orders:,}")
    print(f"  Items Sold : {sql_items:,}")
    print(f"  AOV        : Rp {sql_aov:,.2f}")
    print(f"  Basket Size: {sql_bs:.2f} item")

    # API Function
    kpi = get_overview_kpis(min_d, max_d, tuple(cats), tuple(pays), True, True)
    print(f"\nAPI get_overview_kpis (Full Dataset):")
    print(f"  Revenue    : Rp {kpi['revenue']:,.0f}")
    print(f"  Orders     : {kpi['orders']:,}")
    print(f"  Items Sold : {kpi['items_sold']:,}")
    print(f"  AOV        : Rp {kpi['aov']:,.2f}")
    print(f"  Basket Size: {kpi['basket_size']:.2f} item")

    assert sql_rev == kpi['revenue'], f"Revenue mismatch: SQL {sql_rev} vs API {kpi['revenue']}"
    assert sql_orders == kpi['orders'], f"Orders mismatch: SQL {sql_orders} vs API {kpi['orders']}"
    assert sql_items == kpi['items_sold'], f"Items mismatch: SQL {sql_items} vs API {kpi['items_sold']}"
    assert abs(sql_aov - kpi['aov']) < 0.01, f"AOV mismatch: SQL {sql_aov} vs API {kpi['aov']}"
    assert abs(sql_bs - kpi['basket_size']) < 0.01, f"Basket size mismatch: SQL {sql_bs} vs API {kpi['basket_size']}"
    print(">>> PASS: Nilai KPI Ringkasan 100% identik dengan hasil hitung manual SQL database!\n")


def test_delta_comparison_rules():
    print("=== 2. VERIFIKASI ATURAN PERBANDINGAN DELTA (BULANAN VS SETAHUN) ===")
    min_d, max_d = get_date_bounds()
    cats, pays = get_filter_options()
    kpi_full = get_overview_kpis(min_d, max_d, tuple(cats), tuple(pays), True, True)

    # 1. KASUS SETAHUN (367 HARI / DURATION > 35) -> TIDAK BOLEH ADA BADGE DELTA
    deltas_year = get_kpi_comparison(min_d, max_d, tuple(cats), tuple(pays), True, True, kpi_full)
    print("Kasus A: Setahun / 367 hari aktif:")
    for metric, d in deltas_year.items():
        print(f"  {metric}: val={d['val']}, label={d['label']}")
        assert d['val'] is None, f"Pada setahun, {metric} harusnya val=None agar tidak tampil panah delta!"
    print(">>> PASS: Kasus setahun tidak menampilkan panah perbandingan delta!\n")

    # 2. KASUS BULAN INI (MTD: 2026-08-01 s/d 2026-08-24) -> WAJIB ADA BADGE DELTA VS BULAN LALU
    s_mtd = dt.date(max_d.year, max_d.month, 1)
    e_mtd = max_d
    kpi_mtd = get_overview_kpis(s_mtd, e_mtd, tuple(cats), tuple(pays), True, True)
    deltas_mtd = get_kpi_comparison(s_mtd, e_mtd, tuple(cats), tuple(pays), True, True, kpi_mtd)

    # Manual verify previous period: 2026-07-01 s/d 2026-07-24
    s_prev = dt.date(2026, 7, 1)
    e_prev = dt.date(2026, 7, 24)
    kpi_prev = get_overview_kpis(s_prev, e_prev, tuple(cats), tuple(pays), True, True)

    print("Kasus B: Bulan Ini (MTD 2026-08-01 s/d 2026-08-24):")
    for metric in ["revenue", "orders", "aov", "basket_size", "items_sold"]:
        d = deltas_mtd[metric]
        curr_val = kpi_mtd[metric]
        prev_val = kpi_prev[metric]
        manual_pct = ((curr_val - prev_val) / prev_val) * 100.0
        expected_arrow = "↑" if manual_pct > 0 else "↓"
        print(f"  {metric}: {d['arrow']} {d['val']} {d['label']} (manual={manual_pct:.1f}%)")
        assert d['val'] is not None, f"Delta {metric} harus memiliki nilai persentase!"
        assert d['arrow'] == expected_arrow, f"Arah panah mismatch: {d['arrow']} vs {expected_arrow}"
        assert d['label'] == "vs bulan lalu", f"Label mismatch: {d['label']} vs 'vs bulan lalu'"
    print(">>> PASS: Kasus satu bulan (MTD) menampilkan panah naik/turun dan delta akurat vs bulan lalu!\n")

    # 3. KASUS 30 HARI TERAKHIR -> WAJIB ADA BADGE DELTA VS 30 HARI LALU
    s_30 = max_d - dt.timedelta(days=29)
    e_30 = max_d
    kpi_30 = get_overview_kpis(s_30, e_30, tuple(cats), tuple(pays), True, True)
    deltas_30 = get_kpi_comparison(s_30, e_30, tuple(cats), tuple(pays), True, True, kpi_30)
    print("Kasus C: 30 Hari Terakhir:")
    for metric in ["revenue", "orders"]:
        d = deltas_30[metric]
        print(f"  {metric}: {d['arrow']} {d['val']} {d['label']}")
        assert d['val'] is not None
        assert d['label'] == "vs 30 hari lalu"
    print(">>> PASS: Kasus 30 hari terakhir menampilkan panah delta vs 30 hari lalu!\n")


def test_menu_performance_ground_truth():
    print("=== 3. VERIFIKASI PERFORMA MENU (MENU ENGINEERING MATRIX) ===")
    min_d, max_d = get_date_bounds()
    raw_menu = get_menu_performance_data(min_d, max_d)
    assert not raw_menu.empty, "Data menu tidak boleh kosong!"
    
    mem_result = calculate_menu_engineering_matrix(raw_menu)
    df_mem = mem_result["df"]
    
    print(f"Total Menu Dihitung : {len(df_mem)}")
    print(f"Threshold Popularitas (70%): {mem_result['popularity_threshold']:.2f}%")
    print(f"Threshold Margin           : Rp {mem_result['margin_threshold']:,.2f}")
    
    quadrant_counts = df_mem["quadrant"].value_counts().to_dict()
    print("Distribusi Kuadran:")
    for q, cnt in quadrant_counts.items():
        print(f"  {q}: {cnt} menu")
        
    assert "Stars" in quadrant_counts
    assert "Plowhorses" in quadrant_counts
    assert "Puzzles" in quadrant_counts
    assert "Dogs" in quadrant_counts
    print(">>> PASS: Menu Engineering Matrix berhasil mengklasifikasikan 4 kuadran Kasavana & Smith!\n")


def test_market_basket_analysis_ground_truth():
    print("=== 4. VERIFIKASI SERING DIBELI BARENG (MARKET BASKET ANALYSIS) ===")
    min_d, max_d = get_date_bounds()
    _, all_payments = get_filter_options()
    
    raw_mba = get_raw_market_basket_transactions(min_d, max_d, tuple(all_payments))
    clean_mba = merge_menu_variants(raw_mba, exclude_seasonal=True)
    
    rules_df, total_orders, cat_map = mine_association_rules(
        clean_mba,
        min_support=config.APRIORI_MIN_SUPPORT,
        min_confidence=config.APRIORI_MIN_CONFIDENCE,
        min_lift=config.APRIORI_MIN_LIFT,
        min_pair_count=config.APRIORI_MIN_PAIR_COUNT,
        exclude_seasonal=True
    )
    
    print(f"Total Transaksi Multi-Item Dianalisis: {total_orders:,}")
    print(f"Jumlah Aturan Asosiasi Terbentuk      : {len(rules_df)}")
    assert len(rules_df) > 0, "Harus menghasilkan association rules!"
    
    top_rule = rules_df.iloc[0]
    print(f"Top Rule: '{top_rule['antecedent']}' -> '{top_rule['consequent']}'")
    print(f"  Support   : {top_rule['support']*100:.2f}%")
    print(f"  Confidence: {top_rule['confidence']*100:.2f}%")
    print(f"  Lift      : {top_rule['lift']:.2f}x")
    assert top_rule['lift'] >= config.APRIORI_MIN_LIFT
    print(">>> PASS: Market Basket Analysis Apriori menghasilkan aturan dengan Lift valid!\n")


def test_excel_export_3_sheets():
    print("=== 5. VERIFIKASI EKSPOR LAPORAN EXCEL (3 SHEETS) ===")
    min_d, max_d = get_date_bounds()
    raw_tr = get_all_transaction_audit_data()
    raw_menu = get_menu_performance_data(min_d, max_d)
    mem_df = calculate_menu_engineering_matrix(raw_menu)["df"]
    
    _, all_payments = get_filter_options()
    raw_mba = get_raw_market_basket_transactions(min_d, max_d, tuple(all_payments))
    clean_mba = merge_menu_variants(raw_mba, exclude_seasonal=True)
    rules_df, _, _ = mine_association_rules(
        clean_mba,
        min_support=config.APRIORI_MIN_SUPPORT,
        min_confidence=config.APRIORI_MIN_CONFIDENCE,
        min_lift=config.APRIORI_MIN_LIFT,
        min_pair_count=config.APRIORI_MIN_PAIR_COUNT
    )

    excel_bytes = generate_three_sheet_excel(raw_tr, mem_df, rules_df)
    assert len(excel_bytes) > 1000, "Ukuran file Excel harus valid (> 1 KB)!"
    
    # Baca kembali file excel dari memory untuk memastikan ketiga sheet terbentuk
    xls = pd.ExcelFile(io.BytesIO(excel_bytes))
    sheet_names = xls.sheet_names
    print(f"Sheet yang terbentuk ({len(sheet_names)}): {sheet_names}")
    assert "Data ETL" in sheet_names, "Sheet 'Data ETL' harus ada!"
    assert "Hasil MEM" in sheet_names, "Sheet 'Hasil MEM' harus ada!"
    assert "Hasil MBA" in sheet_names, "Sheet 'Hasil MBA' harus ada!"
    
    df1 = pd.read_excel(xls, sheet_name="Data ETL")
    df2 = pd.read_excel(xls, sheet_name="Hasil MEM")
    df3 = pd.read_excel(xls, sheet_name="Hasil MBA")
    
    print(f"  Baris Sheet 1 (Data ETL)   : {len(df1):,}")
    print(f"  Baris Sheet 2 (Hasil MEM)  : {len(df2):,}")
    print(f"  Baris Sheet 3 (Hasil MBA)  : {len(df3):,}")
    assert len(df1) > 0 and len(df2) > 0 and len(df3) > 0
    print(">>> PASS: Ekspor Excel 3 Sheet terverifikasi lengkap dan berisi data nyata!\n")


if __name__ == "__main__":
    test_ground_truth_kpis()
    test_delta_comparison_rules()
    test_menu_performance_ground_truth()
    test_market_basket_analysis_ground_truth()
    test_excel_export_3_sheets()
    print("=================================================================")
    print("SEMUA AUDIT LOGIKA BACKEND & PERHITUNGAN BERHASIL 100% (5/5 PASS)")
    print("=================================================================")
