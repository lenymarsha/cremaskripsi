"""
etl_pipeline.loader
===================
Modul pemuatan data ke PostgreSQL (Raw, Staging, dan Kimball Star Schema Warehouse).
Mengimplementasikan class WarehouseLoader berbasis OOP dengan strategi Full Load (Atomic Truncate & Append)
dan Audit Integritas Relasional.
"""

import logging
from typing import Dict, Any
import pandas as pd
from sqlalchemy import text
from etl_pipeline.database import DatabaseManager

logger = logging.getLogger(__name__)


class WarehouseLoader:
    """
    Kelas untuk memuat data ke basis data PostgreSQL pada layer raw, staging, dan warehouse.
    Menerapkan transaksi atomik dan validasi integritas relasional paska-load.
    """

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def load_raw(self, df_raw: pd.DataFrame) -> None:
        """Memuat data mentah dari Excel ke skema raw.sales_transaction sebagai arsip."""
        logger.info(f"   [Tahap 1.4] Penyimpanan Arsip Raw Layer (raw.sales_transaction):")
        with self.db.engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE raw.sales_transaction RESTART IDENTITY;"))
            df_raw.to_sql(
                "sales_transaction",
                con=conn,
                schema="raw",
                if_exists="append",
                index=False,
                chunksize=1000
            )
        logger.info(f"               -> Berhasil memuat {len(df_raw):,} baris mentah ke PostgreSQL sebagai backup data asli.")

    def load_staging(self, df_staging: pd.DataFrame) -> None:
        """Memuat data hasil pembersihan ke skema staging.sales_transaction_clean."""
        logger.info(f"   [Tahap 3.1] Pemuatan Staging Layer (staging.sales_transaction_clean):")
        with self.db.engine.begin() as conn:
            conn.execute(text("TRUNCATE TABLE staging.sales_transaction_clean RESTART IDENTITY;"))
            df_staging.to_sql(
                "sales_transaction_clean",
                con=conn,
                schema="staging",
                if_exists="append",
                index=False,
                chunksize=1000
            )
        logger.info(f"               -> Berhasil memuat {len(df_staging):,} baris bersih siap transformasi.")

    def load_warehouse(
        self,
        dim_date: pd.DataFrame,
        dim_time: pd.DataFrame,
        dim_product: pd.DataFrame,
        dim_payment: pd.DataFrame,
        fact_sales: pd.DataFrame
    ) -> None:
        """
        Memuat seluruh tabel dimensi dan tabel fakta ke skema warehouse dalam satu transaksi atomik.
        Urutan eksekusi:
        1. Truncate tabel lama secara CASCADE.
        2. Insert 4 tabel dimensi (dim_date, dim_time, dim_product, dim_payment).
        3. Insert 1 tabel fakta (fact_sales_transaction_item).
        """
        logger.info("[FASE 3: LOAD] Memulai pemuatan data ke Star Schema (Data Warehouse Layer)...")

        with self.db.engine.begin() as conn:
            # 1. Bersihkan tabel lama
            conn.execute(text("TRUNCATE TABLE warehouse.fact_sales_transaction_item RESTART IDENTITY CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_date RESTART IDENTITY CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_time RESTART IDENTITY CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_product RESTART IDENTITY CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_payment RESTART IDENTITY CASCADE;"))

            # 2. Muat tabel dimensi
            logger.info("   [Tahap 3.2] Memuat 4 Tabel Dimensi:")
            dim_date.to_sql("dim_date", con=conn, schema="warehouse", if_exists="append", index=False)
            logger.info(f"               -> warehouse.dim_date   : {len(dim_date):,} baris [Sumbu Kalender Tanggal]")

            dim_time.to_sql("dim_time", con=conn, schema="warehouse", if_exists="append", index=False)
            logger.info(f"               -> warehouse.dim_time   : {len(dim_time):,} baris [Sumbu Jam & Sesi Operasional]")

            dim_product.to_sql("dim_product", con=conn, schema="warehouse", if_exists="append", index=False)
            logger.info(f"               -> warehouse.dim_product: {len(dim_product):,} baris [Master Menu, HPP, & Margin]")

            dim_payment.to_sql("dim_payment", con=conn, schema="warehouse", if_exists="append", index=False)
            logger.info(f"               -> warehouse.dim_payment: {len(dim_payment):,} baris [Metode & Kategori Pembayaran]")

            # 3. Muat tabel fakta
            logger.info("   [Tahap 3.3] Memuat Tabel Fakta Transaksi Penjualan:")
            fact_sales.to_sql(
                "fact_sales_transaction_item",
                con=conn,
                schema="warehouse",
                if_exists="append",
                index=False,
                chunksize=2000
            )
            logger.info(f"               -> warehouse.fact_sales_transaction_item: {len(fact_sales):,} baris transaksi item.")

        logger.info("   [Tahap 3.4] Pemuatan Berhasil: Seluruh tabel dimensi dan fakta telah aktif dan terindeks di PostgreSQL.")

    def audit_integrity(self) -> Dict[str, Any]:
        """
        Pengecekan mandiri integritas paska-load langsung ke PostgreSQL.
        Memverifikasi bahwa tidak ada data atau nominal uang yang hilang antarlayer.
        """
        with self.db.engine.connect() as conn:
            n_fact = conn.execute(text(
                "SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item"
            )).scalar() or 0

            orphan_product = conn.execute(text(
                "SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE product_id IS NULL"
            )).scalar() or 0

            orphan_payment = conn.execute(text(
                "SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE payment_id IS NULL"
            )).scalar() or 0

            orphan_date = conn.execute(text(
                "SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE date_id IS NULL"
            )).scalar() or 0

            total_revenue = conn.execute(text(
                "SELECT SUM(total_harga) FROM warehouse.fact_sales_transaction_item"
            )).scalar() or 0

            total_orders = conn.execute(text(
                "SELECT COUNT(DISTINCT id_transaksi) FROM warehouse.fact_sales_transaction_item"
            )).scalar() or 0

            total_items = conn.execute(text(
                "SELECT SUM(quantity) FROM warehouse.fact_sales_transaction_item"
            )).scalar() or 0

            raw_rows = conn.execute(text("SELECT COUNT(*) FROM raw.sales_transaction")).scalar() or 0
            staging_rows = conn.execute(text("SELECT COUNT(*) FROM staging.sales_transaction_clean")).scalar() or 0
            raw_revenue = conn.execute(text("SELECT SUM(total_harga) FROM raw.sales_transaction")).scalar() or 0
            staging_revenue = conn.execute(text(
                "SELECT SUM(total_harga) FROM staging.sales_transaction_clean"
            )).scalar() or 0
            total_cogs = conn.execute(text(
                "SELECT SUM(cogs) FROM warehouse.fact_sales_transaction_item"
            )).scalar() or 0

            total_profit = conn.execute(text(
                "SELECT SUM(profit) FROM warehouse.fact_sales_transaction_item"
            )).scalar() or 0

        revenue_reconciled = (
            abs(float(raw_revenue) - float(staging_revenue)) < 0.01
            and abs(float(staging_revenue) - float(total_revenue)) < 0.01
        )
        row_counts_reconciled = raw_rows == staging_rows == n_fact

        return {
            "fact_rows": n_fact,
            "distinct_orders": total_orders,
            "total_items_sold": int(total_items),
            "orphan_product_keys": orphan_product,
            "orphan_payment_keys": orphan_payment,
            "orphan_date_keys": orphan_date,
            "total_revenue": float(total_revenue),
            "total_cogs": float(total_cogs),
            "total_profit": float(total_profit),
            "raw_rows": raw_rows,
            "staging_rows": staging_rows,
            "raw_revenue": float(raw_revenue),
            "staging_revenue": float(staging_revenue),
            "row_counts_reconciled": row_counts_reconciled,
            "revenue_reconciled": revenue_reconciled,
            "is_valid": (
                orphan_product == 0 and orphan_payment == 0 and orphan_date == 0
                and n_fact > 0 and row_counts_reconciled and revenue_reconciled
            )
        }
