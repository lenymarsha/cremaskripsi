# Halaman Market Basket Analysis: Penambangan asosiasi Apriori dan rekomendasi bundling.
# Design System "Espresso & Crema" (60/30/10) tanpa ungu/indigo.

import importlib
import pandas as pd
import streamlit as st

import config
importlib.reload(config)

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

# Keterangan aturan perhitungan Apriori sesuai spesifikasi
st.markdown(
    '<div class="dashboard-notice-box">'
    '<b>Aturan Analisis Keranjang Belanja:</b> Algoritma Apriori mengekstraksi seluruh isi struk transaksi resmi multi-item (tanpa INPUT MANUAL). '
    'Varian suhu (Hot/Ice), telur, dan porsi telah dikonsolidasikan, serta menu musiman (seasonal) dan dead stock otomatis disaring keluar.'
    '</div>',
    unsafe_allow_html=True
)

# Pemilih Cakupan Menu Analisis (Filter Dropdown Tipe Produk)
col_scope, _ = st.columns([1.8, 1])
with col_scope:
    mba_scope = st.selectbox(
        "Cakupan Menu Analisis (Filter Tipe Produk):",
        options=[
            "Semua Menu Aktif (Resmi + Add-on)",
            "Menu Resmi Saja (F&B Dapur & Barista)",
            "Menu Add-on Saja (Retail Olahraga)"
        ],
        index=0,
        help="Pilih cakupan produk yang dianalisis: 'Menu Resmi Saja' untuk fokus racikan F&B kafe, 'Semua Menu Aktif' untuk menyertakan produk add-on retail olahragawan, atau 'Menu Add-on Saja' untuk fokus produk pelengkap. Menu seasonal dan dead stock otomatis disaring keluar."
    )
if not mba_scope:
    mba_scope = "Semua Menu Aktif (Resmi + Add-on)"

# Panel Pengaturan & Eksperimen Parameter Apriori Interaktif (Live Tuning)
with st.expander("⚙️ Panel Pengaturan Parameter Apriori (Eksperimen Interaktif)", expanded=False):
    st.markdown(
        "<div style='font-size:12.5px; color:var(--text-muted); margin-bottom:10px;'>"
        "Uji berbagai kombinasi ambang batas secara <i>real-time</i> tanpa me-restart server. "
        "Nilai awal (default) tersinkronisasi langsung dari <code>config.py</code>."
        "</div>",
        unsafe_allow_html=True
    )
    col_p1, col_p2, col_p3 = st.columns(3)
    
    # Antisipasi konversi nilai default dari config.py jika ditulis desimal (0.001) atau persen (0.1)
    raw_sup = float(config.APRIORI_MIN_SUPPORT)
    default_sup_pct = (raw_sup * 100.0) if raw_sup < 1.0 else min(raw_sup, 1.0)
    
    raw_conf = float(config.APRIORI_MIN_CONFIDENCE)
    default_conf_pct = (raw_conf * 100.0) if raw_conf <= 1.0 else min(raw_conf, 100.0)
    
    default_lift = float(config.APRIORI_MIN_LIFT)

    with col_p1:
        param_support_pct = st.slider(
            "Minimum Support (%)",
            min_value=0.01,
            max_value=1.00,
            value=float(min(max(default_sup_pct, 0.01), 1.00)),
            step=0.01,
            format="%.2f%%",
            help="Ambang persentase minimal kemunculan pasangan item dari total nota belanja multi-item."
        )
    with col_p2:
        param_confidence_pct = st.slider(
            "Minimum Confidence (%)",
            min_value=1.0,
            max_value=100.0,
            value=float(min(max(default_conf_pct, 1.0), 100.0)),
            step=1.0,
            format="%.1f%%",
            help="Tingkat kepastian: jika pelanggan membeli item A, seberapa persen kemungkinan membeli item B."
        )
    with col_p3:
        param_lift = st.slider(
            "Minimum Lift Ratio",
            min_value=1.0,
            max_value=10.0,
            value=float(min(max(default_lift, 1.0), 10.0)),
            step=0.1,
            format="%.1fx",
            help="Kekuatan asosiasi: Lift > 1.0 menandakan hubungan saling melengkapi (komplementer) positif."
        )

active_min_support = param_support_pct / 100.0
active_min_confidence = param_confidence_pct / 100.0
active_min_lift = param_lift

# 1. Eksekusi Penambangan Aturan Apriori
raw_mba_df = get_raw_market_basket_transactions(
    start_date=start_date,
    end_date=end_date,
    payment_methods=filters["payment_methods"]
)

if raw_mba_df.empty:
    st.warning("Tidak ada transaksi penjualan resmi pada periode dan metode pembayaran yang dipilih.")
    st.stop()

# Konsolidasi varian menu sejenis (Hot/Ice, Telur/Polos, Porsi) dan saring menu dead stock
raw_mba_df = merge_menu_variants(raw_mba_df)

# Saring produk sesuai pilihan dropdown cakupan menu
if mba_scope == "Menu Resmi Saja (F&B Dapur & Barista)":
    raw_mba_df = raw_mba_df[~raw_mba_df["product_name"].isin(ADD_ON_MENU_ITEMS)].copy()
elif mba_scope == "Menu Add-on Saja (Retail Olahraga)":
    raw_mba_df = raw_mba_df[raw_mba_df["product_name"].isin(ADD_ON_MENU_ITEMS)].copy()

all_rules_df, total_analyzed_orders, category_map = mine_association_rules(
    raw_df=raw_mba_df,
    min_support=active_min_support,
    min_confidence=active_min_confidence,
    min_lift=active_min_lift
)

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
    col_tbl_title, col_tbl_filter = st.columns([2, 1.2])
    with col_tbl_title:
        st.markdown('<div class="section-title" style="margin-top:0;">Tabel Aturan Asosiasi (Association Rules)</div>', unsafe_allow_html=True)
    with col_tbl_filter:
        st.write("")
        hide_similar_variants = st.checkbox(
            "Saring varian menu sejenis",
            value=False,
            help="Centang untuk menyaring pasangan menu yang merupakan variasi dari masakan yang sama (misal Mie Polos vs Mie Telur), sehingga fokus pada kombinasi lintas menu yang berbeda."
        )

    st.caption(
        f"Ditemukan **{len(visible_rules_df)} aturan asosiasi** dari {format_integer(total_analyzed_orders)} total struk transaksi multi-item, "
        "diurutkan berdasarkan nilai Lift tertinggi."
    )

    table_display = visible_rules_df[[
        "antecedent", "consequent", "support", "confidence", "lift"
    ]].copy()

    if hide_similar_variants:
        def is_diff_dish(row):
            clean_a = str(row["antecedent"]).upper().strip()
            clean_b = str(row["consequent"]).upper().strip()
            return not (clean_a in clean_b or clean_b in clean_a)
        table_display = table_display[table_display.apply(is_diff_dish, axis=1)].reset_index(drop=True)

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
        f"Parameter Apriori aktif: Minimum Support = {format_decimal(active_min_support*100, 2)}%, "
        f"Minimum Confidence = {format_decimal(active_min_confidence*100, 1)}%, Syarat Lift > {format_decimal(active_min_lift, 1)}."
    )
