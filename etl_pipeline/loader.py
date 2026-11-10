import logging
import pandas as pd
from sqlalchemy import text

logger = logging.getLogger(__name__)


def load_raw_data(engine, df_raw):
    # Simpan data mentah ke raw.sales_transaction sebagai arsip
    logger.info("Menyimpan data mentah ke schema raw...")
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE raw.sales_transaction RESTART IDENTITY;"))
        df_raw.to_sql(
            "sales_transaction",
            con=conn,
            schema="raw",
            if_exists="append",
            index=False,
            chunksize=1000
        )
    logger.info(f"Tersimpan {len(df_raw):,} baris di raw.sales_transaction.")


def load_staging_data(engine, df_staging):
    # Simpan data bersih ke staging.sales_transaction_clean
    logger.info("Menyimpan data bersih ke schema staging...")
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE staging.sales_transaction_clean RESTART IDENTITY;"))
        df_staging.to_sql(
            "sales_transaction_clean",
            con=conn,
            schema="staging",
            if_exists="append",
            index=False,
            chunksize=1000
        )
    logger.info(f"Tersimpan {len(df_staging):,} baris di staging.sales_transaction_clean.")


def load_warehouse_data(engine, dim_date, dim_time, dim_product, dim_payment, fact_sales):
    logger.info("Memuat data ke star schema warehouse...")

    with engine.begin() as conn:
        # 1. Bersihkan isi tabel lama
        conn.execute(text("TRUNCATE TABLE warehouse.fact_sales_transaction_item RESTART IDENTITY CASCADE;"))
        conn.execute(text("TRUNCATE TABLE warehouse.dim_date RESTART IDENTITY CASCADE;"))
        conn.execute(text("TRUNCATE TABLE warehouse.dim_time RESTART IDENTITY CASCADE;"))
        conn.execute(text("TRUNCATE TABLE warehouse.dim_product RESTART IDENTITY CASCADE;"))
        conn.execute(text("TRUNCATE TABLE warehouse.dim_payment RESTART IDENTITY CASCADE;"))

        # 2. Masukkan tabel dimensi
        dim_date.to_sql("dim_date", con=conn, schema="warehouse", if_exists="append", index=False)
        dim_time.to_sql("dim_time", con=conn, schema="warehouse", if_exists="append", index=False)
        dim_product.to_sql("dim_product", con=conn, schema="warehouse", if_exists="append", index=False)
        dim_payment.to_sql("dim_payment", con=conn, schema="warehouse", if_exists="append", index=False)

        # 3. Masukkan tabel fakta
        fact_sales.to_sql(
            "fact_sales_transaction_item",
            con=conn,
            schema="warehouse",
            if_exists="append",
            index=False,
            chunksize=2000
        )

        # Selaraskan sequence serial PK
        conn.execute(text("SELECT setval('warehouse.fact_sales_transaction_item_sales_item_id_seq', COALESCE((SELECT MAX(sales_item_id) FROM warehouse.fact_sales_transaction_item), 1));"))

    logger.info("Seluruh tabel dimensi dan fakta berhasil dimuat ke warehouse.")


def audit_integrity(engine):
    # Cek jumlah baris dan integritas foreign key
    with engine.connect() as conn:
        n_fact = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item")).scalar() or 0

        # Cek apakah ada foreign key yang null (orphan key)
        orphan_product = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE product_id IS NULL")).scalar() or 0
        orphan_payment = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE payment_id IS NULL")).scalar() or 0
        orphan_date = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE date_id IS NULL")).scalar() or 0

        total_revenue = conn.execute(text("SELECT SUM(total_harga) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_orders = conn.execute(text("SELECT COUNT(DISTINCT id_transaksi) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_items = conn.execute(text("SELECT SUM(quantity) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_cogs = conn.execute(text("SELECT SUM(cogs) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_profit = conn.execute(text("SELECT SUM(profit) FROM warehouse.fact_sales_transaction_item")).scalar() or 0

        # Cek konsistensi baris dan nominal uang
        raw_rows = conn.execute(text("SELECT COUNT(*) FROM raw.sales_transaction")).scalar() or 0
        staging_rows = conn.execute(text("SELECT COUNT(*) FROM staging.sales_transaction_clean")).scalar() or 0
        raw_revenue = conn.execute(text("SELECT SUM(total_harga) FROM raw.sales_transaction")).scalar() or 0
        staging_revenue = conn.execute(text("SELECT SUM(total_harga) FROM staging.sales_transaction_clean")).scalar() or 0

    revenue_reconciled = (
        abs(float(raw_revenue) - float(staging_revenue)) < 0.01
        and abs(float(staging_revenue) - float(total_revenue)) < 0.01
    )
    row_counts_reconciled = (raw_rows == staging_rows == n_fact)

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


class WarehouseLoader:
    def __init__(self, db_manager):
        self.db = db_manager

    def load_raw(self, df_raw):
        return load_raw_data(self.db.engine, df_raw)

    def load_staging(self, df_staging):
        return load_staging_data(self.db.engine, df_staging)

    def load_warehouse(self, dim_date, dim_time, dim_product, dim_payment, fact_sales):
        return load_warehouse_data(self.db.engine, dim_date, dim_time, dim_product, dim_payment, fact_sales)

    def audit_integrity(self):
        return audit_integrity(self.db.engine)
