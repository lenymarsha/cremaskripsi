import logging
from pathlib import Path
from sqlalchemy import create_engine, text
from etl_pipeline.config import get_database_url, normalize_db_url, DDL_FILE, DB_NAME

logger = logging.getLogger(__name__)


def get_db_engine(connection_url=None):
    """Membuat koneksi SQLAlchemy ke PostgreSQL dengan pool_pre_ping untuk stabilitas cloud."""
    url = normalize_db_url(connection_url) if connection_url else get_database_url()
    return create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=10)


# Alias untuk keseragaman panggilan database
get_engine = get_db_engine


def test_connection(engine=None, db_name=DB_NAME):
    if engine is None:
        engine = get_db_engine()

    try:
        with engine.connect() as conn:
            hasil = conn.execute(text("SELECT 1")).scalar()
            if hasil == 1:
                logger.info(f"Koneksi ke database '{db_name}' berhasil.")
                return True
            return False
    except Exception as e:
        logger.error(f"Gagal terhubung ke database '{db_name}': {e}")
        raise


def init_database_schema(engine, ddl_path=DDL_FILE):
    ddl_file = Path(ddl_path)
    if not ddl_file.exists():
        raise FileNotFoundError(f"File DDL tidak ditemukan di: {ddl_file}")

    with open(ddl_file, "r", encoding="utf-8") as file:
        sql_content = file.read()

    with engine.begin() as conn:
        perintah_sql = [s.strip() for s in sql_content.split(";") if s.strip()]
        for stmt in perintah_sql:
            conn.execute(text(stmt))

    logger.info("Skema tabel database berhasil disiapkan.")


class DatabaseManager:
    def __init__(self, config=None):
        self.config = config
        self._engine = None

    @property
    def engine(self):
        if self._engine is None:
            self._engine = get_db_engine()
        return self._engine

    def test_connection(self):
        return test_connection(self.engine)

    def init_database_schema(self, ddl_file_path):
        return init_database_schema(self.engine, ddl_file_path)
