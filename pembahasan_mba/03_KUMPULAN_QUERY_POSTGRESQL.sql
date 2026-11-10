-- ==============================================================================
-- KUMPULAN QUERY SQL POSTGRESQL VERIFIKASI DATA FAKTUAL MARKET BASKET ANALYSIS
-- STUDI KASUS: CREMA COFFEE GANDARIA
-- SKRIPSI PROGRAM STUDI S1 SISTEM INFORMASI
-- ==============================================================================
-- Seluruh query di bawah ini dapat dieksekusi langsung pada PostgreSQL / pgAdmin.
-- Setiap query dirancang untuk memverifikasi angka-angka yang tercantum pada Bab 4
-- dan file audit '02_BUKTI_FAKTA_TRACE_DATA_SKRIPSI.xlsx'.
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- QUERY 1: PROFILING SEGMENTASI TRANSAKSI (SINGLE-ITEM VS MULTI-ITEM)
-- ------------------------------------------------------------------------------
-- Tujuan : Membuktikan populasi transaksi bersih:
--          Total = 6.543 nota, Single-Item = 4.923 nota (75,24%), 
--          dan Multi-Item = 1.620 nota (24,76%) yang menjadi semesta MBA.
-- Target : total_transaksi = 6543 | single_item = 4923 | multi_item = 1620 | pct_multi = 24.76%
-- ------------------------------------------------------------------------------
WITH clean_sales AS (
    SELECT DISTINCT f.id_transaksi,
        CASE 
            WHEN dp.product_name IN ('HOT AMERICANO', 'ICE AMERICANO') THEN 'Americano (Hot / Ice)'
            WHEN dp.product_name IN ('HOT LATTE', 'ICE LATTE') THEN 'Cafe Latte (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CAPPUCINO', 'ICE CAPPUCINO') THEN 'Cappuccino (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPSUREN', 'ICE KOPSUREN') THEN 'Kopsuren (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CHOCOLITE', 'ICE CHOCOLITE') THEN 'Chocolate (Hot / Ice)'
            WHEN dp.product_name IN ('HOT MATCHA', 'ICE MATCHA') THEN 'Matcha (Hot / Ice)'
            WHEN dp.product_name IN ('HOT OVALTINE', 'ICE OVALTINE') THEN 'Ovaltine (Hot / Ice)'
            WHEN dp.product_name IN ('HOT TEA', 'ICE TEA', 'ICE TEA KECIL', 'ICE TEA BESAR') THEN 'Tea (Hot / Ice)'
            WHEN dp.product_name IN ('ICE LEMON TEA', 'LEMON TEA HOT') THEN 'Lemon Tea (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPI SUSU CARAMEL', 'ICE KOPI SUSU CARAMEL') THEN 'Caramel Latte (Hot / Ice)'
            WHEN dp.product_name IN ('MIE GORENG/REBUS', 'MIE GORENG/REBUS TELUR') THEN 'Mie Goreng/Rebus'
            WHEN dp.product_name IN ('TORIMISO', 'TORIMISO TELUR') THEN 'Torimiso'
            WHEN dp.product_name IN ('FRENCH FRIES', 'FRENCH FRIES 140 GRAM', 'FRENCH FRIES 200 GRAM') THEN 'French Fries'
            WHEN dp.product_name IN ('ESPRESSO SINGLE SHOOT', 'ESPRESSO DOUBLE SHOOT') THEN 'Espresso'
            WHEN dp.product_name IN ('MINERAL 600ML', 'MINERAL 1,5L') THEN 'Air Mineral'
            WHEN dp.product_name IN ('ROTI BAKAR COKLAT', 'ROTI BAKAR KEJU', 'ROTI BAKAR SPESIAL COKLAT KEJU') THEN 'Roti Bakar'
            WHEN dp.product_name IN ('PISANG', 'PISANG (MANUAL)') THEN 'Pisang'
            WHEN dp.product_name = 'POCARI/IONESIA' THEN 'Pocari/Ionesia'
            WHEN dp.product_name = 'ALL ROTI ANEKA RASA' THEN 'All Roti Aneka Rasa'
            ELSE dp.product_name
        END AS standardized_menu
    FROM warehouse.fact_sales_transaction_item f
    JOIN warehouse.dim_product dp ON f.product_id = dp.product_id
    WHERE dp.is_manual_entry = false AND dp.is_seasonal = false
      AND dp.product_name NOT IN (
          'AMERICANO 250ML', 'KOPSUREN 1L', 'CHEESE TOAST', 'AMERICANO', 
          'ICE AMERICANO WITH VANILLA', 'DIRTY CREMA', 'DEEP OCEAN', 
          'KACANG', 'PISANG (MANUAL)'
      )
),
tx_grouped AS (
    SELECT id_transaksi, COUNT(standardized_menu) AS item_count
    FROM clean_sales
    GROUP BY id_transaksi
)
SELECT 
    COUNT(*) AS total_transaksi,
    SUM(CASE WHEN item_count = 1 THEN 1 ELSE 0 END) AS single_item,
    SUM(CASE WHEN item_count >= 2 THEN 1 ELSE 0 END) AS multi_item,
    ROUND(SUM(CASE WHEN item_count >= 2 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS pct_multi
FROM tx_grouped;


-- ------------------------------------------------------------------------------
-- QUERY 2: 27 MENU AKTIF BERSIH & RUANG KOMBINASI TEORITIS (351 PASANGAN)
-- ------------------------------------------------------------------------------
-- Tujuan : Membuktikan jumlah menu unik aktif setelah penggabungan varian dan
--          pembersihan dead stock tepat 27 menu, yang membentuk kombinasi
--          teoritis n*(n-1)/2 = 27*26/2 = 351 pasangan.
-- Target : total_menu_bersih = 27 | kombinasi_teoritis = 351
-- ------------------------------------------------------------------------------
WITH clean_basket AS (
    SELECT DISTINCT f.id_transaksi,
        CASE 
            WHEN dp.product_name IN ('HOT AMERICANO', 'ICE AMERICANO') THEN 'Americano (Hot / Ice)'
            WHEN dp.product_name IN ('HOT LATTE', 'ICE LATTE') THEN 'Cafe Latte (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CAPPUCINO', 'ICE CAPPUCINO') THEN 'Cappuccino (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPSUREN', 'ICE KOPSUREN') THEN 'Kopsuren (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CHOCOLITE', 'ICE CHOCOLITE') THEN 'Chocolate (Hot / Ice)'
            WHEN dp.product_name IN ('HOT MATCHA', 'ICE MATCHA') THEN 'Matcha (Hot / Ice)'
            WHEN dp.product_name IN ('HOT OVALTINE', 'ICE OVALTINE') THEN 'Ovaltine (Hot / Ice)'
            WHEN dp.product_name IN ('HOT TEA', 'ICE TEA', 'ICE TEA KECIL', 'ICE TEA BESAR') THEN 'Tea (Hot / Ice)'
            WHEN dp.product_name IN ('ICE LEMON TEA', 'LEMON TEA HOT') THEN 'Lemon Tea (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPI SUSU CARAMEL', 'ICE KOPI SUSU CARAMEL') THEN 'Caramel Latte (Hot / Ice)'
            WHEN dp.product_name IN ('MIE GORENG/REBUS', 'MIE GORENG/REBUS TELUR') THEN 'Mie Goreng/Rebus'
            WHEN dp.product_name IN ('TORIMISO', 'TORIMISO TELUR') THEN 'Torimiso'
            WHEN dp.product_name IN ('FRENCH FRIES', 'FRENCH FRIES 140 GRAM', 'FRENCH FRIES 200 GRAM') THEN 'French Fries'
            WHEN dp.product_name IN ('ESPRESSO SINGLE SHOOT', 'ESPRESSO DOUBLE SHOOT') THEN 'Espresso'
            WHEN dp.product_name IN ('MINERAL 600ML', 'MINERAL 1,5L') THEN 'Air Mineral'
            WHEN dp.product_name IN ('ROTI BAKAR COKLAT', 'ROTI BAKAR KEJU', 'ROTI BAKAR SPESIAL COKLAT KEJU') THEN 'Roti Bakar'
            WHEN dp.product_name IN ('PISANG', 'PISANG (MANUAL)') THEN 'Pisang'
            WHEN dp.product_name = 'POCARI/IONESIA' THEN 'Pocari/Ionesia'
            WHEN dp.product_name = 'ALL ROTI ANEKA RASA' THEN 'All Roti Aneka Rasa'
            ELSE dp.product_name
        END AS standardized_menu
    FROM warehouse.fact_sales_transaction_item f
    JOIN warehouse.dim_product dp ON f.product_id = dp.product_id
    WHERE dp.is_manual_entry = false AND dp.is_seasonal = false
      AND dp.product_name NOT IN (
          'AMERICANO 250ML', 'KOPSUREN 1L', 'CHEESE TOAST', 'AMERICANO', 
          'ICE AMERICANO WITH VANILLA', 'DIRTY CREMA', 'DEEP OCEAN', 
          'KACANG', 'PISANG (MANUAL)'
      )
),
multi_tx AS (
    SELECT id_transaksi FROM clean_basket GROUP BY id_transaksi HAVING COUNT(standardized_menu) >= 2
)
SELECT 
    COUNT(DISTINCT standardized_menu) AS total_menu_bersih,
    COUNT(DISTINCT standardized_menu) * (COUNT(DISTINCT standardized_menu) - 1) / 2 AS kombinasi_teoritis
FROM clean_basket
WHERE id_transaksi IN (SELECT id_transaksi FROM multi_tx);


-- ------------------------------------------------------------------------------
-- QUERY 3: PASANGAN AKTUAL (249 PASANGAN) & PASANGAN LOLOS ELBOW (108 PASANGAN)
-- ------------------------------------------------------------------------------
-- Tujuan : Membuktikan bahwa dari 351 pasang kemungkinan teoritis, tepat 249 pasangan
--          pernah muncul bersama (k >= 1), 102 pasangan bernilai nol (k = 0), dan
--          tepat 108 pasangan bertahan di ambang batas siku k >= 5 nota.
-- Target : total_pasangan_aktual = 249 | pasangan_lolos_elbow_k5 = 108 | pasangan_nol = 102
-- ------------------------------------------------------------------------------
WITH clean_basket AS (
    SELECT f.id_transaksi,
        CASE 
            WHEN dp.product_name IN ('HOT AMERICANO', 'ICE AMERICANO') THEN 'Americano (Hot / Ice)'
            WHEN dp.product_name IN ('HOT LATTE', 'ICE LATTE') THEN 'Cafe Latte (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CAPPUCINO', 'ICE CAPPUCINO') THEN 'Cappuccino (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPSUREN', 'ICE KOPSUREN') THEN 'Kopsuren (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CHOCOLITE', 'ICE CHOCOLITE') THEN 'Chocolate (Hot / Ice)'
            WHEN dp.product_name IN ('HOT MATCHA', 'ICE MATCHA') THEN 'Matcha (Hot / Ice)'
            WHEN dp.product_name IN ('HOT OVALTINE', 'ICE OVALTINE') THEN 'Ovaltine (Hot / Ice)'
            WHEN dp.product_name IN ('HOT TEA', 'ICE TEA', 'ICE TEA KECIL', 'ICE TEA BESAR') THEN 'Tea (Hot / Ice)'
            WHEN dp.product_name IN ('ICE LEMON TEA', 'LEMON TEA HOT') THEN 'Lemon Tea (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPI SUSU CARAMEL', 'ICE KOPI SUSU CARAMEL') THEN 'Caramel Latte (Hot / Ice)'
            WHEN dp.product_name IN ('MIE GORENG/REBUS', 'MIE GORENG/REBUS TELUR') THEN 'Mie Goreng/Rebus'
            WHEN dp.product_name IN ('TORIMISO', 'TORIMISO TELUR') THEN 'Torimiso'
            WHEN dp.product_name IN ('FRENCH FRIES', 'FRENCH FRIES 140 GRAM', 'FRENCH FRIES 200 GRAM') THEN 'French Fries'
            WHEN dp.product_name IN ('ESPRESSO SINGLE SHOOT', 'ESPRESSO DOUBLE SHOOT') THEN 'Espresso'
            WHEN dp.product_name IN ('MINERAL 600ML', 'MINERAL 1,5L') THEN 'Air Mineral'
            WHEN dp.product_name IN ('ROTI BAKAR COKLAT', 'ROTI BAKAR KEJU', 'ROTI BAKAR SPESIAL COKLAT KEJU') THEN 'Roti Bakar'
            WHEN dp.product_name IN ('PISANG', 'PISANG (MANUAL)') THEN 'Pisang'
            WHEN dp.product_name = 'POCARI/IONESIA' THEN 'Pocari/Ionesia'
            WHEN dp.product_name = 'ALL ROTI ANEKA RASA' THEN 'All Roti Aneka Rasa'
            ELSE dp.product_name
        END AS standardized_menu
    FROM warehouse.fact_sales_transaction_item f
    JOIN warehouse.dim_product dp ON f.product_id = dp.product_id
    WHERE dp.is_manual_entry = false AND dp.is_seasonal = false
      AND dp.product_name NOT IN (
          'AMERICANO 250ML', 'KOPSUREN 1L', 'CHEESE TOAST', 'AMERICANO', 
          'ICE AMERICANO WITH VANILLA', 'DIRTY CREMA', 'DEEP OCEAN', 
          'KACANG', 'PISANG (MANUAL)'
      )
    GROUP BY f.id_transaksi, standardized_menu
),
actual_pairs AS (
    SELECT b1.standardized_menu AS menu_a, b2.standardized_menu AS menu_b, COUNT(*) AS k
    FROM clean_basket b1
    JOIN clean_basket b2 ON b1.id_transaksi = b2.id_transaksi AND b1.standardized_menu < b2.standardized_menu
    GROUP BY b1.standardized_menu, b2.standardized_menu
)
SELECT 
    COUNT(*) AS total_pasangan_aktual,
    SUM(CASE WHEN k >= 5 THEN 1 ELSE 0 END) AS pasangan_lolos_elbow_k5,
    SUM(CASE WHEN k < 5 THEN 1 ELSE 0 END) AS pasangan_gugur_elbow,
    351 - COUNT(*) AS pasangan_nol_kemunculan
FROM actual_pairs;


-- ------------------------------------------------------------------------------
-- QUERY 4: DISTRIBUSI KURVA SIKU / ELBOW METHOD (k = 1 s.d. k = 20)
-- ------------------------------------------------------------------------------
-- Tujuan : Menghasilkan 20 baris data kemunculan bersama yang melandasi
--          visualisasi Kurva Siku (Gambar 4.1 skripsi).
-- Target : k=1 (249) -> k=2 (185) -> k=3 (150) -> k=4 (124) -> k=5 (108) -> k=20 (20)
-- ------------------------------------------------------------------------------
WITH clean_basket AS (
    SELECT f.id_transaksi,
        CASE 
            WHEN dp.product_name IN ('HOT AMERICANO', 'ICE AMERICANO') THEN 'Americano (Hot / Ice)'
            WHEN dp.product_name IN ('HOT LATTE', 'ICE LATTE') THEN 'Cafe Latte (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CAPPUCINO', 'ICE CAPPUCINO') THEN 'Cappuccino (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPSUREN', 'ICE KOPSUREN') THEN 'Kopsuren (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CHOCOLITE', 'ICE CHOCOLITE') THEN 'Chocolate (Hot / Ice)'
            WHEN dp.product_name IN ('HOT MATCHA', 'ICE MATCHA') THEN 'Matcha (Hot / Ice)'
            WHEN dp.product_name IN ('HOT OVALTINE', 'ICE OVALTINE') THEN 'Ovaltine (Hot / Ice)'
            WHEN dp.product_name IN ('HOT TEA', 'ICE TEA', 'ICE TEA KECIL', 'ICE TEA BESAR') THEN 'Tea (Hot / Ice)'
            WHEN dp.product_name IN ('ICE LEMON TEA', 'LEMON TEA HOT') THEN 'Lemon Tea (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPI SUSU CARAMEL', 'ICE KOPI SUSU CARAMEL') THEN 'Caramel Latte (Hot / Ice)'
            WHEN dp.product_name IN ('MIE GORENG/REBUS', 'MIE GORENG/REBUS TELUR') THEN 'Mie Goreng/Rebus'
            WHEN dp.product_name IN ('TORIMISO', 'TORIMISO TELUR') THEN 'Torimiso'
            WHEN dp.product_name IN ('FRENCH FRIES', 'FRENCH FRIES 140 GRAM', 'FRENCH FRIES 200 GRAM') THEN 'French Fries'
            WHEN dp.product_name IN ('ESPRESSO SINGLE SHOOT', 'ESPRESSO DOUBLE SHOOT') THEN 'Espresso'
            WHEN dp.product_name IN ('MINERAL 600ML', 'MINERAL 1,5L') THEN 'Air Mineral'
            WHEN dp.product_name IN ('ROTI BAKAR COKLAT', 'ROTI BAKAR KEJU', 'ROTI BAKAR SPESIAL COKLAT KEJU') THEN 'Roti Bakar'
            WHEN dp.product_name IN ('PISANG', 'PISANG (MANUAL)') THEN 'Pisang'
            WHEN dp.product_name = 'POCARI/IONESIA' THEN 'Pocari/Ionesia'
            WHEN dp.product_name = 'ALL ROTI ANEKA RASA' THEN 'All Roti Aneka Rasa'
            ELSE dp.product_name
        END AS menu
    FROM warehouse.fact_sales_transaction_item f
    JOIN warehouse.dim_product dp ON f.product_id = dp.product_id
    WHERE dp.is_manual_entry = false AND dp.is_seasonal = false
      AND dp.product_name NOT IN (
          'AMERICANO 250ML', 'KOPSUREN 1L', 'CHEESE TOAST', 'AMERICANO', 
          'ICE AMERICANO WITH VANILLA', 'DIRTY CREMA', 'DEEP OCEAN', 
          'KACANG', 'PISANG (MANUAL)'
      )
    GROUP BY f.id_transaksi, menu
),
pairs AS (
    SELECT b1.menu AS menu_a, b2.menu AS menu_b, COUNT(*) AS k
    FROM clean_basket b1
    JOIN clean_basket b2 ON b1.id_transaksi = b2.id_transaksi AND b1.menu < b2.menu
    GROUP BY b1.menu, b2.menu
)
SELECT 
    thresh.k,
    ROUND(thresh.k * 100.0 / 1620, 2) AS min_support_pct,
    COUNT(p.k) AS pasangan_bertahan,
    ROUND(COUNT(p.k) * 100.0 / 249, 1) AS pct_bertahan
FROM generate_series(1, 20) AS thresh(k)
LEFT JOIN pairs p ON p.k >= thresh.k
GROUP BY thresh.k
ORDER BY thresh.k;


-- ------------------------------------------------------------------------------
-- QUERY 5: FILTER LIFT RATIO SINERGI (34 PASANGAN SINERGI VS 74 NETRAL/SUBSTITUSI)
-- ------------------------------------------------------------------------------
-- Tujuan : Memisahkan 34 pasangan komplementer sejati (Lift > 1,0) dari 74 pasangan
--          netral/substitusi (Lift <= 1,0) pada kelompok 108 pasangan lolos siku.
-- Target : total_pairs_k5 = 108 | lift_positif = 34 | lift_netral_substitusi = 74
-- ------------------------------------------------------------------------------
WITH clean_basket AS (
    SELECT f.id_transaksi,
        CASE 
            WHEN dp.product_name IN ('HOT AMERICANO', 'ICE AMERICANO') THEN 'Americano (Hot / Ice)'
            WHEN dp.product_name IN ('HOT LATTE', 'ICE LATTE') THEN 'Cafe Latte (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CAPPUCINO', 'ICE CAPPUCINO') THEN 'Cappuccino (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPSUREN', 'ICE KOPSUREN') THEN 'Kopsuren (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CHOCOLITE', 'ICE CHOCOLITE') THEN 'Chocolate (Hot / Ice)'
            WHEN dp.product_name IN ('HOT MATCHA', 'ICE MATCHA') THEN 'Matcha (Hot / Ice)'
            WHEN dp.product_name IN ('HOT OVALTINE', 'ICE OVALTINE') THEN 'Ovaltine (Hot / Ice)'
            WHEN dp.product_name IN ('HOT TEA', 'ICE TEA', 'ICE TEA KECIL', 'ICE TEA BESAR') THEN 'Tea (Hot / Ice)'
            WHEN dp.product_name IN ('ICE LEMON TEA', 'LEMON TEA HOT') THEN 'Lemon Tea (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPI SUSU CARAMEL', 'ICE KOPI SUSU CARAMEL') THEN 'Caramel Latte (Hot / Ice)'
            WHEN dp.product_name IN ('MIE GORENG/REBUS', 'MIE GORENG/REBUS TELUR') THEN 'Mie Goreng/Rebus'
            WHEN dp.product_name IN ('TORIMISO', 'TORIMISO TELUR') THEN 'Torimiso'
            WHEN dp.product_name IN ('FRENCH FRIES', 'FRENCH FRIES 140 GRAM', 'FRENCH FRIES 200 GRAM') THEN 'French Fries'
            WHEN dp.product_name IN ('ESPRESSO SINGLE SHOOT', 'ESPRESSO DOUBLE SHOOT') THEN 'Espresso'
            WHEN dp.product_name IN ('MINERAL 600ML', 'MINERAL 1,5L') THEN 'Air Mineral'
            WHEN dp.product_name IN ('ROTI BAKAR COKLAT', 'ROTI BAKAR KEJU', 'ROTI BAKAR SPESIAL COKLAT KEJU') THEN 'Roti Bakar'
            WHEN dp.product_name IN ('PISANG', 'PISANG (MANUAL)') THEN 'Pisang'
            WHEN dp.product_name = 'POCARI/IONESIA' THEN 'Pocari/Ionesia'
            WHEN dp.product_name = 'ALL ROTI ANEKA RASA' THEN 'All Roti Aneka Rasa'
            ELSE dp.product_name
        END AS menu
    FROM warehouse.fact_sales_transaction_item f
    JOIN warehouse.dim_product dp ON f.product_id = dp.product_id
    WHERE dp.is_manual_entry = false AND dp.is_seasonal = false
      AND dp.product_name NOT IN (
          'AMERICANO 250ML', 'KOPSUREN 1L', 'CHEESE TOAST', 'AMERICANO', 
          'ICE AMERICANO WITH VANILLA', 'DIRTY CREMA', 'DEEP OCEAN', 
          'KACANG', 'PISANG (MANUAL)'
      )
    GROUP BY f.id_transaksi, menu
),
multi_baskets AS (
    SELECT id_transaksi, menu
    FROM clean_basket
    WHERE id_transaksi IN (
        SELECT id_transaksi FROM clean_basket GROUP BY id_transaksi HAVING COUNT(menu) >= 2
    )
),
single_freq AS (
    SELECT menu, COUNT(*) AS n_item FROM multi_baskets GROUP BY menu
),
pairs AS (
    SELECT 
        b1.menu AS menu_a, 
        b2.menu AS menu_b, 
        COUNT(*) AS k_ab,
        ROUND((COUNT(*) * 1620.0) / (s1.n_item * s2.n_item), 2) AS lift_ratio
    FROM multi_baskets b1
    JOIN multi_baskets b2 ON b1.id_transaksi = b2.id_transaksi AND b1.menu < b2.menu
    JOIN single_freq s1 ON b1.menu = s1.menu
    JOIN single_freq s2 ON b2.menu = s2.menu
    GROUP BY b1.menu, b2.menu, s1.n_item, s2.n_item
    HAVING COUNT(*) >= 5
)
SELECT 
    COUNT(*) AS total_pairs_k5,
    SUM(CASE WHEN lift_ratio > 1.0 THEN 1 ELSE 0 END) AS lift_positif,
    SUM(CASE WHEN lift_ratio <= 1.0 THEN 1 ELSE 0 END) AS lift_netral_substitusi
FROM pairs;


-- ------------------------------------------------------------------------------
-- QUERY 6: PEMBENTUKAN 68 ATURAN TERARAH & FILTER CONFIDENCE >= 5% (46 ATURAN)
-- ------------------------------------------------------------------------------
-- Tujuan : Membuktikan bahwa 34 pasangan sinergi menghasilkan 68 aturan terarah,
--          dan filter Confidence >= 5,0% menyaring 22 aturan lemah sehingga
--          menghasilkan tepat 46 aturan asosiasi final.
-- Target : total_aturan_kandidat = 68 | aturan_final_conf5 = 46 | gugur_conf5 = 22
-- ------------------------------------------------------------------------------
WITH clean_basket AS (
    SELECT f.id_transaksi,
        CASE 
            WHEN dp.product_name IN ('HOT AMERICANO', 'ICE AMERICANO') THEN 'Americano (Hot / Ice)'
            WHEN dp.product_name IN ('HOT LATTE', 'ICE LATTE') THEN 'Cafe Latte (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CAPPUCINO', 'ICE CAPPUCINO') THEN 'Cappuccino (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPSUREN', 'ICE KOPSUREN') THEN 'Kopsuren (Hot / Ice)'
            WHEN dp.product_name IN ('HOT CHOCOLITE', 'ICE CHOCOLITE') THEN 'Chocolate (Hot / Ice)'
            WHEN dp.product_name IN ('HOT MATCHA', 'ICE MATCHA') THEN 'Matcha (Hot / Ice)'
            WHEN dp.product_name IN ('HOT OVALTINE', 'ICE OVALTINE') THEN 'Ovaltine (Hot / Ice)'
            WHEN dp.product_name IN ('HOT TEA', 'ICE TEA', 'ICE TEA KECIL', 'ICE TEA BESAR') THEN 'Tea (Hot / Ice)'
            WHEN dp.product_name IN ('ICE LEMON TEA', 'LEMON TEA HOT') THEN 'Lemon Tea (Hot / Ice)'
            WHEN dp.product_name IN ('HOT KOPI SUSU CARAMEL', 'ICE KOPI SUSU CARAMEL') THEN 'Caramel Latte (Hot / Ice)'
            WHEN dp.product_name IN ('MIE GORENG/REBUS', 'MIE GORENG/REBUS TELUR') THEN 'Mie Goreng/Rebus'
            WHEN dp.product_name IN ('TORIMISO', 'TORIMISO TELUR') THEN 'Torimiso'
            WHEN dp.product_name IN ('FRENCH FRIES', 'FRENCH FRIES 140 GRAM', 'FRENCH FRIES 200 GRAM') THEN 'French Fries'
            WHEN dp.product_name IN ('ESPRESSO SINGLE SHOOT', 'ESPRESSO DOUBLE SHOOT') THEN 'Espresso'
            WHEN dp.product_name IN ('MINERAL 600ML', 'MINERAL 1,5L') THEN 'Air Mineral'
            WHEN dp.product_name IN ('ROTI BAKAR COKLAT', 'ROTI BAKAR KEJU', 'ROTI BAKAR SPESIAL COKLAT KEJU') THEN 'Roti Bakar'
            WHEN dp.product_name IN ('PISANG', 'PISANG (MANUAL)') THEN 'Pisang'
            WHEN dp.product_name = 'POCARI/IONESIA' THEN 'Pocari/Ionesia'
            WHEN dp.product_name = 'ALL ROTI ANEKA RASA' THEN 'All Roti Aneka Rasa'
            ELSE dp.product_name
        END AS menu
    FROM warehouse.fact_sales_transaction_item f
    JOIN warehouse.dim_product dp ON f.product_id = dp.product_id
    WHERE dp.is_manual_entry = false AND dp.is_seasonal = false
      AND dp.product_name NOT IN (
          'AMERICANO 250ML', 'KOPSUREN 1L', 'CHEESE TOAST', 'AMERICANO', 
          'ICE AMERICANO WITH VANILLA', 'DIRTY CREMA', 'DEEP OCEAN', 
          'KACANG', 'PISANG (MANUAL)'
      )
    GROUP BY f.id_transaksi, menu
),
multi_baskets AS (
    SELECT id_transaksi, menu
    FROM clean_basket
    WHERE id_transaksi IN (
        SELECT id_transaksi FROM clean_basket GROUP BY id_transaksi HAVING COUNT(menu) >= 2
    )
),
single_freq AS (
    SELECT menu, COUNT(*) AS n_item FROM multi_baskets GROUP BY menu
),
pairs AS (
    SELECT 
        b1.menu AS menu_a, 
        b2.menu AS menu_b, 
        COUNT(*) AS k_ab,
        s1.n_item AS n_a,
        s2.n_item AS n_b,
        ROUND((COUNT(*) * 1620.0) / (s1.n_item * s2.n_item), 2) AS lift_ratio
    FROM multi_baskets b1
    JOIN multi_baskets b2 ON b1.id_transaksi = b2.id_transaksi AND b1.menu < b2.menu
    JOIN single_freq s1 ON b1.menu = s1.menu
    JOIN single_freq s2 ON b2.menu = s2.menu
    GROUP BY b1.menu, b2.menu, s1.n_item, s2.n_item
    HAVING COUNT(*) >= 5 AND ((COUNT(*) * 1620.0) / (s1.n_item * s2.n_item)) > 1.0
),
rules AS (
    -- A -> B
    SELECT menu_a AS antecedent, menu_b AS consequent, k_ab, ROUND(k_ab * 100.0 / n_a, 1) AS confidence_pct, lift_ratio FROM pairs
    UNION ALL
    -- B -> A
    SELECT menu_b AS antecedent, menu_a AS consequent, k_ab, ROUND(k_ab * 100.0 / n_b, 1) AS confidence_pct, lift_ratio FROM pairs
)
SELECT 
    COUNT(*) AS total_aturan_kandidat,
    SUM(CASE WHEN confidence_pct >= 5.0 THEN 1 ELSE 0 END) AS aturan_final_conf5,
    SUM(CASE WHEN confidence_pct < 5.0 THEN 1 ELSE 0 END) AS gugur_conf5
FROM rules;


-- ------------------------------------------------------------------------------
-- QUERY 7: TRACE MENU KUNCI TERANCAM PUNAH (TABEL 4.2: PELESTARIAN MENU F&B)
-- ------------------------------------------------------------------------------
-- Tujuan : Membuktikan transaksi riil bahwa V60+Chocolate terjual tepat 5 kali,
--          V60+Fries tepat 5 kali, dan Matcha+Roti Bakar tepat 6 kali, sehingga
--          kenaikan k ke 6 memusnahkan Special Brew 60% dan k ke 7 memusnahkan
--          pasangan Matcha+Roti Bakar.
-- Target : V60+Americano=8 | Clear Coffee+Roti=7 | Matcha+Roti=6 | V60+Choco=5 | V60+Fries=5
-- ------------------------------------------------------------------------------
WITH clean_basket AS (
    SELECT f.id_transaksi,
        CASE 
            WHEN dp.product_name IN ('HOT CHOCOLITE', 'ICE CHOCOLITE') THEN 'Chocolate (Hot / Ice)'
            WHEN dp.product_name IN ('HOT MATCHA', 'ICE MATCHA') THEN 'Matcha (Hot / Ice)'
            WHEN dp.product_name IN ('ROTI BAKAR COKLAT', 'ROTI BAKAR KEJU', 'ROTI BAKAR SPESIAL COKLAT KEJU') THEN 'Roti Bakar'
            WHEN dp.product_name IN ('FRENCH FRIES', 'FRENCH FRIES 140 GRAM', 'FRENCH FRIES 200 GRAM') THEN 'French Fries'
            WHEN dp.product_name IN ('HOT AMERICANO', 'ICE AMERICANO') THEN 'Americano (Hot / Ice)'
            ELSE dp.product_name
        END AS menu
    FROM warehouse.fact_sales_transaction_item f
    JOIN warehouse.dim_product dp ON f.product_id = dp.product_id
    GROUP BY f.id_transaksi, menu
)
SELECT 
    b1.menu AS menu_a, 
    b2.menu AS menu_b, 
    COUNT(*) AS struk_bersama,
    ROUND(COUNT(*) * 100.0 / 1620, 2) AS support_multi_persen
FROM clean_basket b1
JOIN clean_basket b2 ON b1.id_transaksi = b2.id_transaksi AND b1.menu < b2.menu
WHERE (b1.menu = 'V60/ICE JAPANESE COFFEE' AND b2.menu IN ('Chocolate (Hot / Ice)', 'French Fries', 'Americano (Hot / Ice)'))
   OR (b1.menu = 'Matcha (Hot / Ice)' AND b2.menu = 'Roti Bakar')
   OR (b1.menu = 'CLEAR COFFEE ICE' AND b2.menu = 'All Roti Aneka Rasa')
GROUP BY b1.menu, b2.menu
ORDER BY struk_bersama DESC;

