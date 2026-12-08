# -*- coding: utf-8 -*-
"""
tests/test_mba_reference.py
===========================
Suite pengujian verifikasi matematis dan integritas data Market Basket Analysis (MBA)
sesuai spesifikasi ground truth Bab 4 Skripsi Crema Coffee Gandaria.
"""

from collections import Counter
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from core.basket_analysis import (
    ADD_ON_MENU_ITEMS,
    MBA_PRODUCT_MERGE_MAP,
    merge_menu_variants,
    mine_association_rules,
)
from etl_pipeline.config import (
    APRIORI_MIN_CONFIDENCE,
    APRIORI_MIN_LIFT,
    APRIORI_MIN_PAIR_COUNT,
    APRIORI_MIN_SUPPORT,
    DISCONTINUED_MENU_ITEMS,
    SEASONAL_MENU_ITEMS,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_EXCEL = Path(r"c:\SKRIPSI\git crema\cremaskripsi\data\merchant_transaction.xlsx")
REF_CSV = BASE_DIR / "data" / "ref_menu_status.csv"


@pytest.fixture(scope="module")
def raw_data():
    assert DATA_EXCEL.exists(), f"File transaksi tidak ditemukan: {DATA_EXCEL}"
    df = pd.read_excel(DATA_EXCEL)
    return df


def test_ref_menu_status_file():
    """Memverifikasi berkas referensi status menu ref_menu_status.csv."""
    assert REF_CSV.exists(), "ref_menu_status.csv belum dibuat!"
    ref_df = pd.read_csv(REF_CSV)
    assert len(ref_df) == 78, f"Harus ada 78 produk unik, ditemukan {len(ref_df)}"

    counts = ref_df["status"].value_counts().to_dict()
    assert counts.get("REGULER") == 52, f"Harus 52 REGULER, didapat {counts.get('REGULER')}"
    assert counts.get("INPUT MANUAL") == 14, f"Harus 14 INPUT MANUAL, didapat {counts.get('INPUT MANUAL')}"
    assert counts.get("MUSIMAN") == 11, f"Harus 11 MUSIMAN, didapat {counts.get('MUSIMAN')}"
    assert counts.get("DIHENTIKAN") == 1, f"Harus 1 DIHENTIKAN, didapat {counts.get('DIHENTIKAN')}"


def test_raw_dataset_metrics(raw_data):
    """Memverifikasi angka dasar data mentah POS YouTap."""
    assert len(raw_data) == 10882, f"Baris mentah harus 10.882, didapat {len(raw_data)}"
    assert raw_data["id_transaksi"].nunique() == 7933, "Total nota mentah harus 7.933"
    assert raw_data["date"].nunique() == 329, "Total hari operasi harus 329"


def test_corong_pembersihan_data(raw_data):
    """Memverifikasi corong pembersihan data (Tabel 4.1)."""
    df = raw_data.copy()
    pname_clean = df["product_name"].astype(str).str.strip().str.upper()

    # 1. Input manual
    is_manual = pname_clean.isin(["INPUT MANUAL", "INPUT_MANUAL"]) | df["product_name"].astype(str).str.endswith("(MANUAL)")
    df_manual = df[is_manual]
    assert len(df_manual) == 1650, f"Baris manual harus 1.650, didapat {len(df_manual)}"
    
    o0 = set(df["id_transaksi"])
    df_no_manual = df[~is_manual]
    o1 = set(df_no_manual["id_transaksi"])
    lost_manual = len(o0) - len(o1)
    assert lost_manual == 1240, f"Nota gugur akibat manual harus 1.240, didapat {lost_manual}"
    assert len(o1) == 6693

    # 2. Musiman
    is_seasonal = df_no_manual["product_name"].astype(str).str.strip().str.upper().isin(SEASONAL_MENU_ITEMS)
    df_seasonal = df_no_manual[is_seasonal]
    assert len(df_seasonal) == 80, f"Baris musiman harus 80, didapat {len(df_seasonal)}"
    df_no_seasonal = df_no_manual[~is_seasonal]
    o2 = set(df_no_seasonal["id_transaksi"])
    lost_seasonal = len(o1) - len(o2)
    assert lost_seasonal == 40, f"Nota gugur akibat musiman harus 40, didapat {lost_seasonal}"
    assert len(o2) == 6653

    # 3. Discontinued (Kacang)
    is_kacang = df_no_seasonal["product_name"].astype(str).str.strip().str.upper() == "KACANG"
    df_kacang = df_no_seasonal[is_kacang]
    assert len(df_kacang) == 224, f"Baris kacang harus 224, didapat {len(df_kacang)}"
    df_clean = df_no_seasonal[~is_kacang]
    o3 = set(df_clean["id_transaksi"])
    lost_kacang = len(o2) - len(o3)
    assert lost_kacang == 57, f"Nota gugur akibat kacang harus 57, didapat {lost_kacang}"

    # 4. Data bersih valid
    assert len(df_clean) == 8928, f"Baris bersih harus 8.928, didapat {len(df_clean)}"
    assert len(o3) == 6596, f"Nota bersih harus 6.596, didapat {len(o3)}"


def test_standard_menu_and_basket_segmentation(raw_data):
    """Memverifikasi pengelompokan 32 menu standar dan segmentasi nota multi-item."""
    clean_df = merge_menu_variants(raw_data)
    assert len(clean_df) == 8928
    assert clean_df["id_transaksi"].nunique() == 6596

    unique_menus = sorted(clean_df["product_name"].unique())
    assert len(unique_menus) == 32, f"Harus tepat 32 menu standar, didapat {len(unique_menus)}: {unique_menus}"

    # Cek segmentasi nota
    baskets = clean_df.groupby("id_transaksi")["product_name"].apply(lambda x: sorted(list(set(x))))
    basket_sizes = baskets.apply(len)

    n_single = (basket_sizes == 1).sum()
    n_multi = (basket_sizes >= 2).sum()

    assert n_single == 4955, f"Single-item harus 4.955, didapat {n_single}"
    assert n_multi == 1641, f"Multi-item harus 1.641, didapat {n_multi}"


def test_apriori_association_rules_k5(raw_data):
    """Memverifikasi pembentukan tepat 48 aturan asosiasi pada k >= 5, Lift > 1.0, Conf >= 5%."""
    rules_df, total_multi, _ = mine_association_rules(
        raw_data,
        min_support=5 / 1641,
        min_confidence=0.05,
        min_lift=1.0,
        min_pair_count=5,
    )

    assert total_multi == 1641, f"Total struk multi harus 1.641, didapat {total_multi}"
    assert len(rules_df) == 48, f"Harus dihasilkan tepat 48 aturan pada k>=5, didapat {len(rules_df)}"
    assert round(rules_df["lift"].max(), 2) == 2.94
    assert round(rules_df["lift"].min(), 2) >= 1.03
    assert rules_df["count_ab"].median() == 9.0
    assert (rules_df["count_ab"] <= 7).sum() == 17
    assert (rules_df["confidence_pct"] >= 20.0).sum() == 19
    assert rules_df["antecedent"].nunique() == 20


def test_apriori_association_rules_k6_optimum(raw_data):
    """Memverifikasi pembentukan tepat 38 aturan asosiasi pada titik optimum Kneedle k >= 6, Lift > 1.0, Conf >= 5%."""
    rules_df, total_multi, _ = mine_association_rules(
        raw_data,
        min_support=6 / 1641,
        min_confidence=0.05,
        min_lift=1.0,
        min_pair_count=6,
    )

    assert total_multi == 1641, f"Total struk multi harus 1.641, didapat {total_multi}"
    assert len(rules_df) == 38, f"Harus dihasilkan tepat 38 aturan pada k>=6, didapat {len(rules_df)}"
    assert round(rules_df["lift"].max(), 2) == 2.94
    assert round(rules_df["lift"].min(), 2) >= 1.03
    assert rules_df["count_ab"].median() == 11.0
    assert (rules_df["confidence_pct"] >= 20.0).sum() == 17
    assert rules_df["antecedent"].nunique() == 20
