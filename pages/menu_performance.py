# Halaman Menu Performance: Item Movement, Menu Engineering Matrix, dan Tabel Klasifikasi.
# Design System "Espresso & Crema" (60/30/10) tanpa ungu/indigo.

import math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (
    COLOR_CHART_FAST,
    COLOR_CHART_SLOW,
    COLOR_CHART_AVG_LINE,
    COLOR_CHART_THRESHOLD,
    QUADRANT_CONFIG,
    SEASONAL_MENU_ITEMS
)
from database import get_date_bounds, get_menu_performance_data
from filters import render_filter_bar
from menu_engineering import calculate_item_movement, calculate_menu_engineering_matrix
from metrics import (
    format_rupiah,
    format_rupiah_compact,
    format_integer,
    format_decimal,
    format_title_case
)
from ui import inject_custom_css, render_executive_header, apply_chart_theme, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# Header & Filter Sidebar
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Menu Performance")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Menu Performance",
    subtitle=f"Analisis popularitas Item Movement dan kuadran margin Kasavana & Smith ({total_days} hari aktif)",
    meta_pills=filters["meta_pills"]
)

if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# Ambil data menu resmi (tanpa input manual)
raw_menu_df = get_menu_performance_data(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"]
)

if raw_menu_df.empty:
    st.info("Tidak ada data transaksi menu pada filter yang dipilih.")
    st.stop()

# Kontrol Filter Khusus Cakupan Menu: Pelacakan Menu Seasonal vs Reguler
col_status_info, col_seasonal_toggle = st.columns([2.5, 2.2])
with col_seasonal_toggle:
    scope_menu = st.segmented_control(
        "Cakupan Menu:",
        options=["Semua Menu", "Hanya Menu Reguler", "Hanya Menu Seasonal"],
        default="Semua Menu",
        key="widget_scope_menu",
        help="Pilih cakupan menu untuk melacak menu musiman (seasonal) atau fokus hanya pada menu reguler."
    )
    if scope_menu is None:
        scope_menu = "Semua Menu"

if scope_menu == "Hanya Menu Reguler":
    raw_menu_df = raw_menu_df[~raw_menu_df["is_seasonal"]].copy()
elif scope_menu == "Hanya Menu Seasonal":
    raw_menu_df = raw_menu_df[raw_menu_df["is_seasonal"]].copy()

with col_status_info:
    if scope_menu == "Semua Menu":
        n_seas = int(raw_menu_df["is_seasonal"].sum())
        st.markdown(
            f'<div style="font-size:13.5px; color:var(--text-muted); padding-top:6px;">'
            f'Menampilkan seluruh menu: <b>{len(raw_menu_df) - n_seas}</b> Menu Reguler & <b>{n_seas}</b> Menu Seasonal / Promo'
            f'</div>',
            unsafe_allow_html=True
        )
    elif scope_menu == "Hanya Menu Reguler":
        st.markdown(
            f'<div style="font-size:13.5px; color:var(--text-muted); padding-top:6px;">'
            f'Menampilkan hanya <b>Menu Reguler Resmi</b> ({len(raw_menu_df)} varian menu; menu seasonal dikecualikan)'
            f'</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f'<div style="font-size:13.5px; color:var(--text-muted); padding-top:6px;">'
            f'Melacak khusus <b>Menu Seasonal / Promo</b> ({len(raw_menu_df)} varian menu musiman dianalisis)'
            f'</div>',
            unsafe_allow_html=True
        )

# Hitung Item Movement & Kuadran Kasavana & Smith
movement_df, avg_qty_sold = calculate_item_movement(raw_menu_df)
matrix_res = calculate_menu_engineering_matrix(raw_menu_df)
matrix_df = matrix_res["df"]

# Tambahkan kolom Nama Menu Title Case
movement_df["product_name_display"] = movement_df["product_name"].apply(format_title_case)
matrix_df["product_name_display"] = matrix_df["product_name"].apply(format_title_case)

# 1. Analisis Item Movement
with st.container(border=True):
    col_t, col_ctl = st.columns([2.5, 2])
    with col_t:
        st.markdown('<div class="section-title" style="margin-top:0;">Item Movement Analysis</div>', unsafe_allow_html=True)
        st.caption("Klasifikasi menu laris (Fast Moving) dan kurang laku (Slow Moving) berdasarkan rata-rata kuantitas terjual.")

    with col_ctl:
        c_mode, c_scope = st.columns(2)
        with c_mode:
            movement_mode = st.segmented_control(
                "Urutkan:",
                options=["By Sales", "By Revenue"],
                default="By Sales",
                key="widget_movement_mode"
            )
            if movement_mode is None:
                movement_mode = "By Sales"

        with c_scope:
            scope_mode = st.segmented_control(
                "Tampilan:",
                options=["Top 15", "Semua"],
                default="Top 15",
                key="widget_movement_scope"
            )
            if scope_mode is None:
                scope_mode = "Top 15"

    if movement_mode == "By Sales":
        sorted_df = movement_df.sort_values(by="total_sold", ascending=True).copy()
        val_col = "total_sold"
    else:
        sorted_df = movement_df.sort_values(by="revenue", ascending=True).copy()
        val_col = "revenue"

    if scope_mode == "Top 15":
        chart_data = sorted_df.tail(15).copy()
    else:
        chart_data = sorted_df.copy()

    # Warna batang: Fast Moving (Cobalt Blue #2563EB) vs Slow Moving (Muted Slate #94A3B8)
    fast_color = COLOR_CHART_FAST
    slow_color = COLOR_CHART_SLOW
    bar_colors = [
        fast_color if status == "Fast Moving" else slow_color
        for status in chart_data["movement_status"]
    ]

    fig_move = go.Figure()
    fig_move.add_trace(go.Bar(
        y=chart_data["product_name_display"],
        x=chart_data[val_col],
        orientation="h",
        marker_color=bar_colors,
        text=chart_data[val_col].apply(lambda v: format_integer(v) if val_col == "total_sold" else format_rupiah_compact(v)),
        textposition="outside",
        textfont=dict(size=11, color="#94A3B8" if dark else "#475569"),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Kategori: %{customdata[0]}<br>"
            "Terjual: %{customdata[1]:,d} porsi<br>"
            "Omzet: Rp %{customdata[2]:,.0f}<br>"
            "Status: %{customdata[3]}<extra></extra>"
        ),
        customdata=list(zip(
            chart_data["product_category"],
            chart_data["total_sold"],
            chart_data["revenue"],
            chart_data["movement_status"]
        ))
    ))

    # Garis rata-rata pada mode By Sales
    if movement_mode == "By Sales":
        avg_line_color = COLOR_CHART_AVG_LINE
        fig_move.add_vline(
            x=avg_qty_sold,
            line_dash="dash",
            line_color=avg_line_color,
            line_width=1.5,
            annotation_text=f"Rata-rata {format_decimal(avg_qty_sold, 1)} porsi",
            annotation_position="bottom right",
            annotation_font=dict(color=avg_line_color, size=11, family="Figtree, sans-serif"),
            annotation_bgcolor="rgba(255, 255, 255, 0.85)" if not dark else "rgba(19, 28, 49, 0.85)"
        )

    chart_height = max(380, len(chart_data) * 26)
    apply_chart_theme(fig_move, height=chart_height)
    fig_move.update_layout(
        xaxis=dict(title=None, showgrid=True),
        yaxis=dict(title=None, tickfont=dict(size=11)),
        margin=dict(l=180, r=60, t=25, b=25)
    )
    st.plotly_chart(fig_move, width="stretch", config={"displayModeBar": False})

    # Slot Temuan
    top5_df = movement_df.sort_values(by="total_sold", ascending=False).head(5)
    top5_pct = (top5_df["total_sold"].sum() / movement_df["total_sold"].sum() * 100) if movement_df["total_sold"].sum() > 0 else 0
    st.markdown(
        f'<div style="background-color: var(--surface-2); border-radius: var(--radius-md); padding: 8px 14px; font-size: 13px; color: var(--text-muted);">'
        f'<b>Temuan:</b> 5 menu terlaris menyumbang <b>{format_decimal(top5_pct, 1)}%</b> dari seluruh volume pesanan terjual.'
        f'</div>',
        unsafe_allow_html=True
    )
    st.caption("Porsi penjualan menu dibandingkan garis ambang batas rata-rata kedai.")

# 2. Matriks Menu Engineering (Kasavana & Smith)
with st.container(border=True):
    col_mem_t, col_scale_t = st.columns([3, 1])
    with col_mem_t:
        st.markdown('<div class="section-title" style="margin-top:0;">Menu Engineering Matrix (Kasavana & Smith)</div>', unsafe_allow_html=True)
    with col_scale_t:
        x_scale_mode = st.segmented_control(
            "Sumbu X:",
            options=["Linear", "Log"],
            default="Linear",
            key="widget_scatter_x_scale",
            help="Gunakan skala Log jika titik menu berkumpul padat di dekat nilai nol."
        )

    st.caption(
        f"Pemetaan portofolio produk Kasavana & Smith (1982) berdasarkan Popularitas Menu (%) "
        f"dan Margin Kontribusi per unit untuk periode aktif ({total_days} hari). "
        f"Total volume teranalisis: **{format_integer(matrix_res['total_sold'])} porsi** (Total Omzet: **{format_rupiah(matrix_res['total_revenue'])}**)."
    )

    if not matrix_res["is_meaningful"]:
        st.warning("Jumlah menu aktif kurang dari 4 variasi. Analisis kuadran tidak bermakna secara statistik pada jumlah menu yang terlalu sedikit.")

    # 4 Kartu Ringkasan Kuadran (Desain Rapi dengan Bentuk Geometri Konsisten)
    counts = matrix_df["quadrant"].value_counts().to_dict()
    q_col1, q_col2, q_col3, q_col4 = st.columns(4)
    with q_col1:
        st.markdown(
            f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
            f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#10B981; margin-bottom:4px;">'
            f'<span style="font-size:14px;">●</span> STARS'
            f'</div>'
            f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Stars", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
            f'<div style="font-size:11.5px; color:var(--text-muted);">Tinggi Popularitas & Margin</div>'
            f'</div>', unsafe_allow_html=True
        )
    with q_col2:
        st.markdown(
            f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
            f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#3B82F6; margin-bottom:4px;">'
            f'<span style="font-size:14px;">■</span> PLOWHORSES'
            f'</div>'
            f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Plowhorses", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
            f'<div style="font-size:11.5px; color:var(--text-muted);">Tinggi Volume, Rendah Margin</div>'
            f'</div>', unsafe_allow_html=True
        )
    with q_col3:
        st.markdown(
            f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
            f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#8B5CF6; margin-bottom:4px;">'
            f'<span style="font-size:14px;">◆</span> PUZZLES'
            f'</div>'
            f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Puzzles", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
            f'<div style="font-size:11.5px; color:var(--text-muted);">Rendah Volume, Tinggi Margin</div>'
            f'</div>', unsafe_allow_html=True
        )
    with q_col4:
        st.markdown(
            f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-lg); padding:16px; box-shadow:var(--shadow-card);">'
            f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; font-weight:700; color:#F59E0B; margin-bottom:4px;">'
            f'<span style="font-size:14px;">▲</span> DOGS'
            f'</div>'
            f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-bottom:2px;">{counts.get("Dogs", 0)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
            f'<div style="font-size:11.5px; color:var(--text-muted);">Rendah Volume & Margin</div>'
            f'</div>', unsafe_allow_html=True
        )

    st.write("")

    pop_thresh = matrix_res["popularity_threshold"]
    margin_thresh = matrix_res["margin_threshold"]

    # Identifikasi menu yang akan ditampilkan label permanen (anti-tabrakan)
    # Aturan Bagian 10: Tampilkan label permanen HANYA untuk:
    # 1. Semua Stars
    # 2. Top 5 popularitas tertinggi
    # 3. Top 3 margin tertinggi
    stars_set = set(matrix_df[matrix_df["quadrant"] == "Stars"]["product_name"])
    top_pop_set = set(matrix_df.sort_values(by="menu_mix_pct", ascending=False).head(5)["product_name"])
    top_margin_set = set(matrix_df.sort_values(by="unit_margin", ascending=False).head(3)["product_name"])
    labeled_menus = stars_set | top_pop_set | top_margin_set

    fig_matrix = go.Figure()

    # Warna kuadran dari konfigurasi resmi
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
                    "<b>%{customdata[0]}</b> (%{customdata[3]})<br>"
                    "Kategori: %{customdata[1]}<br>"
                    "Kuadran: " + quad_name + "<br>"
                    "Popularitas Menu: %{x:.2f}% (Menu Mix)<br>"
                    "Margin / unit: Rp %{y:,.0f}<br>"
                    "Kuantitas Terjual: %{customdata[2]:,d} porsi<extra></extra>"
                ),
                customdata=list(zip(
                    sub_df["product_name_display"],
                    sub_df["product_category"],
                    sub_df["total_sold"],
                    sub_df["is_seasonal"].apply(lambda s: "Seasonal" if s else "Reguler")
                ))
            ))

    # Garis Ambang Batas Putus-putus
    thresh_color = COLOR_CHART_THRESHOLD
    fig_matrix.add_vline(
        x=pop_thresh,
        line_dash="dash",
        line_color=thresh_color,
        line_width=1.5,
        annotation_text=f"Ambang popularitas {format_decimal(pop_thresh, 2)}%",
        annotation_position="top left",
        annotation_font=dict(size=10.5, color=thresh_color, family="Figtree, sans-serif")
    )
    fig_matrix.add_hline(
        y=margin_thresh,
        line_dash="dash",
        line_color=thresh_color,
        line_width=1.5,
        annotation_text=f"Ambang margin {format_rupiah(margin_thresh)}",
        annotation_position="bottom right",
        annotation_font=dict(size=10.5, color=thresh_color, family="Figtree, sans-serif")
    )

    apply_chart_theme(fig_matrix, height=450, is_scatter=True)
    x_type = "log" if x_scale_mode == "Log" else "linear"
    fig_matrix.update_layout(
        xaxis=dict(
            title=dict(text="Popularitas menu (%)", font=dict(size=12)),
            type=x_type,
            tickformat=",.1f" if x_type == "linear" else None
        ),
        yaxis=dict(
            title=dict(text="Margin per unit (Rp)", font=dict(size=12))
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=60, r=40, t=35, b=45)
    )
    st.plotly_chart(fig_matrix, width="stretch", config={"displayModeBar": True})
    st.caption("Tingkat Popularitas Menu (%) mengukur persentase porsi penjualan menu dibanding total seluruh pesanan (Menu Mix %).")

# 3. Tabel Detail Kinerja Menu
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Tabel Detail Kinerja Seluruh Menu</div>', unsafe_allow_html=True)

    col_search, col_fquad, col_ftipe = st.columns([2, 1, 1])
    with col_search:
        search_kw = st.text_input("Cari nama menu:", placeholder="Ketik nama menu untuk menyaring...", key="search_menu_input")
    with col_fquad:
        quad_filter = st.selectbox(
            "Filter Kuadran:",
            options=["Semua Kuadran", "Stars", "Plowhorses", "Puzzles", "Dogs"],
            key="filter_quad_select"
        )
    with col_ftipe:
        tipe_filter = st.selectbox(
            "Filter Tipe Menu:",
            options=["Semua Tipe", "Reguler Saja", "Seasonal Saja"],
            key="filter_tipe_select"
        )

    # Gabungkan metrik Item Movement dan Matrix
    merged_detail = pd.merge(
        matrix_df,
        movement_df[["product_name", "movement_status"]],
        on="product_name",
        how="left"
    )

    merged_detail["Tipe Menu"] = merged_detail.get("is_seasonal", merged_detail["product_name"].isin(SEASONAL_MENU_ITEMS)).apply(
        lambda x: "Seasonal" if x else "Reguler"
    )

    if search_kw:
        merged_detail = merged_detail[
            merged_detail["product_name"].str.contains(search_kw, case=False, na=False) |
            merged_detail["product_name_display"].str.contains(search_kw, case=False, na=False)
        ]

    if quad_filter != "Semua Kuadran":
        merged_detail = merged_detail[merged_detail["quadrant"] == quad_filter]

    if tipe_filter == "Reguler Saja":
        merged_detail = merged_detail[merged_detail["Tipe Menu"] == "Reguler"]
    elif tipe_filter == "Seasonal Saja":
        merged_detail = merged_detail[merged_detail["Tipe Menu"] == "Seasonal"]

    # Simbol kuadran
    quad_symbols = {
        "Stars": "● Stars",
        "Plowhorses": "■ Plowhorses",
        "Puzzles": "◆ Puzzles",
        "Dogs": "▲ Dogs"
    }

    display_tbl = pd.DataFrame()
    display_tbl["Nama Menu"] = merged_detail["product_name_display"]
    display_tbl["Tipe"] = merged_detail["Tipe Menu"]
    display_tbl["Kategori"] = merged_detail["product_category"]
    display_tbl["Terjual (Porsi)"] = merged_detail["total_sold"].apply(format_integer)
    display_tbl["Total Omzet"] = merged_detail["revenue"].apply(format_rupiah)
    display_tbl["Item Movement"] = merged_detail["movement_status"]
    display_tbl["Margin per Unit"] = merged_detail["unit_margin"].apply(format_rupiah)
    display_tbl["Popularitas Menu (%)"] = merged_detail["menu_mix_pct"].apply(lambda x: f"{x:.2f}%".replace(".", ","))
    display_tbl["Kuadran"] = merged_detail["quadrant"].map(quad_symbols)

    st.dataframe(
        display_tbl,
        column_config={
            "Popularitas Menu (%)": st.column_config.TextColumn(
                "Popularitas Menu (%)",
                help="Persentase porsi penjualan menu ini terhadap seluruh menu terjual (istilah teknis: Menu Mix %)"
            ),
        },
        width="stretch",
        hide_index=True
    )
