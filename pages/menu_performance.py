# pages/menu_performance.py
# Halaman Menu Engineering Matrix (MEM): Pemetaan portofolio produk menggunakan metode Kasavana & Smith (1982).

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (
    COLOR_CHART_THRESHOLD,
    QUADRANT_CONFIG,
    SEASONAL_MENU_ITEMS
)
from database import get_date_bounds, get_menu_performance_data
from filters import render_filter_bar
from menu_engineering import calculate_item_movement, calculate_menu_engineering_matrix
from metrics import (
    format_rupiah,
    format_integer,
    format_decimal,
    format_title_case
)
from ui import inject_custom_css, render_executive_header, apply_chart_theme, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# Header halaman dan filter sidebar
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Menu Performance")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Menu Engineering Matrix (MEM)",
    subtitle=f"Evaluasi performa menu berdasarkan popularitas dan profitabilitas Kasavana & Smith ({total_days} hari aktif)",
    meta_pills=filters["meta_pills"]
)

if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# Mengambil data transaksi menu resmi
raw_menu_df = get_menu_performance_data(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"]
)

if raw_menu_df.empty:
    st.info("Tidak ada data transaksi menu pada filter yang dipilih.")
    st.stop()

# Hitung metrik Menu Engineering Matrix dan Item Movement
movement_df, avg_qty_sold = calculate_item_movement(raw_menu_df)
matrix_res = calculate_menu_engineering_matrix(raw_menu_df)
matrix_df = matrix_res["df"]

# Format nama menu untuk tampilan
movement_df["product_name_display"] = movement_df["product_name"].apply(format_title_case)
matrix_df["product_name_display"] = matrix_df["product_name"].apply(format_title_case)

# 1. Empat Kartu Ringkasan Kuadran Kasavana & Smith
st.markdown('<div class="section-title">Ringkasan Kuadran Menu</div>', unsafe_allow_html=True)
counts = matrix_df["quadrant"].value_counts().to_dict()

q1, q2, q3, q4 = st.columns(4)
with q1:
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#10B981; margin-bottom:4px;">'
        f'<span style="font-size:14px;">●</span> STARS'
        f'</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Stars", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Popularitas Tinggi & Margin Tinggi</div>'
        f'</div>', unsafe_allow_html=True
    )
with q2:
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#3B82F6; margin-bottom:4px;">'
        f'<span style="font-size:14px;">■</span> PLOWHORSES'
        f'</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Plowhorses", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Popularitas Tinggi & Margin Rendah</div>'
        f'</div>', unsafe_allow_html=True
    )
with q3:
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#8B5CF6; margin-bottom:4px;">'
        f'<span style="font-size:14px;">◆</span> PUZZLES'
        f'</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Puzzles", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Popularitas Rendah & Margin Tinggi</div>'
        f'</div>', unsafe_allow_html=True
    )
with q4:
    st.markdown(
        f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
        f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#F59E0B; margin-bottom:4px;">'
        f'<span style="font-size:14px;">▲</span> DOGS'
        f'</div>'
        f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Dogs", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
        f'<div style="font-size:11.5px; color:var(--text-muted);">Popularitas Rendah & Margin Rendah</div>'
        f'</div>', unsafe_allow_html=True
    )

st.write("")

# 2. Scatter Plot Visualisasi Menu Engineering Matrix
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Visualisasi Matriks Kasavana & Smith</div>', unsafe_allow_html=True)
    st.caption(
        f"Pemetaan menu berdasarkan Popularitas (Menu Mix %) pada sumbu X dan Margin Kontribusi per unit pada sumbu Y. "
        f"Total volume teranalisis: **{format_integer(matrix_res['total_sold'])} porsi** (Total Omzet: **{format_rupiah(matrix_res['total_revenue'])}**)."
    )

    pop_thresh = matrix_res["popularity_threshold"]
    margin_thresh = matrix_res["margin_threshold"]

    # Menu yang ditampilkan label namanya di grafik (Stars + Top Popularitas)
    stars_set = set(matrix_df[matrix_df["quadrant"] == "Stars"]["product_name"])
    top_pop_set = set(matrix_df.sort_values(by="menu_mix_pct", ascending=False).head(5)["product_name"])
    top_margin_set = set(matrix_df.sort_values(by="unit_margin", ascending=False).head(3)["product_name"])
    labeled_menus = stars_set | top_pop_set | top_margin_set

    fig_matrix = go.Figure()

    quad_colors = {
        "Stars": QUADRANT_CONFIG["Stars"]["color"],
        "Plowhorses": QUADRANT_CONFIG["Plowhorses"]["color"],
        "Puzzles": QUADRANT_CONFIG["Puzzles"]["color"],
        "Dogs": QUADRANT_CONFIG["Dogs"]["color"]
    }

    for quad_name, cfg in QUADRANT_CONFIG.items():
        sub_df = matrix_df[matrix_df["quadrant"] == quad_name].copy()
        if not sub_df.empty:
            sub_df["label_text"] = sub_df.apply(
                lambda r: r["product_name_display"] if r["product_name"] in labeled_menus else None,
                axis=1
            )
            fig_matrix.add_trace(go.Scatter(
                x=sub_df["menu_mix_pct"],
                y=sub_df["unit_margin"],
                mode="markers+text",
                name=cfg["label"],
                text=sub_df["label_text"],
                textposition="top center",
                textfont=dict(size=10, color="#F8FAFC" if dark else "#0F172A", family="Figtree, sans-serif"),
                marker=dict(
                    symbol=cfg["symbol"],
                    size=10,
                    color=quad_colors[quad_name],
                    line=dict(width=1, color="#131C31" if dark else "#FFFFFF")
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Kategori: %{customdata[1]}<br>"
                    "Kuadran: " + quad_name + "<br>"
                    "Popularitas Menu: %{x:.2f}%<br>"
                    "Margin per unit: Rp %{y:,.0f}<br>"
                    "Terjual: %{customdata[2]:,d} porsi<extra></extra>"
                ),
                customdata=list(zip(
                    sub_df["product_name_display"],
                    sub_df["product_category"],
                    sub_df["total_sold"]
                ))
            ))

    # Garis ambang batas Kasavana & Smith
    thresh_color = COLOR_CHART_THRESHOLD
    fig_matrix.add_vline(
        x=pop_thresh,
        line_dash="dash",
        line_color=thresh_color,
        line_width=1.5,
        annotation_text=f"Batas Popularitas ({format_decimal(pop_thresh, 2)}%)",
        annotation_position="top left",
        annotation_font=dict(size=10.5, color=thresh_color, family="Figtree, sans-serif")
    )
    fig_matrix.add_hline(
        y=margin_thresh,
        line_dash="dash",
        line_color=thresh_color,
        line_width=1.5,
        annotation_text=f"Batas Margin ({format_rupiah(margin_thresh)})",
        annotation_position="bottom right",
        annotation_font=dict(size=10.5, color=thresh_color, family="Figtree, sans-serif")
    )

    apply_chart_theme(fig_matrix, height=450, is_scatter=True)
    fig_matrix.update_layout(
        xaxis=dict(
            title=dict(text="Popularitas Menu / Menu Mix (%)", font=dict(size=12)),
            tickformat=",.1f"
        ),
        yaxis=dict(
            title=dict(text="Margin Kontribusi per Unit (Rp)", font=dict(size=12))
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=60, r=40, t=35, b=45)
    )
    st.plotly_chart(fig_matrix, width="stretch", config={"displayModeBar": False})
    st.caption("Garis putus-putus menunjukkan batas ambang popularitas (70% × rata-rata proporsi menu) dan rata-rata margin kontribusi kedai.")

st.write("")

# 3. Tabel Hasil Klasifikasi Menu
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Tabel Klasifikasi Menu Engineering Matrix</div>', unsafe_allow_html=True)

    col_search, col_fquad = st.columns([2.5, 1.5])
    with col_search:
        search_kw = st.text_input("Cari nama menu:", placeholder="Ketik nama menu...", key="search_menu_input")
    with col_fquad:
        quad_filter = st.selectbox(
            "Filter Kuadran:",
            options=["Semua Kuadran", "Stars", "Plowhorses", "Puzzles", "Dogs"],
            key="filter_quad_select"
        )

    # Gabungkan dengan status pergerakan menu
    merged_detail = pd.merge(
        matrix_df,
        movement_df[["product_name", "movement_status"]],
        on="product_name",
        how="left"
    )

    if search_kw:
        merged_detail = merged_detail[
            merged_detail["product_name"].str.contains(search_kw, case=False, na=False) |
            merged_detail["product_name_display"].str.contains(search_kw, case=False, na=False)
        ]

    if quad_filter != "Semua Kuadran":
        merged_detail = merged_detail[merged_detail["quadrant"] == quad_filter]

    quad_labels = {
        "Stars": "● Stars",
        "Plowhorses": "■ Plowhorses",
        "Puzzles": "◆ Puzzles",
        "Dogs": "▲ Dogs"
    }

    display_tbl = pd.DataFrame()
    display_tbl["Nama Menu"] = merged_detail["product_name_display"]
    display_tbl["Kategori"] = merged_detail["product_category"]
    display_tbl["Terjual (Porsi)"] = merged_detail["total_sold"].apply(format_integer)
    display_tbl["Total Pendapatan"] = merged_detail["revenue"].apply(format_rupiah)
    display_tbl["Margin per Unit"] = merged_detail["unit_margin"].apply(format_rupiah)
    display_tbl["Popularitas (%)"] = merged_detail["menu_mix_pct"].apply(lambda x: f"{x:.2f}%")
    display_tbl["Kuadran"] = merged_detail["quadrant"].map(quad_labels)

    st.dataframe(
        display_tbl,
        width="stretch",
        hide_index=True
    )
