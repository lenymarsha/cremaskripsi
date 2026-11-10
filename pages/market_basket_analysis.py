# pages/market_basket_analysis.py
# Halaman Market Basket Analysis (MBA): Penambangan aturan asosiasi Apriori dan rekomendasi paket bundling produk.

import pandas as pd
import streamlit as st

import config
from basket_analysis import (
    mine_association_rules,
    filter_rules_by_category,
    generate_bundling_recommendations
)
from database import get_date_bounds, get_raw_market_basket_transactions
from filters import render_filter_bar
from metrics import (
    format_integer,
    format_decimal,
    format_title_case
)
from ui import inject_custom_css, render_executive_header, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# Header halaman dan filter sidebar
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Market Basket Analysis")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Market Basket Analysis (MBA)",
    subtitle=f"Penambangan pola transaksi asosiasi Apriori dan rekomendasi paket bundling menu ({total_days} hari aktif)",
    meta_pills=filters["meta_pills"]
)

if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# Keterangan parameter resmi skripsi
st.markdown(
    '<div class="dashboard-notice-box">'
    '<b>Metodologi Market Basket Analysis:</b> Menggunakan algoritma Apriori pada transaksi nota belanja multi-item '
    'dengan parameter baku skripsi: <b>k ≥ 6</b> (minimal 6 transaksi), <b>Min. Support = 0,30%</b>, '
    '<b>Min. Confidence = 5,0%</b>, dan <b>Lift > 1,0</b>. Varian suhu dan topping dikonsolidasikan serta menu seasonal disaring keluar.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")

# 1. Mengambil data transaksi dan menambang aturan asosiasi
transactions_df = get_raw_market_basket_transactions(
    start_date=start_date,
    end_date=end_date,
    payment_methods=filters["payment_methods"]
)

# Jalankan algoritma Apriori dengan parameter baku skripsi
rules_df, total_multi_orders, category_map = mine_association_rules(
    transactions_df=transactions_df,
    min_pair_count=config.APRIORI_MIN_PAIR_COUNT,
    min_support=config.APRIORI_MIN_SUPPORT,
    min_confidence=config.APRIORI_MIN_CONFIDENCE,
    min_lift=config.APRIORI_MIN_LIFT,
    filter_active_scope="Semua Menu Aktif (Resmi + Add-on)"
)

# Saring aturan berdasarkan kategori yang dipilih pada filter
visible_rules_df = filter_rules_by_category(
    rules_df=rules_df,
    category_map=category_map,
    selected_categories=filters["categories"],
    product_category_map=category_map
)

# Ringkasan KPI MBA
st.markdown('<div class="section-title">Ringkasan Analisis Asosiasi</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="font-size:12px; font-weight:700; color:#2563EB; margin-bottom:4px;">TOTAL ATURAN VALID</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{len(visible_rules_df)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">aturan</span></div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Memenuhi seluruh kriteria</div>'
        f'</div>', unsafe_allow_html=True
    )
with c2:
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="font-size:12px; font-weight:700; color:#10B981; margin-bottom:4px;">TRANSAKSI MULTI-ITEM</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{format_integer(total_multi_orders)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">struk</span></div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Dasar populasi keranjang belanja</div>'
        f'</div>', unsafe_allow_html=True
    )
with c3:
    max_lift = visible_rules_df["lift"].max() if not visible_rules_df.empty else 0.0
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="font-size:12px; font-weight:700; color:#8B5CF6; margin-bottom:4px;">LIFT RATIO TERTINGGI</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{format_decimal(max_lift, 2)}x</div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Kekuatan asosiasi terkuat</div>'
        f'</div>', unsafe_allow_html=True
    )
with c4:
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="font-size:12px; font-weight:700; color:#F59E0B; margin-bottom:4px;">AMBANG MINIMAL (k)</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">≥ 6 <span style="font-size:12px; font-weight:500; color:var(--text-muted);">transaksi</span></div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Batas eliminasi kneedle elbow</div>'
        f'</div>', unsafe_allow_html=True
    )

st.write("")

# 2. Rekomendasi Paket Bundling Menu
st.markdown('<div class="section-title">Rekomendasi Paket Bundling Menu</div>', unsafe_allow_html=True)
st.caption("Paket bundling strategis yang dirumuskan dari aturan asosiasi dengan nilai Lift Ratio dan frekuensi transaksi tertinggi.")

bundling_recommendations = generate_bundling_recommendations(visible_rules_df)

if bundling_recommendations:
    b_cols = st.columns(min(len(bundling_recommendations), 3))
    for idx, (b_col, item) in enumerate(zip(b_cols, bundling_recommendations[:3])):
        with b_col:
            pkg_name = f"{item['antecedent']} + {item['consequent']}"
            pkg_desc = item.get("desc", item.get("type", "Paket bundling rekomendasi"))
            st.markdown(
                f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:18px; height:100%; box-shadow:var(--shadow-card);">'
                f'<div style="font-size:11px; font-weight:700; color:#2563EB; letter-spacing:0.05em; margin-bottom:6px;">REKOMENDASI #{idx+1}</div>'
                f'<div style="font-size:15px; font-weight:700; color:var(--text); margin-bottom:8px;">{pkg_name}</div>'
                f'<div style="font-size:12.5px; color:var(--text-muted); line-height:1.5; margin-bottom:12px;">{pkg_desc}</div>'
                f'<div style="display:flex; justify-content:space-between; font-size:12px; border-top:1px solid var(--border); padding-top:10px;">'
                f'<span><b>Lift:</b> {format_decimal(item["lift"], 2)}x</span>'
                f'<span><b>Support:</b> {format_decimal(item["support"] * 100, 2)}%</span>'
                f'<span><b>Conf:</b> {format_decimal(item["confidence"] * 100, 1)}%</span>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )
else:
    st.info("Tidak ada kombinasi bundling yang memenuhi syarat pada filter ini.")

st.write("")

# 3. Tabel Detail Seluruh Aturan Asosiasi Apriori
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Tabel Aturan Asosiasi (Association Rules)</div>', unsafe_allow_html=True)

    col_search, _ = st.columns([2.5, 1.5])
    with col_search:
        search_kw = st.text_input("Cari produk dalam aturan:", placeholder="Ketik nama produk...", key="search_rule_input")

    filtered_rules = visible_rules_df.copy()
    if search_kw:
        filtered_rules = filtered_rules[
            filtered_rules["antecedent"].str.contains(search_kw, case=False, na=False) |
            filtered_rules["consequent"].str.contains(search_kw, case=False, na=False)
        ]

    if filtered_rules.empty:
        st.info("Tidak ada aturan asosiasi yang cocok dengan pencarian.")
    else:
        table_df = pd.DataFrame()
        table_df["Item Pembelian (Antecedent)"] = filtered_rules["antecedent"]
        table_df["Item Rekomendasi (Consequent)"] = filtered_rules["consequent"]
        table_df["Jumlah Pasangan (k)"] = filtered_rules["pair_count"].apply(format_integer)
        table_df["Support (%)"] = filtered_rules["support"].apply(lambda s: f"{s * 100:.2f}%")
        table_df["Confidence (%)"] = filtered_rules["confidence"].apply(lambda c: f"{c * 100:.2f}%")
        table_df["Lift Ratio"] = filtered_rules["lift"].apply(lambda l: f"{l:.2f}")

        st.dataframe(
            table_df,
            width="stretch",
            hide_index=True
        )
        st.caption(f"Menampilkan **{len(table_df)}** aturan asosiasi yang telah divalidasi.")
