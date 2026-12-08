-- Data Warehouse Crema Coffee Gandaria (Star Schema, PostgreSQL)

-- Skema 3 layer: raw (data mentah), staging (cleansing), warehouse (star schema)
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS warehouse;

-- Hapus tabel lama sesuai urutan Foreign Key agar aman saat rebuild
DROP TABLE IF EXISTS staging.sales_transaction_clean CASCADE;
DROP TABLE IF EXISTS warehouse.fact_sales_transaction_item CASCADE;
DROP TABLE IF EXISTS warehouse.dim_date CASCADE;
DROP TABLE IF EXISTS warehouse.dim_time CASCADE;
DROP TABLE IF EXISTS warehouse.dim_product CASCADE;
DROP TABLE IF EXISTS warehouse.dim_payment CASCADE;

-- Raw: arsip data mentah persis hasil ekspor POS YouTap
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

-- Staging: data bersih hasil normalisasi kategori, kalkulasi HPP, dan deteksi input manual
CREATE TABLE staging.sales_transaction_clean (
    id_transaksi VARCHAR(100),
    date_time TIMESTAMP,
    date DATE,
    date_id INT,
    time_id INT,
    product_name VARCHAR(255),
    product_category VARCHAR(100),
    quantity INT,
    unit_price NUMERIC(15,2),                  -- Harga satuan efektif pasca rekonsiliasi
    total_harga NUMERIC(15,2),
    subtotal_revenue NUMERIC(15,2),
    cogs NUMERIC(15,2),                        -- Beban Pokok Penjualan (HPP)
    subtotal_cogs NUMERIC(15,2),
    profit NUMERIC(15,2),                      -- Laba kotor (subtotal_revenue - cogs)
    gross_profit NUMERIC(15,2),
    payment_method VARCHAR(50),
    payment_issuer VARCHAR(100),
    is_manual_entry BOOLEAN,                   -- Penanda transaksi input manual kasir
    is_manual_name BOOLEAN,
    is_manual_price BOOLEAN                    -- Penanda harga dikoreksi terhadap katalog
);

-- Dimensi Tanggal
CREATE TABLE warehouse.dim_date (
    date_id INT PRIMARY KEY,                   -- Format YYYYMMDD
    date DATE NOT NULL,
    year INT NOT NULL,
    month INT NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day INT NOT NULL,
    day_name VARCHAR(20) NOT NULL,
    day_of_week INT NOT NULL,                  -- 0=Senin s.d. 6=Minggu
    is_weekend BOOLEAN NOT NULL
);

-- Dimensi Waktu (24 jam)
CREATE TABLE warehouse.dim_time (
    time_id INT PRIMARY KEY,
    hour INT NOT NULL,
    time_of_day VARCHAR(50) NOT NULL           -- Pagi, Siang, Sore, Malam, Dini Hari
);

-- Dimensi Produk (katalog menu, estimasi HPP, margin, dan status seasonal)
CREATE TABLE warehouse.dim_product (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL UNIQUE,
    product_category VARCHAR(100) NOT NULL,
    catalog_price NUMERIC(15,2) NOT NULL,
    hpp_estimate NUMERIC(15,2) NOT NULL,
    unit_margin NUMERIC(15,2) NOT NULL,        -- catalog_price - hpp_estimate
    is_manual_entry BOOLEAN NOT NULL,
    is_seasonal BOOLEAN NOT NULL DEFAULT FALSE,
    menu_type VARCHAR(50) DEFAULT 'Menu Resmi (F&B)'
);

-- Dimensi Pembayaran
CREATE TABLE warehouse.dim_payment (
    payment_id INT PRIMARY KEY,
    payment_method VARCHAR(50) NOT NULL,       -- QRIS, Cash, Transfer
    payment_issuer VARCHAR(100) NOT NULL,
    payment_category VARCHAR(50) NOT NULL      -- Digital / Non-Tunai vs Tunai
);

-- Fakta Penjualan (grain: 1 baris = 1 item produk dalam 1 nota transaksi)
CREATE TABLE warehouse.fact_sales_transaction_item (
    sales_item_id SERIAL PRIMARY KEY,
    id_transaksi VARCHAR(100) NOT NULL,        -- Degenerate dimension (nomor struk)
    date_id INT NOT NULL REFERENCES warehouse.dim_date(date_id),
    time_id INT NOT NULL REFERENCES warehouse.dim_time(time_id),
    product_id INT NOT NULL REFERENCES warehouse.dim_product(product_id),
    payment_id INT NOT NULL REFERENCES warehouse.dim_payment(payment_id),
    quantity INT NOT NULL,
    unit_price NUMERIC(15,2) NOT NULL,
    total_harga NUMERIC(15,2) NOT NULL,
    subtotal_revenue NUMERIC(15,2) NOT NULL,
    cogs NUMERIC(15,2) NOT NULL,
    subtotal_cogs NUMERIC(15,2) NOT NULL,
    profit NUMERIC(15,2) NOT NULL,
    gross_profit NUMERIC(15,2) NOT NULL,
    is_manual_entry BOOLEAN NOT NULL,
    is_manual_name BOOLEAN NOT NULL,
    is_manual_price BOOLEAN NOT NULL,
    line_no INT NOT NULL DEFAULT 1             -- Urutan item pada struk (anti-duplikasi)
);

-- Log audit unggahan berkas POS YouTap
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

CREATE OR REPLACE VIEW warehouse.fact_sales AS
SELECT * FROM warehouse.fact_sales_transaction_item;

-- Index untuk percepat query filter dashboard & kunci unik incremental load
CREATE INDEX idx_fact_date_id ON warehouse.fact_sales_transaction_item(date_id);
CREATE INDEX idx_fact_time_id ON warehouse.fact_sales_transaction_item(time_id);
CREATE INDEX idx_fact_product_id ON warehouse.fact_sales_transaction_item(product_id);
CREATE INDEX idx_fact_payment_id ON warehouse.fact_sales_transaction_item(payment_id);
CREATE INDEX idx_fact_id_transaksi ON warehouse.fact_sales_transaction_item(id_transaksi);
CREATE UNIQUE INDEX IF NOT EXISTS uq_fact_sales_trans_item_line ON warehouse.fact_sales_transaction_item(id_transaksi, product_id, line_no);
