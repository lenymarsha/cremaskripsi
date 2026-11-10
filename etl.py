# etl.py
# Modul validasi file, pembersihan data, dan pemuatan inkremental anti-duplikasi.

import hashlib
import io
import time
from typing import Dict, Any, Tuple, Optional
import numpy as np
import pandas as pd
from sqlalchemy import text

from config import (
    REQUIRED_POS_COLUMNS,
    MAX_UPLOAD_SIZE_BYTES,
    CATEGORY_MAP,
    HPP_RATIO_MAP,
    SEASONAL_MENU_ITEMS
)
from database import get_engine


def validate_file(uploaded_file) -> Tuple[bool, str, Optional[pd.DataFrame]]:
    """Memvalidasi ekstensi berkas, batas ukuran 10 MB, dan kelengkapan kolom standar POS YouTap."""
    file_name = uploaded_file.name.lower()

    # 1. Validasi Ekstensi
    if not (file_name.endswith(".csv") or file_name.endswith(".xlsx")):
        return False, "Ekstensi berkas tidak didukung. Harap unggah berkas berformat .csv atau .xlsx.", None

    # 2. Validasi Batas Ukuran
    uploaded_file.seek(0, 2)
    file_size = uploaded_file.tell()
    uploaded_file.seek(0)

    if file_size > MAX_UPLOAD_SIZE_BYTES:
        return False, f"Ukuran berkas ({file_size / (1024*1024):.1f} MB) melebihi batas maksimum 10 MB.", None

    # 3. Baca Data
    try:
        if file_name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
    except Exception as err:
        return False, f"Gagal membaca isi berkas: {err}", None

    # 4. Validasi Struktur Kolom
    missing_cols = [c for c in REQUIRED_POS_COLUMNS if c not in df.columns]
    if missing_cols:
        cols_str = ", ".join(missing_cols)
        return False, f"Format tidak valid. Kolom berikut tidak ditemukan pada berkas: {cols_str}.", None

    return True, "", df


def compute_file_hash(uploaded_file) -> str:
    """Menghitung nilai SHA-256 berkas untuk mencegah proses ganda pada sesi yang sama."""
    uploaded_file.seek(0)
    file_bytes = uploaded_file.read()
    uploaded_file.seek(0)
    return hashlib.sha256(file_bytes).hexdigest()


def clean_and_transform_raw(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Membersihkan format teks, merekonsiliasi harga kasir, dan menurunkan fitur dimensi."""
    df = df_raw.copy()

    # Standarisasi teks
    df["id_transaksi"] = df["id_transaksi"].astype(str).str.strip()
    df["product_name"] = df["product_name"].astype(str).str.strip().str.upper()
    df["product_name"] = df["product_name"].str.replace(r"\s+", " ", regex=True)

    # Konversi numerik
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(1).astype(int)
    df["harga_satuan"] = pd.to_numeric(df["harga_satuan"], errors="coerce").fillna(0.0)
    df["total_harga"] = pd.to_numeric(df["total_harga"], errors="coerce").fillna(0.0)

    # Rekonsiliasi harga kasir (jika total_harga != quantity * harga_satuan)
    diff = (df["total_harga"] - (df["quantity"] * df["harga_satuan"])).abs()
    is_price_mismatch = diff > 1.0

    df["is_manual_price"] = is_price_mismatch
    df["unit_price"] = np.where(
        is_price_mismatch,
        (df["total_harga"] / df["quantity"]).round(2),
        df["harga_satuan"]
    )

    # Penanda input manual kasir
    df["is_manual_name"] = df["product_name"].str.contains("MANUAL", na=False)
    df["is_manual_entry"] = df["is_manual_name"]

    # Kategori menu
    cat_mapped = df["product_name"].map(CATEGORY_MAP).fillna("Uncategorized - Perlu Verifikasi")
    df["product_category"] = np.where(df["is_manual_name"], "Manual / Non-Menu Entry", cat_mapped)

    # HPP & Laba kotor
    df["hpp_ratio"] = df["product_category"].map(HPP_RATIO_MAP).fillna(0.675)
    df["cogs"] = (df["total_harga"] * df["hpp_ratio"]).round(2)
    df["profit"] = (df["total_harga"] - df["cogs"]).round(2)
    df["subtotal_revenue"] = df["total_harga"]
    df["subtotal_cogs"] = df["cogs"]
    df["gross_profit"] = df["profit"]

    # Metode pembayaran
    payment_str = df["tipe_pembayaran"].astype(str).str.strip().replace({"Mpm": "QRIS", "StaticQR": "QRIS"})
    df["payment_method"] = np.where(payment_str.isin(["Cash", "Transfer", "QRIS"]), payment_str, "Other")
    df["payment_issuer"] = df["nama_issuer"].astype(str).str.strip()
    df["payment_category"] = np.where(df["payment_method"] == "Cash", "Tunai", "Digital / Non-Tunai")

    # Fitur kalender
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["date_time"] = pd.to_datetime(df["date_time"])
    df["date_id"] = pd.to_datetime(df["date"]).dt.strftime("%Y%m%d").astype(int)
    df["hour"] = df["date_time"].dt.hour
    df["time_id"] = df["hour"] + 1

    # Urutan baris per nota untuk membedakan baris sah ganda dalam satu struk
    df["line_no"] = df.groupby(["id_transaksi", "product_name"]).cumcount() + 1

    return df


def execute_incremental_etl(df_raw: pd.DataFrame, file_name: str, file_size: int, file_hash: str) -> Dict[str, Any]:
    """Menjalankan ETL inkremental yang aman dan tahan terhadap pengunggahan berkas ganda."""
    t_start = time.time()
    engine = get_engine()

    df_clean = clean_and_transform_raw(df_raw)
    rows_read = len(df_clean)
    manual_names = int(df_clean["is_manual_name"].sum())
    manual_prices = int(df_clean["is_manual_price"].sum())

    with engine.begin() as conn:
        # 1. Update Dimensi Tanggal (Dim Date)
        dates_df = df_clean[["date_id", "date"]].drop_duplicates().copy()
        dates_df["year"] = pd.to_datetime(dates_df["date"]).dt.year
        dates_df["month"] = pd.to_datetime(dates_df["date"]).dt.month
        dates_df["month_name"] = pd.to_datetime(dates_df["date"]).dt.strftime("%b")
        dates_df["day"] = pd.to_datetime(dates_df["date"]).dt.day
        dates_df["day_name"] = pd.to_datetime(dates_df["date"]).dt.day_name()
        dates_df["day_of_week"] = pd.to_datetime(dates_df["date"]).dt.dayofweek
        dates_df["is_weekend"] = dates_df["day_of_week"] >= 5

        for _, r in dates_df.iterrows():
            conn.execute(text("""
                INSERT INTO warehouse.dim_date (date_id, date, year, month, month_name, day, day_name, day_of_week, is_weekend)
                VALUES (:date_id, :date, :year, :month, :month_name, :day, :day_name, :day_of_week, :is_weekend)
                ON CONFLICT (date_id) DO NOTHING;
            """), r.to_dict())

        # 2. Update Dimensi Waktu (Dim Time)
        for h in range(24):
            time_id = h + 1
            if 8 <= h <= 11:
                tod = "Pagi (08:00 - 11:59)"
            elif 12 <= h <= 14:
                tod = "Siang (12:00 - 14:59)"
            elif 15 <= h <= 17:
                tod = "Sore (15:00 - 17:59)"
            elif 18 <= h <= 22:
                tod = "Malam (18:00 - 22:00)"
            else:
                tod = "Dini Hari"

            conn.execute(text("""
                INSERT INTO warehouse.dim_time (time_id, hour, time_of_day)
                VALUES (:time_id, :hour, :time_of_day)
                ON CONFLICT (time_id) DO NOTHING;
            """), {"time_id": time_id, "hour": h, "time_of_day": tod})

        # 3. Update Dimensi Produk (Dim Product)
        # Ambil max product_id saat ini
        max_pid = conn.execute(text("SELECT COALESCE(MAX(product_id), 0) FROM warehouse.dim_product;")).scalar() or 0
        existing_products = {
            r[0]: r[1] for r in conn.execute(text("SELECT product_name, product_id FROM warehouse.dim_product;")).fetchall()
        }

        unique_prods = df_clean[["product_name", "product_category", "is_manual_entry"]].drop_duplicates()
        for _, r in unique_prods.iterrows():
            pname = r["product_name"]
            if pname not in existing_products:
                max_pid += 1
                cat = r["product_category"]
                cat_price = float(df_clean[df_clean["product_name"] == pname]["unit_price"].mode().iloc[0])
                hpp_rat = HPP_RATIO_MAP.get(cat, 0.675)
                hpp_est = round(cat_price * hpp_rat, 2)
                u_margin = round(cat_price - hpp_est, 2)

                is_seasonal = pname in SEASONAL_MENU_ITEMS
                conn.execute(text("""
                    INSERT INTO warehouse.dim_product (product_id, product_name, product_category, catalog_price, hpp_estimate, unit_margin, is_manual_entry, is_seasonal)
                    VALUES (:pid, :pname, :cat, :cprice, :hpp, :umargin, :is_man, :is_seasonal);
                """), {
                    "pid": max_pid, "pname": pname, "cat": cat, "cprice": cat_price,
                    "hpp": hpp_est, "umargin": u_margin, "is_man": r["is_manual_entry"],
                    "is_seasonal": is_seasonal
                })
                existing_products[pname] = max_pid

        # 4. Update Dimensi Pembayaran (Dim Payment)
        max_payid = conn.execute(text("SELECT COALESCE(MAX(payment_id), 0) FROM warehouse.dim_payment;")).scalar() or 0
        existing_payments = {
            (r[0], r[1]): r[2] for r in conn.execute(
                text("SELECT payment_method, payment_issuer, payment_id FROM warehouse.dim_payment;")
            ).fetchall()
        }

        unique_pays = df_clean[["payment_method", "payment_issuer", "payment_category"]].drop_duplicates()
        for _, r in unique_pays.iterrows():
            key = (r["payment_method"], r["payment_issuer"])
            if key not in existing_payments:
                max_payid += 1
                conn.execute(text("""
                    INSERT INTO warehouse.dim_payment (payment_id, payment_method, payment_issuer, payment_category)
                    VALUES (:payid, :pmethod, :pissuer, :pcat);
                """), {
                    "payid": max_payid, "pmethod": r["payment_method"],
                    "pissuer": r["payment_issuer"], "pcat": r["payment_category"]
                })
                existing_payments[key] = max_payid

        # 5. Pemuatan Tabel Fakta (Inkremental dengan Deteksi Duplikasi)
        df_clean["product_id"] = df_clean["product_name"].map(existing_products)
        df_clean["payment_id"] = df_clean.apply(lambda row: existing_payments.get((row["payment_method"], row["payment_issuer"])), axis=1)

        # Buat temporary staging table untuk bulk insert & deteksi konflik
        conn.execute(text("""
            CREATE TEMP TABLE temp_incoming_fact (
                id_transaksi VARCHAR(100),
                date_id INT,
                time_id INT,
                product_id INT,
                payment_id INT,
                quantity INT,
                unit_price NUMERIC(15,2),
                total_harga NUMERIC(15,2),
                subtotal_revenue NUMERIC(15,2),
                cogs NUMERIC(15,2),
                subtotal_cogs NUMERIC(15,2),
                profit NUMERIC(15,2),
                gross_profit NUMERIC(15,2),
                is_manual_entry BOOLEAN,
                is_manual_name BOOLEAN,
                is_manual_price BOOLEAN,
                line_no INT
            ) ON COMMIT DROP;
        """))

        fact_cols = [
            "id_transaksi", "date_id", "time_id", "product_id", "payment_id",
            "quantity", "unit_price", "total_harga", "subtotal_revenue",
            "cogs", "subtotal_cogs", "profit", "gross_profit",
            "is_manual_entry", "is_manual_name", "is_manual_price", "line_no"
        ]
        df_clean[fact_cols].to_sql("temp_incoming_fact", con=conn, if_exists="append", index=False)

        # Hitung jumlah baris baru vs duplikat
        count_existing_query = text("""
            SELECT COUNT(*)
            FROM temp_incoming_fact t
            JOIN warehouse.fact_sales_transaction_item f
              ON t.id_transaksi = f.id_transaksi
             AND t.product_id = f.product_id
             AND t.line_no = f.line_no;
        """)
        duplicate_rows = conn.execute(count_existing_query).scalar() or 0

        # Masukkan baris yang belum ada (ON CONFLICT DO NOTHING)
        insert_fact_query = text("""
            INSERT INTO warehouse.fact_sales_transaction_item (
                id_transaksi, date_id, time_id, product_id, payment_id,
                quantity, unit_price, total_harga, subtotal_revenue,
                cogs, subtotal_cogs, profit, gross_profit,
                is_manual_entry, is_manual_name, is_manual_price, line_no
            )
            SELECT
                t.id_transaksi, t.date_id, t.time_id, t.product_id, t.payment_id,
                t.quantity, t.unit_price, t.total_harga, t.subtotal_revenue,
                t.cogs, t.subtotal_cogs, t.profit, t.gross_profit,
                t.is_manual_entry, t.is_manual_name, t.is_manual_price, t.line_no
            FROM temp_incoming_fact t
            ON CONFLICT (id_transaksi, product_id, line_no) DO NOTHING;
        """)
        conn.execute(insert_fact_query)

        new_rows = rows_read - duplicate_rows

        # 6. Catat riwayat ke warehouse.upload_log
        log_query = text("""
            INSERT INTO warehouse.upload_log (
                file_name, file_size_bytes, file_hash, row_count,
                new_rows_count, duplicate_rows_count, manual_entry_count,
                manual_price_count, status
            )
            VALUES (
                :fname, :fsize, :fhash, :rcount,
                :ncount, :dcount, :mcount,
                :pcount, 'SUCCESS'
            );
        """)
        conn.execute(log_query, {
            "fname": file_name, "fsize": file_size, "fhash": file_hash, "rcount": rows_read,
            "ncount": new_rows, "dcount": duplicate_rows, "mcount": manual_names,
            "pcount": manual_prices
        })

    elapsed = time.time() - t_start

    return {
        "success": True,
        "rows_read": rows_read,
        "rows_loaded": new_rows,
        "rows_duplicate": duplicate_rows,
        "manual_names": manual_names,
        "manual_prices": manual_prices,
        "elapsed_seconds": elapsed
    }
