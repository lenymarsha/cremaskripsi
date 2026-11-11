# app.py
# Konfigurasi aplikasi dan navigasi Sales Intelligence Dashboard Crema Coffee Gandaria.
# Clean Business Intelligence terpadu dengan design tokens Petrol (Light & Dark),
# routing 4 halaman aktif, filter dock reaktif, dan backend database SQLite.

from pathlib import Path
import streamlit as st
from ui import inject_custom_css, render_sidebar_content

# Konfigurasi halaman Streamlit
st.set_page_config(
    page_title="Crema Coffee Sales Intelligence",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Injeksi CSS kustom terpadu
inject_custom_css()

# Definisi navigasi empat halaman utama
overview_page = st.Page(
    "pages/overview.py",
    title="Ringkasan",
    icon=":material/space_dashboard:",
    default=True
)

menu_performance_page = st.Page(
    "pages/menu_performance.py",
    title="Performa Menu",
    icon=":material/restaurant_menu:"
)

market_basket_page = st.Page(
    "pages/market_basket_analysis.py",
    title="Sering Dibeli Bareng",
    icon=":material/shopping_basket:"
)

data_management_page = st.Page(
    "pages/data_management.py",
    title="Data",
    icon=":material/database:"
)

pages_dict = {
    "overview": overview_page,
    "menu": menu_performance_page,
    "mba": market_basket_page,
    "data": data_management_page
}

# Sembunyikan navigasi default Streamlit agar digantikan oleh sidebar kustom kita
nav = st.navigation([
    overview_page,
    menu_performance_page,
    market_basket_page,
    data_management_page
], position="hidden")

# Render sidebar kustom dengan brand, link halaman, kartu data terakhir, dan toggle tema 3D
with st.sidebar:
    render_sidebar_content(pages_dict)

# Jalankan halaman aktif
nav.run()
