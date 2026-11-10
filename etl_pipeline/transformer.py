import logging
import pandas as pd
import numpy as np

from etl_pipeline.config import CATEGORY_MAP, HPP_RATIO_MAP, SEASONAL_MENU_ITEMS

logger = logging.getLogger(__name__)

# Kolom yang wajib ada isinya
CRITICAL_COLUMNS = [
    "id_transaksi", "date_time", "date", "product_name", "quantity",
    "harga_satuan", "total_harga", "tipe_pembayaran", "nama_issuer"
]


def validate_required_values(df):
    for kolom in CRITICAL_COLUMNS:
        if df[kolom].isna().any():
            jumlah = int(df[kolom].isna().sum())
            raise ValueError(f"Kolom '{kolom}' memiliki {jumlah} data kosong.")


def clean_text_columns(df):
    df["id_transaksi"] = df["id_transaksi"].astype(str).str.strip()
    df["product_name"] = df["product_name"].astype(str).str.strip().str.upper()
    df["product_name"] = df["product_name"].str.replace(r"\s+", " ", regex=True)


def validate_numbers_and_dates(df):
    for kolom in ["quantity", "harga_satuan", "total_harga"]:
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce")
        if df[kolom].isna().any():
            raise ValueError(f"Ada nilai bukan angka pada kolom '{kolom}'.")

    if (df["quantity"] <= 0).any():
        raise ValueError("Quantity harus bernilai positif.")
    df["quantity"] = df["quantity"].astype(int)

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["date_time"] = pd.to_datetime(df["date_time"], errors="coerce")
    if df["date"].isna().any() or df["date_time"].isna().any():
        raise ValueError("Format tanggal pada kolom date/date_time tidak valid.")


def reconcile_cashier_prices(df):
    # Kasir kadang memasukkan total harga ke kolom harga satuan (misal: 13 roti ditulis 104.000)
    # Jika quantity * harga_satuan != total_harga, hitung ulang: total_harga / quantity
    df["harga_satuan_raw"] = df["harga_satuan"]
    selisih = (df["total_harga"] - (df["quantity"] * df["harga_satuan_raw"])).abs()
    ada_mismatch = selisih > 1.0

    df["is_manual_price"] = ada_mismatch
    df["price_validation_status"] = np.where(ada_mismatch, "DERIVED_FROM_TOTAL", "MATCHED_SOURCE")
    df["unit_price"] = np.where(
        ada_mismatch,
        (df["total_harga"] / df["quantity"]).round(2),
        df["harga_satuan_raw"]
    )
    df["harga_satuan"] = df["unit_price"]

    jumlah_mismatch = int(ada_mismatch.sum())
    logger.info(f"Rekonsiliasi harga kasir: {jumlah_mismatch:,} baris mismatch dinormalisasi.")


def clean_data(df_raw):
    df = df_raw.copy()
    validate_required_values(df)

    menu_awal = df["product_name"].nunique()
    clean_text_columns(df)
    menu_bersih = df["product_name"].nunique()
    logger.info(f"Standarisasi nama produk: {menu_awal} -> {menu_bersih} menu unik.")

    validate_numbers_and_dates(df)
    reconcile_cashier_prices(df)
    return df


def enrich_features(df, category_map=CATEGORY_MAP, hpp_ratio_map=HPP_RATIO_MAP):
    # Tandai menu input manual kasir
    df["is_manual_name"] = df["product_name"].str.contains("MANUAL", na=False)
    df["is_manual_entry"] = df["is_manual_name"]

    # Kategori menu
    kategori = df["product_name"].map(category_map).fillna("Uncategorized - Perlu Verifikasi")
    df["product_category"] = np.where(df["is_manual_name"], "Manual / Non-Menu Entry", kategori)

    # Hitung HPP dan laba kotor
    df["hpp_ratio"] = df["product_category"].map(hpp_ratio_map).fillna(0.675)
    df["cogs"] = (df["total_harga"] * df["hpp_ratio"]).round(2)
    df["profit"] = (df["total_harga"] - df["cogs"]).round(2)

    # Kolom alias untuk kebutuhan skripsi
    df["subtotal_revenue"] = df["total_harga"]
    df["subtotal_cogs"] = df["cogs"]
    df["gross_profit"] = df["profit"]

    # Standarisasi metode pembayaran
    metode = df["tipe_pembayaran"].astype(str).str.strip().replace({"Mpm": "QRIS", "StaticQR": "QRIS"})
    df["payment_method"] = np.where(metode.isin(["Cash", "Transfer", "QRIS"]), metode, "Other")
    df["payment_issuer"] = df["nama_issuer"].astype(str).str.strip()
    df["payment_category"] = np.where(df["payment_method"] == "Cash", "Tunai", "Digital / Non-Tunai")

    # Fitur kalender
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b")
    df["day"] = df["date"].dt.day
    df["day_name"] = df["date"].dt.day_name()
    df["day_of_week"] = df["date"].dt.dayofweek
    df["is_weekend"] = df["day_of_week"] >= 5
    df["date_id"] = df["date"].dt.strftime("%Y%m%d").astype(int)

    # Jam transaksi (surrogate key 1-24)
    df["hour"] = df["date_time"].dt.hour
    df["time_id"] = df["hour"] + 1

    # Penomoran baris struk untuk membedakan baris sah ganda
    df["line_no"] = df.groupby(["id_transaksi", "product_name"]).cumcount() + 1

    return df


def build_dim_date(df):
    kolom = [
        "date_id", "date", "year", "month", "month_name",
        "day", "day_name", "day_of_week", "is_weekend"
    ]
    return df[kolom].drop_duplicates(subset=["date_id"]).sort_values("date_id").reset_index(drop=True)


def build_dim_time():
    # Buat tabel 24 jam dengan pembagian sesi
    jam_list = list(range(0, 24))
    sesi_list = []
    for jam in jam_list:
        if 8 <= jam <= 11:
            sesi_list.append("Pagi (08:00 - 11:59)")
        elif 12 <= jam <= 14:
            sesi_list.append("Siang (12:00 - 14:59)")
        elif 15 <= jam <= 17:
            sesi_list.append("Sore (15:00 - 17:59)")
        elif 18 <= jam <= 22:
            sesi_list.append("Malam (18:00 - 22:00)")
        else:
            sesi_list.append("Dini Hari")

    return pd.DataFrame({
        "time_id": [j + 1 for j in jam_list],
        "hour": jam_list,
        "time_of_day": sesi_list
    })


def build_dim_product(df, hpp_ratio_map=HPP_RATIO_MAP):
    def cari_harga_katalog(s):
        modus = s.mode()
        return modus.iloc[0] if len(modus) > 0 else s.median()

    katalog_harga = df.groupby("product_name")["unit_price"].apply(cari_harga_katalog).round(2)

    dim = df[["product_name", "product_category", "is_manual_entry"]].drop_duplicates(subset=["product_name"]).sort_values("product_name").reset_index(drop=True)
    dim["catalog_price"] = dim["product_name"].map(katalog_harga).fillna(0.0)

    rasio_hpp = dim["product_category"].map(hpp_ratio_map).fillna(0.675)
    dim["hpp_estimate"] = (dim["catalog_price"] * rasio_hpp).round(2)
    dim["unit_margin"] = (dim["catalog_price"] - dim["hpp_estimate"]).round(2)
    dim["is_seasonal"] = dim["product_name"].isin(SEASONAL_MENU_ITEMS)

    # Klasifikasi Tipe Menu (Flagging Resmi untuk Owner & Skripsi)
    def tentukan_tipe_menu(row):
        if row["is_manual_entry"]:
            return "Input Manual Kasir"
        if row["is_seasonal"]:
            return "Menu Seasonal"
        if row["product_category"] == "Retail / Add-on (Non-Menu)" or row["product_name"] == "ALL ROTI ANEKA RASA":
            return "Menu Add-on / Retail"
        return "Menu Resmi (F&B)"

    dim["menu_type"] = dim.apply(tentukan_tipe_menu, axis=1)
    dim.insert(0, "product_id", range(1, len(dim) + 1))
    return dim


def build_dim_payment(df):
    kolom = ["payment_method", "payment_issuer", "payment_category"]
    dim = df[kolom].drop_duplicates().sort_values(["payment_method", "payment_issuer"]).reset_index(drop=True)
    dim.insert(0, "payment_id", range(1, len(dim) + 1))
    return dim


def build_fact_sales(df, dim_product, dim_payment):
    # Hubungkan foreign key produk dan pembayaran
    fact = df.merge(dim_product[["product_id", "product_name"]], on="product_name", how="left")
    fact = fact.merge(dim_payment[["payment_id", "payment_method", "payment_issuer"]], on=["payment_method", "payment_issuer"], how="left")

    kolom_fakta = [
        "id_transaksi", "date_id", "time_id", "product_id", "payment_id",
        "quantity", "unit_price",
        "total_harga", "subtotal_revenue",
        "cogs", "subtotal_cogs",
        "profit", "gross_profit",
        "is_manual_entry", "is_manual_name", "is_manual_price",
        "line_no"
    ]
    fact = fact[kolom_fakta].reset_index(drop=True)
    fact.insert(0, "sales_item_id", range(1, len(fact) + 1))
    return fact


def transform_data(df_raw, category_map=CATEGORY_MAP, hpp_ratio_map=HPP_RATIO_MAP):
    logger.info("[TRANSFORM] Memulai pembersihan data dan pembentukan star schema...")

    stats_before = {
        "stage": "SEBELUM TRANSFORM",
        "total_rows": int(len(df_raw)),
        "total_nulls": int(df_raw.isnull().sum().sum()),
        "total_duplicates": int(df_raw.duplicated().sum()),
        "unique_transactions": int(df_raw["id_transaksi"].nunique()) if "id_transaksi" in df_raw.columns else 0,
        "unique_products": int(df_raw["product_name"].nunique()) if "product_name" in df_raw.columns else 0,
    }

    # 1. Bersihkan dan perkaya data
    df_clean = clean_data(df_raw)
    df_enriched = enrich_features(df_clean, category_map, hpp_ratio_map)

    stats_after = {
        "stage": "SESUDAH TRANSFORM",
        "total_rows": int(len(df_enriched)),
        "total_nulls": int(df_enriched.isnull().sum().sum()),
        "total_duplicates": int(df_enriched.duplicated().sum()),
        "unique_transactions": int(df_enriched["id_transaksi"].nunique()) if "id_transaksi" in df_enriched.columns else 0,
        "unique_products": int(df_enriched["product_name"].nunique()) if "product_name" in df_enriched.columns else 0,
    }

    # 2. Buat tabel dimensi dan fakta
    dim_date = build_dim_date(df_enriched)
    dim_time = build_dim_time()
    dim_product = build_dim_product(df_enriched, hpp_ratio_map)
    dim_payment = build_dim_payment(df_enriched)
    fact_sales = build_fact_sales(df_enriched, dim_product, dim_payment)

    # Siapkan data staging
    kolom_staging = [
        "id_transaksi", "date_time", "date", "date_id", "time_id",
        "product_name", "product_category",
        "quantity", "unit_price",
        "total_harga", "subtotal_revenue",
        "cogs", "subtotal_cogs",
        "profit", "gross_profit",
        "payment_method", "payment_issuer",
        "is_manual_entry", "is_manual_name", "is_manual_price"
    ]
    df_staging = df_enriched[[c for c in kolom_staging if c in df_enriched.columns]]

    unmapped = int((df_enriched["product_category"] == "Uncategorized - Perlu Verifikasi").sum())
    quality_report = {
        "rows": int(len(df_enriched)),
        "orders": int(df_enriched["id_transaksi"].nunique()),
        "revenue": float(df_enriched["total_harga"].sum()),
        "cogs": float(df_enriched["cogs"].sum()),
        "profit": float(df_enriched["profit"].sum()),
        "manual_entries": int(df_enriched["is_manual_entry"].sum()),
        "manual_names": int(df_enriched["is_manual_name"].sum()),
        "manual_prices": int(df_enriched["is_manual_price"].sum()),
        "unmapped_products": unmapped,
        "payment_methods": int(df_enriched["payment_method"].nunique()),
    }

    stats_summary = pd.DataFrame([stats_before, stats_after], index=["Sebelum", "Sesudah"])

    return {
        "df_staging": df_staging,
        "dim_date": dim_date,
        "dim_time": dim_time,
        "dim_product": dim_product,
        "dim_payment": dim_payment,
        "fact_sales": fact_sales,
        "stats_summary": stats_summary,
        "quality_report": quality_report,
    }


class SalesTransformer:
    def __init__(self, category_map=CATEGORY_MAP, hpp_ratio_map=HPP_RATIO_MAP):
        self.category_map = category_map
        self.hpp_ratio_map = hpp_ratio_map

    def transform(self, df_raw):
        return transform_data(df_raw, self.category_map, self.hpp_ratio_map)
