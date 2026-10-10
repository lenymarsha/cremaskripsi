"""
app.py
======
Entry point utama untuk Sales Intelligence Dashboard Crema Coffee Gandaria.
Menyusun navigasi sidebar bersih, elegan, dan terstruktur sesuai alur analitik skripsi:
1. Overview (Ringkasan Eksekutif & 5 KPI Utama)
2. Sales Performance (Tren Penjualan Bulanan & AOV)
3. Customer Behavior (Pola Kunjungan, Peak Hour & Heatmap Jam x Hari)
4. Analisis Performa Menu (Item Movement Analysis & Menu Engineering Matrix)
5. Market Basket Analysis (Association Rules: Support, Confidence, Lift & Bundling)
6. Decision Center (Smart Insight & Sistem Rekomendasi Prioritas)
7. Raw Data & Export (Data Transaksi Bersih & Unduh CSV)

Jalankan dengan:
    streamlit run dashboard/app.py
"""

import streamlit as st

st.set_page_config(
    page_title="Crema Coffee - Sales Intelligence Dashboard",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

pages = [
    st.Page("Home.py", title="Dashboard Overview", icon="🏠", default=True),
    st.Page("pages/sales_performance.py", title="Sales Performance", icon="📈"),
    st.Page("pages/customer_insight.py", title="Customer Behavior", icon="👥"),
    st.Page("pages/menu_performance.py", title="Analisis Performa Menu", icon="☕"),
    st.Page("pages/market_basket_analysis.py", title="Market Basket Analysis", icon="🛒"),
    st.Page("pages/forecast_insight.py", title="Decision Center & Insight", icon="💡"),
    st.Page("pages/data_export.py", title="Raw Data & Export", icon="📤"),
]

nav = st.navigation(pages)
nav.run()