# core/format.py
# Helper pemformatan angka, mata uang Rupiah, desimal, dan label tanggal Indonesia.

import datetime as dt
from typing import Any, Union
import pandas as pd

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_PANJANG = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def _id(s: str) -> str:
    """Mengubah format angka standar (1,234.5) menjadi format baku Indonesia (1.234,5)."""
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def rp(x: Union[int, float, Any]) -> str:
    """Format mata uang Rupiah lengkap: Rp 192.212.010."""
    try:
        val = float(x)
        return "Rp " + _id(f"{val:,.0f}")
    except (ValueError, TypeError):
        return "Rp 0"


def rp_jt(x: Union[int, float, Any]) -> str:
    """Format mata uang Rupiah ringkas dalam jutaan: Rp 24,6 jt."""
    try:
        val = float(x)
        if abs(val) >= 1_000_000:
            return "Rp " + _id(f"{val / 1e6:,.1f}") + " jt"
        elif abs(val) >= 1_000:
            return "Rp " + _id(f"{val / 1e3:,.1f}") + " rb"
        return rp(val)
    except (ValueError, TypeError):
        return "Rp 0"


def pct(x: Union[int, float, Any]) -> str:
    """Format persentase Indonesia: 67,5%."""
    try:
        val = float(x)
        return _id(f"{val:.1f}") + "%"
    except (ValueError, TypeError):
        return "0,0%"


def format_integer(x: Union[int, float, Any]) -> str:
    """Format bilangan bulat ribuan Indonesia: 7.933."""
    try:
        val = int(round(float(x)))
        return _id(f"{val:,}")
    except (ValueError, TypeError):
        return "0"


def format_decimal(x: Union[int, float, Any], dec: int = 2) -> str:
    """Format desimal Indonesia: 1,92."""
    try:
        val = float(x)
        return _id(f"{val:.{dec}f}")
    except (ValueError, TypeError):
        return "0"


def label_bulan(ts: Union[pd.Timestamp, dt.date, dt.datetime]) -> str:
    """Mengubah objek tanggal menjadi label bulan Indonesia: Jan '26, Agu '25."""
    try:
        m_idx = ts.month - 1
        y_str = str(ts.year)[2:]
        return f"{BULAN[m_idx]} '{y_str}"
    except Exception:
        return str(ts)


def format_date_id(d: Union[dt.date, dt.datetime, pd.Timestamp]) -> str:
    """Format tanggal lengkap Indonesia: 23 Agu 2025."""
    try:
        return f"{d.day} {BULAN[d.month - 1]} {d.year}"
    except Exception:
        return str(d)

