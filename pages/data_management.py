# pages/data_management.py
# Halaman Data Management: Unggah berkas POS YouTap, pipeline ETL, pratinjau 3 hasil analisis, dan ekspor Excel 3 sheet.

import pandas as pd
import streamlit as st

import config
from basket_analysis import mine_association_rules
from database import (
    get_date_bounds,
    get_latest_upload_info,
    get_all_transaction_audit_data,
    get_menu_performance_data,
    get_raw_market_basket_transactions
)
from etl import validate_file, compute_file_hash, execute_incremental_etl
from excel_export import generate_three_sheet_excel
from menu_engineering import calculate_menu_engineering_matrix
from metrics import format_integer, format_rupiah, format_date_id
from ui import inject_custom_css, render_executive_header, render_theme_toggle, is_dark_mode

inject_custom_css()
dark = is_dark_mode()

# Header halaman eksekutif
render_executive_header(
    title="Data Management",
    subtitle="Pembaruan data transaksi POS YouTap, pipeline ETL otomatis, dan ekspor laporan analisis",
    meta_pills=None
)

# Kontrol tema di sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-filter-box"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-filter-title">Pengaturan Sistem</div>', unsafe_allow_html=True)
    st.caption("Pusat kendali tema dan audit data warehouse.")
    st.markdown('<div style="border-top:1px solid var(--sidebar-border); margin:14px 0 10px 0;"></div>', unsafe_allow_html=True)
    render_theme_toggle("data_management")

# Inisialisasi session state untuk pelacakan upload
if "processed_file_hashes" not in st.session_state:
    st.session_state["processed_file_hashes"] = set()

if "last_upload_summary" not in st.session_state:
    st.session_state["last_upload_summary"] = None

# 1. Bagian Unggah Berkas POS YouTap dan Pipeline ETL
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Unggah Data Transaksi Penjualan (POS YouTap)</div>', unsafe_allow_html=True)
    st.caption("Pembaruan data warehouse otomatis menggunakan berkas rekapan sistem POS YouTap.")

    col_upload, col_guide = st.columns([2.5, 1.5])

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
                        summary_res = execute_incremental_etl(
                            df_raw=df_raw,
                            file_name=uploaded_file.name,
                            file_size=uploaded_file.size,
                            file_hash=f_hash
                        )
                        st.session_state["processed_file_hashes"].add(f_hash)
                        st.session_state["last_upload_summary"] = summary_res
                        st.cache_data.clear()

    with col_guide:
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

# Tampilkan ringkasan hasil ETL jika baru saja memproses file
upload_summary = st.session_state["last_upload_summary"]
if upload_summary is not None:
    with st.container(border=True):
        st.success("Proses ETL Berhasil Diselesaikan.")
        s1, s2, s3, s4, s5 = st.columns(5)
        with s1:
            st.metric("Baris Dibaca", format_integer(upload_summary["rows_read"]))
        with s2:
            st.metric("Baris Baru Dimuat", format_integer(upload_summary["rows_loaded"]))
        with s3:
            st.metric("Duplikat Dilewati", format_integer(upload_summary["rows_duplicate"]))
        with s4:
            st.metric("Input Manual", format_integer(upload_summary["manual_names"]))
        with s5:
            st.metric("Harga Dikoreksi", format_integer(upload_summary["manual_prices"]))
        st.caption(f"Waktu eksekusi: {upload_summary['elapsed_seconds']:.2f} detik.")

st.write("")

# 2. Pratinjau Tiga Hasil Pengolahan Data & Satu Tombol Ekspor Excel
with st.container(border=True):
    st.markdown('<div class="section-title" style="margin-top:0;">Pratinjau Hasil Pengolahan & Ekspor Data</div>', unsafe_allow_html=True)
    st.caption("Pratinjau tiga output analisis utama skripsi dan tombol unduh laporan Excel gabungan dengan 3 worksheet.")

    # Mengambil rentang tanggal aktif dari database
    min_date, max_date = get_date_bounds()

    # 1. Ambil Data ETL (Transaksi Warehouse)
    raw_tx_df = get_all_transaction_audit_data()
    
    # 2. Ambil Data Hasil MEM (Kasavana & Smith)
    raw_menu_df = get_menu_performance_data(start_date=min_date, end_date=max_date)
    mem_matrix = calculate_menu_engineering_matrix(raw_menu_df) if not raw_menu_df.empty else {"df": pd.DataFrame()}
    df_mem_res = mem_matrix["df"]

    # 3. Ambil Data Hasil MBA (Apriori Rules)
    mba_tx_df = get_raw_market_basket_transactions(start_date=min_date, end_date=max_date)
    rules_df, _, _ = mine_association_rules(
        transactions_df=mba_tx_df,
        min_pair_count=config.APRIORI_MIN_PAIR_COUNT,
        min_support=config.APRIORI_MIN_SUPPORT,
        min_confidence=config.APRIORI_MIN_CONFIDENCE,
        min_lift=config.APRIORI_MIN_LIFT,
        filter_active_scope="Semua Menu Aktif (Resmi + Add-on)"
    )

    # Format DataFrame untuk ekspor dan pratinjau yang rapi
    # A. Format Data ETL
    export_etl = pd.DataFrame()
    if not raw_tx_df.empty:
        export_etl["No"] = range(1, len(raw_tx_df) + 1)
        export_etl["ID Transaksi"] = raw_tx_df.get("id_transaksi", "").astype(str)
        export_etl["Tanggal"] = raw_tx_df.get("date", "").astype(str)
        export_etl["Waktu"] = raw_tx_df.get("hour", 0).apply(lambda h: f"{int(h):02d}.00" if pd.notna(h) else "-")
        export_etl["Nama Menu"] = raw_tx_df.get("product_name", "").astype(str)
        export_etl["Kategori Menu"] = raw_tx_df.get("product_category", "").astype(str)
        export_etl["Status Seasonal"] = raw_tx_df.get("is_seasonal", False).apply(lambda s: "Seasonal" if bool(s) else "Reguler")
        export_etl["Kuantitas"] = raw_tx_df.get("quantity", 1).astype(int)
        export_etl["Harga Satuan (Rp)"] = raw_tx_df.get("unit_price", 0).fillna(0).round(0).astype(int)
        export_etl["Total Harga (Rp)"] = raw_tx_df.get("total_harga", 0).fillna(0).round(0).astype(int)
        export_etl["Metode Pembayaran"] = raw_tx_df.get("payment_method", "-")
        export_etl["Penerbit / Bank"] = raw_tx_df.get("payment_issuer", "-")

    # B. Format Hasil MEM
    export_mem = pd.DataFrame()
    if not df_mem_res.empty:
        export_mem["No"] = range(1, len(df_mem_res) + 1)
        export_mem["Nama Menu"] = df_mem_res["product_name"]
        export_mem["Kategori"] = df_mem_res["product_category"]
        export_mem["Kuantitas Terjual"] = df_mem_res["total_sold"]
        export_mem["Total Pendapatan (Rp)"] = df_mem_res["revenue"].round(0).astype(int)
        export_mem["Margin per Unit (Rp)"] = df_mem_res["unit_margin"].round(0).astype(int)
        export_mem["Popularitas / Menu Mix (%)"] = df_mem_res["menu_mix_pct"].round(2)
        export_mem["Kuadran"] = df_mem_res["quadrant"]

    # C. Format Hasil MBA
    export_mba = pd.DataFrame()
    if not rules_df.empty:
        export_mba["No"] = range(1, len(rules_df) + 1)
        export_mba["Item Pembelian (Antecedent)"] = rules_df["antecedent"]
        export_mba["Item Rekomendasi (Consequent)"] = rules_df["consequent"]
        export_mba["Jumlah Pasangan (k)"] = rules_df["pair_count"]
        export_mba["Support (%)"] = (rules_df["support"] * 100).round(2)
        export_mba["Confidence (%)"] = (rules_df["confidence"] * 100).round(2)
        export_mba["Lift Ratio"] = rules_df["lift"].round(2)

    # 1 Tombol Utama Ekspor Excel 3 Sheet
    col_exp_info, col_exp_btn = st.columns([3, 1.5])
    with col_exp_info:
        st.markdown(
            f'<div style="font-size:13.5px; color:var(--text-muted); padding-top:8px;">'
            f'Ekspor lengkap 3 worksheet: <b>Data ETL</b> ({len(export_etl)} baris), '
            f'<b>Hasil MEM</b> ({len(export_mem)} menu), dan <b>Hasil MBA</b> ({len(export_mba)} aturan).'
            f'</div>',
            unsafe_allow_html=True
        )
    with col_exp_btn:
        excel_bytes = generate_three_sheet_excel(export_etl, export_mem, export_mba)
        st.download_button(
            label="Unduh Excel 3 Sheet (.xlsx)",
            data=excel_bytes,
            file_name="laporan_analisis_crema_coffee.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            icon=":material/download:",
            type="primary",
            use_container_width=True,
            help="Unduh berkas Excel lengkap berisi worksheet Data ETL, Hasil MEM, dan Hasil MBA."
        )

    st.write("")

    # Tiga Tabs Pratinjau Data Sesuai Ketentuan
    tab_etl, tab_mem, tab_mba = st.tabs(["1. Data ETL", "2. Hasil MEM", "3. Hasil MBA"])

    with tab_etl:
        st.caption("Pratinjau data transaksi penjualan bersih hasil pipeline ETL dari database warehouse.")
        if export_etl.empty:
            st.info("Data transaksi ETL belum tersedia.")
        else:
            st.dataframe(export_etl.head(100), width="stretch", hide_index=True)
            st.caption(f"Menampilkan pratinjau 100 dari total **{len(export_etl):,d}** baris data transaksi ETL.")

    with tab_mem:
        st.caption("Pratinjau hasil klasifikasi kuadran Menu Engineering Matrix (Kasavana & Smith).")
        if export_mem.empty:
            st.info("Hasil analisis MEM belum tersedia.")
        else:
            st.dataframe(export_mem, width="stretch", hide_index=True)
            st.caption(f"Menampilkan **{len(export_mem)}** menu yang telah diklasifikasikan ke dalam 4 kuadran.")

    with tab_mba:
        st.caption("Pratinjau aturan asosiasi algoritma Apriori (Market Basket Analysis).")
        if export_mba.empty:
            st.info("Hasil analisis MBA belum tersedia.")
        else:
            st.dataframe(export_mba, width="stretch", hide_index=True)
            st.caption(f"Menampilkan **{len(export_mba)}** aturan asosiasi yang memenuhi kriteria pengujian.")
