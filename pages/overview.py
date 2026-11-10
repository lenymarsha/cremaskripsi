# pages/overview.py
# Halaman Ringkasan: KPI eksekutif, tren pendapatan, dan pola belanja pelanggan.
# Design System: Clean Business Intelligence (Anti-AI-Slop UI/UX, 1 Hue Blue, Tabular Numbers).

import calendar
import datetime as dt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (
    COLOR_PRIMARY,
    MONTH_SHORT_NAMES_ID,
    DAY_NAMES_ID
)
from database import (
    get_date_bounds,
    get_overview_kpis,
    get_kpi_comparison,
    get_excluded_manual_revenue,
    get_monthly_revenue_trend,
    get_daily_revenue_trend,
    get_weekday_weekend_distribution,
    get_hourly_heatmap_distribution
)
from filters import render_filter_bar
from metrics import (
    format_rupiah,
    format_rupiah_compact,
    format_integer,
    format_decimal,
    format_date_id,
    get_kpi_tooltips
)
from ui import inject_custom_css, render_executive_header, render_kpi_grid, apply_chart_theme, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# 1. Header Halaman & Filter Bar Sticky 1 Baris
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Ringkasan")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Ringkasan Penjualan",
    subtitle=f"Performa pendapatan, volume pesanan, dan pola konsumen ({total_days} hari aktif)."
)

# State data kosong (Empty State)
if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# 2. Baris KPI (5 Kartu Bergaya Sama, Tabular Numbers, Definisi Tooltip)
kpi_data = get_overview_kpis(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"],
    include_manual=filters["include_manual"],
    categories_is_all=filters["categories_is_all"]
)

deltas = get_kpi_comparison(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"],
    include_manual=filters["include_manual"],
    categories_is_all=filters["categories_is_all"],
    curr_kpi=kpi_data
)

tooltips = get_kpi_tooltips()
kpi_items = [
    {
        "title": "Total Pendapatan",
        "value": format_rupiah(kpi_data["revenue"]),
        "tooltip": tooltips.get("Total Revenue", "Total pendapatan kotor penjualan."),
        "delta_val": deltas["revenue"]["val"],
        "delta_type": deltas["revenue"]["type"],
        "delta_arrow": deltas["revenue"]["arrow"],
        "delta_label": deltas["revenue"]["label"]
    },
    {
        "title": "Jumlah Transaksi",
        "value": format_integer(kpi_data["orders"]),
        "tooltip": tooltips.get("Total Orders", "Total nota/struk pesanan yang tercatat."),
        "delta_val": deltas["orders"]["val"],
        "delta_type": deltas["orders"]["type"],
        "delta_arrow": deltas["orders"]["arrow"],
        "delta_label": deltas["orders"]["label"]
    },
    {
        "title": "Rata-rata Belanja",
        "value": format_rupiah(kpi_data["aov"]),
        "tooltip": "Average Order Value (AOV): Nilai rata-rata pembelanjaan pelanggan per struk.",
        "delta_val": deltas["aov"]["val"],
        "delta_type": deltas["aov"]["type"],
        "delta_arrow": deltas["aov"]["arrow"],
        "delta_label": deltas["aov"]["label"]
    },
    {
        "title": "Rata-rata Item",
        "value": f"{format_decimal(kpi_data['basket_size'])} item",
        "tooltip": "Basket Size: Rata-rata jumlah porsi atau produk dalam satu keranjang belanja.",
        "delta_val": deltas["basket_size"]["val"],
        "delta_type": deltas["basket_size"]["type"],
        "delta_arrow": deltas["basket_size"]["arrow"],
        "delta_label": deltas["basket_size"]["label"]
    },
    {
        "title": "Total Item Terjual",
        "value": format_integer(kpi_data["items_sold"]),
        "tooltip": tooltips.get("Total Items Sold", "Total seluruh unit produk yang terjual."),
        "delta_val": deltas["items_sold"]["val"],
        "delta_type": deltas["items_sold"]["type"],
        "delta_arrow": deltas["items_sold"]["arrow"],
        "delta_label": deltas["items_sold"]["label"]
    }
]

render_kpi_grid(kpi_items)

# Catatan kaki jika transaksi input manual kasir tidak disertakan
is_manual_excluded = not (filters["include_manual"] and filters["categories_is_all"])
if is_manual_excluded:
    excluded_rev = get_excluded_manual_revenue(start_date, end_date, filters["payment_methods"])
    if excluded_rev > 0:
        st.markdown(
            f'<div class="kpi-footnote">'
            f'Catatan: Belum termasuk {format_rupiah_compact(excluded_rev)} transaksi input manual kasir.'
            f'</div>',
            unsafe_allow_html=True
        )

st.write("")

# 3. Grafik Utama: Pendapatan per Bulan (atau Harian jika rentang < 90 hari)
is_short_range = total_days < 90

if is_short_range:
    daily_df = get_daily_revenue_trend(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )

    with st.container(border=True):
        st.markdown('<div class="clean-section-title" style="margin-top:0;">Tren Pendapatan Harian</div>', unsafe_allow_html=True)
        if daily_df.empty:
            st.info("Tidak ada transaksi pada periode ini.")
        else:
            daily_df["date_str"] = daily_df["date"].apply(lambda d: d.strftime("%d %b"))
            max_daily_idx = daily_df["revenue"].idxmax()
            max_daily_date = daily_df.loc[max_daily_idx, "date_str"]
            max_daily_rev = daily_df.loc[max_daily_idx, "revenue"]

            st.caption(f"Puncak penjualan harian pada {max_daily_date} sebesar {format_rupiah_compact(max_daily_rev)}.")

            bar_colors = ["#1D5FD1" if i == max_daily_idx else "#93C5FD" for i in daily_df.index]

            fig_daily = go.Figure()
            fig_daily.add_trace(go.Bar(
                x=daily_df["date_str"],
                y=daily_df["revenue"],
                marker=dict(color=bar_colors, cornerradius=4),
                hovertemplate="Tanggal: %{x}<br>Pendapatan: Rp %{y:,.0f}<extra></extra>"
            ))

            apply_chart_theme(fig_daily, height=320)
            st.plotly_chart(fig_daily, width="stretch", config={"displayModeBar": False})

else:
    monthly_df = get_monthly_revenue_trend(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )

    with st.container(border=True):
        st.markdown('<div class="clean-section-title" style="margin-top:0;">Tren Pendapatan Bulanan</div>', unsafe_allow_html=True)
        if monthly_df.empty:
            st.info("Tidak ada transaksi pada periode ini.")
        else:
            monthly_df["month_label"] = monthly_df["month_name"] + " '" + monthly_df["year"].astype(str).str[-2:]
            max_m_idx = monthly_df["revenue"].idxmax()
            peak_label = monthly_df.loc[max_m_idx, "month_label"]
            peak_rev = monthly_df.loc[max_m_idx, "revenue"]

            # Kalimat insight maks 12 kata memuat angka
            st.caption(f"Puncak penjualan di {peak_label} sebesar {format_rupiah_compact(peak_rev)}.")

            # Warna bar: bar tertinggi disorot #1D5FD1, bulan parsial lebih pucat, bulan lain biru muda rapi
            bar_colors = []
            for idx, row in monthly_df.iterrows():
                is_partial = (row["year"] == 2025 and row["month"] == 8) or (row["year"] == 2026 and row["month"] == 8)
                if idx == max_m_idx:
                    bar_colors.append("#1D5FD1")
                elif is_partial:
                    bar_colors.append("rgba(29, 95, 209, 0.28)")
                else:
                    bar_colors.append("rgba(29, 95, 209, 0.65)")

            fig_month = go.Figure()
            fig_month.add_trace(go.Bar(
                x=monthly_df["month_label"],
                y=monthly_df["revenue"],
                marker=dict(color=bar_colors, cornerradius=4),
                hovertemplate="Bulan: %{x}<br>Pendapatan: Rp %{y:,.0f}<extra></extra>"
            ))

            # Label nilai di atas bar tertinggi
            fig_month.add_annotation(
                x=peak_label,
                y=peak_rev,
                text=format_rupiah_compact(peak_rev),
                showarrow=False,
                yshift=12,
                font=dict(size=12, color="#1D5FD1", weight="bold")
            )

            apply_chart_theme(fig_month, height=310)
            st.plotly_chart(fig_month, width="stretch", config={"displayModeBar": False})
            st.markdown(
                '<div style="font-size:11.5px; color:var(--color-text-secondary); margin-top:2px;">'
                '* Catatan: Bar berwarna lebih pucat pada Agu \'25 dan Agu \'26 menandakan periode data bulan belum penuh.'
                '</div>',
                unsafe_allow_html=True
            )

st.write("")

# 4. Baris Bawah: Rata-rata Belanja per Bulan (Kiri) & Hari Kerja vs Akhir Pekan (Kanan)
col_aov, col_split = st.columns([1.2, 0.8])

with col_aov:
    with st.container(border=True):
        st.markdown('<div class="clean-section-title" style="margin-top:0;">Tren Rata-rata Belanja</div>', unsafe_allow_html=True)
        
        # Hitung AOV bulanan
        df_aov_src = monthly_df.copy() if not is_short_range and not monthly_df.empty else daily_df.copy()
        if df_aov_src.empty:
            st.info("Tidak ada data belanja.")
        else:
            df_aov_src["aov"] = np.where(df_aov_src["orders"] > 0, df_aov_src["revenue"] / df_aov_src["orders"], 0.0)
            avg_aov_val = df_aov_src["aov"].mean()
            x_col = "month_label" if "month_label" in df_aov_src.columns else "date_str"

            st.caption(f"Rata-rata belanja stabil di kisaran {format_rupiah_compact(avg_aov_val)} per transaksi.")

            fig_aov = go.Figure()
            fig_aov.add_trace(go.Scatter(
                x=df_aov_src[x_col],
                y=df_aov_src["aov"],
                mode="lines+markers",
                line=dict(color="#1D5FD1", width=2.5),
                marker=dict(size=6, color="#1D5FD1"),
                hovertemplate="Periode: %{x}<br>Rata-rata Belanja: Rp %{y:,.0f}<extra></extra>"
            ))

            # Label titik terakhir
            last_idx = df_aov_src.index[-1]
            last_x = df_aov_src.loc[last_idx, x_col]
            last_y = df_aov_src.loc[last_idx, "aov"]
            fig_aov.add_annotation(
                x=last_x,
                y=last_y,
                text=format_rupiah_compact(last_y),
                showarrow=False,
                yshift=12,
                font=dict(size=11, color="#1D5FD1", weight="bold")
            )

            apply_chart_theme(fig_aov, height=240)
            st.plotly_chart(fig_aov, width="stretch", config={"displayModeBar": False})

with col_split:
    with st.container(border=True):
        st.markdown('<div class="clean-section-title" style="margin-top:0;">Pola Hari Belanja</div>', unsafe_allow_html=True)
        split_df = get_weekday_weekend_distribution(
            start_date=start_date,
            end_date=end_date,
            categories=filters["categories"],
            payment_methods=filters["payment_methods"],
            include_manual=filters["include_manual"],
            categories_is_all=filters["categories_is_all"]
        )

        if split_df.empty:
            st.info("Tidak ada data transaksi hari kerja/akhir pekan.")
        else:
            tot_rev = split_df["revenue"].sum()
            wday_rev = split_df[~split_df["is_weekend"]]["revenue"].sum()
            wend_rev = split_df[split_df["is_weekend"]]["revenue"].sum()
            wday_pct = (wday_rev / tot_rev * 100.0) if tot_rev > 0 else 0.0
            wend_pct = (wend_rev / tot_rev * 100.0) if tot_rev > 0 else 0.0

            st.caption(f"Akhir pekan menyumbang {format_decimal(wend_pct, 1)}% total omzet penjualan.")

            # 1 Bar horizontal bertumpuk 100% dengan 2 label persen
            fig_bar_split = go.Figure()
            fig_bar_split.add_trace(go.Bar(
                y=["Porsi Omzet"],
                x=[wday_pct],
                name="Hari Kerja",
                orientation="h",
                marker=dict(color="#AEB8C7"),
                text=[f"Hari Kerja: {format_decimal(wday_pct, 1)}%"],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#1A2333", size=12, weight="bold"),
                hovertemplate="Hari Kerja: Rp %{customdata:,.0f} (%{x:.1f}%)<extra></extra>",
                customdata=[wday_rev]
            ))
            fig_bar_split.add_trace(go.Bar(
                y=["Porsi Omzet"],
                x=[wend_pct],
                name="Akhir Pekan",
                orientation="h",
                marker=dict(color="#1D5FD1"),
                text=[f"Akhir Pekan: {format_decimal(wend_pct, 1)}%"],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="#FFFFFF", size=12, weight="bold"),
                hovertemplate="Akhir Pekan: Rp %{customdata:,.0f} (%{x:.1f}%)<extra></extra>",
                customdata=[wend_rev]
            ))

            fig_bar_split.update_layout(
                barmode="stack",
                height=90,
                margin=dict(l=0, r=0, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                xaxis=dict(showticklabels=False, showgrid=False, zeroline=False, range=[0, 100]),
                yaxis=dict(showticklabels=False, showgrid=False, zeroline=False)
            )
            st.plotly_chart(fig_bar_split, width="stretch", config={"displayModeBar": False})

            st.markdown(
                f'<div style="display:flex; justify-content:space-between; font-size:12px; color:var(--color-text-secondary); margin-top:8px;">'
                f'<span>Hari Kerja: <b>{format_rupiah_compact(wday_rev)}</b></span>'
                f'<span>Akhir Pekan: <b style="color:var(--color-accent);">{format_rupiah_compact(wend_rev)}</b></span>'
                f'</div>',
                unsafe_allow_html=True
            )

st.write("")

# 5. Jam Ramai: Heatmap 7 Hari x Jam Operasional (1 Hue Biru, Tanpa Colorbar, 3 Slot Tersibuk Ditandai)
with st.container(border=True):
    st.markdown('<div class="clean-section-title" style="margin-top:0;">Jam Operasional Tersibuk</div>', unsafe_allow_html=True)
    heat_df = get_hourly_heatmap_distribution(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )

    if heat_df.empty:
        st.info("Tidak ada data transaksi untuk visualisasi jam sibuk.")
    else:
        # Saring hanya jam operasional aktif kedai (07.00 - 22.00)
        heat_clean = heat_df[heat_df["hour"].between(7, 22)].copy()
        
        # Temukan 3 slot tersibuk
        top3_slots = heat_clean.sort_values(by="orders", ascending=False).head(3)
        top1 = top3_slots.iloc[0]
        top1_day = DAY_NAMES_ID[int(top1["day_of_week"])]
        top1_hr = f"{int(top1['hour']):02d}.00"
        top1_cnt = int(top1["orders"])

        st.caption(f"Paling ramai {top1_day} jam {top1_hr} dengan {format_integer(top1_cnt)} transaksi.")

        # Bentuk pivot matrix 7 hari x jam operasional
        pivot_heat = heat_clean.pivot(index="day_of_week", columns="hour", values="orders").fillna(0)
        
        # Pastikan seluruh 7 hari (0=Senin sampai 6=Minggu) ada
        for d in range(7):
            if d not in pivot_heat.index:
                pivot_heat.loc[d] = 0
        pivot_heat = pivot_heat.sort_index()

        y_labels = [DAY_NAMES_ID[d] for d in pivot_heat.index]
        x_labels = [f"{int(h):02d}.00" for h in pivot_heat.columns]
        z_vals = pivot_heat.values

        # Buat heatmap 1 hue biru (#EAF1FC -> #1D5FD1) tanpa colorbar teknis
        fig_heat = go.Figure(data=go.Heatmap(
            z=z_vals,
            x=x_labels,
            y=y_labels,
            colorscale=[[0.0, "#F5F7FA" if not dark else "#172033"], [0.2, "#EAF1FC"], [1.0, "#1D5FD1"]],
            showscale=False,
            hovertemplate="Hari: %{y}<br>Jam: %{x}<br>Transaksi: %{z} struk<extra></extra>"
        ))

        # Tandai 3 slot tersibuk dengan label angka teks langsung
        for _, r in top3_slots.iterrows():
            d_idx = int(r["day_of_week"])
            h_val = f"{int(r['hour']):02d}.00"
            cnt_val = int(r["orders"])
            fig_heat.add_annotation(
                x=h_val,
                y=DAY_NAMES_ID[d_idx],
                text=str(cnt_val),
                showarrow=False,
                font=dict(size=11, color="#FFFFFF", weight="bold")
            )

        apply_chart_theme(fig_heat, height=280)
        fig_heat.update_layout(
            margin=dict(l=60, r=16, t=20, b=30),
            xaxis=dict(tickangle=0)
        )
        st.plotly_chart(fig_heat, width="stretch", config={"displayModeBar": False})
        st.markdown(
            '<div style="font-size:11.5px; color:var(--color-text-secondary); margin-top:2px;">'
            '* Angka teks putih di dalam kotak menandai 3 slot jam dan hari tersibuk bagi kedai.'
            '</div>',
            unsafe_allow_html=True
        )
