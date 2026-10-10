import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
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

    print("Template body cleared. Constructing JuTISI draft research paper based on thesis design...")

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
                    keys = seg[1]
                    display = seg[2]
                    items = [csl_db[k] for k in keys if k in csl_db]
                    csl_obj = create_csl_json(items, display)
                    add_csl_citation_field(p, csl_obj, display)
        return p

    # 1. JUDUL BAHASA INDONESIA (Max 12 kata, no place/institution names, Title style 24pt Center)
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
        "sehingga memerlukan evaluasi kinerja menu secara objektif berbasis data transaksi kasir riil. Sistem kasir "
        "Point of Sale konvensional umumnya hanya menyajikan rekapitulasi penjualan agregat dan rentan terhadap anomali "
        "pencatatan manual, tanpa menyediakan kapabilitas analitik diagnostik maupun preskriptif portofolio produk. "
        "Penelitian ini bertujuan merancang arsitektur dashboard Business Intelligence terintegrasi yang menggabungkan "
        "model Rekayasa Menu (Menu Engineering Matrix) Kasavana-Smith dan Analisis Keranjang Belanja (Market Basket Analysis) "
        "menggunakan algoritma Apriori. Metode pengembangan yang diterapkan mengacu pada model Prototyping yang mencakup "
        "tahapan komunikasi, perencanaan cepat, dan pemodelan desain cepat. Analisis data historis terhadap 10.882 baris rincian "
        "transaksi dari 7.933 nota pesanan unik selama satu tahun kalender berhasil memetakan kebutuhan lima indikator kinerja "
        "utama (KPI) dan merumuskan solusi rekonsiliasi terhadap 1.650 baris label manual (15,2%) serta 648 baris disparitas harga "
        "satuan. Hasil perancangan sistem mencakup pipeline Extract, Transform, Load (ETL) otomatis berbasis Python, repositori "
        "basis data dimensional skema bintang (Star Schema) pada PostgreSQL, formulasi matematis matriks empat kuadran menu, "
        "serta desain antarmuka interaktif empat modul visualisasi berbasis Streamlit (Overview, Menu Performance, Market Basket "
        "Analysis, dan Data Management). Cetak biru perancangan ini menghasilkan rancangan sistem analitik terpadu yang siap "
        "diimplementasikan pada tahap konstruksi dan pengujian berikutnya guna mendukung pengambilan keputusan strategis manajerial."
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

    # 5. JUDUL BAHASA INGGRIS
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
        "anomalies, lacking diagnostic and prescriptive capabilities. This study aims to design an integrated Business "
        "Intelligence dashboard combining Kasavana-Smith's Menu Engineering Matrix and Market Basket Analysis via the "
        "Apriori algorithm. The development methodology follows the Prototyping paradigm focusing on communication, quick "
        "planning, and quick design modeling phases. Analysis of a historical dataset comprising 10,882 transaction item rows "
        "across 7,933 unique orders over one full calendar year successfully identified requirements for five key performance "
        "indicators (KPIs) and formulated reconciliation procedures for 1,650 manual-input entries (15.2%) and 648 unit price "
        "disparities. The system design results include an automated Python-based Extract, Transform, Load (ETL) pipeline, a "
        "dimensional star schema data warehouse in PostgreSQL, mathematical formulations for four-quadrant menu categorization, "
        "and four modular interactive Streamlit interface wireframes (Overview, Menu Performance, Market Basket Analysis, "
        "and Data Management). This comprehensive architectural blueprint provides a solid foundation ready for full-scale "
        "construction and subsequent empirical testing to empower data-driven managerial decision-making."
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

    add_p([
        "Sektor penyediaan makanan dan minuman (food and beverage) merupakan salah satu pilar industri dengan kontribusi strategis "
        "terhadap pertumbuhan ekonomi nasional di Indonesia, khususnya pada segmen Usaha Mikro, Kecil, dan Menengah (UMKM). Berdasarkan data resmi "
        "Badan Pusat Statistik (BPS), populasi usaha penyediaan makanan dan minuman nasional mencatatkan ekspansi sebesar 21,13% dari 4,01 juta "
        "unit usaha menjadi 4,85 juta unit usaha, dengan akumulasi nilai perputaran pasar yang melonjak 48,04% dari Rp674,38 triliun menjadi "
        "Rp998,37 triliun ",
        ('cite', ['bps-statistics indonesia (badan pusat statistik)_2024'], '[4]'),
        ". Lonjakan volume usaha tersebut secara inheren memperketat intensitas kompetisi pasar, sehingga menuntut pengelola gerai untuk mengoptimalkan "
        "efisiensi operasional dan merumuskan strategi penawaran produk berbasis bukti empiris. Dalam operasional harian, setiap transaksi kasir menghasilkan "
        "jejak data digital yang merekam volume penjualan per menu, preferensi kanal pembayaran, hingga dinamika fluktuasi waktu pemesanan. Data ini "
        "merupakan aset strategis yang sangat berharga apabila dikelola melalui sistem basis data yang terintegrasi dan terstruktur ",
        ('cite', ['connolly_2015'], '[1]'),
        ". Namun demikian, sebagian besar pelaku usaha F&B skala menengah ke bawah belum mampu mendayagunakan aset data transaksi tersebut secara optimal "
        "akibat ketiadaan instrumen analitik pemrosesan data yang memadai."
    ])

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
        "mengidentifikasi anomali secara dini, dan melakukan eksplorasi informasi mendalam secara instan ",
        ('cite', ['few_2006'], '[3]'),
        ", ",
        ('cite', ['eckerson_2011'], '[14]'),
        ". Pemanfaatan sistem pendukung keputusan berbasis BI memungkinkan manajemen gerai untuk beralih dari pengambilan keputusan yang bertumpu pada "
        "asumsi subjektif menuju tata kelola bisnis yang berlandaskan fakta matematis ",
        ('cite', ['turban_2011'], '[5]'),
        "."
    ])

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

    add_p([
        "Dalam disiplin manajemen operasional restoran, evaluasi portofolio produk dapat dianalisis secara terstruktur menggunakan "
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
        "sehingga wawasan asosiasi produk tidak dapat diakses secara langsung oleh pengambil keputusan dalam aktivitas pemantauan operasional."
    ])

    add_p([
        "Di sisi perancangan visualisasi bisnis, sejumlah penelitian telah mengembangkan rancangan dashboard penjualan interaktif, seperti perancangan dashboard penjualan "
        "menggunakan Microsoft PowerBI oleh Saputra dan Tony ",
        ('cite', ['saputra_2023'], '[11]'),
        " serta Malvin ",
        ('cite', ['malvin_2024'], '[12]'),
        ". Akan tetapi, solusi dashboard yang diteliti umumnya bertumpu pada platform perangkat lunak berpemilik (proprietary) yang memberlakukan biaya lisensi "
        "berkala, memerlukan spesifikasi komputasi awan berbayar, dan terbatas pada visualisasi tren deskriptif dasar tanpa menyertakan pemodelan analitik "
        "preskriptif seperti rekayasa matriks menu dan aturan asosiasi keranjang belanja. Selain itu, aspek penanganan anomali data mentah kasir UMKM—seperti data "
        "pencatatan manual dan inkonsistensi harga satuan—belum dibahas secara komprehensif dalam literatur rancang bangun dashboard sebelumnya."
    ])

    add_p([
        "Guna menjembatani kesenjangan riset tersebut, kebaruan (novelty) dari penelitian ini terletak pada perancangan terpadu yang memadukan rekayasa pipeline data "
        "Extract, Transform, Load (ETL) terotomasi untuk membersihkan dan merekonsiliasi anomali data kasir POS, perancangan basis data dimensional "
        "skema bintang (Star Schema) Ralph Kimball ",
        ('cite', ['kimball_2013'], '[23]'),
        ", serta penggabungan dua paradigma analitik preskriptif sekaligus: Menu Engineering Matrix Kasavana-Smith dan Market Basket Analysis berbasis Apriori. "
        "Seluruh komponen tersebut dirancang ke dalam sebuah arsitektur dashboard web terpadu yang berbasis pustaka sumber terbuka (open-source) "
        "Python Streamlit ",
        ('cite', ['streamlit_2026'], '[21]'),
        " dan PostgreSQL ",
        ('cite', ['postgresql_2026'], '[24]'),
        ". Pendekatan ini menghasilkan cetak biru sistem Business Intelligence yang mandiri, berbiaya rendah, bebas ketergantungan lisensi komersial, "
        "serta memiliki kapabilitas interaktif tinggi untuk memandu formulasi strategi penetapan harga, penataan menu, dan perancangan "
        "paket bundling yang tepat sasaran. Berdasarkan landasan pemikiran tersebut, tujuan dari penelitian ini adalah merancang arsitektur data warehouse, "
        "pipeline ETL, serta desain antarmuka dashboard kinerja menu berbasis rekayasa menu dan analisis keranjang belanja guna menyediakan instrumen pendukung "
        "keputusan manajerial yang akurat dan interaktif bagi gerai makanan dan minuman."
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

    # A. Model Pengembangan Perangkat Lunak
    p_subA = doc.add_paragraph(style="IEEE Heading 2")
    p_subA.paragraph_format.space_before = Pt(8)
    p_subA.paragraph_format.space_after = Pt(3)
    r = p_subA.add_run("A. Model Pengembangan Perangkat Lunak")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Rancangan penelitian dalam merancang dashboard Business Intelligence ini mengadopsi model Prototyping ",
        ('cite', ['pressman_2020'], '[15]'),
        ", ",
        ('cite', ['maryani_2022'], '[16]'),
        ". Model Prototyping dipilih karena perancangan antarmuka visualisasi data dan sistem analitik memerlukan partisipasi intensif dari pengguna akhir "
        "(pemilik gerai dan staf operasional) untuk memastikan bahwa struktur informasi, tata letak visual metrik bisnis, serta alur navigasi sesuai dengan "
        "kebutuhan operasional harian. Pendekatan iteratif ini memungkinkan evaluasi dan penyempurnaan desain secara berkesinambungan. Siklus tahapan "
        "model Prototyping disajikan pada Gambar 1."
    ])

    # Gambar 1: Model Prototype Pressman (thesis_media/image4.png)
    p_fig1 = doc.add_paragraph(style="IEEE Figure")
    p_fig1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig1.paragraph_format.space_before = Pt(6)
    p_fig1.paragraph_format.space_after = Pt(2)
    p_fig1.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image4.png", width=Inches(3.8))

    p_cap1 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_before = Pt(2)
    p_cap1.paragraph_format.space_after = Pt(8)
    r = p_cap1.add_run("Gambar 1. Tahapan siklus perancangan sistem mengacu pada model Prototyping")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Sebagaimana ditunjukkan pada Gambar 1, model Prototyping terdiri dari lima tahapan berulang:",
    ])

    add_p([
        ("run", "1. Komunikasi (Communication): ", {"italic": True}),
        "Pengumpulan kebutuhan awal melalui wawancara terstruktur bersama pemilik gerai untuk mengidentifikasi kendala evaluasi kasir dan merumuskan metrik KPI utama."
    ], first_line_indent=18.0)

    add_p([
        ("run", "2. Perencanaan Cepat (Quick Plan): ", {"italic": True}),
        "Penyusunan rencana teknis pengembangan, pemilihan pustaka pemrograman berbasis open-source (Python, Streamlit, PostgreSQL), dan penentuan arsitektur sistem."
    ], first_line_indent=18.0)

    add_p([
        ("run", "3. Pemodelan Desain Cepat (Modeling Quick Design): ", {"italic": True}),
        "Perancangan representasi konseptual, pembuatan skema bintang basis data data warehouse, perancangan diagram alir logika ETL, dan penyusunan wireframe visual antarmuka dashboard."
    ], first_line_indent=18.0)

    add_p([
        ("run", "4. Konstruksi Purwarupa (Construction of Prototype): ", {"italic": True}),
        "Tahap penerjemahan desain ke dalam kode program yang meliputi skrip pembersihan data ETL, tabel basis data relasional, modul komputasi analitik, dan visualisasi Streamlit."
    ], first_line_indent=18.0)

    add_p([
        ("run", "5. Penyerahan dan Umpan Balik (Deployment, Delivery, and Feedback): ", {"italic": True}),
        "Penyajian purwarupa kepada pengguna akhir untuk dievaluasi kesesuaiannya, di mana setiap masukan digunakan sebagai umpan balik untuk siklus iterasi berikutnya."
    ], first_line_indent=18.0)

    # B. Prosedur Perancangan Sistem
    p_subB = doc.add_paragraph(style="IEEE Heading 2")
    p_subB.paragraph_format.space_before = Pt(8)
    p_subB.paragraph_format.space_after = Pt(3)
    r = p_subB.add_run("B. Prosedur Perancangan Sistem")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Prosedur perancangan sistem menggambarkan urutan langkah komprehensif dari penerimaan berkas data mentah kasir hingga penyajian informasi visual pada antarmuka. "
        "Guna membedakan peran antara interaksi pengguna dan pemrosesan otomatis oleh komputer, alur sistem dimodelkan menggunakan cross-functional system flowchart "
        "sesuai dengan konvensi standar dokumentasi diagram ISO 5807:1985 ",
        ('cite', ['iso_5807_1985'], '[22]'),
        ", sebagaimana disajikan pada Gambar 2."
    ])

    # Gambar 2: Flowchart Keseluruhan Sistem (thesis_media/image14.png)
    p_fig2 = doc.add_paragraph(style="IEEE Figure")
    p_fig2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig2.paragraph_format.space_before = Pt(6)
    p_fig2.paragraph_format.space_after = Pt(2)
    p_fig2.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image14.png", width=Inches(4.6))

    p_cap2 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap2.paragraph_format.space_before = Pt(2)
    p_cap2.paragraph_format.space_after = Pt(8)
    r = p_cap2.add_run("Gambar 2. Diagram alir keseluruhan perancangan sistem pengolahan data dan interaksi pengguna")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Berdasarkan alur pada Gambar 2, rancangan prosedur sistem terbagi ke dalam dua swimlane. Pada swimlane Pengguna, aktivitas diawali dengan mengunggah "
        "berkas data transaksi mentah berekstensi CSV yang diekspor dari aplikasi kasir POS. Pada swimlane Sistem, berkas tersebut diproses melalui pipeline ETL "
        "berbasis Python untuk validasi format skema kolom, pembersihan anomali penamaan manual, dan koreksi aritmetika harga satuan. Data yang telah tervalidasi "
        "disimpan ke dalam tabel fakta dan dimensi pada repositori PostgreSQL. Mesin analitik kemudian mengeksekusi komputasi Menu Engineering Matrix untuk memetakan "
        "posisi kuadran produk serta algoritma Apriori untuk menghasilkan aturan asosiasi keranjang belanja. Informasi tersebut kemudian dirender secara visual "
        "oleh aplikasi Streamlit ke dalam bentuk kartu KPI, grafik interaktif, scatter plot, dan tabel rincian transaksi."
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
        "Data yang dianalisis dalam perancangan sistem ini merupakan dataset sekunder catatan transaksi penjualan kasir riil yang dihimpun selama satu tahun "
        "kalender penuh, yaitu sejak tanggal 23 Agustus 2025 sampai dengan 24 Agustus 2026. Dataset tersebut mencakup 10.882 baris rincian item transaksi yang berasal "
        "dari 7.933 nota pesanan unik (identifikator transaksi), dengan total kuantitas produk terjual sebanyak 11.644 unit dan total nilai transaksi terekonsiliasi "
        "sebesar Rp192.212.010. Katalog produk mencakup 77 item menu aktif yang terbagi ke dalam empat kategori: Coffee, Non-Coffee, Food/Snack, dan Mineral/Water. "
        "Karakteristik struktur kolom data mentah kasir disajikan pada Tabel 1."
    ])

    # Tabel 1: Struktur Kolom Data Mentah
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
        ["Waktu Pembayaran", "String / Datetime", "Merekam tanggal dan jam transaksi kasir (DD/MM/YYYY HH:MM:SS)", "Format string dipisahkan ke dim_date dan dim_time"],
        ["Id Transaksi", "String / Alfanumerik", "Nomor unik nota struk pemesanan kasir", "Digunakan sebagai grain keranjang transaksi Apriori"],
        ["Nama Item", "String / Teks", "Label nama produk menu yang dipesan konsumen", "Ditemukan 1.650 baris (15,2%) berlabel manual"],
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
        "Sebagaimana teridentifikasi pada Tabel 1, proses telaah data mentah menemukan dua bentuk anomali kualitas data yang signifikan. Anomali pertama adalah "
        "ditemukannya 1.650 baris data (15,2% dari total dataset) yang memiliki penamaan non-katalog, mencakup label 'INPUT MANUAL' (1.630 baris), 'INPUT_MANUAL' "
        "(5 baris), dan penamaan dengan akhiran '(MANUAL)' (15 baris). Kondisi ini terjadi ketika pesanan harus dilayani secara cepat saat antrean padat atau menu "
        "musiman belum sempat didaftarkan ke sistem kasir. Anomali kedua adalah 648 baris data (6,0%) yang mengalami disparitas pencatatan harga satuan, di mana "
        "nilai total pembayaran tercatat ulang pada kolom harga satuan meskipun kuantitas pembelian lebih dari satu unit. Kedua kondisi anomali ini diatasi melalui "
        "perancangan aturan logika transformasi pada pipeline ETL."
    ])

    # D. Rencana Pengujian Sistem
    p_subD = doc.add_paragraph(style="IEEE Heading 2")
    p_subD.paragraph_format.space_before = Pt(8)
    p_subD.paragraph_format.space_after = Pt(3)
    r = p_subD.add_run("D. Rencana Pengujian Sistem")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Guna memverifikasi rancangan sistem saat diwujudkan ke dalam purwarupa fungsional, dirumuskan rencana pengujian yang mencakup dua tingkatan evaluasi: "
        "pertama, pengujian teknis fungsionalitas menggunakan metode Black Box Testing untuk menguji validitas input-output fungsi filter parameter tanggal, "
        "agregasi kueri SQL, kalkulasi formula matriks kuadran, dan penambangan aturan Apriori tanpa melihat baris kode internal ",
        ('cite', ['pressman_2020'], '[15]'),
        "; kedua, pengujian akseptansi pengguna menggunakan metode User Acceptance Testing (UAT) yang melibatkan pemilik gerai dan manajer operasional "
        "menggunakan kuesioner skala Likert lima tingkat untuk mengukur parameter kemudahan penggunaan (usability), keakuratan informasi (information accuracy), "
        "serta relevansi kegunaan bisnis (business utility)."
    ])

    # ==========================================
    # III. HASIL DAN PEMBAHASAN (HASIL PERANCANGAN)
    # ==========================================
    p_h3 = doc.add_paragraph(style="IEEE Heading 1")
    p_h3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_h3.paragraph_format.space_before = Pt(14)
    p_h3.paragraph_format.space_after = Pt(6)
    r = p_h3.add_run("III. HASIL DAN PEMBAHASAN")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.bold = True

    # A. Hasil Analisis Kebutuhan Bisnis dan Perumusan KPI
    p_sub3A = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3A.paragraph_format.space_before = Pt(8)
    p_sub3A.paragraph_format.space_after = Pt(3)
    r = p_sub3A.add_run("A. Hasil Analisis Kebutuhan Bisnis dan Perumusan Indikator Kinerja Utama (KPI)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Berdasarkan hasil wawancara dan observasi alur penutupan kasir pada tahap komunikasi, pemilik gerai membutuhkan ringkasan kinerja penjualan harian "
        "dan mingguan yang dapat dipantau secara cepat tanpa harus membuka rekap lembar kerja manual yang terpisah. Dari analisis tersebut, dirumuskan lima "
        "indikator kinerja utama (Key Performance Indicators / KPI) yang menjadi acuan analitik sistem, sebagaimana disajikan pada Tabel 2."
    ])

    # Tabel 2: KPI Table (from Thesis Table 2.2)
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
    r = p_tt2.add_run("Hasil Perumusan Key Performance Indicators (KPI) untuk Pemantauan Kinerja")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    tbl2 = doc.add_table(rows=6, cols=4)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers2 = ["Nama Indikator KPI", "Formula Matematis", "Satuan Ukur", "Kegunaan dan Relevansi Bisnis"]
    data2 = [
        ["Total Revenue", "SUM(Kuantitas * Harga_Satuan)", "Rupiah (Rp)", "Mengukur total penerimaan kotor dari seluruh transaksi penjualan"],
        ["Total Orders", "COUNT(DISTINCT order_id)", "Nota / Transaksi", "Menghitung frekuensi struk transaksi kasir yang terbentuk"],
        ["Average Order Value (AOV)", "Total Revenue / Total Orders", "Rupiah / Nota", "Mengukur rata-rata nilai pembelanjaan pelanggan per kunjungan"],
        ["Basket Size", "SUM(Kuantitas) / Total Orders", "Item / Nota", "Mengukur rata-rata jumlah unit produk yang dibeli per transaksi"],
        ["Total Items Sold", "SUM(Kuantitas)", "Unit Produk", "Memantau volume perputaran fisik barang dan persediaan bahan baku"]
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
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_idx != 2 else WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(8)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(2)

    add_p([
        "Kelima indikator pada Tabel 2 saling terhubung dan menjadi masukan langsung bagi perancangan modul analitik rekayasa menu dan analisis keranjang belanja. "
        "Sebagai contoh, Average Order Value (AOV) dan Basket Size memberikan gambaran perilaku konsumen saat berkunjung, di mana nilai Basket Size yang tinggi "
        "menjadi sinyal potensial adanya kombinasi produk yang dapat dioptimalkan melalui strategi penawaran paket bundling."
    ])

    # B. Hasil Perancangan Pipeline ETL
    p_sub3B = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3B.paragraph_format.space_before = Pt(8)
    p_sub3B.paragraph_format.space_after = Pt(3)
    r = p_sub3B.add_run("B. Hasil Perancangan Pipeline Ekstraksi, Transformasi, dan Pemuatan Data (ETL)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Pipeline Extract, Transform, Load (ETL) dirancang untuk memproses dan membersihkan data mentah kasir sebelum dimuat ke dalam basis data data warehouse. "
        "Rancangan diagram alir proses ETL disajikan pada Gambar 3."
    ])

    # Gambar 3: Proses ETL (thesis_media/image30.png)
    p_fig3 = doc.add_paragraph(style="IEEE Figure")
    p_fig3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig3.paragraph_format.space_before = Pt(6)
    p_fig3.paragraph_format.space_after = Pt(2)
    p_fig3.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image30.png", width=Inches(5.2))

    p_cap3 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap3.paragraph_format.space_before = Pt(2)
    p_cap3.paragraph_format.space_after = Pt(8)
    r = p_cap3.add_run("Gambar 3. Diagram alir rancangan tahapan proses pembersihan dan pemuatan data pada pipeline ETL")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Berdasarkan rancangan pada Gambar 3, pipeline ETL terdiri dari tiga tahapan berurutan: pertama, tahap Ekstraksi membaca data CSV mentah ekspor POS, "
        "memvalidasi kelengkapan atribut wajib, serta menyaring transaksi berstatus void atau kuantitas nol; kedua, tahap Transformasi mengeksekusi dua aturan "
        "pembersihan data spesifik: untuk 1.650 baris data penamaan manual, sistem memberikan penanda boolean ",
        ("run", "is_manual_name = True", {"italic": True}),
        " sehingga transaksi tetap dihitung dalam akumulasi omzet moneter tetapi dapat dikecualikan pada saat analisis katalog produk dilakukan. "
        "Untuk 648 baris data disparitas harga satuan, sistem menerapkan rekonsiliasi aritmetika dengan formula ",
        ("run", "Harga_Satuan = Total_Pembayaran / Kuantitas", {"italic": True}),
        ", sehingga menghasilkan nilai satuan yang konsisten. Selain itu, atribut waktu pembayaran diekstraksi ke dimensi tanggal dan dimensi waktu; "
        "ketiga, tahap Pemuatan memasukkan data bersih ke dalam tabel basis data PostgreSQL menggunakan mekanisme transaksi atomik guna mencegah duplikasi entri."
    ])

    # C. Hasil Perancangan Basis Data Dimensional Skema Bintang
    p_sub3C = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3C.paragraph_format.space_before = Pt(8)
    p_sub3C.paragraph_format.space_after = Pt(3)
    r = p_sub3C.add_run("C. Hasil Perancangan Basis Data Dimensional Skema Bintang")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Struktur basis data data warehouse dirancang menggunakan pendekatan pemodelan dimensional Ralph Kimball ",
        ('cite', ['kimball_2013'], '[23]'),
        " melalui empat langkah terstruktur: memilih proses bisnis (transaksi penjualan kasir), menentukan grain data (satu baris per item produk per transaksi), "
        "mengidentifikasi tabel dimensi, dan mendefinisikan tabel fakta. Rancangan skema bintang (Star Schema) disajikan pada Gambar 4."
    ])

    # Gambar 4: Star Schema ERD (thesis_media/image17.png)
    p_fig4 = doc.add_paragraph(style="IEEE Figure")
    p_fig4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig4.paragraph_format.space_before = Pt(6)
    p_fig4.paragraph_format.space_after = Pt(2)
    p_fig4.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image17.png", width=Inches(4.5))

    p_cap4 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap4.paragraph_format.space_before = Pt(2)
    p_cap4.paragraph_format.space_after = Pt(8)
    r = p_cap4.add_run("Gambar 4. Diagram perancangan basis data dimensional skema bintang (Star Schema)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Sebagaimana disajikan pada Gambar 4, satu tabel fakta utama (",
        ("run", "fact_sales", {"bold": True}),
        ") terhubung langsung ke empat tabel dimensi tanpa tabel perantara: ",
        ("run", "dim_date", {"italic": True}),
        " (menyimpan kunci tanggal, hari, bulan, nama bulan, kuartal, tahun, dan penanda akhir pekan), ",
        ("run", "dim_time", {"italic": True}),
        " (menyimpan jam, menit, dan klasifikasi waktu operasional: Pagi, Siang, Sore, Malam), ",
        ("run", "dim_product", {"italic": True}),
        " (menyimpan nama menu, kategori produk, harga pokok penjualan standar / COGS, dan flag penamaan manual), serta ",
        ("run", "dim_payment", {"italic": True}),
        " (menyimpan metode pembayaran kasir seperti QRIS, Tunai, Kartu Debit, dan Transfer). Pada tabel ",
        ("run", "fact_sales", {"italic": True}),
        ", atribut pengukuran moneter mencakup kuantitas, harga satuan, total pembayaran, estimasi COGS, laba kotor, dan persentase margin laba. "
        "Struktur skema bintang ini dirancang untuk meminimalkan operasi relasi tabel (join) yang kompleks serta mempercepat agregasi kueri analitik pada dashboard."
    ])

    # D. Hasil Perumusan Model Analitik Menu Engineering dan MBA
    p_sub3D = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3D.paragraph_format.space_before = Pt(8)
    p_sub3D.paragraph_format.space_after = Pt(3)
    r = p_sub3D.add_run("D. Hasil Perumusan Model Analitik Rekayasa Menu dan Analisis Keranjang Belanja")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Perancangan modul mesin analitik menggabungkan dua model komputasi preskriptif: pertama, model Menu Engineering Kasavana dan Smith ",
        ('cite', ['kasavana_1990'], '[17]'),
        " yang memetakan seluruh item menu ke dalam empat kuadran strategis berdasarkan perpotongan Popularity Index ($PI$) dan Contribution Margin ($CM$). "
        "Indikator popularitas dihitung dari rasio kuantitas terjual per menu terhadap total volume dengan nilai ambang batas (hurdle rate) sebesar 70% dari rata-rata "
        "pangsa pasar acak ($Threshold_{pop} = [1 / M] \\times 70\\%$, dengan $M$ adalah jumlah varian menu), sedangkan ambang batas profitabilitas ($Threshold_{cm}$) "
        "ditetapkan dari rata-rata tertimbang margin kontribusi seluruh menu terjual. Melalui persilangan kedua ambang batas tersebut, produk diklasifikasikan ke dalam: "
        "Stars ($PI \\ge ambang, CM \\ge ambang$), Plowhorses ($PI \\ge ambang, CM < ambang$), Puzzles ($PI < ambang, CM \\ge ambang$), dan Dogs ($PI < ambang, CM < ambang$)."
    ])

    add_p([
        "Kedua, model Market Basket Analysis menggunakan algoritma Apriori ",
        ('cite', ['agrawal_1994'], '[18]'),
        " untuk menambang aturan asosiasi produk yang sering dibeli bersamaan pada tingkat nota pesanan (grain transaksi). Evaluasi aturan asosiasi "
        "menggunakan tiga formula: Support ($P(X \\cup Y)$) untuk mengukur frekuensi kemunculan kombinasi produk, Confidence ($P(Y|X)$) untuk mengukur "
        "derajat kepastian bahwa produk $Y$ dibeli jika produk $X$ dibeli, serta Lift Ratio ($Confidence(X \\rightarrow Y) / Support(Y)$) untuk membuktikan "
        "apakah hubungan pembelian antar-produk bersifat saling menguatkan secara signifikan (nilai lift lebih besar dari 1,0) atau sekadar kebetulan acak ",
        ('cite', ['kaur_2016'], '[20]'),
        "."
    ])

    # E. Hasil Perancangan Antarmuka Dashboard
    p_sub3E = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3E.paragraph_format.space_before = Pt(8)
    p_sub3E.paragraph_format.space_after = Pt(3)
    r = p_sub3E.add_run("E. Hasil Perancangan Antarmuka Dashboard")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Antarmuka visualisasi dashboard dirancang secara modular ke dalam empat halaman utama berbasis kerangka kerja Python Streamlit ",
        ('cite', ['streamlit_2026'], '[21]'),
        ", yaitu Halaman Overview, Halaman Menu Performance, Halaman Market Basket Analysis, dan Halaman Data Management."
    ])

    # Gambar 5: Halaman Overview (thesis_media/image18.png)
    p_fig5 = doc.add_paragraph(style="IEEE Figure")
    p_fig5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig5.paragraph_format.space_before = Pt(6)
    p_fig5.paragraph_format.space_after = Pt(2)
    p_fig5.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image18.png", width=Inches(5.4))

    p_cap5 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap5.paragraph_format.space_before = Pt(2)
    p_cap5.paragraph_format.space_after = Pt(8)
    r = p_cap5.add_run("Gambar 5. Rancangan visual antarmuka modul ringkasan eksekutif penjualan (Halaman Overview)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Rancangan visual Halaman Overview pada Gambar 5 berfungsi sebagai pusat kendali ringkasan kinerja penjualan gerai. Pada area kartu ringkasan, "
        "ditampilkan empat metrik utama: Total Penjualan, Total Transaksi, Total Produk Terjual, dan Rata-rata Nilai Transaksi per nota. Melengkapi kartu KPI "
        "tersebut, disediakan panel visualisasi grafik garis tren penjualan harian dan bulanan, diagram lingkaran proporsi kanal pembayaran, serta heatmap "
        "distribusi jam transaksi untuk membantu pengelola gerai memantau waktu-waktu tersibuk."
    ])

    # Gambar 6: Halaman Menu Performance (thesis_media/image19.png)
    p_fig6 = doc.add_paragraph(style="IEEE Figure")
    p_fig6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig6.paragraph_format.space_before = Pt(6)
    p_fig6.paragraph_format.space_after = Pt(2)
    p_fig6.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image19.png", width=Inches(5.4))

    p_cap6 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap6.paragraph_format.space_before = Pt(2)
    p_cap6.paragraph_format.space_after = Pt(8)
    r = p_cap6.add_run("Gambar 6. Rancangan visual antarmuka modul analitik matriks kuadran (Halaman Menu Performance)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Rancangan Halaman Menu Performance pada Gambar 6 difokuskan untuk evaluasi portofolio menu. Fitur utama halaman ini adalah scatter plot interaktif "
        "empat kuadran Kasavana-Smith dengan garis potong ambang batas popularitas dan profitabilitas. Antarmuka dilengkapi dengan filter kategori produk, "
        "tabel rincian klasifikasi per menu, serta modul simulasi penyesuaian harga jual dan HPP untuk menguji pergeseran kuadran produk sebelum diterapkan secara nyata."
    ])

    # Gambar 7: Halaman Market Basket Analysis (thesis_media/image20.png)
    p_fig7 = doc.add_paragraph(style="IEEE Figure")
    p_fig7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig7.paragraph_format.space_before = Pt(6)
    p_fig7.paragraph_format.space_after = Pt(2)
    p_fig7.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image20.png", width=Inches(5.4))

    p_cap7 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap7.paragraph_format.space_before = Pt(2)
    p_cap7.paragraph_format.space_after = Pt(8)
    r = p_cap7.add_run("Gambar 7. Rancangan visual antarmuka modul analisis afinitas belanja (Halaman Market Basket Analysis)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Rancangan Halaman Market Basket Analysis pada Gambar 7 ditujukan untuk mengeksplorasi kombinasi pembelian antar-item menu. Halaman ini menyediakan "
        "kontrol slider interaktif untuk mengatur parameter minimum Support dan minimum Confidence secara fleksibel, tabel aturan asosiasi yang dapat diurutkan "
        "berdasarkan Lift Ratio, serta kartu rekomendasi paket bundling yang menampilkan pasangan produk dengan asosiasi terkuat."
    ])

    # Gambar 8: Halaman Data Management (thesis_media/image21.png)
    p_fig8 = doc.add_paragraph(style="IEEE Figure")
    p_fig8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig8.paragraph_format.space_before = Pt(6)
    p_fig8.paragraph_format.space_after = Pt(2)
    p_fig8.add_run().add_picture("c:\\SKRIPSI\\crema\\thesis_media\\image21.png", width=Inches(5.4))

    p_cap8 = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p_cap8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap8.paragraph_format.space_before = Pt(2)
    p_cap8.paragraph_format.space_after = Pt(8)
    r = p_cap8.add_run("Gambar 8. Rancangan visual antarmuka modul tata kelola dan rekonsiliasi data (Halaman Data Management)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)

    add_p([
        "Rancangan Halaman Data Management pada Gambar 8 berfungsi sebagai fasilitas tata kelola operasional dan audit transaksi harian. Halaman ini "
        "menyediakan tabel interaktif dengan fitur pencarian cepat, filter status penamaan manual (",
        ("run", "is_manual_name", {"italic": True}),
        "), penelusuran histori rekonsiliasi harga, serta fasilitas ekspor data ke format spreadsheet untuk keperluan arsip akuntansi berkala."
    ])

    # F. Pembahasan Rancangan Sistem
    p_sub3F = doc.add_paragraph(style="IEEE Heading 2")
    p_sub3F.paragraph_format.space_before = Pt(8)
    p_sub3F.paragraph_format.space_after = Pt(3)
    r = p_sub3F.add_run("F. Pembahasan Rancangan Sistem")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    r.italic = True

    add_p([
        "Hasil perancangan yang diuraikan menunjukkan bahwa integrasi pemodelan data dimensional dan analitik ganda preskriptif mampu menjawab keterbatasan "
        "sistem kasir POS saat ini. Dibandingkan dengan sistem pelaporan kasir bawaan yang hanya menampilkan rekapitulasi agregat satu dimensi, rancangan skema "
        "bintang data warehouse memberikan fleksibilitas analisis lintas dimensi (waktu, produk, kanal pembayaran) dengan struktur tabel fakta yang terpusat ",
        ('cite', ['kimball_2013'], '[23]'),
        ". Desain pipeline ETL secara khusus menyelesaikan kendala data kotor yang lazim terjadi pada operasional gerai UMKM: penandaan boolean ",
        ("run", "is_manual_name = True", {"italic": True}),
        " memastikan bahwa pencatatan manual saat antrean padat tidak merusak integritas perhitungan omzet moneter, sementara koreksi aritmetika harga satuan "
        "menghilangkan distorsi margin keuntungan per unit."
    ])

    add_p([
        "Dari perspektif fungsionalitas analitik, penggabungan model Menu Engineering Kasavana-Smith dan Market Basket Analysis Apriori dalam satu antarmuka "
        "memberikan keunggulan sinergis yang belum tersedia pada rancangan dashboard terdahulu ",
        ('cite', ['saputra_2023'], '[11]'),
        ", ",
        ('cite', ['malvin_2024'], '[12]'),
        ". Menu Engineering mengidentifikasi posisi strategis setiap produk (seperti menu Star berprofit tinggi atau Plowhorse berpenjualan tinggi namun bermargin tipis), "
        "sementara Market Basket Analysis mengidentifikasi pasangan produk yang saling melengkapi dalam keranjang belanja. Informasi kombinasi ini memungkinkan "
        "manajemen gerai untuk merumuskan paket promosi bundling secara preskriptif, misalnya memasangkan produk Plowhorse dengan produk Puzzle guna mendorong "
        "penjualan menu bermargin tinggi sekaligus meningkatkan Average Order Value (AOV). Desain antarmuka berbasis Streamlit juga menjamin bahwa sistem dapat "
        "dioperasikan secara mandiri dengan biaya infrastruktur yang terjangkau tanpa beban lisensi perangkat lunak berbayar."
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

    add_p([
        "Penelitian ini telah berhasil menyusun rancangan komprehensif dashboard Business Intelligence untuk evaluasi kinerja menu dan analisis keranjang belanja "
        "menggunakan pendekatan model Prototyping yang disesuaikan dengan kebutuhan operasional gerai makanan dan minuman. Hasil analisis terhadap dataset "
        "transaksi historis sebanyak 10.882 baris dari 7.933 nota pesanan unik berhasil merumuskan kebutuhan lima indikator kinerja utama (KPI) serta menetapkan "
        "aturan logika pembersihan data pada pipeline ETL guna mengatasi anomali pencatatan manual (15,2%) dan disparitas harga satuan (6,0%) tanpa mengorbankan "
        "keakuratan total omzet moneter sebesar Rp192.212.010. Perancangan basis data dimensional skema bintang (Star Schema) pada PostgreSQL berhasil memetakan "
        "tabel fakta transaksi penjualan ke dalam empat tabel dimensi utama yang terstruktur, sementara formulasi analitik berhasil mengintegrasikan model kuadran "
        "Menu Engineering Kasavana-Smith dan aturan asosiasi Apriori ke dalam empat rancangan antarmuka modular Streamlit (Overview, Menu Performance, Market "
        "Basket Analysis, dan Data Management). Cetak biru perancangan yang dihasilkan telah memenuhi seluruh kriteria kebutuhan pengguna dan siap dijadikan "
        "sebagai landasan teknis untuk dilanjutkan ke tahapan konstruksi pengkodean purwarupa penuh serta pengujian fungsionalitas dan akseptansi pengguna "
        "pada tahapan penelitian selanjutnya."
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
        "Tarumanagara atas bimbingan akademik, dukungan keilmuan, serta sarana riset yang diberikan selama pelaksanaan penelitian perancangan sistem ini. "
        "Ucapan terima kasih juga disampaikan kepada pihak manajemen dan seluruh staf operasional mitra gerai yang telah bersedia memberikan izin penelitian, "
        "menyediakan akses dataset transaksi kasir historis, serta berpartisipasi aktif dalam sesi wawancara dan identifikasi kebutuhan sistem."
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
    p_bib = doc.add_paragraph()
    p_bib.paragraph_format.space_before = Pt(4)
    p_bib.paragraph_format.space_after = Pt(2)
    
    r_fld_start = OxmlElement('w:r')
    fld_b = OxmlElement('w:fldChar')
    fld_b.set(qn('w:fldCharType'), 'begin')
    fld_b.set(qn('w:fldLock'), '1')
    r_fld_start.append(fld_b)
    p_bib._p.append(r_fld_start)

    r_fld_instr = OxmlElement('w:r')
    instr_b = OxmlElement('w:instrText')
    instr_b.set(qn('xml:space'), 'preserve')
    instr_b.text = "ADDIN Mendeley Bibliography CSL_BIBLIOGRAPHY "
    r_fld_instr.append(instr_b)
    p_bib._p.append(r_fld_instr)

    r_fld_sep = OxmlElement('w:r')
    fld_s = OxmlElement('w:fldChar')
    fld_s.set(qn('w:fldCharType'), 'separate')
    r_fld_sep.append(fld_s)
    p_bib._p.append(r_fld_sep)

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

    p_last = doc.add_paragraph()
    p_last.paragraph_format.space_before = Pt(0)
    p_last.paragraph_format.space_after = Pt(0)
    r_fld_end = OxmlElement('w:r')
    fld_e = OxmlElement('w:fldChar')
    fld_e.set(qn('w:fldCharType'), 'end')
    r_fld_end.append(fld_e)
    p_last._p.append(r_fld_end)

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

if __name__ == '__main__':
    main()
