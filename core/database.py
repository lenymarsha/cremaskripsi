# Modul koneksi PostgreSQL dan eksekusi kueri agregasi analitik.

import calendar
import datetime as dt
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
import streamlit as st

try:
    from etl_pipeline.config import get_database_url
except ImportError:
    from config import get_database_url

try:
    from etl_pipeline.database import get_db_engine as _get_etl_db_engine

    @st.cache_resource
    def get_engine() -> Engine:
        """Mengembalikan koneksi database SQLAlchemy tunggal yang di-cache."""
        return _get_etl_db_engine()
except ImportError:
    @st.cache_resource
    def get_engine() -> Engine:
        """Mengembalikan koneksi database SQLAlchemy tunggal yang di-cache."""
        return create_engine(get_database_url(), pool_pre_ping=True, pool_size=5, max_overflow=10)


@st.cache_data(ttl=600)
def get_date_bounds() -> Tuple[dt.date, dt.date]:
    """Mengambil tanggal transaksi paling awal dan paling akhir dari database."""
    engine = get_engine()
    query = text("SELECT MIN(date) AS min_d, MAX(date) AS max_d FROM warehouse.dim_date;")
    with engine.connect() as conn:
        row = conn.execute(query).mappings().first()
    return row["min_d"], row["max_d"]


@st.cache_data(ttl=300)
def get_filter_options() -> Tuple[List[str], List[str]]:
    """Mengambil daftar kategori produk resmi dan metode pembayaran aktif."""
    engine = get_engine()
    with engine.connect() as conn:
        cat_query = text("""
            SELECT DISTINCT product_category 
            FROM warehouse.dim_product 
            WHERE is_manual_entry = false AND product_category IS NOT NULL 
            ORDER BY 1;
        """)
        categories = [r[0] for r in conn.execute(cat_query).fetchall()]

        pay_query = text("""
            SELECT DISTINCT payment_method 
            FROM warehouse.dim_payment 
            WHERE payment_method IS NOT NULL 
            ORDER BY 1;
        """)
        payment_methods = [r[0] for r in conn.execute(pay_query).fetchall()]

    return categories, payment_methods

# KPI untuk overview
@st.cache_data(ttl=120)
def get_overview_kpis(
    start_date: dt.date,
    end_date: dt.date,
    categories: Tuple[str, ...],
    payment_methods: Tuple[str, ...],
    include_manual: bool,
    categories_is_all: bool
) -> Dict[str, Any]:
    """Menghitung 5 KPI utama halaman Overview langsung dari PostgreSQL."""
    engine = get_engine()
    # Input manual hanya ikut jika filter kategori = Semua (tidak bisa dipetakan ke 1 kategori menu)
    include_manual_actual = include_manual and categories_is_all

    # Query untuk card 5 KPI
    query = text("""
        SELECT
            COALESCE(SUM(f.subtotal_revenue), 0) AS total_revenue,
            COUNT(DISTINCT f.id_transaksi) AS total_orders,
            COALESCE(SUM(f.quantity), 0) AS total_items_sold
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND (
              (:include_manual_actual AND (p.product_category = ANY(:categories) OR f.is_manual_name = true))
              OR (NOT :include_manual_actual AND f.is_manual_name = false AND p.product_category = ANY(:categories))
          );
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods),
        "include_manual_actual": include_manual_actual
    }

    with engine.connect() as conn:
        res = conn.execute(query, params).mappings().first()

    revenue = float(res["total_revenue"])
    orders = int(res["total_orders"])
    items_sold = int(res["total_items_sold"])

    aov = (revenue / orders) if orders > 0 else 0.0
    basket_size = (items_sold / orders) if orders > 0 else 0.0

    return {
        "revenue": revenue,
        "orders": orders,
        "aov": aov,
        "basket_size": basket_size,
        "items_sold": items_sold
    }

# Untuk lihat comparation perubahan waktu ke waktu
@st.cache_data(ttl=120)
def get_kpi_comparison(
    start_date: dt.date,
    end_date: dt.date,
    categories: Tuple[str, ...],
    payment_methods: Tuple[str, ...],
    include_manual: bool,
    categories_is_all: bool,
    curr_kpi: Dict[str, Any]
) -> Dict[str, Dict[str, Any]]:
    """Menghitung persentase perubahan (delta) 5 KPI utama terhadap periode pembanding yang valid secara bisnis."""
    min_data_date, max_data_date = get_date_bounds()
    duration = (end_date - start_date).days + 1
    is_full_database = (start_date <= min_data_date and end_date >= max_data_date)

    if is_full_database or duration > 35:
        p_start, p_end = None, None
        label = "Akumulasi seluruh data" if is_full_database else f"Total periode ({duration} hari)"
    else:
        is_first_day = (start_date.day == 1)
        _, last_day_curr = calendar.monthrange(start_date.year, start_date.month)
        is_single_month = (
            is_first_day
            and end_date.day == last_day_curr
            and start_date.month == end_date.month
            and start_date.year == end_date.year
        )
        is_mtd = (
            start_date.day == 1
            and start_date.month == max_data_date.month
            and start_date.year == max_data_date.year
            and end_date == max_data_date
        )

        if is_single_month:
            prev_month = 12 if start_date.month == 1 else start_date.month - 1
            prev_year = start_date.year - 1 if start_date.month == 1 else start_date.year
            _, prev_last_day = calendar.monthrange(prev_year, prev_month)
            p_start = dt.date(prev_year, prev_month, 1)
            p_end = dt.date(prev_year, prev_month, prev_last_day)
            label = "vs bulan lalu"
        elif is_mtd:
            prev_month = 12 if start_date.month == 1 else start_date.month - 1
            prev_year = start_date.year - 1 if start_date.month == 1 else start_date.year
            _, prev_last_day = calendar.monthrange(prev_year, prev_month)
            p_start = dt.date(prev_year, prev_month, 1)
            p_end = dt.date(prev_year, prev_month, min(end_date.day, prev_last_day))
            label = "vs bulan lalu"
        elif duration == 30:
            p_end = start_date - dt.timedelta(days=1)
            p_start = p_end - dt.timedelta(days=29)
            label = "vs 30 hari lalu"
        elif duration == 7:
            p_end = start_date - dt.timedelta(days=1)
            p_start = p_end - dt.timedelta(days=6)
            label = "vs 7 hari lalu"
        else:
            p_end = start_date - dt.timedelta(days=1)
            p_start = p_end - dt.timedelta(days=duration - 1)
            label = f"vs {duration} hari lalu"

        if p_start and p_start < min_data_date:
            p_start, p_end = None, None
            label = "Bulan awal data"

    deltas = {}
    if p_start and p_end:
        base_curr = curr_kpi
        prev_kpi = get_overview_kpis(p_start, p_end, categories, payment_methods, include_manual, categories_is_all)
        for metric in ["revenue", "orders", "aov", "basket_size", "items_sold"]:
            v_curr = base_curr.get(metric, 0.0)
            v_prev = prev_kpi.get(metric, 0.0)

            if v_prev and v_prev > 0:
                pct = ((v_curr - v_prev) / v_prev) * 100.0
                if pct > 0.05:
                    delta_type = "positive"
                    delta_arrow = "↑"
                    delta_val = f"+{pct:.1f}%".replace(".", ",")
                elif pct < -0.05:
                    delta_type = "negative"
                    delta_arrow = "↓"
                    delta_val = f"{pct:.1f}%".replace(".", ",")
                else:
                    delta_type = "neutral"
                    delta_arrow = "—"
                    delta_val = "0,0%"
            else:
                delta_type = "neutral"
                delta_arrow = "—"
                delta_val = None

            deltas[metric] = {
                "val": delta_val,
                "type": delta_type,
                "arrow": delta_arrow,
                "label": label
            }
    else:
        for metric in ["revenue", "orders", "aov", "basket_size", "items_sold"]:
            deltas[metric] = {
                "val": None,
                "type": "neutral",
                "arrow": "",
                "label": label
            }

    return deltas


@st.cache_data(ttl=120)
def get_excluded_manual_revenue(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...]
) -> float:
    """Menghitung total omzet input manual yang dikecualikan dari filter."""
    engine = get_engine()
    query = text("""
        SELECT COALESCE(SUM(f.subtotal_revenue), 0) AS manual_revenue
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = true;
    """)
    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods)
    }
    with engine.connect() as conn:
        val = conn.execute(query, params).scalar()
    return float(val or 0.0)


@st.cache_data(ttl=120)
def get_monthly_revenue_trend(
    start_date: dt.date,
    end_date: dt.date,
    categories: Tuple[str, ...],
    payment_methods: Tuple[str, ...],
    include_manual: bool,
    categories_is_all: bool
) -> pd.DataFrame:
    """Mengambil agregasi bulanan pendapatan dan pesanan untuk grafik tren."""
    engine = get_engine()
    # Input manual hanya ikut jika filter kategori = Semua (tidak bisa dipetakan ke 1 kategori menu)
    include_manual_actual = include_manual and categories_is_all

    query = text("""
        SELECT
            d.year,
            d.month,
            d.month_name,
            MIN(d.date) AS min_tx_date,
            MAX(d.date) AS max_tx_date,
            COUNT(DISTINCT f.id_transaksi) AS orders,
            COALESCE(SUM(f.subtotal_revenue), 0) AS revenue
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND (
              (:include_manual_actual AND (p.product_category = ANY(:categories) OR f.is_manual_name = true))
              OR (NOT :include_manual_actual AND f.is_manual_name = false AND p.product_category = ANY(:categories))
          )
        GROUP BY d.year, d.month, d.month_name
        ORDER BY d.year, d.month;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods),
        "include_manual_actual": include_manual_actual
    }

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df


@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)


    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)



@st.cache_data(ttl=120)
def get_daily_revenue_trend(
    start_date: dt.date,
    end_date: dt.date,
    categories: Tuple[str, ...],
    payment_methods: Tuple[str, ...],
    include_manual: bool,
    categories_is_all: bool
) -> pd.DataFrame:
    """Mengambil agregasi harian saat rentang waktu kurang dari 3 bulan."""
    engine = get_engine()
    # Input manual hanya ikut jika filter kategori = Semua (tidak bisa dipetakan ke 1 kategori menu)
    include_manual_actual = include_manual and categories_is_all

    query = text("""
        SELECT
            d.date,
            d.day_name,
            COUNT(DISTINCT f.id_transaksi) AS orders,
            COALESCE(SUM(f.subtotal_revenue), 0) AS revenue
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND (
              (:include_manual_actual AND (p.product_category = ANY(:categories) OR f.is_manual_name = true))
              OR (NOT :include_manual_actual AND f.is_manual_name = false AND p.product_category = ANY(:categories))
          )
        GROUP BY d.date, d.day_name
        ORDER BY d.date;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods),
        "include_manual_actual": include_manual_actual
    }

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df


@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)


    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)



@st.cache_data(ttl=120)
def get_weekday_weekend_distribution(
    start_date: dt.date,
    end_date: dt.date,
    categories: Tuple[str, ...],
    payment_methods: Tuple[str, ...],
    include_manual: bool,
    categories_is_all: bool
) -> pd.DataFrame:
    """Mengambil perbandingan omzet hari kerja vs akhir pekan untuk donat chart."""
    engine = get_engine()
    # Input manual hanya ikut jika filter kategori = Semua (tidak bisa dipetakan ke 1 kategori menu)
    include_manual_actual = include_manual and categories_is_all

    query = text("""
        SELECT
            d.is_weekend,
            COALESCE(SUM(f.subtotal_revenue), 0) AS revenue,
            COUNT(DISTINCT f.id_transaksi) AS orders
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND (
              (:include_manual_actual AND (p.product_category = ANY(:categories) OR f.is_manual_name = true))
              OR (NOT :include_manual_actual AND f.is_manual_name = false AND p.product_category = ANY(:categories))
          )
        GROUP BY d.is_weekend;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods),
        "include_manual_actual": include_manual_actual
    }

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df


@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)


    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)



@st.cache_data(ttl=120)
def get_hourly_heatmap_distribution(
    start_date: dt.date,
    end_date: dt.date,
    categories: Tuple[str, ...],
    payment_methods: Tuple[str, ...],
    include_manual: bool,
    categories_is_all: bool
) -> pd.DataFrame:
    """Mengambil jumlah transaksi unik per kombinasi hari dan jam operasional."""
    engine = get_engine()
    # Input manual hanya ikut jika filter kategori = Semua (tidak bisa dipetakan ke 1 kategori menu)
    include_manual_actual = include_manual and categories_is_all

    query = text("""
        SELECT
            d.day_of_week,
            t.hour,
            COUNT(DISTINCT f.id_transaksi) AS orders
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND (
              (:include_manual_actual AND (p.product_category = ANY(:categories) OR f.is_manual_name = true))
              OR (NOT :include_manual_actual AND f.is_manual_name = false AND p.product_category = ANY(:categories))
          )
        GROUP BY d.day_of_week, t.hour
        ORDER BY d.day_of_week, t.hour;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods),
        "include_manual_actual": include_manual_actual
    }

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df


@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)


    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)



@st.cache_data(ttl=120)
def get_menu_performance_data(
    start_date: dt.date,
    end_date: dt.date,
    categories: Tuple[str, ...] = None,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil data performa per menu resmi (tanpa input manual)."""
    if categories is None or payment_methods is None:
        all_cats, all_pays = get_filter_options()
        if categories is None:
            categories = tuple(all_cats)
        if payment_methods is None:
            payment_methods = tuple(all_pays)

    engine = get_engine()
    query = text("""
        SELECT
            p.product_id,
            p.product_name,
            p.product_category,
            p.catalog_price,
            p.hpp_estimate,
            p.unit_margin,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            COALESCE(SUM(f.quantity), 0) AS total_sold,
            COALESCE(SUM(f.subtotal_revenue), 0) AS revenue
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND p.product_category = ANY(:categories)
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
        GROUP BY p.product_id, p.product_name, p.product_category, p.catalog_price, p.hpp_estimate, p.unit_margin, p.is_seasonal
        ORDER BY total_sold DESC;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "categories": list(categories),
        "payment_methods": list(payment_methods)
    }

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df


@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)


    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)



@st.cache_data(ttl=120)
def get_raw_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil pasangan nota dan nama produk tanpa input manual untuk Apriori."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)

    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            p.product_name,
            p.product_category,
            p.is_seasonal
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND (f.is_manual_name = false OR p.product_name IN ('TELUR (MANUAL)', 'PISANG (MANUAL)'));
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods)
    }

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df



@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)

    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)


def get_all_transaction_audit_data(
    search_keyword: str = "",
    status_filter: str = "Semua",
    max_rows: int = 100000
) -> pd.DataFrame:
    """Mengambil seluruh rekaman transaksi yang sesuai filter untuk keperluan ekspor Excel."""
    engine = get_engine()
    where_clauses = ["1=1"]
    params: Dict[str, Any] = {"limit": max_rows}

    if search_keyword.strip():
        where_clauses.append("(f.id_transaksi ILIKE :kw OR p.product_name ILIKE :kw)")
        params["kw"] = f"%{search_keyword.strip()}%"

    if status_filter == "Input Manual":
        where_clauses.append("f.is_manual_name = true")
    elif status_filter == "Harga Dikoreksi":
        where_clauses.append("f.is_manual_price = true")
    elif status_filter == "Normal":
        where_clauses.append("f.is_manual_name = false AND f.is_manual_price = false")

    where_sql = " AND ".join(where_clauses)

    query = text(f"""
        SELECT
            f.id_transaksi,
            d.date,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity,
            f.unit_price,
            f.total_harga,
            pay.payment_method,
            pay.payment_issuer,
            f.is_manual_name,
            f.is_manual_price
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE {where_sql}
        ORDER BY d.date DESC, t.hour DESC, f.sales_item_id DESC
        LIMIT :limit;
    """)

    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    return df



@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)

    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)


def get_transaction_audit_summary(
    search_keyword: str = "",
    status_filter: str = "Semua"
) -> Dict[str, Any]:
    """Menghitung ringkasan agregat cepat (total baris, total omzet, total porsi, menu unik) untuk audit."""
    engine = get_engine()
    where_clauses = ["1=1"]
    params: Dict[str, Any] = {}

    if search_keyword.strip():
        where_clauses.append("(f.id_transaksi ILIKE :kw OR p.product_name ILIKE :kw)")
        params["kw"] = f"%{search_keyword.strip()}%"

    if status_filter == "Input Manual":
        where_clauses.append("f.is_manual_name = true")
    elif status_filter == "Harga Dikoreksi":
        where_clauses.append("f.is_manual_price = true")
    elif status_filter == "Normal":
        where_clauses.append("f.is_manual_name = false AND f.is_manual_price = false")

    where_sql = " AND ".join(where_clauses)

    query = text(f"""
        SELECT
            COUNT(*) AS total_rows,
            COALESCE(SUM(f.quantity), 0) AS total_qty,
            COALESCE(SUM(f.total_harga), 0) AS total_revenue,
            COUNT(DISTINCT p.product_name) AS unique_products,
            COUNT(DISTINCT f.id_transaksi) AS unique_orders
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        WHERE {where_sql};
    """)

    with engine.connect() as conn:
        row = conn.execute(query, params).mappings().first()
    return dict(row) if row else {
        "total_rows": 0, "total_qty": 0, "total_revenue": 0.0, "unique_products": 0, "unique_orders": 0
    }

@st.cache_data(ttl=120)
def get_session_market_basket_transactions(
    start_date: dt.date,
    end_date: dt.date,
    payment_methods: Tuple[str, ...] = None
) -> pd.DataFrame:
    """Mengambil transaksi non-manual beserta jam (hour) untuk analisis pola per sesi Pagi/Siang/Malam."""
    if payment_methods is None:
        _, all_pays = get_filter_options()
        payment_methods = tuple(all_pays)

    engine = get_engine()
    query = text("""
        SELECT
            f.id_transaksi,
            t.hour,
            p.product_name,
            p.product_category,
            COALESCE(p.is_seasonal, false) AS is_seasonal,
            f.quantity
        FROM warehouse.fact_sales_transaction_item f
        JOIN warehouse.dim_date d ON f.date_id = d.date_id
        JOIN warehouse.dim_time t ON f.time_id = t.time_id
        JOIN warehouse.dim_product p ON f.product_id = p.product_id
        JOIN warehouse.dim_payment pay ON f.payment_id = pay.payment_id
        WHERE d.date BETWEEN :start_date AND :end_date
          AND pay.payment_method = ANY(:payment_methods)
          AND f.is_manual_name = false
          AND t.hour BETWEEN 7 AND 22;
    """)

    params = {
        "start_date": start_date,
        "end_date": end_date,
        "payment_methods": list(payment_methods),
    }
    with engine.connect() as conn:
        return pd.read_sql(query, conn, params=params)
