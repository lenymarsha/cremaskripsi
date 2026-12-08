"""
core
====
Paket modul inti untuk analitik bisnis, visualisasi, dan pemformatan:
- menu_engineering.py : Klasifikasi 4 kuadran Kasavana & Smith
- basket_analysis.py  : Penambangan aturan asosiasi Apriori
- filters.py          : Filter dinamis tanggal, kategori, dan metode pembayaran
- excel_export.py     : Pembangkitan dokumen laporan Excel multi-sheet
- metrics.py          : Pemformatan nominal, desimal, dan persentase
- chart.py            : Visualisasi grafik Plotly & SVG
- format.py           : Utilitas pemformatan teks & mata uang
- tema.py             : Pengaturan tema terang & gelap
- aset.py             : Konstanta ikon & visual
- ui.py               : Komponen antarmuka Clean BI
- styles.py           : Konfigurasi token desain dan CSS
- database.py         : Kueri analitik dan agregasi PostgreSQL
"""

from .menu_engineering import calculate_item_movement, calculate_menu_engineering_matrix
from .basket_analysis import mine_association_rules, merge_menu_variants
from .filters import render_filter_bar, reset_filters_to_default, init_filter_state
from .excel_export import generate_three_sheet_excel, generate_transaction_excel
from .metrics import (
    format_rupiah, format_rupiah_compact, format_integer, format_decimal,
    format_date_id, format_title_case
)
from .ui import (
    inject_custom_css, render_sidebar_content, render_executive_header,
    render_kpi_hero, get_theme_mode, is_dark_mode
)


