# Halaman Data Management: Unggah berkas POS YouTap, pipeline ETL, ekspor Excel, dan audit warehouse.
# Design System "Espresso & Crema" (60/30/10) tanpa ungu/indigo.

import math
import streamlit as st

from database import (
    get_latest_upload_info,
    get_transaction_audit_page,
    get_all_transaction_audit_data,
    get_transaction_audit_summary,
)
from etl import validate_file, compute_file_hash, execute_incremental_etl
from excel_export import generate_transaction_excel
from metrics import (
    format_rupiah,
    format_rupiah_compact,
    format_integer,
    format_date_id,
    format_title_case
)
from ui import inject_custom_css, render_executive_header, render_theme_toggle, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# Header Halaman Eksekutif
render_executive_header(
    title="Data Management",
    subtitle="Pembaruan data transaksi POS YouTap, pipeline ETL otomatis, dan audit warehouse",
    meta_pills=None
)

# Kontrol Tema di Sidebar Data Management
with st.sidebar:
    st.markdown('<div class="sidebar-filter-box"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-filter-title">Pengaturan Sistem</div>', unsafe_allow_html=True)
    st.caption("Pusat kendali tema dan audit data warehouse.")
    st.markdown('<div style="border-top:1px solid var(--sidebar-border); margin:14px 0 10px 0;"></div>', unsafe_allow_html=True)
    render_theme_toggle("data_management")

# Inisialisasi session state untuk pelacakan berkas yang sudah diproses
if "processed_file_hashes" not in st.session_state:
    st.session_state["processed_file_hashes"] = set()

if "last_upload_summary" not in st.session_state:
    st.session_state["last_upload_summary"] = None

# 1. Unggah berkas POS YouTap & ETL
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Unggah Data Transaksi Penjualan (POS YouTap)</div>', unsafe_allow_html=True)
    st.caption("Pembaruan data warehouse otomatis menggunakan berkas rekapan sistem POS YouTap.")

    col_upload, col_panel = st.columns([2.5, 1.5])

    with col_upload:
        uploaded_file = st.file_uploader(
            "Pilih berkas rekapan transaksi (.csv atau .xlsx):",
            type=["csv", "xlsx"],
            key="widget_file_uploader",
            help="Seret dan lepaskan berkas laporan penjualan YouTap ke sini."
        )

        if uploaded_file is not None:
            is_valid, err_msg, df_raw = validate_file(uploaded_file)

            if not is_valid:
                st.error(f"Peringatan Validasi: {err_msg}")
            else:
                f_hash = compute_file_hash(uploaded_file)
                if f_hash not in st.session_state["processed_file_hashes"]:
                    with st.spinner("Memproses pipeline ETL (Ekstraksi, Transformasi, dan Pemuatan Data)..."):
                        res = execute_incremental_etl(
                            df_raw=df_raw,
                            file_name=uploaded_file.name,
                            file_size=uploaded_file.size,
                            file_hash=f_hash
                        )
                        st.session_state["processed_file_hashes"].add(f_hash)
                        st.session_state["last_upload_summary"] = res
                        st.cache_data.clear()

    with col_panel:
        st.markdown(
            '<div class="upload-guide-card">'
            '<div class="upload-guide-title">Petunjuk Format Berkas</div>'
            '<div class="upload-guide-item">• Format: Ekspor rekapan POS YouTap</div>'
            '<div class="upload-guide-item">• Ekstensi: <b>.csv</b> atau <b>.xlsx</b></div>'
            '<div class="upload-guide-item">• Ukuran maksimum: <b>10 MB</b></div>'
            '<div class="upload-guide-item">• Proteksi duplikasi: Data lama aman dilewati</div>'
            '</div>',
            unsafe_allow_html=True
        )

# Tampilkan Ringkasan Hasil ETL Setelah Berhasil
summary = st.session_state["last_upload_summary"]
if summary is not None:
    with st.container(border=True):
        st.success("Proses ETL Berhasil Diselesaikan.")
        s1, s2, s3, s4, s5 = st.columns(5)
        with s1:
            st.metric("Baris Dibaca", format_integer(summary["rows_read"]))
        with s2:
            st.metric("Baris Baru Dimuat", format_integer(summary["rows_loaded"]))
        with s3:
            st.metric("Duplikat Dilewati", format_integer(summary["rows_duplicate"]))
        with s4:
            st.metric("Baris INPUT MANUAL", format_integer(summary["manual_names"]))
        with s5:
            st.metric("Harga Dikoreksi", format_integer(summary["manual_prices"]))
        st.caption(f"Waktu eksekusi pipeline: {summary['elapsed_seconds']:.2f} detik. Cache sistem telah diperbarui.")

st.write("")

# 2. Pratinjau data transaksi warehouse & Ekspor Excel
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Audit Data Transaksi Warehouse</div>', unsafe_allow_html=True)
    st.caption("Pemeriksaan pratinjau rekaman transaksi bersih langsung dari skema `warehouse` PostgreSQL dan opsi ekspor resmi.")

    # Informasi Berkas Terakhir
    last_info = get_latest_upload_info()
    if last_info:
        size_kb = last_info["file_size_bytes"] / 1024
        upload_time_str = last_info["upload_time"].strftime("%d %b %Y, %H.%M WIB") if last_info["upload_time"] else "-"
        st.markdown(
            f'<div class="audit-meta-banner">'
            f'<b>Berkas Terakhir:</b> {last_info["file_name"]} ({size_kb:.1f} KB) &nbsp;|&nbsp; '
            f'<b>Total Baris:</b> {format_integer(last_info["row_count"])} &nbsp;|&nbsp; '
            f'<b>Waktu Unggah:</b> {upload_time_str}'
            f'</div>',
            unsafe_allow_html=True
        )

    # Filter dan Kontrol Toolbar Sejajar Rapi (Tinggi 40px, Label Konsisten)
    c_search, c_status, c_limit, c_export = st.columns([2.0, 1.2, 1.2, 1.5])
    with c_search:
        search_tx = st.text_input("Cari Transaksi:", placeholder="Ketik ID transaksi atau nama menu...", key="search_tx")
    with c_status:
        status_filter = st.selectbox(
            "Filter Status:",
            options=["Semua", "Normal", "Input Manual", "Harga Dikoreksi"],
            index=0,
            key="status_filter_tx"
        )
    with c_limit:
        view_limit_option = st.selectbox(
            "Tampilan Baris:",
            options=["Semua Data (Langsung)", "100 Baris", "50 Baris", "25 Baris"],
            index=0,
            key="page_size_tx"
        )

    # Ambil Ringkasan Cepat dan Total Baris yang Cocok langsung dari DB
    audit_summary = get_transaction_audit_summary(
        search_keyword=search_tx,
        status_filter=status_filter
    )
    total_matching_rows = audit_summary["total_rows"]

    current_filter_key = f"{search_tx.strip()}_{status_filter}"
    with c_export:
        st.markdown('<div style="font-size:12px; font-weight:500; color:var(--text-muted); margin-bottom:4px;">Aksi Ekspor:</div>', unsafe_allow_html=True)
        if st.session_state.get("export_ready_filter") != current_filter_key:
            if st.button("Siapkan Ekspor Excel", icon=":material/table_view:", use_container_width=True, help="Siapkan data transaksi yang terfilter untuk diunduh ke Excel (.xlsx)"):
                with st.spinner("Mengonversi data transaksi ke Excel..."):
                    export_raw = get_all_transaction_audit_data(search_keyword=search_tx, status_filter=status_filter)
                    st.session_state["export_excel_data"] = generate_transaction_excel(export_raw, search_kw=search_tx, status_filter=status_filter)
                    st.session_state["export_ready_filter"] = current_filter_key
                    st.rerun()
        else:
            st.download_button(
                label="Unduh Excel (.xlsx)",
                data=st.session_state["export_excel_data"],
                file_name=f"audit_transaksi_crema_{search_tx.strip() or 'semua'}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                icon=":material/download:",
                use_container_width=True,
                type="primary",
                help="Klik untuk mengunduh berkas Microsoft Excel (.xlsx)."
            )

    st.write("")

    # 4 Angka Ringkasan (Desain Rapi Tanpa Terpotong "..." - Solusi Bug Truncation)
    if total_matching_rows > 0:
        rev_full = format_rupiah(audit_summary["total_revenue"])
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(
                f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-md); padding:14px 16px; box-shadow:var(--shadow-card);">'
                f'<div style="font-size:12px; color:var(--text-muted); font-weight:600;">Total Transaksi Terfilter</div>'
                f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-top:3px; white-space:nowrap;">{format_integer(total_matching_rows)} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">baris</span></div>'
                f'</div>', unsafe_allow_html=True
            )
        with m2:
            st.markdown(
                f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-md); padding:14px 16px; box-shadow:var(--shadow-card);">'
                f'<div style="font-size:12px; color:var(--text-muted); font-weight:600;">Total Kuantitas Terjual</div>'
                f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-top:3px; white-space:nowrap;">{format_integer(audit_summary["total_qty"])} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">porsi</span></div>'
                f'</div>', unsafe_allow_html=True
            )
        with m3:
            st.markdown(
                f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-md); padding:14px 16px; box-shadow:var(--shadow-card);">'
                f'<div style="font-size:12px; color:var(--text-muted); font-weight:600;">Akumulasi Omzet</div>'
                f'<div style="font-size:20px; font-weight:800; color:var(--text); margin-top:3px; white-space:nowrap; letter-spacing:-0.01em;">{rev_full}</div>'
                f'</div>', unsafe_allow_html=True
            )
        with m4:
            st.markdown(
                f'<div style="background-color:var(--surface-2); border:1px solid var(--border); border-radius:var(--radius-md); padding:14px 16px; box-shadow:var(--shadow-card);">'
                f'<div style="font-size:12px; color:var(--text-muted); font-weight:600;">Varian Menu Terlibat</div>'
                f'<div style="font-size:22px; font-weight:800; color:var(--text); margin-top:3px; white-space:nowrap;">{format_integer(audit_summary["unique_products"])} <span style="font-size:12px; font-weight:500; color:var(--text-muted);">menu</span></div>'
                f'</div>', unsafe_allow_html=True
            )

    is_all_data = (view_limit_option == "Semua Data (Langsung)")
    effective_limit = 100000 if is_all_data else int(view_limit_option.split()[0])

    if is_all_data:
        tx_page = 1
        tx_page_size = effective_limit
        shown_start = 1 if total_matching_rows > 0 else 0
        shown_end = total_matching_rows
        st.caption(f"Menampilkan seluruh **{format_integer(total_matching_rows)}** data transaksi warehouse (dapat digulir langsung di dalam tabel).")
    else:
        tx_page_size = effective_limit
        total_tx_pages = max(1, math.ceil(total_matching_rows / tx_page_size))
        col_p_select, col_p_desc = st.columns([1, 4])
        with col_p_select:
            tx_page = st.number_input("Halaman:", min_value=1, max_value=total_tx_pages, value=1, step=1, key="tx_page_input")
        with col_p_desc:
            shown_start = min(total_matching_rows, (tx_page - 1) * tx_page_size + 1)
            shown_end = min(total_matching_rows, tx_page * tx_page_size)
            st.write("")
            st.caption(f"Menampilkan transaksi ke-**{shown_start}** sampai **{shown_end}** dari total **{format_integer(total_matching_rows)}** data.")

    # Ambil data transaksi langsung dari database
    page_df, _ = get_transaction_audit_page(
        page=tx_page,
        page_size=tx_page_size,
        search_keyword=search_tx,
        status_filter=status_filter
    )

    if page_df.empty:
        st.info("Tidak ada data transaksi yang cocok dengan kriteria pencarian.")
    else:
        page_df.insert(0, "No", range(shown_start, shown_start + len(page_df)))
        page_df["Tanggal"] = page_df["date"].apply(format_date_id)
        page_df["Waktu"] = page_df["hour"].apply(lambda h: f"{int(h):02d}.00")
        page_df["product_name"] = page_df["product_name"].apply(format_title_case)
        page_df["Harga"] = page_df["unit_price"].apply(lambda p: format_rupiah(p))

        def format_status_badge(row):
            is_man_name = row["is_manual_name"]
            is_man_price = row["is_manual_price"]
            badges = []
            if is_man_name:
                badges.append("Input Manual")
            if is_man_price:
                badges.append("Harga Dikoreksi")
            if not badges:
                badges.append("Normal")
            return ", ".join(badges)

        page_df["Status"] = page_df.apply(format_status_badge, axis=1)

        table_cols = [
            "No", "id_transaksi", "Tanggal", "Waktu", "product_name",
            "product_category", "Harga", "payment_method", "Status"
        ]
        view_df = page_df[table_cols].copy()
        view_df.columns = [
            "No", "ID Transaksi", "Tanggal", "Waktu", "Menu Item",
            "Kategori", "Harga", "Metode Pembayaran", "Status"
        ]

        col_configs = {
            "No": st.column_config.NumberColumn("No", width="small"),
            "ID Transaksi": st.column_config.TextColumn("ID Transaksi"),
            "Tanggal": st.column_config.TextColumn("Tanggal"),
            "Waktu": st.column_config.TextColumn("Waktu"),
            "Menu Item": st.column_config.TextColumn("Menu Item"),
            "Kategori": st.column_config.TextColumn("Kategori"),
            "Harga": st.column_config.TextColumn("Harga"),
            "Metode Pembayaran": st.column_config.TextColumn("Metode Pembayaran"),
            "Status": st.column_config.TextColumn("Status")
        }

        st.dataframe(
            view_df,
            column_config=col_configs,
            hide_index=True,
            width="stretch",
            height=min(560, 45 + len(view_df) * 35)
        )
