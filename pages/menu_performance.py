# pages/menu_performance.py
# Halaman Performa Menu Crema Coffee Gandaria.
# Clean Business Intelligence: 4 kartu kuadran Kasavana & Smith, bar horizontal terlaris (Top 10),
# scatter matrix dengan 4 area arsir dan marker unik, serta tabel 6 kolom rapi.

import math
import numpy as np
import pandas as pd
import streamlit as st

from config import (
    SEASONAL_MENU_ITEMS,
    QUADRANT_CONFIG
)
from core.tema import t
from core.format import (
    rp, rp_jt, format_integer, format_decimal, format_date_id
)
from core.chart import (
    svg_hb, svg_scat
)
from core.aset import MOTIF_UAP
from database import get_date_bounds, get_menu_performance_data
from filters import render_filter_bar
from menu_engineering import calculate_item_movement, calculate_menu_engineering_matrix
from metrics import format_title_case
from ui import inject_custom_css, render_executive_header, is_dark_mode

inject_custom_css()
tok = t()

# 1. Header & Filter Dock 1 Kartu
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Performa Menu")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Performa Menu",
    subtitle=f"Analisis profitabilitas dan popularitas menu untuk optimasi penawaran ({total_days} hari aktif)."
)

st.markdown(
    "<div style='font-size:12px; color:var(--mu); margin:-10px 0 16px 0;'>"
    "Catatan: Hanya menu resmi YouTap, tanpa transaksi input manual kasir."
    "</div>",
    unsafe_allow_html=True
)

if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# 2. Ambil data menu resmi (tanpa input manual)
raw_menu_df = get_menu_performance_data(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"]
)

if raw_menu_df.empty:
    st.markdown(
        f"""<div style='text-align:center; padding:40px 20px; background:var(--card); border:1px solid var(--border); border-radius:14px; margin:20px 0;'>
            <div style='color:var(--amber); margin-bottom:12px;'>{MOTIF_UAP}</div>
            <h3 style='margin:0 0 8px 0; color:var(--text);'>Tidak ada transaksi menu pada periode ini</h3>
            <p style='color:var(--mu); font-size:13.5px;'>Silakan sesuaikan pilihan tanggal atau kategori pada filter dock di atas.</p>
        </div>""",
        unsafe_allow_html=True
    )
    st.stop()

# Kontrol Cakupan Menu: Semua | Reguler | Musiman
col_space, col_scope = st.columns([2.5, 1.5], vertical_alignment="center")
with col_scope:
    scope_menu = st.segmented_control(
        "Cakupan Menu:",
        options=["Semua", "Reguler", "Musiman"],
        default="Semua",
        key="widget_scope_menu"
    )
    if scope_menu is None:
        scope_menu = "Semua"

if scope_menu == "Reguler":
    raw_menu_df = raw_menu_df[~raw_menu_df["is_seasonal"]].copy()
elif scope_menu == "Musiman":
    raw_menu_df = raw_menu_df[raw_menu_df["is_seasonal"]].copy()

if raw_menu_df.empty:
    st.info(f"Tidak ada menu untuk cakupan {scope_menu} pada filter yang dipilih.")
    st.stop()

# 3. Hitung Item Movement & Kuadran Kasavana & Smith
movement_df, avg_qty_sold = calculate_item_movement(raw_menu_df)
matrix_res = calculate_menu_engineering_matrix(raw_menu_df)
matrix_df = matrix_res["df"]

movement_df["product_name_display"] = movement_df["product_name"].apply(format_title_case)
matrix_df["product_name_display"] = matrix_df["product_name"].apply(format_title_case)

# Gabungkan info kuadran ke movement_df
matrix_map = dict(zip(matrix_df["product_name"], matrix_df["quadrant"]))
matrix_margin = dict(zip(matrix_df["product_name"], matrix_df.get("unit_margin", matrix_df.get("contribution_margin", 0.0))))
movement_df["kuadran"] = movement_df["product_name"].map(matrix_map).fillna("Dogs")
movement_df["margin_per_unit"] = movement_df["product_name"].map(matrix_margin).fillna(0.0)

# Hitung jumlah menu per kuadran
q_counts = matrix_df["quadrant"].value_counts().to_dict()
count_stars = q_counts.get("Stars", 0)
count_plow = q_counts.get("Plowhorses", 0)
count_puzzle = q_counts.get("Puzzles", 0)
count_dogs = q_counts.get("Dogs", 0)

if "selected_quadrant_filter" not in st.session_state:
    st.session_state["selected_quadrant_filter"] = "Semua"

# 4. Empat Kartu Kuadran Kasavana & Smith (.sc)
col_q1, col_q2, col_q3, col_q4 = st.columns(4, gap="small")

quadrants_meta = [
    {
        "key": "Stars",
        "title": "Andalan",
        "color": "var(--am)",
        "count": count_stars,
        "meaning": "Laris manis dan untung tinggi. Pertahankan konsistensi rasa.",
        "tooltip": "Stars: Popularitas tinggi (di atas rata-rata), margin tinggi."
    },
    {
        "key": "Plowhorses",
        "title": "Laris, Untung Tipis",
        "color": "var(--bl)",
        "count": count_plow,
        "meaning": "Sangat disukai pelanggan. Naikkan margin bertahap via bundling.",
        "tooltip": "Plowhorses: Popularitas tinggi, margin rendah."
    },
    {
        "key": "Puzzles",
        "title": "Untung Besar, Kurang Laku",
        "color": "var(--te)",
        "count": count_puzzle,
        "meaning": "Margin tinggi tapi jarang dibeli. Beri sorotan promo / kasir.",
        "tooltip": "Puzzles: Popularitas rendah, margin tinggi."
    },
    {
        "key": "Dogs",
        "title": "Perlu Dievaluasi",
        "color": "var(--sl)",
        "count": count_dogs,
        "meaning": "Penjualan dan keuntungan rendah. Pertimbangkan ganti menu.",
        "tooltip": "Dogs: Popularitas rendah, margin rendah."
    }
]

active_q = st.session_state["selected_quadrant_filter"]

for col, q in zip([col_q1, col_q2, col_q3, col_q4], quadrants_meta):
    with col:
        is_sel = (active_q == q["key"])
        bg_card = tok["card_raised"] if is_sel else tok["card"]
        
        st.markdown(
            f"""<div class='sc' style='border-top:3px solid {q["color"]}; border-radius:16px 16px 0 0; border-bottom:none; background:{bg_card};'>
                <div class='sc-body' style='padding:18px 20px;'>
                    <div style='display:flex; justify-content:space-between; align-items:center;'>
                        <h4 style='color:{q["color"]}; font-size:14px; margin:0;'>{q["title"]}</h4>
                        <i class='inf' title='{q["tooltip"]}'>i</i>
                    </div>
                    <b style='font-size:26px; margin:8px 0; color:var(--tx);'>{q["count"]} menu</b>
                    <p style='font-size:12.5px; line-height:1.45; color:var(--mu);'>{q["meaning"]}</p>
                </div>
            </div>""",
            unsafe_allow_html=True
        )
        btn_label = f"✓ Terpilih" if is_sel else f"Pilih {q['title']}"
        st.markdown("<div class='quadrant-action-btn'>", unsafe_allow_html=True)
        if st.button(btn_label, key=f"btn_filter_q_{q['key']}", use_container_width=True, type="primary" if is_sel else "secondary"):
            st.session_state["selected_quadrant_filter"] = "Semua" if is_sel else q["key"]
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 5. Bar Horizontal Menu Terlaris (Top 10 / Semua) dengan Pure Responsive SVG
col_bt, col_bctl = st.columns([2.5, 2], vertical_alignment="center")
with col_bt:
    pass
with col_bctl:
    c_mode, c_scope = st.columns(2)
    with c_mode:
        metric_toggle = st.segmented_control(
            "Metrik:",
            options=["Jumlah terjual", "Pendapatan"],
            default="Jumlah terjual",
            key="widget_metric_toggle"
        )
        if metric_toggle is None:
            metric_toggle = "Jumlah terjual"
    with c_scope:
        view_scope = st.segmented_control(
            "Tampilan:",
            options=["Top 10", "Semua"],
            default="Top 10",
            key="widget_view_scope"
        )
        if view_scope is None:
            view_scope = "Top 10"

metric_key = "revenue" if metric_toggle == "Pendapatan" else "qty"
top_count = 10 if view_scope == "Top 10" else len(movement_df)

val_col = "total_sold" if metric_toggle == "Jumlah terjual" else "revenue"
sorted_hb = movement_df.sort_values(by=val_col, ascending=False).copy()
sorted_hb["total_quantity"] = sorted_hb["total_sold"]
sorted_hb["total_revenue"] = sorted_hb["revenue"]

top1_menu = sorted_hb.iloc[0]["product_name_display"]
top1_val = sorted_hb.iloc[0][val_col]
val_str = f"{format_integer(int(top1_val))} porsi" if val_col == "total_sold" else rp_jt(top1_val)
desc_hb = f"Menu terlaris nomor 1 adalah {top1_menu} dengan {val_str}."

svg_hb_code = svg_hb(sorted_hb, metric=metric_key, top_n=top_count)

st.markdown(
    f"""<div class='cd'>
        <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>
            <h3>Menu Terlaris</h3>
        </div>
        <p class='ds' style='margin:4px 0 12px 0;'>{desc_hb}</p>
        <div id='c5'>{svg_hb_code}</div>
    </div>""",
    unsafe_allow_html=True
)

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 6. Scatter Matrix Menu Engineering (Kasavana & Smith)
col_mt, col_mctl = st.columns([2.5, 1.5], vertical_alignment="center")
with col_mt:
    pass
with col_mctl:
    scale_mode = st.segmented_control(
        "Skala Sumbu:",
        options=["Ringkas", "Normal"],
        default="Ringkas",
        key="widget_scale_mode",
        help="Skala ringkas merapatkan sebaran menu agar tidak menumpuk di pojok."
    )
    if scale_mode is None:
        scale_mode = "Ringkas"

pop_series = matrix_df["menu_mix_pct"] if "menu_mix_pct" in matrix_df.columns else matrix_df.get("sales_share_pct", 0.0)
margin_series = matrix_df["unit_margin"] if "unit_margin" in matrix_df.columns else matrix_df.get("contribution_margin", 0.0)
scatter_df = pd.DataFrame({
    "menu": matrix_df["product_name_display"],
    "pop": pop_series,
    "margin": margin_series,
    "kuadran": matrix_df["quadrant"]
})

ambang_pop = matrix_res.get("popularity_threshold", matrix_res.get("avg_popularity", 0.0))
ambang_margin = matrix_res.get("margin_threshold", matrix_res.get("avg_margin", 0.0))

svg_scat_code = svg_scat(
    df=scatter_df,
    ambang_pop=ambang_pop,
    ambang_margin=ambang_margin,
    ringkas=(scale_mode == "Ringkas")
)

st.markdown(
    f"""<div class='cd'>
        <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>
            <h3>Peta Profitabilitas Menu (Kasavana &amp; Smith)</h3>
        </div>
        <p class='ds' style='margin:4px 0 12px 0;'>Memetakan seberapa sering menu dipesan vs keuntungan per porsi.</p>
        <div id='c6'>{svg_scat_code}</div>
    </div>""",
    unsafe_allow_html=True
)

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 7. Tabel Rincian Menu 6 Kolom
st.markdown("<h2 class='sec'>Daftar Rincian Menu</h2>", unsafe_allow_html=True)

col_search, col_f_quad = st.columns([2, 1.5], vertical_alignment="center")
with col_search:
    search_menu = st.text_input("Cari Menu", placeholder="Ketik nama menu...", label_visibility="collapsed").strip().lower()
with col_f_quad:
    filter_quad_opt = st.selectbox(
        "Saring Kuadran:",
        options=["Semua", "Stars", "Plowhorses", "Puzzles", "Dogs"],
        format_func=lambda x: "Semua Kelompok" if x == "Semua" else {
            "Stars": "Andalan",
            "Plowhorses": "Laris, Untung Tipis",
            "Puzzles": "Untung Besar, Kurang Laku",
            "Dogs": "Perlu Dievaluasi"
        }.get(x, x),
        index=["Semua", "Stars", "Plowhorses", "Puzzles", "Dogs"].index(st.session_state["selected_quadrant_filter"]) if st.session_state["selected_quadrant_filter"] in ["Semua", "Stars", "Plowhorses", "Puzzles", "Dogs"] else 0
    )

filtered_tbl = movement_df.copy()
if filter_quad_opt != "Semua":
    filtered_tbl = filtered_tbl[filtered_tbl["kuadran"] == filter_quad_opt]

if search_menu:
    filtered_tbl = filtered_tbl[filtered_tbl["product_name_display"].str.lower().str.contains(search_menu)]

# Render tabel HTML dengan styling .tw persis reference.html
def get_quad_badge(q):
    if q == "Stars":
        return "<span class='bd a'>Andalan</span>"
    elif q == "Plowhorses":
        return "<span class='bd b'>Laris, Untung Tipis</span>"
    elif q == "Puzzles":
        return "<span class='bd te'>Untung Besar, Kurang Laku</span>"
    else:
        return "<span class='bd sl'>Perlu Dievaluasi</span>"

if filtered_tbl.empty:
    tbody_html = "<tr><td colspan='6' style='color:var(--mu);text-align:center;height:80px;'>Tidak ada menu yang cocok.</td></tr>"
else:
    rows = []
    for i, (_, row) in enumerate(filtered_tbl.iterrows()):
        r_delay = min(i, 12)
        rows.append(
            f"<tr style='--r:{r_delay};'>"
            f"<td>{row['product_name_display']}</td>"
            f"<td>{row['product_category']}</td>"
            f"<td class='r'>{format_integer(int(row['total_sold']))}</td>"
            f"<td class='r'>{rp(row['revenue'])}</td>"
            f"<td class='r'>{rp(row['margin_per_unit'])}</td>"
            f"<td>{get_quad_badge(row['kuadran'])}</td>"
            f"</tr>"
        )
    tbody_html = "".join(rows)

table_full_html = f"""
<div class='tw'>
    <table>
        <thead>
            <tr>
                <th>Menu</th>
                <th>Kategori</th>
                <th class='r'>Terjual</th>
                <th class='r'>Pendapatan</th>
                <th class='r'>Untung per Porsi</th>
                <th>Kelompok</th>
            </tr>
        </thead>
        <tbody>
            {tbody_html}
        </tbody>
    </table>
</div>
"""
st.markdown(table_full_html, unsafe_allow_html=True)

# 8. Metodologi Analisis dalam Details Accordion
st.markdown(
    """<details>
        <summary>Tentang Analisis Menu Engineering &amp; Parameter Perhitungan</summary>
        <p>Menu dipetakan berdasarkan popularitas penjualan dan untung per porsi, lalu dibagi menjadi empat kelompok: Andalan, Laris Untung Tipis, Untung Besar Kurang Laku, dan Perlu Dievaluasi.</p>
    </details>""",
    unsafe_allow_html=True
)
