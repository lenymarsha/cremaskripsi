import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Polygon
import os

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'

def create_flowchart(output_path='c:/SKRIPSI/crema/flowchart_pengumpulan_data_dan_prototyping.png'):
    fig, ax = plt.subplots(figsize=(13.0, 10.5), dpi=300)
    ax.set_xlim(0, 13.0)
    ax.set_ylim(0, 10.5)
    ax.set_aspect('equal')
    ax.axis('off')

    color_border = '#1e293b'
    color_bg_box = '#ffffff'
    color_bg_term = '#f8fafc'
    color_bg_dec = '#f8fafc'
    color_arrow = '#0f172a'
    text_color = '#0f172a'
    sub_color = '#475569'

    c1_x = 2.1
    c2_x = 6.5
    c3_x = 10.8

    box_w = 3.3
    box_h = 0.95
    term_w = 2.2
    term_h = 0.72
    dec_w = 2.8
    dec_h = 1.25

    ax.text(c1_x, 9.8, 'Tahap Awal:\nPengumpulan Data', ha='center', va='center',
            fontsize=11, fontweight='bold', color=text_color, linespacing=1.2)
    ax.text(c2_x, 9.8, 'Pengembangan Perangkat Lunak\nMenggunakan Metode Prototyping', ha='center', va='center',
            fontsize=11, fontweight='bold', color=text_color, linespacing=1.2)
    ax.text(c3_x, 9.8, 'Pengujian &\nPenyelesaian Sistem', ha='center', va='center',
            fontsize=11, fontweight='bold', color=text_color, linespacing=1.2)

    def draw_process_box(cx, cy, w, h, main_text, sub_text=''):
        patch = FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                               boxstyle='round,pad=0.03,rounding_size=0.08',
                               facecolor=color_bg_box, edgecolor=color_border, lw=1.3, zorder=3)
        ax.add_patch(patch)
        if sub_text:
            ax.text(cx, cy + 0.14, main_text, ha='center', va='center',
                    fontsize=8.8, fontweight='bold', color=text_color, zorder=4)
            ax.text(cx, cy - 0.18, sub_text, ha='center', va='center',
                    fontsize=7.0, fontstyle='italic', color=sub_color, zorder=4)
        else:
            ax.text(cx, cy, main_text, ha='center', va='center',
                    fontsize=8.8, fontweight='bold', color=text_color, zorder=4, linespacing=1.2)

    def draw_terminator(cx, cy, w, h, text):
        patch = FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                               boxstyle='round,pad=0.05,rounding_size=0.36',
                               facecolor=color_bg_term, edgecolor=color_border, lw=1.4, zorder=3)
        ax.add_patch(patch)
        ax.text(cx, cy, text, ha='center', va='center',
                fontsize=9.5, fontweight='bold', color=text_color, zorder=4)

    def draw_decision(cx, cy, w, h, main_text, sub_text=''):
        pts = [[cx, cy + h/2], [cx + w/2, cy], [cx, cy - h/2], [cx - w/2, cy]]
        poly = Polygon(pts, closed=True, facecolor=color_bg_dec, edgecolor=color_border, lw=1.3, zorder=3)
        ax.add_patch(poly)
        if sub_text:
            ax.text(cx, cy + 0.12, main_text, ha='center', va='center',
                    fontsize=8.2, fontweight='bold', color=text_color, zorder=4)
            ax.text(cx, cy - 0.18, sub_text, ha='center', va='center',
                    fontsize=6.8, fontstyle='italic', color=sub_color, zorder=4)
        else:
            ax.text(cx, cy, main_text, ha='center', va='center',
                    fontsize=8.2, fontweight='bold', color=text_color, zorder=4, linespacing=1.15)

    def draw_arrow(x1, y1, x2, y2, zorder=2):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='-|>', color=color_arrow, lw=1.3,
                                    mutation_scale=12), zorder=zorder)

    def draw_line(x1, y1, x2, y2, zorder=2):
        ax.plot([x1, x2], [y1, y2], color=color_arrow, lw=1.3, zorder=zorder)

    y_mulai = 8.7
    y_obs   = 7.1
    y_peng  = 5.5

    draw_terminator(c1_x, y_mulai, term_w, term_h, 'Mulai')
    draw_arrow(c1_x, y_mulai - term_h/2, c1_x, y_obs + box_h/2)

    draw_process_box(c1_x, y_obs, box_w, box_h, 'Observasi dan Wawancara', '(Pemilik Crema Coffee & Barista)')
    draw_arrow(c1_x, y_obs - box_h/2, c1_x, y_peng + box_h/2)

    draw_process_box(c1_x, y_peng, box_w, box_h, 'Pengumpulan Data', '(Ekspor Transaksi POS YouTap .xlsx)')

    y_comm = 8.3
    y_plan = 6.6
    y_mod  = 4.9
    y_cons = 3.2

    mid_1_2 = (c1_x + c2_x) / 2
    draw_line(c1_x + box_w/2, y_peng, mid_1_2, y_peng)
    draw_line(mid_1_2, y_peng, mid_1_2, y_comm)
    draw_arrow(mid_1_2, y_comm, c2_x - box_w/2, y_comm)

    draw_process_box(c2_x, y_comm, box_w, box_h, 'Communication', '(Identifikasi Kebutuhan & KPI)')
    draw_arrow(c2_x, y_comm - box_h/2, c2_x, y_plan + box_h/2)

    draw_process_box(c2_x, y_plan, box_w, box_h, 'Quick Plan', '(Rencana ETL Python & Dashboard)')
    draw_arrow(c2_x, y_plan - box_h/2, c2_x, y_mod + box_h/2)

    draw_process_box(c2_x, y_mod, box_w, box_h, 'Modelling Quick Plan', '(Perancangan Star Schema & Mockup UI)')
    draw_arrow(c2_x, y_mod - box_h/2, c2_x, y_cons + box_h/2)

    draw_process_box(c2_x, y_cons, box_w, box_h, 'Construction of Prototype', '(Coding Pipeline ETL & Streamlit)')

    y_dec1 = 7.1
    y_dep  = 5.0
    y_dec2 = 3.0
    y_end  = 1.3

    mid_2_3 = (c2_x + c3_x) / 2
    draw_line(c2_x + box_w/2, y_cons, mid_2_3, y_cons)
    draw_line(mid_2_3, y_cons, mid_2_3, y_dec1)
    draw_arrow(mid_2_3, y_dec1, c3_x - dec_w/2, y_dec1)

    draw_decision(c3_x, y_dec1, dec_w, dec_h, 'Mockup / Prototipe\nDiterima?', '')

    y_loop_plan = 7.5
    draw_line(c3_x, y_dec1 + dec_h/2, c3_x, y_loop_plan)
    draw_line(c3_x, y_loop_plan, c2_x, y_loop_plan)
    draw_arrow(c2_x, y_loop_plan, c2_x, y_plan + box_h/2)
    ax.text(c3_x + 0.15, y_dec1 + dec_h/2 + 0.22, 'Tidak', fontsize=8.5, fontweight='bold', color='#b91c1c')

    draw_arrow(c3_x, y_dec1 - dec_h/2, c3_x, y_dep + box_h/2)
    ax.text(c3_x + 0.15, y_dec1 - dec_h/2 - 0.35, 'Ya', fontsize=8.5, fontweight='bold', color='#15803d')

    draw_process_box(c3_x, y_dep, box_w, box_h, 'Deployment Delivery\n& Feedback', '(Uji Coba Pengguna Langsung)')
    draw_arrow(c3_x, y_dep - box_h/2, c3_x, y_dec2 + dec_h/2)

    draw_decision(c3_x, y_dec2, dec_w, dec_h, 'Evaluasi Sistem\n(Black Box & UAT)?', '')

    y_loop_cons = 2.05
    draw_line(c3_x - dec_w/2, y_dec2, mid_2_3, y_dec2)
    draw_line(mid_2_3, y_dec2, mid_2_3, y_loop_cons)
    draw_line(mid_2_3, y_loop_cons, c2_x, y_loop_cons)
    draw_arrow(c2_x, y_loop_cons, c2_x, y_cons - box_h/2)
    ax.text(c3_x - dec_w/2 - 0.45, y_dec2 + 0.15, 'Tidak', fontsize=8.5, fontweight='bold', color='#b91c1c')

    draw_arrow(c3_x, y_dec2 - dec_h/2, c3_x, y_end + term_h/2)
    ax.text(c3_x + 0.15, y_dec2 - dec_h/2 - 0.35, 'Ya', fontsize=8.5, fontweight='bold', color='#15803d')

    draw_terminator(c3_x, y_end, term_w, term_h, 'Selesai')

    ax.text(6.5, 0.48, 'Gambar 3.X Flowchart Pengumpulan Data dan Pengembangan Sistem (Metode Prototyping)',
            ha='center', va='center', fontsize=10.5, fontweight='bold', color=text_color)
    ax.text(6.5, 0.18, 'Studi Kasus: Crema Coffee Gandaria | Framework: Python Streamlit & PostgreSQL',
            ha='center', va='center', fontsize=8.5, fontstyle='italic', color=sub_color)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print('FLOWCHART CREATED SUCCESSFULLY AT:', output_path)

create_flowchart()
