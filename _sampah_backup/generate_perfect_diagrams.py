import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, Arc
import numpy as np
import os

# Set modern, crisp font settings
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'

# ==============================================================================
# 1. DIAGRAM 1: ARSITEKTUR DASHBOARD (DASHBOARD ARCHITECTURE)
# Mengacu pada format "Gambar 13. Architecture Dashboard" (Senior UNTAR)
# Disesuaikan 100% dengan Program & Skripsi Leny (Crema Coffee Gandaria)
# ==============================================================================
def draw_dashboard_architecture():
    fig, ax = plt.subplots(figsize=(16.8, 9.2), dpi=300)
    ax.set_xlim(0, 16.8)
    ax.set_ylim(0, 9.2)
    ax.set_aspect('equal')
    ax.axis('off')

    border_color = '#1e293b'
    fill_box = '#ffffff'
    cyl_fill = '#f8fafc'
    text_dark = '#0f172a'
    accent_blue = '#1d4ed8'

    def draw_cylinder(cx, cy, w, h, label, font_size=8.0, is_fact=False, sublabel=""):
        eh = h * 0.36
        rect = Rectangle((cx - w/2, cy - h/2), w, h,
                         facecolor='#eff6ff' if is_fact else cyl_fill,
                         edgecolor=accent_blue if is_fact else border_color,
                         lw=1.3 if is_fact else 1.0, zorder=2)
        ax.add_patch(rect)
        top = Ellipse((cx, cy + h/2), w, eh,
                      facecolor='#dbeafe' if is_fact else '#f1f5f9',
                      edgecolor=accent_blue if is_fact else border_color,
                      lw=1.3 if is_fact else 1.0, zorder=4)
        ax.add_patch(top)
        bot = Arc((cx, cy - h/2), w, eh, angle=0, theta1=180, theta2=360,
                  color=accent_blue if is_fact else border_color,
                  lw=1.3 if is_fact else 1.0, zorder=3)
        ax.add_patch(bot)
        
        font_weight = 'bold' if is_fact else 'normal'
        offset = 0.08 if sublabel else 0
        ax.text(cx, cy - h*0.05 + offset, label, ha='center', va='center',
                fontsize=font_size, fontweight=font_weight,
                color='#1e3a8a' if is_fact else text_dark, zorder=5, linespacing=1.1)
        if sublabel:
            ax.text(cx, cy - h*0.22, sublabel, ha='center', va='center',
                    fontsize=font_size*0.75, color='#64748b', zorder=5)

    # 1. DATA SOURCE (x: 0.5 to 3.5)
    # Sumber data: 1 File Excel merchant_transaction.xlsx hasil export POS YouTap
    box_ds = FancyBboxPatch((0.5, 1.6), 3.0, 6.2, boxstyle="round,pad=0.03,rounding_size=0.15",
                            facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_ds)
    ax.plot([0.5, 3.5], [7.1, 7.1], color=border_color, lw=1.0)
    ax.text(2.0, 7.45, "Data Source", ha='center', va='center', fontsize=11.5, fontweight='bold', color=text_dark)
    ax.text(2.0, 6.8, "Sistem POS YouTap\n(File: merchant_transaction.xlsx)", ha='center', va='center',
            fontsize=7.2, color='#475569', fontstyle='italic', linespacing=1.1)

    # Menampilkan atribut-atribut data yang terkandung di dalam 1 file Excel tersebut
    draw_cylinder(1.25, 5.75, 1.2, 0.75, "Atribut Produk\n& Kategori")
    draw_cylinder(2.75, 5.75, 1.2, 0.75, "Atribut Waktu\n& Tanggal")
    draw_cylinder(1.25, 4.35, 1.2, 0.75, "Atribut Metode\nPembayaran")
    draw_cylinder(2.75, 4.35, 1.2, 0.75, "Atribut Kasir\n& Transaksi")
    draw_cylinder(2.0, 2.7, 2.2, 0.9, "File Excel Transaksi POS\n(10.229 Baris Transaksi Tunggal)")

    # PANAH 1: ETL (x: 3.5 to 5.2)
    ax.annotate("", xy=(5.2, 4.7), xytext=(3.5, 4.7),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_color, mutation_scale=12))
    ax.text(4.35, 5.15, "Extract, Transform,\nLoad (ETL)", ha='center', va='bottom',
            fontsize=8.0, fontweight='bold', color=text_dark, linespacing=1.15)
    ax.text(4.35, 4.25, "Python Script\n(Pandas & SQLAlchemy)", ha='center', va='top',
            fontsize=6.8, color='#475569', fontstyle='italic', linespacing=1.1)

    # 2. DATA MODELLING (x: 5.2 to 8.2)
    box_dm = FancyBboxPatch((5.2, 1.6), 3.0, 6.2, boxstyle="round,pad=0.03,rounding_size=0.15",
                            facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_dm)
    ax.plot([5.2, 8.2], [7.1, 7.1], color=border_color, lw=1.0)
    ax.text(6.7, 7.45, "Data Modelling", ha='center', va='center', fontsize=11.5, fontweight='bold', color=text_dark)
    ax.text(6.7, 6.8, "PostgreSQL Star Schema (crema_dw)", ha='center', va='center',
            fontsize=7.2, color='#475569', fontstyle='italic')

    # Dimensi
    draw_cylinder(5.95, 5.85, 1.25, 0.75, "dim_product", font_size=7.8, sublabel="77 Menu")
    draw_cylinder(7.45, 5.85, 1.25, 0.75, "dim_date", font_size=7.8, sublabel="297 Tanggal")
    draw_cylinder(5.95, 4.45, 1.25, 0.75, "dim_payment", font_size=7.8, sublabel="6 Metode/Issuer")
    draw_cylinder(7.45, 4.45, 1.25, 0.75, "dim_time", font_size=7.8, sublabel="24 Jam")

    # Fakta di tengah bawah
    draw_cylinder(6.7, 2.7, 2.4, 0.95, "fact_sales_transaction_item",
                  font_size=7.8, is_fact=True, sublabel="Grain: 1 baris per item menu")

    # Garis relasi
    ax.plot([5.95, 6.3], [4.05, 3.2], color='#94a3b8', lw=0.9, ls=':')
    ax.plot([7.45, 7.1], [4.05, 3.2], color='#94a3b8', lw=0.9, ls=':')
    ax.plot([5.95, 6.3], [5.45, 3.2], color='#94a3b8', lw=0.9, ls=':')
    ax.plot([7.45, 7.1], [5.45, 3.2], color='#94a3b8', lw=0.9, ls=':')

    # CABANG PANAH KE BPM & METODE ANALYTICS
    ax.plot([8.2, 8.55, 8.55], [5.4, 5.4, 6.1], color=border_color, lw=1.2)
    ax.annotate("", xy=(8.85, 6.1), xytext=(8.55, 6.1),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))

    ax.plot([8.2, 8.55, 8.55], [3.8, 3.8, 3.3], color=border_color, lw=1.2)
    ax.annotate("", xy=(8.85, 3.3), xytext=(8.55, 3.3),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))

    # 3A. BPM (x: 8.85 to 10.7)
    box_bpm = FancyBboxPatch((8.85, 4.95), 1.85, 2.45, boxstyle="round,pad=0.03,rounding_size=0.12",
                             facecolor=fill_box, edgecolor=border_color, lw=1.2)
    ax.add_patch(box_bpm)
    ax.plot([8.85, 10.7], [6.85, 6.85], color=border_color, lw=0.9)
    ax.text(9.775, 7.1, "BPM", ha='center', va='center', fontsize=10.5, fontweight='bold', color=text_dark)

    card_kpi = FancyBboxPatch((9.02, 5.15), 1.51, 1.5, boxstyle="round,pad=0.03,rounding_size=0.08",
                              facecolor='#f8fafc', edgecolor='#cbd5e1', lw=1.0)
    ax.add_patch(card_kpi)
    ax.text(9.775, 6.35, "KPI", ha='center', va='center', fontsize=10.0, fontweight='bold', color=accent_blue)
    ax.text(9.775, 5.7, "• Total Revenue\n• Total Orders\n• AOV\n• Basket Size\n• Items Sold",
            ha='center', va='center', fontsize=6.8, color=text_dark, linespacing=1.25)

    # 3B. METODE ANALYTICS (x: 8.85 to 10.7)
    box_ma = FancyBboxPatch((8.85, 2.05), 1.85, 2.55, boxstyle="round,pad=0.03,rounding_size=0.12",
                            facecolor=fill_box, edgecolor=border_color, lw=1.2)
    ax.add_patch(box_ma)
    ax.plot([8.85, 10.7], [4.05, 4.05], color=border_color, lw=0.9)
    ax.text(9.775, 4.28, "Metode Analytics", ha='center', va='center', fontsize=9.2, fontweight='bold', color=text_dark)

    card_ma = FancyBboxPatch((9.02, 2.22), 1.51, 1.62, boxstyle="round,pad=0.03,rounding_size=0.08",
                             facecolor='#f8fafc', edgecolor='#cbd5e1', lw=1.0)
    ax.add_patch(card_ma)
    ax.text(9.775, 3.52, "Kasavana & Smith\nMenu Matrix", ha='center', va='center',
            fontsize=6.8, fontweight='bold', color='#047857', linespacing=1.1)
    ax.text(9.775, 3.0, "(Stars, Plowhorses,\nPuzzles, Dogs)", ha='center', va='center',
            fontsize=5.8, color='#64748b', linespacing=1.05)
    ax.plot([9.2, 10.35], [2.72, 2.72], color='#e2e8f0', lw=0.8)
    ax.text(9.775, 2.45, "Market Basket\nAnalysis (Apriori)", ha='center', va='center',
            fontsize=6.6, fontweight='bold', color='#b45309', linespacing=1.1)

    # PANAH KE DATA VISUALIZATION
    ax.plot([10.7, 10.95, 10.95], [6.1, 6.1, 5.0], color=border_color, lw=1.2)
    ax.annotate("", xy=(11.2, 5.0), xytext=(10.95, 5.0),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))

    ax.plot([10.7, 10.95, 10.95], [3.3, 3.3, 4.4], color=border_color, lw=1.2)
    ax.annotate("", xy=(11.2, 4.4), xytext=(10.95, 4.4),
                arrowprops=dict(arrowstyle="-|>", lw=1.2, color=border_color, mutation_scale=11))

    # 4. DATA VISUALIZATION (x: 11.2 to 15.0)
    box_dv = FancyBboxPatch((11.2, 1.6), 3.8, 6.2, boxstyle="round,pad=0.03,rounding_size=0.15",
                            facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_dv)
    ax.plot([11.2, 15.0], [7.1, 7.1], color=border_color, lw=1.0)
    ax.text(13.1, 7.45, "Data Visualization", ha='center', va='center', fontsize=11.5, fontweight='bold', color=text_dark)
    ax.text(13.1, 6.8, "Framework Streamlit (Interactive Web App)", ha='center', va='center',
            fontsize=7.2, color='#475569', fontstyle='italic')

    # Dashboard Frame Mockup
    dash_box = FancyBboxPatch((11.38, 1.85), 3.44, 4.75, boxstyle="round,pad=0.02,rounding_size=0.08",
                              facecolor="#0f172a", edgecolor="#334155", lw=1.1)
    ax.add_patch(dash_box)

    # App Navbar
    ax.add_patch(Rectangle((11.38, 6.25), 3.44, 0.35, facecolor="#1e293b", edgecolor='none'))
    ax.text(11.52, 6.42, "Dashboard", fontsize=8.2, color="#f8fafc", fontweight='bold', va='center')
    ax.text(13.7, 6.42, "Crema Coffee BI", fontsize=6.8, color="#94a3b8", va='center')

    # Filter info badge
    ax.add_patch(FancyBboxPatch((11.5, 5.85), 3.2, 0.28, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#1e293b", edgecolor="#475569", lw=0.6))
    ax.text(13.1, 5.99, "Filter: Rentang Tanggal | Kategori Menu | Metode Pembayaran",
            ha='center', va='center', fontsize=4.8, color="#cbd5e1")

    # 3 KPI Cards
    vals = [("Rp 179.3 Jt", "REVENUE"), ("7,398", "ORDERS"), ("24.2K", "AOV")]
    for idx, (val, label) in enumerate(vals):
        kx = 11.5 + idx * 1.08
        ax.add_patch(FancyBboxPatch((kx, 5.15), 0.98, 0.55, boxstyle="round,pad=0.02,rounding_size=0.05",
                                    facecolor="#1e293b", edgecolor="#475569", lw=0.7))
        ax.text(kx + 0.49, 5.48, val, ha='center', va='center', fontsize=6.5, color="#38bdf8", fontweight='bold')
        ax.text(kx + 0.49, 5.28, label, ha='center', va='center', fontsize=4.6, color="#94a3b8")

    # Chart 1: Line Chart
    ax.add_patch(FancyBboxPatch((11.5, 3.65), 1.54, 1.35, boxstyle="round,pad=0.02,rounding_size=0.05",
                                facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(11.6, 4.82, "Tren Penjualan", fontsize=5.2, color="#f1f5f9", fontweight='bold')
    xs = np.linspace(11.65, 12.85, 8)
    ys = [3.85, 3.95, 3.9, 4.15, 4.1, 4.4, 4.45, 4.65]
    ax.plot(xs, ys, color="#38bdf8", lw=1.3)
    ax.plot(xs, ys, "o", color="#38bdf8", markersize=2.2)

    # Chart 2: Menu Engineering Scatter
    ax.add_patch(FancyBboxPatch((13.16, 3.65), 1.54, 1.35, boxstyle="round,pad=0.02,rounding_size=0.05",
                                facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(13.26, 4.82, "Menu Matrix (4 Kuadran)", fontsize=5.2, color="#f1f5f9", fontweight='bold')
    ax.plot([13.93, 13.93], [3.8, 4.7], color="#475569", lw=0.6, ls="--")
    ax.plot([13.26, 14.6], [4.25, 4.25], color="#475569", lw=0.6, ls="--")
    dots_x = [14.2, 14.4, 13.6, 13.7, 14.3, 13.5]
    dots_y = [4.5, 4.6, 4.5, 4.4, 4.0, 3.95]
    dots_c = ["#4ade80", "#4ade80", "#facc15", "#facc15", "#60a5fa", "#f87171"]
    ax.scatter(dots_x, dots_y, s=11, color=dots_c, zorder=5)

    # Chart 3: Peak Hour Bars
    ax.add_patch(FancyBboxPatch((11.5, 2.05), 1.54, 1.45, boxstyle="round,pad=0.02,rounding_size=0.05",
                                facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(11.6, 3.32, "Peak Hours (Jam Sibuk)", fontsize=5.2, color="#f1f5f9", fontweight='bold')
    bar_xs = np.linspace(11.65, 12.85, 6)
    bar_hs = [0.25, 0.4, 0.75, 0.95, 0.6, 0.3]
    for bx, bh in zip(bar_xs, bar_hs):
        ax.bar(bx, bh, width=0.12, bottom=2.2, color="#f59e0b" if bh > 0.7 else "#64748b", align='center')

    # Chart 4: Market Basket & Decision Center
    ax.add_patch(FancyBboxPatch((13.16, 2.05), 1.54, 1.45, boxstyle="round,pad=0.02,rounding_size=0.05",
                                facecolor="#1e293b", edgecolor="#334155", lw=0.7))
    ax.text(13.26, 3.32, "Market Basket & Rekomendasi", fontsize=5.0, color="#f1f5f9", fontweight='bold')
    ax.text(13.93, 2.85, "Rule: Kopi Susu -> Donat\nLift: 2.14 (High)\nRecom: Bundling Promo",
            ha='center', va='center', fontsize=4.5, color="#38bdf8", linespacing=1.2)
    ax.add_patch(FancyBboxPatch((13.35, 2.2), 1.16, 0.25, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#047857", edgecolor='none'))
    ax.text(13.93, 2.32, "Keputusan Berbasis Data", ha='center', va='center', fontsize=4.2, color="#ffffff", fontweight='bold')

    # 5. USER (x: 15.0 to 16.5)
    ax.annotate("", xy=(15.45, 4.7), xytext=(15.0, 4.7),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_color, mutation_scale=12))

    head = Ellipse((15.95, 5.4), 0.32, 0.4, facecolor='#ffffff', edgecolor=border_color, lw=1.3)
    ax.add_patch(head)
    ax.plot([15.95, 15.95], [5.2, 4.5], color=border_color, lw=1.3)
    ax.plot([15.65, 16.25], [4.85, 4.85], color=border_color, lw=1.3)
    ax.plot([15.95, 15.7], [4.5, 3.9], color=border_color, lw=1.3)
    ax.plot([15.95, 16.2], [4.5, 3.9], color=border_color, lw=1.3)

    ax.text(15.95, 3.55, "User", ha='center', va='center', fontsize=10.5, fontweight='bold', color=text_dark)
    ax.text(15.95, 3.0, "• Pemilik Usaha\n  (Owner)\n• Head Barista",
            ha='center', va='top', fontsize=6.8, color='#475569', linespacing=1.2)

    # CAPTION BAWAH (Format Revisi Dosen: Sumber digabung langsung)
    ax.text(8.4, 0.7, "Gambar 3.x. Architecture Dashboard (Dokumentasi Pribadi, 2026)", ha='center', va='center',
            fontsize=12.5, fontweight='bold', color=text_dark)

    output_path1 = "c:/SKRIPSI/crema/architecture_dashboard.png"
    output_path2 = "C:/Users/ASUS/.gemini/antigravity/brain/b978b1ea-218d-424e-bb58-b052342aecf3/architecture_dashboard.png"
    plt.savefig(output_path1, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.savefig(output_path2, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.close()
    print("Dashboard Architecture generated successfully!")


# ==============================================================================
# 2. DIAGRAM 2: ARSITEKTUR DATA WAREHOUSE (DATA WAREHOUSE ARCHITECTURE)
# Mengacu pada format "Data Warehouse architecture" (Referensi Classic DW)
# Disesuaikan 100% MURNI HANYA 1 FILE EXCEL & 1 DATA MART KIMBALL CREMA COFFEE
# ==============================================================================
def draw_data_warehouse_architecture():
    fig, ax = plt.subplots(figsize=(16.8, 9.2), dpi=300)
    ax.set_xlim(0, 16.8)
    ax.set_ylim(0, 9.2)
    ax.set_aspect('equal')
    ax.axis('off')

    blue_primary = "#0256ea"
    orange_title = "#f97316"
    orange_analytic = "#ea580c"
    border_blue = "#0256ea"
    text_dark = "#0f172a"

    # Title at top
    ax.text(7.6, 8.55, "Data Warehouse architecture", ha='center', va='center',
            fontsize=24, fontweight='bold', color=orange_title)
    ax.text(7.6, 8.12, "Studi Kasus: Sistem Business Intelligence Crema Coffee Gandaria (Model Kimball)",
            ha='center', va='center', fontsize=10.5, fontstyle='italic', color='#64748b')

    # Helper: draw clean 3D cylinder
    def draw_cyl(cx, cy, w, h, label="", sublabel="", is_main_dwh=False):
        eh = h * (0.22 if is_main_dwh else 0.35)
        body = Rectangle((cx - w/2, cy - h/2), w, h,
                         facecolor='#ffffff', edgecolor=border_blue, lw=1.8 if is_main_dwh else 1.3, zorder=2)
        ax.add_patch(body)
        top = Ellipse((cx, cy + h/2), w, eh,
                      facecolor='#ffffff', edgecolor=border_blue, lw=1.8 if is_main_dwh else 1.3, zorder=4)
        ax.add_patch(top)
        bot = Arc((cx, cy - h/2), w, eh, angle=0, theta1=180, theta2=360,
                  color=border_blue, lw=1.8 if is_main_dwh else 1.3, zorder=3)
        ax.add_patch(bot)

        if is_main_dwh:
            if label:
                ax.text(cx, cy + 0.38, label, ha='center', va='center',
                        fontsize=11.0, fontweight='bold', color=text_dark, zorder=5, linespacing=1.15)
            if sublabel:
                ax.text(cx, cy - 0.42, sublabel, ha='center', va='center',
                        fontsize=7.8, color='#475569', zorder=5, linespacing=1.15)

    # 1. OPERATIONAL SYSTEMS (Vertical Blue Pill, Far Left)
    op_box = FancyBboxPatch((0.8, 2.6), 1.35, 4.4, boxstyle="round,pad=0.2,rounding_size=0.35",
                            facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(op_box)
    ax.text(1.475, 5.2, "Operational\nsystems", ha='center', va='center',
            fontsize=11.0, fontweight='bold', color='#ffffff', linespacing=1.2, zorder=4)
    ax.text(1.475, 4.15, "(Sistem Kasir\nPOS YouTap\nCrema Coffee)", ha='center', va='center',
            fontsize=7.5, color='#e0e7ff', linespacing=1.15, zorder=4)

    # 2. SINGLE DATA SOURCE: HANYA 1 FILE EXCEL TRANSAKSI TUNGGAL
    # Digambarkan 1 silinder data source tunggal yang bersih & tegas
    draw_cyl(3.65, 4.8, 1.45, 1.8)
    
    # Label di dalam / bawah silinder tunggal
    ax.text(3.65, 4.95, "Data Source", ha='center', va='center',
            fontsize=9.0, fontweight='bold', color=text_dark)
    ax.text(3.65, 4.5, "File Ekspor POS\n(merchant_transaction.xlsx)", ha='center', va='center',
            fontsize=6.8, color='#1e3a8a', fontweight='bold', linespacing=1.1)
    
    ax.text(3.65, 3.45, "Flat File Tunggal:\n10.229 Baris Transaksi\n(Memuat Produk, Waktu,\nHarga, & Pembayaran)", 
            ha='center', va='top', fontsize=6.8, color='#64748b', fontstyle='italic', linespacing=1.15)

    # Panah langsung dari Operational Systems ke 1 File Sumber Data
    ax.annotate("", xy=(2.92, 4.8), xytext=(2.3, 4.8),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=11))

    # 3. ETL TOOLS (Vertical Blue Pill: Cleaning & Transformation)
    ax.text(5.55, 7.3, "Cleaning &\nTransformation", ha='center', va='center',
            fontsize=8.5, fontweight='bold', color=text_dark, linespacing=1.1)

    etl_box = FancyBboxPatch((5.15, 3.0), 0.8, 3.7, boxstyle="round,pad=0.15,rounding_size=0.3",
                             facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(etl_box)
    ax.text(5.55, 5.15, "ETL\ntools", ha='center', va='center',
            fontsize=10.5, fontweight='bold', color='#ffffff', linespacing=1.2, zorder=4)
    ax.text(5.55, 4.15, "Python\n(Pandas &\nSQLAlchemy)", ha='center', va='center',
            fontsize=6.8, color='#e0e7ff', linespacing=1.1, zorder=4)

    # Panah tunggal dari 1 File Excel masuk ke ETL tools
    ax.annotate("", xy=(5.0, 4.8), xytext=(4.38, 4.8),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=11))

    # 4. DATA WAREHOUSE DATABASE (Central Big Cylinder: PostgreSQL)
    draw_cyl(7.95, 4.8, 2.7, 3.6,
             label="Data Warehouse\nDatabase",
             sublabel="PostgreSQL (crema_dw)\n\n• fact_sales_transaction_item\n  (Qty, Revenue, HPP, Profit)\n• dim_product  • dim_date\n• dim_payment  • dim_time",
             is_main_dwh=True)

    # Panah dari ETL tools into Data Warehouse Database
    ax.annotate("", xy=(6.58, 4.8), xytext=(6.1, 4.8),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=11))

    # 5. METADATA (Connected via dashed line below DWH)
    meta_box = Rectangle((6.95, 1.8), 2.0, 0.85, facecolor='#ffffff', edgecolor=border_blue, lw=1.2)
    ax.add_patch(meta_box)
    ax.text(7.95, 2.32, "Meta Data", ha='center', va='center',
            fontsize=8.5, fontweight='bold', color=text_dark)
    ax.text(7.95, 2.02, "Kamus Data, Grain Def, Lineage", ha='center', va='center',
            fontsize=6.0, color='#64748b')

    # Dashed line from DWH to Meta Data
    ax.plot([7.95, 7.95], [3.0, 2.65], color=border_blue, lw=1.2, ls='--')

    # 6. DATA MART: SINGLE DATA MART SESUAI SKRIPSI LENY BAB 2.4.2
    ax.text(10.35, 7.3, "Query Tools\n(SQL Views)", ha='center', va='center',
            fontsize=8.5, fontweight='bold', color=text_dark, linespacing=1.1)

    # 1 Kotak Data Mart Tunggal (Single Dimensional Data Mart)
    dm_box = FancyBboxPatch((9.65, 3.6), 1.4, 2.8, boxstyle="round,pad=0.1,rounding_size=0.2",
                            facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(dm_box)
    ax.text(10.35, 5.75, "Data mart", ha='center', va='center',
            fontsize=10.0, fontweight='bold', color='#ffffff', zorder=4)
    ax.text(10.35, 5.3, "(Single Data Mart\nPenjualan & Menu)", ha='center', va='center',
            fontsize=7.0, color='#e0e7ff', linespacing=1.1, zorder=4)
    
    ax.plot([9.85, 10.85], [4.85, 4.85], color='#93c5fd', lw=0.8, zorder=4)
    
    ax.text(10.35, 4.35, "Subjek Analisis:\n• Sales Performance\n• Menu Engineering\n• Market Basket", 
            ha='center', va='center', fontsize=6.2, color='#ffffff', linespacing=1.2, zorder=4)

    # Arrow from DWH to Single Data Mart
    ax.annotate("", xy=(9.55, 4.8), xytext=(9.3, 4.8),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=11))

    # 7. ANALYTIC APPLICATION (Orange Box at Bottom)
    aa_box = FancyBboxPatch((9.5, 1.6), 1.7, 1.05, boxstyle="round,pad=0.08,rounding_size=0.12",
                            facecolor=orange_analytic, edgecolor='none', zorder=3)
    ax.add_patch(aa_box)
    ax.text(10.35, 2.22, "Analytic application", ha='center', va='center',
            fontsize=8.2, fontweight='bold', color='#ffffff', zorder=4)
    ax.text(10.35, 1.85, "(Decision Center &\nKasavana Matrix)", ha='center', va='center',
            fontsize=6.2, color='#fff7ed', linespacing=1.05, zorder=4)

    # Downward arrow from Data Mart to Analytic Application
    ax.annotate("", xy=(10.35, 2.75), xytext=(10.35, 3.48),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))

    # 8. REPORTING / ANALYSIS / MINING TOOLS (Presentation Layer)
    ax.plot([12.5, 12.5], [7.7, 7.3], color=border_blue, lw=1.3, ls='--')
    ax.text(12.5, 8.0, "Presentation", ha='center', va='center',
            fontsize=9.0, fontweight='bold', color=text_dark)

    rep_box = FancyBboxPatch((11.8, 3.0), 1.4, 4.0, boxstyle="round,pad=0.15,rounding_size=0.25",
                             facecolor=blue_primary, edgecolor='none', zorder=3)
    ax.add_patch(rep_box)
    ax.text(12.5, 5.5, "Reporting/\nAnalysis/\nMining tools", ha='center', va='center',
            fontsize=9.5, fontweight='bold', color='#ffffff', linespacing=1.2, zorder=4)
    ax.text(12.5, 4.15, "Streamlit Engine,\nPandas &\nMLxtend (Apriori)", ha='center', va='center',
            fontsize=6.8, color='#e0e7ff', linespacing=1.1, zorder=4)

    # Arrow from Data Mart to Reporting Tools
    ax.annotate("", xy=(11.65, 4.8), xytext=(11.15, 4.8),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=border_blue, mutation_scale=11))

    # 9. OUTPUT DELIVERABLES (Far Right)
    # Output 1: Interactive Reports
    ax.annotate("", xy=(14.2, 6.2), xytext=(13.35, 6.2),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))
    ax.text(14.35, 6.32, "Interactive Reports", ha='left', va='center',
            fontsize=9.2, fontweight='bold', color=text_dark)
    ax.text(14.35, 6.02, "(Dashboard Eksekutif & Kinerja Penjualan)", ha='left', va='center',
            fontsize=6.8, color='#64748b')

    # Output 2: Ad-hoc reports
    ax.annotate("", xy=(14.2, 5.0), xytext=(13.35, 5.0),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))
    ax.text(14.35, 5.12, "Ad-hoc reports", ha='left', va='center',
            fontsize=9.2, fontweight='bold', color=text_dark)
    ax.text(14.35, 4.82, "(Ekspor Data CSV/Excel & Filter Khusus)", ha='left', va='center',
            fontsize=6.8, color='#64748b')

    # Output 3: Interactive Reports (Menu Engineering & Customer Insight)
    ax.annotate("", xy=(14.2, 3.8), xytext=(13.35, 3.8),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=border_blue, mutation_scale=10))
    ax.text(14.35, 3.92, "Interactive Reports", ha='left', va='center',
            fontsize=9.2, fontweight='bold', color=text_dark)
    ax.text(14.35, 3.62, "(Scatter Plot Menu & Heatmap Jam Sibuk)", ha='left', va='center',
            fontsize=6.8, color='#64748b')

    # CAPTION BAWAH (Format Revisi Dosen: Sumber digabung langsung)
    ax.text(8.4, 0.6, "Gambar 2.x. Arsitektur Data Warehouse Crema Coffee Gandaria (Hasil Perancangan Pribadi, 2026)",
            ha='center', va='center', fontsize=11.5, fontweight='bold', color=text_dark)

    output_path1 = "c:/SKRIPSI/crema/architecture_data_warehouse.png"
    output_path2 = "C:/Users/ASUS/.gemini/antigravity/brain/b978b1ea-218d-424e-bb58-b052342aecf3/architecture_data_warehouse.png"
    plt.savefig(output_path1, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.savefig(output_path2, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.close()
    print("Data Warehouse Architecture generated successfully!")

if __name__ == "__main__":
    draw_dashboard_architecture()
    draw_data_warehouse_architecture()
