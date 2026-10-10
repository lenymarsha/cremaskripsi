"""
etl_pipeline.database
=====================
Modul manajemen koneksi basis data dan eksekusi DDL.
Mengimplementasikan class DatabaseManager berbasis OOP.
"""

import logging
from pathlib import Path
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from etl_pipeline.config import DBConfig

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Mengelola koneksi database PostgreSQL, eksekusi DDL, dan transaksi."""

    def __init__(self, config: Optional[DBConfig] = None):
        self.config = config or DBConfig()
        self._engine: Optional[Engine] = None

    @property
    def engine(self) -> Engine:
        """Lazy initialization untuk SQLAlchemy Engine."""
        if self._engine is None:
            self._engine = create_engine(
                self.config.connection_url,
                pool_pre_ping=True,
                echo=False
            )
            logger.info("SQLAlchemy Engine berhasil diinisialisasi.")
        return self._engine

    def test_connection(self) -> bool:
        """Memverifikasi status koneksi ke database PostgreSQL."""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1")).scalar()
                if result == 1:
                    logger.info(f"Koneksi ke database '{self.config.name}' berhasil.")
                    return True
                return False
        except Exception as e:
            logger.error(f"Gagal terhubung ke database '{self.config.name}': {e}")
            raise

    def init_database_schema(self, ddl_file_path: Path) -> None:
        """
        Mengeksekusi skrip SQL DDL untuk memastikan seluruh schema, tabel dimensi,
        tabel fakta, dan indeks relasional telah terbentuk di PostgreSQL.
        """
        if not ddl_file_path.exists():
            raise FileNotFoundError(f"Berkas DDL tidak ditemukan di: {ddl_file_path}")

        logger.info(f"Mengeksekusi skrip DDL dari: {ddl_file_path}")
        with open(ddl_file_path, "r", encoding="utf-8") as f:
            sql_script = f.read()

        # Eksekusi blok DDL dalam transaksi
        with self.engine.begin() as conn:
            # Pisahkan perintah berdasarkan titik koma
            statements = [s.strip() for s in sql_script.split(";") if s.strip()]
            for stmt in statements:
                conn.execute(text(stmt))

        logger.info("Inisialisasi skema DDL selesai dan seluruh tabel siap.")
