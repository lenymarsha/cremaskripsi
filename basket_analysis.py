# ==============================================================================
# MODUL MARKET BASKET ANALYSIS (ALGORITMA APRIORI) - CREMA COFFEE GANDARIA
# Kode disederhanakan: Menggunakan logika dasar, perulangan jelas, dan tanpa lambda rumit.
# ==============================================================================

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


# ==============================================================================
# KAMUS PENGGABUNGAN MENU VARIAN KHUSUS MARKET BASKET ANALYSIS (MBA)
# ==============================================================================
MBA_PRODUCT_MERGE_MAP = {
    # 1. Kelompok Suhu (Hot vs Ice) -> Digabung dengan label resmi (Hot / Ice)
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

    # 2. Kelompok Topping (Telur vs Polos)
    "MIE GORENG/REBUS": "Mie Goreng/Rebus",
    "MIE GORENG/REBUS TELUR": "Mie Goreng/Rebus",
    "TORIMISO": "Torimiso",
    "TORIMISO TELUR": "Torimiso",

    # 3. Kelompok Porsi / Ukuran Gramasi
    "FRENCH FRIES": "French Fries",
    "FRENCH FRIES 140 GRAM": "French Fries",
    "FRENCH FRIES 200 GRAM": "French Fries",
    "ESPRESSO SINGLE SHOOT": "Espresso",
    "ESPRESSO DOUBLE SHOOT": "Espresso",
    "MINERAL 600ML": "Air Mineral",
    "MINERAL 1,5L": "Air Mineral",

    # 4. Kelompok Roti Bakar (Menu Dapur Toast digabung jadi 1 "Roti Bakar")
    "ROTI BAKAR COKLAT": "Roti Bakar",
    "ROTI BAKAR KEJU": "Roti Bakar",
    "ROTI BAKAR SPESIAL COKLAT KEJU": "Roti Bakar",

    # 5. Roti Kemasan / Aneka Rasa Tetap Mandiri (Menu Aktif Terpisah)
    "ALL ROTI ANEKA RASA": "All Roti Aneka Rasa",

    # 6. Input Manual dan Item Retail yang di-merge / distandarisasi
    "PISANG (MANUAL)": "Pisang",
    "PISANG": "Pisang",
    "KACANG": "Kacang",
    "POCARI/IONESIA": "Pocari/Ionesia",
    "TELUR (MANUAL)": "Half-Time Eggs",
}

# Menu yang dihentikan (discontinued / dead stock)
DISCONTINUED_MENU = set(DISCONTINUED_MENU_ITEMS)

# Daftar produk Add-on / Retail olahragawan (bukan menu racikan F&B dapur/barista)
ADD_ON_MENU_ITEMS = {
    "Air Mineral",
    "Pocari/Ionesia",
    "Pisang",
    "All Roti Aneka Rasa",
}

MBA_CATEGORY_OVERRIDE = {
    "Pisang": "Retail / Add-on (Non-Menu)",
}


def merge_menu_variants(df: pd.DataFrame) -> pd.DataFrame:
    """
    Menggabungkan varian menu serupa (suhu Hot/Ice, topping Telur/Polos, ukuran gramasi)
    menjadi 32 menu hidangan pokok standar untuk Market Basket Analysis,
    serta mengecualikan entri input manual, 11 menu musiman, dan menu discontinued (Kacang).
    """
    if df.empty:
        return df

    pname_clean = df["product_name"].astype(str).str.strip().str.upper()
    is_manual = (
        pname_clean.isin(["INPUT MANUAL", "INPUT_MANUAL"])
        | df["product_name"].astype(str).str.endswith("(MANUAL)")
    )
    is_seasonal = pname_clean.isin(SEASONAL_MENU_ITEMS)
    is_discontinued = pname_clean.isin(DISCONTINUED_MENU)

    filtered = df[~is_manual & ~is_seasonal & ~is_discontinued].copy()
    filtered["product_name"] = filtered["product_name"].astype(str).str.strip()
    filtered["product_name"] = filtered["product_name"].map(lambda x: MBA_PRODUCT_MERGE_MAP.get(x, x))
    if "product_category" in filtered.columns:
        filtered["product_category"] = filtered.apply(
            lambda r: MBA_CATEGORY_OVERRIDE.get(r["product_name"], r["product_category"]),
            axis=1
        )
    return filtered


# ------------------------------------------------------------------------------
# 1. FUNGSI UTAMA: MENAMBANG ATURAN ASOSIASI (APRIORI 2-ITEMSET)
# ------------------------------------------------------------------------------
def mine_association_rules(
    raw_df: pd.DataFrame,
    min_support: float = APRIORI_MIN_SUPPORT,
    min_confidence: float = APRIORI_MIN_CONFIDENCE,
    min_lift: float = APRIORI_MIN_LIFT,
    min_pair_count: int = APRIORI_MIN_PAIR_COUNT
):
    """
    Menghitung aturan asosiasi (Support, Confidence, Lift) dari transaksi struk multi-item.
    Langkah:
    1. Standarisasi varian menu menjadi 32 menu reguler dan filter data non-reguler.
    2. Kelompokkan menu unik per nomor struk.
    3. Saring struk multi-item (basket size >= 2) sebagai basis N_multi.
    4. Hitung frekuensi kemunculan menu dan pasangan menu pada transaksi multi-item.
    5. Evaluasi aturan asosiasi dua arah (A -> B dan B -> A) dengan syarat k >= min_pair_count,
       Support >= min_support, Confidence >= min_confidence, dan Lift > min_lift.
    """
    if raw_df.empty:
        return pd.DataFrame(), 0, {}

    clean_df = merge_menu_variants(raw_df)
    if clean_df.empty:
        return pd.DataFrame(), 0, {}

    # Buat kamus (dictionary) nama menu -> kategori menu
    category_map = {}
    if "product_category" in clean_df.columns:
        category_map = dict(zip(clean_df["product_name"], clean_df["product_category"]))

    # Kelompokkan menu per struk belanja (keranjang / basket)
    baskets = []
    grouped_data = clean_df.groupby("id_transaksi")["product_name"]
    for _, menu_items in grouped_data:
        unique_items = sorted(list(set(menu_items)))
        baskets.append(unique_items)

    total_orders = len(baskets)
    # Saring transaksi multi-item (basket size >= 2)
    multi_baskets = [b for b in baskets if len(b) >= 2]
    total_multi_orders = len(multi_baskets)

    if total_multi_orders == 0:
        return pd.DataFrame(), total_orders, category_map

    # Hitung kemunculan menu tunggal dan pasangan menu pada transaksi multi-item
    count_item_multi = Counter()
    count_pasangan_item = Counter()

    for basket in multi_baskets:
        for item in basket:
            count_item_multi[item] += 1
        for menu_a, menu_b in combinations(basket, 2):
            count_pasangan_item[(menu_a, menu_b)] += 1

    daftar_aturan = []

    for (menu_a, menu_b), count_ab in count_pasangan_item.items():
        if count_ab < min_pair_count:
            continue

        support_ab = count_ab / total_multi_orders
        if support_ab < min_support:
            continue

        count_a = count_item_multi[menu_a]
        count_b = count_item_multi[menu_b]

        expected_ab = (count_a * count_b) / total_multi_orders
        lift_ab = count_ab / expected_ab if expected_ab > 0 else 0.0

        # Hanya ambil pasangan dengan asosiasi positif (Lift > min_lift, default 1.0)
        if lift_ab <= min_lift:
            continue

        # Evaluasi A -> B
        conf_a_ke_b = (count_ab / count_a) if count_a > 0 else 0.0
        if conf_a_ke_b >= min_confidence:
            daftar_aturan.append({
                "antecedent": menu_a,
                "consequent": menu_b,
                "count_ab": count_ab,
                "support": support_ab,
                "support_pct": support_ab * 100,
                "confidence": conf_a_ke_b,
                "confidence_pct": conf_a_ke_b * 100,
                "lift": lift_ab
            })

        # Evaluasi B -> A
        conf_b_ke_a = (count_ab / count_b) if count_b > 0 else 0.0
        if conf_b_ke_a >= min_confidence:
            daftar_aturan.append({
                "antecedent": menu_b,
                "consequent": menu_a,
                "count_ab": count_ab,
                "support": support_ab,
                "support_pct": support_ab * 100,
                "confidence": conf_b_ke_a,
                "confidence_pct": conf_b_ke_a * 100,
                "lift": lift_ab
            })

    rules_df = pd.DataFrame(daftar_aturan)
    if not rules_df.empty:
        rules_df = rules_df.sort_values(
            by=["lift", "confidence", "support"],
            ascending=[False, False, False]
        ).reset_index(drop=True)

    return rules_df, total_multi_orders, category_map

    return rules_df, total_orders, category_map


# ------------------------------------------------------------------------------
# 2. FUNGSI PENYARING ATURAN BERDASARKAN KATEGORI MENU (FILTER UI)
# ------------------------------------------------------------------------------
def filter_rules_by_category(rules_df, product_category_map, selected_categories):
    """
    Menyaring aturan agar hanya menampilkan aturan yang memuat
    minimal satu produk dari kategori yang dipilih pengguna di sidebar.
    """
    if rules_df.empty or not selected_categories:
        return rules_df

    kategori_pilihan = set(selected_categories)
    baris_lolos = []

    # Loop biasa yang sangat mudah dipahami mahasiswa
    for index, baris in rules_df.iterrows():
        menu_kiri = baris["antecedent"]
        menu_kanan = baris["consequent"]

        kategori_kiri = product_category_map.get(menu_kiri, "")
        kategori_kanan = product_category_map.get(menu_kanan, "")

        # Jika kategori menu kiri atau kanan ada di kategori pilihan user, loloskan
        if (kategori_kiri in kategori_pilihan) or (kategori_kanan in kategori_pilihan):
            baris_lolos.append(True)
        else:
            baris_lolos.append(False)

    hasil_df = rules_df[baris_lolos].reset_index(drop=True)
    return hasil_df


# ------------------------------------------------------------------------------
# 3. FUNGSI PEMBANTU: CEK APAKAH DUA MENU BUKAN VARIAN SEJENIS
# ------------------------------------------------------------------------------
def is_different_dish(nama_a: str, nama_b: str) -> bool:
    """
    Memastikan dua menu adalah hidangan yang benar-benar berbeda.
    Mengembalikan False jika menu A adalah variasi langsung dari menu B
    (contoh: Mie Goreng Polos vs Mie Goreng Telur).
    """
    a = str(nama_a).upper().strip()
    b = str(nama_b).upper().strip()
    if (a in b) or (b in a):
        return False
    return True


# ------------------------------------------------------------------------------
# 4. FUNGSI MEMBUAT 3 KARTU REKOMENDASI BUNDLING
# ------------------------------------------------------------------------------
def generate_bundling_recommendations(rules_df):
    """
    Membangkitkan 3 paket bundling terbaik:
    1. Korelasi Terkuat (Lift Tertinggi)
    2. Kepastian Tertinggi (Confidence Tertinggi)
    3. Paling Sering Terjadi (Support Tertinggi)
    """
    if rules_df.empty:
        return []

    # Saring agar paket bundling tidak memadukan menu varian sejenis
    baris_beda_menu = []
    for _, baris in rules_df.iterrows():
        if is_different_dish(baris["antecedent"], baris["consequent"]):
            baris_beda_menu.append(baris)

    if len(baris_beda_menu) >= 3:
        source_df = pd.DataFrame(baris_beda_menu)
    else:
        source_df = rules_df.copy()

    rekomendasi = []
    pasangan_terpakai = set()

    # 1. Paket Korelasi Terkuat (Sort by Lift)
    df_lift = source_df.sort_values(by="lift", ascending=False)
    for _, row in df_lift.iterrows():
        pasangan = tuple(sorted([row["antecedent"], row["consequent"]]))
        if pasangan not in pasangan_terpakai:
            pasangan_terpakai.add(pasangan)
            rekomendasi.append({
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

    # 2. Paket Kepastian Tertinggi (Sort by Confidence)
    df_conf = source_df.sort_values(by=["confidence", "lift"], ascending=[False, False])
    for _, row in df_conf.iterrows():
        pasangan = tuple(sorted([row["antecedent"], row["consequent"]]))
        if pasangan not in pasangan_terpakai:
            pasangan_terpakai.add(pasangan)
            rekomendasi.append({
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

    # 3. Paket Paling Sering Terjadi (Sort by Support)
    df_supp = source_df.sort_values(by=["support", "lift"], ascending=[False, False])
    for _, row in df_supp.iterrows():
        pasangan = tuple(sorted([row["antecedent"], row["consequent"]]))
        if pasangan not in pasangan_terpakai:
            pasangan_terpakai.add(pasangan)
            rekomendasi.append({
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

    return rekomendasi


# ------------------------------------------------------------------------------
# 5. FUNGSI GRAFIK JEJARING PRODUK (PLOTLY NETWORK GRAPH)
# ------------------------------------------------------------------------------
def build_network_graph(top_rules_df):
    """
    Membuat grafik jejaring asosiasi produk berbentuk lingkaran:
    - Titik (Node): Nama produk
    - Garis (Edge): Hubungan asosiasi antar produk dengan ketebalan sesuai nilai Lift.
    """
    fig = go.Figure()
    if top_rules_df.empty:
        return fig

    # Ambil maksimal 10 aturan teratas
    rules_top = top_rules_df.head(10)

    # Kumpulkan daftar menu unik yang terlibat
    daftar_menu = list(set(rules_top["antecedent"]).union(set(rules_top["consequent"])))
    daftar_menu.sort()
    total_menu = len(daftar_menu)

    # Letakkan titik-titik menu dalam bentuk lingkaran
    posisi_menu = {}
    for i, menu in enumerate(daftar_menu):
        sudut = 2 * math.pi * i / total_menu
        posisi_menu[menu] = (math.cos(sudut), math.sin(sudut))

    # Skala ketebalan garis berdasarkan Lift
    lift_min = rules_top["lift"].min()
    lift_max = rules_top["lift"].max()
    lift_rentang = (lift_max - lift_min) if lift_max > lift_min else 1.0

    # 1. Gambar Garis Hubung (Edges)
    for _, row in rules_top.iterrows():
        x0, y0 = posisi_menu[row["antecedent"]]
        x1, y1 = posisi_menu[row["consequent"]]

        # Skala tebal garis antara 1.5 px sampai 6.0 px
        persen_lift = (row["lift"] - lift_min) / lift_rentang
        tebal_garis = 1.5 + (persen_lift * 4.5)

        fig.add_trace(go.Scatter(
            x=[x0, x1],
            y=[y0, y1],
            mode="lines",
            line=dict(color=COLOR_NETWORK_EDGE, width=tebal_garis),
            hoverinfo="text",
            text=f"{row['antecedent']} ➔ {row['consequent']}<br>Lift: {row['lift']:.2f}x | Conf: {row['confidence']*100:.1f}%",
            showlegend=False
        ))

    # 2. Gambar Titik-Titik Menu (Nodes)
    node_x = [posisi_menu[m][0] for m in daftar_menu]
    node_y = [posisi_menu[m][1] for m in daftar_menu]

    # Hitung seberapa sering tiap menu muncul di aturan teratas
    semua_menu_terlibat = list(rules_top["antecedent"]) + list(rules_top["consequent"])
    frekuensi_menu = Counter(semua_menu_terlibat)
    ukuran_titik = [18 + (frekuensi_menu[m] * 4) for m in daftar_menu]

    fig.add_trace(go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=daftar_menu,
        textposition="top center",
        textfont=dict(size=11, color="#0F172A", family="Inter, sans-serif"),
        marker=dict(
            size=ukuran_titik,
            color=COLOR_NETWORK_NODE,
            line=dict(width=2, color="#FFFFFF")
        ),
        hoverinfo="text",
        hovertext=[f"<b>{m}</b><br>Frekuensi Asosiasi: {frekuensi_menu[m]} aturan" for m in daftar_menu],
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
