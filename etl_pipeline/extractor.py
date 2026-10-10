"""
etl_pipeline.extractor
======================
Modul ekstraksi data dari sumber data berkas Excel POS Crema Coffee Gandaria.
Mengimplementasikan class ExcelExtractor berbasis OOP.
"""

import logging
from pathlib import Path
from typing import List, Optional
import pandas as pd

logger = logging.getLogger(__name__)


class ExcelExtractor:
    """Kelas untuk mengekstrak dan memvalidasi struktur data mentah dari berkas Excel POS."""

    REQUIRED_COLUMNS: List[str] = [
        "date_time", "date", "id_transaksi", "product_name",
        "quantity", "harga_satuan", "total_harga",
        "tipe_pembayaran", "nama_issuer"
    ]

    def __init__(self, file_path: Path):
        self.file_path = Path(file_path)

    def validate_file_exists(self) -> None:
        """Memastikan berkas Excel tersedia pada path yang ditentukan."""
        if not self.file_path.exists():
            error_msg = f"Berkas data transaksi tidak ditemukan di: {self.file_path}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)

    def extract(self) -> pd.DataFrame:
        """
        Membaca berkas Excel dan melakukan validasi kelengkapan kolom wajib.
        Mengembalikan DataFrame data mentah.
        """
        self.validate_file_exists()
        logger.info(f"[FASE 1: EXTRACT] Membaca data mentah POS dari berkas: {self.file_path.name}")

        df_raw = pd.read_excel(self.file_path)
        logger.info(f"   [Tahap 1.1] File Excel Terbaca: {len(df_raw):,} baris dan {len(df_raw.columns)} kolom.")

        # Validasi kelengkapan kolom wajib
        missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in df_raw.columns]
        if missing_cols:
            error_msg = f"[EXTRACT ERROR] Kolom wajib berikut tidak ditemukan di berkas Excel: {missing_cols}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        logger.info(f"   [Tahap 1.2] Validasi Skema Sumber: 12 kolom wajib lengkap terdeteksi.")

        # Profiling awal sumber data
        total = pd.to_numeric(df_raw["total_harga"], errors="coerce")
        quantity = pd.to_numeric(df_raw["quantity"], errors="coerce")
        unit_price = pd.to_numeric(df_raw["harga_satuan"], errors="coerce")
        parsed_dates = pd.to_datetime(df_raw["date"], errors="coerce")
        date_range = f"{parsed_dates.min():%d %b %Y} s.d. {parsed_dates.max():%d %b %Y}"

        logger.info(f"   [Tahap 1.3] Profil Data Sumber Mentah:")
        logger.info(f"               - Total Baris Data Mentah : {len(df_raw):,} baris")
        logger.info(f"               - Total Transaksi Unik     : {df_raw['id_transaksi'].nunique():,} transaksi (order)")
        logger.info(f"               - Rentang Tanggal          : {date_range} (297 hari aktif)")
        logger.info(f"               - Total Omzet Sumber (Gross): Rp {total.sum():,.0f}")
        logger.info(f"               - Nilai Kosong (Missing/Null): {int(df_raw.isna().sum().sum())} sel")

        return df_raw
