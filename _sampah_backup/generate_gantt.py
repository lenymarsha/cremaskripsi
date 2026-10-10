import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set figure size and DPI for ultra-crisp output
fig, ax = plt.subplots(figsize=(22, 11), dpi=300)

months = ["Juli", "Agustus", "September", "Oktober", "November", "Desember"]
n_weeks_per_month = 4
total_weeks = len(months) * n_weeks_per_month  # 24 columns

tasks = [
    # (type, no, task_name, start_col, end_col) # cols 0 to 23
    ("header", "1", "Communication", None, None),
    ("task", "1.1", "Wawancara awal & perizinan mitra Crema Coffee Gandaria", 2, 3),           # Juli M3-M4
    ("task", "1.2", "Observasi alur pencatatan kasir POS YouTap & identifikasi masalah data", 4, 5), # Agust M1-M2
    ("task", "1.3", "Wawancara profil mitra & penetapan kebutuhan 5 KPI operasional", 8, 9),    # Sept M1-M2
    
    ("header", "2", "Quick Plan", None, None),
    ("task", "2.1", "Pembatasan ruang lingkup data (Agustus 2025–2026) & tumpukan teknologi", 9, 9), # Sept M2
    ("task", "2.2", "Perencanaan arsitektur modul sistem dan alokasi waktu implementasi", 9, 10),     # Sept M2-M3
    
    ("header", "3", "Modeling Quick Design", None, None),
    ("task", "3.1", "Pemodelan alur proses sistem (system flowchart)", 10, 10),                 # Sept M3
    ("task", "3.2", "Perancangan skema dimensional (Star Schema: 1 fakta, 4 dimensi)", 10, 11),# Sept M3-M4
    ("task", "3.3", "Perancangan tata letak antarmuka dashboard web multi-page", 11, 11),      # Sept M4
    
    ("header", "4", "Construction of Prototype", None, None),
    ("task", "4.1", "Pembuatan skema tabel data warehouse di PostgreSQL", 12, 13),             # Okt M1-M2
    ("task", "4.2", "Pembangunan pipeline ETL (ekstraksi, pembersihan data, & estimasi HPP)", 13, 14), # Okt M2-M3
    ("task", "4.3", "Pengkodean formula Menu Engineering Matrix dan algoritma Apriori", 14, 15),# Okt M3-M4
    ("task", "4.4", "Perakitan antarmuka dashboard Streamlit & visualisasi Plotly", 14, 15),    # Okt M3-M4
    ("task", "4.5", "Migrasi penuh data historis transaksi 1 tahun ke data warehouse", 15, 15), # Okt M4
    
    ("header", "5", "Deployment, Delivery & Feedback", None, None),
    ("task", "5.1", "Demonstrasi prototipe kepada pemilik Crema Coffee Gandaria", 16, 16),      # Nov M1
    ("task", "5.2", "Pengumpulan umpan balik operasional & perbaikan iteratif sistem", 16, 17), # Nov M1-M2
    ("task", "5.3", "Pengujian fungsionalitas sistem menggunakan metode Black Box Testing", 17, 18), # Nov M2-M3
    ("task", "5.4", "Penyusunan dokumentasi teknis dan laporan akhir skripsi", 18, 19),         # Nov M3-M4
]

num_rows = len(tasks)
row_height = 0.95
col_no_width = 1.3
col_task_width = 13.0
week_col_width = 0.85
table_width = col_no_width + col_task_width + (total_weeks * week_col_width)
total_height = (num_rows + 2.4) * row_height

ax.set_xlim(0, table_width)
ax.set_ylim(0, total_height)
ax.axis("off")

COLOR_BAR = "#00D2EE"      # Satu warna cyan seragam untuk semua bar
COLOR_HEADER_BG = "#E2E8F0" # Neutral light slate
COLOR_BORDER = "#334155"    # Dark slate border
COLOR_TEXT = "#0F172A"

y_top = total_height
y_h1 = y_top - row_height * 1.1
y_h2 = y_h1 - row_height * 0.9

# 1. No header
ax.add_patch(patches.Rectangle((0, y_h2), col_no_width, y_top - y_h2, fill=True, facecolor="#1E3A8A", edgecolor=COLOR_BORDER, lw=1.2))
ax.text(col_no_width / 2, (y_top + y_h2) / 2, "No", ha="center", va="center", fontsize=11, fontweight="bold", color="#FFFFFF")

# 2. Tahapan Kegiatan header
ax.add_patch(patches.Rectangle((col_no_width, y_h2), col_task_width, y_top - y_h2, fill=True, facecolor="#1E3A8A", edgecolor=COLOR_BORDER, lw=1.2))
ax.text(col_no_width + col_task_width / 2, (y_top + y_h2) / 2, "Tahapan & Kegiatan Pengembangan", ha="center", va="center", fontsize=11, fontweight="bold", color="#FFFFFF")

# 3. "Waktu Pelaksanaan (Tahun 2026)" top header
start_x_weeks = col_no_width + col_task_width
weeks_width = total_weeks * week_col_width
ax.add_patch(patches.Rectangle((start_x_weeks, y_h1 + row_height * 0.4), weeks_width, row_height * 0.7, fill=True, facecolor="#1E3A8A", edgecolor=COLOR_BORDER, lw=1.2))
ax.text(start_x_weeks + weeks_width / 2, y_h1 + row_height * 0.75, "Waktu Pelaksanaan (Tahun 2026)", ha="center", va="center", fontsize=11, fontweight="bold", color="#FFFFFF")

# 4. Month headers
for m_idx, month in enumerate(months):
    m_x = start_x_weeks + m_idx * (4 * week_col_width)
    m_w = 4 * week_col_width
    ax.add_patch(patches.Rectangle((m_x, y_h2 + row_height * 0.45), m_w, row_height * 0.65, fill=True, facecolor="#E2E8F0", edgecolor=COLOR_BORDER, lw=1.0))
    ax.text(m_x + m_w / 2, y_h2 + row_height * 0.77, month, ha="center", va="center", fontsize=10, fontweight="bold", color=COLOR_TEXT)
    
    for w in range(4):
        w_x = m_x + w * week_col_width
        ax.add_patch(patches.Rectangle((w_x, y_h2), week_col_width, row_height * 0.45, fill=True, facecolor="#F8FAFC", edgecolor=COLOR_BORDER, lw=0.8))
        ax.text(w_x + week_col_width / 2, y_h2 + row_height * 0.22, f"M{w+1}", ha="center", va="center", fontsize=8.5, color="#334155")

current_y = y_h2

for item in tasks:
    item_type, no_str, title, start_w, end_w = item
    current_y -= row_height
    
    if item_type == "header":
        ax.add_patch(patches.Rectangle((0, current_y), col_no_width, row_height, fill=True, facecolor=COLOR_HEADER_BG, edgecolor=COLOR_BORDER, lw=1.0))
        ax.text(col_no_width / 2, current_y + row_height / 2, no_str, ha="center", va="center", fontsize=10.5, fontweight="bold", color=COLOR_TEXT)
        
        ax.add_patch(patches.Rectangle((col_no_width, current_y), col_task_width, row_height, fill=True, facecolor=COLOR_HEADER_BG, edgecolor=COLOR_BORDER, lw=1.0))
        ax.text(col_no_width + 0.35, current_y + row_height / 2, title, ha="left", va="center", fontsize=10.5, fontweight="bold", color=COLOR_TEXT)
        
        for w in range(total_weeks):
            w_x = start_x_weeks + w * week_col_width
            ax.add_patch(patches.Rectangle((w_x, current_y), week_col_width, row_height, fill=True, facecolor=COLOR_HEADER_BG, edgecolor=COLOR_BORDER, lw=0.6))
    else:
        ax.add_patch(patches.Rectangle((0, current_y), col_no_width, row_height, fill=True, facecolor="#FFFFFF", edgecolor=COLOR_BORDER, lw=0.8))
        ax.text(col_no_width / 2, current_y + row_height / 2, no_str, ha="center", va="center", fontsize=9.5, color=COLOR_TEXT)
        
        ax.add_patch(patches.Rectangle((col_no_width, current_y), col_task_width, row_height, fill=True, facecolor="#FFFFFF", edgecolor=COLOR_BORDER, lw=0.8))
        ax.text(col_no_width + 0.35, current_y + row_height / 2, title, ha="left", va="center", fontsize=9.2, color=COLOR_TEXT)
        
        for w in range(total_weeks):
            w_x = start_x_weeks + w * week_col_width
            ax.add_patch(patches.Rectangle((w_x, current_y), week_col_width, row_height, fill=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", lw=0.5))
            
        if start_w is not None and end_w is not None:
            bar_x = start_x_weeks + start_w * week_col_width
            bar_w = (end_w - start_w + 1) * week_col_width
            bar_margin_y = 0.16 * row_height
            ax.add_patch(patches.Rectangle((bar_x, current_y + bar_margin_y), bar_w, row_height - 2 * bar_margin_y,
                                           fill=True, facecolor=COLOR_BAR, edgecolor="#0284C7", lw=1.0, zorder=3))

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
output_img = "c:/SKRIPSI/crema/gantt_chart_prototype_clean.png"
plt.savefig(output_img, bbox_inches="tight", dpi=300)
print("SUCCESS: Clean Gantt image saved to", output_img)
