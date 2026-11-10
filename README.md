# Sales Intelligence Dashboard — Crema Coffee Gandaria

Dashboard Business Intelligence untuk evaluasi performa penjualan, portofolio menu (Menu Engineering Matrix Kasavana & Smith), analisis asosiasi keranjang belanja (Market Basket Analysis Apriori), serta manajemen data transaksi pada Crema Coffee Gandaria.

---

##  Cara Menjalankan Aplikasi dan Pengujian

### 1. Menjalankan Dashboard
Jalankan satu perintah berikut di terminal pada direktori proyek:
```bash
streamlit run app.py
```
Aplikasi akan terbuka otomatis di peramban web pada alamat `http://localhost:8501`.

### 2. Menjalankan Seluruh Pengujian Otomatis
Jalankan suite pengujian lengkap (unit test, rekonsiliasi data, skenario filter, dan AppTest):
```bash
python -m pytest -v
```

### 3. Menjalankan Pengujian Responsif & Benchmark Playwright
Jalankan pengujian responsif lintas 5 resolusi layar (1920px, 1440px, 1024px, 768px, 390px) serta pencatatan kecepatan render:
```bash
python tests/run_responsive_and_benchmarks.py
```
Seluruh 20 tangkapan layar responsif akan tersimpan otomatis di direktori `tests/screenshots/`.

---

## 🗺️ Peta Kode Program

Struktur berkas dirancang datar, modular, dan mudah dipahami:

| Nama Berkas | Fungsi Utama (Satu Kalimat) | Kapan Perlu Diubah? |
| :--- | :--- | :--- |
| `app.py` | Mengatur konfigurasi halaman wide, judul tab, ikon, dan navigasi 4 halaman utama via `st.navigation`. | Saat ingin mengubah judul tab, logo sidebar, atau menambah/mengurangi halaman. |
| `config.py` | Menyimpan seluruh konstanta terpusat: kredensial database, palet warna Tailwind, rasio HPP, nama bulan/hari, dan parameter algoritma. | Saat ingin mengganti warna tema, rasio HPP bahan baku, batas ukuran unggahan, atau parameter Apriori. |
| `database.py` | Mengelola koneksi database SQLAlchemy dan menjalankan kueri agregasi SQL terparameterisasi ke PostgreSQL. | Saat ingin mengoptimalkan kueri SQL, menambah field agregasi baru, atau mengubah logika kueri data. |
| `filters.py` | Merender bilah filter terpusat di atas halaman analisis dan menyinkronkan state filter antar-halaman secara aman. | Saat ingin menambah filter baru atau mengubah preset pilihan periode. |
| `metrics.py` | Menyediakan fungsi format standar mata uang Rupiah, desimal/ribuan Indonesia, format tanggal, dan definisi tooltip KPI. | Saat ingin mengubah format tampilan angka atau memperbarui teks tooltip definisi metrik. |
| `menu_engineering.py` | Menghitung klasifikasi Item Movement (Fast vs Slow Moving) dan pemetaan 4 Kuadran Kasavana & Smith (Stars, Plowhorses, Puzzles, Dogs). | Saat ingin menyesuaikan rumus ambang batas kuadran atau kriteria klasifikasi popularitas. |
| `basket_analysis.py` | Mengeksekusi penambangan aturan asosiasi Apriori (Support, Confidence, Lift), visualisasi grafik jaringan produk, dan rekomendasi bundling. | Saat ingin memodifikasi logika pembentukan aturan asosiasi atau tata letak grafik jaringan produk. |
| `etl.py` | Menangani validasi berkas unggahan POS YouTap, pembersihan teks, rekonsiliasi harga kasir, dan pemuatan data inkremental anti-duplikasi. | Saat struktur kolom ekspor YouTap berubah atau aturan normalisasi kasir perlu disesuaikan. |
| `ui.py` | Menyuntikkan tema CSS Tailwind, header halaman, komponen kartu KPI, dan styling layout Plotly. | Saat ingin menyesuaikan tata letak kartu, jarak spasi, atau tipografi komponen visual. |
| `style.css` | Berkas stylesheet CSS untuk penataan tema biru Crema, sidebar biru gelap, kartu putih, tabel, dan responsivitas mobile 390px. | Saat ingin mengubah styling visual murni seperti border radius, bayangan, atau padding komponen. |
| `pages/overview.py` | Halaman ringkasan eksekutif: 5 kartu KPI, tren pendapatan bulanan/harian, moving average, donat weekday/weekend, dan heatmap jam sibuk. | Saat ingin memodifikasi visualisasi atau metrik pada halaman Overview. |
| `pages/menu_performance.py` | Halaman evaluasi performa menu: diagram horizontal Item Movement, scatter plot 4 Kuadran Kasavana & Smith, dan tabel audit menu terpaginasi. | Saat ingin mengubah tampilan analisis menu atau kolom tabel performa menu. |
| `pages/market_basket_analysis.py` | Halaman analisis keranjang belanja: tabel aturan asosiasi Apriori, grafik jaringan produk 10 aturan teratas, dan 3 kartu rekomendasi bundling. | Saat ingin mengubah visualisasi atau kartu rekomendasi bundling. |
| `pages/data_management.py` | Halaman tata kelola data: area drag & drop berkas YouTap, pelaporan ringkasan ETL, riwayat unggahan, dan tabel audit transaksi terpaginasi di DB. | Saat ingin menambah validasi berkas baru atau menambah filter pada audit transaksi. |
| `etl_pipeline/sql/migration_upload_log_and_unique.sql` | Skrip migrasi database untuk membuat tabel `warehouse.upload_log` dan menambahkan indeks unik anti-duplikasi pada `fact_sales_transaction_item`. | Dijalankan satu kali pada database PostgreSQL untuk mengaktifkan audit unggahan dan pencegahan duplikasi data. |

---

## 🔄 Alur Data dalam 5 Langkah Sederhana

```
[1. Unggah POS YouTap] ➔ [2. Pipeline ETL] ➔ [3. PostgreSQL Star Schema] ➔ [4. Bilah Filter] ➔ [5. Visualisasi Streamlit]
```

1. **Unggah (Upload):** Pengguna mengunggah berkas `.xlsx` atau `.csv` hasil ekspor POS YouTap melalui halaman Data Management.
2. **ETL (Extract, Transform, Load):** Berkas divalidasi format dan kolomnya, dibersihkan nama menunya, dinormalisasi harga satuannya jika ada anomali kasir, dihitung HPP dan marginnya, lalu diberi penomoran urut baris per nota (`line_no`).
3. **Database (Warehouse):** Data dimuat secara inkremental ke tabel dimensi (`dim_date`, `dim_time`, `dim_product`, `dim_payment`) dan tabel fakta (`fact_sales_transaction_item`). Pengunggahan ulang berkas yang sama otomatis dilewati berkat indeks unik `(id_transaksi, product_id, line_no)` tanpa menggandakan omzet. Riwayat unggahan dicatat di `warehouse.upload_log`.
4. **Filter:** Bilah filter di bagian atas halaman membaca tanggal dan opsi dari database. Nilai pilihan pengguna disimpan di `st.session_state` sehingga tetap sinkron saat pengguna berpindah halaman.
5. **Tampil (Dashboard):** Kueri SQL teragregasi mengambil data sesuai kriteria filter, dihitung metriknya, lalu dirender ke kartu KPI dan grafik interaktif Plotly dalam waktu kurang dari 3 detik.

---

## 🛠️ Panduan Mengubah Hal-Hal yang Sering Diubah

### A. Mengganti Warna Tema
Buka berkas `config.py` dan ubah nilai heksadesimal pada bagian **Palet Warna Resmi Tailwind CSS**:
- Aksen utama: ubah `COLOR_PRIMARY = "#2563EB"`
- Sidebar: ubah `COLOR_SIDEBAR_BG = "#172554"`
- Warna grafik batang: ubah `COLOR_CHART_BAR = "#3B82F6"`

### B. Menambah Kategori Menu atau Rasio HPP Baru
Buka berkas `config.py`:
- Tambahkan nama menu ke kategori di dictionary `CATEGORY_MAP`:
  ```python
  "MENU BARU": "Coffee - Pre & Post Game",
  ```
- Jika ada kategori baru dengan persentase modal berbeda, tambahkan ke dictionary `HPP_RATIO_MAP`:
  ```python
  "Kategori Baru": 0.65,  # Modal 65%, Margin 35%
  ```

### C. Mengubah Batas Ukuran Berkas Unggahan
1. Buka berkas `config.py` dan ubah:
   ```python
   MAX_UPLOAD_SIZE_MB = 15  # Ubah dari 10 menjadi 15 MB
   ```
2. Buka berkas `.streamlit/config.toml` dan sesuaikan batas server:
   ```toml
   [server]
   maxUploadSize = 15
   ```

### D. Mengubah Parameter Algoritma Apriori (Market Basket)
Buka berkas `config.py` pada bagian **Parameter Algoritma Apriori**:
```python
APRIORI_MIN_SUPPORT = 0.001     # 0.1% ambang kemunculan bersama
APRIORI_MIN_CONFIDENCE = 0.05   # 5.0% ambang kepastian
APRIORI_MIN_LIFT = 1.0          # Syarat korelasi positif
```

### E. Menambah Satu KPI Baru di Halaman Overview
1. Di `database.py`, tambahkan kalkulasi agregasi pada kueri `get_overview_kpis`:
   ```sql
   COALESCE(SUM(f.gross_profit), 0) AS total_profit
   ```
2. Di `metrics.py`, tambahkan teks penjelasan tooltip pada fungsi `get_kpi_tooltips()`.
3. Di `pages/overview.py`, tambahkan kolom baru pada pemanggilan `st.columns`:
   ```python
   c1, c2, c3, c4, c5, c6 = st.columns(6)
   with c6:
       render_kpi_card("Total Profit", format_rupiah(kpi_data["profit"]), tooltips["Total Profit"])
   ```

---

## 📋 Catatan Teknis & Keputusan Desain

1. **Pencegahan Duplikasi Data Unggahan Tanpa Menghapus Baris Sah Ganda:**
   Di kasir kafe, satu nomor nota transaksi terkadang memuat produk yang sama pada dua baris struk yang berbeda (misalnya barista memasukkan 1 cup Americano dingin dan kemudian menambah 1 cup Americano panas/tambahan pada baris struk terpisah). Jika kunci unik hanya menggunakan `(id_transaksi, product_id)`, baris kedua yang sah akan ditolak. Sistem mengatasi ini dengan menambahkan penomoran urut baris `line_no` via `ROW_NUMBER() OVER (PARTITION BY id_transaksi, product_name)` sehingga kunci unik `(id_transaksi, product_id, line_no)` menjamin baris ganda yang sah tetap tersimpan, namun jika berkas yang sama diunggah ulang, seluruh baris duplikat otomatis dilewati (`ON CONFLICT DO NOTHING`).
2. **Bulan Sebagian (Partial Months) Tidak Dihitung Sebagai PEAK/LOWEST:**
   Data transaksi dimulai pada 23 Agustus 2025 dan berakhir pada 24 Agustus 2026. Kedua bulan ini memiliki jumlah hari aktif yang tidak penuh (Agustus 2025 hanya 9 hari, Agustus 2026 hanya 24 hari). Jika dihitung apa adanya, Agustus 2025 akan salah terdeteksi sebagai bulan terendah (*Lowest Month*), padahal omzet hariannya normal. Sistem menandai bulan tidak penuh dengan arsiran pola garis (`/`), melabelinya `(sebagian)`, dan mengecualikannya dari penentuan PEAK, LOWEST, serta Moving Average 3 Bulan.
3. **Penyaringan Apriori yang Menjaga Keutuhan Keranjang Belanja:**
   Algoritma Apriori membutuhkan keutuhan seluruh isi keranjang belanja untuk mengukur peluang kemunculan bersama secara akurat. Oleh karena itu, penambangan aturan asosiasi dijalankan pada seluruh transaksi yang lolos filter tanggal dan metode pembayaran tanpa baris input manual. Filter kategori menu hanya menyaring tampilan aturan akhir (menampilkan aturan yang mengandung minimal satu produk dari kategori terpilih), sehingga nilai Support, Confidence, dan Lift tetap valid dan tidak bias.
4. **Pencegahan Error Pemilihan Kalender Satu Sisi:**
   Komponen `st.date_input` pada Streamlit mengembalikan tuple 1 elemen saat pengguna baru mengklik tanggal pertama di kalender. Sistem mendeteksi kondisi ini dan tetap mempertahankan rentang tanggal aktif sebelumnya sampai pengguna selesai mengklik tanggal kedua, mencegah terjadinya `ValueError` atau kedipan layar (*screen flickering*).
5. **Pengurutan Numerik pada Tabel Data:**
   Tabel audit menggunakan konfigurasi bawaan `st.column_config.NumberColumn`, sehingga angka diformat dengan format standar bisnis Indonesia (Rp dan titik ribuan) namun data dasarnya tetap berjenis numerik. Hal ini memastikan fitur pengurutan kolom (*sorting*) saat header diklik tetap mengurutkan nilai secara matematis benar (bukan urutan alfabetik string).

