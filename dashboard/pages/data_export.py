"""
pages/7_data_export.py
=======================
Halaman "Data Export": preview + download CSV dari data yang sedang aktif di
filter sidebar. 3 jenis export: transaksi detail (row-level), ringkasan per
menu, dan tren bulanan.
"""

import streamlit as st

from utils.queries import get_data_date_range, get_export_transactions, get_menu_performance, get_monthly_trend
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header("Data Export", subtitle="Download data sesuai filter yang sedang aktif")

min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)

period_str = f"{filters['start_date'].strftime('%Y%m%d')}_{filters['end_date'].strftime('%Y%m%d')}"

tab1, tab2, tab3 = st.tabs(["🧾 Transaksi Detail", "🍽️ Ringkasan per Menu", "📅 Tren Bulanan"])

with tab1:
    st.markdown("#### Transaksi Detail (Row-Level)")
    df_tx = get_export_transactions(filters)

    if len(df_tx) == 0:
        st.warning("Tidak ada data pada periode/filter ini.")
    else:
        st.caption(
            f"{len(df_tx):,} baris · total revenue Rp {df_tx['revenue'].sum():,.0f} · "
            f"periode {filters['start_date'].strftime('%d %b %Y')} – {filters['end_date'].strftime('%d %b %Y')}"
        )
        st.dataframe(df_tx, hide_index=True, use_container_width=True, height=400)
        st.download_button(
            "⬇️ Download CSV (Transaksi Detail)",
            data=df_tx.to_csv(index=False).encode("utf-8"),
            file_name=f"crema_transaksi_detail_{period_str}.csv",
            mime="text/csv",
        )

with tab2:
    st.markdown("#### Ringkasan per Menu")
    st.caption("Selalu mengecualikan transaksi input manual (sama seperti halaman Menu Intelligence).")
    df_menu = get_menu_performance(filters)

    if len(df_menu) == 0:
        st.warning("Tidak ada data pada periode/filter ini.")
    else:
        export_menu = df_menu[["product_name", "product_category", "revenue", "qty", "orders",
                                "contribution_pct", "growth_pct", "last_sold_date"]].copy()
        export_menu.columns = ["Menu", "Kategori", "Revenue", "Qty Terjual", "Jumlah Transaksi",
                                "Kontribusi Revenue (%)", "Growth (%)", "Terakhir Terjual"]
        st.dataframe(export_menu, hide_index=True, use_container_width=True, height=400)
        st.download_button(
            "⬇️ Download CSV (Ringkasan per Menu)",
            data=export_menu.to_csv(index=False).encode("utf-8"),
            file_name=f"crema_ringkasan_menu_{period_str}.csv",
            mime="text/csv",
        )

with tab3:
    st.markdown("#### Tren Bulanan")
    df_monthly = get_monthly_trend(filters)

    if len(df_monthly) == 0:
        st.warning("Tidak ada data pada periode/filter ini.")
    else:
        export_monthly = df_monthly[["period_label", "revenue", "orders", "aov", "revenue_ma"]].copy()
        export_monthly.columns = ["Periode", "Revenue", "Jumlah Transaksi", "AOV", "Moving Average (3 Bulan)"]
        st.dataframe(export_monthly, hide_index=True, use_container_width=True, height=400)
        st.download_button(
            "⬇️ Download CSV (Tren Bulanan)",
            data=export_monthly.to_csv(index=False).encode("utf-8"),
            file_name=f"crema_tren_bulanan_{period_str}.csv",
            mime="text/csv",
        )