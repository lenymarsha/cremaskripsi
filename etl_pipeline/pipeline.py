import time
import logging
import sys
from pathlib import Path

from etl_pipeline.config import (
    DB_HOST, DB_PORT, DB_NAME, DATA_FILE, DDL_FILE, LOG_FILE,
    DBConfig, PathConfig
)
from etl_pipeline.database import get_db_engine, test_connection, init_database_schema
from etl_pipeline.extractor import extract_excel_data
from etl_pipeline.transformer import transform_data
from etl_pipeline.loader import load_raw_data, load_staging_data, load_warehouse_data, audit_integrity


def setup_logger(log_file=LOG_FILE):
    logger = logging.getLogger("etl_pipeline")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def run_etl(data_file_path=None):
    if data_file_path is None:
        data_file_path = DATA_FILE

    waktu_mulai = time.time()
    logger = setup_logger(LOG_FILE)

    print("\nMenjalankan proses ETL Sales Intelligence Crema Coffee Gandaria...")
    logger.info(f"Mulai proses ETL baru menggunakan file: {data_file_path}")

    try:
        # 1. Ekstraksi dan inisialisasi database
        print("\n--- 1. Ekstraksi Data ---")
        t_extract = time.time()
        engine = get_db_engine()
        test_connection(engine, db_name=DB_NAME)
        init_database_schema(engine, ddl_path=DDL_FILE)

        df_raw = extract_excel_data(data_file_path)
        load_raw_data(engine, df_raw)
        logger.info(f"Ekstraksi dan backup raw selesai ({time.time() - t_extract:.2f} detik).")

        # 2. Transformasi data dan pembentukan star schema
        print("\n--- 2. Transformasi Data ---")
        t_transform = time.time()
        hasil_transform = transform_data(df_raw)

        print("\nPerbandingan data sebelum vs sesudah pembersihan:")
        print(hasil_transform["stats_summary"].to_string())

        laporan = hasil_transform["quality_report"]
        print("\nRingkasan hasil transformasi:")
        print(f"- Total omzet      : Rp {laporan['revenue']:,.0f}")
        print(f"- Estimasi modal   : Rp {laporan['cogs']:,.0f}")
        print(f"- Estimasi laba    : Rp {laporan['profit']:,.0f}")
        print(f"- Menu manual      : {laporan['manual_names']:,} baris")
        print(f"- Mismatch harga   : {laporan['manual_prices']:,} baris")
        print(f"- Menu unmapped    : {laporan['unmapped_products']} baris")
        logger.info(f"Transformasi selesai ({time.time() - t_transform:.2f} detik).")

        # 3. Pemuatan data ke database
        print("\n--- 3. Pemuatan Data ke Data Warehouse ---")
        t_load = time.time()
        load_staging_data(engine, hasil_transform["df_staging"])
        load_warehouse_data(
            engine=engine,
            dim_date=hasil_transform["dim_date"],
            dim_time=hasil_transform["dim_time"],
            dim_product=hasil_transform["dim_product"],
            dim_payment=hasil_transform["dim_payment"],
            fact_sales=hasil_transform["fact_sales"]
        )

        audit = audit_integrity(engine)
        logger.info(f"Pemuatan selesai ({time.time() - t_load:.2f} detik).")

        # 4. Ringkasan akhir
        total_waktu = time.time() - waktu_mulai
        print("\n--- Ringkasan Akhir ETL ---")
        print(f"Waktu eksekusi   : {total_waktu:.2f} detik")
        print(f"Total baris fakta: {audit['fact_rows']:,}")
        print(f"Total transaksi  : {audit['distinct_orders']:,}")
        print(f"Total cup/item   : {audit['total_items_sold']:,}")
        print(f"Total omzet      : Rp {audit['total_revenue']:,.0f}")
        print(f"Total HPP        : Rp {audit['total_cogs']:,.0f}")
        print(f"Total laba kotor : Rp {audit['total_profit']:,.0f}")
        print(f"Rekonsiliasi     : {'Cocok' if audit['row_counts_reconciled'] and audit['revenue_reconciled'] else 'Ada selisih'}")
        print(f"Orphan key       : {audit['orphan_product_keys'] + audit['orphan_payment_keys'] + audit['orphan_date_keys']}")
        print(f"File log         : {LOG_FILE}\n")

        logger.info(f"ETL selesai dalam {total_waktu:.2f} detik.")
        return {
            "success": True,
            "total_waktu": total_waktu,
            "fact_rows": audit["fact_rows"],
            "distinct_orders": audit["distinct_orders"],
            "total_items_sold": audit["total_items_sold"],
            "total_revenue": audit["total_revenue"],
            "total_cogs": audit["total_cogs"],
            "total_profit": audit["total_profit"],
            "reconciled": audit["row_counts_reconciled"] and audit["revenue_reconciled"],
            "orphan_keys": audit["orphan_product_keys"] + audit["orphan_payment_keys"] + audit["orphan_date_keys"]
        }

    except Exception as e:
        logger.critical(f"ETL gagal: {e}", exc_info=True)
        print(f"\n[ERROR] ETL Gagal: {e}")
        return {"success": False, "error": str(e)}


class ETLPipeline:
    def __init__(self, db_config=None, path_config=None):
        self.db_config = db_config or DBConfig()
        self.path_config = path_config or PathConfig()
        self.logger = setup_logger(self.path_config.log_file)

    def run(self):
        return run_etl()
