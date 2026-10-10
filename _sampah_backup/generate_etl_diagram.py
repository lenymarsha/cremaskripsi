import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, Arc
import os

def draw_etl_diagram():
    fig, ax = plt.subplots(figsize=(15, 8.5), dpi=300)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 8.5)
    ax.set_aspect('equal')
    ax.axis('off')
    
    border_color = '#111111'
    fill_box = '#ffffff'
    cyl_fill = '#f8fafc'
    text_color = '#000000'
    arrow_color = '#111111'
    
    # -------------------------------------------------------------
    # 1. SUMBER DATA (Kiri: Excel)
    # -------------------------------------------------------------
    card_src = FancyBboxPatch((0.6, 3.2), 2.2, 2.2, boxstyle="round,pad=0.06", 
                             facecolor='#f0fdf4', edgecolor='#16a34a', lw=1.3)
    ax.add_patch(card_src)
    ax.text(1.7, 4.85, "DATA SOURCE", ha='center', va='center', fontsize=10, fontweight='bold', color='#15803d')
    
    # File icon / text
    doc_icon = Rectangle((1.15, 3.5), 1.1, 1.1, facecolor='#ffffff', edgecolor='#16a34a', lw=1.1)
    ax.add_patch(doc_icon)
    ax.text(1.7, 4.15, "Excel POS", ha='center', va='center', fontsize=8.5, fontweight='bold', color='#166534')
    ax.text(1.7, 3.75, "merchant_\ntransaction.xlsx", ha='center', va='center', fontsize=6.8, color='#334155', linespacing=1.1)

    # Panah ke Extract
    ax.annotate("", xy=(3.4, 4.3), xytext=(2.8, 4.3),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=arrow_color, mutation_scale=12))

    # -------------------------------------------------------------
    # 2. EXTRACT (Layer RAW)
    # -------------------------------------------------------------
    box_ext = Rectangle((3.4, 1.8), 3.0, 5.2, facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_ext)
    ax.plot([3.4, 6.4], [6.4, 6.4], color=border_color, lw=1.0)
    ax.text(4.9, 6.68, "1. EXTRACT", ha='center', va='center', fontsize=11, fontweight='bold')
    
    ax.text(4.9, 5.95, "Modul: extractor.py", ha='center', va='center', fontsize=8.5, fontstyle='italic', color='#475569')
    
    card_e1 = FancyBboxPatch((3.6, 4.3), 2.6, 1.35, boxstyle="round,pad=0.04", facecolor='#f8fafc', edgecolor='#64748b', lw=0.9)
    ax.add_patch(card_e1)
    ax.text(4.9, 5.35, "Verifikasi Skema Awal", ha='center', va='center', fontsize=8.5, fontweight='bold')
    ax.text(4.9, 4.75, "• Cek 8 Kolom Kritis POS\n• Audit Baris Kosong & Null\n• Validasi Tipe Data Mentah", 
            ha='center', va='center', fontsize=7.2, color='#334155', linespacing=1.2)
    
    card_e2 = FancyBboxPatch((3.6, 2.2), 2.6, 1.75, boxstyle="round,pad=0.04", facecolor='#f1f5f9', edgecolor=border_color, lw=1.1)
    ax.add_patch(card_e2)
    ax.text(4.9, 3.65, "Tabel Layer RAW", ha='center', va='center', fontsize=8.8, fontweight='bold')
    ax.text(4.9, 3.25, "raw.sales_transaction", ha='center', va='center', fontsize=8, color='#0284c7', fontweight='bold')
    ax.text(4.9, 2.65, "Penyimpanan salinan data asli\ntanpa transformasi bisnis\n(Sebagai Jejak Audit)", 
            ha='center', va='center', fontsize=6.8, color='#475569', linespacing=1.15)

    # Panah ke Transform
    ax.annotate("", xy=(7.0, 4.3), xytext=(6.4, 4.3),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=arrow_color, mutation_scale=12))

    # -------------------------------------------------------------
    # 3. TRANSFORM (Layer STAGING)
    # -------------------------------------------------------------
    box_trf = Rectangle((7.0, 1.8), 3.4, 5.2, facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_trf)
    ax.plot([7.0, 10.4], [6.4, 6.4], color=border_color, lw=1.0)
    ax.text(8.7, 6.68, "2. TRANSFORM", ha='center', va='center', fontsize=11, fontweight='bold')
    ax.text(8.7, 5.95, "Modul: transformer.py", ha='center', va='center', fontsize=8.5, fontstyle='italic', color='#475569')

    card_t1 = FancyBboxPatch((7.2, 3.65), 3.0, 2.0, boxstyle="round,pad=0.04", facecolor='#f8fafc', edgecolor='#64748b', lw=0.9)
    ax.add_patch(card_t1)
    ax.text(8.7, 5.35, "Aturan Transformasi Bisnis", ha='center', va='center', fontsize=8.5, fontweight='bold')
    ax.text(8.7, 4.45, "1. Standarisasi Teks & Huruf Kapital\n2. Penanganan is_manual_entry\n3. Standarisasi Pembayaran (QRIS/Cash)\n4. Eliminasi Harga Satuan Mentah POS\n5. Kalkulasi HPP & Profit (Wawancara Owner)\n6. Pemetaan Kategori Menu Resmi", 
            ha='center', va='center', fontsize=6.7, color='#1e293b', linespacing=1.2)

    card_t2 = FancyBboxPatch((7.2, 2.1), 3.0, 1.35, boxstyle="round,pad=0.04", facecolor='#f1f5f9', edgecolor=border_color, lw=1.1)
    ax.add_patch(card_t2)
    ax.text(8.7, 3.15, "Tabel Layer STAGING", ha='center', va='center', fontsize=8.8, fontweight='bold')
    ax.text(8.7, 2.78, "staging.sales_transaction_clean", ha='center', va='center', fontsize=7.8, color='#0284c7', fontweight='bold')
    ax.text(8.7, 2.4, "Data bersih siap dimodelkan", ha='center', va='center', fontsize=6.8, color='#475569')

    # Panah ke Load
    ax.annotate("", xy=(11.0, 4.3), xytext=(10.4, 4.3),
                arrowprops=dict(arrowstyle="-|>", lw=1.3, color=arrow_color, mutation_scale=12))

    # -------------------------------------------------------------
    # 4. LOAD (Layer WAREHOUSE)
    # -------------------------------------------------------------
    box_ld = Rectangle((11.0, 1.8), 3.4, 5.2, facecolor=fill_box, edgecolor=border_color, lw=1.3)
    ax.add_patch(box_ld)
    ax.plot([11.0, 14.4], [6.4, 6.4], color=border_color, lw=1.0)
    ax.text(12.7, 6.68, "3. LOAD", ha='center', va='center', fontsize=11, fontweight='bold')
    ax.text(12.7, 5.95, "Modul: loader.py", ha='center', va='center', fontsize=8.5, fontstyle='italic', color='#475569')

    card_l1 = FancyBboxPatch((11.2, 3.85), 3.0, 1.85, boxstyle="round,pad=0.04", facecolor='#f8fafc', edgecolor='#64748b', lw=0.9)
    ax.add_patch(card_l1)
    ax.text(12.7, 5.4, "Pemuatan Star Schema", ha='center', va='center', fontsize=8.5, fontweight='bold')
    ax.text(12.7, 4.55, "• Generate Surrogate Keys\n• Load Dimensi (Date, Time, Product, Pay)\n• Load Fakta (Revenue, HPP, Profit, Qty):\n  fact_sales_transaction_item\n• Pembuatan Indeks Fisik B-Tree", 
            ha='center', va='center', fontsize=6.8, color='#1e293b', linespacing=1.2)

    card_l2 = FancyBboxPatch((11.2, 2.1), 3.0, 1.5, boxstyle="round,pad=0.04", facecolor='#fef3c7', edgecolor='#d97706', lw=1.1)
    ax.add_patch(card_l2)
    ax.text(12.7, 3.25, "AUDIT & QUALITY CONTROL", ha='center', va='center', fontsize=8.5, fontweight='bold', color='#b45309')
    ax.text(12.7, 2.85, "Berkas Log: etl.log", ha='center', va='center', fontsize=8, color='#78350f', fontweight='bold')
    ax.text(12.7, 2.4, "Rekonsiliasi Baris, Order,\nRevenue, HPP, & Integritas FK", 
            ha='center', va='center', fontsize=6.8, color='#92400e', linespacing=1.15)

    # -------------------------------------------------------------
    # CAPTION BAWAH (Format Baru Revisi Dosen: Sumber digabung ke nama gambar)
    # -------------------------------------------------------------
    ax.text(7.5, 0.9, "Gambar 3.x. Arsitektur Pipeline ETL Crema Coffee Gandaria (Dokumentasi Pribadi, 2026)", 
            ha='center', va='center', fontsize=11.5, fontweight='bold')

    output_path1 = "c:/SKRIPSI/crema/architecture_etl.png"
    output_path2 = "C:/Users/ASUS/.gemini/antigravity/brain/b978b1ea-218d-424e-bb58-b052342aecf3/architecture_etl.png"
    
    plt.savefig(output_path1, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.savefig(output_path2, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.close()
    print("ETL Diagram generated successfully!")

if __name__ == "__main__":
    draw_etl_diagram()
