"""
etl_pipeline.config
===================
Konfigurasi terpusat pipeline ETL:
- Parameter koneksi basis data
- Peta kategori menu resmi Crema Coffee Gandaria
- Peta kategori fungsional (Fuel-Stop vs Recovery untuk Bab 2.7.2)
"""

import os
from dataclasses import dataclass
from pathlib import Path
try:
    from dotenv import load_dotenv
except ImportError:
    # Pipeline tetap dapat melakukan transformasi lokal bila dotenv belum terpasang.
    # Koneksi database tetap menggunakan nilai environment yang sudah tersedia.
    def load_dotenv() -> bool:
        return False

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class DBConfig:
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    name: str = os.getenv("DB_NAME", "crema_dw")
    user: str = os.getenv("DB_USER", "postgres")
    password: str = os.getenv("DB_PASSWORD", "postgres")

    @property
    def connection_url(self) -> str:
        return f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


@dataclass(frozen=True)
class PathConfig:
    data_file: Path = BASE_DIR / "data" / "merchant_transaction.xlsx"
    ddl_file: Path = BASE_DIR / "etl_pipeline" / "sql" / "ddl_warehouse.sql"
    log_file: Path = BASE_DIR / "etl.log"


# PETA KATEGORI PRODUK
CATEGORY_MAP = {
    # --- Special Brew ---
    "V60/ICE JAPANESE COFFEE": "Special Brew",
    "CLEAR COFFEE ICE": "Special Brew",

    # --- Recovery / Energy Drinks ---
    "GO DATES": "Recovery / Energy Drinks",
    "BANANA MILK": "Recovery / Energy Drinks",
    "BANANA DATES MILK": "Recovery / Energy Drinks",
    "BANANA ESPRESSO DATES MILK": "Recovery / Energy Drinks",
    "YOGURTO": "Recovery / Energy Drinks",

    # --- Power Food ---
    "MIE GORENG/REBUS": "Power Food",
    "MIE GORENG/REBUS TELUR": "Power Food",
    "TORIMISO": "Power Food",
    "TORIMISO TELUR": "Power Food",

    # --- Flavoured Fries ---
    "FRENCH FRIES": "Flavoured Fries",
    "FRENCH FRIES 140 GRAM": "Flavoured Fries",
    "FRENCH FRIES 200 GRAM": "Flavoured Fries",

    # --- Toast ---
    "ROTI BAKAR COKLAT": "Toast",
    "ROTI BAKAR KEJU": "Toast",
    "ROTI BAKAR SPESIAL COKLAT KEJU": "Toast",
    "ALL ROTI ANEKA RASA": "Toast",
    "CREMASSANT": "Toast",

    # --- Bottled Signature Coffee ---
    "AMERICANO 250ML": "Bottled Signature Coffee",
    "KOPSUREN 1L": "Bottled Signature Coffee",

    # --- Coffee - Pre & Post Game ---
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

    # --- Coffee - Flavour Mode ---
    "ICE AMERICANO WITH SODA": "Coffee - Flavour Mode",
    "ICE AMERICANO WITH VANILLA": "Coffee - Flavour Mode",
    "ICE KOPI SUSU CARAMEL": "Coffee - Flavour Mode",
    "HOT KOPI SUSU CARAMEL": "Coffee - Flavour Mode",
    "ICE KOPI SUSU SPECIAL": "Coffee - Flavour Mode",
    "ICE LATTE FLAVOUR": "Coffee - Flavour Mode",

    # --- Non-Coffee - Recovery Mode ---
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

    # --- Retail / Add-on (Non-Menu) ---
    "MINERAL 600ML": "Retail / Add-on (Non-Menu)",
    "MINERAL 1,5L": "Retail / Add-on (Non-Menu)",
    "POCARI/IONESIA": "Retail / Add-on (Non-Menu)",
    "KACANG": "Retail / Add-on (Non-Menu)",
    "PISANG": "Retail / Add-on (Non-Menu)",
}


# PETA RASIO HPP (BEBAN POKOK PENJUALAN) BERDASARKAN WAWANCARA OWNER (MAS OWAN)
# Sumber: Transkrip Wawancara Pemilik Usaha Crema Coffee Gandaria (2026)
# Owner menyatakan bahwa HPP rata-rata produk berkisar 30% - 35% dari harga jual.
# Menu manual brew (V60) memiliki margin laba tertinggi (~70-75%, HPP ~25%),
# sementara produk makanan instan/retail berkisar 40% - 45%.
HPP_RATIO_MAP = {
    "Special Brew": 0.25,               # Margin laba 75% (hanya biji kopi & air)
    "Coffee - Pre & Post Game": 0.30,   # Margin laba 70% (kopi susu aren, espresso, americano)
    "Coffee - Flavour Mode": 0.35,      # Margin laba 65% (tambahan sirup caramel/vanilla/soda)
    "Bottled Signature Coffee": 0.35,   # Margin laba 65% (kopi botolan 250ml / 1L)
    "Recovery / Energy Drinks": 0.35,   # Margin laba 65% (kurma, madu, susu)
    "Non-Coffee - Recovery Mode": 0.35, # Margin laba 65% (matcha, cokelat, yakult, tea)
    "Power Food": 0.40,                 # Margin laba 60% (mie goreng/rebus telur, torimiso)
    "Toast": 0.40,                      # Margin laba 60% (roti bakar coklat/keju)
    "Flavoured Fries": 0.35,            # Margin laba 65% (kentang goreng & bumbu)
    "Retail / Add-on (Non-Menu)": 0.45, # Margin laba 55% (air mineral, pocari, kacang, pisang)
    "Manual / Non-Menu Entry": 0.35,    # Margin laba 65% (rata-rata operasional)
    "Uncategorized - Perlu Verifikasi": 0.35,
}

