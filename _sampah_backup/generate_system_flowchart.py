import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse
import numpy as np

def draw_system_flowchart():
    fig, ax = plt.subplots(figsize=(14.5, 18.0), dpi=300)
    ax.set_xlim(0, 14.5)
    ax.set_ylim(0, 18.0)
    ax.set_aspect('equal')
    ax.axis('off')

    # Color Palette
    bg_be = "#eff6ff"       # Blue tint for Back-End
    bg_fe = "#f0fdf4"       # Green tint for Front-End
    border_be = "#2563eb"
    border_fe = "#16a34a"
    text_dark = "#0f172a"
    accent_blue = "#1d4ed8"
    accent_green = "#15803d"
    box_white = "#ffffff"
    arrow_color = "#334155"

    # Title at top
    ax.text(7.25, 17.4, "FLOWCHART KESELURUHAN SISTEM (INTEGRASI BE & FE)", ha='center', va='center',
            fontsize=16, fontweight='bold', color=text_dark)
    ax.text(7.25, 17.05, "Sistem Business Intelligence Berbasis Menu Engineering Matrix & Market Basket Analysis",
            ha='center', va='center', fontsize=10, fontstyle='italic', color='#64748b')

    # -------------------------------------------------------------------------
    # SWIMLANE BACKGROUNDS (Back-End on Left, Front-End on Right)
    # Lane 1: BACK-END (x: 0.6 to 7.0, y: 1.5 to 16.6)
    # Lane 2: FRONT-END & USER (x: 7.5 to 13.9, y: 1.5 to 16.6)
    # -------------------------------------------------------------------------
    lane_be = FancyBboxPatch((0.6, 1.5), 6.4, 15.1, boxstyle="round,pad=0.08,rounding_size=0.2",
                             facecolor="#f8fafc", edgecolor=border_be, lw=1.5, zorder=1)
    ax.add_patch(lane_be)
    ax.text(3.8, 16.25, "BACK-END (ETL, DATA WAREHOUSE & ANALYTICS)", ha='center', va='center',
            fontsize=11.5, fontweight='bold', color='#1e40af', zorder=2)
    ax.plot([0.6, 7.0], [15.95, 15.95], color=border_be, lw=1.0, zorder=2)

    lane_fe = FancyBboxPatch((7.5, 1.5), 6.4, 15.1, boxstyle="round,pad=0.08,rounding_size=0.2",
                             facecolor="#f8fafc", edgecolor=border_fe, lw=1.5, zorder=1)
    ax.add_patch(lane_fe)
    ax.text(10.7, 16.25, "FRONT-END (STREAMLIT DASHBOARD & USER)", ha='center', va='center',
            fontsize=11.5, fontweight='bold', color='#166534', zorder=2)
    ax.plot([7.5, 13.9], [15.95, 15.95], color=border_fe, lw=1.0, zorder=2)

    # Helper function for process box
    def draw_box(cx, cy, w, h, title, subtitle="", is_fe=False, box_type="rect", zorder=3):
        color_edge = border_fe if is_fe else border_be
        color_bg = "#ffffff"
        
        if box_type == "start":
            patch = FancyBboxPatch((cx - w/2, cy - h/2), w, h, boxstyle="round,pad=0.05,rounding_size=0.25",
                                   facecolor="#dbeafe" if not is_fe else "#dcfce7", edgecolor=color_edge, lw=1.4, zorder=zorder)
        elif box_type == "end":
            patch = FancyBboxPatch((cx - w/2, cy - h/2), w, h, boxstyle="round,pad=0.05,rounding_size=0.25",
                                   facecolor="#fee2e2", edgecolor="#dc2626", lw=1.4, zorder=zorder)
        else:
            patch = FancyBboxPatch((cx - w/2, cy - h/2), w, h, boxstyle="round,pad=0.03,rounding_size=0.08",
                                   facecolor=color_bg, edgecolor=color_edge, lw=1.2, zorder=zorder)
        ax.add_patch(patch)
        
        offset = 0.12 if subtitle else 0
        ax.text(cx, cy + offset, title, ha='center', va='center', fontsize=8.2, fontweight='bold',
                color=text_dark, zorder=zorder+1, linespacing=1.1)
        if subtitle:
            ax.text(cx, cy - 0.16, subtitle, ha='center', va='center', fontsize=6.8,
                    color='#475569', zorder=zorder+1, linespacing=1.1)

    def draw_arrow(x1, y1, x2, y2, color=arrow_color, lw=1.2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", lw=lw, color=color, mutation_scale=10), zorder=5)

    # -------------------------------------------------------------------------
    # BACK-END STEPS (Vertical Top to Bottom)
    # -------------------------------------------------------------------------
    # Step 1: Start
    draw_box(3.8, 15.35, 2.6, 0.6, "Mulai (Start)", box_type="start")

    # Step 2: Input Raw Excel
    draw_box(3.8, 14.2, 5.4, 0.9, "1. Ekstraksi File Mentah POS",
             "Sumber: merchant_transaction.xlsx (10.229 baris)")
    draw_arrow(3.8, 15.05, 3.8, 14.65)

    # Step 3: Raw Layer Ingestion
    draw_box(3.8, 12.85, 5.4, 0.9, "2. Penyimpanan ke Layer Raw",
             "raw.sales_transaction (Jejak audit data asli)")
    draw_arrow(3.8, 13.75, 3.8, 13.3)

    # Step 4: Data Cleaning & Transformation
    draw_box(3.8, 11.3, 5.4, 1.35, "3. Data Cleaning & Transformasi Bisnis",
             "• Standarisasi teks nama produk & format tanggal\n• Eliminasi kolom harga satuan mentah POS yang inkonsisten\n• Pemetaan Kategori Menu Resmi & Fungsi Olahraga\n• Kalkulasi HPP & Profit Bersih (Wawancara Owner)")
    draw_arrow(3.8, 12.4, 3.8, 12.0)

    # Step 5: Staging Layer
    draw_box(3.8, 9.85, 5.4, 0.85, "4. Pemuatan ke Layer Staging",
             "staging.sales_transaction_clean (Data bersih)")
    draw_arrow(3.8, 10.6, 3.8, 10.3)

    # Step 6: Dimensional Modeling (Star Schema)
    draw_box(3.8, 8.4, 5.4, 1.25, "5. Pemodelan Skema Bintang (Star Schema)",
             "• Generate Surrogate Keys: dim_product, dim_payment\n• Generate Waktu & Kalender: dim_date, dim_time\n• Lookup Relasi FK & Muat fact_sales_transaction_item\n  (Measures: Quantity, Total Revenue, HPP, Profit)")
    draw_arrow(3.8, 9.4, 3.8, 9.05)

    # Step 7: Warehouse Load & Integrity Audit
    draw_box(3.8, 6.85, 5.4, 0.95, "6. Pemuatan DW & Audit Integritas",
             "Database PostgreSQL crema_dw\n(Rekonsiliasi 100% Baris, Revenue, & Integritas FK)")
    draw_arrow(3.8, 7.75, 3.8, 7.35)

    # Step 8: Analytic Engine Execution (Apriori & Menu Engineering)
    draw_box(3.8, 5.15, 5.4, 1.55, "7. Eksekusi Engine Analisis Data",
             "• Kueri Agregasi SQL (dimensi x fakta penjualan)\n• Algoritma Apriori: Support, Confidence, Lift (mlxtend)\n• Matriks Kasavana & Smith: 4 Kuadran Menu Matrix\n  (Stars, Plowhorses, Puzzles, Dogs)\n• Perilaku Konsumen: Heatmap Jam Sibuk (Peak Hours)")
    draw_arrow(3.8, 6.35, 3.8, 5.95)

    # Arrow from BE Analytics to FE Web App!
    ax.plot([6.5, 7.25, 7.25], [5.15, 5.15, 14.65], color=border_be, lw=1.4, ls="--")
    draw_arrow(7.25, 14.65, 8.0, 14.65, color=border_be, lw=1.4)
    ax.text(7.25, 9.9, "Data Mart\n& Kueri SQL", ha='center', va='center', fontsize=6.8,
            fontweight='bold', color='#1d4ed8', bbox=dict(boxstyle="round,pad=0.2", fc="#ffffff", ec="#93c5fd"))

    # -------------------------------------------------------------------------
    # FRONT-END STEPS (Vertical Top to Bottom)
    # -------------------------------------------------------------------------
    # Step 1 FE: Streamlit App Initialization
    draw_box(10.7, 14.65, 5.4, 0.9, "1. Inisialisasi Antarmuka Web Streamlit",
             "Loading konfigurasi UI, tema gelap, & koneksi DB", is_fe=True)

    # Step 2 FE: User Interactive Filtering
    draw_box(10.7, 13.25, 5.4, 1.1, "2. Input Filter Interaktif (Sidebar)",
             "Pengguna menentukan parameter analisis:\n• Rentang Tanggal | Kategori Menu | Kanal Pembayaran\n• Opsi Inklusi / Eksklusi Transaksi Manual Kasir", is_fe=True)
    draw_arrow(10.7, 14.2, 10.7, 13.8)

    # Step 3 FE: Rendering Overview & KPI Scorecards
    draw_box(10.7, 11.75, 5.4, 1.1, "3. Visualisasi KPI Performa Penjualan",
             "• Metric Cards: Total Revenue, Orders, AOV, Basket Size\n• Visualisasi Tren Omzet Harian & Perbandingan Periode\n• Analisis Pembagian Penjualan Weekday vs Weekend", is_fe=True)
    draw_arrow(10.7, 12.7, 10.7, 12.3)

    # Step 4 FE: Rendering Menu Matrix & Pareto
    draw_box(10.7, 10.15, 5.4, 1.25, "4. Visualisasi Matriks Menu Engineering",
             "• Scatter Plot Interaktif 4 Kuadran Kasavana & Smith\n• Identifikasi Menu Bintang (Stars) & Menu Lemah (Dogs)\n• Kurva Analisis Pareto (Prinsip 80/20 Kontribusi Menu)\n• Klasifikasi Pergerakan Item (Fast vs Slow Moving)", is_fe=True)
    draw_arrow(10.7, 11.2, 10.7, 10.8)

    # Step 5 FE: Rendering Market Basket Analysis & Customer Insight
    draw_box(10.7, 8.5, 5.4, 1.2, "5. Visualisasi Asosiasi & Pola Pelanggan",
             "• Tabel Interaktif Aturan Asosiasi (Support, Conf, Lift)\n• Temuan Pola Kombinasi Menu yang Sering Dibeli Bersama\n• Heatmap 24 Jam x 7 Hari (Pola Jam & Hari Sibuk)\n• Preferensi Metode Pembayaran (QRIS vs Tunai)", is_fe=True)
    draw_arrow(10.7, 9.5, 10.7, 9.1)

    # Step 6 FE: Decision Center (Prescriptive Recommendations)
    draw_box(10.7, 6.75, 5.4, 1.35, "6. Decision Center (Pusat Rekomendasi)",
             "Penyajian Rekomendasi Strategis Berbasis Data:\n• Rekomendasi Paket Bundling Menu (Kopi + Makanan)\n• Rekomendasi Penyesuaian Harga / Resep Menu Kuadran\n• Strategi Pengaturan Jadwal Shift Barista pada Jam Sibuk", is_fe=True)
    draw_arrow(10.7, 7.9, 10.7, 7.45)

    # Step 7 FE: User Decision Making
    draw_box(10.7, 4.95, 5.4, 1.35, "7. Interaksi & Pengambilan Keputusan",
             "Pengguna Bisnis (Pemilik Usaha & Head Barista):\n• Mengevaluasi kinerja operasional & penjualan berkala\n• Mengambil keputusan strategis menu & promo\n• Ekspor laporan ad-hoc data transaksi", is_fe=True)
    draw_arrow(10.7, 6.05, 10.7, 5.65)

    # Step 8 FE: Selesai (End)
    draw_box(10.7, 3.4, 2.6, 0.6, "Selesai (End)", box_type="end")
    draw_arrow(10.7, 4.25, 10.7, 3.7)

    # Bottom Caption
    ax.text(7.25, 0.75, "Gambar 3.x. Flowchart Keseluruhan Sistem Integrasi Back-End dan Front-End (Dokumentasi Pribadi, 2026)",
            ha='center', va='center', fontsize=11.5, fontweight='bold', color=text_dark)

    output_path1 = "c:/SKRIPSI/crema/system_flowchart.png"
    output_path2 = "C:/Users/ASUS/.gemini/antigravity/brain/b978b1ea-218d-424e-bb58-b052342aecf3/system_flowchart.png"
    plt.savefig(output_path1, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.savefig(output_path2, dpi=300, bbox_inches='tight', facecolor='#ffffff')
    plt.close()
    print("System Flowchart generated successfully!")

if __name__ == "__main__":
    draw_system_flowchart()
