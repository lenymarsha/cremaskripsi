# tests/test_etl_upload.py
# Uji pipeline ETL pengunggahan berkas POS YouTap dengan 5 skenario berkas uji wajib.

import io
import os
import pytest
import pandas as pd
from sqlalchemy import text
try:
    from etl_pipeline import validate_file, compute_file_hash, execute_incremental_etl
    from etl_pipeline.database import get_engine
except ImportError:
    from etl import validate_file, compute_file_hash, execute_incremental_etl
    from database import get_engine


class MockUploadedFile:
    """Mock berkas unggahan Streamlit untuk pengujian fungsionalitas ETL."""
    def __init__(self, name: str, data_bytes: bytes):
        self.name = name
        self._buffer = io.BytesIO(data_bytes)
        self.size = len(data_bytes)

    def read(self, *args):
        return self._buffer.read(*args)

    def seek(self, offset, whence=0):
        return self._buffer.seek(offset, whence)

    def tell(self):
        return self._buffer.tell()


@pytest.fixture
def valid_csv_bytes():
    """Membuat data CSV valid tiruan dengan format standar YouTap."""
    csv_text = """id_transaksi,date_time,date,product_name,quantity,harga_satuan,total_harga,tipe_pembayaran,nama_issuer,account_id,merchant_id,merch_name
TEST_ORD_001,2026-08-24 10:00:00,2026-08-24,AMERICANO,2,20000,40000,QRIS,BCA,123,456,Crema Coffee Gandaria
TEST_ORD_002,2026-08-24 11:30:00,2026-08-24,CHEESE TOAST,1,28000,28000,Cash,Tunai,123,456,Crema Coffee Gandaria
"""
    return csv_text.encode("utf-8")


def test_upload_1_valid_file(valid_csv_bytes):
    """File Uji 1: Berkas valid standar POS YouTap."""
    mock_file = MockUploadedFile("laporan_valid.csv", valid_csv_bytes)
    is_valid, err_msg, df = validate_file(mock_file)
    assert is_valid is True
    assert err_msg == ""
    assert len(df) == 2


def test_upload_2_missing_columns():
    """File Uji 2: Berkas dengan kolom penting yang hilang."""
    invalid_csv = "id_transaksi,date,product_name\nORD1,2026-08-25,AMERICANO\n".encode("utf-8")
    mock_file = MockUploadedFile("kolom_kurang.csv", invalid_csv)
    is_valid, err_msg, df = validate_file(mock_file)
    assert is_valid is False
    assert "Kolom berikut tidak ditemukan" in err_msg
    assert "quantity" in err_msg or "harga_satuan" in err_msg


def test_upload_3_invalid_extension():
    """File Uji 3: Ekstensi yang tidak didukung (.pdf)."""
    pdf_bytes = b"%PDF-1.4 dummy pdf content"
    mock_file = MockUploadedFile("dokumen.pdf", pdf_bytes)
    is_valid, err_msg, df = validate_file(mock_file)
    assert is_valid is False
    assert "Ekstensi berkas tidak didukung" in err_msg


def test_upload_4_oversized_file():
    """File Uji 4: Ukuran berkas melebihi batas maksimum 10 MB."""
    # 11 MB dummy bytes
    big_bytes = b"0" * (11 * 1024 * 1024)
    mock_file = MockUploadedFile("file_raksasa.csv", big_bytes)
    is_valid, err_msg, df = validate_file(mock_file)
    assert is_valid is False
    assert "melebihi batas maksimum 10 MB" in err_msg


def test_upload_5_duplicate_upload_no_data_growth(valid_csv_bytes):
    """File Uji 5: File yang sama diunggah dua kali, data tidak boleh bertambah (idempotent)."""
    engine = get_engine()
    mock_file = MockUploadedFile("batch_uji_duplikat.csv", valid_csv_bytes)

    is_valid, _, df_raw = validate_file(mock_file)
    assert is_valid is True

    f_hash = compute_file_hash(mock_file)

    with engine.connect() as conn:
        initial_count = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item;")).scalar() or 0

    # Unggahan Pertama
    res1 = execute_incremental_etl(df_raw, "batch_uji_duplikat.csv", mock_file.size, f_hash)
    assert res1["success"] is True

    with engine.connect() as conn:
        count_after_first = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item;")).scalar() or 0

    # Unggahan Kedua (File yang sama persis)
    res2 = execute_incremental_etl(df_raw, "batch_uji_duplikat.csv", mock_file.size, f_hash)
    assert res2["success"] is True
    assert res2["rows_duplicate"] == res1["rows_read"]
    assert res2["rows_loaded"] == 0

    with engine.connect() as conn:
        count_after_second = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item;")).scalar() or 0

    assert count_after_first == count_after_second, (
        f"Data bertambah saat unggah ulang! Awal: {count_after_first}, Sesudah: {count_after_second}"
    )

    # Bersihkan data uji setelah pengujian selesai
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM warehouse.fact_sales_transaction_item WHERE id_transaksi LIKE 'TEST_ORD_%';"))
        conn.execute(text("DELETE FROM warehouse.upload_log WHERE file_name = 'batch_uji_duplikat.csv';"))
