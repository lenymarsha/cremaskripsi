import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="CCCCCC", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

doc = Document()

# Set Margins Untar: Left 4 cm, Top 3 cm, Right 3 cm, Bottom 3 cm
for section in doc.sections:
    section.top_margin = Cm(3.0)
    section.bottom_margin = Cm(3.0)
    section.left_margin = Cm(4.0)
    section.right_margin = Cm(3.0)
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)

# Set Default Font to Times New Roman
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
font.color.rgb = RGBColor(0, 0, 0)

# ==========================================
# 1. DAFTAR LAMPIRAN
# ==========================================
p_title = doc.add_paragraph()
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_title.paragraph_format.space_after = Pt(24)
run_title = p_title.add_run('DAFTAR LAMPIRAN')
run_title.bold = True
run_title.font.size = Pt(14)

tbl_dl = doc.add_table(rows=6, cols=3)
tbl_dl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl_dl.autofit = False

dl_data = [
    ("Nomor", "Judul Dokumen Lampiran", "Halaman"),
    ("Lampiran 1", "Transkrip Wawancara dan Komunikasi Kesepakatan Penelitian dengan Mitra", "1"),
    ("Lampiran 2", "Surat Perjanjian Kerja Sama Penelitian (Research Collaboration Agreement)", "4"),
    ("Lampiran 3", "Sampel Data Transaksi Penjualan Mentah POS YouTap (merchant_transaction.xlsx)", "6"),
    ("Lampiran 4", "Lembar Observasi Alur Operasional Kasir dan Dokumentasi Gerai Crema Coffee", "8"),
    ("Lampiran 5", "Dokumentasi Metadata dan Kamus Data Basis Data Dimensional (Data Warehouse)", "10")
]

col_widths_dl = [Cm(2.5), Cm(10.5), Cm(1.8)]
for r_idx, row_data in enumerate(dl_data):
    row = tbl_dl.rows[r_idx]
    for c_idx, val in enumerate(row_data):
        cell = row.cells[c_idx]
        cell.width = col_widths_dl[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.space_before = Pt(4)
        r = p.add_run(val)
        if r_idx == 0:
            r.bold = True
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_cell_background(cell, "F1F5F9")
        else:
            if c_idx == 0 or c_idx == 2:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_cell_margins(cell, top=120, bottom=120, left=150, right=150)

set_table_borders(tbl_dl, color="CBD5E1", sz="6")
doc.add_page_break()

# ==========================================
# 2. LAMPIRAN 1
# ==========================================
p_l1 = doc.add_paragraph()
p_l1.paragraph_format.space_after = Pt(4)
r1 = p_l1.add_run('LAMPIRAN 1')
r1.bold = True
r1.font.size = Pt(13)

p_l1_sub = doc.add_paragraph()
p_l1_sub.paragraph_format.space_after = Pt(18)
r1_sub = p_l1_sub.add_run('TRANSKRIP WAWANCARA DAN KOMUNIKASI KESEPAKATAN PENELITIAN DENGAN MITRA')
r1_sub.bold = True
r1_sub.font.size = Pt(12)

# Tabel Identitas Wawancara
tbl_id = doc.add_table(rows=6, cols=3)
tbl_id.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl_id.autofit = False

identitas_data = [
    ("1.", "Nama Mitra Usaha", "Crema Coffee Gandaria (MAIIN Gandaria Sports and Eco Complex)"),
    ("2.", "Narasumber / Jabatan", "Pemilik Usaha (Owner) Crema Coffee Gandaria"),
    ("3.", "Pewawancara / NIM", "Leny Marshalina (NIM: 825230127) / Program Studi Sistem Informasi Untar"),
    ("4.", "Hari, Tanggal Pelaksanaan", "Jumat, 24 Juli 2026"),
    ("5.", "Media Komunikasi", "Komunikasi Daring Terverifikasi (WhatsApp Business) dan Wawancara Lapangan"),
    ("6.", "Fokus Pembahasan", "Kesepakatan Kerja Sama Riset, Akses Ekspor Data Transaksi POS YouTap, dan Identifikasi Kebutuhan Dasbor Bisnis")
]

id_widths = [Cm(0.8), Cm(4.5), Cm(9.5)]
for r_idx, row_data in enumerate(identitas_data):
    row = tbl_id.rows[r_idx]
    for c_idx, val in enumerate(row_data):
        cell = row.cells[c_idx]
        cell.width = id_widths[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(3)
        r = p.add_run(val)
        if c_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif c_idx == 1:
            r.bold = True
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)

set_table_borders(tbl_id, color="E2E8F0", sz="4")

p_spc = doc.add_paragraph()
p_spc.paragraph_format.space_before = Pt(16)
p_spc.paragraph_format.space_after = Pt(6)
r_tbl_title = p_spc.add_run('Tabel L1.1 Transkrip Wawancara dan Pokok Informasi Kesepakatan Penelitian')
r_tbl_title.bold = True
r_tbl_title.font.size = Pt(11)

# Tabel Dialog Wawancara (4 Kolom)
tbl_dialog = doc.add_table(rows=7, cols=4)
tbl_dialog.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl_dialog.autofit = False

dialog_headers = ("No.", "Pihak", "Transkrip Pernyataan / Pertanyaan", "Pokok Pembahasan & Implikasi Sistem")
dialog_content = [
    ("1.", "Mitra (Owner)", 
     "Sore Kak Leny, terima kasih banyak atas niat baiknya. Kami mengapresiasi tawaran bantuan promosi, namun data transaksi penjualan merupakan aset bisnis penting Crema Coffee. Kami berharap kolaborasi ini tidak berhenti pada kebutuhan akademik saja, melainkan menghasilkan output yang benar-benar bisa kami implementasikan untuk perkembangan bisnis Crema. Yang kami harapkan: Executive Business Report yang mudah dipahami owner dan insight bisnis untuk rekomendasi strategi ke depan.",
     "Persetujuan kolaborasi riset dengan syarat luaran menghasilkan rekomendasi bisnis nyata (Executive Business Report dan Action Plan), bukan sekadar analisis teoretis."),
    ("2.", "Peneliti (Leny)",
     "Selamat sore Kak, terima kasih banyak atas kesempatan yang diberikan. Saya berkomitmen penuh agar hasil penelitian ini memberi manfaat nyata bagi Crema Coffee. Untuk memastikan kelayakan riset, saya izin menanyakan: (1) Apakah data transaksi selama 1 tahun mencapai minimal 5.000 baris sesuai ketentuan skripsi? (2) Fitur dasbor apa saja yang saat ini sudah tersedia di POS YouTap? (3) Apakah ada kebutuhan analisis spesifik yang diharapkan tim Crema namun belum terfasilitasi oleh POS saat ini?",
     "Pemeriksaan kelayakan volume data penelitian (standar minimal 5.000 baris) dan elisitasi kebutuhan sistem (analisis GAP fitur dasbor bawaan POS vs kebutuhan manajemen)."),
    ("3.", "Mitra (Owner)",
     "Untuk data, riwayat yang dapat ditarik sejak Crema migrasi ke POS YouTap pada Agustus 2025 hingga Juli 2026 totalnya mencapai 10.230 baris data (sudah memenuhi syarat kampus). Saat ini sistem POS hanya menyediakan laporan rekap produk terlaris, laporan rekap kasir harian, tagihan, dan rincian metode pembayaran. Kami butuh analisis yang bisa memberi saran strategi menu dan evaluasi bisnis yang santai serta praktis tanpa harus membaca laporan angka manual.",
     "Konfirmasi ketersediaan dataset historis (10.000+ baris) dan identifikasi kelemahan sistem berjalan: POS belum memiliki analisis profitabilitas menu dan analisis pola kombinasi produk."),
    ("4.", "Peneliti (Leny)",
     "Baik Kak, terima kasih penjelasannya. Berdasarkan data POS tersebut, saya merancang dasbor Business Intelligence dengan modul: (1) Peak Hour Analysis untuk melihat jam sibuk, (2) Analisis Revenue dan Profit per kategori menu, (3) Menu Engineering Matrix (mengelompokkan menu ke kuadran Stars, Plowhorses, Puzzles, dan Dogs berdasarkan volume dan margin), (4) Market Basket Analysis (melihat kombinasi menu yang dibeli bersamaan untuk strategi bundling), dan (5) Smart Insight otomatis untuk rekomendasi pemilik.",
     "Penyampaian arsitektur solusi dasbor: menggabungkan analisis operasional jam kerja, profitabilitas menu (Kasavana & Smith), pola kombinasi keranjang belanja (Apriori), dan sistem rekomendasi otomatis."),
    ("5.", "Peneliti (Leny)",
     "Apakah sejauh ini sudah tercapai kesepakatan terkait kerja sama penelitian ini, Kak? Jika sudah, kira-kira kapan tim Crema dapat memberikan data transaksi agar saya dapat memproses pengajuan topik skripsi ke dosen pembimbing?",
     "Konfirmasi formal kesepakatan kerja sama riset dan penjadwalan serah terima data transaksi."),
    ("6.", "Mitra (Owner)",
     "Baik Kak Leny, kami sepakat. Saya sedang menyiapkan surat perjanjian kerja sama riset (Research Collaboration Agreement) ya. Nanti berkas ekspor transaksi penjualan dalam format Excel akan segera saya kirimkan.",
     "Persetujuan formal dan legalitas kerja sama penelitian melalui penerbitan Research Collaboration Agreement dan penyerahan berkas merchant_transaction.xlsx.")
]

col_w_dial = [Cm(0.8), Cm(2.4), Cm(6.3), Cm(5.3)]

# Header
hdr_row = tbl_dialog.rows[0]
for c_idx, h_text in enumerate(dialog_headers):
    c = hdr_row.cells[c_idx]
    c.width = col_w_dial[c_idx]
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h_text)
    r.bold = True
    r.font.size = Pt(10.0)
    set_cell_background(c, "F1F5F9")
    set_cell_margins(c, top=140, bottom=140, left=120, right=120)

for r_idx, r_data in enumerate(dialog_content):
    row = tbl_dialog.rows[r_idx + 1]
    for c_idx, val in enumerate(r_data):
        c = row.cells[c_idx]
        c.width = col_w_dial[c_idx]
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(3)
        r = p.add_run(val)
        r.font.size = Pt(9.5)
        if c_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif c_idx == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r.bold = True
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_cell_margins(c, top=100, bottom=100, left=120, right=120)

set_table_borders(tbl_dialog, color="CBD5E1", sz="4")
doc.add_page_break()

# ==========================================
# 3. LAMPIRAN 2
# ==========================================
p_l2 = doc.add_paragraph()
p_l2.paragraph_format.space_after = Pt(4)
r2 = p_l2.add_run('LAMPIRAN 2')
r2.bold = True
r2.font.size = Pt(13)

p_l2_sub = doc.add_paragraph()
p_l2_sub.paragraph_format.space_after = Pt(16)
r2_sub = p_l2_sub.add_run('SURAT PERJANJIAN KERJA SAMA PENELITIAN (RESEARCH COLLABORATION AGREEMENT)')
r2_sub.bold = True
r2_sub.font.size = Pt(12)

p_rca_intro = doc.add_paragraph()
p_rca_intro.paragraph_format.space_after = Pt(8)
p_rca_intro.add_run('Pada hari ini, Jumat tanggal dua puluh empat bulan Juli tahun dua ribu dua puluh enam (24-07-2026), bertempat di Jakarta Selatan, telah disepakati perjanjian kerja sama penelitian antara pihak-pihak di bawah ini:')

tbl_pihak = doc.add_table(rows=2, cols=3)
tbl_pihak.alignment = WD_TABLE_ALIGNMENT.CENTER
pihak_data = [
    ("1.", "Pihak Pertama (Mitra Usaha)", "Nama Usaha: Crema Coffee Gandaria\nLokasi: Kantin MAIIN Gandaria Sports and Eco Complex, Jakarta Selatan\nDiwakili oleh: Pemilik Usaha (Owner) Crema Coffee Gandaria"),
    ("2.", "Pihak Kedua (Peneliti)", "Nama: Leny Marshalina\nNIM: 825230127\nInstitusi: Program Studi Sistem Informasi, FTI, Universitas Tarumanagara")
]
for r_idx, r_data in enumerate(pihak_data):
    row = tbl_pihak.rows[r_idx]
    for c_idx, val in enumerate(r_data):
        c = row.cells[c_idx]
        c.width = id_widths[c_idx]
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.space_before = Pt(4)
        r = p.add_run(val)
        if c_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif c_idx == 1:
            r.bold = True
        set_cell_margins(c, top=80, bottom=80, left=120, right=120)

set_table_borders(tbl_pihak, color="E2E8F0", sz="4")

p_pasal = doc.add_paragraph()
p_pasal.paragraph_format.space_before = Pt(14)
p_pasal.paragraph_format.space_after = Pt(4)
p_pasal.add_run('Kedua belah pihak sepakat untuk mengikatkan diri dalam perjanjian kerja sama penelitian dengan ketentuan pasal-pasal sebagai berikut:\n\n'
                'Pasal 1: Ruang Lingkup dan Penyediaan Data\n'
                'Pihak Pertama menyetujui penyediaan data transaksi operasional sistem POS YouTap periode 23 Agustus 2025 s.d. 24 Agustus 2026 kepada Pihak Kedua untuk diolah dalam rangka penyusunan skripsi.\n\n'
                'Pasal 2: Kerahasiaan Data (Non-Disclosure)\n'
                'Pihak Kedua menjamin bahwa seluruh data transaksi penjualan yang diterima hanya digunakan semata-mata untuk kepentingan analisis akademik dan pengembangan dasbor, serta tidak akan disebarluaskan kepada pihak ketiga tanpa izin tertulis dari Pihak Pertama.\n\n'
                'Pasal 3: Luaran Penelitian (Deliverables)\n'
                'Pihak Kedua berkewajiban menyerahkan hasil luaran penelitian berupa Executive Business Report yang memuat evaluasi performa menu, rekomendasi paket bundling, serta aplikasi dasbor Business Intelligence interaktif kepada Pihak Pertama.\n\n'
                'Pasal 4: Masa Berlaku\n'
                'Perjanjian ini berlaku sejak tanggal penandatanganan hingga seluruh rangkaian sidang skripsi dan evaluasi sistem selesai dilaksanakan.')

doc.add_page_break()

# ==========================================
# 4. LAMPIRAN 3
# ==========================================
p_l3 = doc.add_paragraph()
p_l3.paragraph_format.space_after = Pt(4)
r3 = p_l3.add_run('LAMPIRAN 3')
r3.bold = True
r3.font.size = Pt(13)

p_l3_sub = doc.add_paragraph()
p_l3_sub.paragraph_format.space_after = Pt(12)
r3_sub = p_l3_sub.add_run('SAMPEL DATA TRANSAKSI PENJUALAN MENTAH POS YOUTAP (MERCHANT_TRANSACTION.XLSX)')
r3_sub.bold = True
r3_sub.font.size = Pt(12)

p_l3_desc = doc.add_paragraph()
p_l3_desc.paragraph_format.space_after = Pt(8)
p_l3_desc.add_run('Tabel L3.1 memperlihatkan 10 baris pertama sampel data mentah hasil ekspor sistem POS YouTap sebelum dilakukan tahapan pembersihan dan pemodelan skema bintang. Total dataset keseluruhan mencakup 10.882 baris data dari 23 Agustus 2025 hingga 24 Agustus 2026 dengan 7.933 transaksi unik dan total omzet Rp192.212.010,00.')

tbl_raw = doc.add_table(rows=11, cols=8)
tbl_raw.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl_raw.autofit = False

raw_headers = ("No.", "Waktu Transaksi", "ID Transaksi", "Nama Menu", "Kategori", "Qty", "Harga Satuan", "Total Harga")
raw_sample_data = [
    ("1", "2025-08-23 09:14:22", "ORD-20250823-001", "Kopi Susu Aren", "Coffee", "1", "20.000", "20.000"),
    ("2", "2025-08-23 09:14:22", "ORD-20250823-001", "Roti Bakar Cokelat", "Food", "1", "18.000", "18.000"),
    ("3", "2025-08-23 10:05:11", "ORD-20250823-002", "Americano", "Coffee", "2", "18.000", "36.000"),
    ("4", "2025-08-23 11:20:45", "ORD-20250823-003", "INPUT MANUAL", "Manual", "1", "45.000", "45.000"),
    ("5", "2025-08-23 14:15:30", "ORD-20250823-004", "V60 Manual Brew", "Coffee", "1", "25.000", "25.000"),
    ("6", "2025-08-23 14:15:30", "ORD-20250823-004", "Air Mineral", "Water", "1", "6.000", "6.000"),
    ("7", "2025-08-23 16:40:12", "ORD-20250823-005", "Caramel Latte", "Coffee", "1", "24.000", "24.000"),
    ("8", "2025-08-23 18:22:05", "ORD-20250823-006", "Matcha Latte", "Non-Coffee", "2", "22.000", "44.000"),
    ("9", "2025-08-23 18:22:05", "ORD-20250823-006", "French Fries", "Food", "1", "20.000", "20.000"),
    ("10", "2025-08-23 19:50:18", "ORD-20250823-007", "Lychee Tea", "Non-Coffee", "1", "18.000", "18.000")
]

raw_widths = [Cm(0.8), Cm(2.7), Cm(2.5), Cm(3.2), Cm(1.8), Cm(0.8), Cm(1.7), Cm(1.7)]

for c_idx, h_text in enumerate(raw_headers):
    c = tbl_raw.rows[0].cells[c_idx]
    c.width = raw_widths[c_idx]
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.space_before = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h_text)
    r.bold = True
    r.font.size = Pt(9.5)
    set_cell_background(c, "F1F5F9")
    set_cell_margins(c, top=100, bottom=100, left=80, right=80)

for r_idx, r_data in enumerate(raw_sample_data):
    row = tbl_raw.rows[r_idx + 1]
    for c_idx, val in enumerate(r_data):
        c = row.cells[c_idx]
        c.width = raw_widths[c_idx]
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        r = p.add_run(val)
        r.font.size = Pt(9.0)
        if c_idx in [0, 1, 2, 4, 5]:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif c_idx in [6, 7]:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_cell_margins(c, top=80, bottom=80, left=80, right=80)

set_table_borders(tbl_raw, color="CBD5E1", sz="4")
doc.add_page_break()

# ==========================================
# 5. LAMPIRAN 4
# ==========================================
p_l4 = doc.add_paragraph()
p_l4.paragraph_format.space_after = Pt(4)
r4 = p_l4.add_run('LAMPIRAN 4')
r4.bold = True
r4.font.size = Pt(13)

p_l4_sub = doc.add_paragraph()
p_l4_sub.paragraph_format.space_after = Pt(12)
r4_sub = p_l4_sub.add_run('LEMBAR OBSERVASI ALUR OPERASIONAL KASIR DAN DOKUMENTASI GERAI')
r4_sub.bold = True
r4_sub.font.size = Pt(12)

tbl_obs = doc.add_table(rows=6, cols=4)
tbl_obs.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl_obs.autofit = False

obs_headers = ("No.", "Tahapan Operasional", "Aktivitas Lapangan Kasir & Barista", "Temuan & Implikasi pada Perancangan Dasbor")
obs_content = [
    ("1.", "Pencatatan Pesanan Reguler", 
     "Pelanggan memesan menu di meja kasir. Barista memilih item menu yang telah terdaftar pada katalog aplikasi POS YouTap di tablet kasir.",
     "Nama menu tercatat secara standar. Data ini menjadi masukan bersih bagi dimensi produk (dim_product)."),
    ("2.", "Pencatatan Pesanan Cepat / Antrean Padat (Rushing Hour)", 
     "Saat antrean padat setelah jeda pertandingan olahraga, barista menggunakan tombol nominal bebas (INPUT MANUAL) demi mempercepat transaksi.",
     "Ditemukan 1.650 baris data input manual yang harus diberi penanda khusus (is_manual_name = True) pada tahap ETL agar tidak mendistorsi matriks menu."),
    ("3.", "Pencatatan Diskon & Nominal Bebas", 
     "Kasir memasukkan total tagihan bebas langsung ke sistem kasir tanpa dibagi dengan jumlah kuantitas produk.",
     "Ditemukan 648 baris price mismatch di mana harga satuan tidak sama dengan total harga / kuantitas. Diberi penanda is_manual_price = True dan diperbaiki pada ETL."),
    ("4.", "Penyelesaian Pembayaran", 
     "Pelanggan membayar secara tunai atau nontunai (QRIS / Transfer). Kasir memvalidasi pembayaran dan mencetak struk jika diminta.",
     "Data metode pembayaran distandarisasi ke dalam dimensi pembayaran (dim_payment) menjadi kategori Tunai dan Digital."),
    ("5.", "Tutup Kasir & Laporan Harian", 
     "Barista mengunci shift kasir, menghitung fisik uang tunai, dan mengirim foto ringkasan omset POS ke grup WhatsApp pemilik usaha.",
     "Pemilik usaha masih menyalin angka omset secara manual ke Microsoft Excel untuk evaluasi laba rugi. Hal ini mendasari perlunya dasbor otomatis.")
]

col_w_obs = [Cm(0.8), Cm(3.2), Cm(5.5), Cm(5.3)]

for c_idx, h_text in enumerate(obs_headers):
    c = tbl_obs.rows[0].cells[c_idx]
    c.width = col_w_obs[c_idx]
    p = c.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.space_before = Pt(3)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h_text)
    r.bold = True
    r.font.size = Pt(10.0)
    set_cell_background(c, "F1F5F9")
    set_cell_margins(c, top=120, bottom=120, left=100, right=100)

for r_idx, r_data in enumerate(obs_content):
    row = tbl_obs.rows[r_idx + 1]
    for c_idx, val in enumerate(r_data):
        c = row.cells[c_idx]
        c.width = col_w_obs[c_idx]
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(3)
        r = p.add_run(val)
        r.font.size = Pt(9.5)
        if c_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif c_idx == 1:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r.bold = True
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_cell_margins(c, top=90, bottom=90, left=100, right=100)

set_table_borders(tbl_obs, color="CBD5E1", sz="4")

# ==========================================
# 6. LAMPIRAN 5
# ==========================================
doc.add_page_break()

p_l5 = doc.add_paragraph()
p_l5.paragraph_format.space_after = Pt(4)
r5 = p_l5.add_run('LAMPIRAN 5')
r5.bold = True
r5.font.size = Pt(13)

p_l5_sub = doc.add_paragraph()
p_l5_sub.paragraph_format.space_after = Pt(12)
r5_sub = p_l5_sub.add_run('DOKUMENTASI METADATA DAN KAMUS DATA BASIS DATA DIMENSIONAL (DATA WAREHOUSE)')
r5_sub.bold = True
r5_sub.font.size = Pt(12)

p_intro = doc.add_paragraph()
p_intro.paragraph_format.space_after = Pt(10)
p_intro.paragraph_format.line_spacing = 1.15
r_intro = p_intro.add_run(
    'Berdasarkan standar Data Management Body of Knowledge (DAMA-DMBOK Chapter 12) dan Ralph Kimball & Margy Ross (The Data Warehouse Toolkit Chapter 19), '
    'metadata teknis dan bisnis disusun untuk memberikan pemahaman menyeluruh terhadap struktur tabel, atribut, tipe data, peran kunci, aturan integritas, '
    'serta semantik bisnis dari basis data dimensional penjualan Crema Coffee Gandaria.'
)
r_intro.font.size = Pt(10.5)

def add_metadata_table(doc, table_title, grain_text, headers, rows_data, col_widths):
    p_t = doc.add_paragraph()
    p_t.paragraph_format.space_before = Pt(10)
    p_t.paragraph_format.space_after = Pt(4)
    r_t = p_t.add_run(table_title)
    r_t.bold = True
    r_t.font.size = Pt(11)
    
    if grain_text:
        p_g = doc.add_paragraph()
        p_g.paragraph_format.space_after = Pt(6)
        r_g = p_g.add_run(f'Grain / Keterangan: {grain_text}')
        r_g.italic = True
        r_g.font.size = Pt(9.5)
        
    tbl = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    
    for c_idx, h_text in enumerate(headers):
        c = tbl.rows[0].cells[c_idx]
        c.width = col_widths[c_idx]
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.space_before = Pt(3)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.size = Pt(9.5)
        set_cell_background(c, "F1F5F9")
        set_cell_margins(c, top=100, bottom=100, left=90, right=90)
        
    for r_idx, r_data in enumerate(rows_data):
        row = tbl.rows[r_idx + 1]
        for c_idx, val in enumerate(r_data):
            c = row.cells[c_idx]
            c.width = col_widths[c_idx]
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.space_before = Pt(3)
            r = p.add_run(val)
            r.font.size = Pt(9.0)
            if c_idx == 0:
                r.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            elif c_idx in [1, 2, 3]:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            set_cell_margins(c, top=70, bottom=70, left=80, right=80)
            
    set_table_borders(tbl, color="CBD5E1", sz="4")

meta_headers = ("Nama Kolom", "Tipe Data", "Peran / Kunci", "Nullable", "Deskripsi Bisnis & Nilai Contoh")
meta_widths = [Cm(2.6), Cm(2.3), Cm(2.2), Cm(1.7), Cm(5.2)]

# 1. dim_date
dim_date_rows = [
    ("date_id", "INT", "Primary Key (PK)", "NOT NULL", "Surrogate key tanggal berformat integer YYYYMMDD (contoh: 20250823)."),
    ("full_date", "DATE", "Atribut / Deskriptor", "NOT NULL", "Tanggal kalender lengkap transaksi (contoh: 2025-08-23)."),
    ("day_of_week", "VARCHAR(10)", "Atribut / Deskriptor", "NOT NULL", "Nama hari dalam Bahasa Indonesia (contoh: Senin, Selasa, ..., Minggu)."),
    ("day_of_month", "SMALLINT", "Atribut / Deskriptor", "NOT NULL", "Nomor hari dalam satu bulan (rentang nilai: 1 hingga 31)."),
    ("month", "SMALLINT", "Atribut / Deskriptor", "NOT NULL", "Nomor urut bulan dalam tahun (rentang nilai: 1 hingga 12)."),
    ("month_name", "VARCHAR(15)", "Atribut / Deskriptor", "NOT NULL", "Nama bulan dalam Bahasa Indonesia (contoh: Januari, Februari, ..., Desember)."),
    ("quarter", "SMALLINT", "Atribut / Deskriptor", "NOT NULL", "Nomor triwulan kalender (rentang nilai: 1 hingga 4)."),
    ("year", "SMALLINT", "Atribut / Deskriptor", "NOT NULL", "Tahun kalender 4 digit (contoh: 2025, 2026)."),
    ("is_weekend", "BOOLEAN", "Atribut / Deskriptor", "NOT NULL", "Penanda akhir pekan (True = Sabtu/Minggu, False = Senin–Jumat).")
]
add_metadata_table(doc, "Tabel 5.1 Metadata Dimensi Waktu Kalender (dim_date)", 
                   "Satu baris merepresentasikan satu hari unik dalam kalender bisnis.", 
                   meta_headers, dim_date_rows, meta_widths)

# 2. dim_time
dim_time_rows = [
    ("time_id", "INT", "Primary Key (PK)", "NOT NULL", "Surrogate key waktu berformat integer HHMMSS (contoh: 143000 untuk jam 14:30:00)."),
    ("hour", "SMALLINT", "Atribut / Deskriptor", "NOT NULL", "Nilai jam dalam format 24 jam (rentang nilai: 0 hingga 23)."),
    ("minute", "SMALLINT", "Atribut / Deskriptor", "NOT NULL", "Nilai menit dalam jam (rentang nilai: 0 hingga 59)."),
    ("time_bucket", "VARCHAR(20)", "Atribut / Deskriptor", "NOT NULL", "Klasifikasi periode operasional: Pagi (07:00-11:59), Siang (12:00-15:59), Sore (16:00-18:59), Malam (19:00-23:59).")
]
add_metadata_table(doc, "Tabel 5.2 Metadata Dimensi Waktu Jam (dim_time)", 
                   "Satu baris merepresentasikan satu kombinasi jam dan menit waktu operasional.", 
                   meta_headers, dim_time_rows, meta_widths)

# 3. dim_product
dim_product_rows = [
    ("product_id", "INT", "Primary Key (PK)", "NOT NULL", "Surrogate key unik untuk setiap item produk/menu katalog."),
    ("product_name", "VARCHAR(150)", "Atribut / Deskriptor", "NOT NULL", "Nama menu produk yang telah distandarisasi (contoh: 'Kopi Susu Crema', 'Croissant Butter')."),
    ("category", "VARCHAR(50)", "Atribut / Deskriptor", "NOT NULL", "Klasifikasi kategori menu gerai: Coffee, Non-Coffee, Food, Others."),
    ("base_price", "DECIMAL(12,2)", "Atribut / Deskriptor", "NOT NULL", "Harga satuan standar normal pada katalog kasir (contoh: Rp25.000,00)."),
    ("cogs", "DECIMAL(12,2)", "Atribut / Deskriptor", "NOT NULL", "Estimasi HPP (Cost of Goods Sold) satuan produk hasil formulasi resep (contoh: Rp12.000,00).")
]
add_metadata_table(doc, "Tabel 5.3 Metadata Dimensi Menu Produk (dim_product)", 
                   "Satu baris merepresentasikan satu varian menu unik pada katalog Crema Coffee.", 
                   meta_headers, dim_product_rows, meta_widths)

# 4. dim_payment
dim_payment_rows = [
    ("payment_id", "INT", "Primary Key (PK)", "NOT NULL", "Surrogate key unik untuk setiap metode pembayaran transaksi."),
    ("payment_name", "VARCHAR(50)", "Atribut / Deskriptor", "NOT NULL", "Nama metode transaksi kasir asli (contoh: Tunai, QRIS BCA, QRIS Mandiri, Transfer)."),
    ("payment_category", "VARCHAR(50)", "Atribut / Deskriptor", "NOT NULL", "Klasifikasi instrumen pembayaran: 'Tunai' dan 'Digital'.")
]
add_metadata_table(doc, "Tabel 5.4 Metadata Dimensi Metode Pembayaran (dim_payment)", 
                   "Satu baris merepresentasikan satu kanal/metode penyelesaian pembayaran.", 
                   meta_headers, dim_payment_rows, meta_widths)

# 5. fact_sales
fact_sales_rows = [
    ("sales_id", "BIGINT", "Primary Key (PK)", "NOT NULL", "Surrogate key baris fakta transaksi penjualan terakumulasi."),
    ("id_transaksi", "VARCHAR(50)", "Degenerate Dim (DD)", "NOT NULL", "Nomor struk/identifikasi pesanan POS YouTap asli tanpa tabel dimensi tersendiri."),
    ("date_id", "INT", "Foreign Key (FK)", "NOT NULL", "Kunci penghubung ke tabel dim_date (atribut date_id)."),
    ("time_id", "INT", "Foreign Key (FK)", "NOT NULL", "Kunci penghubung ke tabel dim_time (atribut time_id)."),
    ("product_id", "INT", "Foreign Key (FK)", "NOT NULL", "Kunci penghubung ke tabel dim_product (atribut product_id)."),
    ("payment_id", "INT", "Foreign Key (FK)", "NOT NULL", "Kunci penghubung ke tabel dim_payment (atribut payment_id)."),
    ("quantity", "INT", "Fakta Aditif (Additive)", "NOT NULL", "Kuantitas unit menu yang terjual dalam satu baris pesanan (contoh: 1, 2, 3)."),
    ("unit_price", "DECIMAL(12,2)", "Fakta Non-Aditif", "NOT NULL", "Harga satuan riil produk setelah perbaikan price mismatch pada ETL (contoh: Rp25.000,00)."),
    ("subtotal_revenue", "DECIMAL(14,2)", "Fakta Aditif (Additive)", "NOT NULL", "Nilai omzet kotor baris transaksi hasil perkalian quantity * unit_price (contoh: Rp50.000,00)."),
    ("subtotal_cogs", "DECIMAL(14,2)", "Fakta Aditif (Additive)", "NOT NULL", "Total estimasi HPP baris transaksi hasil perkalian quantity * cogs (contoh: Rp24.000,00)."),
    ("gross_profit", "DECIMAL(14,2)", "Fakta Aditif (Additive)", "NOT NULL", "Total estimasi laba kotor baris transaksi (subtotal_revenue - subtotal_cogs)."),
    ("is_manual_name", "BOOLEAN", "Indikator Audit (Flag)", "NOT NULL", "Bernilai True jika menu dicatat melalui tombol nominal bebas kasir (INPUT MANUAL)."),
    ("is_manual_price", "BOOLEAN", "Indikator Audit (Flag)", "NOT NULL", "Bernilai True jika harga satuan mengalami penyesuaian rekonsiliasi akibat ketidaksesuaian input kasir.")
]
add_metadata_table(doc, "Tabel 5.5 Metadata Tabel Fakta Penjualan (fact_sales)", 
                   "Atomic line-item grain: Satu baris merepresentasikan satu item menu yang dibeli dalam satu transaksi struk pesanan.", 
                   meta_headers, fact_sales_rows, meta_widths)

# Save document
out_path = r'c:\SKRIPSI\crema\Lampiran_Skripsi_Leny.docx'
doc.save(out_path)
print(f'Successfully generated: {out_path}')

