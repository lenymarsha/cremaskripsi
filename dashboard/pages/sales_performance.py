"""
pages/1_sales_performance.py
=============================
Halaman "Sales Performance": Monthly Revenue Trend (bar + moving average) dan
AOV Trend (line chart) -- versi bulanan dari section "Business Performance" di
mockup awal lo.
"""

import streamlit as st
import plotly.graph_objects as go

from utils.queries import get_data_date_range, get_monthly_trend
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header("Sales Performance", subtitle="Is the business growing?")

min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)

monthly = get_monthly_trend(filters, ma_window=3)

if len(monthly) == 0:
    st.warning("Tidak ada data pada periode/filter yang dipilih.")
    st.stop()


# ----------------------------------------------------------------------------------
# MONTHLY REVENUE TREND (bar + moving average line)
# ----------------------------------------------------------------------------------
st.markdown("#### 📈 Monthly Revenue Trend")

peak_idx = monthly["revenue"].idxmax()
low_idx = monthly["revenue"].idxmin()

fig_rev = go.Figure()

fig_rev.add_trace(go.Bar(
    x=monthly["period_label"], y=monthly["revenue"],
    name="Revenue (Rp)", marker_color="#211D5E",
    hovertemplate="%{x}<br>Revenue: Rp %{y:,.0f}<extra></extra>",
))

fig_rev.add_trace(go.Scatter(
    x=monthly["period_label"], y=monthly["revenue_ma"],
    name=f"Moving Average (3 Bulan)", mode="lines+markers",
    line=dict(color="#D9A15B", width=2, dash="dot"),
    hovertemplate="%{x}<br>MA 3 Bulan: Rp %{y:,.0f}<extra></extra>",
))

# Callout PEAK & LOWEST, mengikuti gaya di mockup
fig_rev.add_annotation(
    x=monthly.loc[peak_idx, "period_label"], y=monthly.loc[peak_idx, "revenue"],
    text=f"PEAK<br>{monthly.loc[peak_idx, 'period_label']}<br>Rp {monthly.loc[peak_idx, 'revenue']/1e6:,.1f} Jt",
    showarrow=True, arrowhead=2, bgcolor="#DCFCE7", bordercolor="#16a34a",
    font=dict(size=11, color="#166534"), ay=-50,
)
fig_rev.add_annotation(
    x=monthly.loc[low_idx, "period_label"], y=monthly.loc[low_idx, "revenue"],
    text=f"LOWEST<br>{monthly.loc[low_idx, 'period_label']}<br>Rp {monthly.loc[low_idx, 'revenue']/1e6:,.1f} Jt",
    showarrow=True, arrowhead=2, bgcolor="#FEE2E2", bordercolor="#dc2626",
    font=dict(size=11, color="#991B1B"), ay=40,
)

fig_rev.update_layout(
    height=380,
    margin=dict(l=10, r=10, t=10, b=10),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    yaxis=dict(title="Revenue (Rp)", gridcolor="rgba(33,29,94,0.08)"),
    xaxis=dict(title=None),
    hovermode="x unified",
)
st.plotly_chart(fig_rev, use_container_width=True, config={"displayModeBar": False})

n_month = len(monthly)
if n_month >= 2:
    st.caption(
        f"✅ Revenue tertinggi di **{monthly.loc[peak_idx, 'period_label']}**, "
        f"terendah di **{monthly.loc[low_idx, 'period_label']}**. "
        f"Moving average 3 bulan membantu melihat tren jangka menengah lebih stabil."
    )
    if monthly.loc[low_idx, "period_label"] == monthly.iloc[0]["period_label"]:
        st.caption(
            "ℹ️ Catatan: bulan pertama pada rentang data ini kemungkinan tidak penuh "
            "(data mulai dari tanggal tertentu di bulan itu), jadi angkanya secara alami "
            "lebih rendah dibanding bulan-bulan penuh lainnya -- bukan berarti penjualan turun drastis."
        )

st.divider()

# ----------------------------------------------------------------------------------
# AOV TREND
# ----------------------------------------------------------------------------------
st.markdown("#### 💳 AOV Trend")

fig_aov = go.Figure()
fig_aov.add_trace(go.Scatter(
    x=monthly["period_label"], y=monthly["aov"],
    mode="lines+markers", name="AOV (Rp)",
    line=dict(color="#211D5E", width=2.5),
    marker=dict(size=6, color="#D9A15B"),
    fill="tozeroy", fillcolor="rgba(217, 161, 91, 0.12)",
    hovertemplate="%{x}<br>AOV: Rp %{y:,.0f}<extra></extra>",
))
fig_aov.update_layout(
    height=280,
    margin=dict(l=10, r=10, t=10, b=10),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(title="AOV (Rp)", gridcolor="rgba(33,29,94,0.08)"),
    xaxis=dict(title=None),
    hovermode="x unified",
)
st.plotly_chart(fig_aov, use_container_width=True, config={"displayModeBar": False})

aov_peak_idx = monthly["aov"].idxmax()
st.caption(
    f"✅ AOV tertinggi di **{monthly.loc[aov_peak_idx, 'period_label']}** "
    f"(Rp {monthly.loc[aov_peak_idx, 'aov']:,.0f})."
)