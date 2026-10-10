"""
=============================================================================
CREMA COFFEE GANDARIA - SALES INTELLIGENCE DASHBOARD (OVERVIEW)
=============================================================================
Panduan untuk Pemula (Beginner-Friendly):
- File ini adalah halaman utama Dashboard Overview hasil proses ETL.
- Cara Menjalankan:
    Buka terminal di folder skripsi, lalu ketik:
    streamlit run dashboard/app.py
- Sumber Data:
    Database PostgreSQL (tabel star schema warehouse hasil ETL).
=============================================================================
"""

import os
import datetime as dt
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# -----------------------------------------------------------------------------
# 1. KONFIGURASI HALAMAN STREAMLIT
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Sales Intelligence Dashboard - Crema Coffee",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 2. KONEKSI KE DATABASE WAREHOUSE (HASIL ETL)
# -----------------------------------------------------------------------------
load_dotenv()

@st.cache_resource
def init_db_connection():
    """
    Membuat koneksi ke database PostgreSQL berdasarkan file .env.
    Menggunakan st.cache_resource agar koneksi tidak dibuat berulang kali.
    """
    db_user = os.getenv("DB_USER", "postgres")
    db_pass = os.getenv("DB_PASSWORD", "admin123")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5433")
    db_name = os.getenv("DB_NAME", "crema_dw")
    
    conn_url = f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    return create_engine(conn_url)

try:
    engine = init_db_connection()
except Exception as e:
    st.error(f"⚠️ Gagal menghubungkan ke database: {e}")
    st.info("Tips Debug: Pastikan server PostgreSQL sudah aktif dan data di file .env sudah benar.")
    st.stop()


# -----------------------------------------------------------------------------
# 3. FUNGSI PENGAMBIL DATA (SQL QUERIES DENGAN CACHE)
# -----------------------------------------------------------------------------
@st.cache_data(ttl=300)
def load_filter_options():
    """Mengambil rentang tanggal dan daftar kategori menu dari database."""
    with engine.connect() as conn:
        # Rentang tanggal
        date_res = conn.execute(
            text("SELECT MIN(date) AS min_date, MAX(date) AS max_date FROM warehouse.dim_date")
        ).mappings().first()
        min_date = date_res["min_date"] or dt.date(2025, 1, 1)
        max_date = date_res["max_date"] or dt.date(2026, 12, 31)

        # Kategori menu
        cat_res = conn.execute(
            text("SELECT DISTINCT product_category FROM warehouse.dim_product ORDER BY 1")
        ).fetchall()
        categories = [r[0] for r in cat_res if r[0]]

    return min_date, max_date, categories


@st.cache_data(ttl=120)
def load_overview_data(start_date, end_date, selected_category):
    """
    Mengambil data untuk 5 KPI dan 4 Chart Utama.
    Query ini sudah disaring berdasarkan filter Tanggal dan Kategori Menu.
    """
    # Klausa WHERE dinamis untuk kategori menu
    cat_filter = ""
    params = {"start_date": start_date, "end_date": end_date}
    if selected_category and selected_category != "Semua Menu":
        cat_filter = "AND p.product_category = :selected_cat"
        params["selected_cat"] = selected_category

    with engine.connect() as conn:
        # A. Query 5 KPI Utama
        kpi_query = text(f"""
            SELECT
                COALESCE(SUM(f.total_harga), 0) AS total_revenue,
                COUNT(DISTINCT f.id_transaksi) AS total_orders,
                COALESCE(SUM(f.quantity), 0) AS total_items
            FROM warehouse.fact_sales_transaction_item f
            JOIN warehouse.dim_date d ON f.date_id = d.date_id
            JOIN warehouse.dim_product p ON f.product_id = p.product_id
            WHERE d.date BETWEEN :start_date AND :end_date
            {cat_filter}
        """)
        kpi_row = conn.execute(kpi_query, params).mappings().first()

        tot_rev = float(kpi_row["total_revenue"])
        tot_ord = int(kpi_row["total_orders"])
        tot_itm = int(kpi_row["total_items"])
        aov = (tot_rev / tot_ord) if tot_ord > 0 else 0.0
        basket = (tot_itm / tot_ord) if tot_ord > 0 else 0.0

        kpis = {
            "revenue": tot_rev,
            "orders": tot_ord,
            "items_sold": tot_itm,
            "aov": aov,
            "basket_size": basket
        }

        # B. Query Tren Bulanan (Revenue Trend & AOV Trend)
        trend_query = text(f"""
            SELECT
                d.year,
                d.month,
                d.month_name,
                SUM(f.total_harga) AS monthly_revenue,
                COUNT(DISTINCT f.id_transaksi) AS monthly_orders
            FROM warehouse.fact_sales_transaction_item f
            JOIN warehouse.dim_date d ON f.date_id = d.date_id
            JOIN warehouse.dim_product p ON f.product_id = p.product_id
            WHERE d.date BETWEEN :start_date AND :end_date
            {cat_filter}
            GROUP BY d.year, d.month, d.month_name
            ORDER BY d.year, d.month
        """)
        df_trend = pd.read_sql(trend_query, conn, params=params)

        if not df_trend.empty:
            df_trend["period_label"] = (
                df_trend["month_name"].astype(str) + " " + df_trend["year"].astype(str)
            )
            df_trend["aov"] = df_trend["monthly_revenue"] / df_trend["monthly_orders"].replace(0, pd.NA)
        else:
            df_trend = pd.DataFrame(columns=["period_label", "monthly_revenue", "aov"])

        # C. Query Weekday vs Weekend (Pola Waktu Kunjungan)
        split_query = text(f"""
            SELECT
                CASE WHEN d.is_weekend THEN 'Weekend' ELSE 'Weekday' END AS day_type,
                COUNT(DISTINCT f.id_transaksi) AS total_orders
            FROM warehouse.fact_sales_transaction_item f
            JOIN warehouse.dim_date d ON f.date_id = d.date_id
            JOIN warehouse.dim_product p ON f.product_id = p.product_id
            WHERE d.date BETWEEN :start_date AND :end_date
            {cat_filter}
            GROUP BY d.is_weekend
        """)
        df_split = pd.read_sql(split_query, conn, params=params)

        # D. Query Heatmap Peak Hour (Hari x Jam)
        heat_query = text(f"""
            SELECT
                d.day_name,
                d.day_of_week,
                t.hour,
                COUNT(DISTINCT f.id_transaksi) AS total_orders
            FROM warehouse.fact_sales_transaction_item f
            JOIN warehouse.dim_date d ON f.date_id = d.date_id
            JOIN warehouse.dim_time t ON f.time_id = t.time_id
            JOIN warehouse.dim_product p ON f.product_id = p.product_id
            WHERE d.date BETWEEN :start_date AND :end_date
            {cat_filter}
            GROUP BY d.day_name, d.day_of_week, t.hour
            ORDER BY d.day_of_week, t.hour
        """)
        df_heat = pd.read_sql(heat_query, conn, params=params)

    return kpis, df_trend, df_split, df_heat


# -----------------------------------------------------------------------------
# 4. CUSTOM CSS (MENYESUAIKAN TAMPILAN MOCKUP)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Warna Background Utama */
    .stApp {
        background-color: #EBF3FC !important;
    }

    /* Sidebar Styling (Navy Mewah Sesuai Mockup) */
    [data-testid="stSidebar"] {
        background-color: #0E2248 !important;
        padding-top: 1rem;
    }
    
    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    /* Brand Logo & Teks Sidebar */
    .sidebar-brand {
        padding: 10px 14px 20px 14px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 18px;
    }
    .sidebar-brand h1 {
        font-size: 24px;
        font-weight: 800;
        letter-spacing: 1px;
        margin: 0;
        line-height: 1.1;
        color: #FFFFFF !important;
    }
    .sidebar-brand h2 {
        font-size: 20px;
        font-weight: 700;
        letter-spacing: 1px;
        margin: 0;
        color: #FFFFFF !important;
    }
    .sidebar-brand p {
        font-size: 13px;
        color: #93C5FD !important;
        margin: 3px 0 0 0;
        font-weight: 500;
    }

    /* Navigasi Menu Sidebar */
    .nav-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 14px;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 8px;
        text-decoration: none;
        transition: all 0.2s ease;
    }
    .nav-active {
        background-color: #1A52A4 !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }
    .nav-inactive {
        background-color: transparent;
        color: #94A3B8 !important;
        opacity: 0.75;
    }
    .nav-inactive:hover {
        background-color: rgba(255, 255, 255, 0.05);
        color: #FFFFFF !important;
    }

    /* Kartu Container Putih */
    .section-card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 18px 22px;
        margin-bottom: 20px;
        box-shadow: 0 2px 10px rgba(14, 34, 72, 0.04);
        border: 1px solid #DCE6F2;
    }

    .section-title {
        font-size: 16px;
        font-weight: 700;
        color: #0E2248;
        margin-bottom: 14px;
    }

    /* Sub-card untuk Grafik */
    .chart-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 14px;
    }
    .chart-header {
        font-size: 13px;
        font-weight: 600;
        color: #0E2248;
        margin-bottom: 8px;
        text-align: center;
    }

    /* KPI Card Component */
    .kpi-container {
        display: flex;
        align-items: center;
        gap: 12px;
        background: #FFFFFF;
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: 0 2px 8px rgba(14, 34, 72, 0.04);
        border: 1px solid #DCE6F2;
        min-height: 82px;
    }
    .kpi-icon-badge {
        width: 44px;
        height: 44px;
        border-radius: 10px;
        background-color: #E8F1FC;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        flex-shrink: 0;
    }
    .kpi-label {
        font-size: 11.5px;
        font-weight: 600;
        color: #64748B;
        margin-bottom: 2px;
    }
    .kpi-val {
        font-size: 17px;
        font-weight: 800;
        color: #0E2248;
        letter-spacing: -0.3px;
    }

    /* Sembunyikan Header default Streamlit agar bersih */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    #MainMenu, footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 5. SIDEBAR: BRAND LOGO & NAVIGASI
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <h1>CREMA</h1>
        <h2>COFFEE</h2>
        <p>Gandaria</p>
    </div>
    """, unsafe_allow_html=True)

    # Navigasi Menu Sesuai Mockup
    st.markdown("""
    <div class="nav-item nav-active">
        <span>🏠</span>
        <span>Overview</span>
    </div>
    <div class="nav-item nav-inactive">
        <span>📋</span>
        <span>Menu Engineering Matrix</span>
    </div>
    <div class="nav-item nav-inactive">
        <span>🏪</span>
        <span>Market Basket Analysis</span>
    </div>
    <div class="nav-item nav-inactive">
        <span>☁️</span>
        <span>Data Upload</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br><hr style='border-color: rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    st.caption("ℹ️ **Status Sistem:**")
    st.markdown("<span style='color: #4ADE80; font-size:12px;'>● ETL Warehouse Aktif</span>", unsafe_allow_html=True)
    st.caption("Fokus saat ini: **Tampilan Ringkasan (Overview)**")


# -----------------------------------------------------------------------------
# 6. HEADER UTAMA & FILTER KONTROL (SEJAJAR SEPERTI MOCKUP)
# -----------------------------------------------------------------------------
# Ambil opsi filter dari DB
min_db_date, max_db_date, category_options = load_filter_options()

# Baris Header: Judul di Kiri, Filter Tanggal & Kategori di Kanan
col_title, col_date, col_cat = st.columns([1.8, 1.2, 1.0])

with col_title:
    st.markdown("""
    <div style="padding-top: 6px;">
        <h1 style="font-size: 24px; font-weight: 800; color: #0E2248; margin: 0; letter-spacing: -0.5px;">
            SALES INTELLIGENCE DASHBOARD
        </h1>
    </div>
    """, unsafe_allow_html=True)

with col_date:
    date_val = st.date_input(
        "Pilih Rentang Tanggal",
        value=(min_db_date, max_db_date),
        min_value=min_db_date,
        max_value=max_db_date,
        label_visibility="collapsed",
        key="overview_date_picker"
    )

with col_cat:
    cat_choices = ["Semua Menu"] + category_options
    selected_category = st.selectbox(
        "Kategori Menu",
        options=cat_choices,
        index=0,
        label_visibility="collapsed",
        key="overview_cat_picker"
    )

# Validasi Tanggal
if isinstance(date_val, (tuple, list)) and len(date_val) == 2:
    start_filter, end_filter = date_val
    if start_filter > end_filter:
        st.warning("Tanggal awal tidak boleh melebihi tanggal akhir.")
        st.stop()
else:
    start_filter, end_filter = min_db_date, max_db_date

# -----------------------------------------------------------------------------
# 7. LOAD DATA SESUAI FILTER
# -----------------------------------------------------------------------------
kpis, df_trend, df_split, df_heat = load_overview_data(start_filter, end_filter, selected_category)

# Helper Format Angka Rupiah
def fmt_idr(amount):
    return f"Rp {amount:,.0f}".replace(",", ".")

def fmt_number(num):
    return f"{num:,.0f}".replace(",", ".")

def fmt_decimal(num, decimals=2):
    return f"{num:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# -----------------------------------------------------------------------------
# 8. KARTU 5 KPI UTAMA (TOP ROW)
# -----------------------------------------------------------------------------
st.write("") # Spasi vertikal kecil

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-icon-badge">🪙</div>
        <div>
            <div class="kpi-label">Total Revenue</div>
            <div class="kpi-val">{fmt_idr(kpis['revenue'])}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-icon-badge">🛍️</div>
        <div>
            <div class="kpi-label">Total Orders</div>
            <div class="kpi-val">{fmt_number(kpis['orders'])}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-icon-badge">🧾</div>
        <div>
            <div class="kpi-label">Average Order Value (AOV)</div>
            <div class="kpi-val">{fmt_idr(kpis['aov'])}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-icon-badge">🧺</div>
        <div>
            <div class="kpi-label">Basket Size</div>
            <div class="kpi-val">{fmt_decimal(kpis['basket_size'], 2)}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with c5:
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-icon-badge">📦</div>
        <div>
            <div class="kpi-label">Total Item Sold</div>
            <div class="kpi-val">{fmt_number(kpis['items_sold'])}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.write("") # Spasi


# -----------------------------------------------------------------------------
# 9. SECTION 1: BUSINESS PERFORMANCE (DUA GRAFIK GARIS)
# -----------------------------------------------------------------------------
with st.container():
    st.markdown("""
    <div class="section-card">
        <div class="section-title">Business Performance</div>
    """, unsafe_allow_html=True)

    col_bp1, col_bp2 = st.columns(2)

    # Chart 1: Revenue Trend
    with col_bp1:
        st.markdown("<div class='chart-box'><div class='chart-header'>Revenue Trend</div>", unsafe_allow_html=True)
        if not df_trend.empty:
            fig_rev = go.Figure()
            fig_rev.add_trace(go.Scatter(
                x=df_trend["period_label"],
                y=df_trend["monthly_revenue"],
                mode="lines+markers",
                name="Revenue",
                line=dict(color="#2563EB", width=2.5),
                marker=dict(size=7, color="#2563EB", symbol="circle"),
                hovertemplate="<b>%{x}</b><br>Revenue: Rp %{y:,.0f}<extra></extra>"
            ))
            fig_rev.update_layout(
                height=220,
                margin=dict(l=35, r=15, t=10, b=30),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(size=10)),
                xaxis=dict(
                    showgrid=False,
                    tickfont=dict(size=9, color="#64748B"),
                    linecolor="#E2E8F0"
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="#F1F5F9",
                    tickfont=dict(size=9, color="#64748B"),
                    tickprefix="Rp "
                )
            )
            st.plotly_chart(fig_rev, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Tidak ada data untuk periode ini.")
        st.markdown("</div>", unsafe_allow_html=True)

    # Chart 2: Average Order Value (AOV) Trend
    with col_bp2:
        st.markdown("<div class='chart-box'><div class='chart-header'>Average Order Value (AOV) Trend</div>", unsafe_allow_html=True)
        if not df_trend.empty:
            fig_aov = go.Figure()
            fig_aov.add_trace(go.Scatter(
                x=df_trend["period_label"],
                y=df_trend["aov"],
                mode="lines+markers",
                name="AOV",
                line=dict(color="#0D9488", width=2.5),
                marker=dict(size=7, color="#0D9488", symbol="circle"),
                hovertemplate="<b>%{x}</b><br>AOV: Rp %{y:,.0f}<extra></extra>"
            ))
            fig_aov.update_layout(
                height=220,
                margin=dict(l=35, r=15, t=10, b=30),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(size=10)),
                xaxis=dict(
                    showgrid=False,
                    tickfont=dict(size=9, color="#64748B"),
                    linecolor="#E2E8F0"
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="#F1F5F9",
                    tickfont=dict(size=9, color="#64748B"),
                    tickprefix="Rp "
                )
            )
            st.plotly_chart(fig_aov, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Tidak ada data untuk periode ini.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 10. SECTION 2: CUSTOMER BEHAVIOR (DONUT CHART & HEATMAP PEAK HOUR)
# -----------------------------------------------------------------------------
with st.container():
    st.markdown("""
    <div class="section-card">
        <div class="section-title">Customer Behavior</div>
    """, unsafe_allow_html=True)

    col_cb1, col_cb2 = st.columns(2)

    # Chart 3: Pola Waktu Kunjungan (Weekday vs Weekend)
    with col_cb1:
        st.markdown("<div class='chart-box'><div class='chart-header'>Pola Waktu Kunjungan (Weekday vs Weekend)</div>", unsafe_allow_html=True)
        if not df_split.empty:
            total_split_orders = df_split["total_orders"].sum()
            fig_donut = go.Figure(data=[go.Pie(
                labels=df_split["day_type"],
                values=df_split["total_orders"],
                hole=0.62,
                marker=dict(colors=["#3B82F6", "#8B5CF6"]),
                textinfo="label+percent",
                hoverinfo="label+value+percent",
                textposition="outside"
            )])
            # Teks di tengah Donut Chart
            fig_donut.update_layout(
                height=240,
                margin=dict(l=10, r=10, t=10, b=10),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, font=dict(size=10)),
                paper_bgcolor="rgba(0,0,0,0)",
                annotations=[
                    dict(
                        text=f"<span style='font-size:10px; color:#64748B;'>Total Orders</span><br><b style='font-size:16px; color:#0E2248;'>{fmt_number(total_split_orders)}</b>",
                        x=0.5, y=0.5,
                        font_size=12,
                        showarrow=False
                    )
                ]
            )
            st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Data waktu kunjungan kosong.")
        st.markdown("</div>", unsafe_allow_html=True)

    # Chart 4: Peak Hour Analysis (Heatmap Hari x Jam)
    with col_cb2:
        st.markdown("<div class='chart-box'><div class='chart-header'>Peak Hour Analysis</div>", unsafe_allow_html=True)
        if not df_heat.empty:
            # Siapkan matriks 7 hari x 24 jam
            days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            hours_order = list(range(24))

            pivot_heat = df_heat.pivot_table(
                index="day_name",
                columns="hour",
                values="total_orders",
                fill_value=0
            )
            # Pastikan urutan hari dan jam lengkap
            pivot_heat = pivot_heat.reindex(index=days_order, columns=hours_order, fill_value=0)

            fig_heat = go.Figure(data=go.Heatmap(
                z=pivot_heat.values,
                x=[f"{h}" for h in hours_order],
                y=days_order,
                colorscale=[
                    [0.0, "#F1F5F9"],
                    [0.15, "#BFDBFE"],
                    [0.4, "#60A5FA"],
                    [0.7, "#2563EB"],
                    [1.0, "#0E2248"]
                ],
                showscale=True,
                colorbar=dict(
                    orientation="h",
                    y=-0.25,
                    thickness=8,
                    len=0.8,
                    title=dict(text="Tingkat Keramaian (Lowest → Highest)", font=dict(size=9, color="#64748B")),
                    tickfont=dict(size=8, color="#64748B")
                ),
                hovertemplate="Hari: %{y}<br>Jam: %{x}:00<br>Total Orders: %{z:,}<extra></extra>"
            ))
            fig_heat.update_layout(
                height=240,
                margin=dict(l=60, r=10, t=10, b=45),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(
                    title="Jam (0 - 23)",
                    title_font=dict(size=9, color="#64748B"),
                    tickfont=dict(size=8, color="#64748B"),
                    showgrid=False
                ),
                yaxis=dict(
                    autorange="reversed",
                    tickfont=dict(size=9, color="#64748B"),
                    showgrid=False
                )
            )
            st.plotly_chart(fig_heat, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Data jam sibuk tidak ditemukan.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# 11. FITUR BANTUAN UNTUK PEMULA (DEBUG / INTIP DATA)
# -----------------------------------------------------------------------------
with st.expander("🛠️ Bantuan Debugging & Intip Data Mentah (Klik untuk melihat)", expanded=False):
    st.write("Jika Anda ingin memastikan angka di grafik cocok dengan isi tabel database:")
    st.write(f"- **Rentang Tanggal Terpilih:** {start_filter} s/d {end_filter}")
    st.write(f"- **Filter Menu:** {selected_category}")
    
    col_d1, col_d2 = st.columns(2)
    with col_d1:
        st.write("**Data Tren Bulanan:**")
        st.dataframe(df_trend, use_container_width=True)
    with col_d2:
        st.write("**Data Weekday vs Weekend:**")
        st.dataframe(df_split, use_container_width=True)