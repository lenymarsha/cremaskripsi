# basket_analysis.py
# Modul Market Basket Analysis (Algoritma Apriori) untuk Crema Coffee Gandaria.
# Menghitung asosiasi pembelian antarproduk, metrik Support, Confidence, Lift, dan bundling.

import math
from collections import Counter
from itertools import combinations
import pandas as pd
import plotly.graph_objects as go

from config import (
    APRIORI_MIN_PAIR_COUNT,
    APRIORI_MIN_SUPPORT,
    APRIORI_MIN_CONFIDENCE,
    APRIORI_MIN_LIFT,
    SEASONAL_MENU_ITEMS,
    DISCONTINUED_MENU_ITEMS,
    COLOR_NETWORK_NODE,
    COLOR_NETWORK_EDGE
)

# Kamus penggabungan varian suhu, topping, dan ukuran menjadi menu hidangan pokok
MBA_PRODUCT_MERGE_MAP = {
    # Suhu (Hot vs Ice)
    "HOT AMERICANO": "Americano (Hot / Ice)",
    "ICE AMERICANO": "Americano (Hot / Ice)",
    "HOT LATTE": "Cafe Latte (Hot / Ice)",
    "ICE LATTE": "Cafe Latte (Hot / Ice)",
    "HOT CAPPUCINO": "Cappuccino (Hot / Ice)",
    "ICE CAPPUCINO": "Cappuccino (Hot / Ice)",
    "HOT KOPSUREN": "Kopsuren (Hot / Ice)",
    "ICE KOPSUREN": "Kopsuren (Hot / Ice)",
    "HOT CHOCOLITE": "Chocolate (Hot / Ice)",
    "ICE CHOCOLITE": "Chocolate (Hot / Ice)",
    "HOT MATCHA": "Matcha (Hot / Ice)",
    "ICE MATCHA": "Matcha (Hot / Ice)",
    "HOT OVALTINE": "Ovaltine (Hot / Ice)",
    "ICE OVALTINE": "Ovaltine (Hot / Ice)",
    "HOT TEA": "Tea (Hot / Ice)",
    "ICE TEA": "Tea (Hot / Ice)",
    "ICE TEA KECIL": "Tea (Hot / Ice)",
    "ICE TEA BESAR": "Tea (Hot / Ice)",
    "ICE LEMON TEA": "Lemon Tea (Hot / Ice)",
    "LEMON TEA HOT": "Lemon Tea (Hot / Ice)",
    "HOT KOPI SUSU CARAMEL": "Caramel Latte (Hot / Ice)",
    "ICE KOPI SUSU CARAMEL": "Caramel Latte (Hot / Ice)",

    # Topping (Telur vs Polos)
    "MIE GORENG/REBUS": "Mie Goreng/Rebus",
    "MIE GORENG/REBUS TELUR": "Mie Goreng/Rebus",
    "TORIMISO": "Torimiso",
    "TORIMISO TELUR": "Torimiso",

    # Porsi / Ukuran Gramasi
    "FRENCH FRIES": "French Fries",
    "FRENCH FRIES 140 GRAM": "French Fries",
    "FRENCH FRIES 200 GRAM": "French Fries",
    "ESPRESSO SINGLE SHOOT": "Espresso",
    "ESPRESSO DOUBLE SHOOT": "Espresso",
    "MINERAL 600ML": "Air Mineral",
    "MINERAL 1,5L": "Air Mineral",

    # Roti Dapur Toast
    "ROTI BAKAR COKLAT": "Roti Bakar",
    "ROTI BAKAR KEJU": "Roti Bakar",
    "ROTI BAKAR SPESIAL COKLAT KEJU": "Roti Bakar",

    # Roti Kemasan
    "ALL ROTI ANEKA RASA": "All Roti Aneka Rasa",

    # Standarisasi menu pelengkap
    "PISANG (MANUAL)": "Pisang",
    "PISANG": "Pisang",
    "KACANG": "Kacang",
    "POCARI/IONESIA": "Pocari/Ionesia",
    "TELUR (MANUAL)": "Half-Time Eggs",
}

# Menu discontinued (dead stock) yang dihentikan permanen
DISCONTINUED_MENU = set(DISCONTINUED_MENU_ITEMS)

# Produk retail pelengkap (add-on) olahragawan
ADD_ON_MENU_ITEMS = {
    "Air Mineral",
    "Pocari/Ionesia",
    "Pisang",
    "All Roti Aneka Rasa",
}

MBA_CATEGORY_OVERRIDE = {
    "Pisang": "Retail / Add-on (Non-Menu)",
}


def merge_menu_variants(df: pd.DataFrame, exclude_seasonal: bool = True) -> pd.DataFrame:
    """Menggabungkan varian menu serupa dan menyaring menu non-reguler (manual, seasonal, discontinued)."""
    if df.empty:
        return df

    clean_names = df["product_name"].astype(str).str.strip().str.upper()
    is_manual = (
        clean_names.isin(["INPUT MANUAL", "INPUT_MANUAL"])
        | df["product_name"].astype(str).str.endswith("(MANUAL)")
    )
    if exclude_seasonal:
        is_seasonal = clean_names.isin(SEASONAL_MENU_ITEMS)
    else:
        is_seasonal = pd.Series(False, index=df.index)
    is_discontinued = clean_names.isin(DISCONTINUED_MENU)

    # Saring baris non-reguler
    filtered_df = df[~is_manual & ~is_seasonal & ~is_discontinued].copy()
    filtered_df["product_name"] = filtered_df["product_name"].astype(str).str.strip()
    filtered_df["product_name"] = filtered_df["product_name"].map(lambda x: MBA_PRODUCT_MERGE_MAP.get(x, x))

    if "product_category" in filtered_df.columns:
        filtered_df["product_category"] = filtered_df.apply(
            lambda r: MBA_CATEGORY_OVERRIDE.get(r["product_name"], r["product_category"]),
            axis=1
        )
    return filtered_df


def mine_association_rules(
    raw_df: pd.DataFrame = None,
    min_support: float = APRIORI_MIN_SUPPORT,
    min_confidence: float = APRIORI_MIN_CONFIDENCE,
    min_lift: float = APRIORI_MIN_LIFT,
    min_pair_count: int = APRIORI_MIN_PAIR_COUNT,
    transactions_df: pd.DataFrame = None,
    exclude_seasonal: bool = True,
    **kwargs
):
    """
    Menghitung aturan asosiasi Apriori 2-itemset (Support, Confidence, Lift)
    berdasarkan transaksi struk belanja multi-item (keranjang >= 2 produk).
    """
    if raw_df is None and transactions_df is not None:
        raw_df = transactions_df
    if raw_df is None or raw_df.empty:
        return pd.DataFrame(), 0, {}

    clean_df = merge_menu_variants(raw_df, exclude_seasonal=exclude_seasonal)
    if clean_df.empty:
        return pd.DataFrame(), 0, {}

    # Buat kamus pemetaan kategori produk
    category_map = {}
    if "product_category" in clean_df.columns:
        category_map = dict(zip(clean_df["product_name"], clean_df["product_category"]))

    # Kelompokkan produk unik per transaksi
    baskets = []
    grouped_orders = clean_df.groupby("id_transaksi")["product_name"]
    for _, menu_items in grouped_orders:
        unique_items = sorted(list(set(menu_items)))
        baskets.append(unique_items)

    total_orders = len(baskets)
    # Saring hanya transaksi dengan minimal 2 produk berbeda
    multi_baskets = [b for b in baskets if len(b) >= 2]
    total_multi_orders = len(multi_baskets)

    if total_multi_orders == 0:
        return pd.DataFrame(), total_orders, category_map

    # Hitung frekuensi kemunculan produk tunggal dan pasangan produk
    count_item_multi = Counter()
    count_pair = Counter()

    for basket in multi_baskets:
        for item in basket:
            count_item_multi[item] += 1
        for item_a, item_b in combinations(basket, 2):
            count_pair[(item_a, item_b)] += 1

    association_rules = []

    # Evaluasi setiap pasangan produk yang memenuhi ambang batas minimum
    for (item_a, item_b), count_ab in count_pair.items():
        if count_ab < min_pair_count:
            continue

        support_ab = count_ab / total_multi_orders
        if support_ab < min_support:
            continue

        count_a = count_item_multi[item_a]
        count_b = count_item_multi[item_b]

        # Nilai harapan jika kedua produk independen
        expected_ab = (count_a * count_b) / total_multi_orders
        lift_ab = count_ab / expected_ab if expected_ab > 0 else 0.0

        # Ambil hanya pasangan dengan korelasi positif (Lift > min_lift)
        if lift_ab <= min_lift:
            continue

        # Evaluasi A -> B
        conf_a_b = (count_ab / count_a) if count_a > 0 else 0.0
        if conf_a_b >= min_confidence:
            association_rules.append({
                "antecedent": item_a,
                "consequent": item_b,
                "count_ab": count_ab,
                "pair_count": count_ab,
                "support": support_ab,
                "support_pct": support_ab * 100,
                "confidence": conf_a_b,
                "confidence_pct": conf_a_b * 100,
                "lift": lift_ab
            })

        # Evaluasi B -> A
        conf_b_a = (count_ab / count_b) if count_b > 0 else 0.0
        if conf_b_a >= min_confidence:
            association_rules.append({
                "antecedent": item_b,
                "consequent": item_a,
                "count_ab": count_ab,
                "pair_count": count_ab,
                "support": support_ab,
                "support_pct": support_ab * 100,
                "confidence": conf_b_a,
                "confidence_pct": conf_b_a * 100,
                "lift": lift_ab
            })

    rules_df = pd.DataFrame(association_rules)
    if not rules_df.empty:
        # Urutkan berdasarkan Lift tertinggi, lalu Confidence dan Support
        rules_df = rules_df.sort_values(
            by=["lift", "confidence", "support"],
            ascending=[False, False, False]
        ).reset_index(drop=True)

    return rules_df, total_multi_orders, category_map


def filter_rules_by_category(rules_df: pd.DataFrame, category_map: dict = None, selected_categories: list = None, product_category_map: dict = None) -> pd.DataFrame:
    """Menyaring aturan asosiasi yang memuat minimal satu produk dari kategori terpilih."""
    if category_map is None and product_category_map is not None:
        category_map = product_category_map
    if category_map is None:
        category_map = {}

    if rules_df.empty or not selected_categories:
        return rules_df

    category_set = set(selected_categories)
    valid_rows = []

    for _, row in rules_df.iterrows():
        cat_left = category_map.get(row["antecedent"], "")
        cat_right = category_map.get(row["consequent"], "")

        # Jika salah satu produk termasuk dalam kategori yang dipilih
        if (cat_left in category_set) or (cat_right in category_set):
            valid_rows.append(True)
        else:
            valid_rows.append(False)

    return rules_df[valid_rows].reset_index(drop=True)


def is_different_dish(item_a: str, item_b: str) -> bool:
    """Memeriksa apakah dua menu merupakan hidangan yang berbeda, bukan variasi langsung."""
    name_a = str(item_a).upper().strip()
    name_b = str(item_b).upper().strip()
    if (name_a in name_b) or (name_b in name_a):
        return False
    return True


def generate_bundling_recommendations(rules_df: pd.DataFrame) -> list:
    """
    Menghasilkan 3 rekomendasi paket bundling terbaik:
    1. Korelasi Terkuat (Highest Lift)
    2. Kepastian Tertinggi (Highest Confidence)
    3. Paling Sering Terjadi (Highest Support)
    """
    if rules_df.empty:
        return []

    # Saring agar rekomendasi tidak memadukan menu varian sejenis
    distinct_dishes = []
    for _, row in rules_df.iterrows():
        if is_different_dish(row["antecedent"], row["consequent"]):
            distinct_dishes.append(row)

    source_df = pd.DataFrame(distinct_dishes) if len(distinct_dishes) >= 3 else rules_df.copy()

    recommendations = []
    used_pairs = set()

    # 1. Paket Korelasi Terkuat (Highest Lift)
    df_lift = source_df.sort_values(by="lift", ascending=False)
    for _, row in df_lift.iterrows():
        pair = tuple(sorted([row["antecedent"], row["consequent"]]))
        if pair not in used_pairs:
            used_pairs.add(pair)
            recommendations.append({
                "type": "Kombinasi Korelasi Terkuat (Highest Lift)",
                "antecedent": row["antecedent"],
                "consequent": row["consequent"],
                "support": row["support"],
                "confidence": row["confidence"],
                "lift": row["lift"],
                "count_ab": row["count_ab"],
                "desc": "Saran promo: Paket hemat camilan pelengkap saat pelanggan memesan di kasir."
            })
            break

    # 2. Paket Kepastian Tertinggi (Highest Confidence)
    df_conf = source_df.sort_values(by=["confidence", "lift"], ascending=[False, False])
    for _, row in df_conf.iterrows():
        pair = tuple(sorted([row["antecedent"], row["consequent"]]))
        if pair not in used_pairs:
            used_pairs.add(pair)
            recommendations.append({
                "type": "Kombinasi Kepastian Tertinggi (Highest Confidence)",
                "antecedent": row["antecedent"],
                "consequent": row["consequent"],
                "support": row["support"],
                "confidence": row["confidence"],
                "lift": row["lift"],
                "count_ab": row["count_ab"],
                "desc": "Saran promo: Upselling bundling sarapan/snack hemat untuk menaikkan nilai belanja (AOV)."
            })
            break

    # 3. Paket Paling Sering Terjadi (Highest Support)
    df_supp = source_df.sort_values(by=["support", "lift"], ascending=[False, False])
    for _, row in df_supp.iterrows():
        pair = tuple(sorted([row["antecedent"], row["consequent"]]))
        if pair not in used_pairs:
            used_pairs.add(pair)
            recommendations.append({
                "type": "Kombinasi Paling Populer (Highest Support)",
                "antecedent": row["antecedent"],
                "consequent": row["consequent"],
                "support": row["support"],
                "confidence": row["confidence"],
                "lift": row["lift"],
                "count_ab": row["count_ab"],
                "desc": "Saran promo: Paket kombo andalan kasir memadukan makanan favorit dan minuman signature."
            })
            break

    return recommendations


def build_network_graph(top_rules_df: pd.DataFrame) -> go.Figure:
    """Membuat visualisasi grafik jejaring hubungan antarproduk (Plotly)."""
    fig = go.Figure()
    if top_rules_df.empty:
        return fig

    rules_top = top_rules_df.head(10)
    all_menus = sorted(list(set(rules_top["antecedent"]).union(set(rules_top["consequent"]))))
    total_menus = len(all_menus)

    # Letakkan titik menu melingkar secara teratur
    positions = {}
    for idx, menu in enumerate(all_menus):
        angle = 2 * math.pi * idx / total_menus
        positions[menu] = (math.cos(angle), math.sin(angle))

    lift_min = rules_top["lift"].min()
    lift_max = rules_top["lift"].max()
    lift_range = (lift_max - lift_min) if lift_max > lift_min else 1.0

    # Gambar garis penghubung antarproduk
    for _, row in rules_top.iterrows():
        x0, y0 = positions[row["antecedent"]]
        x1, y1 = positions[row["consequent"]]

        percent = (row["lift"] - lift_min) / lift_range
        line_width = 1.5 + (percent * 4.5)

        fig.add_trace(go.Scatter(
            x=[x0, x1],
            y=[y0, y1],
            mode="lines",
            line=dict(color=COLOR_NETWORK_EDGE, width=line_width),
            hoverinfo="text",
            text=f"{row['antecedent']} ➔ {row['consequent']}<br>Lift: {row['lift']:.2f}x | Conf: {row['confidence']*100:.1f}%",
            showlegend=False
        ))

    # Gambar titik produk
    node_x = [positions[m][0] for m in all_menus]
    node_y = [positions[m][1] for m in all_menus]

    involved_menus = list(rules_top["antecedent"]) + list(rules_top["consequent"])
    menu_freq = Counter(involved_menus)
    marker_sizes = [18 + (menu_freq[m] * 4) for m in all_menus]

    fig.add_trace(go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=all_menus,
        textposition="top center",
        textfont=dict(size=11, color="#0F172A", family="sans-serif"),
        marker=dict(
            size=marker_sizes,
            color=COLOR_NETWORK_NODE,
            line=dict(width=2, color="#FFFFFF")
        ),
        hoverinfo="text",
        hovertext=[f"<b>{m}</b><br>Frekuensi Asosiasi: {menu_freq[m]} aturan" for m in all_menus],
        showlegend=False
    ))

    fig.update_layout(
        height=380,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF"
    )
    return fig
