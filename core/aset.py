# core/aset.py
# Manajemen aset lokal, data URI fallback, SVG vektor brand, dan pita sapaan eksekutif.

import base64
from datetime import datetime
import mimetypes
from pathlib import Path
from zoneinfo import ZoneInfo
import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"


@st.cache_resource
def aset(rel: str):
    """Membaca file dari folder assets/ dan mengembalikan string data URI base64.
    Jika berkas tidak ditemukan, otomatis fallback mengembalikan None tanpa memicu error.
    """
    p = ASSETS / rel
    if not p.exists() or not p.is_file():
        return None
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    try:
        data = base64.b64encode(p.read_bytes()).decode("utf-8")
        return f"data:{mime};base64,{data}"
    except Exception:
        return None


def sapaan() -> str:
    """Mengembalikan sapaan ramah sesuai waktu kerja kedai (WIB)."""
    try:
        j = datetime.now(ZoneInfo("Asia/Jakarta")).hour
    except Exception:
        j = datetime.now().hour
    return (
        "Selamat pagi" if 4 <= j < 11
        else "Selamat siang" if 11 <= j < 15
        else "Selamat sore" if 15 <= j < 18
        else "Selamat malam"
    )


# Motif Vektor Geometris Cincin Crema Coffee
CINCIN = (
    "<svg viewBox='0 0 200 200' class='cincin' style='width:100%; height:100%;'>"
    "<g fill='none' stroke='currentColor' stroke-width='1.5'>"
    "<circle cx='100' cy='100' r='30'/>"
    "<circle cx='100' cy='100' r='55'/>"
    "<circle cx='100' cy='100' r='80'/>"
    "<circle cx='100' cy='100' r='105'/>"
    "</g></svg>"
)

# Motif Vektor Uap Kopi (3 Garis Lengkung) untuk State Kosong & Kartu
MOTIF_UAP = (
    "<svg viewBox='0 0 64 64' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' style='width:48px;height:48px;'>"
    "<path d='M20 32c-3-6 0-14 3-18M32 32c-3-6 0-14 3-18M44 32c-3-6 0-14 3-18'/>"
    "<path d='M14 38h36a4 4 0 0 1 4 4v2a12 12 0 0 1-12 12H22A12 12 0 0 1 10 44v-2a4 4 0 0 1 4-4z'/>"
    "<path d='M54 42h4a3 3 0 0 1 3 3v2a3 3 0 0 1-3 3h-4'/>"
    "</svg>"
)

# Ikon SVG Switch Mode Terang (Matahari) dan Mode Gelap (Bulan)
SVG_MATAHARI = (
    "<svg width='18' height='18' viewBox='0 0 24 24' fill='none' "
    "stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>"
    "<circle cx='12' cy='12' r='4'/>"
    "<path d='M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2"
    "M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41'/>"
    "</svg>"
)

SVG_BULAN = (
    "<svg width='18' height='18' viewBox='0 0 24 24' fill='none' "
    "stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>"
    "<path d='M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z'/>"
    "</svg>"
)


def pita(tgl_akhir_str: str):
    """Menampilkan pita sapaan eksekutif berlatar navy hero dengan font script dan ornamen Crema."""
    foto = aset("foto/hero.webp")
    kanan = (
        f"<div class='pita-foto' role='img' aria-label='Produk Crema Coffee' "
        f"style=\"background-image:url('{foto}')\"></div>"
        if foto
        else f"<div class='pita-motif'>{CINCIN}</div>"
    )
    st.markdown(
        f"""<div class='pita'>
            <div class='pita-teks'>
                <div class='script'>{sapaan()}, Crema Coffee</div>
                <div class='kecil'>Data sampai {tgl_akhir_str}</div>
            </div>
            {kanan}
        </div>""",
        unsafe_allow_html=True
    )

