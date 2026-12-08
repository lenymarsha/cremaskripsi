# pages/market_basket_analysis.py
# Halaman Sering Dibeli Bareng (Market Basket Analysis).
# Menampilkan pola kombinasi menu yang sering dipesan bersamaan di kasir
# serta rekomendasi paket hemat (bundling) untuk mendongkrak penjualan.

import pandas as pd
import streamlit as st

try:
    from etl_pipeline import config
except ImportError:
    import config

from core.basket_analysis import (
    mine_association_rules,
    filter_rules_by_category,
    merge_menu_variants,
    MBA_PRODUCT_MERGE_MAP,
)
from core.database import (
    get_raw_market_basket_transactions,
    get_menu_performance_data,
    get_session_market_basket_transactions,
)
from core.menu_engineering import calculate_menu_engineering_matrix
from core.filters import render_filter_bar
from core.metrics import format_title_case
from core.ui import (
    inject_custom_css,
    render_executive_header,
    is_dark_mode,
    format_integer,
)


# Pengaturan aksen warna kartu rekomendasi paket teratas
DAFTAR_METADATA_KARTU = [
    {
        "accent": "var(--am)",
        "badge_bg": "rgba(217, 138, 30, 0.14)",
        "badge_fg": "var(--am)",
        "glow": "linear-gradient(135deg, rgba(217, 138, 30, 0.10) 0%, rgba(217, 138, 30, 0.02) 100%)",
        "icon": "🥐",
        "is_hero": True,
    },
    {
        "accent": "var(--bl)",
        "badge_bg": "var(--bls)",
        "badge_fg": "var(--bl)",
        "glow": "linear-gradient(135deg, rgba(29, 95, 214, 0.10) 0%, rgba(29, 95, 214, 0.02) 100%)",
        "icon": "☕",
        "is_hero": False,
    },
    {
        "accent": "var(--up)",
        "badge_bg": "var(--upb)",
        "badge_fg": "var(--up)",
        "glow": "linear-gradient(135deg, rgba(31, 169, 113, 0.10) 0%, rgba(31, 169, 113, 0.02) 100%)",
        "icon": "⚡",
        "is_hero": False,
    },
]

# klasifikasi 3 paket bundling
KUADRAN_LABEL_ID = {
    "Stars": "Andalan",
    "Plowhorses": "Laris Untung Tipis",
    "Puzzles": "Untung Besar",
    "Dogs": "Perlu Dievaluasi",
}


def _bangun_peta_kuadran_mem(tanggal_mulai, tanggal_akhir, categories, payment_methods):
    """Menghitung kuadran Menu Engineering untuk setiap menu reguler sebagai dasar strategi bundling."""
    mem_raw = get_menu_performance_data(
        start_date=tanggal_mulai,
        end_date=tanggal_akhir,
        categories=categories,
        payment_methods=payment_methods,
    )
    if mem_raw.empty:
        return {}, pd.DataFrame()

    mem_reg = mem_raw[~mem_raw["is_seasonal"]].copy()
    if mem_reg.empty:
        mem_reg = mem_raw.copy()

    mem_df = calculate_menu_engineering_matrix(mem_reg)["df"]
    peta_kuadran = {}
    for _, r in mem_df.iterrows():
        nama_asli = str(r["product_name"])
        nama_gabung = MBA_PRODUCT_MERGE_MAP.get(nama_asli, nama_asli)
        peta_kuadran[nama_asli] = r["quadrant"]
        peta_kuadran[nama_gabung] = r["quadrant"]
    return peta_kuadran, mem_df


def _pilih_paket_mem_mba(rules_df: pd.DataFrame, peta_kuadran: dict) -> list:
    """Memilih 3 paket strategis lintas kuadran MEM × MBA dengan nilai Lift tertinggi."""
    if rules_df.empty:
        return []

    sorted_df = rules_df.sort_values(by=["lift", "confidence", "support"], ascending=[False, False, False])

    strategi_kuadran = [
        {
            "nama": "Andalan × Untung Besar",
            "promo": "Angkat margin Untung Besar lewat daya tarik Andalan.",
            "match": lambda qa, qb: {"Stars", "Puzzles"} == {qa, qb},
        },
        {
            "nama": "Laris Untung Tipis × Untung Besar",
            "promo": "Dorong menu Untung Besar lewat menu paling laris.",
            "match": lambda qa, qb: {"Plowhorses", "Puzzles"} == {qa, qb},
        },
        {
            "nama": "Andalan × Laris Untung Tipis",
            "promo": "Jaga volume & tingkatkan Basket Size menu favorit.",
            "match": lambda qa, qb: {"Stars", "Plowhorses"} == {qa, qb},
        },
    ]

    hasil = []
    used_pairs = set()

    for stg in strategi_kuadran:
        for _, row in sorted_df.iterrows():
            pair = tuple(sorted([row["antecedent"], row["consequent"]]))
            if pair in used_pairs:
                continue
            qa = peta_kuadran.get(row["antecedent"], "")
            qb = peta_kuadran.get(row["consequent"], "")
            if stg["match"](qa, qb):
                used_pairs.add(pair)
                item = row.to_dict()
                item["tema_nama"] = stg["nama"]
                item["tema_promo"] = stg["promo"]
                item["qa"] = KUADRAN_LABEL_ID.get(qa, "Reguler")
                item["qb"] = KUADRAN_LABEL_ID.get(qb, "Reguler")
                hasil.append(item)
                break

    # Fallback jika filter sempit sehingga salah satu kombinasi kuadran belum tersedia
    fallback_nama = ["Angkat Menu Untung Besar", "Kombinasi Lift Tertinggi", "Paket Penggerak Margin"]
    for _, row in sorted_df.iterrows():
        if len(hasil) >= 3:
            break
        pair = tuple(sorted([row["antecedent"], row["consequent"]]))
        if pair in used_pairs:
            continue
        used_pairs.add(pair)
        qa = peta_kuadran.get(row["antecedent"], "")
        qb = peta_kuadran.get(row["consequent"], "")
        item = row.to_dict()
        item["tema_nama"] = fallback_nama[len(hasil) % len(fallback_nama)]
        item["tema_promo"] = "Pasangan dengan Lift tertinggi pada filter terpilih."
        item["qa"] = KUADRAN_LABEL_ID.get(qa, "Reguler")
        item["qb"] = KUADRAN_LABEL_ID.get(qb, "Reguler")
        hasil.append(item)

    return hasil


def _pilih_upselling_per_sesi(
    tanggal_mulai,
    tanggal_akhir,
    payment_methods,
    aturan_sesuai_filter: pd.DataFrame,
    peta_kuadran: dict,
) -> list:
    """Memilih saran bundling per sesi (Pagi, Siang, Malam) HANYA dari aturan yang ada di Tabel Pola Pembelian Menu."""
    if aturan_sesuai_filter.empty:
        return []

    sesi_df = get_session_market_basket_transactions(tanggal_mulai, tanggal_akhir, payment_methods)
    if sesi_df.empty:
        return []

    def _label_sesi(h: int) -> str:
        if 7 <= h <= 11:
            return "Pagi"
        if 12 <= h <= 16:
            return "Siang"
        return "Malam"

    sesi_df = sesi_df.copy()
    sesi_df["sesi"] = sesi_df["hour"].astype(int).apply(_label_sesi)

    definisi_sesi = [
        {"key": "Pagi", "judul": "Pagi (07.00–11.59)", "icon": "🌅", "accent": "var(--am)", "bg": "rgba(217, 138, 30, 0.14)"},
        {"key": "Siang", "judul": "Siang (12.00–16.59)", "icon": "☀️", "accent": "var(--bl)", "bg": "var(--bls)"},
        {"key": "Malam", "judul": "Malam (17.00–22.59)", "icon": "🌙", "accent": "var(--up)", "bg": "var(--upb)"},
    ]

    hasil_sesi = []
    used_pairs = set()

    for s in definisi_sesi:
        sub = sesi_df[sesi_df["sesi"] == s["key"]]
        if sub.empty:
            continue

        n_orders = int(sub["id_transaksi"].nunique())
        non_water = sub[~sub["product_name"].str.contains("MINERAL", case=False, na=False)]
        sumber_top = non_water if not non_water.empty else sub
        top_fb = format_title_case(str(sumber_top.groupby("product_name")["quantity"].sum().idxmax()))

        # Hitung kemunculan pasangan dari Tabel Pola Pembelian Menu pada sesi jam ini
        clean_sub = merge_menu_variants(sub, exclude_seasonal=True)
        baskets_sesi = clean_sub.groupby("id_transaksi")["product_name"].apply(set).tolist() if not clean_sub.empty else []

        kandidat = []
        for _, row in aturan_sesuai_filter.iterrows():
            pair = tuple(sorted([row["antecedent"], row["consequent"]]))
            if pair in used_pairs:
                continue
            a, b = row["antecedent"], row["consequent"]
            cnt_sesi = sum(1 for bsk in baskets_sesi if a in bsk and b in bsk)
            if cnt_sesi > 0:
                has_boost = (peta_kuadran.get(a) in {"Puzzles", "Dogs"}) or (peta_kuadran.get(b) in {"Puzzles", "Dogs"})
                kandidat.append((has_boost, cnt_sesi, float(row["lift"]), row))

        # Urutkan: prioritas pasangan yang mengangkat Puzzles/Dogs -> terbanyak di sesi ini -> Lift tertinggi di tabel
        if not kandidat:
            continue
        kandidat.sort(key=lambda x: (x[0], x[1], x[2]), reverse=True)
        _, cnt_sesi, _, terpilih = kandidat[0]
        used_pairs.add(tuple(sorted([terpilih["antecedent"], terpilih["consequent"]])))

        lift_txt = f"{terpilih['lift']:.2f}x".replace(".", ",")
        conf_txt = f"{terpilih['confidence']*100:.1f}%".replace(".", ",")
        hasil_sesi.append({
            "judul": s["judul"],
            "icon": s["icon"],
            "accent": s["accent"],
            "bg": s["bg"],
            "n_orders": n_orders,
            "top_fb": top_fb,
            "menu_a": format_title_case(terpilih["antecedent"]),
            "menu_b": format_title_case(terpilih["consequent"]),
            "lift_txt": lift_txt,
            "conf_txt": conf_txt,
            "cnt_sesi": cnt_sesi,
            "teks_metrik": f"Lift {lift_txt} · Conf {conf_txt} · {int(terpilih['count_ab'])} nota ({cnt_sesi}× di sesi ini)",
        })

    return hasil_sesi


def buat_kartu_paket_html(rekomendasi, metadata, total_nota):
    """Menyusun satu kartu paket menu rekomendasi MEM × MBA dengan desain visual terstruktur."""
    menu_awal = format_title_case(rekomendasi["antecedent"])
    menu_ikut = format_title_case(rekomendasi["consequent"])
    tema_paket = rekomendasi.get("tema_nama", "Paket Strategis")
    promo_paket = rekomendasi.get("tema_promo", "")
    q_awal = rekomendasi.get("qa", "Reguler")
    q_ikut = rekomendasi.get("qb", "Reguler")

    persen_confidence = rekomendasi["confidence"] * 100
    nilai_lift = rekomendasi["lift"]

    if "count_ab" in rekomendasi:
        jumlah_nota = int(rekomendasi["count_ab"])
    else:
        jumlah_nota = int(round(rekomendasi["support"] * total_nota))

    teks_confidence = f"{persen_confidence:.1f}%".replace(".", ",")
    teks_lift = f"{nilai_lift:.2f}x".replace(".", ",")
    teks_nota = format_integer(jumlah_nota)
    accent = metadata["accent"]

    return f"""<div class='pc' style='border-top:3px solid {accent}; padding:16px; display:flex; flex-direction:column; justify-content:space-between; gap:12px;'>
        <div>
            <div style='display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:12px;'>
                <span class='pt' style='background:{metadata["badge_bg"]}; color:{metadata["badge_fg"]}; font-size:11.5px; padding:4px 10px; border-radius:999px; font-weight:700;'>
                    {metadata["icon"]} {tema_paket}
                </span>
                <span style='font-size:11.5px; font-weight:700; color:{accent}; background:var(--raised); border:1px solid var(--bd); padding:3px 9px; border-radius:999px; white-space:nowrap;'>
                    Lift {teks_lift}
                </span>
            </div>
            <div style='background:{metadata["glow"]}; border:1px solid var(--bd); border-radius:12px; padding:10px 12px; margin-bottom:10px;'>
                <div style='display:flex; align-items:center; gap:7px; flex-wrap:wrap;'>
                    <div style='background:var(--card); border:1px solid var(--bd); padding:6px 10px; border-radius:8px;'>
                        <div style='font-size:13px; font-weight:700; color:var(--tx);'>{menu_awal}</div>
                        <div style='font-size:10px; color:var(--mu); margin-top:1px;'>{q_awal}</div>
                    </div>
                    <span style='color:{accent}; font-weight:800; font-size:14px;'>+</span>
                    <div style='background:var(--card); border:1px solid var(--bd); padding:6px 10px; border-radius:8px;'>
                        <div style='font-size:13px; font-weight:700; color:var(--tx);'>{menu_ikut}</div>
                        <div style='font-size:10px; color:var(--mu); margin-top:1px;'>{q_ikut}</div>
                    </div>
                </div>
            </div>
            <div style='display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:10px;'>
                <div style='background:var(--raised); border:1px solid var(--bd); border-radius:9px; padding:7px 10px;'>
                    <div style='font-size:10.5px; color:var(--mu);'>Dibeli Bersama</div>
                    <div style='font-size:13.5px; font-weight:700; color:var(--tx); margin-top:1px;'>{teks_nota} nota</div>
                </div>
                <div style='background:var(--raised); border:1px solid var(--bd); border-radius:9px; padding:7px 10px;'>
                    <div style='font-size:10.5px; color:var(--mu);'>Peluang Ikut Beli</div>
                    <div style='font-size:13.5px; font-weight:700; color:{accent}; margin-top:1px;'>{teks_confidence}</div>
                </div>
            </div>
            <div style='border-left:2.5px solid {accent}; padding-left:9px; font-size:12px; line-height:1.45; color:var(--mu);'>
                {promo_paket}
            </div>
        </div>
    </div>"""


def buat_baris_tabel_html(nomor_urut, baris_data, total_nota):
    """Menyusun satu baris tabel HTML untuk pola pembelian yang ditemukan."""
    menu_awal = format_title_case(baris_data["antecedent"])
    menu_ikut = format_title_case(baris_data["consequent"])

    persen_confidence = baris_data["confidence"] * 100
    nilai_lift = baris_data["lift"]

    if "count_ab" in baris_data:
        jumlah_nota = int(baris_data["count_ab"])
    else:
        jumlah_nota = int(round(baris_data["support"] * total_nota))

    teks_confidence = f"{persen_confidence:.1f} %".replace(".", ",")
    teks_lift = f"{nilai_lift:.2f} x".replace(".", ",")
    jeda_animasi = min(nomor_urut - 1, 12)

    return (
        f"<tr style='--r:{jeda_animasi};'>"
        f"<td>{nomor_urut}</td>"
        f"<td>{menu_awal}</td>"
        f"<td>{menu_ikut}</td>"
        f"<td class='r'>{jumlah_nota} nota</td>"
        f"<td class='r'>{teks_confidence}</td>"
        f"<td class='r'>{teks_lift}</td>"
        f"</tr>"
    )


# 1. Terapkan gaya tampilan aplikasi
inject_custom_css()
dark = is_dark_mode()

# 2. Ambil filter aktif dari bilah atas
filter_terpilih = render_filter_bar("Sering Dibeli Bareng")

tanggal_mulai = filter_terpilih["start_date"]
tanggal_akhir = filter_terpilih["end_date"]
total_hari = filter_terpilih["total_days"]

render_executive_header(
    title="Sering Dibeli Bareng",
    subtitle="Pola produk yang sering dipesan bersamaan untuk peluang paket menu."
)

if filter_terpilih["is_empty_state"]:
    st.info("Pilih minimal satu kategori menu dan metode pembayaran pada filter di atas untuk menampilkan data.")
    st.stop()

# 3. Muat data transaksi kasir
tabel_transaksi_mentah = get_raw_market_basket_transactions(
    start_date=tanggal_mulai,
    end_date=tanggal_akhir,
    payment_methods=filter_terpilih["payment_methods"]
)

if tabel_transaksi_mentah.empty:
    st.warning("Tidak ada transaksi penjualan resmi pada periode dan metode pembayaran yang dipilih.")
    st.stop()

# Gabungkan varian suhu/topping sejenis dan keluarkan menu seasonal agar pola pembelian tidak terpecah
tabel_transaksi_bersih = merge_menu_variants(tabel_transaksi_mentah, exclude_seasonal=True)

# 4. Jalankan algoritma Apriori untuk mencari aturan kombinasi menu, lalu saring sesuai kategori yang dipilih user
semua_aturan_df, total_nota_dianalisis, peta_kategori = mine_association_rules(
    raw_df=tabel_transaksi_bersih,
    min_support=float(config.APRIORI_MIN_SUPPORT),
    min_confidence=float(config.APRIORI_MIN_CONFIDENCE),
    min_lift=float(config.APRIORI_MIN_LIFT),
    min_pair_count=int(config.APRIORI_MIN_PAIR_COUNT),
    exclude_seasonal=True
)

aturan_sesuai_filter = filter_rules_by_category(
    rules_df=semua_aturan_df,
    product_category_map=peta_kategori,
    selected_categories=filter_terpilih["categories"]
)

if aturan_sesuai_filter.empty:
    st.info(
        "Belum ditemukan kombinasi produk yang memenuhi ambang batas pada filter yang dipilih. "
        "Saran: Perlebar rentang tanggal atau pilih lebih banyak kategori menu."
    )
    st.stop()

# 5. Pilih 3 paket strategis MEM × MBA (Andalan, Laris Untung Tipis, Untung Besar) berdasarkan Lift tertinggi
peta_kuadran, mem_df = _bangun_peta_kuadran_mem(
    tanggal_mulai, tanggal_akhir, filter_terpilih["categories"], filter_terpilih["payment_methods"]
)
daftar_rekomendasi = _pilih_paket_mem_mba(aturan_sesuai_filter, peta_kuadran)

if len(daftar_rekomendasi) >= 3:
    daftar_kartu_html = []
    for indeks in range(3):
        rekomendasi_terpilih = daftar_rekomendasi[indeks]
        metadata_kartu = DAFTAR_METADATA_KARTU[indeks]
        kartu_html = buat_kartu_paket_html(
            rekomendasi_terpilih, metadata_kartu, total_nota_dianalisis
        )
        daftar_kartu_html.append(kartu_html)

    wadah_kartu_html = f"<div class='pk' id='pk' style='margin-top:10px;'>{''.join(daftar_kartu_html)}</div>"

    st.markdown(
        f"""<div style='margin-top:-6px; margin-bottom:8px;'>
            <h2 class='sec' style='margin:0 0 3px 0 !important; font-size:19px !important;'>Paket Strategis (MEM × MBA)</h2>
            <p class='ds' style='margin:0 0 10px 0 !important;'>Rekomendasi bundling lintas kuadran Menu Engineering dengan Lift tertinggi.</p>
            {wadah_kartu_html}
        </div>""",
        unsafe_allow_html=True
    )
else:
    st.info("Pola yang ditemukan belum mencukupi untuk membentuk 3 rekomendasi paket unik.")

# 5b. Rekomendasi Upselling Per Sesi Heatmap (Pagi, Siang, Malam) dari Tabel Pola Pembelian Menu
kartu_sesi_list = _pilih_upselling_per_sesi(
    tanggal_mulai, tanggal_akhir, filter_terpilih["payment_methods"], aturan_sesuai_filter, peta_kuadran
)
if kartu_sesi_list:
    sesi_cards_html = []
    for s in kartu_sesi_list:
        sesi_cards_html.append(
            f"""<div class='pc' style='border-top:3px solid {s["accent"]}; padding:16px; display:flex; flex-direction:column; gap:10px;'>
                <div style='display:flex; justify-content:space-between; align-items:center;'>
                    <span class='pt' style='background:{s["bg"]}; color:{s["accent"]}; font-size:11.5px; padding:4px 10px; border-radius:999px; font-weight:700;'>
                        {s["icon"]} {s["judul"]}
                    </span>
                    <span style='font-size:11.5px; color:var(--mu); font-weight:600;'>{format_integer(s["n_orders"])} nota</span>
                </div>
                <div style='display:flex; align-items:center; gap:6px; font-size:12px; color:var(--mu);'>
                    <span>🔥 Terlaris:</span>
                    <span style='font-weight:700; color:var(--tx);'>{s["top_fb"]}</span>
                </div>
                <div style='background:{s["bg"]}; border:1px solid var(--bd); border-radius:11px; padding:10px 12px;'>
                    <div style='display:flex; align-items:center; gap:7px; flex-wrap:wrap;'>
                        <span style='background:var(--card); border:1px solid var(--bd); padding:5px 10px; border-radius:8px; font-size:12.5px; font-weight:700; color:var(--tx);'>{s["menu_a"]}</span>
                        <span style='color:{s["accent"]}; font-weight:800; font-size:14px;'>+</span>
                        <span style='background:var(--card); border:1px solid var(--bd); padding:5px 10px; border-radius:8px; font-size:12.5px; font-weight:700; color:var(--tx);'>{s["menu_b"]}</span>
                    </div>
                </div>
                <div style='display:flex; align-items:center; gap:6px; flex-wrap:wrap;'>
                    <span style='font-size:11px; font-weight:700; color:{s["accent"]}; background:var(--raised); border:1px solid var(--bd); padding:3px 8px; border-radius:999px;'>Lift {s["lift_txt"]}</span>
                    <span style='font-size:11px; font-weight:600; color:var(--tx); background:var(--raised); border:1px solid var(--bd); padding:3px 8px; border-radius:999px;'>Ikut Beli {s["conf_txt"]}</span>
                    <span style='font-size:11px; font-weight:600; color:var(--mu); background:var(--raised); border:1px solid var(--bd); padding:3px 8px; border-radius:999px;'>{s["cnt_sesi"]}× di sesi ini</span>
                </div>
            </div>"""
        )

    st.markdown(
        f"""<div style='margin-top:16px; margin-bottom:8px;'>
            <h2 class='sec' style='margin:0 0 3px 0 !important; font-size:17.5px !important;'>Strategi Upselling Per Sesi Jam Ramai</h2>
            <p class='ds' style='margin:0 0 10px 0 !important;'>Paket upselling dari Tabel Pola Pembelian Menu untuk sesi Pagi, Siang, dan Malam.</p>
            <div class='pk'>{''.join(sesi_cards_html)}</div>
        </div>""",
        unsafe_allow_html=True
    )

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 6. Tabel seluruh aturan pola pembelian (bisa pilih Top 10 atau Lihat Semua) untuk audit detail Lift & Confidence
kolom_judul_tabel, kolom_kontrol_tabel = st.columns([1, 1], vertical_alignment="bottom")

with kolom_kontrol_tabel:
    pilihan_tampilan = st.segmented_control(
        "Tampilan Tabel",
        options=["Top 10 Pola", f"Lihat Semua ({len(aturan_sesuai_filter)} Pola)"],
        default="Top 10 Pola",
        key="w_mba_table_view",
        label_visibility="collapsed"
    )

tabel_tampil = aturan_sesuai_filter.copy()
if pilihan_tampilan == "Top 10 Pola":
    tabel_tampil = tabel_tampil.head(10)

daftar_baris_tabel = []
for indeks, (_, baris_data) in enumerate(tabel_tampil.iterrows()):
    nomor_urut = indeks + 1
    baris_html = buat_baris_tabel_html(nomor_urut, baris_data, total_nota_dianalisis)
    daftar_baris_tabel.append(baris_html)

badan_tabel_html = "".join(daftar_baris_tabel)

tampilan_kartu_tabel = f"""
<div class='cd' style='margin-top:16px;'>
    <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>
        <h3>Tabel Pola Pembelian Menu</h3>
    </div>
    <p class='ds' style='margin:4px 0 12px 0;'>Daftar pola kombinasi menu yang paling sering dipesan bersamaan pada transaksi kasir.</p>
    <div class='tw'>
        <table>
            <thead>
                <tr>
                    <th>No.</th>
                    <th>Kalau Beli</th>
                    <th>Sering Ikut Beli</th>
                    <th class='r'>Jumlah Nota</th>
                    <th class='r'>Kemungkinan</th>
                    <th class='r'>Keterikatan</th>
                </tr>
            </thead>
            <tbody id='tp'>
                {badan_tabel_html}
            </tbody>
        </table>
    </div>
</div>
"""
st.markdown(tampilan_kartu_tabel, unsafe_allow_html=True)
