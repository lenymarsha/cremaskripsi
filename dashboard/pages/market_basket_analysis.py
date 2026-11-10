"""
pages/market_basket_analysis.py
===============================
Halaman MARKET BASKET ANALYSIS (MBA) - Crema Coffee Gandaria.
Menganalisis pola kombinasi pembelian produk dalam satu struk transaksi menggunakan algoritma Apriori.
Menyajikan analisis yang mudah dipahami orang awam dengan rekomendasi paket promosi kombo:
1. Penjelasan Sederhana Indikator Asosiasi (Support, Confidence, Lift Ratio)
2. Filter Interaktif Parameter Algoritma & Opsi Air Mineral
3. Tabel Aturan Asosiasi dan Kartu Rekomendasi Paket Bundling
"""

import streamlit as st
import pandas as pd
import numpy as np

from utils.queries import get_data_date_range, get_association_rules
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header(
    "Market Basket Analysis",
    subtitle="Pola Kombinasi Pembelian Pelanggan & Rekomendasi Paket Bundling Kombo (Apriori)"
)

# --------------------------------------------------------------------------------------
# 1. FILTER DATA SIDEBAR
# --------------------------------------------------------------------------------------
min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)


# --------------------------------------------------------------------------------------
# 2. PANDUAN RINGKAS UNTUK PENGGUNA (ORANG AWAM FRIENDLY)
# --------------------------------------------------------------------------------------
with st.expander("Panduan Sederhana: Cara Membaca Analisis Keranjang Belanja (MBA)", expanded=False):
    st.markdown(
        """
        **Apa itu Market Basket Analysis?**  
        Analisis ini melihat isi struk pembelian pelanggan yang memesan lebih dari satu item secara bersamaan.  
        Tujuannya adalah menemukan kombinasi menu yang paling sering dibeli barengan agar kafe dapat merancang **paket kombo hemat (bundling)** yang terbukti diminati pelanggan.

        **Arti 3 Indikator Utama:**
        - **Support (% Kemunculan Bersama):** Mengukur seberapa sering pasangan menu A dan B muncul bersamaan dari seluruh total transaksi kafe.
        - **Confidence (% Kepastian):** Seberapa besar kemungkinan pelanggan akan memesan menu B apabila mereka sudah memesan menu A.
        - **Lift Ratio (Kekuatan Hubungan):** Menunjukkan apakah kedua menu ini memang saling melengkapi atau hanya kebetulan.
          - **Lift > 1.0 (Hubungan Positif):** Pembelian menu A benar-benar mendorong pembelian menu B. Semakin tinggi angkanya, semakin cocok untuk dijadikan paket bundling!
          - **Lift = 1.0 (Netral):** Pembelian kedua menu bersifat acak / tidak saling mempengaruhi.
        """
    )


# --------------------------------------------------------------------------------------
# 3. PENGATURAN ANALISIS & FILTER AIR MINERAL
# --------------------------------------------------------------------------------------
st.markdown("### Pengaturan Analisis Kombinasi Menu")

col_opt_mba, col_slider = st.columns([1.5, 2.5])

with col_opt_mba:
    mineral_option_mba = st.radio(
        "Pilihan Analisis Air Mineral Kemasan:",
        options=["Sertakan Air Mineral", "Kecualikan Air Mineral (Hanya Menu Kafe)"],
        index=0,
        help="Pilih 'Kecualikan Air Mineral' agar aturan asosiasi murni fokus pada pasangan makanan dan minuman racikan kafe."
    )

with col_slider:
    min_lift_filter = st.slider(
        "Filter Kekuatan Hubungan Minimal (Min. Lift Ratio):",
        min_value=1.0,
        max_value=6.0,
        value=1.0,
        step=0.5,
        help="Semakin tinggi batas Lift Ratio, semakin selektif sistem menampilkan pasangan produk yang memiliki keterikatan paling kuat."
    )

st.caption(
    "Fakta Analisis: Dihitung secara otomatis pada transaksi penjualan resmi (`is_manual_entry = false`) "
    "untuk mengidentifikasi produk katalog yang dibeli bersamaan dalam satu struk transaksi."
)

# Ambil data aturan asosiasi dari database warehouse
raw_rules_df, total_trans, multi_trans = get_association_rules(
    filters,
    min_support_pct=0.30,
    min_confidence_pct=5.0,
    min_lift=min_lift_filter,
    min_pair_count=5
)

if total_trans == 0 or len(raw_rules_df) == 0:
    st.warning("Tidak ditemukan pola kombinasi menu yang memenuhi kriteria filter pada periode ini. Coba turunkan batas Min. Lift Ratio atau perluas rentang tanggal.")
    st.stop()

# Terapkan filter air mineral jika dipilih
rules_df = raw_rules_df.copy()
if mineral_option_mba == "Kecualikan Air Mineral (Hanya Menu Kafe)":
    mask_mineral = (
        rules_df["antecedent"].str.contains("MINERAL", case=False, na=False) |
        rules_df["consequent"].str.contains("MINERAL", case=False, na=False)
    )
    rules_df = rules_df[~mask_mineral].reset_index(drop=True)
    st.caption(f"Status Analisis: Air mineral kemasan disaring keluar. Menampilkan {len(rules_df)} aturan kombinasi murni makanan & minuman kafe.")
else:
    st.caption(f"Status Analisis: Air mineral kemasan disertakan. Menampilkan {len(rules_df)} aturan kombinasi dari seluruh katalog.")

if len(rules_df) == 0:
    st.info("Tidak ada aturan asosiasi tersisa setelah penyaringan air mineral. Coba turunkan batas Lift Ratio.")
    st.stop()

st.write("")

# --------------------------------------------------------------------------------------
# 4. RINGKASAN METRIK TRANSAKSI GABUNGAN
# --------------------------------------------------------------------------------------
st.markdown("### Ringkasan Transaksi Keranjang Belanja")

m1, m2, m3, m4 = st.columns(4)
with m1:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Total Transaksi Dianalisis</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{total_trans:,}</div>', unsafe_allow_html=True)
        st.caption("Struk transaksi resmi")
with m2:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Transaksi Multi-Item</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{multi_trans:,}</div>', unsafe_allow_html=True)
        pct_multi = (multi_trans / total_trans * 100) if total_trans > 0 else 0
        st.caption(f"{pct_multi:.1f}% pesanan gabungan")
with m3:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Pola Kombinasi Ditemukan</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{len(rules_df)} Aturan</div>', unsafe_allow_html=True)
        st.caption(f"Korelasi Lift ≥ {min_lift_filter:.1f}x")
with m4:
    with st.container(border=True):
        max_lift = rules_df["lift"].max()
        st.markdown('<div class="kpi-label">Kekuatan Asosiasi Tertinggi</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{max_lift:.2f}x</div>', unsafe_allow_html=True)
        st.caption("Keterikatan terkuat")

st.write("")

# --------------------------------------------------------------------------------------
# 5. TABEL ATURAN ASOSIASI (APRIORI)
# --------------------------------------------------------------------------------------
st.markdown("### Tabel Aturan Kombinasi Menu (Diurutkan dari Hubungan Terkuat)")
st.caption(
    "Pola disusun dalam bentuk logika belanja: **Jika Pelanggan Membeli Menu A, maka Cenderung Membeli Menu B**. "
    "Semakin tinggi nilai Lift Ratio, semakin kuat kedua menu ini saling melengkapi."
)

# Kotak Pencarian Pasangan Menu
cari_menu = st.text_input(
    "Cari Pasangan Menu Spesifik:",
    placeholder="Ketik nama menu, misal: AREN, MIE, TOAST, FRIES...",
)

display_rules = rules_df.copy()
if cari_menu:
    mask_search = (
        display_rules["antecedent"].str.contains(cari_menu, case=False, na=False) |
        display_rules["consequent"].str.contains(cari_menu, case=False, na=False)
    )
    display_rules = display_rules[mask_search]

table_show = display_rules[[
    "antecedent", "consequent", "support_pct", "confidence_pct", "lift", "count_ab"
]].copy()
table_show.columns = [
    "Jika Membeli Menu A", "Maka Juga Membeli Menu B", "Tingkat Kemunculan (Support)", "Tingkat Kepastian (Confidence)", "Kekuatan Hubungan (Lift)", "Frekuensi Bersama"
]
table_show["Tingkat Kemunculan (Support)"] = table_show["Tingkat Kemunculan (Support)"].apply(lambda v: f"{v:.2f}%")
table_show["Tingkat Kepastian (Confidence)"] = table_show["Tingkat Kepastian (Confidence)"].apply(lambda v: f"{v:.1f}%")
table_show["Kekuatan Hubungan (Lift)"] = table_show["Kekuatan Hubungan (Lift)"].apply(lambda v: f"{v:.2f}x")
table_show["Frekuensi Bersama"] = table_show["Frekuensi Bersama"].apply(lambda v: f"{v:,} pesanan")

st.caption(f"Menampilkan {len(table_show):,} dari {len(rules_df):,} pola kombinasi menu yang memenuhi filter.")
st.dataframe(table_show, hide_index=True, use_container_width=True, height=320)

st.write("")
st.divider()

# --------------------------------------------------------------------------------------
# 6. REKOMENDASI PAKET BUNDLING KOMBO PRAKTIS
# --------------------------------------------------------------------------------------
st.markdown("### Rekomendasi Paket Promosi Kombo (Bundling)")
st.caption(
    "Paket hemat yang direkomendasikan langsung berdasarkan kombinasi dengan nilai Lift Ratio tertinggi. "
    "Dapat digunakan kasir untuk penawaran langsung atau dibuatkan banner promo di meja."
)

top_combos = rules_df.head(4)
cols_b = st.columns(min(len(top_combos), 4))

for idx, (_, row) in enumerate(top_combos.iterrows()):
    with cols_b[idx % len(cols_b)]:
        with st.container(border=True):
            st.markdown(f'<div class="kpi-label">Ide Paket Kombo {idx+1}</div>', unsafe_allow_html=True)
            st.markdown(f"**{row['antecedent']}**<br>+ **{row['consequent']}**", unsafe_allow_html=True)
            st.write("")
            st.markdown(
                f'<span class="kpi-growth-up">Kekuatan Asosiasi: {row["lift"]:.2f}x</span>',
                unsafe_allow_html=True
            )
            st.caption(
                f"Tingkat Kepastian: **{row['confidence_pct']:.1f}%** pelanggan yang memesan {row['antecedent']} "
                f"juga memesan {row['consequent']}. Tercatat bersama dalam {row['count_ab']} struk transaksi."
            )
            st.caption("Saran: Tawarkan harga hemat bundling untuk meningkatkan rata-rata nilai transaksi (AOV).")

