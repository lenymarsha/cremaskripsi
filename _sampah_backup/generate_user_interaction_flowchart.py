import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

def create_user_interaction_flowchart():
    # Setup canvas (single column flow for User Interaction)
    fig, ax = plt.subplots(figsize=(10, 13.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 13.5)
    ax.axis('off')

    line_color = '#1e293b'
    text_color = '#0f172a'
    box_bg = '#ffffff'
    grid_color = '#f8fafc'
    accent_border = '#334155'

    # Background frame & subtle grid
    ax.add_patch(patches.Rectangle((0.5, 0.4), 9.0, 12.7, fill=False, edgecolor='#cbd5e1', lw=1.2, zorder=1))
    for gx in np.arange(0.5, 9.5, 0.5):
        ax.plot([gx, gx], [0.4, 13.1], color=grid_color, lw=0.5, zorder=0)
    for gy in np.arange(0.4, 13.1, 0.5):
        ax.plot([0.5, 9.5], [gy, gy], color=grid_color, lw=0.5, zorder=0)

    # Title header inside the box
    ax.text(5.0, 12.8, "FLOWCHART ALUR INTERAKSI PENGGUNA (USER FLOWCHART)", 
            ha='center', va='center', fontsize=10.5, fontweight='bold', color=text_color)
    ax.plot([1.0, 9.0], [12.55, 12.55], color='#94a3b8', lw=1.0, zorder=1)

    # Drawing helper functions
    def draw_terminator(x, y, w, h, text):
        patch = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.02,rounding_size=0.25",
                              facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=8.5, fontweight='bold', color=text_color, zorder=4)

    def draw_rect(x, y, w, h, text, is_bold=False):
        patch = patches.Rectangle((x - w/2, y - h/2), w, h, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        fw = 'bold' if is_bold else 'normal'
        ax.text(x, y, text, ha='center', va='center', fontsize=8.0, fontweight=fw, color=text_color, zorder=4, linespacing=1.2)

    def draw_diamond(x, y, w, h, text):
        pts = np.array([[x, y + h/2], [x + w/2, y], [x, y - h/2], [x - w/2, y]])
        patch = patches.Polygon(pts, closed=True, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=7.8, color=text_color, zorder=4, linespacing=1.1)

    def draw_io(x, y, w, h, text, skew=0.15):
        pts = np.array([[x - w/2 + skew, y + h/2],
                        [x + w/2 + skew, y + h/2],
                        [x + w/2 - skew, y - h/2],
                        [x - w/2 - skew, y - h/2]])
        patch = patches.Polygon(pts, closed=True, facecolor=box_bg, edgecolor=line_color, lw=1.2, zorder=3)
        ax.add_patch(patch)
        ax.text(x, y, text, ha='center', va='center', fontsize=7.8, color=text_color, zorder=4, linespacing=1.2)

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
    # NODES
    # -------------------------------------------------------------
    xc = 5.0  # Center x

    # 1. Mulai
    y_mulai = 12.0
    draw_terminator(xc, y_mulai, 1.4, 0.45, "MULAI")

    # 2. Buka Aplikasi
    y_open = 11.0
    draw_rect(xc, y_open, 3.8, 0.55, "Membuka Aplikasi Dashboard Streamlit\n(Melalui Web Browser)")

    # 3. Melihat Overview & 5 KPI
    y_view_kpi = 9.9
    draw_rect(xc, y_view_kpi, 4.2, 0.65, "Melihat Halaman Overview\n(Total Revenue, Orders, AOV, Basket Size, Items Sold)")

    # 4. Atur Filter Global
    y_filter = 8.8
    draw_rect(xc, y_filter, 4.0, 0.55, "Mengatur Panel Filter Global pada Sidebar\n(Rentang Tanggal, Kategori Menu, Pembayaran)")

    # 5. Pilihan Halaman / Modul Analisis
    y_pilih = 7.6
    draw_diamond(xc, y_pilih, 1.6, 0.85, "Pilih Modul\nNavigasi?")

    # 6. Empat Modul Halaman
    y_pages = 6.2
    x_p1 = 1.65
    x_p2 = 3.85
    x_p3 = 6.15
    x_p4 = 8.35
    w_p = 1.85
    h_p = 0.75

    draw_rect(x_p1, y_pages, w_p, h_p, "Halaman\nSales Performance\n(Tren & Pola Waktu)")
    draw_rect(x_p2, y_pages, w_p, h_p, "Halaman\nMenu Performance\n(Matriks 4 Kuadran)")
    draw_rect(x_p3, y_pages, w_p, h_p, "Halaman\nMarket Basket\n(Aturan Bundling)")
    draw_io(x_p4, y_pages, w_p, h_p, "Halaman Raw Data\n& Unduh Laporan\n(Export CSV)")

    # 7. Evaluasi Hasil Analisis
    y_eval = 4.8
    draw_rect(xc, y_eval, 4.4, 0.60, "Mengevaluasi Hasil Analisis & Visualisasi Data\n(Menelaah Tren, Kuadran Menu, dan Aturan Asosiasi)")

    # 8. Analisis Modul Lain?
    y_another = 3.6
    draw_diamond(xc, y_another, 1.5, 0.80, "Analisis Modul\nLain?")

    # 9. Pengambilan Keputusan Bisnis
    y_decide = 2.4
    draw_rect(xc, y_decide, 4.2, 0.65, "Pengambilan Keputusan Bisnis Pemilik Usaha\n(Strategi Harga, Bundling Menu, & Operasional)")

    # 10. Selesai
    y_selesai = 1.3
    draw_terminator(xc, y_selesai, 1.4, 0.45, "SELESAI")

    # -------------------------------------------------------------
    # CONNECTING ARROWS
    # -------------------------------------------------------------
    # 1 -> 2
    draw_arrow(xc, y_mulai - 0.23, xc, y_open + 0.28)

    # 2 -> 3
    draw_arrow(xc, y_open - 0.28, xc, y_view_kpi + 0.33)

    # 3 -> 4
    draw_arrow(xc, y_view_kpi - 0.33, xc, y_filter + 0.28)

    # 4 -> 5
    draw_arrow(xc, y_filter - 0.28, xc, y_pilih + 0.43)

    # 5 -> 4 Modul (Branching)
    # Page 1 (Sales)
    draw_poly_arrow([(xc - 0.8, y_pilih), (x_p1, y_pilih), (x_p1, y_pages + h_p/2)])
    # Page 2 (Menu)
    draw_poly_arrow([(xc - 0.4, y_pilih - 0.2), (x_p2, y_pilih - 0.2), (x_p2, y_pages + h_p/2)])
    # Page 3 (MBA)
    draw_poly_arrow([(xc + 0.4, y_pilih - 0.2), (x_p3, y_pilih - 0.2), (x_p3, y_pages + h_p/2)])
    # Page 4 (Raw Data / Export)
    draw_poly_arrow([(xc + 0.8, y_pilih), (x_p4, y_pilih), (x_p4, y_pages + h_p/2)])

    # 4 Modul -> Evaluasi (Convergence)
    y_conv = 5.4
    draw_poly_arrow([(x_p1, y_pages - h_p/2), (x_p1, y_conv), (xc - 1.2, y_conv), (xc - 1.2, y_eval + 0.30)])
    draw_poly_arrow([(x_p2, y_pages - h_p/2), (x_p2, y_conv + 0.1), (xc - 0.4, y_conv + 0.1), (xc - 0.4, y_eval + 0.30)])
    draw_poly_arrow([(x_p3, y_pages - h_p/2), (x_p3, y_conv + 0.1), (xc + 0.4, y_conv + 0.1), (xc + 0.4, y_eval + 0.30)])
    draw_poly_arrow([(x_p4, y_pages - h_p/2), (x_p4, y_conv), (xc + 1.2, y_conv), (xc + 1.2, y_eval + 0.30)])

    # Evaluasi -> Analisis Modul Lain?
    draw_arrow(xc, y_eval - 0.30, xc, y_another + 0.40)

    # Analisis Modul Lain? -> Ya (Loop back to Atur Filter / Pilih Modul)
    draw_poly_arrow([(xc + 0.75, y_another), 
                     (9.2, y_another), 
                     (9.2, y_filter), 
                     (xc + 2.0, y_filter)])
    ax.text(xc + 0.9, y_another + 0.08, "Ya", ha='left', va='bottom', fontsize=7.5, fontweight='bold')

    # Analisis Modul Lain? -> Tidak (Pengambilan Keputusan Bisnis)
    draw_arrow(xc, y_another - 0.40, xc, y_decide + 0.33)
    ax.text(xc - 0.15, y_another - 0.60, "Tidak", ha='right', va='center', fontsize=7.5, fontweight='bold')

    # Pengambilan Keputusan Bisnis -> Selesai
    draw_arrow(xc, y_decide - 0.33, xc, y_selesai + 0.23)

    plt.tight_layout()
    plt.savefig('c:/SKRIPSI/crema/user_interaction_flowchart.png', dpi=300, bbox_inches='tight')
    plt.close()
    print('Generated user_interaction_flowchart.png successfully!')

if __name__ == '__main__':
    create_user_interaction_flowchart()
