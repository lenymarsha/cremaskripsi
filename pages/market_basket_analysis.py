# pages/market_basket_analysis.py
# Halaman Sering Dibeli Bareng (Market Basket Analysis).
# Pendekatan Business User Friendly: Angka besar dulu, penjelasan manusiawi,
# 3 kartu paket rekomendasi (.pk .pc) dengan meter kekuatan 3 segmen, tabel pola Top 10 / Semua,
# dan details accordion ringkas tanpa istilah teknis berlebih.

import pandas as pd
import streamlit as st

import config
from basket_analysis import (
    mine_association_rules,
    filter_rules_by_category,
    generate_bundling_recommendations,
    merge_menu_variants,
)
from database import get_date_bounds, get_raw_market_basket_transactions
from filters import render_filter_bar
from metrics import format_title_case
from ui import (
    inject_custom_css,
    render_executive_header,
    is_dark_mode,
    format_integer,
    format_decimal,
)

# 1. Injeksi Gaya dan Konfigurasi Awal
inject_custom_css()
dark = is_dark_mode()

# 2. Filter Bar Terpadu Sticky
filters = render_filter_bar("Sering Dibeli Bareng")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Sering Dibeli Bareng",
    subtitle="Pola produk yang sering dipesan bersamaan untuk peluang paket menu."
)

if filters["is_empty_state"]:
    st.info("Pilih minimal satu kategori menu dan metode pembayaran pada filter di atas untuk menampilkan data.")
    st.stop()

# 3. Parameter Baku Apriori
active_min_pair_count = int(config.APRIORI_MIN_PAIR_COUNT)
active_min_support = float(config.APRIORI_MIN_SUPPORT)
active_min_confidence = float(config.APRIORI_MIN_CONFIDENCE)
active_min_lift = float(config.APRIORI_MIN_LIFT)

# 4. Pengambilan Data Transaksi Resmi Multi-Item
raw_mba_df = get_raw_market_basket_transactions(
    start_date=start_date,
    end_date=end_date,
    payment_methods=filters["payment_methods"]
)

if raw_mba_df.empty:
    st.warning("Tidak ada transaksi penjualan resmi pada periode dan metode pembayaran yang dipilih.")
    st.stop()

# Konsolidasi varian sejenis dan eliminasi menu musiman/dead stock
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
        "Belum ditemukan kombinasi produk yang memenuhi ambang batas pada filter yang dipilih. "
        "Saran: Perlebar rentang tanggal atau pilih lebih banyak kategori menu."
    )
    st.stop()

# 5. Bagian Utama: Paket yang Bisa Ditawarkan
st.markdown("<h2 class='sec' style='margin-top:8px;'>Paket yang Bisa Ditawarkan</h2>", unsafe_allow_html=True)
st.markdown("<p class='ds' style='margin-bottom:14px;'>3 rekomendasi paket menu terbaik yang disusun langsung dari kebiasaan belanja pelanggan di kasir.</p>", unsafe_allow_html=True)

recs = generate_bundling_recommendations(visible_rules_df)

if len(recs) >= 3:
    card_meta = [
        {
            "badge": "#1 Pilihan Utama",
            "badge_bg": "rgba(217, 138, 30, 0.16)",
            "badge_fg": "var(--am)",
            "promo": "Cocok untuk paket combo sarapan / santai sore dengan harga bundling hemat.",
            "is_hero": True,
        },
        {
            "badge": "#2 Kepastian Tinggi",
            "badge_bg": "var(--bls)",
            "badge_fg": "var(--bl)",
            "promo": "Tawarkan langsung sebagai add-on kasir dengan sedikit potongan saat menu utama dicatat.",
            "is_hero": False,
        },
        {
            "badge": "#3 Favorit Populer",
            "badge_bg": "rgba(15, 148, 136, 0.14)",
            "badge_fg": "var(--te)",
            "promo": "Jadikan duet ‘Best Seller’ pada display meja kasir untuk mempercepat antrean pemesanan.",
            "is_hero": False,
        }
    ]

    cards_html_list = []
    for idx in range(3):
        rec = recs[idx]
        meta = card_meta[idx]
        ant_title = format_title_case(rec["antecedent"])
        con_title = format_title_case(rec["consequent"])
        n_count = int(rec.get("count_ab", round(rec["support"] * total_analyzed_orders)))
        conf_pct = rec["confidence"] * 100
        lift_val = rec["lift"]

        if lift_val >= 2.0 or conf_pct >= 50.0:
            active_count = 3
            meter_label = "Sangat Kuat"
        elif lift_val >= 1.4 or conf_pct >= 25.0:
            active_count = 2
            meter_label = "Kuat"
        else:
            active_count = 1
            meter_label = "Cukup"

        bd_col = "var(--bd)"
        meter_bars = "".join([
            f"<i style='display:inline-block;width:20px;height:5px;border-radius:3px;margin-right:4px;background:{meta['badge_fg'] if k < active_count else bd_col};'></i>"
            for k in range(3)
        ])

        card_cls = "pc f" if meta["is_hero"] else "pc"
        conf_formatted = f"{conf_pct:.1f}%".replace('.', ',')
        lift_formatted = f"{lift_val:.2f}x".replace('.', ',')

        cards_html_list.append(
            f"""<div class='{card_cls}'>
                <div>
                    <div class='ph'>
                        <span class='pt' style='background:{meta["badge_bg"]};color:{meta["badge_fg"]};'>{meta["badge"]}</span>
                        <span>Lift {lift_formatted}</span>
                    </div>
                    <div class='it'>
                        <span>{ant_title} +</span>
                        <span>{con_title}</span>
                    </div>
                    <div class='str' style='color:{meta["badge_fg"]};'>
                        {meter_bars} {meter_label}
                    </div>
                    <div class='ex'>
                        Muncul bersamaan di <b>{format_integer(n_count)}</b> nota transaksi.<br>
                        <b>{conf_formatted}</b> pembeli <i>{ant_title}</i> juga memesan <i>{con_title}</i>.
                    </div>
                    <p style='font-size:13px; line-height:1.6; color:var(--tx); margin:0;'>
                        <b>Saran Eksekusi:</b> {meta["promo"]}
                    </p>
                </div>
            </div>"""
        )

    all_cards_html = f"<div class='pk' id='pk'>{''.join(cards_html_list)}</div>"
    st.markdown(all_cards_html, unsafe_allow_html=True)
else:
    st.info("Pola yang ditemukan belum mencukupi untuk membentuk 3 rekomendasi paket unik.")

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 6. Bagian Tabel Pola Pembelian Produk (Aturan Asosiasi)
col_t_title, col_t_ctrl = st.columns([2, 1], vertical_alignment="center")
with col_t_ctrl:
    view_mode = st.segmented_control(
        "Tampilan Tabel",
        options=["Top 10 Pola", f"Lihat Semua ({len(visible_rules_df)} Pola)"],
        default="Top 10 Pola",
        key="w_mba_table_view",
        label_visibility="collapsed"
    )

display_df = visible_rules_df.copy()
if view_mode == "Top 10 Pola":
    display_df = display_df.head(10)

table_rows = []
for idx, (_, row) in enumerate(display_df.iterrows()):
    ant_clean = format_title_case(row["antecedent"])
    con_clean = format_title_case(row["consequent"])
    n_nota = int(row.get("count_ab", round(row["support"] * total_analyzed_orders)))
    conf_val = row["confidence"] * 100
    lift_num = row["lift"]

    if lift_num >= 2.0 or conf_val >= 50.0:
        kekuatan_badge = "<span class='bd a'>Sangat Kuat</span>"
    elif lift_num >= 1.4 or conf_val >= 25.0:
        kekuatan_badge = "<span class='bd b'>Kuat</span>"
    else:
        kekuatan_badge = "<span class='bd sl'>Cukup</span>"

    conf_str = f"{conf_val:.1f} %".replace('.', ',')
    lift_str = f"{lift_num:.2f} x".replace('.', ',')
    r_delay = min(idx, 12)

    table_rows.append(
        f"<tr style='--r:{r_delay};'>"
        f"<td>{idx + 1}</td>"
        f"<td>{ant_clean}</td>"
        f"<td>{con_clean}</td>"
        f"<td class='r'>{n_nota} nota</td>"
        f"<td class='r'>{conf_str}</td>"
        f"<td>{kekuatan_badge}</td>"
        f"<td class='r'>{lift_str}</td>"
        f"</tr>"
    )

tbody_mba = "".join(table_rows)

table_card_html = f"""
<div class='cd' style='margin-top:16px;'>
    <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>
        <h3>Tabel Pola Pembelian Menu</h3>
    </div>
    <p class='ds' style='margin:4px 0 12px 0;'>Daftar pola kombinasi menu yang paling sering dipesan bersamaan pada transaksi kasir.</p>
    <div class='tw'>
        <table>
            <thead>
                <tr>
                    <th>No.</th>
                    <th>Kalau Beli</th>
                    <th>Sering Ikut Beli</th>
                    <th class='r'>Jumlah Nota</th>
                    <th class='r'>Kemungkinan</th>
                    <th>Kekuatan</th>
                    <th class='r'>Keterikatan</th>
                </tr>
            </thead>
            <tbody id='tp'>
                {tbody_mba}
            </tbody>
        </table>
    </div>
</div>
"""
st.markdown(table_card_html, unsafe_allow_html=True)

# 7. Details Accordion
st.markdown(
    """<details>
        <summary>Cara membaca &amp; parameter penentuan pola</summary>
        <p>Kemungkinan adalah persentase pembeli menu pertama yang juga memesan menu kedua. Keterikatan (lift) di atas 1 berarti kedua menu lebih sering muncul bersama dari yang diharapkan secara kebetulan.</p>
    </details>""",
    unsafe_allow_html=True
)
