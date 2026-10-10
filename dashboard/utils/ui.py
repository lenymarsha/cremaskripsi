"""
utils/ui.py
===========
Komponen tampilan yang dipakai bersama di semua halaman (header band navy +
loader CSS), supaya setiap halaman baru konsisten tanpa copy-paste HTML.
"""

from pathlib import Path
import streamlit as st


def load_css(path="style.css"):
    """
    Memuat berkas CSS dengan path absolut yang aman, baik dijalankan dari folder root
    (streamlit run dashboard/app.py) maupun dari dalam folder dashboard (streamlit run app.py).
    """
    css_file = Path(path)
    if not css_file.is_absolute():
        # Cek relatif terhadap lokasi berkas ui.py (dashboard/utils/ui.py -> dashboard/style.css)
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
    else:
        # Jika tidak ditemukan, jangan crash, cukup lewatkan
        pass


def render_header(title, subtitle="Monitor. Analyze. Decide.",
                   eyebrow="☕ Crema Coffee Indonesia · Your #1 Sports Buddy"):
    st.markdown(
        f'''
        <div class="crema-header">
            <p class="crema-eyebrow">{eyebrow}</p>
            <p class="crema-title">{title}</p>
            <p class="crema-subtitle">{subtitle}</p>
        </div>
        ''',
        unsafe_allow_html=True,
    )