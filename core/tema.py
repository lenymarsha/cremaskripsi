# core/tema.py
# Clean BI Design Tokens, Typography (Bricolage Grotesque, DM Sans, Kaushan Script),
# dan CSS Override BaseWeb Komprehensif untuk Mode Terang & Gelap.

import streamlit as st

try:
    from core.styles import LIGHT, DARK, inject_css as styles_inject_css
except ImportError:
    from styles import LIGHT, DARK, inject_css as styles_inject_css

TOKENS = {
    "terang": dict(
        bg=LIGHT["bg"],
        card=LIGHT["card"],
        card_up=LIGHT["card_raised"],
        card_raised=LIGHT["card_raised"],
        border=LIGHT["border"],
        input_bg=LIGHT["card_raised"],
        input_border=LIGHT["border"],
        text=LIGHT["text"],
        text2=LIGHT["muted"],
        text3=LIGHT["slate"],
        muted=LIGHT["muted"],
        blue=LIGHT["blue"],
        blue_soft=LIGHT["blue_soft"],
        amber=LIGHT["amber"],
        amber_text=LIGHT["amber"],
        teal=LIGHT["teal"],
        slate=LIGHT["slate"],
        good=LIGHT["up"],
        bad=LIGHT["down"],
        hero=LIGHT["navy"],
        sidebar=LIGHT["sidebar"],
        grid=LIGHT["border"],
        heat_lo=LIGHT["blue_soft"],
        heat_hi=LIGHT["blue"]
    ),
    "gelap": dict(
        bg=DARK["bg"],
        card=DARK["card"],
        card_up=DARK["card_raised"],
        card_raised=DARK["card_raised"],
        border=DARK["border"],
        input_bg=DARK["card_raised"],
        input_border=DARK["border"],
        text=DARK["text"],
        text2=DARK["muted"],
        text3=DARK["slate"],
        muted=DARK["muted"],
        blue=DARK["blue"],
        blue_soft=DARK["blue_soft"],
        amber=DARK["amber"],
        amber_text=DARK["amber"],
        teal=DARK["teal"],
        slate=DARK["slate"],
        good=DARK["up"],
        bad=DARK["down"],
        hero=DARK["navy"],
        sidebar=DARK["sidebar"],
        grid=DARK["border"],
        heat_lo=DARK["blue_soft"],
        heat_hi=DARK["blue"]
    ),
}

def tema_aktif() -> str:
    """Mengembalikan tema aktif: 'gelap' bila st.session_state['theme'] == 'dark' atau 'tema_gelap' True."""
    if "theme" in st.session_state:
        return "gelap" if st.session_state["theme"] == "dark" else "terang"
    return "gelap" if st.session_state.get("tema_gelap", False) else "terang"

def t() -> dict:
    """Mengembalikan token kamus warna tema aktif."""
    return TOKENS[tema_aktif()]

FONTS = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Bricolage+Grotesque:wght@500;600;700&"
    "family=DM+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&"
    "family=Kaushan+Script&display=swap');"
)

BASE_CSS = """
/* Reset Global */
html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"], .stApp {
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    letter-spacing: -0.01em;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.block-container, div[data-testid="stMainBlockContainer"] {
    max-width: 1240px !important;
    padding-top: 1.25rem !important;
    padding-bottom: 3rem !important;
    margin: 0 auto !important;
}

h1, h2, h3, .heading-display {
    font-family: 'Bricolage Grotesque', sans-serif !important;
    font-weight: 600 !important;
    color: var(--text) !important;
    letter-spacing: -0.01em !important;
}

.script-brand {
    font-family: 'Kaushan Script', cursive !important;
}

.num, [data-testid="stMetricValue"], td {
    font-variant-numeric: tabular-nums !important;
}

/* Proteksi Font Ikon Material Symbols Streamlit */
[data-testid="stIconMaterial"],
.material-symbols-rounded,
.material-symbols-outlined,
span[translate="no"] {
    font-family: 'Material Symbols Rounded', 'Material Symbols Outlined' !important;
    letter-spacing: normal !important;
    font-weight: normal !important;
    font-style: normal !important;
    line-height: 1 !important;
    display: inline-block !important;
    text-transform: none !important;
}

/* ----------------- SIDEBAR 240PX SOLID NAVY ----------------- */
section[data-testid="stSidebar"] {
    background-color: var(--sidebar) !important;
    width: 240px !important;
    min-width: 240px !important;
    max-width: 240px !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
}

section[data-testid="stSidebar"] div[data-testid="stSidebarContent"] {
    background-color: var(--sidebar) !important;
    padding: 0.5rem 0.85rem 1rem 0.85rem !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: flex-start !important;
    height: 100% !important;
}

section[data-testid="stSidebar"] div[data-testid="stSidebarHeader"] {
    padding-bottom: 0px !important;
    margin-bottom: 0px !important;
}

section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] {
    display: flex !important;
    flex-direction: column !important;
    flex: 1 1 auto !important;
    padding-top: 0px !important;
    margin-top: 0px !important;
    height: 100% !important;
}

/* Teks dan Navigasi Sidebar */
section[data-testid="stSidebar"] * {
    color: #DCE6F7;
}

.sidebar-brand-block {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0px 4px 14px 4px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    margin-bottom: 10px;
}

.sidebar-logo-circle {
    width: 44px;
    height: 44px;
    min-width: 44px;
    border-radius: 50%;
    background-color: transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    flex-shrink: 0;
    overflow: hidden;
}

.sidebar-logo-circle img, .sidebar-logo-circle svg {
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 50%;
}

.sidebar-brand-text {
    display: flex;
    flex-direction: column;
}

.sidebar-brand-name {
    font-family: 'Kaushan Script', cursive;
    font-size: 19px;
    line-height: 1.15;
    color: #FFFFFF !important;
}

.sidebar-brand-sub {
    font-size: 11.5px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: #8FA3C7 !important;
    font-weight: 500;
}

/* Link Menu Sidebar */
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"],
section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {
    border-radius: 10px !important;
    padding: 0.6rem 0.85rem !important;
    margin-bottom: 4px !important;
    color: #DCE6F7 !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    height: 44px !important;
    display: flex !important;
    align-items: center !important;
    transition: background-color 120ms ease, color 120ms ease !important;
    border: none !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover,
section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover {
    background-color: rgba(255, 255, 255, 0.06) !important;
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"],
section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"][aria-current="page"] {
    background-color: rgba(255, 255, 255, 0.12) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    position: relative;
}

/* Titik Amber 6px pada Menu Aktif */
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]::after,
section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"][aria-current="page"]::after {
    content: "";
    position: absolute;
    right: 12px;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background-color: var(--amber);
}

/* Kartu Data Terakhir di Sidebar Bawah */
.sidebar-last-data-card {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 14px;
}

.sidebar-last-data-title {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #8FA3C7 !important;
    font-weight: 600;
    margin-bottom: 4px;
}

.sidebar-last-data-val {
    font-size: 12.5px;
    font-weight: 600;
    color: #FFFFFF !important;
}

.sidebar-last-data-sub {
    font-size: 11.5px;
    color: #8FA3C7 !important;
}

/* Toggle Tema Sidebar */
.sidebar-theme-container {
    padding-top: 8px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.theme-toggle-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    width: 100%;
}

.theme-icon-svg {
    display: inline-flex;
    align-items: center;
    color: #DCE6F7;
}

/* ----------------- KARTU & LAPISAN KEDALAMAN ----------------- */
.kartu {
    background-color: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 20px 22px !important;
    box-shadow: 0 1px 2px rgba(10, 20, 40, 0.05) !important;
    transition: border-color 0.15s ease !important;
}

.kartu:hover {
    border-color: var(--blue) !important;
}

.kartu.naik {
    background-color: var(--card-up) !important;
    border-color: var(--blue) !important;
}

/* Hero KPI Total Pendapatan (±40% lebar, solid hero navy, angka 36px) */
.kpi-hero-card {
    background-color: var(--hero) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 14px !important;
    padding: 24px 28px !important;
    color: #FFFFFF !important;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 8px;
    min-height: 180px;
    height: 100%;
    box-sizing: border-box;
    box-shadow: 0 4px 12px rgba(11, 42, 91, 0.12);
}

.kpi-hero-label {
    font-size: 12.5px;
    font-weight: 500;
    color: #DCE6F7 !important;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.kpi-hero-value {
    font-family: 'Bricolage Grotesque', sans-serif !important;
    font-size: 34px !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
    line-height: 1.15;
    margin: 8px 0 4px 0;
    font-variant-numeric: tabular-nums;
}

.kpi-compact-card {
    background-color: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 84px;
    box-sizing: border-box;
    transition: border-color 150ms ease;
}

.kpi-compact-card:hover {
    border-color: var(--blue);
}

.kpi-compact-title {
    font-size: 12px;
    color: var(--text2);
    font-weight: 500;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.kpi-compact-value {
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 22px;
    font-weight: 600;
    color: var(--text);
    margin: 4px 0 0 0;
    line-height: 1.2;
    font-variant-numeric: tabular-nums;
}

/* ----------------- BASEWEB & WIDGET MODE GELAP/TERANG ----------------- */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div {
    background-color: var(--input-bg) !important;
    border-color: var(--input-border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}

input, textarea {
    color: var(--text) !important;
    background-color: transparent !important;
}

[data-baseweb="popover"] > div, [data-baseweb="menu"], [data-baseweb="calendar"] {
    background-color: var(--card) !important;
    color: var(--text) !important;
}

[data-testid="stExpander"] {
    background-color: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploaderDropzone"] {
    background-color: var(--input-bg) !important;
    border: 1px dashed var(--input-border) !important;
    color: var(--text) !important;
    border-radius: 12px !important;
}

[data-testid="stBaseButton-secondary"] {
    background-color: var(--card) !important;
    color: var(--text) !important;
    border: 1px solid var(--input-border) !important;
    border-radius: 8px !important;
}

[data-testid="stBaseButton-primary"] {
    background-color: var(--blue) !important;
    color: #FFFFFF !important;
    border: 0 !important;
    border-radius: 8px !important;
}

[data-testid="stBaseButton-tertiary"] {
    background-color: transparent !important;
    color: var(--text2) !important;
    border: 0 !important;
}

[data-testid="stBaseButton-tertiary"]:hover {
    color: var(--text) !important;
    background-color: var(--blue-soft) !important;
}

:focus-visible {
    outline: 2px solid var(--blue) !important;
    outline-offset: 2px !important;
}

/* ----------------- FILTER DOCK (1 KARTU TERPADU) ----------------- */
.st-key-filter_dock {
    background-color: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    padding: 10px 14px !important;
    position: sticky !important;
    top: 8px !important;
    z-index: 50 !important;
    box-shadow: 0 2px 6px rgba(10, 20, 40, 0.04) !important;
}

.st-key-filter_dock [data-testid="stColumn"] + [data-testid="stColumn"] {
    border-left: 1px solid var(--border) !important;
    padding-left: 12px !important;
}

.seg-label {
    font-size: 11px;
    letter-spacing: .06em;
    text-transform: uppercase;
    color: var(--text2);
    padding-left: 4px;
    margin-bottom: 2px;
    font-weight: 600;
    display: flex;
    align-items: center;
}

.seg-label .dot {
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background-color: var(--amber);
    margin-left: 6px;
}

/* Tombol Popover di Filter Dock */
.st-key-filter_dock [data-testid="stPopover"] button,
.st-key-filter_dock [data-testid="stPopoverButton"] {
    background-color: transparent !important;
    border: none !important;
    color: var(--text) !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    padding: 4px 8px !important;
    height: 34px !important;
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    border-radius: 6px !important;
    box-shadow: none !important;
    transition: background-color 120ms ease;
}

.st-key-filter_dock [data-testid="stPopover"] button:hover,
.st-key-filter_dock [data-testid="stPopoverButton"]:hover {
    background-color: var(--blue-soft) !important;
}

[data-testid="stPopoverBody"] {
    background-color: var(--card) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 16px rgba(10, 20, 40, 0.15) !important;
}

/* Override Komprehensif Popover, Pills, Segmented Control & BaseWeb */
[data-testid="stPopoverButton"], [data-testid="stPopover"] > button {
    background-color: var(--card) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}

[data-testid="stPopoverButton"]:hover, [data-testid="stPopover"] > button:hover {
    background-color: var(--blue-soft) !important;
    border-color: var(--blue) !important;
}

[data-testid="stPills"] button, [data-testid="stSegmentedControl"] button {
    background-color: var(--card) !important;
    color: var(--text2) !important;
    border: 1px solid var(--border) !important;
}

[data-testid="stPills"] button:hover, [data-testid="stSegmentedControl"] button:hover {
    color: var(--text) !important;
    border-color: var(--blue) !important;
}

[data-testid="stPills"] button[aria-selected="true"], [data-testid="stSegmentedControl"] button[aria-selected="true"] {
    background-color: var(--blue) !important;
    color: #FFFFFF !important;
    border-color: var(--blue) !important;
}

/* Mini Bar untuk Checkbox Kategori */
.bar-mini {
    display: flex;
    align-items: center;
    gap: 8px;
    height: 100%;
}

.bar-mini-track {
    flex: 1;
    height: 4px;
    background: var(--border);
    border-radius: 2px;
    overflow: hidden;
}

.bar-mini-fill {
    height: 100%;
    background: var(--blue);
    border-radius: 2px;
}

/* ----------------- PITA SAPAAN (HERO BANNER) ----------------- */
.pita {
    display: flex;
    min-height: 100px;
    border-radius: 16px;
    overflow: hidden;
    background-color: var(--hero);
    color: #FFFFFF;
    margin-bottom: 20px;
    box-shadow: 0 4px 14px rgba(11, 42, 91, 0.12);
}

.pita-teks {
    flex: 1;
    padding: 22px 28px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.pita-teks .script {
    font-family: 'Kaushan Script', cursive;
    font-size: 24px;
    color: #FFFFFF;
    margin-bottom: 4px;
}

.pita-teks .kecil {
    font-size: 13px;
    color: #DCE6F7;
}

.pita-motif {
    width: 25%;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 24px;
    color: var(--amber);
    opacity: 0.25;
}

.pita-foto {
    width: 35%;
    background-size: cover;
    background-position: center;
    clip-path: polygon(14% 0, 100% 0, 100% 100%, 0 100%);
}

/* Animasi Halus Saat Load */
@keyframes masuk {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: none; }
}

.block-container > div > div {
    animation: masuk 0.25s ease-out;
}

[data-stale="true"] {
    opacity: 1 !important;
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
        transition: none !important;
    }
}
"""

def inject_css():
    """Menyuntikkan token warna aktif, font Google, dan aturan CSS terpadu dari styles.py."""
    theme_name = "dark" if tema_aktif() == "gelap" else "light"
    styles_inject_css(theme_name)

