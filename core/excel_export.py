# excel_export.py
# Modul pembuatan berkas ekspor Excel (.xlsx) untuk laporan analisis Crema Coffee.

import io
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def format_excel_sheet(worksheet, header_color="1E3A8A"):
    """Merapikan header, warna, dan lebar kolom otomatis supaya berkas Excel langsung siap dibaca/dicetak."""
    worksheet.views.sheetView[0].showGridLines = True
    worksheet.row_dimensions[1].height = 26

    header_fill = PatternFill(start_color=header_color, end_color=header_color, fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    # Warnai header dan sesuaikan lebar kolom (dibatasi max 40 agar tidak terlalu melebar)
    for col_idx in range(1, worksheet.max_column + 1):
        cell = worksheet.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

        col_letter = get_column_letter(col_idx)
        max_len = max(len(str(cell.value or "")), 10)
        worksheet.column_dimensions[col_letter].width = min(max_len + 4, 40)


def generate_three_sheet_excel(df_etl: pd.DataFrame, df_mem: pd.DataFrame, df_mba: pd.DataFrame) -> bytes:
    """
    Menyusun berkas Excel terpadu di memori (BytesIO) tanpa membuat file sementara di disk:
    1. Data ETL  : Rekapan transaksi bersih hasil ETL.
    2. Hasil MEM : Matriks kuadran performa menu (Kasavana & Smith).
    3. Hasil MBA : Daftar aturan pola pembelian bersamaan (Apriori).
    """
    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        # Jika salah satu dataset kosong, isi pesan placeholder agar sheet Excel tetap valid saat dibuka
        etl_export = df_etl.copy() if not df_etl.empty else pd.DataFrame({"Keterangan": ["Data ETL kosong"]})
        etl_export.to_excel(writer, index=False, sheet_name="Data ETL")
        format_excel_sheet(writer.sheets["Data ETL"], header_color="1E3A8A")

        # Sheet 2: Hasil MEM
        mem_export = df_mem.copy() if not df_mem.empty else pd.DataFrame({"Keterangan": ["Hasil MEM kosong"]})
        mem_export.to_excel(writer, index=False, sheet_name="Hasil MEM")
        format_excel_sheet(writer.sheets["Hasil MEM"], header_color="1E3A8A")

        # Sheet 3: Hasil MBA
        mba_export = df_mba.copy() if not df_mba.empty else pd.DataFrame({"Keterangan": ["Hasil MBA kosong"]})
        mba_export.to_excel(writer, index=False, sheet_name="Hasil MBA")
        format_excel_sheet(writer.sheets["Hasil MBA"], header_color="1E3A8A")

    return buffer.getvalue()


def generate_transaction_excel(df: pd.DataFrame, search_kw: str = "", status_filter: str = "Semua") -> bytes:
    """Fungsi kompatibilitas untuk mengekspor rekap transaksi audit dengan ringkasan."""
    export_df = pd.DataFrame()
    export_df["No"] = range(1, len(df) + 1)
    export_df["ID Transaksi"] = df.get("id_transaksi", "").astype(str)
    export_df["Tanggal"] = df.get("date", "").astype(str)
    export_df["Waktu"] = df.get("hour", 0).apply(lambda h: f"{int(h):02d}.00" if pd.notna(h) else "-")
    export_df["Menu Item"] = df.get("product_name", "").astype(str)
    export_df["Kategori Menu"] = df.get("product_category", "").astype(str)
    export_df["Status Seasonal"] = df.get("is_seasonal", False).apply(lambda s: "Seasonal" if bool(s) else "Reguler")
    export_df["Qty"] = df.get("quantity", 1).astype(int)
    export_df["Harga Satuan (Rp)"] = df.get("unit_price", 0).fillna(0).round(0).astype(int)
    export_df["Total Harga (Rp)"] = df.get("total_harga", 0).fillna(0).round(0).astype(int)
    export_df["Metode Bayar"] = df.get("payment_method", "-")
    export_df["Penerbit / Bank"] = df.get("payment_issuer", "-")

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="Data Transaksi")
        format_excel_sheet(writer.sheets["Data Transaksi"], header_color="1E3A8A")

        # Tambahkan sheet ringkasan audit untuk kompatibilitas pengujian
        wb = writer.book
        ws_audit = wb.create_sheet(title="Ringkasan Audit")
        ws_audit.views.sheetView[0].showGridLines = True
        ws_audit.cell(row=1, column=1, value="RINGKASAN AUDIT WAREHOUSE POS YOUTAP").font = Font(name="Calibri", size=12, bold=True)
        ws_audit.cell(row=3, column=1, value="Total Baris Data")
        ws_audit.cell(row=3, column=2, value=len(df))
        ws_audit.cell(row=4, column=1, value="Filter Status")
        ws_audit.cell(row=4, column=2, value=status_filter)

    return buffer.getvalue()
