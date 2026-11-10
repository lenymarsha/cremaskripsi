-- ==============================================================================
-- SKRIP MIGRASI BASIS DATA: UPLOAD LOG DAN PENCEGAHAN DUPLIKASI
-- Target Database: PostgreSQL (Skema warehouse)
-- Deskripsi:
-- 1. Membuat tabel upload_log untuk mencatat riwayat file unggahan POS YouTap.
-- 2. Menambahkan kolom line_no dan constraint unik (id_transaksi, product_id, line_no)
--    agar pengunggahan ulang berkas tidak menggandakan data tanpa membuang baris
--    ganda yang sah (misal 1 nota memuat produk yang sama pada dua baris berbeda).
-- 3. Menyelaraskan sequence serial PK fact_sales_transaction_item.
-- ==============================================================================

-- 1. Tabel Catatan Unggahan (Upload Log)
CREATE TABLE IF NOT EXISTS warehouse.upload_log (
    upload_id SERIAL PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    file_size_bytes BIGINT NOT NULL,
    file_hash VARCHAR(64) NOT NULL,
    row_count INT NOT NULL,
    new_rows_count INT NOT NULL,
    duplicate_rows_count INT NOT NULL,
    manual_entry_count INT NOT NULL,
    manual_price_count INT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'SUCCESS',
    upload_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Kolom Nomor Baris (line_no) dan Indeks Unik Anti-Duplikasi
ALTER TABLE warehouse.fact_sales_transaction_item 
ADD COLUMN IF NOT EXISTS line_no INT NOT NULL DEFAULT 1;

CREATE UNIQUE INDEX IF NOT EXISTS uq_fact_sales_trans_item_line 
ON warehouse.fact_sales_transaction_item (id_transaksi, product_id, line_no);

-- 3. Sinkronisasi Nilai Sequence Primary Key SERIAL
SELECT setval(
    'warehouse.fact_sales_transaction_item_sales_item_id_seq', 
    COALESCE((SELECT MAX(sales_item_id) FROM warehouse.fact_sales_transaction_item), 1)
);

-- 4. Perbarui View fact_sales agar menyertakan kolom line_no
CREATE OR REPLACE VIEW warehouse.fact_sales AS 
SELECT * FROM warehouse.fact_sales_transaction_item;
