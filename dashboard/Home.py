"""
Home.py
=======
Halaman OVERVIEW - Sales Intelligence Dashboard Crema Coffee Gandaria.
Menyajikan ringkasan eksekutif tingkat tinggi:
1. 5 Kartu KPI Utama (Total Revenue, Total Orders, AOV, Basket Size, Total Items Sold).
2. Kinerja Bisnis (Tren Pendapatan Bulanan & 3-Month Moving Average).
3. Perilaku Pelanggan (Proporsi Omzet Hari Kerja vs Akhir Pekan & Heatmap Jam Sibuk Transaksi).

Seluruh metrik dan visualisasi dikontrol secara reaktif oleh filter sidebar.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from utils.queries import (
    get_overview_kpis,
    get_data_date_range,
    get_monthly_trend,
    get_weekday_weekend_split,
    get_hourly_heatmap
)
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()


# ----------------------------------------------------------------------------------
# FORMATTER ANGKA STANDAR BISNIS
# ----------------------------------------------------------------------------------
def fmt_rupiah_jt(v):
    return f"Rp {v / 1_000_000:,.2f} Jt"


def fmt_rupiah_k(v):
    return f"Rp {v / 1_000:,.2f}K"


def fmt_rupiah_full(v):
    return f"Rp {v:,.0f}"


def fmt_int(v):
    return f"{v:,.0f}"


def fmt_float(v, d=2):
    return f"{v:,.{d}f}"


# ----------------------------------------------------------------------------------
# HEADER & FILTER SIDEBAR
# ----------------------------------------------------------------------------------
render_header("Overview", subtitle="Ringkasan Eksekutif & Kinerja Penjualan Crema Coffee Gandaria")
min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)

n_cat = len(filters["categories"])
n_pay = len(filters["payment_methods"])
st.caption(
    f"Periode data: **{filters['start_date'].strftime('%d %b %Y')} s.d. {filters['end_date'].strftime('%d %b %Y')}** | "
    f"{n_cat} kategori menu | {n_pay} metode pembayaran | "
    f"{'Termasuk' if filters['include_manual'] else 'Tanpa'} transaksi manual kasir"
)

kpis, daily, (prev_start, prev_end) = get_overview_kpis(filters)


# ----------------------------------------------------------------------------------
# KOMPONEN KARTU KPI
# ----------------------------------------------------------------------------------
def sparkline(series, color="#1E293B", fill_color="rgba(30, 41, 59, 0.08)"):
    fig = go.Figure(
        go.Scatter(
            y=series, mode="lines", line=dict(color=color, width=1.8),
            fill="tozeroy", fillcolor=fill_color,
        )
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=36,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def render_kpi_card(col, label, value_str, growth_pct, series):
    with col:
        with st.container(border=True):
            st.markdown(f'<div class="kpi-label">{label}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{value_str}</div>', unsafe_allow_html=True)

            if growth_pct is None:
                st.markdown(
                    '<span class="kpi-growth-caption">Data pembanding tidak tersedia</span>',
                    unsafe_allow_html=True,
                )
            else:
                sign = "+" if growth_pct > 0 else ""
                css_class = "kpi-growth-up" if growth_pct >= 0 else "kpi-growth-down"
                st.markdown(
                    f'<span class="{css_class}">{sign}{growth_pct:.1f}%</span> '
                    f'<span class="kpi-growth-caption">vs periode sebelumnya</span>',
                    unsafe_allow_html=True,
                )

            if len(series) > 1:
                st.plotly_chart(sparkline(series), use_container_width=True,
                                 config={"displayModeBar": False}, key=f"spark_{label}")


# ----------------------------------------------------------------------------------
# 1. LIMA KARTU KPI UTAMA
# ----------------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5)

daily_aov = (daily["revenue"] / daily["orders"]).fillna(0) if len(daily) else []
daily_basket = (daily["items_sold"] / daily["orders"]).fillna(0) if len(daily) else []

render_kpi_card(c1, "Total Revenue",
                 fmt_rupiah_jt(kpis["revenue"]["value"]),
                 kpis["revenue"]["growth_pct"],
                 daily["revenue"] if len(daily) else [])

render_kpi_card(c2, "Total Orders",
                 fmt_int(kpis["orders"]["value"]),
                 kpis["orders"]["growth_pct"],
                 daily["orders"] if len(daily) else [])

render_kpi_card(c3, "Average Order Value (AOV)",
                 fmt_rupiah_k(kpis["aov"]["value"]),
                 kpis["aov"]["growth_pct"],
                 daily_aov)

render_kpi_card(c4, "Basket Size",
                 f"{fmt_float(kpis['basket_size']['value'])} Item",
                 kpis["basket_size"]["growth_pct"],
                 daily_basket)

render_kpi_card(c5, "Total Items Sold",
                 fmt_int(kpis["items_sold"]["value"]),
                 kpis["items_sold"]["growth_pct"],
                 daily["items_sold"] if len(daily) else [])

st.caption(
    f"Periode pembanding: {prev_start.strftime('%d %b %Y')} s.d. {prev_end.strftime('%d %b %Y')} "
    "(dihitung dengan kriteria filter yang sama)."
)


# ----------------------------------------------------------------------------------
# 2. KINERJA BISNIS (BUSINESS PERFORMANCE)
# ----------------------------------------------------------------------------------
st.write("")
st.markdown("### Kinerja Bisnis (Business Performance)")
st.caption("Tren pendapatan bulanan dan pergerakan rata-rata bergerak 3 bulan (3-Month Moving Average).")

df_trend = get_monthly_trend(filters, ma_window=3)

if df_trend.empty:
    st.info("Tidak ada data transaksi bulanan pada rentang tanggal atau kategori yang dipilih.")
else:
    # Identifikasi Bulan Tertinggi (Peak Month) dan Terendah (Lowest Month)
    idx_max = df_trend["revenue"].idxmax()
    idx_min = df_trend["revenue"].idxmin()
    peak_row = df_trend.loc[idx_max]
    lowest_row = df_trend.loc[idx_min]
    avg_monthly_rev = df_trend["revenue"].mean()

    # 3 Kartu Ringkasan Kinerja Penjualan Bulanan
    kp1, kp2, kp3 = st.columns(3)
    with kp1:
        with st.container(border=True):
            st.markdown('<div class="kpi-label">Bulan Penjualan Tertinggi</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{peak_row["period_label"]}</div>', unsafe_allow_html=True)
            st.caption(f"Pendapatan: {fmt_rupiah_jt(peak_row['revenue'])} ({peak_row['orders']:,} Transaksi)")
    with kp2:
        with st.container(border=True):
            st.markdown('<div class="kpi-label">Bulan Penjualan Terendah</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{lowest_row["period_label"]}</div>', unsafe_allow_html=True)
            st.caption(f"Pendapatan: {fmt_rupiah_jt(lowest_row['revenue'])} ({lowest_row['orders']:,} Transaksi)")
    with kp3:
        with st.container(border=True):
            st.markdown('<div class="kpi-label">Rata-rata Pendapatan per Bulan</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{fmt_rupiah_jt(avg_monthly_rev)}</div>', unsafe_allow_html=True)
            st.caption(f"Dihitung dari {len(df_trend)} bulan periode aktif")

    st.write("")

    # Visualisasi Kombinasi Bar Chart (Revenue) & Line Chart (3-Month Moving Average)
    fig_trend = go.Figure()

    # Penentuan warna bar: Hijau tua untuk Peak Month, Merah tua untuk Lowest Month, Navy untuk bulan lainnya
    bar_colors = [
        "#059669" if i == idx_max else ("#DC2626" if i == idx_min else "#1E293B")
        for i in df_trend.index
    ]
    fig_trend.add_trace(go.Bar(
        x=df_trend["period_label"],
        y=df_trend["revenue"],
        name="Monthly Revenue",
        marker_color=bar_colors,
        text=[f"Rp {v/1_000_000:.1f}M" for v in df_trend["revenue"]],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Pendapatan: Rp %{y:,.0f}<br>Transaksi: %{customdata:,} pesanan<extra></extra>",
        customdata=df_trend["orders"]
    ))

    # Line chart Moving Average 3 Bulan
    fig_trend.add_trace(go.Scatter(
        x=df_trend["period_label"],
        y=df_trend["revenue_ma"],
        name="3-Month Moving Average",
        mode="lines+markers",
        line=dict(color="#D97706", width=2.5),
        marker=dict(size=6, color="#D97706"),
        hovertemplate="<b>%{x}</b> (Moving Average 3 Bulan): Rp %{y:,.0f}<extra></extra>"
    ))

    max_y = df_trend["revenue"].max() * 1.18 if len(df_trend) else 100

    fig_trend.update_layout(
        height=360,
        margin=dict(l=10, r=10, t=25, b=10),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title=None, gridcolor="#F1F5F9"),
        yaxis=dict(title="Pendapatan (Rp)", gridcolor="#F1F5F9", tickprefix="Rp ", range=[0, max_y]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})


# ----------------------------------------------------------------------------------
# 3. PERILAKU PELANGGAN (CUSTOMER BEHAVIOR)
# ----------------------------------------------------------------------------------
st.write("")
st.markdown("### Perilaku Pelanggan (Customer Behavior)")
st.caption("Distribusi pendapatan berdasarkan jenis hari kerja dan intensitas jam transaksi.")

col_donut, col_heat = st.columns([1, 1.8])

with col_donut:
    st.markdown("##### Proporsi Penjualan: Hari Kerja vs Akhir Pekan")
    st.caption("Dihitung berdasarkan **Total Revenue** sesuai acuan penelitian.")
    df_split = get_weekday_weekend_split(filters)

    if df_split.empty:
        st.info("Tidak ada data hari kerja / akhir pekan.")
    else:
        df_split["label"] = df_split["is_weekend"].map({True: "Akhir Pekan (Sabtu-Minggu)", False: "Hari Kerja (Senin-Jumat)"})
        total_rev_split = df_split["revenue"].sum()

        fig_donut = go.Figure(data=[go.Pie(
            labels=df_split["label"],
            values=df_split["revenue"],
            hole=0.55,
            marker=dict(colors=["#D97706", "#1E293B"]),
            textinfo="percent+label",
            textposition="outside",
            hovertemplate="<b>%{label}</b><br>Pendapatan: Rp %{value:,.0f} (%{percent})<br>Total Pesanan: %{customdata:,} pesanan<extra></extra>",
            customdata=df_split["orders"]
        )])
        fig_donut.update_layout(
            height=320,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=False,
            annotations=[dict(
                text=f"Total<br><b>{fmt_rupiah_jt(total_rev_split)}</b>",
                x=0.5, y=0.5, font_size=12, showarrow=False
            )]
        )
        st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})

with col_heat:
    st.markdown("##### Distribusi Transaksi Berdasarkan Jam & Hari")
    st.caption("Dihitung berdasarkan **Jumlah Transaksi Unik** (Count Distinct ID Transaksi).")
    df_heat = get_hourly_heatmap(filters)

    if df_heat.empty:
        st.info("Tidak ada data transaksi per jam.")
    else:
        day_order = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        pivot_heat = df_heat.pivot_table(
            index="day_name_id",
            columns="hour",
            values="orders",
            aggfunc="sum",
            fill_value=0
        )
        pivot_heat = pivot_heat.reindex(index=day_order, columns=range(24), fill_value=0)

        fig_heat = go.Figure(data=go.Heatmap(
            z=pivot_heat.values,
            x=[f"{h:02d}:00" for h in range(24)],
            y=pivot_heat.index,
            colorscale=[
                [0.0, "#F8FAFC"],
                [0.2, "#FEF3C7"],
                [0.5, "#F59E0B"],
                [0.8, "#D97706"],
                [1.0, "#78350F"]
            ],
            hovertemplate="<b>Hari %{y}</b><br>Pukul %{x}<br>Jumlah Transaksi: <b>%{z:,} pesanan</b><extra></extra>"
        ))
        fig_heat.update_layout(
            height=320,
            margin=dict(l=10, r=10, t=10, b=20),
            xaxis=dict(title="Jam Operasional", tickmode="linear", dtick=2),
            yaxis=dict(title=None, autorange="reversed")
        )
        st.plotly_chart(fig_heat, use_container_width=True, config={"displayModeBar": False})
