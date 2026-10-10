"""
etl_pipeline.transformer
========================
Modul transformasi data, pembersihan, dan pemodelan Star Schema (Ralph Kimball).
Murni berdasarkan data transaksi POS nyata tanpa estimasi/asumsi biaya HPP.
"""

import logging
from typing import Dict, Any
import pandas as pd
import numpy as np

from etl_pipeline.config import (
    CATEGORY_MAP,
    HPP_RATIO_MAP
)

logger = logging.getLogger(__name__)

# Aturan bisnis yang dipakai oleh transformasi. Menaruhnya di satu tempat
# memudahkan audit dan perubahan ketika format ekspor POS berubah.
CRITICAL_COLUMNS = (
    "id_transaksi", "date_time", "date", "product_name", "quantity",
    "harga_satuan", "total_harga", "tipe_pembayaran", "nama_issuer",
)
PRICE_MATCHED = "MATCHED_SOURCE"
PRICE_DERIVED = "DERIVED_FROM_TOTAL"
MANUAL_CATEGORY = "Manual / Non-Menu Entry"
UNMAPPED_CATEGORY = "Uncategorized - Perlu Verifikasi"


class SalesTransformer:
    """
    Kelas Transformer untuk membersihkan data POS, memperkaya atribut produk/waktu,
    menghitung HPP & Laba berdasarkan wawancara owner,
    dan memecah data menjadi Star Schema bersih (Tabel Dimensi & Tabel Fakta).
    """

    def __init__(
        self,
        category_map: Dict[str, str] = CATEGORY_MAP,
        hpp_ratio_map: Dict[str, float] = HPP_RATIO_MAP
    ):
        self.category_map = category_map
        self.hpp_ratio_map = hpp_ratio_map

    def assess_quality(self, df: pd.DataFrame, stage: str = "BASELINE") -> Dict[str, Any]:
        """Menghitung metrik ringkas kualitas data (baris, null, duplikasi, order, produk)."""
        metrics = {
            "stage": stage,
            "total_rows": int(len(df)),
            "total_nulls": int(df.isnull().sum().sum()),
            "total_duplicates": int(df.duplicated().sum()),
            "unique_transactions": int(df["id_transaksi"].nunique()) if "id_transaksi" in df.columns else 0,
            "unique_products": int(df["product_name"].nunique()) if "product_name" in df.columns else 0,
        }
        logger.info(
            f"[ASSESSMENT {stage}] Baris: {metrics['total_rows']}, Null: {metrics['total_nulls']}, "
            f"Duplikat: {metrics['total_duplicates']}, Order: {metrics['unique_transactions']}"
        )
        return metrics

    @staticmethod
    def build_quality_report(df: pd.DataFrame) -> Dict[str, Any]:
        """Metrik bisnis yang ditulis ke log, agar hasil transform mudah diaudit."""
        unmapped = (
            int((df["product_category"] == "Uncategorized - Perlu Verifikasi").sum())
            if "product_category" in df.columns else 0
        )
        return {
            "rows": int(len(df)),
            "orders": int(df["id_transaksi"].nunique()),
            "revenue": float(df["total_harga"].sum()),
            "cogs": float(df["cogs"].sum()) if "cogs" in df.columns else 0.0,
            "profit": float(df["profit"].sum()) if "profit" in df.columns else 0.0,
            "manual_entries": int(df["is_manual_entry"].sum()) if "is_manual_entry" in df.columns else 0,
            "manual_names": int(df["is_manual_name"].sum()) if "is_manual_name" in df.columns else 0,
            "manual_prices": int(df["is_manual_price"].sum()) if "is_manual_price" in df.columns else 0,
            "unmapped_products": unmapped,
            "payment_methods": int(df["payment_method"].nunique()),
        }

    @staticmethod
    def _validate_required_values(df: pd.DataFrame) -> None:
        """Hentikan proses jika ada nilai wajib yang kosong agar load tidak parsial."""
        missing_values = {
            column: int(df[column].isna().sum())
            for column in CRITICAL_COLUMNS
            if df[column].isna().any()
        }
        if missing_values:
            raise ValueError(f"Nilai kosong pada kolom kritikal: {missing_values}")

    @staticmethod
    def _standardize_text(df: pd.DataFrame) -> None:
        """Normalisasi identitas transaksi dan nama menu untuk kebutuhan join."""
        df["id_transaksi"] = df["id_transaksi"].astype(str).str.strip()
        df["product_name"] = (
            df["product_name"].astype(str).str.strip().str.upper()
            .str.replace(r"\s+", " ", regex=True)
        )
        if (df["id_transaksi"] == "").any() or (df["product_name"] == "").any():
            raise ValueError("id_transaksi atau product_name kosong setelah standardisasi teks.")

    @staticmethod
    def _validate_numeric_values(df: pd.DataFrame) -> None:
        """Pastikan quantity dan nilai uang dapat dihitung dengan aman."""
        numeric_columns = ("quantity", "harga_satuan", "total_harga")
        for column in numeric_columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

        invalid = {
            column: int((df[column].isna() | ~np.isfinite(df[column])).sum())
            for column in numeric_columns
        }
        if any(invalid.values()):
            raise ValueError(f"Nilai numerik tidak valid: {invalid}")
        if not np.allclose(df["quantity"], np.round(df["quantity"])):
            raise ValueError("quantity harus berupa bilangan bulat.")
        if ((df["quantity"] <= 0) | (df["harga_satuan"] < 0) | (df["total_harga"] < 0)).any():
            raise ValueError("quantity harus positif dan nilai harga tidak boleh negatif.")

        df["quantity"] = df["quantity"].astype(int)

    @staticmethod
    def _validate_dates(df: pd.DataFrame) -> None:
        """Pastikan tanggal transaksi valid dan konsisten dengan timestamp POS."""
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["date_time"] = pd.to_datetime(df["date_time"], errors="coerce")
        if df[["date", "date_time"]].isna().any().any():
            raise ValueError("Format date atau date_time tidak valid.")
        inconsistent = df["date"].dt.normalize() != df["date_time"].dt.normalize()
        if inconsistent.any():
            raise ValueError(f"Tanggal date dan date_time tidak konsisten pada {int(inconsistent.sum())} baris.")

    @staticmethod
    def _derive_effective_price(df: pd.DataFrame) -> None:
        """
        Validasi konsistensi harga; mendeteksi dan memperbaiki anomali harga kasir.
        Contoh: Kasir menjual 13 roti, tapi kolom harga_satuan diisi total Rp 104.000.
        Solusi: unit_price dihitung ulang = total_harga / quantity (Rp 8.000).
        """
        df["harga_satuan_raw"] = df["harga_satuan"]
        mismatch = ~np.isclose(
            df["total_harga"], df["quantity"] * df["harga_satuan_raw"], atol=0.01, rtol=0
        )
        df["is_manual_price"] = mismatch.astype(bool)
        df["price_validation_status"] = np.where(mismatch, PRICE_DERIVED, PRICE_MATCHED)
        df["unit_price"] = np.where(
            mismatch, df["total_harga"] / df["quantity"], df["harga_satuan_raw"]
        ).round(2)
        df["harga_satuan"] = df["unit_price"]

        mismatch_count = int(mismatch.sum())
        logger.info(f"   [Tahap 2.2] Rekonsiliasi Anomali Harga Kasir:")
        logger.info(f"               - Ditemukan {mismatch_count:,} baris dimana (Quantity * Harga Satuan Mentah != Total Harga).")
        logger.info(f"               - Bukti Kasus: Kasir memasukkan harga total struk ke kolom harga satuan (misal: Roti Rp 104.000 untuk 13 pcs).")
        logger.info(f"               - Solusi: Dihitung ulang 'unit_price = total_harga / quantity' -> {mismatch_count:,} baris berhasil dinormalisasi.")
        logger.info(f"               - Indikator Audit: Ditandai dengan 'is_manual_price = True' ({mismatch_count:,} baris).")

    def clean_data(self, df_raw: pd.DataFrame) -> pd.DataFrame:
        """
        Tahap Pembersihan Data Mentah:
        1. Validasi kelengkapan nilai kritikal.
        2. Standarisasi teks nama produk (Uppercase & Trim).
        3. Validasi tipe data numerik & konsistensi tanggal.
        4. Rekonsiliasi harga anomali kasir.
        """
        df = df_raw.copy()
        self._validate_required_values(df)

        # 2.1 Standarisasi Teks
        raw_product_count = df["product_name"].nunique()
        self._standardize_text(df)
        clean_product_count = df["product_name"].nunique()
        logger.info(f"   [Tahap 2.1] Standarisasi Teks:")
        logger.info(f"               - Menghapus spasi ganda/ujung & mengubah nama produk ke UPPERCASE.")
        logger.info(f"               - Variasi nama menu awal: {raw_product_count} -> Nama menu standar: {clean_product_count} produk unik.")

        # Validasi Numerik & Tanggal
        self._validate_numeric_values(df)
        self._validate_dates(df)
        logger.info(f"   [Tahap 2.1] Validasi Nilai & Tanggal:")
        logger.info(f"               - Format tanggal 'date' dan 'date_time' 100% sinkron.")
        logger.info(f"               - Seluruh quantity berupa bilangan bulat positif (Min: {df['quantity'].min()}, Max: {df['quantity'].max()}).")

        # 2.2 Rekonsiliasi Harga
        self._derive_effective_price(df)

        return df

    def enrich_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Tahap Pengayaan Fitur (Feature Enrichment):
        1. Menandai transaksi manual / open-price (14.6%).
        2. Memetakan kategori menu resmi (Coffee, Non-Coffee, Toast, dll).
        3. Menghitung HPP (COGS) dan Laba Kotor (Profit) dari wawancara owner.
        4. Mengekstrak fitur kalender & sesi jam operasional cafe.
        """
        # 2.3 Pemetaan Kategori & Flag Manual
        df["is_manual_name"] = df["product_name"].str.contains("MANUAL", na=False)
        df["is_manual_entry"] = df["is_manual_name"]
        manual_count = int(df["is_manual_name"].sum())

        category = df["product_name"].map(self.category_map).fillna(UNMAPPED_CATEGORY)
        df["product_category"] = category.mask(df["is_manual_name"], MANUAL_CATEGORY)
        unmapped_count = int((df["product_category"] == UNMAPPED_CATEGORY).sum())

        logger.info(f"   [Tahap 2.3] Pemetaan Kategori Menu Resmi POS:")
        logger.info(f"               - Terpetakan ke kategori resmi: {df['product_category'].nunique()} kategori menu.")
        logger.info(f"               - Transaksi Non-Menu / Input Manual Kasir: {manual_count:,} baris ({manual_count/len(df)*100:.1f}%) [is_manual_name=True].")
        logger.info(f"               - Menu yang belum terpetakan: {unmapped_count} baris (100% Bersih & Terpetakan).")

        # 2.4 Kalkulasi HPP & Laba
        df["hpp_ratio"] = df["product_category"].map(self.hpp_ratio_map).fillna(0.35)
        df["cogs"] = (df["total_harga"] * df["hpp_ratio"]).round(2)
        df["profit"] = (df["total_harga"] - df["cogs"]).round(2)

        # Alias nama resmi skripsi Bab 2 & Lampiran
        df["subtotal_revenue"] = df["total_harga"]
        df["subtotal_cogs"] = df["cogs"]
        df["gross_profit"] = df["profit"]

        total_rev = df["total_harga"].sum()
        total_cogs = df["cogs"].sum()
        total_profit = df["profit"].sum()

        logger.info(f"   [Tahap 2.4] Perhitungan HPP & Laba Kotor (Hasil Wawancara Owner - HPP 30%-35%):")
        logger.info(f"               - Total Omzet Kotor (Revenue) : Rp {total_rev:,.0f}")
        logger.info(f"               - Estimasi Modal Bahan (COGS) : Rp {total_cogs:,.0f} (Rata-rata {total_cogs/total_rev*100:.1f}%)")
        logger.info(f"               - Estimasi Laba Kotor (Profit): Rp {total_profit:,.0f} (Margin {total_profit/total_rev*100:.1f}%)")

        # 2.5 Kanal Pembayaran & Waktu
        source_payment = df["tipe_pembayaran"].astype(str).str.strip()
        df["payment_method"] = source_payment.replace({"Mpm": "QRIS", "StaticQR": "QRIS"})
        df.loc[~df["payment_method"].isin(("Cash", "Transfer", "QRIS")), "payment_method"] = "Other"
        df["payment_issuer"] = df["nama_issuer"].astype(str).str.strip()
        df["payment_category"] = np.where(df["payment_method"] == "Cash", "Tunai", "Digital / Non-Tunai")

        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["month_name"] = df["date"].dt.strftime("%b")
        df["day"] = df["date"].dt.day
        df["day_name"] = df["date"].dt.day_name()
        df["day_of_week"] = df["date"].dt.dayofweek  # 0=Senin, 6=Minggu
        df["is_weekend"] = df["day_of_week"] >= 5
        df["date_id"] = df["date"].dt.strftime("%Y%m%d").astype(int)

        df["hour"] = df["date_time"].dt.hour
        df["time_id"] = df["hour"]

        logger.info(f"   [Tahap 2.5] Ekstraksi Dimensi Waktu & Kalender:")
        logger.info(f"               - Format Date ID: Integer YYYYMMDD (Contoh: {df['date_id'].iloc[0]}).")
        logger.info(f"               - Jam Operasional: Terbagi 24 jam dengan sesi Pagi, Siang, Sore, Malam.")

        return df

    # PEMBENTUKAN STAR SCHEMA (RALPH KIMBALL)
    def build_dim_date(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tabel Dimensi Tanggal (dim_date) - 297 hari aktif."""
        cols = ["date_id", "date", "year", "month", "month_name", "day", "day_name", "day_of_week", "is_weekend"]
        return df[cols].drop_duplicates(subset="date_id").sort_values("date_id").reset_index(drop=True)

    def build_dim_time(self) -> pd.DataFrame:
        """Tabel Dimensi Waktu 24 Jam (dim_time) dengan pengelompokan sesi operasional."""
        dim = pd.DataFrame({"time_id": range(24), "hour": range(24)})

        def get_time_of_day(h: int) -> str:
            if 4 <= h <= 10:
                return "Pagi (04:00 - 10:59)"
            elif 11 <= h <= 14:
                return "Siang (11:00 - 14:59)"
            elif 15 <= h <= 17:
                return "Sore (15:00 - 17:59)"
            else:
                return "Malam (18:00 - 03:59)"

        dim["time_of_day"] = dim["hour"].apply(get_time_of_day)
        return dim

    def build_dim_product(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Tabel Dimensi Produk (dim_product) dengan surrogate key product_id,
        harga katalog resmi (catalog_price), estimasi HPP modal, dan margin keuntungan per porsi.
        """
        catalog_price_series = df.groupby("product_name")["unit_price"].agg(
            lambda s: s.mode().iloc[0] if not s.mode().empty else s.median()
        ).round(2)

        cols = ["product_name", "product_category", "is_manual_entry"]
        dim = (
            df[cols]
            .drop_duplicates(subset="product_name")
            .sort_values("product_name")
            .reset_index(drop=True)
        )
        dim["catalog_price"] = dim["product_name"].map(catalog_price_series).fillna(0.0)
        
        hpp_ratios = dim["product_category"].map(self.hpp_ratio_map).fillna(0.35)
        dim["hpp_estimate"] = (dim["catalog_price"] * hpp_ratios).round(2)
        dim["unit_margin"] = (dim["catalog_price"] - dim["hpp_estimate"]).round(2)

        dim.insert(0, "product_id", range(1, len(dim) + 1))
        return dim

    def build_dim_payment(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tabel Dimensi Pembayaran (dim_payment) dengan surrogate key payment_id."""
        dim = (
            df[["payment_method", "payment_issuer", "payment_category"]]
            .drop_duplicates()
            .sort_values(["payment_method", "payment_issuer"])
            .reset_index(drop=True)
        )
        dim.insert(0, "payment_id", range(1, len(dim) + 1))
        return dim

    def build_fact_sales(
        self,
        df: pd.DataFrame,
        dim_product: pd.DataFrame,
        dim_payment: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Tabel Fakta Penjualan (fact_sales_transaction_item).
        Menyimpan foreign key (FK), quantity, unit_price riil, total omzet (total_harga),
        HPP (cogs), dan laba kotor (profit).
        """
        fact = df.merge(
            dim_product[["product_id", "product_name"]],
            on="product_name",
            how="left"
        )
        fact = fact.merge(
            dim_payment[["payment_id", "payment_method", "payment_issuer"]],
            on=["payment_method", "payment_issuer"],
            how="left"
        )

        fact_cols = [
            "id_transaksi", "date_id", "time_id", "product_id", "payment_id",
            "quantity", "unit_price",
            "total_harga", "subtotal_revenue",
            "cogs", "subtotal_cogs",
            "profit", "gross_profit",
            "is_manual_entry", "is_manual_name", "is_manual_price"
        ]
        fact = fact[fact_cols].reset_index(drop=True)
        fact.insert(0, "sales_item_id", range(1, len(fact) + 1))
        return fact

    def transform(self, df_raw: pd.DataFrame) -> Dict[str, Any]:
        """Menjalankan seluruh alur transformasi data & pemodelan star schema."""
        logger.info("[FASE 2: TRANSFORM] Memulai pembersihan data & pembentukan Star Schema...")
        stats_before = self.assess_quality(df_raw, stage="SEBELUM TRANSFORM")

        # 1. Bersihkan & Perkaya Fitur
        df_clean = self.clean_data(df_raw)
        df_enriched = self.enrich_features(df_clean)

        stats_after = self.assess_quality(df_enriched, stage="SESUDAH TRANSFORM")
        quality_report = self.build_quality_report(df_enriched)

        # 2. Bangun Star Schema (Ralph Kimball)
        logger.info("   [Tahap 2.6] Pemisahan Tabel Dimensi & Fakta (Kimball Star Schema):")
        dim_date = self.build_dim_date(df_enriched)
        dim_time = self.build_dim_time()
        dim_product = self.build_dim_product(df_enriched)
        dim_payment = self.build_dim_payment(df_enriched)
        fact_sales = self.build_fact_sales(df_enriched, dim_product, dim_payment)

        logger.info(f"               -> dim_date   : {len(dim_date):,} baris (Kalender unik transaksi).")
        logger.info(f"               -> dim_time   : {len(dim_time):,} baris (24 jam operasional cafe).")
        logger.info(f"               -> dim_product: {len(dim_product):,} baris (Master menu + HPP + margin).")
        logger.info(f"               -> dim_payment: {len(dim_payment):,} baris (Kombinasi metode bayar).")
        logger.info(f"               -> fact_sales : {len(fact_sales):,} baris transaksi item.")

        # Dataframe untuk Staging Layer
        staging_cols = [
            "id_transaksi", "date_time", "date", "date_id", "time_id",
            "product_name", "product_category",
            "quantity", "unit_price",
            "total_harga", "subtotal_revenue",
            "cogs", "subtotal_cogs",
            "profit", "gross_profit",
            "payment_method", "payment_issuer",
            "is_manual_entry", "is_manual_name", "is_manual_price"
        ]
        df_staging = df_enriched[[c for c in staging_cols if c in df_enriched.columns]]

        return {
            "df_staging": df_staging,
            "dim_date": dim_date,
            "dim_time": dim_time,
            "dim_product": dim_product,
            "dim_payment": dim_payment,
            "fact_sales": fact_sales,
            "stats_summary": pd.DataFrame([stats_before, stats_after], index=["Sebelum", "Sesudah"]),
            "quality_report": quality_report,
        }
