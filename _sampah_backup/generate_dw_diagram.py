import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, Arc
import numpy as np

def draw_dw_architecture():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Palette matching the reference image (vibrant blue, clean orange, white background)
    blue_primary = "#0256ea"
    blue_light = "#e8f0fe"
    orange_title = "#f97316"
    orange_app = "#f97316"
    border_blue = "#0256ea"
    text_dark = "#0f172a"
    
    # -------------------------------------------------------------
    # JUDUL ATAS (Orange Title matching reference)
    # -------------------------------------------------------------
    ax.text(8.0, 8.35, "Data Warehouse Architecture", ha='center', va='center', 
            fontsize=22, fontweight='bold', color=orange_title, fontname='sans-serif')
    ax.text(8.0, 7.95, "Studi Kasus: Crema Coffee Gandaria", ha='center', va='center', 
            fontsize=12, fontstyle='italic', color='#64748b')

    # Helper: draw 3D cylinder
    def draw_cyl(cx, cy, w, h, label="", sublabel="", is_main_dwh=False):
        eh = h * (0.22 if is_main_dwh else 0.35)
        # Body
        body = Rectangle((cx - w/2, cy - h/2), w, h, 
                         facecolor='#ffffff', edgecolor=border_blue, lw=1.8 if is_main_dwh else 1.4, zorder=2)
        ax.add_patch(body)
        # Top
        top = Ellipse((cx, cy + h/2), w, eh, 
                      facecolor='#ffffff', edgecolor=border_blue, lw=1.8 if is_main_dwh else 1.4, zorder=4)
        ax.add_patch(top)
        # Bottom
        bot = Arc((cx, cy - h/2), w, eh, angle=0, theta1=180, theta2=360, 
                  color=border_blue, lw=1.8 if is_main_dwh else 1.4, zorder=3)
        ax.add_patch(bot)
        
        # Rings for transaction db style (if small cylinder)
        if not is_main_dwh:
            ring = Arc((cx, cy + h*0.1), w, eh, angle=0, theta1=180, theta2=360, 
                       color=border_blue, lw=1.1, zorder=3)
            ax.add_patch(ring)
            
        if label:
            ax.text(cx, cy + (0.15 if sublabel else 0), label, ha='center', va='center', 
                    fontsize=10.5 if is_main_dwh else 7.8, fontweight='bold', color=text_dark, zorder=5)
        if sublabel:
            ax.text(cx, cy - 0.22, sublabel, ha='center', va='center', 
                    fontsize=8.5 if is_main_dwh else 6.5, color='#475569', zorder=5)

    # -------------------------------------------------------------
    # 1. OPERATIONAL SYSTEMS (Kiri: Blue Pill)
    # -------------------------------------------------------------
    op_box = FancyBboxPatch((0.8, 3.2), 1.25, 3.6, boxstyle="round,pad=0.2,rounding_size=0.35", 
                            facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(op_box)
    ax.text(1.425, 5.2, "Operational\nSystems", ha='center', va='center', 
            fontsize=10.5, fontweight='bold', color='#ffffff', linespacing=1.2, zorder=4)
    ax.text(1.425, 4.3, "(Sistem Kasir\nPOS YouTap)", ha='center', va='center', 
            fontsize=7.2, color='#e0e7ff', linespacing=1.1, zorder=4)

    # -------------------------------------------------------------
    # 2. TRANSACTION DATABASES (2 Cylinders)
    # -------------------------------------------------------------
    draw_cyl(3.3, 6.2, 1.0, 1.1)
    ax.text(3.3, 5.35, "Transaction Database\n(Data Transaksi Penjualan)", ha='center', va='center', 
            fontsize=6.8, fontweight='bold', color=text_dark)
    
    draw_cyl(3.3, 4.0, 1.0, 1.1)
    ax.text(3.3, 3.15, "Transaction Database\n(Data Produk & Pembayaran)", ha='center', va='center', 
            fontsize=6.8, fontweight='bold', color=text_dark)

    # Panah dari Operational ke 2 Transaction DB
    ax.plot([2.25, 2.6, 2.6], [5.0, 5.0, 6.2], color=border_blue, lw=1.3)
    ax.annotate("", xy=(2.8, 6.2), xytext=(2.6, 6.2), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))
    
    ax.plot([2.25, 2.6, 2.6], [5.0, 5.0, 4.0], color=border_blue, lw=1.3)
    ax.annotate("", xy=(2.8, 4.0), xytext=(2.6, 4.0), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    # -------------------------------------------------------------
    # 3. EXTERNAL DATA (Bawah)
    # -------------------------------------------------------------
    draw_cyl(3.3, 1.6, 1.0, 1.0)
    ax.text(1.6, 1.6, "External Data", ha='center', va='center', fontsize=8.5, fontweight='bold', color=text_dark)
    ax.text(1.6, 1.3, "(Atribut Menu & Olahraga)", ha='center', va='center', fontsize=6.8, color='#64748b')
    ax.annotate("", xy=(2.8, 1.6), xytext=(2.2, 1.6), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    # -------------------------------------------------------------
    # 4. ETL TOOLS (Vertical Blue Pill)
    # -------------------------------------------------------------
    etl_box = FancyBboxPatch((4.7, 3.4), 0.75, 3.1, boxstyle="round,pad=0.15,rounding_size=0.3", 
                             facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(etl_box)
    ax.text(5.075, 5.1, "ETL\ntools", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#ffffff', zorder=4)
    ax.text(5.075, 4.4, "(Python\nPipeline)", ha='center', va='center', fontsize=6.8, color='#e0e7ff', zorder=4)
    
    ax.text(5.075, 6.9, "Cleaning &\nTransformation", ha='center', va='center', 
            fontsize=8.5, fontweight='bold', color=text_dark, linespacing=1.1)

    # Panah dari DB ke ETL
    ax.plot([3.8, 4.25, 4.25], [6.2, 6.2, 5.3], color=border_blue, lw=1.3)
    ax.annotate("", xy=(4.55, 5.3), xytext=(4.25, 5.3), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    ax.plot([3.8, 4.25, 4.25], [4.0, 4.0, 4.5], color=border_blue, lw=1.3)
    ax.annotate("", xy=(4.55, 4.5), xytext=(4.25, 4.5), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    ax.plot([3.8, 5.075, 5.075], [1.6, 1.6, 3.1], color=border_blue, lw=1.3)
    ax.annotate("", xy=(5.075, 3.25), xytext=(5.075, 3.1), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    # -------------------------------------------------------------
    # 5. DATA WAREHOUSE DATABASE (Central Big Cylinder)
    # -------------------------------------------------------------
    draw_cyl(7.5, 4.8, 2.3, 3.4, label="Data Warehouse\nDatabase", sublabel="(PostgreSQL -\nStar Schema)", is_main_dwh=True)

    # Panah dari ETL ke DWH
    ax.annotate("", xy=(6.35, 5.3), xytext=(5.6, 5.3), arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=12))
    ax.annotate("", xy=(6.35, 4.3), xytext=(5.6, 4.3), arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=12))

    # -------------------------------------------------------------
    # 6. METADATA (Bawah DWH)
    # -------------------------------------------------------------
    meta_box = Rectangle((6.6, 1.8), 1.8, 0.75, facecolor='#ffffff', edgecolor=border_blue, lw=1.3)
    ax.add_patch(meta_box)
    ax.text(7.5, 2.25, "Meta Data", ha='center', va='center', fontsize=9.5, fontweight='bold', color=text_dark)
    ax.text(7.5, 1.98, "(Kamus Data & Log Audit)", ha='center', va='center', fontsize=6.5, color='#475569')
    
    # Garis putus-putus DWH ke Meta Data
    ax.plot([7.5, 7.5], [3.1, 2.55], color=border_blue, lw=1.3, ls='--')

    # -------------------------------------------------------------
    # 7. DATA MARTS (2 Blue Rounded Boxes)
    # -------------------------------------------------------------
    ax.text(9.5, 6.75, "Query\nTools", ha='center', va='center', fontsize=8.5, fontweight='bold', color=text_dark)

    # Mart 1 (Atas: Sales & Customer Mart)
    mart1 = FancyBboxPatch((9.8, 5.4), 1.3, 1.3, boxstyle="round,pad=0.12,rounding_size=0.25", 
                           facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(mart1)
    ax.text(10.45, 6.2, "Data\nmart", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#ffffff', zorder=4)
    ax.text(10.45, 5.65, "(Sales &\nCustomer)", ha='center', va='center', fontsize=6.8, color='#e0e7ff', zorder=4)

    # Mart 2 (Bawah: Menu & Product Mart)
    mart2 = FancyBboxPatch((9.8, 3.2), 1.3, 1.3, boxstyle="round,pad=0.12,rounding_size=0.25", 
                           facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(mart2)
    ax.text(10.45, 4.0, "Data\nmart", ha='center', va='center', fontsize=9.5, fontweight='bold', color='#ffffff', zorder=4)
    ax.text(10.45, 3.45, "(Menu &\nBundling)", ha='center', va='center', fontsize=6.8, color='#e0e7ff', zorder=4)

    # Panah DWH ke Data Marts
    ax.annotate("", xy=(9.65, 6.05), xytext=(8.65, 6.05), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))
    ax.annotate("", xy=(9.65, 3.85), xytext=(8.65, 3.85), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    # -------------------------------------------------------------
    # 8. REPORTING / ANALYSIS / MINING TOOLS (Blue Pill)
    # -------------------------------------------------------------
    rep_box = FancyBboxPatch((11.9, 3.2), 1.5, 3.6, boxstyle="round,pad=0.18,rounding_size=0.3", 
                             facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(rep_box)
    ax.text(12.65, 5.3, "Reporting/\nAnalysis/\nMining tools", ha='center', va='center', 
            fontsize=9.8, fontweight='bold', color='#ffffff', linespacing=1.2, zorder=4)
    ax.text(12.65, 4.25, "(Streamlit BI &\nAlgoritma Apriori)", ha='center', va='center', 
            fontsize=7.2, color='#e0e7ff', linespacing=1.1, zorder=4)

    # Label Presentation di atas
    ax.plot([12.65, 12.65], [7.6, 7.0], color=border_blue, lw=1.3, ls='--')
    ax.text(12.8, 7.4, "Presentation", ha='left', va='center', fontsize=9.5, fontweight='bold', color=text_dark)

    # Panah Data Marts ke Reporting Box
    ax.annotate("", xy=(11.75, 6.05), xytext=(11.25, 6.05), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))
    ax.annotate("", xy=(11.75, 3.85), xytext=(11.25, 3.85), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    # -------------------------------------------------------------
    # 9. OUTPUT PRESENTATION (3 Panah Kanan)
    # -------------------------------------------------------------
    # Output 1 (Top)
    ax.annotate("", xy=(14.2, 6.05), xytext=(13.55, 6.05), arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=10))
    ax.text(14.35, 6.05, "Interactive Reports\n(Dashboard Overview & KPI)", ha='left', va='center', fontsize=7.8, fontweight='bold', color=text_dark)

    # Output 2 (Middle)
    ax.annotate("", xy=(14.2, 4.95), xytext=(13.55, 4.95), arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=10))
    ax.text(14.35, 4.95, "Ad-hoc reports\n(Eksplorasi Data & Export CSV)", ha='left', va='center', fontsize=7.8, fontweight='bold', color=text_dark)

    # Output 3 (Bottom)
    ax.annotate("", xy=(14.2, 3.85), xytext=(13.55, 3.85), arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=10))
    ax.text(14.35, 3.85, "Interactive Reports\n(Menu Matrix & Peak Hours)", ha='left', va='center', fontsize=7.8, fontweight='bold', color=text_dark)

    # -------------------------------------------------------------
    # 10. ANALYTIC APPLICATION (Orange Box Bawah)
    # -------------------------------------------------------------
    app_box = FancyBboxPatch((9.7, 1.5), 1.5, 0.95, boxstyle="round,pad=0.08,rounding_size=0.15", 
                             facecolor=orange_app, edgecolor='none', zorder=3)
    ax.add_patch(app_box)
    ax.text(10.45, 2.12, "Analytic\napplication", ha='center', va='center', 
            fontsize=9.0, fontweight='bold', color='#ffffff', linespacing=1.1, zorder=4)
    ax.text(10.45, 1.65, "(Decision Center &\nSmart Insights)", ha='center', va='center', 
            fontsize=6.5, color='#fff7ed', linespacing=1.05, zorder=4)

    # Panah dari Mart 2 ke Analytic App
    ax.annotate("", xy=(10.45, 2.6), xytext=(10.45, 3.05), arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    # -------------------------------------------------------------
    # CAPTION BAWAH
    # -------------------------------------------------------------
    ax.text(8.0, 0.65, "Gambar 15. Data Warehouse Architecture Crema Coffee Gandaria", ha='center', va='center', 
            fontsize=12, fontweight='bold')
    ax.text(8.0, 0.35, "Sumber: Dokumentasi pribadi", ha='center', va='center', 
            fontsize=10, fontstyle='italic')

    output_path1 = "c:/SKRIPSI/crema/architecture_data_warehouse.png"
    output_path2 = "C:/Users/ASUS/.gemini/antigravity/brain/b978b1ea-218d-424e-bb58-b052342aecf3/architecture_data_warehouse.png"
    
    plt.savefig(output_path1, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.savefig(output_path2, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.close()
    print("DW Architecture Diagram generated successfully!")

if __name__ == "__main__":
    draw_dw_architecture()
