# pages/overview.py
# Halaman Sales Overview: Ringkasan KPI penjualan dan grafik tren pendapatan.

import calendar
import datetime as dt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import (
    COLOR_CHART_BAR,
    COLOR_CHART_MA,
    COLOR_CHART_PEAK,
    COLOR_CHART_LOWEST,
    MONTH_SHORT_NAMES_ID
)
from database import (
    get_date_bounds,
    get_overview_kpis,
    get_kpi_comparison,
    get_excluded_manual_revenue,
    get_monthly_revenue_trend,
    get_daily_revenue_trend
)
from filters import render_filter_bar
from metrics import (
    format_rupiah,
    format_rupiah_compact,
    format_integer,
    format_decimal,
    get_kpi_tooltips
)
from ui import inject_custom_css, render_executive_header, render_kpi_grid, apply_chart_theme, is_dark_mode

# Injeksi CSS dan deteksi mode tampilan
inject_custom_css()
dark = is_dark_mode()

# Header halaman dan filter sidebar
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Overview")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Sales Overview",
    subtitle=f"Ringkasan performa pendapatan dan volume penjualan Crema Coffee ({total_days} hari aktif)",
    meta_pills=filters["meta_pills"]
)

# Jika filter tidak memilih kategori apapun, hentikan eksekusi dengan pesan informatif
if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# 1. Mengambil data 4 KPI utama
kpi_data = get_overview_kpis(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"],
    include_manual=filters["include_manual"],
    categories_is_all=filters["categories_is_all"]
)

# Menghitung perbandingan delta dengan periode sebelumnya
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

# 4 Kartu KPI Relevan sesuai spesifikasi: Total Revenue, Total Orders, AOV, Total Items Sold
kpi_items = [
    {
        "title": "Total Revenue",
        "value": format_rupiah(kpi_data["revenue"]),
        "tooltip": tooltips.get("Total Revenue", "Akumulasi seluruh pendapatan kotor"),
        "delta_val": deltas["revenue"]["val"],
        "delta_type": deltas["revenue"]["type"],
        "delta_arrow": deltas["revenue"]["arrow"],
        "delta_label": deltas["revenue"]["label"]
    },
    {
        "title": "Total Orders",
        "value": format_integer(kpi_data["orders"]),
        "tooltip": tooltips.get("Total Orders", "Jumlah seluruh nota transaksi"),
        "delta_val": deltas["orders"]["val"],
        "delta_type": deltas["orders"]["type"],
        "delta_arrow": deltas["orders"]["arrow"],
        "delta_label": deltas["orders"]["label"]
    },
    {
        "title": "Average Order Value",
        "value": format_rupiah(kpi_data["aov"]),
        "tooltip": tooltips.get("Average Order Value", "Rata-rata nilai belanja per nota"),
        "delta_val": deltas["aov"]["val"],
        "delta_type": deltas["aov"]["type"],
        "delta_arrow": deltas["aov"]["arrow"],
        "delta_label": deltas["aov"]["label"]
    },
    {
        "title": "Total Items Sold",
        "value": format_integer(kpi_data["items_sold"]),
        "tooltip": tooltips.get("Total Items Sold", "Kuantitas seluruh porsi produk terjual"),
        "delta_val": deltas["items_sold"]["val"],
        "delta_type": deltas["items_sold"]["type"],
        "delta_arrow": deltas["items_sold"]["arrow"],
        "delta_label": deltas["items_sold"]["label"]
    }
]

# Tampilkan 4 kartu KPI
render_kpi_grid(kpi_items)

# Catatan jika ada transaksi input manual yang dikecualikan
is_manual_excluded = not (filters["include_manual"] and filters["categories_is_all"])
if is_manual_excluded:
    excluded_rev = get_excluded_manual_revenue(start_date, end_date, filters["payment_methods"])
    if excluded_rev > 0:
        st.markdown(
            f'<div class="dashboard-notice-box" style="margin-top:14px;">'
            f'Transaksi INPUT MANUAL sebesar <b>{format_rupiah(excluded_rev)}</b> dikecualikan dari perhitungan KPI di atas.'
            f'</div>',
            unsafe_allow_html=True
        )

st.write("")

# 2. Grafik Tren Pendapatan Sederhana (Revenue Trend)
st.markdown('<div class="section-title">Tren Pendapatan Penjualan</div>', unsafe_allow_html=True)

# Tentukan apakah rentang waktu pendek (< 90 hari) atau panjang (bulanan)
is_short_range = (total_days < 90)

with st.container(border=True):
    if is_short_range:
        # Mengambil data tren harian
        trend_df = get_daily_revenue_trend(
            start_date=start_date,
            end_date=end_date,
            categories=filters["categories"],
            payment_methods=filters["payment_methods"],
            include_manual=filters["include_manual"],
            categories_is_all=filters["categories_is_all"]
        )

        if trend_df.empty:
            st.info("Tidak ada data transaksi pada rentang filter yang dipilih.")
        else:
            trend_df["label"] = trend_df["date"].apply(lambda d: d.strftime("%d %b %Y"))
            
            # Cari titik tertinggi (peak) dan terendah (lowest)
            peak_idx = trend_df["revenue"].idxmax()
            lowest_idx = trend_df[trend_df["revenue"] > 0]["revenue"].idxmin() if (trend_df["revenue"] > 0).any() else trend_df["revenue"].idxmin()

            fig_trend = go.Figure()

            # Garis utama pendapatan harian
            fig_trend.add_trace(go.Scatter(
                x=trend_df["label"],
                y=trend_df["revenue"],
                mode="lines+markers",
                name="Pendapatan Harian",
                line=dict(color="#2563EB", width=2.5),
                marker=dict(size=6, color="#1D4ED8"),
                hovertemplate="Tanggal: %{x}<br>Pendapatan: Rp %{y:,.0f}<extra></extra>"
            ))

            # Penanda titik tertinggi (hijau)
            if peak_idx is not None:
                peak_row = trend_df.loc[peak_idx]
                fig_trend.add_trace(go.Scatter(
                    x=[peak_row["label"]],
                    y=[peak_row["revenue"]],
                    mode="markers+text",
                    name="Tertinggi (Peak)",
                    text=[f"Tertinggi: {format_rupiah_compact(peak_row['revenue'])}"],
                    textposition="top center",
                    marker=dict(symbol="circle", size=11, color=COLOR_CHART_PEAK, line=dict(width=2, color="#FFFFFF")),
                    textfont=dict(color=COLOR_CHART_PEAK, size=11, family="Figtree, sans-serif"),
                    hovertemplate="<b>Pendapatan Tertinggi</b><br>Tanggal: %{x}<br>Nominal: Rp %{y:,.0f}<extra></extra>"
                ))

            # Penanda titik terendah (merah)
            if lowest_idx is not None and lowest_idx != peak_idx:
                lowest_row = trend_df.loc[lowest_idx]
                fig_trend.add_trace(go.Scatter(
                    x=[lowest_row["label"]],
                    y=[lowest_row["revenue"]],
                    mode="markers+text",
                    name="Terendah (Lowest)",
                    text=[f"Terendah: {format_rupiah_compact(lowest_row['revenue'])}"],
                    textposition="bottom center",
                    marker=dict(symbol="circle", size=11, color=COLOR_CHART_LOWEST, line=dict(width=2, color="#FFFFFF")),
                    textfont=dict(color=COLOR_CHART_LOWEST, size=11, family="Figtree, sans-serif"),
                    hovertemplate="<b>Pendapatan Terendah</b><br>Tanggal: %{x}<br>Nominal: Rp %{y:,.0f}<extra></extra>"
                ))

            max_val = trend_df["revenue"].max()
            apply_chart_theme(fig_trend, height=360)
            fig_trend.update_layout(
                yaxis=dict(title=None, range=[0, max_val * 1.25]),
                xaxis=dict(automargin=True),
                margin=dict(l=48, r=20, t=30, b=40),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
            )
            st.plotly_chart(fig_trend, width="stretch", config={"displayModeBar": False})

            # Ringkasan insight singkat
            peak_val = trend_df.loc[peak_idx, "revenue"]
            peak_date = trend_df.loc[peak_idx, "label"]
            st.caption(f"Grafik menunjukkan fluktuasi omzet harian. Penjualan tertinggi tercatat pada tanggal **{peak_date}** ({format_rupiah(peak_val)}).")

    else:
        # Mengambil data tren bulanan jika rentang waktu panjang
        monthly_df = get_monthly_revenue_trend(
            start_date=start_date,
            end_date=end_date,
            categories=filters["categories"],
            payment_methods=filters["payment_methods"],
            include_manual=filters["include_manual"],
            categories_is_all=filters["categories_is_all"]
        )

        if monthly_df.empty:
            st.info("Tidak ada data transaksi pada rentang filter yang dipilih.")
        else:
            monthly_df["label"] = monthly_df.apply(
                lambda r: f"{MONTH_SHORT_NAMES_ID[int(r['month'])]} '{str(r['year'])[-2:]}",
                axis=1
            )
            peak_idx = monthly_df["revenue"].idxmax()
            lowest_idx = monthly_df["revenue"].idxmin()

            fig_month = go.Figure()

            # Garis tren pendapatan bulanan
            fig_month.add_trace(go.Scatter(
                x=monthly_df["label"],
                y=monthly_df["revenue"],
                mode="lines+markers",
                name="Pendapatan Bulanan",
                line=dict(color="#2563EB", width=2.5),
                marker=dict(size=7, color="#1D4ED8"),
                hovertemplate="Bulan: %{x}<br>Pendapatan: Rp %{y:,.0f}<extra></extra>"
            ))

            # Penanda titik tertinggi (hijau)
            if peak_idx is not None:
                peak_row = monthly_df.loc[peak_idx]
                fig_month.add_trace(go.Scatter(
                    x=[peak_row["label"]],
                    y=[peak_row["revenue"]],
                    mode="markers+text",
                    name="Tertinggi (Peak)",
                    text=[f"Tertinggi: {format_rupiah_compact(peak_row['revenue'])}"],
                    textposition="top center",
                    marker=dict(symbol="circle", size=12, color=COLOR_CHART_PEAK, line=dict(width=2, color="#FFFFFF")),
                    textfont=dict(color=COLOR_CHART_PEAK, size=11, family="Figtree, sans-serif"),
                    hovertemplate="<b>Bulan Tertinggi</b><br>Bulan: %{x}<br>Nominal: Rp %{y:,.0f}<extra></extra>"
                ))

            # Penanda titik terendah (merah)
            if lowest_idx is not None and lowest_idx != peak_idx:
                lowest_row = monthly_df.loc[lowest_idx]
                fig_month.add_trace(go.Scatter(
                    x=[lowest_row["label"]],
                    y=[lowest_row["revenue"]],
                    mode="markers+text",
                    name="Terendah (Lowest)",
                    text=[f"Terendah: {format_rupiah_compact(lowest_row['revenue'])}"],
                    textposition="bottom center",
                    marker=dict(symbol="circle", size=12, color=COLOR_CHART_LOWEST, line=dict(width=2, color="#FFFFFF")),
                    textfont=dict(color=COLOR_CHART_LOWEST, size=11, family="Figtree, sans-serif"),
                    hovertemplate="<b>Bulan Terendah</b><br>Bulan: %{x}<br>Nominal: Rp %{y:,.0f}<extra></extra>"
                ))

            max_rev = monthly_df["revenue"].max()
            apply_chart_theme(fig_month, height=360)
            fig_month.update_layout(
                yaxis=dict(title=None, range=[0, max_rev * 1.25]),
                xaxis=dict(automargin=True),
                margin=dict(l=48, r=20, t=30, b=40),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
            )
            st.plotly_chart(fig_month, width="stretch", config={"displayModeBar": False})

            peak_val = monthly_df.loc[peak_idx, "revenue"]
            peak_label = monthly_df.loc[peak_idx, "label"]
            st.caption(f"Grafik menunjukkan tren omzet bulanan. Penjualan tertinggi tercatat pada bulan **{peak_label}** ({format_rupiah(peak_val)}).")
