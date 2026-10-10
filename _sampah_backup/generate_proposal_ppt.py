"""
generate_proposal_ppt.py
========================
Script otomasi pembuatan slide presentasi (PowerPoint .pptx) untuk Sidang Proposal Skripsi
Leny Marshalina (NIM: 825230127) - Program Studi Sistem Informasi, Universitas Tarumanagara.

Tema:
"Perancangan Dashboard Kinerja Menu Berbasis Menu Engineering Matriks dan
Market Basket Analysis di Crema Coffee"

Desain: Modern, Executive Tech & Business Intelligence (16:9 Widescreen),
Visual Card-based layout, rapi, informatif, dan tidak penuh sesak teks.
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# ------------------------------------------------------------------------------
# 1. KONFIGURASI WARNA & TIPOGRAFI
# ------------------------------------------------------------------------------
NAVY = RGBColor(15, 23, 42)          # #0F172A (Deep Slate Navy)
DARK_BLUE = RGBColor(30, 41, 59)     # #1E293B
COFFEE_GOLD = RGBColor(194, 120, 3)  # #C27803 (Warm Coffee Gold)
GOLD_LIGHT = RGBColor(254, 243, 199) # #FEF3C7 (Pill Background)
AMBER_DARK = RGBColor(180, 83, 9)    # #B45309
TECH_BLUE = RGBColor(37, 99, 235)    # #2563EB (Accent Blue)
BG_LIGHT = RGBColor(248, 250, 252)   # #F8FAFC (Slide Canvas)
WHITE = RGBColor(255, 255, 255)      # #FFFFFF (Card Surface)
BORDER_GRAY = RGBColor(226, 232, 240)# #E2E8F0 (Card Border)
TEXT_DARK = RGBColor(15, 23, 42)     # #0F172A
TEXT_MUTED = RGBColor(100, 116, 139) # #64748B
TEXT_LIGHT = RGBColor(241, 245, 249) # #F1F5F9
GREEN_ACCENT = RGBColor(16, 185, 129)# #10B981

FONT_HEADING = "Segoe UI"
FONT_BODY = "Segoe UI"


# ------------------------------------------------------------------------------
# 2. HELPER FUNCTIONS UNTUK TATA LETAK SLIDE
# ------------------------------------------------------------------------------
def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def set_slide_background(slide, color=BG_LIGHT):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header(slide, tag_text, title_text, subtitle_text=""):
    """Menambahkan badge kategori, judul slide, dan subjudul ringkas."""
    # Tag Pill
    tag_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.45), Inches(3.2), Inches(0.32)
    )
    tag_box.fill.solid()
    tag_box.fill.fore_color.rgb = GOLD_LIGHT
    tag_box.line.color.rgb = COFFEE_GOLD
    tag_box.line.width = Pt(1)
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
    p_tag = tf_tag.paragraphs[0]
    p_tag.alignment = PP_ALIGN.CENTER
    run_tag = p_tag.add_run()
    run_tag.text = tag_text.upper()
    run_tag.font.name = FONT_HEADING
    run_tag.font.size = Pt(8.5)
    run_tag.font.bold = True
    run_tag.font.color.rgb = AMBER_DARK

    # Title & Subtitle Box
    title_box = slide.shapes.add_textbox(Inches(0.75), Inches(0.8), Inches(11.8), Inches(0.85))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p_title = tf.paragraphs[0]
    run_title = p_title.add_run()
    run_title.text = title_text
    run_title.font.name = FONT_HEADING
    run_title.font.size = Pt(20)
    run_title.font.bold = True
    run_title.font.color.rgb = NAVY

    if subtitle_text:
        p_sub = tf.add_paragraph()
        p_sub.space_before = Pt(3)
        run_sub = p_sub.add_run()
        run_sub.text = subtitle_text
        run_sub.font.name = FONT_BODY
        run_sub.font.size = Pt(10.5)
        run_sub.font.color.rgb = TEXT_MUTED

def add_card(slide, left, top, width, height, bg_color=WHITE, border_color=BORDER_GRAY):
    """Membuat kontainer kartu bergaya clean modern dengan rounded corner."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)
    else:
        card.line.fill.background()
    return card

def add_fitted_image(slide, image_path, left, top, max_width, max_height, frame_border=True):
    """Menyematkan gambar dengan rasio asli yang presisi (anti penyok/gepeng)."""
    if not os.path.exists(image_path):
        return None
    try:
        with Image.open(image_path) as img:
            orig_w, orig_h = img.size
        aspect = orig_w / orig_h
        if max_width / max_height > aspect:
            h = max_height
            w = h * aspect
        else:
            w = max_width
            h = w / aspect
        
        x = left + (max_width - w) / 2
        y = top + (max_height - h) / 2

        # Optional subtle frame behind image
        if frame_border:
            bg_pad = Inches(0.06)
            frame = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, x - bg_pad, y - bg_pad, w + 2*bg_pad, h + 2*bg_pad
            )
            frame.fill.solid()
            frame.fill.fore_color.rgb = WHITE
            frame.line.color.rgb = BORDER_GRAY
            frame.line.width = Pt(1)

        pic = slide.shapes.add_picture(image_path, x, y, width=w, height=h)
        return pic
    except Exception as e:
        print(f"Warning: gagal memasang gambar {image_path}: {e}")
        return None


# ------------------------------------------------------------------------------
# 3. BUILDER SLIDE SPESIFIK
# ------------------------------------------------------------------------------

def build_slide_01_cover(prs):
    """Slide 1: Cover Proposal"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, color=NAVY)

    # Accent decorative bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.1), Inches(0.18), Inches(4.8))
    bar.fill.solid()
    bar.fill.fore_color.rgb = COFFEE_GOLD
    bar.line.fill.background()

    # Content Box
    tb = slide.shapes.add_textbox(Inches(1.25), Inches(1.05), Inches(11.2), Inches(4.9))
    tf = tb.text_frame
    tf.word_wrap = True

    # Category Pill
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "PROPOSAL SKRIPSI • PROGRAM STUDI SISTEM INFORMASI"
    r0.font.name = FONT_HEADING
    r0.font.size = Pt(10)
    r0.font.bold = True
    r0.font.color.rgb = COFFEE_GOLD

    # Title
    p1 = tf.add_paragraph()
    p1.space_before = Pt(14)
    r1 = p1.add_run()
    r1.text = "Perancangan Dashboard Kinerja Menu Berbasis Menu Engineering Matriks dan Market Basket Analysis di Crema Coffee"
    r1.font.name = FONT_HEADING
    r1.font.size = Pt(26)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    # Subtitle
    p2 = tf.add_paragraph()
    p2.space_before = Pt(10)
    r2 = p2.add_run()
    r2.text = "Penerapan Ralph Kimball Dimensional Modeling, Star Schema, & Algoritma Apriori Berbasis Data POS YouTap"
    r2.font.name = FONT_BODY
    r2.font.size = Pt(13)
    r2.font.color.rgb = RGBColor(203, 213, 225)

    # Author & Advisor Info Card
    p3 = tf.add_paragraph()
    p3.space_before = Pt(36)
    r3 = p3.add_run()
    r3.text = "Disusun Oleh:\n"
    r3.font.size = Pt(10.5)
    r3.font.color.rgb = COFFEE_GOLD
    
    r4 = p3.add_run()
    r4.text = "Leny Marshalina  |  NIM: 825230127\n\n"
    r4.font.size = Pt(13)
    r4.font.bold = True
    r4.font.color.rgb = WHITE

    r5 = p3.add_run()
    r5.text = "Dosen Pembimbing:\n"
    r5.font.size = Pt(10)
    r5.font.color.rgb = COFFEE_GOLD

    r6 = p3.add_run()
    r6.text = "1. Assoc. Prof. Ir. Jap Tji Beng, MMSI., M.Psi., Ph.D., PE, M.ASCE, M.APA\n"
    r6.text += "2. Novario Jaya Perdana, S.Kom., M.T.\n\n"
    r6.text += "Fakultas Teknologi Informasi • Universitas Tarumanagara • 2026"
    r6.font.size = Pt(10.5)
    r6.font.color.rgb = RGBColor(226, 232, 240)


def build_slide_02_context(prs):
    """Slide 2: Profil Mitra & Konteks Bisnis"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 1 • Profil Mitra & Karakteristik Bisnis",
        title_text="Karakteristik Operasional Crema Coffee Gandaria",
        subtitle_text="Konteks unik kedai kopi di kawasan fasilitas olahraga terpadu yang memicu dinamika transaksi kasir."
    )

    # 3 Kartu Poin Kiri
    cards_data = [
        ("📍 Lokasi & Komunitas Pengunjung",
         "Berlokasi di kawasan MAIIN Gandaria Sports and Eco Complex. Mayoritas pelanggan adalah komunitas olahraga (basket, mini soccer) dan pengunjung umum dengan pola kunjungan dinamis."),
        ("⚡ Pola Lonjakan Transaksi (Rushing Hour)",
         "Pemesanan melonjak tajam setelah jeda pertandingan maupun akhir pekan. Antrean kasir menuntut pelayanan serba cepat dalam hitungan detik."),
        ("☕ Portofolio Menu & Asimetri Margin",
         "Air mineral mencatat volume tertinggi untuk hidrasi pemain olahraga, sementara V60 Manual Brew menghasilkan margin tertinggi (hingga 60%). Menu reguler memiliki margin rata-rata 30%-35%.")
    ]

    card_w = Inches(6.8)
    card_h = Inches(1.5)
    for i, (title, desc) in enumerate(cards_data):
        y_pos = Inches(1.85) + i * Inches(1.68)
        add_card(slide, Inches(0.8), y_pos, card_w, card_h)
        
        # Border accent kiri
        accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), y_pos, Inches(0.12), card_h)
        accent.fill.solid()
        accent.fill.fore_color.rgb = COFFEE_GOLD
        accent.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(1.05), y_pos + Inches(0.15), card_w - Inches(0.35), card_h - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.bold = True
        r1.font.size = Pt(12)
        r1.font.color.rgb = NAVY

        p2 = tf.add_paragraph()
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(10)
        r2.font.color.rgb = TEXT_DARK

    # Foto Menu di Kanan
    img_path = "extracted_media/image5.jpeg"
    add_fitted_image(slide, img_path, Inches(7.9), Inches(1.85), Inches(4.6), Inches(4.85))


def build_slide_03_problem(prs):
    """Slide 3: Identifikasi Masalah Utama"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 1 • Identifikasi Masalah",
        title_text="Tiga Masalah Kritis dalam Pengelolaan Data Penjualan",
        subtitle_text="Keterbatasan sistem kasir POS YouTap dan risiko pengelolaan laporan keuangan manual."
    )

    problems = [
        ("01", "Keterbatasan Sistem POS YouTap",
         "• Data historis hanya tersimpan 1 bulan ke belakang pada sistem kasir cloud YouTap.\n"
         "• Tidak ada akses basis data langsung maupun API untuk integrasi analitik.\n"
         "• Data historis jangka panjang rawan hilang jika tidak diarsipkan mandiri."),
        ("02", "Pencatatan Keuangan Terpisah & Rentan Eror",
         "• Sistem kasir tidak menghitung Harga Pokok Penjualan (HPP/COGS) dan margin laba bersih.\n"
         "• Pemilik harus memindahkan data omzet ke Microsoft Excel secara manual untuk rekapitulasi.\n"
         "• Berisiko tinggi terjadi human error dan memakan waktu operasional berharga."),
        ("03", "Anomali Pencatatan Kasir & Data Kotor",
         "• 15,2% (1.650 transaksi) dicatat dengan tombol non-katalog 'INPUT MANUAL' saat antrean padat.\n"
         "• 6,0% (648 baris) mengalami 'price mismatch' (harga satuan kasir diisi total harga struk).\n"
         "• Data mentah mendistorsi perhitungan matriks menu bila tidak dibersihkan lewat ETL.")
    ]

    card_w = Inches(3.75)
    card_h = Inches(4.8)
    for i, (num, title, body) in enumerate(problems):
        x_pos = Inches(0.8) + i * Inches(4.0)
        add_card(slide, x_pos, Inches(1.9), card_w, card_h)

        # Top tag
        top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x_pos, Inches(1.9), card_w, Inches(0.55))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = NAVY if i != 2 else COFFEE_GOLD
        top_bar.line.fill.background()
        tf_num = top_bar.text_frame
        p_num = tf_num.paragraphs[0]
        p_num.alignment = PP_ALIGN.CENTER
        r_num = p_num.add_run()
        r_num.text = f"MASALAH {num}"
        r_num.font.bold = True
        r_num.font.size = Pt(10)
        r_num.font.color.rgb = WHITE

        tb = slide.shapes.add_textbox(x_pos + Inches(0.2), Inches(2.6), card_w - Inches(0.4), card_h - Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p_t = tf.paragraphs[0]
        r_t = p_t.add_run()
        r_t.text = title
        r_t.font.bold = True
        r_t.font.size = Pt(12.5)
        r_t.font.color.rgb = NAVY

        p_b = tf.add_paragraph()
        p_b.space_before = Pt(12)
        r_b = p_b.add_run()
        r_b.text = body
        r_b.font.size = Pt(10)
        r_b.font.color.rgb = TEXT_DARK


def build_slide_04_objectives(prs):
    """Slide 4: Tujuan & Manfaat Penelitian"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 1 • Rumusan, Tujuan & Manfaat",
        title_text="Solusi Penelitian: Business Intelligence Berbasis Data Warehouse",
        subtitle_text="Transformasi data transaksi mentah menjadi wawasan strategis untuk keputusan bisnis yang akurat."
    )

    # Rumusan Masalah Box (Atas)
    rumusan_w = Inches(11.733)
    rumusan_h = Inches(1.2)
    add_card(slide, Inches(0.8), Inches(1.85), rumusan_w, rumusan_h, bg_color=NAVY)
    
    tb_r = slide.shapes.add_textbox(Inches(1.05), Inches(1.95), rumusan_w - Inches(0.5), rumusan_h - Inches(0.2))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True
    p_r1 = tf_r.paragraphs[0]
    r_r1 = p_r1.add_run()
    r_r1.text = "RUMUSAN MASALAH PENELITIAN"
    r_r1.font.bold = True
    r_r1.font.size = Pt(9.5)
    r_r1.font.color.rgb = COFFEE_GOLD

    p_r2 = tf_r.add_paragraph()
    p_r2.space_before = Pt(3)
    r_r2 = p_r2.add_run()
    r_r2.text = "Bagaimana merancang dan mengimplementasikan dashboard Business Intelligence interaktif berbasis data warehouse untuk memantau performa penjualan, mengevaluasi portofolio menu, dan menemukan kombinasi produk di Crema Coffee?"
    r_r2.font.size = Pt(11)
    r_r2.font.color.rgb = WHITE

    # 3 Kolom Tujuan & Manfaat (Bawah)
    goals = [
        ("🎯 Tujuan 1: Data Warehouse",
         "Membangun arsitektur data warehouse 3-layer (Raw, Staging, Warehouse) dengan Star Schema Ralph Kimball pada basis data PostgreSQL untuk menjamin integritas dan kecepatan analitik."),
        ("📊 Tujuan 2: Analitik Lanjutan",
         "Menerapkan algoritma Menu Engineering Matrix (MEM) untuk klasifikasi portofolio 4 kuadran menu, serta algoritma Apriori (Market Basket Analysis) untuk rekomendasi paket promo bundling."),
        ("💻 Tujuan 3: Dashboard Interaktif",
         "Mengembangkan dashboard Business Intelligence berbasis web menggunakan Streamlit yang menyajikan 5 KPI utama, visualisasi tren penjualan, dan filter dinamis bagi pemilik usaha.")
    ]

    card_w = Inches(3.75)
    card_h = Inches(3.4)
    for i, (title, desc) in enumerate(goals):
        x_pos = Inches(0.8) + i * Inches(4.0)
        y_pos = Inches(3.25)
        add_card(slide, x_pos, y_pos, card_w, card_h)

        tb_g = slide.shapes.add_textbox(x_pos + Inches(0.2), y_pos + Inches(0.25), card_w - Inches(0.4), card_h - Inches(0.5))
        tf_g = tb_g.text_frame
        tf_g.word_wrap = True
        
        p1 = tf_g.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.bold = True
        r1.font.size = Pt(12)
        r1.font.color.rgb = NAVY

        p2 = tf_g.add_paragraph()
        p2.space_before = Pt(10)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(10)
        r2.font.color.rgb = TEXT_DARK


def build_slide_05_methodology(prs):
    """Slide 5: Metodologi Prototyping (Pressman & Maxim)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 & 3 • Metodologi Penelitian",
        title_text="Metodologi Pengembangan Sistem: Model Prototyping",
        subtitle_text="Penerapan 5 tahapan iteratif menurut Pressman & Maxim (2020) yang adaptif terhadap umpan balik mitra."
    )

    phases = [
        ("1. Communication", "Wawancara mendalam dengan pemilik usaha Crema Coffee & observasi ekspor data POS YouTap untuk menggali kendala nyata."),
        ("2. Quick Plan", "Perumusan batasan data (10.882 baris transaksi), pemilihan teknologi (Python, PostgreSQL, Streamlit), dan penjadwalan."),
        ("3. Modeling Quick Design", "Perancangan konseptual & logikal Star Schema DWH, formula MEM & Apriori, serta perancangan mockup antarmuka 4 halaman."),
        ("4. Construction", "Pembangunan pipeline ETL otomatis, kalkulasi metrik bisnis (HPP & margin), dan pembuatan kode dashboard interaktif."),
        ("5. Deployment & Feedback", "Demonstrasi dan operasional langsung oleh pemilik usaha, pengujian fungsionalitas Black Box, serta evaluasi UAT.")
    ]

    card_w = Inches(6.0)
    card_h = Inches(0.9)
    for i, (title, desc) in enumerate(phases):
        y_pos = Inches(1.85) + i * Inches(1.0)
        add_card(slide, Inches(0.8), y_pos, card_w, card_h)

        # Number pill
        num_pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), y_pos + Inches(0.18), Inches(0.35), Inches(0.5))
        num_pill.fill.solid()
        num_pill.fill.fore_color.rgb = COFFEE_GOLD
        num_pill.line.fill.background()
        tf_n = num_pill.text_frame
        p_n = tf_n.paragraphs[0]
        p_n.alignment = PP_ALIGN.CENTER
        r_n = p_n.add_run()
        r_n.text = str(i+1)
        r_n.font.bold = True
        r_n.font.size = Pt(11)
        r_n.font.color.rgb = WHITE

        tb = slide.shapes.add_textbox(Inches(1.4), y_pos + Inches(0.08), card_w - Inches(0.7), card_h - Inches(0.16))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = NAVY

        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(9)
        r2.font.color.rgb = TEXT_DARK

    # Diagram Prototype di Kanan
    img_path = "c:\\SKRIPSI\\crema\\flowchart_pengumpulan_data_dan_prototyping.png"
    if not os.path.exists(img_path):
        img_path = "extracted_media/image4.png"
    add_fitted_image(slide, img_path, Inches(7.1), Inches(1.85), Inches(5.4), Inches(4.85))


def build_slide_06_system_flowchart(prs):
    """Slide 6: Flowchart Keseluruhan Sistem"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Arsitektur Sistem",
        title_text="Flowchart Keseluruhan Sistem (Swimlane User vs Sistem)",
        subtitle_text="Alur kerja terintegrasi dari file ekspor YouTap hingga visualisasi insight pada antarmuka web."
    )

    # Diagram di Kiri
    img_path = "c:\\SKRIPSI\\crema\\system_flowchart.png"
    if not os.path.exists(img_path):
        img_path = "extracted_media/image14.png"
    add_fitted_image(slide, img_path, Inches(0.8), Inches(1.85), Inches(7.5), Inches(4.85))

    # Keterangan Swimlane di Kanan
    side_w = Inches(4.0)
    add_card(slide, Inches(8.55), Inches(1.85), side_w, Inches(4.85))

    tb = slide.shapes.add_textbox(Inches(8.8), Inches(2.05), side_w - Inches(0.5), Inches(4.45))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "Pemisahan Tanggung Jawab (Swimlane):"
    r0.font.bold = True
    r0.font.size = Pt(11.5)
    r0.font.color.rgb = NAVY

    sections = [
        ("👤 Swimlane User (Pemilik Usaha):",
         "1. Mengunduh data penjualan berkala dari portal YouTap (Excel .xlsx).\n"
         "2. Mengakses dashboard Streamlit via web browser.\n"
         "3. Mengatur filter dinamis (rentang tanggal, kategori menu, kanal pembayaran).\n"
         "4. Mengeksplorasi KPI dan mengambil keputusan operasional."),
        ("⚙️ Swimlane Sistem (Automated Pipeline):",
         "1. Pipeline ETL membaca file Excel & memvalidasi skema data.\n"
         "2. Menjalankan data cleansing, rekonsiliasi harga, & perhitungan margin.\n"
         "3. Menyimpan data ke 3 layer PostgreSQL (Raw, Staging, Star Schema).\n"
         "4. Menjalankan kueri analitik SQL & kalkulasi algoritma Apriori secara dinamis.")
    ]

    for title, body in sections:
        p_t = tf.add_paragraph()
        p_t.space_before = Pt(12)
        r_t = p_t.add_run()
        r_t.text = title
        r_t.font.bold = True
        r_t.font.size = Pt(10.5)
        r_t.font.color.rgb = COFFEE_GOLD

        p_b = tf.add_paragraph()
        p_b.space_before = Pt(3)
        r_b = p_b.add_run()
        r_b.text = body
        r_b.font.size = Pt(9)
        r_b.font.color.rgb = TEXT_DARK


def build_slide_07_etl(prs):
    """Slide 7: Pipeline ETL (Extract, Transform, Load)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Pemrosesan Data (ETL)",
        title_text="Arsitektur 3-Layer ETL Pipeline & Rekonsiliasi Data",
        subtitle_text="Menjamin kebersihan dan integritas finansial data mentah sebelum disajikan ke dashboard analitik."
    )

    # Diagram ETL di Kiri
    img_path = "c:\\SKRIPSI\\crema\\detailed_etl_flowchart.png"
    if not os.path.exists(img_path):
        img_path = "extracted_media/image30.png"
    add_fitted_image(slide, img_path, Inches(0.8), Inches(1.85), Inches(6.8), Inches(4.85))

    # Kartu Keterangan 3 Layer di Kanan
    layers = [
        ("Layer 1: RAW (raw.sales_transaction)",
         "Arsip 10.882 baris data mentah asli tanpa modifikasi dari Excel POS sebagai jejak audit kepatuhan historis."),
        ("Layer 2: STAGING (staging.sales_transaction_clean)",
         "Cleansing teks nama menu, rekonsiliasi 648 harga satuan kasir, penandaan flag 'is_manual_name' (1.650 baris) & 'is_manual_price' (648 baris), serta estimasi HPP."),
        ("Layer 3: WAREHOUSE (warehouse.star_schema)",
         "Pemisahan data ke dalam 4 tabel dimensi (dim_product, dim_date, dim_time, dim_payment) dan 1 tabel fakta penjualan (fact_sales)."),
        ("✅ Hasil Audit Rekonsiliasi Pasca-ETL",
         "Omzet Raw = Staging = Fact: Rp 192.212.010 (Selisih Rp 0). Orphan Foreign Key = 0 (100% Valid).")
    ]

    card_w = Inches(4.7)
    card_h = Inches(1.1)
    for i, (title, desc) in enumerate(layers):
        y_pos = Inches(1.85) + i * Inches(1.25)
        border_c = GREEN_ACCENT if i == 3 else BORDER_GRAY
        add_card(slide, Inches(7.8), y_pos, card_w, card_h, border_color=border_c)

        tb = slide.shapes.add_textbox(Inches(7.95), y_pos + Inches(0.1), card_w - Inches(0.3), card_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.bold = True
        r1.font.size = Pt(10.5)
        r1.font.color.rgb = GREEN_ACCENT if i == 3 else NAVY

        p2 = tf.add_paragraph()
        p2.space_before = Pt(2)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = TEXT_DARK


def build_slide_08_star_schema(prs):
    """Slide 8: Pemodelan Data Warehouse Star Schema"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Pemodelan Data Warehouse",
        title_text="Perancangan Star Schema (Ralph Kimball Dimensional Modeling)",
        subtitle_text="Pemisahan terstruktur antara fakta metrik kuantitatif dan dimensi deskriptif konteks bisnis."
    )

    # Diagram Star Schema di Kiri
    img_path = "c:\\SKRIPSI\\crema\\logical_data_model.png"
    if not os.path.exists(img_path):
        img_path = "extracted_media/image17.png"
    add_fitted_image(slide, img_path, Inches(0.8), Inches(1.85), Inches(7.2), Inches(4.85))

    # Keterangan Dimensi & Grain di Kanan
    side_w = Inches(4.3)
    add_card(slide, Inches(8.25), Inches(1.85), side_w, Inches(4.85))

    tb = slide.shapes.add_textbox(Inches(8.45), Inches(2.0), side_w - Inches(0.4), Inches(4.5))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "Spesifikasi Model Dimensional:"
    r0.font.bold = True
    r0.font.size = Pt(11)
    r0.font.color.rgb = NAVY

    specs = [
        ("🎯 Grain Tabel Fakta (fact_sales):",
         "1 baris data = 1 item menu yang terjual dalam 1 struk transaksi pesanan (total 10.882 baris fakta)."),
        ("📦 Dimensi Produk (dim_product):",
         "77 master varian menu resmi, kategori produk, harga katalog resmi, estimasi HPP, dan unit margin laba."),
        ("📅 Dimensi Tanggal (dim_date):",
         "329 hari aktif transaksi kalender, tahun, bulan, nama hari, dan penanda akhir pekan (is_weekend)."),
        ("⏰ Dimensi Waktu (dim_time):",
         "Siklus 24 jam operasional kedai (0-23) & segmentasi sesi waktu: Pagi, Siang, Sore, dan Malam."),
        ("💳 Dimensi Pembayaran (dim_payment):",
         "6 kombinasi instrumen pembayaran dikelompokkan ke kategori Tunai vs Non-Tunai / Digital (QRIS).")
    ]

    for title, desc in specs:
        p_t = tf.add_paragraph()
        p_t.space_before = Pt(8)
        r_t = p_t.add_run()
        r_t.text = title
        r_t.font.bold = True
        r_t.font.size = Pt(9.5)
        r_t.font.color.rgb = COFFEE_GOLD

        p_d = tf.add_paragraph()
        r_d = p_d.add_run()
        r_d.text = desc
        r_d.font.size = Pt(8.5)
        r_d.font.color.rgb = TEXT_DARK


def build_slide_09_menu_engineering(prs):
    """Slide 9: Menu Engineering Matrix (Kasavana & Smith)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Logika Analitik Bisnis",
        title_text="Menu Engineering Matrix (Kasavana & Smith, 1982)",
        subtitle_text="Evaluasi portofolio menu berdasarkan dua sumbu: Volume Penjualan (Popularitas) vs Margin Laba (Profitabilitas)."
    )

    quadrants = [
        ("⭐ STARS (Bintang)",
         "Tinggi Popularitas • Tinggi Margin Laba",
         "• Karakteristik: Menu primadona yang sangat diminati dan menghasilkan laba besar.\n"
         "• Strategi Bisnis: Pertahankan standar kualitas resep, konsistensi bahan, dan visibilitas di papan menu utama.",
         RGBColor(254, 240, 138), COFFEE_GOLD),
        ("🐎 PLOWHORSES (Kuda Penarik)",
         "Tinggi Popularitas • Rendah Margin Laba",
         "• Karakteristik: Menu favorit bervolume tinggi tetapi kontribusi margin keuntungan tipis.\n"
         "• Strategi Bisnis: Naikkan harga secara bertahap, pangkas biaya bahan, atau padukan (bundling) dengan menu Stars.",
         RGBColor(219, 234, 254), TECH_BLUE),
        ("🧩 PUZZLES (Teka-teki)",
         "Rendah Popularitas • Tinggi Margin Laba",
         "• Karakteristik: Menu berprofit tinggi namun penjualannya rendah (kurang dikenal pengunjung).\n"
         "• Strategi Bisnis: Tingkatkan promosi kasir, rekomendasi barista, dan uji coba penempatan etalase yang lebih strategis.",
         RGBColor(254, 226, 226), RGBColor(220, 38, 38)),
        ("🐕 DOGS (Anjing)",
         "Rendah Popularitas • Rendah Margin Laba",
         "• Karakteristik: Menu yang kurang laku dan margin keuntungannya rendah bagi kedai.\n"
         "• Strategi Bisnis: Evaluasi kelayakan menu, resep ulang bahan agar lebih murah, atau pertimbangkan untuk dieliminasi dari daftar menu.",
         RGBColor(243, 244, 246), RGBColor(107, 114, 128))
    ]

    card_w = Inches(5.7)
    card_h = Inches(2.3)
    coords = [
        (Inches(0.8), Inches(1.85)),   # Stars (Kiri Atas)
        (Inches(6.8), Inches(1.85)),   # Plowhorses (Kanan Atas)
        (Inches(0.8), Inches(4.35)),   # Puzzles (Kiri Bawah)
        (Inches(6.8), Inches(4.35)),   # Dogs (Kanan Bawah)
    ]

    for (title, sub, body, bg_c, acc_c), (x, y) in zip(quadrants, coords):
        add_card(slide, x, y, card_w, card_h)

        # Header bar
        hbar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, card_w, Inches(0.42))
        hbar.fill.solid()
        hbar.fill.fore_color.rgb = bg_c
        hbar.line.fill.background()
        tf_h = hbar.text_frame
        p_h = tf_h.paragraphs[0]
        p_h.alignment = PP_ALIGN.LEFT
        p_h.margin_left = Inches(0.2)
        r_h = p_h.add_run()
        r_h.text = f"  {title} — {sub}"
        r_h.font.bold = True
        r_h.font.size = Pt(9.5)
        r_h.font.color.rgb = acc_c

        tb = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.45), card_w - Inches(0.4), card_h - Inches(0.5))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = body
        r1.font.size = Pt(8.5)
        r1.font.color.rgb = TEXT_DARK


def build_slide_10_market_basket(prs):
    """Slide 10: Market Basket Analysis (Algoritma Apriori)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Logika Analitik Bisnis",
        title_text="Market Basket Analysis (Algoritma Apriori)",
        subtitle_text="Penambangan pola transaksi (Association Rule Mining) untuk mendeteksi menu yang sering dibeli bersamaan."
    )

    metrics = [
        ("1. SUPPORT (Dukungan)",
         "Mengukur seberapa sering kombinasi produk X dan Y dibeli bersamaan di seluruh transaksi.",
         "Rumus:\nSupport(X → Y) = (Transaksi memuat X dan Y) / (Total Seluruh Transaksi)",
         "Penerapan: Menyaring kombinasi menu yang benar-benar relevan dan sering terjadi di kasir Crema Coffee."),
        ("2. CONFIDENCE (Kepastian)",
         "Mengukur tingkat kemungkinan pelanggan membeli produk Y apabila mereka telah memesan produk X.",
         "Rumus:\nConfidence(X → Y) = (Transaksi memuat X dan Y) / (Transaksi memuat X)",
         "Penerapan: Memandu barista dalam melakukan up-selling atau cross-selling langsung saat pelanggan memesan kopi."),
        ("3. LIFT RATIO (Kekuatan Asosiasi)",
         "Mengukur seberapa kuat hubungan asosiasi antara produk X dan Y dibandingkan jika dibeli secara acak.",
         "Rumus:\nLift(X → Y) = Confidence(X → Y) / Support(Y)",
         "Kriteria:\n• Lift > 1.0 : Hubungan saling melengkapi (Ideal dibuat paket bundling combo hemat kasir)!")
    ]

    card_w = Inches(3.75)
    card_h = Inches(4.8)
    for i, (title, desc, formula, note) in enumerate(metrics):
        x_pos = Inches(0.8) + i * Inches(4.0)
        add_card(slide, x_pos, Inches(1.85), card_w, card_h)

        # Header bar
        hbar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x_pos, Inches(1.85), card_w, Inches(0.55))
        hbar.fill.solid()
        hbar.fill.fore_color.rgb = NAVY if i != 2 else COFFEE_GOLD
        hbar.line.fill.background()
        tf_h = hbar.text_frame
        p_h = tf_h.paragraphs[0]
        p_h.alignment = PP_ALIGN.CENTER
        r_h = p_h.add_run()
        r_h.text = title
        r_h.font.bold = True
        r_h.font.size = Pt(10.5)
        r_h.font.color.rgb = WHITE

        tb = slide.shapes.add_textbox(x_pos + Inches(0.2), Inches(2.55), card_w - Inches(0.4), card_h - Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = desc
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = TEXT_DARK

        p2 = tf.add_paragraph()
        p2.space_before = Pt(12)
        r2 = p2.add_run()
        r2.text = formula
        r2.font.bold = True
        r2.font.size = Pt(9)
        r2.font.color.rgb = TECH_BLUE

        p3 = tf.add_paragraph()
        p3.space_before = Pt(12)
        r3 = p3.add_run()
        r3.text = note
        r3.font.size = Pt(9)
        r3.font.color.rgb = AMBER_DARK if i == 2 else TEXT_MUTED


def build_slide_11_ui_overview(prs):
    """Slide 11: Rancangan Antarmuka Dashboard (Overview & Menu)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Rancangan Antarmuka Dashboard",
        title_text="Implementasi Halaman Overview & Menu Performance",
        subtitle_text="Antarmuka interaktif Streamlit yang menyajikan metrik makro bisnis dan pemetaan 4 kuadran menu."
    )

    # 2 Gambar Antarmuka (Overview & Menu)
    img_overview = "extracted_media/image18.png"
    img_menu = "extracted_media/image19.png"

    card_w = Inches(5.7)
    card_h = Inches(3.6)

    add_fitted_image(slide, img_overview, Inches(0.8), Inches(1.85), card_w, card_h)
    add_fitted_image(slide, img_menu, Inches(6.8), Inches(1.85), card_w, card_h)

    # Keterangan di Bawah Gambar 1
    add_card(slide, Inches(0.8), Inches(5.6), card_w, Inches(1.3))
    tb1 = slide.shapes.add_textbox(Inches(0.95), Inches(5.65), card_w - Inches(0.3), Inches(1.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Halaman Overview (Pusat Kendali Bisnis):"
    r1.font.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = NAVY
    p1_desc = tf1.add_paragraph()
    r1_d = p1_desc.add_run()
    r1_d.text = "• 5 Kartu KPI Utama: Revenue, Orders, AOV, Basket Size, & Profit Bersih.\n"
    r1_d.text += "• Tren Pendapatan Bulanan, Perbandingan Hari Kerja vs Akhir Pekan, & Heatmap Jam Sibuk."
    r1_d.font.size = Pt(8.5)
    r1_d.font.color.rgb = TEXT_DARK

    # Keterangan di Bawah Gambar 2
    add_card(slide, Inches(6.8), Inches(5.6), card_w, Inches(1.3))
    tb2 = slide.shapes.add_textbox(Inches(6.95), Inches(5.65), card_w - Inches(0.3), Inches(1.2))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    r2 = p2.add_run()
    r2.text = "Halaman Menu Performance (Analisis Produk):"
    r2.font.bold = True
    r2.font.size = Pt(10)
    r2.font.color.rgb = NAVY
    p2_desc = tf2.add_paragraph()
    r2_d = p2_desc.add_run()
    r2_d.text = "• Visualisasi Kuadran Menu Engineering Matrix (Stars, Plowhorses, Puzzles, Dogs).\n"
    r2_d.text += "• Analisis Pareto 80/20 Kontribusi Omzet & Peringkat Menu Slow Moving."
    r2_d.font.size = Pt(8.5)
    r2_d.font.color.rgb = TEXT_DARK


def build_slide_12_ui_mba(prs):
    """Slide 12: Rancangan Antarmuka Dashboard (MBA & Data Management)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Rancangan Antarmuka Dashboard",
        title_text="Implementasi Halaman Market Basket & Data Management",
        subtitle_text="Antarmuka rekomendasi otomatis bundling menu dan fasilitas tata kelola data transaksi kasir."
    )

    img_mba = "extracted_media/image20.png"
    img_data = "extracted_media/image21.png"

    card_w = Inches(5.7)
    card_h = Inches(3.6)

    add_fitted_image(slide, img_mba, Inches(0.8), Inches(1.85), card_w, card_h)
    add_fitted_image(slide, img_data, Inches(6.8), Inches(1.85), card_w, card_h)

    # Keterangan di Bawah Gambar 1
    add_card(slide, Inches(0.8), Inches(5.6), card_w, Inches(1.3))
    tb1 = slide.shapes.add_textbox(Inches(0.95), Inches(5.65), card_w - Inches(0.3), Inches(1.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Halaman Market Basket Analysis:"
    r1.font.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = NAVY
    p1_desc = tf1.add_paragraph()
    r1_d = p1_desc.add_run()
    r1_d.text = "• Visualisasi jaringan aturan asosiasi antar-produk (Apriori Rule Graph).\n"
    r1_d.text += "• Kartu rekomendasi otomatis kombinasi menu untuk paket promo bundling kasir."
    r1_d.font.size = Pt(8.5)
    r1_d.font.color.rgb = TEXT_DARK

    # Keterangan di Bawah Gambar 2
    add_card(slide, Inches(6.8), Inches(5.6), card_w, Inches(1.3))
    tb2 = slide.shapes.add_textbox(Inches(6.95), Inches(5.65), card_w - Inches(0.3), Inches(1.2))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    r2 = p2.add_run()
    r2.text = "Halaman Data Management & Audit Kasir:"
    r2.font.bold = True
    r2.font.size = Pt(10)
    r2.font.color.rgb = NAVY
    p2_desc = tf2.add_paragraph()
    r2_d = p2_desc.add_run()
    r2_d.text = "• Fasilitas pengunggahan berkas transaksi baru (.xlsx) dengan validasi skema otomatis.\n"
    r2_d.text += "• Audit jejak rekonsiliasi kasir (price mismatch & input manual non-katalog)."
    r2_d.font.size = Pt(8.5)
    r2_d.font.color.rgb = TEXT_DARK


def build_slide_13_gantt(prs):
    """Slide 13: Tata Laksana & Rencana Waktu Pengembangan"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 3 • Tata Laksana & Rencana Waktu",
        title_text="Jadwal Rencana Waktu Pengembangan Sistem (Gantt Chart)",
        subtitle_text="Pemetaan alur kerja pengembangan sistem sepanjang periode penelitian secara terukur."
    )

    # Gantt Chart di Kiri
    img_path = "c:\\SKRIPSI\\crema\\gantt_chart_prototype_clean.png"
    if not os.path.exists(img_path):
        img_path = "extracted_media/image23.png"
    add_fitted_image(slide, img_path, Inches(0.8), Inches(1.85), Inches(7.5), Inches(4.85))

    # Ringkasan Tahapan di Kanan
    side_w = Inches(4.0)
    add_card(slide, Inches(8.55), Inches(1.85), side_w, Inches(4.85))

    tb = slide.shapes.add_textbox(Inches(8.8), Inches(2.05), side_w - Inches(0.5), Inches(4.45))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "Tahapan Kerja Utama:"
    r0.font.bold = True
    r0.font.size = Pt(11.5)
    r0.font.color.rgb = NAVY

    milestones = [
        ("1. Analisis & Pengumpulan Data", "Observasi sistem POS YouTap, wawancara owner, & studi pustaka."),
        ("2. Perancangan Sistem", "Desain Star Schema DWH, formula MEM/Apriori, & mockup dashboard."),
        ("3. Konstruksi & Implementasi", "Pengembangan modul ETL Python, database PostgreSQL, & aplikasi Streamlit."),
        ("4. Pengujian & Evaluasi", "Pengujian Black Box fungsionalitas tombol & User Acceptance Testing (UAT)."),
        ("5. Penyusunan Laporan", "Dokumentasi hasil penelitian, analisis pembahasan Bab 4, & kesimpulan Bab 5.")
    ]

    for title, desc in milestones:
        p_t = tf.add_paragraph()
        p_t.space_before = Pt(10)
        r_t = p_t.add_run()
        r_t.text = title
        r_t.font.bold = True
        r_t.font.size = Pt(10)
        r_t.font.color.rgb = COFFEE_GOLD

        p_d = tf.add_paragraph()
        r_d = p_d.add_run()
        r_d.text = desc
        r_d.font.size = Pt(9)
        r_d.font.color.rgb = TEXT_DARK


def build_slide_14_testing_plan(prs):
    """Slide 14: Rencana Pengujian Sistem (Testing Plan)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)
    add_header(
        slide,
        tag_text="Bab 3 • Rencana Pengujian",
        title_text="Strategi Validasi & Pengujian Sistem",
        subtitle_text="Memastikan keandalan teknis fungsionalitas program serta tingkat penerimaan pengguna akhir."
    )

    tests = [
        ("1. Black Box Testing (Pengujian Fungsionalitas)",
         "Fokus: Memverifikasi seluruh tombol, alur navigasi, formula matematika, dan penyaringan data berjalan sesuai spesifikasi tanpa melihat kode program internal.",
         [
             "Uji coba upload data transaksi Excel baru (.xlsx).",
             "Validasi respon filter sidebar dinamis (kategori, kanal pembayaran, tanggal).",
             "Verifikasi keakuratan perhitungan formula KPI (AOV, Basket Size, Laba).",
             "Pengujian integritas rekonsiliasi data ETL (0 selisih omzet)."
         ]),
        ("2. User Acceptance Testing / UAT (Pengujian Pengguna)",
         "Fokus: Menilai sejauh mana sistem memenuhi kebutuhan bisnis nyata pemilik Crema Coffee Gandaria secara mandiri.",
         [
             "Evaluasi kemudahan antarmuka (Usability & User Experience).",
             "Relevansi informasi kuadran Menu Engineering Matrix bagi pemilik.",
             "Aplikabilitas rekomendasi bundling Market Basket Analysis di kasir.",
             "Kuesioner evaluasi formal berskala Likert 1-5."
         ])
    ]

    card_w = Inches(5.7)
    card_h = Inches(4.8)
    for i, (title, desc, points) in enumerate(tests):
        x_pos = Inches(0.8) + i * Inches(6.0)
        add_card(slide, x_pos, Inches(1.85), card_w, card_h)

        # Header bar
        hbar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x_pos, Inches(1.85), card_w, Inches(0.55))
        hbar.fill.solid()
        hbar.fill.fore_color.rgb = NAVY if i == 0 else COFFEE_GOLD
        hbar.line.fill.background()
        tf_h = hbar.text_frame
        p_h = tf_h.paragraphs[0]
        p_h.alignment = PP_ALIGN.CENTER
        r_h = p_h.add_run()
        r_h.text = title
        r_h.font.bold = True
        r_h.font.size = Pt(10.5)
        r_h.font.color.rgb = WHITE

        tb = slide.shapes.add_textbox(x_pos + Inches(0.25), Inches(2.55), card_w - Inches(0.5), card_h - Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = desc
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = TEXT_DARK

        p2 = tf.add_paragraph()
        p2.space_before = Pt(14)
        r2 = p2.add_run()
        r2.text = "Cakupan Pengujian:"
        r2.font.bold = True
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = NAVY

        for pt in points:
            p_pt = tf.add_paragraph()
            p_pt.space_before = Pt(4)
            r_pt = p_pt.add_run()
            r_pt.text = f"• {pt}"
            r_pt.font.size = Pt(9)
            r_pt.font.color.rgb = TEXT_MUTED


def build_slide_15_closing(prs):
    """Slide 15: Penutup & Tanya Jawab (Q&A)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide, color=NAVY)

    # Accent decorative bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(0.18), Inches(4.2))
    bar.fill.solid()
    bar.fill.fore_color.rgb = COFFEE_GOLD
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(1.25), Inches(1.45), Inches(11.2), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "KESIMPULAN PROPOSAL PENELITIAN"
    r0.font.name = FONT_HEADING
    r0.font.size = Pt(11)
    r0.font.bold = True
    r0.font.color.rgb = COFFEE_GOLD

    p1 = tf.add_paragraph()
    p1.space_before = Pt(12)
    r1 = p1.add_run()
    r1.text = "Terima Kasih atas Perhatian Dewan Penguji"
    r1.font.name = FONT_HEADING
    r1.font.size = Pt(28)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(14)
    r2 = p2.add_run()
    r2.text = "Sistem Dashboard Business Intelligence ini diharapkan mampu mengatasi keterbatasan sistem kasir YouTap di Crema Coffee Gandaria, mengubah data transaksi yang selama ini terisolasi menjadi panduan analitik yang presisi, dan memberikan kontribusi nyata bagi perkembangan UMKM sektor Food and Beverage."
    r2.font.name = FONT_BODY
    r2.font.size = Pt(13)
    r2.font.color.rgb = RGBColor(203, 213, 225)

    p3 = tf.add_paragraph()
    p3.space_before = Pt(28)
    r3 = p3.add_run()
    r3.text = "SESI TANYA JAWAB (Q & A)\n"
    r3.font.bold = True
    r3.font.size = Pt(14)
    r3.font.color.rgb = COFFEE_GOLD

    r4 = p3.add_run()
    r4.text = "Leny Marshalina (NIM: 825230127) • Universitas Tarumanagara"
    r4.font.size = Pt(11)
    r4.font.color.rgb = RGBColor(226, 232, 240)


# ------------------------------------------------------------------------------
# 4. MAIN EXECUTOR
# ------------------------------------------------------------------------------
def main():
    print("Membangun file presentasi PowerPoint (.pptx)...")
    prs = create_deck()

    build_slide_01_cover(prs)
    build_slide_02_context(prs)
    build_slide_03_problem(prs)
    build_slide_04_objectives(prs)
    build_slide_05_methodology(prs)
    build_slide_06_system_flowchart(prs)
    build_slide_07_etl(prs)
    build_slide_08_star_schema(prs)
    build_slide_09_menu_engineering(prs)
    build_slide_10_market_basket(prs)
    build_slide_11_ui_overview(prs)
    build_slide_12_ui_mba(prs)
    build_slide_13_gantt(prs)
    build_slide_14_testing_plan(prs)
    build_slide_15_closing(prs)

    output_local = r"c:\SKRIPSI\crema\Proposal_Skripsi_Leny_Marshalina.pptx"
    prs.save(output_local)
    print(f"File presentasi lokal berhasil disimpan di: {output_local}")

    # Simpan juga ke direktori OneDrive dokumen pengguna
    dest_dir = r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI"
    if os.path.exists(dest_dir):
        output_dest = os.path.join(dest_dir, "Proposal_Skripsi_Leny_Marshalina.pptx")
        prs.save(output_dest)
        print(f"File presentasi berhasil disalin ke OneDrive: {output_dest}")

if __name__ == "__main__":
    main()
