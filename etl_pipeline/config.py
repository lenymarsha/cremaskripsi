import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Konfigurasi database PostgreSQL
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5433"))
DB_NAME = os.getenv("DB_NAME", "crema_dw")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "admin123")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Path file yang digunakan
DATA_FILE = BASE_DIR / "data" / "merchant_transaction.xlsx"
DDL_FILE = BASE_DIR / "etl_pipeline" / "sql" / "ddl_warehouse.sql"
LOG_FILE = BASE_DIR / "etl.log"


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


# Pemetaan kategori menu Crema Coffee
CATEGORY_MAP = {
    # Special Brew
    "V60/ICE JAPANESE COFFEE": "Special Brew",
    "CLEAR COFFEE ICE": "Special Brew",

    # Recovery / Energy Drinks
    "GO DATES": "Recovery / Energy Drinks",
    "BANANA MILK": "Recovery / Energy Drinks",
    "BANANA DATES MILK": "Recovery / Energy Drinks",
    "BANANA ESPRESSO DATES MILK": "Recovery / Energy Drinks",
    "YOGURTO": "Recovery / Energy Drinks",

    # Power Food
    "MIE GORENG/REBUS": "Power Food",
    "MIE GORENG/REBUS TELUR": "Power Food",
    "TORIMISO": "Power Food",
    "TORIMISO TELUR": "Power Food",

    # Flavoured Fries
    "FRENCH FRIES": "Flavoured Fries",
    "FRENCH FRIES 140 GRAM": "Flavoured Fries",
    "FRENCH FRIES 200 GRAM": "Flavoured Fries",

    # Toast
    "ROTI BAKAR COKLAT": "Toast",
    "ROTI BAKAR KEJU": "Toast",
    "ROTI BAKAR SPESIAL COKLAT KEJU": "Toast",
    "ALL ROTI ANEKA RASA": "Toast",
    "CREMASSANT": "Toast",

    # Bottled Signature Coffee
    "AMERICANO 250ML": "Bottled Signature Coffee",
    "KOPSUREN 1L": "Bottled Signature Coffee",

    # Coffee - Pre & Post Game
    "ESPRESSO SINGLE SHOOT": "Coffee - Pre & Post Game",
    "ESPRESSO DOUBLE SHOOT": "Coffee - Pre & Post Game",
    "HOT AMERICANO": "Coffee - Pre & Post Game",
    "ICE AMERICANO": "Coffee - Pre & Post Game",
    "HOT LATTE": "Coffee - Pre & Post Game",
    "ICE LATTE": "Coffee - Pre & Post Game",
    "HOT CAPPUCINO": "Coffee - Pre & Post Game",
    "ICE CAPPUCINO": "Coffee - Pre & Post Game",
    "HOT KOPSUREN": "Coffee - Pre & Post Game",
    "ICE KOPSUREN": "Coffee - Pre & Post Game",
    "ICE FREDDO ESPRESSO": "Coffee - Pre & Post Game",
    "POWER KICK": "Coffee - Pre & Post Game",
    "DIRTY CREMA": "Coffee - Pre & Post Game",
    "KOPI TUBRUK": "Coffee - Pre & Post Game",
    "TUBRUK JAHE LEMON": "Coffee - Pre & Post Game",

    # Coffee - Flavour Mode
    "ICE AMERICANO WITH SODA": "Coffee - Flavour Mode",
    "ICE AMERICANO WITH VANILLA": "Coffee - Flavour Mode",
    "ICE KOPI SUSU CARAMEL": "Coffee - Flavour Mode",
    "HOT KOPI SUSU CARAMEL": "Coffee - Flavour Mode",
    "ICE KOPI SUSU SPECIAL": "Coffee - Flavour Mode",
    "ICE LATTE FLAVOUR": "Coffee - Flavour Mode",

    # Non-Coffee - Recovery Mode
    "HOT CHOCOLITE": "Non-Coffee - Recovery Mode",
    "ICE CHOCOLITE": "Non-Coffee - Recovery Mode",
    "HOT MATCHA": "Non-Coffee - Recovery Mode",
    "ICE MATCHA": "Non-Coffee - Recovery Mode",
    "SODA YAKULT": "Non-Coffee - Recovery Mode",
    "LYCHEE SQUASH": "Non-Coffee - Recovery Mode",
    "SO NICE! SHAKE": "Non-Coffee - Recovery Mode",
    "ICE LYCHEE TEA": "Non-Coffee - Recovery Mode",
    "HOT OVALTINE": "Non-Coffee - Recovery Mode",
    "ICE OVALTINE": "Non-Coffee - Recovery Mode",
    "ICE LEMON TEA": "Non-Coffee - Recovery Mode",
    "LEMON TEA HOT": "Non-Coffee - Recovery Mode",
    "HOT TEA": "Non-Coffee - Recovery Mode",
    "ICE TEA": "Non-Coffee - Recovery Mode",
    "ICE TEA BESAR": "Non-Coffee - Recovery Mode",
    "ICE TEA KECIL": "Non-Coffee - Recovery Mode",
    "ICE VANILLA TEA W/ BASIL SEEDS": "Non-Coffee - Recovery Mode",

    # Retail / Add-on
    "MINERAL 600ML": "Retail / Add-on (Non-Menu)",
    "MINERAL 1,5L": "Retail / Add-on (Non-Menu)",
    "POCARI/IONESIA": "Retail / Add-on (Non-Menu)",
    "KACANG": "Retail / Add-on (Non-Menu)",
    "PISANG": "Retail / Add-on (Non-Menu)",
}

# Menu Seasonal / Musiman (11 menu tidak tercantum pada papan menu reguler)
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

# Rasio HPP dari hasil wawancara pemilik cafe
# Menu V60 (Special Brew) margin 60% -> HPP 40%
# Menu lainnya rata-rata margin 32.5% -> HPP 67.5%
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
