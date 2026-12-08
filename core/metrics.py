# metrics.py
# Format standar angka, mata uang Rupiah, tanggal Indonesia, dan definisi KPI.

import datetime as dt
from typing import Dict, Any, Optional
import pandas as pd
try:
    from etl_pipeline.config import MONTH_SHORT_NAMES_ID
except ImportError:
    from config import MONTH_SHORT_NAMES_ID


def format_rupiah(value: Optional[float]) -> str:
    """Format angka nominal ke standar mata uang Rupiah: Rp 1.250.000."""
    if value is None or pd.isna(value):
        return "Rp 0"
    val = round(float(value))
    formatted = f"{val:,}".replace(",", ".")
    return f"Rp {formatted}"


def format_rupiah_compact(value: Optional[float]) -> str:
    """Format angka nominal ringkas untuk sumbu grafik: Rp 1,25 jt."""
    if value is None or pd.isna(value) or value == 0:
        return "Rp 0"
    val = float(value)
    if abs(val) >= 1_000_000:
        jt = val / 1_000_000
        return f"Rp {jt:.2f} jt".replace(".", ",")
    elif abs(val) >= 1_000:
        rb = val / 1_000
        return f"Rp {rb:.1f} rb".replace(".", ",")
    return f"Rp {val:,.0f}".replace(",", ".")


def format_integer(value: Optional[int]) -> str:
    """Format bilangan bulat ribuan dengan titik: 1.250."""
    if value is None or pd.isna(value):
        return "0"
    val = int(round(float(value)))
    return f"{val:,}".replace(",", ".")


def format_decimal(value: Optional[float], decimals: int = 2) -> str:
    """Format desimal dengan koma sesuai format Indonesia: 2,13 atau 48,2%."""
    if value is None or pd.isna(value):
        return "0,00" if decimals > 0 else "0"
    formatted = f"{float(value):.{decimals}f}"
    return formatted.replace(".", ",")


def format_date_id(date_val: Optional[dt.date]) -> str:
    """Format tanggal Indonesia: 23 Agu 2025."""
    if date_val is None:
        return "-"
    if isinstance(date_val, (dt.datetime, pd.Timestamp)):
        date_val = date_val.date()
    bulan = MONTH_SHORT_NAMES_ID.get(date_val.month, "")
    return f"{date_val.day} {bulan} {date_val.year}"


def format_title_case(name: Optional[str]) -> str:
    """Mengubah nama menu UPPERCASE dari database ke Title Case agar lebih nyaman dibaca di UI.
    Menjaga satuan (ml, gram, kg, L) tetap proporsional serta menangani pemisah '/' dan tanda kurung.
    """
    if not name or pd.isna(name):
        return "-"
    text = str(name).strip()
    
    # Deteksi jika ada spasi di sekitar slash ' / ' vs slash langsung '/'
    has_spaced_slash = " / " in text
    slash_sep = " / " if has_spaced_slash else "/"
    parts = text.split(slash_sep)
    formatted_parts = []
    
    for part in parts:
        words = part.split()
        formatted_words = []
        for word in words:
            # Periksa unit khusus seperti 600ML -> 600ml, 1,5L -> 1,5L
            w_upper = word.upper()
            import re
            m = re.match(r"^(\d+[,\.]?\d*)(ML|GRAM|KG|L)$", w_upper)
            if m:
                num, unit = m.groups()
                formatted_words.append(f"{num}{unit.lower()}")
            elif word.upper() in ["W/", "W/O"]:
                formatted_words.append(word.lower())
            else:
                # Pisahkan tanda kurung pembuka/penutup jika ada, misal: "(hot" -> "(" + "Hot"
                match_paren = re.match(r"^([(\[{]*)(.*?)([)\]}]*)$", word)
                if match_paren:
                    prefix, core, suffix = match_paren.groups()
                    formatted_words.append(f"{prefix}{core.capitalize()}{suffix}")
                else:
                    formatted_words.append(word.capitalize())
        formatted_parts.append(" ".join(formatted_words))
        
    return slash_sep.join(formatted_parts)

