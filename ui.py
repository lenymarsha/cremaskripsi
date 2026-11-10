# ui.py
# Komponen antarmuka, injeksi styling CSS, header eksekutif, dukungan tema Light/Dark Mode, dan visual Plotly.
# Menggunakan Design System "Modern Blue Soft Surface UI" (Tailwind Cobalt Blue #2563EB, High Contrast, Tactile Elevation).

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


def render_theme_toggle(key_suffix: str = "global"):
    """Menampilkan kendali tema kreatif (☀️ Siang / 🌙 Malam) dengan Soft Surface UI tactile style."""
    current = get_theme_mode()
    is_dark = (current == "dark")
    
    # Label kreatif dengan ikon dan deskripsi nuansa
    options = ["☀️ Siang", "🌙 Malam"]
    default_val = "🌙 Malam" if is_dark else "☀️ Siang"

    # Tombol Mini Pengaturan khusus saat Sidebar dalam mode ciut (Mini Rail)
    st.markdown(
        '<div class="sidebar-mini-filter-trigger" title="Pengaturan Sistem" '
        'onclick="document.querySelector(\'[data-testid=stExpandSidebarButton]\')?.click()">'
        '<span class="material-symbols-rounded">settings</span>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="theme-toggle-box">', unsafe_allow_html=True)
    st.markdown('<div class="theme-toggle-label">Mode Tampilan:</div>', unsafe_allow_html=True)
    
    selected = st.segmented_control(
        "Pilih Mode Tampilan:",
        options=options,
        default=default_val,
        key=f"theme_toggle_widget_{key_suffix}",
        label_visibility="collapsed"
    )

    # Status pill kreatif yang interaktif
    if is_dark:
        st.markdown(
            '<div class="theme-status-pill theme-status-dark">'
            '<span class="theme-status-dot theme-dot-dark"></span>'
            '<span>Mode Malam Aktif (Midnight Navy Canvas)</span>'
            '</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div class="theme-status-pill theme-status-light">'
            '<span class="theme-status-dot theme-dot-light"></span>'
            '<span>Mode Siang Aktif (Soft Surface Slate)</span>'
            '</div>',
            unsafe_allow_html=True
        )
    st.markdown('</div>', unsafe_allow_html=True)

    if selected == "🌙 Malam" and not is_dark:
        st.session_state["theme_mode"] = "dark"
        st.rerun()
    elif selected == "☀️ Siang" and is_dark:
        st.session_state["theme_mode"] = "light"
        st.rerun()


def inject_custom_css():
    """Menyuntikkan berkas style.css ke halaman Streamlit dengan dukungan Modern Blue Soft Surface Light dan Dark."""
    if STYLE_CSS_PATH.exists():
        with open(STYLE_CSS_PATH, "r", encoding="utf-8") as f:
            css_content = f.read()

        dark = is_dark_mode()
        if dark:
            theme_css = """
            :root {
                --bg: #0B1120 !important;
                --surface: #131C31 !important;
                --surface-2: #1E293B !important;
                --surface-sunken: #0F172A !important;
                --border: #1E293B !important;
                --border-subtle: rgba(30, 41, 59, 0.8) !important;
                --text: #F8FAFC !important;
                --text-muted: #94A3B8 !important;
                
                --brand: #3B82F6 !important;
                --brand-hover: #60A5FA !important;
                --on-brand: #0F172A !important;
                --brand-soft: rgba(59, 130, 246, 0.16) !important;
                
                --accent-2: #38BDF8 !important;
                --accent-2-soft: rgba(56, 189, 248, 0.16) !important;
                --focus-ring: #3B82F6 !important;
                
                --sidebar-bg: #0B1120 !important;
                --sidebar-text: #F8FAFC !important;
                --sidebar-muted: #94A3B8 !important;
                --sidebar-border: #1E293B !important;
                --sidebar-hover: rgba(255, 255, 255, 0.05) !important;
                --sidebar-active-bg: #2563EB !important;
                --sidebar-active-text: #FFFFFF !important;
                
                --hero-bg: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #2563EB 100%) !important;
                --hero-text: #FFFFFF !important;
                --hero-num: #FFFFFF !important;
                
                --shadow-card: 0 10px 25px -5px rgba(0, 0, 0, 0.5), 0 0 1px 1px rgba(59, 130, 246, 0.15), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
                --shadow-sunken: inset 1px 2px 4px rgba(0, 0, 0, 0.6) !important;
                
                --success-fg: #86EFAC !important;
                --success-bg: rgba(74, 222, 128, 0.14) !important;
                --warning-fg: #FDE047 !important;
                --warning-bg: rgba(250, 204, 21, 0.14) !important;
                --danger-fg: #FCA5A5 !important;
                --danger-bg: rgba(248, 113, 113, 0.14) !important;
                --info-fg: #7DD3FC !important;
                --info-bg: rgba(56, 189, 248, 0.14) !important;
            }
            .stApp, body {
                background-color: #0B1120 !important;
                color: #F8FAFC !important;
            }
            """
        else:
            theme_css = """
            :root {
                --bg: #F8FAFC !important;
                --surface: #FFFFFF !important;
                --surface-2: #F1F5F9 !important;
                --surface-sunken: #E2E8F0 !important;
                --border: #E2E8F0 !important;
                --border-subtle: rgba(226, 232, 240, 0.8) !important;
                --text: #0F172A !important;
                --text-muted: #475569 !important;
                
                --brand: #2563EB !important;
                --brand-hover: #1D4ED8 !important;
                --on-brand: #FFFFFF !important;
                --brand-soft: #EFF6FF !important;
                
                --accent-2: #0284C7 !important;
                --accent-2-soft: #E0F2FE !important;
                --focus-ring: #2563EB !important;
                
                --sidebar-bg: #0F172A !important;
                --sidebar-text: #F8FAFC !important;
                --sidebar-muted: #94A3B8 !important;
                --sidebar-border: rgba(255, 255, 255, 0.08) !important;
                --sidebar-hover: rgba(255, 255, 255, 0.06) !important;
                --sidebar-active-bg: #2563EB !important;
                --sidebar-active-text: #FFFFFF !important;
                
                --hero-bg: linear-gradient(135deg, #1D4ED8 0%, #2563EB 50%, #3B82F6 100%) !important;
                --hero-text: #FFFFFF !important;
                --hero-num: #FFFFFF !important;
                
                --shadow-card: 0 10px 25px -5px rgba(37, 99, 235, 0.06), 0 4px 6px -2px rgba(15, 23, 42, 0.03), inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
                --shadow-sunken: inset 1px 2px 4px rgba(15, 23, 42, 0.05), inset -1px -1px 2px rgba(255, 255, 255, 0.85) !important;
                
                --success-fg: #166534 !important;
                --success-bg: #DCFCE7 !important;
                --warning-fg: #854D0E !important;
                --warning-bg: #FEF3C7 !important;
                --danger-fg: #991B1B !important;
                --danger-bg: #FEE2E2 !important;
                --info-fg: #1E40AF !important;
                --info-bg: #DBEAFE !important;
            }
            .stApp, body {
                background-color: #F8FAFC !important;
                color: #0F172A !important;
            }
            """
        st.markdown(f"<style>{css_content}\n{theme_css}</style>", unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str = ""):
    """Menampilkan header judul halaman standar (fallback)."""
    st.markdown(f'<h1 class="page-title">{title}</h1>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="page-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def render_executive_header(
    title: str,
    subtitle: str = "",
    badge: str = "Crema Coffee Gandaria",
    meta_pills: Optional[List[str]] = None
):
    """Menampilkan header halaman dashboard dengan metadata konteks filter dan tipografi eksekutif modern."""
    pills_html = ""
    if meta_pills:
        pills_markup = "".join([f'<span class="header-chip">{p}</span>' for p in meta_pills])
        pills_html = f'<div class="header-chips-row">{pills_markup}</div>'

    header_html = (
        f'<div class="dashboard-header-clean">'
        f'<div class="dashboard-header-topline">'
        f'<span class="dashboard-breadcrumb">{badge}</span>'
        f'<span class="breadcrumb-slash">/</span>'
        f'<span class="dashboard-subsystem">Sales Intelligence</span>'
        f'</div>'
        f'<h1 class="dashboard-title">{title}</h1>'
        f'{"<p class=\"dashboard-subtitle\">" + subtitle + "</p>" if subtitle else ""}'
        f'{pills_html}'
        f'</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)


def render_kpi_grid(kpi_items: List[Dict[str, Any]]):
    """Menampilkan 5 kartu KPI dengan Soft Surface UI & Visual Hierarchy:
    Kartu pertama (Total Revenue) sebagai Hero Card royal cobalt blue dengan rim light,
    dan 4 kartu berikutnya sebagai surface cards proporsional berelevasi lembut.
    """
    if not kpi_items:
        return

    # Layout responsif 5 kolom rata & berkesinambungan (20% per kartu dengan gap rapat)
    cols = st.columns(5, gap="small")

    for idx, (col, item) in enumerate(zip(cols, kpi_items)):
        with col:
            is_hero = (idx == 0)
            delta_val = item.get("delta_val")
            delta_label = item.get("delta_label", "")
            
            delta_html = ""
            if delta_val:
                delta_type = item.get("delta_type", "neutral")
                delta_arrow = item.get("delta_arrow", "—")
                badge_type_class = f"delta-{delta_type}"
                if delta_type == "positive":
                    badge_type_class += " delta-success"
                elif delta_type == "negative":
                    badge_type_class += " delta-danger"
                delta_html = (
                    f'<div class="kpi-delta-row">'
                    f'<span class="kpi-delta-badge {badge_type_class}">'
                    f'<span class="kpi-delta-arrow">{delta_arrow}</span>'
                    f'<span class="kpi-delta-value">{delta_val}</span>'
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

            card_class = "kpi-card kpi-card-hero" if is_hero else "kpi-card"

            card_html = (
                f'<div class="{card_class}">'
                f'<div class="kpi-header">'
                f'<span class="kpi-title">{item["title"]}</span>'
                f'<span class="kpi-info-icon" title="{item["tooltip"]}">ⓘ</span>'
                f'</div>'
                f'<div class="kpi-value">{item["value"]}</div>'
                f'{delta_html}'
                f'</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)


def apply_chart_theme(fig: go.Figure, height: int = 360, is_scatter: bool = False) -> go.Figure:
    """Menerapkan tema visual tunggal konsisten Plotly untuk Modern Blue Soft Surface:
    - Transparent paper & plot background
    - Font Figtree 12px text-muted
    - Separator angka Indonesia (titik ribuan, koma desimal)
    - Grid horizontal tipis, grid vertikal mati (kecuali scatter)
    - Margin optimal l=48, r=16, t=20, b=40
    - Hoverlabel kontras tinggi dengan bayangan lembut
    """
    dark = is_dark_mode()
    
    text_color = "#F8FAFC" if dark else "#0F172A"
    sub_color = "#94A3B8" if dark else "#475569"
    grid_color = "rgba(30, 41, 59, 0.6)" if dark else "rgba(226, 232, 240, 0.85)"
    hover_bg = "#131C31" if dark else "#FFFFFF"
    hover_border = "#3B82F6" if dark else "#93C5FD"

    fig.update_layout(
        font=dict(
            family="Figtree, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
            size=12,
            color=sub_color
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=48, r=16, t=20, b=40),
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
            font_family="Figtree, sans-serif",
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


def apply_plotly_theme(fig: go.Figure, height: int = 380) -> go.Figure:
    """Fungsi alias kompatibilitas untuk apply_chart_theme."""
    return apply_chart_theme(fig, height=height, is_scatter=False)
