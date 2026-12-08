# pages/data_management.py
# Halaman Data: Pembaruan data transaksi POS YouTap, pipeline ETL otomatis,
# pratinjau data 3 sheet, dan ekspor laporan Excel gabungan.

import pandas as pd
import streamlit as st

try:
    from etl_pipeline import config
except ImportError:
    import config

from core.basket_analysis import mine_association_rules, merge_menu_variants
from core.database import (
    get_date_bounds,
    get_all_transaction_audit_data,
    get_menu_performance_data,
    get_raw_market_basket_transactions,
)
from core.excel_export import generate_three_sheet_excel
from core.menu_engineering import calculate_menu_engineering_matrix
from core.ui import (
    inject_custom_css,
    render_executive_header,
    is_dark_mode,
    format_integer,
)

from etl_pipeline import validate_file, compute_file_hash, execute_incremental_etl



def format_jam_transaksi(nilai_jam):
    """Mengubah angka jam transaksi menjadi format jam rapi (misal: 14.00)."""
    if pd.notna(nilai_jam):
        return f"{int(nilai_jam):02d}.00"
    return "-"


def format_status_musiman(apakah_musiman):
    """Memberikan label status menu apakah seasonal atau reguler."""
    if bool(apakah_musiman):
        return "Seasonal"
    return "Reguler"


def susun_lembar_transaksi(tabel_transaksi_audit):
    """Menyusun lembar kerja Excel pertama: rekap seluruh transaksi penjualan."""
    if tabel_transaksi_audit.empty:
        return pd.DataFrame()

    total_baris = len(tabel_transaksi_audit)
    lembar = pd.DataFrame()
    lembar["No"] = range(1, total_baris + 1)
    lembar["ID Transaksi"] = tabel_transaksi_audit.get("id_transaksi", "").astype(str)
    lembar["Tanggal"] = tabel_transaksi_audit.get("date", "").astype(str)
    lembar["Waktu"] = tabel_transaksi_audit.get("hour", 0).apply(format_jam_transaksi)
    lembar["Nama Menu"] = tabel_transaksi_audit.get("product_name", "").astype(str)
    lembar["Kategori Menu"] = tabel_transaksi_audit.get("product_category", "").astype(str)
    lembar["Status Seasonal"] = tabel_transaksi_audit.get("is_seasonal", False).apply(format_status_musiman)
    lembar["Kuantitas"] = tabel_transaksi_audit.get("quantity", 1).astype(int)
    lembar["Harga Satuan (Rp)"] = tabel_transaksi_audit.get("unit_price", 0).fillna(0).round(0).astype(int)
    lembar["Total Harga (Rp)"] = tabel_transaksi_audit.get("total_harga", 0).fillna(0).round(0).astype(int)
    lembar["Metode Pembayaran"] = tabel_transaksi_audit.get("payment_method", "-")
    lembar["Penerbit / Bank"] = tabel_transaksi_audit.get("payment_issuer", "-")
    return lembar

# rekap menu engineering matrix
def susun_lembar_menu(tabel_rekap_menu):
    """Menyusun lembar kerja Excel kedua: rekap matriks kinerja dan kuadran menu."""
    if tabel_rekap_menu.empty:
        return pd.DataFrame()

    kamus_keterangan_kuadran = {
        "Stars": "Menu Andalan",
        "Plowhorses": "Laris, Untung Tipis",
        "Puzzles": "Untung Besar, Kurang Laku",
        "Dogs": "Perlu Dievaluasi"
    }

    total_menu = len(tabel_rekap_menu)
    lembar = pd.DataFrame()
    lembar["No"] = range(1, total_menu + 1)
    lembar["Nama Menu"] = tabel_rekap_menu["product_name"]
    lembar["Kategori"] = tabel_rekap_menu["product_category"]
    lembar["Kuantitas Terjual"] = tabel_rekap_menu["total_sold"]
    lembar["Total Pendapatan (Rp)"] = tabel_rekap_menu["revenue"].round(0).astype(int)
    lembar["Margin per Unit (Rp)"] = tabel_rekap_menu["unit_margin"].round(0).astype(int)
    lembar["Popularitas / Menu Mix (%)"] = tabel_rekap_menu["menu_mix_pct"].round(2)
    lembar["Kuadran"] = tabel_rekap_menu["quadrant"]
    lembar["Keterangan"] = tabel_rekap_menu["quadrant"].map(kamus_keterangan_kuadran).fillna("-")
    return lembar


def susun_lembar_pola(tabel_aturan_asosiasi):
    """Menyusun lembar kerja Excel ketiga: daftar aturan pola pembelian menu."""
    if tabel_aturan_asosiasi.empty:
        return pd.DataFrame()

    total_aturan = len(tabel_aturan_asosiasi)
    lembar = pd.DataFrame()
    lembar["No"] = range(1, total_aturan + 1)
    lembar["Kalau Beli (Antecedent)"] = tabel_aturan_asosiasi["antecedent"]
    lembar["Sering Ikut Beli (Consequent)"] = tabel_aturan_asosiasi["consequent"]

    if "count_ab" in tabel_aturan_asosiasi:
        lembar["Jumlah Pasangan (k)"] = tabel_aturan_asosiasi["count_ab"]
    else:
        lembar["Jumlah Pasangan (k)"] = tabel_aturan_asosiasi.get("pair_count", 0)

    lembar["Support (%)"] = (tabel_aturan_asosiasi["support"] * 100).round(2)
    lembar["Confidence (%)"] = (tabel_aturan_asosiasi["confidence"] * 100).round(2)
    lembar["Lift Ratio"] = tabel_aturan_asosiasi["lift"].round(2)
    return lembar

# logika export 3 file
@st.cache_data(show_spinner="Menyiapkan data ekspor 3 sheet...")
def siapkan_seluruh_laporan_excel():
    """Mengambil data dari database dan menyusun berkas Excel 3 lembar kerja."""
    tanggal_awal, tanggal_akhir = get_date_bounds()

    # 1. Lembar Transaksi Penjualan
    data_transaksi_mentah = get_all_transaction_audit_data()
    lembar_transaksi = susun_lembar_transaksi(data_transaksi_mentah)

    # 2. Lembar Kinerja Menu (Menu Engineering)
    data_menu_mentah = get_menu_performance_data(start_date=tanggal_awal, end_date=tanggal_akhir)
    if not data_menu_mentah.empty:
        hasil_matriks = calculate_menu_engineering_matrix(data_menu_mentah)
        df_matriks = hasil_matriks["df"]
    else:
        df_matriks = pd.DataFrame()
    lembar_menu = susun_lembar_menu(df_matriks)

    # 3. Lembar Pola Pembelian (Market Basket Analysis)
    data_keranjang_mentah = get_raw_market_basket_transactions(
        start_date=tanggal_awal, end_date=tanggal_akhir
    )
    if not data_keranjang_mentah.empty:
        data_keranjang_bersih = merge_menu_variants(data_keranjang_mentah, exclude_seasonal=True)
    else:
        data_keranjang_bersih = pd.DataFrame()

    aturan_df, _, _ = mine_association_rules(
        raw_df=data_keranjang_bersih,
        min_pair_count=config.APRIORI_MIN_PAIR_COUNT,
        min_support=config.APRIORI_MIN_SUPPORT,
        min_confidence=config.APRIORI_MIN_CONFIDENCE,
        min_lift=config.APRIORI_MIN_LIFT,
        exclude_seasonal=True
    )
    lembar_pola = susun_lembar_pola(aturan_df)

    # Gabungkan menjadi file biner Excel (.xlsx)
    berkas_excel_biner = generate_three_sheet_excel(lembar_transaksi, lembar_menu, lembar_pola)
    return lembar_transaksi, lembar_menu, lembar_pola, berkas_excel_biner


# 1. Injeksi Gaya dan Konfigurasi
inject_custom_css()
dark = is_dark_mode()

# 2. Header Eksekutif
render_executive_header(
    title="Data",
    subtitle="Pembaruan data transaksi POS YouTap dan ekspor laporan Excel gabungan."
)

if "processed_file_hashes" not in st.session_state:
    st.session_state["processed_file_hashes"] = set()

if "last_upload_summary" not in st.session_state:
    st.session_state["last_upload_summary"] = None

# 3. Kartu Unggah / Upload Data Transaksi Penjualan
st.markdown(
    """<div class='cd' style='margin-bottom:16px;'>
        <h3>Unggah Data Transaksi Penjualan</h3>
        <p class='ds' style='margin:4px 0 12px 0;'>Pembaruan data otomatis menggunakan berkas rekapan laporan sistem POS YouTap.</p>
    </div>""",
    unsafe_allow_html=True
)

# Logika Upload Data (extract -> load dan di dalem load jalanin transform serta upload db)
berkas_diunggah = st.file_uploader(
    "Pilih berkas rekapan transaksi (.csv atau .xlsx)",
    type=["csv", "xlsx"],
    key="widget_file_uploader",
    help="Seret dan lepaskan berkas laporan penjualan YouTap ke sini.",
    label_visibility="collapsed"
)

st.markdown(
    """<p class='nt' style='margin-top:-6px; margin-bottom:16px;'>
        Format berkas: <b>.csv</b> atau <b>.xlsx</b> (maksimum 10 MB). Sistem secara otomatis mengabaikan transaksi yang sudah pernah dimuat agar tidak terjadi duplikasi.
    </p>""",
    unsafe_allow_html=True
)

# sinkronisasi ke DB lalu jalankan ETL incremental (hanya memuat transaksi baru agar anti-duplikat)
if berkas_diunggah is not None:
    apakah_valid, pesan_error, data_mentah = validate_file(berkas_diunggah)

    if not apakah_valid:
        st.error(f"Validasi berkas gagal: {pesan_error}")
    else:
        kode_hash = compute_file_hash(berkas_diunggah)
        if kode_hash not in st.session_state["processed_file_hashes"]:
            with st.spinner("Memproses sinkronisasi data transaksi..."):
                ringkasan_proses = execute_incremental_etl(
                    df_raw=data_mentah,
                    file_name=berkas_diunggah.name,
                    file_size=berkas_diunggah.size,
                    file_hash=kode_hash
                )
                st.session_state["processed_file_hashes"].add(kode_hash)
                st.session_state["last_upload_summary"] = ringkasan_proses
                st.cache_data.clear()

# Tampilkan ringkasan hasil sinkronisasi
ringkasan_unggah = st.session_state["last_upload_summary"]
if ringkasan_unggah is not None:
    st.markdown(
        """<div style='margin-bottom:16px; padding:12px 14px; background:rgba(30, 142, 90, 0.08); border:1px solid rgba(30, 142, 90, 0.25); border-radius:var(--r-md);'>
            <div style='font-weight:700; font-size:13px; color:var(--up); margin-bottom:8px;'>
                ✓ Berkas transaksi berhasil diproses dan dimuat ke database
            </div>
        </div>""",
        unsafe_allow_html=True
    )
    kol1, kol2, kol3, kol4, kol5 = st.columns(5)
    with kol1:
        st.metric("Baris Dibaca", format_integer(ringkasan_unggah["rows_read"]))
    with kol2:
        st.metric("Baris Baru Dimuat", format_integer(ringkasan_unggah["rows_loaded"]))
    with kol3:
        st.metric("Duplikat Dilewati", format_integer(ringkasan_unggah["rows_duplicate"]))
    with kol4:
        st.metric("Input Manual", format_integer(ringkasan_unggah["manual_names"]))
    with kol5:
        st.metric("Harga Dikoreksi", format_integer(ringkasan_unggah["manual_prices"]))

# 4. Susun 3 sheet laporan (Transaksi, Rekap Menu, Aturan Pola) untuk pratinjau UI dan unduhan Excel terpadu
lembar_transaksi, lembar_menu, lembar_pola, berkas_excel_biner = siapkan_seluruh_laporan_excel()

# 5. Kartu Ekspor Laporan Excel
kol_teks_ekspor, kol_tombol_ekspor = st.columns([2.5, 1.5], vertical_alignment="center")

with kol_teks_ekspor:
    st.markdown(
        f"""<div class='cd' style='margin-bottom:0;'>
            <h3>Ekspor Laporan Excel</h3>
            <p class='ds' style='margin:6px 0 0;'>
                Unduh berkas Excel terpadu berisi 3 lembar kerja: <b>Transaksi Penjualan</b> ({format_integer(len(lembar_transaksi))} baris),
                <b>Rekap Menu</b> ({format_integer(len(lembar_menu))} menu), dan <b>Aturan Pola</b> ({format_integer(len(lembar_pola))} aturan).
            </p>
        </div>""",
        unsafe_allow_html=True
    )

with kol_tombol_ekspor:
    st.download_button(
        label="Unduh Laporan Excel (3 Sheet)",
        data=berkas_excel_biner,
        file_name="laporan_analisis_crema_coffee.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        icon=":material/download:",
        type="primary",
        use_container_width=True,
        help="Unduh berkas Excel lengkap berisi lembar kerja Transaksi, Rekap Menu, dan Pola Pembelian."
    )

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 6. Kartu Pratinjau Data (Pilihan 3 Lembar Kerja)
pilihan_lembar = st.segmented_control(
    "Pilih Lembar Kerja:",
    options=[
        f"Transaksi Penjualan ({format_integer(len(lembar_transaksi))})",
        f"Rekap Menu ({format_integer(len(lembar_menu))})",
        f"Pola Pembelian ({format_integer(len(lembar_pola))})"
    ],
    default=f"Transaksi Penjualan ({format_integer(len(lembar_transaksi))})",
    key="widget_data_tabs",
    label_visibility="collapsed"
)

st.markdown(
    """<p class='nt' style='margin:8px 0 10px 0;'>
        Pratinjau 100 baris pertama dari data transaksi penjualan bersih hasil sinkronisasi.
    </p>""",
    unsafe_allow_html=True
)

if "Transaksi Penjualan" in pilihan_lembar:
    if lembar_transaksi.empty:
        st.info("Data transaksi belum tersedia.")
    else:
        st.dataframe(lembar_transaksi.head(100), width="stretch", hide_index=True)
elif "Rekap Menu" in pilihan_lembar:
    if lembar_menu.empty:
        st.info("Hasil rekap menu belum tersedia.")
    else:
        st.dataframe(lembar_menu, width="stretch", hide_index=True)
else:
    if lembar_pola.empty:
        st.info("Hasil pola pembelian belum tersedia.")
    else:
        st.dataframe(lembar_pola, width="stretch", hide_index=True)
