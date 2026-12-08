# pages/overview.py
# Halaman Ringkasan Penjualan Crema Coffee Gandaria

import numpy as np
import pandas as pd
import streamlit as st

try:
    from etl_pipeline.config import MONTH_SHORT_NAMES_ID, DAY_NAMES_ID
except ImportError:
    from config import MONTH_SHORT_NAMES_ID, DAY_NAMES_ID

from core.format import rp_jt, format_integer, format_decimal
from core.chart import svg_bars, svg_line, svg_donut, svg_heat
from core.aset import MOTIF_UAP

try:
    from core.database import (
        get_overview_kpis,
        get_kpi_comparison,
        get_excluded_manual_revenue,
        get_monthly_revenue_trend,
        get_daily_revenue_trend,
        get_weekday_weekend_distribution,
        get_hourly_heatmap_distribution
    )
except ImportError:
    from database import (
        get_overview_kpis,
        get_kpi_comparison,
        get_excluded_manual_revenue,
        get_monthly_revenue_trend,
        get_daily_revenue_trend,
        get_weekday_weekend_distribution,
        get_hourly_heatmap_distribution
    )

try:
    from core.filters import render_filter_bar, reset_filters_to_default
    from core.ui import inject_custom_css, render_executive_header, render_kpi_hero
except ImportError:
    from filters import render_filter_bar, reset_filters_to_default
    from ui import inject_custom_css, render_executive_header, render_kpi_hero


# Pasang gaya visual CSS terpadu
inject_custom_css()


def format_tanggal_singkat(nilai_tanggal):
    """Mengubah objek tanggal menjadi teks singkatan tanggal dan bulan (contoh: 24 Agu)."""
    if hasattr(nilai_tanggal, "strftime"):
        return nilai_tanggal.strftime("%d %b")
    return str(nilai_tanggal)


def cari_puncak_penjualan_bulanan(tabel_bulanan):
    """Menemukan bulan dengan pendapatan tertinggi untuk teks ringkasan kartu."""
    if tabel_bulanan.empty:
        return "Jan ’26", 30500000.0, "Rp 30,5 jt · Jan ’26"

    posisi_tertinggi = tabel_bulanan["revenue"].idxmax()
    baris_puncak = tabel_bulanan.iloc[posisi_tertinggi]

    nomor_bulan = int(baris_puncak["month"])
    nama_bulan = MONTH_SHORT_NAMES_ID.get(nomor_bulan, str(nomor_bulan))
    digit_tahun = str(int(baris_puncak["year"]))[2:]
    label_puncak = f"{nama_bulan} ’{digit_tahun}"

    pendapatan_puncak = float(baris_puncak["revenue"])
    teks_puncak = f"{rp_jt(pendapatan_puncak)} · {label_puncak}"
    return label_puncak, pendapatan_puncak, teks_puncak


def susun_matriks_jam_operasional(tabel_jam):
    """Menyusun matriks hari dan jam 07.00 sampai 22.00 untuk visualisasi peta panas."""
    tabel_bersih = tabel_jam[tabel_jam["hour"].between(7, 22)].copy()
    matriks_pivot = tabel_bersih.pivot(
        index="day_of_week",
        columns="hour",
        values="orders"
    ).fillna(0)

    # Memastikan ketujuh hari (Senin sampai Minggu) selalu ada di dalam tabel
    for nomor_hari in range(7):
        if nomor_hari not in matriks_pivot.index:
            matriks_pivot.loc[nomor_hari] = 0

    matriks_urut = matriks_pivot.sort_index()
    daftar_nama_hari = [DAY_NAMES_ID[hari] for hari in matriks_urut.index]
    matriks_urut.index = daftar_nama_hari
    return matriks_urut


# 1. Tarik filter aktif dari bar atas (tanggal, kategori, pembayaran) supaya semua KPI dan grafik di bawah sinkron
filter_aktif = render_filter_bar("Ringkasan")
tanggal_awal = filter_aktif["start_date"]
tanggal_akhir = filter_aktif["end_date"]
jumlah_hari = filter_aktif["total_days"]

# 2. Render judul halaman beserta ringkasan jumlah hari aktif dari filter
subjudul_halaman = f"Performa pendapatan, volume pesanan, dan pola konsumen ({jumlah_hari} hari aktif)."
render_executive_header(
    title="Ringkasan Penjualan",
    subtitle=subjudul_halaman
)

# 3. Tampilkan empty state + tombol reset jika kombinasi filter tidak menghasilkan data sama sekali
if filter_aktif["is_empty_state"]:
    st.markdown(
        f"""<div style='text-align:center; padding:40px 20px; background:var(--card); border:1px solid var(--border); border-radius:14px; margin:20px 0;'>
            <div style='color:var(--amber); margin-bottom:12px;'>{MOTIF_UAP}</div>
            <h3 style='margin:0 0 8px 0; color:var(--text);'>Tidak ada transaksi pada periode ini</h3>
            <p style='color:var(--mu); font-size:13.5px; margin:0 0 16px 0;'>Silakan sesuaikan pilihan tanggal, kategori, atau metode pembayaran pada filter dock di atas.</p>
        </div>""",
        unsafe_allow_html=True
    )
    if st.button("Reset Filter", type="primary", key="btn_empty_reset"):
        reset_filters_to_default()
        st.rerun()
    st.stop()

# 4. Hitung 5 KPI utama & delta perbandingan periode untuk mengisi 5 kartu hero beserta bar targetnya
data_kpi = get_overview_kpis(
    start_date=tanggal_awal,
    end_date=tanggal_akhir,
    categories=filter_aktif["categories"],
    payment_methods=filter_aktif["payment_methods"],
    include_manual=filter_aktif["include_manual"],
    categories_is_all=filter_aktif["categories_is_all"]
)

selisih_periode_lalu = get_kpi_comparison(
    start_date=tanggal_awal,
    end_date=tanggal_akhir,
    categories=filter_aktif["categories"],
    payment_methods=filter_aktif["payment_methods"],
    include_manual=filter_aktif["include_manual"],
    categories_is_all=filter_aktif["categories_is_all"],
    curr_kpi=data_kpi
)

# Menentukan apakah rentang waktu tergolong pendek (kurang dari 90 hari)
rentang_pendek = (jumlah_hari < 90)

tabel_bulanan = get_monthly_revenue_trend(
    start_date=tanggal_awal,
    end_date=tanggal_akhir,
    categories=filter_aktif["categories"],
    payment_methods=filter_aktif["payment_methods"],
    include_manual=filter_aktif["include_manual"],
    categories_is_all=filter_aktif["categories_is_all"]
)

label_puncak, omzet_puncak, teks_puncak = cari_puncak_penjualan_bulanan(tabel_bulanan)

# Menghitung nilai rata-rata harian secara aman
rata_rata_harian = 0.0
rata_rata_nota = 0.0
if jumlah_hari > 0:
    rata_rata_harian = float(data_kpi["revenue"]) / jumlah_hari
    rata_rata_nota = int(data_kpi["orders"]) / jumlah_hari

render_kpi_hero(
    total_rev=float(data_kpi["revenue"]),
    orders=int(data_kpi["orders"]),
    aov=float(data_kpi["aov"]),
    basket_size=float(data_kpi["basket_size"]),
    items_sold=int(data_kpi["items_sold"]),
    daily_avg=rata_rata_harian,
    peak_label=teks_puncak,
    nota_per_hari=rata_rata_nota,
    menu_count=64,
    deltas=selisih_periode_lalu,
    total_days=jumlah_hari
)

# Catatan kaki jika ada transaksi input manual kasir yang tidak diikutsertakan
manual_tidak_masuk = not (filter_aktif["include_manual"] and filter_aktif["categories_is_all"])
if manual_tidak_masuk:
    omzet_manual = get_excluded_manual_revenue(
        tanggal_awal,
        tanggal_akhir,
        filter_aktif["payment_methods"]
    )
    if omzet_manual > 0:
        st.markdown(
            f"<div style='font-size:12px; color:var(--mu); margin-top:8px;'>"
            f"Belum termasuk {rp_jt(omzet_manual)} input manual."
            f"</div>",
            unsafe_allow_html=True
        )

# 5. Baris Grafik 1: Tren Omzet (otomatis harian jika <90 hari agar detail, bulanan jika >=90 hari) & Donat Hari Kerja vs Akhir Pekan
kolom_grafik_omzet, kolom_grafik_donut = st.columns([8, 4], gap="medium")

with kolom_grafik_omzet:
    if rentang_pendek:
        tabel_harian = get_daily_revenue_trend(
            start_date=tanggal_awal,
            end_date=tanggal_akhir,
            categories=filter_aktif["categories"],
            payment_methods=filter_aktif["payment_methods"],
            include_manual=filter_aktif["include_manual"],
            categories_is_all=filter_aktif["categories_is_all"]
        )
        if tabel_harian.empty:
            konten_svg_bar = "<p style='color:var(--mu);'>Tidak ada data transaksi.</p>"
            deskripsi_omzet = "Tidak ada data pada periode ini."
        else:
            daftar_teks_tanggal = []
            for tgl in tabel_harian["date"]:
                daftar_teks_tanggal.append(format_tanggal_singkat(tgl))
            tabel_harian["date_str"] = daftar_teks_tanggal

            posisi_harian_tertinggi = tabel_harian["revenue"].idxmax()
            tanggal_rekor = tabel_harian.loc[posisi_harian_tertinggi, "date_str"]
            omzet_rekor = tabel_harian.loc[posisi_harian_tertinggi, "revenue"]
            deskripsi_omzet = f"Puncak penjualan harian pada {tanggal_rekor} sebesar {rp_jt(omzet_rekor)}."

            data_chart_harian = pd.DataFrame({
                "revenue": tabel_harian["revenue"].tolist(),
                "date": tabel_harian["date"].tolist()
            })
            konten_svg_bar = svg_bars(data_chart_harian)
    else:
        deskripsi_omzet = f"Puncak penjualan di {label_puncak} sebesar {rp_jt(omzet_puncak)}."
        konten_svg_bar = svg_bars(tabel_bulanan)

    st.markdown(
        f"""<div class='cd'>
            <h3>Tren Pendapatan Bulanan</h3>
            <p class='ds'>{deskripsi_omzet}</p>
            <div id='c1'>{konten_svg_bar}</div>
            <p class='nt'>* Bar berwarna pucat pada Agu ’25 dan Agu ’26 menandakan periode data bulan belum penuh.</p>
        </div>""",
        unsafe_allow_html=True
    )

with kolom_grafik_donut:
    tabel_pola_hari = get_weekday_weekend_distribution(
        start_date=tanggal_awal,
        end_date=tanggal_akhir,
        categories=filter_aktif["categories"],
        payment_methods=filter_aktif["payment_methods"],
        include_manual=filter_aktif["include_manual"],
        categories_is_all=filter_aktif["categories_is_all"]
    )
    if tabel_pola_hari.empty:
        svg_donut_konten = "<p style='color:var(--mu);'>Tidak ada data.</p>"
        deskripsi_donut = "Tidak ada data hari belanja."
        omzet_hari_kerja = 0.0
        omzet_akhir_pekan = 0.0
    else:
        total_omzet_hari = tabel_pola_hari["revenue"].sum()
        baris_hari_kerja = tabel_pola_hari[~tabel_pola_hari["is_weekend"]]
        baris_akhir_pekan = tabel_pola_hari[tabel_pola_hari["is_weekend"]]

        omzet_hari_kerja = baris_hari_kerja["revenue"].sum()
        omzet_akhir_pekan = baris_akhir_pekan["revenue"].sum()

        persentase_akhir_pekan = 0.0
        if total_omzet_hari > 0:
            persentase_akhir_pekan = (omzet_akhir_pekan / total_omzet_hari) * 100.0

        persen_teks = format_decimal(persentase_akhir_pekan, 1)
        deskripsi_donut = f"Akhir pekan menyumbang {persen_teks}% total omzet penjualan."
        svg_donut_konten = svg_donut(float(omzet_hari_kerja), float(omzet_akhir_pekan))

    st.markdown(
        f"""<div class='cd'>
            <h3>Pola Hari Belanja</h3>
            <p class='ds'>{deskripsi_donut}</p>
            <div id='c3'>{svg_donut_konten}</div>
            <div style='display:flex; justify-content:space-between; font-size:13px; margin-top:8px;'>
                <span>Hari Kerja: <b>{rp_jt(omzet_hari_kerja)}</b></span>
                <span>Akhir Pekan: <b style='color:var(--amber);'>{rp_jt(omzet_akhir_pekan)}</b></span>
            </div>
        </div>""",
        unsafe_allow_html=True
    )

# 6. Baris Grafik 2: Tren Rata-rata Belanja per Nota (AOV) & Heatmap Jam Sibuk (Senin-Minggu x 07.00-22.00)
kolom_grafik_aov, kolom_grafik_jam = st.columns([5, 7], gap="medium")

with kolom_grafik_aov:
    # Memilih sumber data garis: bulanan jika rentang panjang, harian jika rentang pendek
    if (not rentang_pendek) and (not tabel_bulanan.empty):
        tabel_aov = tabel_bulanan.copy()
    else:
        tabel_aov = get_daily_revenue_trend(
            start_date=tanggal_awal,
            end_date=tanggal_akhir,
            categories=filter_aktif["categories"],
            payment_methods=filter_aktif["payment_methods"],
            include_manual=filter_aktif["include_manual"],
            categories_is_all=filter_aktif["categories_is_all"]
        )

    if tabel_aov.empty:
        svg_garis_aov = "<p style='color:var(--mu);'>Tidak ada data.</p>"
        deskripsi_aov = "Tidak ada data transaksi."
    else:
        # Menghitung AOV (Omzet dibagi Pesanan)
        tabel_aov["aov"] = np.where(
            tabel_aov["orders"] > 0,
            tabel_aov["revenue"] / tabel_aov["orders"],
            0.0
        )
        rata_rata_aov = tabel_aov["aov"].mean()
        deskripsi_aov = f"Rata-rata belanja stabil di kisaran {rp_jt(rata_rata_aov)} per transaksi."

        daftar_label_sumbu_x = []
        if "month" in tabel_aov.columns:
            for baris in tabel_aov.itertuples():
                nm_bln = MONTH_SHORT_NAMES_ID[int(baris.month)]
                thn = str(int(baris.year))[2:]
                daftar_label_sumbu_x.append(f"{nm_bln} ’{thn}")
        else:
            for tgl in tabel_aov["date"]:
                daftar_label_sumbu_x.append(format_tanggal_singkat(tgl))

        tabel_aov["x_label"] = daftar_label_sumbu_x
        svg_garis_aov = svg_line(tabel_aov)

    st.markdown(
        f"""<div class='cd'>
            <h3>Tren Rata-rata Belanja</h3>
            <p class='ds'>{deskripsi_aov}</p>
            <div id='c2'>{svg_garis_aov}</div>
        </div>""",
        unsafe_allow_html=True
    )

with kolom_grafik_jam:
    tabel_jam_transaksi = get_hourly_heatmap_distribution(
        start_date=tanggal_awal,
        end_date=tanggal_akhir,
        categories=filter_aktif["categories"],
        payment_methods=filter_aktif["payment_methods"],
        include_manual=filter_aktif["include_manual"],
        categories_is_all=filter_aktif["categories_is_all"]
    )

    if tabel_jam_transaksi.empty:
        svg_peta_panas = "<p style='color:var(--mu);'>Tidak ada data jam transaksi.</p>"
        deskripsi_jam = "Tidak ada data jam transaksi."
    else:
        jam_operasional = tabel_jam_transaksi[tabel_jam_transaksi["hour"].between(7, 22)].copy()
        tiga_slot_teramai = jam_operasional.sort_values(by="orders", ascending=False).head(3)

        slot_juara = tiga_slot_teramai.iloc[0]
        hari_juara = DAY_NAMES_ID[int(slot_juara["day_of_week"])]
        jam_juara = f"{int(slot_juara['hour']):02d}.00"
        jumlah_transaksi_juara = int(slot_juara["orders"])
        transaksi_teks = format_integer(jumlah_transaksi_juara)

        deskripsi_jam = f"Paling ramai {hari_juara} jam {jam_juara} dengan {transaksi_teks} transaksi."

        matriks_pivot_jam = susun_matriks_jam_operasional(tabel_jam_transaksi)
        svg_peta_panas = svg_heat(matriks_pivot_jam)

    st.markdown(
        f"""<div class='cd'>
            <h3>Jam Operasional Tersibuk</h3>
            <p class='ds'>{deskripsi_jam}</p>
            <div id='c4'>{svg_peta_panas}</div>
            <p class='nt'>* Angka berlatar amber menandai 3 slot jam dan hari dengan volume transaksi tertinggi kedai.</p>
        </div>""",
        unsafe_allow_html=True
    )
