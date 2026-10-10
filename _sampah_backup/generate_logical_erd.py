import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Rectangle
import numpy as np

def draw_logical_model():
    # Figure setup: wide enough for fact_sales in center and dimensions on sides
    fig, ax = plt.subplots(figsize=(12, 11), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 11)
    ax.axis('off')

    line_color = '#1e293b'
    text_color = '#0f172a'
    box_bg = '#ffffff'
    header_bg = '#f1f5f9'
    fact_header_bg = '#e2e8f0'
    grid_color = '#f8fafc'

    # Background subtle grid
    for gx in np.arange(0.5, 11.5, 0.5):
        ax.plot([gx, gx], [0.3, 10.7], color=grid_color, lw=0.5, zorder=0)
    for gy in np.arange(0.3, 10.7, 0.5):
        ax.plot([0.5, 11.5], [gy, gy], color=grid_color, lw=0.5, zorder=0)

    # Frame outer
    ax.add_patch(Rectangle((0.4, 0.3), 11.2, 10.4, fill=False, edgecolor='#cbd5e1', lw=1.2, zorder=1))

    # Helper: draw table box
    def draw_entity_box(cx, cy, w, h_head, h_body, title, rows, is_fact=False):
        total_h = h_head + h_body
        y_bottom = cy - total_h / 2
        y_split = y_bottom + h_body

        # Outer border
        ax.add_patch(Rectangle((cx - w/2, y_bottom), w, total_h, 
                               facecolor=box_bg, edgecolor=line_color, lw=1.3, zorder=2))
        # Header box
        ax.add_patch(Rectangle((cx - w/2, y_split), w, h_head, 
                               facecolor=fact_header_bg if is_fact else header_bg, 
                               edgecolor=line_color, lw=1.3, zorder=3))
        # Header text
        ax.text(cx, y_split + h_head/2, title, ha='center', va='center', 
                fontsize=9.5, fontweight='bold', color=text_color, zorder=4)

        # Vertical line between key type and attribute name
        key_col_w = 0.65
        x_key_line = cx - w/2 + key_col_w
        ax.plot([x_key_line, x_key_line], [y_bottom, y_split], color=line_color, lw=1.0, zorder=3)

        # Rows text
        n_rows = len(rows)
        row_h = h_body / n_rows
        for i, (k_type, attr_name) in enumerate(rows):
            ry = y_split - (i + 0.5) * row_h
            # Key label
            k_col = '#1d4ed8' if k_type == 'PK' else ('#b91c1c' if k_type == 'FK' else '#64748b')
            ax.text(cx - w/2 + key_col_w/2, ry, k_type, ha='center', va='center', 
                    fontsize=8.0, fontweight='bold', color=k_col, zorder=4)
            # Attr label
            ax.text(x_key_line + 0.15, ry, attr_name, ha='left', va='center', 
                    fontsize=8.2, color=text_color, zorder=4)

    # -------------------------------------------------------------
    # 1. ENTITY COORDINATES (Logical Star Schema)
    # -------------------------------------------------------------
    # Center: fact_sales (13 rows)
    # rows: sales_item_id (PK), id_transaksi, date_id (FK), time_id (FK), product_id (FK), payment_id (FK),
    # quantity, unit_price, subtotal_revenue, subtotal_cogs, gross_profit, is_manual_price, is_manual_name
    xf, yf = 6.0, 5.5
    draw_entity_box(xf, yf, 3.2, 0.45, 4.4, "fact_sales", [
        ("PK", "sales_item_id"),
        ("", "id_transaksi"),
        ("FK", "date_id"),
        ("FK", "time_id"),
        ("FK", "product_id"),
        ("FK", "payment_id"),
        ("", "quantity"),
        ("", "unit_price"),
        ("", "subtotal_revenue"),
        ("", "subtotal_cogs"),
        ("", "gross_profit"),
        ("", "is_manual_price"),
        ("", "is_manual_name"),
    ], is_fact=True)

    # Top-Left: dim_time (3 rows)
    xt, yt = 2.0, 8.8
    draw_entity_box(xt, yt, 2.7, 0.45, 1.2, "dim_time", [
        ("PK", "time_id"),
        ("", "hour"),
        ("", "time_of_day"),
    ])

    # Top-Right: dim_payment (3 rows)
    xp, yp = 10.0, 8.8
    draw_entity_box(xp, yp, 2.8, 0.45, 1.2, "dim_payment", [
        ("PK", "payment_id"),
        ("", "payment_method"),
        ("", "payment_category"),
    ])

    # Bottom-Left: dim_date (9 rows)
    xd, yd = 2.0, 3.2
    draw_entity_box(xd, yd, 2.7, 0.45, 3.2, "dim_date", [
        ("PK", "date_id"),
        ("", "full_date"),
        ("", "year"),
        ("", "month"),
        ("", "month_name"),
        ("", "day"),
        ("", "day_name"),
        ("", "day_of_week"),
        ("", "is_weekend"),
    ])

    # Bottom-Right: dim_product (6 rows)
    xpr, ypr = 10.0, 3.2
    draw_entity_box(xpr, ypr, 2.8, 0.45, 2.2, "dim_product", [
        ("PK", "product_id"),
        ("", "product_name"),
        ("", "category"),
        ("", "catalog_price"),
        ("", "hpp_estimate"),
        ("", "unit_margin"),
    ])

    # -------------------------------------------------------------
    # 2. CONNECTING RELATIONSHIP LINES WITH CARDINALITY (1 : N)
    # -------------------------------------------------------------
    # Helper for line + cardinality
    def connect_dim_fact(x_dim, y_dim, x_f, y_f, label_dim_pos, label_fact_pos):
        ax.plot([x_dim, x_f], [y_dim, y_f], color=line_color, lw=1.3, zorder=3)
        # Arrow pointing to dimension (FK -> PK reference)
        ax.annotate("", xy=(x_dim, y_dim), xytext=(x_f, y_f),
                    arrowprops=dict(arrowstyle="-|>", lw=1.2, color=line_color, mutation_scale=10), zorder=4)
        # 1 at dimension side
        ax.text(label_dim_pos[0], label_dim_pos[1], "1", ha='center', va='center', 
                fontsize=9.5, fontweight='bold', color='#1d4ed8', zorder=5)
        # N at fact side
        ax.text(label_fact_pos[0], label_fact_pos[1], "N", ha='center', va='center', 
                fontsize=9.5, fontweight='bold', color='#b91c1c', zorder=5)

    # 1. dim_time (Top-Left) -> fact_sales
    # dim_time bottom-right corner: x = 2.0 + 1.35 = 3.35, y = 8.8 - 0.825 = 7.975
    # fact_sales top-left corner: x = 6.0 - 1.6 = 4.4, y = 5.5 + 2.425 = 7.925 -> connect to top-left edge
    connect_dim_fact(3.35, 8.2, 4.4, 7.2, 
                     label_dim_pos=(3.6, 8.25), 
                     label_fact_pos=(4.2, 7.35))

    # 2. dim_payment (Top-Right) -> fact_sales
    # dim_payment bottom-left corner: x = 10.0 - 1.4 = 8.6, y = 8.8 - 0.825 = 7.975
    # fact_sales top-right: x = 6.0 + 1.6 = 7.6, y = 7.2
    connect_dim_fact(8.6, 8.2, 7.6, 7.2, 
                     label_dim_pos=(8.35, 8.25), 
                     label_fact_pos=(7.8, 7.35))

    # 3. dim_date (Bottom-Left) -> fact_sales
    # dim_date top-right corner: x = 2.0 + 1.35 = 3.35, y = 3.2 + 1.825 = 5.025
    # fact_sales bottom-left: x = 4.4, y = 4.2
    connect_dim_fact(3.35, 4.8, 4.4, 4.0, 
                     label_dim_pos=(3.6, 4.75), 
                     label_fact_pos=(4.15, 3.85))

    # 4. dim_product (Bottom-Right) -> fact_sales
    # dim_product top-left corner: x = 10.0 - 1.4 = 8.6, y = 3.2 + 1.325 = 4.525
    # fact_sales bottom-right: x = 7.6, y = 4.0
    connect_dim_fact(8.6, 4.5, 7.6, 4.0, 
                     label_dim_pos=(8.35, 4.55), 
                     label_fact_pos=(7.85, 3.85))

    # Caption at bottom
    ax.text(6.0, 0.65, "Gambar 2.x Model Data Logikal (Logical Data Model) Skema Bintang", 
            ha='center', va='center', fontsize=11, fontweight='bold', color=text_color)

    plt.tight_layout()
    plt.savefig('c:/SKRIPSI/crema/logical_data_model.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Logical Data Model diagram generated successfully!")

if __name__ == '__main__':
    draw_logical_model()
