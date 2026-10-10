import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import json
import os
import shutil

def set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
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
    
    r_begin = OxmlElement('w:r')
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    fld_begin.set(qn('w:fldLock'), '1')
    r_begin.append(fld_begin)
    paragraph._p.append(r_begin)
    
    r_instr = OxmlElement('w:r')
    instr_elem = OxmlElement('w:instrText')
    instr_elem.set(qn('xml:space'), 'preserve')
    instr_elem.text = instr
    r_instr.append(instr_elem)
    paragraph._p.append(r_instr)
    
    r_sep = OxmlElement('w:r')
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    r_sep.append(fld_sep)
    paragraph._p.append(r_sep)
    
    r_text = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Arial')
    rFonts.set(qn('w:hAnsi'), 'Arial')
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '20')
    rPr.append(rFonts)
    rPr.append(sz)
    r_text.append(rPr)
    t_elem = OxmlElement('w:t')
    t_elem.text = display_text
    r_text.append(t_elem)
    paragraph._p.append(r_text)
    
    r_end = OxmlElement('w:r')
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    r_end.append(fld_end)
    paragraph._p.append(r_end)

def create_csl_json(items_list, formatted_citation):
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

    print("Opening template Template_Jutisi_2026.docx...")
    doc = docx.Document('Template_Jutisi_2026.docx')

    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Arial'
    style_normal.font.size = Pt(10)
    style_normal.paragraph_format.line_spacing = 1.0
    style_normal.paragraph_format.space_before = Pt(0)
    style_normal.paragraph_format.space_after = Pt(0)

    # Footers
    s = doc.sections[0]
    for f in [s.footer, s.first_page_footer]:
        for p in f.paragraphs:
            p.text = 'Perancangan Dashboard Kinerja Menu Berbasis Rekayasa Menu dan Analisis Keranjang Belanja (Leny Marshalina)'
            if p.runs:
                p.runs[0].font.name = 'Arial'
                p.runs[0].font.size = Pt(9)
                p.runs[0].italic = True

    # P[0]: Title
    doc.paragraphs[0].text = "Perancangan Dashboard Kinerja Menu Berbasis Rekayasa Menu dan Analisis Keranjang Belanja"
    doc.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[0].paragraph_format.space_before = Pt(0)
    doc.paragraphs[0].paragraph_format.space_after = Pt(3)
    if doc.paragraphs[0].runs:
        for r in doc.paragraphs[0].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(13)
            r.bold = True

    # P[2]: DOI
    doc.paragraphs[2].text = "DOI: http://dx.doi.org/10.35889/jutisi.vxxix.xxx"
    doc.paragraphs[2].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[2].paragraph_format.space_before = Pt(0)
    doc.paragraphs[2].paragraph_format.space_after = Pt(1)
    if doc.paragraphs[2].runs:
        for r in doc.paragraphs[2].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(8.5)

    # P[3]: License
    doc.paragraphs[3].text = "Creative Commons License 4.0 (CC BY – NC)"
    doc.paragraphs[3].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[3].paragraph_format.space_before = Pt(0)
    doc.paragraphs[3].paragraph_format.space_after = Pt(3)
    if doc.paragraphs[3].runs:
        for r in doc.paragraphs[3].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(8.0)
            r.italic = True

    # P[5]: Authors
    doc.paragraphs[5].text = "Leny Marshalina*1, Jap Tji Beng2, Novario Jaya Perdana3"
    doc.paragraphs[5].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[5].paragraph_format.space_before = Pt(3)
    doc.paragraphs[5].paragraph_format.space_after = Pt(1)
    if doc.paragraphs[5].runs:
        for r in doc.paragraphs[5].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(9.5)
            r.bold = True

    # P[6]: Affiliation
    doc.paragraphs[6].text = "1,2,3Program Studi Sistem Informasi, Universitas Tarumanagara, Jakarta Barat, Indonesia"
    doc.paragraphs[6].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[6].paragraph_format.space_before = Pt(0)
    doc.paragraphs[6].paragraph_format.space_after = Pt(1)
    if doc.paragraphs[6].runs:
        for r in doc.paragraphs[6].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(8.5)

    # P[7]: Emails
    doc.paragraphs[7].text = "leny.825230127@stu.untar.ac.id, tjibeng@fti.untar.ac.id, novarioj@fti.untar.ac.id"
    doc.paragraphs[7].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[7].paragraph_format.space_before = Pt(0)
    doc.paragraphs[7].paragraph_format.space_after = Pt(1)
    if doc.paragraphs[7].runs:
        for r in doc.paragraphs[7].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(8.5)

    # P[8]: Corresponding Author
    doc.paragraphs[8].text = "*e-mail Corresponding Author: leny.825230127@stu.untar.ac.id"
    doc.paragraphs[8].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[8].paragraph_format.space_before = Pt(0)
    doc.paragraphs[8].paragraph_format.space_after = Pt(4)
    if doc.paragraphs[8].runs:
        for r in doc.paragraphs[8].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(8.5)
            r.italic = True

    # Clear P[9] and P[10]
    doc.paragraphs[9].text = ""
    doc.paragraphs[10].text = ""

    # P[12]: Abstrak Heading
    doc.paragraphs[12].text = "Abstrak"
    doc.paragraphs[12].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[12].paragraph_format.space_before = Pt(3)
    doc.paragraphs[12].paragraph_format.space_after = Pt(2)
    if doc.paragraphs[12].runs:
        for r in doc.paragraphs[12].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(9.5)
            r.bold = True
            r.italic = True

    # P[13]: Abstrak Body
    doc.paragraphs[13].text = (
        "Usaha mikro, kecil, dan menengah pada sektor makanan dan minuman menghadapi persaingan yang kian ketat sehingga "
        "memerlukan evaluasi kinerja menu secara objektif berbasis data transaksi kasir riil. Sistem kasir Point of Sale konvensional umumnya "
        "hanya menyajikan rekapitulasi penjualan agregat dan rentan terhadap anomali pencatatan manual, tanpa menyediakan kapabilitas analitik "
        "diagnostik maupun preskriptif portofolio produk. Penelitian ini bertujuan merancang arsitektur dashboard Business Intelligence terintegrasi "
        "yang menggabungkan model Rekayasa Menu (Menu Engineering Matrix) Kasavana-Smith dan Analisis Keranjang Belanja (Market Basket Analysis) "
        "menggunakan algoritma Apriori. Metode pengembangan mengacu pada model Prototyping yang mencakup tahapan komunikasi, perencanaan cepat, "
        "dan pemodelan desain cepat. Analisis data historis terhadap 10.882 baris transaksi dari 7.933 nota pesanan unik selama satu tahun berhasil "
        "memetakan kebutuhan lima indikator kinerja utama (KPI) serta merekonsiliasi 1.650 baris label manual (15,2%) dan 648 baris disparitas harga satuan. "
        "Hasil perancangan sistem mencakup pipeline Extract, Transform, Load (ETL) otomatis berbasis Python, repositori basis data dimensional skema bintang "
        "(Star Schema) pada PostgreSQL, formulasi matematis matriks empat kuadran menu, serta desain antarmuka interaktif empat modul visualisasi berbasis "
        "Streamlit (Overview, Menu Performance, Market Basket Analysis, dan Data Management). Cetak biru perancangan ini menghasilkan rancangan sistem "
        "analitik mandiri yang siap diimplementasikan pada tahap konstruksi dan pengujian berikutnya guna mendukung pengambilan keputusan manajerial UMKM."
    )
    doc.paragraphs[13].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[13].paragraph_format.space_before = Pt(0)
    doc.paragraphs[13].paragraph_format.space_after = Pt(2)
    doc.paragraphs[13].paragraph_format.line_spacing = 1.0
    doc.paragraphs[13].paragraph_format.first_line_indent = Pt(0)
    for r in doc.paragraphs[13].runs:
        r.font.name = 'Arial'
        r.font.size = Pt(9.0)
        r.italic = True

    # P[14]: Kata kunci
    doc.paragraphs[14].text = ""
    r_lbl = doc.paragraphs[14].add_run("Kata kunci: ")
    r_lbl.font.name = "Arial"
    r_lbl.font.size = Pt(9.0)
    r_lbl.bold = True
    r_lbl.italic = True
    r_val = doc.paragraphs[14].add_run("analisis keranjang belanja; dashboard; rekayasa menu; skema bintang; sistem informasi.")
    r_val.font.name = "Arial"
    r_val.font.size = Pt(9.0)
    r_val.italic = True
    doc.paragraphs[14].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[14].paragraph_format.space_before = Pt(0)
    doc.paragraphs[14].paragraph_format.space_after = Pt(4)
    doc.paragraphs[14].paragraph_format.line_spacing = 1.0
    doc.paragraphs[14].paragraph_format.first_line_indent = Pt(0)

    # Clear everything after P[14]
    p14_elem = doc.paragraphs[14]._p
    body = doc._body._element
    found_p14 = False
    for child in list(body):
        if found_p14:
            tag = child.tag.split('}')[-1]
            if tag in ('p', 'tbl'):
                body.remove(child)
        elif child == p14_elem:
            found_p14 = True

    print("Template cleared. Inserting concise 8-page draft paper content...")

    def add_p(text_segments, space_after=0, space_before=0, first_line_indent=24.0):
        p = doc.add_paragraph()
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
                r.font.name = "Arial"
                r.font.size = Pt(9.5)
            elif isinstance(seg, tuple):
                seg_type = seg[0]
                if seg_type == 'run':
                    txt = seg[1]
                    r = p.add_run(txt)
                    r.font.name = "Arial"
                    r.font.size = Pt(9.5)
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

    def add_heading(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        if level == 1:
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(1.5)
        else:
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(1)
        r = p.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(9.5)
        r.bold = True
        return p

    def add_equation(eq_text_runs, eq_num_str):
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell_eq = tbl.cell(0, 0)
        cell_num = tbl.cell(0, 1)
        cell_eq.width = Inches(5.2)
        cell_num.width = Inches(0.7)
        set_cell_margins(cell_eq, top=10, bottom=10, left=30, right=30)
        set_cell_margins(cell_num, top=10, bottom=10, left=30, right=30)
        set_cell_borders(cell_eq)
        set_cell_borders(cell_num)

        p_eq = cell_eq.paragraphs[0]
        p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_eq.paragraph_format.space_before = Pt(0)
        p_eq.paragraph_format.space_after = Pt(0)
        p_eq.paragraph_format.line_spacing = 1.0
        for item in eq_text_runs:
            if isinstance(item, str):
                r = p_eq.add_run(item)
                r.font.name = "Arial"
                r.font.size = Pt(9.0)
            elif isinstance(item, tuple):
                r = p_eq.add_run(item[0])
                r.font.name = "Arial"
                r.font.size = Pt(9.0)
                if len(item) > 1 and item[1]:
                    if item[1].get('italic'): r.italic = True
                    if item[1].get('bold'): r.bold = True

        p_num = cell_num.paragraphs[0]
        p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_num.paragraph_format.space_before = Pt(0)
        p_num.paragraph_format.space_after = Pt(0)
        p_num.paragraph_format.line_spacing = 1.0
        r_n = p_num.add_run(eq_num_str)
        r_n.font.name = "Arial"
        r_n.font.size = Pt(9.0)

    def add_figure(img_path, fig_prefix, fig_title, width_in=3.8):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(3)
        p_img.paragraph_format.space_after = Pt(1)
        p_img.paragraph_format.first_line_indent = Pt(0)
        if os.path.exists(img_path):
            r = p_img.add_run()
            r.add_picture(img_path, width=Inches(width_in))
        else:
            r = p_img.add_run(f"[{fig_prefix} {fig_title}]")
            r.italic = True

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(1)
        p_cap.paragraph_format.space_after = Pt(3)
        p_cap.paragraph_format.first_line_indent = Pt(0)
        p_cap.paragraph_format.line_spacing = 1.0
        r_pre = p_cap.add_run(fig_prefix + " ")
        r_pre.font.name = "Arial"
        r_pre.font.size = Pt(8.5)
        r_pre.bold = True
        r_cap = p_cap.add_run(fig_title)
        r_cap.font.name = "Arial"
        r_cap.font.size = Pt(8.5)

    # ==========================================
    # 1. PENDAHULUAN
    # ==========================================
    add_heading("1. Pendahuluan", level=1)

    add_p([
        "Industri penyediaan makanan dan minuman (food and beverage) di Indonesia mencatatkan kontribusi penting terhadap perekonomian nasional, "
        "khususnya pada segmen Usaha Mikro, Kecil, dan Menengah (UMKM). Data Badan Pusat Statistik (BPS) menunjukkan ekspansi unit usaha sebesar "
        "21,13% hingga mencapai 4,85 juta unit dengan perputaran pasar Rp998,37 triliun ",
        ('cite', ['bps-statistics indonesia (badan pusat statistik)_2024'], '[1]'),
        ". Intensitas persaingan yang meningkat menuntut gerai F&B mengoptimalkan pengelolaan menu berbasis bukti empiris data transaksi kasir. "
        "Namun, sistem kasir Point of Sale (POS) konvensional umumnya hanya menyajikan rekapitulasi penjualan agregat seperti total pendapatan harian "
        "tanpa kapabilitas analitik diagnostik maupun preskriptif portofolio produk. Manajemen kerap menentukan strategi bundling atau eliminasi menu "
        "secara intuitif. Selain itu, sistem kasir rentan terhadap anomali pencatatan saat jam sibuk (rush hour), seperti input nama manual (open-item) "
        "dan disparitas harga satuan yang mendistorsi keakuratan data."
    ])

    add_p([
        "Teknologi Business Intelligence (BI) dan visualisasi dashboard menyediakan solusi konsolidasi data analitik yang efektif ",
        ('cite', ['sharda_2024'], '[2]'),
        "–",
        ('cite', ['turban_2011'], '[4]'),
        ". Model Rekayasa Menu (Menu Engineering Matrix) Kasavana-Smith ",
        ('cite', ['kasavana_1990'], '[5]'),
        " mengklasifikasikan menu ke dalam empat kuadran (Stars, Plowhorses, Puzzles, dan Dogs) berdasarkan margin kontribusi dan indeks popularitas. "
        "Akan tetapi, model ini bersifat univariat karena mengabaikan korelasi pembelian antar-item dalam satu nota. Untuk melengkapinya, metode Analisis "
        "Keranjang Belanja (Market Basket Analysis) berbasis algoritma Apriori ",
        ('cite', ['agrawal_1994'], '[6]'),
        " diterapkan guna menambang aturan asosiasi (Support, Confidence, Lift Ratio). Seluruh engine analitik didukung oleh repositori basis data dimensional "
        "skema bintang (Star Schema) Ralph Kimball ",
        ('cite', ['kimball_2013'], '[7]'),
        " yang mempercepat agregasi kueri OLAP multi-dimensi."
    ])

    add_p([
        "Kajian literatur terhadap penelitian terdahulu menunjukkan beragam pendekatan dalam penerapan sistem informasi analitik ritel dan kuliner. "
        "Viano et al. merancang dashboard penjualan ritel menggunakan Tableau Desktop ",
        ('cite', ['viano_2026'], '[8]'),
        ", namun sebatas visualisasi retrospektif deskriptif tanpa klasifikasi margin menu maupun aturan asosiasi. Ivancsóné Horváth et al. menerapkan model "
        "Kasavana-Smith pada restoran ",
        ('cite', ['ivancsóné horváth_2022'], '[9]'),
        ", tetapi analisis dilakukan secara manual berbasis spreadsheet univariat tanpa memperhitungkan korelasi keranjang nota. Purwati dan Karnila ",
        ('cite', ['purwati_2023'], '[10]'),
        " serta Ashari et al. ",
        ('cite', ['ashari_2022'], '[12]'),
        " menerapkan algoritma Apriori untuk menganalisis pola transaksi, namun aturan asosiasi yang dihasilkan berdiri terisolasi tanpa filter margin laba kotor. "
        "Marselina et al. mengembangkan data warehouse skema bintang untuk integrasi penjualan multi-cabang ",
        ('cite', ['marselina_2023'], '[11]'),
        ", namun tanpa analitik preskriptif portofolio menu. Saputra dan Tony merancang dashboard analitik berbasis Streamlit ",
        ('cite', ['saputra_2023'], '[13]'),
        " untuk gerai kopi, namun terbatas pada metrik agregat penjualan. Sementara itu, Malvin merancang sistem BI berbasis PostgreSQL dan Python ",
        ('cite', ['malvin_2024'], '[14]'),
        ", namun pipeline ETL belum menangani anomali penulisan manual kasir. Matriks perbandingan disajikan pada Tabel 1."
    ])

    # Tabel 1
    p_t1_cap = doc.add_paragraph()
    p_t1_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t1_cap.paragraph_format.space_before = Pt(4)
    p_t1_cap.paragraph_format.space_after = Pt(1)
    p_t1_cap.paragraph_format.first_line_indent = Pt(0)
    p_t1_cap.paragraph_format.line_spacing = 1.0
    r_lbl = p_t1_cap.add_run("Tabel 1. ")
    r_lbl.font.name = "Arial"
    r_lbl.font.size = Pt(8.5)
    r_lbl.bold = True
    r_txt = p_t1_cap.add_run("Matriks perbandingan penelitian terdahulu dengan penelitian yang diusulkan")
    r_txt.font.name = "Arial"
    r_txt.font.size = Pt(8.5)

    tbl1 = doc.add_table(rows=8, cols=5)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_widths1 = [Inches(1.1), Inches(1.1), Inches(1.0), Inches(1.3), Inches(1.4)]
    
    headers1 = ["Peneliti & Tahun", "Fokus Penelitian", "Metode", "Keterbatasan / Gap", "Posisi Riset yang Diusulkan"]
    for c_idx, h_text in enumerate(headers1):
        cell = tbl1.cell(0, c_idx)
        cell.width = col_widths1[c_idx]
        set_cell_margins(cell, top=40, bottom=40, left=60, right=60)
        set_cell_borders(cell, top={'val': 'single', 'sz': 6}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h_text)
        r.font.name = "Arial"
        r.font.size = Pt(8.0)
        r.bold = True

    data_tbl1 = [
        ("Viano et al. (2026) [8]", "Dashboard penjualan ritel", "Tableau Desktop", "Visualisasi deskriptif agregat; tanpa kuadran menu & asosiasi", "Integrasi model Kasavana-Smith dan Apriori terpadu"),
        ("Ivancsóné Horváth et al. (2022) [9]", "Evaluasi menu restoran", "Kasavana-Smith klasik", "Analisis spreadsheet univariat; abaikan korelasi keranjang", "Otomatisasi kuadran terhubung pipeline ETL & MBA"),
        ("Purwati & Karnila (2023) [10]", "Pola transaksi kopi", "Algoritma Apriori", "Aturan asosiasi terisolasi tanpa matriks profitabilitas", "Memadukan aturan asosiasi dengan margin laba kotor"),
        ("Marselina et al. (2023) [11]", "DWH penjualan multi-cabang", "Skema bintang Kimball", "Pelaporan agregat tanpa analitik preskriptif produk", "Skema bintang sebagai fondasi matriks menu & MBA"),
        ("Ashari et al. (2022) [12]", "Pola belanja konsumen", "Algoritma Apriori", "Rule mining univariat tanpa filter margin laba item", "Rule mining difilter kuadran margin untuk bundling"),
        ("Saputra & Tony (2023) [13]", "Dashboard UMKM F&B", "Streamlit Dashboard", "Visualisasi tren deskriptif tanpa model kuadran menu", "Dashboard web interaktif dengan Kasavana-Smith & Apriori"),
        ("Malvin (2024) [14]", "Sistem BI penjualan F&B", "ETL Python, PostgreSQL", "Pipeline ETL tanpa penanganan anomali nama manual kasir", "ETL otomatis rekonsiliasi data manual & disparitas harga")
    ]

    for r_idx, row_data in enumerate(data_tbl1):
        for c_idx, val in enumerate(row_data):
            cell = tbl1.cell(r_idx + 1, c_idx)
            cell.width = col_widths1[c_idx]
            set_cell_margins(cell, top=30, bottom=30, left=50, right=50)
            if r_idx == len(data_tbl1) - 1:
                set_cell_borders(cell, bottom={'val': 'single', 'sz': 6})
            else:
                set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(0.5)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Arial"
            r.font.size = Pt(7.5)

    add_p([
        "Penelitian ini bertujuan merancang arsitektur dashboard Business Intelligence terintegrasi yang menggabungkan model Rekayasa Menu Kasavana-Smith "
        "dan Analisis Keranjang Belanja Apriori untuk evaluasi kinerja menu pada gerai UMKM F&B (studi kasus Crema Coffee, Jakarta Barat). Makalah ini "
        "berfokus pada pelaporan hasil analisis kebutuhan bisnis, perancangan pipeline ETL otomatis pembersihan anomali kasir, perancangan skema bintang, "
        "formulasi model analitik, serta desain antarmuka sistem (tahap perancangan / design blueprint). Kebaruan (novelty) penelitian terletak pada integrasi "
        "sinergis dual-analytics matriks profitabilitas dan aturan asosiasi keranjang belanja yang ditopang pipeline ETL rekonsiliasi data kasir riil secara adaptif."
    ])

    # ==========================================
    # 2. METODE PENELITIAN
    # ==========================================
    add_heading("2. Metode Penelitian", level=1)

    add_p([
        "Penelitian ini menerapkan model Prototyping ",
        ('cite', ['pressman_20020'], '[15]'),
        ", ",
        ('cite', ['maryani_2022'], '[16]'),
        " yang mencakup lima tahapan: Komunikasi (Communication), Perencanaan Cepat (Quick Plan), Pemodelan Desain Cepat (Quick Design Modeling), "
        "Konstruksi Purwarupa (Construction), dan Penerapan Sistem (Deployment). Makalah ini menyajikan luaran dari tahapan komunikasi hingga pemodelan desain cepat "
        "(design blueprint), yang menjadi dasar sebelum fase konstruksi dan pengujian perangkat lunak dilaksanakan. Pada tahap komunikasi, diidentifikasi persyaratan "
        "fungsionalitas utama: ekstraksi dan pembersihan data kasir mentah, pemuatan ke skema bintang PostgreSQL, kalkulasi metrik KPI, pengelompokan kuadran menu "
        "Kasavana-Smith, ekstraksi aturan asosiasi Apriori, dan penyajian antarmuka web interaktif empat modul. Tahap perencanaan cepat menetapkan technology stack: "
        "Python, PostgreSQL, Streamlit, dan Plotly. Prosedur sistem terintegrasi dirancang berdasarkan standar dokumentasi diagram alir ISO 5807 ",
        ('cite', ['international organization for standardization_1985'], '[17]'),
        ", sebagaimana disajikan pada Gambar 1."
    ])

    # Gambar 1
    add_figure('thesis_media/image14.png', "Gambar 1.", "Diagram alir sistem terintegrasi (cross-functional flowchart)", width_in=3.6)

    add_p([
        "Dataset penelitian bersumber dari data kasir POS riil gerai Crema Coffee selama satu tahun kalender (1 Januari – 31 Desember 2024), "
        "mencakup 10.882 baris rincian transaksi dari 7.933 nota unik dengan total omzet Rp192.212.010 pada 77 varian menu aktif (kategori Coffee, Non-Coffee, "
        "Food/Snack, dan Mineral/Water). Ditemukan dua anomali kritis: 1.650 baris pencatatan manual kasir (15,2%) dan 648 baris disparitas harga satuan "
        "yang menjadi fokus pembersihan pada pipeline ETL. Rencana pengujian sistem pada tahap berikutnya mencakup Black Box Testing (Equivalence Partitioning "
        "dan Boundary Value Analysis untuk validasi fungsi ETL, KPI, kuadran, dan Apriori) serta User Acceptance Testing (UAT skala Likert 1–5 untuk menguji usability "
        "dan kemanfaatan manajerial)."
    ])

    # ==========================================
    # 3. HASIL DAN PEMBAHASAN
    # ==========================================
    add_heading("3. Hasil dan Pembahasan", level=1)

    # 3.1 Hasil
    add_heading("3.1 Hasil", level=2)

    add_p([
        "Hasil analisis kebutuhan merumuskan lima Indikator Kinerja Utama (KPI) untuk pemantauan operasional gerai, sebagaimana tercantum pada Tabel 2."
    ])

    # Tabel 2: KPI
    p_t2_cap = doc.add_paragraph()
    p_t2_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t2_cap.paragraph_format.space_before = Pt(4)
    p_t2_cap.paragraph_format.space_after = Pt(1)
    p_t2_cap.paragraph_format.first_line_indent = Pt(0)
    p_t2_cap.paragraph_format.line_spacing = 1.0
    r_lbl = p_t2_cap.add_run("Tabel 2. ")
    r_lbl.font.name = "Arial"
    r_lbl.font.size = Pt(8.5)
    r_lbl.bold = True
    r_txt = p_t2_cap.add_run("Indikator Kinerja Utama (KPI) Sistem Dashboard Kinerja Menu")
    r_txt.font.name = "Arial"
    r_txt.font.size = Pt(8.5)

    tbl2 = doc.add_table(rows=6, cols=5)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_widths2 = [Inches(0.8), Inches(1.3), Inches(1.3), Inches(0.8), Inches(1.7)]
    
    headers2 = ["Kode", "Indikator", "Formula Matematis", "Satuan", "Tujuan Manajerial"]
    for c_idx, h_text in enumerate(headers2):
        cell = tbl2.cell(0, c_idx)
        cell.width = col_widths2[c_idx]
        set_cell_margins(cell, top=40, bottom=40, left=60, right=60)
        set_cell_borders(cell, top={'val': 'single', 'sz': 6}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h_text)
        r.font.name = "Arial"
        r.font.size = Pt(8.0)
        r.bold = True

    data_tbl2 = [
        ("KPI-01", "Total Pendapatan", "Sum(Kuantitas x Harga Satuan)", "Rp", "Mengukur total omzet moneter bruto"),
        ("KPI-02", "Total Transaksi", "Count Distinct(ID Nota)", "Nota", "Menghitung volume kunjungan pesanan"),
        ("KPI-03", "Rata-rata Transaksi (AOV)", "Total Pendapatan / Total Transaksi", "Rp", "Mengevaluasi daya beli konsumen per pesanan"),
        ("KPI-04", "Ukuran Keranjang (Basket Size)", "Sum(Kuantitas) / Total Transaksi", "Item", "Mengukur rata-rata item per kunjungan nota"),
        ("KPI-05", "Variansi Margin Menu", "Max(CM) - Min(CM)", "Rp", "Mengukur rentang disparitas margin laba menu")
    ]

    for r_idx, row_data in enumerate(data_tbl2):
        for c_idx, val in enumerate(row_data):
            cell = tbl2.cell(r_idx + 1, c_idx)
            cell.width = col_widths2[c_idx]
            set_cell_margins(cell, top=30, bottom=30, left=50, right=50)
            if r_idx == len(data_tbl2) - 1:
                set_cell_borders(cell, bottom={'val': 'single', 'sz': 6})
            else:
                set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (0, 3) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(0.5)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Arial"
            r.font.size = Pt(7.5)

    add_p([
        "Hasil perancangan pipeline ETL berbasis Python ",
        ('cite', ['python software foundation_2026'], '[18]'),
        " dan pandas ",
        ('cite', ['pandas development team_2026'], '[19]'),
        " menangani anomali data kasir melalui: (1) penambahan boolean ",
        ("run", "is_manual_name = True", {"italic": True}),
        " pada 1.650 baris data manual agar omzet Rp192.212.010 tetap akurat tanpa merusak relasi produk master katalog, (2) normalisasi aritmetika ",
        ("run", "price_per_unit = subtotal / quantity", {"italic": True}),
        " pada 648 baris disparitas harga, dan (3) ekstraksi kalender granular (jam, shift, dan penanda ",
        ("run", "is_weekend", {"italic": True}),
        "). Alur proses ETL disajikan pada Gambar 2."
    ])

    # Gambar 2
    add_figure('thesis_media/image30.png', "Gambar 2.", "Diagram alur proses ETL pembersihan dan pemuatan data transaksi kasir", width_in=4.0)

    add_p([
        "Hasil perancangan basis data dimensional skema bintang pada PostgreSQL ",
        ('cite', ['the postgresql global development group_2026'], '[20]'),
        " terdiri dari tabel fakta sentral ",
        ("run", "fact_sales", {"bold": True}),
        " dengan empat tabel dimensi: ",
        ("run", "dim_date", {"bold": True}),
        ", ",
        ("run", "dim_time", {"bold": True}),
        ", ",
        ("run", "dim_product", {"bold": True}),
        ", dan ",
        ("run", "dim_payment", {"bold": True}),
        ", sebagaimana disajikan pada Gambar 3. Skema ini mendukung kueri OLAP cepat pada granularitas per item per nota."
    ])

    # Gambar 3
    add_figure('thesis_media/image17.png', "Gambar 3.", "Perancangan basis data dimensional skema bintang (Star Schema)", width_in=3.4)

    add_p([
        "Formulasi model Rekayasa Menu Kasavana-Smith menggunakan Popularity Index (PI) formula (1), ambang batas popularitas 70% formula (2), "
        "margin kontribusi satuan formula (3), dan rata-rata tertimbang margin formula (4):"
    ])

    add_equation([("PI", {"italic": True}), ("_i", {}), (" = (Q", {}), ("_i", {}), (" / ∑", {}), ("_j=1^n Q_j", {}), (") × 100%", {})], "(1)")
    add_equation([("PI", {"italic": True}), ("_bench", {}), (" = (1 / n", {}), (") × 70%", {})], "(2)")
    add_equation([("CM", {"italic": True}), ("_i", {}), (" = P", {}), ("_i", {}), (" - C", {}), ("_i", {})], "(3)")
    add_equation([("CM", {"italic": True}), ("_avg", {}), (" = ∑", {}), ("_i=1^n (Q_i × CM_i) / ∑", {}), ("_i=1^n Q_i", {})], "(4)")

    add_p([
        "Persilangan nilai ambang membagi menu menjadi: Stars (PI ≥ PI_bench, CM ≥ CM_avg), Plowhorses (PI ≥ PI_bench, CM < CM_avg), "
        "Puzzles (PI < PI_bench, CM ≥ CM_avg), dan Dogs (PI < PI_bench, CM < CM_avg). Sementara itu, Analisis Keranjang Belanja Apriori dievaluasi "
        "dengan Support formula (5), Confidence formula (6), dan Lift Ratio formula (7) ",
        ('cite', ['kaur_2016'], '[23]'),
        ", ",
        ('cite', ['brin_1997'], '[24]'),
        ":"
    ])

    add_equation([("Support(A ⇒ B) = P(A ∩ B) = N(A, B) / N_total", {"italic": True})], "(5)")
    add_equation([("Confidence(A ⇒ B) = P(B|A) = N(A, B) / N(A)", {"italic": True})], "(6)")
    add_equation([("Lift(A ⇒ B) = Confidence(A ⇒ B) / Support(B) = P(A ∩ B) / (P(A) × P(B))", {"italic": True})], "(7)")

    add_p([
        "Keterangan variabel: ",
        ("run", "PI_i", {"italic": True}),
        " adalah indeks popularitas menu ke-i (%); ",
        ("run", "Q_i", {"italic": True}),
        " adalah kuantitas penjualan menu ke-i; ",
        ("run", "n", {"italic": True}),
        " adalah jumlah varian menu (77 item); ",
        ("run", "PI_bench", {"italic": True}),
        " adalah ambang popularitas (%); ",
        ("run", "CM_i", {"italic": True}),
        " adalah margin kontribusi satuan (Rp); ",
        ("run", "P_i", {"italic": True}),
        " dan ",
        ("run", "C_i", {"italic": True}),
        " adalah harga jual dan food cost; ",
        ("run", "CM_avg", {"italic": True}),
        " adalah rata-rata margin kontribusi (Rp); ",
        ("run", "N(A, B)", {"italic": True}),
        " adalah nota berisi A dan B; ",
        ("run", "N_total", {"italic": True}),
        " adalah total nota (7.933 nota). Nilai Lift > 1,0 mengonfirmasi korelasi asosiasi yang saling menguatkan secara statistik."
    ])

    add_p([
        "Hasil perancangan antarmuka dashboard interaktif berbasis Streamlit ",
        ('cite', ['streamlit inc._2026'], '[21]'),
        " dan Plotly ",
        ('cite', ['plotly technologies inc._0'], '[22]'),
        " mencakup empat modul: (1) Overview (Gambar 4) menyajikan ringkasan 5 KPI, tren penjualan, dan filter tanggal; "
        "(2) Menu Performance (Gambar 5) memvisualisasikan scatter plot empat kuadran Kasavana-Smith dengan garis ambang dinamis; "
        "(3) Market Basket Analysis (Gambar 6) menampilkan graf jaringan asosiasi produk dengan slider batas Support dan Confidence; "
        "dan (4) Data Management (Gambar 7) menyediakan modul pengunggahan berkas CSV transaksi harian serta log eksekusi ETL otomatis."
    ])

    # Gambar 4, 5, 6, 7
    add_figure('thesis_media/image18.png', "Gambar 4.", "Rancangan antarmuka modul Overview dashboard", width_in=3.8)
    add_figure('thesis_media/image19.png', "Gambar 5.", "Rancangan antarmuka modul Menu Performance dashboard", width_in=3.8)
    add_figure('thesis_media/image20.png', "Gambar 6.", "Rancangan antarmuka modul Market Basket Analysis dashboard", width_in=3.8)
    add_figure('thesis_media/image21.png', "Gambar 7.", "Rancangan antarmuka modul Data Management dashboard", width_in=3.8)

    # 3.2 Pembahasan
    add_heading("3.2 Pembahasan", level=2)

    add_p([
        "Hasil perancangan membuktikan bahwa integrasi model Rekayasa Menu Kasavana-Smith dan Analisis Keranjang Belanja Apriori berbasiskan arsitektur "
        "skema bintang data warehouse berhasil menjawab tujuan penelitian, yaitu menyediakan sistem Business Intelligence mandiri yang objektif bagi gerai "
        "UMKM F&B. Keterbatasan sistem kasir POS konvensional yang hanya menghasilkan laporan omzet statis diselesaikan melalui empat modul analitik. "
        "Manajemen memperoleh kendali operasional harian melalui visibilitas 5 KPI utama pada modul Overview, wawasan diagnostik portofolio produk pada "
        "modul Menu Performance, rekomendasi preskriptif paket bundling pada modul Market Basket Analysis, serta kemandirian pembaruan data pada modul Data Management."
    ])

    add_p([
        "Tingginya anomali pencatatan manual kasir (1.650 baris atau 15,2%) dan 648 baris disparitas harga satuan mencerminkan fenomena operasional riil "
        "saat jam sibuk (rush hour), di mana kasir memilih pengetikan teks bebas (open-item) atau penambahan kustomisasi pesanan untuk mempercepat antrean. "
        "Melalui pipeline ETL berbasis Python dan pandas ",
        ('cite', ['mckinney_2022'], '[25]'),
        ", anomali ini direkonsiliasi: atribut boolean is_manual_name mempertahankan keakuratan omzet kotor moneter Rp192.212.010 secara utuh, "
        "sementara pemetaan produk master katalog pada model Rekayasa Menu dan Market Basket Analysis tetap terlindungi dari distorsi data non-standar."
    ])

    add_p([
        "Pemisahan tabel fakta dan dimensi pada skema bintang PostgreSQL terbukti selaras dengan konsep dimensional Ralph Kimball ",
        ('cite', ['kimball_2013'], '[7]'),
        ", ",
        ('cite', ['connolly_2015'], '[26]'),
        ", memungkinkan agregasi OLAP multi-dimensi secara efisien. Penetapan hurdle rate 70% pada model Kasavana-Smith ",
        ('cite', ['kasavana_1990'], '[5]'),
        " mencegah bias fluktuasi jangka pendek, sedangkan filter Lift Ratio > 1,0 pada algoritma Apriori ",
        ('cite', ['agrawal_1994'], '[6]'),
        " mengeliminasi aturan asosiasi semu (spurious association), memastikan rekomendasi bundling benar-benar valid secara statistik."
    ])

    add_p([
        "Dibandingkan riset terdahulu, sistem ini menunjukkan keunggulan distingtif. Riset Viano et al. ",
        ('cite', ['viano_2026'], '[8]'),
        " dan Saputra dan Tony ",
        ('cite', ['saputra_2023'], '[13]'),
        " hanya menyajikan visualisasi agregat retrospektif murni. Riset Ivancsóné Horváth et al. ",
        ('cite', ['ivancsóné horváth_2022'], '[9]'),
        " menerapkan Kasavana-Smith secara manual univariat, sedangkan riset Purwati dan Karnila ",
        ('cite', ['purwati_2023'], '[10]'),
        " serta Ashari et al. ",
        ('cite', ['ashari_2022'], '[12]'),
        " menerapkan Apriori tanpa menghubungkannya dengan margin laba kotor. Riset Marselina et al. ",
        ('cite', ['marselina_2023'], '[11]'),
        " terbatas pada pelaporan multi-cabang tanpa analitik produk, dan pipeline ETL Malvin ",
        ('cite', ['malvin_2024'], '[14]'),
        " belum menangani data anomali kasir. Perancangan ini menyatukan kedua paradigma: kuadran Kasavana-Smith digunakan sebagai filter aturan asosiasi "
        "Apriori, sehingga produk berkategori Plowhorse (volume tinggi, margin tipis) dapat dipasangkan secara preskriptif dengan produk berkategori Puzzle "
        "(margin tebal, volume rendah) yang memiliki nilai Lift > 1,0 guna mendongkrak margin kotor dan Average Order Value (AOV)."
    ])

    add_p([
        "Kontribusi teoritis penelitian ini berupa kerangka arsitektur analitik terintegrasi yang memadukan data warehouse dimensional dengan paradigma dual-analytics "
        "untuk data transaksi semi-terstruktur UMKM. Secara praktis, rancangan ini menghasilkan cetak biru sistem Business Intelligence mandiri berbasis open-source "
        "(Python, PostgreSQL, Streamlit) yang dapat diadopsi UMKM kuliner dengan efisiensi biaya tinggi tanpa beban lisensi perangkat lunak berbayar. "
        "Keterbatasan naskah saat ini berfokus pada tahap cetak biru perancangan (design blueprint) model Prototyping, dengan estimasi food cost agregat manajerial. "
        "Peluang riset lanjutan mencakup konstruksi penuh pada cloud server, integrasi modul inventaris bahan baku real-time, dan algoritma dynamic pricing."
    ])

    # ==========================================
    # 4. SIMPULAN
    # ==========================================
    add_heading("4. Simpulan", level=1)

    add_p([
        "Penelitian ini telah berhasil menyusun rancangan komprehensif dashboard Business Intelligence terintegrasi berbasis Rekayasa Menu Kasavana-Smith dan "
        "Analisis Keranjang Belanja Apriori menggunakan model Prototyping untuk menjawab permasalahan analitik pada gerai UMKM F&B. Analisis terhadap data mentah "
        "transaksi riil sebanyak 10.882 baris dari 7.933 nota pesanan unik berhasil merumuskan kebutuhan lima indikator kinerja utama (KPI) serta melahirkan "
        "rancangan pipeline ETL otomatis yang mampu merekonsiliasi 1.650 baris label manual (15,2%) dan 648 baris disparitas harga satuan dengan tetap mempertahankan "
        "keakuratan total omzet kotor sebesar Rp192.212.010. Perancangan basis data dimensional skema bintang pada PostgreSQL berhasil memetakan tabel fakta penjualan "
        "dengan empat tabel dimensi (dim_date, dim_time, dim_product, dan dim_payment) yang mendukung agregasi kueri OLAP berkecepatan tinggi. Formulasi matematis "
        "matriks empat kuadran popularitas-profitabilitas menu dan aturan asosiasi Support, Confidence, serta Lift Ratio berhasil diintegrasikan ke dalam desain "
        "antarmuka interaktif berbasis web Streamlit yang terbagi ke dalam empat modul modular (Overview, Menu Performance, Market Basket Analysis, dan Data Management). "
        "Cetak biru perancangan ini menghasilkan fondasi sistem analitik mandiri yang siap diimplementasikan pada tahap konstruksi dan pengujian perangkat lunak skala "
        "penuh berikutnya guna mendukung transformasi pengambilan keputusan strategis manajerial berbasis bukti empiris pada industri kuliner UMKM."
    ])

    # ==========================================
    # DAFTAR REFERENSI
    # ==========================================
    add_heading("Daftar Referensi", level=1)

    p_bfield = doc.add_paragraph()
    p_bfield.paragraph_format.space_before = Pt(1)
    p_bfield.paragraph_format.space_after = Pt(1)
    p_bfield.paragraph_format.line_spacing = 1.0
    p_bfield.paragraph_format.first_line_indent = Pt(0)
    
    r_b = OxmlElement('w:r')
    f_b = OxmlElement('w:fldChar')
    f_b.set(qn('w:fldCharType'), 'begin')
    r_b.append(f_b)
    p_bfield._p.append(r_b)

    r_bi = OxmlElement('w:r')
    i_b = OxmlElement('w:instrText')
    i_b.set(qn('xml:space'), 'preserve')
    i_b.text = 'ADDIN Mendeley Bibliography CSL_BIBLIOGRAPHY'
    r_bi.append(i_b)
    p_bfield._p.append(r_bi)

    r_bs = OxmlElement('w:r')
    f_bs = OxmlElement('w:fldChar')
    f_bs.set(qn('w:fldCharType'), 'separate')
    r_bs.append(f_bs)
    p_bfield._p.append(r_bs)

    r_be = OxmlElement('w:r')
    f_be = OxmlElement('w:fldChar')
    f_be.set(qn('w:fldCharType'), 'end')
    r_be.append(f_be)
    p_bfield._p.append(r_be)

    references_data = [
        ("[1]", "Badan Pusat Statistik, \"Statistik Penyediaan Makanan dan Minuman 2023,\" BPS RI, Jakarta, No. 06100.2408, Nov. 2024."),
        ("[2]", "R. Sharda, D. Delen, and E. Turban, Analytics, Data Science, & Artificial Intelligence, 11th ed. London: Pearson, 2024."),
        ("[3]", "S. Few, Information Dashboard Design, 1st ed. Sebastopol, CA: O'Reilly Media, 2006."),
        ("[4]", "E. Turban, R. Sharda, and D. Delen, Decision Support and Business Intelligence Systems, 9th ed. Boston: Pearson, 2011."),
        ("[5]", "M. L. Kasavana and D. I. Smith, Menu Engineering: A Practical Guide to Menu Analysis, 2nd ed. Lansing: Hospitality Publ., 1990."),
        ("[6]", "R. Agrawal and R. Srikant, \"Fast algorithms for mining association rules,\" in Proc. 20th VLDB, Santiago, Chile, 1994, pp. 487–499."),
        ("[7]", "R. Kimball and M. Ross, The Data Warehouse Toolkit, 3rd ed. Indianapolis, IN: John Wiley & Sons, 2013."),
        ("[8]", "J. Viano, L. V. Yolandha, and A. A. R. Fernandez, \"Menu engineering for restaurant performance analysis with BI,\" JSEIS, vol. 1, no. 1, pp. 13–21, 2026, doi: 10.35889/jseis.v1i1.23."),
        ("[9]", "M. Ivancsóné Horváth, V. Bencsik, and Á. Borbély, \"Examining a menu on the basis of Kasavana-Smith model,\" Economica, vol. 13, no. 4, pp. 11–24, 2022, doi: 10.47282/economica/2022/13/4/12111."),
        ("[10]", "Y. Purwati and S. Karnila, \"Strategi peningkatan penjualan produk menu kopi menggunakan algoritma Apriori,\" JATIKA, vol. 4, no. 1, pp. 88–97, 2023, doi: 10.33365/jatika.v4i1.2489."),
        ("[11]", "N. Marselina, Y. U. Chandra, D. P. Wardani, and A. C. Nugroho, \"Sales analysis using Apriori algorithm in coffee shops,\" in Proc. ICITDA 2023, Yogyakarta, 2023, pp. 1–6, doi: 10.1109/ICITDA60772.2023.10373408."),
        ("[12]", "A. Ashari, I. M. Sukarsa, and N. K. D. Rusjayanthi, \"Implementasi Market Basket Analysis dengan algoritma Apriori,\" J. Ilm. Merpati, vol. 10, no. 2, pp. 112–123, 2022, doi: 10.24843/JIM.2022.v10.i02.p05."),
        ("[13]", "B. Saputra and W. Tony, \"Rancang bangun dashboard penjualan gerai kopi berbasis web menggunakan Streamlit,\" JSON, vol. 5, no. 2, pp. 245–254, 2023, doi: 10.30865/json.v5i2.7102."),
        ("[14]", "M. Malvin, \"Perancangan dashboard untuk visualisasi performa penjualan industri F&B menggunakan Python dan PostgreSQL,\" JUTISI, vol. 10, no. 1, pp. 312–324, 2024, doi: 10.28932/jutisi.v10i1.7891."),
        ("[15]", "R. S. Pressman and B. R. Maxim, Software Engineering: A Practitioner's Approach, 9th ed. New York: McGraw-Hill, 2020."),
        ("[16]", "I. Maryani, R. T. Prasetio, and N. Hidayat, \"Comparison SDLC prototyping and waterfall on cafe POS,\" J. Mantik, vol. 6, no. 2, pp. 2012–2020, 2022."),
        ("[17]", "Information Processing Documentation Symbols and Conventions, ISO 5807:1985, ISO, Geneva, Switzerland, 1985."),
        ("[18]", "Python Software Foundation, \"Python 3.12 Documentation,\" PSF, 2026. [Online]. Available: https://docs.python.org/3/."),
        ("[19]", "The pandas Development Team, \"pandas: Powerful Python data analysis toolkit,\" 2026. [Online]. Available: https://pandas.pydata.org/."),
        ("[20]", "The PostgreSQL Global Development Group, \"PostgreSQL 16.2 Documentation,\" 2026. [Online]. Available: https://www.postgresql.org/docs/16/."),
        ("[21]", "Streamlit Inc., \"Streamlit documentation,\" Snowflake Inc., 2026. [Online]. Available: https://docs.streamlit.io/."),
        ("[22]", "Plotly Technologies Inc., \"Plotly Open Source Graphing Library for Python,\" Plotly, 2026. [Online]. Available: https://plotly.com/python/."),
        ("[23]", "M. Kaur and S. Kang, \"Market Basket Analysis: Identify trends using association rule mining,\" in Proc. INDIACom, New Delhi, 2016, pp. 2356–2361."),
        ("[24]", "S. Brin, R. Motwani, J. D. Ullman, and S. Tsur, \"Dynamic itemset counting for market basket data,\" in Proc. ACM SIGMOD, Tucson, AZ, 1997, pp. 255–264, doi: 10.1145/253260.253325."),
        ("[25]", "W. McKinney, Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter, 3rd ed. Sebastopol, CA: O'Reilly Media, 2022."),
        ("[26]", "T. M. Connolly and C. E. Begg, Database Systems: A Practical Approach, 6th ed. Boston: Pearson, 2015.")
    ]

    for ref_num, ref_text in references_data:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.space_before = Pt(0.5)
        p_ref.paragraph_format.space_after = Pt(1.5)
        p_ref.paragraph_format.line_spacing = 1.0
        p_ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.first_line_indent = Pt(-18.0)
        p_ref.paragraph_format.left_indent = Pt(18.0)
        
        r_num = p_ref.add_run(ref_num + " ")
        r_num.font.name = "Arial"
        r_num.font.size = Pt(8.5)
        
        r_t = p_ref.add_run(ref_text)
        r_t.font.name = "Arial"
        r_t.font.size = Pt(8.5)

    output_path = "Paper_JuTISI_Leny_Marshalina.docx"
    doc.save(output_path)
    print(f"Document successfully created and saved to {output_path}!")

    dest_onedrive = r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\Paper_JuTISI_Leny_Marshalina.docx"
    try:
        shutil.copyfile(output_path, dest_onedrive)
        print(f"Document successfully copied to OneDrive: {dest_onedrive}!")
    except Exception as e:
        print(f"Notice regarding OneDrive copy: {e}")

if __name__ == "__main__":
    main()
