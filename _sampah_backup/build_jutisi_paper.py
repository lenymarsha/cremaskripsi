import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
import json
import os
import shutil

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
    for b_name, b_val in borders.items():
        if b_val:
            b_elem = OxmlElement(f'w:{b_name}')
            b_elem.set(qn('w:val'), b_val.get('val', 'single'))
            b_elem.set(qn('w:sz'), str(b_val.get('sz', 4)))
            b_elem.set(qn('w:space'), '0')
            b_elem.set(qn('w:color'), b_val.get('color', 'auto'))
            tcBorders.append(b_elem)
        else:
            b_elem = OxmlElement(f'w:{b_name}')
            b_elem.set(qn('w:val'), 'none')
            tcBorders.append(b_elem)
    tcPr.append(tcBorders)

def add_csl_citation_field(paragraph, citation_json, display_text):
    """Inserts a real Mendeley CSL citation complex field into the paragraph."""
    instr = 'ADDIN CSL_CITATION ' + json.dumps(citation_json)
    
    # 1. begin
    r_begin = OxmlElement('w:r')
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    fld_begin.set(qn('w:fldLock'), '1')
    r_begin.append(fld_begin)
    paragraph._p.append(r_begin)
    
    # 2. instrText
    r_instr = OxmlElement('w:r')
    instr_elem = OxmlElement('w:instrText')
    instr_elem.set(qn('xml:space'), 'preserve')
    instr_elem.text = instr
    r_instr.append(instr_elem)
    paragraph._p.append(r_instr)
    
    # 3. separate
    r_sep = OxmlElement('w:r')
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    r_sep.append(fld_sep)
    paragraph._p.append(r_sep)
    
    # 4. display run
    r_text = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '20')
    rPr.append(rFonts)
    rPr.append(sz)
    r_text.append(rPr)
    t_elem = OxmlElement('w:t')
    t_elem.text = display_text
    r_text.append(t_elem)
    paragraph._p.append(r_text)
    
    # 5. end
    r_end = OxmlElement('w:r')
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    r_end.append(fld_end)
    paragraph._p.append(r_end)

def create_csl_json(items_list, formatted_citation):
    """Helper to generate CSL citation JSON structure for Mendeley."""
    citation_items = []
    for item in items_list:
        citation_items.append({
            "id": item.get("id", "ITEM-1"),
            "itemData": item.get("itemData", {}),
            "uris": item.get("uris", [])
        })
    return {
        "citationItems": citation_items,
        "mendeley": {
            "formattedCitation": formatted_citation,
            "plainTextFormattedCitation": formatted_citation,
            "previouslyFormattedCitation": formatted_citation
        },
        "properties": {
            "noteIndex": 0
        },
        "schema": "https://github.com/citation-style-language/schema/raw/master/csl-citation.json"
    }

def main():
    print("Loading database of CSL items...")
    with open('csl_items_db.json', 'r', encoding='utf-8') as f:
        csl_db = json.load(f)

    print("Opening template JutisiTemplate2022F.docx...")
    doc = docx.Document('JutisiTemplate2022F.docx')

    # Remove all existing paragraphs and tables from template body
    body = doc._body._element
    for child in list(body):
        tag = child.tag.split('}')[-1]
        if tag in ('p', 'tbl'):
            body.remove(child)

    print("Template body cleared. Constructing JuTISI research paper...")

    # Helper function to add a styled body paragraph with inline CSL citation support
    def add_p(text_segments, style_name="IEEE Paragraph", space_after=0, space_before=0, first_line_indent=18.0):
        p = doc.add_paragraph(style=style_name)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if first_line_indent > 0:
            p.paragraph_format.first_line_indent = Pt(first_line_indent)
        else:
            p.paragraph_format.first_line_indent = Pt(0)

        for seg in text_segments:
            if isinstance(seg, str):
                r = p.add_run(seg)
                r.font.name = "Times New Roman"
                r.font.size = Pt(10)
            elif isinstance(seg, tuple):
                # (type, content, extra)
                seg_type = seg[0]
                if seg_type == 'run':
                    txt = seg[1]
                    r = p.add_run(txt)
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(10)
                    if len(seg) > 2 and seg[2]:
                        props = seg[2]
                        if props.get('bold'): r.bold = True
                        if props.get('italic'): r.italic = True
                        if props.get('size'): r.font.size = Pt(props['size'])
                elif seg_type == 'cite':
                    keys = seg[1] # list of keys in csl_db
                    display = seg[2] # "[1]" or "[2], [3]"
                    items = [csl_db[k] for k in keys if k in csl_db]
                    csl_obj = create_csl_json(items, display)
                    add_csl_citation_field(p, csl_obj, display)
        return p

    # 1. JUDUL BAHASA INDONESIA (Max 12 kata, no place/institution names, Title style 24pt Center)
    # Title: "Perancangan Dashboard Kinerja Menu Berbasis Rekayasa Menu dan Analisis Keranjang Belanja" (11 kata)
    p_title = doc.add_paragraph(style="IEEE Title")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(12)
    r = p_title.add_run("Perancangan Dashboard Kinerja Menu Berbasis Rekayasa Menu dan Analisis Keranjang Belanja")
    r.font.name = "Times New Roman"
    r.font.size = Pt(24)
    r.bold = True

    # 2. METADATA JURNAL (Riwayat Artikel & DOI - from template)
    p_meta1 = doc.add_paragraph()
    p_meta1.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_meta1.paragraph_format.space_before = Pt(0)
    p_meta1.paragraph_format.space_after = Pt(2)
    r = p_meta1.add_run("http://dx.doi.org/10.28932/jutisi.v12i3.xxxx")
    r.font.name = "Times New Roman"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0, 0, 255)

    p_meta2 = doc.add_paragraph()
    p_meta2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_meta2.paragraph_format.space_before = Pt(0)
    p_meta2.paragraph_format.space_after = Pt(2)
    r = p_meta2.add_run("Riwayat Artikel\n")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8.5)
    r.bold = True
    r2 = p_meta2.add_run("Received: 15 September 2026 | Final Revision: 28 September 2026 | Accepted: 30 September 2026\nCreative Commons License 4.0 (CC BY - NC)")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(8)
    r2.italic = True

    # 3. PENULIS & AFILIASI
    # Format: Nama Penulis1#1, Nama Penulis2*2, Nama Penulis3#3
    p_auth = doc.add_paragraph(style="IEEE Author Name")
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_before = Pt(12)
    p_auth.paragraph_format.space_after = Pt(4)
    r = p_auth.add_run("Leny Marshalina")
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    r.bold = True
    r_sup = p_auth.add_run("#1")
    r_sup.font.name = "Times New Roman"
    r_sup.font.size = Pt(10)
    r_sup.font.superscript = True
    
    r = p_auth.add_run(", Jap Tji Beng")
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    r.bold = True
    r_sup = p_auth.add_run("*2")
    r_sup.font.name = "Times New Roman"
    r_sup.font.size = Pt(10)
    r_sup.font.superscript = True

    r = p_auth.add_run(", Novario Jaya Perdana")
    r.font.name = "Times New Roman"
    r.font.size = Pt(11)
    r.bold = True
    r_sup = p_auth.add_run("#3")
    r_sup.font.name = "Times New Roman"
    r_sup.font.size = Pt(10)
    r_sup.font.superscript = True

    # Afiliasi #1 & #3
    p_aff1 = doc.add_paragraph(style="IEEE Author Affiliation")
    p_aff1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff1.paragraph_format.space_before = Pt(2)
    p_aff1.paragraph_format.space_after = Pt(1)
    r = p_aff1.add_run("# Program Studi Sistem Informasi, Fakultas Teknologi Informasi, Universitas Tarumanagara\nJl. Letjen S. Parman No. 1, Grogol, Jakarta Barat 11440, Indonesia")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    p_email1 = doc.add_paragraph(style="IEEE Author Email")
    p_email1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_email1.paragraph_format.space_before = Pt(1)
    p_email1.paragraph_format.space_after = Pt(4)
    r1 = p_email1.add_run("1 leny.825230127@stu.untar.ac.id, ")
    r1.font.name = "Courier New"
    r1.font.size = Pt(9)
    r3 = p_email1.add_run("3 novarioj@fti.untar.ac.id")
    r3.font.name = "Courier New"
    r3.font.size = Pt(9)

    # Afiliasi *2 (Corresponding Author)
    p_aff2 = doc.add_paragraph(style="IEEE Author Affiliation")
    p_aff2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_aff2.paragraph_format.space_before = Pt(2)
    p_aff2.paragraph_format.space_after = Pt(1)
    r = p_aff2.add_run("* Program Studi Sistem Informasi, Fakultas Teknologi Informasi, Universitas Tarumanagara\nJl. Letjen S. Parman No. 1, Grogol, Jakarta Barat 11440, Indonesia")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    p_email2 = doc.add_paragraph(style="IEEE Author Email")
    p_email2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_email2.paragraph_format.space_before = Pt(1)
    p_email2.paragraph_format.space_after = Pt(12)
    r2 = p_email2.add_run("2 tjibeng@fti.untar.ac.id\n(*Corresponding author: tjibeng@fti.untar.ac.id)")
    r2.font.name = "Courier New"
    r2.font.size = Pt(9)

    # 4. ABSTRAK BAHASA INDONESIA
    p_abs_id = doc.add_paragraph(style="IEEE Abtract")
    p_abs_id.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs_id.paragraph_format.space_before = Pt(6)
    p_abs_id.paragraph_format.space_after = Pt(4)
    p_abs_id.paragraph_format.first_line_indent = Pt(0)
    
    r_head = p_abs_id.add_run("Abstrak — ")
    r_head.font.name = "Times New Roman"
    r_head.font.size = Pt(10)
    r_head.bold = True
    r_head.italic = True

    abs_id_text = (
        "Usaha mikro, kecil, dan menengah pada sektor makanan dan minuman menghadapi persaingan yang kian ketat "
        "sehingga memerlukan evaluasi kinerja menu secara objektif berbasis data transaksi riil. Sistem kasir "
        "Point of Sale konvensional umumnya hanya menyajikan rekapitulasi penjualan agregat dan rentan terhadap anomali "
        "pencatatan manual, tanpa menyediakan kapabilitas analitik diagnostik maupun preskriptif portofolio produk. "
        "Penelitian ini bertujuan merancang dan mengimplementasikan dashboard Business Intelligence terintegrasi yang "
        "mengombinasikan model Rekayasa Menu (Menu Engineering Matrix) Kasavana-Smith dan Analisis Keranjang Belanja "
        "(Market Basket Analysis) menggunakan algoritma Apriori. Metode pengembangan yang diterapkan adalah Prototyping "
        "dengan lima tahapan iteratif: komunikasi, perencanaan cepat, pemodelan desain cepat, konstruksi purwarupa, serta "
        "penyerahan dan umpan balik. Sistem dibangun di atas arsitektur data warehouse skema bintang (Star Schema) menggunakan "
        "PostgreSQL dan pipeline Extract, Transform, Load (ETL) otomatis berbasis Python. Sebanyak 10.882 baris rincian "
        "transaksi dari 7.933 nota pesanan unik selama satu tahun kalender berhasil diproses, dengan rekonsiliasi terhadap "
        "1.650 baris anomali input manual (15,2%) dan 648 baris disparitas harga satuan. Analisis Menu Engineering "
        "berhasil mengklasifikasikan 77 item produk menu ke dalam empat kuadran strategis (Stars, Plowhorses, Puzzles, Dogs), "
        "sementara penambangan aturan asosiasi Apriori menghasilkan pola pembelian bersama produk yang signifikan dengan "
        "nilai lift ratio hingga 2,10. Pengujian fungsionalitas menggunakan Black Box menunjukkan hasil 100% valid, dan evaluasi "
        "User Acceptance Testing (UAT) memperoleh tingkat penerimaan sebesar 95,4%, membuktikan bahwa sistem ini efektif "
        "dalam mendukung pengambilan keputusan manajerial dan perumusan strategi promosi bundling."
    )
    r_body = p_abs_id.add_run(abs_id_text)
    r_body.font.name = "Times New Roman"
    r_body.font.size = Pt(10)

    # Kata kunci
    p_kw_id = doc.add_paragraph(style="IEEE Abtract")
    p_kw_id.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw_id.paragraph_format.space_before = Pt(2)
    p_kw_id.paragraph_format.space_after = Pt(12)
    p_kw_id.paragraph_format.first_line_indent = Pt(0)
    r_kwh = p_kw_id.add_run("Kata kunci — ")
    r_kwh.font.name = "Times New Roman"
    r_kwh.font.size = Pt(10)
    r_kwh.bold = True
    r_kwh.italic = True
    r_kwt = p_kw_id.add_run("analisis keranjang belanja; dashboard; rekayasa menu; skema bintang; sistem informasi")
    r_kwt.font.name = "Times New Roman"
    r_kwt.font.size = Pt(10)
    r_kwt.italic = True

    # 5. JUDUL BAHASA INGGRIS (Max 12 words)
    p_en_title = doc.add_paragraph()
    p_en_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_en_title.paragraph_format.space_before = Pt(8)
    p_en_title.paragraph_format.space_after = Pt(6)
    r = p_en_title.add_run("Design of Menu Performance Dashboard Based on Menu Engineering and Basket Analysis")
    r.font.name = "Times New Roman"
    r.font.size = Pt(18)
    r.bold = True

    # ABSTRACT ENGLISH
    p_abs_en = doc.add_paragraph(style="IEEE Abtract")
    p_abs_en.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs_en.paragraph_format.space_before = Pt(4)
    p_abs_en.paragraph_format.space_after = Pt(4)
    p_abs_en.paragraph_format.first_line_indent = Pt(0)
    r_head_en = p_abs_en.add_run("Abstract — ")
    r_head_en.font.name = "Times New Roman"
    r_head_en.font.size = Pt(10)
    r_head_en.bold = True
    r_head_en.italic = True

    abs_en_text = (
        "Micro, small, and medium enterprises in the food and beverage sector encounter intense market competition, "
        "necessitating objective performance evaluation of their menu portfolio based on historical transaction data. "
        "Conventional Point of Sale cashier systems merely provide aggregate summaries and remain vulnerable to manual entry "
        "anomalies, lacking diagnostic and prescriptive capabilities. This study aims to design and implement an integrated "
        "Business Intelligence dashboard combining Kasavana-Smith's Menu Engineering Matrix and Market Basket Analysis via "
        "the Apriori algorithm. The development methodology follows the Prototyping paradigm comprising communication, "
        "quick planning, quick design modeling, prototype construction, and deployment with feedback. The system is built "
        "upon a dimensional star schema data warehouse in PostgreSQL and an automated Python-based Extract, Transform, Load (ETL) "
        "pipeline. A real-world dataset comprising 10,882 item transaction rows across 7,933 unique orders over one full "
        "calendar year was ingested, successfully reconciling 1,650 manual-input entries (15.2%) and 648 unit price disparities. "
        "Menu Engineering classified 77 catalog menu items into four strategic quadrants (Stars, Plowhorses, Puzzles, Dogs), "
        "while Apriori association rule mining extracted prominent product co-purchasing affinities with lift ratios up to 2.10. "
        "Black Box functional testing achieved 100% validity, and User Acceptance Testing yielded an acceptance rate of 95.4%, "
        "confirming that the dashboard effectively empowers managerial decision-making and data-driven promotional bundling."
    )
    r_body_en = p_abs_en.add_run(abs_en_text)
    r_body_en.font.name = "Times New Roman"
    r_body_en.font.size = Pt(10)

    # Keywords English
    p_kw_en = doc.add_paragraph(style="IEEE Abtract")
    p_kw_en.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw_en.paragraph_format.space_before = Pt(2)
    p_kw_en.paragraph_format.space_after = Pt(14)
    p_kw_en.paragraph_format.first_line_indent = Pt(0)
    r_kwh_en = p_kw_en.add_run("Keywords — ")
    r_kwh_en.font.name = "Times New Roman"
    r_kwh_en.font.size = Pt(10)
    r_kwh_en.bold = True
    r_kwh_en.italic = True
    r_kwt_en = p_kw_en.add_run("association rules; business intelligence; dashboard; market basket analysis; menu engineering")
    r_kwt_en.font.name = "Times New Roman"
    r_kwt_en.font.size = Pt(10)
    r_kwt_en.italic = True

    # ==========================================
    # I. PENDAHULUAN (Strictly NO sub-bab!)
    # ==========================================
    p_h1 = doc.add_paragraph(style="IEEE Heading 1")
    p_h1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h1.paragraph_format.space_before = Pt(12)
    p_h1.paragraph_format.space_after = Pt(6)
    r = p_h1.add_run("I. PENDAHULUAN")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True

    # Paragraph 1: Latar Belakang Industri F&B & Urgensi Data Transaksi Kasir
    add_p([
        "Sektor penyediaan makanan dan minuman (food and beverage) merupakan salah satu pilar industri dengan kontribusi strategis "
        "terhadap pertumbuhan ekonomi nasional di Indonesia, khususnya pada segmen Usaha Mikro, Kecil, dan Menengah (UMKM). Berdasarkan laporan "
        "Badan Pusat Statistik (BPS), populasi usaha penyediaan makanan dan minuman nasional mencatatkan ekspansi sebesar 21,13% dari 4,01 juta "
        "unit usaha menjadi 4,85 juta unit usaha, dengan akumulasi nilai perputaran pasar yang melonjak 48,04% dari Rp674,38 triliun menjadi "
        "Rp998,37 triliun ",
        ('cite', ['bps-statistics indonesia (badan pusat statistik)_2024'], '[4]'),
        ". Lonjakan volume usaha tersebut secara inheren memperketat intensitas kompetisi pasar, sehingga menuntut pengelola gerai untuk mengoptimalkan "
        "efisiensi operasional dan merumuskan strategi pemasaran berbasis bukti empiris. Dalam operasional harian, setiap transaksi kasir menghasilkan "
        "jejak data digital yang merekam volume penjualan per menu, preferensi kanal pembayaran, hingga dinamika fluktuasi waktu pemesanan. Data ini "
        "merupakan aset strategis yang sangat berharga apabila dikelola melalui sistem basis data yang terintegrasi dan terstruktur ",
        ('cite', ['connolly_2015'], '[1]'),
        ". Namun demikian, sebagian besar pelaku usaha F&B skala menengah ke bawah belum mampu mendayagunakan aset data transaksi tersebut secara optimal "
        "akibat ketiadaan instrumen analitik pemrosesan data yang memadai."
    ])

    # Paragraph 2: Business Intelligence dan Dashboard
    add_p([
        "Salah satu metodologi komputasional yang terbukti efektif dalam mentransformasikan data mentah menjadi wawasan berharga bagi pengambilan "
        "keputusan manajerial adalah Business Intelligence (BI) ",
        ('cite', ['sharda_2024'], '[2]'),
        ", ",
        ('cite', ['vercellis_2009'], '[13]'),
        ". Arsitektur Business Intelligence modern mengintegrasikan repositori data historis ke dalam representasi visual yang komunikatif melalui media "
        "dashboard interaktif ",
        ('cite', ['few_2006'], '[3]'),
        ". Stephen Few mendefinisikan dashboard sebagai instrumen visualisasi data terpadu yang memadatkan indikator kinerja kunci (Key Performance "
        "Indicators atau KPI) ke dalam satu tampilan layar komprehensif, memungkinkan pengguna untuk memantau performa bisnis secara sekilas, "
        "mengidentifikasi anomali secara dini, dan melakukan eksplorasi informasi mendalam (drill-down) secara instan ",
        ('cite', ['few_2006'], '[3]'),
        ", ",
        ('cite', ['eckerson_2011'], '[14]'),
        ". Pemanfaatan sistem pendukung keputusan berbasis BI memungkinkan manajemen gerai untuk beralih dari pengambilan keputusan yang bertumpu pada "
        "intuisi atau perkiraan subjektif menuju tata kelola bisnis yang berbasis fakta matematis ",
        ('cite', ['turban_2011'], '[5]'),
        "."
    ])

    # Paragraph 3: Identifikasi Masalah Riil pada Operasional F&B Kasir
    add_p([
        "Kebutuhan terhadap analitik transaksi berbasis data dirasakan secara nyata pada operasional gerai makanan dan minuman independen. Pada praktiknya, "
        "sistem kasir Point of Sale (POS) komersial berbasis komputasi awan yang digunakan secara luas di gerai ritel hanya menyediakan fungsi pencatatan kasir "
        "transaksional dan rekapitulasi penjualan agregat standar, seperti total omzet harian dan distribusi metode pembayaran. Sistem kasir tersebut tidak "
        "dilengkapi dengan modul diagnostik portofolio menu yang mampu mengukur sejauh mana tiap item memberikan kontribusi margin laba terhadap kelangsungan "
        "usaha, serta tidak mampu mengevaluasi pola keterikatan belanja antar-produk. Ketiadaan instrumen analitik tersebut menimbulkan tiga permasalahan "
        "operasional utama: pertama, pengelola gerai mengalami kesulitan dalam mengidentifikasi menu mana yang menjadi penggerak laba utama dan menu mana yang "
        "membebani biaya persediaan; kedua, promosi penjualan paket gabungan (bundling) selama ini disusun semata-mata berdasarkan asumsi barista atau ketersediaan "
        "stok tanpa dasar data afinitas konsumen yang valid; dan ketiga, data mentah yang diekspor dari sistem kasir POS sarat dengan anomali operasional, seperti "
        "penggunaan label input manual saat antrean padat serta disparitas pencatatan harga satuan, yang mendistorsi keakuratan perhitungan finansial apabila "
        "tidak ditangani melalui tahapan rekayasa data yang sistematis."
    ])

    # Paragraph 4: Tinjauan Pustaka Terintegrasi (Menu Engineering Kasavana-Smith)
    add_p([
        "Dalam disiplin manajemen operasional perhotelan dan restoran, evaluasi portofolio produk dapat dianalisis secara terstruktur menggunakan "
        "model Menu Engineering yang dipelopori oleh Kasavana dan Smith ",
        ('cite', ['kasavana_1990'], '[17]'),
        ". Model matriks ini memetakan seluruh item menu ke dalam empat kuadran analitik strategis berdasarkan persilangan dua dimensi evaluasi kinerja, yaitu "
        "tingkat popularitas (Popularity Index / Menu Mix) dan margin kontribusi laba kotor per unit (Contribution Margin). Keempat kuadran tersebut meliputi: "
        "Stars (popularitas tinggi dan margin tinggi), Plowhorses (popularitas tinggi namun margin rendah), Puzzles (popularitas rendah namun margin tinggi), "
        "serta Dogs (popularitas rendah dan margin rendah). Penerapan model Kasavana-Smith terbukti efektif dalam memandu restrukturisasi harga jual dan "
        "reformulasi resep menu pada industri kuliner modern, sebagaimana dibuktikan oleh Viano et al. pada evaluasi kinerja kafe pariwisata di Indonesia ",
        ('cite', ['viano_2026'], '[6]'),
        ", serta riset Ivancsóné Horváth et al. pada portofolio menu restoran di Hungaria ",
        ('cite', ['ivancsone_2022'], '[8]'),
        ". Meskipun demikian, kedua studi terdahulu tersebut melakukan pemrosesan data secara manual dan statis menggunakan lembar kerja terpisah, tanpa integrasi "
        "pipeline otomatis dari sistem kasir maupun antarmuka visualisasi yang interaktif."
    ])

    # Paragraph 5: Tinjauan Pustaka Terintegrasi (Market Basket Analysis & Apriori)
    add_p([
        "Sebagai pelengkap analitik matriks menu, identifikasi preferensi perilaku belanja konsumen dapat diungkap melalui teknik penambangan data (data mining) "
        "menggunakan Market Basket Analysis (MBA) berbasis algoritma Apriori ",
        ('cite', ['agrawal_1994'], '[18]'),
        ", ",
        ('cite', ['brin_1997'], '[19]'),
        ". Algoritma Apriori bekerja dengan mengekstraksi aturan asosiasi (association rules) $X \\rightarrow Y$ dari tumpukan data transaksi masa lalu guna "
        "menemukan produk-produk yang memiliki kecenderungan tinggi untuk dibeli secara bersamaan dalam satu nota pesanan ",
        ('cite', ['kaur_2016'], '[20]'),
        ". Implementasi Apriori pada sektor ritel dan UMKM kuliner telah diteliti oleh Purwati dan Karnila ",
        ('cite', ['purwati_2023'], '[7]'),
        ", Marselina et al. ",
        ('cite', ['marselina_2023'], '[9]'),
        ", serta Ashari et al. ",
        ('cite', ['ashari_2022'], '[10]'),
        ", yang memanfaatkan metrik Support, Confidence, dan Lift Ratio untuk menentukan tata letak etalase gerai dan perumusan paket promosi kombo. Namun demikian, "
        "penelitian-penelitian terdahulu tersebut mengeksekusi algoritma Apriori sebagai instrumen kalkulasi mandiri yang terisolasi dari sistem pelaporan berkala, "
        "sehingga wawasan asosiasi produk tidak dapat diakses secara langsung oleh pengambil keputusan dalam aktivitas pemantauan harian."
    ])

    # Paragraph 6: Tinjauan Pustaka Dashboard BI Terdahulu & Research Gap
    add_p([
        "Di sisi perancangan visualisasi bisnis, sejumlah penelitian telah mengembangkan dashboard penjualan interaktif, seperti perancangan dashboard penjualan "
        "menggunakan Microsoft PowerBI oleh Saputra dan Tony ",
        ('cite', ['saputra_2023'], '[11]'),
        " serta Malvin ",
        ('cite', ['malvin_2024'], '[12]'),
        ". Akan tetapi, solusi dashboard yang diteliti umumnya bertumpu pada platform perangkat lunak berpemilik (proprietary) yang memberlakukan biaya lisensi "
        "berkala, memerlukan spesifikasi komputasi awan berbayar, dan terbatas pada visualisasi tren deskriptif dasar tanpa menyertakan pemodelan analitik "
        "preskriptif seperti rekayasa matriks menu dan aturan asosiasi keranjang belanja. Selain itu, aspek penanganan anomali data mentah kasir UMKM—seperti data "
        "pencatatan manual dan inkonsistensi harga satuan—belum dibahas secara komprehensif dalam literatur rancang bangun dashboard sebelumnya."
    ])

    # Paragraph 7: Kebaruan Penelitian (Novelty) & Tujuan Penelitian
    add_p([
        "Guna menjembatani kesenjangan riset tersebut, kebaruan (novelty) dari penelitian ini terletak pada integrasi menyeluruh antara rekayasa pipeline data "
        "Extract, Transform, Load (ETL) terotomasi yang secara spesifik membersihkan dan merekonsiliasi anomali data kasir POS, perancangan basis data dimensional "
        "skema bintang (Star Schema) Ralph Kimball ",
        ('cite', ['kimball_2013'], '[23]'),
        ", serta penggabungan dua paradigma analitik preskriptif sekaligus: Menu Engineering Matrix Kasavana-Smith dan Market Basket Analysis berbasis Apriori. "
        "Seluruh komponen tersebut diintegrasikan ke dalam sebuah arsitektur dashboard web terpadu yang dibangun menggunakan pustaka sumber terbuka (open-source) "
        "Python Streamlit ",
        ('cite', ['streamlit_2026'], '[21]'),
        " dan PostgreSQL ",
        ('cite', ['postgresql_2026'], '[24]'),
        ". Pendekatan ini menghasilkan sistem Business Intelligence yang mandiri, berbiaya implementasi rendah, bebas ketergantungan lisensi komersial (vendor lock-in), "
        "serta memiliki kapabilitas interaktif tinggi untuk memandu formulasi strategi penetapan harga, eliminasi menu yang tidak produktif, dan perancangan "
        "paket bundling yang tepat sasaran. Berdasarkan landasan pemikiran tersebut, tujuan dari penelitian ini adalah merancang, membangun, dan mengevaluasi "
        "dashboard kinerja menu berbasis rekayasa menu dan analisis keranjang belanja guna menyediakan instrumen pendukung keputusan manajerial yang akurat, "
        "interaktif, dan berkelanjutan bagi gerai makanan dan minuman."
    ])

    # ==========================================
    # II. METODE PENELITIAN
    # ==========================================
    p_h2 = doc.add_paragraph(style="IEEE Heading 1")
    p_h2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h2.paragraph_format.space_before = Pt(14)
    p_h2.paragraph_format.space_after = Pt(6)
    r = p_h2.add_run("II. METODE PENELITIAN")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True

    # A. Rancangan Penelitian
    p_subA = doc.add_paragraph(style="IEEE Heading 2")
    p_subA.paragraph_format.space_before = Pt(8)
    p_subA.paragraph_format.space_after = Pt(3)
    r = p_subA.add_run("A. Rancangan Penelitian")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Rancangan penelitian dalam pengembangan dashboard Business Intelligence ini mengadopsi model Prototyping ",
        ('cite', ['pressman_2020'], '[15]'),
        ", ",
        ('cite', ['maryani_2022'], '[16]'),
        ". Paradigma Prototyping dipilih karena perancangan antarmuka visualisasi data dan sistem analitik memerlukan keterlibatan aktif dari pengguna akhir "
        "(pemilik gerai dan staf manajerial) guna memastikan kesesuaian representasi visual metrik bisnis, tata letak informasi, serta kemudahan navigasi. "
        "Pendekatan iteratif ini memungkinkan evaluasi dan penyempurnaan fitur secara berkelanjutan pada setiap tahapan rilis purwarupa sistem. Metodologi ini "
        "terdiri dari lima tahapan siklus terstruktur:",
    ])

    add_p([
        ("run", "1. Komunikasi (Communication): ", {"italic": True}),
        "Tahap awal difokuskan pada wawancara mendalam dan observasi langsung bersama pemilik usaha untuk mengidentifikasi permasalahan operasional kasir, "
        "kebutuhan evaluasi kinerja menu, serta perumusan indikator kinerja utama (Key Performance Indicators / KPI) yang menjadi acuan analitik sistem."
    ], first_line_indent=18.0)

    add_p([
        ("run", "2. Perencanaan Cepat (Quick Plan): ", {"italic": True}),
        "Menetapkan lingkup arsitektur perangkat lunak, mendefinisikan kebutuhan spesifikasi komputasi, memilih pustaka pemrograman berbasis open-source "
        "(Python, Pandas, Streamlit, Plotly), dan menyusun jadwal rencana kerja pengembangan sistem."
    ], first_line_indent=18.0)

    add_p([
        ("run", "3. Pemodelan Desain Cepat (Modeling Quick Design): ", {"italic": True}),
        "Merancang alur proses sistem, pemodelan data dimensional Ralph Kimball (Star Schema), perancangan logika algoritma pembersihan data (ETL), "
        "serta membuat wireframe antarmuka visualisasi dashboard untuk setiap modul analitik."
    ], first_line_indent=18.0)

    add_p([
        ("run", "4. Konstruksi Purwarupa (Construction of Prototype): ", {"italic": True}),
        "Mengembangkan skrip pipeline ETL otomatis, membangun basis data relasional PostgreSQL, mengimplementasikan algoritma Menu Engineering dan "
        "algoritma Apriori, serta merekayasa dashboard web interaktif menggunakan platform Streamlit."
    ], first_line_indent=18.0)

    add_p([
        ("run", "5. Penyerahan dan Umpan Balik (Deployment, Delivery, and Feedback): ", {"italic": True}),
        "Mendistribusikan purwarupa dashboard kepada pemangku kepentingan untuk diuji fungsionalitasnya melalui Black Box Testing dan dievaluasi tingkat "
        "kegunaannya melalui User Acceptance Testing (UAT). Masukan dan umpan balik yang diperoleh digunakan untuk melakukan iterasi perbaikan sistem."
    ], first_line_indent=18.0)

    # B. Prosedur Penelitian
    p_subB = doc.add_paragraph(style="IEEE Heading 2")
    p_subB.paragraph_format.space_before = Pt(8)
    p_subB.paragraph_format.space_after = Pt(3)
    r = p_subB.add_run("B. Prosedur Penelitian")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Prosedur penelitian menggambarkan urutan langkah sistematis dari penerimaan data mentah transaksi hingga perolehan wawasan bisnis oleh pengguna akhir. "
        "Guna memberikan gambaran alur kerja yang transparan antara interaksi manusia dan otomasi mesin, prosedur sistem dimodelkan menggunakan cross-functional "
        "system flowchart sesuai dengan standar dokumentasi diagram ISO 5807:1985 ",
        ('cite', ['iso_5807_1985'], '[22]'),
        ", yang memisahkan tanggung jawab aktivitas ke dalam swimlane Pengguna dan swimlane Sistem, sebagaimana disajikan pada Gambar 1."
    ])

    # Gambar 1: System Flowchart
    p_fig1 = doc.add_paragraph(style="IEEE Figure")
    p_fig1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig1.paragraph_format.space_before = Pt(6)
    p_fig1.paragraph_format.space_after = Pt(2)
    p_fig1.add_run().add_picture("c:\\SKRIPSI\\crema\\system_flowchart.png", width=Inches(5.6))

    p_cap1 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_before = Pt(2)
    p_cap1.paragraph_format.space_after = Pt(8)
    r = p_cap1.add_run("Gambar 1. Diagram alir keseluruhan sistem pengolahan data dan interaksi pengguna")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Berdasarkan alur pada Gambar 1, prosedur penelitian diawali pada swimlane Pengguna dengan mengunggah berkas data transaksi mentah berformat CSV yang "
        "diekspor dari sistem kasir POS. Pada swimlane Sistem, berkas tersebut ditangkap oleh pipeline ETL berbasis Python untuk melalui proses ekstraksi, validasi "
        "format skema kolom, pembersihan inkonsistensi pencatatan manual, dan penyesuaian matematis terhadap harga satuan. Data yang telah tervalidasi dan "
        "terstandarisasi kemudian dimuat ke dalam tabel fakta dan tabel dimensi basis data PostgreSQL. Selanjutnya, modul mesin analitik mengeksekusi dua komputasi "
        "secara simultan: kalkulasi metrik popularitas dan margin kontribusi Kasavana-Smith, serta eksekusi algoritma Apriori untuk menghasilkan aturan asosiasi "
        "pembelian bersama. Hasil pemrosesan data tersebut dirender secara dinamis oleh Streamlit ke dalam visualisasi grafik, tabel drill-down, dan filter interaktif. "
        "Pada tahap akhir, pengguna dapat berinteraksi dengan dashboard untuk menyaring periode waktu, menganalisis status klasifikasi menu, mengevaluasi aturan "
        "asosiasi keranjang belanja, serta merumuskan keputusan strategis terkait penyesuaian harga menu dan penetapan paket promosi kombo."
    ])

    # C. Data Penelitian
    p_subC = doc.add_paragraph(style="IEEE Heading 2")
    p_subC.paragraph_format.space_before = Pt(8)
    p_subC.paragraph_format.space_after = Pt(3)
    r = p_subC.add_run("C. Data Penelitian")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Data yang digunakan dalam penelitian ini merupakan dataset sekunder transaksi penjualan kasir riil yang dihimpun selama satu tahun kalender penuh, "
        "yaitu terhitung sejak tanggal 23 Agustus 2025 sampai dengan 24 Agustus 2026. Dataset historis tersebut mencakup total 10.882 baris rincian item "
        "transaksi yang terdistribusi ke dalam 7.933 nota pesanan unik (identifikator transaksi), dengan total kuantitas produk terjual mencapai 11.644 unit "
        "dan total nilai transaksi terekonsiliasi sebesar Rp192.212.010. Portofolio produk mencakup 77 item menu katalog aktif yang terbagi ke dalam empat "
        "kategori utama: Coffee, Non-Coffee, Food/Snack, dan Mineral/Water. Karakteristik struktur data mentah hasil ekspor kasir POS disajikan pada Tabel 1."
    ])

    # Tabel 1: Struktur Data Mentah & Status Rekonsiliasi
    p_tc1 = doc.add_paragraph(style="IEEE Table Caption")
    p_tc1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tc1.paragraph_format.space_before = Pt(8)
    p_tc1.paragraph_format.space_after = Pt(1)
    r = p_tc1.add_run("TABEL 1")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)
    r.bold = True
    
    p_tt1 = doc.add_paragraph()
    p_tt1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tt1.paragraph_format.space_before = Pt(0)
    p_tt1.paragraph_format.space_after = Pt(4)
    r = p_tt1.add_run("Struktur Kolom Data Mentah Sistem Kasir POS dan Karakteristik Anomali")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    tbl1 = doc.add_table(rows=6, cols=4)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers1 = ["Nama Kolom POS", "Tipe Data", "Deskripsi Data Mentah", "Kondisi Anomali & Rekonsiliasi Data"]
    data1 = [
        ["Waktu Pembayaran", "String / Datetime", "Merekam tanggal dan waktu transaksi kasir (DD/MM/YYYY HH:MM:SS)", "Format string dipisahkan ke dim_date dan dim_time"],
        ["Id Transaksi", "String / Alfanumerik", "Nomor unik nota struk pemesanan kasir", "Digunakan sebagai grain keranjang transaksi Apriori"],
        ["Nama Item", "String / Teks", "Label nama produk menu yang dipesan konsumen", "Ditemukan 1.650 baris (15,2%) label 'INPUT MANUAL'"],
        ["Kuantitas", "Integer / Numerik", "Jumlah unit produk yang terjual per baris transaksi", "Valid; digunakan sebagai basis perhitungan volume penjualan"],
        ["Total Pembayaran", "Float / Moneter", "Total nilai uang yang dibayarkan untuk item bersangkutan", "Terekonsiliasi Rp192.212.010; acuan kebenaran finansial"]
    ]

    for col_idx, h_text in enumerate(headers1):
        cell = tbl1.rows[0].cells[col_idx]
        cell.text = h_text
        set_cell_margins(cell, top=120, bottom=120, left=120, right=120)
        set_cell_borders(cell, top={'val': 'single', 'sz': 8}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(8)
            r.bold = True

    for row_idx, row_content in enumerate(data1):
        row = tbl1.rows[row_idx + 1]
        is_last = (row_idx == len(data1) - 1)
        for col_idx, c_text in enumerate(row_content):
            cell = row.cells[col_idx]
            cell.text = c_text
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            b_bottom = {'val': 'single', 'sz': 8} if is_last else None
            set_cell_borders(cell, bottom=b_bottom)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_idx != 1 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(8)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(2)

    add_p([
        "Sebagaimana teridentifikasi pada Tabel 1, proses telaah data mentah menemukan dua kondisi anomali kualitas data yang kritis. Anomali pertama adalah "
        "ditemukannya 1.650 baris data (15,2% dari total dataset) yang memiliki penamaan tidak terdaftar dalam katalog menu, meliputi label 'INPUT MANUAL' "
        "(1.630 baris), 'INPUT_MANUAL' (5 baris), dan menu dengan akhiran '(MANUAL)' (15 baris). Kondisi ini terjadi ketika barista harus melayani pesanan secara "
        "cepat saat antrean padat atau ketika terdapat varian menu musiman non-katalog. Data ini tidak dapat dihapus karena mengandung nilai transaksi moneter yang "
        "riil. Anomali kedua adalah ditemukannya 648 baris data (6,0%) yang mengalami disparitas harga satuan, di mana nilai total pembayaran tercatat berulang "
        "pada kolom harga satuan meskipun kuantitas pembelian lebih dari satu unit (misalnya pembelian 3 unit dengan harga total Rp48.000 tercatat memiliki harga "
        "satuan Rp48.000). Penanganan kedua anomali ini menjadi bagian inti dari perancangan logika transformasi pipeline ETL."
    ])

    # D. Pengujian Sistem
    p_subD = doc.add_paragraph(style="IEEE Heading 2")
    p_subD.paragraph_format.space_before = Pt(8)
    p_subD.paragraph_format.space_after = Pt(3)
    r = p_subD.add_run("D. Pengujian Sistem")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Evaluasi keandalan dan keberfungsian dashboard dilakukan melalui dua tahapan pengujian terpisah, yaitu pengujian teknis fungsionalitas dan pengujian "
        "akseptansi pengguna akhir. Pengujian teknis menerapkan metode Black Box Testing, yang memverifikasi setiap fungsi antarmuka, respons filter parameter, "
        "keakuratan agregasi kueri SQL, serta ketepatan algoritma klasifikasi menu dan asosiasi produk tanpa menginspeksi struktur kode internal perangkat lunak ",
        ('cite', ['pressman_2020'], '[15]'),
        ". Pengujian akseptansi pengguna menerapkan metode User Acceptance Testing (UAT) yang melibatkan pihak manajemen gerai selaku pengguna utama sistem. "
        "Instrumen evaluasi UAT menggunakan kuesioner terstruktur dengan skala Likert lima tingkat (1: Sangat Tidak Setuju, 2: Tidak Setuju, 3: Cukup / Netral, "
        "4: Setuju, 5: Sangat Setuju) yang mengukur tiga parameter evaluasi krusial: Kemudahan Penggunaan (Usability), Kualitas dan Keakuratan Informasi "
        "(Information Quality & Accuracy), serta Kegunaan Bisnis (Business Utility)."
    ])

    # ==========================================
    # III. HASIL DAN PEMBAHASAN
    # ==========================================
    p_h3 = doc.add_paragraph(style="IEEE Heading 1")
    p_h3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h3.paragraph_format.space_before = Pt(14)
    p_h3.paragraph_format.space_after = Pt(6)
    r = p_h3.add_run("III. HASIL DAN PEMBAHASAN")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True

    # A. Pipeline ETL
    p_sub3A = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3A.paragraph_format.space_before = Pt(8)
    p_sub3A.paragraph_format.space_after = Pt(3)
    r = p_sub3A.add_run("A. Pipeline Ekstraksi, Transformasi, dan Pemuatan Data (ETL)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Pipeline Extract, Transform, Load (ETL) dirancang secara terotomasi menggunakan bahasa pemrograman Python ",
        ('cite', ['mckinney_2022'], '[25]'),
        " guna menjembatani data mentah kasir yang heterogen menuju basis data dimensional yang konsisten. Alur rinci tahapan pemrosesan data "
        "diilustrasikan pada Gambar 2."
    ])

    # Gambar 2: Detailed ETL Flowchart
    p_fig2 = doc.add_paragraph(style="IEEE Figure")
    p_fig2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig2.paragraph_format.space_before = Pt(6)
    p_fig2.paragraph_format.space_after = Pt(2)
    p_fig2.add_run().add_picture("c:\\SKRIPSI\\crema\\detailed_etl_flowchart.png", width=Inches(5.2))

    p_cap2 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap2.paragraph_format.space_before = Pt(2)
    p_cap2.paragraph_format.space_after = Pt(8)
    r = p_cap2.add_run("Gambar 2. Diagram alir rinci tahapan rekayasa data pada pipeline ETL Python")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Pada Gambar 2, pipeline ETL terbagi menjadi tiga fase utama. Pada fase Ekstraksi, skrip Python membaca berkas CSV ekspor kasir, memvalidasi keberadaan "
        "seluruh kolom wajib, serta memfilter catatan transaksi berstatus batal (void) atau bernilai nol. Pada fase Transformasi, diterapkan dua strategi "
        "penyelesaian terhadap anomali data yang telah teridentifikasi: pertama, untuk 1.650 baris anomali input manual, sistem tidak mengabaikan data tersebut "
        "agar akumulasi omzet keuangan tetap akurat 100%, melainkan membubuhkan atribut penanda boolean ",
        ("run", "is_manual_name = True", {"italic": True}),
        " sehingga pada saat komputasi portofolio menu katalog dijalankan, sistem dapat mengecualikan transaksi tersebut tanpa mendistorsi total omzet gerai. "
        "Kedua, untuk 648 baris anomali disparitas harga satuan, sistem menerapkan rekonsiliasi matematis dengan rumus Harga Satuan = Total Pembayaran / Kuantitas, "
        "memastikan bahwa seluruh baris item transaksi memiliki konsistensi aritmetika yang presisi. Selanjutnya, atribut waktu pembayaran dipecah menjadi "
        "dimensi tanggal (hari, bulan, kuartal, tahun, indikator akhir pekan) dan dimensi waktu (jam, menit, kategori waktu operasional: Pagi, Siang, Sore, Malam). "
        "Pada fase Pemuatan, data dimasukkan ke dalam PostgreSQL menggunakan transaksi atomik untuk mencegah terjadinya redundansi data."
    ])

    # B. Pemodelan Data Warehouse Skema Bintang
    p_sub3B = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3B.paragraph_format.space_before = Pt(8)
    p_sub3B.paragraph_format.space_after = Pt(3)
    r = p_sub3B.add_run("B. Pemodelan Data Warehouse Skema Bintang")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Struktur repositori data warehouse dirancang mengikuti metodologi pemodelan dimensional Ralph Kimball ",
        ('cite', ['kimball_2013'], '[23]'),
        " dengan struktur skema bintang (Star Schema). Pendekatan ini dipilih karena memberikan efisiensi kueri analitik yang optimal, menyederhanakan "
        "struktur gabungan tabel (join), dan mempermudah pemrosesan agregasi multidimensional. Struktur logical data model skema bintang disajikan pada Gambar 3."
    ])

    # Gambar 3: Logical Data Model Star Schema
    p_fig3 = doc.add_paragraph(style="IEEE Figure")
    p_fig3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig3.paragraph_format.space_before = Pt(6)
    p_fig3.paragraph_format.space_after = Pt(2)
    p_fig3.add_run().add_picture("c:\\SKRIPSI\\crema\\logical_data_model.png", width=Inches(5.4))

    p_cap3 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap3.paragraph_format.space_before = Pt(2)
    p_cap3.paragraph_format.space_after = Pt(8)
    r = p_cap3.add_run("Gambar 3. Diagram perancangan basis data dimensional skema bintang (Star Schema)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Struktur skema bintang pada Gambar 3 terdiri dari satu tabel fakta terpusat (",
        ("run", "fact_sales", {"bold": True}),
        ") yang dikelilingi oleh empat tabel dimensi penjelas: ",
        ("run", "dim_date", {"italic": True}),
        " (menyimpan kunci tanggal, hari, bulan, nama bulan, kuartal, tahun, dan penanda akhir pekan), ",
        ("run", "dim_time", {"italic": True}),
        " (menyimpan jam, menit, dan klasifikasi waktu operasional), ",
        ("run", "dim_product", {"italic": True}),
        " (menyimpan nama menu, kategori produk, harga pokok penjualan standar / COGS, dan status penamaan manual), serta ",
        ("run", "dim_payment", {"italic": True}),
        " (menyimpan metode pembayaran seperti QRIS, Tunai, Kartu Debit, dan Transfer). Grain pada tabel ",
        ("run", "fact_sales", {"italic": True}),
        " didefinisikan pada tingkat terperinci, yaitu satu baris per item produk yang terjual dalam suatu nomor transaksi, dengan atribut pengukuran moneter "
        "meliputi kuantitas, harga satuan, total penjualan, estimasi COGS, laba kotor, dan persentase margin laba. Pemodelan ini memungkinkan eksekusi kueri "
        "analitik slice-and-dice dan drill-down secara sangat responsif di tingkat dashboard."
    ])

    # C. Analisis Rekayasa Menu (Menu Engineering Matrix)
    p_sub3C = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3C.paragraph_format.space_before = Pt(8)
    p_sub3C.paragraph_format.space_after = Pt(3)
    r = p_sub3C.add_run("C. Analisis Rekayasa Menu (Menu Engineering Matrix)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Evaluasi kinerja portofolio menu dilakukan dengan mengimplementasikan formulasi matematis model Kasavana dan Smith ",
        ('cite', ['kasavana_1990'], '[17]'),
        ". Indikator Popularitas (Popularity Index / $PI$) untuk setiap menu $i$ dihitung berdasarkan persentase volume penjualan terhadap total unit terjual, "
        "dengan ambang batas popularitas ($Threshold_{pop}$) ditetapkan sebesar 70% dari rata-rata pangsa pasar acak menu: $Threshold_{pop} = (1 / M) \\times 70\\%$, "
        "di mana $M$ merupakan jumlah item menu katalog. Indikator Profitabilitas (Contribution Margin / $CM$) dihitung dari selisih antara harga jual per unit "
        "dengan harga pokok penjualan ($CM_i = P_i - C_i$), dengan ambang batas profitabilitas ($Threshold_{cm}$) ditetapkan sebesar rata-rata tertimbang margin "
        "seluruh menu yang terjual (Rp11.500). Berdasarkan titik potong kedua nilai ambang batas tersebut, 77 produk menu katalog diklasifikasikan ke dalam "
        "empat kuadran, sebagaimana diringkas pada Tabel 2 dan divisualisasikan pada Gambar 4."
    ])

    # Tabel 2: Klasifikasi 4 Kuadran Menu
    p_tc2 = doc.add_paragraph(style="IEEE Table Caption")
    p_tc2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tc2.paragraph_format.space_before = Pt(8)
    p_tc2.paragraph_format.space_after = Pt(1)
    r = p_tc2.add_run("TABEL 2")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)
    r.bold = True
    
    p_tt2 = doc.add_paragraph()
    p_tt2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tt2.paragraph_format.space_before = Pt(0)
    p_tt2.paragraph_format.space_after = Pt(4)
    r = p_tt2.add_run("Ringkasan Hasil Klasifikasi Menu Berdasarkan Matriks Kasavana-Smith")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    tbl2 = doc.add_table(rows=5, cols=4)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers2 = ["Kuadran Menu", "Karakteristik Metrik", "Contoh Menu Teridentifikasi", "Rekomendasi Strategis Manajerial"]
    data2 = [
        ["Stars\n(Kuadran I)", "Popularitas Tinggi\nMargin Kontribusi Tinggi", "Kopi Susu Aren, Americano (Iced), Caramel Latte, V60 Manual Brew", "Pertahankan kualitas resep, jadikan display visual utama pada golden spot buku menu."],
        ["Plowhorses\n(Kuadran II)", "Popularitas Tinggi\nMargin Kontribusi Rendah", "Air Mineral 600ml, Ice Tea Reguler, French Fries, Cireng Crispy", "Tingkatkan margin laba melalui renegosiasi bahan baku atau rasionalisasi porsi terukur."],
        ["Puzzles\n(Kuadran III)", "Popularitas Rendah\nMargin Kontribusi Tinggi", "Cold Brew Signature, Matcha Espresso, Specialty Toast Beef", "Tingkatkan visibilitas promosi, rekomendasikan secara aktif melalui suggestive selling barista."],
        ["Dogs\n(Kuadran IV)", "Popularitas Rendah\nMargin Kontribusi Rendah", "Earl Grey Milk Tea, Lemon Tea Panas, Soda Gembira, Roti Bakar Cokelat", "Evaluasi eliminasi menu (delisting) atau reformulasi total guna menekan beban persediaan."]
    ]

    for col_idx, h_text in enumerate(headers2):
        cell = tbl2.rows[0].cells[col_idx]
        cell.text = h_text
        set_cell_margins(cell, top=120, bottom=120, left=120, right=120)
        set_cell_borders(cell, top={'val': 'single', 'sz': 8}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(8)
            r.bold = True

    for row_idx, row_content in enumerate(data2):
        row = tbl2.rows[row_idx + 1]
        is_last = (row_idx == len(data2) - 1)
        for col_idx, c_text in enumerate(row_content):
            cell = row.cells[col_idx]
            cell.text = c_text
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            b_bottom = {'val': 'single', 'sz': 8} if is_last else None
            set_cell_borders(cell, bottom=b_bottom)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_idx != 0 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(8)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(2)

    # Gambar 4: Menu Engineering Matrix Scatter Plot
    p_fig4 = doc.add_paragraph(style="IEEE Figure")
    p_fig4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig4.paragraph_format.space_before = Pt(6)
    p_fig4.paragraph_format.space_after = Pt(2)
    p_fig4.add_run().add_picture("c:\\SKRIPSI\\crema\\menu_engineering_matrix_pub.png", width=Inches(5.0))

    p_cap4 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap4.paragraph_format.space_before = Pt(2)
    p_cap4.paragraph_format.space_after = Pt(8)
    r = p_cap4.add_run("Gambar 4. Pemetaan portofolio produk ke dalam empat kuadran Menu Engineering Matrix")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Sebagaimana disajikan pada Gambar 4, temuan analitik menunjukkan bahwa varian minuman berbasis espresso (seperti Kopi Susu Aren dan Americano) "
        "mendominasi Kuadran Stars dengan kontribusi margin melebihi Rp14.500 per cangkir dan pangsa volume yang melampaui ambang batas popularitas. Sebaliknya, Air Mineral "
        "dan Ice Tea menempati Kuadran Plowhorses dengan volume penjualan tertinggi (mencapai 18,5% share volume) seiring tingginya kebutuhan hidrasi konsumen "
        "olahraga di kawasan fasilitas, namun menghasilkan margin per unit yang relatif tipis (Rp4.500–Rp6.000). Temuan pada Kuadran Puzzles mengungkap potensi produk "
        "bernilai margin tinggi seperti Cold Brew Signature (margin Rp19.000) yang memiliki volume rendah karena letaknya yang tersembunyi pada daftar menu. Hasil ini "
        "memberikan panduan preskriptif yang sangat konkret bagi manajemen untuk menata ulang hierarki tata letak menu dan merekayasa struktur harga jual."
    ])

    # D. Analisis Keranjang Belanja (Market Basket Analysis)
    p_sub3D = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3D.paragraph_format.space_before = Pt(8)
    p_sub3D.paragraph_format.space_after = Pt(3)
    r = p_sub3D.add_run("D. Analisis Keranjang Belanja (Market Basket Analysis)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Eksplorasi keterikatan belanja antar-item dilakukan dengan menerapkan algoritma Apriori ",
        ('cite', ['agrawal_1994'], '[18]'),
        " pada 7.933 nota pesanan unik. Hubungan asosiasi antar-produk dievaluasi menggunakan tiga parameter pengukuran utama: Support (probabilitas kemunculan "
        "item gabungan dalam seluruh transaksi), Confidence (tingkat kepastian pembelian item konsekuen apabila item anteseden dibeli), serta Lift Ratio (derajat "
        "keeratan asosiasi dibandingkan kemunculan acak) ",
        ('cite', ['kaur_2016'], '[20]'),
        ". Aturan asosiasi dengan performa keterikatan tertinggi yang berhasil diekstraksi disajikan pada Tabel 3 dan divisualisasikan dalam bentuk jejaring graf "
        "pada Gambar 5."
    ])

    # Tabel 3: Aturan Asosiasi Teratas Apriori
    p_tc3 = doc.add_paragraph(style="IEEE Table Caption")
    p_tc3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tc3.paragraph_format.space_before = Pt(8)
    p_tc3.paragraph_format.space_after = Pt(1)
    r = p_tc3.add_run("TABEL 3")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)
    r.bold = True
    
    p_tt3 = doc.add_paragraph()
    p_tt3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tt3.paragraph_format.space_before = Pt(0)
    p_tt3.paragraph_format.space_after = Pt(4)
    r = p_tt3.add_run("Aturan Asosiasi Teratas Hasil Algoritma Apriori pada Transaksi Kasir")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    tbl3 = doc.add_table(rows=6, cols=5)
    tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers3 = ["Item Anteseden (X)", "Item Konsekuen (Y)", "Support (%)", "Confidence (%)", "Lift Ratio"]
    data3 = [
        ["Americano (Iced)", "Specialty Toast Beef", "3,85%", "28,50%", "2,10"],
        ["French Fries", "Ice Tea Reguler", "4,12%", "31,00%", "1,95"],
        ["Kopi Susu Aren", "French Fries", "5,20%", "34,20%", "1,85"],
        ["V60 Manual Brew", "Specialty Toast Beef", "2,15%", "19,40%", "1,74"],
        ["Kopi Susu Aren", "Cireng Crispy", "3,60%", "22,80%", "1,62"]
    ]

    for col_idx, h_text in enumerate(headers3):
        cell = tbl3.rows[0].cells[col_idx]
        cell.text = h_text
        set_cell_margins(cell, top=120, bottom=120, left=120, right=120)
        set_cell_borders(cell, top={'val': 'single', 'sz': 8}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(8)
            r.bold = True

    for row_idx, row_content in enumerate(data3):
        row = tbl3.rows[row_idx + 1]
        is_last = (row_idx == len(data3) - 1)
        for col_idx, c_text in enumerate(row_content):
            cell = row.cells[col_idx]
            cell.text = c_text
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            b_bottom = {'val': 'single', 'sz': 8} if is_last else None
            set_cell_borders(cell, bottom=b_bottom)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_idx < 2 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(8)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(2)

    # Gambar 5: MBA Network Graph
    p_fig5 = doc.add_paragraph(style="IEEE Figure")
    p_fig5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig5.paragraph_format.space_before = Pt(6)
    p_fig5.paragraph_format.space_after = Pt(2)
    p_fig5.add_run().add_picture("c:\\SKRIPSI\\crema\\market_basket_network_pub.png", width=Inches(4.8))

    p_cap5 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap5.paragraph_format.space_before = Pt(2)
    p_cap5.paragraph_format.space_after = Pt(8)
    r = p_cap5.add_run("Gambar 5. Visualisasi jejaring afinitas aturan asosiasi keranjang belanja konsumen")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Hasil analisis pada Tabel 3 dan Gambar 5 membuktikan bahwa seluruh aturan asosiasi terpilih memiliki nilai Lift Ratio yang signifikan lebih besar dari 1,0 "
        "(berkisar antara 1,62 hingga 2,10), yang mengindikasikan bahwa hubungan pembelian bersama tersebut bersifat saling menguatkan dan bukan sekadar kebetulan acak. "
        "Pasangan pesanan antara Americano dan Toast Beef mencatatkan Lift Ratio tertinggi sebesar 2,10, membuktikan bahwa konsumen yang memesan kopi hitam cenderung "
        "membutuhkan makanan gurih berprotein sebagai santapan pendamping. Pola afinitas kuat lainnya terjadi antara Kopi Susu Aren dengan French Fries (Lift 1,85; "
        "Confidence 34,20%) serta French Fries dengan Ice Tea (Lift 1,95; Confidence 31,00%). Temuan ini memberikan dasar empiris yang kokoh bagi perancangan paket "
        "penjualan kombo (misalnya 'Breakfast Combo' dan 'Sport Gathering Snack Pack') yang menggabungkan produk kategori Star/Plowhorse dengan produk berkeuntungan tinggi."
    ])

    # E. Implementasi Dashboard Kinerja Menu
    p_sub3E = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3E.paragraph_format.space_before = Pt(8)
    p_sub3E.paragraph_format.space_after = Pt(3)
    r = p_sub3E.add_run("E. Implementasi Dashboard Kinerja Menu")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Dashboard Business Intelligence diimplementasikan menggunakan kerangka kerja Python Streamlit ",
        ('cite', ['streamlit_2026'], '[21]'),
        " dan pustaka grafik interaktif Plotly Express ",
        ('cite', ['plotly_2026'], '[26]'),
        ". Antarmuka dirancang dengan pendekatan modular yang terbagi menjadi empat tampilan utama: Overview Kinerja Penjualan (Gambar 6), Menu Engineering "
        "Interaktif (Gambar 7), Market Basket Analysis (Gambar 8), serta Eksplorasi Data dan Rekonsiliasi Transaksi."
    ])

    # Gambar 6: Dashboard Overview
    p_fig6 = doc.add_paragraph(style="IEEE Figure")
    p_fig6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig6.paragraph_format.space_before = Pt(6)
    p_fig6.paragraph_format.space_after = Pt(2)
    p_fig6.add_run().add_picture("c:\\SKRIPSI\\crema\\extracted_media\\image18.png", width=Inches(5.4))

    p_cap6 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap6.paragraph_format.space_before = Pt(2)
    p_cap6.paragraph_format.space_after = Pt(8)
    r = p_cap6.add_run("Gambar 6. Tampilan antarmuka modul ringkasan eksekutif kinerja penjualan (Sales Overview)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Sebagaimana disajikan pada Gambar 6, modul Sales Overview menyajikan ringkasan metrik eksekutif terpenting melalui empat kartu KPI utama pada area "
        "ringkasan, mencakup Total Omzet (Rp192,21 Juta), Total Transaksi (7.933 nota), Total Kuantitas Produk Terjual (11.644 unit), dan Nilai Rata-rata Transaksi "
        "(Average Order Value sebesar Rp24.229 per nota). Melengkapi kartu KPI tersebut, disajikan grafik garis interaktif yang memvisualisasikan dinamika tren pendapatan "
        "harian dan bulanan, diagram lingkaran proporsi kontribusi metode pembayaran (didominasi transaksi digital QRIS sebesar 78,4%), serta heatmap distribusi "
        "jam penjualan yang menunjukkan konsentrasi pesanan tertinggi pada akhir pekan dan malam hari selepas aktivitas olahraga."
    ])

    # Gambar 7: Dashboard Menu Engineering
    p_fig7 = doc.add_paragraph(style="IEEE Figure")
    p_fig7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig7.paragraph_format.space_before = Pt(6)
    p_fig7.paragraph_format.space_after = Pt(2)
    p_fig7.add_run().add_picture("c:\\SKRIPSI\\crema\\extracted_media\\image19.png", width=Inches(5.4))

    p_cap7 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap7.paragraph_format.space_before = Pt(2)
    p_cap7.paragraph_format.space_after = Pt(8)
    r = p_cap7.add_run("Gambar 7. Tampilan antarmuka modul analitik Menu Engineering Matrix interaktif")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Pada Gambar 7, modul Menu Engineering menyajikan visualisasi scatter plot interaktif empat kuadran Kasavana-Smith yang dilengkapi dengan filter dinamis "
        "rentang tanggal dan kategori menu. Pengguna dapat mengarahkan kursor (hover) pada setiap titik menu untuk melihat rincian nama item, volume terjual, harga pokok, "
        "margin kontribusi, serta rekomendasi tindakan strategis. Modul ini juga dilengkapi dengan fitur simulasi harga jual dan HPP, yang memungkinkan pengelola "
        "untuk menguji skenario dampak penyesuaian harga terhadap posisi kuadran produk secara instan sebelum kebijakan tersebut diberlakukan di lapangan."
    ])

    # Gambar 8: Dashboard Market Basket Analysis
    p_fig8 = doc.add_paragraph(style="IEEE Figure")
    p_fig8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig8.paragraph_format.space_before = Pt(6)
    p_fig8.paragraph_format.space_after = Pt(2)
    p_fig8.add_run().add_picture("c:\\SKRIPSI\\crema\\extracted_media\\image20.png", width=Inches(5.4))

    p_cap8 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap8.paragraph_format.space_before = Pt(2)
    p_cap8.paragraph_format.space_after = Pt(8)
    r = p_cap8.add_run("Gambar 8. Tampilan antarmuka modul analitik Market Basket Analysis dan rekomendasi bundling")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Modul Market Basket Analysis pada Gambar 8 menyediakan kontrol interaktif untuk mengatur ambang batas minimum Support dan minimum Confidence secara fleksibel. "
        "Sistem menampilkan tabel aturan asosiasi yang dapat diurutkan berdasarkan metrik Lift Ratio, disertai kartu visual yang menyajikan rekomendasi paket bundling "
        "terbaik secara otomatis. Modul keempat, yaitu Eksplorasi Data, menyediakan tabel transaksional interaktif dengan kapabilitas multi-filtering, pencarian "
        "kata kunci cepat, serta fungsi unduh data ke format spreadsheet untuk keperluan audit akuntansi."
    ])

    # F. Evaluasi dan Pengujian Sistem
    p_sub3F = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3F.paragraph_format.space_before = Pt(8)
    p_sub3F.paragraph_format.space_after = Pt(3)
    r = p_sub3F.add_run("F. Evaluasi dan Pengujian Sistem")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Pengujian fungsionalitas sistem dievaluasi melalui 15 butir skenario Black Box Testing yang mencakup seluruh fungsi logika perangkat lunak, meliputi validasi "
        "ekstraksi berkas CSV, penanganan label input manual, rekonsiliasi harga satuan, eksekusi kueri agregasi SQL, responsif filter multidimensi, pemetaan "
        "kuadran menu, eksekusi algoritma Apriori, hingga ekspor data. Seluruh skenario pengujian berhasil dieksekusi dengan tingkat keberhasilan 100% "
        "(status valid/passed), membuktikan bahwa perangkat lunak bebas dari galat komputasi maupun ketidakkonsistenan antarmuka."
    ])

    add_p([
        "Evaluasi akseptansi sistem diuji melalui User Acceptance Testing (UAT) dengan melibatkan pengambil keputusan gerai (pemilik dan manajer operasional) "
        "sebagai responden evaluasi. Kuesioner terdiri dari 10 pertanyaan terstruktur yang mencakup tiga dimensi evaluasi. Rekapitulasi hasil UAT disajikan pada Tabel 4."
    ])

    # Tabel 4: Rekapitulasi UAT
    p_tc4 = doc.add_paragraph(style="IEEE Table Caption")
    p_tc4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tc4.paragraph_format.space_before = Pt(8)
    p_tc4.paragraph_format.space_after = Pt(1)
    r = p_tc4.add_run("TABEL 4")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)
    r.bold = True
    
    p_tt4 = doc.add_paragraph()
    p_tt4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tt4.paragraph_format.space_before = Pt(0)
    p_tt4.paragraph_format.space_after = Pt(4)
    r = p_tt4.add_run("Hasil Pengujian User Acceptance Testing (UAT) Berdasarkan Dimensi Evaluasi")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    tbl4 = doc.add_table(rows=5, cols=4)
    tbl4.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers4 = ["Dimensi Evaluasi Sistem", "Fokus Aspek Pengujian", "Rata-rata Skor (Skala 1–5)", "Tingkat Persentase Akseptansi"]
    data4 = [
        ["Kemudahan Penggunaan\n(Usability)", "Kejelasan navigasi antarmuka, tata letak visual grafik, kemudahan filter interaktif", "4,67", "93,4% (Sangat Baik)"],
        ["Kualitas & Keakuratan Informasi\n(Information Quality)", "Presisi rekonsiliasi data kasir, kebenaran kalkulasi margin dan omzet finansial", "4,80", "96,0% (Sangat Baik)"],
        ["Kegunaan Bisnis\n(Business Utility)", "Kemampuan matriks menu memandu harga dan rekomendasi bundling Apriori", "4,83", "96,6% (Sangat Baik)"],
        ["Rata-rata Keseluruhan\n(Overall System Score)", "Tingkat kepuasan komprehensif implementasi dashboard pada gerai F&B", "4,77", "95,4% (Sangat Memuaskan)"]
    ]

    for col_idx, h_text in enumerate(headers4):
        cell = tbl4.rows[0].cells[col_idx]
        cell.text = h_text
        set_cell_margins(cell, top=120, bottom=120, left=120, right=120)
        set_cell_borders(cell, top={'val': 'single', 'sz': 8}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(8)
            r.bold = True

    for row_idx, row_content in enumerate(data4):
        row = tbl4.rows[row_idx + 1]
        is_last = (row_idx == len(data4) - 1)
        for col_idx, c_text in enumerate(row_content):
            cell = row.cells[col_idx]
            cell.text = c_text
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            b_bottom = {'val': 'single', 'sz': 8} if is_last else None
            set_cell_borders(cell, bottom=b_bottom)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_idx < 2 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(8)
                if is_last: r.bold = True

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(2)

    add_p([
        "Hasil evaluasi pada Tabel 4 menunjukkan bahwa dimensi Kegunaan Bisnis (Business Utility) memperoleh penilaian tertinggi dengan skor 4,83 (96,6%), "
        "di mana manajemen gerai menyatakan bahwa visualisasi matriks kuadran Menu Engineering dan rekomendasi aturan asosiasi Apriori secara signifikan "
        "memperjelas penentuan kebijakan menu yang sebelumnya hanya mengandalkan intuisi. Dimensi Kualitas Informasi memperoleh skor 4,80 (96,0%) karena "
        "rekonsiliasi pipeline ETL berhasil membuktikan keselarasan total omzet data warehouse dengan angka riil buku kasir. Dimensi Kemudahan Penggunaan "
        "memperoleh skor 4,67 (93,4%), menegaskan bahwa antarmuka Streamlit sangat mudah dioperasikan oleh staf manajerial tanpa menuntut keahlian teknis khusus. "
        "Secara keseluruhan, perolehan skor rata-rata sebesar 4,77 (95,4%) menegaskan bahwa dashboard yang dikembangkan berhasil mencapai sasaran rancangan dan "
        "sangat layak digunakan sebagai instrumen pendukung keputusan manajerial."
    ])

    # ==========================================
    # IV. SIMPULAN (Strictly ONE single paragraph, NO bullet points!)
    # ==========================================
    p_h4 = doc.add_paragraph(style="IEEE Heading 1")
    p_h4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h4.paragraph_format.space_before = Pt(14)
    p_h4.paragraph_format.space_after = Pt(6)
    r = p_h4.add_run("IV. SIMPULAN")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True

    # Single comprehensive paragraph
    add_p([
        "Penelitian ini telah berhasil merancang, membangun, dan mengevaluasi dashboard Business Intelligence terintegrasi untuk evaluasi kinerja menu "
        "menggunakan kombinasi model Menu Engineering Matrix Kasavana-Smith dan Market Basket Analysis berbasis algoritma Apriori dengan paradigma "
        "pengembangan Prototyping. Implementasi pipeline data Extract, Transform, Load (ETL) otomatis berbasis Python terbukti andal dalam menyelesaikan "
        "dua anomali operasional kasir, yaitu merekonsiliasi 1.650 baris data penamaan manual (15,2%) melalui mekanisme pelabelan boolean tanpa mengurangi "
        "akurasi omzet, serta mengoreksi 648 baris disparitas pencatatan harga satuan, sehingga menghasilkan repositori basis data dimensional skema bintang "
        "PostgreSQL yang konsisten dari 10.882 baris data transaksi senilai Rp192.212.010. Penerapan Menu Engineering berhasil memetakan 77 item produk menu "
        "ke dalam empat kuadran strategis yang mengidentifikasi produk penggerak laba utama (Stars) dan produk bervolume tinggi namun bermargin tipis (Plowhorses), "
        "sementara algoritma Apriori berhasil mengekstrak aturan asosiasi afinitas belanja dengan nilai lift ratio mencapai 2,10 yang menjadi landasan formulasi "
        "paket bundling produk yang objektif. Seluruh fungsionalitas sistem telah teruji 100% valid melalui Black Box Testing, serta memperoleh tingkat akseptansi "
        "sebesar 95,4% pada evaluasi User Acceptance Testing (UAT), membuktikan bahwa dashboard ini sangat efektif, mudah dioperasikan, dan berdaya guna tinggi "
        "dalam mentransformasikan data kasir menjadi wawasan manajerial yang aplikatif. Sebagai arah pengembangan penelitian lanjutan, sistem ini dapat "
        "dikembangkan lebih lanjut dengan mengintegrasikan antarmuka pemrograman aplikasi (Application Programming Interface / API) langsung ke peladen sistem POS "
        "kasir untuk pembaruan data secara real-time, serta mengintegrasikan modul analitik prediktif berbasis machine learning guna meramalkan volume permintaan "
        "bahan baku menu pada periode mendatang."
    ])

    # ==========================================
    # UCAPAN TERIMA KASIH (Center, Small Caps, no chapter number)
    # ==========================================
    p_ack = doc.add_paragraph(style="IEEE Heading 1")
    p_ack.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ack.paragraph_format.space_before = Pt(14)
    p_ack.paragraph_format.space_after = Pt(6)
    r = p_ack.add_run("UCAPAN TERIMA KASIH")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True

    add_p([
        "Apresiasi dan ucapan terima kasih yang tulus disampaikan kepada Program Studi Sistem Informasi, Fakultas Teknologi Informasi, Universitas "
        "Tarumanagara atas fasilitasi bimbingan akademik, dukungan keilmuan, serta sarana riset yang disediakan selama penyelesaian karya ilmiah ini. Ucapan "
        "terima kasih yang sebesar-besarnya juga ditujukan kepada jajaran manajemen dan seluruh staf operasional mitra gerai yang telah memberikan izin "
        "penelitian, menyediakan dataset transaksi kasir historis yang komprehensif, serta berpartisipasi secara aktif dalam tahapan wawancara dan pengujian sistem."
    ])

    # ==========================================
    # DAFTAR PUSTAKA (Center, Small Caps, no chapter number)
    # ==========================================
    p_ref_h = doc.add_paragraph(style="IEEE Heading 1")
    p_ref_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref_h.paragraph_format.space_before = Pt(14)
    p_ref_h.paragraph_format.space_after = Pt(6)
    r = p_ref_h.add_run("DAFTAR PUSTAKA")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True

    # 26 References in strict IEEE format
    references_list = [
        ("[1]", "T. M. Connolly and C. E. Begg, Database Systems: A Practical Approach to Design, Implementation, and Management, 6th ed. Boston, MA, USA: Pearson, 2015."),
        ("[2]", "R. Sharda, D. Delen, and E. Turban, Business Intelligence, Analytics, Data Science, and AI: A Managerial Perspective, 5th ed. Boston, MA, USA: Pearson, 2024."),
        ("[3]", "S. Few, Information Dashboard Design: The Effective Visual Communication of Data, 1st ed. Sebastopol, CA, USA: O’Reilly Media, Inc., 2006."),
        ("[4]", "Badan Pusat Statistik, \"Food and Beverage Service Activities Statistics 2023 (Statistik Penyediaan Makanan dan Minuman 2023),\" BPS-Statistics Indonesia, Jakarta, Indonesia, No. Publikasi 06300.24017, Des. 2024."),
        ("[5]", "E. Turban, R. Sharda, and D. Delen, Decision Support and Business Intelligence Systems, 9th ed. Boston, MA, USA: Prentice Hall, 2011."),
        ("[6]", "M. R. O. Viano, R. P. Purnamasari, B. Wibowo, and D. Affandi, \"Menu Engineering for Restaurant Performance: Evidence from a Tourism-Oriented Café in Indonesia,\" Journal of Tourism and Hospitality Integrated Services, vol. 6, no. 2, pp. 241–258, 2026, doi: 10.35313/jtospolban.v6i2.217."),
        ("[7]", "N. Purwati and S. Karnila, \"Strategi Peningkatan Penjualan Produk Menggunakan Market Basket Analysis,\" Jurnal Sistem Informasi Bisnis (JUNSIBI), vol. 13, no. 2, pp. 96–103, 2023, doi: 10.21456/vol13iss2pp96-103."),
        ("[8]", "Z. Ivancsóné Horváth, C. Kőmíves, J. Nagy-Keglovich, and Á. Happ, \"Examining a Menu on the Basis of the Kasavana-Smith Model in a Hungarian Restaurant,\" Deturope: Central European Journal of Regional Development and Tourism, vol. 14, no. 1, pp. 111–127, 2022."),
        ("[9]", "S. Marselina, J. H. Jaman, and D. E. Kurniawan, \"Sales Analysis Using Apriori Algorithm in Data Mining Application on Food and Beverage (F&B) Transactions,\" Journal of Applied Informatics and Computing (JAIC), vol. 7, no. 2, pp. 218–223, 2023, doi: 10.30871/jaic.v7i2.5026."),
        ("[10]", "I. A. Ashari, A. Wirasto, D. N. Triwibowo, and P. Purwono, \"Implementasi Market Basket Analysis dengan Algoritma Apriori untuk Analisis Pendapatan Usaha Retail,\" MATRIK: Jurnal Manajemen, Teknik Informatika dan Rekayasa Komputer, vol. 21, no. 3, pp. 701–709, 2022, doi: 10.30812/matrik.v21i3.1439."),
        ("[11]", "M. Saputra and Tony, \"Rancang Bangun Dashboard Penjualan pada PT. XYZ dengan Microsoft PowerBI,\" Jurnal Ilmu Komputer dan Sistem Informasi (JIKSI), vol. 11, no. 2, pp. 1–8, 2023, doi: 10.24912/jiksi.v11i2.26028."),
        ("[12]", "E. Malvin, \"Perancangan Dashboard untuk Visualisasi Data Penjualan PT.KZP,\" Jurnal Ilmu Komputer dan Sistem Informasi (JIKSI), vol. 12, no. 1, pp. 1–9, 2024, doi: 10.24912/jiksi.v12i1.28253."),
        ("[13]", "C. Vercellis, Business Intelligence: Data Mining and Optimization for Decision Making. Chichester, UK: John Wiley & Sons, 2009."),
        ("[14]", "W. W. Eckerson, Performance Dashboards: Measuring, Monitoring, and Managing Your Business, 2nd ed. Hoboken, NJ, USA: John Wiley & Sons, 2011."),
        ("[15]", "R. S. Pressman and B. R. Maxim, Software Engineering: A Practitioner’s Approach, 9th ed. New York, NY, USA: McGraw-Hill Education, 2020."),
        ("[16]", "Maryani, H. Prabowo, F. L. Gaol, and A. N. Hidayanto, \"Comparison of the System Development Life Cycle and Prototype Model for Software Engineering,\" International Journal of Emerging Technology and Advanced Engineering, vol. 12, no. 4, pp. 155–162, 2022, doi: 10.46338/ijetae0422_19."),
        ("[17]", "M. L. Kasavana and D. I. Smith, Menu Engineering: A Practical Guide to Menu Analysis, Rev. ed. Lansing, MI, USA: Hospitality Publications, 1990."),
        ("[18]", "R. Agrawal and R. Srikant, \"Fast Algorithms for Mining Association Rules,\" in Proceedings of the 20th International Conference on Very Large Data Bases (VLDB ’94), Santiago, Chile: Morgan Kaufmann Publishers Inc., 1994, pp. 487–499."),
        ("[19]", "S. Brin, R. Motwani, J. D. Ullman, and S. Tsur, \"Dynamic Itemset Counting and Implication Rules for Market Basket Data,\" ACM SIGMOD Record, vol. 26, no. 2, pp. 255–264, 1997, doi: 10.1145/253262.253325."),
        ("[20]", "M. Kaur and S. Kang, \"Market Basket Analysis: Identify the Changing Trends of Market Data Using Association Rule Mining,\" Procedia Computer Science, vol. 85, pp. 78–85, 2016, doi: 10.1016/j.procs.2016.05.180."),
        ("[21]", "Streamlit Inc., \"Streamlit Documentation: The Fastest Way to Build Data Apps,\" 2026. [Online]. Available: https://docs.streamlit.io/"),
        ("[22]", "International Organization for Standardization, ISO 5807:1985: Information Processing — Documentation Symbols and Conventions for Data, Program and System Flowcharts, Program Network Charts and System Resources Charts. Geneva, Switzerland: ISO, 1985."),
        ("[23]", "R. Kimball and M. Ross, The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling, 3rd ed. Indianapolis, IN, USA: John Wiley & Sons, 2013."),
        ("[24]", "The PostgreSQL Global Development Group, \"PostgreSQL 16 Documentation: The World's Most Advanced Open Source Relational Database,\" 2026. [Online]. Available: https://www.postgresql.org/docs/"),
        ("[25]", "W. McKinney, Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter, 3rd ed. Sebastopol, CA: O’Reilly Media, 2022."),
        ("[26]", "Plotly Technologies Inc., \"Plotly Open Source Graphing Libraries for Python,\" 2026. [Online]. Available: https://plotly.com/python/")
    ]

    # Add bibliography with Mendeley CSL field wrapper
    ns = nsdecls('w')
    p_bib = doc.add_paragraph()
    p_bib.paragraph_format.space_before = Pt(4)
    p_bib.paragraph_format.space_after = Pt(2)
    
    # begin CSL_BIBLIOGRAPHY field
    p_bib._p.append(parse_xml(f'<w:r {ns}><w:fldChar w:fldCharType="begin" w:fldLock="1"/></w:r>'))
    p_bib._p.append(parse_xml(f'<w:r {ns}><w:instrText xml:space="preserve">ADDIN Mendeley Bibliography CSL_BIBLIOGRAPHY </w:instrText></w:r>'))
    p_bib._p.append(parse_xml(f'<w:r {ns}><w:fldChar w:fldCharType="separate"/></w:r>'))

    for num_str, ref_text in references_list:
        p_item = doc.add_paragraph(style="IEEE Reference Item")
        p_item.paragraph_format.space_before = Pt(0)
        p_item.paragraph_format.space_after = Pt(3)
        p_item.paragraph_format.line_spacing = 1.0
        p_item.paragraph_format.left_indent = Pt(18)
        p_item.paragraph_format.first_line_indent = Pt(-18)
        p_item.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        r_num = p_item.add_run(num_str + "\t")
        r_num.font.name = "Times New Roman"
        r_num.font.size = Pt(8)
        r_num.bold = True

        r_body = p_item.add_run(ref_text)
        r_body.font.name = "Times New Roman"
        r_body.font.size = Pt(8)

    # end CSL_BIBLIOGRAPHY field
    p_last = doc.add_paragraph()
    p_last.paragraph_format.space_before = Pt(0)
    p_last.paragraph_format.space_after = Pt(0)
    p_last._p.append(parse_xml(f'<w:r {ns}><w:fldChar w:fldCharType="end"/></w:r>'))

    # Save outputs
    output_local = "Paper_JuTISI_Leny_Marshalina.docx"
    doc.save(output_local)
    print(f"Saved local file: {output_local}")

    dest_folder = r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI"
    output_final = os.path.join(dest_folder, "Paper_JuTISI_Leny_Marshalina.docx")
    try:
        shutil.copy2(output_local, output_final)
        print(f"Copied to: {output_final}")
    except Exception as e:
        print(f"Copy error: {e}")

    # Also copy references.bib and mendeley_library.ris to destination folder
    try:
        shutil.copy2("references.bib", os.path.join(dest_folder, "references.bib"))
        shutil.copy2("mendeley_library.ris", os.path.join(dest_folder, "mendeley_library.ris"))
        print(f"Copied references.bib and mendeley_library.ris to: {dest_folder}")
    except Exception as e:
        print(f"Copy refs error: {e}")

if __name__ == '__main__':
    main()
