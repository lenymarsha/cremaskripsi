import os
import shutil
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    template_path = r'C:\Users\ASUS\Downloads\Template PPT Skripsi.pptx'
    prs = Presentation(template_path)
    
    # Theme colors
    COLOR_UNTAR_RED = RGBColor(158, 27, 50)      # #9E1B32
    COLOR_DARK_RED  = RGBColor(128, 0, 0)       # #800000
    COLOR_TEXT_DARK = RGBColor(34, 34, 34)       # #222222
    COLOR_TEXT_MUTED= RGBColor(90, 90, 90)       # #5A5A5A
    COLOR_BG_CARD   = RGBColor(248, 249, 250)    # #F8F9FA
    COLOR_CARD_BORDER = RGBColor(220, 224, 230)  # #DCE0E6
    COLOR_WHITE     = RGBColor(255, 255, 255)
    
    FONT_NAME = "Arial"
    
    curve_img_path = 'template_assets/slide_2_img_3.png'
    media_dir = 'thesis_media'
    
    # -------------------------------------------------------------
    # SLIDE 1: Cover (Update existing Slide 1)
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
                p1.font.size = Pt(24)
                p1.font.bold = True
                p1.font.color.rgb = COLOR_WHITE
                p1.alignment = PP_ALIGN.LEFT
                
                p2 = shape.text_frame.add_paragraph()
                p2.text = "825230127 - LENY MARSHALINA"
                p2.font.name = FONT_NAME
                p2.font.size = Pt(22)
                p2.font.bold = True
                p2.font.color.rgb = COLOR_WHITE
                p2.alignment = PP_ALIGN.LEFT
                p2.space_before = Pt(8)
                
            elif "PEMBIMBING" in txt:
                shape.text_frame.text = ""
                p1 = shape.text_frame.paragraphs[0]
                p1.text = "PEMBIMBING UTAMA: Ir. Jap Tji Beng, M.M.S.I., Ph.D."
                p1.font.name = FONT_NAME
                p1.font.size = Pt(18)
                p1.font.bold = True
                p1.font.color.rgb = COLOR_WHITE
                p1.alignment = PP_ALIGN.LEFT
                
                p2 = shape.text_frame.add_paragraph()
                p2.text = "PEMBIMBING PENDAMPING: Novario Jaya Perdana, S.Kom., M.T.I."
                p2.font.name = FONT_NAME
                p2.font.size = Pt(18)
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
                p3.text = "SEMESTER GANJIL 2026/2027"
                p3.font.name = FONT_NAME
                p3.font.size = Pt(12)
                p3.font.color.rgb = COLOR_WHITE

    # Remove Slide 2, 3, 4 from template so we can build slides 2-21 cleanly, 
    # then re-add Slide 22 (Terima Kasih) at the end!
    # In python-pptx, we can reuse slide layout 1 (Title and Content)
    layout1 = prs.slides[1].slide_layout
    
    # Helper to add standard content slide
    def add_base_slide(title_text):
        slide = prs.slides.add_slide(layout1)
        # Add curve image at top right
        if os.path.exists(curve_img_path):
            slide.shapes.add_picture(curve_img_path, Inches(5.69), Inches(-5.47), Inches(11.73), Inches(11.73))
        
        # Configure Title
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
            
        # Clear body placeholder
        for sh in slide.shapes:
            if sh != title_shape and sh.is_placeholder and sh.placeholder_format.idx == 1:
                # hide or clear content placeholder
                sh.left = Inches(0)
                sh.top = Inches(0)
                sh.width = Inches(0)
                sh.height = Inches(0)
        return slide

    # Helper to create formatted card/container shape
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
        tf.margin_left = Inches(0.18)
        tf.margin_right = Inches(0.18)
        tf.margin_top = Inches(0.14)
        tf.margin_bottom = Inches(0.14)
        
        if title:
            p = tf.paragraphs[0]
            p.text = title
            p.font.name = FONT_NAME
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = COLOR_UNTAR_RED
            p.alignment = PP_ALIGN.LEFT
        return card

    # Helper to add bullet point to text frame
    def add_bullet(tf, bold_prefix, text, size=11.5, space_before=4, is_first=False):
        if is_first and len(tf.paragraphs) == 1 and tf.paragraphs[0].text == "":
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_before = Pt(space_before)
        p.alignment = PP_ALIGN.LEFT
        
        r1 = p.add_run()
        r1.text = bold_prefix + " " if bold_prefix else ""
        r1.font.name = FONT_NAME
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_TEXT_DARK
        
        r2 = p.add_run()
        r2.text = text
        r2.font.name = FONT_NAME
        r2.font.size = Pt(size)
        r2.font.bold = False
        r2.font.color.rgb = COLOR_TEXT_DARK
        return p

    # -------------------------------------------------------------
    # SLIDE 2: Latar Belakang Masalah
    # -------------------------------------------------------------
    s2 = add_base_slide("Latar Belakang Masalah")
    
    # 5 structured horizontal/vertical cards
    points_s2 = [
        ("Dinamika Pasar F&B & Persaingan:", "Sektor F&B tumbuh pesat (BPS: 4,85 juta unit usaha, pasar Rp998,37 T). Intensitas persaingan menuntut UMKM beralih dari intuisi subjektif ke pengelolaan berbasis data transaksi kasir."),
        ("Karakteristik Mitra & Event-Driven:", "Crema Coffee Gandaria berkonsep 'Your Number One Sports Buddy' di MAIIN Complex. Pola kunjungan sangat fluktuatif bergantung jadwal sewa lapangan basket & mini soccer (ramai pasca-pertandingan & weekend, sepi saat weekdays)."),
        ("Defisit Kinerja & Target Bisnis:", "Realisasi transaksi bulanan < 600 transaksi (target operasional: 750–1.000 transaksi/bulan). Omzet bulanan belum stabil menembus target minimum Rp25–30 juta."),
        ("Keterbatasan POS YouTap (Vendor Lock-in):", "Sistem kasir tertutup tanpa akses database/API langsung; retensi data aplikasi hanya 1 bulan terakhir; laporan bawaan hanya kuantitas fisik (best/worst seller) tanpa margin kontribusi laba dan relasi menu."),
        ("Keputusan Intuitif vs Business Intelligence:", "Strategi penetapan harga, promosi, dan paket bundling selama ini hanya berbasis intuisi kasir, serta rekapitulasi data masih manual via Excel. Solusi: Pengembangan arsitektur Business Intelligence berbasis data warehouse.")
    ]
    
    top_pos = 1.30
    for idx, (head, desc) in enumerate(points_s2):
        card = add_card(s2, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(0.95))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r_num = p.add_run()
        r_num.text = f"0{idx+1}. "
        r_num.font.name = FONT_NAME
        r_num.font.size = Pt(12)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_UNTAR_RED
        
        r_h = p.add_run()
        r_h.text = head + " "
        r_h.font.name = FONT_NAME
        r_h.font.size = Pt(11.5)
        r_h.font.bold = True
        r_h.font.color.rgb = COLOR_TEXT_DARK
        
        r_d = p.add_run()
        r_d.text = desc
        r_d.font.name = FONT_NAME
        r_d.font.size = Pt(11)
        r_d.font.bold = False
        r_d.font.color.rgb = COLOR_TEXT_DARK
        top_pos += 1.05

    # -------------------------------------------------------------
    # SLIDE 3: Profil Mitra
    # -------------------------------------------------------------
    s3 = add_base_slide("Profil Mitra Penelitian: Crema Coffee Gandaria")
    
    # Left Card: Identitas & Operasional
    c_left = add_card(s3, Inches(0.92), Inches(1.30), Inches(5.8), Inches(5.2), title="Identitas Usaha & Karakteristik Bisnis")
    tf_l = c_left.text_frame
    add_bullet(tf_l, "Nama Usaha:", "Crema Coffee Gandaria (Tenant Kuliner Mandiri)", size=11, space_before=6)
    add_bullet(tf_l, "Mulai Beroperasi:", "12 November 2022 di Jakarta Selatan", size=11, space_before=4)
    add_bullet(tf_l, "Lokasi Gerai:", "MAIIN Gandaria Sports & Eco Complex, Jl. Gandaria Tengah II, Kebayoran Baru", size=11, space_before=4)
    add_bullet(tf_l, "Konsep Bisnis:", "'Your Number One Sports Buddy' — pendamping komunitas olahraga basket, mini soccer, dan rekreasi keluarga", size=11, space_before=4)
    add_bullet(tf_l, "Portofolio Produk:", "77 varian menu aktif (kategori Coffee, Non-Coffee, Food/Snack, dan Mineral/Water)", size=11, space_before=4)
    add_bullet(tf_l, "Karakteristik Pembeli:", "Pola kedatangan event-driven; antrean sangat padat saat jeda pertandingan (rush hour) dan akhir pekan", size=11, space_before=4)
    
    # Right Card: Kondisi Pengelolaan Data
    c_right = add_card(s3, Inches(6.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Kondisi Pengelolaan Data Saat Ini")
    tf_r = c_right.text_frame
    add_bullet(tf_r, "Sistem Kasir Utama:", "Aplikasi kasir YouTap POS berbasis Android/tablet di meja kasir", size=11, space_before=6)
    add_bullet(tf_r, "Kendala Akses Data:", "Kebijakan vendor lock-in tanpa akses langsung ke basis data maupun API; pembaruan hanya via batch export berkas Excel/CSV", size=11, space_before=4)
    add_bullet(tf_r, "Batas Retensi POS:", "Riwayat transaksi pada aplikasi kasir hanya tersimpan selama 1 bulan terakhir, histori lama harus diminta manual", size=11, space_before=4)
    add_bullet(tf_r, "Laporan Penjualan:", "Fitur bawaan sebatas total kuantitas fisik (best/worst seller); belum menghitung HPP (COGS) dan margin kontribusi laba", size=11, space_before=4)
    add_bullet(tf_r, "Pencatatan Inventaris:", "Pemeriksaan bahan baku (biji kopi, susu, roti) masih visual dan dilaporkan via grup WhatsApp karena modul inventaris POS dinonaktifkan", size=11, space_before=4)
    add_bullet(tf_r, "Evaluasi Keuangan:", "Angka omzet disalin manual ke spreadsheet Microsoft Excel untuk perhitungan laba bersih operasional", size=11, space_before=4)

    # -------------------------------------------------------------
    # SLIDE 4: Rumusan Masalah
    # -------------------------------------------------------------
    s4 = add_base_slide("Rumusan Masalah Penelitian")
    
    rm_points = [
        ("Bagaimana merancang arsitektur data warehouse", "dengan skema dimensional (star schema) yang mampu mengintegrasikan, membersihkan, dan menstrukturkan data transaksi penjualan hasil ekspor sistem POS YouTap yang terisolasi ke dalam repositori analitik terpusat?"),
        ("Bagaimana merancang dan membangun dashboard Business Intelligence", "interaktif yang menyajikan visualisasi Key Performance Indicators (KPI) operasional, tren pendapatan, dan pemetaan pola perilaku pelanggan (customer behavior) berbasis aktivitas kompleks olahraga?"),
        ("Bagaimana mengintegrasikan model Rekayasa Menu dan Keranjang Belanja", "(Menu Engineering Matrix Kasavana-Smith dan Market Basket Analysis Apriori) ke dalam dashboard guna menghasilkan rekomendasi strategi portofolio produk dan paket promosi bundling yang terukur?")
    ]
    top_pos = 1.40
    for idx, (q_lead, q_body) in enumerate(rm_points):
        card = add_card(s4, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.50))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r_num = p.add_run()
        r_num.text = f"Pertanyaan Penelitian {idx+1}:\n"
        r_num.font.name = FONT_NAME
        r_num.font.size = Pt(13)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_UNTAR_RED
        
        r_l = p.add_run()
        r_l.text = q_lead + " "
        r_l.font.name = FONT_NAME
        r_l.font.size = Pt(12)
        r_l.font.bold = True
        r_l.font.color.rgb = COLOR_TEXT_DARK
        
        r_b = p.add_run()
        r_b.text = q_body
        r_b.font.name = FONT_NAME
        r_b.font.size = Pt(11.5)
        r_b.font.bold = False
        r_b.font.color.rgb = COLOR_TEXT_DARK
        top_pos += 1.70

    # -------------------------------------------------------------
    # SLIDE 5: Tujuan Penelitian
    # -------------------------------------------------------------
    s5 = add_base_slide("Tujuan Penelitian")
    
    tuj_points = [
        ("Merancang Data Warehouse Skema Bintang (Star Schema)", "Mengolah, membersihkan dari anomali, dan menstrukturkan data transaksi penjualan POS YouTap ke dalam basis data PostgreSQL berbasis skema bintang (1 fact table, 4 dimension tables) untuk kebutuhan kueri analitik cepat."),
        ("Membangun Dashboard Business Intelligence Interaktif", "Mengembangkan aplikasi dashboard interaktif berbasis web menggunakan Streamlit yang menyajikan pemantauan 5 Key Performance Indicators (KPI) operasional utama, tren penjualan, dan pemetaan perilaku pelanggan (peak hour & weekend)."),
        ("Mengintegrasikan Analisis Menu Engineering & Market Basket", "Menghubungkan matriks popularitas-profitabilitas Kasavana-Smith (4 kuadran) dan aturan asosiasi Apriori (Support, Confidence, Lift) guna menghasilkan rekomendasi preskriptif penetapan harga dan paket bundling kasir berbasis bukti empiris.")
    ]
    top_pos = 1.40
    for idx, (t_lead, t_body) in enumerate(tuj_points):
        card = add_card(s5, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.50))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r_num = p.add_run()
        r_num.text = f"Tujuan {idx+1}:\n"
        r_num.font.name = FONT_NAME
        r_num.font.size = Pt(13)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_UNTAR_RED
        
        r_l = p.add_run()
        r_l.text = t_lead + ": "
        r_l.font.name = FONT_NAME
        r_l.font.size = Pt(12)
        r_l.font.bold = True
        r_l.font.color.rgb = COLOR_TEXT_DARK
        
        r_b = p.add_run()
        r_b.text = t_body
        r_b.font.name = FONT_NAME
        r_b.font.size = Pt(11.5)
        r_b.font.bold = False
        r_b.font.color.rgb = COLOR_TEXT_DARK
        top_pos += 1.70

    # -------------------------------------------------------------
    # SLIDE 6: Batasan Penelitian
    # -------------------------------------------------------------
    s6 = add_base_slide("Batasan Penelitian")
    
    bat_items = [
        ("Objek Penelitian Khusus:", "Dikhususkan pada gerai Crema Coffee Gandaria (MAIIN Complex, Jakarta Selatan); hasil perancangan tidak merepresentasikan seluruh industri F&B."),
        ("Mekanisme Data POS:", "Data transaksi diperoleh murni dari ekspor berkas sistem POS YouTap (.csv/.xlsx) secara batch; tidak terintegrasi langsung dengan database atau API YouTap."),
        ("Cakupan Periode Data:", "Menggunakan data historis transaksi penjualan selama satu tahun penuh (23 Agustus 2025 – 24 Agustus 2026), mencakup 7.933 nota transaksi dan 10.882 baris penjualan."),
        ("Sifat Analisis Sistem:", "Dashboard dikembangkan untuk monitoring dan analisis diagnostik/preskriptif historis; tidak mencakup peramalan (forecasting) maupun optimasi otomatis."),
        ("Perlakuan 'INPUT MANUAL':", "Entri teks manual kasir (14,6% data) tetap dihitung dalam total omzet moneter, namun dikecualikan dari pemetaan Menu Engineering Matrix katalog resmi."),
        ("Technology Stack Open-Source:", "Perangkat lunak yang digunakan meliputi bahasa Python 3.12, basis data PostgreSQL, framework Streamlit, dan pustaka grafik Plotly.")
    ]
    
    # 2 columns x 3 rows
    for idx, (b_lead, b_body) in enumerate(bat_items):
        col = idx % 2
        row = idx // 2
        l = 0.92 if col == 0 else 6.82
        t = 1.35 + row * 1.70
        card = add_card(s6, Inches(l), Inches(t), Inches(5.6), Inches(1.55))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r_num = p.add_run()
        r_num.text = f"Batasan {idx+1}:\n"
        r_num.font.name = FONT_NAME
        r_num.font.size = Pt(11.5)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_UNTAR_RED
        
        r_l = p.add_run()
        r_l.text = b_lead + " "
        r_l.font.name = FONT_NAME
        r_l.font.size = Pt(11)
        r_l.font.bold = True
        r_l.font.color.rgb = COLOR_TEXT_DARK
        
        r_b = p.add_run()
        r_b.text = b_body
        r_b.font.name = FONT_NAME
        r_b.font.size = Pt(10.5)
        r_b.font.bold = False
        r_b.font.color.rgb = COLOR_TEXT_DARK

    # -------------------------------------------------------------
    # SLIDE 7: Data Penelitian
    # -------------------------------------------------------------
    s7 = add_base_slide("Data Penelitian & Karakteristik Transaksi Riil")
    
    # Left: Summary Table
    card_dt = add_card(s7, Inches(0.92), Inches(1.30), Inches(5.8), Inches(5.2), title="Parameter Dataset Historis Kasir")
    tf_dt = card_dt.text_frame
    
    add_bullet(tf_dt, "Sumber Data Primer:", "Ekspor riwayat transaksi Point of Sale (POS) YouTap", size=11, space_before=4)
    add_bullet(tf_dt, "Periode Pengamatan:", "1 Tahun Penuh (23 Agustus 2025 s.d. 24 Agustus 2026)", size=11, space_before=3)
    add_bullet(tf_dt, "Total Transaksi Unik:", "7.933 nota pesanan pelanggan (Order ID)", size=11, space_before=3)
    add_bullet(tf_dt, "Total Baris Rincian:", "10.882 baris data transaksi penjualan", size=11, space_before=3)
    add_bullet(tf_dt, "Total Omzet Moneter:", "Rp192.212.010 bruto sepanjang periode observasi", size=11, space_before=3)
    add_bullet(tf_dt, "Portofolio Produk:", "77 varian menu aktif (Coffee, Non-Coffee, Food, Mineral)", size=11, space_before=3)
    add_bullet(tf_dt, "Anomali 1 - Input Manual:", "1.650 baris (14,6%) berlabel 'INPUT MANUAL' karena kasir mengetik teks bebas saat rush hour antrean padat", size=11, space_before=3)
    add_bullet(tf_dt, "Anomali 2 - Disparitas Harga:", "648 baris mengalami disparitas harga satuan akibat salah pengetikan nominal di mesin kasir", size=11, space_before=3)
    add_bullet(tf_dt, "Solusi Rekonsiliasi ETL:", "Flagging boolean is_manual_name dan rekalkulasi price_per_unit = subtotal / qty agar omzet tetap akurat 100%", size=11, space_before=3)
    
    # Right: Embedded Image (Dataset Sample image31.png)
    img_sample = os.path.join(media_dir, 'image31.png')
    if os.path.exists(img_sample):
        c_img = add_card(s7, Inches(6.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Contoh Dataset Mentah POS YouTap (Gambar L8.1)")
        s7.shapes.add_picture(img_sample, Inches(7.05), Inches(1.75), Inches(5.24), Inches(4.5))

    # -------------------------------------------------------------
    # SLIDE 8: Metodologi Penelitian
    # -------------------------------------------------------------
    s8 = add_base_slide("Metodologi Penelitian & Prosedur Sistem (ISO 5807)")
    
    c_m_left = add_card(s8, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Alur Prosedur Penelitian Sistematis")
    tf_m = c_m_left.text_frame
    add_bullet(tf_m, "1. Identifikasi & Analisis Masalah:", "Wawancara pemilik usaha dan identifikasi keterbatasan retensi 1 bulan sistem POS YouTap.", size=10.5, space_before=4)
    add_bullet(tf_m, "2. Perancangan Basis Data:", "Pemodelan dimensional skema bintang (Star Schema) pada PostgreSQL memisahkan tabel fakta dan dimensi.", size=10.5, space_before=3)
    add_bullet(tf_m, "3. Pengembangan Pipeline ETL:", "Ekstraksi berkas CSV, pembersihan data manual (flagging), rekalkulasi harga, dan pemuatan ke database.", size=10.5, space_before=3)
    add_bullet(tf_m, "4. Pemodelan Logika Analitik:", "Formulasi perhitungan 5 KPI, matriks 4 kuadran Kasavana-Smith, dan penambangan aturan asosiasi Apriori.", size=10.5, space_before=3)
    add_bullet(tf_m, "5. Perancangan Antarmuka Web:", "Penyusunan kode dashboard interaktif 4 modul menggunakan framework Streamlit dan grafik Plotly.", size=10.5, space_before=3)
    add_bullet(tf_m, "6. Pengujian & Evaluasi:", "Pengujian fungsionalitas metode Black Box Testing dan demonstrasi evaluasi langsung bersama pemilik Crema Coffee.", size=10.5, space_before=3)
    
    # Right: Cross-functional flowchart (image14.png)
    img_flow = os.path.join(media_dir, 'image14.png')
    if os.path.exists(img_flow):
        add_card(s8, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), title="Flowchart Keseluruhan Sistem (Gambar 2.5)")
        s8.shapes.add_picture(img_flow, Inches(6.75), Inches(1.75), Inches(5.54), Inches(4.55))

    # -------------------------------------------------------------
    # SLIDE 9: Metodologi Prototyping
    # -------------------------------------------------------------
    s9 = add_base_slide("Metodologi Pengembangan Sistem: Model Prototyping")
    
    img_proto = os.path.join(media_dir, 'image4.png')
    if os.path.exists(img_proto):
        add_card(s9, Inches(0.92), Inches(1.30), Inches(5.2), Inches(5.2), title="Model Prototype Pressman & Maxim (Gambar 2.1)")
        s9.shapes.add_picture(img_proto, Inches(1.05), Inches(1.80), Inches(4.94), Inches(4.5))
        
    c_p_right = add_card(s9, Inches(6.32), Inches(1.30), Inches(6.1), Inches(5.2), title="Penerapan 5 Tahapan Iteratif pada Crema Coffee")
    tf_pr = c_p_right.text_frame
    add_bullet(tf_pr, "1. Communication (Komunikasi Awal):", "Dialog mendalam dengan pemilik kedai untuk menggali kendala POS, target KPI bulanan, dan kebutuhan visualisasi matriks menu.", size=10.5, space_before=4)
    add_bullet(tf_pr, "2. Quick Plan (Perencanaan Cepat):", "Menetapkan arsitektur terintegrasi, spesifikasi kebutuhan fungsional, pemilihan teknologi (Python, PostgreSQL, Streamlit), dan jadwal iterasi.", size=10.5, space_before=3)
    add_bullet(tf_pr, "3. Modeling Quick Design (Perancangan Cepat):", "Merancang skema bintang data warehouse (1 tabel fakta, 4 dimensi) serta wireframe tata letak antarmuka 4 modul dashboard.", size=10.5, space_before=3)
    add_bullet(tf_pr, "4. Construction of Prototype (Konstruksi Purwarupa):", "Membangun basis data PostgreSQL, menulis skrip otomatisasi ETL Python, serta mengkodekan logika analitik dan visualisasi Streamlit.", size=10.5, space_before=3)
    add_bullet(tf_pr, "5. Deployment, Delivery & Feedback:", "Menyerahkan purwarupa untuk diuji coba langsung oleh pemilik usaha; umpan balik digunakan untuk menyempurnakan filter dan visualisasi.", size=10.5, space_before=3)

    # -------------------------------------------------------------
    # SLIDE 10: Arsitektur Sistem
    # -------------------------------------------------------------
    s10 = add_base_slide("Arsitektur Sistem Business Intelligence Terintegrasi")
    
    arch_steps = [
        ("Layer 1: Data Source", "Mesin POS YouTap (Tablet Android)", "Menangkap transaksi kasir harian dan mengekspor file berkas transaksi mentah (.csv/.xlsx) secara berkala (batch processing)."),
        ("Layer 2: Staging & ETL", "Pipeline Python & pustaka pandas", "Mengekstrak berkas, memvalidasi kolom, merekonsiliasi anomali input manual, normalisasi harga satuan, dan menghitung estimasi HPP."),
        ("Layer 3: Data Storage", "PostgreSQL Data Warehouse", "Menyimpan data terstruktur ke dalam Skema Bintang (Fact Table sentral dikelilingi 4 Dimensi) untuk kecepatan kueri OLAP."),
        ("Layer 4: Business Analytics", "Analytical Computation Engine", "Mengeksekusi perhitungan 5 KPI operasional, matriks Rekayasa Menu Kasavana-Smith, dan algoritma penambangan asosiasi Apriori."),
        ("Layer 5: Presentation Layer", "Dashboard Web Streamlit & Plotly", "Menyajikan antarmuka visual interaktif multi-page yang responsif terhadap penyaringan waktu, kategori, dan parameter pengguna.")
    ]
    top_pos = 1.30
    for idx, (layer_name, tech_name, desc) in enumerate(arch_steps):
        card = add_card(s10, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(0.95))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r1 = p.add_run()
        r1.text = f"[{layer_name}] "
        r1.font.name = FONT_NAME
        r1.font.size = Pt(11.5)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = tech_name + " — "
        r2.font.name = FONT_NAME
        r2.font.size = Pt(11.5)
        r2.font.bold = True
        r2.font.color.rgb = COLOR_TEXT_DARK
        
        r3 = p.add_run()
        r3.text = desc
        r3.font.name = FONT_NAME
        r3.font.size = Pt(11)
        r3.font.bold = False
        r3.font.color.rgb = COLOR_TEXT_DARK
        top_pos += 1.05

    # -------------------------------------------------------------
    # SLIDE 11: ETL (Extract, Transform, Load)
    # -------------------------------------------------------------
    s11 = add_base_slide("Pipeline ETL Pembersihan & Pemuatan Data")
    
    c_etl_l = add_card(s11, Inches(0.92), Inches(1.30), Inches(5.8), Inches(5.2), title="Aktivitas Kunci Pipeline ETL Otomatis")
    tf_etl = c_etl_l.text_frame
    add_bullet(tf_etl, "1. Tahap Extract (Ekstraksi):", "Membaca berkas ekspor YouTap (.csv/.xlsx); memvalidasi struktur nama kolom wajib (Order ID, Tanggal, Jam, Menu, Qty, Harga, Subtotal, Pembayaran).", size=10.5, space_before=4)
    add_bullet(tf_etl, "2. Tahap Transform - Rekonsiliasi Manual:", "Menambahkan atribut boolean is_manual_name = True pada 1.650 baris teks bebas agar total omzet moneter Rp192,2 juta tetap utuh tanpa merusak katalog produk master.", size=10.5, space_before=3)
    add_bullet(tf_etl, "3. Tahap Transform - Normalisasi Harga:", "Menghitung ulang price_per_unit = subtotal / quantity pada 648 baris transaksi yang mengalami disparitas harga satuan.", size=10.5, space_before=3)
    add_bullet(tf_etl, "4. Tahap Transform - Feature Engineering:", "Mengekstrak dimensi kalender (hour, shift, day_name, is_weekend) dan pengelompokan 4 kategori menu utama.", size=10.5, space_before=3)
    add_bullet(tf_etl, "5. Tahap Transform - Integrasi HPP:", "Menggabungkan estimasi biaya bahan baku (food cost) per resep standar untuk menghitung margin kontribusi laba kotor.", size=10.5, space_before=3)
    add_bullet(tf_etl, "6. Tahap Load (Pemuatan):", "Memasukkan data bersih ke tabel dimensi (dim_date, dim_time, dim_product, dim_payment) lalu memuat tabel fakta (fact_sales) di PostgreSQL.", size=10.5, space_before=3)
    
    img_etl = os.path.join(media_dir, 'image30.png')
    if os.path.exists(img_etl):
        add_card(s11, Inches(6.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Diagram Alur Proses ETL (Gambar L7.1)")
        s11.shapes.add_picture(img_etl, Inches(7.05), Inches(1.75), Inches(5.24), Inches(4.5))

    # -------------------------------------------------------------
    # SLIDE 12: Perancangan Data Warehouse
    # -------------------------------------------------------------
    s12 = add_base_slide("Perancangan Data Warehouse: Skema Bintang (Star Schema)")
    
    c_dw_l = add_card(s12, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Karakteristik Skema Bintang (Ralph Kimball)")
    tf_dw = c_dw_l.text_frame
    add_bullet(tf_dw, "Pendekatan Bottom-Up Kimball:", "Berorientasi langsung pada proses bisnis transaksi kasir gerai kopi Crema Coffee; menghasilkan struktur sederhana dan kueri analitik cepat.", size=10.5, space_before=4)
    add_bullet(tf_dw, "Tabel Fakta Sentral (fact_sales):", "Menyimpan ukuran metrik kuantitatif transaksi pada grain item per nota:", size=10.5, space_before=3)
    add_bullet(tf_dw, "  - Measures:", "quantity, unit_price, subtotal, cost_per_unit, gross_profit", size=10, space_before=2)
    add_bullet(tf_dw, "  - Foreign Keys:", "date_id, time_id, product_id, payment_id", size=10, space_before=2)
    add_bullet(tf_dw, "Tabel Dimensi (Dimension Tables):", "4 dimensi teks yang mengelilingi fakta tanpa tabel perantara:", size=10.5, space_before=3)
    add_bullet(tf_dw, "  - dim_date:", "full_date, day, month, year, quarter, day_name, is_weekend", size=10, space_before=2)
    add_bullet(tf_dw, "  - dim_time:", "time_value, hour, minute, shift_name, is_rush_hour", size=10, space_before=2)
    add_bullet(tf_dw, "  - dim_product:", "product_name, category, base_price, estimated_cost, is_manual_name", size=10, space_before=2)
    add_bullet(tf_dw, "  - dim_payment:", "payment_method, payment_category, transaction_status", size=10, space_before=2)
    add_bullet(tf_dw, "Keunggulan Operasional:", "Menghindari snowflake normalisasi hierarkis yang memicu join lambat, mendukung responsivitas dashboard.", size=10.5, space_before=3)
    
    img_star = os.path.join(media_dir, 'image17.png')
    if os.path.exists(img_star):
        add_card(s12, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), title="Perancangan Basis Data Star Schema (Gambar 2.8)")
        s12.shapes.add_picture(img_star, Inches(6.75), Inches(1.75), Inches(5.54), Inches(4.55))

    # -------------------------------------------------------------
    # SLIDE 13: Logical Data Model
    # -------------------------------------------------------------
    s13 = add_base_slide("Logical Data Model (LDM) & Struktur Relasi Tabel")
    
    c_ldm_l = add_card(s13, Inches(0.92), Inches(1.30), Inches(5.6), Inches(5.2), title="Kardinalitas & Integritas Referensial")
    tf_ldm_l = c_ldm_l.text_frame
    add_bullet(tf_ldm_l, "Struktur Relasi 1-ke-Banyak (1:N):", "Satu rekaman dalam tabel dimensi dapat terhubung ke banyak transaksi dalam tabel fakta:", size=11, space_before=4)
    add_bullet(tf_ldm_l, "  1. dim_date (1) -> fact_sales (N)", "Relasi via date_id (Primary Key ke Foreign Key)", size=10.5, space_before=4)
    add_bullet(tf_ldm_l, "  2. dim_time (1) -> fact_sales (N)", "Relasi via time_id (Primary Key ke Foreign Key)", size=10.5, space_before=4)
    add_bullet(tf_ldm_l, "  3. dim_product (1) -> fact_sales (N)", "Relasi via product_id (Primary Key ke Foreign Key)", size=10.5, space_before=4)
    add_bullet(tf_ldm_l, "  4. dim_payment (1) -> fact_sales (N)", "Relasi via payment_id (Primary Key ke Foreign Key)", size=10.5, space_before=4)
    add_bullet(tf_ldm_l, "Integritas Data:", "Penerapan Foreign Key Constraint menjamin konsistensi kueri agregasi OLAP tanpa rekaman yatim (orphan rows).", size=10.5, space_before=6)
    add_bullet(tf_ldm_l, "Kinerja Indeksasi:", "Setiap foreign key pada fact_sales dibuatkan indeks B-Tree pada PostgreSQL untuk mempercepat penyaringan dashboard.", size=10.5, space_before=4)
    
    c_ldm_r = add_card(s13, Inches(6.72), Inches(1.30), Inches(5.7), Inches(5.2), title="Struktur Atribut & Tipe Data")
    tf_ldm_r = c_ldm_r.text_frame
    add_bullet(tf_ldm_r, "Tabel fact_sales (Grain: Item Transaksi):", "", size=11, space_before=4)
    add_bullet(tf_ldm_r, "  - sales_id (PK):", "BIGSERIAL NOT NULL", size=10, space_before=2)
    add_bullet(tf_ldm_r, "  - order_id:", "VARCHAR(50) NOT NULL (ID Nota Transaksi POS)", size=10, space_before=2)
    add_bullet(tf_ldm_r, "  - date_id, time_id, product_id, payment_id:", "INTEGER (FKs)", size=10, space_before=2)
    add_bullet(tf_ldm_r, "  - quantity (INT), unit_price (NUMERIC(12,2)):", "Harga riil per unit", size=10, space_before=2)
    add_bullet(tf_ldm_r, "  - subtotal, cost_per_unit, gross_profit:", "Ukuran finansial", size=10, space_before=2)
    add_bullet(tf_ldm_r, "Tabel Dimensi Utama:", "", size=11, space_before=6)
    add_bullet(tf_ldm_r, "  - dim_product:", "product_id (PK), product_name, category, is_manual_name (BOOL)", size=10, space_before=2)
    add_bullet(tf_ldm_r, "  - dim_date & dim_time:", "Surrogate keys (date_id, time_id) dengan atribut waktu granular", size=10, space_before=2)
    add_bullet(tf_ldm_r, "  - dim_payment:", "payment_id (PK), payment_method, payment_category", size=10, space_before=2)

    # -------------------------------------------------------------
    # SLIDE 14: KPI Dashboard
    # -------------------------------------------------------------
    s14 = add_base_slide("Key Performance Indicators (KPI Dashboard)")
    
    kpis = [
        ("KPI-01: Total Revenue (Omzet Penjualan Bruto)", "Sum(Quantity x Unit Price)", "Rp (Moneter)", "Mengukur akumulasi penerimaan kotor moneter dari seluruh transaksi kasir sepanjang periode pengamatan (Rp192.212.010)."),
        ("KPI-02: Total Orders (Volume Nota Transaksi)", "Count Distinct(Order ID)", "Nota Pesanan", "Menghitung total frekuensi kunjungan pesanan unik pelanggan yang terlayani (7.933 transaksi)."),
        ("KPI-03: Average Order Value / AOV (Rata-rata Transaksi)", "Total Revenue / Total Orders", "Rp / Nota", "Mengevaluasi rata-rata pengeluaran konsumen per kunjungan nota untuk mengukur daya beli pelanggan."),
        ("KPI-04: Basket Size (Ukuran Keranjang Belanja)", "Total Items Sold / Total Orders", "Item / Nota", "Mengukur rata-rata jumlah item fisik yang dibeli per nota (mengevaluasi target mitra: 1 pelanggan = 3 item)."),
        ("KPI-05: Total Items Sold (Kuantitas Produk Terjual)", "Sum(Quantity)", "Item Fisik", "Menghitung perputaran volume fisik seluruh unit produk yang berhasil terjual di gerai (10.882 item).")
    ]
    top_pos = 1.30
    for idx, (k_name, k_form, k_unit, k_desc) in enumerate(kpis):
        card = add_card(s14, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(0.95))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r1 = p.add_run()
        r1.text = k_name + "\n"
        r1.font.name = FONT_NAME
        r1.font.size = Pt(11.5)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = f"Formula: {k_form}  |  Satuan: {k_unit}  —  "
        r2.font.name = FONT_NAME
        r2.font.size = Pt(11)
        r2.font.bold = True
        r2.font.color.rgb = COLOR_TEXT_DARK
        
        r3 = p.add_run()
        r3.text = k_desc
        r3.font.name = FONT_NAME
        r3.font.size = Pt(10.5)
        r3.font.bold = False
        r3.font.color.rgb = COLOR_TEXT_DARK
        top_pos += 1.05

    # -------------------------------------------------------------
    # SLIDE 15: Business Performance Analysis
    # -------------------------------------------------------------
    s15 = add_base_slide("Business Performance Analysis (Modul Overview)")
    
    c_bp_l = add_card(s15, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Fokus Analisis Kinerja Bisnis")
    tf_bp = c_bp_l.text_frame
    add_bullet(tf_bp, "Pemantauan Tren Omzet Harian & Bulanan:", "Visualisasi grafik garis (line chart) menyajikan histori omzet terhadap target bulanan manajemen (Rp25–30 juta) untuk mendeteksi deviasi performa.", size=10.5, space_before=4)
    add_bullet(tf_bp, "Evaluasi Fluktuasi Nilai AOV:", "Memantau pergerakan nilai rata-rata belanja per nota sepanjang waktu; mengevaluasi dampak program promosi terhadap daya beli konsumen.", size=10.5, space_before=4)
    add_bullet(tf_bp, "Distribusi Kontribusi per Kategori Menu:", "Mengukur proporsi kontribusi omzet antara kategori Coffee, Non-Coffee, Food/Snack, dan Mineral/Water guna mengidentifikasi lini penopang laba.", size=10.5, space_before=4)
    add_bullet(tf_bp, "Penyaringan Multi-Dimensi Fleksibel:", "Pemilik dapat memfilter data berdasarkan rentang tanggal kalender, kategori produk, atau metode pembayaran secara dinamis.", size=10.5, space_before=4)
    
    img_ov = os.path.join(media_dir, 'image18.png')
    if os.path.exists(img_ov):
        add_card(s15, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), title="Rancangan Antarmuka Modul Overview (Gambar 2.9)")
        s15.shapes.add_picture(img_ov, Inches(6.75), Inches(1.75), Inches(5.54), Inches(4.55))

    # -------------------------------------------------------------
    # SLIDE 16: Customer Behavior Analysis
    # -------------------------------------------------------------
    s16 = add_base_slide("Customer Behavior Analysis: Karakteristik Perilaku Konsumen")
    
    c_cb_1 = add_card(s16, Inches(0.92), Inches(1.35), Inches(11.5), Inches(1.60), title="1. Peak Hour Analysis (Distribusi Jam Sibuk Transaksi)")
    tf_cb1 = c_cb_1.text_frame
    add_bullet(tf_cb1, "Karakteristik Olahraga:", "Distribusi waktu transaksi (10:00 s.d. 22:00) menunjukkan lonjakan tajam pada jam jeda dan pasca-penyewaan lapangan basket & mini soccer (pukul 13:00–15:00 dan 19:00–21:00).", size=11, space_before=3)
    add_bullet(tf_cb1, "Tindakan Manajerial:", "Mengatur jadwal kerja barista, mempersiapkan bahan baku siap saji sebelum rush hour, dan menghindari waktu perbaikan mesin saat jam sibuk.", size=11, space_before=3)
    
    c_cb_2 = add_card(s16, Inches(0.92), Inches(3.10), Inches(11.5), Inches(1.60), title="2. Weekday vs. Weekend Analysis (Dinamika Hari Kerja vs Akhir Pekan)")
    tf_cb2 = c_cb_2.text_frame
    add_bullet(tf_cb2, "Fenomena Event-Driven:", "Volume transaksi akhir pekan (Sabtu & Minggu) mendominasi secara signifikan karena ramainya turnamen dan rekreasi keluarga di MAIIN Complex, sedangkan weekdays mencatatkan penurunan drastis.", size=11, space_before=3)
    add_bullet(tf_cb2, "Tindakan Manajerial:", "Merancang program promosi khusus 'Weekday Coffee Break' untuk mendongkrak transaksi hari kerja dan paket rombongan turnamen saat akhir pekan.", size=11, space_before=3)
    
    c_cb_3 = add_card(s16, Inches(0.92), Inches(4.85), Inches(11.5), Inches(1.60), title="3. Payment Method Preference (Preferensi Metode Pembayaran)")
    tf_cb3 = c_cb_3.text_frame
    add_bullet(tf_cb3, "Adopsi Pembayaran Nontunai:", "Lebih dari 70% transaksi diselesaikan menggunakan QRIS, disusul pembayaran tunai dan kartu debit/transfer bank.", size=11, space_before=3)
    add_bullet(tf_cb3, "Tindakan Manajerial:", "Mempercepat antrean kasir dengan memprioritaskan kasir nontunai dan meminimalkan selisih kas fisik laci kasir saat tutup buku harian.", size=11, space_before=3)

    # -------------------------------------------------------------
    # SLIDE 17: Menu Engineering Matrix
    # -------------------------------------------------------------
    s17 = add_base_slide("Menu Engineering Matrix: Kasavana-Smith (1982/1990)")
    
    c_me_l = add_card(s17, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Formulasi Matematis & 4 Kuadran Klasifikasi")
    tf_me = c_me_l.text_frame
    add_bullet(tf_me, "Tingkat Popularitas (Menu Mix %):", "PI_i = (Q_i / Sum(Q)) x 100%", size=10.5, space_before=3)
    add_bullet(tf_me, "Ambang Batas Popularitas (Hurdle Rate 70%):", "PI_bench = (1 / n) x 70% (n = 77 menu aktif)", size=10.5, space_before=2)
    add_bullet(tf_me, "Margin Kontribusi Satuan:", "CM_i = P_i - C_i (Harga Jual katalog dikurangi Estimasi HPP)", size=10.5, space_before=2)
    add_bullet(tf_me, "Ambang Batas Rata-rata Margin:", "CM_avg = Sum(Q_i x CM_i) / Sum(Q_i)", size=10.5, space_before=2)
    add_bullet(tf_me, "Empat Kuadran Strategis:", "", size=11, space_before=4)
    add_bullet(tf_me, "1. Stars (Popularitas Tinggi, Margin Tinggi):", "Menu unggulan -> Pertahankan kualitas, porsi konsisten, visibilitas utama.", size=10, space_before=1)
    add_bullet(tf_me, "2. Plowhorses (Popularitas Tinggi, Margin Rendah):", "Favorit tapi laba tipis -> Naikkan harga bertahap, pasangkan dg Puzzle.", size=10, space_before=1)
    add_bullet(tf_me, "3. Puzzles (Popularitas Rendah, Margin Tinggi):", "Laba tebal kurang laku -> Promosikan aktif, jadikan jangkar bundling.", size=10, space_before=1)
    add_bullet(tf_me, "4. Dogs (Popularitas Rendah, Margin Rendah):", "Kurang laku & laba tipis -> Evaluasi eliminasi atau efisiensi bahan.", size=10, space_before=1)
    
    img_me = os.path.join(media_dir, 'image19.png')
    if os.path.exists(img_me):
        add_card(s17, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), title="Rancangan Modul Menu Performance (Gambar 2.10)")
        s17.shapes.add_picture(img_me, Inches(6.75), Inches(1.75), Inches(5.54), Inches(4.55))

    # -------------------------------------------------------------
    # SLIDE 18: Market Basket Analysis
    # -------------------------------------------------------------
    s18 = add_base_slide("Market Basket Analysis: Algoritma Apriori (Agrawal & Srikant)")
    
    c_mba_l = add_card(s18, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Parameter Aturan Asosiasi & Sinergi Kuadran")
    tf_mba = c_mba_l.text_frame
    add_bullet(tf_mba, "1. Support (Frekuensi Kemunculan Bersama):", "Support(A => B) = P(A n B) = Count(A, B) / Total Nota (7.933)", size=10.5, space_before=3)
    add_bullet(tf_mba, "2. Confidence (Kepastian Pembelian B jika A Dibeli):", "Confidence(A => B) = P(B|A) = Support(A U B) / Support(A)", size=10.5, space_before=3)
    add_bullet(tf_mba, "3. Lift Ratio (Kekuatan Hubungan Asosiasi):", "Lift(A => B) = Confidence(A => B) / Support(B) = P(A n B) / (P(A) x P(B))", size=10.5, space_before=3)
    add_bullet(tf_mba, "Kriteria Keabsahan Aturan Asosiasi:", "Nilai Lift > 1,0 mengonfirmasi korelasi positif yang saling menguatkan secara statistik (bukan kebetulan semata).", size=10.5, space_before=4)
    add_bullet(tf_mba, "Integrasi Sinergis Dual-Analytics:", "Aturan asosiasi Apriori difilter berdasarkan kuadran Kasavana-Smith: Menu Plowhorse (volume tinggi) dipaketkan dengan menu Puzzle (margin tebal) yang bernilai Lift > 1,0 untuk menaikkan AOV dan margin kotor.", size=10.5, space_before=4)
    
    img_mba = os.path.join(media_dir, 'image20.png')
    if os.path.exists(img_mba):
        add_card(s18, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), title="Rancangan Modul Market Basket Analysis (Gambar 2.11)")
        s18.shapes.add_picture(img_mba, Inches(6.75), Inches(1.75), Inches(5.54), Inches(4.55))

    # -------------------------------------------------------------
    # SLIDE 19: Perancangan Antarmuka Dashboard
    # -------------------------------------------------------------
    s19 = add_base_slide("Perancangan Antarmuka Dashboard (4 Modul Streamlit)")
    
    # 4 quadrants grid with cards
    mods = [
        ("1. Modul Overview (Gambar 2.9):", "Pusat kendali eksekutif yang menyajikan 5 kartu KPI utama, grafik tren omzet harian & bulanan, preferensi metode bayar, dan filter rentang tanggal.", os.path.join(media_dir, 'image18.png')),
        ("2. Modul Menu Performance (Gambar 2.10):", "Scatter plot interaktif 4 kuadran Kasavana-Smith dengan garis ambang popularitas 70% dan rata-rata margin, serta tabel menu fast/slow moving.", os.path.join(media_dir, 'image19.png')),
        ("3. Modul Market Basket Analysis (Gambar 2.11):", "Graf jaringan interaktif kombinasi produk antarmenu, slider batas Support dan Confidence, serta tabel rekomendasi paket promosi bundling.", os.path.join(media_dir, 'image20.png')),
        ("4. Modul Data Management (Gambar 2.12):", "Formulir pengunggahan file CSV/XLSX transaksi kasir baru, panel log eksekusi validasi ETL otomatis, dan tabel audit pembersihan data.", os.path.join(media_dir, 'image21.png'))
    ]
    
    for idx, (m_title, m_desc, img_p) in enumerate(mods):
        col = idx % 2
        row = idx // 2
        l = 0.92 if col == 0 else 6.82
        t = 1.35 + row * 2.60
        card = add_card(s19, Inches(l), Inches(t), Inches(5.6), Inches(2.45))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r1 = p.add_run()
        r1.text = m_title + "\n"
        r1.font.name = FONT_NAME
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = m_desc
        r2.font.name = FONT_NAME
        r2.font.size = Pt(10)
        r2.font.bold = False
        r2.font.color.rgb = COLOR_TEXT_DARK
        
        if os.path.exists(img_p):
            s19.shapes.add_picture(img_p, Inches(l + 0.15), Inches(t + 0.95), Inches(5.3), Inches(1.4))

    # -------------------------------------------------------------
    # SLIDE 20: Rencana Implementasi
    # -------------------------------------------------------------
    s20 = add_base_slide("Rencana Implementasi & Jadwal Penelitian (Bab 3)")
    
    c_ri_l = add_card(s20, Inches(0.92), Inches(1.30), Inches(5.5), Inches(5.2), title="Tahapan Rencana Waktu Pengembangan")
    tf_ri = c_ri_l.text_frame
    add_bullet(tf_ri, "Bulan 1 - Identifikasi Masalah & Studi Literatur:", "Wawancara pemilik Crema Coffee, observasi alur kasir, telaah landasan teori BI, DWH, Kasavana-Smith, dan Apriori.", size=10, space_before=3)
    add_bullet(tf_ri, "Bulan 1–2 - Pengumpulan & Ekstraksi Data Kasir:", "Penarikan berkas transaksi penjualan tahunan dari sistem POS YouTap gerai Crema Coffee.", size=10, space_before=3)
    add_bullet(tf_ri, "Bulan 2–3 - Analisis Kebutuhan & Perancangan DWH:", "Perumusan 5 KPI operasional gerai dan perancangan skema bintang pada PostgreSQL.", size=10, space_before=3)
    add_bullet(tf_ri, "Bulan 3–4 - Pengembangan Pipeline ETL Python:", "Penulisan skrip pembersihan 1.650 baris data manual, normalisasi disparitas harga, dan pemuatan ke database.", size=10, space_before=3)
    add_bullet(tf_ri, "Bulan 4–5 - Pemrograman Modul Analitik & Dashboard:", "Pemrograman kueri OLAP, engine kuadran Kasavana-Smith, algoritma Apriori, dan antarmuka web Streamlit.", size=10, space_before=3)
    add_bullet(tf_ri, "Bulan 5–6 - Pengujian Fungsionalitas & Evaluasi:", "Pengujian Black Box Testing seluruh modul dan demonstrasi langsung bersama pemilik Crema Coffee.", size=10, space_before=3)
    add_bullet(tf_ri, "Bulan 6 - Penyusunan Laporan Akhir Skripsi:", "Dokumentasi hasil evaluasi sistem dan penyusunan naskah skripsi lengkap.", size=10, space_before=3)
    
    img_time = os.path.join(media_dir, 'image23.png')
    if os.path.exists(img_time):
        add_card(s20, Inches(6.62), Inches(1.30), Inches(5.8), Inches(5.2), title="Jadwal Rencana Waktu Pengembangan (Gambar 3.2)")
        s20.shapes.add_picture(img_time, Inches(6.75), Inches(1.75), Inches(5.54), Inches(4.55))

    # -------------------------------------------------------------
    # SLIDE 21: Penutup
    # -------------------------------------------------------------
    s21 = add_base_slide("Penutup: Ringkasan Kontribusi Penelitian")
    
    conts = [
        ("Solusi Keterbatasan POS Pihak Ketiga:", "Menghasilkan arsitektur data warehouse mandiri berbasis Star Schema pada PostgreSQL yang membebaskan mitra dari keterikatan vendor (vendor lock-in) dan batasan retensi data 1 bulan POS YouTap."),
        ("Rekonsiliasi Data Kasir Riil Adaptif:", "Pipeline ETL Python berhasil merekonsiliasi 14,6% data transaksi input manual dan disparitas harga saat rush hour antrean padat tanpa mengorbankan keakuratan total omzet bruto Rp192.212.010."),
        ("Integrasi Dual-Analytics Terpadu:", "Menggabungkan matriks profitabilitas Kasavana-Smith dengan aturan asosiasi keranjang belanja Apriori, mentransformasi penataan portofolio menu dan paket promosi bundling dari intuisi subjektif menjadi berbasis data empiris."),
        ("Pemberdayaan UMKM Rendah Biaya:", "Menyediakan platform Business Intelligence interaktif berbasis teknologi open-source (Python, PostgreSQL, Streamlit) yang dapat diadopsi UMKM F&B secara mandiri tanpa beban biaya lisensi berbayar.")
    ]
    top_pos = 1.35
    for idx, (c_lead, c_desc) in enumerate(conts):
        card = add_card(s21, Inches(0.92), Inches(top_pos), Inches(11.5), Inches(1.20))
        tf = card.text_frame
        p = tf.paragraphs[0]
        r1 = p.add_run()
        r1.text = f"Kontribusi {idx+1}: "
        r1.font.name = FONT_NAME
        r1.font.size = Pt(12)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_UNTAR_RED
        
        r2 = p.add_run()
        r2.text = c_lead + " "
        r2.font.name = FONT_NAME
        r2.font.size = Pt(12)
        r2.font.bold = True
        r2.font.color.rgb = COLOR_TEXT_DARK
        
        r3 = p.add_run()
        r3.text = c_desc
        r3.font.name = FONT_NAME
        r3.font.size = Pt(11)
        r3.font.bold = False
        r3.font.color.rgb = COLOR_TEXT_DARK
        top_pos += 1.35

    # -------------------------------------------------------------
    # SLIDE 22: Closing Slide (Slide 4 style from template)
    # -------------------------------------------------------------
    layout_title = prs.slides[0].slide_layout
    s22 = prs.slides.add_slide(layout_title)
    
    # Apply background image from slide 4
    bg_img_path = 'template_assets/bg_slide_4_1.jpg'
    if os.path.exists(bg_img_path):
        s22.shapes.add_picture(bg_img_path, Inches(0), Inches(0), prs.slide_width, prs.slide_height)
        
    # Title & Subtitle box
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
    p2.text = "Sidang Proposal Skripsi — Program Studi Sistem Informasi\nFakultas Teknologi Informasi, Universitas Tarumanagara"
    p2.font.name = FONT_NAME
    p2.font.size = Pt(20)
    p2.font.color.rgb = COLOR_WHITE
    p2.alignment = PP_ALIGN.LEFT
    p2.space_before = Pt(14)
    
    # Save output
    local_out = r"c:\SKRIPSI\crema\PPT_Proposal_Skripsi_Leny_Marshalina.pptx"
    prs.save(local_out)
    print(f"Successfully saved PPT to {local_out}")
    
    onedrive_dir = r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI"
    onedrive_out = os.path.join(onedrive_dir, "PPT_Proposal_Skripsi_Leny_Marshalina.pptx")
    try:
        shutil.copyfile(local_out, onedrive_out)
        print(f"Successfully copied PPT to OneDrive: {onedrive_out}")
    except Exception as e:
        print(f"Notice regarding OneDrive copy: {e}")

if __name__ == "__main__":
    create_deck()
