# PANDUAN DAN CONTOH PERHITUNGAN MANUAL MATEMATIS
## MENU ENGINEERING MATRIX (MEM) DAN MARKET BASKET ANALYSIS (MBA)
**Program Studi S1 Sistem Informasi — Universitas Tarumanagara**  
**Penyusun:** Leny Marshalina (NIM: 825230127)  
**Objek Penelitian:** Crema Coffee Gandaria, Jakarta Selatan  

---

### 1. Pendahuluan dan Konteks Data Uji

Dokumen ini menyajikan pembuktian komputasi matematis langkah-demi-langkah (*step-by-step manual calculation*) untuk menguji dan memvalidasi algoritma **Menu Engineering Matrix (MEM)** dan **Market Basket Analysis (MBA)** yang diintegrasikan ke dalam sistem *Business Intelligence* Crema Coffee. 

Seluruh angka pada contoh perhitungan ini dihitung secara eksak dari sampel data transaksi kasir *Point of Sale* (POS) YouTap pada tanggal **22 Agustus 2026** (nomor baris 28 s.d. 50 pada lembar kerja `merchant_transaction.xlsx`). Pemrosesan data sepenuhnya mengadopsi standar pembersihan dan standarisasi Bab 4 skripsi:
1. **Pembersihan Entri Non-Katalog:** Baris ke-8 bertuliskan `INPUT MANUAL` (nominal Rp 8.000) disaring dan dieliminasi dari analisis karena merupakan entri pembayaran borongan tanpa atribut menu produk fisik.
2. **Standarisasi Varian Menu:** Penggabungan varian penyajian (misalnya *Hot Americano* dan *Ice Americano* digabung menjadi *Americano (Hot / Ice)*; ukuran *Mineral 600ml* dan *1,5L* digabung menjadi *Air Mineral*).
3. **Hasil Data Bersih:** Dari 23 baris mentah awal (16 nomor nota), dihasilkan tepat **22 baris transaksi bersih** yang merepresentasikan **11 Menu Standar Bersih** di dalam **16 transaksi nota** (terbagi atas 5 transaksi jamak/multi-item dan 11 transaksi tunggal/single-item).

---

### 2. Sampel Data Mentah POS dan Hasil Standarisasi Menu

Rekaman 23 baris data mentah asli dari sistem POS YouTap disajikan pada Tabel 1.

**Tabel 1** Rekaman 23 Baris Data Mentah Asli POS YouTap (22 Agustus 2026)
| No | Waktu Transaksi | Nomor Transaksi (`id_transaksi`) | Nama Produk POS | Qty | Harga Satuan | Total Harga |
| :-: | :---: | :---: | :--- | :-: | :-: | :-: |
| 1 | 2026-08-22 18:30:09 | 202608BPM1787398209156 (T1) | HOT CHOCOLITE | 1 | Rp 23.000 | Rp 23.000 |
| 2 | 2026-08-22 18:30:09 | 202608BPM1787398209156 (T1) | ALL ROTI ANEKA RASA | 1 | Rp 8.000 | Rp 8.000 |
| 3 | 2026-08-22 18:26:18 | 202608PDV1787397978142 (T2) | MINERAL 600ML | 1 | Rp 5.000 | Rp 5.000 |
| 4 | 2026-08-22 18:26:18 | 202608PDV1787397978142 (T2) | POCARI/IONESIA | 1 | Rp 10.000 | Rp 10.000 |
| 5 | 2026-08-22 18:21:56 | 202608GNT1787397716709 (T3) | MINERAL 1,5L | 1 | Rp 10.000 | Rp 10.000 |
| 6 | 2026-08-22 18:18:08 | 202608VLV1787397488937 (T4) | ICE KOPI SUSU CARAMEL | 1 | Rp 25.000 | Rp 25.000 |
| 7 | 2026-08-22 18:18:08 | 202608VLV1787397488937 (T4) | MINERAL 600ML | 1 | Rp 5.000 | Rp 5.000 |
| 8 | 2026-08-22 18:18:08 | 202608VLV1787397488937 (T4) | INPUT MANUAL *(Dieliminasi)* | 1 | Rp 8.000 | Rp 8.000 |
| 9 | 2026-08-22 18:18:08 | 202608VLV1787397488937 (T4) | ALL ROTI ANEKA RASA | 1 | Rp 8.000 | Rp 8.000 |
| 10 | 2026-08-22 18:04:05 | 202608SWG1787396645830 (T5) | ICE FREDDO ESPRESSO | 1 | Rp 25.000 | Rp 25.000 |
| 11 | 2026-08-22 17:33:46 | 202608ACQ1787394826472 (T6) | ALL ROTI ANEKA RASA | 1 | Rp 8.000 | Rp 8.000 |
| 12 | 2026-08-22 17:33:46 | 202608ACQ1787394826472 (T6) | HOT AMERICANO | 1 | Rp 15.000 | Rp 15.000 |
| 13 | 2026-08-22 16:55:18 | 202608BIC1787392518418 (T7) | CLEAR COFFEE ICE | 1 | Rp 32.000 | Rp 32.000 |
| 14 | 2026-08-22 16:53:32 | 202608QFY1787392412094 (T8) | ICE AMERICANO | 1 | Rp 18.000 | Rp 18.000 |
| 15 | 2026-08-22 16:48:57 | 202608QQO1787392137741 (T9) | ICE KOPSUREN | 1 | Rp 25.000 | Rp 25.000 |
| 16 | 2026-08-22 16:05:40 | 202608BZV1787389540599 (T10) | MINERAL 600ML | 1 | Rp 5.000 | Rp 5.000 |
| 17 | 2026-08-22 15:32:40 | 202608OYB1787387560325 (T11) | MINERAL 600ML | 1 | Rp 5.000 | Rp 5.000 |
| 18 | 2026-08-22 15:09:02 | 202608ZIP1787386142110 (T12) | MINERAL 1,5L | 1 | Rp 10.000 | Rp 10.000 |
| 19 | 2026-08-22 15:01:45 | 202608HLJ1787385705874 (T13) | ICE KOPSUREN | 1 | Rp 25.000 | Rp 25.000 |
| 20 | 2026-08-22 15:01:09 | 202608MAS1787385669748 (T14) | MINERAL 1,5L | 1 | Rp 10.000 | Rp 10.000 |
| 21 | 2026-08-22 15:01:00 | 202608GWB1787385660310 (T15) | ICE TEA KECIL | 1 | Rp 7.000 | Rp 7.000 |
| 22 | 2026-08-22 14:37:52 | 202608GYW1787384272451 (T16) | MINERAL 1,5L | 2 | Rp 10.000 | Rp 20.000 |
| 23 | 2026-08-22 14:37:52 | 202608GYW1787384272451 (T16) | FRENCH FRIES 200 GRAM | 1 | Rp 25.000 | Rp 25.000 |

Setelah membuang baris ke-8 (`INPUT MANUAL`) dan menggabungkan varian suhu serta ukuran kemasan, diperoleh dataset bersih pada Tabel 2.

**Tabel 2** Pembersihan Data dan Standarisasi Menu (22 Baris Bersih)
| No | ID Nota | Nama Menu Standar Bersih | Kategori Produk | Qty | Harga Satuan | Subtotal |
| :-: | :---: | :--- | :--- | :-: | :-: | :-: |
| 1 | T1 | Chocolate (Hot / Ice) | Non-Coffee - Recovery Mode | 1 | Rp 23.000 | Rp 23.000 |
| 2 | T1 | All Roti Aneka Rasa | Toast | 1 | Rp 8.000 | Rp 8.000 |
| 3 | T2 | Air Mineral | Retail / Add-on (Non-Menu) | 1 | Rp 5.000 | Rp 5.000 |
| 4 | T2 | Pocari/Ionesia | Retail / Add-on (Non-Menu) | 1 | Rp 10.000 | Rp 10.000 |
| 5 | T3 | Air Mineral | Retail / Add-on (Non-Menu) | 1 | Rp 10.000 | Rp 10.000 |
| 6 | T4 | Caramel Latte (Hot / Ice) | Coffee - Flavour Mode | 1 | Rp 25.000 | Rp 25.000 |
| 7 | T4 | Air Mineral | Retail / Add-on (Non-Menu) | 1 | Rp 5.000 | Rp 5.000 |
| 8 | T4 | All Roti Aneka Rasa | Toast | 1 | Rp 8.000 | Rp 8.000 |
| 9 | T5 | ICE FREDDO ESPRESSO | Coffee - Pre & Post Game | 1 | Rp 25.000 | Rp 25.000 |
| 10 | T6 | All Roti Aneka Rasa | Toast | 1 | Rp 8.000 | Rp 8.000 |
| 11 | T6 | Americano (Hot / Ice) | Coffee - Pre & Post Game | 1 | Rp 15.000 | Rp 15.000 |
| 12 | T7 | CLEAR COFFEE ICE | Special Brew | 1 | Rp 32.000 | Rp 32.000 |
| 13 | T8 | Americano (Hot / Ice) | Coffee - Pre & Post Game | 1 | Rp 18.000 | Rp 18.000 |
| 14 | T9 | Kopsuren (Hot / Ice) | Coffee - Pre & Post Game | 1 | Rp 25.000 | Rp 25.000 |
| 15 | T10 | Air Mineral | Retail / Add-on (Non-Menu) | 1 | Rp 5.000 | Rp 5.000 |
| 16 | T11 | Air Mineral | Retail / Add-on (Non-Menu) | 1 | Rp 5.000 | Rp 5.000 |
| 17 | T12 | Air Mineral | Retail / Add-on (Non-Menu) | 1 | Rp 10.000 | Rp 10.000 |
| 18 | T13 | Kopsuren (Hot / Ice) | Coffee - Pre & Post Game | 1 | Rp 25.000 | Rp 25.000 |
| 19 | T14 | Air Mineral | Retail / Add-on (Non-Menu) | 1 | Rp 10.000 | Rp 10.000 |
| 20 | T15 | Tea (Hot / Ice) | Non-Coffee - Recovery Mode | 1 | Rp 7.000 | Rp 7.000 |
| 21 | T16 | Air Mineral | Retail / Add-on (Non-Menu) | 2 | Rp 10.000 | Rp 20.000 |
| 22 | T16 | French Fries | Flavoured Fries | 1 | Rp 25.000 | Rp 25.000 |
| - | **Total** | **11 Menu Standar Bersih** | **16 Nota Transaksi** | **23** | **-** | **Rp 319.000** |

---

### 3. Contoh Perhitungan Menu Engineering Matrix (MEM)

Model Menu Engineering Matrix (Kasavana & Smith, 1982) mengklasifikasikan menu ke dalam 4 kuadran analitis berdasarkan perpotongan antara tingkat popularitas (*Menu Mix %*) dan margin keuntungan (*Contribution Margin per unit*).

#### 3.1 Landasan Finansial: Margin Kotor dan HPP
Berdasarkan hasil wawancara mendalam bersama pemilik Crema Coffee Gandaria, rasio finansial kedai ditetapkan sebagai berikut:
- **Margin Keuntungan Kotor Umum:** 32,5% (0,325) dari harga jual satuan.
- **Harga Pokok Penjualan (HPP / COGS Umum):** 67,5% (0,675) dari harga jual satuan.

Formulasi matematis finansial satuan menu ke-$i$:
$$\text{COGS}_i = \text{Harga Satuan}_i \times 67,5\% \tag{1}$$
$$\text{CM}_i = \text{Harga Satuan}_i \times 32,5\% \tag{2}$$

#### 3.2 Penentuan Ambang Batas Popularitas (Hurdle Rate)
Sesuai standar baku Kasavana & Smith, ambang batas popularitas dihitung dengan menerapkan faktor bobot toleransi 70% terhadap rata-rata penjualan proporsional menu:
$$\text{Penjualan Proporsional} = \frac{100\%}{n_{\text{menu}}} = \frac{100\%}{11} \approx 9,09\% \tag{3}$$
$$\text{Hurdle Rate} = 0,70 \times 9,09\% = \mathbf{6,36\%} \tag{4}$$

*Kriteria Popularitas:*
- **Tinggi (High Popularity):** Nilai $\text{Menu Mix (\%)} \ge 6,36\%$
- **Rendah (Low Popularity):** Nilai $\text{Menu Mix (\%)} < 6,36\%$

#### 3.3 Penentuan Ambang Batas Profitabilitas (Average Contribution Margin)
Ambang batas profitabilitas merupakan rata-rata hitung margin kontribusi satuan dari seluruh $n = 11$ menu:
$$\overline{\text{CM}} = \frac{\sum_{i=1}^{n} \text{CM}_i}{n} = \frac{\text{Rp } 66.390,28}{11} = \mathbf{\text{Rp } 6.035,48} \tag{5}$$

*Kriteria Profitabilitas:*
- **Tinggi (High Margin):** Nilai $\text{CM}_i \ge \text{Rp } 6.035,48$
- **Rendah (Low Margin):** Nilai $\text{CM}_i < \text{Rp } 6.035,48$

#### 3.4 Contoh Perhitungan Detail untuk 4 Menu Representatif
1. **Menu Kopsuren (Hot / Ice):**  
   - Total Kuantitas = 2 unit dari total 23 unit penjualan kedai.
   - $\text{Menu Mix (\%)} = \frac{2}{23} \times 100\% = 8,70\% \ge 6,36\%$ (**Popularitas TINGGI**).
   - $\text{Harga Rata-rata} = \text{Rp } 25.000 \implies \text{CM} = 25.000 \times 32,5\% = \text{Rp } 8.125 \ge \text{Rp } 6.035,48$ (**Margin TINGGI**).
   - **Klasifikasi Kuadran:** Popularitas Tinggi + Margin Tinggi $\implies$ **STARS** (Produk unggulan penopang laba kedai).

2. **Menu All Roti Aneka Rasa:**  
   - Total Kuantitas = 3 unit dari 23 unit penjualan kedai.
   - $\text{Menu Mix (\%)} = \frac{3}{23} \times 100\% = 13,04\% \ge 6,36\%$ (**Popularitas TINGGI**).
   - $\text{Harga Rata-rata} = \text{Rp } 8.000 \implies \text{CM} = 8.000 \times 32,5\% = \text{Rp } 2.600 < \text{Rp } 6.035,48$ (**Margin RENDAH**).
   - **Klasifikasi Kuadran:** Popularitas Tinggi + Margin Rendah $\implies$ **PLOWHORSES** (Produk laris bervolume tinggi namun bermargin tipis).

3. **Menu Caramel Latte (Hot / Ice):**  
   - Total Kuantitas = 1 unit dari 23 unit penjualan kedai.
   - $\text{Menu Mix (\%)} = \frac{1}{23} \times 100\% = 4,35\% < 6,36\%$ (**Popularitas RENDAH**).
   - $\text{Harga Rata-rata} = \text{Rp } 25.000 \implies \text{CM} = 25.000 \times 32,5\% = \text{Rp } 8.125 \ge \text{Rp } 6.035,48$ (**Margin TINGGI**).
   - **Klasifikasi Kuadran:** Popularitas Rendah + Margin Tinggi $\implies$ **PUZZLES** (Produk berkeuntungan tebal namun kurang dikenal/jarang dipesan).

4. **Menu Tea (Hot / Ice):**  
   - Total Kuantitas = 1 unit dari 23 unit penjualan kedai.
   - $\text{Menu Mix (\%)} = \frac{1}{23} \times 100\% = 4,35\% < 6,36\%$ (**Popularitas RENDAH**).
   - $\text{Harga Rata-rata} = \text{Rp } 7.000 \implies \text{CM} = 7.000 \times 32,5\% = \text{Rp } 2.275 < \text{Rp } 6.035,48$ (**Margin RENDAH**).
   - **Klasifikasi Kuadran:** Popularitas Rendah + Margin Rendah $\implies$ **DOGS** (Beban operasional rendah potensi).

Hasil perhitungan lengkap seluruh 11 menu dirangkum pada Tabel 3.

**Tabel 3** Matriks Klasifikasi Menu Engineering Matrix (MEM) 11 Menu Sampel
| No | Nama Menu Standar | Kategori | Qty | Harga Rata2 | Margin Satuan | Menu Mix (%) | Status Pop | Status Margin | Kuadran MEM |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :---: |
| 1 | Kopsuren (Hot / Ice) | Coffee - Pre & Post Game | 2 | Rp 25.000 | Rp 8.125,00 | 8,70% | Tinggi | Tinggi | **STARS** |
| 2 | Air Mineral | Retail / Add-on (Non-Menu) | 9 | Rp 7.778 | Rp 2.527,78 | 39,13% | Tinggi | Rendah | **PLOWHORSES** |
| 3 | All Roti Aneka Rasa | Toast | 3 | Rp 8.000 | Rp 2.600,00 | 13,04% | Tinggi | Rendah | **PLOWHORSES** |
| 4 | Americano (Hot / Ice) | Coffee - Pre & Post Game | 2 | Rp 16.500 | Rp 5.362,50 | 8,70% | Tinggi | Rendah | **PLOWHORSES** |
| 5 | CLEAR COFFEE ICE | Special Brew | 1 | Rp 32.000 | Rp 10.400,00 | 4,35% | Rendah | Tinggi | **PUZZLES** |
| 6 | Caramel Latte (Hot / Ice) | Coffee - Flavour Mode | 1 | Rp 25.000 | Rp 8.125,00 | 4,35% | Rendah | Tinggi | **PUZZLES** |
| 7 | Chocolate (Hot / Ice) | Non-Coffee - Recovery Mode | 1 | Rp 23.000 | Rp 7.475,00 | 4,35% | Rendah | Tinggi | **PUZZLES** |
| 8 | French Fries | Flavoured Fries | 1 | Rp 25.000 | Rp 8.125,00 | 4,35% | Rendah | Tinggi | **PUZZLES** |
| 9 | ICE FREDDO ESPRESSO | Coffee - Pre & Post Game | 1 | Rp 25.000 | Rp 8.125,00 | 4,35% | Rendah | Tinggi | **PUZZLES** |
| 10 | Pocari/Ionesia | Retail / Add-on (Non-Menu) | 1 | Rp 10.000 | Rp 3.250,00 | 4,35% | Rendah | Rendah | **DOGS** |
| 11 | Tea (Hot / Ice) | Non-Coffee - Recovery Mode | 1 | Rp 7.000 | Rp 2.275,00 | 4,35% | Rendah | Rendah | **DOGS** |

---

### 4. Contoh Perhitungan Market Basket Analysis (MBA)

Market Basket Analysis bertujuan menemukan pola aturan asosiasi terarah berformat $A \implies B$ ("Jika pelanggan membeli menu $A$, maka ia memiliki kecenderungan membeli menu $B$").

Di dalam sampel 16 nota ($N_{\text{all}} = 16$), terdapat tepat **5 nota keranjang jamak ($N_{\text{multi}} = 5$)** yang memuat kombinasi menu:
- **T1:** `{Chocolate (Hot / Ice), All Roti Aneka Rasa}`
- **T2:** `{Air Mineral, Pocari/Ionesia}`
- **T4:** `{Caramel Latte (Hot / Ice), Air Mineral, All Roti Aneka Rasa}`
- **T6:** `{All Roti Aneka Rasa, Americano (Hot / Ice)}`
- **T16:** `{Air Mineral, French Fries}`

#### 4.1 Formulasi Matematis Metrik Apriori
Sesuai metodologi Bab 4, metrik dievaluasi pada basis transaksi multi-item ($N_{\text{multi}}$) sebagai probabilitas bersyarat murni, serta disandingkan dengan basis global ($N_{\text{all}}$):
$$\text{Support Multi-Item}(A \cup B) = \frac{\sigma(A \cup B)}{N_{\text{multi}}} = \frac{\text{Count}(A \cap B)}{5} \tag{6}$$
$$\text{Support Global}(A \cup B) = \frac{\sigma(A \cup B)}{N_{\text{all}}} = \frac{\text{Count}(A \cap B)}{16} \tag{7}$$
$$\text{Confidence}(A \implies B) = \frac{\sigma(A \cup B)}{\sigma(A)} = \frac{\text{Count}(A \cap B)}{\text{Count}(A)} \tag{8}$$
$$\text{Lift}(A \implies B) = \frac{\text{Confidence}(A \implies B)}{\text{Support}(B)} = \frac{P(A \cup B)}{P(A) \cdot P(B)} \tag{9}$$

#### 4.2 Contoh Pembuktian Matematis 3 Kasus Aturan Asosiasi

##### Kasus 1: Sinergi Sempurna (Komplementer Kuat, Lift > 1,0)
**Kombinasi:** $\text{Chocolate (Hot / Ice)} \implies \text{All Roti Aneka Rasa}$
- Jumlah transaksi bersama $\sigma(\text{Chocolate} \cap \text{Roti}) = 1$ nota (pada nota T1).
- Frekuensi antaseden $\sigma(\text{Chocolate}) = 1$ nota (pada T1).
- Frekuensi konsekuen $\sigma(\text{Roti}) = 3$ nota (pada T1, T4, T6).
- **Perhitungan Metrik:**
  $$\text{Support Multi-Item} = \frac{1}{5} = \mathbf{20,00\%} \quad (\text{Support Global} = \frac{1}{16} = 6,25\%)$$
  $$\text{Confidence} = \frac{1}{1} = \mathbf{100,00\%}$$
  $$\text{Lift Multi-Item} = \frac{1,0000}{3/5} = \frac{1,0000}{0,6000} = \mathbf{1,67\times} \quad (\text{Lift Global} = \frac{1,0000}{3/16} = \mathbf{5,33\times})$$
- **Interpretasi Bisnis:** Nilai $\text{Lift} > 1,0$ membuktikan bahwa pemesanan Chocolate meningkatkan probabilitas pembelian All Roti Aneka Rasa secara signifikan dibanding ekspektasi acak. Keduanya saling melengkapi (*perfect complement* pada sampel ini).

##### Kasus 2: Sinergi Kuat Rekomendasi Kasir (Lift > 1,0)
**Kombinasi:** $\text{Americano (Hot / Ice)} \implies \text{All Roti Aneka Rasa}$
- Jumlah transaksi bersama $\sigma(\text{Americano} \cap \text{Roti}) = 1$ nota (pada nota T6).
- Frekuensi antaseden pada multi-item $\sigma_{\text{multi}}(\text{Americano}) = 1$ nota (T6), dan pada seluruh nota $\sigma_{\text{all}}(\text{Americano}) = 2$ nota (T6 dan T8).
- Frekuensi konsekuen $\sigma(\text{Roti}) = 3$ nota (T1, T4, T6).
- **Perhitungan Metrik:**
  $$\text{Support Multi-Item} = \frac{1}{5} = \mathbf{20,00\%} \quad (\text{Support Global} = \frac{1}{16} = 6,25\%)$$
  $$\text{Confidence Multi-Item} = \frac{1}{1} = \mathbf{100,00\%} \quad (\text{Confidence Global} = \frac{1}{2} = 50,00\%)$$
  $$\text{Lift Multi-Item} = \frac{1,0000}{3/5} = \mathbf{1,67\times} \quad (\text{Lift Global} = \frac{0,5000}{3/16} = \mathbf{2,67\times})$$
- **Interpretasi Bisnis:** Kopi Americano terbukti memiliki keterikatan positif yang kuat dengan kudapan Roti ($\text{Lift} > 1,0$). Saat pelanggan memesan Americano, kasir wajib menawarkan All Roti Aneka Rasa sebagai paket sarapan/kopi pagi.

##### Kasus 3: Kebetulan Statistik Produk Massal (Lift < 1,0 / Independen)
**Kombinasi:** $\text{All Roti Aneka Rasa} \implies \text{Air Mineral}$
- Jumlah transaksi bersama $\sigma(\text{Roti} \cap \text{Mineral}) = 1$ nota (pada nota T4).
- Frekuensi antaseden $\sigma(\text{Roti}) = 3$ nota (T1, T4, T6).
- Frekuensi konsekuen $\sigma_{\text{multi}}(\text{Mineral}) = 3$ nota (T2, T4, T16), dan $\sigma_{\text{all}}(\text{Mineral}) = 8$ nota.
- **Perhitungan Metrik:**
  $$\text{Support Multi-Item} = \frac{1}{5} = \mathbf{20,00\%} \quad (\text{Support Global} = \frac{1}{16} = 6,25\%)$$
  $$\text{Confidence} = \frac{1}{3} = \mathbf{33,33\%}$$
  $$\text{Lift Multi-Item} = \frac{0,3333}{3/5} = \frac{0,3333}{0,6000} = \mathbf{0,56\times} \quad (\text{Lift Global} = \frac{0,3333}{8/16} = \mathbf{0,67\times})$$
- **Evaluasi Kritis (Penting untuk Sidang):** Meskipun aturan ini memiliki tingkat kepastian (Confidence) sebesar 33,33%, nilai Lift Ratio-nya **berada di bawah 1,0 ($0,56\times < 1,0$)**. Hal ini membuktikan bahwa kemunculan bersama Roti dan Air Mineral **terjadi semata-mata karena kebetulan statistik** akibat tingginya volume penjualan Air Mineral (muncul di 60% nota multi-item). Pembelian Roti justru menurunkan kecenderungan membeli Air Mineral jika dibandingkan peluang acak. Oleh karena itu, aturan ini **wajib digugurkan** dan tidak boleh dijadikan rekomendasi *cross-selling* kasir.

Rangkuman seluruh aturan asosiasi pada sampel disajikan pada Tabel 4.

**Tabel 4** Rangkuman Seluruh Aturan Asosiasi Apriori pada Sampel Data Transaksi
| No | Aturan Asosiasi ($A \implies B$) | Frek ($k$) | Sup ($N_{\text{multi}}$) | Conf | Lift ($N_{\text{multi}}$) | Sup ($N_{\text{all}}$) | Lift ($N_{\text{all}}$) | Status Hubungan |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | Chocolate (Hot / Ice) $\implies$ All Roti | 1 | 20,00% | 100,00% | 1,67x | 6,25% | 5,33x | Sinergis Positif (Komplementer) |
| 2 | Caramel Latte $\implies$ All Roti | 1 | 20,00% | 100,00% | 1,67x | 6,25% | 5,33x | Sinergis Positif (Komplementer) |
| 3 | Americano (Hot / Ice) $\implies$ All Roti | 1 | 20,00% | 100,00% | 1,67x | 6,25% | 2,67x | Sinergis Positif (Komplementer) |
| 4 | French Fries $\implies$ Air Mineral | 1 | 20,00% | 100,00% | 1,67x | 6,25% | 2,00x | Sinergis Positif (Komplementer) |
| 5 | Pocari/Ionesia $\implies$ Air Mineral | 1 | 20,00% | 100,00% | 1,67x | 6,25% | 2,00x | Sinergis Positif (Hidrasi) |
| 6 | Caramel Latte $\implies$ Air Mineral | 1 | 20,00% | 100,00% | 1,67x | 6,25% | 2,00x | Sinergis Positif (Hidrasi) |
| 7 | All Roti $\implies$ Chocolate (Hot / Ice) | 1 | 20,00% | 33,33% | 1,67x | 6,25% | 5,33x | Sinergis Positif (Komplementer) |
| 8 | All Roti $\implies$ Caramel Latte | 1 | 20,00% | 33,33% | 1,67x | 6,25% | 5,33x | Sinergis Positif (Komplementer) |
| 9 | All Roti $\implies$ Americano (Hot / Ice) | 1 | 20,00% | 33,33% | 1,67x | 6,25% | 2,67x | Sinergis Positif (Komplementer) |
| 10 | Air Mineral $\implies$ French Fries | 1 | 20,00% | 33,33% | 1,67x | 6,25% | 2,00x | Sinergis Positif (Kudapan) |
| 11 | Air Mineral $\implies$ Pocari/Ionesia | 1 | 20,00% | 33,33% | 1,67x | 6,25% | 2,00x | Sinergis Positif (Hidrasi) |
| 12 | Air Mineral $\implies$ Caramel Latte | 1 | 20,00% | 33,33% | 1,67x | 6,25% | 2,00x | Sinergis Positif (Kopi) |
| 13 | All Roti $\implies$ Air Mineral | 1 | 20,00% | 33,33% | 0,56x | 6,25% | 0,67x | **Gugur (Kebetulan Statistik, Lift < 1)** |
| 14 | Air Mineral $\implies$ All Roti | 1 | 20,00% | 33,33% | 0,56x | 6,25% | 0,67x | **Gugur (Kebetulan Statistik, Lift < 1)** |

---

### 5. Sinergi Manajerial antara MEM dan MBA

Kekuatan utama dari perancangan sistem *Business Intelligence* pada tugas akhir ini terletak pada integrasi antara matriks portofolio **Menu Engineering Matrix (MEM)** dan rekomendasi **Market Basket Analysis (MBA)**:

1. **Identifikasi Masalah Menu:** Menu *All Roti Aneka Rasa* pada MEM berada di kuadran **Plowhorses** (sangat disukai pelanggan dengan porsi 13,04%, namun keuntungan margin satuannya sangat tipis yaitu Rp 2.600 per unit). Di sisi lain, menu *Chocolate* dan *Caramel Latte* berada di kuadran **Puzzles** (keuntungan marginnya sangat tebal yaitu Rp 7.475 s.d. Rp 8.125, namun penjualannya rendah karena jarang dipesan).
2. **Solusi Berbasis Aturan Asosiasi (MBA):** Algoritma Apriori membuktikan bahwa *All Roti Aneka Rasa* memiliki ikatan komplementer yang sangat kuat dengan *Chocolate* ($\text{Lift} = 1,67\times$ pada multi-item dan $5,33\times$ pada global) serta dengan *Caramel Latte* ($\text{Lift} = 1,67\times$).
3. **Aksi Nyata POS Kasir:** Manajemen kedai dapat merancang program promosi paket kombo (*bundling*) hemat pada kasir YouTap:  
   *Paket Afternoon Coffee/Tea: Beli Caramel Latte / Chocolate + Diskon All Roti Aneka Rasa Rp 2.000.*  
   Strategi ini secara otomatis mendongkrak penjualan menu kuadran Puzzles agar bertransformasi menjadi **Stars**, sekaligus menaikkan *Average Order Value* (AOV) dan profitabilitas kotor Crema Coffee secara menyeluruh.
