"""
pages/menu_engineering_matrix.py
================================
Halaman MENU ENGINEERING MATRIX (MEM) - Crema Coffee Gandaria.
Mengevaluasi kinerja portofolio menu menggunakan metode Kasavana & Smith (1982).
Menyajikan analisis yang ramah dipahami (orang awam friendly) dengan penjelasan berbasis operasional kafe:
1. Item Movement Analysis (Menu Laris / Fast Moving vs Kurang Laku / Slow Moving)
2. Pemetaan 4 Kuadran (Stars, Plowhorses, Puzzles, Dogs)
3. Rekomendasi Strategis Nyata Berdasarkan Data Penjualan dan Margin
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.queries import get_data_date_range, get_menu_performance
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header(
    "Menu Engineering Matrix",
    subtitle="Evaluasi Kinerja Popularitas & Keuntungan Tiap Menu (Metode Kasavana & Smith)"
)

# --------------------------------------------------------------------------------------
# 1. FILTER DATA SIDEBAR
# --------------------------------------------------------------------------------------
min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)

# Helper format mata uang
def fmt_rp(v):
    return f"Rp {v:,.0f}"

def fmt_jt(v):
    return f"Rp {v / 1_000_000:,.2f} Jt"


# --------------------------------------------------------------------------------------
# 2. PANDUAN RINGKAS UNTUK PENGGUNA (ORANG AWAM FRIENDLY)
# --------------------------------------------------------------------------------------
with st.expander("Panduan Sederhana: Cara Membaca Analisis Menu Engineering", expanded=False):
    st.markdown(
        """
        **Apa itu Menu Engineering Matrix?**  
        Metode untuk membedah seluruh menu Crema Coffee berdasarkan dua hal utama:
        1. **Tingkat Popularitas (Menu Mix %):** Seberapa sering menu ini dipesan konsumen dibanding menu lain.
        2. **Keuntungan per Porsi (Contribution Margin):** Selisih antara harga jual di kasir dengan modal bahan baku (HPP).

        **Apa arti 4 Kuadran Menu?**
        - **Stars (Menu Bintang):** Sangat laris dan untungnya besar. Wajib dipertahankan kualitas rasa dan ketersediaan stoknya.
        - **Plowhorses (Kuda Penarik):** Sangat laris disukai konsumen, tetapi untungnya tipis. Strategi: Naikkan harga sedikit atau kurangi porsi untuk menekan modal.
        - **Puzzles (Teka-Teki):** Untung per porsi sangat tinggi, tetapi jarang dipesan. Strategi: Promosikan lebih giat atau buat paket hemat bersama menu lain.
        - **Dogs (Menu Kurang Efektif):** Jarang laku dan untungnya kecil. Strategi: Perbaiki resep, naikkan harga jika ada pelanggan setia, atau hapus menu dari daftar.
        """
    )

# --------------------------------------------------------------------------------------
# 3. OPSI ANALISIS AIR MINERAL KEMASAN
# --------------------------------------------------------------------------------------
st.markdown("### Opsi Pengolahan Data Menu")
col_opt, col_info = st.columns([1.5, 2.5])

with col_opt:
    mineral_option = st.radio(
        "Pilihan Analisis Air Mineral Kemasan:",
        options=["Sertakan Air Mineral", "Kecualikan Air Mineral (Hanya Produk Kafe)"],
        index=0,
        help="Air mineral kemasan memiliki volume penjualan yang sangat dominan (34% dari total porsi). Mengecualikannya membantu membaca performa murni produk racikan kafe."
    )

with col_info:
    st.info(
        "Fakta Data: Transaksi ketik manual kasir (`is_manual_entry = false`) otomatis "
        "dikecualikan agar perhitungan murni mencerminkan produk resmi dari katalog menu."
    )

# Ambil data menu dari database warehouse
raw_menu_df = get_menu_performance(filters)

if len(raw_menu_df) == 0:
    st.warning("Tidak ada transaksi menu yang ditemukan pada periode atau filter yang dipilih.")
    st.stop()

# Terapkan filter air mineral
menu_df = raw_menu_df.copy()
is_mineral_water = menu_df["product_name"].str.contains("MINERAL", case=False, na=False)

if mineral_option == "Kecualikan Air Mineral (Hanya Produk Kafe)":
    menu_df = menu_df[~is_mineral_water].copy().reset_index(drop=True)
    st.caption("Status Analisis: Air mineral kemasan dikeluarkan. Analisis berfokus murni pada minuman racikan dan makanan kafe.")
else:
    st.caption("Status Analisis: Seluruh menu termasuk air mineral kemasan diikutsertakan dalam perhitungan.")

n_menu = len(menu_df)
total_sold = float(menu_df["qty"].sum())
total_rev = float(menu_df["revenue"].sum())

# A. Item Movement Analysis (Fast vs Slow Moving)
avg_qty_threshold = total_sold / n_menu if n_menu > 0 else 0.0
menu_df["movement_category"] = np.where(
    menu_df["qty"] >= avg_qty_threshold,
    "Fast Moving (Laris)",
    "Slow Moving (Kurang Laris)"
)

# B. Menu Engineering Matrix (Kasavana & Smith)
menu_df["menu_mix_pct"] = (menu_df["qty"] / total_sold * 100) if total_sold > 0 else 0.0
# Hurdle rate = 70% dari rata-rata penjualan proporsional (70% / N)
popularity_threshold = (0.70 / n_menu * 100) if n_menu > 0 else 0.0

menu_df["contribution_margin"] = menu_df["unit_margin"]
avg_cm_threshold = menu_df["contribution_margin"].sum() / n_menu if n_menu > 0 else 0.0

menu_df["popularity_status"] = np.where(
    menu_df["menu_mix_pct"] >= popularity_threshold,
    "Tinggi",
    "Rendah"
)
menu_df["profit_status"] = np.where(
    menu_df["contribution_margin"] >= avg_cm_threshold,
    "Tinggi",
    "Rendah"
)

def tentukan_kuadran(row):
    pop_tinggi = row["popularity_status"] == "Tinggi"
    prof_tinggi = row["profit_status"] == "Tinggi"
    if pop_tinggi and prof_tinggi:
        return "STARS"
    elif pop_tinggi and not prof_tinggi:
        return "PLOWHORSES"
    elif not pop_tinggi and prof_tinggi:
        return "PUZZLES"
    else:
        return "DOGS"

menu_df["quadrant"] = menu_df.apply(tentukan_kuadran, axis=1)

# C. Deteksi Periode Penjualan Terbatas
total_filter_months = max(1, (filters["end_date"].year - filters["start_date"].year) * 12 + (filters["end_date"].month - filters["start_date"].month) + 1)

def deteksi_periode_terbatas(row):
    active_m = int(row.get("active_months", 1))
    if total_filter_months >= 6 and active_m <= (total_filter_months // 2):
        return f"Terbatas ({active_m}/{total_filter_months} bln)"
    elif total_filter_months >= 4 and active_m <= 2:
        return f"Terbatas ({active_m}/{total_filter_months} bln)"
    return "Penuh"

menu_df["catatan_periode"] = menu_df.apply(deteksi_periode_terbatas, axis=1)
seasonal_count = int((menu_df["catatan_periode"].str.startswith("Terbatas")).sum())

st.write("")

# --------------------------------------------------------------------------------------
# 4. ITEM MOVEMENT ANALYSIS (FAST VS SLOW MOVING)
# --------------------------------------------------------------------------------------
st.markdown("### 1. Analisis Pergerakan Penjualan Menu (Item Movement)")
st.caption(f"Membedakan menu laris dan kurang laris berdasarkan garis rata-rata kuantitas (**{avg_qty_threshold:.1f} Porsi**).")

c1, c2, c3, c4, c5 = st.columns(5)
n_fast = int((menu_df["movement_category"] == "Fast Moving (Laris)").sum())
n_slow = int((menu_df["movement_category"] == "Slow Moving (Kurang Laris)").sum())

with c1:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Total Porsi Terjual</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{total_sold:,.0f}</div>', unsafe_allow_html=True)
        st.caption("Porsi / cup terjual")
with c2:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Jumlah Variasi Menu</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{n_menu} Menu</div>', unsafe_allow_html=True)
        st.caption("Katalog aktif")
with c3:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Standar Rata-rata</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{avg_qty_threshold:.1f} Porsi</div>', unsafe_allow_html=True)
        st.caption("Batas pemisah laris")
with c4:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Menu Laris (Fast)</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{n_fast} Menu</div>', unsafe_allow_html=True)
        st.caption(f"{n_fast/n_menu*100:.0f}% dari total menu")
with c5:
    with st.container(border=True):
        st.markdown('<div class="kpi-label">Kurang Laris (Slow)</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{n_slow} Menu</div>', unsafe_allow_html=True)
        st.caption(f"{n_slow/n_menu*100:.0f}% dari total menu")

st.write("")

col_bar, col_sum = st.columns([2.3, 1])
with col_bar:
    movement_sorted = menu_df.sort_values("qty", ascending=True).copy()
    bar_colors = [
        "#059669" if "Fast" in cat else "#D97706"
        for cat in movement_sorted["movement_category"]
    ]

    fig_move = go.Figure(go.Bar(
        y=movement_sorted["product_name"],
        x=movement_sorted["qty"],
        orientation="h",
        marker_color=bar_colors,
        text=[f"{q:,.0f}" for q in movement_sorted["qty"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Kategori: %{customdata[0]}<br>Total Terjual: %{x:,.0f} porsi<br>Omzet: Rp %{customdata[1]:,.0f}<extra></extra>",
        customdata=list(zip(movement_sorted["product_category"], movement_sorted["revenue"]))
    ))

    fig_move.add_vline(
        x=avg_qty_threshold,
        line_dash="dash",
        line_color="#DC2626",
        line_width=1.5,
        annotation_text=f"Rata-rata: {avg_qty_threshold:.1f} Porsi",
        annotation_position="top right",
        annotation_font_color="#DC2626",
        annotation_font_size=10
    )

    fig_move.update_layout(
        height=max(400, len(movement_sorted) * 16),
        margin=dict(l=10, r=40, t=15, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Jumlah Porsi Terjual", gridcolor="#F1F5F9"),
        yaxis=dict(title=None, tickfont=dict(size=9.5)),
        showlegend=False
    )
    st.plotly_chart(fig_move, use_container_width=True, config={"displayModeBar": False})

with col_sum:
    with st.container(border=True):
        st.markdown("**5 Menu Paling Laris:**")
        top_fast = menu_df.sort_values("qty", ascending=False).head(5)
        for _, r in top_fast.iterrows():
            st.markdown(f"• **{r['product_name']}** ({r['qty']:,.0f} porsi)")

    with st.container(border=True):
        st.markdown("**5 Menu Paling Sedikit Dipesan:**")
        top_slow = menu_df.sort_values("qty", ascending=True).head(5)
        for _, r in top_slow.iterrows():
            st.markdown(f"• **{r['product_name']}** ({r['qty']:,.0f} porsi)")

st.write("")
st.divider()

# --------------------------------------------------------------------------------------
# 5. PEMETAAN 4 KUADRAN KASAVANA & SMITH
# --------------------------------------------------------------------------------------
st.markdown("### 2. Matriks 4 Kuadran Menu Engineering (Kasavana & Smith)")
st.caption(
    f"Ambang Batas Popularitas (Hurdle Rate 70%/N): **{popularity_threshold:.2f}%** | "
    f"Ambang Batas Keuntungan (Rata-rata Margin per Porsi): **{fmt_rp(avg_cm_threshold)}**."
)

qc = menu_df["quadrant"].value_counts()
n_stars = int(qc.get("STARS", 0))
n_plowhorses = int(qc.get("PLOWHORSES", 0))
n_puzzles = int(qc.get("PUZZLES", 0))
n_dogs = int(qc.get("DOGS", 0))

rev_stars = menu_df[menu_df["quadrant"] == "STARS"]["revenue"].sum()
rev_plowhorses = menu_df[menu_df["quadrant"] == "PLOWHORSES"]["revenue"].sum()
rev_puzzles = menu_df[menu_df["quadrant"] == "PUZZLES"]["revenue"].sum()
rev_dogs = menu_df[menu_df["quadrant"] == "DOGS"]["revenue"].sum()

q1, q2, q3, q4 = st.columns(4)
with q1:
    with st.container(border=True):
        st.markdown('<div class="kpi-label" style="color:#059669;">Kuadran Stars (Bintang)</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{n_stars} Menu</div>', unsafe_allow_html=True)
        st.caption(f"Omzet: {fmt_jt(rev_stars)} ({rev_stars/total_rev*100:.1f}%)")
        st.caption("Sangat Laris | Untung Besar")

with q2:
    with st.container(border=True):
        st.markdown('<div class="kpi-label" style="color:#D97706;">Kuadran Plowhorses</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{n_plowhorses} Menu</div>', unsafe_allow_html=True)
        st.caption(f"Omzet: {fmt_jt(rev_plowhorses)} ({rev_plowhorses/total_rev*100:.1f}%)")
        st.caption("Sangat Laris | Untung Tipis")

with q3:
    with st.container(border=True):
        st.markdown('<div class="kpi-label" style="color:#2563EB;">Kuadran Puzzles (Teka-Teki)</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{n_puzzles} Menu</div>', unsafe_allow_html=True)
        st.caption(f"Omzet: {fmt_jt(rev_puzzles)} ({rev_puzzles/total_rev*100:.1f}%)")
        st.caption("Kurang Laris | Untung Besar")

with q4:
    with st.container(border=True):
        st.markdown('<div class="kpi-label" style="color:#DC2626;">Kuadran Dogs (Kurang Efektif)</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="kpi-value">{n_dogs} Menu</div>', unsafe_allow_html=True)
        st.caption(f"Omzet: {fmt_jt(rev_dogs)} ({rev_dogs/total_rev*100:.1f}%)")
        st.caption("Kurang Laris | Untung Tipis")

st.write("")

# Diagram Sebar (Scatter Plot)
quadrant_colors = {
    "STARS": "#059669",
    "PLOWHORSES": "#D97706",
    "PUZZLES": "#2563EB",
    "DOGS": "#DC2626"
}

fig_matrix = go.Figure()
for q_name, color in quadrant_colors.items():
    sub_df = menu_df[menu_df["quadrant"] == q_name]
    if len(sub_df) > 0:
        fig_matrix.add_trace(go.Scatter(
            x=sub_df["menu_mix_pct"],
            y=sub_df["contribution_margin"],
            mode="markers+text",
            name=f"Kuadran {q_name}",
            text=sub_df["product_name"] if len(sub_df) <= 12 else None,
            textposition="top center",
            textfont=dict(size=8.5, color="#1E293B"),
            marker=dict(size=9, color=color, opacity=0.85, line=dict(width=1, color="white")),
            hovertemplate="<b>%{customdata[0]}</b><br>Klasifikasi: " + q_name + "<br>Popularitas (Menu Mix): %{x:.2f}%<br>Untung per Porsi: Rp %{y:,.0f}<br>Terjual: %{customdata[1]:,.0f} porsi<extra></extra>",
            customdata=list(zip(sub_df["product_name"], sub_df["qty"]))
        ))

# Garis batas Kasavana & Smith
fig_matrix.add_vline(
    x=popularity_threshold,
    line_dash="dot",
    line_color="#64748B",
    line_width=1.5,
    annotation_text=f"Batas Popularitas: {popularity_threshold:.2f}%",
    annotation_position="top left",
    annotation_font_size=9.5
)
fig_matrix.add_hline(
    y=avg_cm_threshold,
    line_dash="dot",
    line_color="#64748B",
    line_width=1.5,
    annotation_text=f"Batas Margin Rata-rata: {fmt_rp(avg_cm_threshold)}",
    annotation_position="bottom right",
    annotation_font_size=9.5
)

max_x = menu_df["menu_mix_pct"].max() * 1.05
max_y = menu_df["contribution_margin"].max() * 1.05

fig_matrix.add_annotation(x=popularity_threshold + (max_x - popularity_threshold) * 0.5, y=avg_cm_threshold + (max_y - avg_cm_threshold) * 0.7, text="STARS", showarrow=False, font=dict(size=12, color="rgba(5, 150, 105, 0.2)"))
fig_matrix.add_annotation(x=popularity_threshold + (max_x - popularity_threshold) * 0.5, y=avg_cm_threshold * 0.35, text="PLOWHORSES", showarrow=False, font=dict(size=12, color="rgba(217, 119, 6, 0.2)"))
fig_matrix.add_annotation(x=popularity_threshold * 0.4, y=avg_cm_threshold + (max_y - avg_cm_threshold) * 0.7, text="PUZZLES", showarrow=False, font=dict(size=12, color="rgba(37, 99, 235, 0.2)"))
fig_matrix.add_annotation(x=popularity_threshold * 0.4, y=avg_cm_threshold * 0.35, text="DOGS", showarrow=False, font=dict(size=12, color="rgba(220, 38, 38, 0.2)"))

fig_matrix.update_layout(
    height=440,
    margin=dict(l=10, r=10, t=10, b=10),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(title="Tingkat Popularitas (Menu Mix %) ->", gridcolor="#F1F5F9"),
    yaxis=dict(title="Keuntungan per Porsi (Rp) ->", gridcolor="#F1F5F9", tickprefix="Rp "),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
st.plotly_chart(fig_matrix, use_container_width=True, config={"displayModeBar": False})

if seasonal_count > 0:
    st.info(
        f"Catatan Durasi Penjualan: Terdapat {seasonal_count} menu yang tercatat aktif hanya pada sebagian bulan "
        "(seperti menu musiman, varian ukuran baru, atau menu yang sempat tidak tersedia). "
        "Evaluasi kuadran untuk menu tersebut perlu mempertimbangkan durasi penjualannya.",
        icon=None
    )

st.write("")

# --------------------------------------------------------------------------------------
# 6. TABEL RINCIAN DAN REKOMENDASI STRATEGIS BISNIS
# --------------------------------------------------------------------------------------
st.markdown("### 3. Rincian Data Menu & Rekomendasi Strategis")

t_all, t_s, t_p, t_z, t_d = st.tabs([
    "Seluruh Menu",
    "Menu Stars",
    "Menu Plowhorses",
    "Menu Puzzles",
    "Menu Dogs"
])

cols_display = [
    "product_name", "product_category", "qty", "menu_mix_pct",
    "contribution_margin", "revenue", "popularity_status", "profit_status",
    "quadrant", "catatan_periode"
]

with t_all:
    df_all_table = menu_df[cols_display].sort_values("qty", ascending=False).copy()
    df_all_table.columns = [
        "Nama Menu", "Kategori", "Porsi Terjual", "Popularitas (%)",
        "Untung / Porsi", "Total Omzet", "Status Popularitas", "Status Keuntungan",
        "Kuadran", "Ketersediaan"
    ]
    df_all_table["Popularitas (%)"] = df_all_table["Popularitas (%)"].apply(lambda v: f"{v:.2f}%")
    df_all_table["Untung / Porsi"] = df_all_table["Untung / Porsi"].apply(fmt_rp)
    df_all_table["Total Omzet"] = df_all_table["Total Omzet"].apply(fmt_rp)
    st.dataframe(df_all_table, hide_index=True, use_container_width=True, height=320)

with t_s:
    df_s = menu_df[menu_df["quadrant"] == "STARS"][cols_display].sort_values("qty", ascending=False).copy()
    if len(df_s) > 0:
        df_s.columns = ["Nama Menu", "Kategori", "Porsi Terjual", "Popularitas (%)", "Untung / Porsi", "Total Omzet", "Status Popularitas", "Status Keuntungan", "Kuadran", "Ketersediaan"]
        df_s["Popularitas (%)"] = df_s["Popularitas (%)"].apply(lambda v: f"{v:.2f}%")
        df_s["Untung / Porsi"] = df_s["Untung / Porsi"].apply(fmt_rp)
        df_s["Total Omzet"] = df_s["Total Omzet"].apply(fmt_rp)
        st.dataframe(df_s, hide_index=True, use_container_width=True, height=200)
    st.success("Rekomendasi Operasional STARS: Pertahankan standar porsi, resep, serta kualitas bahan baku. Jangan sembarangan mengubah formula menu ini karena menjadi tulang punggung kepuasan pelanggan.")

with t_p:
    df_p = menu_df[menu_df["quadrant"] == "PLOWHORSES"][cols_display].sort_values("qty", ascending=False).copy()
    if len(df_p) > 0:
        df_p.columns = ["Nama Menu", "Kategori", "Porsi Terjual", "Popularitas (%)", "Untung / Porsi", "Total Omzet", "Status Popularitas", "Status Keuntungan", "Kuadran", "Ketersediaan"]
        df_p["Popularitas (%)"] = df_p["Popularitas (%)"].apply(lambda v: f"{v:.2f}%")
        df_p["Untung / Porsi"] = df_p["Untung / Porsi"].apply(fmt_rp)
        df_p["Total Omzet"] = df_p["Total Omzet"].apply(fmt_rp)
        st.dataframe(df_p, hide_index=True, use_container_width=True, height=200)
    else:
        st.info("Tidak ada menu dalam kuadran Plowhorses pada filter aktif.")
    st.warning("Rekomendasi Operasional PLOWHORSES: Naikkan harga secara bertahap atau kurangi sedikit ukuran porsi untuk menekan modal bahan baku tanpa menurunkan minat beli pelanggan.")

with t_z:
    df_z = menu_df[menu_df["quadrant"] == "PUZZLES"][cols_display].sort_values("contribution_margin", ascending=False).copy()
    if len(df_z) > 0:
        df_z.columns = ["Nama Menu", "Kategori", "Porsi Terjual", "Popularitas (%)", "Untung / Porsi", "Total Omzet", "Status Popularitas", "Status Keuntungan", "Kuadran", "Ketersediaan"]
        df_z["Popularitas (%)"] = df_z["Popularitas (%)"].apply(lambda v: f"{v:.2f}%")
        df_z["Untung / Porsi"] = df_z["Untung / Porsi"].apply(fmt_rp)
        df_z["Total Omzet"] = df_z["Total Omzet"].apply(fmt_rp)
        st.dataframe(df_z, hide_index=True, use_container_width=True, height=200)
    else:
        st.info("Tidak ada menu dalam kuadran Puzzles pada filter aktif.")
    st.info("Rekomendasi Operasional PUZZLES: Gencarkan promosi, letakkan foto produk di kasir, dan latih staf untuk menawarkan menu ini (*suggestive selling*), atau jadikan bagian dari paket hemat.")

with t_d:
    df_d = menu_df[menu_df["quadrant"] == "DOGS"][cols_display].sort_values("qty", ascending=True).copy()
    if len(df_d) > 0:
        df_d.columns = ["Nama Menu", "Kategori", "Porsi Terjual", "Popularitas (%)", "Untung / Porsi", "Total Omzet", "Status Popularitas", "Status Keuntungan", "Kuadran", "Ketersediaan"]
        df_d["Popularitas (%)"] = df_d["Popularitas (%)"].apply(lambda v: f"{v:.2f}%")
        df_d["Untung / Porsi"] = df_d["Untung / Porsi"].apply(fmt_rp)
        df_d["Total Omzet"] = df_d["Total Omzet"].apply(fmt_rp)
        st.dataframe(df_d, hide_index=True, use_container_width=True, height=200)
    else:
        st.info("Tidak ada menu dalam kuadran Dogs pada filter aktif.")
    st.error("Rekomendasi Operasional DOGS: Tinjau kembali bahan bakunya. Naikkan harga jika ada konsumen setia, atau hilangkan dari daftar menu agar tidak membebani biaya modal operasional.")

