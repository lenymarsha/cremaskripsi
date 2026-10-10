"""
utils/queries.py
=================
Semua query SQL untuk dashboard dikumpulkan di sini (terpisah dari kode tampilan)
supaya gampang di-maintain & di-audit -- kalau ada perhitungan KPI yang meleset,
tinggal cek di file ini, tidak perlu bongkar kode Streamlit-nya.

Semua fungsi query di sini menerima parameter `filters` (dict dari
utils.filters.render_filters), supaya kalau user ganti filter di sidebar,
SEMUA chart di halaman manapun otomatis ikut ke-filter -- ini jalan otomatis
karena model eksekusi Streamlit: setiap filter diubah, seluruh script dijalankan
ulang dari atas, jadi query di bawah ini otomatis kepanggil ulang dengan nilai
filter yang baru. Tidak perlu callback/listener manual.

CATATAN SOAL is_manual_entry (transaksi input manual, 14.6% dari data):
- Defaultnya TERMASUK di semua angka (karena tetap uang yang beneran masuk kasir),
  tapi user bisa exclude lewat toggle "Sertakan transaksi input manual" di sidebar.
- Untuk query yang levelnya PER PRODUK/MENU (top menu, menu engineering matrix,
  dst di halaman-halaman berikutnya), disarankan filter manual entry-nya di-OFF
  secara default di halaman itu, karena kita tidak tahu barang apa persisnya yang
  diketik manual oleh kasir -- jadi tidak representatif dianggap sebagai "1 menu".
"""

import datetime as dt
import pandas as pd
from sqlalchemy import text
from utils.db import get_engine

engine = get_engine()


def get_data_date_range():
    """Tanggal paling awal & paling akhir yang tersedia di warehouse -- dipakai
    sebagai default date picker & batas min/max di UI."""
    q = text("SELECT MIN(date) AS min_date, MAX(date) AS max_date FROM warehouse.dim_date")
    with engine.connect() as conn:
        row = conn.execute(q).mappings().first()
    return row["min_date"], row["max_date"]


# --------------------------------------------------------------------------------------
# QUERY DASAR YANG DIPAKAI BERSAMA: agregasi harian dengan filter kategori/pembayaran/
# manual-entry sudah diterapkan. Semua metrik Overview diturunkan dari sini.
# --------------------------------------------------------------------------------------
def _daily_summary(start_date, end_date, categories, payment_methods, include_manual):
    q = text("""
        SELECT
            d.date AS date,
            COUNT(DISTINCT f.id_transaksi) AS orders,
            SUM(f.total_harga) AS revenue,
            SUM(f.quantity) AS items_sold
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND p.product_category = ANY(:categories)
          AND pay.payment_method = ANY(:payment_methods)
          AND (:include_manual OR f.is_manual_entry = false)
        GROUP BY d.date
        ORDER BY d.date
    """)
    params = {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods),
        "include_manual": include_manual,
    }
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=params)
    return df


def _period_totals(start_date, end_date, categories, payment_methods, include_manual):
    """Ringkas _daily_summary jadi angka total 1 periode + turunan KPI (AOV, basket size)."""
    daily = _daily_summary(start_date, end_date, categories, payment_methods, include_manual)
    revenue = float(daily["revenue"].sum()) if len(daily) else 0.0
    orders = int(daily["orders"].sum()) if len(daily) else 0
    items_sold = int(daily["items_sold"].sum()) if len(daily) else 0
    aov = revenue / orders if orders else 0.0
    basket_size = items_sold / orders if orders else 0.0
    return {
        "revenue": revenue,
        "orders": orders,
        "items_sold": items_sold,
        "aov": aov,
        "basket_size": basket_size,
    }, daily


def _pct_change(current, previous):
    if previous in (0, None) or pd.isna(previous):
        return None  # tidak bisa dihitung growth-nya (periode sebelumnya kosong)
    return (current - previous) / previous * 100


def get_overview_kpis(filters):
    """
    KPI utama untuk 5 card di halaman Overview, sekaligus data harian buat sparkline.
    'Periode sebelumnya' didefinisikan sebagai periode dengan panjang yang SAMA,
    persis sebelum start_date -- dengan filter kategori/pembayaran/manual yang SAMA
    juga dipakai di periode pembanding, supaya perbandingannya adil (apple-to-apple).
    """
    start_date, end_date = filters["start_date"], filters["end_date"]
    categories = filters["categories"]
    payment_methods = filters["payment_methods"]
    include_manual = filters["include_manual"]

    period_length = (end_date - start_date).days + 1
    prev_end = start_date - dt.timedelta(days=1)
    prev_start = prev_end - dt.timedelta(days=period_length - 1)

    current, daily = _period_totals(start_date, end_date, categories, payment_methods, include_manual)
    previous, _ = _period_totals(prev_start, prev_end, categories, payment_methods, include_manual)

    kpis = {}
    for key in ["revenue", "orders", "items_sold", "aov", "basket_size"]:
        kpis[key] = {
            "value": current[key],
            "growth_pct": _pct_change(current[key], previous[key]),
        }

    return kpis, daily, (prev_start, prev_end)


# --------------------------------------------------------------------------------------
# HALAMAN: SALES PERFORMANCE -- Monthly Revenue Trend & AOV Trend
# --------------------------------------------------------------------------------------
def get_monthly_trend(filters, ma_window=3):
    """
    Agregasi per bulan (revenue, orders, AOV) dalam rentang filter yang dipilih,
    plus moving average revenue N-bulan (default 3 bulan) untuk memperhalus tren.
    """
    q = text("""
        SELECT
            d.year AS year,
            d.month AS month,
            d.month_name AS month_name,
            SUM(f.total_harga) AS revenue,
            COUNT(DISTINCT f.id_transaksi) AS orders
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND p.product_category = ANY(:categories)
          AND pay.payment_method = ANY(:payment_methods)
          AND (:include_manual OR f.is_manual_entry = false)
        GROUP BY d.year, d.month, d.month_name
        ORDER BY d.year, d.month
    """)
    params = {
        "start_date": filters["start_date"],
        "end_date": filters["end_date"],
        "categories": list(filters["categories"]),
        "payment_methods": list(filters["payment_methods"]),
        "include_manual": filters["include_manual"],
    }
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=params)

    if len(df) == 0:
        return df

    df["period_label"] = df["month_name"] + " " + df["year"].astype(str).str[-2:]
    df["aov"] = df["revenue"] / df["orders"].replace(0, pd.NA)
    df["revenue_ma"] = df["revenue"].rolling(window=ma_window, min_periods=1).mean()
    return df


# --------------------------------------------------------------------------------------
# HALAMAN: CUSTOMER INSIGHT -- Weekday vs Weekend, Peak Hour, Sales Heatmap (Hari x Jam)
# --------------------------------------------------------------------------------------
DAY_NAME_ID = {
    "Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu", "Thursday": "Kamis",
    "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu",
}
DAY_ORDER_ID = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def _base_filter_clause():
    return """
        WHERE d.date BETWEEN :start_date AND :end_date
          AND p.product_category = ANY(:categories)
          AND pay.payment_method = ANY(:payment_methods)
          AND (:include_manual OR f.is_manual_entry = false)
    """


def _base_params(filters):
    return {
        "start_date": filters["start_date"],
        "end_date": filters["end_date"],
        "categories": list(filters["categories"]),
        "payment_methods": list(filters["payment_methods"]),
        "include_manual": filters["include_manual"],
    }


def get_weekday_weekend_split(filters):
    q = text(f"""
        SELECT d.is_weekend, SUM(f.total_harga) AS revenue, COUNT(DISTINCT f.id_transaksi) AS orders
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        {_base_filter_clause()}
        GROUP BY d.is_weekend
    """)
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=_base_params(filters))
    return df


def get_peak_hour(filters):
    q = text(f"""
        SELECT t.hour AS hour, SUM(f.total_harga) AS revenue, COUNT(DISTINCT f.id_transaksi) AS orders
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        {_base_filter_clause()}
        GROUP BY t.hour
        ORDER BY t.hour
    """)
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=_base_params(filters))
    # lengkapi jam yang gak ada transaksinya sama sekali (revenue 0), biar sumbu-x tetep 0-23 penuh
    full_hours = pd.DataFrame({"hour": range(24)})
    df = full_hours.merge(df, on="hour", how="left").fillna({"revenue": 0, "orders": 0})
    return df


def get_hourly_heatmap(filters):
    q = text(f"""
        SELECT d.day_name AS day_name, d.day_of_week AS day_of_week, t.hour AS hour,
               SUM(f.total_harga) AS revenue
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        {_base_filter_clause()}
        GROUP BY d.day_name, d.day_of_week, t.hour
    """)
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=_base_params(filters))
    df["day_name_id"] = df["day_name"].map(DAY_NAME_ID)
    return df


# --------------------------------------------------------------------------------------
# HALAMAN: MENU INTELLIGENCE -- Revenue Contribution, Top 5 Critical Menu, Pareto 80/20,
# Growth per Menu, Slow Moving, Menu Engineering Matrix, Product Combination.
#
# PENTING: semua query di bawah ini SELALU exclude is_manual_entry (hardcoded, TIDAK
# ikut toggle "Sertakan transaksi manual" di sidebar) -- karena kita tidak tahu barang
# spesifik apa yang diketik manual, jadi tidak representatif dianggap 1 "menu".
# --------------------------------------------------------------------------------------
def _menu_filter_clause():
    return """
        WHERE d.date BETWEEN :start_date AND :end_date
          AND p.product_category = ANY(:categories)
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_entry = false
    """


def _menu_params(start_date, end_date, categories, payment_methods):
    return {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods),
    }


def _product_summary(start_date, end_date, categories, payment_methods):
    q = text(f"""
        SELECT
            p.product_name AS product_name,
            p.product_category AS product_category,
            SUM(f.total_harga) AS revenue,
            SUM(f.cogs) AS cogs,
            SUM(f.profit) AS profit,
            SUM(f.quantity) AS qty,
            COUNT(DISTINCT f.id_transaksi) AS orders,
            MAX(d.date) AS last_sold_date
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        {_menu_filter_clause()}
        GROUP BY p.product_name, p.product_category
    """)
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=_menu_params(start_date, end_date, categories, payment_methods))
    return df


def get_menu_performance(filters):
    """
    Ringkasan per menu (revenue, qty, orders) untuk periode yang dipilih, plus
    growth % vs periode sebelumnya (periode pembanding sama seperti di Overview:
    panjang yang sama, tepat sebelum start_date).
    """
    start_date, end_date = filters["start_date"], filters["end_date"]
    categories, payment_methods = filters["categories"], filters["payment_methods"]

    period_length = (end_date - start_date).days + 1
    prev_end = start_date - dt.timedelta(days=1)
    prev_start = prev_end - dt.timedelta(days=period_length - 1)

    current = _product_summary(start_date, end_date, categories, payment_methods)
    previous = _product_summary(prev_start, prev_end, categories, payment_methods)

    if len(current) == 0:
        return current

    merged = current.merge(
        previous[["product_name", "revenue"]].rename(columns={"revenue": "revenue_prev"}),
        on="product_name", how="left",
    )
    merged["revenue_prev"] = merged["revenue_prev"].fillna(0)
    merged["growth_pct"] = merged.apply(
        lambda r: _pct_change(r["revenue"], r["revenue_prev"]), axis=1
    )
    total_rev = merged["revenue"].sum()
    merged["contribution_pct"] = merged["revenue"] / total_rev * 100 if total_rev else 0
    return merged.sort_values("revenue", ascending=False).reset_index(drop=True)


def get_product_combinations(filters, top_n=10):
    """
    Market basket sederhana: pasangan produk yang paling sering dibeli BERSAMAAN
    dalam 1 transaksi (id_transaksi yang sama). 'support_pct' = persentase dari
    total transaksi yang mengandung pasangan ini.
    """
    rules_df, total_trans, multi_trans = get_association_rules(
        filters, min_support_pct=0.01, min_confidence_pct=0.01, min_lift=0.0, min_pair_count=1
    )
    if len(rules_df) == 0:
        return pd.DataFrame(columns=["item_a", "item_b", "count", "support_pct"]), total_trans

    combos = rules_df.rename(columns={"antecedent": "item_a", "consequent": "item_b", "count_ab": "count"})
    return combos.sort_values("count", ascending=False).head(top_n).reset_index(drop=True), total_trans


def get_association_rules(filters, min_support_pct=0.1, min_confidence_pct=1.0, min_lift=0.0, min_pair_count=2):
    """
    Menghitung Association Rules lengkap (Support, Confidence, Lift) dengan algoritma Apriori
    berdasarkan Rumus (12), (13), dan (14) di skripsi:
    - Support(A -> B) = Count(A and B) / Total Transaksi (Rumus 12)
    - Confidence(A -> B) = Count(A and B) / Count(A) (Rumus 13)
    - Lift(A -> B) = Confidence(A -> B) / Support(B) (Rumus 14)
    """
    q = text(f"""
        SELECT f.id_transaksi AS id_transaksi, p.product_name AS product_name
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        {_menu_filter_clause()}
    """)
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=_menu_params(
            filters["start_date"], filters["end_date"], filters["categories"], filters["payment_methods"]
        ))

    if len(df) == 0:
        return pd.DataFrame(columns=[
            "antecedent", "consequent", "count_ab", "count_a", "count_b",
            "support_pct", "confidence_pct", "lift"
        ]), 0, 0

    from itertools import combinations
    from collections import Counter

    # Kelompokkan item per transaksi
    transactions = [set(items) for _, items in df.groupby("id_transaksi")["product_name"]]
    total_trans = len(transactions)
    multi_item_trans = [t for t in transactions if len(t) >= 2]
    total_multi_trans = len(multi_item_trans)

    if total_trans == 0 or total_multi_trans == 0:
        return pd.DataFrame(columns=[
            "antecedent", "consequent", "count_ab", "count_a", "count_b",
            "support_pct", "confidence_pct", "lift"
        ]), total_trans, total_multi_trans

    item_counts = Counter()
    pair_counts = Counter()

    for t in transactions:
        for item in t:
            item_counts[item] += 1
        if len(t) >= 2:
            for a, b in combinations(sorted(t), 2):
                pair_counts[(a, b)] += 1

    rules = []
    for (a, b), count_ab in pair_counts.items():
        if count_ab < min_pair_count:
            continue

        count_a = item_counts[a]
        count_b = item_counts[b]

        supp_ab = count_ab / total_trans
        supp_a = count_a / total_trans
        supp_b = count_b / total_trans

        # Rule 1: A -> B
        conf_a_b = count_ab / count_a if count_a > 0 else 0
        lift_a_b = conf_a_b / supp_b if supp_b > 0 else 0

        if (supp_ab * 100 >= min_support_pct) and (conf_a_b * 100 >= min_confidence_pct) and (lift_a_b >= min_lift):
            rules.append({
                "antecedent": a,
                "consequent": b,
                "count_ab": count_ab,
                "count_a": count_a,
                "count_b": count_b,
                "support_pct": supp_ab * 100,
                "confidence_pct": conf_a_b * 100,
                "lift": lift_a_b
            })

        # Rule 2: B -> A
        conf_b_a = count_ab / count_b if count_b > 0 else 0
        lift_b_a = conf_b_a / supp_a if supp_a > 0 else 0

        if (supp_ab * 100 >= min_support_pct) and (conf_b_a * 100 >= min_confidence_pct) and (lift_b_a >= min_lift):
            rules.append({
                "antecedent": b,
                "consequent": a,
                "count_ab": count_ab,
                "count_a": count_b,
                "count_b": count_a,
                "support_pct": supp_ab * 100,
                "confidence_pct": conf_b_a * 100,
                "lift": lift_b_a
            })

    rules_df = pd.DataFrame(rules)
    if len(rules_df) > 0:
        rules_df = rules_df.sort_values(["lift", "confidence_pct", "support_pct"], ascending=[False, False, False]).reset_index(drop=True)
    return rules_df, total_trans, total_multi_trans


# --------------------------------------------------------------------------------------
# HALAMAN: FORECAST & INSIGHT (Decision Center) -- rangkuman revenue per hari,
# dipakai buat cari "peak day" tanpa perlu build ulang seluruh heatmap.
# --------------------------------------------------------------------------------------
def get_revenue_by_day_name(filters):
    q = text(f"""
        SELECT d.day_name AS day_name, SUM(f.total_harga) AS revenue
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        {_base_filter_clause()}
        GROUP BY d.day_name
    """)
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=_base_params(filters))
    df["day_name_id"] = df["day_name"].map(DAY_NAME_ID)
    return df


# --------------------------------------------------------------------------------------
# HALAMAN: DATA EXPORT -- data transaksi detail (respect toggle manual entry di sidebar,
# BEDA dengan query menu-level yang selalu exclude manual entry).
# --------------------------------------------------------------------------------------
def get_export_transactions(filters):
    q = text(f"""
        SELECT
            d.date AS tanggal,
            t.hour AS jam,
            f.id_transaksi AS id_transaksi,
            p.product_name AS menu,
            p.product_category AS kategori,
            f.quantity AS qty,
            ROUND(f.total_harga / f.quantity, 2) AS harga_satuan,
            f.total_harga AS revenue,
            f.cogs AS hpp,
            f.profit AS profit,
            pay.payment_method AS metode_pembayaran,
            f.is_manual_entry AS input_manual
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        {_base_filter_clause()}
        ORDER BY d.date, t.hour
    """)
    with engine.connect() as conn:
        df = pd.read_sql(q, conn, params=_base_params(filters))
    return df