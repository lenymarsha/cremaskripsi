import hashlib
import logging
from pathlib import Path
from typing import Tuple, Optional
import pandas as pd

from etl_pipeline.config import (
    DATA_FILE,
    MAX_UPLOAD_SIZE_BYTES,
    REQUIRED_POS_COLUMNS
)

logger = logging.getLogger(__name__)

# Menggunakan daftar kolom wajib POS YouTap dari file konfigurasi terpusat
REQUIRED_COLUMNS = REQUIRED_POS_COLUMNS


def extract_excel_data(file_path=DATA_FILE):
    """
    Fungsi Utama Ekstraksi Berkas Transaksi Lokal:
    Membaca berkas Excel mentah dari komputer lokal (data/merchant_transaction.xlsx),
    memvalidasi format dan kelengkapan 9 kolom POS wajib, lalu mengembalikan tabel data mentah.
    """
    lokasi_berkas = Path(file_path)

    # Memastikan berkas fisik benar-benar ada di komputer
    if not lokasi_berkas.exists():
        from etl_pipeline.config import BASE_DIR
        lokasi_berkas = BASE_DIR / file_path
        if not lokasi_berkas.exists():
            pesan_error = f"File transaksi tidak ditemukan di: {lokasi_berkas}"
            logger.error(pesan_error)
            raise FileNotFoundError(pesan_error)

    logger.info(f"[EXTRACT] Membaca berkas: {lokasi_berkas.name}")
    
    # 1. Membaca berkas mentah sesuai ekstensinya (.csv atau .xlsx)
    if str(lokasi_berkas).lower().endswith(".csv"):
        tabel_mentah = pd.read_csv(lokasi_berkas)
    else:
        tabel_mentah = pd.read_excel(lokasi_berkas)
    logger.info(f"Data terbaca: {len(tabel_mentah):,} baris dan {len(tabel_mentah.columns)} kolom.")

    # 2. Memeriksa kelengkapan 9 kolom wajib kasir POS
    kolom_hilang = [kolom for kolom in REQUIRED_COLUMNS if kolom not in tabel_mentah.columns]
    if kolom_hilang:
        pesan_error = f"Kolom wajib tidak ditemukan di Excel: {kolom_hilang}"
        logger.error(pesan_error)
        raise ValueError(pesan_error)

    # 3. Menghitung ringkasan profil data mentah untuk log audit
    total_omzet = pd.to_numeric(tabel_mentah["total_harga"], errors="coerce").sum()
    tanggal_parsed = pd.to_datetime(tabel_mentah["date"], errors="coerce")
    rentang_tanggal = f"{tanggal_parsed.min():%d %b %Y} s.d. {tanggal_parsed.max():%d %b %Y}"
    jumlah_null = int(tabel_mentah.isna().sum().sum())

    logger.info("Profil data mentah:")
    logger.info(f"- Total baris     : {len(tabel_mentah):,} baris")
    logger.info(f"- Total transaksi : {tabel_mentah['id_transaksi'].nunique():,} order")
    logger.info(f"- Rentang tanggal : {rentang_tanggal}")
    logger.info(f"- Total omzet     : Rp {total_omzet:,.0f}")
    logger.info(f"- Missing values  : {jumlah_null} sel")

    return tabel_mentah

def validate_file(uploaded_file) -> Tuple[bool, str, Optional[pd.DataFrame]]:
    """
    Tahap Ekstraksi Berkas Unggahan:
    Memvalidasi ekstensi berkas, batas ukuran 10 MB, dan kelengkapan kolom standar POS YouTap
    langsung dari memori RAM (io.BytesIO) tanpa menyimpan file sementara ke harddisk.
    """
    nama_berkas = uploaded_file.name.lower()

    # 1. Validasi Ekstensi Berkas (.csv atau .xlsx)
    if not (nama_berkas.endswith(".csv") or nama_berkas.endswith(".xlsx")):
        return False, "Ekstensi berkas tidak didukung. Harap unggah berkas berformat .csv atau .xlsx.", None

    # 2. Validasi Batas Ukuran Berkas (Maksimal 10 MB)
    uploaded_file.seek(0, 2)
    ukuran_berkas = uploaded_file.tell()
    uploaded_file.seek(0)

    if ukuran_berkas > MAX_UPLOAD_SIZE_BYTES:
        return False, f"Ukuran berkas ({ukuran_berkas / (1024*1024):.1f} MB) melebihi batas maksimum 10 MB.", None

    # 3. Baca Data ke Memori RAM
    try:
        if nama_berkas.endswith(".csv"):
            tabel_mentah = pd.read_csv(uploaded_file)
        else:
            tabel_mentah = pd.read_excel(uploaded_file)
    except Exception as err:
        return False, f"Gagal membaca isi berkas: {err}", None

    # 4. Validasi dan Penyesuaian Header Kolom Bahasa Indonesia jika diperlukan
    pemetaan_kolom_pos = {
        "Waktu Transaksi": "date_time",
        "ID Transaksi": "id_transaksi",
        "Nama Produk": "product_name",
        "Harga Satuan": "harga_satuan",
        "Jumlah Terjual": "quantity",
        "Total Penjualan": "total_harga",
        "Metode Pembayaran": "tipe_pembayaran",
        "Nama Issuer": "nama_issuer"
    }
    for id_kol, en_kol in pemetaan_kolom_pos.items():
        if id_kol in tabel_mentah.columns and en_kol not in tabel_mentah.columns:
            tabel_mentah.rename(columns={id_kol: en_kol}, inplace=True)
            
    if "date" not in tabel_mentah.columns and "date_time" in tabel_mentah.columns:
        tabel_mentah["date"] = pd.to_datetime(tabel_mentah["date_time"]).dt.date

    kolom_kurang = [kolom for kolom in REQUIRED_POS_COLUMNS if kolom not in tabel_mentah.columns]
    if kolom_kurang:
        daftar_kolom_kurang = ", ".join(kolom_kurang)
        return False, f"Format tidak valid. Kolom berikut tidak ditemukan pada berkas: {daftar_kolom_kurang}.", None

    return True, "", tabel_mentah


def compute_file_hash(uploaded_file) -> str:
    """
    Menghitung nilai hash SHA-256 berkas untuk mencegah proses ganda pada sesi yang sama.
    """
    uploaded_file.seek(0)
    byte_berkas = uploaded_file.read()
    uploaded_file.seek(0)
    return hashlib.sha256(byte_berkas).hexdigest()

