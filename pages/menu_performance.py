# pages/menu_performance.py
# Halaman Performa Menu Crema Coffee Gandaria (Menu Engineering Kasavana & Smith)

import pandas as pd
import streamlit as st

from core.tema import t
from core.format import rp, rp_jt, format_integer
from core.chart import svg_hb
from core.aset import MOTIF_UAP

try:
    from core.database import get_date_bounds, get_menu_performance_data
    from core.filters import render_filter_bar
    from core.menu_engineering import calculate_item_movement, calculate_menu_engineering_matrix
    from core.metrics import format_title_case
    from core.ui import inject_custom_css, render_executive_header
except ImportError:
    from database import get_date_bounds, get_menu_performance_data
    from filters import render_filter_bar
    from menu_engineering import calculate_item_movement, calculate_menu_engineering_matrix
    from metrics import format_title_case
    from ui import inject_custom_css, render_executive_header


# Pasang gaya visual CSS terpadu
inject_custom_css()
kamus_warna_tema = t()


def format_nama_kuadran(kode_kuadran):
    """Mengubah kode kuadran bahasa Inggris menjadi istilah bisnis bahasa Indonesia."""
    if kode_kuadran == "Semua":
        return "Semua Kelompok"
    elif kode_kuadran == "Stars":
        return "Andalan"
    elif kode_kuadran == "Plowhorses":
        return "Laris, Untung Tipis"
    elif kode_kuadran == "Puzzles":
        return "Untung Besar, Kurang Laku"
    elif kode_kuadran == "Dogs":
        return "Perlu Dievaluasi"
    return kode_kuadran


def buat_lencana_kuadran(nama_kuadran):
    """Menghasilkan elemen badge HTML berwarna sesuai kelompok kuadran menu."""
    k = str(nama_kuadran).strip().lower()
    if k in ["stars", "andalan", "menu andalan"]:
        return "<span class='bd grn'>Andalan</span>"
    elif k in ["plowhorses", "laris, untung tipis", "laris untung tipis"]:
        return "<span class='bd blu'>Laris, Untung Tipis</span>"
    elif k in ["puzzles", "untung besar, kurang laku", "untung besar kurang laku"]:
        return "<span class='bd ora'>Untung Besar, Kurang Laku</span>"
    return "<span class='bd red'>Perlu Dievaluasi</span>"


def siapkan_kartu_kuadran(data_hitung):
    """Menyusun teks penjelasan dan jumlah menu untuk 4 kartu kuadran."""
    daftar_kartu = [
        {
            "kode": "Stars",
            "judul": "Andalan",
            "warna": "var(--up)",
            "jumlah": data_hitung.get("Stars", 0),
            "arti": "Laris manis dan untung tinggi. Pertahankan konsistensi rasa."
        },
        {
            "kode": "Plowhorses",
            "judul": "Laris, Untung Tipis",
            "warna": "var(--bl)",
            "jumlah": data_hitung.get("Plowhorses", 0),
            "arti": "Sangat disukai pelanggan. Naikkan margin bertahap via bundling."
        },
        {
            "kode": "Puzzles",
            "judul": "Untung Besar, Kurang Laku",
            "warna": "var(--am)",
            "jumlah": data_hitung.get("Puzzles", 0),
            "arti": "Margin tinggi tapi jarang dibeli. Beri sorotan promo / kasir."
        },
        {
            "kode": "Dogs",
            "judul": "Perlu Dievaluasi",
            "warna": "var(--dn)",
            "jumlah": data_hitung.get("Dogs", 0),
            "arti": "Penjualan dan keuntungan rendah. Pertimbangkan ganti menu."
        }
    ]
    return daftar_kartu


# 1. Menampilkan filter terpadu di bagian atas halaman
filter_aktif = render_filter_bar("Performa Menu")
tanggal_awal = filter_aktif["start_date"]
tanggal_akhir = filter_aktif["end_date"]
jumlah_hari = filter_aktif["total_days"]

# Menampilkan header judul halaman
subjudul_halaman = f"Analisis profitabilitas dan popularitas menu untuk optimasi penawaran ({jumlah_hari} hari aktif)."
render_executive_header(
    title="Performa Menu",
    subtitle=subjudul_halaman
)

st.markdown(
    "<div style='font-size:12px; color:var(--mu); margin:-10px 0 16px 0;'>"
    "Catatan: Hanya menu resmi YouTap, tanpa transaksi input manual kasir."
    "</div>",
    unsafe_allow_html=True
)

# Menangani kondisi jika filter tidak memilih data apapun
if filter_aktif["is_empty_state"]:
    st.info("Pilih minimal satu opsi pada filter di atas untuk menampilkan data.")
    st.stop()

# 2. Mengambil data transaksi menu resmi dari database
tabel_menu_mentah = get_menu_performance_data(
    start_date=tanggal_awal,
    end_date=tanggal_akhir,
    categories=filter_aktif["categories"],
    payment_methods=filter_aktif["payment_methods"]
)

if tabel_menu_mentah.empty:
    st.markdown(
        f"""<div style='text-align:center; padding:40px 20px; background:var(--card); border:1px solid var(--border); border-radius:14px; margin:20px 0;'>
            <div style='color:var(--amber); margin-bottom:12px;'>{MOTIF_UAP}</div>
            <h3 style='margin:0 0 8px 0; color:var(--text);'>Tidak ada transaksi menu pada periode ini</h3>
            <p style='color:var(--mu); font-size:13.5px;'>Silakan sesuaikan pilihan tanggal atau kategori pada filter dock di atas.</p>
        </div>""",
        unsafe_allow_html=True
    )
    st.stop()

# 3. Filter cakupan menu (Semua, Reguler, Musiman) agar owner bisa menilai performa menu resmi terpisah dari seasonal
kolom_kosong, kolom_cakupan = st.columns([1, 1], vertical_alignment="center")
with kolom_cakupan:
    cakupan_menu = st.segmented_control(
        "Cakupan Menu:",
        options=["Semua", "Reguler", "Musiman"],
        default="Semua",
        key="widget_scope_menu",
        label_visibility="collapsed"
    )
    if cakupan_menu is None:
        cakupan_menu = "Semua"

if cakupan_menu == "Reguler":
    tabel_menu_mentah = tabel_menu_mentah[~tabel_menu_mentah["is_seasonal"]].copy()
elif cakupan_menu == "Musiman":
    tabel_menu_mentah = tabel_menu_mentah[tabel_menu_mentah["is_seasonal"]].copy()

if tabel_menu_mentah.empty:
    st.info(f"Tidak ada menu untuk cakupan {cakupan_menu} pada filter yang dipilih.")
    st.stop()

# 4. Hitung Fast/Slow Moving dan matriks 4 kuadran Kasavana & Smith untuk dasar pengelompokan strategi menu
tabel_pergerakan, rata_rata_porsi = calculate_item_movement(tabel_menu_mentah)
hasil_matriks = calculate_menu_engineering_matrix(tabel_menu_mentah)
tabel_matriks = hasil_matriks["df"]

# Merapikan format nama menu untuk tampilan visual
daftar_nama_pergerakan = []
for nama in tabel_pergerakan["product_name"]:
    daftar_nama_pergerakan.append(format_title_case(nama))
tabel_pergerakan["product_name_display"] = daftar_nama_pergerakan

daftar_nama_matriks = []
for nama in tabel_matriks["product_name"]:
    daftar_nama_matriks.append(format_title_case(nama))
tabel_matriks["product_name_display"] = daftar_nama_matriks

# Menghubungkan hasil kelompok kuadran dan margin ke tabel pergerakan menu
peta_kuadran = dict(zip(tabel_matriks["product_name"], tabel_matriks["quadrant"]))
kolom_margin_sumber = tabel_matriks.get("unit_margin", tabel_matriks.get("contribution_margin", 0.0))
peta_margin = dict(zip(tabel_matriks["product_name"], kolom_margin_sumber))

tabel_pergerakan["kuadran"] = tabel_pergerakan["product_name"].map(peta_kuadran).fillna("Dogs")
tabel_pergerakan["margin_per_unit"] = tabel_pergerakan["product_name"].map(peta_margin).fillna(0.0)

# Menghitung jumlah menu pada setiap kuadran
jumlah_per_kuadran = tabel_matriks["quadrant"].value_counts().to_dict()

if "selected_quadrant_filter" not in st.session_state:
    st.session_state["selected_quadrant_filter"] = "Semua"

kuadran_aktif = st.session_state["selected_quadrant_filter"]

# 5. Render 4 kartu kuadran interaktif; klik tombol Pilih akan menyaring tabel rincian di bawahnya
kolom_k1, kolom_k2, kolom_k3, kolom_k4 = st.columns(4, gap="small")
daftar_info_kartu = siapkan_kartu_kuadran(jumlah_per_kuadran)
daftar_kolom_kartu = [kolom_k1, kolom_k2, kolom_k3, kolom_k4]

for kol, data_k in zip(daftar_kolom_kartu, daftar_info_kartu):
    with kol:
        kartu_terpilih = (kuadran_aktif == data_k["kode"])
        if kartu_terpilih:
            latar_kartu = kamus_warna_tema.get("card_raised", "var(--raised)")
        else:
            latar_kartu = kamus_warna_tema.get("card", "var(--card)")

        st.markdown(
            f"""<div class='sc' style='border-top:3px solid {data_k["warna"]}; border-radius:16px 16px 0 0; border-bottom:none; background:{latar_kartu};'>
                <div class='sc-body' style='padding:20px 22px; min-height:152px; display:flex; flex-direction:column; justify-content:space-between;'>
                    <h4 style='color:{data_k["warna"]}; font-size:17px; font-weight:700; font-family:"Bricolage Grotesque", "Plus Jakarta Sans", sans-serif; letter-spacing:-0.01em; line-height:1.25; margin:0;'>{data_k["judul"]}</h4>
                    <b style='font-size:26px; font-weight:700; margin:6px 0; color:var(--tx); display:block;'>{data_k["jumlah"]} menu</b>
                    <p style='font-size:13px; line-height:1.45; color:var(--mu); margin:0;'>{data_k["arti"]}</p>
                </div>
            </div>""",
            unsafe_allow_html=True
        )

        label_tombol = "✓ Terpilih" if kartu_terpilih else f"Pilih {data_k['judul']}"
        tipe_tombol = "primary" if kartu_terpilih else "secondary"
        if st.button(label_tombol, key=f"btn_filter_q_{data_k['kode']}", use_container_width=True, type=tipe_tombol):
            if kartu_terpilih:
                st.session_state["selected_quadrant_filter"] = "Semua"
            else:
                st.session_state["selected_quadrant_filter"] = data_k["kode"]
            st.rerun()

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 6. Grafik batang horizontal Menu Terlaris (bisa switch Top 10/Semua & Qty/Pendapatan) dengan garis rata-rata
kolom_judul_bar, kolom_ctrl_top, kolom_ctrl_metrik = st.columns([2.0, 1.0, 1.0], vertical_alignment="center")
with kolom_judul_bar:
    st.markdown("<h3 style='margin:0;'>Menu Terlaris</h3>", unsafe_allow_html=True)

with kolom_ctrl_top:
    pilihan_tampilan = st.segmented_control(
        "Tampilan:",
        options=["Top 10", "Semua"],
        default="Top 10",
        key="widget_view_scope",
        label_visibility="collapsed"
    )
    if pilihan_tampilan is None:
        pilihan_tampilan = "Top 10"

with kolom_ctrl_metrik:
    pilihan_metrik = st.segmented_control(
        "Metrik:",
        options=["Jumlah terjual", "Pendapatan"],
        default="Jumlah terjual",
        key="widget_metric_toggle",
        label_visibility="collapsed"
    )
    if pilihan_metrik is None:
        pilihan_metrik = "Jumlah terjual"

kunci_metrik = "revenue" if pilihan_metrik == "Pendapatan" else "qty"
banyaknya_menu = 10 if pilihan_tampilan == "Top 10" else len(tabel_pergerakan)
kolom_nilai = "revenue" if pilihan_metrik == "Pendapatan" else "total_sold"

tabel_bar_terurut = tabel_pergerakan.sort_values(by=kolom_nilai, ascending=False).copy()
tabel_bar_terurut["total_quantity"] = tabel_bar_terurut["total_sold"]
tabel_bar_terurut["total_revenue"] = tabel_bar_terurut["revenue"]

menu_juara = tabel_bar_terurut.iloc[0]["product_name_display"]
nilai_juara = tabel_bar_terurut.iloc[0][kolom_nilai]

if kolom_nilai == "total_sold":
    teks_nilai_juara = f"{format_integer(int(nilai_juara))} porsi"
    nilai_rata_rata = float(rata_rata_porsi)
    teks_catatan_rata = f"* Garis putus-putus amber menandai ambang batas rata-rata penjualan menu ({format_integer(int(round(nilai_rata_rata)))} porsi)."
else:
    teks_nilai_juara = rp_jt(nilai_juara)
    nilai_rata_rata = float(tabel_bar_terurut["total_revenue"].mean()) if len(tabel_bar_terurut) > 0 else 0.0
    teks_catatan_rata = f"* Garis putus-putus amber menandai ambang batas rata-rata omzet menu ({rp(nilai_rata_rata)})."

deskripsi_bar = f"Menu terlaris nomor 1 adalah {menu_juara} dengan {teks_nilai_juara}."
gambar_svg_bar = svg_hb(tabel_bar_terurut, metric=kunci_metrik, top_n=banyaknya_menu, avg_val=nilai_rata_rata)

st.markdown(
    f"""<div class='cd' style='margin-top:6px;'>
        <p class='ds' style='margin:0 0 16px 0;'>{deskripsi_bar}</p>
        <div id='c5'>{gambar_svg_bar}</div>
        <p class='nt' style='margin-top:14px;'>{teks_catatan_rata}</p>
    </div>""",
    unsafe_allow_html=True
)

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 7. Tabel rincian menu dengan fitur cari nama & filter kuadran agar owner bisa langsung cek margin & kelompok tiap menu
st.markdown("<h2 class='sec'>Daftar Rincian Menu</h2>", unsafe_allow_html=True)

kolom_cari, kolom_saring_kuadran = st.columns([2, 1.5], vertical_alignment="bottom")
with kolom_cari:
    st.markdown("<label class='fb-label'>Cari Menu</label>", unsafe_allow_html=True)
    kata_kunci = st.text_input(
        "Cari Menu",
        placeholder="Ketik nama menu...",
        label_visibility="collapsed"
    ).strip().lower()

with kolom_saring_kuadran:
    st.markdown("<label class='fb-label'>Saring Kuadran</label>", unsafe_allow_html=True)
    daftar_opsi_kuadran = ["Semua", "Stars", "Plowhorses", "Puzzles", "Dogs"]
    indeks_pilihan_awal = 0
    if st.session_state["selected_quadrant_filter"] in daftar_opsi_kuadran:
        indeks_pilihan_awal = daftar_opsi_kuadran.index(st.session_state["selected_quadrant_filter"])

    kuadran_terpilih = st.selectbox(
        "Saring Kuadran:",
        options=daftar_opsi_kuadran,
        format_func=format_nama_kuadran,
        index=indeks_pilihan_awal,
        label_visibility="collapsed"
    )

tabel_tampil = tabel_pergerakan.copy()
if kuadran_terpilih != "Semua":
    tabel_tampil = tabel_tampil[tabel_tampil["kuadran"] == kuadran_terpilih]

if kata_kunci != "":
    tabel_tampil = tabel_tampil[tabel_tampil["product_name_display"].str.lower().str.contains(kata_kunci)]

if tabel_tampil.empty:
    isi_baris_tabel = "<tr><td colspan='6' style='color:var(--mu);text-align:center;height:80px;'>Tidak ada menu yang cocok.</td></tr>"
else:
    kumpulan_baris_html = []
    for indeks_baris, (_, baris_data) in enumerate(tabel_tampil.iterrows()):
        jeda_animasi = min(indeks_baris, 12)
        nama_produk = baris_data['product_name_display']
        kategori_produk = baris_data['product_category']
        jumlah_laku = format_integer(int(baris_data['total_sold']))
        omzet_menu = rp(baris_data['revenue'])
        keuntungan_satuan = rp(baris_data['margin_per_unit'])
        lencana_html = buat_lencana_kuadran(baris_data['kuadran'])

        baris_html = (
            f"<tr style='--r:{jeda_animasi};'>"
            f"<td>{nama_produk}</td>"
            f"<td>{kategori_produk}</td>"
            f"<td class='r'>{jumlah_laku}</td>"
            f"<td class='r'>{omzet_menu}</td>"
            f"<td class='r'>{keuntungan_satuan}</td>"
            f"<td>{lencana_html}</td>"
            f"</tr>"
        )
        kumpulan_baris_html.append(baris_html)
    isi_baris_tabel = "".join(kumpulan_baris_html)

tabel_lengkap_html = f"""
<div class='tw' style='width:100%; box-sizing:border-box;'>
    <table style='width:100%; border-collapse:collapse;'>
        <thead>
            <tr>
                <th style='width:28%;'>Menu</th>
                <th style='width:20%;'>Kategori</th>
                <th class='r' style='width:10%;'>Terjual</th>
                <th class='r' style='width:14%;'>Pendapatan</th>
                <th class='r' style='width:14%;'>Untung per Porsi</th>
                <th style='width:14%;'>Kelompok</th>
            </tr>
        </thead>
        <tbody>
            {isi_baris_tabel}
        </tbody>
    </table>
</div>
"""
st.markdown(tabel_lengkap_html, unsafe_allow_html=True)

# 9. Penjelasan metodologi Kasavana & Smith dalam komponen akordion
st.markdown(
    """<details>
        <summary>Tentang Analisis Menu Engineering &amp; Parameter Perhitungan</summary>
        <p>Menu dipetakan berdasarkan popularitas penjualan dan untung per porsi, lalu dibagi menjadi empat kelompok: Andalan, Laris Untung Tipis, Untung Besar Kurang Laku, dan Perlu Dievaluasi.</p>
    </details>""",
    unsafe_allow_html=True
)
