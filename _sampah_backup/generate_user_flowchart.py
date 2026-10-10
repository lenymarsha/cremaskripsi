import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

def create_user_flowchart():
    # Figure setup
    fig, ax = plt.subplots(figsize=(11, 14.5), dpi=300)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 14.5)
    ax.axis('off')

    line_color = '#1e293b'
    text_color = '#0f172a'
    box_bg = '#ffffff'
    swimlane_border = '#334155'
    grid_color = '#f1f5f9'
    
    # -------------------------------------------------------------
    # 1. SWIMLANES (USER on Left, SISTEM on Right)
    # -------------------------------------------------------------
    y_top = 14.0
    y_bot = 0.5
    lane_w = 4.7
    
    # Subtle background grid (matching draw.io)
    for gx in np.arange(0.8, 10.2, 0.25):
        ax.plot([gx, gx], [y_bot, y_top], color=grid_color, lw=0.6, zorder=0)
    for gy in np.arange(y_bot, y_top, 0.25):
        ax.plot([0.8, 10.2], [gy, gy], color=grid_color, lw=0.6, zorder=0)

    # Outer border of swimlanes
    ax.add_patch(patches.Rectangle((0.8, y_bot), lane_w, y_top - y_bot, fill=False, edgecolor=swimlane_border, lw=1.5, zorder=1))
    ax.add_patch(patches.Rectangle((5.5, y_bot), lane_w, y_top - y_bot, fill=False, edgecolor=swimlane_border, lw=1.5, zorder=1))

    # Header section
    h_box_h = 0.55
    ax.plot([0.8, 5.5], [y_top - h_box_h, y_top - h_box_h], color=swimlane_border, lw=1.5, zorder=2)
    ax.plot([5.5, 10.2], [y_top - h_box_h, y_top - h_box_h], color=swimlane_border, lw=1.5, zorder=2)
    ax.text(3.15, y_top - 0.28, "USER", ha='center', va='center', fontsize=11, fontweight='bold', color=text_color)
    ax.text(7.85, y_top - 0.28, "SISTEM", ha='center', va='center', fontsize=11, fontweight='bold', color=text_color)

    # Center x coordinates
    x_user = 3.15
    x_sistem = 7.85

    # Drawing helper functions
    def draw_terminator(x, y, w, h, text):
        patch = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.02,rounding_size=0.25",
                              facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=8.5, fontweight='bold', color=text_color, zorder=4)

    def draw_rect(x, y, w, h, text):
        patch = patches.Rectangle((x - w/2, y - h/2), w, h, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=8.2, color=text_color, zorder=4, linespacing=1.2)

    def draw_diamond(x, y, w, h, text):
        pts = np.array([[x, y + h/2], [x + w/2, y], [x, y - h/2], [x - w/2, y]])
        patch = patches.Polygon(pts, closed=True, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=8.0, color=text_color, zorder=4, linespacing=1.1)

    def draw_parallelogram(x, y, w, h, text, skew=0.18):
        pts = np.array([[x - w/2 + skew, y + h/2],
                        [x + w/2 + skew, y + h/2],
                        [x + w/2 - skew, y - h/2],
                        [x - w/2 - skew, y - h/2]])
        patch = patches.Polygon(pts, closed=True, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=8.2, color=text_color, zorder=4)

    def draw_arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", lw=1.2, color=line_color, mutation_scale=10), zorder=5)

    def draw_poly_arrow(points):
        for i in range(len(points)-1):
            p1 = points[i]
            p2 = points[i+1]
            if i == len(points) - 2:
                ax.annotate("", xy=p2, xytext=p1,
                            arrowprops=dict(arrowstyle="-|>", lw=1.2, color=line_color, mutation_scale=10), zorder=5)
            else:
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=line_color, lw=1.2, zorder=5)

    # -------------------------------------------------------------
    # 2. NODES SETUP
    # -------------------------------------------------------------
    # Step 1: Mulai & Buka Aplikasi
    y_mulai = 12.8
    draw_terminator(x_user, y_mulai, 1.2, 0.45, "MULAI")

    y_open = 11.8
    draw_rect(x_user, y_open, 2.5, 0.55, "Membuka Aplikasi Dashboard")
    draw_rect(x_sistem, y_open, 2.5, 0.55, "Menampilkan Halaman Overview\nDashboard")

    # Step 2: Melihat Tampilan & Mengatur Filter
    y_view = 10.7
    draw_rect(x_user, y_view, 2.5, 0.55, "Melihat Tampilan Dashboard")

    y_filter = 9.6
    draw_rect(x_user, y_filter, 2.5, 0.55, "Mengatur Filter Data")
    draw_rect(x_sistem, y_filter, 2.5, 0.55, "Merefresh Visualisasi Dashboard")

    # Step 3: Pilihan Menu & Cabang
    y_pilih = 8.3
    draw_diamond(x_user, y_pilih, 1.25, 0.75, "Pilihan\nMenu?")

    y_choices = 7.0
    x_opt_left = 1.6
    x_opt_mid = 3.15
    x_opt_right = 4.6
    draw_rect(x_opt_left, y_choices, 1.35, 0.55, "Menu Performance")
    draw_rect(x_opt_mid, y_choices, 1.45, 0.55, "Market Basket\nAnalysis")
    draw_parallelogram(x_opt_right, y_choices, 1.15, 0.55, "Upload File")

    # Sistem: Validasi & Pesan Error
    x_val = 6.9
    x_err = 8.9
    draw_diamond(x_val, y_choices, 1.15, 0.75, "Validasi\nFile")
    draw_rect(x_err, y_choices, 1.35, 0.55, "Menampilkan\nPesan Error")

    # Sistem: ETL & Update DB
    y_etl = 5.7
    draw_rect(x_val, y_etl, 2.4, 0.55, "Eksekusi Pipeline ETL Otomatis")
    y_db = 4.7
    draw_rect(x_val, y_db, 2.4, 0.55, "Update Database")

    # User: Melihat Evaluasi
    y_eval = 4.7
    draw_rect(x_user, y_eval, 2.5, 0.55, "Melihat Evaluasi Hasil Dashboard\n& Kesimpulan")

    # User: Analisis Lain?
    y_another = 3.4
    draw_diamond(x_user, y_another, 1.25, 0.75, "Analisis\nLain?")

    # End Step
    y_end = 2.0
    draw_rect(x_user, y_end, 2.5, 0.55, "Pengambilan Keputusan Bisnis")
    draw_terminator(x_sistem, y_end, 1.2, 0.45, "SELESAI")

    # -------------------------------------------------------------
    # 3. CONNECTING ARROWS (100% Matching draw.io)
    # -------------------------------------------------------------
    # MULAI -> Membuka Aplikasi Dashboard
    draw_arrow(x_user, y_mulai - 0.23, x_user, y_open + 0.28)

    # Membuka Aplikasi Dashboard -> Menampilkan Halaman Overview Dashboard
    draw_arrow(x_user + 1.25, y_open, x_sistem - 1.25, y_open)

    # Menampilkan Halaman Overview Dashboard -> Melihat Tampilan Dashboard
    # (Leaves bottom of Overview, goes down, turns left into Melihat Tampilan)
    draw_poly_arrow([(x_sistem - 0.5, y_open - 0.28), 
                     (x_sistem - 0.5, y_view), 
                     (x_user + 1.25, y_view)])

    # Melihat Tampilan Dashboard -> Mengatur Filter Data
    draw_arrow(x_user, y_view - 0.28, x_user, y_filter + 0.28)

    # Mengatur Filter Data -> Merefresh Visualisasi Dashboard
    draw_arrow(x_user + 1.25, y_filter, x_sistem - 1.25, y_filter)

    # Merefresh Visualisasi Dashboard -> Pilihan Menu?
    # (Leaves bottom of Merefresh, goes down, turns left across middle, enters top of Pilihan Menu?)
    draw_poly_arrow([(x_sistem - 0.6, y_filter - 0.28), 
                     (x_sistem - 0.6, 8.85), 
                     (x_user, 8.85), 
                     (x_user, y_pilih + 0.38)])

    # Branches from Pilihan Menu?
    # 1. Left branch -> Menu Performance
    draw_poly_arrow([(x_user - 0.625, y_pilih), 
                     (x_opt_left, y_pilih), 
                     (x_opt_left, y_choices + 0.28)])

    # 2. Mid branch -> Market Basket Analysis
    draw_arrow(x_user, y_pilih - 0.375, x_user, y_choices + 0.28)

    # 3. Right branch -> Upload File (enters top-left of Upload File)
    draw_poly_arrow([(x_user + 0.625, y_pilih), 
                     (x_opt_right - 0.2, y_pilih), 
                     (x_opt_right - 0.2, y_choices + 0.28)])

    # Upload File -> Validasi File
    draw_arrow(x_opt_right + 0.58, y_choices, x_val - 0.58, y_choices)

    # Validasi File -> Tidak (Menampilkan Pesan Error)
    draw_arrow(x_val + 0.58, y_choices, x_err - 0.68, y_choices)
    ax.text((x_val + 0.58 + x_err - 0.68) / 2, y_choices + 0.08, "Tidak", ha='center', va='bottom', fontsize=7.5, fontweight='bold')

    # Menampilkan Pesan Error -> Loop back to Upload File (enters top-right of Upload File)
    draw_poly_arrow([(x_err, y_choices + 0.28), 
                     (x_err, 7.8), 
                     (x_opt_right + 0.2, 7.8), 
                     (x_opt_right + 0.2, y_choices + 0.28)])

    # Validasi File -> Ya (Eksekusi Pipeline ETL Otomatis)
    draw_arrow(x_val, y_choices - 0.375, x_val, y_etl + 0.28)
    ax.text(x_val + 0.12, y_choices - 0.55, "Ya", ha='left', va='center', fontsize=7.5, fontweight='bold')

    # Eksekusi Pipeline ETL Otomatis -> Update Database
    draw_arrow(x_val, y_etl - 0.28, x_val, y_db + 0.28)

    # Update Database -> Merefresh Visualisasi Dashboard (Lower right incoming)
    draw_poly_arrow([(x_val + 1.2, y_db), 
                     (9.6, y_db), 
                     (9.6, y_filter - 0.12), 
                     (x_sistem + 1.25, y_filter - 0.12)])

    # Menu Performance -> Melihat Evaluasi Hasil Dashboard & Kesimpulan
    draw_poly_arrow([(x_opt_left, y_choices - 0.28), 
                     (x_opt_left, 5.3), 
                     (x_user - 0.6, 5.3), 
                     (x_user - 0.6, y_eval + 0.28)])

    # Market Basket Analysis -> Melihat Evaluasi Hasil Dashboard & Kesimpulan
    draw_arrow(x_user, y_choices - 0.28, x_user, y_eval + 0.28)

    # Melihat Evaluasi Hasil Dashboard & Kesimpulan -> Analisis Lain?
    draw_arrow(x_user, y_eval - 0.28, x_user, y_another + 0.375)

    # Analisis Lain? -> Ya -> Merefresh Visualisasi Dashboard (Upper right incoming)
    draw_poly_arrow([(x_user + 0.625, y_another), 
                     (9.9, y_another), 
                     (9.9, y_filter + 0.12), 
                     (x_sistem + 1.25, y_filter + 0.12)])
    ax.text(x_user + 0.75, y_another + 0.08, "Ya", ha='left', va='bottom', fontsize=7.5, fontweight='bold')

    # Analisis Lain? -> Tidak -> Pengambilan Keputusan Bisnis
    draw_arrow(x_user, y_another - 0.375, x_user, y_end + 0.28)
    ax.text(x_user - 0.1, y_another - 0.55, "Tidak", ha='right', va='center', fontsize=7.5, fontweight='bold')

    # Pengambilan Keputusan Bisnis -> SELESAI
    draw_arrow(x_user + 1.25, y_end, x_sistem - 0.6, y_end)

    plt.tight_layout()
    plt.savefig('c:/SKRIPSI/crema/user_flowchart.png', dpi=300, bbox_inches='tight')
    plt.close()
    print('Generated user_flowchart.png successfully!')

if __name__ == '__main__':
    create_user_flowchart()
