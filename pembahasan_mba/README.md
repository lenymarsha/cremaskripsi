# STRUKTUR FOLDER PEMBAHASAN MARKET BASKET ANALYSIS (MBA)
**Crema Coffee Gandaria — Skripsi Program Studi S1 Sistem Informasi**

Folder ini adalah **satu-satunya repositori resmi** yang memuat seluruh aset penulisan Bab 4, data audit, query SQL, skrip komputasi, dan lampiran skripsi. Seluruh file di sini telah tervalidasi 100% terhadap basis data PostgreSQL tanpa ada data acak atau *hardcode*.

---

### Daftar Berkas Utama & Fungsinya

| No | Nama Berkas | Format | Fungsi & Keterangan |
|:---:|:---|:---:|:---|
| **1** | `01_DOKUMEN_MASTER_BAB_4_SKRIPSI_FINAL.docx` | Word (.docx) | **DOKUMEN MASTER SKRIPSI DEFINITIF (REVISI LENGKAP & WATERFALL RAW DATA)**: Naskah lengkap Bab 4 (Sub-bab 4.1 s.d. 4.9) berstandar akademik Sistem Informasi, mengalir dari konteks data mentah 7.933 nota -> cleansing waterfall -> segmentasi single/multi-item -> standarisasi varian menu -> penentuan parameter Apriori empiris (Elbow, Lift, Confidence) -> klasterisasi POS. Dilengkapi tabel komparasi, kotak rumus formal, kurva 300 DPI, dan sitasi APA 7th. |
| **2** | `01_DOKUMEN_FINAL_BAB_4_PEMBAHASAN_MBA.md` | Markdown (.md) | Versi teks Markdown resmi Bab 4 terbaru yang sudah diselaraskan 100% dengan naskah Word definitif. |
| **3** | `02_BUKTI_FAKTA_TRACE_DATA_SKRIPSI.xlsx` | Excel (.xlsx) | **BUKU KERJA AUDIT MULTI-SHEET**: Berisi 7 sheet penelusuran data faktual (Katalog SQL, Sebaran Elbow 1–20, Sensitivitas k vs Aturan, 249 Pasangan Lengkap, 102 Pasangan Nol Kemunculan, Evaluasi Confidence, dan 46 Aturan Final). |
| **4** | `03_KUMPULAN_QUERY_POSTGRESQL.sql` | SQL (.sql) | **KATALOG 7 QUERY POSTGRESQL**: Berisi naskah lengkap seluruh query SQL yang dapat dijalankan langsung di pgAdmin untuk mereplikasi angka 6.543 -> 1.620 -> 27 -> 351 -> 249 -> 108 -> 34 -> 68 -> 46. |
| **5** | `04_script_generate_kurva.py` | Python (.py) | **SKRIP PEMBUAT GRAFIK KURVA**: Skrip Python (Matplotlib) resmi untuk menghasilkan Gambar 4.1 (Kurva Siku Elbow) dan Gambar 4.2 (Kurva Sensitivitas Confidence) secara presisi langsung dari PostgreSQL. |
| **6** | `gambar_4_1_kurva_elbow_support.png` | Gambar (PNG) | Visualisasi Kurva Siku (Elbow Method) resolusi tinggi (300 DPI) dengan garis penanda titik siku optimal di $k = 5$ (108 pasangan). |
| **7** | `gambar_4_2_sensitivitas_confidence.png` | Gambar (PNG) | Visualisasi Kurva Sensitivitas Minimum Confidence resolusi tinggi (300 DPI) yang memperlihatkan dataran stabil (*plateau*) di ambang 5% (46 aturan). |
| **8** | `lampiran_108_pasangan_k5.xlsx` & `.csv` | Excel / CSV | Lampiran resmi seluruh 108 pasangan menu yang lolos titik siku ($k \ge 5$), lengkap dengan ranking, frekuensi, Support, nilai Lift, dan status filternya. |
| **9** | `lampiran_seluruh_249_pasangan.csv` | CSV (.csv) | Lampiran data mentah seluruh 249 pasangan menu aktual ($k \ge 1$) dari frekuensi 263 nota hingga 1 nota. |
| **10** | `DOKUMENTASI_QUERY_DAN_DATA_FAKTUAL_SKRIPSI.docx` | Word (.docx) | Dokumen panduan query SQL, tujuan analisis, output pgAdmin, dan naskah pembelaan sidang (Defense Script) untuk import Google Docs. |

---

### Alur Verifikasi Data Cepat untuk Sidang Skripsi

1. **Jalankan Query di pgAdmin**: Buka `03_KUMPULAN_QUERY_POSTGRESQL.sql`, lalu eksekusi Query 1 sampai 7 satu per satu.
2. **Cocokkan dengan Excel**: Bandingkan output hasil pgAdmin dengan angka pada masing-masing sheet di `02_BUKTI_FAKTA_TRACE_DATA_SKRIPSI.xlsx`.
3. **Cek Naskah Pembahasan**: Seluruh angka di naskah `01_DOKUMEN_FINAL_BAB_4_PEMBAHASAN_MBA.docx` dipastikan 100% konsisten dengan hasil query basis data.

