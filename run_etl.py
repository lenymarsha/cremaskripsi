"""
run_etl.py
==========
Titik masuk utama (single entrypoint runner) untuk mengeksekusi pipeline ETL
Sales Intelligence Crema Coffee Gandaria.

Cara menjalankan:
    python run_etl.py
"""

import sys
from etl_pipeline.pipeline import ETLPipeline


def main():
    pipeline = ETLPipeline()
    success = pipeline.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
