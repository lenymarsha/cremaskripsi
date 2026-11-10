# Halaman Market Basket Analysis: Penambangan asosiasi Apriori dan rekomendasi bundling.
# Pendekatan "Business User Friendly Dashboard" dengan Design System "Espresso & Crema".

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
)
from database import get_date_bounds, get_raw_market_basket_transactions
from filters import render_filter_bar
from metrics import (
    format_integer,
    format_decimal,
    format_title_case,
)
from ui import inject_custom_css, render_executive_header, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# 1. Header Halaman & Filter Sidebar
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Market Basket Analysis")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Market Basket Analysis",
    subtitle="Analisis produk yang dibeli bersamaan untuk membantu memahami kebiasaan belanja pelanggan dan menemukan peluang paket bundling.",
    meta_pills=filters["meta_pills"]
)

if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di sidebar untuk menampilkan data.")
    st.stop()

# 2. Penjelasan Singkat: Apa yang Bisa Kita Ketahui?
st.markdown(
    '<div class="dashboard-notice-box" style="margin-bottom: 20px;">'
    '<div style="font-weight: 700; font-size: 14px; margin-bottom: 6px; color: var(--text);">Apa yang Bisa Kita Ketahui?</div>'
    '<div style="font-size: 13px; line-height: 1.55; color: var(--text-muted);">'
    'Market Basket Analysis digunakan untuk mengetahui produk yang cenderung dibeli secara bersamaan dalam satu transaksi.<br>'
    'Informasi ini dapat membantu Crema Coffee:'
    '<ol style="margin: 6px 0 0 18px; padding: 0;">'
    '<li><b>Mengetahui kombinasi produk</b> yang sering muncul dalam pembelian pelanggan.</li>'
    '<li><b>Mengidentifikasi produk</b> yang memiliki hubungan pembelian relatif kuat.</li>'
    '<li><b>Menentukan peluang promosi</b> dan paket bundling berdasarkan kebiasaan belanja pelanggan.</li>'
    '</ol>'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

# Parameter resmi baku skripsi yang telah tervalidasi ilmiah:
# Ambang batas k >= 6 transaksi (0.37%), confidence minimal 5.0%, dan lift > 1.0
active_min_pair_count = int(config.APRIORI_MIN_PAIR_COUNT)
active_min_support = float(config.APRIORI_MIN_SUPPORT)
active_min_confidence = float(config.APRIORI_MIN_CONFIDENCE)
active_min_lift = float(config.APRIORI_MIN_LIFT)

# Eksekusi Penambangan Aturan Apriori
raw_mba_df = get_raw_market_basket_transactions(
    start_date=start_date,
    end_date=end_date,
    payment_methods=filters["payment_methods"]
)

if raw_mba_df.empty:
    st.warning("Tidak ada transaksi penjualan resmi pada periode dan metode pembayaran yang dipilih.")
    st.stop()

# Konsolidasi varian menu sejenis dan eliminasi menu musiman/dead stock
raw_mba_df = merge_menu_variants(raw_mba_df, exclude_seasonal=True)

all_rules_df, total_analyzed_orders, category_map = mine_association_rules(
    raw_df=raw_mba_df,
    min_support=active_min_support,
    min_confidence=active_min_confidence,
    min_lift=active_min_lift,
    min_pair_count=active_min_pair_count,
    exclude_seasonal=True
)

visible_rules_df = filter_rules_by_category(
    rules_df=all_rules_df,
    product_category_map=category_map,
    selected_categories=filters["categories"]
)

if visible_rules_df.empty:
    st.info(
        "Belum ditemukan pola pembelian yang memenuhi kriteria ambang batas pada filter aktif. "
        "Saran: Perlebar rentang tanggal analisis atau pilih lebih banyak kategori menu pada filter sidebar."
    )
    st.stop()

# 3. Kartu Ringkasan KPI (Hasil Analisis Pola Pembelian)
max_lift = visible_rules_df["lift"].max() if not visible_rules_df.empty else 0.0

c1, c2, c3 = st.columns([1, 1, 1.25])

with c1:
    st.markdown(
        f'<div style="background-color:var(--surface); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px 18px; min-height:130px; display:flex; flex-direction:column; justify-content:space-between; box-shadow:var(--shadow-card);">'
        f'<div>'
        f'<div style="font-size:12px; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.5px;">Pola Pembelian Ditemukan</div>'
        f'<div style="font-size:26px; font-weight:700; color:var(--text); margin:4px 0;">{len(visible_rules_df)} <span style="font-size:13px; font-weight:500; color:var(--text-muted);">aturan</span></div>'
        f'</div>'
        f'<div style="font-size:12px; color:var(--text-muted); line-height:1.4;">Ditemukan {len(visible_rules_df)} pola hubungan pembelian antarproduk dari transaksi yang dianalisis.</div>'
        f'</div>',
        unsafe_allow_html=True
    )

with c2:
    st.markdown(
        f'<div style="background-color:var(--surface); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px 18px; min-height:130px; display:flex; flex-direction:column; justify-content:space-between; box-shadow:var(--shadow-card);">'
        f'<div>'
        f'<div style="font-size:12px; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.5px;">Transaksi dengan Lebih dari Satu Produk</div>'
        f'<div style="font-size:26px; font-weight:700; color:var(--text); margin:4px 0;">{format_integer(total_analyzed_orders)} <span style="font-size:13px; font-weight:500; color:var(--text-muted);">transaksi</span></div>'
        f'</div>'
        f'<div style="font-size:12px; color:var(--text-muted); line-height:1.4;">Jumlah struk yang berisi lebih dari satu jenis produk dan digunakan dalam analisis.</div>'
        f'</div>',
        unsafe_allow_html=True
    )

with c3:
    st.markdown(
        f'<div style="background-color:var(--surface); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px 18px; min-height:130px; display:flex; flex-direction:column; justify-content:space-between; box-shadow:var(--shadow-card);">'
        f'<div>'
        f'<div style="font-size:12px; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.5px;">Hubungan Pembelian Terkuat</div>'
        f'<div style="font-size:26px; font-weight:700; color:var(--brand); margin:4px 0;">Lift {format_decimal(max_lift, 2)}x</div>'
        f'</div>'
        f'<div style="font-size:12px; color:var(--text-muted); line-height:1.4;">Pasangan produk dengan hubungan pembelian relatif paling kuat dibandingkan tingkat pembelian normalnya (Lift &gt; 1,0).</div>'
        f'</div>',
        unsafe_allow_html=True
    )

st.write("")

# 4. Bagian INSIGHT UTAMA (Temuan Utama dari Pola Pembelian)
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Temuan Utama dari Pola Pembelian</div>', unsafe_allow_html=True)
    st.caption("Ringkasan temuan kunci dari pola keranjang belanja pelanggan untuk mendukung evaluasi bisnis.")

    # Hitung insight secara dinamis dari data aktual visible_rules_df
    # Insight 1: Hubungan Pembelian Terkuat (Highest Lift)
    rule_top_lift = visible_rules_df.sort_values(by=["lift", "confidence"], ascending=[False, False]).iloc[0]
    ant_lift = format_title_case(rule_top_lift["antecedent"])
    con_lift = format_title_case(rule_top_lift["consequent"])
    lift_val = rule_top_lift["lift"]
    supp_lift = rule_top_lift["support"]

    # Insight 2: Pasangan yang Paling Sering Dibeli Bersamaan (Highest Support)
    pair_lift_set = {rule_top_lift["antecedent"], rule_top_lift["consequent"]}
    df_supp_candidates = visible_rules_df[
        ~visible_rules_df.apply(lambda r: {r["antecedent"], r["consequent"]} == pair_lift_set, axis=1)
    ]
    if df_supp_candidates.empty:
        rule_top_supp = visible_rules_df.sort_values(by=["support", "lift"], ascending=[False, False]).iloc[0]
    else:
        rule_top_supp = df_supp_candidates.sort_values(by=["support", "lift"], ascending=[False, False]).iloc[0]

    ant_supp = format_title_case(rule_top_supp["antecedent"])
    con_supp = format_title_case(rule_top_supp["consequent"])
    supp_val = rule_top_supp["support"]
    lift_supp = rule_top_supp["lift"]
    count_supp = int(rule_top_supp.get("pair_count", round(supp_val * total_analyzed_orders)))

    # Insight 3: Peluang Promosi (Tingkat Kepastian / Peluang Pembelian Produk Kedua Tertinggi)
    used_pairs = [pair_lift_set, {rule_top_supp["antecedent"], rule_top_supp["consequent"]}]
    df_promo_candidates = visible_rules_df[
        ~visible_rules_df.apply(lambda r: any({r["antecedent"], r["consequent"]} == p for p in used_pairs), axis=1)
    ]
    if df_promo_candidates.empty:
        df_promo_candidates = visible_rules_df

    rule_promo = df_promo_candidates.sort_values(by=["confidence", "lift"], ascending=[False, False]).iloc[0]
    ant_promo = format_title_case(rule_promo["antecedent"])
    con_promo = format_title_case(rule_promo["consequent"])
    lift_promo = rule_promo["lift"]
    conf_promo = rule_promo["confidence"]

    in_col1, in_col2, in_col3 = st.columns(3)

    with in_col1:
        st.markdown(
            f'<div style="background-color:var(--surface); border:1px solid var(--border); border-left:4px solid var(--brand); border-radius:var(--radius-md); padding:14px 16px; height:100%; box-sizing:border-box;">'
            f'<div style="font-size:11px; font-weight:700; color:var(--brand); text-transform:uppercase; letter-spacing:0.5px; margin-bottom:4px;">Insight 1 – Hubungan Terkuat</div>'
            f'<div style="font-size:15px; font-weight:700; color:var(--text); margin-bottom:6px;">{ant_lift} &amp; {con_lift}</div>'
            f'<div style="font-size:12.5px; color:var(--text); line-height:1.5;">'
            f'Pasangan ini memiliki kekuatan hubungan pembelian relatif paling kuat dengan nilai <b>Lift {format_decimal(lift_val, 2)}x</b> '
            f'(muncul pada {format_decimal(supp_lift * 100, 2)}% transaksi). '
            f'Pelanggan yang memesan {ant_lift} hampir <b>{format_decimal(lift_val, 1)} kali lipat</b> lebih cenderung memesan {con_lift} dibandingkan pembelian normal tanpa hubungan.'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    with in_col2:
        st.markdown(
            f'<div style="background-color:var(--surface); border:1px solid var(--border); border-left:4px solid #10B981; border-radius:var(--radius-md); padding:14px 16px; height:100%; box-sizing:border-box;">'
            f'<div style="font-size:11px; font-weight:700; color:#10B981; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:4px;">Insight 2 – Paling Sering Bersamaan</div>'
            f'<div style="font-size:15px; font-weight:700; color:var(--text); margin-bottom:6px;">{ant_supp} &amp; {con_supp}</div>'
            f'<div style="font-size:12.5px; color:var(--text); line-height:1.5;">'
            f'Kombinasi ini paling sering muncul secara nyata di kasir, yaitu pada <b>{format_decimal(supp_val * 100, 2)}%</b> dari seluruh transaksi multi-item ({format_integer(count_supp)} struk). '
            f'Dengan <b>Lift {format_decimal(lift_supp, 2)}x</b>, pasangan ini merupakan duet yang paling umum menyertai pesanan pelanggan.'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    with in_col3:
        st.markdown(
            f'<div style="background-color:var(--surface); border:1px solid var(--border); border-left:4px solid #F59E0B; border-radius:var(--radius-md); padding:14px 16px; height:100%; box-sizing:border-box;">'
            f'<div style="font-size:11px; font-weight:700; color:#D97706; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:4px;">Insight 3 – Peluang Promosi</div>'
            f'<div style="font-size:15px; font-weight:700; color:var(--text); margin-bottom:6px;">{ant_promo} &rarr; {con_promo}</div>'
            f'<div style="font-size:12.5px; color:var(--text); line-height:1.5;">'
            f'Peluang pembelian produk kedua mencapai <b>{format_decimal(conf_promo * 100, 1)}%</b> dengan <b>Lift {format_decimal(lift_promo, 2)}x</b>. '
            f'Tingkat kepastian ini mengindikasikan peluang upselling yang sangat baik bagi kasir untuk menawarkan {con_promo} saat pelanggan memesan {ant_promo}.'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True
        )

st.write("")

# 5. Tabel Pola Pembelian Produk (Aturan Asosiasi)
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Tabel Pola Pembelian Produk (Aturan Asosiasi)</div>', unsafe_allow_html=True)
    st.caption(
        f"Ditemukan **{len(visible_rules_df)} pola pembelian** dari {format_integer(total_analyzed_orders)} struk multi-item. "
        "Diurutkan berdasarkan kekuatan hubungan pembelian tertinggi."
    )

    table_display = visible_rules_df[[
        "antecedent", "consequent", "support", "confidence", "lift"
    ]].copy()

    table_display.insert(0, "No.", range(1, len(table_display) + 1))
    table_display["Jika membeli"] = table_display["antecedent"].apply(format_title_case)
    table_display["Produk yang cenderung dibeli bersama"] = table_display["consequent"].apply(format_title_case)
    table_display["Seberapa sering terjadi"] = table_display["support"] * 100
    table_display["Peluang membeli produk kedua"] = table_display["confidence"] * 100
    table_display["Kekuatan hubungan"] = table_display["lift"]

    table_final = table_display[[
        "No.",
        "Jika membeli",
        "Produk yang cenderung dibeli bersama",
        "Seberapa sering terjadi",
        "Peluang membeli produk kedua",
        "Kekuatan hubungan"
    ]]

    column_config = {
        "No.": st.column_config.NumberColumn("No.", width="small"),
        "Jika membeli": st.column_config.TextColumn("Jika membeli"),
        "Produk yang cenderung dibeli bersama": st.column_config.TextColumn("Produk yang cenderung dibeli bersama"),
        "Seberapa sering terjadi": st.column_config.NumberColumn(
            "Seberapa sering terjadi",
            format="%.2f %%",
            help="Persentase kemunculan pasangan produk dari seluruh total nota multi-item (Support)."
        ),
        "Peluang membeli produk kedua": st.column_config.NumberColumn(
            "Peluang membeli produk kedua",
            format="%.1f %%",
            help="Peluang pelanggan membeli produk kedua jika produk pertama dibeli (Confidence)."
        ),
        "Kekuatan hubungan": st.column_config.NumberColumn(
            "Kekuatan hubungan",
            format="%.2f",
            help="Kekuatan hubungan pembelian dibandingkan pembelian terpisah; nilai di atas 1,0 menunjukkan hubungan saling melengkapi positif (Lift)."
        ),
    }

    st.dataframe(
        table_final,
        column_config=column_config,
        hide_index=True,
        width="stretch",
        height=min(420, 45 + len(table_final) * 35)
    )

    st.markdown(
        '<div style="font-size:12px; color:var(--text-muted); margin-top:6px;">'
        '<i>Catatan: Diurutkan berdasarkan kekuatan hubungan pembelian tertinggi. Nilai Lift di atas 1,0 menandakan kedua produk saling melengkapi secara positif.</i>'
        '</div>',
        unsafe_allow_html=True
    )

    # 6. Expander Panduan Membaca Tabel
    with st.expander("Bagaimana Cara Membaca Tabel Ini?", expanded=False):
        row_sample = visible_rules_df.iloc[0]
        s_ant = format_title_case(row_sample["antecedent"])
        s_con = format_title_case(row_sample["consequent"])
        s_supp = row_sample["support"] * 100
        s_conf = row_sample["confidence"] * 100
        s_lift = row_sample["lift"]
        s_count = int(row_sample.get("pair_count", round(row_sample["support"] * total_analyzed_orders)))

        st.markdown(
            f"""
**Penjelasan Istilah Kolom:**
- **Jika membeli:** Produk yang menjadi titik awal dalam pola pembelian (produk pertama yang dipesan pelanggan).
- **Produk yang cenderung dibeli bersama:** Produk lain yang ditemukan muncul bersamaan dalam struk transaksi yang sama.
- **Seberapa sering terjadi (Support):** Menunjukkan berapa persen dari seluruh transaksi multi-item yang memuat kedua produk tersebut secara bersamaan.
- **Peluang membeli produk kedua (Confidence):** Menunjukkan berapa persen transaksi yang memuat produk pertama juga memuat produk kedua.
- **Kekuatan hubungan (Lift):** Menunjukkan seberapa kuat kedua produk muncul bersama dibandingkan jika keduanya dibeli secara independen (terpisah). Nilai Lift di atas 1,0 menunjukkan hubungan saling melengkapi yang positif.

---

**Contoh Pembacaan Data Baris 1:**
> Jika pelanggan membeli **{s_ant}**, maka pada **{format_decimal(s_conf, 1)}%** transaksi yang memuat {s_ant} tersebut, pelanggan juga membeli **{s_con}**.
> Pasangan produk ini muncul dalam **{format_decimal(s_supp, 2)}%** dari seluruh transaksi multi-item ({format_integer(s_count)} transaksi).
> Nilai kekuatan hubungan (Lift) sebesar **{format_decimal(s_lift, 2)}** menunjukkan bahwa kedua produk muncul bersama sekitar **{format_decimal(s_lift, 2)} kali lipat** lebih sering dibandingkan kondisi jika pembelian keduanya tidak saling berhubungan.
            """
        )

st.write("")

# 7. Rekomendasi Paket Bundling
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Rekomendasi Paket Bundling</div>', unsafe_allow_html=True)
    st.caption("Kombinasi produk yang dapat dipertimbangkan untuk penawaran paket berdasarkan pola pembelian pelanggan.")

    recs = generate_bundling_recommendations(visible_rules_df)

    if len(recs) >= 3:
        c_b1, c_b2, c_b3 = st.columns(3)
        cols = [c_b1, c_b2, c_b3]

        category_details = [
            {
                "title": "Korelasi Terkuat",
                "tag": "Acuan: Lift Tertinggi",
                "tag_fg": "var(--brand)",
                "tag_bg": "rgba(44, 90, 160, 0.10)",
                "reason": "Memiliki korelasi saling beli paling kuat. Pelanggan yang memesan menu pertama memiliki dorongan sangat tinggi untuk menyertakan menu pasangannya.",
                "promo": "Paket kombo hemat di jam santai atau penawaran langsung kasir saat menu minuman dipesan."
            },
            {
                "title": "Kepastian Tertinggi",
                "tag": "Acuan: Confidence Tertinggi",
                "tag_fg": "#059669",
                "tag_bg": "rgba(16, 185, 129, 0.10)",
                "reason": "Memiliki tingkat kepastian pembelian paling tinggi. Mayoritas pelanggan yang membeli produk pertama hampir selalu menambahkan produk kedua.",
                "promo": "Penawaran add-on otomatis di kasir dengan potongan harga kecil untuk produk kedua guna memicu pembelian impulsif."
            },
            {
                "title": "Paling Sering Dibeli",
                "tag": "Acuan: Support Tertinggi",
                "tag_fg": "#2563EB",
                "tag_bg": "rgba(37, 99, 235, 0.10)",
                "reason": "Merupakan kombinasi yang paling sering muncul secara nyata di struk belanja. Sudah terbukti menjadi favorit mayoritas pelanggan.",
                "promo": "Paket menu 'Best Seller' utama yang dipasang menonjol pada daftar menu kasir dan meja pemesanan."
            }
        ]

        for idx, rec in enumerate(recs[:3]):
            with cols[idx]:
                meta = category_details[idx]
                ant_tc = format_title_case(rec["antecedent"])
                con_tc = format_title_case(rec["consequent"])

                st.markdown(
                    f'<div style="background-color:var(--surface); border:1px solid var(--border); border-radius:var(--radius-lg); padding:18px; display:flex; flex-direction:column; justify-content:space-between; height:100%; box-sizing:border-box; box-shadow:var(--shadow-card);">'
                    f'<div>'
                    f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">'
                    f'<span style="background-color:{meta["tag_bg"]}; color:{meta["tag_fg"]}; font-size:11.5px; font-weight:700; padding:3px 8px; border-radius:var(--radius-sm);">{meta["title"]}</span>'
                    f'<span style="font-size:11.5px; color:var(--text-muted); font-weight:500;">{meta["tag"]}</span>'
                    f'</div>'
                    f'<div style="font-family:var(--font-display); font-size:18px; font-weight:700; color:var(--text); line-height:1.3; margin:8px 0 12px 0;">'
                    f'{ant_tc} <span style="font-weight:400; color:var(--text-muted);">+</span> {con_tc}'
                    f'</div>'
                    f'<div style="display:flex; gap:8px; margin-bottom:12px; background-color:var(--background); padding:8px 12px; border-radius:var(--radius-sm); border:1px solid var(--border);">'
                    f'<div style="flex:1;"><span style="font-size:11px; color:var(--text-muted);">Kekuatan (Lift)</span><br><b style="font-size:13px; color:var(--brand);">{format_decimal(rec["lift"], 2)}x</b></div>'
                    f'<div style="flex:1;"><span style="font-size:11px; color:var(--text-muted);">Peluang (Conf)</span><br><b style="font-size:13px; color:var(--text);">{format_decimal(rec["confidence"]*100, 1)}%</b></div>'
                    f'<div style="flex:1;"><span style="font-size:11px; color:var(--text-muted);">Frekuensi (Supp)</span><br><b style="font-size:13px; color:var(--text);">{format_decimal(rec["support"]*100, 2)}%</b></div>'
                    f'</div>'
                    f'<div style="font-size:12px; color:var(--text); line-height:1.45; margin-bottom:8px;">'
                    f'<b>Alasan Rekomendasi:</b> {meta["reason"]}'
                    f'</div>'
                    f'<div style="font-size:12px; color:var(--text-muted); line-height:1.45;">'
                    f'<b>Contoh Strategi Promosi:</b> {meta["promo"]}'
                    f'</div>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
    else:
        st.info("Jumlah aturan asosiasi yang ditemukan belum mencukupi untuk menghasilkan 3 paket rekomendasi unik.")

st.write("")

# 8. Expander Metodologi dan Parameter Analisis
with st.expander("Tentang Analisis Ini", expanded=False):
    st.markdown(
        f"""
**Metodologi & Batasan Analisis:**
- **Algoritma:** Analisis pola pembelian menggunakan algoritma **Apriori** untuk menemukan aturan asosiasi (*association rules*) antarproduk.
- **Sumber Data:** Data transaksi penjualan resmi yang dicatat melalui sistem POS YouTap di Crema Coffee Gandaria.
- **Cakupan Transaksi:** Analisis hanya dilakukan terhadap struk transaksi yang memuat **lebih dari satu jenis produk (multi-item)**, karena transaksi dengan satu item tidak membentuk pola keranjang belanja bersama.
- **Pembersihan Data:**
  1. Transaksi berlabel **INPUT MANUAL** dikecualikan karena tidak memiliki rincian nama menu yang spesifik.
  2. Variasi menu sejenis (seperti varian suhu *Hot / Ice*, pilihan telur, dan ukuran porsi) telah dikonsolidasikan agar pola yang ditemukan mewakili hidangan utama.
  3. Menu musiman (*seasonal*) dan menu yang tidak lagi aktif (*dead stock*) disaring keluar agar rekomendasi bundling dapat disajikan setiap hari secara konsisten.

---

**Parameter Analisis Aktual yang Digunakan:**
Berdasarkan evaluasi empiris titik siku (*elbow curve / Kneedle algorithm*) dan pengujian sensitivitas parameter baku skripsi:
- **Minimum Kemunculan Pasangan:** ≥ {active_min_pair_count} nota transaksi
- **Minimum Support:** {format_decimal(active_min_support * 100, 2)}% (setara dengan ≥ {active_min_pair_count} dari {format_integer(total_analyzed_orders)} struk multi-item)
- **Minimum Confidence:** {format_decimal(active_min_confidence * 100, 1)}%
- **Syarat Minimum Lift:** > {format_decimal(active_min_lift, 1)} (hanya menampilkan hubungan yang saling melengkapi positif)
        """
    )
