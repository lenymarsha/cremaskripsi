"""
pages/menu_performance.py
==========================
Halaman "Analisis Performa Menu" (Menu Performance & Optimization):
1. Analisis Pergerakan Item (Item Movement Analysis) - Fast Moving vs Slow Moving (Rumus 7)
2. Menu Engineering Matrix (Kasavana & Smith / Noone & Cachia) - 4 Kuadran (Rumus 8, 9, 10, 11 & Tabel 3.1)
3. Analisis Pareto (80/20 Rule)
4. Market Basket Analysis / Kombinasi Produk (Peluang Bundling)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.queries import (
    get_data_date_range,
    get_menu_performance,
    get_product_combinations
)
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header("Analisis Performa Menu", subtitle="Item Movement Analysis & Menu Engineering Matrix")

# --------------------------------------------------------------------------------------
# 1. FILTER SIDEBAR
# --------------------------------------------------------------------------------------
min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)

st.info(
    "ℹ️ **Catatan Kebijakan Analisis:** Semua analisis performa menu secara otomatis "
    "**mengecualikan transaksi input manual kasir** (`is_manual_entry = false`), karena item manual "
    "bukan merupakan produk menu tunggal yang spesifik.",
    icon="ℹ️"
)

# Ambil data menu dari database warehouse
menu_df = get_menu_performance(filters)

if len(menu_df) == 0:
    st.warning("⚠️ Tidak ada data transaksi menu pada periode atau filter yang dipilih.")
    st.stop()

# --------------------------------------------------------------------------------------
# 2. PERHITUNGAN MATEMATIS SESUAI BAB 3 SKRIPSI
# --------------------------------------------------------------------------------------
n_menu = len(menu_df)
total_sold = float(menu_df["qty"].sum())
total_rev = float(menu_df["revenue"].sum())

# Rumus 7: Average Quantity
avg_qty_threshold = total_sold / n_menu if n_menu > 0 else 0.0

# Rumus 8 & 9: Menu Mix % & Average Menu Mix %
menu_df["menu_mix_pct"] = (menu_df["qty"] / total_sold * 100) if total_sold > 0 else 0.0
avg_menu_mix_threshold = 100.0 / n_menu if n_menu > 0 else 0.0

# Rumus 11: Average Revenue Threshold (Proxy Margin/Revenue)
avg_rev_threshold = total_rev / n_menu if n_menu > 0 else 0.0

# Klasifikasi 1: Item Movement (Fast vs Slow Moving)
menu_df["movement_category"] = np.where(
    menu_df["qty"] >= avg_qty_threshold,
    "Fast Moving",
    "Slow Moving"
)

# Klasifikasi 2: Menu Engineering Matrix (Kasavana & Smith / Noone & Cachia)
menu_df["popularity_status"] = np.where(
    menu_df["menu_mix_pct"] >= avg_menu_mix_threshold,
    "Tinggi",
    "Rendah"
)
menu_df["profit_status"] = np.where(
    menu_df["revenue"] >= avg_rev_threshold,
    "Tinggi",
    "Rendah"
)


def assign_quadrant(row):
    high_pop = row["popularity_status"] == "Tinggi"
    high_prof = row["profit_status"] == "Tinggi"
    if high_pop and high_prof:
        return "STARS"
    elif high_pop and not high_prof:
        return "PLOWHORSES"
    elif not high_pop and high_prof:
        return "PUZZLES"
    else:
        return "DOGS"


menu_df["quadrant"] = menu_df.apply(assign_quadrant, axis=1)

# Format helper
def fmt_rp(v):
    return f"Rp {v:,.0f}"

def fmt_jt(v):
    return f"Rp {v / 1_000_000:,.1f} Jt"


# ======================================================================================
# BAGIAN 1: ANALISIS PERGERAKAN ITEM (ITEM MOVEMENT ANALYSIS)
# ======================================================================================
st.markdown("### 1. Analisis Pergerakan Item (Item Movement Analysis)")
st.markdown(
    "Mengidentifikasi pergerakan penjualan tiap menu menggunakan kuantitas penjualan "
    "sebagai metrik utama berdasarkan **Rumus (7)**. Menu diklasifikasikan ke dalam **Fast Moving** "
    "jika penjualannya di atas/sama dengan rata-rata, dan **Slow Moving** jika di bawah rata-rata."
)

with st.expander("📐 Lihat Rumus & Landasan Teori (Rumus 7)"):
    st.latex(r"\text{Average Quantity} = \frac{\text{Total Item Sold}}{\text{Jumlah Item Menu}}")
    st.markdown(
        f"- **Total Item Sold:** `{total_sold:,.0f}` porsi  \n"
        f"- **Jumlah Item Menu (N):** `{n_menu}` menu  \n"
        f"- **Ambang Batas (Threshold):** `Average Quantity = {avg_qty_threshold:.1f}` porsi"
    )

# 5 Kartu KPI Pergerakan Item
c1, c2, c3, c4, c5 = st.columns(5)
n_fast = int((menu_df["movement_category"] == "Fast Moving").sum())
n_slow = int((menu_df["movement_category"] == "Slow Moving").sum())

c1.metric("📦 Total Item Sold", f"{total_sold:,.0f} Porsi", help="Total kuantitas item terjual seluruh menu")
c2.metric("📋 Jumlah Menu", f"{n_menu} Menu", help="Total variasi menu aktif")
c3.metric("🎯 Threshold (Avg Qty)", f"{avg_qty_threshold:.1f} Porsi", help="Rata-rata penjualan per item menu (Rumus 7)")
c4.metric("🚀 Fast Moving", f"{n_fast} Menu", f"{n_fast/n_menu*100:.0f}% Total Menu", delta_color="normal")
c5.metric("🐌 Slow Moving", f"{n_slow} Menu", f"{n_slow/n_menu*100:.0f}% Total Menu", delta_color="inverse")

st.write("")

# Visualisasi Horizontal Bar Chart: Fast vs Slow Moving
col_chart, col_side = st.columns([2.2, 1])

with col_chart:
    st.markdown("##### 📊 Visualisasi Pergerakan Penjualan Tiap Menu")
    
    # Sort data berdasarkan kuantitas penjualan ascending untuk horizontal bar
    movement_sorted = menu_df.sort_values("qty", ascending=True).copy()
    
    bar_colors = [
        "#16a34a" if cat == "Fast Moving" else "#D9A15B"
        for cat in movement_sorted["movement_category"]
    ]
    
    fig_movement = go.Figure()
    fig_movement.add_trace(go.Bar(
        y=movement_sorted["product_name"],
        x=movement_sorted["qty"],
        orientation="h",
        marker_color=bar_colors,
        text=[f"{q:,.0f} ({cat})" for q, cat in zip(movement_sorted["qty"], movement_sorted["movement_category"])],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Kategori: %{customdata[0]}<br>Terjual: %{x:,.0f} porsi<br>Revenue: Rp %{customdata[1]:,.0f}<extra></extra>",
        customdata=list(zip(movement_sorted["product_category"], movement_sorted["revenue"]))
    ))
    
    # Garis vertikal batas Average Quantity (Threshold)
    fig_movement.add_vline(
        x=avg_qty_threshold,
        line_dash="dash",
        line_color="#dc2626",
        line_width=2,
        annotation_text=f"Rata-rata: {avg_qty_threshold:.1f} Porsi",
        annotation_position="top right",
        annotation_font_color="#dc2626",
        annotation_font_size=11
    )
    
    fig_movement.update_layout(
        height=max(480, len(movement_sorted) * 18),
        margin=dict(l=10, r=40, t=20, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Jumlah Porsi Terjual (Kuantitas)", gridcolor="rgba(33,29,94,0.08)"),
        yaxis=dict(title=None, tickfont=dict(size=10)),
        showlegend=False
    )
    st.plotly_chart(fig_movement, use_container_width=True, config={"displayModeBar": False})

with col_side:
    st.markdown("##### 📌 Ringkasan Fast vs Slow")
    
    with st.container(border=True):
        st.markdown(f"**🚀 Menu Fast Moving ({n_fast} Menu):**")
        st.caption(f"Menyumbang **{menu_df[menu_df['movement_category']=='Fast Moving']['qty'].sum()/total_sold*100:.1f}%** dari total unit terjual.")
        top_fast = menu_df[menu_df["movement_category"] == "Fast Moving"].sort_values("qty", ascending=False).head(5)
        for _, r in top_fast.iterrows():
            st.markdown(f"- **{r['product_name']}** ({r['qty']:,.0f} porsi · {fmt_jt(r['revenue'])})")
            
    with st.container(border=True):
        st.markdown(f"**🐌 Menu Slow Moving ({n_slow} Menu):**")
        st.caption("Penjualan di bawah rata-rata. Perlu evaluasi atau strategi bundling promosi.")
        top_slow = menu_df[menu_df["movement_category"] == "Slow Moving"].sort_values("qty", ascending=True).head(5)
        for _, r in top_slow.iterrows():
            st.markdown(f"- **{r['product_name']}** ({r['qty']:,.0f} porsi · {fmt_jt(r['revenue'])})")

# Tab Rincian Tabel Pergerakan Menu
tab_all, tab_fast, tab_slow = st.tabs(["📋 Semua Menu Terklasifikasi", "🚀 Daftar Fast Moving", "🐌 Daftar Slow Moving"])

with tab_all:
    display_cols = ["product_name", "product_category", "qty", "menu_mix_pct", "revenue", "movement_category"]
    df_show = menu_df[display_cols].sort_values("qty", ascending=False).copy()
    df_show.columns = ["Nama Menu", "Kategori", "Qty Terjual", "Menu Mix (%)", "Revenue", "Klasifikasi Pergerakan"]
    df_show["Menu Mix (%)"] = df_show["Menu Mix (%)"].apply(lambda v: f"{v:.2f}%")
    df_show["Revenue"] = df_show["Revenue"].apply(fmt_rp)
    st.dataframe(df_show, hide_index=True, use_container_width=True, height=280)

with tab_fast:
    df_fast = menu_df[menu_df["movement_category"] == "Fast Moving"][["product_name", "product_category", "qty", "revenue"]].sort_values("qty", ascending=False)
    df_fast.columns = ["Nama Menu", "Kategori", "Qty Terjual", "Revenue"]
    df_fast["Revenue"] = df_fast["Revenue"].apply(fmt_rp)
    st.dataframe(df_fast, hide_index=True, use_container_width=True, height=240)
    st.success("💡 **Rekomendasi Fast Moving:** Pastikan ketersediaan stok bahan baku selalu terjaga dan pertahankan konsistensi rasa.")

with tab_slow:
    df_slow = menu_df[menu_df["movement_category"] == "Slow Moving"][["product_name", "product_category", "qty", "last_sold_date", "revenue"]].sort_values("qty", ascending=True)
    df_slow.columns = ["Nama Menu", "Kategori", "Qty Terjual", "Terakhir Terjual", "Revenue"]
    df_slow["Revenue"] = df_slow["Revenue"].apply(fmt_rp)
    df_slow["Terakhir Terjual"] = pd.to_datetime(df_slow["Terakhir Terjual"]).dt.strftime("%d %b %Y")
    st.dataframe(df_slow, hide_index=True, use_container_width=True, height=240)
    st.warning("⚠️ **Rekomendasi Slow Moving:** Lakukan promosi berkala, paket kombo dengan item Fast Moving, atau evaluasi eksistensi menu.")

st.divider()

# ======================================================================================
# BAGIAN 2: MENU ENGINEERING MATRIX (MATRIKS REKAYASA MENU)
# ======================================================================================
st.markdown("### 2. Menu Engineering Matrix (Kasavana & Smith / Noone & Cachia)")
st.markdown(
    "Melanjutkan analisis ke tingkat strategis dengan menggabungkan dua dimensi: "
    "**Popularitas (Menu Mix %)** dan **Kontribusi Pendapatan (Revenue)** untuk memetakan menu "
    "ke dalam **Empat Kuadran Strategis (Tabel 3.1)**."
)

with st.expander("📐 Lihat Rumus & Landasan Teori Matriks (Rumus 8, 9, 10, 11 & Tabel 3.1)"):
    col_r1, col_r2 = st.columns(2)
    with col_r1:
        st.markdown("**Dimensi 1: Popularitas (Popularity)**")
        st.latex(r"\text{Menu Mix \%} = \left(\frac{\text{Quantity Item}}{\text{Total Quantity}}\right) \times 100\%")
        st.latex(r"\text{Average Menu Mix \%} = \frac{100\%}{\text{Jumlah Item Menu}}")
        st.caption(f"Ambang Batas Popularitas: **`{avg_menu_mix_threshold:.2f}%`**")
    with col_r2:
        st.markdown("**Dimensi 2: Kontribusi Pendapatan (Profitability/Revenue)**")
        st.latex(r"\text{Total Revenue}_i = \sum \text{Total Harga}_i")
        st.latex(r"\text{Average Revenue} = \frac{\sum_{i=1}^n \text{Revenue}_i}{\text{Jumlah Item Menu}}")
        st.caption(f"Ambang Batas Kontribusi: **`{fmt_rp(avg_rev_threshold)}`**")

# 4 Kartu Ringkasan Kuadran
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
        st.markdown("<span style='color:#16a34a; font-weight:700; font-size:1.1rem;'>⭐ STARS</span>", unsafe_allow_html=True)
        st.markdown(f"**{n_stars} Menu** ({n_stars/n_menu*100:.0f}%)")
        st.markdown(f"<span style='color:#6B6A85; font-size:0.85rem;'>{fmt_jt(rev_stars)} ({rev_stars/total_rev*100:.1f}%)</span>", unsafe_allow_html=True)
        st.caption("Popularitas Tinggi · Kontribusi Tinggi")

with q2:
    with st.container(border=True):
        st.markdown("<span style='color:#D9A15B; font-weight:700; font-size:1.1rem;'>🐴 PLOWHORSES</span>", unsafe_allow_html=True)
        st.markdown(f"**{n_plowhorses} Menu** ({n_plowhorses/n_menu*100:.0f}%)")
        st.markdown(f"<span style='color:#6B6A85; font-size:0.85rem;'>{fmt_jt(rev_plowhorses)} ({rev_plowhorses/total_rev*100:.1f}%)</span>", unsafe_allow_html=True)
        st.caption("Popularitas Tinggi · Kontribusi Rendah")

with q3:
    with st.container(border=True):
        st.markdown("<span style='color:#3730A3; font-weight:700; font-size:1.1rem;'>🧩 PUZZLES</span>", unsafe_allow_html=True)
        st.markdown(f"**{n_puzzles} Menu** ({n_puzzles/n_menu*100:.0f}%)")
        st.markdown(f"<span style='color:#6B6A85; font-size:0.85rem;'>{fmt_jt(rev_puzzles)} ({rev_puzzles/total_rev*100:.1f}%)</span>", unsafe_allow_html=True)
        st.caption("Popularitas Rendah · Kontribusi Tinggi")

with q4:
    with st.container(border=True):
        st.markdown("<span style='color:#dc2626; font-weight:700; font-size:1.1rem;'>🐶 DOGS</span>", unsafe_allow_html=True)
        st.markdown(f"**{n_dogs} Menu** ({n_dogs/n_menu*100:.0f}%)")
        st.markdown(f"<span style='color:#6B6A85; font-size:0.85rem;'>{fmt_jt(rev_dogs)} ({rev_dogs/total_rev*100:.1f}%)</span>", unsafe_allow_html=True)
        st.caption("Popularitas Rendah · Kontribusi Rendah")

st.write("")

# Scatter Plot 4 Kuadran Interaktif
quadrant_colors = {
    "STARS": "#16a34a",
    "PUZZLES": "#3730a3",
    "PLOWHORSES": "#D9A15B",
    "DOGS": "#dc2626"
}

fig_matrix = go.Figure()

for q_name, color in quadrant_colors.items():
    sub_df = menu_df[menu_df["quadrant"] == q_name]
    fig_matrix.add_trace(go.Scatter(
        x=sub_df["menu_mix_pct"],
        y=sub_df["revenue"],
        mode="markers+text",
        name=q_name,
        text=sub_df["product_name"] if len(sub_df) <= 15 else None,
        textposition="top center",
        textfont=dict(size=9, color="#1E1B4B"),
        marker=dict(size=12, color=color, opacity=0.85, line=dict(width=1, color="white")),
        hovertemplate="<b>%{customdata[0]}</b><br>Kuadran: " + q_name + "<br>Menu Mix: %{x:.2f}%<br>Total Revenue: Rp %{y:,.0f}<br>Qty: %{customdata[1]:,.0f} porsi<extra></extra>",
        customdata=list(zip(sub_df["product_name"], sub_df["qty"]))
    ))

# Garis ambang batas vertikal (Menu Mix %) dan horizontal (Revenue)
fig_matrix.add_vline(
    x=avg_menu_mix_threshold,
    line_dash="dot",
    line_color="#9CA3AF",
    line_width=1.5,
    annotation_text=f"Avg Menu Mix: {avg_menu_mix_threshold:.2f}%",
    annotation_position="top left",
    annotation_font_size=10
)
fig_matrix.add_hline(
    y=avg_rev_threshold,
    line_dash="dot",
    line_color="#9CA3AF",
    line_width=1.5,
    annotation_text=f"Avg Revenue: {fmt_rp(avg_rev_threshold)}",
    annotation_position="bottom right",
    annotation_font_size=10
)

# Label watermark 4 kuadran di latar belakang plot
fig_matrix.add_annotation(x=avg_menu_mix_threshold * 1.8, y=avg_rev_threshold * 1.5, text="⭐ STARS", showarrow=False, font=dict(size=14, color="rgba(22, 163, 74, 0.25)"))
fig_matrix.add_annotation(x=avg_menu_mix_threshold * 1.8, y=avg_rev_threshold * 0.4, text="🐴 PLOWHORSES", showarrow=False, font=dict(size=14, color="rgba(217, 161, 91, 0.25)"))
fig_matrix.add_annotation(x=avg_menu_mix_threshold * 0.3, y=avg_rev_threshold * 1.5, text="🧩 PUZZLES", showarrow=False, font=dict(size=14, color="rgba(55, 48, 163, 0.25)"))
fig_matrix.add_annotation(x=avg_menu_mix_threshold * 0.3, y=avg_rev_threshold * 0.4, text="🐶 DOGS", showarrow=False, font=dict(size=14, color="rgba(220, 38, 38, 0.25)"))

fig_matrix.update_layout(
    height=480,
    margin=dict(l=10, r=10, t=10, b=10),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(title="Popularitas (Menu Mix %) →", gridcolor="rgba(33,29,94,0.06)"),
    yaxis=dict(title="Kontribusi Keuntungan (Total Revenue Rp) →", gridcolor="rgba(33,29,94,0.06)"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)

st.plotly_chart(fig_matrix, use_container_width=True, config={"displayModeBar": False})

# Tab Rincian Strategis Tiap Kuadran
tab_s, tab_p, tab_z, tab_d, tab_mat = st.tabs([
    "⭐ Stars (Menu Bintang)",
    "🐴 Plowhorses (Kuda Penarik)",
    "🧩 Puzzles (Teka-Teki)",
    "🐶 Dogs (Anjing)",
    "📑 Matriks Lengkap (Semua Kuadran)"
])

with tab_s:
    df_s = menu_df[menu_df["quadrant"] == "STARS"][["product_name", "product_category", "qty", "menu_mix_pct", "revenue"]].sort_values("revenue", ascending=False)
    df_s.columns = ["Nama Menu", "Kategori", "Qty Terjual", "Menu Mix (%)", "Total Revenue"]
    df_s["Menu Mix (%)"] = df_s["Menu Mix (%)"].apply(lambda v: f"{v:.2f}%")
    df_s["Total Revenue"] = df_s["Total Revenue"].apply(fmt_rp)
    st.dataframe(df_s, hide_index=True, use_container_width=True, height=220)
    st.success("🎯 **Strategi Manajerial STARS:** Menu andalan bisnis! Jaga konsistensi kualitas rasa, jangan ubah resep drastis, dan pastikan stok bahan baku tidak pernah habis.")

with tab_p:
    df_p = menu_df[menu_df["quadrant"] == "PLOWHORSES"][["product_name", "product_category", "qty", "menu_mix_pct", "revenue"]].sort_values("qty", ascending=False)
    if len(df_p) > 0:
        df_p.columns = ["Nama Menu", "Kategori", "Qty Terjual", "Menu Mix (%)", "Total Revenue"]
        df_p["Menu Mix (%)"] = df_p["Menu Mix (%)"].apply(lambda v: f"{v:.2f}%")
        df_p["Total Revenue"] = df_p["Total Revenue"].apply(fmt_rp)
        st.dataframe(df_p, hide_index=True, use_container_width=True, height=180)
    else:
        st.info("Tidak ada menu yang masuk ke kuadran Plowhorses pada filter ini.")
    st.warning("🎯 **Strategi Manajerial PLOWHORSES:** Laris dibeli pelanggan tetapi pendapatan per item relatif kecil. Buat paket bundling dengan menu berpendapatan tinggi atau lakukan sedikit penyesuaian porsi/harga.")

with tab_z:
    df_z = menu_df[menu_df["quadrant"] == "PUZZLES"][["product_name", "product_category", "qty", "menu_mix_pct", "revenue"]].sort_values("revenue", ascending=False)
    df_z.columns = ["Nama Menu", "Kategori", "Qty Terjual", "Menu Mix (%)", "Total Revenue"]
    df_z["Menu Mix (%)"] = df_z["Menu Mix (%)"].apply(lambda v: f"{v:.2f}%")
    df_z["Total Revenue"] = df_z["Total Revenue"].apply(fmt_rp)
    st.dataframe(df_z, hide_index=True, use_container_width=True, height=220)
    st.info("🎯 **Strategi Manajerial PUZZLES:** Menghasilkan pendapatan besar per penjualan namun volume pesanan masih rendah. Tingkatkan promosi, rekomendasikan saat kasir melayani pesanan, atau perbaiki posisi di papan menu.")

with tab_d:
    df_d = menu_df[menu_df["quadrant"] == "DOGS"][["product_name", "product_category", "qty", "menu_mix_pct", "revenue"]].sort_values("qty", ascending=True)
    df_d.columns = ["Nama Menu", "Kategori", "Qty Terjual", "Menu Mix (%)", "Total Revenue"]
    df_d["Menu Mix (%)"] = df_d["Menu Mix (%)"].apply(lambda v: f"{v:.2f}%")
    df_d["Total Revenue"] = df_d["Total Revenue"].apply(fmt_rp)
    st.dataframe(df_d, hide_index=True, use_container_width=True, height=220)
    st.error("🎯 **Strategi Manajerial DOGS:** Popularitas dan kontribusi pendapatan rendah. Evaluasi resep, ganti varian rasa yang lebih diminati, atau pertimbangkan untuk menghapusnya dari menu operasional.")

with tab_mat:
    df_mat = menu_df[["product_name", "product_category", "qty", "menu_mix_pct", "revenue", "popularity_status", "profit_status", "quadrant"]].sort_values("revenue", ascending=False).copy()
    df_mat.columns = ["Nama Menu", "Kategori", "Qty", "Menu Mix (%)", "Revenue", "Popularitas", "Kontribusi", "Kuadran"]
    df_mat["Menu Mix (%)"] = df_mat["Menu Mix (%)"].apply(lambda v: f"{v:.2f}%")
    df_mat["Revenue"] = df_mat["Revenue"].apply(fmt_rp)
    st.dataframe(df_mat, hide_index=True, use_container_width=True, height=320)
