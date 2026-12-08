import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


def _get_secret(key: str, default=None):
    """Membaca konfigurasi dari environment variable atau st.secrets (untuk Streamlit Cloud)."""
    val = os.getenv(key)
    if val is not None and str(val).strip() != "":
        return val
    try:
        import streamlit as st
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return default


def normalize_db_url(url: str) -> str:
    """Memastikan URL PostgreSQL memakai driver SQLAlchemy psycopg2."""
    cleaned = str(url).strip()
    if cleaned.startswith("postgres://"):
        return "postgresql+psycopg2://" + cleaned[len("postgres://"):]
    if cleaned.startswith("postgresql://"):
        return "postgresql+psycopg2://" + cleaned[len("postgresql://"):]
    return cleaned


def get_database_url() -> str:
    """Mengembalikan URL koneksi PostgreSQL dari DATABASE_URL (env/secrets) atau komponen host."""
    direct_url = _get_secret("DATABASE_URL")
    if direct_url:
        return normalize_db_url(direct_url)
    host = _get_secret("DB_HOST", "localhost")
    port = int(_get_secret("DB_PORT", "5433"))
    name = _get_secret("DB_NAME", "crema_dw")
    user = _get_secret("DB_USER", "postgres")
    password = _get_secret("DB_PASSWORD", "admin123")
    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"


# Konfigurasi database PostgreSQL
DB_HOST = _get_secret("DB_HOST", "localhost")
DB_PORT = int(_get_secret("DB_PORT", "5433"))
DB_NAME = _get_secret("DB_NAME", "crema_dw")
DB_USER = _get_secret("DB_USER", "postgres")
DB_PASSWORD = _get_secret("DB_PASSWORD", "admin123")

DATABASE_URL = get_database_url()

# Path file yang digunakan
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "merchant_transaction.xlsx"
DDL_FILE = BASE_DIR / "etl_pipeline" / "sql" / "ddl_warehouse.sql"
LOG_FILE = BASE_DIR / "etl.log"
STYLE_CSS_PATH = BASE_DIR / "style.css"


class DBConfig:
    def __init__(self):
        self.host = DB_HOST
        self.port = DB_PORT
        self.name = DB_NAME
        self.user = DB_USER
        self.password = DB_PASSWORD
        self.connection_url = DATABASE_URL


class PathConfig:
    def __init__(self):
        self.data_file = DATA_FILE
        self.ddl_file = DDL_FILE
        self.log_file = LOG_FILE


# Batas Unggahan Berkas POS YouTap
MAX_UPLOAD_SIZE_MB = 10
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024

# Kolom Wajib dari Sistem Kasir POS YouTap (Standar Ekspor)
REQUIRED_POS_COLUMNS = [
    "date_time", "date", "id_transaksi", "product_name",
    "quantity", "harga_satuan", "total_harga",
    "tipe_pembayaran", "nama_issuer"
]

# Palet Warna Antarmuka (Executive Dark Blue & Professional F&B)
COLOR_PRIMARY = "#0B2240"          # Deep Navy
COLOR_PRIMARY_HOVER = "#1B3A60"    # Lighter Navy
COLOR_PAGE_BG = "#F5F7FB"          # Off-white / Soft Gray
COLOR_CARD_BG = "#FFFFFF"          # White Pure
COLOR_BORDER = "#E2E8F0"           # Light Gray Border
COLOR_TEXT_PRIMARY = "#0F172A"     # Slate 900
COLOR_TEXT_SECONDARY = "#475569"   # Slate 600
COLOR_TEXT_MUTED = "#94A3B8"       # Slate 400

# Palet Warna Sidebar
COLOR_SIDEBAR_BG = "#0B2240"       # Navy Gelap
COLOR_SIDEBAR_ACTIVE = "#1B3A60"   # Navy Sedang
COLOR_SIDEBAR_HOVER = "#1E293B"    # Slate Gelap

# Palet Warna Tabel
COLOR_TABLE_HEADER_BG = "#0B2240"
COLOR_TABLE_HEADER_TEXT = "#FFFFFF"
COLOR_TABLE_ROW_HOVER = "#F1F5F9"

# Palet Warna Grafik
COLOR_CHART_BAR = "#0B2240"        # Batang Utama
COLOR_CHART_MA = "#D97706"         # Moving Average (Amber)
COLOR_CHART_AOV = "#10B981"        # AOV (Emerald Green)
COLOR_CHART_WEEKDAY = "#0B2240"    # Hari Kerja (Navy)
COLOR_CHART_WEEKEND = "#F59E0B"    # Akhir Pekan (Amber)
COLOR_CHART_PEAK = "#10B981"       # Jam Sibuk Tertinggi (Emerald)
COLOR_CHART_LOWEST = "#EF4444"     # Jam Paling Sepi (Rose)
COLOR_CHART_AVG_LINE = "#64748B"   # Garis Rata-rata (Slate)
COLOR_CHART_FAST = "#10B981"       # Fast Moving
COLOR_CHART_SLOW = "#EF4444"       # Slow Moving
COLOR_CHART_THRESHOLD = "#EF4444"  # Garis Ambang Batas

# Warna Graf Jaringan MBA
COLOR_NETWORK_NODE = "#0B2240"
COLOR_NETWORK_EDGE = "#94A3B8"

# Warna Status Transaksi
STATUS_COLORS = {
    "Berhasil": "#10B981",
    "Gagal": "#EF4444",
    "Dibatalkan": "#94A3B8",
    "Normal": "#10B981",
    "Input Manual": "#F59E0B",
    "Harga Dikoreksi": "#EF4444"
}

# Konfigurasi Kuadran Matriks Menu Engineering (Kasavana & Smith)
QUADRANT_CONFIG = {
    "Stars": {
        "color": "#10B981",             # Emerald Green
        "symbol": "star",
        "label": "Stars (Bintang)"
    },
    "Plowhorses": {
        "color": "#3B82F6",             # Corporate Blue
        "symbol": "circle",
        "label": "Plowhorses (Kuda Penarik)"
    },
    "Puzzles": {
        "color": "#8B5CF6",             # Vivid Purple
        "symbol": "diamond",
        "label": "Puzzles (Teka-Teki)"
    },
    "Dogs": {
        "color": "#F59E0B",             # Sunset Amber
        "symbol": "triangle-up",
        "label": "Dogs (Menu Kurang Efektif)"
    }
}

# Parameter Algoritma Apriori (Market Basket Analysis)
APRIORI_MIN_PAIR_COUNT = 6       # Frekuensi kemunculan bersama minimal (k >= 6 nota)
APRIORI_MIN_SUPPORT = 6 / 1641   # Titik siku: 6 / 1641 = 0.003656 (0.37% dari N_multi=1641)
APRIORI_MIN_CONFIDENCE = 0.05   # 5.00% kepastian pembelian
APRIORI_MIN_LIFT = 1.0          # Syarat lift positif > 1.0

# Daftar Menu Seasonal / Musiman
SEASONAL_MENU_ITEMS = {
    "BANANA MILK",
    "BANANA DATES MILK",
    "BANANA ESPRESSO DATES MILK",
    "YOGURTO",
    "CREMASSANT",
    "KOPI TUBRUK",
    "TUBRUK JAHE LEMON",
    "ICE KOPI SUSU SPECIAL",
    "ICE LATTE FLAVOUR",
    "ICE LYCHEE TEA",
    "ICE VANILLA TEA W/ BASIL SEEDS",
}

# Menu Discontinued / Dihentikan
DISCONTINUED_MENU_ITEMS = {
    "KACANG",
}

# Pemetaan Kategori Menu Resmi Crema Coffee
CATEGORY_MAP = {
    # Special Brew
    "V60/ICE JAPANESE COFFEE": "Special Brew",
    "CLEAR COFFEE ICE": "Special Brew",
    "BANANA ESPRESSO": "Special Brew",
    "DIRTY CREMA": "Special Brew",

    # Recovery / Energy Drinks
    "GO DATES": "Recovery / Energy Drinks",
    "BANANA MILK": "Recovery / Energy Drinks",
    "BANANA DATES MILK": "Recovery / Energy Drinks",
    "BANANA ESPRESSO DATES MILK": "Recovery / Energy Drinks",
    "YOGURTO": "Recovery / Energy Drinks",
    "ENERGY DRINK": "Recovery / Energy Drinks",
    "ISOTONIC DRINK": "Recovery / Energy Drinks",

    # Power Food
    "MIE GORENG/REBUS": "Power Food",
    "MIE GORENG/REBUS TELUR": "Power Food",
    "TORIMISO": "Power Food",
    "TORIMISO TELUR": "Power Food",
    "CROISSANT": "Power Food",
    "DIMSUM AYAM": "Power Food",
    "NASI AYAM GEPREK": "Power Food",
    "NASI GORENG": "Power Food",

    # Flavoured Fries
    "FRENCH FRIES": "Flavoured Fries",
    "FRENCH FRIES 140 GRAM": "Flavoured Fries",
    "FRENCH FRIES 200 GRAM": "Flavoured Fries",
    "FRIES CHEESE": "Flavoured Fries",
    "FRIES TRUFFLE": "Flavoured Fries",

    # Toast
    "ROTI BAKAR COKLAT": "Toast",
    "ROTI BAKAR KEJU": "Toast",
    "ROTI BAKAR SPESIAL COKLAT KEJU": "Toast",
    "ALL ROTI ANEKA RASA": "Toast",
    "CREMASSANT": "Toast",
    "BEEF BULGOGI TOAST": "Toast",
    "CHEESE TOAST": "Toast",
    "CREMA TOAST": "Toast",

    # Bottled Signature Coffee
    "AMERICANO 250ML": "Bottled Signature Coffee",
    "KOPSUREN 1L": "Bottled Signature Coffee",

    # Coffee - Pre & Post Game
    "ESPRESSO SINGLE SHOOT": "Coffee - Pre & Post Game",
    "ESPRESSO DOUBLE SHOOT": "Coffee - Pre & Post Game",
    "HOT AMERICANO": "Coffee - Pre & Post Game",
    "ICE AMERICANO": "Coffee - Pre & Post Game",
    "AMERICANO": "Coffee - Pre & Post Game",
    "HOT LATTE": "Coffee - Pre & Post Game",
    "ICE LATTE": "Coffee - Pre & Post Game",
    "CAFE LATTE": "Coffee - Pre & Post Game",
    "HOT CAPPUCINO": "Coffee - Pre & Post Game",
    "ICE CAPPUCINO": "Coffee - Pre & Post Game",
    "CAPPUCCINO": "Coffee - Pre & Post Game",
    "HOT KOPSUREN": "Coffee - Pre & Post Game",
    "ICE KOPSUREN": "Coffee - Pre & Post Game",
    "ES KOPI SUSU AREN": "Coffee - Pre & Post Game",
    "ES KOPI SUSU CREMA": "Coffee - Pre & Post Game",
    "ICE FREDDO ESPRESSO": "Coffee - Pre & Post Game",
    "POWER KICK": "Coffee - Pre & Post Game",
    "KOPI TUBRUK": "Coffee - Pre & Post Game",
    "TUBRUK JAHE LEMON": "Coffee - Pre & Post Game",

    # Coffee - Flavour Mode
    "ICE AMERICANO WITH SODA": "Coffee - Flavour Mode",
    "ICE AMERICANO WITH VANILLA": "Coffee - Flavour Mode",
    "ICE KOPI SUSU CARAMEL": "Coffee - Flavour Mode",
    "HOT KOPI SUSU CARAMEL": "Coffee - Flavour Mode",
    "CARAMEL LATTE": "Coffee - Flavour Mode",
    "HAZELNUT LATTE": "Coffee - Flavour Mode",
    "VANILLA LATTE": "Coffee - Flavour Mode",
    "MOCHA": "Coffee - Flavour Mode",
    "ICE KOPI SUSU SPECIAL": "Coffee - Flavour Mode",
    "ICE LATTE FLAVOUR": "Coffee - Flavour Mode",

    # Non-Coffee - Recovery Mode
    "HOT CHOCOLITE": "Non-Coffee - Recovery Mode",
    "ICE CHOCOLITE": "Non-Coffee - Recovery Mode",
    "CHOCOLATE": "Non-Coffee - Recovery Mode",
    "HOT MATCHA": "Non-Coffee - Recovery Mode",
    "ICE MATCHA": "Non-Coffee - Recovery Mode",
    "MATCHA LATTE": "Non-Coffee - Recovery Mode",
    "TARO LATTE": "Non-Coffee - Recovery Mode",
    "RED VELVET": "Non-Coffee - Recovery Mode",
    "SODA YAKULT": "Non-Coffee - Recovery Mode",
    "LYCHEE SQUASH": "Non-Coffee - Recovery Mode",
    "SO NICE! SHAKE": "Non-Coffee - Recovery Mode",
    "ICE LYCHEE TEA": "Non-Coffee - Recovery Mode",
    "LYCHEE TEA": "Non-Coffee - Recovery Mode",
    "PEACH TEA": "Non-Coffee - Recovery Mode",
    "HOT OVALTINE": "Non-Coffee - Recovery Mode",
    "ICE OVALTINE": "Non-Coffee - Recovery Mode",
    "ICE LEMON TEA": "Non-Coffee - Recovery Mode",
    "LEMON TEA HOT": "Non-Coffee - Recovery Mode",
    "LEMON TEA": "Non-Coffee - Recovery Mode",
    "HOT TEA": "Non-Coffee - Recovery Mode",
    "ICE TEA": "Non-Coffee - Recovery Mode",
    "ICE TEA BESAR": "Non-Coffee - Recovery Mode",
    "ICE TEA KECIL": "Non-Coffee - Recovery Mode",
    "ICE VANILLA TEA W/ BASIL SEEDS": "Non-Coffee - Recovery Mode",

    # Retail / Add-on
    "MINERAL 600ML": "Retail / Add-on (Non-Menu)",
    "MINERAL 1,5L": "Retail / Add-on (Non-Menu)",
    "MINERAL WATER": "Retail / Add-on (Non-Menu)",
    "AIR MINERAL KEMASAN": "Retail / Add-on (Non-Menu)",
    "POCARI/IONESIA": "Retail / Add-on (Non-Menu)",
    "KACANG": "Retail / Add-on (Non-Menu)",
    "PISANG": "Retail / Add-on (Non-Menu)",
    "EXTRA SHOT": "Retail / Add-on (Non-Menu)",
}

# Rasio HPP (Estimasi Beban Pokok Penjualan) per Kategori
HPP_RATIO_MAP = {
    "Special Brew": 0.40,
    "Coffee - Pre & Post Game": 0.675,
    "Coffee - Flavour Mode": 0.675,
    "Bottled Signature Coffee": 0.675,
    "Recovery / Energy Drinks": 0.675,
    "Non-Coffee - Recovery Mode": 0.675,
    "Flavoured Fries": 0.675,
    "Power Food": 0.675,
    "Toast": 0.675,
    "Retail / Add-on (Non-Menu)": 0.675,
    "Manual / Non-Menu Entry": 0.675,
    "Uncategorized - Perlu Verifikasi": 0.675,
}

# Nama Bulan Bahasa Indonesia
MONTH_NAMES_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
}

MONTH_SHORT_NAMES_ID = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
    5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu",
    9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"
}

# Nama Hari Bahasa Indonesia
DAY_NAMES_ID = {
    0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis",
    4: "Jumat", 5: "Sabtu", 6: "Minggu"
}
