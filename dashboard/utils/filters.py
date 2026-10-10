"""
utils/filters.py
=================
Panel filter yang dipakai BERSAMA di semua halaman dashboard (ditaruh di sidebar).
Nilai filter disimpan otomatis lewat st.session_state (key= di tiap widget), jadi
kalau user pindah dari halaman Overview ke halaman lain, filter yang sudah dipilih
tetap kepakai -- tidak perlu pilih ulang.

Cara pakai di setiap halaman:
    from utils.filters import render_filters
    filters = render_filters(min_date, max_date)
    # filters berisi: start_date, end_date, categories, payment_methods, include_manual
"""

import streamlit as st
from sqlalchemy import text
from utils.db import get_engine

engine = get_engine()


@st.cache_data(ttl=300)
def get_filter_options():
    """Daftar kategori & metode pembayaran yang ada di warehouse -- dipakai
    sebagai opsi di multiselect. Di-cache 5 menit supaya tidak query ulang
    setiap kali user gerak-gerakin filter lain."""
    with engine.connect() as conn:
        categories = [r[0] for r in conn.execute(text(
            "SELECT DISTINCT product_category FROM warehouse.dim_product ORDER BY 1"
        ))]
        payment_methods = [r[0] for r in conn.execute(text(
            "SELECT DISTINCT payment_method FROM warehouse.dim_payment ORDER BY 1"
        ))]
    return categories, payment_methods


def render_filters(min_date, max_date):
    st.sidebar.header("🔍 Filter")

    categories, payment_methods = get_filter_options()

    date_range = st.sidebar.date_input(
        "Periode",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="filter_date_range",
    )

    selected_categories = st.sidebar.multiselect(
        "Kategori Menu",
        options=categories,
        default=st.session_state.get("filter_categories", categories),
        key="filter_categories",
    )

    selected_payments = st.sidebar.multiselect(
        "Metode Pembayaran",
        options=payment_methods,
        default=st.session_state.get("filter_payments", payment_methods),
        key="filter_payments",
    )

    include_manual = st.sidebar.checkbox(
        "Sertakan transaksi input manual",
        value=st.session_state.get("filter_include_manual", True),
        key="filter_include_manual",
        help="Transaksi yang diketik manual oleh kasir (mis. telur tambahan, es batu). "
             "Tetap revenue yang sah, tapi bukan bagian dari menu resmi.",
    )

    if st.sidebar.button("↺ Reset Filter"):
        for key in ["filter_date_range", "filter_categories", "filter_payments", "filter_include_manual"]:
            st.session_state.pop(key, None)
        st.rerun()

    # Kalau user baru pilih 1 tanggal (belum pilih tanggal akhir), jangan lanjut
    # dulu -- tunggu sampai date_range lengkap 2 elemen.
    if len(date_range) != 2:
        st.info("Pilih tanggal akhir periode di sidebar untuk melanjutkan.")
        st.stop()

    start_date, end_date = date_range
    if start_date > end_date:
        st.sidebar.error("Tanggal mulai harus sebelum tanggal akhir.")
        st.stop()

    if not selected_categories or not selected_payments:
        st.warning("Pilih minimal 1 kategori dan 1 metode pembayaran di sidebar.")
        st.stop()

    return {
        "start_date": start_date,
        "end_date": end_date,
        "categories": selected_categories,
        "payment_methods": selected_payments,
        "include_manual": include_manual,
    }