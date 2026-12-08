# menu_engineering.py
# Modul Menu Engineering Matrix (Metode Kasavana & Smith, 1982) dan Item Movement.
# Mengklasifikasikan menu ke dalam 4 kuadran: Stars, Plowhorses, Puzzles, dan Dogs.

import numpy as np
import pandas as pd
try:
    from etl_pipeline.config import QUADRANT_CONFIG
except ImportError:
    from config import QUADRANT_CONFIG


def calculate_item_movement(menu_df: pd.DataFrame):
    """Menghitung status Fast Moving dan Slow Moving berdasarkan rata-rata volume penjualan."""
    if menu_df.empty:
        empty_df = menu_df.copy()
        empty_df["movement_status"] = []
        return empty_df, 0.0

    df = menu_df.copy()
    total_qty = df["total_sold"].sum()
    n_menus = len(df)
    avg_quantity = float(total_qty / n_menus) if n_menus > 0 else 0.0

    # Menu di atas atau sama dengan rata-rata dikategorikan Fast Moving
    df["movement_status"] = np.where(
        df["total_sold"] >= avg_quantity,
        "Fast Moving",
        "Slow Moving"
    )
    return df, avg_quantity


def calculate_menu_engineering_matrix(menu_df: pd.DataFrame):
    """
    Menghitung matriks 4 kuadran Kasavana & Smith berdasarkan popularitas dan margin kontribusi per unit.
    - Popularitas tinggi: Menu Mix % >= 70% / N (Hurdle Rate Kasavana & Smith)
    - Margin tinggi: Unit Margin >= Rata-rata margin kontribusi seluruh menu
    """
    if menu_df.empty:
        return {
            "df": pd.DataFrame(),
            "n_menus": 0,
            "total_sold": 0,
            "total_revenue": 0.0,
            "popularity_threshold": 0.0,
            "margin_threshold": 0.0,
            "quadrant_counts": {"Stars": 0, "Plowhorses": 0, "Puzzles": 0, "Dogs": 0},
            "quadrant_revenues": {"Stars": 0.0, "Plowhorses": 0.0, "Puzzles": 0.0, "Dogs": 0.0},
            "is_meaningful": False
        }

    df = menu_df.copy()
    n_menus = len(df)
    total_sold = df["total_sold"].sum()
    total_revenue = df["revenue"].sum()

    # 1. Hitung Popularitas (Menu Mix %)
    df["menu_mix_pct"] = (df["total_sold"] / total_sold * 100) if total_sold > 0 else 0.0

    # Batas ambang popularitas Kasavana & Smith (70% dari rata-rata pangsa pasar)
    popularity_threshold = (0.70 / n_menus * 100) if n_menus > 0 else 0.0

    # 2. Batas ambang margin kontribusi per unit (rata-rata CM seluruh menu aktif)
    margin_threshold = float(df["unit_margin"].mean()) if n_menus > 0 else 0.0

    # 3. Klasifikasi ke 4 kuadran
    def assign_quadrant(row):
        high_pop = row["menu_mix_pct"] >= popularity_threshold
        high_margin = row["unit_margin"] >= margin_threshold

        if high_pop and high_margin:
            return "Stars"
        elif high_pop and not high_margin:
            return "Plowhorses"
        elif not high_pop and high_margin:
            return "Puzzles"
        else:
            return "Dogs"

    df["quadrant"] = df.apply(assign_quadrant, axis=1)

    # 4. Margin persentase per menu
    df["margin_pct"] = np.where(
        df["catalog_price"] > 0,
        (df["unit_margin"] / df["catalog_price"] * 100),
        0.0
    )

    # Agregasi jumlah dan pendapatan per kuadran
    counts = df["quadrant"].value_counts().to_dict()
    quadrant_counts = {k: int(counts.get(k, 0)) for k in QUADRANT_CONFIG.keys()}

    rev_by_quad = df.groupby("quadrant")["revenue"].sum().to_dict()
    quadrant_revenues = {k: float(rev_by_quad.get(k, 0.0)) for k in QUADRANT_CONFIG.keys()}

    # Analisis kuadran bermakna jika terdapat minimal 4 menu aktif
    is_meaningful = n_menus >= 4

    return {
        "df": df,
        "n_menus": n_menus,
        "total_sold": total_sold,
        "total_revenue": total_revenue,
        "popularity_threshold": popularity_threshold,
        "margin_threshold": margin_threshold,
        "quadrant_counts": quadrant_counts,
        "quadrant_revenues": quadrant_revenues,
        "is_meaningful": is_meaningful
    }
