"""
pages/6_forecast_insight.py
=============================
Halaman "Forecast & Insight" (Decision Center) -- rangkuman insight otomatis
dari semua halaman lain (revenue trend, peak hour/day, menu trending & slow
moving, product combination), plus ringkasan performa singkat.

CATATAN: halaman ini HANYA berisi bagian "Insight" (rangkuman pola dari data
historis). Bukan "Forecast" dalam arti prediksi statistik/ML ke depan -- itu
scope terpisah yang belum dibangun, karena butuh diskusi metode tersendiri.
"""

import streamlit as st

from utils.queries import (
    get_data_date_range, get_overview_kpis, get_peak_hour, get_weekday_weekend_split,
    get_revenue_by_day_name, get_menu_performance, get_product_combinations,
)
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header("Forecast & Insight", subtitle="What should we do next? (Decision Center)")

min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)


def fmt_rp(v):
    return f"Rp {v:,.0f}"


def fmt_jt(v):
    return f"Rp {v / 1_000_000:,.1f} Jt"


def insight_card(icon, color_bg, color_text, title, text):
    st.markdown(
        f'''
        <div style="background:{color_bg}; border-radius:12px; padding:14px 16px; margin-bottom:12px;
                    display:flex; gap:12px; align-items:flex-start;">
            <div style="font-size:1.3rem; line-height:1;">{icon}</div>
            <div>
                <div style="font-weight:700; color:{color_text}; font-size:0.92rem; margin-bottom:2px;">{title}</div>
                <div style="color:#4B4A63; font-size:0.85rem; line-height:1.4;">{text}</div>
            </div>
        </div>
        ''',
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------------
# KUMPULKAN DATA DARI SEMUA SUMBER (query yang sama dipakai halaman lain)
# ----------------------------------------------------------------------------------
kpis, daily, _ = get_overview_kpis(filters)
peak_hour_df = get_peak_hour(filters)
ww = get_weekday_weekend_split(filters)
by_day = get_revenue_by_day_name(filters)
menu = get_menu_performance(filters)
combos, total_orders_multi = get_product_combinations(filters, top_n=1)

insights = []

# 1. Revenue trend
rev_growth = kpis["revenue"]["growth_pct"]
if rev_growth is not None:
    if rev_growth >= 0:
        insights.append(("📈", "#DCFCE7", "#166534", "Revenue Naik",
                          f"Revenue naik <b>{rev_growth:.1f}%</b> dibanding periode sebelumnya. Pertahankan momentum ini."))
    else:
        insights.append(("📉", "#FEE2E2", "#991B1B", "Revenue Turun",
                          f"Revenue turun <b>{abs(rev_growth):.1f}%</b> dibanding periode sebelumnya. Perlu ditelusuri penyebabnya."))

# 2. Peak hour
if len(peak_hour_df) and peak_hour_df["revenue"].sum() > 0:
    peak_row = peak_hour_df.loc[peak_hour_df["revenue"].idxmax()]
    avg_orders_peak = peak_row["orders"]
    insights.append(("⏰", "#E0E7FF", "#3730A3", "Peak Hour",
                      f"Jam tersibuk pukul <b>{int(peak_row['hour']):02d}:00–{int(peak_row['hour'])+1:02d}:00</b>, "
                      f"dengan {int(avg_orders_peak)} transaksi terkumpul di jam ini sepanjang periode."))

# 3. Peak day
if len(by_day) and by_day["revenue"].sum() > 0:
    peak_day_row = by_day.loc[by_day["revenue"].idxmax()]
    insights.append(("📅", "#E0E7FF", "#3730A3", "Hari Tersibuk",
                      f"<b>{peak_day_row['day_name_id']}</b> adalah hari dengan revenue tertinggi "
                      f"({fmt_jt(peak_day_row['revenue'])})."))

# 4. Trending menu (growth tertinggi, min kontribusi 1% biar gak kebawa item receh)
if len(menu):
    trending_pool = menu[(menu["growth_pct"].notna()) & (menu["contribution_pct"] >= 1)]
    if len(trending_pool):
        top_trend = trending_pool.loc[trending_pool["growth_pct"].idxmax()]
        if top_trend["growth_pct"] > 0:
            insights.append(("🔥", "#DCFCE7", "#166534", f"{top_trend['product_name']} Trending",
                              f"Penjualan naik <b>{top_trend['growth_pct']:.0f}%</b> dibanding periode sebelumnya."))

# 5. Slow moving
if len(menu):
    slow_row = menu.loc[menu["qty"].idxmin()]
    insights.append(("🐌", "#FEF3C7", "#78350F", f"Slow Moving: {slow_row['product_name']}",
                      f"Hanya terjual <b>{int(slow_row['qty'])} porsi</b> sepanjang periode ini. "
                      f"Pertimbangkan bundling atau evaluasi menu."))

# 6. Product combination / bundling opportunity
if len(combos):
    top_combo = combos.iloc[0]
    insights.append(("🔗", "#F3E8FF", "#6D28D9", "Peluang Bundling",
                      f"<b>{top_combo['support_pct']:.0f}%</b> transaksi membeli "
                      f"<b>{top_combo['item_a']}</b> bersama <b>{top_combo['item_b']}</b>. "
                      f"Pertimbangkan dijadikan paket bundling."))

# 7. Weekday vs weekend opportunity
if len(ww):
    ww_idx = ww.set_index("is_weekend")
    weekend_rev = float(ww_idx.loc[True, "revenue"]) if True in ww_idx.index else 0
    weekday_rev = float(ww_idx.loc[False, "revenue"]) if False in ww_idx.index else 0
    if weekend_rev > 0 and weekday_rev > 0 and weekend_rev / weekday_rev >= 1.5:
        insights.append(("💡", "#DBEAFE", "#1E40AF", "Peluang Weekday",
                          f"Revenue weekend {weekend_rev/weekday_rev:.1f}x lebih tinggi dari weekday. "
                          f"Pertimbangkan promo khusus weekday untuk menyeimbangkan kunjungan."))


# ----------------------------------------------------------------------------------
# TAMPILKAN
# ----------------------------------------------------------------------------------
col_insight, col_summary = st.columns([2, 1])

with col_insight:
    st.markdown("#### 💡 Smart Insight")
    if not insights:
        st.info("Belum cukup data untuk membuat insight pada periode/filter ini.")
    for icon, bg, text_color, title, text in insights:
        insight_card(icon, bg, text_color, title, text)

with col_summary:
    st.markdown("#### 📋 Ringkasan Performa")
    with st.container(border=True):
        st.markdown(f"**Total Revenue**  \n{fmt_jt(kpis['revenue']['value'])}")
        st.markdown(f"**Total Orders**  \n{kpis['orders']['value']:,}")
        st.markdown(f"**Total Items Sold**  \n{kpis['items_sold']['value']:,}")
        st.markdown(f"**Average Order Value**  \n{fmt_rp(kpis['aov']['value'])}")
        st.markdown(f"**Basket Size**  \n{kpis['basket_size']['value']:.2f} Item")

    st.caption(
        "Semua insight di atas dihitung otomatis dari data periode & filter yang "
        "sedang aktif di sidebar -- coba ganti filter untuk melihat insight berubah."
    )

st.divider()

# ----------------------------------------------------------------------------------
# SISTEM REKOMENDASI BERBASIS PRIORITAS
# ----------------------------------------------------------------------------------
st.markdown("#### 🎯 Smart Recommendation (Prioritas)")

recommendations = []  # (priority, rekomendasi, expected_impact)

if rev_growth is not None and rev_growth < 0:
    recommendations.append((
        "HIGH",
        "Telusuri penyebab penurunan revenue (cek per kategori & per hari untuk cari akar masalahnya).",
        "Mencegah penurunan lanjutan pada periode berikutnya.",
    ))

if len(menu):
    slow_row = menu.loc[menu["qty"].idxmin()]
    priority = "HIGH" if slow_row["qty"] <= 2 else "MEDIUM"
    recommendations.append((
        priority,
        f"Buat promo terbatas atau bundling untuk {slow_row['product_name']} (slow moving, hanya {int(slow_row['qty'])} porsi terjual).",
        "Menghabiskan stok & mengurangi risiko menu mati.",
    ))

if len(combos):
    top_combo = combos.iloc[0]
    recommendations.append((
        "MEDIUM",
        f"Jadikan {top_combo['item_a']} + {top_combo['item_b']} sebagai paket bundling resmi di kasir.",
        f"Berpotensi menaikkan basket size ({top_combo['support_pct']:.0f}% transaksi sudah membeli keduanya).",
    ))

if len(ww):
    ww_idx = ww.set_index("is_weekend")
    weekend_rev = float(ww_idx.loc[True, "revenue"]) if True in ww_idx.index else 0
    weekday_rev = float(ww_idx.loc[False, "revenue"]) if False in ww_idx.index else 0
    if weekend_rev > 0 and weekday_rev > 0 and weekend_rev / weekday_rev >= 1.5:
        recommendations.append((
            "MEDIUM",
            "Adakan promo khusus weekday (mis. diskon jam tertentu) untuk menyeimbangkan kunjungan.",
            "Meningkatkan utilisasi outlet di hari yang biasanya sepi.",
        ))

if len(peak_hour_df) and (peak_hour_df["revenue"] > 0).any():
    nonzero = peak_hour_df[peak_hour_df["revenue"] > 0]
    low_row = nonzero.loc[nonzero["revenue"].idxmin()]
    recommendations.append((
        "LOW",
        f"Pertimbangkan Happy Hour / promo di jam {int(low_row['hour']):02d}:00 (jam paling sepi transaksi).",
        "Meratakan kunjungan sepanjang hari, memanfaatkan kapasitas yang menganggur.",
    ))

    peak_row = peak_hour_df.loc[peak_hour_df["revenue"].idxmax()]
    recommendations.append((
        "LOW",
        f"Pastikan staf & stok bahan baku siap penuh menjelang pukul {int(peak_row['hour']):02d}:00 (jam tersibuk).",
        "Menjaga kecepatan layanan & mencegah kehabisan stok di jam ramai.",
    ))

priority_rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
priority_color = {"HIGH": "#dc2626", "MEDIUM": "#D9A15B", "LOW": "#3730A3"}
recommendations.sort(key=lambda r: priority_rank[r[0]])

if not recommendations:
    st.info("Belum cukup data untuk membuat rekomendasi pada periode/filter ini.")
else:
    for priority, rekomendasi, impact in recommendations:
        c1, c2, c3 = st.columns([0.7, 3, 2])
        c1.markdown(
            f"<span style='background:{priority_color[priority]};color:white;padding:3px 10px;"
            f"border-radius:6px;font-size:0.75rem;font-weight:700'>{priority}</span>",
            unsafe_allow_html=True,
        )
        c2.markdown(rekomendasi)
        c3.markdown(f"<span style='color:#6B6A85;font-size:0.85rem'>{impact}</span>", unsafe_allow_html=True)
    st.caption("Prioritas HIGH = perlu ditindaklanjuti segera · MEDIUM = penting tapi tidak mendesak · LOW = peluang tambahan.")