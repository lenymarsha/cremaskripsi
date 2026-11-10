# ui.py
# Komponen antarmuka, injeksi styling CSS, header eksekutif, dukungan tema Light/Dark Mode, dan konfigurasi Plotly.
# Design System: Clean Business Intelligence (Anti-AI-Slop, 1 Hue Blue, Tabular Numbers, High Contrast).

from pathlib import Path
from typing import Dict, List, Any, Optional
import plotly.graph_objects as go
import streamlit as st
from config import (
    COLOR_PRIMARY,
    STYLE_CSS_PATH
)


def get_theme_mode() -> str:
    """Mengambil status tema aktif (light / dark)."""
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "light"
    return st.session_state["theme_mode"]


def is_dark_mode() -> bool:
    """Memeriksa apakah mode gelap aktif."""
    return get_theme_mode() == "dark"


def render_sidebar_theme_toggle():
    """Menampilkan tombol saklar tema minimalis di bawah sidebar dengan ikon SVG (Sun / Moon) tanpa emoji."""
    current = get_theme_mode()
    is_dark = (current == "dark")

    st.markdown('<div class="sidebar-theme-footer">', unsafe_allow_html=True)
    
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        if st.button(
            "Terang",
            key="btn_theme_light",
            help="Beralih ke tampilan terang",
            use_container_width=True,
            type="primary" if not is_dark else "secondary"
        ):
            if is_dark:
                st.session_state["theme_mode"] = "light"
                st.rerun()
    with col_t2:
        if st.button(
            "Gelap",
            key="btn_theme_dark",
            help="Beralih ke tampilan gelap",
            use_container_width=True,
            type="primary" if is_dark else "secondary"
        ):
            if not is_dark:
                st.session_state["theme_mode"] = "dark"
                st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


def render_theme_toggle(key_suffix: str = "global"):
    """Fungsi alias kompatibilitas untuk render_sidebar_theme_toggle."""
    return render_sidebar_theme_toggle()


def inject_custom_css():
    """Menyuntikkan berkas style.css ke halaman Streamlit dengan dukungan Clean BI Palette Light dan Dark."""
    if STYLE_CSS_PATH.exists():
        with open(STYLE_CSS_PATH, "r", encoding="utf-8") as f:
            css_content = f.read()

        dark = is_dark_mode()
        if dark:
            theme_css = """
            :root {
                --color-bg: #0F1522 !important;
                --color-card: #172033 !important;
                --color-border: #26324A !important;
                --color-text-main: #E8EDF5 !important;
                --color-text-secondary: #9AA7BD !important;
                --color-accent: #5B9BFF !important;
                --color-accent-hover: #7BAFFF !important;
                --color-accent-pale: #1B2D52 !important;
                --color-success: #1E8E5A !important;
                --color-danger: #C8372D !important;
                --color-warning: #B7791F !important;

                --bg: #0F1522 !important;
                --surface: #172033 !important;
                --border: #26324A !important;
                --text: #E8EDF5 !important;
                --text-muted: #9AA7BD !important;
                --brand: #5B9BFF !important;
            }
            .stApp, body {
                background-color: #0F1522 !important;
                color: #E8EDF5 !important;
            }
            """
        else:
            theme_css = """
            :root {
                --color-bg: #F5F7FA !important;
                --color-card: #FFFFFF !important;
                --color-border: #E3E8EF !important;
                --color-text-main: #1A2333 !important;
                --color-text-secondary: #5B6779 !important;
                --color-accent: #1D5FD1 !important;
                --color-accent-hover: #174FB0 !important;
                --color-accent-pale: #E8F0FC !important;
                --color-success: #1E8E5A !important;
                --color-danger: #C8372D !important;
                --color-warning: #B7791F !important;

                --bg: #F5F7FA !important;
                --surface: #FFFFFF !important;
                --border: #E3E8EF !important;
                --text: #1A2333 !important;
                --text-muted: #5B6779 !important;
                --brand: #1D5FD1 !important;
            }
            .stApp, body {
                background-color: #F5F7FA !important;
                color: #1A2333 !important;
            }
            """
        st.markdown(f"<style>{css_content}\n{theme_css}</style>", unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str = ""):
    """Menampilkan header judul halaman standar."""
    st.markdown(f'<h1 class="page-title">{title}</h1>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="page-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def render_executive_header(
    title: str,
    subtitle: str = "",
    badge: str = "Crema Coffee",
    meta_pills: Optional[List[str]] = None
):
    """Menampilkan header halaman dashboard bersih: 1 Judul + 1 Subjudul (maks 90 karakter)."""
    clean_subtitle = subtitle[:90] if subtitle else ""
    header_html = (
        f'<div class="clean-page-header">'
        f'<h1 class="clean-page-title">{title}</h1>'
        f'{"<p class=\"clean-page-subtitle\">" + clean_subtitle + "</p>" if clean_subtitle else ""}'
        f'</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)


def render_kpi_grid(kpi_items: List[Dict[str, Any]]):
    """Menampilkan 5 kartu KPI bersih bergaya sama (angka 28px/600, tabular numbers, tooltip info)."""
    if not kpi_items:
        return

    cols = st.columns(len(kpi_items), gap="small")

    for idx, (col, item) in enumerate(zip(cols, kpi_items)):
        with col:
            delta_val = item.get("delta_val")
            delta_label = item.get("delta_label", "")
            
            delta_html = ""
            if delta_val:
                delta_type = item.get("delta_type", "neutral")
                delta_arrow = item.get("delta_arrow", "—")
                badge_type_class = f"delta-{delta_type}"
                delta_html = (
                    f'<div class="kpi-delta-row">'
                    f'<span class="kpi-delta-badge {badge_type_class}">'
                    f'<span>{delta_arrow} {delta_val}</span>'
                    f'</span>'
                    f'<span class="kpi-delta-label">{delta_label}</span>'
                    f'</div>'
                )
            elif delta_label:
                delta_html = (
                    f'<div class="kpi-delta-row">'
                    f'<span class="kpi-delta-label-standalone">{delta_label}</span>'
                    f'</div>'
                )
            else:
                delta_html = '<div class="kpi-delta-row"></div>'

            card_html = (
                f'<div class="clean-kpi-card">'
                f'<div class="kpi-header">'
                f'<span class="kpi-title">{item["title"]}</span>'
                f'<span class="kpi-info-icon" title="{item.get("tooltip", "")}">ⓘ</span>'
                f'</div>'
                f'<div class="kpi-value">{item["value"]}</div>'
                f'{delta_html}'
                f'</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)


def apply_chart_theme(fig: go.Figure, height: int = 340, is_scatter: bool = False) -> go.Figure:
    """Menerapkan tema visual tunggal konsisten Plotly untuk Clean BI:
    - DisplayModeBar dimatikan
    - Transparent paper & plot background
    - Font konsisten 12px
    - Separator angka Indonesia (koma desimal, titik ribuan)
    - Grid horizontal tipis saja, tanpa grid vertikal
    - Margin optimal l=40, r=16, t=24, b=36
    """
    dark = is_dark_mode()
    
    text_color = "#E8EDF5" if dark else "#1A2333"
    sub_color = "#9AA7BD" if dark else "#5B6779"
    grid_color = "rgba(38, 50, 74, 0.6)" if dark else "rgba(227, 232, 239, 0.85)"
    hover_bg = "#172033" if dark else "#FFFFFF"
    hover_border = "#5B9BFF" if dark else "#1D5FD1"

    fig.update_layout(
        font=dict(
            family="'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
            size=12,
            color=sub_color
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=40, r=16, t=24, b=36),
        separators=",.",
        hovermode="closest" if is_scatter else "x unified",
        uirevision="constant",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=12, color=sub_color),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            borderwidth=0
        ),
        hoverlabel=dict(
            bgcolor=hover_bg,
            bordercolor=hover_border,
            font_size=12,
            font_family="'Plus Jakarta Sans', sans-serif",
            font_color=text_color,
            align="left"
        )
    )

    fig.update_xaxes(
        gridcolor=grid_color if is_scatter else "rgba(0,0,0,0)",
        showgrid=is_scatter,
        zeroline=False,
        showline=False,
        tickfont=dict(color=sub_color, size=11)
    )
    fig.update_yaxes(
        gridcolor=grid_color,
        showgrid=True,
        zeroline=False,
        showline=False,
        tickfont=dict(color=sub_color, size=11)
    )
    return fig


def apply_plotly_theme(fig: go.Figure, height: int = 340) -> go.Figure:
    """Fungsi alias kompatibilitas untuk apply_chart_theme."""
    return apply_chart_theme(fig, height=height, is_scatter=False)
