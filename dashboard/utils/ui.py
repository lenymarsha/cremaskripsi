"""
utils/ui.py
===========
Komponen tampilan yang dipakai bersama di seluruh halaman dashboard:
- load_css: Memuat berkas style.css secara konsisten.
- render_header: Menyajikan header halaman standar profesional tanpa elemen dekorasi berlebihan.
"""

from pathlib import Path
import streamlit as st


def load_css(path="style.css"):
    """
    Memuat berkas CSS dengan penanganan path absolut maupun relatif.
    """
    css_file = Path(path)
    if not css_file.is_absolute():
        dashboard_dir = Path(__file__).resolve().parent.parent
        possible_paths = [
            dashboard_dir / path,
            dashboard_dir / "style.css",
            Path.cwd() / path,
            Path.cwd() / "dashboard" / path,
        ]
        for p in possible_paths:
            if p.exists():
                css_file = p
                break

    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def render_header(title, subtitle="", eyebrow="CREMA COFFEE GANDARIA — SALES INTELLIGENCE DASHBOARD"):
    """
    Menampilkan header halaman profesional standar Business Intelligence.
    Bebas dari emoji, kalimat promosi generik, atau ornamen berlebihan.
    """
    subtitle_html = f'<p class="crema-subtitle">{subtitle}</p>' if subtitle else ""
    st.markdown(
        f'''
        <div class="crema-header">
            <p class="crema-eyebrow">{eyebrow}</p>
            <h1 class="crema-title">{title}</h1>
            {subtitle_html}
        </div>
        ''',
        unsafe_allow_html=True,
    )
