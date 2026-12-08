# run_etl.py
# Skrip eksekusi command-line (CLI) untuk menjalankan pipa data ETL Crema Coffee

import sys
from etl_pipeline.pipeline import run_etl


def main():
    """Menjalankan proses ETL lengkap (Ekstraksi, Transformasi, dan Pemuatan ke PostgreSQL)."""
    hasil = run_etl()
    is_ok = hasil.get("success", False) if isinstance(hasil, dict) else bool(hasil)
    sys.exit(0 if is_ok else 1)


if __name__ == "__main__":
    main()

