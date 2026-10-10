"""
pages/market_basket_analysis.py
===============================
Halaman "Market Basket Analysis / Product Combination":
Pola kombinasi pembelian antar item dalam satu transaksi menggunakan algoritma Apriori
dan Association Rule Mining berdasarkan:
- Support (A -> B) (Rumus 12)
- Confidence (A -> B) (Rumus 13)
- Lift (A -> B) (Rumus 14)
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from utils.queries import (
    get_data_date_range,
    get_association_rules
)
from utils.filters import render_filters
from utils.ui import load_css, render_header

load_css()
render_header("Market Basket Analysis", subtitle="Pola Kombinasi Pembelian & Rekomendasi Paket Bundling")

# --------------------------------------------------------------------------------------
# 1. FILTER SIDEBAR
# --------------------------------------------------------------------------------------
min_date, max_date = get_data_date_range()
filters = render_filters(min_date, max_date)

st.info(
    "ℹ️ **Catatan Kebijakan Analisis:** Association Rule dihitung secara otomatis "
    "pada transaksi penjualan menu riil (`is_manual_entry = false`) untuk mengidentifikasi "
    "pola produk yang sering dibeli bersamaan dalam satu struk (`id_transaksi`).",
    icon="ℹ️"
)

# --------------------------------------------------------------------------------------
# 2. LANDASAN TEORI & RUMUS AKADEMIS (BAB 2 & 3 SKRIPSI)
# --------------------------------------------------------------------------------------
with st.expander("📐 Lihat Landasan Teori & Rumus Association Rule (Rumus 12, 13, 14)", expanded=False):
    col_t1, col_t2, col_t3 = st.columns(3)
    with col_t1:
        st.markdown("**1. Support (A → B)** (Rumus 12)")
        st.latex(r"\text{Support}(A \to B) = \frac{\text{Jumlah Transaksi (A dan B)}}{\text{Total Transaksi}}")
        st.caption("Menunjukkan seberapa sering kombinasi produk A dan B muncul dari seluruh transaksi.")
    with col_t2:
        st.markdown("**2. Confidence (A → B)** (Rumus 13)")
        st.latex(r"\text{Confidence}(A \to B) = \frac{\text{Jumlah Transaksi (A dan B)}}{\text{Jumlah Transaksi Mengandung A}}")
        st.caption("Menunjukkan seberapa besar kemungkinan barang B dibeli jika barang A dibeli.")
    with col_t3:
        st.markdown("**3. Lift Ratio (A → B)** (Rumus 14)")
        st.latex(r"\text{Lift}(A \to B) = \frac{\text{Confidence}(A \to B)}{\text{Support}(B)}")
        st.caption("Menunjukkan kekuatan asosiasi dibanding peluang acak.")

    st.markdown("---")
    st.markdown("**📌 Panduan Interpretasi Nilai Lift Ratio:**")
    st.markdown(
        "- 🟢 **Lift > 1.0 (Hubungan Positif):** Menunjukkan bahwa barang A dan B cenderung dibeli bersamaan "
        "lebih sering daripada kejadian acak. Semakin tinggi nilai Lift, semakin kuat keterikatannya (Sangat potensial untuk *bundling*).\n"
        "- ⚪ **Lift = 1.0 (Independen/Netral):** Pembelian barang A tidak mempengaruhi pembelian barang B.\n"
        "- 🔴 **Lift < 1.0 (Hubungan Negatif):** Kemunculan barang A justru mengurangi kemungkinan dibelinya barang B."
    )

# --------------------------------------------------------------------------------------
# 3. KONFIGURASI PARAMETER ALGORITMA APRIORI (OTOMATIS / ZERO-CONFIGURATION)
# --------------------------------------------------------------------------------------
st.markdown("#### ⚙️ Konfigurasi Otomatis Algoritma Apriori")

# Nilai ambang batas optimal yang telah dikalibrasi secara empiris untuk Crema Coffee:
MIN_SUPPORT_PCT = 0.10     # 0.10% frekuensi transaksi
MIN_CONFIDENCE_PCT = 5.0   # 5.0% kepastian implikasi
MIN_LIFT_VAL = 1.0         # Wajib korelasi positif (Lift >= 1.0)
MIN_PAIRS = 2              # Minimal 2 transaksi bersama (filter noise/fluke)

with st.container(border=True):
    col_p1, col_p2, col_p3, col_p4 = st.columns(4)
    col_p1.metric("Min. Support", f"{MIN_SUPPORT_PCT:.2f}%", help="Ambang batas frekuensi kemunculan kombinasi")
    col_p2.metric("Min. Confidence", f"{MIN_CONFIDENCE_PCT:.1f}%", help="Ambang batas kepastian aturan A -> B")
    col_p3.metric("Min. Lift Ratio", f"≥ {MIN_LIFT_VAL:.1f}x", help="Filter korelasi positif sejati (Brin et al., 1997)")
    col_p4.metric("Min. Transaksi Bersama", f"{MIN_PAIRS} Order", help="Jumlah minimum transaksi yang memuat pasangan produk")
    st.caption("ℹ️ *Parameter telah dikalibrasi secara otomatis berdasarkan karakteristik data transaksi Crema Coffee Gandaria agar pengguna langsung mendapatkan rekomendasi terbaik tanpa perlu pengaturan teknis manual.*")

# Ambil data aturan asosiasi menggunakan parameter otomatis
rules_df, total_transactions, multi_item_transactions = get_association_rules(
    filters,
    min_support_pct=MIN_SUPPORT_PCT,
    min_confidence_pct=MIN_CONFIDENCE_PCT,
    min_lift=MIN_LIFT_VAL,
    min_pair_count=MIN_PAIRS
)

if total_transactions == 0 or len(rules_df) == 0:
    st.warning("⚠️ Tidak ditemukan aturan asosiasi yang memenuhi ambang batas parameter di atas pada periode/filter ini. Coba turunkan nilai Min Support atau Min Confidence.")
    st.stop()

# --------------------------------------------------------------------------------------
# 4. KARTU RINGKASAN KPI MARKET BASKET
# --------------------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5)

max_lift = rules_df["lift"].max() if len(rules_df) > 0 else 0
max_conf = rules_df["confidence_pct"].max() if len(rules_df) > 0 else 0
top_rule = rules_df.iloc[0] if len(rules_df) > 0 else None

c1.metric("🧾 Total Transaksi", f"{total_transactions:,}", help="Total transaksi non-manual dalam periode filter")
c2.metric("🛍️ Transaksi Multi-Item", f"{multi_item_transactions:,}", f"{multi_item_transactions/total_transactions*100:.1f}% Total Order", help="Transaksi dengan >= 2 jenis produk")
c3.metric("🔗 Aturan Terbentuk", f"{len(rules_df):,} Aturan", help="Jumlah aturan asosiasi yang lolos threshold")
c4.metric("🚀 Lift Tertinggi", f"{max_lift:.2f}x", help="Nilai lift tertinggi yang ditemukan")
c5.metric("💡 Confidence Tertinggi", f"{max_conf:.1f}%", help="Tingkat kepastian tertinggi")

st.divider()

# --------------------------------------------------------------------------------------
# 5. VISUALISASI ATURAN ASOSIASI (SCATTER PLOT & TOP RULES)
# --------------------------------------------------------------------------------------
col_scat, col_top = st.columns([1.5, 1.2])

with col_scat:
    st.markdown("##### 📈 Sebaran Aturan Asosiasi (Support vs Confidence vs Lift)")
    
    fig_scat = go.Figure()
    fig_scat.add_trace(go.Scatter(
        x=rules_df["support_pct"],
        y=rules_df["confidence_pct"],
        mode="markers",
        marker=dict(
            size=rules_df["lift"].apply(lambda v: min(max(v * 4, 8), 24)),
            color=rules_df["lift"],
            colorscale="Viridis",
            showscale=True,
            colorbar=dict(title="Lift Ratio"),
            opacity=0.85,
            line=dict(width=1, color="white")
        ),
        text=[f"{r['antecedent']} → {r['consequent']}" for _, r in rules_df.iterrows()],
        hovertemplate="<b>Aturan:</b> %{text}<br><b>Support:</b> %{x:.2f}%<br><b>Confidence:</b> %{y:.2f}%<br><b>Lift:</b> %{marker.color:.2f}<extra></extra>"
    ))
    
    fig_scat.update_layout(
        height=380,
        margin=dict(l=10, r=10, t=10, b=10),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Support (%) → Frekuensi Kemunculan", gridcolor="rgba(33,29,94,0.08)"),
        yaxis=dict(title="Confidence (%) → Kepastian Hubungan", gridcolor="rgba(33,29,94,0.08)"),
    )
    st.plotly_chart(fig_scat, use_container_width=True, config={"displayModeBar": False})
    st.caption("Ukuran dan warna titik menunjukkan besarnya nilai **Lift Ratio** (Kekuatan Asosiasi).")

with col_top:
    st.markdown("##### 🏆 Top 8 Kombinasi Terkuat (Berdasarkan Nilai Lift)")
    
    top8 = rules_df.head(8).sort_values("lift", ascending=True)
    rule_labels = [f"{r['antecedent']} → {r['consequent']}" for _, r in top8.iterrows()]
    
    fig_bar = go.Figure(go.Bar(
        y=rule_labels,
        x=top8["lift"],
        orientation="h",
        marker=dict(
            color=top8["lift"],
            colorscale=[[0, "#D9A15B"], [1, "#16a34a"]]
        ),
        text=[f"Lift: {v:.2f}x" for v in top8["lift"]],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Lift: %{x:.2f}x<extra></extra>"
    ))
    
    fig_bar.update_layout(
        height=380,
        margin=dict(l=10, r=60, t=10, b=10),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Nilai Lift Ratio", gridcolor="rgba(33,29,94,0.08)"),
        yaxis=dict(title=None, tickfont=dict(size=9)),
    )
    st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

st.divider()

# --------------------------------------------------------------------------------------
# 6. TABEL ATURAN ASOSIASI LENGKAP & REKOMENDASI MANAJERIAL
# --------------------------------------------------------------------------------------
st.markdown("#### 📋 Matriks Aturan Asosiasi & Rekomendasi Bundling")

tab_strong, tab_med, tab_all = st.tabs([
    "🟢 Hubungan Kuat (Lift ≥ 1.5x) - Prioritas Bundling",
    "🟡 Hubungan Menengah (1.0 ≤ Lift < 1.5x) - Cross-Selling",
    "📑 Semua Aturan Asosiasi Terbentuk"
])


def format_rules_table(df_subset):
    if len(df_subset) == 0:
        st.info("Tidak ada aturan asosiasi pada kelompok ini.")
        return
    
    table_view = df_subset.copy()
    table_view["Aturan Asosiasi"] = table_view["antecedent"] + "  ➔  " + table_view["consequent"]
    table_view["Transaksi Bersama"] = table_view["count_ab"].apply(lambda v: f"{v:,} order")
    table_view["Support (%)"] = table_view["support_pct"].apply(lambda v: f"{v:.2f}%")
    table_view["Confidence (%)"] = table_view["confidence_pct"].apply(lambda v: f"{v:.2f}%")
    table_view["Lift Ratio"] = table_view["lift"].apply(lambda v: f"{v:.2f}x")
    
    def get_action(row):
        if row["lift"] >= 2.0:
            return "🎯 Wajib dibuat Paket Bundling Hemat & ditempatkan berdampingan."
        elif row["lift"] >= 1.5:
            return "💡 Sangat direkomendasikan untuk Paket Kombo Kasir."
        elif row["lift"] > 1.0:
            return "🗣️ Cross-selling: Tawarkan Consequent saat pelanggan memesan Antecedent."
        else:
            return "– Hubungan netral/acak."
            
    table_view["Rekomendasi Strategis"] = table_view.apply(get_action, axis=1)
    
    cols = ["Aturan Asosiasi", "Transaksi Bersama", "Support (%)", "Confidence (%)", "Lift Ratio", "Rekomendasi Strategis"]
    st.dataframe(table_view[cols], hide_index=True, use_container_width=True, height=280)


with tab_strong:
    strong_df = rules_df[rules_df["lift"] >= 1.5]
    st.caption(f"Ditemukan **{len(strong_df)} aturan** dengan asosiasi kuat. Produk-produk ini memiliki kecenderungan tinggi untuk dibeli bersama.")
    format_rules_table(strong_df)

with tab_med:
    med_df = rules_df[(rules_df["lift"] >= 1.0) & (rules_df["lift"] < 1.5)]
    st.caption(f"Ditemukan **{len(med_df)} aturan** dengan asosiasi moderat. Cocok untuk skrip rekomendasi barista di kasir.")
    format_rules_table(med_df)

with tab_all:
    st.caption(f"Menampilkan seluruh **{len(rules_df)} aturan** yang lolos filter parameter.")
    format_rules_table(rules_df)

st.divider()

# --------------------------------------------------------------------------------------
# 7. REKOMENDASI PAKET BUNDLING OPERASIONAL (DECISION SUPPORT)
# --------------------------------------------------------------------------------------
st.markdown("#### 💡 Keputusan Strategis Berdasarkan Hasil Market Basket Analysis")

rec_c1, rec_c2, rec_c3 = st.columns(3)

with rec_c1:
    with st.container(border=True):
        st.markdown("##### 🍔 1. Paket Bundling Kasir (Menu Hemat)")
        st.caption(
            "Gabungkan produk dengan nilai Lift tinggi ke dalam satu paket harga khusus "
            "(misal: *Coffee + Pastry Combo* atau *Sport Recovery Package*). Hal ini terbukti efektif "
            "meningkatkan **Average Order Value (AOV)** dan **Basket Size** outlet."
        )

with rec_c2:
    with st.container(border=True):
        st.markdown("##### 📍 2. Tata Letak Display (Menu Placement)")
        st.caption(
            "Posisikan produk Consequent (yang sering menyertai) pada area pandang strategis di kasir "
            "atau meja display etalase dekat area pengambilan pesanan minuman untuk menstimulasi *impulse buying*."
        )

with rec_c3:
    with st.container(border=True):
        st.markdown("##### 🗣️ 3. Skrip Upselling Barista Kasir")
        st.caption(
            "Latih staf kasir/barista agar secara proaktif menawarkan Consequent saat pelanggan memesan Antecedent "
            "(contoh: *'Mau sekalian Roti Aneka Rasa untuk menemani Ice Kopsuren-nya kak?'*)."
        )
