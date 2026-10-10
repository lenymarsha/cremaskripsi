import os
import shutil
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def build_presentation():
    template_path = r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx'
    prs = Presentation(template_path)
    
    # -------------------------------------------------------------
    # Brand Theme & Visual Hierarchy (UNTAR Red & Modern Clean Corporate)
    # -------------------------------------------------------------
    COLOR_UNTAR_RED   = RGBColor(158, 27, 50)      # #9E1B32 UNTAR Maroon Primary
    COLOR_ACCENT_RED  = RGBColor(185, 28, 28)      # #B91C1C Accent Red
    COLOR_DARK_SLATE  = RGBColor(15, 23, 42)       # #0F172A Dark Slate Header
    COLOR_TEXT_MAIN   = RGBColor(51, 65, 85)       # #334155 Clear Dark Body Text
    COLOR_TEXT_MUTED  = RGBColor(100, 116, 139)    # #64748B Secondary Slate Text
    COLOR_BG_CARD     = RGBColor(255, 255, 255)    # #FFFFFF Pure Clean White Card
    COLOR_CARD_BORDER = RGBColor(226, 232, 240)    # #E2E8F0 Subtle Crisp Border
    COLOR_CARD_HEADER = RGBColor(248, 250, 252)    # #F8FAFC Header Bar Fill
    COLOR_WHITE       = RGBColor(255, 255, 255)
    
    FONT_NAME = "Segoe UI"
    curve_img_path = 'template_assets/slide_2_img_3.png'
    media_dir = 'thesis_media'
    
    # -------------------------------------------------------------
    # SLIDE 1: Cover (Update existing Slide 1 from template)
    # -------------------------------------------------------------
    s1 = prs.slides[0]
    for shape in s1.shapes:
        if shape.has_text_frame:
            txt = shape.text_frame.text
            if "JUDUL SKRIPSI" in txt:
                shape.text_frame.text = ""
                p1 = shape.text_frame.paragraphs[0]
                p1.text = "PERANCANGAN DASHBOARD KINERJA MENU BERBASIS REKAYASA MENU DAN ANALISIS KERANJANG BELANJA"
                p1.font.name = FONT_NAME
                p1.font.size = Pt(23)
                p1.font.bold = True
                p1.font.color.rgb = COLOR_WHITE
                p1.alignment = PP_ALIGN.LEFT
                
                p2 = shape.text_frame.add_paragraph()
                p2.text = "825230127 - LENY MARSHALINA"
                p2.font.name = FONT_NAME
                p2.font.size = Pt(21)
                p2.font.bold = True
                p2.font.color.rgb = COLOR_WHITE
                p2.alignment = PP_ALIGN.LEFT
                p2.space_before = Pt(8)
                
            elif "PEMBIMBING" in txt:
                shape.text_frame.text = ""
                p1 = shape.text_frame.paragraphs[0]
                p1.text = "PEMBIMBING UTAMA: Ir. Jap Tji Beng, M.M.S.I., Ph.D."
                p1.font.name = FONT_NAME
                p1.font.size = Pt(17)
                p1.font.bold = True
                p1.font.color.rgb = COLOR_WHITE
                p1.alignment = PP_ALIGN.LEFT
                
                p2 = shape.text_frame.add_paragraph()
                p2.text = "PEMBIMBING PENDAMPING: Novario Jaya Perdana, S.Kom., M.T.I."
                p2.font.name = FONT_NAME
                p2.font.size = Pt(17)
                p2.font.bold = True
                p2.font.color.rgb = COLOR_WHITE
                p2.alignment = PP_ALIGN.LEFT
                p2.space_before = Pt(6)
                
            elif "PROGRAM STUDI" in txt:
                shape.text_frame.text = ""
                p1 = shape.text_frame.paragraphs[0]
                p1.text = "PROGRAM STUDI SISTEM INFORMASI | FAKULTAS TEKNOLOGI INFORMASI"
                p1.font.name = FONT_NAME
                p1.font.size = Pt(13)
                p1.font.bold = True
                p1.font.color.rgb = COLOR_WHITE
                
                p2 = shape.text_frame.add_paragraph()
                p2.text = "UNIVERSITAS TARUMANAGARA - JAKARTA"
                p2.font.name = FONT_NAME
                p2.font.size = Pt(13)
                p2.font.color.rgb = COLOR_WHITE
                
                p3 = shape.text_frame.add_paragraph()
                p3.text = "SIDANG PROPOSAL SKRIPSI"
                p3.font.name = FONT_NAME
                p3.font.size = Pt(12)
                p3.font.bold = True
                p3.font.color.rgb = COLOR_WHITE

    # Remove the 3 template slides (indices 1, 2, 3)
    content_layout = prs.slides[1].slide_layout
    for _ in range(3):
        rId = prs.slides._sldIdLst[1].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[1]

    # Helper function to add a standard content slide
    def add_content_slide(title_text):
        slide = prs.slides.add_slide(content_layout)
        if os.path.exists(curve_img_path):
            slide.shapes.add_picture(curve_img_path, Inches(5.69), Inches(-5.47), Inches(11.73), Inches(11.73))
        
        title_shape = slide.shapes.title
        title_shape.text = title_text
        title_shape.left = Inches(0.92)
        title_shape.top = Inches(0.40)
        title_shape.width = Inches(11.5)
        title_shape.height = Inches(0.75)
        for p in title_shape.text_frame.paragraphs:
            p.font.name = FONT_NAME
            p.font.size = Pt(22)
            p.font.bold = True
            p.font.color.rgb = COLOR_UNTAR_RED
            p.alignment = PP_ALIGN.LEFT
            
        # Hide default content placeholder
        for sh in slide.shapes:
            if sh != title_shape and sh.is_placeholder and sh.placeholder_format.idx == 1:
                sh.left = Inches(0)
                sh.top = Inches(0)
                sh.width = Inches(0)
                sh.height = Inches(0)
        return slide

    # Helper function to create clean card boxes
    def add_card(slide, left, top, width, height, title=None, bg_color=COLOR_BG_CARD, border_color=COLOR_CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.2)
        else:
            card.line.fill.background()
            
        tf = card.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = Inches(0.20)
        tf.margin_right = Inches(0.20)
        tf.margin_top = Inches(0.16)
        tf.margin_bottom = Inches(0.16)
        
        if title:
            p = tf.paragraphs[0]
            p.text = title
            p.font.name = FONT_NAME
            p.font.size = Pt(12)
            p.font.bold = True
            p.font.color.rgb = COLOR_UNTAR_RED
            p.alignment = PP_ALIGN.LEFT
        else:
            tf.paragraphs[0].alignment = PP_ALIGN.LEFT
        return card

    # Helper to create an image container box with top header
    def add_image_card(slide, left, top, width, height, title_text, img_rel_path):
        header_h = Inches(0.42)
        header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, header_h)
        header.fill.solid()
        header.fill.fore_color.rgb = COLOR_CARD_HEADER
        header.line.color.rgb = COLOR_CARD_BORDER
        header.line.width = Pt(1.0)
        tf_h = header.text_frame
        tf_h.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf_h.margin_left = Inches(0.15)
        p_h = tf_h.paragraphs[0]
        p_h.text = title_text
        p_h.font.name = FONT_NAME
        p_h.font.size = Pt(11)
        p_h.font.bold = True
        p_h.font.color.rgb = COLOR_UNTAR_RED
        
        body_top = top + header_h
        body_h = height - header_h
        body = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, body_top, width, body_h)
        body.fill.solid()
        body.fill.fore_color.rgb = COLOR_WHITE
        body.line.color.rgb = COLOR_CARD_BORDER
        body.line.width = Pt(1.0)
        
        if img_rel_path and os.path.exists(img_rel_path):
            pad_x = Inches(0.12)
            pad_y = Inches(0.12)
            max_w = width - (pad_x * 2)
            max_h = body_h - (pad_y * 2)
            slide.shapes.add_picture(img_rel_path, left + pad_x, body_top + pad_y, max_w, max_h)

    # Helper to add bold lead-in bullet point
    def add_bullet(tf, bold_prefix, text, size=11, space_before=4, is_first=False):
        if is_first and len(tf.paragraphs) == 1 and tf.paragraphs[0].text == "":
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_before = Pt(space_before)
        p.alignment = PP_ALIGN.LEFT
        
        if bold_prefix:
            r1 = p.add_run()
            r1.text = bold_prefix + " "
            r1.font.name = FONT_NAME
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = COLOR_DARK_SLATE
        
        r2 = p.add_run()
        r2.text = text
        r2.font.name = FONT_NAME
        r2.font.size = Pt(size)
        r2.font.bold = False
        r2.font.color.rgb = COLOR_TEXT_MAIN
        return p

    # Helper to create a KPI stat callout box
    def add_stat_box(slide, left, top, width, height, stat_value, stat_label, subtext=None):
        card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_BG_CARD
        card.line.color.rgb = COLOR_CARD_BORDER
        card.line.width = Pt(1.2)
        
        tf = card.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.15)
        tf.margin_right = Inches(0.15)
        tf.margin_top = Inches(0.10)
        tf.margin_bottom = Inches(0.10)
        
        p1 = tf.paragraphs[0]
        p1.text = stat_value
        p1.font.name = FONT_NAME
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_UNTAR_RED
        p1.alignment = PP_ALIGN.CENTER
        
        p2 = tf.add_paragraph()
        p2.text = stat_label
        p2.font.name = FONT_NAME
        p2.font.size = Pt(10)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_DARK_SLATE
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(2)
        
        if subtext:
            p3 = tf.add_paragraph()
            p3.text = subtext
            p3.font.name = FONT_NAME
            p3.font.size = Pt(9)
            p3.font.color.rgb = COLOR_TEXT_MUTED
            p3.alignment = PP_ALIGN.CENTER
            p3.space_before = Pt(1)

    # =============================================================
    # SLIDE 2: Latar Belakang Masalah (Kondisi Nyata di Crema Coffee)
    # =============================================================
    s2 = add_content_slide("Latar Belakang: Situasi di Crema Coffee Gandaria")
    points_s2 = [
        ("01", "Persaingan Kedai Kopi Makin Ketat", "Di tengah banyaknya kedai kopi, Crema Coffee butuh strategi bisnis berbasis data transaksi nyata, bukan sekadar perkiraan atau kebiasaan lama."),
        ("02", "Pola Kunjungan Naik-Turun (Event-Driven)", "Berlokasi di kawasan olahraga MAIIN Gandaria, kasir sangat ramai saat jam sewa lapangan basket & mini soccer selesai (13:00–15:00 & 19:00–21:00) serta akhir pekan, tapi sepi di hari kerja."),
        ("03", "Target Penjualan Belum Tercapai", "Rata-rata transaksi kasir masih di bawah 600 nota per bulan (target: 750–1.000 nota), dan omzet bulanan belum stabil mencapai target minimum Rp25–30 juta."),
        ("04", "Paket Promosi Masih Dibuat Pakai Feeling", "Penentuan promo bundling selama ini hanya berdasarkan tebakan kasir, belum pernah dianalisis menggunakan data keranjang belanja pelanggan."),
        ("05", "Solusi yang Diajukan", "Membangun dashboard Business Intelligence yang membersihkan data kasir otomatis dan menggabungkan Menu Engineering serta Market Basket Analysis.")
    ]
    top_pos = 1.30
    for num, head, desc in points_s2:
        card = add_card(s2, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(0.96))
        tf = card.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        
        r_num = p.add_run()
        r_num.text = f"[ {num} ] "
        r_num.font.name = FONT_NAME
        r_num.font.size = Pt(11)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_UNTAR_RED
        
        r_h = p.add_run()
        r_h.text = head + " :  "
        r_h.font.name = FONT_NAME
        r_h.font.size = Pt(11.5)
        r_h.font.bold = True
        r_h.font.color.rgb = COLOR_DARK_SLATE
        
        r_d = p.add_run()
        r_d.text = desc
        r_d.font.name = FONT_NAME
        r_d.font.size = Pt(11)
        r_d.font.color.rgb = COLOR_TEXT_MAIN
        top_pos += 1.05

    # =============================================================
    # SLIDE 3: Kondisi Operasional & Keterbatasan Kasir POS YouTap
    # =============================================================
    s3 = add_content_slide("Kondisi Operasional & Keterbatasan Kasir POS YouTap")
    c3_l = add_card(s3, Inches(0.92), Inches(1.30), Inches(5.6), Inches(5.2), title="Kondisi Operasional Kasir Saat Ini")
    tf3_l = c3_l.text_frame
    add_bullet(tf3_l, "Aplikasi Kasir:", "Menggunakan POS YouTap pada tablet Android di meja kasir.", size=11, space_before=6)
    add_bullet(tf3_l, "Pencatatan Stok Manual:", "Pengecekan bahan baku (kopi, susu, sirup) masih dicek manual dan dilaporkan via grup WhatsApp karena fitur stok POS tidak dipakai.", size=11, space_before=5)
    add_bullet(tf3_l, "Rekap Penjualan di Excel:", "Setiap akhir bulan, laporan omzet disalin manual ke spreadsheet Microsoft Excel untuk menghitung laba.", size=11, space_before=5)
    add_bullet(tf3_l, "Promosi Tanpa Data:", "Paket bundling dibuat hanya berdasarkan intuisi kasir tanpa tahu kombinasi mana yang sering dibeli bersamaan.", size=11, space_before=5)
    add_bullet(tf3_l, "Target Basket Size:", "Manajemen ingin 1 nota berisi 3 item agar makanan ikut laku, tetapi realitanya belum tercapai.", size=11, space_before=5)

    c3_r = add_card(s3, Inches(6.82), Inches(1.30), Inches(5.6), Inches(5.2), title="Kendala Teknis Sistem POS YouTap")
    tf3_r = c3_r.text_frame
    add_bullet(tf3_r, "Database Terkunci (Vendor Lock-in):", "Tidak ada akses langsung ke database atau API YouTap; data hanya bisa diunduh manual berkala (format Excel/CSV).", size=11, space_before=6)
    add_bullet(tf3_r, "Riwayat Data Terbatas:", "Aplikasi kasir hanya menyimpan riwayat transaksi 1 bulan terakhir; data transaksi lama harus diminta terpisah.", size=11, space_before=5)
    add_bullet(tf3_r, "Laporan Terlalu Sederhana:", "Fitur bawaan POS hanya menampilkan jumlah menu terlaris (best seller), tanpa menghitung biaya modal (HPP) dan margin laba.", size=11, space_before=5)
    add_bullet(tf3_r, "Tanpa Relasi Antar Menu:", "POS tidak bisa menunjukkan menu apa yang sering dibeli bersamaan oleh pelanggan dalam satu struk belanja.", size=11, space_before=5)
    add_bullet(tf3_r, "Dampak Bagi Manajemen:", "Pemilik kesulitan menentukan menu mana yang harus dipertahankan, diubah harganya, atau digabungkan dalam promo.", size=11, space_before=5)

    # =============================================================
    # SLIDE 4: Temuan Riil dari Dataset Transaksi Kasir 1 Tahun
    # =============================================================
    s4 = add_content_slide("Temuan Riil dari Dataset Transaksi Kasir 1 Tahun")
    # 4 Stat Callout Cards
    add_stat_box(s4, Inches(0.92), Inches(1.30), Inches(2.7), Inches(1.15), "7.933", "TOTAL NOTA TRANSAKSI", "Order ID Unik Pelanggan")
    add_stat_box(s4, Inches(3.85), Inches(1.30), Inches(2.7), Inches(1.15), "10.882", "BARIS ITEM PENJUALAN", "Rincian Menu Terjual")
    add_stat_box(s4, Inches(6.78), Inches(1.30), Inches(2.7), Inches(1.15), "Rp192,2 Jt", "TOTAL OMZET BRUTO", "Perputaran Uang 1 Tahun")
    add_stat_box(s4, Inches(9.72), Inches(1.30), Inches(2.7), Inches(1.15), "77 Menu", "VARIAN MENU AKTIF", "Coffee, Non-Coffee, Food")

    # Bottom Left: Anomali Data Riil
    c4_b = add_card(s4, Inches(0.92), Inches(2.65), Inches(6.2), Inches(3.85), title="Dua Masalah Nyata pada Pencatatan Kasir")
    tf4_b = c4_b.text_frame
    add_bullet(tf4_b, "Anomali 1 — 1.650 Baris 'INPUT MANUAL' (14,6%):", "Saat jam ramai antrean lapangan selesai (rush hour), kasir terburu-buru dan mengetik teks bebas tanpa memilih menu master. Akibatnya nama menu tidak seragam.", size=10.5, space_before=5)
    add_bullet(tf4_b, "Anomali 2 — 648 Baris Disparitas Harga:", "Ditemukan perbedaan harga satuan untuk menu yang sama akibat salah ketik nominal oleh kasir atau promo tidak baku.", size=10.5, space_before=5)
    add_bullet(tf4_b, "Solusi Rekonsiliasi pada ETL:", "Sistem menandai input manual agar total omzet Rp192,2 juta tetap utuh dan akurat, namun tidak mengacaukan katalog menu resmi saat dianalisis.", size=10.5, space_before=5)

    # Bottom Right: Image Raw Data
    add_image_card(s4, Inches(7.32), Inches(2.65), Inches(5.1), Inches(3.85), 
                   "Contoh Dataset Mentah POS YouTap (Gambar L8.1)", 
                   os.path.join(media_dir, 'image31.png'))

    # =============================================================
    # SLIDE 5: Penelitian Terdahulu & Research Gap (Tabel 1.1)
    # =============================================================
    s5 = add_content_slide("Penelitian Terdahulu & Celah Penelitian (Research Gap)")
    gaps = [
        ("Kelompok 1: Menu Engineering Saja", "Viano et al. (2020) & Horvath et al. (2022)", "Mengevaluasi kuadran popularitas vs profitabilitas menu, tetapi TIDAK menganalisis keranjang belanja dan TIDAK membuat dashboard interaktif."),
        ("Kelompok 2: Market Basket Saja", "Purwati & Karnila (2021); Marselina et al. (2021); Ashari et al. (2021)", "Menemukan kombinasi belanja pelanggan dengan algoritma Apriori, tetapi MENGABAIKAN margin keuntungan menu dan TIDAK dibuatkan dashboard."),
        ("Kelompok 3: Dashboard Penjualan Saja", "Saputra & Tony (2023) & Malvin (2024)", "Membangun dashboard visual penjualan, tetapi HANYA grafik umum tanpa evaluasi matriks menu maupun analisis pola kombinasi produk."),
        ("Kebaruan Penelitian Ini (Crema Coffee)", "Penggabungan Terpadu (Novelty)", "MENGGABUNGKAN KETIGANYA: Menu Engineering + Market Basket Analysis + Dashboard BI interaktif berbasis Star Schema, dirancang khusus untuk UMKM dengan POS tertutup.")
    ]
    top_pos = 1.30
    for idx, (grp, cite, desc) in enumerate(gaps):
        is_novelty = (idx == 3)
        bg = RGBColor(254, 242, 242) if is_novelty else COLOR_BG_CARD
        border = COLOR_UNTAR_RED if is_novelty else COLOR_CARD_BORDER
        card = add_card(s5, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.20), bg_color=bg, border_color=border)
        tf = card.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        
        r1 = p.add_run()
        r1.text = grp + "  |  " + cite + "\n"
        r1.font.name = FONT_NAME
        r1.font.size = Pt(11.5)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = desc
        r2.font.name = FONT_NAME
        r2.font.size = Pt(10.5)
        r2.font.color.rgb = COLOR_DARK_SLATE if is_novelty else COLOR_TEXT_MAIN
        if is_novelty:
            r2.font.bold = True
        top_pos += 1.30

    # =============================================================
    # SLIDE 6: Rumusan Masalah Penelitian
    # =============================================================
    s6 = add_content_slide("Rumusan Masalah Penelitian")
    rm_points = [
        ("1. Perancangan Basis Data (Data Warehouse)", 
         "Bagaimana merancang data warehouse dengan skema dimensional (star schema) yang mampu menyusun data transaksi penjualan hasil ekspor sistem POS YouTap ke dalam struktur yang siap dianalisis untuk mendukung analisis performa menu dan perilaku pelanggan?"),
        ("2. Pembangunan Dashboard Business Intelligence", 
         "Bagaimana merancang dan membangun dashboard business intelligence yang menyajikan Key Performance Indicators (KPI) operasional, visualisasi tren penjualan, dan pemetaan perilaku pelanggan (customer behavior)?"),
        ("3. Integrasi Menu Engineering & Market Basket Analysis", 
         "Bagaimana mengintegrasikan analisis performa menu (Menu Engineering Matrix) dan pola kombinasi produk (Market Basket Analysis) ke dalam dashboard business intelligence untuk mendukung keputusan strategi menu dan bundling produk?")
    ]
    top_pos = 1.35
    for head, body in rm_points:
        card = add_card(s6, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.60))
        tf = card.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        
        r1 = p.add_run()
        r1.text = head + "\n"
        r1.font.name = FONT_NAME
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_NAME
        r2.font.size = Pt(11.5)
        r2.font.color.rgb = COLOR_TEXT_MAIN
        top_pos += 1.75

    # =============================================================
    # SLIDE 7: Tujuan Penelitian
    # =============================================================
    s7 = add_content_slide("Tujuan Penelitian")
    tuj_points = [
        ("1. Merancang Data Warehouse Skema Bintang (Star Schema)", 
         "Mengolah, membersihkan, dan menstrukturkan data transaksi POS YouTap ke dalam basis data PostgreSQL berbasis skema bintang (1 tabel fakta, 4 tabel dimensi) untuk kebutuhan analitis yang cepat dan terpusat."),
        ("2. Membangun Dashboard Business Intelligence Interaktif", 
         "Mengembangkan aplikasi dashboard berbasis web menggunakan Streamlit yang menyajikan pemantauan 5 Key Performance Indicators (KPI) operasional utama, tren penjualan harian/bulanan, dan analisis perilaku pelanggan (peak hours & weekend)."),
        ("3. Mengintegrasikan Analisis Menu & Keranjang Belanja", 
         "Menghubungkan matriks popularitas-profitabilitas Kasavana-Smith (4 kuadran) dan aturan asosiasi Apriori (Support, Confidence, Lift) ke dalam dashboard untuk menghasilkan rekomendasi evaluasi harga dan paket bundling berbasis data riil.")
    ]
    top_pos = 1.35
    for head, body in tuj_points:
        card = add_card(s7, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.60))
        tf = card.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        
        r1 = p.add_run()
        r1.text = head + "\n"
        r1.font.name = FONT_NAME
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_NAME
        r2.font.size = Pt(11.5)
        r2.font.color.rgb = COLOR_TEXT_MAIN
        top_pos += 1.75

    # =============================================================
    # SLIDE 8: Batasan Penelitian (Ruang Lingkup)
    # =============================================================
    s8 = add_content_slide("Batasan Penelitian (Ruang Lingkup)")
    bat_items = [
        ("Objek Khusus Crema Coffee Gandaria", "Dikhususkan pada gerai Crema Coffee di kompleks MAIIN Gandaria, Jakarta Selatan; hasil tidak digeneralisasi untuk seluruh industri F&B."),
        ("Sumber Data Ekspor POS YouTap", "Data berasal murni dari ekspor berkas riwayat kasir POS YouTap (.csv/.xlsx) secara berkala (batch), tanpa koneksi langsung ke server atau API YouTap."),
        ("Periode Data 1 Tahun Penuh", "Menggunakan data transaksi selama 1 tahun (23 Agustus 2025 s.d. 24 Agustus 2026), mencakup 7.933 nota pesanan dan 10.882 baris penjualan."),
        ("Sifat Analisis Historis", "Dashboard dirancang untuk pemantauan (monitoring) dan analisis performa data historis, bukan untuk peramalan otomatis (forecasting) atau optimasi otomatis."),
        ("Perlakuan Data 'INPUT MANUAL'", "Transaksi input manual kasir (14,6%) tetap dihitung pada total omzet moneter, namun dipisahkan dari matriks evaluasi menu katalog resmi."),
        ("Perangkat Lunak yang Digunakan", "Menggunakan bahasa pemrograman Python (ETL & backend), sistem basis data PostgreSQL, dan framework Streamlit sebagai antarmuka dashboard.")
    ]
    for idx, (b_lead, b_body) in enumerate(bat_items):
        col = idx % 2
        row = idx // 2
        l = 0.92 if col == 0 else 6.82
        t = 1.35 + row * 1.70
        card = add_card(s8, Inches(l), Inches(t), Inches(5.6), Inches(1.55))
        tf = card.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        
        r_num = p.add_run()
        r_num.text = f"[ Batasan {idx+1} ]\n"
        r_num.font.name = FONT_NAME
        r_num.font.size = Pt(11)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_UNTAR_RED
        
        r_l = p.add_run()
        r_l.text = b_lead + "\n"
        r_l.font.name = FONT_NAME
        r_l.font.size = Pt(11.5)
        r_l.font.bold = True
        r_l.font.color.rgb = COLOR_DARK_SLATE
        
        r_b = p.add_run()
        r_b.text = b_body
        r_b.font.name = FONT_NAME
        r_b.font.size = Pt(10.5)
        r_b.font.color.rgb = COLOR_TEXT_MAIN

    # =============================================================
    # SLIDE 9: Manfaat Penelitian
    # =============================================================
    s9 = add_content_slide("Manfaat Penelitian")
    manfaats = [
        ("Bagi Mitra (Crema Coffee Gandaria)", 
         "Memberikan visibilitas penuh terhadap performa penjualan, mengetahui menu mana yang paling menguntungkan, serta rekomendasi promosi bundling yang tepat sasaran untuk menaikkan rata-rata belanja konsumen."),
        ("Bagi Pengguna (Pemilik & Manajer Usaha)", 
         "Memudahkan evaluasi harian dan bulanan secara mandiri lewat dashboard interaktif tanpa perlu keahlian teknis atau menyalin data manual ke Excel, lengkap dengan filter periode dan kategori menu."),
        ("Bagi Keilmuan Sistem Informasi", 
         "Menjadi referensi praktis penerapan metodologi Kimball (Star Schema) dan integrasi analisis bisnis (Menu Engineering + Apriori) pada UMKM dengan sistem kasir pihak ketiga yang terisolasi.")
    ]
    top_pos = 1.35
    for head, body in manfaats:
        card = add_card(s9, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.60))
        tf = card.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        
        r1 = p.add_run()
        r1.text = head + "\n"
        r1.font.name = FONT_NAME
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_NAME
        r2.font.size = Pt(11.5)
        r2.font.color.rgb = COLOR_TEXT_MAIN
        top_pos += 1.75

    # =============================================================
    # SLIDE 10: Metodologi Penelitian: Model Prototyping
    # =============================================================
    s10 = add_content_slide("Metodologi Pengembangan Sistem: Model Prototyping")
    add_image_card(s10, Inches(0.92), Inches(1.30), Inches(5.2), Inches(5.2), 
                   "Model Prototype Pressman & Maxim (Gambar 2.1)", 
                   os.path.join(media_dir, 'image4.png'))
        
    c10_r = add_card(s10, Inches(6.32), Inches(1.30), Inches(6.1), Inches(5.2), title="Penerapan 5 Tahapan Prototyping pada Crema Coffee")
    tf10_r = c10_r.text_frame
    add_bullet(tf10_r, "1. Communication (Komunikasi):", "Wawancara dengan pemilik kedai mengenai kendala kasir, target penjualan, dan masalah pembuatan paket bundling.", size=10.5, space_before=4)
    add_bullet(tf10_r, "2. Quick Plan (Perencanaan Cepat):", "Menentukan kebutuhan sistem, memilih teknologi (Python, PostgreSQL, Streamlit), dan menyusun jadwal kerja.", size=10.5, space_before=4)
    add_bullet(tf10_r, "3. Modeling Quick Design (Perancangan):", "Merancang skema bintang basis data, alur proses ETL, dan mockup tampilan 4 halaman dashboard.", size=10.5, space_before=4)
    add_bullet(tf10_r, "4. Construction of Prototype (Konstruksi):", "Mengkodekan modul ETL, membuat database di PostgreSQL, dan membangun antarmuka web di Streamlit.", size=10.5, space_before=4)
    add_bullet(tf10_r, "5. Deployment, Delivery & Feedback:", "Menguji coba dashboard bersama pemilik usaha untuk mendapatkan masukan penyempurnaan sistem.", size=10.5, space_before=4)
    add_bullet(tf10_r, "Fokus Tahap Proposal:", "Penelitian proposal ini telah menyelesaikan tahap Communication, Quick Plan, dan Modeling Quick Design.", size=10.5, space_before=5)

    # =============================================================
    # SLIDE 11: Analisis Proses Bisnis Berjalan di Crema Coffee
    # =============================================================
    s11 = add_content_slide("Analisis Proses Bisnis Berjalan di Crema Coffee")
    c11_l = add_card(s11, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Alur Kasir & Evaluasi Saat Ini")
    tf11_l = c11_l.text_frame
    add_bullet(tf11_l, "1. Alur Transaksi Kasir:", "Pelanggan memesan -> Kasir memasukkan pesanan ke tablet POS YouTap -> Pelanggan bayar via QRIS/Tunai -> Struk dicetak -> Minuman disiapkan.", size=10.5, space_before=4)
    add_bullet(tf11_l, "2. Alur Tutup Buku Kasir:", "Di akhir shift, kasir mencocokkan uang fisik dengan laporan YouTap, lalu memeriksa sisa stok bahan baku dan mencatatnya di grup WhatsApp.", size=10.5, space_before=4)
    add_bullet(tf11_l, "3. Kelemahan Evaluasi Saat Ini:", "Pemilik kedai hanya menyalin data omzet ke Excel sebulan sekali; evaluasi hanya melihat menu terlaris tanpa tahu margin laba dan relasi menu.", size=10.5, space_before=4)
    add_bullet(tf11_l, "4. Kebutuhan Sistem Baru:", "Diperlukan sistem yang otomatis mengolah file kasir, menghitung laba kotor, dan memberikan rekomendasi bundling berbasis data.", size=10.5, space_before=4)

    add_image_card(s11, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Alur Tutup Kasir & Persediaan (Gambar 2.3)", 
                   os.path.join(media_dir, 'image6.png'))

    # =============================================================
    # SLIDE 12: Landasan Teori: Business Intelligence & Pilihan Data Warehouse
    # =============================================================
    s12 = add_content_slide("Landasan Teori: Pilihan Arsitektur Data Warehouse")
    c12_l = add_card(s12, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Kenapa Memilih Pendekatan Kimball?")
    tf12_l = c12_l.text_frame
    add_bullet(tf12_l, "Pendekatan Inmon (Top-Down / EDW):", "Menggunakan normalisasi 3NF tingkat perusahaan besar; terlalu kompleks, mahal, dan membutuhkan waktu lama untuk skala UMKM.", size=10.5, space_before=4)
    add_bullet(tf12_l, "Pendekatan Kimball (Bottom-Up / Dimensional):", "Berfokus langsung pada proses bisnis spesifik (transaksi penjualan kasir) menggunakan Skema Bintang (Star Schema).", size=10.5, space_before=4)
    add_bullet(tf12_l, "Keunggulan Skema Bintang Kimball:", "Struktur denormalisasi sederhana, tidak banyak tabel perantara, kueri analitik cepat, dan sangat mudah diintegrasikan ke dashboard visual.", size=10.5, space_before=4)
    add_bullet(tf12_l, "Keputusan Perancangan:", "Skripsi ini memilih pendekatan Kimball karena sangat ideal untuk kebutuhan UMKM kedai kopi dan query dashboard.", size=10.5, space_before=4)

    add_image_card(s12, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Perbandingan Arsitektur Kimball (Gambar 2.7)", 
                   os.path.join(media_dir, 'image16.png'))

    # =============================================================
    # SLIDE 13: Metode Analisis 1: Menu Engineering Matrix
    # =============================================================
    s13 = add_content_slide("Metode Analisis 1: Menu Engineering Matrix (Kasavana & Smith)")
    c13_l = add_card(s13, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Formulasi & 4 Kuadran Klasifikasi Menu")
    tf13_l = c13_l.text_frame
    add_bullet(tf13_l, "Sumbu X (Popularitas Menu Mix %):", "Persentase pesanan suatu menu dibanding total seluruh pesanan. Dibandingkan dengan Hurdle Rate 70%: (1/77) x 70%.", size=10.5, space_before=3)
    add_bullet(tf13_l, "Sumbu Y (Margin Kontribusi / CM):", "Harga jual dikurangi HPP (biaya modal bahan baku). Dibandingkan dengan rata-rata tertimbang margin seluruh menu.", size=10.5, space_before=3)
    add_bullet(tf13_l, "1. Stars (Populer Tinggi, Untung Tinggi):", "Menu unggulan -> Pertahankan resep, konsistensi rasa, dan posisi display utama.", size=10, space_before=3)
    add_bullet(tf13_l, "2. Plowhorses (Populer Tinggi, Untung Rendah):", "Favorit pelanggan tapi laba tipis -> Naikkan harga perlahan, atau jadikan penarik bundling.", size=10, space_before=3)
    add_bullet(tf13_l, "3. Puzzles (Populer Rendah, Untung Tinggi):", "Laba tebal kurang laku -> Promosikan aktif, pasangkan dalam paket bundling.", size=10, space_before=3)
    add_bullet(tf13_l, "4. Dogs (Populer Rendah, Untung Rendah):", "Kurang laku & laba tipis -> Evaluasi bahan baku, rombak resep, atau ganti menu baru.", size=10, space_before=3)

    add_image_card(s13, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Rancangan Modul Menu Performance (Gambar 2.10)", 
                   os.path.join(media_dir, 'image19.png'))

    # =============================================================
    # SLIDE 14: Metode Analisis 2: Market Basket Analysis (Apriori)
    # =============================================================
    s14 = add_content_slide("Metode Analisis 2: Market Basket Analysis (Algoritma Apriori)")
    c14_l = add_card(s14, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Parameter Aturan Asosiasi Keranjang Belanja")
    tf14_l = c14_l.text_frame
    add_bullet(tf14_l, "Tujuan Analisis:", "Menemukan kombinasi menu yang sering dibeli bersamaan oleh konsumen dalam 1 struk belanja (Order ID).", size=10.5, space_before=3)
    add_bullet(tf14_l, "1. Support (Frekuensi Kemunculan):", "Seberapa sering kombinasi produk muncul dibanding seluruh total nota transaksi (7.933 nota).", size=10.5, space_before=4)
    add_bullet(tf14_l, "2. Confidence (Tingkat Kepastian):", "Peluang bahwa jika pelanggan membeli menu A, mereka pasti juga membeli menu B.", size=10.5, space_before=4)
    add_bullet(tf14_l, "3. Lift (Kekuatan Hubungan):", "Mengukur seberapa kuat hubungan antar produk dibanding jika dibeli terpisah secara kebetulan.", size=10.5, space_before=4)
    add_bullet(tf14_l, "Syarat Hubungan Kuat (Lift > 1,0):", "Nilai Lift di atas 1,0 membuktikan hubungan saling tarik positif yang nyata; menjadi dasar utama rekomendasi paket bundling.", size=10.5, space_before=4)

    add_image_card(s14, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Rancangan Modul Market Basket Analysis (Gambar 2.11)", 
                   os.path.join(media_dir, 'image20.png'))

    # =============================================================
    # SLIDE 15: Sinergi Cerdas: Menu Engineering + Market Basket Analysis
    # =============================================================
    s15 = add_content_slide("Sinergi Cerdas: Menu Engineering + Market Basket Analysis")
    sinergi_cards = [
        ("Langkah 1: Identifikasi Karakter Menu", 
         "Matriks Menu Engineering memetakan menu ke 4 kuadran. Dari sini ditemukan menu Plowhorse (sangat laris tapi margin tipis) dan menu Puzzle (margin untung tebal tapi kurang laku)."),
        ("Langkah 2: Temukan Hubungan Belanja (Apriori)", 
         "Algoritma Apriori memindai ribuan riwayat nota belanja untuk menemukan pasangan menu yang memiliki kecenderungan dibeli bersamaan secara statistik dengan nilai Lift > 1,0."),
        ("Langkah 3: Rumuskan Paket Bundling yang Menguntungkan", 
         "Menu Plowhorse (penarik minat) dipasangkan dengan menu Puzzle (penyumbang margin tinggi). Hasilnya: Paket bundling terbukti disukai pelanggan sekaligus otomatis mendongkrak laba kedai dan menaikkan Basket Size!")
    ]
    top_pos = 1.35
    for head, body in sinergi_cards:
        card = add_card(s15, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.60))
        tf = card.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        
        r1 = p.add_run()
        r1.text = head + "\n"
        r1.font.name = FONT_NAME
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_NAME
        r2.font.size = Pt(11.5)
        r2.font.color.rgb = COLOR_TEXT_MAIN
        top_pos += 1.75

    # =============================================================
    # SLIDE 16: Perancangan Arsitektur Sistem & Alur ETL
    # =============================================================
    s16 = add_content_slide("Perancangan Arsitektur Sistem & Alur ETL")
    c16_l = add_card(s16, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="5 Lapisan Arsitektur & Pipeline ETL")
    tf16_l = c16_l.text_frame
    add_bullet(tf16_l, "Layer 1 - Data Source:", "File ekspor berkas kasir YouTap (.csv/.xlsx) dan data master HPP internal kedai.", size=10.5, space_before=3)
    add_bullet(tf16_l, "Layer 2 - Pipeline ETL Python:", "Skrip Python membaca berkas, menandai 1.650 baris 'INPUT MANUAL', menghitung ulang 648 baris disparitas harga, dan menambahkan dimensi waktu.", size=10.5, space_before=4)
    add_bullet(tf16_l, "Layer 3 - Data Storage (DWH):", "PostgreSQL berbasis Skema Bintang (1 Fact Table, 4 Dimension Tables) untuk kueri cepat.", size=10.5, space_before=4)
    add_bullet(tf16_l, "Layer 4 - Analytics Engine:", "Perhitungan 5 KPI operasional, matriks Kasavana-Smith, dan algoritma Apriori.", size=10.5, space_before=4)
    add_bullet(tf16_l, "Layer 5 - Presentation Layer:", "Dashboard interaktif berbasis web menggunakan framework Streamlit.", size=10.5, space_before=4)

    add_image_card(s16, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Flowchart Keseluruhan Sistem (Gambar 2.5)", 
                   os.path.join(media_dir, 'image14.png'))

    # =============================================================
    # SLIDE 17: Perancangan Basis Data: Skema Bintang (Star Schema)
    # =============================================================
    s17 = add_content_slide("Perancangan Basis Data: Skema Bintang (Star Schema)")
    c17_l = add_card(s17, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Struktur Tabel Fakta & 4 Dimensi")
    tf17_l = c17_l.text_frame
    add_bullet(tf17_l, "1 Tabel Fakta (fact_sales):", "Mencatat rincian per baris item di setiap struk belanja kasir.", size=10.5, space_before=3)
    add_bullet(tf17_l, "  - Ukuran Angka (Measures):", "quantity, unit_price, subtotal, cost_per_unit, gross_profit", size=10, space_before=2)
    add_bullet(tf17_l, "  - Kunci Relasi (Foreign Keys):", "date_id, time_id, product_id, payment_id", size=10, space_before=2)
    add_bullet(tf17_l, "4 Tabel Dimensi Pendukung:", "", size=10.5, space_before=4)
    add_bullet(tf17_l, "  - dim_date:", "tanggal transaksi, hari, bulan, tahun, akhir pekan (is_weekend)", size=10, space_before=2)
    add_bullet(tf17_l, "  - dim_time:", "waktu transaksi, jam, kelompok jam sibuk (is_rush_hour)", size=10, space_before=2)
    add_bullet(tf17_l, "  - dim_product:", "nama menu, kategori produk, harga dasar, modal bahan (HPP)", size=10, space_before=2)
    add_bullet(tf17_l, "  - dim_payment:", "metode pembayaran (QRIS, Tunai, Kartu Debit, Transfer)", size=10, space_before=2)

    add_image_card(s17, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Perancangan Basis Data Star Schema (Gambar 2.8)", 
                   os.path.join(media_dir, 'image17.png'))

    # =============================================================
    # SLIDE 18: Perancangan Antarmuka: Modul Overview (5 KPI & Tren Bisnis)
    # =============================================================
    s18 = add_content_slide("Perancangan Antarmuka: Modul Overview (5 KPI & Tren Bisnis)")
    c18_l = add_card(s18, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Fitur Utama Halaman Overview")
    tf18_l = c18_l.text_frame
    add_bullet(tf18_l, "5 Kartu KPI Utama:", "Total Revenue (Rp192,2 Jt), Total Orders (7.933 nota), Average Order Value (AOV), Basket Size (item/nota), dan Total Items Sold (10.882 item).", size=10.5, space_before=3)
    add_bullet(tf18_l, "Grafik Tren Penjualan:", "Menampilkan omzet harian dan bulanan terhadap target bisnis (Rp25–30 juta/bulan).", size=10.5, space_before=4)
    add_bullet(tf18_l, "Heatmap Jam Sibuk Transaksi:", "Memetakan lonjakan pembeli pada jam istirahat sewa lapangan (13:00–15:00 & 19:00–21:00) dan akhir pekan.", size=10.5, space_before=4)
    add_bullet(tf18_l, "Distribusi Menu & Pembayaran:", "Menampilkan kontribusi omzet per kategori menu dan dominasi metode pembayaran QRIS (> 70%).", size=10.5, space_before=4)
    add_bullet(tf18_l, "Filter Interaktif:", "Pengguna dapat menyaring data berdasarkan rentang tanggal, kategori, atau pembayaran secara dinamis.", size=10.5, space_before=4)

    add_image_card(s18, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Mockup Halaman Overview (Gambar 2.9)", 
                   os.path.join(media_dir, 'image18.png'))

    # =============================================================
    # SLIDE 19: Perancangan Antarmuka: Modul Menu Performance & Market Basket
    # =============================================================
    s19 = add_content_slide("Perancangan Antarmuka: Menu Performance & Market Basket")
    # Left Mockup
    add_image_card(s19, Inches(0.92), Inches(1.30), Inches(5.6), Inches(4.3), 
                   "Modul Menu Performance (Gambar 2.10)", 
                   os.path.join(media_dir, 'image19.png'))
    c19_bl = add_card(s19, Inches(0.92), Inches(5.65), Inches(5.6), Inches(1.05))
    tf19_bl = c19_bl.text_frame
    p19_bl = tf19_bl.paragraphs[0]
    p19_bl.alignment = PP_ALIGN.LEFT
    p19_bl.text = "Fitur Menu Performance: Scatter plot 4 kuadran Kasavana-Smith interaktif, garis batas Hurdle Rate, dan tabel rekomendasi tindakan untuk setiap menu."
    p19_bl.font.name = FONT_NAME
    p19_bl.font.size = Pt(10)
    p19_bl.font.color.rgb = COLOR_TEXT_MAIN

    # Right Mockup
    add_image_card(s19, Inches(6.82), Inches(1.30), Inches(5.6), Inches(4.3), 
                   "Modul Market Basket Analysis (Gambar 2.11)", 
                   os.path.join(media_dir, 'image20.png'))
    c19_br = add_card(s19, Inches(6.82), Inches(5.65), Inches(5.6), Inches(1.05))
    tf19_br = c19_br.text_frame
    p19_br = tf19_br.paragraphs[0]
    p19_br.alignment = PP_ALIGN.LEFT
    p19_br.text = "Fitur Market Basket: Slider filter Support, Confidence, dan Lift, tabel aturan asosiasi menu yang sering dibeli bareng, serta rekomendasi paket bundling."
    p19_br.font.name = FONT_NAME
    p19_br.font.size = Pt(10)
    p19_br.font.color.rgb = COLOR_TEXT_MAIN

    # =============================================================
    # SLIDE 20: Perancangan Antarmuka: Modul Data Management & Log ETL
    # =============================================================
    s20 = add_content_slide("Perancangan Antarmuka: Modul Data Management & Log ETL")
    c20_l = add_card(s20, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Fitur Pengelolaan Data Kasir")
    tf20_l = c20_l.text_frame
    add_bullet(tf20_l, "1. Form Upload Data Kasir:", "Pemilik dapat mengunggah file ekspor riwayat kasir POS YouTap terbaru (.csv/.xlsx) secara berkala tanpa ribet.", size=10.5, space_before=4)
    add_bullet(tf20_l, "2. Form Pembaruan HPP & Harga:", "Mengunggah atau mengubah kartu resep HPP dan harga katalog jika ada pergantian biaya bahan baku.", size=10.5, space_before=4)
    add_bullet(tf20_l, "3. Log Pembersihan Data (ETL Log):", "Menampilkan status pembersihan data secara transparan, termasuk jumlah baris input manual yang ditandai dan rekonsiliasi harga.", size=10.5, space_before=4)
    add_bullet(tf20_l, "4. Status Koneksi Database:", "Menampilkan indikator koneksi aktif ke basis data PostgreSQL secara langsung.", size=10.5, space_before=4)

    add_image_card(s20, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Mockup Modul Data Management (Gambar 2.12)", 
                   os.path.join(media_dir, 'image21.png'))

    # =============================================================
    # SLIDE 21: Rencana Pengujian Sistem & Jadwal Pengembangan
    # =============================================================
    s21 = add_content_slide("Rencana Pengujian Sistem & Jadwal Pengembangan (Bab 3)")
    c21_l = add_card(s21, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Rencana Pengujian & Timeline 6 Bulan")
    tf21_l = c21_l.text_frame
    add_bullet(tf21_l, "Rencana Pengujian Sistem:", "", size=11, space_before=3)
    add_bullet(tf21_l, "  1. Black Box Testing:", "Menguji seluruh fungsi input-output (upload berkas, proses ETL, filter dashboard, dan kalkulasi rumus) agar bebas eror.", size=10, space_before=2)
    add_bullet(tf21_l, "  2. User Acceptance Testing (UAT):", "Pengujian langsung bersama pemilik Crema Coffee untuk menilai kemudahan pakai dan manfaat informasi bisnis.", size=10, space_before=2)
    add_bullet(tf21_l, "Jadwal Waktu Pengembangan (6 Bulan):", "", size=11, space_before=4)
    add_bullet(tf21_l, "  - Bulan 1–2:", "Studi literatur dan penarikan data transaksi kasir POS YouTap.", size=9.5, space_before=1)
    add_bullet(tf21_l, "  - Bulan 2–3:", "Analisis kebutuhan sistem dan perancangan skema bintang PostgreSQL.", size=9.5, space_before=1)
    add_bullet(tf21_l, "  - Bulan 3–4:", "Pembuatan pipeline ETL Python dan struktur data warehouse.", size=9.5, space_before=1)
    add_bullet(tf21_l, "  - Bulan 4–5:", "Pembangunan dashboard Streamlit dan integrasi algoritma analitik.", size=9.5, space_before=1)
    add_bullet(tf21_l, "  - Bulan 5–6:", "Pengujian Black Box, UAT bersama mitra, dan finalisasi skripsi lengkap.", size=9.5, space_before=1)

    add_image_card(s21, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), 
                   "Jadwal Waktu Pengembangan / Gantt Chart (Gambar 3.2)", 
                   os.path.join(media_dir, 'image23.png'))

    # =============================================================
    # SLIDE 22: Closing Slide (Slide 4 style from template)
    # =============================================================
    layout_title = prs.slides[0].slide_layout
    s22 = prs.slides.add_slide(layout_title)
    bg_img_path = 'template_assets/bg_slide_4_1.jpg'
    if os.path.exists(bg_img_path):
        s22.shapes.add_picture(bg_img_path, Inches(0), Inches(0), prs.slide_width, prs.slide_height)
        
    tb = s22.shapes.add_textbox(Inches(0.92), Inches(2.2), Inches(11.5), Inches(2.5))
    tf = tb.text_frame
    p1 = tf.paragraphs[0]
    p1.text = "Terima Kasih"
    p1.font.name = FONT_NAME
    p1.font.size = Pt(44)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_WHITE
    p1.alignment = PP_ALIGN.LEFT
    
    p2 = tf.add_paragraph()
    p2.text = "Sidang Proposal Skripsi — Program Studi Sistem Informasi\nFakultas Teknologi Informasi, Universitas Tarumanagara\n\nLeny Marshalina (825230127)"
    p2.font.name = FONT_NAME
    p2.font.size = Pt(18)
    p2.font.color.rgb = COLOR_WHITE
    p2.alignment = PP_ALIGN.LEFT
    p2.space_before = Pt(14)
    
    # Save output
    local_out = r"c:\SKRIPSI\crema\PPT_Proposal_Skripsi_Leny_Marshalina.pptx"
    prs.save(local_out)
    print(f"Successfully saved PPT to {local_out}")
    print(f"Total slides in final presentation: {len(prs.slides)}")
    
    onedrive_dir = r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI"
    onedrive_out = os.path.join(onedrive_dir, "PPT_Proposal_Skripsi_Leny_Marshalina.pptx")
    try:
        shutil.copyfile(local_out, onedrive_out)
        print(f"Successfully copied PPT to OneDrive: {onedrive_out}")
    except Exception as e:
        print(f"Notice regarding OneDrive copy: {e}")

if __name__ == "__main__":
    build_presentation()
