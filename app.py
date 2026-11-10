# app.py
# Konfigurasi aplikasi dan navigasi Sales Intelligence Dashboard Crema Coffee Gandaria.
# Pendekatan Clean Business Intelligence (Anti-AI-Slop UI/UX).

from pathlib import Path
import streamlit as st
from ui import inject_custom_css, render_sidebar_theme_toggle

# Konfigurasi halaman Streamlit
st.set_page_config(
    page_title="Crema Coffee Sales Intelligence",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Injeksi CSS kustom
inject_custom_css()

# Logo kedai di sidebar
logo_path = Path("assets/crema_logo.svg")
icon_path = Path("assets/crema_icon.svg")
if logo_path.exists():
    st.logo(
        str(logo_path),
        icon_image=str(icon_path) if icon_path.exists() else None,
        size="large"
    )

# Definisi navigasi empat halaman utama (Nama ringkas & tidak terpotong di lebar 1366px)
overview_page = st.Page(
    "pages/overview.py",
    title="Ringkasan",
    icon=":material/dashboard:",
    default=True
)

menu_performance_page = st.Page(
    "pages/menu_performance.py",
    title="Performa Menu",
    icon=":material/restaurant_menu:"
)

market_basket_page = st.Page(
    "pages/market_basket_analysis.py",
    title="Menu Sering Dibeli Bareng",
    icon=":material/shopping_basket:"
)

data_management_page = st.Page(
    "pages/data_management.py",
    title="Data",
    icon=":material/database:"
)

nav = st.navigation([
    overview_page,
    menu_performance_page,
    market_basket_page,
    data_management_page
])

with st.sidebar:
    render_sidebar_theme_toggle()

nav.run()
