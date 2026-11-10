# Halaman Sales Overview: KPI eksekutif, tren pendapatan, dan pola konsumen.
# Design System "Espresso & Crema" (60/30/10) tanpa ungu/indigo.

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
    COLOR_CHART_AOV,
    COLOR_CHART_WEEKDAY,
    COLOR_CHART_WEEKEND,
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

# Header Halaman & Filter Sidebar
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Overview")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

render_executive_header(
    title="Sales Overview",
    subtitle=f"Ringkasan performa pendapatan, volume pesanan, dan perilaku konsumen ({total_days} hari aktif)",
    meta_pills=filters["meta_pills"]
)

# Jika ada pilihan filter yang kosong, tampilkan pesan peringatan dan hentikan eksekusi
if filters["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# Kartu KPI utama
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
        "title": "Total Revenue",
        "value": format_rupiah(kpi_data["revenue"]),
        "tooltip": tooltips["Total Revenue"],
        "delta_val": deltas["revenue"]["val"],
        "delta_type": deltas["revenue"]["type"],
        "delta_arrow": deltas["revenue"]["arrow"],
        "delta_label": deltas["revenue"]["label"]
    },
    {
        "title": "Total Orders",
        "value": format_integer(kpi_data["orders"]),
        "tooltip": tooltips["Total Orders"],
        "delta_val": deltas["orders"]["val"],
        "delta_type": deltas["orders"]["type"],
        "delta_arrow": deltas["orders"]["arrow"],
        "delta_label": deltas["orders"]["label"]
    },
    {
        "title": "Average Order Value",
        "value": format_rupiah(kpi_data["aov"]),
        "tooltip": tooltips["Average Order Value"],
        "delta_val": deltas["aov"]["val"],
        "delta_type": deltas["aov"]["type"],
        "delta_arrow": deltas["aov"]["arrow"],
        "delta_label": deltas["aov"]["label"]
    },
    {
        "title": "Basket Size",
        "value": f"{format_decimal(kpi_data['basket_size'])} item",
        "tooltip": tooltips["Basket Size"],
        "delta_val": deltas["basket_size"]["val"],
        "delta_type": deltas["basket_size"]["type"],
        "delta_arrow": deltas["basket_size"]["arrow"],
        "delta_label": deltas["basket_size"]["label"]
    },
    {
        "title": "Total Items Sold",
        "value": format_integer(kpi_data["items_sold"]),
        "tooltip": tooltips["Total Items Sold"],
        "delta_val": deltas["items_sold"]["val"],
        "delta_type": deltas["items_sold"]["type"],
        "delta_arrow": deltas["items_sold"]["arrow"],
        "delta_label": deltas["items_sold"]["label"]
    }
]

render_kpi_grid(kpi_items)

# Keterangan Omzet Manual yang Dikecualikan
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

# Visualisasi tren bisnis
st.markdown('<div class="section-title">Business Performance</div>', unsafe_allow_html=True)

# Cek apakah rentang tanggal kurang dari 3 bulan (90 hari)
is_short_range = total_days < 90

# Warna dinamis sesuai tema aktif (Modern Blue Soft Surface & High-Contrast Charts)
bar_color = COLOR_CHART_BAR
ma_color = COLOR_CHART_MA
aov_color = COLOR_CHART_AOV
surface_color = "#131C31" if dark else "#FFFFFF"

if is_short_range:
    daily_df = get_daily_revenue_trend(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )

    if daily_df.empty:
        st.info("Tidak ada data transaksi harian pada filter terpilih.")
    else:
        daily_df["date_str"] = daily_df["date"].apply(lambda d: d.strftime("%d %b"))
        daily_df["ma_7"] = daily_df["revenue"].rolling(window=7, min_periods=1).mean()
        daily_df["aov"] = np.where(daily_df["orders"] > 0, daily_df["revenue"] / daily_df["orders"], 0.0)

        # 1. Kartu Tren Penjualan Harian
        with st.container(border=True):
            st.markdown("**Tren Penjualan Harian & 7-Day Moving Average**")
            fig_daily = go.Figure()

            fig_daily.add_trace(go.Bar(
                x=daily_df["date_str"],
                y=daily_df["revenue"],
                name="Daily Revenue",
                marker_color=bar_color,
                hovertemplate="Tanggal: %{x}<br>Omzet: Rp %{y:,.0f}<extra></extra>"
            ))

            fig_daily.add_trace(go.Scatter(
                x=daily_df["date_str"],
                y=daily_df["ma_7"],
                name="7-Day Moving Average",
                mode="lines",
                line=dict(color=ma_color, width=2.5),
                hovertemplate="MA 7-Hari: Rp %{y:,.0f}<extra></extra>"
            ))

            max_daily = daily_df["revenue"].max() if not daily_df.empty else 1000000
            apply_chart_theme(fig_daily, height=340)
            fig_daily.update_layout(
                yaxis=dict(title=None, range=[0, max_daily * 1.15]),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
                margin=dict(l=48, r=16, t=20, b=40)
            )
            st.plotly_chart(fig_daily, width="stretch", config={"displayModeBar": False})

        # 2. Kartu Tren Harian AOV
        with st.container(border=True):
            st.markdown("**Tren Harian Average Order Value (AOV)**")
            fig_aov = go.Figure()
            fig_aov.add_trace(go.Scatter(
                x=daily_df["date_str"],
                y=daily_df["aov"],
                name="AOV Harian",
                mode="lines+markers",
                line=dict(color=ma_color, width=2.5),
                marker=dict(size=5, color=ma_color),
                hovertemplate="Tanggal: %{x}<br>AOV: Rp %{y:,.0f}<extra></extra>"
            ))
            apply_chart_theme(fig_aov, height=280)
            fig_aov.update_layout(
                yaxis=dict(title=None),
                margin=dict(l=48, r=16, t=20, b=40)
            )
            st.plotly_chart(fig_aov, width="stretch", config={"displayModeBar": False})

else:
    monthly_df = get_monthly_revenue_trend(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )

    if monthly_df.empty:
        st.info("Tidak ada data transaksi bulanan pada filter terpilih.")
    else:
        def check_partial_month(row):
            y = int(row["year"])
            m = int(row["month"])
            _, last_d = calendar.monthrange(y, m)
            m_start = dt.date(y, m, 1)
            m_end = dt.date(y, m, last_d)
            act_start = max(start_date, min_data_date)
            act_end = min(end_date, max_data_date)
            return (act_start > m_start) or (act_end < m_end)

        monthly_df["is_partial"] = monthly_df.apply(check_partial_month, axis=1)
        monthly_df["month_label"] = monthly_df.apply(
            lambda r: f"{MONTH_SHORT_NAMES_ID[int(r['month'])]} '{str(r['year'])[-2:]}" + ("*" if r["is_partial"] else ""),
            axis=1
        )

        full_df = monthly_df[~monthly_df["is_partial"]].copy()
        if len(full_df) >= 3:
            full_df["ma_3"] = full_df["revenue"].rolling(window=3, min_periods=3).mean()
            ma_map = dict(zip(full_df.index, full_df["ma_3"]))
            monthly_df["ma_3"] = monthly_df.index.map(ma_map)
        else:
            monthly_df["ma_3"] = np.nan

        peak_idx = full_df["revenue"].idxmax() if not full_df.empty else None
        lowest_idx = full_df["revenue"].idxmin() if not full_df.empty else None

        # 1. Kartu Tren Pendapatan Bulanan & Moving Average
        with st.container(border=True):
            st.markdown("**Monthly Revenue Trend & 3-Month Moving Average**")
            fig_month = go.Figure()

            patterns = ["/" if p else "" for p in monthly_df["is_partial"]]
            fig_month.add_trace(go.Bar(
                x=monthly_df["month_label"],
                y=monthly_df["revenue"],
                name="Monthly Revenue",
                marker_color=bar_color,
                marker_pattern_shape=patterns,
                hovertemplate="Bulan: %{x}<br>Pendapatan: Rp %{y:,.0f}<br>Pesanan: %{customdata:,}<extra></extra>",
                customdata=monthly_df["orders"]
            ))

            fig_month.add_trace(go.Scatter(
                x=monthly_df["month_label"],
                y=monthly_df["ma_3"],
                name="3-Month Moving Average",
                mode="lines+markers",
                line=dict(color=ma_color, width=2.5),
                marker=dict(size=6, color=ma_color),
                hovertemplate="Moving Average: Rp %{y:,.0f}<extra></extra>"
            ))

            # Penanda PEAK
            if peak_idx is not None:
                peak_row = monthly_df.loc[peak_idx]
                fig_month.add_trace(go.Scatter(
                    x=[peak_row["month_label"]],
                    y=[peak_row["revenue"] * 1.05],
                    mode="markers+text",
                    name="PEAK",
                    text=[f"PEAK ({format_rupiah_compact(peak_row['revenue'])})"],
                    textposition="top center",
                    cliponaxis=False,
                    marker=dict(symbol="triangle-up", size=13, color=COLOR_CHART_PEAK),
                    textfont=dict(color=COLOR_CHART_PEAK, size=11, family="Figtree, sans-serif"),
                    hovertemplate="<b>PEAK</b><br>Omzet: Rp %{y:,.0f}<extra></extra>"
                ))

            # Penanda LOWEST
            if lowest_idx is not None and lowest_idx != peak_idx:
                lowest_row = monthly_df.loc[lowest_idx]
                fig_month.add_trace(go.Scatter(
                    x=[lowest_row["month_label"]],
                    y=[lowest_row["revenue"] * 1.05],
                    mode="markers+text",
                    name="LOWEST",
                    text=[f"LOWEST ({format_rupiah_compact(lowest_row['revenue'])})"],
                    textposition="top center",
                    cliponaxis=False,
                    marker=dict(symbol="triangle-down", size=13, color=COLOR_CHART_LOWEST),
                    textfont=dict(color=COLOR_CHART_LOWEST, size=11, family="Figtree, sans-serif"),
                    hovertemplate="<b>LOWEST</b><br>Omzet: Rp %{y:,.0f}<extra></extra>"
                ))

            max_rev = monthly_df["revenue"].max() if not monthly_df.empty else 10000000
            apply_chart_theme(fig_month, height=360)
            fig_month.update_layout(
                yaxis=dict(title=None, range=[0, max_rev * 1.25]),
                xaxis=dict(automargin=True),
                margin=dict(l=48, r=16, t=25, b=40)
            )
            st.plotly_chart(fig_month, width="stretch", config={"displayModeBar": False})
            
            # Slot Temuan
            if peak_idx is not None and lowest_idx is not None:
                p_val = monthly_df.loc[peak_idx, "revenue"]
                l_val = monthly_df.loc[lowest_idx, "revenue"]
                ratio = (p_val / l_val) if l_val > 0 else 1.0
                p_label = monthly_df.loc[peak_idx, "month_label"].replace("*", "")
                finding_text = f"Puncak penjualan di {p_label} sebesar {format_rupiah_compact(p_val)}, sekitar {format_decimal(ratio, 1)}x bulan terendah."
                st.markdown(
                    f'<div style="background-color: var(--surface-2); border-radius: var(--radius-md); padding: 8px 14px; font-size: 13px; color: var(--text-muted); margin-top: 4px;">'
                    f'<b>Temuan:</b> {finding_text}'
                    f'</div>',
                    unsafe_allow_html=True
                )
            st.caption("Bulan bertanda (*) berarsir adalah bulan kalender sebagian (tidak masuk perhitungan moving average / peak / lowest).")

        # 2. Kartu Tren Bulanan AOV
        with st.container(border=True):
            st.markdown("**Tren Bulanan Average Order Value (AOV)**")
            monthly_df["aov"] = np.where(monthly_df["orders"] > 0, monthly_df["revenue"] / monthly_df["orders"], 0.0)

            fig_aov_m = go.Figure()
            fig_aov_m.add_trace(go.Scatter(
                x=monthly_df["month_label"],
                y=monthly_df["aov"],
                name="AOV",
                mode="lines+markers",
                line=dict(color=aov_color, width=2.5),
                marker=dict(size=6, color=aov_color),
                hovertemplate="Bulan: %{x}<br>AOV: Rp %{y:,.0f}<extra></extra>"
            ))
            min_aov = monthly_df["aov"].min() if not monthly_df.empty else 0
            max_aov = monthly_df["aov"].max() if not monthly_df.empty else 50000

            apply_chart_theme(fig_aov_m, height=260)
            fig_aov_m.update_layout(
                yaxis=dict(title=None, range=[max(0, min_aov * 0.8), max_aov * 1.15]),
                xaxis=dict(automargin=True),
                margin=dict(l=48, r=16, t=20, b=40)
            )
            st.plotly_chart(fig_aov_m, width="stretch", config={"displayModeBar": False})
            st.caption("Nilai rata-rata pembelanjaan per nota transaksi pada setiap bulan berjalan.")

# Pola perilaku konsumen
st.markdown('<div class="section-title">Customer Behavior</div>', unsafe_allow_html=True)
col_donut, col_heat = st.columns([1.1, 1.9])

with col_donut:
    with st.container(border=True):
        st.markdown("**Perbandingan Omzet: Hari Kerja vs Akhir Pekan**")
        split_df = get_weekday_weekend_distribution(
            start_date=start_date,
            end_date=end_date,
            categories=filters["categories"],
            payment_methods=filters["payment_methods"],
            include_manual=filters["include_manual"],
            categories_is_all=filters["categories_is_all"]
        )

        if split_df.empty:
            st.info("Tidak ada data hari kerja / akhir pekan.")
        else:
            tot_rev = split_df["revenue"].sum()
            wday_row = split_df[~split_df["is_weekend"]]
            wend_row = split_df[split_df["is_weekend"]]

            wday_rev = float(wday_row["revenue"].iloc[0]) if not wday_row.empty else 0.0
            wday_ord = int(wday_row["orders"].iloc[0]) if not wday_row.empty else 0
            wday_pct = (wday_rev / tot_rev * 100.0) if tot_rev > 0 else 0.0

            wend_rev = float(wend_row["revenue"].iloc[0]) if not wend_row.empty else 0.0
            wend_ord = int(wend_row["orders"].iloc[0]) if not wend_row.empty else 0
            wend_pct = (wend_rev / tot_rev * 100.0) if tot_rev > 0 else 0.0

            # 2 Kartu angka sejajar tanpa border tebal berwarna, menggunakan titik warna kecil 8px
            c_w1, c_w2 = st.columns(2)
            with c_w1:
                st.markdown(
                    f'<div style="background-color: var(--surface-2); border-radius: var(--radius-md); padding: 12px; border: 1px solid var(--border);">'
                    f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; color:var(--text-muted); font-weight:500;">'
                    f'<span style="display:inline-block; width:8px; height:8px; border-radius:50%; background-color:#3B82F6;"></span>'
                    f'Hari kerja (Sen–Jum)'
                    f'</div>'
                    f'<div style="font-size:22px; font-weight:700; color:var(--text); margin:4px 0;">{format_decimal(wday_pct, 1)}%</div>'
                    f'<div style="font-size:11.5px; color:var(--text-muted);">{format_rupiah_compact(wday_rev)} · {format_integer(wday_ord)} struk</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            with c_w2:
                st.markdown(
                    f'<div style="background-color: var(--surface-2); border-radius: var(--radius-md); padding: 12px; border: 1px solid var(--border);">'
                    f'<div style="display:flex; align-items:center; gap:6px; font-size:12px; color:var(--text-muted); font-weight:500;">'
                    f'<span style="display:inline-block; width:8px; height:8px; border-radius:50%; background-color:#F59E0B;"></span>'
                    f'Akhir pekan (Sab–Min)'
                    f'</div>'
                    f'<div style="font-size:22px; font-weight:700; color:var(--text); margin:4px 0;">{format_decimal(wend_pct, 1)}%</div>'
                    f'<div style="font-size:11.5px; color:var(--text-muted);">{format_rupiah_compact(wend_rev)} · {format_integer(wend_ord)} struk</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            # Donut Chart tanpa label dalam irisan, dengan anotasi persentase terbesar di tengah lubang
            top_label = "Akhir pekan" if wend_pct >= wday_pct else "Hari kerja"
            top_pct_str = f"{format_decimal(max(wend_pct, wday_pct), 1)}%"

            donut_colors = [COLOR_CHART_WEEKDAY, COLOR_CHART_WEEKEND]

            fig_donut = go.Figure(data=[go.Pie(
                labels=["Hari kerja", "Akhir pekan"],
                values=[wday_rev, wend_rev],
                hole=0.64,
                marker=dict(
                    colors=donut_colors,
                    line=dict(color=surface_color, width=2)
                ),
                textinfo="none",
                hovertemplate="<b>%{label}</b><br>Omzet: Rp %{value:,.0f} (%{percent})<extra></extra>"
            )])
            apply_chart_theme(fig_donut, height=230)
            fig_donut.update_layout(
                showlegend=False,
                margin=dict(l=10, r=10, t=10, b=10),
                annotations=[dict(
                    text=f"<b>{top_pct_str}</b><br><span style='font-size:11px; color:#9A8C82;'>{top_label}</span>",
                    x=0.5, y=0.5,
                    font=dict(size=18, family="Figtree, sans-serif"),
                    showarrow=False
                )]
            )
            st.plotly_chart(fig_donut, width="stretch", config={"displayModeBar": False})
            st.caption("Rasio perputaran omzet hari kerja berbanding akhir pekan.")

with col_heat:
    with st.container(border=True):
        st.markdown("**Peak Hour Analysis (Distribusi Transaksi 7 Hari × 24 Jam)**")
        heat_df = get_hourly_heatmap_distribution(
            start_date=start_date,
            end_date=end_date,
            categories=filters["categories"],
            payment_methods=filters["payment_methods"],
            include_manual=filters["include_manual"],
            categories_is_all=filters["categories_is_all"]
        )

        if heat_df.empty:
            st.info("Tidak ada data transaksi per jam.")
        else:
            day_labels = [DAY_NAMES_ID[i] for i in range(7)]
            heat_df["day_name"] = heat_df["day_of_week"].map(DAY_NAMES_ID)

            pivot = heat_df.pivot_table(
                index="day_name",
                columns="hour",
                values="orders",
                aggfunc="sum",
                fill_value=0
            )
            pivot = pivot.reindex(index=day_labels, columns=range(24), fill_value=0)

            # Temukan jam puncak tertinggi
            peak_val = 0
            peak_day = "Sabtu"
            peak_hr = 8
            for d in day_labels:
                for h in range(24):
                    v = pivot.loc[d, h]
                    if v > peak_val:
                        peak_val = v
                        peak_day = d
                        peak_hr = h

            hover_text = []
            for d_idx, day_str in enumerate(day_labels):
                row_text = []
                for h in range(24):
                    val = pivot.loc[day_str, h]
                    row_text.append(f"{day_str}, {h:02d}.00 · {val} transaksi")
                hover_text.append(row_text)

            # Colorscale Blue Thermal Sequential (Sangat Jelas & Kontras)
            blue_colorscale = [
                [0.0, "#EFF6FF"],
                [0.25, "#BFDBFE"],
                [0.5, "#60A5FA"],
                [0.75, "#2563EB"],
                [1.0, "#1E3A8A"]
            ] if not dark else [
                [0.0, "#0F172A"],
                [0.25, "#1E3A8A"],
                [0.5, "#2563EB"],
                [0.75, "#60A5FA"],
                [1.0, "#93C5FD"]
            ]

            fig_heat = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=[f"{h:02d}" for h in range(24)],
                y=pivot.index,
                colorscale=blue_colorscale,
                xgap=2,
                ygap=2,
                hovertext=hover_text,
                hoverinfo="text",
                colorbar=dict(
                    title=dict(text="Transaksi", font=dict(size=11)),
                    len=0.88,
                    thickness=10,
                    tickfont=dict(size=10)
                )
            ))
            apply_chart_theme(fig_heat, height=330)
            fig_heat.update_layout(
                xaxis=dict(title=dict(text="Jam operasional", font=dict(size=12)), tickmode="linear", dtick=2),
                yaxis=dict(title=None, autorange="reversed"),
                margin=dict(l=48, r=16, t=10, b=35)
            )
            st.plotly_chart(fig_heat, width="stretch", config={"displayModeBar": False})
            
            st.markdown(
                f'<div style="background-color: var(--surface-2); border-radius: var(--radius-md); padding: 8px 14px; font-size: 13px; color: var(--text-muted); margin-top: 4px;">'
                f'<b>Temuan:</b> Puncak transaksi pada hari <b>{peak_day}</b> pukul <b>{peak_hr:02d}.00</b> ({peak_val} transaksi).'
                f'</div>',
                unsafe_allow_html=True
            )
            st.caption("Intensitas kunjungan pelanggan per jam untuk optimasi jadwal operasional barista.")
