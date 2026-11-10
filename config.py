# config.py
# Konfigurasi terpusat untuk Sales Intelligence Dashboard Crema Coffee Gandaria.
# Menyimpan seluruh konstanta, palet warna Tailwind, batas ambang, dan pengaturan sistem.

import os
from pathlib import Path
from dotenv import load_dotenv

# Muat variabel environment dari .env
load_dotenv()

# Konfigurasi Basis Data PostgreSQL
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5433")
DB_NAME = os.getenv("DB_NAME", "crema_dw")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "admin123")

# Path Berkas Penting
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STYLE_CSS_PATH = BASE_DIR / "style.css"

# Batas Ukuran File Unggahan (Maksimal 10 MB)
MAX_UPLOAD_SIZE_MB = 10
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024

# Kolom Wajib pada Berkas POS YouTap
REQUIRED_POS_COLUMNS = [
    "id_transaksi",
    "date_time",
    "date",
    "product_name",
    "quantity",
    "harga_satuan",
    "total_harga",
    "tipe_pembayaran",
    "nama_issuer"
]

# Palet Warna Resmi "Modern Blue Soft Surface" (Tailwind CSS & Tactile Soft UI)
COLOR_PRIMARY = "#2563EB"        # Blue-600 (Cobalt Royal Blue)
COLOR_PRIMARY_HOVER = "#1D4ED8"  # Blue-700

# Sidebar: Deep Modern Slate Navy
COLOR_SIDEBAR_BG = "#0F172A"     # Slate-900 / Deep Navy
COLOR_SIDEBAR_ACTIVE = "#2563EB" # Blue-600
COLOR_SIDEBAR_HOVER = "rgba(255, 255, 255, 0.08)"

# Latar & Kartu (Light Soft Surface)
COLOR_PAGE_BG = "#F8FAFC"       # Slate-50 Soft Surface
COLOR_CARD_BG = "#FFFFFF"       # Elevated White
COLOR_BORDER = "#E2E8F0"        # Slate-200 Soft Stroke

# Tipografi
COLOR_TEXT_PRIMARY = "#0F172A"   # Slate-900 (High-contrast crisp text)
COLOR_TEXT_SECONDARY = "#475569" # Slate-600
COLOR_TEXT_MUTED = "#94A3B8"     # Slate-400

# Tabel
COLOR_TABLE_HEADER_BG = "#F1F5F9"
COLOR_TABLE_HEADER_TEXT = "#0F172A"
COLOR_TABLE_ROW_HOVER = "#EFF6FF"

# Status Badges
STATUS_COLORS = {
    "success": {"bg": "#DCFCE7", "text": "#166534"},
    "warning": {"bg": "#FEF3C7", "text": "#854D0E"},
    "danger":  {"bg": "#FEE2E2", "text": "#991B1B"},
    "info":    {"bg": "#DBEAFE", "text": "#1E40AF"},
}

# Warna Grafik Resmi (Bewarna & Jelas / Intuitive High-Contrast Palette)
COLOR_CHART_BAR = "#3B82F6"             # Seri 1: Royal Blue
COLOR_CHART_MA = "#F59E0B"              # Seri 2: Golden Amber (kontras tinggi vs biru)
COLOR_CHART_PEAK = "#10B981"            # Emerald Peak
COLOR_CHART_LOWEST = "#EF4444"          # Coral/Red Lowest
COLOR_CHART_AOV = "#8B5CF6"             # Purple AOV Trend
COLOR_CHART_WEEKDAY = "#3B82F6"         # Donat Hari Kerja (Royal Blue)
COLOR_CHART_WEEKEND = "#F59E0B"         # Donat Akhir Pekan (Sunset Amber)
COLOR_CHART_FAST = "#2563EB"            # Fast Moving (Cobalt Blue)
COLOR_CHART_SLOW = "#94A3B8"            # Slow Moving (Muted Slate)
COLOR_CHART_AVG_LINE = "#EF4444"        # Garis Rata-rata (Red Dashed)
COLOR_CHART_THRESHOLD = "#64748B"       # Garis Ambang Putus-putus
COLOR_NETWORK_NODE = "#2563EB"          # Titik Jaringan Market Basket
COLOR_NETWORK_EDGE = "#93C5FD"          # Garis Jaringan Market Basket

# Konfigurasi Kuadran Menu Engineering Matrix (Kasavana & Smith)
QUADRANT_CONFIG = {
    "Stars": {
        "color": "#10B981",             # Emerald Green
        "symbol": "circle",
        "label": "Stars (Menu Bintang)"
    },
    "Plowhorses": {
        "color": "#3B82F6",             # Electric Blue
        "symbol": "square",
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
# Ditentukan berbasis data riil:
#   Support   : Titik siku optimum kurva Kneedle (Satopaa et al., 2011) -> k* >= 6 nota (0.37% dari N_multi=1641)
#   Confidence: Ambang batas minimum celah alami rekomendasi kasir (5.0%)
APRIORI_MIN_PAIR_COUNT = 6       # Frekuensi kemunculan bersama minimal (k >= 6 nota)
APRIORI_MIN_SUPPORT = 0.0037    # 0.37% dari total transaksi multi-item (6 / 1641 = 0.003656)
APRIORI_MIN_CONFIDENCE = 0.05   # 5.00% kepastian pembelian
APRIORI_MIN_LIFT = 1.0          # Syarat lift positif > 1.0

# Daftar Menu Seasonal / Musiman
# 11 menu yang tidak tercantum pada papan menu reguler kedai Crema Coffee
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

# Menu Discontinued / Dihentikan (Dead Stock)
DISCONTINUED_MENU_ITEMS = {
    "KACANG",
}

# Pemetaan Kategori Menu Resmi Crema Coffee
CATEGORY_MAP = {
    "AIR MINERAL KEMASAN": "Retail / Add-on (Non-Menu)",
    "AMERICANO": "Coffee - Pre & Post Game",
    "BANANA ESPRESSO": "Special Brew",
    "BEEF BULGOGI TOAST": "Toast",
    "CAFE LATTE": "Coffee - Pre & Post Game",
    "CAPPUCCINO": "Coffee - Pre & Post Game",
    "CARAMEL LATTE": "Coffee - Flavour Mode",
    "CHEESE TOAST": "Toast",
    "CHOCOLATE": "Non-Coffee - Recovery Mode",
    "CREMA TOAST": "Toast",
    "CROISSANT": "Power Food",
    "DIMSUM AYAM": "Power Food",
    "DIRTY CREMA": "Special Brew",
    "ENERGY DRINK": "Recovery / Energy Drinks",
    "ES KOPI SUSU AREN": "Coffee - Pre & Post Game",
    "ES KOPI SUSU CREMA": "Coffee - Pre & Post Game",
    "EXTRA SHOT": "Retail / Add-on (Non-Menu)",
    "FRENCH FRIES": "Flavoured Fries",
    "FRIES CHEESE": "Flavoured Fries",
    "FRIES TRUFFLE": "Flavoured Fries",
    "HAZELNUT LATTE": "Coffee - Flavour Mode",
    "ICE TEA": "Non-Coffee - Recovery Mode",
    "ICE TEA BESAR": "Non-Coffee - Recovery Mode",
    "ICE TEA KECIL": "Non-Coffee - Recovery Mode",
    "ISOTONIC DRINK": "Recovery / Energy Drinks",
    "LEMON TEA": "Non-Coffee - Recovery Mode",
    "LYCHEE TEA": "Non-Coffee - Recovery Mode",
    "MATCHA LATTE": "Non-Coffee - Recovery Mode",
    "MINERAL WATER": "Retail / Add-on (Non-Menu)",
    "MOCHA": "Coffee - Flavour Mode",
    "NASI AYAM GEPREK": "Power Food",
    "NASI GORENG": "Power Food",
    "PEACH TEA": "Non-Coffee - Recovery Mode",
    "RED VELVET": "Non-Coffee - Recovery Mode",
    "ROTI BAKAR COKLAT": "Toast",
    "TARO LATTE": "Non-Coffee - Recovery Mode",
    "VANILLA LATTE": "Coffee - Flavour Mode",
}

# Rasio HPP (Estimasi Beban Pokok Penjualan) per Kategori
HPP_RATIO_MAP = {
    "Coffee - Pre & Post Game": 0.675,
    "Coffee - Flavour Mode": 0.675,
    "Special Brew": 0.40,               # V60 / Manual Brew (Margin 60%, HPP 40%)
    "Non-Coffee - Recovery Mode": 0.675,
    "Toast": 0.675,
    "Power Food": 0.675,
    "Flavoured Fries": 0.675,
    "Recovery / Energy Drinks": 0.675,
    "Retail / Add-on (Non-Menu)": 0.675,
    "Bottled Signature Coffee": 0.675,
    "Manual / Non-Menu Entry": 0.675,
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

