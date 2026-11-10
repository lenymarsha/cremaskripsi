# excel_export.py
# Modul pembuatan berkas ekspor Excel (.xlsx) untuk audit transaksi Data Management.

import io
import datetime as dt
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import streamlit as st
from metrics import format_date_id, format_rupiah, format_integer


@st.cache_data(show_spinner="Menyiapkan berkas Excel (.xlsx)...", ttl=300)
def generate_transaction_excel(df: pd.DataFrame, search_kw: str = "", status_filter: str = "Semua") -> bytes:
    """Menghasilkan berkas Excel terformat (.xlsx) dari dataframe transaksi audit secara cepat."""
    export_df = pd.DataFrame()
    export_df["No"] = range(1, len(df) + 1)
    export_df["ID Transaksi"] = df["id_transaksi"].astype(str)
    export_df["Tanggal"] = df["date"].apply(format_date_id)
    export_df["Waktu"] = df["hour"].apply(lambda h: f"{int(h):02d}.00")
    export_df["Menu Item"] = df["product_name"].astype(str)
    export_df["Kategori Menu"] = df["product_category"].astype(str)

    # Tipe Menu (Reguler / Seasonal / Input Manual)
    is_man = df.get("is_manual_name", pd.Series(False, index=df.index))
    is_seas = df.get("is_seasonal", pd.Series(False, index=df.index))
    tipe_series = pd.Series("Reguler", index=df.index)
    tipe_series[is_seas] = "Seasonal"
    tipe_series[is_man] = "Input Manual"
    export_df["Tipe Menu"] = tipe_series

    export_df["Qty"] = df["quantity"].astype(int) if "quantity" in df.columns else 1
    export_df["Harga Satuan (Rp)"] = df["unit_price"].fillna(0).round(0).astype(int)
    export_df["Total Harga (Rp)"] = df["total_harga"].fillna(0).round(0).astype(int) if "total_harga" in df.columns else (export_df["Qty"] * export_df["Harga Satuan (Rp)"])
    export_df["Metode Bayar"] = df.get("payment_method", "-")
    export_df["Penerbit / Bank"] = df.get("payment_issuer", "-")

    # Status Audit
    is_price_corr = df.get("is_manual_price", pd.Series(False, index=df.index))
    status_list = []
    for m_name, m_price in zip(is_man, is_price_corr):
        b = []
        if m_name:
            b.append("Input Manual")
        if m_price:
            b.append("Harga Dikoreksi")
        if not b:
            b.append("Normal")
        status_list.append(", ".join(b))
    export_df["Status Audit"] = status_list

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="Data Transaksi")

        ws1 = writer.sheets["Data Transaksi"]
        ws1.views.sheetView[0].showGridLines = True

        header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        ws1.row_dimensions[1].height = 26

        col_widths = {
            1: 6,   # No
            2: 26,  # ID Transaksi
            3: 15,  # Tanggal
            4: 10,  # Waktu
            5: 32,  # Menu Item
            6: 24,  # Kategori Menu
            7: 15,  # Tipe Menu
            8: 8,   # Qty
            9: 18,  # Harga Satuan
            10: 18, # Total Harga
            11: 15, # Metode Bayar
            12: 18, # Penerbit
            13: 18  # Status Audit
        }

        for col_idx, width in col_widths.items():
            cell = ws1.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            ws1.column_dimensions[get_column_letter(col_idx)].width = width

        # Sheet 2: Ringkasan Audit
        wb = writer.book
        ws2 = wb.create_sheet(title="Ringkasan Audit")
        ws2.views.sheetView[0].showGridLines = True
        ws2.column_dimensions["A"].width = 28
        ws2.column_dimensions["B"].width = 38

        meta_title = ws2.cell(row=1, column=1, value="RINGKASAN AUDIT WAREHOUSE POS YOUTAP")
        meta_title.font = Font(name="Calibri", size=13, bold=True, color="1E3A8A")
        ws2.merge_cells("A1:B1")
        ws2.row_dimensions[1].height = 24

        border_thin = Side(border_style="thin", color="E2E8F0")
        cell_border = Border(left=border_thin, right=border_thin, top=border_thin, bottom=border_thin)
        zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

        total_rev = export_df["Total Harga (Rp)"].sum()
        total_qty = export_df["Qty"].sum()
        n_normal = sum(1 for s in export_df["Status Audit"] if s == "Normal")
        n_manual = sum(1 for s in export_df["Status Audit"] if "Input Manual" in s)
        n_reconciled = sum(1 for s in export_df["Status Audit"] if "Harga Dikoreksi" in s)

        summary_items = [
            ("Waktu Ekspor Laporan", dt.datetime.now().strftime("%d %B %Y, %H:%M WIB")),
            ("Filter Kata Kunci", search_kw if search_kw.strip() else "(Semua Transaksi)"),
            ("Filter Status Data", status_filter),
            ("Total Baris Data", format_integer(len(export_df))),
            ("Total Kuantitas Terjual", f"{format_integer(total_qty)} porsi"),
            ("Total Nilai Transaksi (Omzet)", format_rupiah(total_rev)),
            ("Jumlah Baris Normal", format_integer(n_normal)),
            ("Jumlah Baris Input Manual", format_integer(n_manual)),
            ("Jumlah Baris Harga Dikoreksi", format_integer(n_reconciled)),
            ("Sumber Data Warehouse", "PostgreSQL (Schema: warehouse)")
        ]

        for idx, (label, val) in enumerate(summary_items, start=3):
            c1 = ws2.cell(row=idx, column=1, value=label)
            c2 = ws2.cell(row=idx, column=2, value=val)
            c1.font = Font(name="Calibri", size=10, bold=True, color="334155")
            c2.font = Font(name="Calibri", size=10, color="0F172A")
            c1.border = cell_border
            c2.border = cell_border
            c1.fill = zebra_fill
            ws2.row_dimensions[idx].height = 22

    return buf.getvalue()
