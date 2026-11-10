# app.py
# Konfigurasi aplikasi dan navigasi Sales Intelligence Dashboard Crema Coffee Gandaria.

from pathlib import Path
import streamlit as st
from ui import inject_custom_css

# Konfigurasi halaman Streamlit
st.set_page_config(
    page_title="Sales Intelligence Dashboard | Crema Coffee Gandaria",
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

# Definisi navigasi empat halaman utama
overview_page = st.Page(
    "pages/overview.py",
    title="Overview",
    icon=":material/dashboard:",
    default=True
)

menu_performance_page = st.Page(
    "pages/menu_performance.py",
    title="Menu Engineering Matrix (MEM)",
    icon=":material/restaurant_menu:"
)

market_basket_page = st.Page(
    "pages/market_basket_analysis.py",
    title="Market Basket Analysis (MBA)",
    icon=":material/shopping_basket:"
)

data_management_page = st.Page(
    "pages/data_management.py",
    title="Data Management",
    icon=":material/database:"
)

nav = st.navigation([
    overview_page,
    menu_performance_page,
    market_basket_page,
    data_management_page
])

nav.run()

