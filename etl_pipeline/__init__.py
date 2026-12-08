"""
etl_pipeline
============
Package modular ETL untuk Sales Intelligence Data Warehouse Crema Coffee Gandaria.
Arsitektur:
- config.py      : Konfigurasi basis data, path, batas ukuran, rasio HPP, dan pemetaan menu
- database.py    : Manajemen engine koneksi PostgreSQL
- extractor.py   : Ekstraksi dan validasi berkas POS YouTap (.xlsx / .csv)
- transformer.py : Pembersihan data, dual-flagging, rekonsiliasi harga, dan pembentukan star schema
- loader.py      : Pemuatan data batch / inkremental ke tabel dimensi, fakta, dan upload_log
- pipeline.py    : Orkestrasi alur ETL terpadu
"""

from etl_pipeline.config import (
    DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, DATABASE_URL,
    DATA_DIR, DATA_FILE, DDL_FILE, LOG_FILE, STYLE_CSS_PATH,
    MAX_UPLOAD_SIZE_MB, MAX_UPLOAD_SIZE_BYTES, REQUIRED_POS_COLUMNS,
    CATEGORY_MAP, HPP_RATIO_MAP, SEASONAL_MENU_ITEMS, DISCONTINUED_MENU_ITEMS,
    APRIORI_MIN_PAIR_COUNT, APRIORI_MIN_SUPPORT, APRIORI_MIN_CONFIDENCE, APRIORI_MIN_LIFT,
    QUADRANT_CONFIG, STATUS_COLORS,
    MONTH_NAMES_ID, MONTH_SHORT_NAMES_ID, DAY_NAMES_ID
)

from etl_pipeline.database import (
    get_db_engine,
    get_engine,
    test_connection,
    init_database_schema
)

from etl_pipeline.extractor import (
    extract_excel_data,
    validate_file,
    compute_file_hash
)


from etl_pipeline.transformer import (
    clean_and_transform_raw,
    transform_data
)

from etl_pipeline.loader import (
    load_raw_data,
    load_staging_data,
    load_warehouse_data,
    audit_integrity,
    execute_incremental_etl,
    WarehouseLoader
)

from etl_pipeline.pipeline import run_etl

__all__ = [
    "get_db_engine",
    "get_engine",
    "test_connection",
    "init_database_schema",
    "extract_excel_data",
    "validate_file",
    "compute_file_hash",
    "clean_and_transform_raw",
    "transform_data",
    "load_raw_data",
    "load_staging_data",
    "load_warehouse_data",
    "audit_integrity",
    "execute_incremental_etl",
    "run_etl",
]
