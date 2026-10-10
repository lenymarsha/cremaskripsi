"""
Home.py
=======
Halaman OVERVIEW - Sales Intelligence Dashboard Crema Coffee Gandaria.

Semua chart di halaman ini (dan halaman lain di folder pages/) dikontrol oleh
panel filter di sidebar (utils/filters.py). Begitu user ganti filter apapun --
tanggal, kategori menu, metode pembayaran, atau toggle manual entry -- Streamlit
otomatis re-run seluruh halaman dari atas dan semua angka/chart ikut ke-update.
Tidak ada tombol "Apply" terpisah; perubahan langsung terasa (reaktif).

Halaman ini didaftarkan sebagai salah satu page di app.py -- JALANKAN LEWAT:
    streamlit run app.py
(bukan "streamlit run Home.py" langsung, supaya sidebar nav dengan halaman
lain ikut muncul).
"""

import streamlit as st
import plotly.graph_objects as go

from utils.queries import get_overview_kpis, get_data_date_range
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()


# ----------------------------------------------------------------------------------
# FORMATTER ANGKA (mengikuti gaya penulisan di mockup: "Rp 152.79 Jt", "Rp 20.69K")
# ----------------------------------------------------------------------------------
def fmt_rupiah_jt(v):
    return f"Rp {v / 1_000_000:,.2f} Jt"


def fmt_rupiah_k(v):
    return f"Rp {v / 1_000:,.2f}K"


def fmt_int(v):
    return f"{v:,.0f}"


def fmt_float(v, d=2):
    return f"{v:,.{d}f}"


# ----------------------------------------------------------------------------------
# HEADER + FILTER (sidebar, dipakai bersama semua halaman)
# ----------------------------------------------------------------------------------
render_header("Dashboard Overview")
min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)  # -> {start_date, end_date, categories, payment_methods, include_manual}

n_cat = len(filters["categories"])
n_pay = len(filters["payment_methods"])
st.caption(
    f"Menampilkan **{filters['start_date'].strftime('%d %b %Y')} – {filters['end_date'].strftime('%d %b %Y')}** · "
    f"{n_cat} kategori menu · {n_pay} metode pembayaran · "
    f"{'termasuk' if filters['include_manual'] else 'tanpa'} transaksi manual"
)

kpis, daily, (prev_start, prev_end) = get_overview_kpis(filters)


# ----------------------------------------------------------------------------------
# KPI CARD COMPONENT
# ----------------------------------------------------------------------------------
def sparkline(series, color="#211D5E", fill_color="rgba(217, 161, 91, 0.20)"):
    fig = go.Figure(
        go.Scatter(
            y=series, mode="lines", line=dict(color=color, width=2),
            fill="tozeroy", fillcolor=fill_color,
        )
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=40,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def render_kpi_card(col, icon, label, value_str, growth_pct, series):
    with col:
        with st.container(border=True):
            st.markdown(f'<div class="kpi-icon-chip">{icon}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-label">{label}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{value_str}</div>', unsafe_allow_html=True)

            if growth_pct is None:
                st.markdown(
                    '<span class="kpi-growth-caption">Tidak ada data pembanding</span>',
                    unsafe_allow_html=True,
                )
            else:
                arrow = "▲" if growth_pct >= 0 else "▼"
                css_class = "kpi-growth-up" if growth_pct >= 0 else "kpi-growth-down"
                st.markdown(
                    f'<span class="{css_class}">{arrow} {abs(growth_pct):.1f}%</span> '
                    f'<span class="kpi-growth-caption">vs periode sebelumnya</span>',
                    unsafe_allow_html=True,
                )

            if len(series) > 1:
                st.plotly_chart(sparkline(series), use_container_width=True,
                                 config={"displayModeBar": False}, key=f"spark_{label}")


# ----------------------------------------------------------------------------------
# 5 KPI CARDS (Total Revenue, Total Orders, AOV, Basket Size, Total Items Sold)
# ----------------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5)

daily_aov = (daily["revenue"] / daily["orders"]).fillna(0) if len(daily) else []
daily_basket = (daily["items_sold"] / daily["orders"]).fillna(0) if len(daily) else []

render_kpi_card(c1, "📈", "Total Revenue",
                 fmt_rupiah_jt(kpis["revenue"]["value"]),
                 kpis["revenue"]["growth_pct"],
                 daily["revenue"] if len(daily) else [])

render_kpi_card(c2, "🛒", "Total Orders",
                 fmt_int(kpis["orders"]["value"]),
                 kpis["orders"]["growth_pct"],
                 daily["orders"] if len(daily) else [])

render_kpi_card(c3, "💳", "Average Order Value (AOV)",
                 fmt_rupiah_k(kpis["aov"]["value"]),
                 kpis["aov"]["growth_pct"],
                 daily_aov)

render_kpi_card(c4, "🛍️", "Basket Size (Avg Items/Order)",
                 f"{fmt_float(kpis['basket_size']['value'])} Item",
                 kpis["basket_size"]["growth_pct"],
                 daily_basket)

render_kpi_card(c5, "📦", "Total Items Sold",
                 fmt_int(kpis["items_sold"]["value"]),
                 kpis["items_sold"]["growth_pct"],
                 daily["items_sold"] if len(daily) else [])

st.caption(
    f"Periode pembanding: {prev_start.strftime('%d %b %Y')} – {prev_end.strftime('%d %b %Y')} "
    "(dihitung dengan filter kategori/pembayaran/manual yang sama)."
)

st.divider()
st.info(
    "Bagian **Business Performance**, **Customer Behavior**, **Menu Performance**, "
    "**Menu Optimization**, dan **Insight & Recommendation** akan ditambahkan sebagai "
    "halaman terpisah di folder `pages/` pada tahap selanjutnya -- semuanya akan otomatis "
    "ikut filter sidebar yang sama ini."
)