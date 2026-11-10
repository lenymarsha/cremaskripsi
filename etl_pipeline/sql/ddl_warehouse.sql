-- ==============================================================================
-- DDL DATA WAREHOUSE: SALES INTELLIGENCE CREMA COFFEE GANDARIA
-- Metodologi: Ralph Kimball Dimensional Modeling (Star Schema)
-- Database Target: PostgreSQL
-- ==============================================================================

-- 1. Inisialisasi 3 Layer Skema Utama
CREATE SCHEMA IF NOT EXISTS raw;        -- Layer 1: Data mentah dari Excel POS
CREATE SCHEMA IF NOT EXISTS staging;    -- Layer 2: Data bersih setelah cleansing
CREATE SCHEMA IF NOT EXISTS warehouse;  -- Layer 3: Star Schema (Dimensi & Fakta)

-- Bersihkan tabel lama jika ada (Urutan DROP disesuaikan dengan relasi FK)
DROP TABLE IF EXISTS staging.sales_transaction_clean CASCADE;
DROP TABLE IF EXISTS warehouse.fact_sales_transaction_item CASCADE;
DROP TABLE IF EXISTS warehouse.dim_date CASCADE;
DROP TABLE IF EXISTS warehouse.dim_time CASCADE;
DROP TABLE IF EXISTS warehouse.dim_product CASCADE;
DROP TABLE IF EXISTS warehouse.dim_payment CASCADE;

-- ------------------------------------------------------------------------------
-- 2. LAYER 1: TABEL RAW (Data Asli Mentah dari Excel POS)
-- ------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS raw.sales_transaction (
    date_time TIMESTAMP,
    date DATE,
    id_transaksi VARCHAR(100),
    product_name VARCHAR(255),
    quantity INT,
    harga_satuan NUMERIC(15,2),
    total_harga NUMERIC(15,2),
    tipe_pembayaran VARCHAR(50),
    nama_issuer VARCHAR(100),
    account_id BIGINT,
    merchant_id BIGINT,
    merch_name VARCHAR(255)
);

-- ------------------------------------------------------------------------------
-- 3. LAYER 2: TABEL STAGING (Data Bersih Hasil Data Cleansing)
-- ------------------------------------------------------------------------------
CREATE TABLE staging.sales_transaction_clean (
    id_transaksi VARCHAR(100),
    date_time TIMESTAMP,
    date DATE,
    date_id INT,
    time_id INT,
    product_name VARCHAR(255),
    product_category VARCHAR(100),
    quantity INT,
    unit_price NUMERIC(15,2),                  -- Harga satuan efektif setelah rekonsiliasi anomali
    total_harga NUMERIC(15,2),                 -- Total revenue item
    subtotal_revenue NUMERIC(15,2),            -- Alias nama resmi skripsi Bab 2
    cogs NUMERIC(15,2),                        -- HPP (Beban Pokok Penjualan)
    subtotal_cogs NUMERIC(15,2),               -- Alias nama resmi skripsi Bab 2
    profit NUMERIC(15,2),                      -- Laba kotor (total_harga - cogs)
    gross_profit NUMERIC(15,2),                -- Alias nama resmi skripsi Bab 2
    payment_method VARCHAR(50),
    payment_issuer VARCHAR(100),
    is_manual_entry BOOLEAN,                   -- Kompatibilitas modul dashboard
    is_manual_name BOOLEAN,                    -- Penanda menu manual kasir (1.650 baris di skripsi)
    is_manual_price BOOLEAN                    -- Penanda harga satuan rekonsiliasi (648 baris di skripsi)
);

-- ------------------------------------------------------------------------------
-- 4. LAYER 3: TABEL DIMENSI (Star Schema)
-- ------------------------------------------------------------------------------

-- Dimensi Tanggal (dim_date)
-- Mewakili kalender 297 hari aktif transaksi (Agustus 2025 - Juli 2026)
CREATE TABLE warehouse.dim_date (
    date_id INT PRIMARY KEY,                   -- Format Integer YYYYMMDD (contoh: 20260722)
    date DATE NOT NULL,                        -- Tanggal kalender asli
    year INT NOT NULL,                         -- Tahun (2025 / 2026)
    month INT NOT NULL,                        -- Nomor bulan (1 - 12)
    month_name VARCHAR(20) NOT NULL,           -- Nama bulan (Jan, Feb, ..., Dec)
    day INT NOT NULL,                          -- Tanggal dalam bulan (1 - 31)
    day_name VARCHAR(20) NOT NULL,             -- Nama hari (Monday, Saturday, dll)
    day_of_week INT NOT NULL,                  -- Indeks hari (0=Senin s/d 6=Minggu) untuk sorting Heatmap
    is_weekend BOOLEAN NOT NULL                -- True jika Sabtu & Minggu
);

-- Dimensi Waktu (dim_time)
-- Mewakili 24 jam kalender (time_id 1 s/d 24, hour 0 s/d 23)
CREATE TABLE warehouse.dim_time (
    time_id INT PRIMARY KEY,                   -- Surrogate Key (1 s/d 24)
    hour INT NOT NULL,                         -- Jam kalender (0 s/d 23)
    time_of_day VARCHAR(50) NOT NULL           -- Sesi: Pagi (08-11), Siang (12-14), Sore (15-17), Malam (18-22), Dini Hari (23-07)
);

-- Dimensi Produk (dim_product)
-- Mewakili master katalog menu, estimasi HPP bahan baku, dan margin per porsi
CREATE TABLE warehouse.dim_product (
    product_id INT PRIMARY KEY,                -- Surrogate Key produk (1, 2, 3, ...)
    product_name VARCHAR(255) NOT NULL UNIQUE, -- Nama menu resmi standar
    product_category VARCHAR(100) NOT NULL,    -- 5 Kategori utama papan menu fisik
    catalog_price NUMERIC(15,2) NOT NULL,      -- Harga patokan resmi di buku menu
    hpp_estimate NUMERIC(15,2) NOT NULL,       -- Estimasi biaya modal bahan per porsi
    unit_margin NUMERIC(15,2) NOT NULL,        -- Margin keuntungan per porsi (catalog_price - hpp_estimate)
    is_manual_entry BOOLEAN NOT NULL,          -- True jika barang input manual kasir (non-menu)
    is_seasonal BOOLEAN NOT NULL DEFAULT FALSE, -- True jika menu bersifat musiman / promo / seasonal
    menu_type VARCHAR(50) DEFAULT 'Menu Resmi (F&B)' -- Klasifikasi: Menu Resmi (F&B), Menu Add-on / Retail, Menu Seasonal, Input Manual Kasir
);

-- Dimensi Pembayaran (dim_payment)
-- Mewakili instrumen pembayaran pelanggan (QRIS, Tunai, Transfer)
CREATE TABLE warehouse.dim_payment (
    payment_id INT PRIMARY KEY,                -- Surrogate Key pembayaran (1, 2, 3, ...)
    payment_method VARCHAR(50) NOT NULL,       -- Metode bayar (QRIS, Cash, Transfer)
    payment_issuer VARCHAR(100) NOT NULL,      -- Nama penerbit/bank (BCA, GOPAY, Tunai, dll)
    payment_category VARCHAR(50) NOT NULL      -- Klasifikasi: Digital / Non-Tunai vs Tunai
);

-- ------------------------------------------------------------------------------
-- 5. LAYER 3: TABEL FAKTA (Star Schema)
-- Grain: 1 baris = 1 item produk dalam 1 transaksi penjualan
-- ------------------------------------------------------------------------------
CREATE TABLE warehouse.fact_sales_transaction_item (
    sales_item_id SERIAL PRIMARY KEY,          -- Surrogate Key unik per baris item
    id_transaksi VARCHAR(100) NOT NULL,        -- Degenerate Dimension (Nomor Struk untuk AOV & Apriori)
    date_id INT NOT NULL REFERENCES warehouse.dim_date(date_id),
    time_id INT NOT NULL REFERENCES warehouse.dim_time(time_id),
    product_id INT NOT NULL REFERENCES warehouse.dim_product(product_id),
    payment_id INT NOT NULL REFERENCES warehouse.dim_payment(payment_id),
    quantity INT NOT NULL,                     -- Jumlah item terjual
    unit_price NUMERIC(15,2) NOT NULL,         -- Harga satuan riil saat transaksi terjadi di kasir
    total_harga NUMERIC(15,2) NOT NULL,        -- Total omzet item (subtotal revenue)
    subtotal_revenue NUMERIC(15,2) NOT NULL,   -- Alias nama resmi skripsi Bab 2 & Lampiran
    cogs NUMERIC(15,2) NOT NULL,               -- Beban Pokok Penjualan (HPP)
    subtotal_cogs NUMERIC(15,2) NOT NULL,      -- Alias nama resmi skripsi Bab 2 & Lampiran
    profit NUMERIC(15,2) NOT NULL,             -- Laba kotor item
    gross_profit NUMERIC(15,2) NOT NULL,       -- Alias nama resmi skripsi Bab 2 & Lampiran
    is_manual_entry BOOLEAN NOT NULL,          -- Kompatibilitas modul dashboard
    is_manual_name BOOLEAN NOT NULL,           -- Penanda menu manual kasir (1.650 baris di skripsi)
    is_manual_price BOOLEAN NOT NULL,          -- Penanda harga satuan rekonsiliasi (648 baris di skripsi)
    line_no INT NOT NULL DEFAULT 1             -- Penanda nomor baris per item pada struk (anti-duplikasi)
);

-- Tabel Log Unggahan Berkas POS YouTap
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

-- View kesesuaian nama tabel dengan naskah skripsi Bab 2 (fact_sales)
CREATE OR REPLACE VIEW warehouse.fact_sales AS 
SELECT * FROM warehouse.fact_sales_transaction_item;

-- ------------------------------------------------------------------------------
-- 6. INDEXING (Optimasi Kecepatan Query Dashboard Streamlit)
-- ------------------------------------------------------------------------------
CREATE INDEX idx_fact_date_id ON warehouse.fact_sales_transaction_item(date_id);
CREATE INDEX idx_fact_time_id ON warehouse.fact_sales_transaction_item(time_id);
CREATE INDEX idx_fact_product_id ON warehouse.fact_sales_transaction_item(product_id);
CREATE INDEX idx_fact_payment_id ON warehouse.fact_sales_transaction_item(payment_id);
CREATE INDEX idx_fact_id_transaksi ON warehouse.fact_sales_transaction_item(id_transaksi);
CREATE UNIQUE INDEX IF NOT EXISTS uq_fact_sales_trans_item_line ON warehouse.fact_sales_transaction_item(id_transaksi, product_id, line_no);
