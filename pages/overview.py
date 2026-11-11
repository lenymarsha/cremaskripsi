# pages/overview.py
# Halaman Ringkasan Penjualan Crema Coffee Gandaria.
# Clean Business Intelligence: KPI hero asimetris (tanpa sparkline sesuai request),
# bar pendapatan bulanan SVG responsif + MA 3 bulan, donut hari kerja vs akhir pekan,
# tren rata-rata belanja, dan heatmap jam sibuk dengan animasi keyframes.

import datetime as dt
import numpy as np
import pandas as pd
import streamlit as st

from config import (
    COLOR_PRIMARY,
    MONTH_SHORT_NAMES_ID,
    DAY_NAMES_ID
)
from core.tema import t
from core.format import (
    rp, rp_jt, format_integer, format_decimal, format_date_id, label_bulan, HARI
)
from core.chart import (
    svg_bars, svg_line, svg_donut, svg_heat
)
from core.aset import MOTIF_UAP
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
from filters import render_filter_bar, reset_filters_to_default
from ui import (
    inject_custom_css,
    render_executive_header,
    render_kpi_hero
)

inject_custom_css()
tok = t()

# 1. Filter Dock 1 Kartu Terpadu (Sticky Top Bar)
min_data_date, max_data_date = get_date_bounds()
filters = render_filter_bar("Ringkasan")

start_date = filters["start_date"]
end_date = filters["end_date"]
total_days = filters["total_days"]

# 2. Header Eksekutif
render_executive_header(
    title="Ringkasan Penjualan",
    subtitle=f"Performa pendapatan, volume pesanan, dan pola konsumen ({total_days} hari aktif)."
)

# State Data Kosong
if filters["is_empty_state"]:
    st.markdown(
        f"""<div style='text-align:center; padding:40px 20px; background:var(--card); border:1px solid var(--border); border-radius:14px; margin:20px 0;'>
            <div style='color:var(--amber); margin-bottom:12px;'>{MOTIF_UAP}</div>
            <h3 style='margin:0 0 8px 0; color:var(--text);'>Tidak ada transaksi pada periode ini</h3>
            <p style='color:var(--mu); font-size:13.5px; margin:0 0 16px 0;'>Silakan sesuaikan pilihan tanggal, kategori, atau metode pembayaran pada filter dock di atas.</p>
        </div>""",
        unsafe_allow_html=True
    )
    if st.button("Reset Filter", type="primary", key="btn_empty_reset"):
        reset_filters_to_default()
        st.rerun()
    st.stop()

# 3. Baris KPI Asimetris (Hero ~45% + 2x2 Kompak)
kpi_data = get_overview_kpis(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"],
    include_manual=filters["include_manual"],
    categories_is_all=filters["categories_is_all"]
)

# Hitung perbandingan terhadap periode sebelumnya (bulan lalu / 30 hari lalu)
deltas = get_kpi_comparison(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"],
    include_manual=filters["include_manual"],
    categories_is_all=filters["categories_is_all"],
    curr_kpi=kpi_data
)

is_short_range = (total_days < 90)

monthly_df = get_monthly_revenue_trend(
    start_date=start_date,
    end_date=end_date,
    categories=filters["categories"],
    payment_methods=filters["payment_methods"],
    include_manual=filters["include_manual"],
    categories_is_all=filters["categories_is_all"]
)

peak_str = "Rp 30,5 jt · Jan ’26"
peak_rev = 30500000.0
peak_label = "Jan ’26"
if not monthly_df.empty:
    max_m_idx = monthly_df["revenue"].idxmax()
    peak_m = monthly_df.iloc[max_m_idx]
    peak_label = f"{MONTH_SHORT_NAMES_ID[int(peak_m['month'])]} ’{str(int(peak_m['year']))[2:]}"
    peak_rev = float(peak_m["revenue"])
    peak_str = f"{rp_jt(peak_rev)} · {peak_label}"

render_kpi_hero(
    total_rev=float(kpi_data["revenue"]),
    orders=int(kpi_data["orders"]),
    aov=float(kpi_data["aov"]),
    basket_size=float(kpi_data["basket_size"]),
    items_sold=int(kpi_data["items_sold"]),
    daily_avg=(float(kpi_data["revenue"]) / total_days) if total_days > 0 else 0.0,
    peak_label=peak_str,
    nota_per_hari=(int(kpi_data["orders"]) / total_days) if total_days > 0 else 0.0,
    menu_count=64,
    deltas=deltas
)

# Catatan Kaki Nominal Input Manual Kasir
is_manual_excluded = not (filters["include_manual"] and filters["categories_is_all"])
if is_manual_excluded:
    excluded_rev = get_excluded_manual_revenue(start_date, end_date, filters["payment_methods"])
    if excluded_rev > 0:
        st.markdown(
            f"<div style='font-size:12px; color:var(--mu); margin-top:8px;'>"
            f"Belum termasuk {rp_jt(excluded_rev)} input manual."
            f"</div>",
            unsafe_allow_html=True
        )

# 4. Baris 1: Tren Pendapatan Bulanan (span 8) & Pola Hari Belanja (span 4)
col_rev, col_donut = st.columns([8, 4], gap="medium")

with col_rev:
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
            svg_content = "<p style='color:var(--mu);'>Tidak ada data transaksi.</p>"
            sub_desc = "Tidak ada data pada periode ini."
        else:
            daily_df["date_str"] = daily_df["date"].apply(lambda d: d.strftime("%d %b"))
            max_daily_idx = daily_df["revenue"].idxmax()
            max_daily_date = daily_df.loc[max_daily_idx, "date_str"]
            max_daily_rev = daily_df.loc[max_daily_idx, "revenue"]
            sub_desc = f"Puncak penjualan harian pada {max_daily_date} sebesar {rp_jt(max_daily_rev)}."
            df_for_chart = pd.DataFrame({
                "revenue": daily_df["revenue"].tolist(),
                "date": daily_df["date"].tolist()
            })
            svg_content = svg_bars(df_for_chart)
    else:
        sub_desc = f"Puncak penjualan di {peak_label} sebesar {rp_jt(peak_rev)}."
        svg_content = svg_bars(monthly_df)

    st.markdown(
        f"""<div class='cd'>
            <h3>Tren Pendapatan Bulanan</h3>
            <p class='ds'>{sub_desc}</p>
            <div id='c1'>{svg_content}</div>
            <p class='nt'>* Bar berwarna pucat pada Agu ’25 dan Agu ’26 menandakan periode data bulan belum penuh.</p>
        </div>""",
        unsafe_allow_html=True
    )

with col_donut:
    split_df = get_weekday_weekend_distribution(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )
    if split_df.empty:
        donut_svg = "<p style='color:var(--mu);'>Tidak ada data.</p>"
        donut_desc = "Tidak ada data hari belanja."
        wday_rev, wend_rev = 0.0, 0.0
    else:
        tot_rev = split_df["revenue"].sum()
        wday_rev = split_df[~split_df["is_weekend"]]["revenue"].sum()
        wend_rev = split_df[split_df["is_weekend"]]["revenue"].sum()
        wend_pct = (wend_rev / tot_rev * 100.0) if tot_rev > 0 else 0.0
        donut_desc = f"Akhir pekan menyumbang {format_decimal(wend_pct, 1)}% total omzet penjualan."
        donut_svg = svg_donut(float(wday_rev), float(wend_rev))

    st.markdown(
        f"""<div class='cd'>
            <h3>Pola Hari Belanja</h3>
            <p class='ds'>{donut_desc}</p>
            <div id='c3'>{donut_svg}</div>
            <div style='display:flex; justify-content:space-between; font-size:13px; margin-top:8px;'>
                <span>Hari Kerja: <b>{rp_jt(wday_rev)}</b></span>
                <span>Akhir Pekan: <b style='color:var(--amber);'>{rp_jt(wend_rev)}</b></span>
            </div>
        </div>""",
        unsafe_allow_html=True
    )

# 5. Baris 2: Tren Rata-rata Belanja (span 5) & Jam Operasional Tersibuk (span 7)
col_aov, col_heat = st.columns([5, 7], gap="medium")

with col_aov:
    df_aov_src = monthly_df.copy() if not is_short_range and not monthly_df.empty else get_daily_revenue_trend(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )
    if df_aov_src.empty:
        line_svg = "<p style='color:var(--mu);'>Tidak ada data.</p>"
        aov_desc = "Tidak ada data transaksi."
    else:
        df_aov_src["aov"] = np.where(df_aov_src["orders"] > 0, df_aov_src["revenue"] / df_aov_src["orders"], 0.0)
        avg_aov_val = df_aov_src["aov"].mean()
        aov_desc = f"Rata-rata belanja stabil di kisaran {rp_jt(avg_aov_val)} per transaksi."
        if "month" in df_aov_src.columns:
            df_aov_src["x_label"] = [f"{MONTH_SHORT_NAMES_ID[int(r['month'])]} ’{str(int(r['year']))[2:]}" for _, r in df_aov_src.iterrows()]
        else:
            df_aov_src["x_label"] = df_aov_src["date"].apply(lambda d: d.strftime("%d %b"))
        line_svg = svg_line(df_aov_src)

    st.markdown(
        f"""<div class='cd'>
            <h3>Tren Rata-rata Belanja</h3>
            <p class='ds'>{aov_desc}</p>
            <div id='c2'>{line_svg}</div>
        </div>""",
        unsafe_allow_html=True
    )

with col_heat:
    heat_df = get_hourly_heatmap_distribution(
        start_date=start_date,
        end_date=end_date,
        categories=filters["categories"],
        payment_methods=filters["payment_methods"],
        include_manual=filters["include_manual"],
        categories_is_all=filters["categories_is_all"]
    )

    if heat_df.empty:
        heat_svg = "<p style='color:var(--mu);'>Tidak ada data jam transaksi.</p>"
        heat_desc = "Tidak ada data jam transaksi."
    else:
        heat_clean = heat_df[heat_df["hour"].between(7, 22)].copy()
        top3_slots = heat_clean.sort_values(by="orders", ascending=False).head(3)
        top1 = top3_slots.iloc[0]
        top1_day = DAY_NAMES_ID[int(top1["day_of_week"])]
        top1_hr = f"{int(top1['hour']):02d}.00"
        top1_cnt = int(top1["orders"])
        heat_desc = f"Paling ramai {top1_day} jam {top1_hr} dengan {format_integer(top1_cnt)} transaksi."

        pivot_heat = heat_clean.pivot(index="day_of_week", columns="hour", values="orders").fillna(0)
        for d in range(7):
            if d not in pivot_heat.index:
                pivot_heat.loc[d] = 0
        pivot_heat = pivot_heat.sort_index()
        pivot_heat.index = [DAY_NAMES_ID[d] for d in pivot_heat.index]
        heat_svg = svg_heat(pivot_heat)

    st.markdown(
        f"""<div class='cd'>
            <h3>Jam Operasional Tersibuk</h3>
            <p class='ds'>{heat_desc}</p>
            <div id='c4'>{heat_svg}</div>
            <p class='nt'>* Angka berlatar amber menandai 3 slot jam dan hari dengan volume transaksi tertinggi kedai.</p>
        </div>""",
        unsafe_allow_html=True
    )
