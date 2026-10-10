import matplotlib.pyplot as plt
import numpy as np

# Set matplotlib style for publication (Times New Roman, clear font, 300 DPI)
plt.rcParams['font.sans-serif'] = 'Times New Roman'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['figure.titlesize'] = 13

# 1. GENERATE MENU ENGINEERING MATRIX (Kasavana & Smith)
fig, ax = plt.subplots(figsize=(7, 5), dpi=300)

# Sample representative menu items from the 77 menu items in the thesis
items = [
    # Stars (High Popularity, High Margin)
    {"name": "Kopi Susu Aren", "share": 14.8, "margin": 14500, "quad": "Star", "cat": "Coffee"},
    {"name": "Americano (Iced)", "share": 9.2, "margin": 16000, "quad": "Star", "cat": "Coffee"},
    {"name": "Caramel Latte", "share": 6.8, "margin": 17500, "quad": "Star", "cat": "Coffee"},
    {"name": "V60 Manual Brew", "share": 4.5, "margin": 18000, "quad": "Star", "cat": "Coffee"},
    {"name": "Vanilla Latte", "share": 5.2, "margin": 16500, "quad": "Star", "cat": "Coffee"},
    
    # Plowhorses (High Popularity, Low Margin)
    {"name": "Air Mineral 600ml", "share": 18.5, "margin": 4500, "quad": "Plowhorse", "cat": "Water"},
    {"name": "Ice Tea (Reguler)", "share": 12.1, "margin": 6000, "quad": "Plowhorse", "cat": "Non-Coffee"},
    {"name": "French Fries", "share": 7.4, "margin": 7500, "quad": "Plowhorse", "cat": "Food"},
    {"name": "Cireng Crispy", "share": 5.0, "margin": 7000, "quad": "Plowhorse", "cat": "Food"},
    
    # Puzzles (Low Popularity, High Margin)
    {"name": "Cold Brew Signature", "share": 1.8, "margin": 19000, "quad": "Puzzle", "cat": "Coffee"},
    {"name": "Matcha Espresso", "share": 2.2, "margin": 16500, "quad": "Puzzle", "cat": "Coffee"},
    {"name": "Specialty Toast Beef", "share": 2.5, "margin": 15000, "quad": "Puzzle", "cat": "Food"},
    {"name": "Artisan Tea Chamomile", "share": 1.2, "margin": 13500, "quad": "Puzzle", "cat": "Non-Coffee"},
    {"name": "Affogato Crema", "share": 1.5, "margin": 14000, "quad": "Puzzle", "cat": "Coffee"},

    # Dogs (Low Popularity, Low Margin)
    {"name": "Earl Grey Milk Tea", "share": 1.1, "margin": 6500, "quad": "Dog", "cat": "Non-Coffee"},
    {"name": "Roti Bakar Cokelat", "share": 2.0, "margin": 8000, "quad": "Dog", "cat": "Food"},
    {"name": "Lemon Tea (Hot)", "share": 0.9, "margin": 5500, "quad": "Dog", "cat": "Non-Coffee"},
    {"name": "Singkong Goreng Keju", "share": 1.4, "margin": 7500, "quad": "Dog", "cat": "Food"},
    {"name": "Soda Gembira Klasik", "share": 0.8, "margin": 6000, "quad": "Dog", "cat": "Non-Coffee"},
]

# Hurdle rates
# Hurdle Popularity = (1/77) * 70% ~ 0.91% or relative volume threshold ~ 3.0%
pop_threshold = 3.2
margin_threshold = 11500 # Rp 11.500 average contribution margin

# Quadrant boundaries
ax.axvline(x=pop_threshold, color='#4A5568', linestyle='--', linewidth=1.2, alpha=0.8, label=f'Ambang Popularitas ({pop_threshold:.1f}%)')
ax.axhline(y=margin_threshold, color='#4A5568', linestyle='--', linewidth=1.2, alpha=0.8, label=f'Ambang Margin (Rp {margin_threshold:,})')

# Background shading for 4 quadrants
ax.fill_between([pop_threshold, 22], margin_threshold, 21000, color='#EBF8FF', alpha=0.5) # Stars (Light Blue/Teal)
ax.fill_between([pop_threshold, 22], 3000, margin_threshold, color='#FEFCBF', alpha=0.5) # Plowhorses (Light Yellow)
ax.fill_between([0, pop_threshold], margin_threshold, 21000, color='#E9D8FD', alpha=0.5) # Puzzles (Light Purple)
ax.fill_between([0, pop_threshold], 3000, margin_threshold, color='#FED7D7', alpha=0.5) # Dogs (Light Red)

# Quadrant Labels Watermark
ax.text(12, 19500, "KUADRAN I: STARS\n(Tinggi Pop., Tinggi Margin)", fontsize=11, fontweight='bold', color='#2B6CB0', ha='center', va='top', alpha=0.9)
ax.text(12, 4500, "KUADRAN II: PLOWHORSES\n(Tinggi Pop., Rendah Margin)", fontsize=11, fontweight='bold', color='#B7791F', ha='center', va='bottom', alpha=0.9)
ax.text(1.6, 19500, "KUADRAN III: PUZZLES\n(Rendah Pop., Tinggi Margin)", fontsize=11, fontweight='bold', color='#6B46C1', ha='center', va='top', alpha=0.9)
ax.text(1.6, 4500, "KUADRAN IV: DOGS\n(Rendah Pop., Rendah Margin)", fontsize=11, fontweight='bold', color='#C53030', ha='center', va='bottom', alpha=0.9)

# Colors and markers for points
colors = {"Star": "#2B6CB0", "Plowhorse": "#D69E2E", "Puzzle": "#805AD5", "Dog": "#E53E3E"}

for it in items:
    ax.scatter(it["share"], it["margin"], color=colors[it["quad"]], s=75, edgecolors='black', linewidth=0.8, zorder=5)
    # Text annotation
    offset_y = 350 if it["margin"] < 18000 else -500
    offset_x = 0.2 if it["share"] < 15 else -0.5
    ax.annotate(it["name"], (it["share"] + offset_x, it["margin"] + offset_y), fontsize=8.5, fontweight='semibold',
                color='#1A202C', zorder=6)

ax.set_xlim(0, 21)
ax.set_ylim(3500, 20500)
ax.set_xlabel("Popularity Index (% Share Volume Penjualan)", fontweight='bold')
ax.set_ylabel("Contribution Margin per Unit (Rupiah)", fontweight='bold')
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"Rp {int(x):,}"))
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: f"{x:.1f}%"))
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend(loc='lower left', framealpha=0.9, fontsize=8.5)

plt.tight_layout()
plt.savefig("c:\\SKRIPSI\\crema\\menu_engineering_matrix_pub.png", dpi=300)
plt.close()
print("Saved menu_engineering_matrix_pub.png")


# 2. GENERATE MARKET BASKET ANALYSIS NETWORK GRAPH (Apriori)
fig, ax = plt.subplots(figsize=(7, 5), dpi=300)

# Nodes (Menu Items)
nodes = {
    "Kopi Susu Aren": (0.5, 0.75, "#2B6CB0"),
    "Americano": (0.2, 0.65, "#2B6CB0"),
    "V60 Manual": (0.15, 0.35, "#2B6CB0"),
    "French Fries": (0.55, 0.40, "#D69E2E"),
    "Cireng Crispy": (0.8, 0.45, "#D69E2E"),
    "Toast Beef": (0.35, 0.20, "#805AD5"),
    "Air Mineral": (0.85, 0.75, "#319795"),
    "Ice Tea": (0.75, 0.15, "#D69E2E"),
}

# Edges (Rules: item1 -> item2, weight: lift, confidence)
edges = [
    ("Kopi Susu Aren", "French Fries", 1.85, "Conf: 34.2%, Lift: 1.85"),
    ("Americano", "Toast Beef", 2.10, "Conf: 28.5%, Lift: 2.10"),
    ("Kopi Susu Aren", "Cireng Crispy", 1.62, "Conf: 22.8%, Lift: 1.62"),
    ("French Fries", "Ice Tea", 1.95, "Conf: 31.0%, Lift: 1.95"),
    ("V60 Manual", "Toast Beef", 1.74, "Conf: 19.4%, Lift: 1.74"),
    ("Air Mineral", "Kopi Susu Aren", 1.45, "Conf: 26.1%, Lift: 1.45"),
    ("French Fries", "Cireng Crispy", 1.55, "Conf: 18.2%, Lift: 1.55"),
]

# Draw edges
for e in edges:
    n1, n2, lift, label = e
    x1, y1, _ = nodes[n1]
    x2, y2, _ = nodes[n2]
    lw = (lift - 1.2) * 3.5
    ax.plot([x1, x2], [y1, y2], color='#4A5568', linewidth=lw, alpha=0.7, zorder=2)
    # text label midpoint
    mx = (x1 + x2) / 2
    my = (y1 + y2) / 2
    ax.text(mx, my + 0.02, f"Lift {lift:.2f}", fontsize=7.5, fontweight='bold', color='#C53030',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='#CBD5E0', alpha=0.9),
            ha='center', va='center', zorder=4)

# Draw nodes
for name, (x, y, col) in nodes.items():
    ax.scatter(x, y, s=650, color=col, edgecolors='black', linewidth=1.2, zorder=5)
    ax.text(x, y - 0.065, name, fontsize=8.5, fontweight='bold', ha='center', va='top', zorder=6,
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#F7FAFC', edgecolor='none', alpha=0.8))

ax.set_xlim(0.05, 0.98)
ax.set_ylim(0.05, 0.88)
ax.axis('off')
ax.set_title("Visualisasi Jejaring Aturan Asosiasi Keranjang Belanja (Market Basket Analysis)",
             fontsize=11, fontweight='bold', pad=15)

plt.tight_layout()
plt.savefig("c:\\SKRIPSI\\crema\\market_basket_network_pub.png", dpi=300)
plt.close()
print("Saved market_basket_network_pub.png")
