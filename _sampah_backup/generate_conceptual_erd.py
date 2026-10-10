import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np

def draw_conceptual_model():
    fig, ax = plt.subplots(figsize=(10, 8.5), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.5)
    ax.axis('off')

    line_color = '#1e293b'
    text_color = '#0f172a'
    box_bg = '#ffffff'
    header_bg = '#f1f5f9'
    fact_header_bg = '#e2e8f0'
    grid_color = '#f8fafc'

    # Background subtle grid
    for gx in np.arange(0.5, 9.5, 0.5):
        ax.plot([gx, gx], [0.3, 8.2], color=grid_color, lw=0.5, zorder=0)
    for gy in np.arange(0.3, 8.2, 0.5):
        ax.plot([0.5, 9.5], [gy, gy], color=grid_color, lw=0.5, zorder=0)

    # Frame outer
    ax.add_patch(Rectangle((0.4, 0.3), 9.2, 7.9, fill=False, edgecolor='#cbd5e1', lw=1.2, zorder=1))

    # Helper: draw table box
    def draw_entity_box(cx, cy, w, h_head, h_body, title, rows, is_fact=False):
        total_h = h_head + h_body
        y_bottom = cy - total_h / 2
        y_split = y_bottom + h_body
        y_top = cy + total_h / 2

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

        # Vertical line between key type and attribute name (if rows exist)
        key_col_w = 0.55
        x_key_line = cx - w/2 + key_col_w
        if rows:
            ax.plot([x_key_line, x_key_line], [y_bottom, y_split], color=line_color, lw=1.0, zorder=3)

            # Rows text
            n_rows = len(rows)
            row_h = h_body / n_rows
            for i, (k_type, attr_name) in enumerate(rows):
                ry = y_split - (i + 0.5) * row_h
                # Key label
                ax.text(cx - w/2 + key_col_w/2, ry, k_type, ha='center', va='center', 
                        fontsize=7.8, fontweight='bold', color='#0f172a' if k_type == 'PK' else '#475569', zorder=4)
                # Attr label
                ax.text(x_key_line + 0.15, ry, attr_name, ha='left', va='center', 
                        fontsize=8.0, color=text_color, zorder=4)

    # -------------------------------------------------------------
    # 1. ENTITY COORDINATES (Star Schema Layout)
    # -------------------------------------------------------------
    # Center: fact_sales
    xf, yf = 5.0, 4.35
    draw_entity_box(xf, yf, 2.6, 0.45, 1.75, "fact_sales", [
        ("PK", "sales_item_id"),
        ("FK", "date_id"),
        ("FK", "time_id"),
        ("FK", "product_id"),
        ("FK", "payment_id"),
    ], is_fact=True)

    # Top-Left: dim_time
    xt, yt = 1.9, 7.05
    draw_entity_box(xt, yt, 2.1, 0.45, 0.45, "dim_time", [
        ("PK", "time_id")
    ])

    # Top-Right: dim_payment
    xp, yp = 8.1, 7.05
    draw_entity_box(xp, yp, 2.2, 0.45, 0.45, "dim_payment", [
        ("PK", "payment_id")
    ])

    # Bottom-Left: dim_date
    xd, yd = 1.9, 1.65
    draw_entity_box(xd, yd, 2.1, 0.45, 0.45, "dim_date", [
        ("PK", "date_id")
    ])

    # Bottom-Right: dim_product
    xpr, ypr = 8.1, 1.65
    draw_entity_box(xpr, ypr, 2.2, 0.45, 0.45, "dim_product", [
        ("PK", "product_id")
    ])

    # -------------------------------------------------------------
    # 2. CONNECTING RELATIONSHIP LINES WITH CARDINALITY (1 : N)
    # -------------------------------------------------------------
    def draw_rel_line(x1, y1, x2, y2, card1="1", card2="N"):
        # Draw clean line
        ax.plot([x1, x2], [y1, y2], color=line_color, lw=1.3, zorder=3)
        
        # Arrowhead towards fact or dimension
        ax.annotate("", xy=(x1, y1), xytext=(x2, y2),
                    arrowprops=dict(arrowstyle="-|>", lw=1.2, color=line_color, mutation_scale=10), zorder=4)

        # Calculate offset positions for cardinality labels
        # p_dim near (x1, y1), p_fact near (x2, y2)
        dx = x2 - x1
        dy = y2 - y1
        dist = np.hypot(dx, dy)
        ux, uy = dx / dist, dy / dist

        # Perpendicular normal
        nx, ny = -uy, ux

        p1_x = x1 + ux * 0.35 + nx * 0.18
        p1_y = y1 + uy * 0.35 + ny * 0.18
        p2_x = x2 - ux * 0.40 + nx * 0.18
        p2_y = y2 - uy * 0.40 + ny * 0.18

        ax.text(p1_x, p1_y, card1, ha='center', va='center', fontsize=9.0, fontweight='bold', color='#1d4ed8', zorder=5)
        ax.text(p2_x, p2_y, card2, ha='center', va='center', fontsize=9.0, fontweight='bold', color='#b91c1c', zorder=5)

    # Line: fact_sales to dim_time (Top-Left)
    draw_rel_line(xt + 1.05, yt - 0.45/2, xf - 1.3, yf + 1.1, card1="1", card2="N")

    # Line: fact_sales to dim_payment (Top-Right)
    draw_rel_line(xp - 1.1, yp - 0.45/2, xf + 1.3, yf + 1.1, card1="1", card2="N")

    # Line: fact_sales to dim_date (Bottom-Left)
    draw_rel_line(xd + 1.05, yd + 0.45/2, xf - 1.3, yf - 1.1, card1="1", card2="N")

    # Line: fact_sales to dim_product (Bottom-Right)
    draw_rel_line(xpr - 1.1, ypr + 0.45/2, xf + 1.3, yf - 1.1, card1="1", card2="N")

    # Caption at bottom
    ax.text(5.0, 0.6, "Gambar 2.x Model Data Konseptual (Conceptual Data Model) Skema Bintang", 
            ha='center', va='center', fontsize=10.5, fontweight='bold', color=text_color)

    plt.tight_layout()
    plt.savefig('c:/SKRIPSI/crema/conceptual_data_model.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Conceptual Data Model diagram generated successfully!")

if __name__ == '__main__':
    draw_conceptual_model()
