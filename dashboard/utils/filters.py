"""
utils/filters.py
================
Sistem Filter Data Terintegrasi untuk seluruh halaman dashboard.
Dirancang tahan gangguan (robust), mendukung pemilihan satu hari maupun rentang tanggal,
tombol pintas (preset), serta sinkronisasi otomatis antar halaman via st.session_state.
"""

import datetime as dt
import streamlit as st
from sqlalchemy import text
from utils.db import get_engine

engine = get_engine()


@st.cache_data(ttl=300)
def get_filter_options():
    """
    Mengambil opsi kategori dan metode pembayaran unik dari database warehouse.
    Di-cache selama 5 menit.
    """
    with engine.connect() as conn:
        categories = [r[0] for r in conn.execute(text(
            "SELECT DISTINCT product_category FROM warehouse.dim_product WHERE product_category IS NOT NULL ORDER BY 1"
        ))]
        payment_methods = [r[0] for r in conn.execute(text(
            "SELECT DISTINCT payment_method FROM warehouse.dim_payment WHERE payment_method IS NOT NULL ORDER BY 1"
        ))]
    return categories, payment_methods


def render_filters(min_date, max_date):
    """
    Menampilkan panel filter pada sidebar dengan mekanisme interaksi yang mudah dan stabil.
    """
    st.sidebar.markdown("### Filter Analisis")

    categories, payment_methods = get_filter_options()

    # Inisialisasi session state secara aman agar tidak reset saat pindah halaman
    if "filter_date_range" not in st.session_state:
        st.session_state["filter_date_range"] = (min_date, max_date)
    if "filter_categories" not in st.session_state:
        st.session_state["filter_categories"] = categories
    if "filter_payments" not in st.session_state:
        st.session_state["filter_payments"] = payment_methods
    if "filter_include_manual" not in st.session_state:
        st.session_state["filter_include_manual"] = True

    # 1. Pilihan Cepat Periode (Preset)
    st.sidebar.markdown("**Rentang Waktu:**")
    col_pre1, col_pre2 = st.sidebar.columns(2)
    with col_pre1:
        if st.button("Semua Data", use_container_width=True, key="btn_all_dates"):
            st.session_state["filter_date_range"] = (min_date, max_date)
            st.rerun()
    with col_pre2:
        if st.button("Tahun 2026", use_container_width=True, key="btn_2026_dates"):
            st.session_state["filter_date_range"] = (dt.date(2026, 1, 1), max_date)
            st.rerun()

    # Kalender Date Input
    raw_date_range = st.sidebar.date_input(
        "Pilih Tanggal Mulai dan Selesai:",
        value=st.session_state["filter_date_range"],
        min_value=min_date,
        max_value=max_date,
        key="filter_date_range",
        help="Klik tanggal awal, lalu klik tanggal akhir pada kalender. Anda juga bisa memilih tanggal yang sama untuk analisis harian."
    )

    # Penanganan aman pemilihan tanggal (mendukung 1 hari maupun 2 hari tanpa crash)
    if isinstance(raw_date_range, (list, tuple)):
        if len(raw_date_range) == 2:
            start_date, end_date = raw_date_range
            if start_date > end_date:
                start_date, end_date = end_date, start_date
        elif len(raw_date_range) == 1:
            start_date = end_date = raw_date_range[0]
            st.sidebar.caption(f"Menampilkan data untuk 1 hari: {start_date.strftime('%d %b %Y')}")
        else:
            start_date, end_date = min_date, max_date
    else:
        start_date = end_date = raw_date_range

    st.sidebar.markdown("---")

    # 2. Filter Kategori Menu dengan tombol pintas
    st.sidebar.markdown("**Kategori Menu:**")
    col_cat1, col_cat2 = st.sidebar.columns(2)
    with col_cat1:
        if st.button("Pilih Semua", key="btn_select_all_cats", use_container_width=True):
            st.session_state["filter_categories"] = categories
            st.rerun()
    with col_cat2:
        if st.button("Hapus Semua", key="btn_clear_cats", use_container_width=True):
            st.session_state["filter_categories"] = []
            st.rerun()

    selected_categories = st.sidebar.multiselect(
        "Daftar Kategori:",
        options=categories,
        key="filter_categories",
        placeholder="Pilih minimal 1 kategori..."
    )

    # 3. Filter Metode Pembayaran dengan tombol pintas
    st.sidebar.markdown("**Metode Pembayaran:**")
    col_pay1, col_pay2 = st.sidebar.columns(2)
    with col_pay1:
        if st.button("Pilih Semua", key="btn_select_all_pays", use_container_width=True):
            st.session_state["filter_payments"] = payment_methods
            st.rerun()
    with col_pay2:
        if st.button("Hapus Semua", key="btn_clear_pays", use_container_width=True):
            st.session_state["filter_payments"] = []
            st.rerun()

    selected_payments = st.sidebar.multiselect(
        "Daftar Pembayaran:",
        options=payment_methods,
        key="filter_payments",
        placeholder="Pilih minimal 1 metode..."
    )

    # 4. Transaksi Input Manual
    include_manual = st.sidebar.checkbox(
        "Sertakan Transaksi Input Manual Kasir",
        key="filter_include_manual",
        help="Centang untuk menyertakan transaksi yang diketik manual oleh kasir (misal pesanan khusus di luar menu resmi)."
    )

    st.sidebar.markdown("---")

    # Tombol Reset Seluruh Filter
    if st.sidebar.button("Reset Seluruh Filter", use_container_width=True, key="btn_reset_all"):
        st.session_state["filter_date_range"] = (min_date, max_date)
        st.session_state["filter_categories"] = categories
        st.session_state["filter_payments"] = payment_methods
        st.session_state["filter_include_manual"] = True
        st.rerun()

    # Validasi fallback jika kategori atau metode pembayaran kosong
    active_categories = selected_categories if selected_categories else categories
    active_payments = selected_payments if selected_payments else payment_methods

    if not selected_categories:
        st.sidebar.warning("Semua kategori dinonaktifkan. Menggunakan seluruh kategori sebagai acuan.")
    if not selected_payments:
        st.sidebar.warning("Semua metode pembayaran dinonaktifkan. Menggunakan seluruh metode sebagai acuan.")

    return {
        "start_date": start_date,
        "end_date": end_date,
        "categories": active_categories,
        "payment_methods": active_payments,
        "include_manual": include_manual,
    }
