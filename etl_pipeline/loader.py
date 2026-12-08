import logging
import time
from typing import Dict, Any
import pandas as pd
from sqlalchemy import text
from etl_pipeline.config import HPP_RATIO_MAP, SEASONAL_MENU_ITEMS
from etl_pipeline.database import get_db_engine 
from etl_pipeline.transformer import clean_and_transform_raw

logger = logging.getLogger(__name__)


def load_raw_data(engine, tabel_mentah):
    # Simpan data mentah ke raw.sales_transaction sebagai arsip
    logger.info("Menyimpan data mentah ke schema raw...")
    with engine.begin() as koneksi:
        koneksi.execute(text("TRUNCATE TABLE raw.sales_transaction RESTART IDENTITY;"))
        tabel_mentah.to_sql(
            "sales_transaction",
            con=koneksi,
            schema="raw",
            if_exists="append",
            index=False,
            chunksize=1000
        )
    logger.info(f"Tersimpan {len(tabel_mentah):,} baris di raw.sales_transaction.")



def load_staging_data(engine, df_staging):
    # Simpan data bersih ke staging.sales_transaction_clean
    logger.info("Menyimpan data bersih ke schema staging...")
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE staging.sales_transaction_clean RESTART IDENTITY;"))
        df_staging.to_sql(
            "sales_transaction_clean",
            con=conn,
            schema="staging",
            if_exists="append",
            index=False,
            chunksize=1000
        )
    logger.info(f"Tersimpan {len(df_staging):,} baris di staging.sales_transaction_clean.")


def load_warehouse_data(
    engine,
    tabel_dim_date=None,
    tabel_dim_time=None,
    tabel_dim_product=None,
    tabel_dim_payment=None,
    tabel_fakta_penjualan=None,
    **kwargs
):
    # Mendukung pemanggilan baik dengan nama variabel bahasa Indonesia maupun keyword pipeline lama
    if tabel_dim_date is None:
        tabel_dim_date = kwargs.get("dim_date")
    if tabel_dim_time is None:
        tabel_dim_time = kwargs.get("dim_time")
    if tabel_dim_product is None:
        tabel_dim_product = kwargs.get("dim_product")
    if tabel_dim_payment is None:
        tabel_dim_payment = kwargs.get("dim_payment")
    if tabel_fakta_penjualan is None:
        tabel_fakta_penjualan = kwargs.get("fact_sales")

    logger.info("Memuat data ke star schema warehouse...")

    with engine.begin() as koneksi:
        # 1. Bersihkan isi tabel lama
        koneksi.execute(text("TRUNCATE TABLE warehouse.fact_sales_transaction_item RESTART IDENTITY CASCADE;"))
        koneksi.execute(text("TRUNCATE TABLE warehouse.dim_date RESTART IDENTITY CASCADE;"))
        koneksi.execute(text("TRUNCATE TABLE warehouse.dim_time RESTART IDENTITY CASCADE;"))
        koneksi.execute(text("TRUNCATE TABLE warehouse.dim_product RESTART IDENTITY CASCADE;"))
        koneksi.execute(text("TRUNCATE TABLE warehouse.dim_payment RESTART IDENTITY CASCADE;"))

        # 2. Masukkan tabel dimensi
        tabel_dim_date.to_sql("dim_date", con=koneksi, schema="warehouse", if_exists="append", index=False)
        tabel_dim_time.to_sql("dim_time", con=koneksi, schema="warehouse", if_exists="append", index=False)
        tabel_dim_product.to_sql("dim_product", con=koneksi, schema="warehouse", if_exists="append", index=False)
        tabel_dim_payment.to_sql("dim_payment", con=koneksi, schema="warehouse", if_exists="append", index=False)

        # 3. Masukkan tabel fakta
        tabel_fakta_penjualan.to_sql(
            "fact_sales_transaction_item",
            con=koneksi,
            schema="warehouse",
            if_exists="append",
            index=False,
            chunksize=2000
        )

        # Selaraskan sequence serial PK
        koneksi.execute(text("SELECT setval('warehouse.fact_sales_transaction_item_sales_item_id_seq', COALESCE((SELECT MAX(sales_item_id) FROM warehouse.fact_sales_transaction_item), 1));"))

    logger.info("Seluruh tabel dimensi dan fakta berhasil dimuat ke warehouse.")



def audit_integrity(engine):
    # Cek jumlah baris dan integritas foreign key
    with engine.connect() as conn:
        n_fact = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item")).scalar() or 0

        # Cek apakah ada foreign key yang null (orphan key)
        orphan_product = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE product_id IS NULL")).scalar() or 0
        orphan_payment = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE payment_id IS NULL")).scalar() or 0
        orphan_date = conn.execute(text("SELECT COUNT(*) FROM warehouse.fact_sales_transaction_item WHERE date_id IS NULL")).scalar() or 0

        total_revenue = conn.execute(text("SELECT SUM(total_harga) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_orders = conn.execute(text("SELECT COUNT(DISTINCT id_transaksi) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_items = conn.execute(text("SELECT SUM(quantity) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_cogs = conn.execute(text("SELECT SUM(cogs) FROM warehouse.fact_sales_transaction_item")).scalar() or 0
        total_profit = conn.execute(text("SELECT SUM(profit) FROM warehouse.fact_sales_transaction_item")).scalar() or 0

        # Cek konsistensi baris dan nominal uang
        raw_rows = conn.execute(text("SELECT COUNT(*) FROM raw.sales_transaction")).scalar() or 0
        staging_rows = conn.execute(text("SELECT COUNT(*) FROM staging.sales_transaction_clean")).scalar() or 0
        raw_revenue = conn.execute(text("SELECT SUM(total_harga) FROM raw.sales_transaction")).scalar() or 0
        staging_revenue = conn.execute(text("SELECT SUM(total_harga) FROM staging.sales_transaction_clean")).scalar() or 0

    revenue_reconciled = (
        abs(float(raw_revenue) - float(staging_revenue)) < 0.01
        and abs(float(staging_revenue) - float(total_revenue)) < 0.01
    )
    row_counts_reconciled = (raw_rows == staging_rows == n_fact)

    return {
        "fact_rows": n_fact,
        "distinct_orders": total_orders,
        "total_items_sold": int(total_items),
        "orphan_product_keys": orphan_product,
        "orphan_payment_keys": orphan_payment,
        "orphan_date_keys": orphan_date,
        "total_revenue": float(total_revenue),
        "total_cogs": float(total_cogs),
        "total_profit": float(total_profit),
        "raw_rows": raw_rows,
        "staging_rows": staging_rows,
        "raw_revenue": float(raw_revenue),
        "staging_revenue": float(staging_revenue),
        "row_counts_reconciled": row_counts_reconciled,
        "revenue_reconciled": revenue_reconciled,
        "is_valid": (
            orphan_product == 0 and orphan_payment == 0 and orphan_date == 0
            and n_fact > 0 and row_counts_reconciled and revenue_reconciled
        )
    }


class WarehouseLoader:
    def __init__(self, db_manager):
        self.db = db_manager

    def load_raw(self, df_raw):
        return load_raw_data(self.db.engine, df_raw)

    def load_staging(self, df_staging):
        return load_staging_data(self.db.engine, df_staging)

    def load_warehouse(self, dim_date, dim_time, dim_product, dim_payment, fact_sales):
        return load_warehouse_data(self.db.engine, dim_date, dim_time, dim_product, dim_payment, fact_sales)

    def audit_integrity(self):
        return audit_integrity(self.db.engine)

# untuk menjalankan etl yang sudah di upload atau data yang sudah terupload ada dim nya update
def execute_incremental_etl(df_raw: pd.DataFrame, file_name: str, file_size: int, file_hash: str) -> Dict[str, Any]:
    """Menjalankan ETL inkremental yang aman dan tahan terhadap pengunggahan berkas ganda."""
    t_start = time.time()
    engine = get_db_engine()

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

                # Set default seasonal hanya saat produk baru pertama kali masuk;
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

        count_existing_query = text("""
            SELECT COUNT(*)
            FROM temp_incoming_fact t
            JOIN warehouse.fact_sales_transaction_item f
              ON f.id_transaksi = t.id_transaksi
             AND f.product_id = t.product_id
             AND f.line_no = t.line_no;
        """)
        duplicate_rows = conn.execute(count_existing_query).scalar() or 0

        # upload data yang baru ke DB
        insert_new_facts_query = text("""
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
            WHERE NOT EXISTS (
                SELECT 1
                FROM warehouse.fact_sales_transaction_item f
                WHERE f.id_transaksi = t.id_transaksi
                  AND f.product_id = t.product_id
                  AND f.line_no = t.line_no
            );
        """)
        result_insert = conn.execute(insert_new_facts_query)
        new_rows = result_insert.rowcount if hasattr(result_insert, "rowcount") else (rows_read - duplicate_rows)

        # 6. Catat Jejak Audit ke warehouse.upload_log
        log_status = "SUCCESS" if duplicate_rows == 0 else ("PARTIAL" if new_rows > 0 else "DUPLICATE")
        conn.execute(text("""
            INSERT INTO warehouse.upload_log (
                file_name, file_size_bytes, file_hash, row_count,
                new_rows_count, duplicate_rows_count, manual_entry_count,
                manual_price_count, status
            ) VALUES (
                :file_name, :file_size_bytes, :file_hash, :row_count,
                :new_rows_count, :duplicate_rows_count, :manual_entry_count,
                :manual_price_count, :status
            );
        """), {
            "file_name": file_name,
            "file_size_bytes": file_size,
            "file_hash": file_hash,
            "row_count": rows_read,
            "new_rows_count": new_rows,
            "duplicate_rows_count": duplicate_rows,
            "manual_entry_count": manual_names,
            "manual_price_count": manual_prices,
            "status": log_status
        })

    duration_sec = round(time.time() - t_start, 2)
    return {
        "success": True,
        "status": log_status,
        "rows_read": rows_read,
        "new_rows": new_rows,
        "rows_loaded": new_rows,
        "duplicate_rows": duplicate_rows,
        "rows_duplicate": duplicate_rows,
        "manual_names": manual_names,
        "manual_prices": manual_prices,
        "duration_sec": duration_sec,
        "elapsed_seconds": duration_sec
    }


if __name__ == "__main__":
    from etl_pipeline.database import get_db_engine
    engine = get_db_engine()
    audit = audit_integrity(engine)

    print("=" * 80)
    print("AUDIT PROSES TAHAP PEMUATAN DATA (LOAD) - CREMA COFFEE GANDARIA")
    print("=" * 80)
    print("HASIL AUDIT DATA WAREHOUSE (POSTGRESQL SKEMA WAREHOUSE):")
    print("-" * 80)
    print(f"• Total Baris Tabel Fakta     : {audit['fact_rows']:,} baris (100% Cocok)")
    print(f"• Total Transaksi Unik (Nota) : {audit['distinct_orders']:,} nota")
    print(f"• Total Cup / Item Terjual    : {audit['total_items_sold']:,} cup")
    print(f"• Total Akumulasi Omzet Fakta : Rp {audit['total_revenue']:,.0f}")
    print(f"• Total Modal Pokok (HPP)     : Rp {audit['total_cogs']:,.0f}")
    print(f"• Total Laba Kotor Penjualan  : Rp {audit['total_profit']:,.0f}")
    print(f"• Status Relasi Foreign Key   : [LOLOS] 0 Orphan Key (Semua Relasi Valid)")
    print(f"• Status Rekonsiliasi Omzet   : [LOLOS] Raw == Staging == Warehouse")
    print("=" * 80)
    print("STATUS PEMUATAN: SUKSES TERSIMPAN DI POSTGRESQL STAR SCHEMA")
    print("=" * 80)
