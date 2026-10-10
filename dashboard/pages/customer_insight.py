"""
pages/4_customer_insight.py
=============================
Halaman "Customer Insight": Weekday vs Weekend, Peak Hour (by revenue), dan
Sales Heatmap (Hari x Jam). Ini bukan analisis per-pelanggan individu (data POS
Crema tidak punya customer ID), tapi pola WAKTU kedatangan customer secara
agregat -- kapan mereka paling sering datang & belanja.
"""

import streamlit as st
import plotly.graph_objects as go

from utils.queries import (
    get_data_date_range, get_weekday_weekend_split, get_peak_hour, get_hourly_heatmap,
    DAY_ORDER_ID,
)
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header("Customer Insight", subtitle="When do customers visit?")

min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)

col_left, col_right = st.columns([1, 1.3])

# ----------------------------------------------------------------------------------
# WEEKDAY VS WEEKEND (donut)
# ----------------------------------------------------------------------------------
with col_left:
    st.markdown("#### 🍩 Weekday vs Weekend")
    ww = get_weekday_weekend_split(filters)

    if len(ww) == 0 or ww["revenue"].sum() == 0:
        st.info("Tidak ada data pada periode/filter ini.")
    else:
        ww = ww.set_index("is_weekend")
        weekend_rev = float(ww.loc[True, "revenue"]) if True in ww.index else 0.0
        weekday_rev = float(ww.loc[False, "revenue"]) if False in ww.index else 0.0
        total_rev = weekend_rev + weekday_rev
        weekend_pct = weekend_rev / total_rev * 100 if total_rev else 0

        fig = go.Figure(go.Pie(
            labels=["Weekend (Sab-Min)", "Weekday (Sen-Jum)"],
            values=[weekend_rev, weekday_rev],
            hole=0.72,
            marker=dict(colors=["#211D5E", "#D9A15B"]),
            textinfo="none",
            hovertemplate="%{label}<br>Rp %{value:,.0f} (%{percent})<extra></extra>",
        ))
        fig.update_layout(
            height=280,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
            paper_bgcolor="rgba(0,0,0,0)",
            annotations=[dict(
                text=f"<b>{weekend_pct:.0f}%</b><br><span style='font-size:11px'>WEEKEND</span>",
                x=0.5, y=0.5, font=dict(size=22, color="#211D5E"), showarrow=False,
            )],
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.caption(
            f"✅ Revenue weekend {weekend_pct/max(100-weekend_pct,1):.1f}x lebih tinggi "
            f"dibanding weekday." if weekend_pct > 50 else
            f"✅ Revenue weekday lebih tinggi dibanding weekend."
        )

# ----------------------------------------------------------------------------------
# PEAK HOUR (by revenue)
# ----------------------------------------------------------------------------------
with col_right:
    st.markdown("#### ⏰ Peak Hour (by Revenue)")
    ph = get_peak_hour(filters)

    if len(ph) == 0 or ph["revenue"].sum() == 0:
        st.info("Tidak ada data pada periode/filter ini.")
    else:
        peak_row = ph.loc[ph["revenue"].idxmax()]
        colors = ["#D9A15B" if h == peak_row["hour"] else "#211D5E" for h in ph["hour"]]

        fig = go.Figure(go.Bar(
            x=[f"{int(h):02d}" for h in ph["hour"]], y=ph["revenue"],
            marker_color=colors,
            hovertemplate="Jam %{x}:00<br>Revenue: Rp %{y:,.0f}<extra></extra>",
        ))
        fig.add_annotation(
            x=f"{int(peak_row['hour']):02d}", y=peak_row["revenue"],
            text=f"{int(peak_row['hour']):02d}:00-{int(peak_row['hour'])+1:02d}:00<br>Rp {peak_row['revenue']/1e6:,.1f} Jt",
            showarrow=True, arrowhead=2, bgcolor="#FEF3C7", bordercolor="#D9A15B",
            font=dict(size=11, color="#78350F"), ay=-40,
        )
        fig.update_layout(
            height=280,
            margin=dict(l=10, r=10, t=30, b=10),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(title="Revenue (Rp)", gridcolor="rgba(33,29,94,0.08)"),
            xaxis=dict(title="Jam"),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.caption(f"✅ Peak hour utama di **{int(peak_row['hour']):02d}:00 - {int(peak_row['hour'])+1:02d}:00**.")

st.divider()

# ----------------------------------------------------------------------------------
# SALES HEATMAP (Hari x Jam)
# ----------------------------------------------------------------------------------
st.markdown("#### 🔥 Sales Heatmap (Hari x Jam)")

hm = get_hourly_heatmap(filters)

if len(hm) == 0 or hm["revenue"].sum() == 0:
    st.info("Tidak ada data pada periode/filter ini.")
else:
    pivot = hm.pivot_table(index="day_name_id", columns="hour", values="revenue", fill_value=0)
    pivot = pivot.reindex(DAY_ORDER_ID)
    for h in range(24):
        if h not in pivot.columns:
            pivot[h] = 0
    pivot = pivot[sorted(pivot.columns)]

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[f"{h:02d}" for h in pivot.columns],
        y=pivot.index,
        colorscale=[[0, "#F7F4EC"], [0.5, "#D9A15B"], [1, "#211D5E"]],
        hovertemplate="%{y}, jam %{x}:00<br>Revenue: Rp %{z:,.0f}<extra></extra>",
        colorbar=dict(title="Revenue", thickness=14),
    ))
    fig.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Jam", side="top"),
        yaxis=dict(title=None),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    flat = hm.groupby(["day_name_id"])["revenue"].sum()
    peak_day = flat.idxmax()
    peak_cell = hm.loc[hm["revenue"].idxmax()]
    by_hour_total = hm.groupby("hour")["revenue"].sum()
    low_hour = by_hour_total[by_hour_total > 0].idxmin() if (by_hour_total > 0).any() else None

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Peak Day", peak_day)
    with c2:
        st.metric("Peak Hour", f"{int(peak_cell['hour']):02d}:00 - {int(peak_cell['hour'])+1:02d}:00")
    with c3:
        if low_hour is not None:
            st.metric("Low Hour", f"{int(low_hour):02d}:00 - {int(low_hour)+1:02d}:00")

    st.caption(f"✅ **{peak_day}** jam **{int(peak_cell['hour']):02d}:00** adalah waktu tersibuk sepanjang periode ini.")