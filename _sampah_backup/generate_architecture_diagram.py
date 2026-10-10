import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Ellipse, Arc, Rectangle
import numpy as np
import os
import shutil

def draw_diagram():
    fig, ax = plt.subplots(figsize=(16, 8.8), dpi=300)
    ax.set_xlim(0, 16.5)
    ax.set_ylim(0, 8.8)
    ax.set_aspect('equal')
    ax.axis('off')
    
    border_color = '#111111'
    fill_box = '#ffffff'
    cyl_fill = '#f8fafc'
    text_color = '#000000'
    
    # -------------------------------------------------------------
    # Helper: Draw Database Cylinder
    # -------------------------------------------------------------
    def draw_cylinder(cx, cy, w, h, label, font_size=8.2, is_fact=False):
        eh = h * 0.38
        rect = Rectangle((cx - w/2, cy - h/2), w, h, 
                         facecolor='#e2e8f0' if is_fact else cyl_fill, 
                         edgecolor=border_color, lw=1.1, zorder=2)
        ax.add_patch(rect)
        top = Ellipse((cx, cy + h/2), w, eh, 
                      facecolor='#cbd5e1' if is_fact else '#f1f5f9', 
                      edgecolor=border_color, lw=1.1, zorder=4)
        ax.add_patch(top)
        bot = Arc((cx, cy - h/2), w, eh, angle=0, theta1=180, theta2=360, 
                  color=border_color, lw=1.1, zorder=3)
        ax.add_patch(bot)
        font_weight = 'bold' if is_fact else 'normal'
        ax.text(cx, cy - h*0.06, label, ha='center', va='center', 
                fontsize=font_size, fontweight=font_weight, color=text_color, zorder=5)

    # -------------------------------------------------------------
    # 1. KOTAK DATA SOURCE (x: 0.4 s/d 3.3)
    # -------------------------------------------------------------
    box_ds = Rectangle((0.4, 1.8), 2.9, 5.8, facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_ds)
    ax.plot([0.4, 3.3], [7.0, 7.0], color=border_color, lw=1.0)
    ax.text(1.85, 7.25, "Data Source", ha='center', va='center', fontsize=11.5, fontweight='bold')
    
    draw_cylinder(1.15, 6.15, 1.1, 0.72, "Data\nProduk")
    draw_cylinder(2.55, 6.15, 1.1, 0.72, "Data\nWaktu")
    draw_cylinder(1.15, 4.65, 1.1, 0.72, "Data\nPembayaran")
    draw_cylinder(2.55, 4.65, 1.1, 0.72, "Data\nKategori")
    draw_cylinder(1.85, 2.9, 1.8, 0.85, "Data Transaksi\nPenjualan")

    # -------------------------------------------------------------
    # PANAH 1: ETL (x: 3.3 s/d 4.9)
    # -------------------------------------------------------------
    ax.annotate("", xy=(4.9, 4.7), xytext=(3.3, 4.7),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_color, mutation_scale=12))
    ax.text(4.1, 4.95, "Extract, Transform,\nLoad (ETL)", ha='center', va='bottom', 
            fontsize=7.5, fontweight='bold', linespacing=1.1)

    # -------------------------------------------------------------
    # 2. KOTAK DATA MODELLING (x: 4.9 s/d 7.8)
    # -------------------------------------------------------------
    box_dm = Rectangle((4.9, 1.8), 2.9, 5.8, facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_dm)
    ax.plot([4.9, 7.8], [7.0, 7.0], color=border_color, lw=1.0)
    ax.text(6.35, 7.25, "Data Modelling", ha='center', va='center', fontsize=11.5, fontweight='bold')
    
    draw_cylinder(5.65, 6.15, 1.1, 0.72, "dim_product")
    draw_cylinder(7.05, 6.15, 1.1, 0.72, "dim_date")
    draw_cylinder(5.65, 4.65, 1.1, 0.72, "dim_payment")
    draw_cylinder(7.05, 4.65, 1.1, 0.72, "dim_time")
    draw_cylinder(6.35, 2.9, 1.95, 0.85, "fact_sales_\ntransaction_item", is_fact=True)

    # -------------------------------------------------------------
    # CABANG PANAH KE BPM & METODE ANALYTICS
    # -------------------------------------------------------------
    ax.plot([7.8, 8.2, 8.2], [5.5, 5.5, 6.2], color=border_color, lw=1.2)
    ax.annotate("", xy=(8.45, 6.2), xytext=(8.2, 6.2),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))
    
    ax.plot([7.8, 8.2, 8.2], [3.9, 3.9, 3.2], color=border_color, lw=1.2)
    ax.annotate("", xy=(8.45, 3.2), xytext=(8.2, 3.2),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))

    # -------------------------------------------------------------
    # 3. KOTAK BPM (x: 8.45 s/d 10.15)
    # -------------------------------------------------------------
    box_bpm = Rectangle((8.45, 5.0), 1.7, 2.3, facecolor=fill_box, edgecolor=border_color, lw=1.2)
    ax.add_patch(box_bpm)
    ax.plot([8.45, 10.15], [6.85, 6.85], color=border_color, lw=0.9)
    ax.text(9.3, 7.05, "BPM", ha='center', va='center', fontsize=10.5, fontweight='bold')
    
    card_kpi = FancyBboxPatch((8.65, 5.25), 1.3, 1.35, boxstyle="round,pad=0.04", 
                              facecolor='#f8fafc', edgecolor=border_color, lw=1.0)
    ax.add_patch(card_kpi)
    ax.text(9.3, 6.18, "KPI", ha='center', va='center', fontsize=10.5, fontweight='bold')
    ax.text(9.3, 5.68, "• Omset\n• Transaksi\n• AOV\n• Margin", ha='center', va='center', 
            fontsize=7.4, color='#334155', linespacing=1.25)

    # -------------------------------------------------------------
    # 4. KOTAK METODE ANALYTICS (x: 8.45 s/d 10.15)
    # -------------------------------------------------------------
    box_ma = Rectangle((8.45, 2.05), 1.7, 2.3, facecolor=fill_box, edgecolor=border_color, lw=1.2)
    ax.add_patch(box_ma)
    ax.plot([8.45, 10.15], [3.9, 3.9], color=border_color, lw=0.9)
    ax.text(9.3, 4.08, "Metode Analytics", ha='center', va='center', fontsize=9.2, fontweight='bold')
    
    card_ma = FancyBboxPatch((8.6, 2.25), 1.4, 1.4, boxstyle="round,pad=0.04", 
                             facecolor='#f8fafc', edgecolor=border_color, lw=1.0)
    ax.add_patch(card_ma)
    ax.text(9.3, 2.95, "Menu Engineering\nMatrix\n&\nMarket Basket\nAnalysis (Apriori)", 
            ha='center', va='center', fontsize=6.8, fontweight='bold', color='#0f172a', linespacing=1.2)

    # -------------------------------------------------------------
    # PANAH KE DATA VISUALIZATION (x: 10.15 s/d 10.65)
    # -------------------------------------------------------------
    ax.plot([10.15, 10.4, 10.4], [6.15, 6.15, 5.1], color=border_color, lw=1.2)
    ax.annotate("", xy=(10.65, 5.1), xytext=(10.4, 5.1),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))
    
    ax.plot([10.15, 10.4, 10.4], [3.2, 3.2, 4.3], color=border_color, lw=1.2)
    ax.annotate("", xy=(10.65, 4.3), xytext=(10.4, 4.3),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))

    # -------------------------------------------------------------
    # 5. KOTAK DATA VISUALIZATION (x: 10.65 s/d 14.65)
    # -------------------------------------------------------------
    box_dv = Rectangle((10.65, 1.8), 3.9, 5.8, facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_dv)
    ax.plot([10.65, 14.55], [7.0, 7.0], color=border_color, lw=1.0)
    ax.text(12.6, 7.25, "Data Visualization", ha='center', va='center', fontsize=11.5, fontweight='bold')
    
    dash_box = Rectangle((10.85, 2.05), 3.5, 4.7, facecolor="#0f172a", edgecolor="#334155", lw=1.1)
    ax.add_patch(dash_box)
    
    ax.add_patch(Rectangle((10.85, 6.35), 3.5, 0.4, facecolor="#1e293b", edgecolor='none'))
    ax.text(11.0, 6.55, "Dashboard", fontsize=8.8, color="#f8fafc", fontweight='bold', va='center')
    ax.text(13.05, 6.55, "CREMA COFFEE BI", fontsize=6.8, color="#94a3b8", va='center')

    vals = [("Rp 152.8 Jt", "REVENUE"), ("4,821", "TRX"), ("31.7K", "AOV")]
    for idx, (val, label) in enumerate(vals):
        kx = 11.0 + idx * 1.08
        ax.add_patch(FancyBboxPatch((kx, 5.65), 0.98, 0.55, boxstyle="round,pad=0.02", 
                                    facecolor="#1e293b", edgecolor="#475569", lw=0.7))
        ax.text(kx + 0.49, 5.98, val, ha='center', va='center', fontsize=6.8, color="#38bdf8", fontweight='bold')
        ax.text(kx + 0.49, 5.78, label, ha='center', va='center', fontsize=4.8, color="#94a3b8")

    # Mini Chart 1: Revenue Line Chart
    ax.add_patch(FancyBboxPatch((11.0, 4.0), 1.55, 1.5, boxstyle="round,pad=0.02", facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(11.1, 5.32, "Revenue Trend", fontsize=5.5, color="#f1f5f9", fontweight='bold')
    xs = np.linspace(11.15, 12.4, 8)
    ys = [4.2, 4.3, 4.25, 4.5, 4.45, 4.75, 4.8, 5.1]
    ax.plot(xs, ys, color="#38bdf8", lw=1.4)
    ax.plot(xs, ys, "o", color="#38bdf8", markersize=2.5)

    # Mini Chart 2: Menu Engineering Matrix
    ax.add_patch(FancyBboxPatch((12.7, 4.0), 1.5, 1.5, boxstyle="round,pad=0.02", facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(12.8, 5.32, "Menu Matrix", fontsize=5.5, color="#f1f5f9", fontweight='bold')
    ax.plot([13.45, 13.45], [4.15, 5.15], color="#475569", lw=0.6, ls="--")
    ax.plot([12.8, 14.1], [4.65, 4.65], color="#475569", lw=0.6, ls="--")
    dots_x = [13.75, 13.9, 13.15, 13.25, 13.8, 13.1]
    dots_y = [4.9, 5.05, 4.95, 4.8, 4.35, 4.4]
    dots_c = ["#4ade80", "#4ade80", "#facc15", "#facc15", "#60a5fa", "#f87171"]
    ax.scatter(dots_x, dots_y, s=12, color=dots_c, zorder=5)

    # Mini Chart 3: Peak Hour Bars
    ax.add_patch(FancyBboxPatch((11.0, 2.25), 1.55, 1.6, boxstyle="round,pad=0.02", facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(11.1, 3.65, "Peak Hours", fontsize=5.5, color="#f1f5f9", fontweight='bold')
    bar_xs = np.linspace(11.15, 12.4, 6)
    bar_hs = [0.3, 0.45, 0.85, 1.1, 0.65, 0.35]
    for bx, bh in zip(bar_xs, bar_hs):
        ax.bar(bx, bh, width=0.13, bottom=2.4, color="#f59e0b" if bh > 0.8 else "#64748b", align='center')

    # Mini Chart 4: Payment Distribution
    ax.add_patch(FancyBboxPatch((12.7, 2.25), 1.5, 1.6, boxstyle="round,pad=0.02", facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(12.8, 3.65, "Payment Methods", fontsize=5.5, color="#f1f5f9", fontweight='bold')
    donut_c = Ellipse((13.45, 2.95), 0.8, 0.8, facecolor="#06b6d4", edgecolor="#1e293b", lw=1)
    ax.add_patch(donut_c)
    donut_in = Ellipse((13.45, 2.95), 0.42, 0.42, facecolor="#1e293b", edgecolor='none')
    ax.add_patch(donut_in)
    ax.text(13.45, 2.95, "QRIS\n68%", ha='center', va='center', fontsize=4.8, color="#f8fafc", fontweight='bold')

    # -------------------------------------------------------------
    # 6. USER (x: 15.1 s/d 16.0)
    # -------------------------------------------------------------
    ax.annotate("", xy=(15.1, 4.7), xytext=(14.55, 4.7),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_color, mutation_scale=12))
    
    head = Ellipse((15.45, 5.15), 0.3, 0.38, facecolor='#ffffff', edgecolor=border_color, lw=1.3)
    ax.add_patch(head)
    ax.plot([15.45, 15.45], [4.96, 4.35], color=border_color, lw=1.3)
    ax.plot([15.15, 15.75], [4.68, 4.68], color=border_color, lw=1.3)
    ax.plot([15.45, 15.2], [4.35, 3.85], color=border_color, lw=1.3)
    ax.plot([15.45, 15.7], [4.35, 3.85], color=border_color, lw=1.3)
    ax.text(15.45, 3.55, "User", ha='center', va='center', fontsize=10.5, fontweight='bold')

    # -------------------------------------------------------------
    # CAPTION BAWAH (Format Skripsi)
    # -------------------------------------------------------------
    ax.text(8.35, 1.05, "Gambar 13. Architecture Dashboard", ha='center', va='center', 
            fontsize=13, fontweight='bold')
    ax.text(8.35, 0.72, "Sumber: Dokumentasi pribadi", ha='center', va='center', 
            fontsize=10.5, fontstyle='italic')

    output_path1 = "c:/SKRIPSI/crema/architecture_dashboard.png"
    output_path2 = "C:/Users/ASUS/.gemini/antigravity/brain/b978b1ea-218d-424e-bb58-b052342aecf3/architecture_dashboard.png"
    
    plt.savefig(output_path1, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.savefig(output_path2, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.close()
    print("Regenerated cleanly!")

if __name__ == "__main__":
    draw_diagram()


if __name__ == "__main__":
    draw_diagram()
