# app.py
# File utama untuk menjalankan aplikasi dashboard Crema Coffee Gandaria

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR / "core"))
sys.path.insert(0, str(ROOT_DIR / "etl_pipeline"))
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
from core.ui import inject_custom_css, render_sidebar_content

# Mengatur konfigurasi dasar tampilan halaman website
st.set_page_config(
    page_title="Crema Coffee Sales Intelligence",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Memasang gaya tampilan visual (CSS) agar antarmuka terlihat rapi dan elegan
inject_custom_css()

# Mendaftarkan setiap file halaman yang ada di dalam folder pages
halaman_ringkasan = st.Page(
    "pages/overview.py",
    title="Ringkasan",
    icon=":material/space_dashboard:",
    default=True
)

halaman_performa_menu = st.Page(
    "pages/menu_performance.py",
    title="Performa Menu",
    icon=":material/flatware:"
)

halaman_sering_dibeli_bareng = st.Page(
    "pages/market_basket_analysis.py",
    title="Sering Dibeli Bareng",
    icon=":material/shopping_basket:"
)

halaman_kelola_data = st.Page(
    "pages/data_management.py",
    title="Data",
    icon=":material/database:"
)

# Mengelompokkan semua objek halaman ke dalam satu list untuk navigasi aplikasi
daftar_semua_halaman = [
    halaman_ringkasan,
    halaman_performa_menu,
    halaman_sering_dibeli_bareng,
    halaman_kelola_data
]

# Menyiapkan dictionary agar fungsi sidebar dapat mengenali rute tiap halaman
kamus_halaman = {
    "overview": halaman_ringkasan,
    "menu": halaman_performa_menu,
    "mba": halaman_sering_dibeli_bareng,
    "data": halaman_kelola_data
}

# Mengatur navigasi Streamlit dengan posisi tersembunyi karena menu dibuat khusus di sidebar
navigasi_aplikasi = st.navigation(daftar_semua_halaman, position="hidden")

# Menampilkan logo, menu navigasi, kartu info data, dan tombol ganti tema di panel sidebar kiri
with st.sidebar:
    render_sidebar_content(kamus_halaman)

# Menjalankan halaman yang sedang aktif dipilih pengguna
navigasi_aplikasi.run()

