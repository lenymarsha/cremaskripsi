# BAB IV: HASIL DAN PEMBAHASAN

## Analisis Pola Keranjang Belanja (Market Basket Analysis) Menggunakan Algoritma Apriori

Bab ini menguraikan implementasi dan analisis hasil pengolahan data transaksi penjualan pada Crema Coffee Gandaria dengan menerapkan teknik penambangan data (*data mining*) berbasis aturan asosiasi (*association rules*) menggunakan algoritma Apriori [3]. Pembahasan difokuskan pada analisis keranjang belanja (*Market Basket Analysis*) guna mengidentifikasi kombinasi menu yang dibeli secara bersamaan oleh pelanggan dalam satu struk transaksi, mengevaluasi keterikatan komplementer antar-menu berdasarkan metrik *Support*, *Confidence*, dan *Lift Ratio*, serta menyusun rekomendasi paket promosi kombo (*bundling*) dan panduan penjualan silang (*cross-selling*) kasir pada sistem *Point of Sale* (POS).

---

### 4.1 Pembersihan Data dan Penetapan Status Menu Katalog

Penelitian ini memanfaatkan data log transaksi penjualan riil dari sistem *Point of Sale* (POS) YouTap yang beroperasi di gerai Crema Coffee Gandaria, Jakarta Selatan. Periode observasi mencakup data historis selama satu tahun kalender penuh, terhitung mulai tanggal 23 Agustus 2025 sampai dengan 24 Agustus 2026. Selama 329 hari operasional kedai tersebut, tercatat akumulasi pendapatan bruto (*gross revenue*) sebesar Rp192.212.010 dari 10.882 baris item belanja (*atomic transaction items*) yang terdistribusi ke dalam 7.933 nota pesanan (`id_transaksi`).

Dalam operasional harian kedai makanan dan minuman (F&B), data mentah yang tercatat pada sistem POS tidak dapat langsung dimodelkan ke dalam keranjang belanja karena memuat entri non-katalog, menu musiman lampau, serta produk yang sudah dihentikan penjualannya. Oleh karena itu, dilakukan pembersihan data bertingkat (*data cleansing waterfall*) berdasarkan perbandingan master produk POS terhadap daftar menu fisik yang terpasang pada papan menu akrilik dan *standee banner* promosi kedai, serta dikonfirmasikan langsung kepada pemilik Crema Coffee:

1. **Eliminasi Entri Input Manual Kasir:**  
   Sebanyak 1.650 baris data terekam sebagai entri manual tanpa kode produk katalog (terdiri atas 1.630 baris bertuliskan `INPUT MANUAL`, 5 baris `INPUT_MANUAL`, dan 15 baris berakhiran `(MANUAL)`). Entri ini terjadi saat kasir memasukkan nominal pembayaran borongan secara cepat pada jam-jam ramai tanpa memilih tombol produk spesifik. Dari data tersebut, sebanyak 1.240 nota pesanan tercatat hanya berisi entri manual murni. Karena tidak memuat atribut nama produk yang spesifik, sebanyak 1.240 nota ini wajib dieliminasi dari semesta analisis. Adapun hidangan yang tertera pada papan menu kedai namun belum dibuatkan tombol produk tersendiri di sistem POS (seperti menu spesial *Deep Ocean* dan telur setengah matang *Half-Time Eggs* yang tercantum pada akrilik meja kasir) diidentifikasi oleh pihak kedai dicatat kasir menggunakan entri input manual ini.
2. **Eliminasi Menu Musiman (*Seasonal Menu*):**  
   Sebanyak 11 varian produk F&B sempat tercatat dalam transaksi POS tetapi tidak tercantum pada papan menu reguler kedai saat ini (*Banana Milk*, *Banana Dates Milk*, *Banana Espresso Dates Milk*, *Yogurto*, *Cremassant*, *Kopi Tubruk*, *Tubruk Jahe Lemon*, *Ice Kopi Susu Special*, *Ice Latte Flavour*, *Ice Lychee Tea*, dan *Ice Vanilla Tea w/ Basil Seeds*). Ke-11 menu ini hanya menyumbang 80 baris item dan aktif pada maksimal 14 hari transaksi dari 329 hari operasional kedai. Seluruh menu musiman ini dikeluarkan agar sistem rekomendasi tidak menghasilkan anjuran untuk produk yang sudah tidak lagi disediakan bahan bakunya oleh kedai.
3. **Eliminasi Menu Dihentikan (*Discontinued / Dead Stock*):**  
   Produk *Kacang* (224 baris transaksi) tercatat terakhir kali terjual pada 17 Januari 2026 dan telah dihentikan penjualannya secara permanen berdasarkan konfirmasi pemilik. Produk ini dikategorikan sebagai *dead stock* dan dikeluarkan dari pemodelan.

Tahapan penyaringan data disajikan secara kuantitatif pada Tabel 4.1.

**Tabel 4.1** Corong Pembersihan Data Transaksi POS Crema Coffee Gandaria
| Tahapan Pembersihan Data | Uraian Kondisi Transaksi | Baris Item | Nota Gugur | Sisa Nota | Persentase Nota |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Data Mentah Awal POS** | Log transaksi YouTap (23 Agu 2025 – 24 Agu 2026) | 10.882 | 0 | 7.933 | 100,00% |
| **Eliminasi Input Manual** | Nota borongan tanpa identitas produk katalog | -1.650 | -1.240 | 6.693 | 84,37% |
| **Eliminasi Menu Musiman** | 11 menu promo lama yang tidak ada di papan menu | -80 | -40 | 6.653 | 83,86% |
| **Eliminasi Menu Dihentikan** | Produk *Kacang* yang sudah tidak dijual | -224 | -57 | 6.596 | 83,15% |
| **Data Bersih Valid ($N_{\text{all}}$)** | **Transaksi menu katalog reguler aktif** | **8.928** | **-** | **6.596** | **83,15%** |

---

### 4.2 Segmentasi Semesta Transaksi: Keranjang Tunggal vs Jamak

Setelah pembersihan data, semesta transaksi bersih menghasilkan 6.596 nota valid. Karakteristik struk belanja pelanggan di Crema Coffee Gandaria terbagi ke dalam dua kelompok perilaku:
- **Transaksi Keranjang Tunggal (*Single-Item Baskets*):** Pelanggan hanya membeli tepat satu jenis menu (meskipun kuantitas fisiknya bisa lebih dari satu unit).
- **Transaksi Keranjang Jamak (*Multi-Item Baskets*):** Pelanggan membeli sedikitnya dua jenis menu yang berbeda dalam satu kali transaksi pembayaran.

Segmentasi transaksi disajikan pada Tabel 4.2.

**Tabel 4.2** Distribusi Karakteristik Keranjang Belanja Pelanggan Crema Coffee
| Klasifikasi Keranjang Belanja | Definisi Keranjang | Jumlah Nota | Persentase dari $N_{\text{all}}$ | Peran dalam Pemodelan Data Mining |
| :--- | :--- | :---: | :---: | :--- |
| **Keranjang Tunggal (*Single-Item*)** | Pelanggan membeli tepat 1 jenis produk unik | 4.955 | 75,12% | Dievaluasi pada analisis univariat frekuensi menu tunggal |
| **Keranjang Jamak (*Multi-Item*)** | Pelanggan membeli $\ge 2$ jenis produk unik | 1.641 | 24,88% | **Semesta utama penambangan aturan asosiasi ($N_{\text{multi}}$)** |
| **Total Transaksi Bersih ($N_{\text{all}}$)** | **Seluruh transaksi katalog valid** | **6.596** | **100,00%** | **Dasar perhitungan penetrasi pasar global** |

Dalam penambangan aturan asosiasi keranjang belanja F&B, pemisahan basis transaksi ini sangat esensial secara konseptual:
1. **Basis Analisis Utama ($N_{\text{multi}} = 1.641$ nota):** Digunakan untuk menghitung *Support* relatif, *Confidence*, dan *Lift Ratio* guna menangkap probabilitas bersyarat murni saat pelanggan memutuskan membeli lebih dari satu jenis produk.
2. **Basis Perhitungan Global ($N_{\text{all}} = 6.596$ nota):** Disajikan sebagai pembanding untuk melihat penetrasi kombinasi menu terhadap total arus transaksi kedai secara keseluruhan.

---

### 4.3 Standarisasi Varian Menu Menjadi 32 Menu Pokok

Sistem POS mencatat varian suhu (panas dan dingin), ukuran porsi gramasi, tambahan *topping*, serta rasa roti sebagai entri produk yang berdiri sendiri. Apabila varian-varian penyajian ini tidak digabungkan, algoritma Apriori akan menghasilkan aturan yang terpecah dan tidak bernilai bisnis (misalnya mendeteksi aturan antara varian panas dan dingin dari produk yang sama).

Untuk memperoleh rekomendasi hidangan pokok yang bernilai manajerial, dilakukan standarisasi terhadap 52 varian aktif menjadi 32 menu standar. Proses penggabungan mencakup 36 varian turunan, yang dikelompokkan ke dalam 4 kategori:
1. **Kelompok Suhu Minuman (20 varian asal $\to$ 10 menu standar):** Penggabungan varian panas (*Hot*) dan dingin (*Ice*) pada produk kopi dan non-kopi (misalnya *Hot Americano* dan *Ice Americano* digabung menjadi *Americano (Hot / Ice)*; *Hot Kopi Susu Caramel* dan *Ice Kopi Susu Caramel* menjadi *Caramel Latte (Hot / Ice)*).
2. **Kelompok Porsi dan Gramasi (9 varian asal $\to$ 3 menu standar):** Penggabungan gramasi *French Fries* (standar, 140 gram, 200 gram), takaran seduh *Espresso* (*Single Shoot* dan *Double Shoot*), serta ukuran kemasan *Air Mineral* (600 ml dan 1.500 ml).
3. **Kelompok Topping Dapur (4 varian asal $\to$ 2 menu standar):** Penggabungan hidangan polos dan tambahan telur (*Mie Goreng/Rebus* dan *Mie Goreng/Rebus Telur*; *Torimiso* dan *Torimiso Telur*).
4. **Kelompok Rasa Roti Dapur (3 varian asal $\to$ 1 menu standar):** Penggabungan roti bakar cokelat, keju, dan spesial cokelat-keju menjadi hidangan dapur terpadu *Roti Bakar*. Adapun produk roti kemasan pabrik (*All Roti Aneka Rasa*) tetap dipisahkan sebagai produk retail mandiri.

Rekapitulasi pengelompokan varian disajikan pada Tabel 4.3.

**Tabel 4.3** Pengelompokan 52 Varian Aktif Menjadi 32 Menu Standar
| Kategori Penggabungan | Varian Asal | Nama Menu Standar Hasil Penggabungan |
| :--- | :---: | :--- |
| **Kelompok Suhu (Hot / Ice)** | 20 varian | Americano (Hot / Ice), Cafe Latte (Hot / Ice), Cappuccino (Hot / Ice), Kopsuren (Hot / Ice), Chocolate (Hot / Ice), Matcha (Hot / Ice), Ovaltine (Hot / Ice), Tea (Hot / Ice), Lemon Tea (Hot / Ice), Caramel Latte (Hot / Ice) |
| **Kelompok Porsi & Gramasi** | 9 varian | French Fries, Espresso, Air Mineral |
| **Kelompok Topping Makanan** | 4 varian | Mie Goreng/Rebus, Torimiso |
| **Kelompok Rasa Roti Dapur** | 3 varian | Roti Bakar |
| **Menu Mandiri (Tanpa Varian)** | 16 menu | All Roti Aneka Rasa, Pocari/Ionesia, Pisang, LYCHEE SQUASH, ICE FREDDO ESPRESSO, V60/ICE JAPANESE COFFEE, GO DATES, SODA YAKULT, CLEAR COFFEE ICE, SO NICE! SHAKE, ICE AMERICANO WITH SODA, ICE AMERICANO WITH VANILLA, POWER KICK, DIRTY CREMA, KOPSUREN 1L, AMERICANO 250ML |
| **Total Varian Aktif / Menu Standar** | **52 Varian** | **32 Menu Standar** |

Distribusi frekuensi kemunculan dari 32 menu standar pada transaksi multi-item ($N_{\text{multi}} = 1.641$) serta pada total transaksi bersih ($N_{\text{all}} = 6.596$) disajikan pada Tabel 4.4.

**Tabel 4.4** Distribusi Frekuensi Transaksi 32 Menu Standar Crema Coffee Gandaria
| No | Nama Menu Standar | Frekuensi Transaksi ($N_{\text{all}}=6.596$) | Persentase ($N_{\text{all}}$) | Frekuensi Multi-Item ($N_{\text{multi}}=1.641$) | Persentase ($N_{\text{multi}}$) |
| :-: | :--- | :-: | :-: | :-: | :-: |
| 1 | Air Mineral | 3.061 | 46,41% | 922 | 56,19% |
| 2 | All Roti Aneka Rasa | 1.030 | 15,62% | 586 | 35,71% |
| 3 | Pocari/Ionesia | 932 | 14,13% | 337 | 20,54% |
| 4 | Americano (Hot / Ice) | 598 | 9,07% | 267 | 16,27% |
| 5 | Kopsuren (Hot / Ice) | 509 | 7,72% | 240 | 14,63% |
| 6 | Tea (Hot / Ice) | 460 | 6,97% | 225 | 13,71% |
| 7 | Mie Goreng/Rebus | 434 | 6,58% | 278 | 16,94% |
| 8 | French Fries | 239 | 3,62% | 134 | 8,17% |
| 9 | Cafe Latte (Hot / Ice) | 237 | 3,59% | 134 | 8,17% |
| 10 | LYCHEE SQUASH | 140 | 2,12% | 70 | 4,27% |
| 11 | ICE FREDDO ESPRESSO | 129 | 1,96% | 48 | 2,93% |
| 12 | Chocolate (Hot / Ice) | 119 | 1,80% | 68 | 4,14% |
| 13 | Roti Bakar | 118 | 1,79% | 93 | 5,67% |
| 14 | Pisang | 101 | 1,53% | 59 | 3,60% |
| 15 | Cappuccino (Hot / Ice) | 97 | 1,47% | 43 | 2,62% |
| 16 | V60/ICE JAPANESE COFFEE | 89 | 1,35% | 43 | 2,62% |
| 17 | GO DATES | 77 | 1,17% | 38 | 2,32% |
| 18 | Matcha (Hot / Ice) | 65 | 0,99% | 36 | 2,19% |
| 19 | Caramel Latte (Hot / Ice) | 64 | 0,97% | 40 | 2,44% |
| 20 | Lemon Tea (Hot / Ice) | 58 | 0,88% | 31 | 1,89% |
| 21 | SODA YAKULT | 56 | 0,85% | 29 | 1,77% |
| 22 | Ovaltine (Hot / Ice) | 48 | 0,73% | 26 | 1,58% |
| 23 | CLEAR COFFEE ICE | 36 | 0,55% | 19 | 1,16% |
| 24 | SO NICE! SHAKE | 34 | 0,52% | 18 | 1,10% |
| 25 | Espresso | 31 | 0,47% | 19 | 1,16% |
| 26 | Torimiso | 24 | 0,36% | 15 | 0,91% |
| 27 | ICE AMERICANO WITH SODA | 22 | 0,33% | 15 | 0,91% |
| 28 | ICE AMERICANO WITH VANILLA | 10 | 0,15% | 5 | 0,30% |
| 29 | POWER KICK | 5 | 0,08% | 4 | 0,24% |
| 30 | DIRTY CREMA | 4 | 0,06% | 1 | 0,06% |
| 31 | KOPSUREN 1L | 4 | 0,06% | 3 | 0,18% |
| 32 | AMERICANO 250ML | 3 | 0,05% | 3 | 0,18% |

Data pada Tabel 4.4 menunjukkan bahwa produk retail hidrasi (*Air Mineral*, *All Roti Aneka Rasa*, dan *Pocari/Ionesia*) menempati tiga peringkat volume teratas. Pada kategori minuman racikan barista, produk kopi hitam *Americano (Hot / Ice)* mencatatkan frekuensi transaksi tertinggi (598 nota pada $N_{\text{all}}$, 267 nota pada $N_{\text{multi}}$), melampaui produk *signature* *Kopsuren (Hot / Ice)* (509 nota pada $N_{\text{all}}$, 240 nota pada $N_{\text{multi}}$).

---

### 4.4 Penentuan Ambang Batas Minimum Support Menggunakan Algoritma Kneedle

Ruang kombinasi pasangan teoretis dari 32 menu standar dihitung berdasarkan kombinasi biner tanpa pengembalian [6]:
$$\binom{32}{2} = \frac{32 \times (32 - 1)}{2} = \frac{32 \times 31}{2} = 496 \text{ pasangan} \tag{4.1}$$

Pada data empiris multi-item ($N_{\text{multi}} = 1.641$ nota), ditemukan sebanyak 286 pasangan menu yang memiliki kemunculan bersama minimal satu kali ($k \ge 1$). Sebaran frekuensi kemunculan pasangan ini memiliki nilai median sebesar 3,0 nota, nilai rata-rata 10,48 nota, standar deviasi 25,97, dengan kuartil bawah $Q_1 = 1,0$ dan kuartil atas $Q_3 = 9,0$.

Untuk menemukan ambang batas frekuensi kemunculan bersama ($k$ nota) yang objektif dan bebas dari penetapan sembarang (*arbitrary thresholding*), dilakukan analisis kurva siku (*Elbow Method*) [2] yang dipadukan dengan **Algoritma Kneedle (Satopaa et al. [1])** pada rentang pengujian $k=1$ hingga $k=20$ nota.

#### Perumusan Matematis Algoritma Kneedle

Algoritma Kneedle [1] bekerja melalui lima tahapan matematis formal:

1. **Himpunan Titik Data Kurva:**  
   Diberikan pasangan koordinat titik data diskret empiris [1]:
   $$P = \{(x_i, y_i) \mid i = 1, 2, \dots, m\} \tag{4.2}$$
   di mana $x_i = k$ (ambang batas frekuensi nota, dengan $k \in [1, 20]$), dan $y_i = f(k)$ adalah jumlah pasangan menu yang memiliki frekuensi kemunculan bersama $\ge k$.

2. **Transformasi Normalisasi Min-Max:**  
   Koordinat $x$ dan $y$ dinormalisasi ke dalam rentang unit $[0, 1]$ agar kedua dimensi memiliki skala yang setara [1]:
   $$x_{i,\text{norm}} = \frac{x_i - \min(x)}{\max(x) - \min(x)} = \frac{x_i - 1}{20 - 1} = \frac{x_i - 1}{19} \tag{4.3}$$
   $$y_{i,\text{norm}} = \frac{y_i - \min(y)}{\max(y) - \min(y)} = \frac{y_i - 29}{286 - 29} = \frac{y_i - 29}{257} \tag{4.4}$$

3. **Persamaan Garis Hipotenusa Referensi (*Secant Line*):**  
   Ditarik garis lurus diagonal yang menghubungkan titik ekstrem awal $(x_{1,\text{norm}}, y_{1,\text{norm}}) = (0, 1)$ dengan titik akhir $(x_{m,\text{norm}}, y_{m,\text{norm}}) = (1, 0)$ [1]:
   $$y_{\text{line}}(x_{i,\text{norm}}) = 1 - x_{i,\text{norm}} \tag{4.5}$$

4. **Perhitungan Vektor Selisih (*Difference Metric*):**  
   Karena kurva empiris frekuensi bersifat cembung menurun (*convex decreasing*), titik-titik data berada di bawah garis hipotenusa. Selisih jarak vertikal ($D_i$) antara garis hipotenusa terhadap kurva dirumuskan sebagai [1]:
   $$D(x_i) = y_{\text{line}}(x_{i,\text{norm}}) - y_{i,\text{norm}} = (1 - x_{i,\text{norm}}) - y_{i,\text{norm}} \tag{4.6}$$
   Sedangkan jarak tegak lurus Euclidean (*perpendicular distance*, $d_{\text{perp}}$) dari titik data ke garis hipotenusa $x_{\text{norm}} + y_{\text{norm}} - 1 = 0$ dirumuskan sebagai:
   $$d_{\text{perp}}(x_i) = \frac{|x_{i,\text{norm}} + y_{i,\text{norm}} - 1|}{\sqrt{1^2 + 1^2}} = \frac{D(x_i)}{\sqrt{2}} \tag{4.7}$$

5. **Kriteria Optimasi Titik Siku (*Knee Point*):**  
   Titik siku optimum $k^*$ ditetapkan pada koordinat absis yang memaksimalkan fungsi Difference Metric [1]:
   $$k^* = \arg\max_{x_i} D(x_i) = \arg\max_{x_i} d_{\text{perp}}(x_i) \tag{4.8}$$

#### Contoh Perhitungan Konkret Numerik pada Titik Siku ($k = 6$)

Sebagai pembuktian perhitungan matematis, berikut adalah langkah komputasi pada koordinat $k = 6$ dengan jumlah pasangan tersisa $y = 100$:

$$\text{Langkah 1 (Normalisasi Absis): } x_{\text{norm}} = \frac{6 - 1}{20 - 1} = \frac{5}{19} \approx 0,2632$$
$$\text{Langkah 2 (Normalisasi Ordinat): } y_{\text{norm}} = \frac{100 - 29}{286 - 29} = \frac{71}{257} \approx 0,2763$$
$$\text{Langkah 3 (Nilai Hipotenusa): } y_{\text{line}} = 1 - x_{\text{norm}} = 1 - 0,2632 = 0,7368$$
$$\text{Langkah 4 (Difference Metric): } D(k=6) = y_{\text{line}} - y_{\text{norm}} = 0,7368 - 0,2763 = \mathbf{0,4606}$$
$$\text{Langkah 5 (Jarak Tegak Lurus): } d_{\text{perp}}(k=6) = \frac{0,4606}{\sqrt{2}} = \frac{0,4606}{1,4142} \approx \mathbf{0,3257}$$

Nilai $D(k=6) = 0,4606$ merupakan nilai selisih terbesar di antara seluruh pengujian $k=1$ sampai $k=20$. Rekapitulasi komputasi Kneedle untuk seluruh rentang disajikan pada Tabel 4.5.

**Tabel 4.5** Komputasi Algoritma Kneedle pada Sebaran Pasangan Menu ($k = 1$ s.d. $20$)
| Ambang $k$ | Pasangan ($y$) | Support ($N_{\text{multi}}$) | $x_{\text{norm}}$ | $y_{\text{norm}}$ | $y_{\text{line}}$ | Difference Metric ($D_i$) | Jarak Tegak Lurus ($d_{\text{perp}}$) | Keterangan Evaluasi |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| 1 | 286 | 0,06% | 0,0000 | 1,0000 | 1,0000 | 0,0000 | 0,0000 | Titik Awal Hipotenusa |
| 2 | 202 | 0,12% | 0,0526 | 0,6732 | 0,9474 | 0,2742 | 0,1939 | Dominasi Pasangan Insidental |
| 3 | 164 | 0,18% | 0,1053 | 0,5253 | 0,8947 | 0,3694 | 0,2612 | Eliminasi Pasangan Acak |
| 4 | 132 | 0,24% | 0,1579 | 0,4008 | 0,8421 | 0,4413 | 0,3121 | Transisi Kurva Cembung |
| 5 | 115 | 0,30% | 0,2105 | 0,3346 | 0,7895 | 0,4548 | 0,3216 | Batas Awal Zona Siku (*Knee Region*) |
| **6** | **100** | **0,37%** | **0,2632** | **0,2763** | **0,7368** | **0,4606** | **0,3257** | **PUNCAK MATEMATIS OPTIMUM ($k^*$)** |
| 7 | 93 | 0,43% | 0,3158 | 0,2490 | 0,6842 | 0,4352 | 0,3077 | Kurva Mulai Melandai |
| 8 | 86 | 0,49% | 0,3684 | 0,2218 | 0,6316 | 0,4098 | 0,2898 | Penurunan Keragaman Variasi |
| 9 | 76 | 0,55% | 0,4211 | 0,1829 | 0,5789 | 0,3960 | 0,2800 | Penurunan Bertahap |
| 10 | 68 | 0,61% | 0,4737 | 0,1518 | 0,5263 | 0,3745 | 0,2648 | Menu Menengah Mulai Gugur |
| 11 | 62 | 0,67% | 0,5263 | 0,1284 | 0,4737 | 0,3453 | 0,2442 | Konsentrasi Produk Massal |
| 12 | 54 | 0,73% | 0,5789 | 0,0973 | 0,4211 | 0,3238 | 0,2289 | Didominasi Produk Retail |
| 13 | 50 | 0,79% | 0,6316 | 0,0817 | 0,3684 | 0,2867 | 0,2027 | Pasangan Terlalu Sedikit |
| 14 | 48 | 0,85% | 0,6842 | 0,0739 | 0,3158 | 0,2419 | 0,1710 | Penurunan Tajam Jumlah Aturan |
| 15 | 44 | 0,91% | 0,7368 | 0,0584 | 0,2632 | 0,2048 | 0,1448 | Kurva Mendekati Sumbu Datar |
| 16 | 39 | 0,98% | 0,7895 | 0,0389 | 0,2105 | 0,1716 | 0,1213 | Terlalu Restriktif |
| 17 | 36 | 1,04% | 0,8421 | 0,0272 | 0,1579 | 0,1307 | 0,0924 | Kehilangan Konteks F&B |
| 18 | 33 | 1,10% | 0,8947 | 0,0156 | 0,1053 | 0,0897 | 0,0634 | - |
| 19 | 31 | 1,16% | 0,9474 | 0,0078 | 0,0526 | 0,0448 | 0,0317 | - |
| 20 | 29 | 1,22% | 1,0000 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | Titik Akhir Hipotenusa |

Berdasarkan komputasi pada Tabel 4.5, titik siku optimum berada tepat pada koordinat **$k = 6$ dengan nilai Difference Metric sebesar 0,4606**. Pada ambang ini, sebanyak 100 pasangan menu berhasil disaring dan terbebas dari derau (*noise*) transaksi acak. 

Nilai persentase Minimum Support relatif pada basis $N_{\text{multi}} = 1.641$ nota dirumuskan sebagai [3]:
$$\text{Minimum Support} = \frac{k^*}{N_{\text{multi}}} = \frac{6}{1.641} = 0,003656 \approx \mathbf{0,37\%} \tag{4.9}$$

Sedangkan jika ditinjau terhadap seluruh total transaksi kedai ($N_{\text{all}} = 6.596$ nota), nilai Support absolutnya adalah [3]:
$$\text{Support Global} = \frac{6}{6.596} = 0,000910 \approx \mathbf{0,09\%} \tag{4.10}$$

Penetapan ambang batas **$k \ge 6$ nota (Support 0,37%)** ini sepenuhnya taat asas pada Algoritma Kneedle, objektif, dan bebas dari celah debat subjektivitas.

Visualisasi kurva siku hasil komputasi Algoritma Kneedle disajikan pada Gambar 4.1.

![Gambar 4.1 Kurva Siku (Elbow Method) dan Algoritma Kneedle pada Penentuan Ambang Support](gambar_4_1_kurva_elbow_support.png)  
**Gambar 4.1** Kurva Siku (Elbow Method) dan Algoritma Kneedle pada Penentuan Ambang Support

---

### 4.5 Penentuan Ambang Batas Minimum Confidence

Penyaringan pasangan menu pada ambang batas optimum $k \ge 6$ menghasilkan 100 pasangan menu. Tahap berikutnya adalah mengevaluasi tingkat kepastian arah rekomendasi (*Confidence*) dan rasio keterikatan *Lift* pada basis transaksi jamak ($N_{\text{multi}} = 1.641$ nota).

Dalam penambangan aturan asosiasi, metrik *Confidence* mengukur probabilitas bersyarat bahwa suatu transaksi memuat produk konsekuen $B$, dengan syarat transaksi tersebut telah memuat produk antaseden $A$ [3]:
$$\text{Confidence}(A \implies B) = P(B \mid A) = \frac{\text{Support}(A \cup B)}{\text{Support}(A)} = \frac{\sigma(A \cup B)}{\sigma(A)} \tag{4.11}$$

Sedangkan metrik *Lift Ratio* mengukur kekuatan korelasi antara antaseden $A$ dan konsekuen $B$ dibandingkan jika keduanya dibeli secara independen satu sama lain [4]:
$$\text{Lift}(A \implies B) = \frac{\text{Confidence}(A \implies B)}{\text{Support}(B)} = \frac{P(A \cup B)}{P(A) \cdot P(B)} \tag{4.12}$$

Evaluasi terhadap 100 pasangan menu berfrekuensi $k \ge 6$ menunjukkan:
- Sebanyak 29 pasangan menu memiliki nilai $\text{Lift} > 1,0$ (asosiasi positif), yang membentuk 58 kandidat aturan asosiasi dua arah ($A \implies B$ dan $B \implies A$).
- Sebanyak 71 pasangan menu memiliki nilai $\text{Lift} \le 1,0$ (asosiasi acak atau saling substitusi). Dari 71 pasangan tersebut, sebanyak 20 pasangan melibatkan produk *Air Mineral*. Kondisi ini sangat wajar secara bisnis, mengingat tingginya tingkat penetrasi *Air Mineral* (dibeli pada 56,19% transaksi multi-item) menyebabkan kemunculan bersamanya dengan menu lain sebagian besar terjadi secara kebetulan (*independent probability*).

Untuk menentukan ambang batas Minimum Confidence yang realistis dan aplikatif bagi staf kasir, dilakukan analisis sensitivitas parameter ambang batas (*threshold sensitivity analysis*) [5] terhadap 58 kandidat aturan berarah pada rentang nilai Confidence 1% hingga 20%. Laju eliminasi aturan pada setiap kenaikan ambang batas dinyatakan dengan:
$$\Delta_{\text{rules}} = R(c_j) - R(c_{j+1}) \tag{4.13}$$
di mana $R(c_j)$ adalah jumlah aturan yang memenuhi ambang batas Confidence sebesar $c_j$. Hasil analisis sensitivitas disajikan pada Tabel 4.6.

**Tabel 4.6** Sensitivitas Ambang Batas Confidence terhadap Jumlah Aturan Asosiasi Lolos ($k \ge 6$)
| Ambang Batas Confidence | Jumlah Aturan Lolos | Pengurangan Aturan ($\Delta$) | Laju Eliminasi Rata-Rata |
| :---: | :---: | :---: | :--- |
| $\ge 1\%$ | 58 aturan | - | Seluruh kandidat aturan positif ($k \ge 6$) |
| $\ge 2\%$ | 56 aturan | -2 | Eliminasi aturan dengan kepastian sangat rendah |
| $\ge 3\%$ | 49 aturan | -7 | Penurunan tajam arah antaseden produk massal |
| $\ge 4\%$ | 42 aturan | -7 | Rata-rata eliminasi 5,3 aturan per 1% kenaikan ambang |
| **$\ge 5\%$** | **38 aturan** | **-4** | **Ambang batas terpilih (titik perlambatan eliminasi)** |
| $\ge 6\%$ | 37 aturan | -1 | Kestabilan jumlah aturan asosiasi |
| $\ge 7\%$ | 35 aturan | -2 | Menu kudapan mulai tereliminasi satu arah |
| $\ge 8\%$ | 33 aturan | -2 | Penurunan bertahap |
| $\ge 9\%$ | 31 aturan | -2 | Laju eliminasi melambat (~1,6 aturan per 1% kenaikan) |
| $\ge 10\%$ | 31 aturan | 0 | Stabil pada interval 9%–10% |
| $\ge 11\%$ | 29 aturan | -2 | Masih menyisakan 29 aturan terarah |
| $\ge 12\%$ | 26 aturan | -3 | Mulai mengeliminasi rekomendasi kopi susu |
| $\ge 13\%$ | 26 aturan | 0 | Stabil pada kelompok minuman utama |
| $\ge 14\%$ | 24 | -2 | Eliminasi rekomendasi makanan pendamping |
| $\ge 15\%$ | 24 | 0 | Stabil pada kombinasi sarapan |
| $\ge 16\%$ | 22 | -2 | Mulai kehilangan rekomendasi silang |
| $\ge 17\%$ | 18 | -4 | Penurunan tajam rekomendasi kasir |
| $\ge 18\%$ | 16 | -2 | Rekomendasi terbatas pada produk komoditas |
| $\ge 19\%$ | 15 | -1 | Didominasi produk hidrasi |
| $\ge 20\%$ | 14 | -1 | Tersisa 14 aturan dengan kepastian tinggi |

Tabel 4.6 memperlihatkan bahwa laju penurunan aturan berlangsung cepat pada interval Confidence 1% hingga 4% (berkurang 16 aturan, atau rata-rata 5,3 aturan per 1% kenaikan). Memasuki ambang batas 5%, laju penurunan melambat secara stabil (hanya berkurang rata-rata 1,4 hingga 1,6 aturan per 1% kenaikan pada rentang 5% sampai 10%).

Visualisasi dinamika kurva sensitivitas ambang batas Confidence disajikan pada Gambar 4.2.

![Gambar 4.2 Kurva Sensitivitas Penentuan Ambang Batas Minimum Confidence](gambar_4_2_sensitivitas_confidence.png)  
**Gambar 4.2** Kurva Sensitivitas Penentuan Ambang Batas Minimum Confidence

Secara manajerial, penetapan ambang batas **Minimum Confidence sebesar 5,0%** memberikan fungsi rekomendasi *cross-selling* aktif yang sangat berharga bagi kasir di meja pemesanan (*Point of Sale*):
1. **Mempertahankan Rekomendasi Terarah bagi Menu Menengah:**  
   Menu-menu dengan volume penjualan sedang seperti *Roti Bakar*, *Chocolate*, dan *Matcha* tetap memiliki rekomendasi produk komplementer saat menu tersebut diinput sebagai item pertama oleh kasir.
2. **Karakter Asimetris Aturan Berarah:**  
   Aturan asosiasi bersifat terarah ($A \implies B \neq B \implies A$). Sebagai contoh konkret, pasangan antara *Matcha (Hot / Ice)* dan *Roti Bakar* ($k=6$, $\text{Lift} = 2,94$) menghasilkan nilai Confidence sebesar 16,67% pada arah $\text{Matcha} \implies \text{Roti Bakar}$, namun memiliki nilai Confidence 6,45% pada arah sebaliknya $\text{Roti Bakar} \implies \text{Matcha}$. Jika ambang batas Confidence dinaikkan menjadi 10%, rekomendasi kasir saat pelanggan memesan *Roti Bakar* akan gugur, meskipun arah $\text{Matcha} \implies \text{Roti Bakar}$ tetap bertahan. Ambang 5% memastikan kasir tetap memiliki panduan rekomendasi saat menu antaseden mana pun dipesan oleh pelanggan.

Dengan demikian, parameter penambangan aturan asosiasi ditetapkan secara terpadu:
- **Minimum Support**: $k \ge 6$ nota ($0,37\%$ dari $N_{\text{multi}}$)
- **Minimum Confidence**: $5,0\%$
- **Minimum Lift**: $> 1,0$

*(Catatan Komparasi: Jika pihak manajemen kedai ingin memperluas cakupan rekomendasi ke menu racikan bernilai jual tinggi pada zona transisi $k=5$, seperti racikan kopi manual V60 dan Freddo Espresso dengan Chocolate yang masing-masing tercatat tepat 5 nota, sistem dapat mengakomodasi hingga 48 aturan asosiasi).*

---

### 4.6 Hasil Penambangan Aturan Asosiasi Final

Penerapan parameter optimum ($k \ge 6$, $\text{Lift} > 1,0$, $\text{Confidence} \ge 5\%$) menghasilkan tepat **38 aturan asosiasi final**. Nilai rasio Lift berada pada rentang 1,03 hingga 2,94, nilai Confidence berkisar dari 5,00% hingga 70,83%, dengan median frekuensi kemunculan bersama $k = 11$ nota. Sebanyak 14 aturan memiliki tingkat kepastian tinggi ($\text{Confidence} \ge 20\%$), dan sebanyak 17 menu standar berperan sebagai antaseden yang memicu rekomendasi.

Distribusi perbandingan pasangan menu berdasarkan kekuatan asosiasinya dirangkum pada Tabel 4.7.

**Tabel 4.7** Distribusi Pembelian Menu Berpasangan ($k \ge 6$) Berdasarkan Rasio Lift
| Klasifikasi Asosiasi | Rentang Lift | Jumlah Pasangan | Jumlah Aturan Berarah Lolos | Karakteristik Hubungan Pembelian |
| :--- | :---: | :---: | :---: | :--- |
| **Asosiasi Positif Terpilih** | $\text{Lift} > 1,0$ | 29 pasangan | 38 aturan | Menu komplementer yang saling mendorong pembelian |
| **Asosiasi Acak / Negatif** | $\text{Lift} \le 1,0$ | 71 pasangan | 0 aturan | Pembelian bersifat acak / independen (didominasi air mineral) |
| **Total Pasangan ($k \ge 6$)** | **-** | **100 pasangan** | **38 aturan** | **Hasil Penambangan Apriori Crema Coffee** |

Daftar lengkap 38 aturan asosiasi yang diurutkan berdasarkan kekuatan rasio Lift secara menurun disajikan pada Tabel 4.8.

**Tabel 4.8** Daftar Lengkap 38 Aturan Asosiasi Final Crema Coffee Gandaria ($k \ge 6$)
| No | Antaseden (Menu Awal) | Konsekuen (Rekomendasi) | Frekuensi ($k$) | Support | Confidence | Lift Ratio |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: |
| 1 | Matcha (Hot / Ice) | Roti Bakar | 6 | 0,37% | 16,67% | 2,94 |
| 2 | Roti Bakar | Matcha (Hot / Ice) | 6 | 0,37% | 6,45% | 2,94 |
| 3 | Espresso | Americano (Hot / Ice) | 9 | 0,55% | 47,37% | 2,91 |
| 4 | Roti Bakar | French Fries | 18 | 1,10% | 19,35% | 2,37 |
| 5 | French Fries | Roti Bakar | 18 | 1,10% | 13,43% | 2,37 |
| 6 | Chocolate (Hot / Ice) | Roti Bakar | 8 | 0,49% | 11,76% | 2,08 |
| 7 | Roti Bakar | Chocolate (Hot / Ice) | 8 | 0,49% | 8,60% | 2,08 |
| 8 | Caramel Latte (Hot / Ice) | Mie Goreng/Rebus | 7 | 0,43% | 35,00% | 2,07 |
| 9 | Chocolate (Hot / Ice) | French Fries | 11 | 0,67% | 16,18% | 1,98 |
| 10 | French Fries | Chocolate (Hot / Ice) | 11 | 0,67% | 8,21% | 1,98 |
| 11 | GO DATES | Mie Goreng/Rebus | 11 | 0,67% | 28,95% | 1,71 |
| 12 | Cappuccino (Hot / Ice) | Americano (Hot / Ice) | 11 | 0,67% | 25,58% | 1,57 |
| 13 | Lemon Tea (Hot / Ice) | Mie Goreng/Rebus | 8 | 0,49% | 25,81% | 1,52 |
| 14 | LYCHEE SQUASH | Kopsuren (Hot / Ice) | 15 | 0,91% | 21,43% | 1,47 |
| 15 | Kopsuren (Hot / Ice) | LYCHEE SQUASH | 15 | 0,91% | 6,25% | 1,47 |
| 16 | Matcha (Hot / Ice) | Americano (Hot / Ice) | 8 | 0,49% | 22,22% | 1,37 |
| 17 | Ovaltine (Hot / Ice) | Mie Goreng/Rebus | 6 | 0,37% | 23,08% | 1,36 |
| 18 | Matcha (Hot / Ice) | Mie Goreng/Rebus | 8 | 0,49% | 22,22% | 1,31 |
| 19 | ICE FREDDO ESPRESSO | Air Mineral | 34 | 2,07% | 70,83% | 1,26 |
| 20 | Caramel Latte (Hot / Ice) | All Roti Aneka Rasa | 9 | 0,55% | 45,00% | 1,26 |
| 21 | Pisang | Cafe Latte (Hot / Ice) | 6 | 0,37% | 10,17% | 1,25 |
| 22 | Pisang | Pocari/Ionesia | 15 | 0,91% | 25,42% | 1,24 |
| 23 | Pocari/Ionesia | Air Mineral | 231 | 14,08% | 68,55% | 1,22 |
| 24 | Air Mineral | Pocari/Ionesia | 231 | 14,08% | 25,05% | 1,22 |
| 25 | Chocolate (Hot / Ice) | Kopsuren (Hot / Ice) | 12 | 0,73% | 17,65% | 1,21 |
| 26 | Kopsuren (Hot / Ice) | Chocolate (Hot / Ice) | 12 | 0,73% | 5,00% | 1,21 |
| 27 | V60/ICE JAPANESE COFFEE | Americano (Hot / Ice) | 8 | 0,49% | 18,60% | 1,14 |
| 28 | Roti Bakar | Kopsuren (Hot / Ice) | 15 | 0,91% | 16,13% | 1,10 |
| 29 | Kopsuren (Hot / Ice) | Roti Bakar | 15 | 0,91% | 6,25% | 1,10 |
| 30 | SO NICE! SHAKE | All Roti Aneka Rasa | 7 | 0,43% | 38,89% | 1,09 |
| 31 | Kopsuren (Hot / Ice) | Mie Goreng/Rebus | 43 | 2,62% | 17,92% | 1,06 |
| 32 | Mie Goreng/Rebus | Kopsuren (Hot / Ice) | 43 | 2,62% | 15,47% | 1,06 |
| 33 | French Fries | Mie Goreng/Rebus | 24 | 1,46% | 17,91% | 1,06 |
| 34 | Mie Goreng/Rebus | French Fries | 24 | 1,46% | 8,63% | 1,06 |
| 35 | Pisang | Kopsuren (Hot / Ice) | 9 | 0,55% | 15,25% | 1,04 |
| 36 | Pisang | Americano (Hot / Ice) | 10 | 0,61% | 16,95% | 1,04 |
| 37 | CLEAR COFFEE ICE | All Roti Aneka Rasa | 7 | 0,43% | 36,84% | 1,03 |
| 38 | Chocolate (Hot / Ice) | All Roti Aneka Rasa | 25 | 1,52% | 36,76% | 1,03 |

---

### 4.7 Analisis 5 Klaster Rekomendasi Bisnis

Untuk menyusun strategi promosi paket hemat (*bundling*) dan panduan *cross-selling* kasir yang operasional, seluruh 38 aturan asosiasi dikelompokkan ke dalam **5 klaster rekomendasi bisnis** berbasis keselarasan fungsi konsumsi produk:

**Tabel 4.9** Pengelompokan Aturan Asosiasi ke dalam 5 Klaster Rekomendasi Bisnis ($k \ge 6$)
| Klaster Rekomendasi | Jumlah Aturan | Menu Utama yang Terlibat | Rekomendasi Strategis dan Implementasi POS |
| :--- | :---: | :--- | :--- |
| **Klaster 1: Hidrasi & Retail Olahraga** | 7 aturan | Air Mineral, Pocari/Ionesia, Pisang, Freddo Espresso, Kopsuren | Penyediaan paket *quick-grab* di dekat meja kasir untuk pengunjung area olahraga. Kasir mempromosikan air mineral atau minuman isotonik saat produk energi dipesan. |
| **Klaster 2: Kudapan Roti & Sarapan** | 12 aturan | Roti Bakar, All Roti Aneka Rasa, Matcha, Chocolate, Caramel Latte | Paket sarapan dan *afternoon tea*. Kasir menawarkan Roti Bakar atau Roti Kemasan saat pelanggan memesan minuman non-kopi atau varian kopi manis. |
| **Klaster 3: Makanan Utama & Kudapan Hangat** | 11 aturan | Mie Goreng/Rebus, French Fries, Kopsuren, Caramel Latte, Lemon Tea | Paket makan siang dan makan malam komplit (*combo meal*). Memberikan potongan harga pada minuman pendamping saat pelanggan memesan makanan utama dapur. |
| **Klaster 4: Kopi Seduh Khusus & Spesial** | 1 aturan | V60/Ice Japanese Coffee, Americano | Penjualan silang kopi filter dengan kopi hitam reguler untuk pesanan meja ganda. |
| **Klaster 5: Kombinasi Antar-Minuman** | 7 aturan | Espresso, Americano, Kopsuren, Lychee Squash, Cappuccino | Ditujukan untuk pesanan berkelompok (*multi-customer*). Diskon progresif untuk pembelian gelas kedua dengan kategori rasa yang berbeda. |
| **Total Aturan Terpetakan** | **38 aturan** | **32 Menu Standar** | **Tersinkronisasi Penuh ke Dashboard BI** |

Pembahasan manajerial pada masing-masing klaster diuraikan sebagai berikut:

#### 1. Klaster 1: Hidrasi & Retail Olahraga (7 Aturan)
Klaster ini menangkap kebiasaan konsumsi pengunjung yang beraktivitas di sekitar fasilitas olahraga Gandaria. Pasangan *Pocari/Ionesia* dan *Air Mineral* mencatatkan volume kemunculan bersama tertinggi dalam penelitian ($k = 231$ nota, $\text{Support} = 14,08\%$) dengan rasio Lift 1,22. Tingkat kepastian saat pelanggan membeli *Pocari/Ionesia* untuk menambahkan *Air Mineral* mencapai 68,55%. Selain itu, *Pisang* sebagai sumber energi instan memiliki keterikatan positif dengan *Pocari/Ionesia* ($\text{Confidence} = 25,42\%$, $\text{Lift} = 1,24$), *Americano* ($\text{Confidence} = 16,95\%$), dan *Kopsuren* ($\text{Confidence} = 15,25\%$). *Ice Freddo Espresso* juga memiliki keterikatan hidrasi yang tinggi ke *Air Mineral* ($\text{Confidence} = 70,83\%$, $\text{Lift} = 1,26$).

#### 2. Klaster 2: Kudapan Roti & Sarapan (12 Aturan)
Klaster ini didominasi oleh perpaduan antara minuman santai dan hidangan roti dapur maupun kemasan. Pasangan *Matcha (Hot / Ice)* dan *Roti Bakar* mencatatkan rasio Lift tertinggi pada dataset ($\text{Lift} = 2,94$), disusul kombinasi *Chocolate (Hot / Ice)* dengan *Roti Bakar* ($\text{Lift} = 2,08$). Hubungan antar-kudapan juga terbukti kuat melalui pasangan *Roti Bakar* dan *French Fries* ($k = 18$ nota, $\text{Lift} = 2,37$). Pada kelompok roti kemasan, menu *All Roti Aneka Rasa* menjadi pasangan komplementer bagi *Caramel Latte* ($\text{Confidence} = 45,00\%$, $\text{Lift} = 1,26$), *SO NICE! SHAKE* ($\text{Confidence} = 38,89\%$), *Clear Coffee Ice* ($\text{Confidence} = 36,84\%$), dan *Chocolate* ($\text{Confidence} = 36,76\%$).

#### 3. Klaster 3: Makanan Utama & Kudapan Hangat (11 Aturan)
Klaster ini merepresentasikan pola pesanan makanan berat untuk santap siang atau istirahat sore. Menu *Mie Goreng/Rebus* menunjukkan pola pembelian bersama yang sangat aktif dengan kopi susu *Kopsuren (Hot / Ice)* ($k = 43$ nota, $\text{Support} = 2,62\%$, $\text{Lift} = 1,06$). Saat memesan *Kopsuren*, probabilitas pelanggan memesan *Mie Goreng/Rebus* mencapai 17,92%, dan sebaliknya saat memesan *Mie Goreng/Rebus*, probabilitas memesan *Kopsuren* adalah 15,47%. *Mie Goreng/Rebus* juga terikat kuat dengan *Caramel Latte* ($\text{Confidence} = 35,00\%$, $\text{Lift} = 2,07$), *GO DATES* ($\text{Confidence} = 28,95\%$, $\text{Lift} = 1,71$), dan *Lemon Tea* ($\text{Confidence} = 25,81\%$, $\text{Lift} = 1,52$). Di samping itu, hidangan kentang goreng (*French Fries*) sering dipesan bersamaan dengan *Mie Goreng/Rebus* ($k = 24$ nota, $\text{Lift} = 1,06$) dan *Chocolate* ($k = 11$ nota, $\text{Lift} = 1,98$).

#### 4. Klaster 4: Kopi Seduh Khusus & Spesial (1 Aturan)
Pada ambang batas $k \ge 6$, klaster ini menyajikan aturan antara kopi filter *V60/Ice Japanese Coffee* dengan kopi hitam reguler *Americano (Hot / Ice)* ($k = 8$ nota, $\text{Confidence} = 18,60\%$, $\text{Lift} = 1,14$). Hal ini mengindikasikan pola pemesanan meja berkelompok di mana satu pelanggan memesan kopi manual brew sementara rekannya memesan kopi hitam standar.

#### 5. Klaster 5: Kombinasi Antar-Minuman (7 Aturan)
Klaster ini menangkap karakteristik nota pesanan multi-item di mana pelanggan membeli lebih dari satu varian minuman dalam satu kunjungan meja kasir. Pasangan *Espresso* dan *Americano (Hot / Ice)* menunjukkan rasio Lift yang sangat tinggi ($k = 9$ nota, $\text{Lift} = 2,91$), di mana 47,37% pemesan *Espresso* memesan *Americano* pada nota yang sama (indikasi penambahan *extra shot* konsentrat atau pemesanan pendamping). Kombinasi lainnya mencakup minuman segar dengan kopi susu, seperti *Lychee Squash* $\to$ *Kopsuren* ($\text{Confidence} = 21,43\%$, $\text{Lift} = 1,47$) dan *Cappuccino* $\to$ *Americano* ($\text{Confidence} = 25,58\%$, $\text{Lift} = 1,57$).

---

### 4.8 Integrasi dengan Dashboard Business Intelligence

Seluruh 38 aturan asosiasi dan 5 klaster yang dihasilkan telah disinkronkan secara otomatis ke dalam antarmuka visual modul *Market Basket Analysis* pada sistem *Business Intelligence* Crema Coffee berbasis Streamlit. Pengguna sistem (pemilik dan manajer operasional) dapat memilih filter interaktif untuk:
- Mengatur ambang batas $k$ (default $k=6$, dengan opsi eksplorasi $k=5$).
- Memilih batas rasio Lift minimal secara fleksibel.
- Menyaring aturan berdasarkan kategori produk.
- Mengaktifkan atau menonaktifkan tampilan produk *Air Mineral* agar evaluasi dapat difokuskan murni pada produk hidangan dapur dan racikan barista.

---

### 4.9 Keterbatasan Penelitian

Penelitian penambangan keranjang belanja ini memiliki beberapa keterbatasan teknis dan ruang lingkup yang perlu diperhatikan dalam interpretasi hasil:
1. **Dukungan Frekuensi Nota pada Sebagian Aturan**: Sebanyak 9 dari 38 aturan asosiasi didukung oleh frekuensi transaksi kemunculan bersama antara $k = 6$ sampai 8 nota. Aturan-aturan ini memerlukan observasi lanjutan berkala pada data operasional terkini sebelum dijadikan komitmen kontrak promosi jangka panjang.
2. **Ketiadaan Pengujian Inferensial Formal**: Penentuan aturan asosiasi dilakukan murni berdasarkan ambang batas matematis deskriptif Apriori (*support*, *confidence*, dan *lift*) tanpa penerapan uji hipotesis signifikansi statistik formal (seperti uji eksak Fisher atau koreksi FDR) maupun partisi data *train-test split*, sesuai dengan batasan lingkup tugas akhir tingkat sarjana.
3. **Cakupan Gerai Tunggal**: Data transaksi bersumber secara eksklusif dari satu gerai Crema Coffee di Gandaria, Jakarta Selatan, sehingga generalisasi pola pembelian terikat pada karakteristik demografis dan perilaku pelanggan di lokasi tersebut.
4. **Keterbatasan Pencatatan POS (Nota Manual)**: Sebanyak 1.650 baris item dari 1.240 nota penjualan dicatat kasir menggunakan entri input manual bebas tanpa kode katalog produk. Transaksi manual ini tidak dapat disertakan dalam pemodelan Apriori, yang berpotensi menyerap sebagian transaksi menu seperti menu racikan musiman atau telur kampung (*Half-Time Eggs*) yang belum terdaftar di tombol POS.

---

### DAFTAR PUSTAKA

[1] V. Satopaa, J. Albrecht, D. Irwin, and B. Raghavan, "Finding a \"Kneedle\" in a Haystack: Detecting Knee Points in System Behavior," in *2011 31st International Conference on Distributed Computing Systems Workshops (ICDCSW)*, Minneapolis, MN, USA: IEEE, 2011, pp. 166–171, doi: 10.1109/ICDCSW.2011.20.

[2] R. L. Thorndike, "Who belongs in the family?," *Psychometrika*, vol. 18, no. 4, pp. 267–276, Dec. 1953, doi: 10.1007/BF02289263.

[3] R. Agrawal and R. Srikant, "Fast Algorithms for Mining Association Rules in Large Databases," in *Proceedings of the 20th International Conference on Very Large Data Bases (VLDB '94)*, Santiago, Chile: Morgan Kaufmann Publishers Inc., 1994, pp. 487–499.

[4] S. Brin, R. Motwani, J. D. Ullman, and S. Tsur, "Dynamic itemset counting and implication rules for market basket data," *ACM SIGMOD Record*, vol. 26, no. 2, pp. 255–264, Jun. 1997, doi: 10.1145/253262.253325.

[5] P.-N. Tan, M. Steinbach, and V. Kumar, *Introduction to Data Mining*, Boston, MA, USA: Pearson Addison Wesley, 2006.

[6] J. Han, M. Kamber, and J. Pei, *Data Mining: Concepts and Techniques*, 3rd ed., Waltham, MA, USA: Morgan Kaufmann Publishers, 2011.
