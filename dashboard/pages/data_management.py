"""
pages/data_management.py
========================
Halaman DATA MANAGEMENT - Crema Coffee Gandaria.
Menyediakan tata kelola operasional data transaksi penjualan:
1. Pengunggahan Berkas Transaksi Baru (File Uploader):
   Memungkinkan pengunggahan berkas ekspor POS YouTap (.xlsx / .csv) dan pembaruan warehouse (ETL).
2. Pratinjau Tabel Data & Audit Transaksi (Data Table Viewer):
   Menampilkan transaksi bersih hasil ETL dari skema warehouse PostgreSQL untuk verifikasi data kasir.
3. Fasilitas Unduh Berkas (Export CSV):
   Mengunduh data transaksi bersih untuk keperluan pelaporan atau analisis eksternal.
"""

from pathlib import Path
import streamlit as st
import pandas as pd

from utils.queries import get_data_date_range, get_export_transactions
from utils.filters import render_filters
from utils.ui import load_css, render_header
from etl_pipeline.pipeline import run_etl

load_css()
render_header(
    "Data Management",
    subtitle="Tata Kelola Operasional Data Transaksi & Audit Pratinjau Data Warehouse"
)

# --------------------------------------------------------------------------------------
# 1. FILTER SIDEBAR
# --------------------------------------------------------------------------------------
min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)


# --------------------------------------------------------------------------------------
# 2. PENGUNGGAHAN BERKAS & PEMBARUAN DATA WAREHOUSE (FILE UPLOADER & ETL)
# --------------------------------------------------------------------------------------
st.markdown("### Pengunggahan Berkas Transaksi Baru (POS YouTap)")
st.caption(
    "Fasilitas pembaruan database penjualan dengan mengunggah berkas rekapan transaksi baru "
    "berformat **.xlsx** atau **.csv** hasil ekspor sistem POS YouTap."
)

with st.container(border=True):
    uploaded_file = st.file_uploader(
        "Pilih berkas rekapan transaksi (.xlsx atau .csv):",
        type=["xlsx", "csv"],
        help="Format berkas harus sesuai dengan struktur standar ekspor POS YouTap."
    )

    if uploaded_file is not None:
        file_name = uploaded_file.name
        file_size_kb = uploaded_file.size / 1024
        st.caption(f"Berkas terpilih: **{file_name}** ({file_size_kb:.1f} KB)")

        try:
            if file_name.lower().endswith(".csv"):
                df_preview = pd.read_csv(uploaded_file)
            else:
                df_preview = pd.read_excel(uploaded_file)

            st.markdown("**Pratinjau 5 Baris Teratas:**")
            st.dataframe(df_preview.head(5), hide_index=True, use_container_width=True)

            col_btn, _ = st.columns([1.5, 3])
            with col_btn:
                if st.button("Proses & Muat ke Data Warehouse (Jalankan ETL)", type="primary"):
                    upload_dir = Path("data")
                    upload_dir.mkdir(exist_ok=True)
                    temp_path = upload_dir / f"uploaded_{file_name}"

                    uploaded_file.seek(0)
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    with st.spinner("Menjalankan pipeline ETL: Ekstraksi -> Transformasi -> Pemuatan..."):
                        hasil_etl = run_etl(temp_path)

                    if hasil_etl and hasil_etl.get("success", False):
                        st.success(
                            f"Proses ETL berhasil diselesaikan dalam {hasil_etl['total_waktu']:.2f} detik.\n\n"
                            f"Total Baris Fakta: {hasil_etl['fact_rows']:,} baris | "
                            f"Total Transaksi: {hasil_etl['distinct_orders']:,} pesanan | "
                            f"Total Omzet: Rp {hasil_etl['total_revenue']:,.0f} | "
                            f"Status Rekonsiliasi: {'Cocok Sempurna' if hasil_etl['reconciled'] else 'Perlu Pengecekan'}"
                        )
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        err_msg = hasil_etl.get("error", "Terjadi kesalahan proses") if hasil_etl else "ETL Gagal"
                        st.error(f"Gagal memproses data ETL: {err_msg}")

        except Exception as err:
            st.error(f"Gagal membaca berkas yang diunggah: {err}")

st.write("")


# --------------------------------------------------------------------------------------
# 3. PRATINJAU TABEL DATA & AUDIT TRANSAKSI (DATA TABLE VIEWER)
# --------------------------------------------------------------------------------------
st.markdown("### Pratinjau Tabel Data & Audit Transaksi (Data Warehouse)")
st.caption(
    "Menampilkan rekaman transaksi bersih yang tersimpan di dalam skema `warehouse` PostgreSQL "
    "untuk verifikasi kelengkapan dan audit pencatatan kasir."
)

df_tx = get_export_transactions(filters)

if len(df_tx) == 0:
    st.warning("Tidak ada data transaksi yang ditemukan pada kriteria filter aktif.")
else:
    # 4 Kartu Ringkasan Verifikasi Data
    total_revenue_audit = float(df_tx["revenue"].sum())
    total_orders_audit = int(df_tx["id_transaksi"].nunique())
    total_rows_audit = len(df_tx)
    total_items_audit = int(df_tx["qty"].sum())

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        with st.container(border=True):
            st.markdown('<div class="kpi-label">Total Baris Data</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{total_rows_audit:,}</div>', unsafe_allow_html=True)
            st.caption("Baris transaksi bersih")
    with k2:
        with st.container(border=True):
            st.markdown('<div class="kpi-label">Total Transaksi Unik</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{total_orders_audit:,}</div>', unsafe_allow_html=True)
            st.caption("Struk / nomor pesanan")
    with k3:
        with st.container(border=True):
            st.markdown('<div class="kpi-label">Total Item Terjual</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">{total_items_audit:,}</div>', unsafe_allow_html=True)
            st.caption("Porsi / kuantitas produk")
    with k4:
        with st.container(border=True):
            st.markdown('<div class="kpi-label">Total Omzet Terverifikasi</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="kpi-value">Rp {total_revenue_audit/1_000_000:,.1f} Jt</div>', unsafe_allow_html=True)
            st.caption(f"Rp {total_revenue_audit:,.0f}")

    st.write("")

    # Kotak Pencarian & Penyaring Cepat
    col_search, col_fcat, col_fpay = st.columns([2, 1, 1])
    with col_search:
        cari_teks = st.text_input(
            "Pencarian Transaksi (No. Transaksi atau Nama Menu):",
            placeholder="Ketik nomor transaksi atau nama menu...",
        )
    with col_fcat:
        available_cats = ["Semua Kategori"] + sorted(df_tx["kategori"].dropna().unique().tolist())
        selected_table_cat = st.selectbox("Saring Kategori:", options=available_cats)
    with col_fpay:
        available_pays = ["Semua Metode"] + sorted(df_tx["metode_pembayaran"].dropna().unique().tolist())
        selected_table_pay = st.selectbox("Saring Pembayaran:", options=available_pays)

    df_tampil = df_tx.copy()
    if cari_teks:
        mask_text = (
            df_tampil["id_transaksi"].astype(str).str.contains(cari_teks, case=False, na=False) |
            df_tampil["menu"].astype(str).str.contains(cari_teks, case=False, na=False)
        )
        df_tampil = df_tampil[mask_text]
    if selected_table_cat != "Semua Kategori":
        df_tampil = df_tampil[df_tampil["kategori"] == selected_table_cat]
    if selected_table_pay != "Semua Metode":
        df_tampil = df_tampil[df_tampil["metode_pembayaran"] == selected_table_pay]

    # Format Tampilan Kolom
    df_viewer = df_tampil.copy()
    df_viewer.columns = [
        "Tanggal", "Jam", "ID Transaksi", "Nama Menu", "Kategori",
        "Qty", "Harga Satuan", "Total Revenue", "Estimasi HPP", "Profit",
        "Metode Pembayaran", "Input Manual"
    ]

    df_viewer["Harga Satuan"] = df_viewer["Harga Satuan"].apply(lambda v: f"Rp {v:,.0f}")
    df_viewer["Total Revenue"] = df_viewer["Total Revenue"].apply(lambda v: f"Rp {v:,.0f}")
    df_viewer["Estimasi HPP"] = df_viewer["Estimasi HPP"].apply(lambda v: f"Rp {v:,.0f}")
    df_viewer["Profit"] = df_viewer["Profit"].apply(lambda v: f"Rp {v:,.0f}")
    df_viewer["Input Manual"] = df_viewer["Input Manual"].map({True: "Ya (Manual)", False: "Tidak (Katalog)"})

    st.caption(f"Menampilkan {len(df_viewer):,} dari total {total_rows_audit:,} baris transaksi.")
    st.dataframe(df_viewer, hide_index=True, use_container_width=True, height=380)

    # Tombol Unduh CSV
    period_str = f"{filters['start_date'].strftime('%Y%m%d')}_{filters['end_date'].strftime('%Y%m%d')}"
    csv_bytes = df_tampil.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Unduh Data Transaksi Bersih (Format CSV)",
        data=csv_bytes,
        file_name=f"crema_transaksi_clean_{period_str}.csv",
        mime="text/csv",
        help="Unduh data transaksi hasil saringan aktif dalam format CSV."
    )

st.write("")

# --------------------------------------------------------------------------------------
# 4. INFORMASI STRUKTUR BASIS DATA (STAR SCHEMA WAREHOUSE)
# --------------------------------------------------------------------------------------
with st.expander("Informasi Arsitektur Data Warehouse (Star Schema)", expanded=False):
    st.markdown(
        """
        Sistem menggunakan model **Kimball Star Schema** pada PostgreSQL yang terdiri dari:
        - **`fact_sales_transaction_item`**: Tabel fakta tingkat rincian (*grain*) per baris item pesanan.
        - **`dim_date`**: Dimensi tanggal (hari, bulan, tahun, hari kerja vs akhir pekan).
        - **`dim_time`**: Dimensi waktu (jam operasional transaksi).
        - **`dim_product`**: Dimensi produk menu (kategori resmi, harga katalog, dan estimasi HPP).
        - **`dim_payment`**: Dimensi metode pembayaran kasir.
        """
    )
