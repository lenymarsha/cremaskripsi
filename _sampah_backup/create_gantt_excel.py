import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Create workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Gantt Chart Skripsi"
ws.views.sheetView[0].showGridLines = True

# Fonts
font_title = Font(name="Calibri", size=13, bold=True, color="0F172A")
font_subtitle = Font(name="Calibri", size=10, italic=True, color="475569")
font_header_main = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
font_month = Font(name="Calibri", size=10, bold=True, color="0F172A")
font_week = Font(name="Calibri", size=8.5, bold=True, color="334155")
font_phase = Font(name="Calibri", size=10, bold=True, color="0F172A")
font_task = Font(name="Calibri", size=9.5, color="1E293B")
font_task_no = Font(name="Calibri", size=9.5, color="334155", bold=True)

# Fills (ONE UNIFORM COLOR FOR ALL BARS)
fill_navy = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")     # Dark Navy Header
fill_month = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")    # Light Slate Month
fill_week = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")     # Week Header
fill_phase_bg = PatternFill(start_color="CBD5E1", end_color="CBD5E1", fill_type="solid") # Category Phase
fill_bar = PatternFill(start_color="00D2EE", end_color="00D2EE", fill_type="solid")      # Cyan (SATU WARNA SERAGAM)

# Borders
thin_line = Side(border_style="thin", color="CBD5E1")
dark_line = Side(border_style="thin", color="64748B")
border_cell = Border(left=thin_line, right=thin_line, top=thin_line, bottom=thin_line)
border_header = Border(left=dark_line, right=dark_line, top=dark_line, bottom=dark_line)

# Title Area
ws.merge_cells("A1:Z1")
ws["A1"] = "JADWAL RENCANA WAKTU PENGEMBANGAN SISTEM (METODE PROTOTYPE)"
ws["A1"].font = font_title
ws["A1"].alignment = Alignment(horizontal="left", vertical="center")

ws.merge_cells("A2:Z2")
ws["A2"] = "Sistem: Business Intelligence Dashboard Crema Coffee Gandaria"
ws["A2"].font = font_subtitle
ws["A2"].alignment = Alignment(horizontal="left", vertical="center")

# Headers (Rows 4, 5, 6)
ws.merge_cells("A4:A6")
ws["A4"] = "No"
ws["A4"].font = font_header_main
ws["A4"].fill = fill_navy
ws["A4"].alignment = Alignment(horizontal="center", vertical="center")

ws.merge_cells("B4:B6")
ws["B4"] = "Tahapan & Kegiatan Pengembangan"
ws["B4"].font = font_header_main
ws["B4"].fill = fill_navy
ws["B4"].alignment = Alignment(horizontal="center", vertical="center")

ws.merge_cells("C4:Z4")
ws["C4"] = "Waktu Pelaksanaan (Tahun 2026)"
ws["C4"].font = font_header_main
ws["C4"].fill = fill_navy
ws["C4"].alignment = Alignment(horizontal="center", vertical="center")

for r in range(4, 7):
    ws.cell(row=r, column=1).border = border_header
    ws.cell(row=r, column=2).border = border_header
for c in range(3, 27):
    ws.cell(row=4, column=c).border = border_header

months = ["Juli", "Agustus", "September", "Oktober", "November", "Desember"]
col_cursor = 3
for m in months:
    start_c = col_cursor
    end_c = col_cursor + 3
    ws.merge_cells(start_row=5, start_column=start_c, end_row=5, end_column=end_c)
    cell_m = ws.cell(row=5, column=start_c, value=m)
    cell_m.font = font_month
    cell_m.fill = fill_month
    cell_m.alignment = Alignment(horizontal="center", vertical="center")
    
    for c in range(start_c, end_c + 1):
        ws.cell(row=5, column=c).border = border_header
        w_num = (c - start_c) + 1
        cell_w = ws.cell(row=6, column=c, value=f"M{w_num}")
        cell_w.font = font_week
        cell_w.fill = fill_week
        cell_w.alignment = Alignment(horizontal="center", vertical="center")
        cell_w.border = border_header
        
    col_cursor += 4

# Weeks mapping:
# 1..4: Juli (M1..M4)
# 5..8: Agustus (M1..M4)
# 9..12: September (M1..M4)
# 13..16: Oktober (M1..M4)
# 17..20: November (M1..M4)
# 21..24: Desember (M1..M4)

tasks = [
    # (type, no, task_name, start_week, end_week)
    ("phase", "1", "Communication", None, None),
    ("task", "1.1", "Wawancara awal & perizinan mitra Crema Coffee Gandaria", 3, 4),           # Juli M3-M4
    ("task", "1.2", "Observasi alur pencatatan kasir POS YouTap & identifikasi masalah data", 5, 6), # Agust M1-M2
    ("task", "1.3", "Wawancara profil mitra & penetapan kebutuhan 5 KPI operasional", 9, 10),    # Sept M1-M2
    
    ("phase", "2", "Quick Plan", None, None),
    ("task", "2.1", "Pembatasan ruang lingkup data (Agustus 2025–2026) & tumpukan teknologi", 10, 10), # Sept M2
    ("task", "2.2", "Perencanaan arsitektur modul sistem dan alokasi waktu implementasi", 10, 11),     # Sept M2-M3
    
    ("phase", "3", "Modeling Quick Design", None, None),
    ("task", "3.1", "Pemodelan alur proses sistem (system flowchart)", 11, 11),                 # Sept M3
    ("task", "3.2", "Perancangan skema dimensional (Star Schema: 1 fakta, 4 dimensi)", 11, 12),# Sept M3-M4
    ("task", "3.3", "Perancangan tata letak antarmuka dashboard web multi-page", 12, 12),      # Sept M4
    
    ("phase", "4", "Construction of Prototype", None, None),
    ("task", "4.1", "Pembuatan skema tabel data warehouse di PostgreSQL", 13, 14),             # Okt M1-M2
    ("task", "4.2", "Pembangunan pipeline ETL (ekstraksi, pembersihan data, & estimasi HPP)", 14, 15), # Okt M2-M3
    ("task", "4.3", "Pengkodean formula Menu Engineering Matrix dan algoritma Apriori", 15, 16),# Okt M3-M4
    ("task", "4.4", "Perakitan antarmuka dashboard Streamlit & visualisasi Plotly", 15, 16),    # Okt M3-M4
    ("task", "4.5", "Migrasi penuh data historis transaksi 1 tahun ke data warehouse", 16, 16), # Okt M4
    
    ("phase", "5", "Deployment, Delivery & Feedback", None, None),
    ("task", "5.1", "Demonstrasi prototipe kepada pemilik Crema Coffee Gandaria", 17, 17),      # Nov M1
    ("task", "5.2", "Pengumpulan umpan balik operasional & perbaikan iteratif sistem", 17, 18), # Nov M1-M2
    ("task", "5.3", "Pengujian fungsionalitas sistem menggunakan metode Black Box Testing", 18, 19), # Nov M2-M3
    ("task", "5.4", "Penyusunan dokumentasi teknis dan laporan akhir skripsi", 19, 20),         # Nov M3-M4
]

curr_row = 7

for item in tasks:
    item_type, no_val, name_val, start_w, end_w = item
    
    if item_type == "phase":
        cell_no = ws.cell(row=curr_row, column=1, value=no_val)
        cell_no.font = font_phase
        cell_no.alignment = Alignment(horizontal="center", vertical="center")
        cell_no.fill = fill_phase_bg
        cell_no.border = border_header
        
        cell_name = ws.cell(row=curr_row, column=2, value=name_val)
        cell_name.font = font_phase
        cell_name.alignment = Alignment(horizontal="left", vertical="center")
        cell_name.fill = fill_phase_bg
        cell_name.border = border_header
        
        for c in range(3, 27):
            cell_w = ws.cell(row=curr_row, column=c)
            cell_w.fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
            cell_w.border = border_header
            
        ws.row_dimensions[curr_row].height = 23
        
    else:
        cell_no = ws.cell(row=curr_row, column=1, value=no_val)
        cell_no.font = font_task_no
        cell_no.alignment = Alignment(horizontal="center", vertical="center")
        cell_no.border = border_cell
        
        cell_name = ws.cell(row=curr_row, column=2, value=f"  {name_val}")
        cell_name.font = font_task
        cell_name.alignment = Alignment(horizontal="left", vertical="center")
        cell_name.border = border_cell
        
        for w_idx in range(1, 25):
            c_idx = w_idx + 2
            cell_grid = ws.cell(row=curr_row, column=c_idx)
            cell_grid.border = border_cell
            
            # Draw uniform single cyan bar
            if start_w is not None and end_w is not None and start_w <= w_idx <= end_w:
                cell_grid.fill = fill_bar
                
        ws.row_dimensions[curr_row].height = 19.5
        
    curr_row += 1

# Column Widths
ws.column_dimensions["A"].width = 6.5
ws.column_dimensions["B"].width = 66.0
for c in range(3, 27):
    ws.column_dimensions[get_column_letter(c)].width = 4.8

# Row Heights
ws.row_dimensions[1].height = 24
ws.row_dimensions[2].height = 18
ws.row_dimensions[3].height = 8
ws.row_dimensions[4].height = 20
ws.row_dimensions[5].height = 18
ws.row_dimensions[6].height = 18

# Freeze Panes at C7
ws.freeze_panes = "C7"

output_path = "c:/SKRIPSI/crema/Gantt_Chart_Skripsi_Crema_Clean.xlsx"
wb.save(output_path)
print("SUCCESS: Gantt chart Excel saved to", output_path)
