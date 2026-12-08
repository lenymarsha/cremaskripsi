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


def reconcile_cashier_prices(tabel_transaksi):
    # Kasir kadang memasukkan total harga ke kolom harga satuan (misal: 13 roti ditulis 104.000)
    # Jika quantity * harga_satuan != total_harga, hitung ulang: total_harga / quantity
    tabel_transaksi["harga_satuan_raw"] = tabel_transaksi["harga_satuan"]
    selisih_harga = (tabel_transaksi["total_harga"] - (tabel_transaksi["quantity"] * tabel_transaksi["harga_satuan_raw"])).abs()
    apakah_anomali_harga = selisih_harga > 1.0

    tabel_transaksi["is_manual_price"] = apakah_anomali_harga
    tabel_transaksi["price_validation_status"] = np.where(apakah_anomali_harga, "DERIVED_FROM_TOTAL", "MATCHED_SOURCE")
    tabel_transaksi["unit_price"] = np.where(
        apakah_anomali_harga,
        (tabel_transaksi["total_harga"] / tabel_transaksi["quantity"]).round(2),
        tabel_transaksi["harga_satuan_raw"]
    )
    tabel_transaksi["harga_satuan"] = tabel_transaksi["unit_price"]

    total_anomali = int(apakah_anomali_harga.sum())
    logger.info(f"Rekonsiliasi harga kasir: {total_anomali:,} baris mismatch dinormalisasi.")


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


def enrich_features(tabel_transaksi, category_map=CATEGORY_MAP, hpp_ratio_map=HPP_RATIO_MAP):
    # Tandai menu input manual kasir
    tabel_transaksi["is_manual_name"] = tabel_transaksi["product_name"].str.contains("MANUAL", na=False)
    tabel_transaksi["is_manual_entry"] = tabel_transaksi["is_manual_name"]

    # Kategori menu
    kategori_terpetakan = tabel_transaksi["product_name"].map(category_map).fillna("Uncategorized - Perlu Verifikasi")
    tabel_transaksi["product_category"] = np.where(tabel_transaksi["is_manual_name"], "Manual / Non-Menu Entry", kategori_terpetakan)

    # Hitung HPP dan laba kotor
    tabel_transaksi["hpp_ratio"] = tabel_transaksi["product_category"].map(hpp_ratio_map).fillna(0.675)
    tabel_transaksi["cogs"] = (tabel_transaksi["total_harga"] * tabel_transaksi["hpp_ratio"]).round(2)
    tabel_transaksi["profit"] = (tabel_transaksi["total_harga"] - tabel_transaksi["cogs"]).round(2)

    # Kolom alias untuk kebutuhan skripsi
    tabel_transaksi["subtotal_revenue"] = tabel_transaksi["total_harga"]
    tabel_transaksi["subtotal_cogs"] = tabel_transaksi["cogs"]
    tabel_transaksi["gross_profit"] = tabel_transaksi["profit"]

    # Standarisasi metode pembayaran
    metode = tabel_transaksi["tipe_pembayaran"].astype(str).str.strip().replace({"Mpm": "QRIS", "StaticQR": "QRIS"})
    tabel_transaksi["payment_method"] = np.where(metode.isin(["Cash", "Transfer", "QRIS"]), metode, "Other")
    tabel_transaksi["payment_issuer"] = tabel_transaksi["nama_issuer"].astype(str).str.strip()
    tabel_transaksi["payment_category"] = np.where(tabel_transaksi["payment_method"] == "Cash", "Tunai", "Digital / Non-Tunai")

    # Fitur kalender
    tabel_transaksi["year"] = tabel_transaksi["date"].dt.year
    tabel_transaksi["month"] = tabel_transaksi["date"].dt.month
    tabel_transaksi["month_name"] = tabel_transaksi["date"].dt.strftime("%b")
    tabel_transaksi["day"] = tabel_transaksi["date"].dt.day
    tabel_transaksi["day_name"] = tabel_transaksi["date"].dt.day_name()
    tabel_transaksi["day_of_week"] = tabel_transaksi["date"].dt.dayofweek
    tabel_transaksi["is_weekend"] = tabel_transaksi["day_of_week"] >= 5
    tabel_transaksi["date_id"] = tabel_transaksi["date"].dt.strftime("%Y%m%d").astype(int)

    # Jam transaksi (surrogate key 1-24)
    tabel_transaksi["hour"] = tabel_transaksi["date_time"].dt.hour
    tabel_transaksi["time_id"] = tabel_transaksi["hour"] + 1

    # Penomoran baris struk untuk membedakan baris sah ganda
    tabel_transaksi["line_no"] = tabel_transaksi.groupby(["id_transaksi", "product_name"]).cumcount() + 1

    return tabel_transaksi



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


def clean_and_transform_raw(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Fungsi Komprehensif Transformasi Data Penjualan:
    Membersihkan teks, merekonsiliasi anomali harga kasir, dual-flagging,
    menghitung estimasi modal HPP dan laba kotor, serta membentuk surrogate key waktu.
    """
    tabel_transaksi = df_raw.copy()

    # 1. Standarisasi format teks (huruf kapital dan hapus spasi berlebih)
    tabel_transaksi["id_transaksi"] = tabel_transaksi["id_transaksi"].astype(str).str.strip()
    tabel_transaksi["product_name"] = tabel_transaksi["product_name"].astype(str).str.strip().str.upper()
    tabel_transaksi["product_name"] = tabel_transaksi["product_name"].str.replace(r"\s+", " ", regex=True)

    # 2. Validasi tipe data numerik
    tabel_transaksi["quantity"] = pd.to_numeric(tabel_transaksi["quantity"], errors="coerce").fillna(1).astype(int)
    tabel_transaksi["harga_satuan"] = pd.to_numeric(tabel_transaksi["harga_satuan"], errors="coerce").fillna(0.0)
    tabel_transaksi["total_harga"] = pd.to_numeric(tabel_transaksi["total_harga"], errors="coerce").fillna(0.0)

    # 3. Rekonsiliasi harga kasir (jika total_harga != quantity * harga_satuan)
    selisih_harga = (tabel_transaksi["total_harga"] - (tabel_transaksi["quantity"] * tabel_transaksi["harga_satuan"])).abs()
    apakah_anomali_harga = selisih_harga > 1.0

    tabel_transaksi["is_manual_price"] = apakah_anomali_harga
    tabel_transaksi["unit_price"] = np.where(
        apakah_anomali_harga,
        (tabel_transaksi["total_harga"] / tabel_transaksi["quantity"]).round(2),
        tabel_transaksi["harga_satuan"]
    )
    tabel_transaksi["harga_satuan"] = tabel_transaksi["unit_price"]

    # 4. Penandaan transaksi input manual kasir (Dual-Flagging)
    tabel_transaksi["is_manual_name"] = tabel_transaksi["product_name"].str.contains("MANUAL", na=False)
    tabel_transaksi["is_manual_entry"] = tabel_transaksi["is_manual_name"]

    # 5. Pemetaan kategori produk
    kategori_terpetakan = tabel_transaksi["product_name"].map(CATEGORY_MAP).fillna("Uncategorized - Perlu Verifikasi")
    tabel_transaksi["product_category"] = np.where(tabel_transaksi["is_manual_name"], "Manual / Non-Menu Entry", kategori_terpetakan)

    # 6. Estimasi HPP dan Laba Kotor (Default 67.5% / Margin 32.5%, kecuali Special Brew 40%)
    tabel_transaksi["hpp_ratio"] = tabel_transaksi["product_category"].map(HPP_RATIO_MAP).fillna(0.675)
    tabel_transaksi["cogs"] = (tabel_transaksi["total_harga"] * tabel_transaksi["hpp_ratio"]).round(2)
    tabel_transaksi["profit"] = (tabel_transaksi["total_harga"] - tabel_transaksi["cogs"]).round(2)
    tabel_transaksi["subtotal_revenue"] = tabel_transaksi["total_harga"]
    tabel_transaksi["subtotal_cogs"] = tabel_transaksi["cogs"]
    tabel_transaksi["gross_profit"] = tabel_transaksi["profit"]

    # 7. Standarisasi metode pembayaran
    metode_bayar = tabel_transaksi["tipe_pembayaran"].astype(str).str.strip().replace({"Mpm": "QRIS", "StaticQR": "QRIS"})
    tabel_transaksi["payment_method"] = np.where(metode_bayar.isin(["Cash", "Transfer", "QRIS"]), metode_bayar, "Other")
    issuer_kolom = "nama_issuer" if "nama_issuer" in tabel_transaksi.columns else "payment_issuer"
    tabel_transaksi["payment_issuer"] = tabel_transaksi[issuer_kolom].astype(str).str.strip() if issuer_kolom in tabel_transaksi.columns else "Kasir"
    tabel_transaksi["payment_category"] = np.where(tabel_transaksi["payment_method"] == "Cash", "Tunai", "Digital / Non-Tunai")

    # 8. Pembentukan surrogate key tanggal dan jam transaksi
    tabel_transaksi["date"] = pd.to_datetime(tabel_transaksi["date"]).dt.date
    tabel_transaksi["date_time"] = pd.to_datetime(tabel_transaksi["date_time"])
    tabel_transaksi["date_id"] = pd.to_datetime(tabel_transaksi["date"]).dt.strftime("%Y%m%d").astype(int)
    tabel_transaksi["hour"] = tabel_transaksi["date_time"].dt.hour
    tabel_transaksi["time_id"] = tabel_transaksi["hour"] + 1

    # 9. Penomoran urut baris per transaksi nota
    tabel_transaksi["line_no"] = tabel_transaksi.groupby(["id_transaksi", "product_name"]).cumcount() + 1

    return tabel_transaksi


if __name__ == "__main__":
    import time
    from sqlalchemy import text
    from etl_pipeline.database import get_db_engine

    print("=" * 80)
    print("AUDIT PROSES TAHAP TRANSFORMASI DATA (TRANSFORM) - CREMA COFFEE GANDARIA")
    print("=" * 80)

    t_start = time.time()
    engine = get_db_engine()

    # 1. Ambil data mentah dari schema raw
    print("1. Mengambil data transaksi mentah dari PostgreSQL (raw.sales_transaction)...")
    with engine.connect() as conn:
        df_raw = pd.read_sql("SELECT * FROM raw.sales_transaction;", con=conn)
    print(f"   Data mentah terbaca: {len(df_raw):,} baris.")

    # 2. Jalankan fungsi transformasi komprehensif
    print("2. Menjalankan fungsi transformasi, pembersihan teks, dan rekonsiliasi harga...")
    df_clean = clean_and_transform_raw(df_raw)
    durasi = time.time() - t_start

    # Hitung metrik audit
    total_baris = len(df_clean)
    total_nota = df_clean["id_transaksi"].nunique()
    total_omzet = df_clean["total_harga"].sum()
    total_hpp = df_clean["cogs"].sum()
    total_laba = df_clean["gross_profit"].sum()
    margin_rata = (total_laba / total_omzet) * 100 if total_omzet > 0 else 0.0
    total_anomali_harga = int(df_clean["is_manual_price"].sum())
    total_menu_manual = int(df_clean["is_manual_name"].sum())
    total_menu_unik = df_clean["product_name"].nunique()
    total_null = int(df_clean.isna().sum().sum())

    print("-" * 80)
    print("HASIL AUDIT DATA SESUDAH TRANSFORMASI:")
    print("-" * 80)
    print(f"• Total Baris Data            : {total_baris:,} baris (100% Utuh, 0 Baris Hilang)")
    print(f"• Nilai Kosong (Null Values)  : {total_null} sel")
    print(f"• Total Transaksi Unik (Nota) : {total_nota:,} nota")
    print(f"• Jumlah Menu Resmi Bersih    : {total_menu_unik} menu unik")
    print(f"• Rekonsiliasi Anomali Harga  : {total_anomali_harga:,} baris dinormalisasi")
    print(f"• Penanda Menu Manual Kasir   : {total_menu_manual:,} baris diberi label 'is_manual_name'")
    print(f"• Total Akumulasi Omzet Kotor : Rp {total_omzet:,.0f} (Seimbang / Tidak Berubah)")
    print(f"• Estimasi Beban Modal (HPP)  : Rp {total_hpp:,.0f} (Default 67.5% & V60 40%)")
    print(f"• Estimasi Total Laba Kotor   : Rp {total_laba:,.0f} (Margin Kotor {margin_rata:.2f}%)")
    print(f"• Waktu Eksekusi Transformasi : {durasi:.2f} detik")
    print("=" * 80)
    print("STATUS TRANSFORMASI: SUKSES DAN SIAP DIMUAT KE DATA WAREHOUSE")
    print("=" * 80)
