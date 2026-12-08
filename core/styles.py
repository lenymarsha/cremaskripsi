# styles.py
# Modul Desain Antarmuka Clean BI Crema Coffee Gandaria.
# Mengintegrasikan Design Tokens Petrol (Light & Dark), Tipografi Plus Jakarta Sans,
# Bricolage Grotesque, Dancing Script, Floating Sidebar, 3D Soft Pill Toggle,
# Wave Animations, Quadrant Cards, Bundling Packages, dan Pure Responsive SVG Chart Animations.

from pathlib import Path
import streamlit as st

# ==============================================================================
# 1. DESIGN TOKENS (PETROL DEFAULT DARI REFERENCE.HTML)
# ==============================================================================

LIGHT = {
    "bg": "#EAF2F5",
    "sidebar": "#0E3A54",
    "card": "#FFFFFF",
    "card_raised": "#F7F9FC",
    "border": "#E3E8F0",
    "navy": "#0E3A54",
    "navy_active": "#1A5578",
    "text": "#0F1F3D",
    "muted": "#5B6B86",
    "blue": "#1778B0",
    "blue_soft": "#E0F0FA",
    "amber": "#D9902B",
    "teal": "#1F9E8D",
    "slate": "#7A869A",
    "up": "#1FA971",
    "up_bg": "#E3F6EE",
    "down": "#E5484D",
    "down_bg": "#FDE9EA",
    "h1": "#0E3A54",
    "h2": "#17668F",
    "hero": "#0E3A54"
}

DARK = {
    "bg": "#08141C",
    "sidebar": "#0A2230",
    "card": "#0F1F2B",
    "card_raised": "#162B3B",
    "border": "#203A4D",
    "navy": "#0A2230",
    "navy_active": "#164A66",
    "text": "#E8EEF9",
    "muted": "#93A3BF",
    "blue": "#4FB3E8",
    "blue_soft": "rgba(79,179,232,0.16)",
    "amber": "#F5B65C",
    "teal": "#3CD0BD",
    "slate": "#5B6B86",
    "up": "#3DDC97",
    "up_bg": "rgba(61,220,151,0.14)",
    "down": "#FF6B70",
    "down_bg": "rgba(255,107,112,0.14)",
    "h1": "#0D3047",
    "h2": "#14577A",
    "hero": "#14305F"
}

TOKENS = {
    "light": LIGHT,
    "dark": DARK,
    "terang": LIGHT,
    "gelap": DARK,
}


def get_current_theme() -> str:
    """Mengambil tema aktif ('light' atau 'dark')."""
    if "theme" in st.session_state:
        return st.session_state["theme"]
    if st.session_state.get("tema_gelap", False):
        return "dark"
    return "light"


def get_tokens(theme: str = None) -> dict:
    """Mengembalikan kamus token untuk tema yang ditentukan atau aktif."""
    t_name = theme or get_current_theme()
    return TOKENS.get(t_name, LIGHT)


# ==============================================================================
# 2. PLOTLY UNIFIED LAYOUT (FALLBACK JIKA MEMAKAI PLOTLY)
# ==============================================================================

PLOT_CONFIG = dict(
    displayModeBar="hover",
    scrollZoom=False,
    responsive=True
)


def get_plotly_layout(theme: str = None) -> dict:
    tok = get_tokens(theme)
    return dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Plus Jakarta Sans, -apple-system, BlinkMacSystemFont, sans-serif",
            size=12,
            color=tok["muted"]
        ),
        margin=dict(l=10, r=10, t=16, b=24),
        hoverlabel=dict(
            bgcolor=tok["card_raised"],
            bordercolor=tok["border"],
            font=dict(
                color=tok["text"],
                size=12,
                family="Plus Jakarta Sans, sans-serif"
            )
        ),
        xaxis=dict(
            showgrid=False,
            showspikes=False,
            linecolor=tok["border"],
            zeroline=False,
            tickfont=dict(color=tok["muted"], size=11)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=tok["border"],
            gridwidth=1,
            zeroline=False,
            showspikes=False,
            tickfont=dict(color=tok["muted"], size=11)
        )
    )


# ==============================================================================
# 3. CSS INJECTION (VERBATIM REFERENCE.CSS + STREAMLIT INTEGRATION)
# ==============================================================================

def get_framework_resets(theme: str = "light") -> str:
    """Gaya terpadu Streamlit: Floating sidebar, filter dock, kartu, pills, dan badge deltas."""
    if theme == "dark":
        theme_vars = """
        :root {
            --bg:#0A101E !important;--card:#111B30 !important;--raised:#17233F !important;--bd:#22314F !important;
            --tx:#E8EEF9 !important;--mu:#93A3BF !important;--sl:#5B6B86 !important;--sb:#0D1830 !important;
            --nav2:#164A66 !important;--bl:#4C8DFF !important;--bls:rgba(76,141,255,.16) !important;
            --am:#F0A53A !important;--te:#2DD4BF !important;--h1:#0D3047 !important;--h2:#14577A !important;
            --up:#3DDC97 !important;--upb:rgba(61,220,151,.14) !important;--dn:#FF6B70 !important;
            --dnb:rgba(255,107,112,.14) !important;--navy:#0D1830 !important;--hero:linear-gradient(135deg,#15356B,#0F2A55) !important;
            color-scheme: dark !important;
        }
        """
    else:
        theme_vars = """
        :root {
            --bg:#EDF1F7 !important;--card:#fff !important;--raised:#F7F9FC !important;--bd:#E3E8F0 !important;
            --tx:#0F1F3D !important;--mu:#5B6B86 !important;--sl:#7A869A !important;--navy:#0B2A5C !important;
            --sb:#0B2A5C !important;--nav2:#173A73 !important;--bl:#1D5FD6 !important;--bls:#E3ECFB !important;
            --am:#D98A1E !important;--te:#0F9488 !important;--h1:#0B2A5C !important;--h2:#173A73 !important;
            --up:#1FA971 !important;--upb:#E3F6EE !important;--dn:#E5484D !important;--dnb:#FDE9EA !important;
            --hero:#0B2A5C !important;
            color-scheme: light !important;
        }
        """

    if theme == "dark":
        # Dark mode: Animated toggle slider with knob on right (Moon) and faint sun on left
        theme_toggle_css = """
        .st-key-theme_toggle button {
            background: linear-gradient(180deg, #1C2E4C, #101B2E) !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.5), inset 0 0 0 1px rgba(255, 255, 255, 0.06) !important;
            color: #DCE6F7 !important;
            padding: 0 54px 0 24px !important;
        }
        .st-key-theme_toggle button:hover {
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.6), inset 0 0 0 1px rgba(255, 255, 255, 0.12) !important;
        }
        .st-key-theme_toggle button::before {
            left: calc(100% - 46px) !important;
            top: 6px !important;
            background-color: #F2F5FB !important;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2314305F' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z'/%3E%3C/svg%3E") !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.45) !important;
        }
        .st-key-theme_toggle button:hover::before {
            transform: scale(1.08) rotate(-15deg) !important;
        }
        .st-key-theme_toggle button::after {
            content: "" !important;
            position: absolute !important;
            left: 14px !important;
            top: 16px !important;
            width: 20px !important;
            height: 20px !important;
            opacity: 0.35 !important;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23DCE6F7' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='5'/%3E%3Cline x1='12' y1='1' x2='12' y2='3'/%3E%3Cline x1='12' y1='21' x2='12' y2='23'/%3E%3Cline x1='4.22' y1='4.22' x2='5.64' y2='5.64'/%3E%3Cline x1='18.36' y1='18.36' x2='19.78' y2='19.78'/%3E%3Cline x1='1' y1='12' x2='3' y2='12'/%3E%3Cline x1='21' y1='12' x2='23' y2='12'/%3E%3Cline x1='4.22' y1='19.78' x2='5.64' y2='18.36'/%3E%3Cline x1='18.36' y1='5.64' x2='19.78' y2='4.22'/%3E%3C/svg%3E") !important;
            background-repeat: no-repeat !important;
            background-position: center !important;
            background-size: 18px 18px !important;
            pointer-events: none !important;
            transition: opacity 0.3s ease !important;
        }
        .st-key-theme_toggle button:hover::after {
            opacity: 0.65 !important;
        }
        """
    else:
        # Default Light Mode: Animated toggle slider with knob on left (Sun) and faint moon on right
        theme_toggle_css = """
        .st-key-theme_toggle button {
            background: linear-gradient(180deg, #FFFFFF, #E4EBF7) !important;
            border: 0 !important;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.25), inset 0 2px 0 rgba(255, 255, 255, 0.9) !important;
            color: #14305F !important;
            padding: 0 24px 0 54px !important;
        }
        .st-key-theme_toggle button:hover {
            box-shadow: 0 10px 22px rgba(0, 0, 0, 0.35), inset 0 2px 0 rgba(255, 255, 255, 0.9) !important;
        }
        .st-key-theme_toggle button::before {
            left: 6px !important;
            top: 6px !important;
            background-color: #14305F !important;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23FFFFFF' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='5'/%3E%3Cline x1='12' y1='1' x2='12' y2='3'/%3E%3Cline x1='12' y1='21' x2='12' y2='23'/%3E%3Cline x1='4.22' y1='4.22' x2='5.64' y2='5.64'/%3E%3Cline x1='18.36' y1='18.36' x2='19.78' y2='19.78'/%3E%3Cline x1='1' y1='12' x2='3' y2='12'/%3E%3Cline x1='21' y1='12' x2='23' y2='12'/%3E%3Cline x1='4.22' y1='19.78' x2='5.64' y2='18.36'/%3E%3Cline x1='18.36' y1='5.64' x2='19.78' y2='4.22'/%3E%3C/svg%3E") !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.35) !important;
        }
        .st-key-theme_toggle button:hover::before {
            transform: scale(1.08) rotate(15deg) !important;
        }
        .st-key-theme_toggle button::after {
            content: "" !important;
            position: absolute !important;
            right: 14px !important;
            top: 16px !important;
            width: 20px !important;
            height: 20px !important;
            opacity: 0.3 !important;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2314305F' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z'/%3E%3C/svg%3E") !important;
            background-repeat: no-repeat !important;
            background-position: center !important;
            background-size: 18px 18px !important;
            pointer-events: none !important;
            transition: opacity 0.3s ease !important;
        }
        .st-key-theme_toggle button:hover::after {
            opacity: 0.55 !important;
        }
        """

    is_collapsed = False
    try:
        import streamlit as _st
        is_collapsed = bool(_st.session_state.get("sb_collapsed", False))
    except Exception:
        pass
    sb_w = "76px" if is_collapsed else "280px"
    sb_pad = "16px 10px" if is_collapsed else "16px 14px"
    collapsed_shadow = "0 0 0 3px rgba(255, 255, 255, 0.2), 0 4px 14px rgba(0, 0, 0, 0.5)" if theme == "dark" else "0 0 0 3px rgba(255, 255, 255, 0.85), 0 4px 14px rgba(0, 0, 0, 0.35)"

    collapsed_css = """
    div.st-key-btn_sidebar_collapse {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        height: 32px !important;
        min-height: 32px !important;
        width: 100% !important;
        margin: 0 auto 12px auto !important;
        padding: 0 !important;
    }
    div.st-key-btn_sidebar_collapse .stButton {
        width: 32px !important;
        height: 32px !important;
        margin: 0 auto !important;
    }
    div.st-key-btn_sidebar_collapse button,
    div.st-key-btn_sidebar_collapse button p {
        font-size: 26px !important;
        font-weight: 800 !important;
        line-height: 1 !important;
        color: #FFFFFF !important;
    }
    div.st-key-btn_sidebar_collapse button {
        background: transparent !important;
        border: 0 !important;
        width: 32px !important;
        height: 32px !important;
        min-height: 32px !important;
        padding: 0 !important;
        box-shadow: none !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }
    div.st-key-btn_sidebar_collapse button:hover {
        background: rgba(255, 255, 255, 0.16) !important;
        transform: scale(1.15) !important;
    }
    div.stElementContainer:has(.brand),
    section[data-testid="stSidebar"] .brand {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        padding: 0 0 14px 0 !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12) !important;
        margin: 0 auto 16px auto !important;
        width: 44px !important;
        gap: 0 !important;
    }
    section[data-testid="stSidebar"] .brand .lb {
        display: none !important;
    }
    div.stElementContainer:has([data-testid="stPageLink-NavLink"]) {
        margin-bottom: 12px !important;
        width: 100% !important;
        display: flex !important;
        justify-content: center !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
        justify-content: center !important;
        padding: 0 !important;
        width: 48px !important;
        height: 48px !important;
        margin: 0 auto !important;
        border-radius: 12px !important;
        position: relative !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {
        transform: scale(1.08) !important;
        background: rgba(255, 255, 255, 0.12) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] div[data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] > span:last-child {
        display: none !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] > span:first-child {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin: 0 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"] {
        font-size: 22px !important;
        margin: 0 !important;
    }
    section[data-testid="stSidebar"] .dt,
    div.stElementContainer:has(.dt) {
        display: none !important;
    }
    div.st-key-theme_toggle {
        margin-top: auto !important;
        width: 100% !important;
        display: flex !important;
        justify-content: center !important;
    }
    div.st-key-theme_toggle > div,
    div.st-key-theme_toggle .stButton {
        width: 48px !important;
        margin: 0 auto !important;
    }
    section[data-testid="stSidebar"] .st-key-theme_toggle button {
        width: 48px !important;
        height: 48px !important;
        min-width: 48px !important;
        max-width: 48px !important;
        border-radius: 50% !important;
        padding: 0 !important;
        margin: 0 auto !important;
        font-size: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: {collapsed_shadow} !important;
        transition: transform 0.45s cubic-bezier(0.34, 1.4, 0.64, 1) !important;
    }
    section[data-testid="stSidebar"] .st-key-theme_toggle button:hover {
        transform: scale(1.1) rotate(360deg) !important;
    }
    section[data-testid="stSidebar"] .st-key-theme_toggle button div,
    section[data-testid="stSidebar"] .st-key-theme_toggle button p,
    section[data-testid="stSidebar"] .st-key-theme_toggle button::after {
        display: none !important;
    }
    section[data-testid="stSidebar"] .st-key-theme_toggle button::before {
        position: static !important;
        width: 38px !important;
        height: 38px !important;
        margin: 0 auto !important;
        left: auto !important;
        right: auto !important;
    }
    """ if is_collapsed else """
    div.st-key-btn_sidebar_collapse {
        display: flex !important;
        justify-content: flex-end !important;
        height: 32px !important;
        min-height: 32px !important;
        width: 100% !important;
        margin: 0 0 6px 0 !important;
        padding: 0 !important;
    }
    div.st-key-btn_sidebar_collapse .stButton {
        width: 32px !important;
        height: 32px !important;
        margin-left: auto !important;
    }
    div.st-key-btn_sidebar_collapse button,
    div.st-key-btn_sidebar_collapse button p {
        font-size: 26px !important;
        font-weight: 800 !important;
        line-height: 1 !important;
        color: #FFFFFF !important;
    }
    div.st-key-btn_sidebar_collapse button {
        background: transparent !important;
        border: 0 !important;
        width: 32px !important;
        height: 32px !important;
        min-height: 32px !important;
        padding: 0 !important;
        box-shadow: none !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }
    div.st-key-btn_sidebar_collapse button:hover {
        background: rgba(255, 255, 255, 0.16) !important;
        transform: scale(1.15) !important;
    }
    div.stElementContainer:has(.brand),
    section[data-testid="stSidebar"] .brand {
        display: flex !important;
        align-items: center !important;
        gap: 12px !important;
        padding: 2px 8px 16px 2px !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12) !important;
        margin-top: 0 !important;
        margin-bottom: 22px !important;
        white-space: nowrap !important;
    }
    section[data-testid="stSidebar"] .brand .lb {
        display: block !important;
    }
    div.stElementContainer:has([data-testid="stPageLink-NavLink"]) {
        margin-bottom: 12px !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
        justify-content: flex-start !important;
        padding: 0 14px !important;
        width: 100% !important;
        height: 48px !important;
        margin-bottom: 0 !important;
        border-radius: 12px !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {
        background: rgba(255, 255, 255, 0.1) !important;
        transform: translateX(3px) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] p {
        display: block !important;
    }
    div.stElementContainer:has(.dt) {
        margin-top: auto !important;
        margin-bottom: 22px !important;
        width: 100% !important;
    }
    section[data-testid="stSidebar"] .dt {
        display: block !important;
        margin-bottom: 22px !important;
    }
    div.st-key-theme_toggle,
    div.st-key-theme_toggle > div,
    div.st-key-theme_toggle .stButton,
    div.st-key-theme_toggle button {
        width: 100% !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
    }
    section[data-testid="stSidebar"] .st-key-theme_toggle button {
        width: 100% !important;
        height: 52px !important;
        border-radius: 999px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        font-size: 12px !important;
        letter-spacing: .08em !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin: 0 auto !important;
        overflow: hidden !important;
        transition: all 0.35s cubic-bezier(0.34, 1.3, 0.64, 1) !important;
    }
    section[data-testid="stSidebar"] .st-key-theme_toggle button:hover {
        transform: translateY(-2px) !important;
    }
    """

    return f"""
    {theme_vars}
    #MainMenu, header[data-testid="stHeader"], footer, div[data-testid="stToolbar"], [data-testid="stSidebarHeader"] {{
        display: none !important;
        height: 0 !important;
        padding: 0 !important;
        margin: 0 !important;
    }}
    html, body, .stApp, [data-testid="stAppViewContainer"], section[data-testid="stMain"] {{
        background: var(--bg) !important;
        color: var(--tx) !important;
        font-family: 'Plus Jakarta Sans', system-ui, sans-serif !important;
    }}
    
    /* Layout Container Utama Saling Berdampingan (Side-by-side, No Overlap on Half-Screen) */
    [data-testid="stAppViewContainer"] {{
        display: flex !important;
        flex-direction: row !important;
        width: 100vw !important;
        max-width: 100vw !important;
        overflow-x: hidden !important;
        position: relative !important;
    }}
    section[data-testid="stMain"] {{
        position: relative !important;
        left: auto !important;
        top: auto !important;
        right: auto !important;
        bottom: auto !important;
        flex: 1 1 0% !important;
        min-width: 0 !important;
        width: auto !important;
        box-sizing: border-box !important;
        overflow-x: hidden !important;
        background: var(--bg) !important;
        padding: 0 !important;
        margin: 0 !important;
    }}
    .block-container, div[data-testid="stMainBlockContainer"] {{
        padding: 16px 20px 48px !important;
        max-width: 1400px !important;
        margin: 0 auto !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }}
    div[data-testid="stVerticalBlock"] {{
        gap: 0 !important;
    }}
    div[data-testid="stHorizontalBlock"] {{
        gap: 10px !important;
        flex-wrap: nowrap !important;
    }}

    /* Sidebar Floating Island Sesuai SPEC.md & Prototype */
    section[data-testid="stSidebar"] {{
        background: var(--sb) !important;
        color: #DCE6F7 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        box-shadow: 0 8px 24px rgba(11, 42, 92, 0.14) !important;
        width: {sb_w} !important;
        min-width: {sb_w} !important;
        max-width: {sb_w} !important;
        position: sticky !important;
        top: 16px !important;
        height: calc(100vh - 32px) !important;
        border-radius: 16px !important;
        margin: 16px 0 16px 16px !important;
        overflow: hidden !important;
        overflow-y: hidden !important;
        overflow-x: hidden !important;
        scrollbar-width: none !important;
        transition: width 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        z-index: 100 !important;
        transform: none !important;
        visibility: visible !important;
        display: flex !important;
        flex-shrink: 0 !important;
    }}
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div,
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"],
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] {{
        overflow: hidden !important;
        overflow-y: hidden !important;
        overflow-x: hidden !important;
        scrollbar-width: none !important;
        -ms-overflow-style: none !important;
    }}
    section[data-testid="stSidebar"]::-webkit-scrollbar,
    section[data-testid="stSidebar"] *::-webkit-scrollbar {{
        display: none !important;
        width: 0 !important;
        height: 0 !important;
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        height: 100% !important;
        box-sizing: border-box !important;
        padding: 0 !important;
        background: transparent !important;
        overflow: hidden !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
        padding: {sb_pad} !important;
        display: flex !important;
        flex-direction: column !important;
        height: 100% !important;
        max-height: calc(100vh - 32px) !important;
        box-sizing: border-box !important;
        position: relative !important;
        overflow: hidden !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div,
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div > div,
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] div[data-testid="stVerticalBlock"] {{
        display: flex !important;
        flex-direction: column !important;
        height: 100% !important;
        flex: 1 1 auto !important;
        gap: 0 !important;
        overflow: hidden !important;
    }}
    div:has(> .sp),
    .sp {{
        flex: 1 1 auto !important;
        min-height: 24px !important;
    }}

    /* Sembunyikan tombol collapse native Streamlit agar tidak menghilangkan sidebar */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    button[data-testid="baseButton-headerNoPadding"],
    [data-testid="collapsedControl"] {{
        display: none !important;
    }}

    /* Tombol Collapse Kustom */
    .st-key-btn_sidebar_collapse button {{
        background: transparent !important;
        border: 0 !important;
        color: #DCE6F7 !important;
        width: 28px !important;
        min-width: 28px !important;
        height: 28px !important;
        min-height: 28px !important;
        padding: 0 !important;
        margin: 0 auto !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 16px !important;
        font-weight: 700 !important;
        cursor: pointer !important;
        transition: background 0.2s ease, color 0.2s ease !important;
    }}
    .st-key-btn_sidebar_collapse button:hover {{
        background: rgba(255, 255, 255, 0.12) !important;
        color: #fff !important;
    }}

    /* Brand Section */
    .brand {{
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 0 32px 14px 2px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
        margin-top: 0;
        margin-bottom: 14px;
        white-space: nowrap;
    }}
    .lg {{
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: #0A2250;
        border: 2px solid #DCE6F7;
        display: grid;
        place-items: center;
        font: 600 24px 'Dancing Script', cursive;
        color: #fff;
        flex-shrink: 0;
        overflow: hidden;
    }}
    .lg img {{
        width: 100% !important;
        height: 100% !important;
        object-fit: cover !important;
        border-radius: 50% !important;
        display: block !important;
    }}
    .bn {{
        font-family: 'Dancing Script', cursive;
        font-size: 25px;
        font-weight: 600;
        line-height: 1;
        color: #fff;
    }}
    .bs {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 11px;
        letter-spacing: .12em;
        font-weight: 600;
        color: #9FB3D6;
        margin-top: 4px;
    }}

    /* Style Nav Links di Sidebar */
    [data-testid="stPageLink-NavLink"] {{
        display: flex !important;
        align-items: center !important;
        gap: 14px !important;
        height: 48px !important;
        padding: 0 14px !important;
        border-radius: 12px !important;
        color: #DCE6F7 !important;
        text-decoration: none !important;
        margin-bottom: 6px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 500 !important;
        font-size: 15px !important;
        transition: all .2s ease !important;
    }}
    [data-testid="stPageLink-NavLink"] p {{
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        color: #DCE6F7 !important;
        margin: 0 !important;
    }}
    [data-testid="stPageLink-NavLink"]:hover {{
        background: rgba(255,255,255,.07) !important;
        color: #fff !important;
    }}
    [data-testid="stPageLink-NavLink"]:hover p {{
        color: #fff !important;
    }}
    [data-testid="stPageLink-NavLink"].st-emotion-cache-1etzs32,
    [data-testid="stPageLink-NavLink"][aria-current="page"],
    [data-testid="stPageLink-NavLink"]:has([aria-current="page"]) {{
        background: var(--nav2) !important;
        color: #fff !important;
        font-weight: 600 !important;
        position: relative !important;
    }}
    [data-testid="stPageLink-NavLink"].st-emotion-cache-1etzs32 p,
    [data-testid="stPageLink-NavLink"][aria-current="page"] p {{
        color: #fff !important;
        font-weight: 600 !important;
    }}
    [data-testid="stPageLink-NavLink"].st-emotion-cache-1etzs32::before,
    [data-testid="stPageLink-NavLink"][aria-current="page"]::before,
    [data-testid="stPageLink-NavLink"]:has([aria-current="page"])::before {{
        content: "" !important;
        position: absolute !important;
        left: 0 !important;
        top: 12px !important;
        bottom: 12px !important;
        width: 3px !important;
        border-radius: 3px !important;
        background: #fff !important;
        z-index: 10 !important;
    }}

    /* Data Terakhir Card */
    .dt {{
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 14px !important;
        padding: 14px 16px !important;
        margin-top: auto !important;
        margin-bottom: 12px !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
    }}
    .dt small {{
        display: block !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 12px !important;
        font-weight: 500 !important;
        color: #9FB3D6 !important;
        text-transform: none !important;
        letter-spacing: 0 !important;
        margin-bottom: 6px !important;
    }}
    .dt b {{
        display: block !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 700 !important;
        color: #fff !important;
        margin-bottom: 2px !important;
    }}
    .dt span {{
        display: block !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 12px !important;
        color: #9FB3D6 !important;
    }}

    /* 3D Soft Theme Toggle Button inside Sidebar */
    .st-key-theme_toggle button {{
        position: relative !important;
        width: 100% !important;
        height: 52px !important;
        border: 0 !important;
        border-radius: 999px !important;
        cursor: pointer !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        font-size: 12px !important;
        letter-spacing: .08em !important;
        transition: all .25s ease !important;
        margin-top: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}
    .st-key-theme_toggle button::before {{
        content: "" !important;
        position: absolute !important;
        top: 6px !important;
        width: 40px !important;
        height: 40px !important;
        border-radius: 50% !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        background-size: 20px 20px !important;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.35) !important;
        transition: left 0.35s cubic-bezier(0.34, 1.3, 0.64, 1), transform .25s ease !important;
    }}
    {theme_toggle_css}
    .st-key-theme_toggle button:hover {{
        transform: translateY(-1px) !important;
    }}

    {collapsed_css}

    /* Filter Dock 1 Kartu Terpadu Sticky */
    div.st-key-filter_dock {{
        background: var(--card) !important;
        border: 1px solid var(--bd) !important;
        border-radius: 16px !important;
        padding: 12px 18px !important;
        box-shadow: 0 4px 20px rgba(15,31,61,.05) !important;
        margin-bottom: 12px !important;
    }}
    [data-theme="dark"] div.st-key-filter_dock {{
        box-shadow: none !important;
        border-color: var(--bd) !important;
    }}
    div.st-key-filter_dock [data-testid="stPopover"] > button {{
        background: var(--raised) !important;
        border: 1px solid var(--bd) !important;
        border-radius: 10px !important;
        color: var(--tx) !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
        height: 42px !important;
        padding: 0 14px !important;
        transition: all .2s ease !important;
    }}
    div.st-key-filter_dock [data-testid="stPopover"] > button:hover {{
        border-color: var(--bl) !important;
        color: var(--bl) !important;
    }}
    .seg-label {{
        font-size: 10.5px !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: .08em !important;
        color: var(--mu) !important;
        margin-bottom: 4px !important;
        display: flex !important;
        align-items: center !important;
        gap: 6px !important;
    }}
    .seg-label .dot {{
        width: 6px !important;
        height: 6px !important;
        border-radius: 50% !important;
        background: var(--amber) !important;
        display: inline-block !important;
    }}

    /* Sembunyikan container tag <style> agar tidak menciptakan gap kosong di atas */
    div.stElementContainer:has(style) {{
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }}

    /* Segmented Control & Quick Preset: Single Box Murni Tanpa Bubble Oval */
    [data-testid="stButtonGroup"] [role="radiogroup"],
    [data-testid="stPills"] {{
        background: var(--raised) !important;
        border: 1px solid var(--bd) !important;
        border-radius: 8px !important;
        padding: 3px !important;
        display: inline-flex !important;
        align-items: center !important;
        gap: 2px !important;
        width: auto !important;
        box-shadow: none !important;
        box-sizing: border-box !important;
        height: 38px !important;
        flex-wrap: nowrap !important;
    }}
    [data-theme="light"] [data-testid="stButtonGroup"] [role="radiogroup"],
    [data-theme="light"] [data-testid="stPills"] {{
        border-color: var(--bd) !important;
    }}
    [data-testid="stButtonGroup"] [data-testid="stWidgetLabel"],
    [data-testid="stPills"] [data-testid="stWidgetLabel"] {{
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }}
    [data-testid="stButtonGroup"] button,
    [data-testid="stPills"] button {{
        border-radius: 6px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        padding: 0 12px !important;
        height: 30px !important;
        border: none !important;
        color: var(--tx) !important;
        background: transparent !important;
        box-shadow: none !important;
        transition: all .15s ease !important;
        cursor: pointer !important;
        white-space: nowrap !important;
    }}
    [data-testid="stButtonGroup"] button,
    [data-testid="stPills"] button,
    [data-testid="stButtonGroup"] button *,
    [data-testid="stPills"] button * {{
        color: var(--tx) !important;
    }}
    [data-testid="stButtonGroup"] button:hover,
    [data-testid="stPills"] button:hover {{
        background: rgba(15,31,61,.05) !important;
    }}
    [data-theme="dark"] [data-testid="stButtonGroup"] button:hover,
    [data-theme="dark"] [data-testid="stPills"] button:hover {{
        background: rgba(255,255,255,.06) !important;
    }}
    [data-testid="stButtonGroup"] button[data-selected="true"],
    [data-testid="stButtonGroup"] button[aria-checked="true"],
    [data-testid="stButtonGroup"] button[aria-selected="true"],
    [data-testid="stPills"] button[aria-selected="true"],
    [data-testid="stButtonGroup"] button[data-selected="true"] *,
    [data-testid="stButtonGroup"] button[aria-checked="true"] *,
    [data-testid="stButtonGroup"] button[aria-selected="true"] *,
    [data-testid="stPills"] button[aria-selected="true"] * {{
        color: {'#FFFFFF' if theme == 'dark' else 'var(--navy)'} !important;
        font-weight: 600 !important;
    }}
    [data-testid="stButtonGroup"] button[data-selected="true"],
    [data-testid="stButtonGroup"] button[aria-checked="true"],
    [data-testid="stButtonGroup"] button[aria-selected="true"],
    [data-testid="stPills"] button[aria-selected="true"] {{
        background: {'#164A66' if theme == 'dark' else '#FFFFFF'} !important;
        border: 1px solid {'#4FB3E8' if theme == 'dark' else 'rgba(14, 58, 84, 0.15)'} !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.15) !important;
    }}

    /* Kolom Filter: Rapatkan Jarak Label ke Box (gap 3px) */
    div[data-testid="stColumn"]:has(.fb-label) [data-testid="stVerticalBlock"],
    div.stColumn:has(.fb-label) [data-testid="stVerticalBlock"],
    div[data-testid="stColumn"]:has(div[data-testid="stSelectbox"]) [data-testid="stVerticalBlock"],
    div.stColumn:has(div[data-testid="stSelectbox"]) [data-testid="stVerticalBlock"],
    div[data-testid="stColumn"]:has(div[data-testid="stDateInput"]) [data-testid="stVerticalBlock"],
    div.stColumn:has(div[data-testid="stDateInput"]) [data-testid="stVerticalBlock"],
    div[data-testid="stColumn"]:has(div[data-testid="stTextInput"]) [data-testid="stVerticalBlock"],
    div.stColumn:has(div[data-testid="stTextInput"]) [data-testid="stVerticalBlock"] {{
        gap: 3px !important;
        row-gap: 3px !important;
    }}
    div[data-testid="stColumn"]:has(.fb-label) div.stMarkdown,
    div.stColumn:has(.fb-label) div.stMarkdown {{
        margin-bottom: 0 !important;
    }}
    div[data-testid="stColumn"]:has(.fb-label) [data-testid="stMarkdownContainer"],
    div.stColumn:has(.fb-label) [data-testid="stMarkdownContainer"] {{
        margin-bottom: 0 !important;
    }}
    .fb-label,
    .fb-label p,
    div.stMarkdown:has(.fb-label) p {{
        margin: 0 !important;
        padding: 0 2px !important;
    }}
    .fb-label {{
        display: block !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 11.5px !important;
        font-weight: 600 !important;
        letter-spacing: .02em !important;
        color: var(--mu) !important;
        line-height: 1.2 !important;
        text-transform: none !important;
    }}

    /* Selectbox Filter Bar: Flat, Bersih, Tanpa Floating Shadow Bubble */
    div[data-testid="stSelectbox"] {{
        margin-top: 0 !important;
    }}
    div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div,
    div[data-testid="stSelectbox"] div[data-rac][role="group"],
    div[data-testid="stSelectbox"] .react-aria-ComboBox > div {{
        background: var(--card) !important;
        border: 1px solid var(--bd) !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        color: var(--tx) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        height: 38px !important;
        min-height: 38px !important;
        max-height: 38px !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
        box-sizing: border-box !important;
        transition: all .15s ease !important;
    }}
    [data-theme="light"] div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div,
    [data-theme="light"] div[data-testid="stSelectbox"] div[data-rac][role="group"],
    [data-theme="light"] div[data-testid="stSelectbox"] .react-aria-ComboBox > div {{
        border-color: var(--bd) !important;
    }}
    div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div:hover,
    div[data-testid="stSelectbox"] div[data-rac][role="group"]:hover,
    div[data-testid="stSelectbox"] .react-aria-ComboBox > div:hover {{
        border-color: var(--bl) !important;
    }}
    div[data-testid="stSelectbox"] input,
    div[data-testid="stSelectbox"] input[role="combobox"],
    div[data-testid="stSelectbox"] [data-baseweb="select"] span,
    div[data-testid="stSelectbox"] [data-baseweb="select"] div {{
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 12.5px !important;
        font-weight: 500 !important;
        color: var(--tx) !important;
        padding: 0 6px 0 11px !important;
        height: 36px !important;
        line-height: 36px !important;
        box-sizing: border-box !important;
    }}
    div[data-testid="stSelectbox"] button[data-rac],
    div[data-testid="stSelectbox"] button {{
        height: 36px !important;
        width: 26px !important;
        min-width: 26px !important;
        padding: 0 4px !important;
        background: transparent !important;
        border: none !important;
        color: var(--mu) !important;
    }}
    div[data-testid="stSelectbox"] button[data-rac] svg,
    div[data-testid="stSelectbox"] button svg {{
        width: 14px !important;
        height: 14px !important;
        fill: currentColor !important;
    }}

    /* DateInput Rentang Waktu: Flat, Bersih, Tinggi 38px Sejajar Selectbox & Pills */
    div[data-testid="stDateInput"] {{
        margin-top: 0 !important;
    }}
    div[data-testid="stDateInput"] div[data-baseweb="input"] {{
        background: var(--card) !important;
        border: 1px solid var(--bd) !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        color: var(--tx) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        height: 38px !important;
        min-height: 38px !important;
        max-height: 38px !important;
        padding: 0 10px !important;
        display: flex !important;
        align-items: center !important;
        box-sizing: border-box !important;
        transition: all .15s ease !important;
    }}
    div[data-testid="stDateInput"] div[data-baseweb="input"]:hover,
    div[data-testid="stDateInput"] div[data-baseweb="input"]:focus-within {{
        border-color: var(--bl) !important;
    }}
    div[data-testid="stDateInput"] input[data-testid="stDateInputField"] {{
        background: transparent !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 12.5px !important;
        font-weight: 500 !important;
        color: var(--tx) !important;
        padding: 0 !important;
        height: 36px !important;
        line-height: 36px !important;
        box-sizing: border-box !important;
        border: none !important;
        outline: none !important;
        text-align: center !important;
    }}
    div[data-testid="stDateInput"] svg {{
        color: var(--mu) !important;
        fill: currentColor !important;
    }}

    /* TextInput: Seragam dengan Selectbox & DateInput (Tinggi 38px, Border 8px) */
    div[data-testid="stTextInput"] {{
        margin-top: 0 !important;
    }}
    div[data-testid="stTextInput"] div[data-baseweb="input"],
    div[data-testid="stTextInput"] div[data-baseweb="base-input"] {{
        background: var(--card) !important;
        border: 1px solid var(--bd) !important;
        border-radius: 8px !important;
        box-shadow: none !important;
        color: var(--tx) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        height: 38px !important;
        min-height: 38px !important;
        max-height: 38px !important;
        padding: 0 12px !important;
        display: flex !important;
        align-items: center !important;
        box-sizing: border-box !important;
        transition: all .15s ease !important;
    }}
    div[data-testid="stTextInput"] div[data-baseweb="input"]:hover,
    div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {{
        border-color: var(--bl) !important;
    }}
    div[data-testid="stTextInput"] input {{
        background: transparent !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 12.5px !important;
        font-weight: 500 !important;
        color: var(--tx) !important;
        padding: 0 !important;
        height: 36px !important;
        line-height: 36px !important;
        box-sizing: border-box !important;
        border: none !important;
        outline: none !important;
    }}
    div[data-testid="stTextInput"] input::placeholder {{
        color: var(--mu) !important;
        font-size: 12.5px !important;
    }}

    /* Calendar Popover Theme Harmony */
    div[data-baseweb="popover"] [role="dialog"],
    div[data-baseweb="calendar"] {{
        background: var(--card) !important;
        border: 1px solid var(--bd) !important;
        border-radius: 10px !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2) !important;
        color: var(--tx) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }}
    [data-baseweb="calendar"] button {{
        color: var(--tx) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }}
    [data-baseweb="calendar"] [aria-selected="true"] {{
        background: var(--bl) !important;
        color: #FFFFFF !important;
    }}

    /* Toggle Switch Input Manual Vertically Centered with 38px height */
    div[data-testid="stColumn"]:has(div[class*="st-key-w_manual_"]) [data-testid="stCheckbox"],
    div.stColumn:has(div[class*="st-key-w_manual_"]) [data-testid="stCheckbox"],
    div[class*="st-key-w_manual_"] {{
        height: 38px !important;
        display: flex !important;
        align-items: center !important;
        margin: 0 !important;
    }}
    div[data-testid="stToggle"] {{
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        height: 38px !important;
        min-height: 38px !important;
        padding: 0 12px !important;
        display: flex !important;
        align-items: center !important;
    }}
    [data-theme="light"] div[data-testid="stToggle"] {{
        border-color: transparent !important;
    }}
    div[data-testid="stToggle"] label p {{
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 12.5px !important;
        font-weight: 500 !important;
        color: var(--tx) !important;
    }}

    /* Delta Comparison Badges (Arrows and percentages) */
    .badge {{
        display: inline-flex !important;
        align-items: center !important;
        gap: 4px !important;
        padding: 3px 8px !important;
        border-radius: 6px !important;
        font-size: 11.5px !important;
        font-weight: 600 !important;
        line-height: 1.2 !important;
        letter-spacing: .02em !important;
        font-variant-numeric: tabular-nums !important;
    }}
    .badge.up {{
        background: var(--upb) !important;
        color: var(--up) !important;
    }}
    .badge.dn {{
        background: var(--dnb) !important;
        color: var(--dn) !important;
    }}
    .badge.neu {{
        background: var(--raised) !important;
        color: var(--mu) !important;
    }}
    .kc.m .badge.up {{
        background: rgba(31,169,113,.22) !important;
        color: #4EE2A8 !important;
    }}
    .kc.m .badge.dn {{
        background: rgba(229,72,77,.22) !important;
        color: #FFA2A5 !important;
    }}
    .kc.m .badge.neu {{
        background: rgba(255,255,255,.15) !important;
        color: #DCE6F7 !important;
    }}

    /* Tipografi & Heading */
    h1, .pg h1 {{
        font-family: 'Bricolage Grotesque', 'Plus Jakarta Sans', sans-serif !important;
        font-size: 30px !important;
        font-weight: 700 !important;
        letter-spacing: -.01em !important;
        margin: 0 0 6px 0 !important;
        color: var(--tx) !important;
    }}
    h3, .cd h3 {{
        font-family: 'Bricolage Grotesque', 'Plus Jakarta Sans', sans-serif !important;
        font-size: 16px !important;
        font-weight: 600 !important;
        margin: 0 !important;
        color: var(--tx) !important;
    }}
    .ds {{
        color: var(--mu) !important;
        font-size: 13.5px !important;
        margin: 0 0 16px 0 !important;
    }}
    .fr {{
        margin-left: 10px !important;
        padding: 3px 10px !important;
        border-radius: 999px !important;
        background: var(--card) !important;
        border: 1px solid var(--bd) !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        color: var(--mu) !important;
    }}
    #pal, .pal, .inf, i.inf {{
        display: none !important;
    }}

    /* Kolom Kuadran Zero Gap & Tombol Kuadran Performa Menu Seamless */
    div[data-testid="column"]:has(.sc) [data-testid="stVerticalBlock"],
    div[data-testid="column"]:has(.sc) > div,
    div[data-testid="column"]:has(div[class*="st-key-btn_filter_q_"]) [data-testid="stVerticalBlock"],
    div[data-testid="column"]:has(div[class*="st-key-btn_filter_q_"]) > div {{
        gap: 0 !important;
        row-gap: 0 !important;
    }}
    div[data-testid="column"]:has(.sc) .sc {{
        border-radius: 16px 16px 0 0 !important;
        border-bottom: none !important;
        margin-bottom: 0 !important;
    }}
    div[class*="st-key-btn_filter_q_"] {{
        margin-top: -6px !important;
        padding-top: 0 !important;
        margin-bottom: 0 !important;
        padding-bottom: 0 !important;
    }}
    div[class*="st-key-btn_filter_q_"] button {{
        border-radius: 0 0 16px 16px !important;
        border: 1px solid var(--bd) !important;
        border-top: 1px solid var(--bd) !important;
        height: 44px !important;
        background: var(--raised) !important;
        color: var(--tx) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 13.5px !important;
        font-weight: 600 !important;
        box-shadow: none !important;
        width: 100% !important;
        transition: all .15s ease !important;
    }}

    /* Filter Segmented Controls Rata Kanan Setara */
    div[data-testid="stColumn"]:has(div.st-key-widget_view_scope) [data-testid="stVerticalBlock"],
    div[data-testid="stColumn"]:has(div.st-key-w_mba_table_view) [data-testid="stVerticalBlock"] {{
        gap: 8px !important;
        row-gap: 8px !important;
    }}
    div.st-key-widget_scope_menu,
    div.st-key-widget_metric_toggle,
    div.st-key-widget_view_scope,
    div.st-key-w_mba_table_view {{
        display: flex !important;
        justify-content: flex-end !important;
        width: 100% !important;
    }}
    div.st-key-widget_scope_menu [data-testid="stButtonGroup"],
    div.st-key-widget_metric_toggle [data-testid="stButtonGroup"],
    div.st-key-widget_view_scope [data-testid="stButtonGroup"],
    div.st-key-w_mba_table_view [data-testid="stButtonGroup"] {{
        margin-left: auto !important;
    }}
    div[class*="st-key-btn_filter_q_"] button:hover {{
        background: var(--bls) !important;
        color: var(--bl) !important;
        border-color: var(--bl) !important;
    }}
    div[class*="st-key-btn_filter_q_"] button p,
    div[class*="st-key-btn_filter_q_"] button div,
    div[class*="st-key-btn_filter_q_"] button span {{
        color: inherit !important;
        font-weight: inherit !important;
    }}
    div[class*="st-key-btn_filter_q_"] button[kind="primary"],
    div[class*="st-key-btn_filter_q_"] button[data-testid="stBaseButton-primary"] {{
        background: var(--bl) !important;
        border-color: var(--bl) !important;
        color: #FFFFFF !important;
    }}
    div[class*="st-key-btn_filter_q_"] button[kind="primary"] p,
    div[class*="st-key-btn_filter_q_"] button[data-testid="stBaseButton-primary"] p {{
        color: #FFFFFF !important;
    }}
    [data-theme="dark"] div[class*="st-key-btn_filter_q_"] button {{
        background: var(--raised) !important;
        border-color: var(--bd) !important;
        color: var(--tx) !important;
    }}
    [data-theme="dark"] div[class*="st-key-btn_filter_q_"] button:hover {{
        background: var(--bls) !important;
        color: var(--bl) !important;
        border-color: var(--bl) !important;
    }}
    [data-theme="dark"] div[class*="st-key-btn_filter_q_"] button[kind="primary"],
    [data-theme="dark"] div[class*="st-key-btn_filter_q_"] button[data-testid="stBaseButton-primary"] {{
        background: var(--bl) !important;
        color: #0A101E !important;
        border-color: var(--bl) !important;
    }}
    [data-theme="dark"] div[class*="st-key-btn_filter_q_"] button[kind="primary"] p,
    [data-theme="dark"] div[class*="st-key-btn_filter_q_"] button[data-testid="stBaseButton-primary"] p {{
        color: #0A101E !important;
    }}

    /* Global Secondary Buttons Streamlit */
    button[data-testid="stBaseButton-secondary"] {{
        background: var(--raised) !important;
        border: 1px solid var(--bd) !important;
        color: var(--tx) !important;
        border-radius: 10px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
    }}
    button[data-testid="stBaseButton-secondary"]:hover {{
        border-color: var(--bl) !important;
        color: var(--bl) !important;
        background: var(--bls) !important;
    }}
    button[data-testid="stBaseButton-secondary"] p,
    button[data-testid="stBaseButton-secondary"] div,
    button[data-testid="stBaseButton-secondary"] span {{
        color: inherit !important;
    }}

    /* File Uploader Clean BI Dropzone Styling */
    div[data-testid="stFileUploader"] {{
        border: 1.5px dashed var(--bd) !important;
        border-radius: 12px !important;
        padding: 16px 20px !important;
        background: var(--raised) !important;
    }}
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] {{
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }}
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"] {{
        background: #FFFFFF !important;
        border: 1px solid var(--bd) !important;
        color: #0F1F3D !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        font-size: 13.5px !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1) !important;
        height: 40px !important;
        padding: 0 18px !important;
    }}
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button:hover,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"]:hover {{
        border-color: var(--bl) !important;
        color: var(--bl) !important;
        background: #F8FAFC !important;
    }}
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button p,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button span,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button div,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"] p,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"] span,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"] div {{
        color: #0F1F3D !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button:hover p,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button:hover span,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] button:hover div,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"]:hover p,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"]:hover span,
    div[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"]:hover div {{
        color: var(--bl) !important;
    }}
    [data-testid="stFileUploaderDropzoneInstructions"],
    [data-testid="stFileUploaderDropzoneInstructions"] div,
    [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] small,
    div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] span,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] small,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] span,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] [data-testid="stMarkdownContainer"] small,
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] [data-testid="stMarkdownContainer"] span {{
        color: var(--mu) !important;
        font-size: 13px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }}
    [data-theme="dark"] [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-theme="dark"] [data-testid="stFileUploaderDropzoneInstructions"] div,
    [data-theme="dark"] div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] span {{
        color: #93A3BF !important;
    }}
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] [data-testid="stMarkdownContainer"] b {{
        color: var(--tx) !important;
        font-size: 14px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }}
    div[data-testid="stFileUploader"] section[data-testid="stFileUploadDropzone"] svg {{
        stroke: var(--bl) !important;
        fill: none !important;
    }}

    /* Equal Height Card Dashboard (Stretch Cards to Match Bottom Edge in stColumn) */
    div[data-testid="stColumn"]:has(.cd),
    div[data-testid="column"]:has(.cd),
    div.stColumn:has(.cd) {{
        display: flex !important;
        flex-direction: column !important;
    }}
    div[data-testid="stColumn"]:has(.cd) > div[data-testid="stVerticalBlock"],
    div[data-testid="column"]:has(.cd) > div[data-testid="stVerticalBlock"],
    div.stColumn:has(.cd) > div[data-testid="stVerticalBlock"] {{
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 100% !important;
        height: 100% !important;
    }}
    div[data-testid="stColumn"]:has(.cd) div.stElementContainer:has(.cd),
    div[data-testid="stColumn"]:has(.cd) div.stMarkdown:has(.cd),
    div[data-testid="stColumn"]:has(.cd) div.stMarkdown:has(.cd) > div,
    div[data-testid="stColumn"]:has(.cd) div[data-testid="stMarkdownContainer"]:has(.cd),
    div[data-testid="stColumn"]:has(.cd) div.cd,
    div[data-testid="column"]:has(.cd) div.stElementContainer:has(.cd),
    div[data-testid="column"]:has(.cd) div.stMarkdown:has(.cd),
    div[data-testid="column"]:has(.cd) div.stMarkdown:has(.cd) > div,
    div[data-testid="column"]:has(.cd) div[data-testid="stMarkdownContainer"]:has(.cd),
    div[data-testid="column"]:has(.cd) div.cd,
    div.stColumn:has(.cd) div.stElementContainer:has(.cd),
    div.stColumn:has(.cd) div.stMarkdown:has(.cd),
    div.stColumn:has(.cd) div.stMarkdown:has(.cd) > div,
    div.stColumn:has(.cd) div[data-testid="stMarkdownContainer"]:has(.cd),
    div.stColumn:has(.cd) div.cd {{
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 auto !important;
        height: 100% !important;
        box-sizing: border-box !important;
        margin-bottom: 0 !important;
    }}
    div[data-testid="stColumn"]:has(.cd) .cd > div[id^="c"],
    div[data-testid="column"]:has(.cd) .cd > div[id^="c"],
    div.stColumn:has(.cd) .cd > div[id^="c"] {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
    }}
    div[data-testid="stColumn"]:has(.cd) .cd > p.nt,
    div[data-testid="stColumn"]:has(.cd) .cd > div[style*="font-size:11.5px"],
    div[data-testid="stColumn"]:has(.cd) .cd > div[style*="display:flex; justify-content:space-between"],
    div[data-testid="column"]:has(.cd) .cd > p.nt,
    div[data-testid="column"]:has(.cd) .cd > div[style*="font-size:11.5px"],
    div[data-testid="column"]:has(.cd) .cd > div[style*="display:flex; justify-content:space-between"],
    div.stColumn:has(.cd) .cd > p.nt,
    div.stColumn:has(.cd) .cd > div[style*="font-size:11.5px"],
    div.stColumn:has(.cd) .cd > div[style*="display:flex; justify-content:space-between"] {{
        margin-top: auto !important;
    }}
    """


def get_reference_css() -> str:
    """Membaca isi reference.css secara verbatim persis tanpa modifikasi atau minifikasi."""
    css_path = Path("crema_ui_spec/reference.css")
    if css_path.exists():
        return css_path.read_text(encoding="utf-8")
    return ""


def get_full_stylesheet(theme: str = "light") -> str:
    """Mengembalikan tag <style> lengkap yang memuat Google Fonts, resets, dan reference.css verbatim."""
    ref_css = get_reference_css()
    resets = get_framework_resets(theme)
    return (
        "<style>\n"
        "@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700&family=Bricolage+Grotesque:wght@500;700&family=Dancing+Script:wght@600&display=swap');\n"
        f"{ref_css}\n"
        f"{resets}\n"
        "</style>"
    )


def inject_css(theme: str = None):
    """Menyuntikkan stylesheet global resmi: Google Fonts, reference.css verbatim, dan layout rules."""
    active_theme = theme or get_current_theme()
    st.markdown(get_full_stylesheet(active_theme), unsafe_allow_html=True)
