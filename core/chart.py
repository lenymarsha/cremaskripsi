# core/chart.py
# Helper konfigurasi Plotly dan fungsi chart Clean BI untuk Crema Coffee.
# Terintegrasi dengan Design Tokens styles.py, modebar hanya muncul saat hover,
# palet warna sinyal (Navy, Blue, Amber 1-fokus, Slate, Teal).
# Menyediakan generator SVG responsif murni (.sv) dengan animasi keyframes (gb, gh, gl, gd, gf, gs)
# yang 100% identik dengan design/reference.html.

import html
import math
from typing import Optional
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from core.format import (
    rp, rp_jt, pct, format_integer, format_decimal, label_bulan, BULAN, HARI
)
try:
    from etl_pipeline.config import MONTH_SHORT_NAMES_ID, DAY_NAMES_ID
except ImportError:
    from config import MONTH_SHORT_NAMES_ID, DAY_NAMES_ID

try:
    from core.styles import get_plotly_layout, PLOT_CONFIG, get_tokens
except ImportError:
    from styles import get_plotly_layout, PLOT_CONFIG, get_tokens


def hex_rgba(h: str, a: float) -> str:
    """Mengonversi warna hex (#1D5FD6) ke format rgba(r, g, b, a)."""
    h = h.lstrip("#")
    if len(h) == 6:
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return f"rgba({r},{g},{b},{a})"
    return f"rgba(11,42,92,{a})"


def terapkan_tema(fig: go.Figure, t: dict = None, tinggi: int = 320) -> go.Figure:
    """Menerapkan konfigurasi visual terpadu Plotly: transparan, Plus Jakarta Sans, grid 1px --border."""
    theme_mode = "dark" if t and (str(t.get("bg", "")).startswith("#08") or str(t.get("bg", "")).startswith("#0A") or str(t.get("bg", "")).startswith("#0B") or t.get("is_dark")) else "light"
    layout_cfg = get_plotly_layout(theme_mode)
    layout_cfg["height"] = tinggi
    fig.update_layout(**layout_cfg)
    return fig


def tick_jt(fig: go.Figure, maks: float, langkah: int = 5_000_000):
    """Mengonfigurasi sumbu Y dalam satuan jutaan bahasa Indonesia (5 jt, 10 jt, 30 jt)."""
    v = list(range(0, int(maks) + langkah, langkah))
    fig.update_yaxes(
        tickvals=v,
        ticktext=[f"{x // 1_000_000} jt" if x else "0" for x in v]
    )


# ==============================================================================
# PURE RESPONSIVE SVG GENERATORS (100% IDENTIK DENGAN REFERENCE.HTML)
# ==============================================================================

def svg_bars(df_monthly: pd.DataFrame, W: int = 900, H: int = 300) -> str:
    """Menghasilkan SVG Bar Omzet Bulanan/Harian + 3-period MA + peak amber bar + interactive hover."""
    if df_monthly.empty:
        return f'<svg class="sv" viewBox="0 0 {W} {H}"><text x="{W/2}" y="{H/2}" text-anchor="middle" fill="var(--mu)">Tidak ada data</text></svg>'
    
    is_daily = "date" in df_monthly.columns
    if is_daily:
        labels = [r["date"].strftime("%d %b") if hasattr(r["date"], "strftime") else str(r["date"]) for _, r in df_monthly.iterrows()]
    elif "month" in df_monthly.columns:
        labels = [f"{MONTH_SHORT_NAMES_ID.get(int(r['month']), str(int(r['month'])))} ’{str(int(r['year']))[2:] if 'year' in r else ''}" for _, r in df_monthly.iterrows()]
    else:
        labels = [f"Periode {i+1}" for i in range(len(df_monthly))]

    revs_raw = df_monthly["revenue"].tolist()
    revs_jt = [float(r) / 1_000_000.0 for r in revs_raw]
    n = len(revs_jt)
    
    rotate_labels = (n > 14)
    l = 52
    t = 28
    b = 52 if rotate_labels else 32
    
    max_rev = max(revs_jt) if revs_jt else 1.0
    if max_rev <= 0:
        max_rev = 1.0
        
    if is_daily or max_rev < 12.0:
        if max_rev <= 1.0:
            mx = max(0.5, math.ceil(max_rev * 1.3 * 10) / 10.0)
        elif max_rev <= 3.0:
            mx = math.ceil(max_rev * 1.25 * 2) / 2.0
        elif max_rev <= 8.0:
            mx = float(math.ceil(max_rev * 1.2))
        else:
            mx = float(math.ceil(max_rev * 1.15 / 5.0) * 5.0)
    else:
        mx = max(35.0, float(math.ceil(max_rev * 1.15 / 5.0) * 5.0))
        
    bw = (W - l - 15) / max(1, n)
    
    def y(val):
        return t + (H - t - b) * (1.0 - (val / mx))
    
    grid_steps = 5
    grid_svg = ''
    for i in range(grid_steps + 1):
        gy = t + (H - t - b) * (1.0 - (i / grid_steps))
        val_at_grid = mx * i / grid_steps
        if mx <= 2.5:
            val_txt = f"{val_at_grid:.1f} jt".replace('.', ',')
        elif mx < 10.0:
            val_txt = f"{val_at_grid:g} jt"
        else:
            val_txt = f"{int(val_at_grid)} jt"
        grid_svg += f'<line x1="{l}" x2="{W-10}" y1="{gy:.1f}" y2="{gy:.1f}" stroke="var(--bd)"/>'
        grid_svg += f'<text x="{l-8}" y="{gy+4:.1f}" text-anchor="end" font-size="11px" fill="var(--mu)">{val_txt}</text>'
        
    # Moving average line (Layer 2 - di belakang bars & tooltips agar tidak memotong teks hover)
    ma_pts = []
    for i in range(n):
        sub = revs_jt[max(0, i - 2): i + 1]
        avg = sum(sub) / len(sub)
        mx_pt = l + i * bw + bw / 2.0
        my_pt = y(avg)
        ma_pts.append(f"{'M' if i == 0 else 'L'}{mx_pt:.1f} {my_pt:.1f}")
    ma_path = "".join(ma_pts)
    ma_svg = f'<path d="{ma_path}" fill="none" stroke="var(--sl)" stroke-width="2" stroke-dasharray="5 4" pointer-events="none"/>'
    
    peak_idx = int(np.argmax(revs_jt))
    peak_val = revs_jt[peak_idx]
    peak_px = l + peak_idx * bw + bw * 0.5
    peak_py = y(peak_val) - 6
    if peak_val < 1.0:
        peak_formatted = f"Rp {int(peak_val * 1000)} rb"
    else:
        peak_formatted = f"Rp {peak_val:,.1f} jt".replace('.', ',')
    peak_svg = f'<text x="{peak_px:.1f}" y="{peak_py:.1f}" text-anchor="middle" style="fill:var(--am);font-weight:700;font-size:12px" pointer-events="none">{peak_formatted}</text>'

    label_step = 2 if n > 22 else 1
    orders_raw = df_monthly["orders"].tolist() if "orders" in df_monthly.columns else [None] * n
    
    bars_svg = ''
    labels_svg = ''
    hits_svg = ''
    tips_svg = ''
    css_rules = []
    
    for i, x in enumerate(revs_jt):
        px = l + i * bw + bw * 0.15
        bar_w = bw * 0.7
        bar_h = max(0.0, H - b - y(x))
        is_peak = (i == peak_idx)
        fill = "var(--am)" if is_peak else "var(--bl)"
        is_partial = (not is_daily and (i == 0 or i == n - 1))
        opac_attr = ' opacity=".45"' if is_partial else ''
        
        # 1. Batang Visual
        bars_svg += f'<rect class="gb bar-b-{i}" style="--d:{i*35}ms" x="{px:.1f}" y="{y(x):.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="3" fill="{fill}"{opac_attr}/>'
        
        # 2. Area Sensor Kursor (Full Column Hit Box agar hover responsif & mulus)
        hit_x = max(l, px - bw * 0.15)
        hit_w = bw
        hits_svg += f'<rect class="bar-hit hit-b-{i}" x="{hit_x:.1f}" y="{t}" width="{hit_w:.1f}" height="{H - t - b}" fill="transparent" pointer-events="all" style="cursor:pointer;"/>'
        
        # 3. Label Sumbu X
        should_draw_label = (i % label_step == 0) or (i == n - 1)
        if should_draw_label:
            if rotate_labels:
                lbl_x = px + bar_w * 0.5
                lbl_y = H - b + 8
                labels_svg += f'<text transform="translate({lbl_x:.1f} {lbl_y:.1f}) rotate(-40)" text-anchor="end" font-size="10.5px" fill="var(--mu)" pointer-events="none">{labels[i]}</text>'
            else:
                labels_svg += f'<text x="{px+bar_w*0.5:.1f}" y="{H-10}" text-anchor="middle" font-size="11.5px" fill="var(--mu)" pointer-events="none">{labels[i]}</text>'

        # 4. Data Hover Interaktif (Disusun di Layer Teratas untuk Mencegah Tumpang Tindih)
        actual_rev = revs_raw[i] if i < len(revs_raw) else x * 1_000_000.0
        orders_val = orders_raw[i] if i < len(orders_raw) and orders_raw[i] is not None and not pd.isna(orders_raw[i]) else None
        aov_val = (actual_rev / orders_val) if orders_val and orders_val > 0 else None
        
        rp_full = rp(actual_rev)
        lbl = labels[i]
        status_suffix = ""
        if is_peak:
            status_suffix = " · Puncak"
        elif is_partial:
            status_suffix = " · Sebagian Bulan"

        badge_hdr = f"{lbl}{status_suffix}"
        orders_str = f"{int(orders_val):,} nota" if orders_val is not None else ""
        aov_str = f"{rp(aov_val)}" if aov_val is not None else ""

        c_w = 224
        c_h = 68 if orders_val is not None else 46
        c_x = max(10, min(W - c_w - 10, px + bar_w / 2.0 - c_w / 2.0))
        c_y = y(x) - c_h - 10
        if c_y < 8:
            c_y = y(x) + 12  # flip ke bawah bila bar terlalu tinggi mendekati batas atas

        tips_svg += (
            f'<g class="chart-tip tip-b-{i}" pointer-events="none">'
            f'<rect class="tip-card" x="{c_x:.1f}" y="{c_y:.1f}" width="{c_w:.1f}" height="{c_h:.1f}" rx="6"/>'
            f'<text class="tip-hdr" x="{c_x + 12:.1f}" y="{c_y + 19:.1f}">{html.escape(badge_hdr)}</text>'
            f'<text class="tip-row" x="{c_x + 12:.1f}" y="{c_y + 38:.1f}">Total Omzet: <tspan class="tip-val-amber">{rp_full}</tspan></text>'
        )
        if orders_val is not None:
            tips_svg += (
                f'<text class="tip-row" x="{c_x + 12:.1f}" y="{c_y + 56:.1f}">Pesanan: <tspan class="tip-val-blue">{orders_str}</tspan> · <tspan>{aov_str}/nota</tspan></text>'
            )
        tips_svg += '</g>'
        
        css_rules.append(
            f'.sv:has(.hit-b-{i}:hover) .tip-b-{i},.sv:has(.bar-b-{i}:hover) .tip-b-{i}{{display:block !important;}}'
            f'.sv:has(.hit-b-{i}:hover) .bar-b-{i}{{filter:brightness(1.22) drop-shadow(0 4px 8px rgba(11,42,92,.28));opacity:1 !important;}}'
        )
        
    style_tag = f'<style>{"".join(css_rules)}</style>'
    
    # Layering DOM SVG: Grid -> Trendline MA -> Visual Bars -> Peak Text -> Labels -> Hit Sensors -> Tooltips (TOPMOST)
    return (
        f'<svg class="sv" viewBox="0 0 {W} {H}">'
        f'{style_tag}'
        f'<g class="grid-layer">{grid_svg}</g>'
        f'<g class="ma-layer">{ma_svg}</g>'
        f'<g class="bars-layer">{bars_svg}</g>'
        f'<g class="peak-layer">{peak_svg}</g>'
        f'<g class="labels-layer">{labels_svg}</g>'
        f'<g class="hits-layer">{hits_svg}</g>'
        f'<g class="tips-layer" pointer-events="none">{tips_svg}</g>'
        f'</svg>'
    )


def svg_line(df: pd.DataFrame, W: int = 600, H: int = 260) -> str:
    """Menghasilkan SVG Tren Rata-rata Belanja (AOV) persis fungsi line() reference.html dengan hover interaktif."""
    if df.empty:
        return f'<svg class="sv" viewBox="0 0 {W} {H}"><text x="{W/2}" y="{H/2}" text-anchor="middle" fill="var(--mu)">Tidak ada data</text></svg>'
    
    if "aov" in df.columns:
        aov_raw = df["aov"].tolist()
    else:
        aov_raw = np.where(df["orders"] > 0, df["revenue"] / df["orders"], 0.0).tolist()
        
    v = [x / 1000.0 for x in aov_raw]
    n = len(v)
    
    rotate_labels = (n > 14)
    l, t = 46, 20
    b = 52 if rotate_labels else 36
    
    max_v = max(v) if v else 50.0
    if max_v <= 0:
        max_v = 50.0
    mx = math.ceil(max_v * 1.2 / 10.0) * 10.0
    mx = max(30.0, mx)
    
    dx = (W - l - 24) / max(1, n - 1) if n > 1 else (W - l - 24)
    
    def y(val):
        return t + (H - t - b) * (1.0 - (val / mx))
    
    if "month" in df.columns:
        labels = [f"{MONTH_SHORT_NAMES_ID[int(r['month'])]} ’{str(int(r['year']))[2:]}" for _, r in df.iterrows()]
    elif "date" in df.columns:
        labels = [r["date"].strftime("%d %b") if hasattr(r["date"], "strftime") else str(r["date"]) for _, r in df.iterrows()]
    elif "x_label" in df.columns:
        labels = df["x_label"].tolist()
    else:
        labels = [str(i) for i in range(n)]
        
    grid_steps = 5
    grid_svg = ''
    for i in range(grid_steps + 1):
        gy = t + (H - t - b) * (1.0 - (i / grid_steps))
        val_txt = f"{int(mx * i / grid_steps)}k"
        grid_svg += f'<line x1="{l}" x2="{W-10}" y1="{gy:.1f}" y2="{gy:.1f}" stroke="var(--bd)"/>'
        grid_svg += f'<text x="{l-8}" y="{gy+4:.1f}" text-anchor="end" font-size="11px" fill="var(--mu)">{val_txt}</text>'
        
    avg_v = sum(v) / len(v) if v else 24.8
    ref_line_svg = f'<line x1="{l}" x2="{W-10}" y1="{y(avg_v):.1f}" y2="{y(avg_v):.1f}" stroke="var(--sl)" stroke-dasharray="5 4" pointer-events="none"/>'
    
    path_d = "".join([f"{'M' if i == 0 else 'L'}{(l+i*dx):.1f} {y(x):.1f}" for i, x in enumerate(v)])
    main_line_svg = f'<path class="gl" pathLength="1" d="{path_d}" fill="none" stroke="var(--bl)" stroke-width="2.5" pointer-events="none"/>'
    
    if n > 22:
        step = 3
    elif n > 14:
        step = 2
    else:
        step = 1
        
    orders_list = df["orders"].tolist() if "orders" in df.columns else [None] * n
    rev_list = df["revenue"].tolist() if "revenue" in df.columns else [None] * n
    
    points_svg = ''
    hits_svg = ''
    labels_svg = ''
    tips_svg = ''
    css_rules = []
    
    for i, x in enumerate(v):
        cx = l + i * dx
        cy = y(x)
        actual_aov = aov_raw[i] if i < len(aov_raw) else x * 1000.0
        lbl = labels[i] if i < len(labels) else f"Periode {i+1}"
        orders_val = orders_list[i] if i < len(orders_list) else None
        rev_val = rev_list[i] if i < len(rev_list) else (actual_aov * orders_val if orders_val and orders_val > 0 else None)
        
        badge_hdr = f"{lbl} · Rata-rata Belanja"
        aov_str = f"{rp(actual_aov)}"
        orders_str = f"{int(orders_val):,} nota" if orders_val is not None else ""
        rev_str = f"{rp(rev_val)}" if rev_val is not None else ""

        c_w = 224
        c_h = 68 if rev_val is not None else 46
        c_x = max(10, min(W - c_w - 10, cx - c_w / 2.0))
        c_y = cy - c_h - 10
        if c_y < 8:
            c_y = cy + 12

        points_svg += f'<circle class="gf dot-p-{i}" style="--d:{700+i*25}ms" cx="{cx:.1f}" cy="{cy:.1f}" r="3.8" fill="var(--bl)"/>'
        hits_svg += f'<circle class="hit-p-{i}" cx="{cx:.1f}" cy="{cy:.1f}" r="18" fill="transparent" pointer-events="all" style="cursor:pointer;"/>'
        
        tips_svg += (
            f'<g class="chart-tip tip-p-{i}" pointer-events="none">'
            f'<rect class="tip-card" x="{c_x:.1f}" y="{c_y:.1f}" width="{c_w:.1f}" height="{c_h:.1f}" rx="6"/>'
            f'<text class="tip-hdr" x="{c_x + 12:.1f}" y="{c_y + 19:.1f}">{html.escape(badge_hdr)}</text>'
            f'<text class="tip-row" x="{c_x + 12:.1f}" y="{c_y + 38:.1f}">Rata-rata/Nota: <tspan class="tip-val-amber">{aov_str}</tspan></text>'
        )
        if rev_val is not None:
            tips_svg += (
                f'<text class="tip-row" x="{c_x + 12:.1f}" y="{c_y + 56:.1f}">Total Omzet: <tspan class="tip-val-blue">{rev_str}</tspan> · <tspan>{orders_str}</tspan></text>'
            )
        tips_svg += '</g>'
        
        css_rules.append(
            f'.sv:has(.hit-p-{i}:hover) .tip-p-{i},.sv:has(.dot-p-{i}:hover) .tip-p-{i}{{display:block !important;}}'
            f'.sv:has(.hit-p-{i}:hover) .dot-p-{i}{{r:6.5 !important;fill:var(--am) !important;filter:drop-shadow(0 2px 6px rgba(217,138,30,.6));}}'
        )
        
        should_draw_label = (i % step == 0) or (i == n - 1)
        if should_draw_label:
            if rotate_labels:
                lbl_y = H - b + 8
                labels_svg += f'<text transform="translate({cx:.1f} {lbl_y:.1f}) rotate(-40)" text-anchor="end" font-size="10.5px" fill="var(--mu)" pointer-events="none">{labels[i]}</text>'
            else:
                labels_svg += f'<text x="{cx:.1f}" y="{H-12}" text-anchor="middle" font-size="11px" fill="var(--mu)" pointer-events="none">{labels[i]}</text>'
        
    last_idx = n - 1
    last_val_rp = int(aov_raw[-1])
    last_val_svg = f'<text x="{(l+last_idx*dx):.1f}" y="{y(v[-1])-10:.1f}" text-anchor="end" style="fill:var(--bl);font-weight:700;font-size:11.5px" pointer-events="none">Rp {last_val_rp:,}</text>'.replace(',', '.')
    
    style_tag = f'<style>{"".join(css_rules)}</style>'
    
    return (
        f'<svg class="sv" viewBox="0 0 {W} {H}">'
        f'{style_tag}'
        f'<g class="grid-layer">{grid_svg}</g>'
        f'<g class="ref-layer">{ref_line_svg}</g>'
        f'<g class="line-layer">{main_line_svg}</g>'
        f'<g class="points-layer">{points_svg}</g>'
        f'<g class="last-val-layer">{last_val_svg}</g>'
        f'<g class="labels-layer">{labels_svg}</g>'
        f'<g class="hits-layer">{hits_svg}</g>'
        f'<g class="tips-layer" pointer-events="none">{tips_svg}</g>'
        f'</svg>'
    )


def svg_donut(wday: float, wend: float) -> str:
    """Menghasilkan SVG Donut Chart Hari Kerja vs Akhir Pekan dengan hover bersih bebas tumpang tindih."""
    tot = wday + wend
    pct_val = (wend / tot * 100.0) if tot > 0 else 67.5
    wday_pct = 100.0 - pct_val
    C = 2 * math.pi * 70.0
    dash_val = C * (pct_val / 100.0)
    pct_txt = f"{pct_val:.1f}%".replace('.', ',')
    wday_pct_txt = f"{wday_pct:.1f}%".replace('.', ',')
    
    return (
        f'<svg class="sv" viewBox="0 0 240 250" style="max-width:260px;margin:auto">'
        f'<g class="donut-node" style="cursor:pointer;">'
        f'<circle cx="120" cy="140" r="70" fill="none" stroke="var(--bl)" stroke-width="26"/>'
        f'<g class="chart-tip" pointer-events="none">'
        f'<rect class="tip-card" x="15" y="8" width="210" height="46" rx="6"/>'
        f'<text class="tip-hdr" x="120" y="25" text-anchor="middle">Hari Kerja (Senin – Jumat)</text>'
        f'<text class="tip-row" x="120" y="42" text-anchor="middle">Omzet: <tspan class="tip-val-blue">{rp(wday)} ({wday_pct_txt})</tspan></text>'
        f'</g>'
        f'</g>'
        f'<g class="donut-node" style="cursor:pointer;">'
        f'<circle class="gd" cx="120" cy="140" r="70" fill="none" stroke="var(--am)" stroke-width="26" stroke-dasharray="{dash_val:.1f} {C:.1f}" transform="rotate(-90 120 140)"/>'
        f'<g class="chart-tip" pointer-events="none">'
        f'<rect class="tip-card" x="15" y="8" width="210" height="46" rx="6"/>'
        f'<text class="tip-hdr" x="120" y="25" text-anchor="middle">Akhir Pekan (Sabtu & Minggu)</text>'
        f'<text class="tip-row" x="120" y="42" text-anchor="middle">Omzet: <tspan class="tip-val-amber">{rp(wend)} ({pct_txt})</tspan></text>'
        f'</g>'
        f'</g>'
        f'<g pointer-events="none">'
        f'<text x="120" y="136" text-anchor="middle" style="fill:var(--tx);font-size:24px;font-weight:700">{pct_txt}</text>'
        f'<text x="120" y="154" text-anchor="middle" style="font-size:12px;fill:var(--mu);">akhir pekan</text>'
        f'</g>'
        f'</svg>'
    )


def svg_heat(pivot_df: pd.DataFrame, W: int = 900, H: int = 300) -> str:
    """Menghasilkan SVG Heatmap 7 Hari x Jam Operasional persis fungsi heat() reference.html dengan hover informatif."""
    days = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
    l = 60
    cw = (W - l - 10) / 16.0
    ch = 34.0
    
    hours = list(range(7, 23))
    
    all_vals = []
    slot_map = {}
    for r_idx, d_name in enumerate(days):
        for c_idx, h in enumerate(hours):
            val = 0
            if d_name in pivot_df.index and h in pivot_df.columns:
                val = int(pivot_df.loc[d_name, h])
            all_vals.append(val)
            slot_map[(r_idx, c_idx)] = val
            
    max_val = max(all_vals) if all_vals and max(all_vals) > 0 else 1.0
    top3_keys = sorted(slot_map.keys(), key=lambda k: slot_map[k], reverse=True)[:3]
    top3_set = set(top3_keys) if any(slot_map[k] > 0 for k in top3_keys) else set()
    
    s = ''
    for r_idx, d_name in enumerate(days):
        ty = r_idx * (ch + 4) + ch / 2.0 + 4
        s += f'<text x="{l-10}" y="{ty:.1f}" text-anchor="end">{d_name}</text>'
        for c_idx, h in enumerate(hours):
            val = slot_map.get((r_idx, c_idx), 0)
            v_norm = 0.08 + (val / max_val) * 0.87 if val > 0 else 0.08
            rx = l + c_idx * cw
            ry = r_idx * (ch + 4)
            rw = cw - 3
            rh = ch
            delay = ((r_idx) + (c_idx)) * 18
            
            is_top1 = (top3_keys and (r_idx, c_idx) == top3_keys[0])
            is_top3 = (r_idx, c_idx) in top3_set and val > 0
            
            if is_top1:
                status_kategori = "Puncak #1"
            elif is_top3:
                status_kategori = "Waktu Puncak"
            elif val >= 150:
                status_kategori = "Jam Ramai"
            elif val >= 50:
                status_kategori = "Kepadatan Normal"
            elif val > 0:
                status_kategori = "Waktu Lengang"
            else:
                status_kategori = "Tutup / Lengang"

            c_w = 195
            c_h = 44
            c_x = max(8, min(W - c_w - 8, rx + rw / 2.0 - c_w / 2.0))
            c_y = ry - c_h - 6
            if c_y < 6:
                c_y = ry + rh + 6

            hdr_txt = f"{d_name}, {h:02d}.00 – {h+1:02d}.00"
            val_txt = f"{val} nota"

            s += (
                f'<g class="heat-node" style="cursor:pointer;">'
                f'<rect class="gf" style="--d:{delay}ms" x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" rx="3" fill="var(--bl)" fill-opacity="{v_norm:.2f}"/>'
            )

            if is_top3:
                bx = rx + rw / 2.0 - 16
                by = ry + 8
                s += f'<rect x="{bx:.1f}" y="{by:.1f}" width="32" height="18" rx="3" fill="var(--am)" pointer-events="none"/>'
                s += f'<text x="{rx + rw / 2.0:.1f}" y="{ry + 21:.1f}" text-anchor="middle" style="fill:#0A101E;font-weight:700" pointer-events="none">{val}</text>'

            s += (
                f'<g class="chart-tip" pointer-events="none">'
                f'<rect class="tip-card" x="{c_x:.1f}" y="{c_y:.1f}" width="{c_w:.1f}" height="{c_h:.1f}" rx="6"/>'
                f'<text class="tip-hdr" x="{c_x + 10:.1f}" y="{c_y + 17:.1f}">{html.escape(hdr_txt)}</text>'
                f'<text class="tip-row" x="{c_x + 10:.1f}" y="{c_y + 33:.1f}">Transaksi: <tspan class="tip-val-amber">{val_txt}</tspan> · <tspan class="tip-val-blue">{status_kategori}</tspan></text>'
                f'</g>'
                f'</g>'
            )
            
    for c_idx in range(1, 16, 2):
        s += f'<text x="{l+c_idx*cw+cw/2.0:.1f}" y="{H-8}" text-anchor="middle">{c_idx+7}</text>'
        
    return f'<svg class="sv" viewBox="0 0 {W} {H}">{s}</svg>'


def svg_hb(df_menu: pd.DataFrame, metric: str = "qty", top_n: int = 10, W: int = 900, avg_val: Optional[float] = None) -> str:
    """Menghasilkan SVG Horizontal Bars Menu Terlaris dengan garis rata-rata pembatas yang proporsional dan hover informatif."""
    if df_menu.empty:
        return f'<svg class="sv" viewBox="0 0 {W} 380"><text x="{W/2}" y="190" text-anchor="middle" fill="var(--mu)">Tidak ada data</text></svg>'
        
    if metric == "revenue":
        col_val = "total_revenue" if "total_revenue" in df_menu.columns else ("revenue" if "revenue" in df_menu.columns else df_menu.columns[0])
    else:
        col_val = "total_quantity" if "total_quantity" in df_menu.columns else ("total_sold" if "total_sold" in df_menu.columns else ("quantity" if "quantity" in df_menu.columns else df_menu.columns[0]))
    df_sorted = df_menu.sort_values(by=col_val, ascending=False).head(top_n).copy()
    
    rh = 38.0
    l = 210.0      # Ruang lega untuk nama menu agar tidak terpotong
    r_pad = 135.0  # Ruang aman di kanan agar angka porsi/rupiah tidak terpotong tepi layar
    pw = W - l - r_pad
    
    vals = df_sorted[col_val].tolist()
    names = df_sorted["product_name_display"].tolist() if "product_name_display" in df_sorted.columns else df_sorted["product_name"].tolist()
    mx = max(vals) * 1.05 if vals and max(vals) > 0 else 1.0
    
    # Hitung rata-rata jika belum diberikan
    if avg_val is None and len(df_menu) > 0:
        avg_val = float(df_menu[col_val].mean())
        
    has_avg = (avg_val is not None and avg_val > 0 and (avg_val / mx) <= 1.0)
    extra_bottom = 30 if has_avg else 10
    top_pad = 52.0
    total_h = int(rh * len(vals) + top_pad + extra_bottom)
    s = ''
    
    for i, (name, val) in enumerate(zip(names, vals)):
        w = max(4.0, pw * (val / mx))
        bar_y = i * rh + top_pad
        txt_y = i * rh + top_pad + 16
        val_str = rp(val) if metric == "revenue" else f"{format_integer(int(val))} porsi"
        metric_label = "Total Omzet" if metric == "revenue" else "Total Penjualan"
        
        is_above_avg = (avg_val is not None and val >= avg_val)
        status_gerak = "Fast Moving (Menu Laris)" if is_above_avg else "Slow Moving (Di Bawah Rata-rata)"
        keterangan_awam = "Menu andalan paling sering dipesan pelanggan" if i < 3 else ("Volume pesanan melampaui rata-rata kedai" if is_above_avg else "Potensial ditingkatkan dengan strategi bundling")
        
        c_w = 210
        c_h = 46
        c_x = max(l + 10, min(W - c_w - 10, l + w / 2.0 - c_w / 2.0))
        c_y = max(2, bar_y - c_h - 4)
            
        hdr_txt = f"#{i+1} {name[:24]}"
        
        # Label nama menu di sebelah kiri
        s += f'<text x="{l-12}" y="{txt_y:.1f}" text-anchor="end" font-size="13px" font-weight="500" fill="var(--tx, #0F172A)" font-family="\'Plus Jakarta Sans\', sans-serif">{name[:28]}</text>'
        
        # Batang grafik horizontal dengan interaksi hover
        bar_color = "var(--bl, #1D5BB9)"
        s += (
            f'<g class="hb-node" style="cursor:pointer;">'
            f'<rect class="gh" style="--d:{i*40}ms" x="{l}" y="{bar_y:.1f}" width="{w:.1f}" height="24" rx="5" fill="{bar_color}"/>'
            f'<g class="chart-tip" pointer-events="none">'
            f'<rect class="tip-card" x="{c_x:.1f}" y="{c_y:.1f}" width="{c_w:.1f}" height="{c_h:.1f}" rx="6"/>'
            f'<text class="tip-hdr" x="{c_x + 10:.1f}" y="{c_y + 17:.1f}">{html.escape(hdr_txt)}</text>'
            f'<text class="tip-row" x="{c_x + 10:.1f}" y="{c_y + 34:.1f}">{metric_label}: <tspan class="tip-val-amber">{val_str}</tspan></text>'
            f'</g>'
            f'</g>'
        )
        
        # Label angka di sebelah kanan batang
        s += f'<text x="{l+w+10:.1f}" y="{txt_y:.1f}" font-size="12.5px" font-weight="600" fill="var(--tx, #0F172A)" font-family="\'Plus Jakarta Sans\', sans-serif">{val_str}</text>'

    # Garis Pembatas Rata-rata Penjualan
    if has_avg:
        x_avg = l + pw * (avg_val / mx)
        avg_label_str = rp(avg_val) if metric == "revenue" else f"{format_integer(int(round(avg_val)))} porsi"
        line_bottom = rh * len(vals) + top_pad + 4
        s += f'<line x1="{x_avg:.1f}" y1="{top_pad - 4:.1f}" x2="{x_avg:.1f}" y2="{line_bottom:.1f}" stroke="var(--amber, #D97706)" stroke-width="1.8" stroke-dasharray="5,4" opacity="0.9"/>'
        s += f'<text x="{x_avg:.1f}" y="{line_bottom + 18:.1f}" text-anchor="middle" font-size="11.5px" font-weight="700" fill="var(--amber, #D97706)" font-family="\'Plus Jakarta Sans\', sans-serif">--- Rata-rata ({avg_label_str})</text>'

    return f'<svg class="sv" viewBox="0 0 {W} {total_h}" style="width:100%;height:auto;overflow:visible;">{s}</svg>'


def svg_scat(df: pd.DataFrame, ambang_pop: float, ambang_margin: float, ringkas: bool = True, W: int = 900, H: int = 360) -> str:
    """Menghasilkan SVG Scatter Matrix Kasavana & Smith persis fungsi scat() reference.html dengan hover informatif."""
    if df.empty:
        return f'<svg class="sv" viewBox="0 0 {W} {H}"><text x="{W/2}" y="{H/2}" text-anchor="middle" fill="var(--mu)">Tidak ada data</text></svg>'
        
    l, t, b = 50.0, 10.0, 40.0
    pw = W - l - 10.0
    ph = H - t - b
    
    f_pop = (lambda v: math.sqrt(v)) if ringkas else (lambda v: v)
    
    max_pop = f_pop(df["pop"].max()) * 1.08 if df["pop"].max() > 0 else 1.0
    max_margin = df["margin"].max() * 1.12 if df["margin"].max() > 0 else 1.0
    
    x_threshold = (f_pop(ambang_pop) / max_pop) if max_pop > 0 else 0.42
    x_threshold = max(0.1, min(0.9, x_threshold))
    
    y_threshold = 1.0 - (ambang_margin / max_margin) if max_margin > 0 else 0.7
    y_threshold = max(0.1, min(0.9, y_threshold))
    
    s = (
        f'<rect x="{l}" y="{t}" width="{pw*x_threshold:.1f}" height="{ph*y_threshold:.1f}" fill="var(--te)" opacity=".1"/>'
        f'<rect x="{l+pw*x_threshold:.1f}" y="{t}" width="{pw*(1-x_threshold):.1f}" height="{ph*y_threshold:.1f}" fill="var(--am)" opacity=".1"/>'
        f'<rect x="{l+pw*x_threshold:.1f}" y="{t+ph*y_threshold:.1f}" width="{pw*(1-x_threshold):.1f}" height="{ph*(1-y_threshold):.1f}" fill="var(--bl)" opacity=".12"/>'
        f'<rect x="{l}" y="{t+ph*y_threshold:.1f}" width="{pw*x_threshold:.1f}" height="{ph*(1-y_threshold):.1f}" fill="var(--sl)" opacity=".12"/>'
    )
    
    top5 = df.nlargest(5, "pop")["menu"].tolist() if "menu" in df.columns else []
    
    kuadran_map = {
        "Stars": "Menu Andalan (Stars)",
        "Plowhorses": "Laris, Untung Tipis (Plowhorses)",
        "Puzzles": "Untung Besar, Kurang Laku (Puzzles)",
        "Dogs": "Perlu Dievaluasi (Dogs)"
    }
    k_ket = {
        "Stars": "Pertahankan kualitas & ketersediaan stok",
        "Plowhorses": "Bisa sesuaikan harga / porsi",
        "Puzzles": "Tingkatkan promosi lewat bundling kasir",
        "Dogs": "Pertimbangkan evaluasi resep atau bahan"
    }
    
    for i, (_, row) in enumerate(df.iterrows()):
        px = l + pw * (f_pop(row["pop"]) / max_pop)
        py = t + ph * (1.0 - (row["margin"] / max_margin))
        q = row.get("kuadran", "Dogs")
        menu_name = row.get("menu", "")
        delay = i * 14
        k_label = kuadran_map.get(q, q)
        k_saran = k_ket.get(q, "Evaluasi penjualan menu secara berkala")
        pop_val = row.get("pop", 0.0)
        margin_val = row.get("margin", 0.0)
        
        tt_scat = (
            f"Nama Menu: {menu_name}\n"
            f"Klasifikasi: {k_label}\n"
            f"Popularitas Menu Mix: {pop_val:.2f}% dari seluruh pesanan\n"
            f"Margin Keuntungan Satuan: {rp(margin_val)} per porsi\n"
            f"Saran: {k_saran}"
        )
        
        c_w = 220
        c_h = 62
        c_x = max(10, min(W - c_w - 10, px - c_w / 2.0))
        c_y = py - c_h - 8
        if c_y < 6:
            c_y = py + 12

        s += f'<g class="scat-node" style="cursor:pointer;pointer-events:all;">'
        s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="16" fill="var(--bl)" fill-opacity="0.001" pointer-events="all"/>'
        if q == "Stars":
            s += f'<path class="gs" style="--d:{delay}ms" d="M{px:.1f} {py-6:.1f}l2 4h4l-3 3 1 4-4-3-4 3 1-4-3-3h4z" fill="var(--am)"/>'
        elif q == "Plowhorses":
            s += f'<rect class="gs" style="--d:{delay}ms" x="{px-4:.1f}" y="{py-4:.1f}" width="8" height="8" fill="var(--bl)"/>'
        elif q == "Puzzles":
            s += f'<path class="gs" style="--d:{delay}ms" d="M{px:.1f} {py-5:.1f}l5 5-5 5-5-5z" fill="var(--te)"/>'
        else:
            s += f'<path class="gs" style="--d:{delay}ms" d="M{px:.1f} {py-4:.1f}l4 8h-8z" fill="var(--sl)"/>'

        s += (
            f'<g class="chart-tip" pointer-events="none">'
            f'<rect class="tip-card" x="{c_x:.1f}" y="{c_y:.1f}" width="{c_w:.1f}" height="{c_h:.1f}" rx="6"/>'
            f'<text class="tip-hdr" x="{c_x + 10:.1f}" y="{c_y + 17:.1f}">{html.escape(menu_name[:24])}</text>'
            f'<text class="tip-row" x="{c_x + 10:.1f}" y="{c_y + 34:.1f}">Kuadran: <tspan class="tip-val-amber">{html.escape(k_label[:24])}</tspan></text>'
            f'<text class="tip-row" x="{c_x + 10:.1f}" y="{c_y + 49:.1f}">Populer: <tspan class="tip-val-blue">{pop_val:.2f}%</tspan> · Margin: <tspan class="tip-val-blue">{rp(margin_val)}</tspan></text>'
            f'</g>'
            f'</g>'
        )
            
        if menu_name in top5:
            s += f'<text x="{px+8:.1f}" y="{py+3:.1f}" style="fill:var(--tx);font-size:11px;font-weight:500;">{menu_name}</text>'
            
    tv = [0, 1, 2, 5, 10, 20]
    for v_val in tv:
        if v_val <= df["pop"].max():
            tx_pos = l + pw * (f_pop(v_val) / max_pop)
            s += f'<text x="{tx_pos:.1f}" y="{H-18}">{v_val}%</text>'
            
    s += f'<text x="{W/2}" y="{H-2}" text-anchor="middle">Popularitas Penjualan (Seberapa Sering Dipesan)</text>'
    
    margin_steps = 6
    for i in range(margin_steps + 1):
        my = t + ph - (ph * i / margin_steps)
        m_val = int(max_margin * i / margin_steps / 1000)
        s += f'<text x="{l-8}" y="{my+4:.1f}" text-anchor="end">{m_val}k</text>'
        
    return f'<svg class="sv" viewBox="0 0 {W} {H}">{s}</svg>'


# ==============================================================================
# LEGACY PLOTLY FUNCTIONS (UNTUK KOMPATIBILITAS SEPENUHNYA)
# ==============================================================================

def sparkline(vals: list, t: dict) -> go.Figure:
    fig = go.Figure()
    return fig


def svg_sparkline(vals: list, width: int = 240, height: int = 38) -> str:
    return ""


def fig_pendapatan(df: pd.DataFrame, t: dict) -> go.Figure:
    x = [label_bulan(b) for b in df["bulan"]]
    puncak = int(df["omzet"].values.argmax()) if not df.empty else 0
    warna = [t["amber"] if i == puncak else t["blue"] for i in range(len(df))]
    opac = [1.0 if p else 0.45 for p in df["penuh"]]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=x,
        y=df["omzet"],
        marker=dict(color=warna, opacity=opac),
        customdata=[rp(v) for v in df["omzet"]],
        hovertemplate="Bulan: %{x}<br>Omzet: %{customdata}<extra></extra>"
    ))

    ma = df["omzet"].rolling(3, min_periods=1).mean()
    fig.add_trace(go.Scatter(
        x=x,
        y=ma,
        mode="lines",
        name="Rata-rata 3 bln",
        line=dict(color=t["slate"], width=2.5, dash="dash"),
        hoverinfo="skip"
    ))

    if not df.empty:
        fig.add_annotation(
            x=x[puncak],
            y=df["omzet"].iloc[puncak],
            yshift=14,
            text=f"<b>{rp_jt(df['omzet'].iloc[puncak])}</b>",
            showarrow=False,
            font=dict(color=t["amber"], size=12.5, family="Plus Jakarta Sans, sans-serif")
        )

    try:
        fig.update_layout(barcornerradius=6, showlegend=False)
    except Exception:
        fig.update_layout(showlegend=False)

    terapkan_tema(fig, t, 330)
    tick_jt(fig, df["omzet"].max() if not df.empty else 35_000_000)
    return fig


def fig_donut(kerja: float, akhir_pekan: float, t: dict) -> go.Figure:
    total = kerja + akhir_pekan
    pct_weekend = (akhir_pekan / total * 100) if total > 0 else 0.0

    fig = go.Figure(go.Pie(
        labels=["Hari kerja", "Akhir pekan"],
        values=[kerja, akhir_pekan],
        hole=0.68,
        sort=False,
        textinfo="none",
        marker=dict(
            colors=[t["blue"], t["amber"]],
            line=dict(color=t["card"], width=3)
        ),
        customdata=[rp_jt(kerja), rp_jt(akhir_pekan)],
        hovertemplate="%{label}<br>Omzet: %{customdata}<extra></extra>"
    ))

    fig.add_annotation(
        text=f"<b style='font-size:22px; color:{t['text']};'>{pct(pct_weekend)}</b><br><span style='font-size:12px; color:{t['muted']};'>akhir pekan</span>",
        showarrow=False,
        font=dict(family="Bricolage Grotesque, sans-serif")
    )

    fig.update_layout(showlegend=False)
    return terapkan_tema(fig, t, 240)


def fig_heatmap(pivot: pd.DataFrame, t: dict) -> go.Figure:
    pivot = pivot.reindex(HARI).fillna(0)
    pivot = pivot.loc[:, pivot.sum() > 0]
    z = pivot.values

    fig = go.Figure(go.Heatmap(
        z=np.sqrt(np.maximum(z, 0)),
        x=[f"{int(c):02d}.00" for c in pivot.columns],
        y=HARI,
        customdata=z,
        xgap=3,
        ygap=3,
        showscale=False,
        hoverongaps=False,
        colorscale=[[0, t["blue_soft"]], [1, t["blue"]]],
        hovertemplate="Hari: %{y}<br>Jam: %{x}<br>Pesanan: %{customdata} transaksi<extra></extra>"
    ))

    if z.size > 0 and np.max(z) > 0:
        top3_indices = np.dstack(np.unravel_index(np.argsort(z.ravel())[-3:], z.shape))[0]
        for r, c in top3_indices:
            val = int(z[r, c])
            if val > 0:
                fig.add_annotation(
                    x=f"{int(pivot.columns[c]):02d}.00",
                    y=HARI[r],
                    text=f"<b>{val}</b>",
                    showarrow=False,
                    font=dict(color="#FFFFFF", size=11, family="Plus Jakarta Sans, sans-serif"),
                    bgcolor=t["amber"],
                    borderpad=4
                )

    fig.update_yaxes(autorange="reversed")
    terapkan_tema(fig, t, 290)
    fig.update_layout(margin=dict(l=60, r=16, t=16, b=24))
    return fig


SIMBOL = {
    "Stars": "star",
    "Plowhorses": "square",
    "Puzzles": "diamond",
    "Dogs": "triangle-up"
}


def fig_matriks(df: pd.DataFrame, t: dict, ambang_pop: float, ambang_margin: float, ringkas: bool = True) -> go.Figure:
    f = (lambda v: np.sqrt(v)) if ringkas else (lambda v: v)
    warna = {
        "Stars": t["amber"],
        "Plowhorses": t["blue"],
        "Puzzles": t["teal"],
        "Dogs": t["slate"]
    }
    nama_id = {
        "Stars": "Andalan",
        "Plowhorses": "Laris, Untung Tipis",
        "Puzzles": "Untung Besar, Kurang Laku",
        "Dogs": "Perlu Dievaluasi"
    }

    fig = go.Figure()
    xm = f(df["pop"].max()) * 1.08 if not df.empty else 1.0
    ym = df["margin"].max() * 1.12 if not df.empty else 1.0
    xa = f(ambang_pop)

    kuadran_boxes = [
        (0, xa, ambang_margin, ym, "Puzzles"),
        (xa, xm, ambang_margin, ym, "Stars"),
        (0, xa, 0, ambang_margin, "Dogs"),
        (xa, xm, 0, ambang_margin, "Plowhorses")
    ]
    for x0, x1, y0, y1, k in kuadran_boxes:
        fig.add_shape(
            type="rect",
            x0=x0, x1=x1, y0=y0, y1=y1,
            layer="below",
            line_width=0,
            fillcolor=hex_rgba(warna[k], 0.09)
        )

    penting = df.nlargest(5, "pop") if not df.empty else pd.DataFrame()

    for k, g in df.groupby("kuadran"):
        lab = g[g["menu"].isin(penting["menu"])] if not penting.empty else pd.DataFrame()
        fig.add_trace(go.Scatter(
            x=f(g["pop"]),
            y=g["margin"],
            mode="markers",
            marker=dict(symbol=SIMBOL.get(k, "circle"), color=warna.get(k, t["blue"]), size=10),
            text=g["menu"],
            hovertemplate="<b>%{text}</b><br>Kategori: " + nama_id.get(k, k) + "<br>Untung: Rp %{y:,.0f}/porsi<extra></extra>"
        ))
        if not lab.empty:
            fig.add_trace(go.Scatter(
                x=f(lab["pop"]),
                y=lab["margin"],
                mode="text",
                text=lab["menu"],
                textposition="top center",
                hoverinfo="skip",
                textfont=dict(size=11, color=t["text"], family="Plus Jakarta Sans, sans-serif")
            ))

    tv = [0, 1, 2, 5, 10, 20, 30]
    fig.update_xaxes(
        tickvals=[f(v) for v in tv if v <= (df["pop"].max() if not df.empty else 30)],
        ticktext=[f"{v}%" for v in tv if v <= (df["pop"].max() if not df.empty else 30)],
        title=dict(text="Popularitas Penjualan (Seberapa Sering Dipesan)", font=dict(size=12, color=t["muted"]))
    )
    fig.update_yaxes(
        title=dict(text="Untung per Porsi (Rp)", font=dict(size=12, color=t["muted"]))
    )

    return terapkan_tema(fig, t, 420)


def tabel_html(df: pd.DataFrame, angka: tuple = ()) -> str:
    """Merender tabel HTML custom bersih dengan header sticky, baris 44px, dan format tabular numbers."""
    if df.empty:
        return "<div style='padding:20px; text-align:center; color:var(--mu);'>Tidak ada data untuk ditampilkan.</div>"

    th = "".join(
        f"<th class='{'r' if c in angka else ''}'>{html.escape(str(c))}</th>"
        for c in df.columns
    )
    tr = "".join(
        "<tr>" + "".join(
            f"<td class='{'r num' if c in angka else ''}' title='{html.escape(str(v))}'>"
            f"{html.escape(str(v) if v is not None and str(v) != 'nan' else '-')}</td>"
            for c, v in row.items()
        ) + "</tr>"
        for _, row in df.iterrows()
    )
    return (
        f"<div class='tw'>"
        f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"
        f"</div>"
    )
