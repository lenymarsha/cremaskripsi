# Halaman Market Basket Analysis: Penambangan asosiasi Apriori dan rekomendasi bundling.
# Design System "Espresso & Crema" (60/30/10) tanpa ungu/indigo.

import importlib
import pandas as pd
import streamlit as st

import config
importlib.reload(config)

import basket_analysis
importlib.reload(basket_analysis)

from basket_analysis import (
    mine_association_rules,
    filter_rules_by_category,
    generate_bundling_recommendations,
    merge_menu_variants,
    ADD_ON_MENU_ITEMS
)
from database import get_date_bounds, get_raw_market_basket_transactions
from filters import render_filter_bar
from metrics import (
    format_date_id,
    format_integer,
    format_decimal,
    format_title_case
)
from ui import inject_custom_css, render_executive_header, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# Header Halaman & Filter Sidebar
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Market Basket Analysis")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Market Basket Analysis",
    subtitle=f"Penambangan pola transaksi asosiasi Apriori dan rekomendasi paket bundling ({total_days} hari aktif)",
    meta_pills=filters["meta_pills"]
)

if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# Kontrol Filter Cakupan Menu: Pelacakan Menu Seasonal vs Reguler & Tipe Produk
col_seasonal, col_scope = st.columns([1.5, 1.5])
with col_seasonal:
    seasonal_scope = st.segmented_control(
        "Cakupan Menu Seasonal:",
        options=["Hanya Menu Reguler", "Semua Menu", "Hanya Menu Seasonal"],
        default="Hanya Menu Reguler",
        key="widget_mba_seasonal_scope",
        help="Pilih cakupan menu: 'Hanya Menu Reguler' (default standar kasir), 'Semua Menu' (termasuk menu musiman), atau 'Hanya Menu Seasonal'."
    )
    if not seasonal_scope:
        seasonal_scope = "Hanya Menu Reguler"

with col_scope:
    mba_scope = st.selectbox(
        "Cakupan Tipe Produk:",
        options=[
            "Semua Menu Aktif (Resmi + Add-on)",
            "Menu Resmi Saja (F&B Dapur & Barista)",
            "Menu Add-on Saja (Retail Olahraga)"
        ],
        index=0,
        help="Pilih cakupan produk yang dianalisis: 'Menu Resmi Saja' untuk fokus racikan F&B kafe, 'Semua Menu Aktif' untuk menyertakan produk add-on retail olahragawan, atau 'Menu Add-on Saja' untuk fokus produk pelengkap."
    )
if not mba_scope:
    mba_scope = "Semua Menu Aktif (Resmi + Add-on)"

# Keterangan aturan perhitungan Apriori dinamis sesuai cakupan
if seasonal_scope == "Hanya Menu Reguler":
    notice_text = (
        '<b>Aturan Analisis Keranjang Belanja (Hanya Menu Reguler):</b> Mengekstraksi seluruh transaksi resmi multi-item (tanpa INPUT MANUAL). '
        'Menu seasonal dan dead stock dikecualikan untuk memastikan rekomendasi bundling selalu tersedia setiap hari di dapur & bar.'
    )
elif seasonal_scope == "Semua Menu":
    notice_text = (
        '<b>Aturan Analisis Keranjang Belanja (Semua Menu):</b> Mengevaluasi seluruh transaksi multi-item termasuk varian menu musiman (seasonal) '
        'untuk mengidentifikasi korelasi belanja silang antara produk musiman dan menu reguler.'
    )
else:
    notice_text = (
        '<b>Aturan Analisis Keranjang Belanja (Khusus Menu Seasonal):</b> Menyaring khusus aturan asosiasi yang memuat '
        'minimal satu menu musiman (seasonal / promo event).'
    )

st.markdown(
    f'<div class="dashboard-notice-box">{notice_text}</div>',
    unsafe_allow_html=True
)

# Parameter resmi baku skripsi yang telah tervalidasi ilmiah:
# Titik siku elbow support k* >= 6 transaksi (0.37%), confidence minimal 5.0%, dan lift > 1.0
active_min_pair_count = int(config.APRIORI_MIN_PAIR_COUNT)
active_min_support = float(config.APRIORI_MIN_SUPPORT)
active_min_confidence = float(config.APRIORI_MIN_CONFIDENCE)
active_min_lift = float(config.APRIORI_MIN_LIFT)

# 1. Eksekusi Penambangan Aturan Apriori
raw_mba_df = get_raw_market_basket_transactions(
    start_date=start_date,
    end_date=end_date,
    payment_methods=filters["payment_methods"]
)

if raw_mba_df.empty:
    st.warning("Tidak ada transaksi penjualan resmi pada periode dan metode pembayaran yang dipilih.")
    st.stop()

# Flag pengecualian menu seasonal
exclude_seasonal_flag = (seasonal_scope == "Hanya Menu Reguler")

# Konsolidasi varian menu sejenis (Hot/Ice, Telur/Polos, Porsi) dan saring menu dead stock
raw_mba_df = merge_menu_variants(raw_mba_df, exclude_seasonal=exclude_seasonal_flag)

# Saring produk sesuai pilihan dropdown cakupan tipe produk
if mba_scope == "Menu Resmi Saja (F&B Dapur & Barista)":
    raw_mba_df = raw_mba_df[~raw_mba_df["product_name"].isin(ADD_ON_MENU_ITEMS)].copy()
elif mba_scope == "Menu Add-on Saja (Retail Olahraga)":
    raw_mba_df = raw_mba_df[raw_mba_df["product_name"].isin(ADD_ON_MENU_ITEMS)].copy()

all_rules_df, total_analyzed_orders, category_map = mine_association_rules(
    raw_df=raw_mba_df,
    min_support=active_min_support,
    min_confidence=active_min_confidence,
    min_lift=active_min_lift,
    min_pair_count=active_min_pair_count,
    exclude_seasonal=exclude_seasonal_flag
)

# Jika dipilih "Hanya Menu Seasonal", saring aturan yang melibatkan menu seasonal
if seasonal_scope == "Hanya Menu Seasonal" and not all_rules_df.empty:
    seas_set = {s.upper() for s in config.SEASONAL_MENU_ITEMS}
    is_seas_rule = all_rules_df["antecedent"].str.upper().isin(seas_set) | all_rules_df["consequent"].str.upper().isin(seas_set)
    all_rules_df = all_rules_df[is_seas_rule].copy()

visible_rules_df = filter_rules_by_category(
    rules_df=all_rules_df,
    product_category_map=category_map,
    selected_categories=filters["categories"]
)

if visible_rules_df.empty:
    st.info(
        "Tidak ada aturan asosiasi produk yang memenuhi ambang batas pada filter aktif. "
        "Saran: Perlebar rentang tanggal atau pilih lebih banyak kategori menu."
    )
    st.stop()

# 3 Mini-Stat Cards di Atas Tabel (Bagian 10)
max_lift = visible_rules_df["lift"].max() if not visible_rules_df.empty else 0.0
c_m1, c_m2, c_m3 = st.columns([1, 1, 1.4])
with c_m1:
    st.markdown(
        f'<div style="background-color:var(--surface); border:1px solid var(--border); border-radius:var(--radius-lg); padding:14px 18px;">'
        f'<div style="font-size:12px; color:var(--text-muted); font-weight:500;">Jumlah aturan asosiasi</div>'
        f'<div style="font-size:24px; font-weight:700; color:var(--text); margin-top:2px;">{len(visible_rules_df)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">aturan</span></div>'
        f'</div>', unsafe_allow_html=True
    )
with c_m2:
    st.markdown(
        f'<div style="background-color:var(--surface); border:1px solid var(--border); border-radius:var(--radius-lg); padding:14px 18px;">'
        f'<div style="font-size:12px; color:var(--text-muted); font-weight:500;">Total struk multi-item</div>'
        f'<div style="font-size:24px; font-weight:700; color:var(--text); margin-top:2px;">{format_integer(total_analyzed_orders)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">struk</span></div>'
        f'</div>', unsafe_allow_html=True
    )
with c_m3:
    st.markdown(
        f'<div style="background-color:var(--surface); border:1px solid var(--border); border-radius:var(--radius-lg); padding:14px 18px;">'
        f'<div style="font-size:12px; color:var(--text-muted); font-weight:500;">Kekuatan korelasi tertinggi</div>'
        f'<div style="font-size:24px; font-weight:700; color:var(--brand); margin-top:2px;">Lift {format_decimal(max_lift, 2)}x</div>'
        f'</div>', unsafe_allow_html=True
    )

st.write("")

# Tabel aturan asosiasi
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Tabel Aturan Asosiasi (Association Rules)</div>', unsafe_allow_html=True)

    st.caption(
        f"Ditemukan **{len(visible_rules_df)} aturan asosiasi** dari {format_integer(total_analyzed_orders)} total struk transaksi multi-item, "
        "diurutkan berdasarkan nilai Lift tertinggi."
    )

    table_display = visible_rules_df[[
        "antecedent", "consequent", "support", "confidence", "lift"
    ]].copy()

    table_display.insert(0, "No", range(1, len(table_display) + 1))

    # Terapkan Title Case pada Antecedent dan Consequent
    table_display["antecedent"] = table_display["antecedent"].apply(format_title_case)
    table_display["consequent"] = table_display["consequent"].apply(format_title_case)

    # Format persen untuk tampilan
    table_formatted = table_display.copy()
    table_formatted["support"] = table_formatted["support"] * 100
    table_formatted["confidence"] = table_formatted["confidence"] * 100

    column_config = {
        "No": st.column_config.NumberColumn("No", width="small"),
        "antecedent": st.column_config.TextColumn("Antecedent (Jika Pelanggan Membeli)"),
        "consequent": st.column_config.TextColumn("Consequent (Maka Cenderung Membeli)"),
        "support": st.column_config.NumberColumn("Support (%)", format="%.2f %%", help="Persentase kemunculan pasangan produk dari seluruh total nota."),
        "confidence": st.column_config.NumberColumn("Confidence (%)", format="%.1f %%", help="Peluang pembelian produk Consequent bila produk Antecedent dibeli."),
        "lift": st.column_config.NumberColumn("Lift Ratio", format="%.2f", help="Kekuatan korelasi; Lift > 1,0 menunjukkan hubungan saling melengkapi positif.")
    }

    st.dataframe(
        table_formatted,
        column_config=column_config,
        hide_index=True,
        width="stretch",
        height=min(420, 45 + len(table_formatted) * 35)
    )

st.write("")

# Rekomendasi paket bundling
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Rekomendasi Paket Bundling Menu (Siap Terap)</div>', unsafe_allow_html=True)
    st.caption(
        "Paket promo hemat yang direkomendasikan langsung berdasarkan aturan asosiasi antar-produk berbeda jenis. "
        "Menyajikan 3 kombinasi produk yang unik dan siap dijadikan materi promosi kasir untuk menaikkan Average Order Value (AOV)."
    )

    recs = generate_bundling_recommendations(visible_rules_df)

    if len(recs) >= 3:
        # Hierarki visual 3 kolom (1.4fr : 1fr : 1fr)
        c_b1, c_b2, c_b3 = st.columns([1.35, 1.0, 1.0])
        cols = [c_b1, c_b2, c_b3]
        
        badge_configs = [
            ("Korelasi terkuat", "Acuan: Lift tertinggi", "#8B5CF6", "rgba(139, 92, 246, 0.14)", True),
            ("Kepastian tertinggi", "Acuan: Confidence tertinggi", "#10B981", "rgba(16, 185, 129, 0.14)", False),
            ("Paling sering dibeli", "Acuan: Frekuensi riil tertinggi", "#2563EB", "rgba(37, 99, 235, 0.14)", False)
        ]
        
        for idx, rec in enumerate(recs[:3]):
            with cols[idx]:
                badge_title, acuan_text, badge_fg, badge_bg, is_hero = badge_configs[idx]
                ant_tc = format_title_case(rec["antecedent"])
                con_tc = format_title_case(rec["consequent"])
                
                title_font_size = "20px" if is_hero else "16px"
                card_bg = "var(--surface)"

                st.markdown(
                    f'<div style="background-color:{card_bg}; border:1px solid var(--border); border-radius:var(--radius-lg); padding:20px; display:flex; flex-direction:column; justify-content:space-between; min-height:220px; height:100%; box-sizing:border-box; box-shadow:var(--shadow-card);">'
                    f'<div>'
                    f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">'
                    f'<span style="background-color:{badge_bg}; color:{badge_fg}; font-size:11.5px; font-weight:700; padding:3px 9px; border-radius:var(--radius-sm);">{badge_title}</span>'
                    f'<span style="font-weight:700; color:var(--brand); font-size:13px;">Lift {format_decimal(rec["lift"], 2)}x</span>'
                    f'</div>'
                    f'<div style="font-size:12px; color:var(--text-muted); margin-bottom:8px;">{acuan_text}</div>'
                    f'<div style="font-family:var(--font-display); font-size:{title_font_size}; font-weight:700; color:var(--text); line-height:1.3; margin-bottom:8px;">'
                    f'{ant_tc} <span style="font-weight:400; color:var(--text-muted);">+</span> {con_tc}'
                    f'</div>'
                    f'<div style="font-size:13px; color:var(--text-muted); line-height:1.45; margin-bottom:14px;">{rec["desc"]}</div>'
                    f'</div>'
                    f'<div style="border-top:1px solid var(--border); padding-top:10px; display:flex; justify-content:space-between; font-size:12px; color:var(--text-muted);">'
                    f'<span>Confidence: <b style="color:var(--text);">{format_decimal(rec["confidence"]*100, 1)}%</b></span>'
                    f'<span>Support: <b style="color:var(--text);">{format_decimal(rec["support"]*100, 2)}%</b></span>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        st.write("")
        with st.expander("Metodologi Penentuan Paket Bundling", expanded=False):
            st.markdown(
                '<div style="font-size: 13px; color: var(--text-muted); line-height: 1.55;">'
                '<b>Dasar Pengukuran Metrik Paket Bundling:</b>'
                '<ul style="margin: 6px 0 0 16px; padding: 0;">'
                '<li><b>Korelasi Terkuat:</b> Diambil dari pasangan produk berlainan jenis dengan Lift tertinggi (asosiasi saling dorong paling kuat).</li>'
                '<li><b>Kepastian Tertinggi:</b> Diambil dari pasangan dengan Confidence tertinggi (pelanggan yang membeli produk A hampir pasti membeli produk B).</li>'
                '<li><b>Paling Sering Dibeli:</b> Diambil dari pasangan dengan Support transaksi riil terbanyak yang terjadi di kasir.</li>'
                '</ul>'
                '</div>',
                unsafe_allow_html=True
            )

    st.caption(
        f"Parameter Apriori baku skripsi: Ambang batas pasangan k ≥ {active_min_pair_count} transaksi, "
        f"Minimum Support = {format_decimal(active_min_support*100, 2)}%, "
        f"Minimum Confidence = {format_decimal(active_min_confidence*100, 1)}%, dan Syarat Lift > {format_decimal(active_min_lift, 1)}."
    )
