import logging
from pathlib import Path
import pandas as pd
from etl_pipeline.config import DATA_FILE

logger = logging.getLogger(__name__)

# Kolom wajib yang harus ada di file Excel POS
REQUIRED_COLUMNS = [
    "date_time", "date", "id_transaksi", "product_name",
    "quantity", "harga_satuan", "total_harga",
    "tipe_pembayaran", "nama_issuer"
]


def extract_excel_data(file_path=DATA_FILE):
    path_file = Path(file_path)

    if not path_file.exists():
        pesan_error = f"File transaksi tidak ditemukan di: {path_file}"
        logger.error(pesan_error)
        raise FileNotFoundError(pesan_error)

    logger.info(f"[EXTRACT] Membaca file: {path_file.name}")
    if str(path_file).lower().endswith(".csv"):
        df_raw = pd.read_csv(path_file)
    else:
        df_raw = pd.read_excel(path_file)
    logger.info(f"Data terbaca: {len(df_raw):,} baris dan {len(df_raw.columns)} kolom.")

    # Cek apakah ada kolom wajib yang kurang
    kolom_kurang = [col for col in REQUIRED_COLUMNS if col not in df_raw.columns]
    if kolom_kurang:
        pesan_error = f"Kolom wajib tidak ditemukan di Excel: {kolom_kurang}"
        logger.error(pesan_error)
        raise ValueError(pesan_error)

    # Ringkasan data mentah
    total_omzet = pd.to_numeric(df_raw["total_harga"], errors="coerce").sum()
    tanggal_parsed = pd.to_datetime(df_raw["date"], errors="coerce")
    rentang_tanggal = f"{tanggal_parsed.min():%d %b %Y} s.d. {tanggal_parsed.max():%d %b %Y}"
    jumlah_null = int(df_raw.isna().sum().sum())

    logger.info(f"Profil data mentah:")
    logger.info(f"- Total baris     : {len(df_raw):,} baris")
    logger.info(f"- Total transaksi : {df_raw['id_transaksi'].nunique():,} order")
    logger.info(f"- Rentang tanggal : {rentang_tanggal}")
    logger.info(f"- Total omzet     : Rp {total_omzet:,.0f}")
    logger.info(f"- Missing values  : {jumlah_null} sel")

    return df_raw


class ExcelExtractor:
    def __init__(self, file_path=DATA_FILE):
        self.file_path = file_path

    def extract(self):
        return extract_excel_data(self.file_path)
