import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

def create_detailed_etl_flowchart():
    # Setup canvas (Vertical 4-block layout matching user draw.io)
    fig, ax = plt.subplots(figsize=(9.5, 17.5), dpi=300)
    ax.set_xlim(0, 9.5)
    ax.set_ylim(0, 17.5)
    ax.axis('off')

    line_color = '#1e293b'
    text_color = '#0f172a'
    box_bg = '#ffffff'
    frame_border = '#334155'
    grid_color = '#f8fafc'

    # Background subtle grid
    for gx in np.arange(0.5, 9.0, 0.5):
        ax.plot([gx, gx], [0.3, 17.2], color=grid_color, lw=0.5, zorder=0)
    for gy in np.arange(0.3, 17.2, 0.5):
        ax.plot([0.5, 9.0], [gy, gy], color=grid_color, lw=0.5, zorder=0)

    xc = 4.75  # Horizontal center

    # Helper functions
    def draw_group_frame(y_top, h, title):
        w = 8.5
        x = 0.5
        ax.add_patch(patches.Rectangle((x, y_top - h), w, h, fill=False, edgecolor=frame_border, lw=1.3, zorder=1))
        ax.text(x + 0.3, y_top - 0.32, title, fontsize=10, fontweight='bold', color=text_color, zorder=2)

    def draw_terminator(x, y, w, h, text):
        patch = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.02,rounding_size=0.25",
                              facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=8.5, fontweight='bold', color=text_color, zorder=4)

    def draw_rect(x, y, w, h, title, subtitle=None):
        patch = patches.Rectangle((x - w/2, y - h/2), w, h, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        if subtitle:
            ax.text(x, y + 0.12, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color=text_color, zorder=4)
            ax.text(x, y - 0.14, subtitle, ha='center', va='center', fontsize=7.2, color='#475569', zorder=4)
        else:
            ax.text(x, y, title, ha='center', va='center', fontsize=8.2, color=text_color, zorder=4, linespacing=1.2)

    def draw_parallelogram(x, y, w, h, text, skew=0.2):
        pts = np.array([[x - w/2 + skew, y + h/2],
                        [x + w/2 + skew, y + h/2],
                        [x + w/2 - skew, y - h/2],
                        [x - w/2 - skew, y - h/2]])
        patch = patches.Polygon(pts, closed=True, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=8.2, color=text_color, zorder=4)

    def draw_cylinder(x, y, w, h, title, subtitle=None):
        # Cylindrical database representation
        r = patches.Rectangle((x - w/2, y - h/2 + 0.12), w, h - 0.24, facecolor=box_bg, edgecolor='none', zorder=2)
        ax.add_patch(r)
        # bottom ellipse arc
        e_bot = patches.Arc((x, y - h/2 + 0.12), w, 0.24, theta1=180, theta2=360, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(e_bot)
        # side lines
        ax.plot([x - w/2, x - w/2], [y - h/2 + 0.12, y + h/2 - 0.12], color=line_color, lw=1.2, zorder=3)
        ax.plot([x + w/2, x + w/2], [y - h/2 + 0.12, y + h/2 - 0.12], color=line_color, lw=1.2, zorder=3)
        # top full ellipse
        e_top = patches.Ellipse((x, y + h/2 - 0.12), w, 0.24, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(e_top)
        # texts
        if subtitle:
            ax.text(x, y + 0.08, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color=text_color, zorder=4)
            ax.text(x, y - 0.16, subtitle, ha='center', va='center', fontsize=7.2, color='#475569', zorder=4)
        else:
            ax.text(x, y, title, ha='center', va='center', fontsize=8.2, fontweight='bold', color=text_color, zorder=4)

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
    # 1. BLOK EKSTRAKSI
    # -------------------------------------------------------------
    draw_group_frame(17.2, 3.8, "EKSTRAKSI")
    
    y_mulai = 16.5
    draw_terminator(xc, y_mulai, 1.4, 0.45, "MULAI")

    y_input = 15.4
    draw_parallelogram(xc, y_input, 3.4, 0.55, "Input File Transaksi")

    y_raw = 14.25
    draw_cylinder(xc, y_raw, 3.8, 0.75, "Staging Raw Area", "Penyimpanan data tanpa logika bisnis")

    draw_arrow(xc, y_mulai - 0.23, xc, y_input + 0.28)
    draw_arrow(xc, y_input - 0.28, xc, y_raw + 0.38)

    # -------------------------------------------------------------
    # 2. BLOK TRANSFORMASI
    # -------------------------------------------------------------
    draw_group_frame(13.2, 5.0, "TRANSFORMASI")

    y_clean = 12.35
    draw_rect(xc, y_clean, 3.6, 0.55, "Data Cleansing & Deduplication")

    y_std = 11.25
    draw_rect(xc, y_std, 3.8, 0.65, "Standarization, Derivation,\nCalculate Estimation")

    y_clean_area = 10.15
    draw_cylinder(xc, y_clean_area, 3.8, 0.75, "Staging Clean Area", "Penyimpanan data bersih hasil transformasi")

    y_struct = 9.05
    draw_rect(xc, y_struct, 3.6, 0.65, "Structuring ke Skema Bintang", "Pemisahan tabel dimensi dan fakta")

    draw_arrow(xc, y_raw - 0.38, xc, y_clean + 0.28)
    draw_arrow(xc, y_clean - 0.28, xc, y_std + 0.33)
    draw_arrow(xc, y_std - 0.33, xc, y_clean_area + 0.38)
    draw_arrow(xc, y_clean_area - 0.38, xc, y_struct + 0.33)

    # -------------------------------------------------------------
    # 3. BLOK LOAD
    # -------------------------------------------------------------
    draw_group_frame(8.0, 3.8, "LOAD")

    y_load_dim = 7.15
    draw_rect(xc, y_load_dim, 3.6, 0.60, "Pemuatan Tabel Dimensi\n(Dimensi Load)")

    y_load_fact = 6.05
    draw_rect(xc, y_load_fact, 3.6, 0.60, "Pemuatan Tabel Fakta\n(Fact Table Load)")

    y_dw = 4.95
    draw_cylinder(xc, y_dw, 3.8, 0.75, "Data Warehouse", "Central Star Schema")

    draw_arrow(xc, y_struct - 0.33, xc, y_load_dim + 0.30)
    draw_arrow(xc, y_load_dim - 0.30, xc, y_load_fact + 0.30)
    draw_arrow(xc, y_load_fact - 0.30, xc, y_dw + 0.38)

    # -------------------------------------------------------------
    # 4. BLOK ANALISIS
    # -------------------------------------------------------------
    draw_group_frame(4.0, 3.6, "ANALISIS")

    y_filter_riil = 3.35
    draw_rect(xc, y_filter_riil, 3.8, 0.60, "Penyaringan Data Riil Menu Analisis", "Mengecualikan input manual")

    y_calc = 2.30
    x_mem = 2.7
    x_mba = 6.8
    w_calc = 2.8
    h_calc = 0.65
    draw_rect(x_mem, y_calc, w_calc, h_calc, "Perhitungan Menu\nEngineering")
    draw_rect(x_mba, y_calc, w_calc, h_calc, "Perhitungan Market\nBasket Analysis")

    y_dash = 1.30
    draw_rect(xc, y_dash, 3.6, 0.55, "Pemuatan ke Dashboard")

    y_selesai = 0.45
    draw_terminator(xc, y_selesai, 1.4, 0.45, "SELESAI")

    draw_arrow(xc, y_dw - 0.38, xc, y_filter_riil + 0.30)
    
    # Branching from Penyaringan to MEM & MBA
    draw_poly_arrow([(xc, y_filter_riil - 0.30), (xc, 2.85), (x_mem, 2.85), (x_mem, y_calc + h_calc/2)])
    draw_poly_arrow([(xc, y_filter_riil - 0.30), (xc, 2.85), (x_mba, 2.85), (x_mba, y_calc + h_calc/2)])

    # Convergence from MEM & MBA to Dashboard
    draw_poly_arrow([(x_mem, y_calc - h_calc/2), (x_mem, 1.75), (xc, 1.75), (xc, y_dash + 0.28)])
    draw_poly_arrow([(x_mba, y_calc - h_calc/2), (x_mba, 1.75), (xc, 1.75), (xc, y_dash + 0.28)])

    # Dashboard to Selesai
    draw_arrow(xc, y_dash - 0.28, xc, y_selesai + 0.23)

    plt.tight_layout()
    plt.savefig('c:/SKRIPSI/crema/detailed_etl_flowchart.png', dpi=300, bbox_inches='tight')
    plt.close()
    print('Generated detailed_etl_flowchart.png successfully!')

if __name__ == '__main__':
    create_detailed_etl_flowchart()
