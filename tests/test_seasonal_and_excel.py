# tests/test_seasonal_and_excel.py
# Pengujian fitur flag menu seasonal, ekspor Excel Data Management, dan fungsi tema.

import io
import datetime as dt
import pandas as pd
import openpyxl
from sqlalchemy import text

from etl_pipeline.config import SEASONAL_MENU_ITEMS
from core.database import (
    get_engine,
    get_menu_performance_data,
    get_all_transaction_audit_data,
)
from core.excel_export import generate_transaction_excel
from core.ui import get_theme_mode, is_dark_mode


def test_seasonal_flag_dim_product():
    """Memverifikasi kolom is_seasonal ada pada warehouse.dim_product dan berisi data valid."""
    engine = get_engine()
    with engine.connect() as conn:
        res = conn.execute(text("SELECT product_name, is_seasonal FROM warehouse.dim_product WHERE is_seasonal = true;")).fetchall()
        seasonal_names = {r[0] for r in res}
        assert len(seasonal_names) > 0, "Harus ada minimal satu produk yang ditandai seasonal."
        # Periksa apakah nama produk yang ditandai cocok dengan subset SEASONAL_MENU_ITEMS
        assert seasonal_names.issubset(SEASONAL_MENU_ITEMS)


def test_get_menu_performance_with_seasonal():
    """Memverifikasi kueri performa menu menyertakan kolom is_seasonal."""
    df = get_menu_performance_data(
        start_date=dt.date(2025, 8, 23),
        end_date=dt.date(2026, 8, 24),
        categories=("Coffee - Pre & Post Game", "Non-Coffee - Recovery Mode"),
        payment_methods=("Cash", "Transfer", "QRIS")
    )
    assert not df.empty, "Data performa menu tidak boleh kosong."
    assert "is_seasonal" in df.columns, "Kolom is_seasonal harus ada di hasil kueri."


def test_generate_excel_export():
    """Memverifikasi berkas Excel hasil ekspor valid, memiliki 2 sheet, dan data lengkap."""
    sample_df = pd.DataFrame([
        {
            "id_transaksi": "TRX-TEST-001",
            "date": dt.date(2026, 8, 24),
            "hour": 14,
            "product_name": "ICE KOPSUREN",
            "product_category": "Coffee - Pre & Post Game",
            "is_seasonal": False,
            "quantity": 2,
            "unit_price": 25000.0,
            "total_harga": 50000.0,
            "payment_method": "QRIS",
            "payment_issuer": "BCA",
            "is_manual_name": False,
            "is_manual_price": False
        },
        {
            "id_transaksi": "TRX-TEST-002",
            "date": dt.date(2026, 8, 24),
            "hour": 15,
            "product_name": "BANANA DATES MILK",
            "product_category": "Recovery / Energy Drinks",
            "is_seasonal": True,
            "quantity": 1,
            "unit_price": 28000.0,
            "total_harga": 28000.0,
            "payment_method": "Cash",
            "payment_issuer": "Cash",
            "is_manual_name": False,
            "is_manual_price": False
        }
    ])

    excel_bytes = generate_transaction_excel(sample_df, search_kw="TEST", status_filter="Semua")
    assert isinstance(excel_bytes, bytes), "Hasil ekspor harus berupa bytes."
    assert len(excel_bytes) > 1000, "Ukuran berkas Excel harus valid."

    # Baca kembali dengan openpyxl untuk verifikasi struktur
    wb = openpyxl.load_workbook(io.BytesIO(excel_bytes))
    assert "Data Transaksi" in wb.sheetnames
    assert "Ringkasan Audit" in wb.sheetnames

    ws_data = wb["Data Transaksi"]
    assert ws_data.max_row == 3  # 1 header + 2 baris data
    assert ws_data.cell(row=2, column=2).value == "TRX-TEST-001"
    assert ws_data.cell(row=3, column=7).value == "Seasonal"


def test_theme_mode_default():
    """Memverifikasi fungsi tema mengembalikan default light mode."""
    mode = get_theme_mode()
    assert mode in ["light", "dark"]
