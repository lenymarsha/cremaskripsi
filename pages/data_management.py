# pages/data_management.py
# Halaman Data: Pembaruan data transaksi POS YouTap, pipeline ETL otomatis,
# pratinjau data 3 sheet, dan ekspor laporan Excel gabungan.

import pandas as pd
import streamlit as st

import config
from basket_analysis import mine_association_rules, merge_menu_variants
from database import (
    get_date_bounds,
    get_latest_upload_info,
    get_all_transaction_audit_data,
    get_menu_performance_data,
    get_raw_market_basket_transactions,
)
from etl import validate_file, compute_file_hash, execute_incremental_etl
from excel_export import generate_three_sheet_excel
from menu_engineering import calculate_menu_engineering_matrix
from ui import (
    inject_custom_css,
    render_executive_header,
    is_dark_mode,
    format_integer,
)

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

# 3. Kartu 1: Unggah Data Transaksi Penjualan (.cd)
st.markdown(
    """<div class='cd' style='margin-bottom:16px;'>
        <h3>Unggah Data Transaksi Penjualan</h3>
        <p class='ds' style='margin:4px 0 12px 0;'>Pembaruan data otomatis menggunakan berkas rekapan laporan sistem POS YouTap.</p>
    </div>""",
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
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

if uploaded_file is not None:
    is_valid, err_msg, df_raw = validate_file(uploaded_file)

    if not is_valid:
        st.error(f"Validasi berkas gagal: {err_msg}")
    else:
        f_hash = compute_file_hash(uploaded_file)
        if f_hash not in st.session_state["processed_file_hashes"]:
            with st.spinner("Memproses sinkronisasi data transaksi..."):
                summary_res = execute_incremental_etl(
                    df_raw=df_raw,
                    file_name=uploaded_file.name,
                    file_size=uploaded_file.size,
                    file_hash=f_hash
                )
                st.session_state["processed_file_hashes"].add(f_hash)
                st.session_state["last_upload_summary"] = summary_res
                st.cache_data.clear()

upload_summary = st.session_state["last_upload_summary"]
if upload_summary is not None:
    st.markdown(
        """<div style='margin-bottom:16px; padding:12px 14px; background:rgba(30, 142, 90, 0.08); border:1px solid rgba(30, 142, 90, 0.25); border-radius:var(--r-md);'>
            <div style='font-weight:700; font-size:13px; color:var(--up); margin-bottom:8px;'>
                ✓ Berkas transaksi berhasil diproses dan dimuat ke database
            </div>
        </div>""",
        unsafe_allow_html=True
    )
    s1, s2, s3, s4, s5 = st.columns(5)
    with s1:
        st.metric("Baris Dibaca", format_integer(upload_summary["rows_read"]))
    with s2:
        st.metric("Baris Baru Dimuat", format_integer(upload_summary["rows_loaded"]))
    with s3:
        st.metric("Duplikat Dilewati", format_integer(upload_summary["rows_duplicate"]))
    with s4:
        st.metric("Input Manual", format_integer(upload_summary["manual_names"]))
    with s5:
        st.metric("Harga Dikoreksi", format_integer(upload_summary["manual_prices"]))

# 4. Persiapan Data Ekspor 3 Sheet
@st.cache_data(show_spinner="Menyiapkan data ekspor 3 sheet...")
def prepare_export_datasets():
    min_date, max_date = get_date_bounds()

    raw_tx_df = get_all_transaction_audit_data()
    export_etl = pd.DataFrame()
    if not raw_tx_df.empty:
        export_etl["No"] = range(1, len(raw_tx_df) + 1)
        export_etl["ID Transaksi"] = raw_tx_df.get("id_transaksi", "").astype(str)
        export_etl["Tanggal"] = raw_tx_df.get("date", "").astype(str)
        export_etl["Waktu"] = raw_tx_df.get("hour", 0).apply(lambda h: f"{int(h):02d}.00" if pd.notna(h) else "-")
        export_etl["Nama Menu"] = raw_tx_df.get("product_name", "").astype(str)
        export_etl["Kategori Menu"] = raw_tx_df.get("product_category", "").astype(str)
        export_etl["Status Seasonal"] = raw_tx_df.get("is_seasonal", False).apply(lambda s: "Seasonal" if bool(s) else "Reguler")
        export_etl["Kuantitas"] = raw_tx_df.get("quantity", 1).astype(int)
        export_etl["Harga Satuan (Rp)"] = raw_tx_df.get("unit_price", 0).fillna(0).round(0).astype(int)
        export_etl["Total Harga (Rp)"] = raw_tx_df.get("total_harga", 0).fillna(0).round(0).astype(int)
        export_etl["Metode Pembayaran"] = raw_tx_df.get("payment_method", "-")
        export_etl["Penerbit / Bank"] = raw_tx_df.get("payment_issuer", "-")

    raw_menu_df = get_menu_performance_data(start_date=min_date, end_date=max_date)
    mem_matrix = calculate_menu_engineering_matrix(raw_menu_df) if not raw_menu_df.empty else {"df": pd.DataFrame()}
    df_mem_res = mem_matrix["df"]

    export_mem = pd.DataFrame()
    if not df_mem_res.empty:
        export_mem["No"] = range(1, len(df_mem_res) + 1)
        export_mem["Nama Menu"] = df_mem_res["product_name"]
        export_mem["Kategori"] = df_mem_res["product_category"]
        export_mem["Kuantitas Terjual"] = df_mem_res["total_sold"]
        export_mem["Total Pendapatan (Rp)"] = df_mem_res["revenue"].round(0).astype(int)
        export_mem["Margin per Unit (Rp)"] = df_mem_res["unit_margin"].round(0).astype(int)
        export_mem["Popularitas / Menu Mix (%)"] = df_mem_res["menu_mix_pct"].round(2)
        export_mem["Kuadran"] = df_mem_res["quadrant"]

    mba_tx_df = get_raw_market_basket_transactions(start_date=min_date, end_date=max_date)
    if not mba_tx_df.empty:
        mba_tx_df = merge_menu_variants(mba_tx_df, exclude_seasonal=True)
    rules_df, _, _ = mine_association_rules(
        raw_df=mba_tx_df,
        min_pair_count=config.APRIORI_MIN_PAIR_COUNT,
        min_support=config.APRIORI_MIN_SUPPORT,
        min_confidence=config.APRIORI_MIN_CONFIDENCE,
        min_lift=config.APRIORI_MIN_LIFT,
        exclude_seasonal=True
    )

    export_mba = pd.DataFrame()
    if not rules_df.empty:
        export_mba["No"] = range(1, len(rules_df) + 1)
        export_mba["Kalau Beli (Antecedent)"] = rules_df["antecedent"]
        export_mba["Sering Ikut Beli (Consequent)"] = rules_df["consequent"]
        export_mba["Jumlah Pasangan (k)"] = rules_df.get("count_ab", rules_df.get("pair_count", 0))
        export_mba["Support (%)"] = (rules_df["support"] * 100).round(2)
        export_mba["Confidence (%)"] = (rules_df["confidence"] * 100).round(2)
        export_mba["Lift Ratio"] = rules_df["lift"].round(2)

    excel_bytes = generate_three_sheet_excel(export_etl, export_mem, export_mba)
    return export_etl, export_mem, export_mba, excel_bytes

export_etl, export_mem, export_mba, excel_bytes = prepare_export_datasets()

# 5. Kartu 2: Ekspor Laporan Excel (.cd .ex2)
col_exp_text, col_exp_act = st.columns([2.5, 1.5], vertical_alignment="center")

with col_exp_text:
    st.markdown(
        f"""<div class='cd' style='margin-bottom:0;'>
            <h3>Ekspor Laporan Excel</h3>
            <p class='ds' style='margin:6px 0 0;'>
                Unduh berkas Excel terpadu berisi 3 lembar kerja: <b>Transaksi Penjualan</b> ({format_integer(len(export_etl))} baris),
                <b>Rekap Menu</b> ({format_integer(len(export_mem))} menu), dan <b>Aturan Pola</b> ({format_integer(len(export_mba))} aturan).
            </p>
        </div>""",
        unsafe_allow_html=True
    )

with col_exp_act:
    st.download_button(
        label="Unduh Laporan Excel (3 Sheet)",
        data=excel_bytes,
        file_name="laporan_analisis_crema_coffee.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        icon=":material/download:",
        type="primary",
        use_container_width=True,
        help="Unduh berkas Excel lengkap berisi lembar kerja Transaksi, Rekap Menu, dan Pola Pembelian."
    )

st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)

# 6. Kartu 3: Pratinjau Data (3 Lembar Kerja) (.cd)
tab_choice = st.segmented_control(
    "Pilih Lembar Kerja:",
    options=[
        f"Transaksi Penjualan ({format_integer(len(export_etl))})",
        f"Rekap Menu ({format_integer(len(export_mem))})",
        f"Pola Pembelian ({format_integer(len(export_mba))})"
    ],
    default=f"Transaksi Penjualan ({format_integer(len(export_etl))})",
    key="widget_data_tabs",
    label_visibility="collapsed"
)

st.markdown(
    """<p class='nt' style='margin:8px 0 10px 0;'>
        Pratinjau 100 baris pertama dari data transaksi penjualan bersih hasil sinkronisasi.
    </p>""",
    unsafe_allow_html=True
)

if "Transaksi Penjualan" in tab_choice:
    if export_etl.empty:
        st.info("Data transaksi belum tersedia.")
    else:
        st.dataframe(export_etl.head(100), width="stretch", hide_index=True)
elif "Rekap Menu" in tab_choice:
    if export_mem.empty:
        st.info("Hasil rekap menu belum tersedia.")
    else:
        st.dataframe(export_mem, width="stretch", hide_index=True)
else:
    if export_mba.empty:
        st.info("Hasil pola pembelian belum tersedia.")
    else:
        st.dataframe(export_mba, width="stretch", hide_index=True)
