"""
generate_perfect_proposal_ppt.py
================================
Script pembuatan presentasi PowerPoint (.pptx) kelas eksekutif (Executive Tier)
untuk Sidang Proposal Skripsi:
Leny Marshalina (NIM: 825230127) - Universitas Tarumanagara.

Fitur Desain Tingkat Lanjut:
- Widescreen 16:9 Cinema Canvas (13.333" x 7.5")
- Palet Warna Eksklusif: Deep Obsidian Navy (#0B0F19), Coffee Gold (#D97706), Tech Blue (#2563EB)
- Browser Window Mockup Frame dengan window controls (Red/Yellow/Green dots) & URL bar
- Visual 2x2 Matrix interaktif untuk Menu Engineering Matrix (Kasavana & Smith)
- Big Stat Hero Badges (10.882 baris, 7.933 nota, Rp 192,2 Jt omzet)
- Card-based modular visual hierarchy anti-penyok & anti-sesak teks
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# ------------------------------------------------------------------------------
# 1. DESIGN TOKENS (PALET WARNA & TIPOGRAFI)
# ------------------------------------------------------------------------------
CANVAS_DARK = RGBColor(11, 15, 25)       # #0B0F19 (Deep Obsidian)
CARD_DARK = RGBColor(21, 29, 46)         # #151D2E (Surface Dark)
CARD_DARK_BORDER = RGBColor(30, 41, 59)  # #1E293B

CANVAS_LIGHT = RGBColor(248, 250, 252)   # #F8FAFC (Ultra Clean Light Canvas)
CARD_LIGHT = RGBColor(255, 255, 255)     # #FFFFFF (Crisp White Card)
BORDER_LIGHT = RGBColor(226, 232, 240)   # #E2E8F0 (Subtle Outline)
WHITE = RGBColor(255, 255, 255)          # #FFFFFF
TEXT_WHITE = WHITE

COFFEE_GOLD = RGBColor(217, 119, 6)      # #D97706 (Warm Amber Gold)
GOLD_LIGHT = RGBColor(254, 243, 199)     # #FEF3C7 (Warm Pill Fill)
AMBER_DARK = RGBColor(180, 83, 9)        # #B45309 (Pill Text)

TECH_BLUE = RGBColor(37, 99, 235)        # #2563EB (Accent Blue)
TECH_BLUE_LIGHT = RGBColor(239, 246, 255)# #EFF6FF

EMERALD = RGBColor(16, 185, 129)         # #10B981 (Success Green)
EMERALD_LIGHT = RGBColor(236, 253, 245)  # #ECFDF5

CORAL = RGBColor(239, 68, 68)            # #EF4444 (Danger / Problem Red)
CORAL_LIGHT = RGBColor(254, 242, 242)    # #FEF2F2

TEXT_NAVY = RGBColor(15, 23, 42)         # #0F172A (Heading Dark)
TEXT_MUTED = RGBColor(100, 116, 139)     # #64748B (Subtext Muted)
TEXT_WHITE = RGBColor(255, 255, 255)     # #FFFFFF

FONT_HEADING = "Segoe UI"
FONT_BODY = "Segoe UI"


# ------------------------------------------------------------------------------
# 2. KOMPONEN UI & HELPER TATA LETAK
# ------------------------------------------------------------------------------
def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def set_bg(slide, color=CANVAS_LIGHT):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header(slide, tag_text, title_text, subtitle_text="", dark_mode=False):
    """Header konsisten dengan kategori pill, title tebal, dan subtitle ringkas."""
    # Tag Pill
    tag = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.42), Inches(3.4), Inches(0.3)
    )
    tag.fill.solid()
    tag.fill.fore_color.rgb = CARD_DARK if dark_mode else GOLD_LIGHT
    tag.line.color.rgb = COFFEE_GOLD
    tag.line.width = Pt(1)
    tf_tag = tag.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
    p_tag = tf_tag.paragraphs[0]
    p_tag.alignment = PP_ALIGN.CENTER
    r_tag = p_tag.add_run()
    r_tag.text = tag_text.upper()
    r_tag.font.name = FONT_HEADING
    r_tag.font.size = Pt(8.5)
    r_tag.font.bold = True
    r_tag.font.color.rgb = COFFEE_GOLD if dark_mode else AMBER_DARK

    # Title & Subtitle
    tb = slide.shapes.add_textbox(Inches(0.78), Inches(0.78), Inches(11.8), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p_title = tf.paragraphs[0]
    r_title = p_title.add_run()
    r_title.text = title_text
    r_title.font.name = FONT_HEADING
    r_title.font.size = Pt(21)
    r_title.font.bold = True
    r_title.font.color.rgb = TEXT_WHITE if dark_mode else TEXT_NAVY

    if subtitle_text:
        p_sub = tf.add_paragraph()
        p_sub.space_before = Pt(3)
        r_sub = p_sub.add_run()
        r_sub.text = subtitle_text
        r_sub.font.name = FONT_BODY
        r_sub.font.size = Pt(10.5)
        r_sub.font.color.rgb = RGBColor(148, 163, 184) if dark_mode else TEXT_MUTED

def add_card(slide, left, top, width, height, bg_color=CARD_LIGHT, border_color=BORDER_LIGHT, border_width=1.0):
    """Membuat kartu modern dengan outline lembut."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(border_width)
    else:
        card.line.fill.background()
    return card

def add_browser_mockup(slide, image_path, left, top, width, height, url_text="https://crema-bi.streamlit.app"):
    """
    Menyulap tangkapan layar dashboard biasa menjadi mockup jendela browser modern ala Apple/macOS.
    Lengkap dengan tombol window dot (Merah/Kuning/Hijau) dan address bar.
    """
    if not os.path.exists(image_path):
        return None

    # Base Window Frame
    frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    frame.fill.solid()
    frame.fill.fore_color.rgb = CARD_LIGHT
    frame.line.color.rgb = RGBColor(203, 213, 225)
    frame.line.width = Pt(1.2)

    # Titlebar Top Strip
    titlebar_h = Inches(0.38)
    titlebar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, titlebar_h)
    titlebar.fill.solid()
    titlebar.fill.fore_color.rgb = RGBColor(241, 245, 249)
    titlebar.line.fill.background()

    # 3 Window Control Dots (macOS style)
    dots_colors = [RGBColor(239, 68, 68), RGBColor(245, 158, 11), RGBColor(16, 185, 129)]
    for i, col in enumerate(dots_colors):
        dot = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, left + Inches(0.14) + i * Inches(0.18), top + Inches(0.12), Inches(0.11), Inches(0.11)
        )
        dot.fill.solid()
        dot.fill.fore_color.rgb = col
        dot.line.fill.background()

    # Fake URL Pill
    url_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left + Inches(0.85), top + Inches(0.06), width - Inches(1.7), Inches(0.24)
    )
    url_box.fill.solid()
    url_box.fill.fore_color.rgb = WHITE
    url_box.line.color.rgb = RGBColor(226, 232, 240)
    url_box.line.width = Pt(0.8)
    tf_u = url_box.text_frame
    tf_u.word_wrap = True
    tf_u.margin_left = Inches(0.1)
    tf_u.margin_top = tf_u.margin_right = tf_u.margin_bottom = 0
    p_u = tf_u.paragraphs[0]
    p_u.alignment = PP_ALIGN.LEFT
    r_u = p_u.add_run()
    r_u.text = f"🔒  {url_text}"
    r_u.font.name = FONT_BODY
    r_u.font.size = Pt(8)
    r_u.font.color.rgb = TEXT_MUTED

    # Fit image inside the browser viewport below titlebar
    content_top = top + titlebar_h + Inches(0.04)
    content_h = height - titlebar_h - Inches(0.08)
    content_w = width - Inches(0.08)
    content_left = left + Inches(0.04)

    return add_fitted_image(slide, image_path, content_left, content_top, content_w, content_h, frame_border=False)

def add_fitted_image(slide, image_path, left, top, max_width, max_height, frame_border=True):
    """Menyematkan gambar beresolusi tinggi dengan rasio aspek asli (anti-penyok)."""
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

        if frame_border:
            bg_pad = Inches(0.05)
            frame = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, x - bg_pad, y - bg_pad, w + 2*bg_pad, h + 2*bg_pad
            )
            frame.fill.solid()
            frame.fill.fore_color.rgb = WHITE
            frame.line.color.rgb = BORDER_LIGHT
            frame.line.width = Pt(1)

        pic = slide.shapes.add_picture(image_path, x, y, width=w, height=h)
        return pic
    except Exception as e:
        print(f"Peringatan: Gagal memuat gambar {image_path}: {e}")
        return None


# ------------------------------------------------------------------------------
# 3. IMPLEMENTASI SLIDE BERKELAS EKSEKUTIF (15 SLIDE)
# ------------------------------------------------------------------------------

def build_slide_01_cover(prs):
    """Slide 1: Executive Dark Keynote Cover"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, color=CANVAS_DARK)

    # Left Hero Accent Bar
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.9), Inches(0.16), Inches(5.7))
    bar.fill.solid()
    bar.fill.fore_color.rgb = COFFEE_GOLD
    bar.line.fill.background()

    # Main Text Content
    tb = slide.shapes.add_textbox(Inches(1.2), Inches(0.85), Inches(7.6), Inches(5.8))
    tf = tb.text_frame
    tf.word_wrap = True

    # Pill
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "PROPOSAL SKRIPSI • PROGRAM STUDI SISTEM INFORMASI"
    r0.font.name = FONT_HEADING
    r0.font.size = Pt(9.5)
    r0.font.bold = True
    r0.font.color.rgb = COFFEE_GOLD

    # Big Title
    p1 = tf.add_paragraph()
    p1.space_before = Pt(14)
    r1 = p1.add_run()
    r1.text = "Perancangan Dashboard Kinerja Menu Berbasis Menu Engineering Matriks dan Market Basket Analysis di Crema Coffee"
    r1.font.name = FONT_HEADING
    r1.font.size = Pt(25)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_WHITE

    # Subtitle
    p2 = tf.add_paragraph()
    p2.space_before = Pt(12)
    r2 = p2.add_run()
    r2.text = "Solusi Sales Intelligence & Data Warehouse Menggunakan Metodologi Ralph Kimball, Star Schema, dan Algoritma Apriori"
    r2.font.name = FONT_BODY
    r2.font.size = Pt(12)
    r2.font.color.rgb = RGBColor(148, 163, 184)

    # Presenter & Academic Card
    p3 = tf.add_paragraph()
    p3.space_before = Pt(28)
    r3 = p3.add_run()
    r3.text = "Penulis:\n"
    r3.font.size = Pt(10)
    r3.font.color.rgb = COFFEE_GOLD
    
    r4 = p3.add_run()
    r4.text = "Leny Marshalina  |  NIM: 825230127\n\n"
    r4.font.size = Pt(13)
    r4.font.bold = True
    r4.font.color.rgb = TEXT_WHITE

    r5 = p3.add_run()
    r5.text = "Dosen Pembimbing:\n"
    r5.font.size = Pt(10)
    r5.font.color.rgb = COFFEE_GOLD

    r6 = p3.add_run()
    r6.text = "1. Assoc. Prof. Ir. Jap Tji Beng, MMSI., M.Psi., Ph.D., PE, M.ASCE, M.APA\n"
    r6.text += "2. Novario Jaya Perdana, S.Kom., M.T. (Ketua Program Studi SI)\n\n"
    r6.text += "Fakultas Teknologi Informasi • Universitas Tarumanagara • 2026"
    r6.font.size = Pt(10.5)
    r6.font.color.rgb = RGBColor(203, 213, 225)

    # Right Hero Metrics Panel
    panel_x = Inches(9.1)
    panel_w = Inches(3.4)
    add_card(slide, panel_x, Inches(0.9), panel_w, Inches(5.7), bg_color=CARD_DARK, border_color=CARD_DARK_BORDER)

    tb_p = slide.shapes.add_textbox(panel_x + Inches(0.25), Inches(1.15), panel_w - Inches(0.5), Inches(5.2))
    tf_p = tb_p.text_frame
    tf_p.word_wrap = True

    pp0 = tf_p.paragraphs[0]
    rr0 = pp0.add_run()
    rr0.text = "CAKUPAN DATA RIIL MITRA"
    rr0.font.bold = True
    rr0.font.size = Pt(10)
    rr0.font.color.rgb = COFFEE_GOLD

    stats = [
        ("1 Tahun Kalender", "23 Agu 2025 - 24 Agu 2026", TECH_BLUE),
        ("10.882 Baris", "Data Transaksi POS YouTap", EMERALD),
        ("7.933 Nota", "Struk Pesanan Pelanggan", COFFEE_GOLD),
        ("Rp 192.212.010", "Total Omzet Berhasil Direkonsiliasi", TEXT_WHITE),
        ("77 Varian Menu", "Katalog Produk Resmi", RGBColor(168, 85, 247))
    ]

    for val, lbl, col in stats:
        p_v = tf_p.add_paragraph()
        p_v.space_before = Pt(14)
        r_v = p_v.add_run()
        r_v.text = val
        r_v.font.bold = True
        r_v.font.size = Pt(15)
        r_v.font.color.rgb = col

        p_l = tf_p.add_paragraph()
        r_l = p_l.add_run()
        r_l.text = lbl
        r_l.font.size = Pt(9)
        r_l.font.color.rgb = RGBColor(148, 163, 184)


def build_slide_02_context(prs):
    """Slide 2: Konteks Bisnis Crema Coffee Gandaria"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 1 • Profil Mitra & Karakteristik Usaha",
        title_text="Karakteristik Operasional Crema Coffee Gandaria",
        subtitle_text="Kedai kopi independen di kawasan fasilitas olahraga terpadu dengan pola pesanan dinamis."
    )

    # 3 Stat / Context Cards di Kiri
    cards = [
        ("📍 Kawasan MAIIN Gandaria",
         "Terletak di fasilitas olahraga terpadu (lapangan basket & mini soccer). Pelanggan utama berasal dari komunitas pegiat olahraga dan pengunjung kawasan.",
         COFFEE_GOLD),
        ("⚡ Lonjakan Pesanan Mendadak (Rushing Hour)",
         "Pemesanan kasir melonjak drastis pasca-jeda pertandingan dan akhir pekan. Situasi antrean padat menuntut kecepatan transaksi yang sangat tinggi.",
         TECH_BLUE),
        ("☕ Asimetri Volume vs Margin Keuntungan",
         "Air mineral mencatatkan volume penjualan harian tertinggi untuk hidrasi pemain, sedangkan V60 Manual Brew menghasilkan margin tertinggi (hingga 60%). Menu reguler memiliki margin 30%-35%.",
         EMERALD)
    ]

    card_w = Inches(6.8)
    card_h = Inches(1.5)
    for i, (title, desc, col) in enumerate(cards):
        y_pos = Inches(1.85) + i * Inches(1.68)
        add_card(slide, Inches(0.8), y_pos, card_w, card_h)

        # Left Accent Strip
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), y_pos, Inches(0.12), card_h)
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(1.1), y_pos + Inches(0.15), card_w - Inches(0.4), card_h - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.bold = True
        r1.font.size = Pt(12)
        r1.font.color.rgb = TEXT_NAVY

        p2 = tf.add_paragraph()
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = TEXT_NAVY

    # Foto Menu di Kanan
    img_path = "extracted_media/image5.jpeg"
    add_fitted_image(slide, img_path, Inches(7.85), Inches(1.85), Inches(4.7), Inches(4.85))


def build_slide_03_problem(prs):
    """Slide 3: Tiga Masalah Kritis Pengelolaan Data"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 1 • Identifikasi Masalah",
        title_text="Tiga Masalah Kritis dalam Pengelolaan Data Penjualan",
        subtitle_text="Keterbatasan sistem Point of Sale (POS) YouTap yang menghambat pengambilan keputusan strategis."
    )

    problems = [
        ("KETERBATASAN SISTEM POS",
         "1 Bulan",
         "Riwayat Transaksi Terkunci",
         "• Data historis cloud YouTap hanya dapat diakses 1 bulan ke belakang.\n"
         "• Tidak tersedia akses basis data langsung maupun REST API.\n"
         "• Data jangka panjang rentan hilang jika tidak diarsipkan mandiri.",
         CORAL, CORAL_LIGHT),
        ("PENCATATAN KEUANGAN TERPISAH",
         "Excel Manual",
         "Tanpa Visibilitas Margin",
         "• POS YouTap tidak memperhitungkan HPP (COGS) dan margin laba bersih.\n"
         "• Pemilik harus memindahkan data omzet ke Microsoft Excel secara manual.\n"
         "• Berisiko tinggi terjadi human error dan memakan waktu operasional berharga.",
         COFFEE_GOLD, GOLD_LIGHT),
        ("ANOMALI DATA & INPUT KASIR",
         "15,2% Anomali",
         "Mendistorsi Analisis Menu",
         "• 1.650 baris data dicatat lewat tombol darurat kasir 'INPUT MANUAL'.\n"
         "• 648 baris data mengalami 'price mismatch' (harga satuan diisi total struk).\n"
         "• Perlu pembersihan data (ETL) agar matriks menu tidak salah sasaran.",
         TECH_BLUE, TECH_BLUE_LIGHT)
    ]

    card_w = Inches(3.75)
    card_h = Inches(4.8)
    for i, (tag, stat, title, desc, acc_col, bg_pill) in enumerate(problems):
        x_pos = Inches(0.8) + i * Inches(4.0)
        add_card(slide, x_pos, Inches(1.85), card_w, card_h)

        # Top Tag Box
        tag_box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x_pos, Inches(1.85), card_w, Inches(0.45))
        tag_box.fill.solid()
        tag_box.fill.fore_color.rgb = bg_pill
        tag_box.line.fill.background()
        tf_t = tag_box.text_frame
        p_t = tf_t.paragraphs[0]
        p_t.alignment = PP_ALIGN.CENTER
        r_t = p_t.add_run()
        r_t.text = tag
        r_t.font.bold = True
        r_t.font.size = Pt(8.5)
        r_t.font.color.rgb = acc_col

        tb = slide.shapes.add_textbox(x_pos + Inches(0.2), Inches(2.4), card_w - Inches(0.4), card_h - Inches(0.65))
        tf = tb.text_frame
        tf.word_wrap = True

        p_s = tf.paragraphs[0]
        r_s = p_s.add_run()
        r_s.text = stat
        r_s.font.bold = True
        r_s.font.size = Pt(20)
        r_s.font.color.rgb = acc_col

        p_h = tf.add_paragraph()
        p_h.space_before = Pt(3)
        r_h = p_h.add_run()
        r_h.text = title
        r_h.font.bold = True
        r_h.font.size = Pt(12)
        r_h.font.color.rgb = TEXT_NAVY

        p_d = tf.add_paragraph()
        p_d.space_before = Pt(12)
        r_d = p_d.add_run()
        r_d.text = desc
        r_d.font.size = Pt(9.5)
        r_d.font.color.rgb = TEXT_NAVY


def build_slide_04_objectives(prs):
    """Slide 4: Solusi, Tujuan & Manfaat Penelitian"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 1 • Rumusan, Tujuan & Manfaat",
        title_text="Solusi Penelitian: Business Intelligence & Data Warehouse",
        subtitle_text="Membangun ekosistem analitik terpadu untuk mengubah data transaksi pasif menjadi wawasan bisnis aktif."
    )

    # Left Hero: Rumusan Masalah (Dark Card)
    left_w = Inches(4.5)
    left_h = Inches(4.85)
    add_card(slide, Inches(0.8), Inches(1.85), left_w, left_h, bg_color=CANVAS_DARK, border_color=CARD_DARK_BORDER)

    tb_l = slide.shapes.add_textbox(Inches(1.05), Inches(2.05), left_w - Inches(0.5), left_h - Inches(0.4))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True

    p0 = tf_l.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "RUMUSAN MASALAH UTAMA"
    r0.font.bold = True
    r0.font.size = Pt(9.5)
    r0.font.color.rgb = COFFEE_GOLD

    p1 = tf_l.add_paragraph()
    p1.space_before = Pt(12)
    r1 = p1.add_run()
    r1.text = "Bagaimana merancang dan mengimplementasikan sistem dashboard Business Intelligence interaktif berbasis data warehouse untuk memantau performa penjualan, mengevaluasi portofolio menu, dan menemukan kombinasi produk di Crema Coffee?"
    r1.font.size = Pt(12)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_WHITE

    p2 = tf_l.add_paragraph()
    p2.space_before = Pt(18)
    r2 = p2.add_run()
    r2.text = "Manfaat Strategis untuk Mitra:\n"
    r2.font.bold = True
    r2.font.size = Pt(10)
    r2.font.color.rgb = COFFEE_GOLD

    r3 = p2.add_run()
    r3.text = "• Menggantikan pencatatan Excel manual yang rentan salah hitung.\n"
    r3.text += "• Mengetahui margin keuntungan riil dan HPP setiap cangkir kopi.\n"
    r3.text += "• Panduan berbasis data untuk merumuskan paket bundling dan penyesuaian harga menu."
    r3.font.size = Pt(9.5)
    r3.font.color.rgb = RGBColor(203, 213, 225)

    # Right: 3 Solution Goals Cards
    right_x = Inches(5.55)
    right_w = Inches(7.0)
    goals = [
        ("01", "Pembangunan Data Warehouse (Star Schema)",
         "Merancang arsitektur 3-layer (Raw, Staging, Warehouse) dengan Star Schema Ralph Kimball pada basis data PostgreSQL untuk menjamin integritas 10.882 baris transaksi historis.",
         TECH_BLUE),
        ("02", "Penerapan Logika Analitik Lanjutan (MEM & Apriori)",
         "Mengintegrasikan Menu Engineering Matrix (Kasavana & Smith) untuk evaluasi 4 kuadran menu, serta algoritma Apriori untuk menemukan aturan asosiasi belanja produk.",
         COFFEE_GOLD),
        ("03", "Pengembangan Dashboard Web Interaktif (Streamlit)",
         "Membangun antarmuka dashboard multi-page interaktif berbasis Python & Streamlit yang menyajikan 5 KPI utama, visualisasi tren penjualan, dan filter dinamis.",
         EMERALD)
    ]

    card_h = Inches(1.5)
    for i, (num, title, desc, col) in enumerate(goals):
        y_pos = Inches(1.85) + i * Inches(1.68)
        add_card(slide, right_x, y_pos, right_w, card_h)

        # Accent Box
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, right_x + Inches(0.18), y_pos + Inches(0.2), Inches(0.55), Inches(1.1))
        box.fill.solid()
        box.fill.fore_color.rgb = col
        box.line.fill.background()
        tf_b = box.text_frame
        p_b = tf_b.paragraphs[0]
        p_b.alignment = PP_ALIGN.CENTER
        r_b = p_b.add_run()
        r_b.text = num
        r_b.font.bold = True
        r_b.font.size = Pt(13)
        r_b.font.color.rgb = WHITE

        tb = slide.shapes.add_textbox(right_x + Inches(0.9), y_pos + Inches(0.15), right_w - Inches(1.1), card_h - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p_t = tf.paragraphs[0]
        r_t = p_t.add_run()
        r_t.text = title
        r_t.font.bold = True
        r_t.font.size = Pt(12)
        r_t.font.color.rgb = TEXT_NAVY

        p_d = tf.add_paragraph()
        p_d.space_before = Pt(3)
        r_d = p_d.add_run()
        r_d.text = desc
        r_d.font.size = Pt(9.5)
        r_d.font.color.rgb = TEXT_NAVY


def build_slide_05_methodology(prs):
    """Slide 5: Metodologi Prototyping (Pressman & Maxim)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 2 & 3 • Metodologi Penelitian",
        title_text="Metodologi Pengembangan Sistem: Model Prototyping",
        subtitle_text="Penerapan 5 tahapan iteratif menurut Pressman & Maxim (2020) yang adaptif terhadap umpan balik mitra."
    )

    # 5 Horizontal Process Steps di Atas
    step_w = Inches(2.22)
    step_h = Inches(1.15)
    steps = [
        ("01", "Communication", "Wawancara pemilik usaha & observasi ekspor POS."),
        ("02", "Quick Plan", "Penetapan data 1 tahun, stack Python & PostgreSQL."),
        ("03", "Quick Design", "Desain Star Schema, formula MEM, & mockup UI."),
        ("04", "Construction", "Pembuatan pipeline ETL, DWH, & dashboard web."),
        ("05", "Deployment", "Pengujian Black Box & evaluasi mandiri oleh owner.")
    ]

    for i, (num, name, desc) in enumerate(steps):
        x_pos = Inches(0.8) + i * Inches(2.4)
        add_card(slide, x_pos, Inches(1.85), step_w, step_h)

        # Number header
        hbar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x_pos, Inches(1.85), step_w, Inches(0.3))
        hbar.fill.solid()
        hbar.fill.fore_color.rgb = COFFEE_GOLD if i in (0, 4) else TECH_BLUE
        hbar.line.fill.background()
        tf_h = hbar.text_frame
        p_h = tf_h.paragraphs[0]
        p_h.alignment = PP_ALIGN.CENTER
        r_h = p_h.add_run()
        r_h.text = f"FASE {num}"
        r_h.font.bold = True
        r_h.font.size = Pt(8.5)
        r_h.font.color.rgb = WHITE

        tb = slide.shapes.add_textbox(x_pos + Inches(0.08), Inches(2.18), step_w - Inches(0.16), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = name
        r1.font.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = TEXT_NAVY

        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(7.8)
        r2.font.color.rgb = TEXT_MUTED

    # Flowchart Prototyping di Bawah
    img_path = "c:\\SKRIPSI\\crema\\flowchart_pengumpulan_data_dan_prototyping.png"
    if not os.path.exists(img_path):
        img_path = "extracted_media/image4.png"
    add_fitted_image(slide, img_path, Inches(0.8), Inches(3.2), Inches(11.733), Inches(3.9))


def build_slide_06_system_flowchart(prs):
    """Slide 6: Flowchart Keseluruhan Sistem"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Arsitektur Sistem",
        title_text="Flowchart Keseluruhan Sistem (Swimlane User vs Sistem)",
        subtitle_text="Alur kerja terintegrasi dari file ekspor YouTap hingga visualisasi insight pada antarmuka web."
    )

    # Diagram Swimlane di Kiri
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
    r0.font.color.rgb = TEXT_NAVY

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
        r_b.font.color.rgb = TEXT_NAVY


def build_slide_07_etl(prs):
    """Slide 7: Pipeline ETL (Extract, Transform, Load)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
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
        border_c = EMERALD if i == 3 else BORDER_LIGHT
        add_card(slide, Inches(7.8), y_pos, card_w, card_h, border_color=border_c)

        tb = slide.shapes.add_textbox(Inches(7.95), y_pos + Inches(0.1), card_w - Inches(0.3), card_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title
        r1.font.bold = True
        r1.font.size = Pt(10.5)
        r1.font.color.rgb = EMERALD if i == 3 else TEXT_NAVY

        p2 = tf.add_paragraph()
        p2.space_before = Pt(2)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = TEXT_NAVY


def build_slide_08_star_schema(prs):
    """Slide 8: Pemodelan Data Warehouse Star Schema"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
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
    r0.font.color.rgb = TEXT_NAVY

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
        r_d.font.color.rgb = TEXT_NAVY


def build_slide_09_menu_engineering(prs):
    """Slide 9: Menu Engineering Matrix (Kasavana & Smith) - Custom Visual 2x2 Matrix"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Logika Analitik Bisnis",
        title_text="Menu Engineering Matrix (Kasavana & Smith, 1982)",
        subtitle_text="Evaluasi portofolio menu berdasarkan dua sumbu: Volume Penjualan (Popularitas) vs Margin Laba (Profitabilitas)."
    )

    quadrants = [
        ("⭐ STARS (Bintang)",
         "Tinggi Popularitas • Tinggi Margin Laba",
         "• Karakteristik: Menu primadona yang sangat diminati dan menghasilkan laba besar bagi kafe.\n"
         "• Strategi Bisnis: Pertahankan standar kualitas resep, konsistensi bahan baku, dan visibilitas di papan menu utama.",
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
        r1.font.color.rgb = TEXT_NAVY


def build_slide_10_market_basket(prs):
    """Slide 10: Market Basket Analysis (Algoritma Apriori)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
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
        hbar.fill.fore_color.rgb = TEXT_NAVY if i != 2 else COFFEE_GOLD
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
        r1.font.color.rgb = TEXT_NAVY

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
    """Slide 11: Rancangan Antarmuka Dashboard (Overview & Menu) dengan Browser Mockup"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Rancangan Antarmuka Dashboard",
        title_text="Implementasi Halaman Overview & Menu Performance",
        subtitle_text="Antarmuka interaktif Streamlit yang menyajikan metrik makro bisnis dan pemetaan 4 kuadran menu."
    )

    card_w = Inches(5.7)
    card_h = Inches(3.6)

    # Browser Mockup 1 (Overview)
    add_browser_mockup(
        slide, "extracted_media/image18.png", Inches(0.8), Inches(1.85), card_w, card_h,
        url_text="https://crema-bi.streamlit.app/overview"
    )

    # Browser Mockup 2 (Menu Performance)
    add_browser_mockup(
        slide, "extracted_media/image19.png", Inches(6.8), Inches(1.85), card_w, card_h,
        url_text="https://crema-bi.streamlit.app/menu-performance"
    )

    # Keterangan di Bawah Gambar 1
    add_card(slide, Inches(0.8), Inches(5.6), card_w, Inches(1.3))
    tb1 = slide.shapes.add_textbox(Inches(0.95), Inches(5.65), card_w - Inches(0.3), Inches(1.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Halaman Overview (Pusat Kendali Finansial Bisnis):"
    r1.font.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = TEXT_NAVY
    p1_desc = tf1.add_paragraph()
    r1_d = p1_desc.add_run()
    r1_d.text = "• 5 Kartu KPI Utama: Revenue, Orders, AOV, Basket Size, & Profit Bersih.\n"
    r1_d.text += "• Tren Pendapatan Bulanan, Perbandingan Hari Kerja vs Akhir Pekan, & Heatmap Jam Sibuk."
    r1_d.font.size = Pt(8.5)
    r1_d.font.color.rgb = TEXT_NAVY

    # Keterangan di Bawah Gambar 2
    add_card(slide, Inches(6.8), Inches(5.6), card_w, Inches(1.3))
    tb2 = slide.shapes.add_textbox(Inches(6.95), Inches(5.65), card_w - Inches(0.3), Inches(1.2))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    r2 = p2.add_run()
    r2.text = "Halaman Menu Performance (Analisis Portofolio Produk):"
    r2.font.bold = True
    r2.font.size = Pt(10)
    r2.font.color.rgb = TEXT_NAVY
    p2_desc = tf2.add_paragraph()
    r2_d = p2_desc.add_run()
    r2_d.text = "• Visualisasi Kuadran Menu Engineering Matrix (Stars, Plowhorses, Puzzles, Dogs).\n"
    r2_d.text += "• Analisis Pareto 80/20 Kontribusi Omzet & Peringkat Menu Slow Moving."
    r2_d.font.size = Pt(8.5)
    r2_d.font.color.rgb = TEXT_NAVY


def build_slide_12_ui_mba(prs):
    """Slide 12: Rancangan Antarmuka Dashboard (MBA & Data Management) dengan Browser Mockup"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(
        slide,
        tag_text="Bab 2 • Rancangan Antarmuka Dashboard",
        title_text="Implementasi Halaman Market Basket & Data Management",
        subtitle_text="Antarmuka rekomendasi otomatis bundling menu dan fasilitas tata kelola data transaksi kasir."
    )

    card_w = Inches(5.7)
    card_h = Inches(3.6)

    # Browser Mockup 1 (Market Basket)
    add_browser_mockup(
        slide, "extracted_media/image20.png", Inches(0.8), Inches(1.85), card_w, card_h,
        url_text="https://crema-bi.streamlit.app/market-basket-analysis"
    )

    # Browser Mockup 2 (Data Management)
    add_browser_mockup(
        slide, "extracted_media/image21.png", Inches(6.8), Inches(1.85), card_w, card_h,
        url_text="https://crema-bi.streamlit.app/data-management"
    )

    # Keterangan di Bawah Gambar 1
    add_card(slide, Inches(0.8), Inches(5.6), card_w, Inches(1.3))
    tb1 = slide.shapes.add_textbox(Inches(0.95), Inches(5.65), card_w - Inches(0.3), Inches(1.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Halaman Market Basket Analysis (Rekomendasi Bundling):"
    r1.font.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = TEXT_NAVY
    p1_desc = tf1.add_paragraph()
    r1_d = p1_desc.add_run()
    r1_d.text = "• Visualisasi jaringan aturan asosiasi antar-produk (Apriori Rule Graph).\n"
    r1_d.text += "• Kartu rekomendasi otomatis kombinasi menu untuk paket promo bundling kasir."
    r1_d.font.size = Pt(8.5)
    r1_d.font.color.rgb = TEXT_NAVY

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
    r2.font.color.rgb = TEXT_NAVY
    p2_desc = tf2.add_paragraph()
    r2_d = p2_desc.add_run()
    r2_d.text = "• Fasilitas pengunggahan berkas transaksi baru (.xlsx) dengan validasi skema otomatis.\n"
    r2_d.text += "• Audit jejak rekonsiliasi kasir (price mismatch & input manual non-katalog)."
    r2_d.font.size = Pt(8.5)
    r2_d.font.color.rgb = TEXT_NAVY


def build_slide_13_gantt(prs):
    """Slide 13: Tata Laksana & Rencana Waktu Pengembangan"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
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
    r0.font.color.rgb = TEXT_NAVY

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
        r_d.font.color.rgb = TEXT_NAVY


def build_slide_14_testing_plan(prs):
    """Slide 14: Rencana Pengujian Sistem (Testing Plan)"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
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
        hbar.fill.fore_color.rgb = TEXT_NAVY if i == 0 else COFFEE_GOLD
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
        r1.font.color.rgb = TEXT_NAVY

        p2 = tf.add_paragraph()
        p2.space_before = Pt(14)
        r2 = p2.add_run()
        r2.text = "Cakupan Pengujian:"
        r2.font.bold = True
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = TEXT_NAVY

        for pt in points:
            p_pt = tf.add_paragraph()
            p_pt.space_before = Pt(4)
            r_pt = p_pt.add_run()
            r_pt.text = f"• {pt}"
            r_pt.font.size = Pt(9)
            r_pt.font.color.rgb = TEXT_MUTED


def build_slide_15_closing(prs):
    """Slide 15: Executive Dark Closing & Q&A"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, color=CANVAS_DARK)

    # Left Hero Accent Bar
    bar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.5), Inches(0.16), Inches(4.2))
    bar.fill.solid()
    bar.fill.fore_color.rgb = COFFEE_GOLD
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(1.2), Inches(1.45), Inches(11.2), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "KESIMPULAN PROPOSAL SKRIPSI"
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
    r1.font.color.rgb = TEXT_WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(14)
    r2 = p2.add_run()
    r2.text = "Sistem Dashboard Business Intelligence ini dirancang untuk mengatasi keterbatasan sistem kasir YouTap di Crema Coffee Gandaria, mengubah data transaksi yang selama ini terisolasi menjadi panduan analitik yang presisi, dan memberikan kontribusi nyata bagi perkembangan UMKM sektor Food and Beverage."
    r2.font.name = FONT_BODY
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = RGBColor(203, 213, 225)

    p3 = tf.add_paragraph()
    p3.space_before = Pt(28)
    r3 = p3.add_run()
    r3.text = "SESI TANYA JAWAB (Q & A)\n"
    r3.font.bold = True
    r3.font.size = Pt(14)
    r3.font.color.rgb = COFFEE_GOLD

    r4 = p3.add_run()
    r4.text = "Leny Marshalina (NIM: 825230127) • Program Studi Sistem Informasi • Universitas Tarumanagara"
    r4.font.size = Pt(11)
    r4.font.color.rgb = RGBColor(226, 232, 240)


# ------------------------------------------------------------------------------
# 4. MAIN EXECUTOR
# ------------------------------------------------------------------------------
def main():
    print("Membuat presentasi proposal skripsi kelas eksekutif (Executive Tier)...")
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

    # 1. Simpan ke nama Advanced (tidak akan konflik walau file lama sedang dibuka di PowerPoint)
    output_advanced_local = r"c:\SKRIPSI\crema\Proposal_Skripsi_Leny_Marshalina_Advanced.pptx"
    prs.save(output_advanced_local)
    print(f"File presentasi Advanced berhasil disimpan di: {output_advanced_local}")

    dest_dir = r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI"
    if os.path.exists(dest_dir):
        output_advanced_onedrive = os.path.join(dest_dir, "Proposal_Skripsi_Leny_Marshalina_Advanced.pptx")
        prs.save(output_advanced_onedrive)
        print(f"File presentasi Advanced berhasil disalin ke OneDrive: {output_advanced_onedrive}")

    # 2. Coba simpan juga ke nama default jika tidak sedang dibuka
    try:
        output_local = r"c:\SKRIPSI\crema\Proposal_Skripsi_Leny_Marshalina.pptx"
        prs.save(output_local)
        print(f"File presentasi default berhasil diperbarui di: {output_local}")
        if os.path.exists(dest_dir):
            output_dest = os.path.join(dest_dir, "Proposal_Skripsi_Leny_Marshalina.pptx")
            prs.save(output_dest)
            print(f"File presentasi default berhasil diperbarui di OneDrive: {output_dest}")
    except PermissionError:
        print("Catatan: File default 'Proposal_Skripsi_Leny_Marshalina.pptx' sedang dibuka di PowerPoint, silakan gunakan 'Proposal_Skripsi_Leny_Marshalina_Advanced.pptx'.")

if __name__ == "__main__":
    main()
