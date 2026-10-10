import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import json
import os
import shutil

def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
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

    print("Opening template Template_Jutisi_2026.docx...")
    doc = docx.Document('Template_Jutisi_2026.docx')

    # Update Normal style font to Arial 10 pt
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Arial'
    style_normal.font.size = Pt(10)
    style_normal.paragraph_format.line_spacing = 1.0
    style_normal.paragraph_format.space_before = Pt(0)
    style_normal.paragraph_format.space_after = Pt(0)

    # Update Section Footers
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
    doc.paragraphs[0].paragraph_format.space_after = Pt(4)
    if doc.paragraphs[0].runs:
        for r in doc.paragraphs[0].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(14)
            r.bold = True

    # P[2]: DOI
    doc.paragraphs[2].text = "DOI: http://dx.doi.org/10.35889/jutisi.vxxix.xxx"
    doc.paragraphs[2].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[2].paragraph_format.space_before = Pt(0)
    doc.paragraphs[2].paragraph_format.space_after = Pt(2)
    if doc.paragraphs[2].runs:
        for r in doc.paragraphs[2].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(9)

    # P[3]: License
    doc.paragraphs[3].text = "Creative Commons License 4.0 (CC BY – NC)"
    doc.paragraphs[3].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[3].paragraph_format.space_before = Pt(0)
    doc.paragraphs[3].paragraph_format.space_after = Pt(4)
    if doc.paragraphs[3].runs:
        for r in doc.paragraphs[3].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(8.5)
            r.italic = True

    # P[5]: Authors
    doc.paragraphs[5].text = "Leny Marshalina*1, Jap Tji Beng2, Novario Jaya Perdana3"
    doc.paragraphs[5].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[5].paragraph_format.space_before = Pt(4)
    doc.paragraphs[5].paragraph_format.space_after = Pt(2)
    if doc.paragraphs[5].runs:
        for r in doc.paragraphs[5].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(10)
            r.bold = True

    # P[6]: Affiliation
    doc.paragraphs[6].text = "1,2,3Program Studi Sistem Informasi, Universitas Tarumanagara, Jakarta Barat, Indonesia"
    doc.paragraphs[6].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[6].paragraph_format.space_before = Pt(0)
    doc.paragraphs[6].paragraph_format.space_after = Pt(2)
    if doc.paragraphs[6].runs:
        for r in doc.paragraphs[6].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(9)

    # P[7]: Emails
    doc.paragraphs[7].text = "leny.825230127@stu.untar.ac.id, tjibeng@fti.untar.ac.id, novarioj@fti.untar.ac.id"
    doc.paragraphs[7].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[7].paragraph_format.space_before = Pt(0)
    doc.paragraphs[7].paragraph_format.space_after = Pt(2)
    if doc.paragraphs[7].runs:
        for r in doc.paragraphs[7].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(9)

    # P[8]: Corresponding Author
    doc.paragraphs[8].text = "*e-mail Corresponding Author: leny.825230127@stu.untar.ac.id"
    doc.paragraphs[8].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[8].paragraph_format.space_before = Pt(0)
    doc.paragraphs[8].paragraph_format.space_after = Pt(6)
    if doc.paragraphs[8].runs:
        for r in doc.paragraphs[8].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(9)
            r.italic = True

    # Clear P[9] and P[10]
    doc.paragraphs[9].text = ""
    doc.paragraphs[10].text = ""

    # P[12]: Abstrak Heading
    doc.paragraphs[12].text = "Abstrak"
    doc.paragraphs[12].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[12].paragraph_format.space_before = Pt(4)
    doc.paragraphs[12].paragraph_format.space_after = Pt(3)
    if doc.paragraphs[12].runs:
        for r in doc.paragraphs[12].runs:
            r.font.name = 'Arial'
            r.font.size = Pt(10)
            r.bold = True
            r.italic = True

    # P[13]: Abstrak Body
    doc.paragraphs[13].text = (
        "Usaha mikro, kecil, dan menengah pada sektor makanan dan minuman menghadapi persaingan yang kian ketat sehingga "
        "memerlukan evaluasi kinerja menu secara objektif berbasis data transaksi kasir riil. Sistem kasir Point of Sale konvensional umumnya "
        "hanya menyajikan rekapitulasi penjualan agregat dan rentan terhadap anomali pencatatan manual, tanpa menyediakan kapabilitas analitik "
        "diagnostik maupun preskriptif portofolio produk. Penelitian ini bertujuan merancang arsitektur dashboard Business Intelligence terintegrasi "
        "yang menggabungkan model Rekayasa Menu (Menu Engineering Matrix) Kasavana-Smith dan Analisis Keranjang Belanja (Market Basket Analysis) "
        "menggunakan algoritma Apriori. Metode pengembangan yang diterapkan mengacu pada model Prototyping yang mencakup tahapan komunikasi, "
        "perencanaan cepat, dan pemodelan desain cepat. Analisis data historis terhadap 10.882 baris rincian transaksi dari 7.933 nota pesanan unik "
        "selama satu tahun kalender berhasil memetakan kebutuhan lima indikator kinerja utama (KPI) dan merumuskan solusi rekonsiliasi terhadap 1.650 "
        "baris label manual (15,2%) serta 648 baris disparitas harga satuan. Hasil perancangan sistem mencakup pipeline Extract, Transform, Load (ETL) "
        "otomatis berbasis Python, repositori basis data dimensional skema bintang (Star Schema) pada PostgreSQL, formulasi matematis matriks empat kuadran "
        "menu, serta desain antarmuka interaktif empat modul visualisasi berbasis Streamlit (Overview, Menu Performance, Market Basket Analysis, dan Data Management). "
        "Cetak biru perancangan ini menghasilkan rancangan sistem analitik terpadu yang siap diimplementasikan pada tahap konstruksi dan pengujian berikutnya guna "
        "mendukung pengambilan keputusan strategis manajerial."
    )
    doc.paragraphs[13].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[13].paragraph_format.space_before = Pt(0)
    doc.paragraphs[13].paragraph_format.space_after = Pt(3)
    doc.paragraphs[13].paragraph_format.line_spacing = 1.0
    doc.paragraphs[13].paragraph_format.first_line_indent = Pt(0)
    for r in doc.paragraphs[13].runs:
        r.font.name = 'Arial'
        r.font.size = Pt(10)
        r.italic = True
        r.bold = False

    # P[14]: Kata kunci
    doc.paragraphs[14].text = ""
    r_lbl = doc.paragraphs[14].add_run("Kata kunci: ")
    r_lbl.font.name = "Arial"
    r_lbl.font.size = Pt(10)
    r_lbl.bold = True
    r_lbl.italic = True
    r_val = doc.paragraphs[14].add_run("analisis keranjang belanja; dashboard; rekayasa menu; skema bintang; sistem informasi.")
    r_val.font.name = "Arial"
    r_val.font.size = Pt(10)
    r_val.italic = True
    doc.paragraphs[14].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    doc.paragraphs[14].paragraph_format.space_before = Pt(0)
    doc.paragraphs[14].paragraph_format.space_after = Pt(6)
    doc.paragraphs[14].paragraph_format.line_spacing = 1.0
    doc.paragraphs[14].paragraph_format.first_line_indent = Pt(0)

    # Remove all elements from body after P[14]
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

    print("Template instructional content cleared. Appending complete research paper content...")

    # Helper function to add a styled body paragraph with inline CSL citation support
    def add_p(text_segments, space_after=0, space_before=0, first_line_indent=36.0):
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
                r.font.size = Pt(10)
            elif isinstance(seg, tuple):
                seg_type = seg[0]
                if seg_type == 'run':
                    txt = seg[1]
                    r = p.add_run(txt)
                    r.font.name = "Arial"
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

    def add_heading(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        if level == 1:
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
        else:
            p.paragraph_format.space_before = Pt(5)
            p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(10)
        r.bold = True
        return p

    def add_equation(eq_text_runs, eq_num_str):
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell_eq = tbl.cell(0, 0)
        cell_num = tbl.cell(0, 1)
        cell_eq.width = Inches(5.2)
        cell_num.width = Inches(0.7)
        set_cell_margins(cell_eq, top=20, bottom=20, left=40, right=40)
        set_cell_margins(cell_num, top=20, bottom=20, left=40, right=40)
        set_cell_borders(cell_eq)
        set_cell_borders(cell_num)

        p_eq = cell_eq.paragraphs[0]
        p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_eq.paragraph_format.space_before = Pt(1)
        p_eq.paragraph_format.space_after = Pt(1)
        p_eq.paragraph_format.line_spacing = 1.0
        for item in eq_text_runs:
            if isinstance(item, str):
                r = p_eq.add_run(item)
                r.font.name = "Arial"
                r.font.size = Pt(10)
            elif isinstance(item, tuple):
                r = p_eq.add_run(item[0])
                r.font.name = "Arial"
                r.font.size = Pt(10)
                if len(item) > 1 and item[1]:
                    if item[1].get('italic'): r.italic = True
                    if item[1].get('bold'): r.bold = True

        p_num = cell_num.paragraphs[0]
        p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_num.paragraph_format.space_before = Pt(1)
        p_num.paragraph_format.space_after = Pt(1)
        p_num.paragraph_format.line_spacing = 1.0
        r_n = p_num.add_run(eq_num_str)
        r_n.font.name = "Arial"
        r_n.font.size = Pt(10)

    def add_figure(img_path, fig_prefix, fig_title, width_in=4.6):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(5)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.first_line_indent = Pt(0)
        if os.path.exists(img_path):
            r = p_img.add_run()
            r.add_picture(img_path, width=Inches(width_in))
        else:
            r = p_img.add_run(f"[{fig_prefix} {fig_title}]")
            r.italic = True

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(5)
        p_cap.paragraph_format.first_line_indent = Pt(0)
        p_cap.paragraph_format.line_spacing = 1.0
        r_pre = p_cap.add_run(fig_prefix + " ")
        r_pre.font.name = "Arial"
        r_pre.font.size = Pt(10)
        r_pre.bold = True
        r_cap = p_cap.add_run(fig_title)
        r_cap.font.name = "Arial"
        r_cap.font.size = Pt(10)

    # ==========================================
    # 1. PENDAHULUAN
    # ==========================================
    add_heading("1. Pendahuluan", level=1)

    add_p([
        "Sektor penyediaan makanan dan minuman (food and beverage) merupakan salah satu pilar industri dengan kontribusi strategis "
        "terhadap pertumbuhan ekonomi nasional di Indonesia, khususnya pada segmen Usaha Mikro, Kecil, dan Menengah (UMKM). Berdasarkan data resmi "
        "Badan Pusat Statistik (BPS), populasi usaha penyediaan makanan dan minuman nasional mencatatkan ekspansi sebesar 21,13% dari 4,01 juta "
        "unit usaha menjadi 4,85 juta unit usaha, dengan akumulasi nilai perputaran pasar yang melonjak 48,04% dari Rp674,38 triliun menjadi "
        "Rp998,37 triliun ",
        ('cite', ['bps-statistics indonesia (badan pusat statistik)_2024'], '[1]'),
        ". Lonjakan volume usaha tersebut secara inheren memperketat intensitas kompetisi pasar, sehingga menuntut pengelola gerai untuk mengoptimalkan "
        "efisiensi operasional dan merumuskan strategi penawaran produk berbasis bukti empiris. Dalam operasional harian, setiap transaksi kasir menghasilkan "
        "jejak data digital yang merekam volume penjualan per menu, preferensi kanal pembayaran, hingga kombinasi item yang dibeli secara simultan oleh pelanggan. "
        "Kendati demikian, mayoritas gerai F&B skala UMKM belum mampu mengonversi tumpukan data transaksi mentah tersebut menjadi keunggulan kompetitif bisnis."
    ])

    add_p([
        "Permasalahan mendasar yang dihadapi gerai F&B bersumber dari keterbatasan sistem kasir Point of Sale (POS) konvensional yang dioperasikan. "
        "Sistem kasir yang ada saat ini umumnya hanya berfungsi sebagai alat pencatat transaksi dan pencetak struk pembayaran, dengan keluaran informasi yang "
        "terbatas pada rekapitulasi penjualan agregat seperti total pendapatan kotor harian dan jumlah transaksi keseluruhan. Sistem POS tersebut tidak menyediakan "
        "fasilitas analisis diagnostik maupun preskriptif untuk mengevaluasi kinerja masing-masing produk secara komparatif. Akibatnya, pengelola gerai kerap "
        "mengambil keputusan strategis—seperti penetapan harga jual, penghapusan menu, atau pembuatan paket promosi bundling—semata-mata berdasarkan intuisi "
        "subjektif atau perkiraan sepihak. Selain kelemahan analitik, sistem kasir POS juga sangat rentan terhadap anomali pencatatan data akibat intervensi "
        "manual kasir saat menghadapi lonjakan antrean pelanggan (rush hour). Kasir kerap memasukkan nama produk baru secara sembarang (open-item naming) dan "
        "mencatat harga transaksi yang tidak seragam, sehingga menimbulkan inkonsistensi data transaksi dalam jumlah yang masif."
    ])

    add_p([
        "Untuk mentransformasi data mentah yang terdistorsi tersebut menjadi instrumen pengambilan keputusan yang andal, diperlukan integrasi teknologi "
        "Business Intelligence (BI) yang ditopang oleh arsitektur basis data dimensional ",
        ('cite', ['sharda_2024'], '[2]'),
        ". Business Intelligence menyediakan kerangka kerja untuk mengonsolidasikan data operasional ke dalam bentuk visualisasi interaktif yang mudah "
        "dipahami oleh manajemen melalui visualisasi dashboard kinerja ",
        ('cite', ['few_2006'], '[3]'),
        ", ",
        ('cite', ['turban_2011'], '[4]'),
        ". Di sektor industri kuliner, evaluasi profitabilitas dan popularitas portofolio menu dapat diukur secara kuantitatif menggunakan model Rekayasa Menu "
        "(Menu Engineering Matrix) yang dikembangkan oleh Kasavana dan Smith ",
        ('cite', ['kasavana_1990'], '[5]'),
        ". Model ini memetakan seluruh item menu ke dalam empat kuadran analitik (Stars, Plowhorses, Puzzles, dan Dogs) berdasarkan perpotongan margin kontribusi "
        "laba kotor dan indeks popularitas penjualan. Namun, model Kasavana-Smith klasik memiliki kelemahan mendasar karena memperlakukan setiap menu secara "
        "terisolasi (univariat), tanpa menganalisis hubungan keterkaitan antar-produk yang dibeli bersamaan dalam satu keranjang belanja. Untuk mengatasi "
        "keterbatasan tersebut, metode Analisis Keranjang Belanja (Market Basket Analysis) berbasis algoritma Apriori ",
        ('cite', ['agrawal_1994'], '[6]'),
        " diintegrasikan guna mengungkap aturan asosiasi (association rules) antar-produk berdasarkan ukuran Support, Confidence, dan Lift Ratio. Seluruh engine "
        "analitik tersebut bertumpu pada repositori basis data dimensional skema bintang (Star Schema) Ralph Kimball ",
        ('cite', ['kimball_2013'], '[7]'),
        " yang menyederhanakan agregasi kueri analitik lintas dimensi waktu, produk, dan kanal pembayaran."
    ])

    add_p([
        "Berdasarkan kesenjangan tersebut, penelitian ini bertujuan merancang arsitektur dashboard Business Intelligence terintegrasi yang menggabungkan "
        "model Rekayasa Menu Kasavana-Smith dan Analisis Keranjang Belanja Apriori untuk evaluasi kinerja menu pada gerai UMKM F&B. Makalah ini berfokus pada "
        "pelaporan hasil analisis kebutuhan, perancangan arsitektur sistem, formulasi matematis model analitik, dan desain antarmuka sistem (tahap perancangan / "
        "design blueprint), yang menjadi dasar sebelum tahapan konstruksi dan pengujian perangkat lunak skala penuh dilaksanakan. Kebaruan (novelty) dari penelitian "
        "ini terletak pada integrasi sinergis dual-analytics matriks kuadran profitabilitas dan penambangan aturan asosiasi keranjang belanja yang ditopang "
        "oleh pipeline Extract, Transform, Load (ETL) otomatis untuk menangani anomali pencatatan manual kasir riil secara adaptif, sehingga menghasilkan "
        "rekomendasi manajerial yang komprehensif, objektif, dan preskriptif."
    ])

    # ==========================================
    # 2. TINJAUAN PUSTAKA
    # ==========================================
    add_heading("2. Tinjauan Pustaka", level=1)

    add_p([
        "Kajian terhadap literatur dan riset-riset terdahulu yang relevan menjadi fondasi utama dalam memetakan state of the art serta menegaskan kebaruan "
        "kontribusi perancangan sistem ini. Sejumlah peneliti telah mengeksplorasi penerapan Business Intelligence, data warehouse, rekayasa menu, dan data mining "
        "pada sektor ritel maupun makanan dan minuman. Viano et al. merancang dashboard Business Intelligence untuk pemantauan penjualan ritel menggunakan "
        "perangkat lunak Tableau Desktop ",
        ('cite', ['viano_2026'], '[8]'),
        ". Penelitian tersebut berhasil menyajikan visualisasi tren penjualan harian dan bulanan secara interaktif; namun, analisis yang dihasilkan bersifat "
        "retrospektif murni dan tidak menyediakan kapabilitas pemetaan margin kontribusi laba kotor produk maupun identifikasi pola kombinasi belanja antar-item."
    ])

    add_p([
        "Pada ranah evaluasi portofolio kuliner, Ivancsóné Horváth et al. meneliti penerapan model Menu Engineering Kasavana-Smith untuk mengklasifikasikan menu "
        "pada restoran ",
        ('cite', ['ivancsóné horváth_2022'], '[9]'),
        ". Model tersebut terbukti efektif dalam mengelompokkan menu ke dalam kategori Stars, Plowhorses, Puzzles, dan Dogs guna menentukan kebijakan harga. "
        "Kendati demikian, evaluasi dilakukan secara statis menggunakan spreadsheet manual dan mengabaikan interaksi pembelian silang antar-menu dalam satu nota "
        "transaksi. Sementara itu, Purwati dan Karnila mengkaji penerapan algoritma Apriori untuk Market Basket Analysis pada data penjualan gerai makanan ",
        ('cite', ['purwati_2023'], '[10]'),
        ". Penelitian tersebut berhasil menemukan kombinasi menu yang sering dibeli bersamaan; namun, algoritma dijalankan secara terpisah dari metrik keuangan, "
        "sehingga aturan asosiasi yang terbentuk berpotensi merekomendasikan paket promosi yang justru menurunkan margin keuntungan kotor gerai."
    ])

    add_p([
        "Penelitian terkait perancangan data warehouse dikemukakan oleh Marselina et al., yang mengembangkan repositori skema bintang untuk integrasi data penjualan "
        "multi-cabang ",
        ('cite', ['marselina_2023'], '[11]'),
        ". Meskipun skema bintang yang dirancang mampu mempercepat agregasi kueri penjualan multi-dimensi, penelitian tersebut belum melengkapinya dengan algoritma "
        "analitik preskriptif untuk optimasi portofolio menu. Di sisi lain, Ashari et al. menerapkan algoritma Apriori untuk menambang pola belanja konsumen minimarket ",
        ('cite', ['ashari_2022'], '[12]'),
        ", namun aturan asosiasi yang diekstraksi tidak dikaitkan dengan klasifikasi kontribusi laba produk. Dalam aspek implementasi dashboard terjangkau, "
        "Saputra dan Tony membangun dashboard analitik penjualan F&B berbasis web menggunakan framework Streamlit ",
        ('cite', ['saputra_2023'], '[13]'),
        ". Visualisasi yang dihasilkan sangat interaktif dan ringan, namun fokusnya terbatas pada visualisasi metrik deskriptif tanpa engine rekayasa menu terstruktur. "
        "Adapun Malvin merancang sistem Business Intelligence berbasis PostgreSQL dan pipeline ETL dengan bahasa Python ",
        ('cite', ['malvin_2024'], '[14]'),
        ", tetapi rancangan pipeline ETL tersebut belum menangani fenomena anomali data operasional kasir seperti pencatatan nama produk manual yang tidak terdaftar "
        "pada master katalog."
    ])

    add_p([
        "Sintesis perbandingan komprehensif antara penelitian terdahulu dengan perancangan sistem yang diusulkan pada penelitian ini dirangkum pada Tabel 1. "
        "Berdasarkan matriks perbandingan tersebut, terlihat jelas bahwa kebaruan penelitian ini terletak pada integrasi vertikal antara arsitektur data warehouse "
        "skema bintang, pipeline ETL pembersihan anomali kasir riil, dan engine analitik ganda yang menggabungkan model Kasavana-Smith dan algoritma Apriori "
        "ke dalam satu dashboard web terpadu."
    ])

    # Tabel 1: Matriks Perbandingan Penelitian Terdahulu
    p_t1_cap = doc.add_paragraph()
    p_t1_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t1_cap.paragraph_format.space_before = Pt(6)
    p_t1_cap.paragraph_format.space_after = Pt(2)
    p_t1_cap.paragraph_format.first_line_indent = Pt(0)
    p_t1_cap.paragraph_format.line_spacing = 1.0
    r_lbl = p_t1_cap.add_run("Tabel 1. ")
    r_lbl.font.name = "Arial"
    r_lbl.font.size = Pt(9.5)
    r_lbl.bold = True
    r_txt = p_t1_cap.add_run("Matriks perbandingan penelitian terdahulu dengan penelitian yang diusulkan")
    r_txt.font.name = "Arial"
    r_txt.font.size = Pt(9.5)

    tbl1 = doc.add_table(rows=8, cols=5)
    tbl1.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_widths1 = [Inches(1.1), Inches(1.1), Inches(1.0), Inches(1.3), Inches(1.4)]
    
    headers1 = [
        "Peneliti & Tahun",
        "Fokus Penelitian",
        "Metode / Pendekatan",
        "Keterbatasan / Gap Riset",
        "Posisi Riset yang Diusulkan"
    ]
    for c_idx, h_text in enumerate(headers1):
        cell = tbl1.cell(0, c_idx)
        cell.width = col_widths1[c_idx]
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        set_cell_borders(cell, top={'val': 'single', 'sz': 6}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h_text)
        r.font.name = "Arial"
        r.font.size = Pt(8.5)
        r.bold = True

    data_tbl1 = [
        ("Viano et al. (2026) [8]", "Dashboard analitik penjualan ritel", "Tableau Desktop, visualisasi agregat", "Visualisasi retrospektif deskriptif murni; tanpa segmentasi margin kontribusi menu dan tanpa aturan asosiasi", "Mengintegrasikan model Kasavana-Smith dan aturan asosiasi Apriori secara terpadu"),
        ("Ivancsóné Horváth et al. (2022) [9]", "Evaluasi portofolio menu restoran", "Kasavana-Smith klasik", "Analisis manual berbasis spreadsheet univariat; tidak menganalisis korelasi keranjang antar-menu", "Mengotomatisasi klasifikasi kuadran terhubung pipeline ETL dan memadukannya dengan basket analysis"),
        ("Purwati & Karnila (2023) [10]", "Market Basket Analysis produk menu", "Algoritma Apriori", "Aturan asosiasi terisolasi tanpa matriks profitabilitas; mengabaikan anomali input kasir riil", "Memadukan aturan asosiasi dengan margin laba kotor serta merekonsiliasi anomali pencatatan kasir"),
        ("Marselina et al. (2023) [11]", "Data warehouse penjualan cabang", "Skema bintang Kimball, Power BI", "Fokus pada pelaporan penjualan multi-dimensi tanpa analitik preskriptif rekayasa menu", "Menggunakan skema bintang Kimball sebagai fondasi engine diagnostik menu dan penambangan keranjang"),
        ("Ashari et al. (2022) [12]", "Pola belanja konsumen minimarket", "Algoritma Apriori", "Rule mining tanpa filter profitabilitas produk; risiko rekomendasi bundling bermargin rendah", "Rule mining difilter berdasarkan kuadran profitabilitas untuk penentuan bundling preskriptif"),
        ("Saputra & Tony (2023) [13]", "Dashboard analitik UMKM F&B", "Streamlit Dashboard", "Visualisasi deskriptif metrik penjualan agregat tanpa engine pemodelan matematis kuadran menu", "Dashboard web interaktif modular dilengkapi engine otomatis Kasavana-Smith dan Apriori"),
        ("Malvin (2024) [14]", "Sistem BI penjualan F&B", "ETL Python, PostgreSQL", "Pipeline ETL sederhana tanpa mekanisme penanganan anomali penulisan manual nama menu kasir", "Pipeline ETL otomatis menangani 1.650 label manual dan 648 disparitas harga satuan kasir")
    ]

    for r_idx, row_data in enumerate(data_tbl1):
        for c_idx, val in enumerate(row_data):
            cell = tbl1.cell(r_idx + 1, c_idx)
            cell.width = col_widths1[c_idx]
            set_cell_margins(cell, top=50, bottom=50, left=70, right=70)
            if r_idx == len(data_tbl1) - 1:
                set_cell_borders(cell, bottom={'val': 'single', 'sz': 6})
            else:
                set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Arial"
            r.font.size = Pt(8.0)

    # ==========================================
    # 3. METODOLOGI
    # ==========================================
    add_heading("3. Metodologi", level=1)

    add_p([
        "Pengembangan sistem dashboard Business Intelligence pada penelitian ini menerapkan model Prototyping yang diadaptasi dari tahapan rekayasa "
        "perangkat lunak Pressman dan Maxim ",
        ('cite', ['pressman_20020'], '[15]'),
        " serta Maryani et al. ",
        ('cite', ['maryani_2022'], '[16]'),
        ". Model Prototyping dipilih karena karakteristik perancangan sistem analitik pada sektor UMKM memerlukan iterasi yang cepat, komunikasi intensif "
        "dengan pengelola gerai, serta fleksibilitas dalam mengakomodasi umpan balik antarmuka visual. Kerangka kerja Prototyping mencakup lima tahapan: "
        "Komunikasi (Communication), Perencanaan Cepat (Quick Plan), Pemodelan Desain Cepat (Quick Design Modeling), Konstruksi Purwarupa (Construction), "
        "dan Penerapan Sistem (Deployment). Sesuai dengan batasan ruang lingkup penelitian, naskah ini menyajikan luaran substantif dari tahapan komunikasi, "
        "perencanaan cepat, dan pemodelan desain cepat yang menghasilkan cetak biru arsitektur sistem terintegrasi, sedangkan tahapan konstruksi penuh dan "
        "deployment operasional menjadi target luaran pada fase lanjutan."
    ])

    add_p([
        "Fase Komunikasi (Communication) difokuskan pada identifikasi persoalan operasional gerai, pemahaman alur kerja kasir, dan penentuan tujuan bisnis "
        "melalui wawancara mendalam bersama pemilik dan supervisor gerai F&B. Dari fase ini, berhasil diidentifikasi persyaratan fungsionalitas sistem "
        "yang mencakup: (1) kemampuan mengekstrak dan membersihkan data transaksi kasir mentah dari berkas spreadsheet CSV, (2) kemampuan memuat data hasil "
        "pembersihan ke dalam basis data dimensional skema bintang, (3) kemampuan menghitung metrik kinerja utama secara otomatis, (4) kemampuan mengklasifikasikan "
        "seluruh menu ke dalam matriks empat kuadran Kasavana-Smith, (5) kemampuan mengekstraksi aturan asosiasi keranjang belanja menggunakan algoritma Apriori, "
        "dan (6) kemampuan menyajikan visualisasi analitik interaktif berbasis web yang terbagi ke dalam empat modul navigasi (Overview, Menu Performance, "
        "Market Basket Analysis, dan Data Management). Adapun persyaratan non-fungsionalitas menekankan pada efisiensi waktu eksekusi kueri agregasi, "
        "kemudahan penggunaan antarmuka tanpa pelatihan teknis mendalam, dan keterjangkauan biaya implementasi sistem."
    ])

    add_p([
        "Fase Perencanaan Cepat (Quick Plan) menetapkan pemilihan tumpukan teknologi (technology stack) yang bersifat terbuka (open-source) dan efisien. "
        "Bahasa pemrograman Python dipilih sebagai bahasa utama untuk komputasi analitik dan rekayasa data. Sistem manajemen basis data relasional PostgreSQL "
        "ditetapkan sebagai repositori data warehouse dimensional. Untuk antarmuka visualisasi, framework Streamlit dipilih karena kemampuannya dalam "
        "membangun aplikasi web analitik secara cepat berbasis komponen interaktif, yang didukung oleh pustaka visualisasi Plotly untuk grafik dinamis. "
        "Fase Pemodelan Desain Cepat (Quick Design Modeling) kemudian merumuskan arsitektur sistem secara terintegrasi, diagram alir proses lintas fungsi "
        "(cross-functional flowchart), struktur skema bintang data warehouse, formulasi matematis model analitik, serta rancangan antarmuka (wireframe/mockup) "
        "setiap halaman dashboard."
    ])

    add_p([
        "Prosedur kerja sistem terintegrasi dirancang mengacu pada standar dokumentasi diagram alir ISO 5807 ",
        ('cite', ['international organization for standardization_1985'], '[17]'),
        ", yang memetakan interaksi lintas fungsi antara entitas Pengguna (Manajemen Gerai), Lapisan Antarmuka (Streamlit Web Dashboard), Lapisan Logika "
        "Aplikasi (ETL & Analytical Engine), dan Lapisan Penyimpanan Data (PostgreSQL Data Warehouse). Diagram alir sistem terintegrasi disajikan pada Gambar 1."
    ])

    # Gambar 1: Flowchart Keseluruhan Sistem
    add_figure('thesis_media/image14.png', "Gambar 1.", "Diagram alir sistem terintegrasi (cross-functional flowchart)", width_in=4.4)

    add_p([
        "Sebagaimana dipetakan pada Gambar 1, alur operasional sistem dimulai saat manajemen mengunggah berkas mentah transaksi kasir berformat CSV melalui "
        "modul manajemen data. Mesin ETL Python secara otomatis melakukan ekstraksi, validasi integritas tipe data, normalisasi inkonsistensi teks nama menu, "
        "penanganan anomali penulisan manual, dan rekonsiliasi aritmetika harga satuan. Data yang telah tervalidasi kemudian dimuat ke dalam tabel fakta dan "
        "tabel dimensi pada PostgreSQL. Selanjutnya, pengguna dapat memilih modul analitik yang diinginkan pada lapisan antarmuka. Lapisan logika memproses "
        "permintaan kueri agregasi OLAP, menjalankan algoritma Rekayasa Menu dan Apriori sesuai filter parameter yang ditentukan pengguna, lalu menyajikan "
        "hasil analisis dalam bentuk visualisasi interaktif pada antarmuka web."
    ])

    add_p([
        "Data penelitian yang digunakan sebagai studi kasus perancangan bersumber dari data operasional riil gerai Crema Coffee yang berlokasi di Jakarta Barat. "
        "Data mentah transaksi diekstraksi dari sistem kasir POS selama periode satu tahun kalender penuh (1 Januari 2024 hingga 31 Desember 2024). "
        "Dataset mencakup 10.882 baris rincian transaksi dari 7.933 nota pesanan unik, dengan total omzet moneter kotor sebesar Rp192.212.010. Katalog produk "
        "aktif mencakup 77 varian menu yang terbagi ke dalam empat kategori: Coffee, Non-Coffee, Food/Snack, dan Mineral/Water. Hasil audit awal terhadap data "
        "mentah mengungkap dua karakteristik anomali kritis: pertama, sebanyak 1.650 baris data (15,2% dari total rincian transaksi) tercatat menggunakan label "
        "nama manual yang diinput bebas oleh kasir (open-item) seperti penambahan catatan kustomisasi; kedua, sebanyak 648 baris data mengalami disparitas harga "
        "satuan transaksi terhadap harga master katalog akibat ketidakdisiplinan operasional saat jam sibuk. Anomali-anomali inilah yang menjadi fokus utama dalam "
        "perancangan mekanisme pembersihan pada pipeline ETL."
    ])

    add_p([
        "Untuk memastikan keandalan sistem saat diimplementasikan pada fase berikutnya, telah dirancang pula protokol pengujian sistem yang mencakup dua metode: "
        "Black Box Testing dan User Acceptance Testing (UAT). Black Box Testing dirancang untuk memverifikasi fungsionalitas sistem berdasarkan spesifikasi "
        "masukan dan keluaran tanpa memeriksa struktur kode internal, menggunakan teknik Equivalence Partitioning dan Boundary Value Analysis. Pengujian ini "
        "mencakup validasi fungsi pengunggahan berkas, pemrosesan filter rentang tanggal, kebenaran kalkulasi metrik KPI, keakuratan penentuan kuadran menu, "
        "dan ketepatan pembentukan aturan asosiasi Apriori. Sementara itu, UAT dirancang untuk mengukur tingkat penerimaan pengguna akhir (pemilik dan manajer gerai) "
        "menggunakan kuesioner terstruktur berskala Likert 1–5 yang menguji dimensi kemudahan penggunaan (usability), kesesuaian fungsionalitas (functional fitness), "
        "kejelasan visualisasi informasi (information clarity), dan kemanfaatan manajerial (managerial usefulness)."
    ])

    # ==========================================
    # 4. HASIL DAN PEMBAHASAN
    # ==========================================
    add_heading("4. Hasil dan Pembahasan", level=1)

    # 4.1 Hasil
    add_heading("4.1 Hasil", level=2)

    add_p([
        "Hasil perancangan sistem pada penelitian ini mencakup empat pilar artefak rekayasa sistem informasi: (1) hasil analisis kebutuhan bisnis dan perumusan "
        "Indikator Kinerja Utama (KPI), (2) hasil perancangan arsitektur pipeline ETL pembersihan data transaksi kasir, (3) hasil perancangan skema bintang basis data "
        "dimensional, (4) hasil perumusan formulasi matematis model Rekayasa Menu dan Analisis Keranjang Belanja, serta (5) hasil perancangan antarmuka visualisasi "
        "dashboard interaktif empat modul."
    ])

    add_p([
        "Berdasarkan hasil analisis kebutuhan bisnis pada tahap komunikasi, dirumuskan lima Indikator Kinerja Utama (KPI) yang menjadi tolok ukur evaluasi kinerja "
        "operasional dan portofolio menu gerai. Kelima KPI tersebut dirancang untuk memberikan visibilitas komprehensif bagi manajemen gerai, sebagaimana "
        "dirangkum pada Tabel 2."
    ])

    # Tabel 2: KPI
    p_t2_cap = doc.add_paragraph()
    p_t2_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t2_cap.paragraph_format.space_before = Pt(6)
    p_t2_cap.paragraph_format.space_after = Pt(2)
    p_t2_cap.paragraph_format.first_line_indent = Pt(0)
    p_t2_cap.paragraph_format.line_spacing = 1.0
    r_lbl = p_t2_cap.add_run("Tabel 2. ")
    r_lbl.font.name = "Arial"
    r_lbl.font.size = Pt(9.5)
    r_lbl.bold = True
    r_txt = p_t2_cap.add_run("Indikator Kinerja Utama (KPI) Sistem Dashboard Kinerja Menu")
    r_txt.font.name = "Arial"
    r_txt.font.size = Pt(9.5)

    tbl2 = doc.add_table(rows=6, cols=5)
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_widths2 = [Inches(0.9), Inches(1.3), Inches(1.3), Inches(0.8), Inches(1.6)]
    
    headers2 = [
        "Kode KPI",
        "Nama Indikator",
        "Formula Matematis",
        "Satuan",
        "Tujuan & Relevansi Manajerial"
    ]
    for c_idx, h_text in enumerate(headers2):
        cell = tbl2.cell(0, c_idx)
        cell.width = col_widths2[c_idx]
        set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
        set_cell_borders(cell, top={'val': 'single', 'sz': 6}, bottom={'val': 'single', 'sz': 6})
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h_text)
        r.font.name = "Arial"
        r.font.size = Pt(8.5)
        r.bold = True

    data_tbl2 = [
        ("KPI-01", "Total Pendapatan (Gross Revenue)", "Sum(Kuantitas x Harga Satuan)", "Rupiah (Rp)", "Mengukur total nilai moneter omzet kotor bisnis dalam rentang waktu yang dipilih"),
        ("KPI-02", "Total Transaksi (Order Volume)", "Count Distinct(ID Nota)", "Nota", "Menghitung total volume pesanan unik sebagai indikator tingkat kunjungan konsumen"),
        ("KPI-03", "Nilai Rata-rata Transaksi (AOV)", "Total Pendapatan / Total Transaksi", "Rupiah (Rp)", "Mengevaluasi daya beli rata-rata konsumen pada setiap transaksi pesanan"),
        ("KPI-04", "Ukuran Keranjang Rata-rata (Basket Size)", "Sum(Kuantitas) / Total Transaksi", "Item / Nota", "Mengukur rata-rata jumlah varian menu yang dibeli konsumen per kunjungan nota"),
        ("KPI-05", "Variansi Margin Menu (Margin Spread)", "Max(CM) - Min(CM)", "Rupiah (Rp)", "Mengukur disparitas margin kontribusi antar-menu untuk penetapan prioritas rekayasa harga")
    ]

    for r_idx, row_data in enumerate(data_tbl2):
        for c_idx, val in enumerate(row_data):
            cell = tbl2.cell(r_idx + 1, c_idx)
            cell.width = col_widths2[c_idx]
            set_cell_margins(cell, top=50, bottom=50, left=70, right=70)
            if r_idx == len(data_tbl2) - 1:
                set_cell_borders(cell, bottom={'val': 'single', 'sz': 6})
            else:
                set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (0, 3) else (WD_ALIGN_PARAGRAPH.LEFT if c_idx == 4 else WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            r.font.name = "Arial"
            r.font.size = Pt(8.0)

    add_p([
        "Hasil perancangan kedua adalah arsitektur pipeline Extract, Transform, Load (ETL) otomatis berbasis bahasa Python ",
        ('cite', ['python software foundation_2026'], '[18]'),
        " dan pustaka manipulasi data pandas ",
        ('cite', ['pandas development team_2026'], '[19]'),
        ". Pipeline ETL dirancang dengan mekanisme penanganan anomali data kasir yang terstruktur: pertama, untuk 1.650 baris data transaksi manual (15,2%), "
        "sistem menambahkan atribut boolean penanda ",
        ("run", "is_manual_name = True", {"italic": True}),
        " sehingga nilai finansial transaksi tetap diperhitungkan dalam kalkulasi omzet bruto tanpa mengacaukan pemetaan ID produk master katalog pada model Rekayasa Menu; "
        "kedua, untuk 648 baris data disparitas harga satuan, sistem menerapkan normalisasi aritmetika ",
        ("run", "price_per_unit = subtotal / quantity", {"italic": True}),
        " guna mengembalikan konsistensi nilai satuan produk; ketiga, sistem melakukan dekomposisi temporal terhadap stempel waktu transaksi menjadi atribut kalender "
        "granular (tahun, bulan, hari, nama hari, jam, kategori shift kerja, dan penanda akhir pekan ",
        ("run", "is_weekend", {"italic": True}),
        "). Diagram alur proses ETL pembersihan dan pemuatan data transaksi kasir disajikan pada Gambar 2."
    ])

    # Gambar 2: ETL Flowchart
    add_figure('thesis_media/image30.png', "Gambar 2.", "Diagram alur proses ETL pembersihan dan pemuatan data transaksi kasir", width_in=4.6)

    add_p([
        "Hasil perancangan ketiga adalah skema bintang (Star Schema) basis data dimensional yang diimplementasikan pada sistem manajemen basis data PostgreSQL ",
        ('cite', ['the postgresql global development group_2026'], '[20]'),
        ". Arsitektur basis data terdiri dari satu tabel fakta sentral, yaitu ",
        ("run", "fact_sales", {"bold": True}),
        ", yang dikelilingi oleh empat tabel dimensi: ",
        ("run", "dim_date", {"bold": True}),
        ", ",
        ("run", "dim_time", {"bold": True}),
        ", ",
        ("run", "dim_product", {"bold": True}),
        ", dan ",
        ("run", "dim_payment", {"bold": True}),
        ". Tabel fakta menyimpan data transaksi pada tingkat granularitas paling mendalam (grain: satu baris per item menu dalam satu nota pesanan) dengan "
        "kunci pengganti (surrogate key) yang menghubungkannya ke seluruh dimensi, serta metrik kuantitatif terukur seperti kuantitas, harga satuan, subtotal, "
        "estimasi food cost, dan margin kontribusi laba kotor. Struktur perancangan skema bintang dimensional disajikan pada Gambar 3."
    ])

    # Gambar 3: Star Schema
    add_figure('thesis_media/image17.png', "Gambar 3.", "Perancangan basis data dimensional skema bintang (Star Schema)", width_in=4.0)

    add_p([
        "Hasil perancangan keempat adalah formulasi matematis model analitik Rekayasa Menu dan Analisis Keranjang Belanja. Model Rekayasa Menu Kasavana-Smith "
        "mengklasifikasikan portofolio produk menggunakan dua parameter kuantitatif: Popularity Index (PI) dan Contribution Margin (CM). Formula perhitungan "
        "Popularity Index untuk item menu ke-i dinyatakan pada formula (1):"
    ])

    # Formula 1: PI_i
    add_equation([("PI", {"italic": True}), ("_i", {}), (" = (Q", {}), ("_i", {}), (" / ∑", {}), ("_j=1^n Q_j", {}), (") × 100%", {})], "(1)")

    add_p([
        "Ambang batas (hurdle rate) popularitas ditetapkan sebesar 70% dari rata-rata pangsa pasar acak menu, sebagaimana dirumuskan pada formula (2):"
    ])

    # Formula 2: PI_bench
    add_equation([("PI", {"italic": True}), ("_bench", {}), (" = (1 / n", {}), (") × 70%", {})], "(2)")

    add_p([
        "Margin kontribusi per unit item menu ke-i dihitung dari selisih harga jual terhadap harga pokok penjualan (food cost), sesuai formula (3):"
    ])

    # Formula 3: CM_i
    add_equation([("CM", {"italic": True}), ("_i", {}), (" = P", {}), ("_i", {}), (" - C", {}), ("_i", {})], "(3)")

    add_p([
        "Ambang batas profitabilitas ditetapkan berdasarkan rata-rata tertimbang margin kontribusi seluruh menu yang terjual, sesuai formula (4):"
    ])

    # Formula 4: CM_avg
    add_equation([("CM", {"italic": True}), ("_avg", {}), (" = ∑", {}), ("_i=1^n (Q_i × CM_i) / ∑", {}), ("_i=1^n Q_i", {})], "(4)")

    add_p([
        "Melalui persilangan nilai ambang batas popularitas dan profitabilitas tersebut, menu dikelompokkan ke dalam empat kuadran strategis: Stars "
        "(PI ≥ PI_bench dan CM ≥ CM_avg), Plowhorses (PI ≥ PI_bench dan CM < CM_avg), Puzzles (PI < PI_bench dan CM ≥ CM_avg), dan Dogs "
        "(PI < PI_bench dan CM < CM_avg)."
    ])

    add_p([
        "Sementara itu, model Analisis Keranjang Belanja (Market Basket Analysis) menggunakan algoritma Apriori dievaluasi menggunakan tiga formula matematis: "
        "Support untuk mengukur frekuensi kemunculan kombinasi produk A dan B dalam total transaksi, sesuai formula (5):"
    ])

    # Formula 5: Support
    add_equation([("Support(A ⇒ B) = P(A ∩ B) = N(A, B) / N_total", {"italic": True})], "(5)")

    add_p([
        "Confidence untuk mengukur derajat kepastian bahwa produk B dibeli apabila produk A dibeli, sesuai formula (6):"
    ])

    # Formula 6: Confidence
    add_equation([("Confidence(A ⇒ B) = P(B|A) = N(A, B) / N(A)", {"italic": True})], "(6)")

    add_p([
        "Serta Lift Ratio untuk menguji signifikansi kekuatan korelasi asosiasi antar-produk, sesuai formula (7):",
    ])

    # Formula 7: Lift
    add_equation([("Lift(A ⇒ B) = Confidence(A ⇒ B) / Support(B) = P(A ∩ B) / (P(A) × P(B))", {"italic": True})], "(7)")

    add_p([
        "Keterangan variabel pada formula (1) sampai (7) didefinisikan sebagai berikut: ",
        ("run", "PI_i", {"italic": True}),
        " adalah indeks popularitas menu ke-i (%); ",
        ("run", "Q_i", {"italic": True}),
        " adalah total kuantitas penjualan menu ke-i; ",
        ("run", "n", {"italic": True}),
        " adalah jumlah total varian menu aktif yang dievaluasi; ",
        ("run", "PI_bench", {"italic": True}),
        " adalah nilai ambang batas popularitas (%); ",
        ("run", "CM_i", {"italic": True}),
        " adalah margin kontribusi satuan menu ke-i (Rp); ",
        ("run", "P_i", {"italic": True}),
        " adalah harga jual per unit menu ke-i (Rp); ",
        ("run", "C_i", {"italic": True}),
        " adalah estimasi harga pokok penjualan / food cost per unit menu ke-i (Rp); ",
        ("run", "CM_avg", {"italic": True}),
        " adalah ambang batas rata-rata tertimbang margin kontribusi (Rp); ",
        ("run", "N(A, B)", {"italic": True}),
        " adalah jumlah transaksi nota yang memuat produk A dan B secara bersamaan; ",
        ("run", "N(A)", {"italic": True}),
        " adalah jumlah transaksi yang memuat produk A; dan ",
        ("run", "N_total", {"italic": True}),
        " adalah total seluruh nota transaksi unik dalam basis data. Nilai Lift Ratio yang lebih besar dari 1,0 membuktikan bahwa asosiasi kedua produk "
        "bersifat saling menguatkan secara signifikan dan bukan terjadi karena kebetulan acak ",
        ('cite', ['kaur_2016'], '[23]'),
        ", ",
        ('cite', ['brin_1997'], '[24]'),
        "."
    ])

    add_p([
        "Hasil perancangan kelima adalah desain antarmuka pengguna dashboard interaktif berbasis web menggunakan framework Streamlit ",
        ('cite', ['streamlit inc._2026'], '[21]'),
        " dan komponen grafik dinamis Plotly ",
        ('cite', ['plotly technologies inc._0'], '[22]'),
        ". Antarmuka dirancang secara modular ke dalam empat halaman utama: Overview, Menu Performance, Market Basket Analysis, dan Data Management."
    ])

    add_p([
        "Halaman Overview berfungsi sebagai pusat pemantauan eksekutif gerai, menampilkan kartu metriks ringkasan 5 KPI utama, grafik tren penjualan harian "
        "dan bulanan, kontribusi kategori produk, serta filter interaktif rentang tanggal. Rancangan antarmuka halaman Overview disajikan pada Gambar 4."
    ])

    # Gambar 4: Overview
    add_figure('thesis_media/image18.png', "Gambar 4.", "Rancangan antarmuka modul Overview dashboard", width_in=4.6)

    add_p([
        "Halaman Menu Performance memvisualisasikan matriks empat kuadran Rekayasa Menu Kasavana-Smith dalam bentuk scatter plot interaktif. Garis batas horizontal "
        "merepresentasikan rata-rata tertimbang margin kontribusi (CM_avg), sedangkan garis batas vertikal merepresentasikan hurdle rate popularitas (PI_bench). "
        "Pengguna dapat mengeksplorasi posisi setiap menu, memfilter kategori produk, dan menginspeksi tabel rincian margin secara terperinci. "
        "Rancangan antarmuka halaman Menu Performance disajikan pada Gambar 5."
    ])

    # Gambar 5: Menu Performance
    add_figure('thesis_media/image19.png', "Gambar 5.", "Rancangan antarmuka modul Menu Performance dashboard", width_in=4.6)

    add_p([
        "Halaman Market Basket Analysis menyajikan hasil penambangan aturan asosiasi keranjang belanja menggunakan visualisasi graf jaringan asosiasi produk "
        "(association network graph) dan tabel aturan terstruktur. Pengguna dapat mengatur batas ambang minimum Support dan Confidence secara dinamis menggunakan "
        "slider interaktif, serta menyaring aturan berdasarkan nilai Lift Ratio tertinggi guna merumuskan paket promosi bundling produk yang preskriptif. "
        "Rancangan antarmuka halaman Market Basket Analysis disajikan pada Gambar 6."
    ])

    # Gambar 6: MBA
    add_figure('thesis_media/image20.png', "Gambar 6.", "Rancangan antarmuka modul Market Basket Analysis dashboard", width_in=4.6)

    add_p([
        "Halaman Data Management menyediakan antarmuka operasional bagi staf gerai untuk mengunggah berkas CSV transaksi harian terbaru dari sistem kasir POS, "
        "memantau riwayat log eksekusi proses ETL otomatis, serta memperbarui nilai estimasi food cost produk secara langsung tanpa menyentuh basis data secara manual. "
        "Rancangan antarmuka halaman Data Management disajikan pada Gambar 7."
    ])

    # Gambar 7: Data Management
    add_figure('thesis_media/image21.png', "Gambar 7.", "Rancangan antarmuka modul Data Management dashboard", width_in=4.6)

    # 4.2 Pembahasan
    add_heading("4.2 Pembahasan", level=2)

    add_p([
        "Hasil perancangan yang diuraikan membuktikan bahwa integrasi model Rekayasa Menu Kasavana-Smith dan Analisis Keranjang Belanja Apriori berbasiskan arsitektur "
        "skema bintang data warehouse berhasil menjawab tujuan penelitian yang ditetapkan, yaitu menyediakan cetak biru sistem Business Intelligence yang komprehensif, "
        "objektif, dan aplikatif untuk gerai F&B skala UMKM. Keterbatasan sistem kasir POS konvensional yang selama ini hanya menghasilkan laporan omzet statis "
        "berhasil diatasi melalui penyediaan empat modul analitik yang saling melengkapi. Dari perspektif manajerial, rancangan modul Overview memberikan kendali "
        "operasional harian melalui visibilitas 5 KPI utama; modul Menu Performance memberikan wawasan diagnostik terhadap profitabilitas dan popularitas "
        "masing-masing item menu; modul Market Basket Analysis menghasilkan rekomendasi preskriptif untuk perancangan paket promosi bundling berbasis data empiris; "
        "dan modul Data Management menjamin kesinambungan pembaruan data secara mandiri oleh staf operasional."
    ])

    add_p([
        "Rasionalisasi terhadap tingginya anomali data transaksi mentah kasir—yaitu 1.650 baris pencatatan manual (15,2%) dan 648 baris disparitas harga satuan—menjelaskan "
        "fenomena riil yang kerap terjadi pada operasional UMKM kuliner. Lonjakan antrean pesanan pada jam-jam sibuk (rush hour) sering kali memaksa kasir "
        "untuk mengetik nama item pesanan secara bebas (open-item) atau memilih tombol pintas cepat guna mempercepat pelayanan konsumen, alih-alih mencari nama produk "
        "resmi pada antarmuka kasir POS. Selain itu, pesanan kustomisasi khusus dari pelanggan (seperti penambahan sirup, pergantian jenis susu, atau tingkat kemanisan) "
        "sering dicatatkan sebagai item manual tambahan tanpa standardisasi harga. Melalui perancangan pipeline ETL berbasis Python dan pustaka pandas ",
        ('cite', ['mckinney_2022'], '[25]'),
        ", anomali tersebut berhasil direkonsiliasi: penggunaan penanda boolean is_manual_name memastikan bahwa perhitungan omzet kotor moneter gerai sebesar "
        "Rp192.212.010 tetap tercatat secara akurat 100%, sementara integritas identifikasi produk master katalog pada model Rekayasa Menu dan Market Basket Analysis "
        "tetap terlindungi dari distorsi data teks bebas."
    ])

    add_p([
        "Perancangan repositori basis data dimensional skema bintang pada PostgreSQL terbukti selaras dengan konsep ilmiah pemodelan data warehouse Ralph Kimball ",
        ('cite', ['kimball_2013'], '[7]'),
        ", ",
        ('cite', ['connolly_2015'], '[26]'),
        ". Pemisahan tabel fakta penjualan transaksi (fact_sales) dengan empat tabel dimensi pendukung (dim_date, dim_time, dim_product, dan dim_payment) "
        "memungkinkan eksekusi kueri agregasi OLAP (Online Analytical Processing) multi-dimensi secara efisien tanpa memerlukan operasi penggabungan tabel (join) "
        "yang kompleks. Penetapan hurdle rate sebesar 70% pada model Kasavana-Smith ",
        ('cite', ['kasavana_1990'], '[5]'),
        " memberikan landasan teoritis yang teruji dalam industri perhotelan dan restoran untuk mencegah bias fluktuasi musiman jangka pendek. Sementara itu, "
        "penerapan ambang batas Lift Ratio lebih besar dari 1,0 pada algoritma Apriori Agrawal dan Srikant ",
        ('cite', ['agrawal_1994'], '[6]'),
        " secara ilmiah menyaring aturan asosiasi yang bersifat semu (spurious association), sehingga kombinasi produk yang direkomendasikan benar-benar "
        "merefleksikan preferensi belanja konsumen yang saling menguatkan secara statistik."
    ])

    add_p([
        "Jika dibandingkan dengan penelitian terdahulu, arsitektur yang dirancang pada penelitian ini menunjukkan sejumlah keunggulan distingtif. "
        "Riset Viano et al. ",
        ('cite', ['viano_2026'], '[8]'),
        " dan Saputra dan Tony ",
        ('cite', ['saputra_2023'], '[13]'),
        " hanya menyajikan visualisasi agregat retrospektif deskriptif tanpa menyediakan instrumen diagnostik portofolio produk. Penelitian Ivancsóné Horváth et al. ",
        ('cite', ['ivancsóné horváth_2022'], '[9]'),
        " menerapkan model Kasavana-Smith secara manual-statis berbasis spreadsheet univariat yang tidak memperhitungkan keterkaitan silang antar-menu dalam "
        "satu keranjang nota. Di sisi lain, riset Purwati dan Karnila ",
        ('cite', ['purwati_2023'], '[10]'),
        " serta Ashari et al. ",
        ('cite', ['ashari_2022'], '[12]'),
        " menerapkan algoritma Apriori secara terisolasi tanpa menghubungkannya dengan metrik margin keuntungan, sehingga berisiko menghasilkan rekomendasi promosi "
        "yang keliru. Perancangan skema bintang pada riset Marselina et al. ",
        ('cite', ['marselina_2023'], '[11]'),
        " berhasil mengonsolidasikan transaksi multi-cabang namun tidak menyertakan algoritma preskriptif portofolio produk, sedangkan arsitektur ETL Malvin ",
        ('cite', ['malvin_2024'], '[14]'),
        " mengasumsikan data masukan kasir yang bersih tanpa mekanisme rekonsiliasi anomali penulisan manual. Perancangan sistem ini berhasil menyatukan keunggulan "
        "seluruh pendekatan tersebut sekaligus mengatasi kelemahannya: hasil klasifikasi kuadran menu digunakan sebagai filter strategis dalam memilih aturan "
        "asosiasi keranjang belanja. Sebagai contoh, produk berkategori Plowhorse (penjualan tinggi namun margin tipis) dapat dipasangkan secara preskriptif "
        "dengan produk berkategori Puzzle (margin tebal namun penjualan rendah) yang memiliki relasi asosiasi kuat (Lift > 1,0) guna meningkatkan laba kotor total "
        "dan mendongkrak Average Order Value (AOV)."
    ])

    add_p([
        "Kontribusi penelitian ini mencakup aspek teoritis dan praktis pada bidang sistem informasi. Secara teoritis, penelitian ini menyumbangkan rancangan "
        "kerangka kerja arsitektur sistem analitik terpadu yang memadukan pemodelan basis data dimensional dengan paradigma analitik ganda (dual-analytics) "
        "rekayasa menu dan asosiasi keranjang belanja untuk data transaksi operasional yang memiliki tingkat anomali tinggi. Pendekatan ini memperluas literatur "
        "sistem pendukung keputusan dengan membuktikan bahwa penambangan data transaksi semi-terstruktur pada sektor ritel mikro dapat diotomatisasi secara "
        "akurat melalui pipeline pra-pemrosesan bertingkat. Secara praktis, rancangan ini menghasilkan cetak biru sistem Business Intelligence mandiri yang "
        "memanfaatkan tumpukan teknologi sumber terbuka (open-source) Python, PostgreSQL, dan Streamlit. Pilihan arsitektur ini memungkinkan gerai UMKM F&B "
        "untuk mengadopsi teknologi analitik setara korporasi besar tanpa harus terbebani oleh biaya lisensi perangkat lunak proprietary yang mahal, sehingga "
        "mempercepat proses transformasi digital dan profesionalisasi manajemen pada sektor usaha mikro dan menengah."
    ])

    add_p([
        "Meskipun menawarkan berbagai keunggulan rancangan, penelitian ini memiliki keterbatasan yang perlu diperhatikan. Ruang lingkup penelitian saat ini berfokus "
        "pada fase perancangan sistem (design blueprint) berdasarkan model Prototyping, sehingga efektivitas implementasi sistem penuh dan evaluasi pengalaman pengguna "
        "secara kuantitatif melalui instrumen UAT menjadi agenda pada tahapan penelitian berikutnya. Selain itu, parameter harga pokok penjualan (food cost) menu "
        "masih mengandalkan estimasi agregat manajerial karena belum terintegrasi secara langsung dengan sistem inventaris bahan baku real-time. "
        "Peluang penelitian lanjutan mencakup: (1) konstruksi dan deployment penuh sistem pada server awan (cloud hosting), (2) integrasi modul pelacakan inventaris "
        "bahan baku secara terotomatisasi, (3) pengembangan algoritma dynamic pricing untuk optimasi harga otomatis pada jam-jam sepi pengunjung, serta (4) penambahan "
        "faktor eksternal seperti data cuaca harian dan kalender hari libur nasional guna memperkaya akurasi pemodelan analitik preskriptif."
    ])

    # ==========================================
    # 5. SIMPULAN
    # ==========================================
    add_heading("5. Simpulan", level=1)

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

    # Add Mendeley CSL Bibliography complex field
    p_bfield = doc.add_paragraph()
    p_bfield.paragraph_format.space_before = Pt(2)
    p_bfield.paragraph_format.space_after = Pt(2)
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

    # 26 IEEE References strictly matching the 26 in-text citations [1] to [26]
    references_data = [
        ("[1]", "Badan Pusat Statistik, \"Statistik Penyediaan Makanan dan Minuman 2023,\" Badan Pusat Statistik Indonesia, Jakarta, Laporan Statistik No. 06100.2408, Nov. 2024."),
        ("[2]", "R. Sharda, D. Delen, and E. Turban, Analytics, Data Science, & Artificial Intelligence: Systems for Decision Support, 11th ed. London, U.K.: Pearson Education, 2024."),
        ("[3]", "S. Few, Information Dashboard Design: The Effective Visual Communication of Data, 1st ed. Sebastopol, CA: O'Reilly Media, 2006."),
        ("[4]", "E. Turban, R. Sharda, and D. Delen, Decision Support and Business Intelligence Systems, 9th ed. Boston, MA: Pearson Education, 2011."),
        ("[5]", "M. L. Kasavana and D. I. Smith, Menu Engineering: A Practical Guide to Menu Analysis, 2nd ed. Lansing, MI: Hospitality Publications, 1990."),
        ("[6]", "R. Agrawal and R. Srikant, \"Fast algorithms for mining association rules,\" in Proc. 20th Int. Conf. Very Large Data Bases (VLDB'94), Santiago, Chile, 1994, pp. 487–499."),
        ("[7]", "R. Kimball and M. Ross, The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling, 3rd ed. Indianapolis, IN: John Wiley & Sons, 2013."),
        ("[8]", "J. Viano, L. V. Yolandha, and A. A. R. Fernandez, \"Menu engineering for restaurant performance analysis with Business Intelligence,\" J. Softw. Eng. Inf. Syst., vol. 1, no. 1, pp. 13–21, Jan. 2026, doi: 10.35889/jseis.v1i1.23."),
        ("[9]", "M. Ivancsóné Horváth, V. Bencsik, and A. Borbély, \"Examining a menu on the basis of the Kasavana-Smith model in a Hungarian restaurant,\" Economica, vol. 13, no. 4, pp. 11–24, Dec. 2022, doi: 10.47282/economica/2022/13/4/12111."),
        ("[10]", "Y. Purwati and S. Karnila, \"Strategi peningkatan penjualan produk menu kopi menggunakan algoritma Apriori,\" J. Inform. dan Rekayasa Perangkat Lunak (JATIKA), vol. 4, no. 1, pp. 88–97, Mar. 2023, doi: 10.33365/jatika.v4i1.2489."),
        ("[11]", "N. Marselina, Y. U. Chandra, D. P. Wardani, and A. C. Nugroho, \"Sales analysis using Apriori algorithm in coffee shops in Indonesia,\" in Proc. 8th Int. Conf. Inf. Technol. Digital Appl. (ICITDA 2023), Yogyakarta, Indonesia, 2023, pp. 1–6, doi: 10.1109/ICITDA60772.2023.10373408."),
        ("[12]", "A. Ashari, I. M. Sukarsa, and N. K. D. Rusjayanthi, \"Implementasi Market Basket Analysis dengan algoritma Apriori untuk rekomendasi bundling produk,\" J. Ilm. Merpati, vol. 10, no. 2, pp. 112–123, Aug. 2022, doi: 10.24843/JIM.2022.v10.i02.p05."),
        ("[13]", "B. Saputra and W. Tony, \"Rancang bangun dashboard penjualan pada gerai kopi berbasis web menggunakan Streamlit,\" J. Sist. Komput. dan Inform. (JSON), vol. 5, no. 2, pp. 245–254, Dec. 2023, doi: 10.30865/json.v5i2.7102."),
        ("[14]", "M. Malvin, \"Perancangan dashboard untuk visualisasi performa penjualan pada industri F&B menggunakan Python dan PostgreSQL,\" J. Tek. Inform. dan Sist. Inform. (JUTISI), vol. 10, no. 1, pp. 312–324, Apr. 2024, doi: 10.28932/jutisi.v10i1.7891."),
        ("[15]", "R. S. Pressman and B. R. Maxim, Software Engineering: A Practitioner's Approach, 9th ed. New York, NY: McGraw-Hill Education, 2020."),
        ("[16]", "I. Maryani, R. T. Prasetio, and N. Hidayat, \"Comparison of the system development life cycle on prototyping and waterfall method on cafe Point of Sales information systems,\" J. Mantik, vol. 6, no. 2, pp. 2012–2020, Aug. 2022."),
        ("[17]", "Information Processing: Documentation Symbols and Conventions for Data, Program and System Flowcharts, Program Network Charts and System Resources Charts, International Standard ISO 5807:1985, International Organization for Standardization, Geneva, Switzerland, 1985."),
        ("[18]", "Python Software Foundation, \"Python 3.12 Documentation: The Python Standard Library,\" Python Software Foundation, Feb. 2026. [Online]. Tersedia: https://docs.python.org/3/."),
        ("[19]", "The pandas Development Team, \"pandas: Powerful Python data analysis toolkit,\" Version 2.2.0, Jan. 2026. [Online]. Tersedia: https://pandas.pydata.org/pandas-docs/stable/."),
        ("[20]", "The PostgreSQL Global Development Group, \"PostgreSQL 16.2 Documentation,\" PostgreSQL Global Development Group, Feb. 2026. [Online]. Tersedia: https://www.postgresql.org/docs/16/."),
        ("[21]", "Streamlit Inc., \"Streamlit documentation: The fastest way to build and share data apps,\" Snowflake Inc., Jan. 2026. [Online]. Tersedia: https://docs.streamlit.io/."),
        ("[22]", "Plotly Technologies Inc., \"Plotly Open Source Graphing Library for Python,\" Plotly, Montreal, Canada, Jan. 2026. [Online]. Tersedia: https://plotly.com/python/."),
        ("[23]", "M. Kaur and S. Kang, \"Market Basket Analysis: Identify the changing trends of market data using association rule mining,\" in Proc. 2016 Int. Conf. Comput. Sustain. Global Dev. (INDIACom), New Delhi, India, 2016, pp. 2356–2361."),
        ("[24]", "S. Brin, R. Motwani, J. D. Ullman, and S. Tsur, \"Dynamic itemset counting and implication rules for market basket data,\" in Proc. 1997 ACM SIGMOD Int. Conf. Manage. Data (SIGMOD'97), Tucson, AZ, 1997, pp. 255–264, doi: 10.1145/253260.253325."),
        ("[25]", "W. McKinney, Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter, 3rd ed. Sebastopol, CA: O'Reilly Media, 2022."),
        ("[26]", "T. M. Connolly and C. E. Begg, Database Systems: A Practical Approach to Design, Implementation, and Management, 6th ed. Boston, MA: Pearson Education, 2015.")
    ]

    for ref_num, ref_text in references_data:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.space_before = Pt(1)
        p_ref.paragraph_format.space_after = Pt(2)
        p_ref.paragraph_format.line_spacing = 1.0
        p_ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.first_line_indent = Pt(-18.0)
        p_ref.paragraph_format.left_indent = Pt(18.0)
        
        r_num = p_ref.add_run(ref_num + " ")
        r_num.font.name = "Arial"
        r_num.font.size = Pt(9.5)
        
        r_t = p_ref.add_run(ref_text)
        r_t.font.name = "Arial"
        r_t.font.size = Pt(9.5)

    output_path = "Paper_JuTISI_Leny_Marshalina.docx"
    doc.save(output_path)
    print(f"Document successfully created and saved to {output_path}!")

    # Copy to OneDrive destination
    dest_onedrive = r"C:\Users\ASUS\OneDrive\Documents\SKRIPSHIT\FINAL SKRIPSI\Paper_JuTISI_Leny_Marshalina.docx"
    try:
        shutil.copyfile(output_path, dest_onedrive)
        print(f"Document successfully copied to OneDrive: {dest_onedrive}!")
    except Exception as e:
        print(f"Notice regarding OneDrive copy: {e}")

if __name__ == "__main__":
    main()
