# filters.py
# Komponen Filter Dock 1 Kartu Terpadu (Sticky Top Dock) untuk Sales Intelligence Crema Coffee.
# Terintegrasi dengan SPEC.md: Pills (Semua, 30H, 7H, Bulan Ini, Bulan Lalu) di baris atas,
# dilanjutkan Filter Dock (Periode | Kategori | Pembayaran | Input Manual) dengan popover rapi.

import calendar
import datetime as dt
import re
from typing import Dict, Any, List, Tuple
import streamlit as st

from database import get_date_bounds, get_filter_options
from metrics import format_date_id, format_integer, format_rupiah_compact


def init_filter_state():
    """Menginisialisasi nilai default filter global di st.session_state jika belum ada."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    if "filter_preset" not in st.session_state:
        st.session_state["filter_preset"] = "Semua"

    if "filter_start_date" not in st.session_state:
        st.session_state["filter_start_date"] = min_date

    if "filter_end_date" not in st.session_state:
        st.session_state["filter_end_date"] = max_date

    if "filter_categories" not in st.session_state or not st.session_state["filter_categories"]:
        st.session_state["filter_categories"] = list(categories)

    if "filter_payment_methods" not in st.session_state or not st.session_state["filter_payment_methods"]:
        st.session_state["filter_payment_methods"] = list(payment_methods)

    if "filter_include_manual" not in st.session_state:
        st.session_state["filter_include_manual"] = True


def reset_filters_to_default():
    """Mengembalikan seluruh filter ke kondisi bawaan awal (Seluruh Data)."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    st.session_state["filter_preset"] = "Semua"
    st.session_state["filter_start_date"] = min_date
    st.session_state["filter_end_date"] = max_date
    st.session_state["filter_categories"] = list(categories)
    st.session_state["filter_payment_methods"] = list(payment_methods)
    st.session_state["filter_include_manual"] = True

    # Bersihkan state sementara
    for k in list(st.session_state.keys()):
        if any(k.startswith(p) for p in [
            "w_mode_", "w_preset_", "w_date_", "w_cats_", "w_pays_",
            "w_manual_", "d_kat_", "d_pay_", "f_cari_kat"
        ]):
            del st.session_state[k]


def segmen_label(teks: str, aktif: bool):
    """Menampilkan label segmen uppercase 12px (Plus Jakarta Sans 500) sesuai SPEC.md."""
    st.markdown(f"<label style='display:block; font-size:12px; font-weight:500; color:var(--mu); margin-bottom:4px;'>{teks}</label>", unsafe_allow_html=True)


def ringkas_pilihan(terpilih: list, semua: list) -> str:
    """Membuat label ringkas pilihan untuk tombol popover (misal: 'Semua (10)' atau 'Coffee +2')."""
    if set(terpilih) == set(semua) or len(terpilih) == len(semua):
        return f"Semua ({len(semua)}) ▾"
    if len(terpilih) == 0:
        return "Kosong ▾"
    if len(terpilih) == 1:
        nama = terpilih[0]
        if len(nama) > 14:
            nama = nama[:12] + "…"
        return f"{nama} ▾"
    
    pertama = terpilih[0]
    if len(pertama) > 10:
        pertama = pertama[:8] + "…"
    return f"{pertama} +{len(terpilih)-1} ▾"


def render_filter_bar(page_name: str) -> Dict[str, Any]:
    """Menampilkan Filter Dock terpadu persis SPEC.md (Pills di atas, Dock di bawah)."""
    init_filter_state()
    min_date, max_date = get_date_bounds()
    all_categories, all_payments = get_filter_options()

    if page_name.lower() in ["overview", "ringkasan"]:
        page_slug = "overview"
    else:
        page_slug = re.sub(r'[^a-zA-Z0-9_]', '_', page_name.lower())

    cur_start = st.session_state["filter_start_date"]
    cur_end = st.session_state["filter_end_date"]
    cur_preset = st.session_state.get("filter_preset", "Semua")

    cur_cats = [c for c in st.session_state["filter_categories"] if c in all_categories]
    if not cur_cats:
        cur_cats = list(all_categories)
        st.session_state["filter_categories"] = cur_cats

    cur_pays = [p for p in st.session_state["filter_payment_methods"] if p in all_payments]
    if not cur_pays:
        cur_pays = list(all_payments)
        st.session_state["filter_payment_methods"] = cur_pays

    categories_is_all = (set(cur_cats) == set(all_categories))
    payments_is_all = (set(cur_pays) == set(all_payments))
    period_is_default = (cur_start == min_date and cur_end == max_date and cur_preset == "Semua")
    manual_is_default = st.session_state.get("filter_include_manual", True)

    is_filtered = (not period_is_default) or (not categories_is_all) or (not payments_is_all) or (not manual_is_default)
    is_overview = page_name.lower() in ["overview", "ringkasan"]

    # Format label periode ringkas sesuai SPEC.md
    if cur_start == min_date and cur_end == max_date:
        period_btn_label = f"Semua ({format_date_id(min_date)} – {format_date_id(max_date)}) ▾"
    elif cur_preset in ["30H", "7H", "Bulan Ini", "Bulan Lalu"]:
        period_btn_label = f"{cur_preset} ({cur_start.strftime('%d/%m')} – {cur_end.strftime('%d/%m')}) ▾"
    else:
        period_btn_label = f"{cur_start.strftime('%d/%m/%y')} – {cur_end.strftime('%d/%m/%y')} ▾"

    cat_btn_label = ringkas_pilihan(cur_cats, all_categories)
    pay_btn_label = ringkas_pilihan(cur_pays, all_payments)

    # ----------------- 1. BARIS ATAS: PRESET PILLS & RESET -----------------
    col_pills, col_reset = st.columns([5, 1], vertical_alignment="center")
    with col_pills:
        def on_preset_change():
            preset = st.session_state.get(f"w_preset_{page_slug}")
            if not preset:
                return
            st.session_state["filter_preset"] = preset
            s_date, e_date = min_date, max_date

            if preset == "7H":
                s_date = max_date - dt.timedelta(days=6)
                e_date = max_date
            elif preset == "30H":
                s_date = max_date - dt.timedelta(days=29)
                e_date = max_date
            elif preset == "Bulan Ini":
                s_date = dt.date(max_date.year, max_date.month, 1)
                e_date = max_date
            elif preset == "Bulan Lalu":
                first_of_curr = dt.date(max_date.year, max_date.month, 1)
                last_of_prev = first_of_curr - dt.timedelta(days=1)
                s_date = dt.date(last_of_prev.year, last_of_prev.month, 1)
                e_date = last_of_prev
            elif preset == "Semua":
                s_date = min_date
                e_date = max_date

            st.session_state["filter_start_date"] = s_date
            st.session_state["filter_end_date"] = e_date
            st.session_state[f"w_date_{page_slug}"] = (s_date, e_date)

        preset_options = ["Semua", "30H", "7H", "Bulan Ini", "Bulan Lalu"]
        cur_preset = st.session_state.get("filter_preset")
        default_preset = cur_preset if cur_preset in preset_options else None

        if st.session_state.get(f"w_preset_{page_slug}") not in preset_options:
            st.session_state[f"w_preset_{page_slug}"] = None

        st.pills(
            "Preset Cepat:",
            options=preset_options,
            default=default_preset,
            key=f"w_preset_{page_slug}",
            on_change=on_preset_change,
            label_visibility="collapsed"
        )

    with col_reset:
        if is_filtered:
            if st.button("Reset filter", type="tertiary", key=f"btn_reset_{page_slug}", help="Kembalikan semua filter ke bawaan"):
                reset_filters_to_default()
                st.rerun()

    # ----------------- 2. BARIS BAWAH: FILTER DOCK (POPOVERS & TOGGLE) -----------------
    with st.container(key="filter_dock"):
        if is_overview:
            c1, c2, c3, c4 = st.columns([1.6, 1.2, 1.2, 0.9], vertical_alignment="center")
        else:
            c1, c2, c3 = st.columns([1.6, 1.3, 1.3], vertical_alignment="center")
            c4 = None

        # 1. Segmen Periode
        with c1:
            segmen_label("Periode", not period_is_default)
            with st.popover(period_btn_label, use_container_width=True):
                st.markdown("<b style='font-size:13px;'>Pilih Periode Transaksi</b>", unsafe_allow_html=True)
                
                def on_date_change():
                    res = st.session_state.get(f"w_date_{page_slug}")
                    if not res:
                        return
                    if isinstance(res, (list, tuple)):
                        if len(res) == 2:
                            s_date, e_date = res
                            if s_date > e_date:
                                s_date, e_date = e_date, s_date
                            st.session_state["filter_start_date"] = s_date
                            st.session_state["filter_end_date"] = e_date
                            st.session_state["filter_preset"] = "Kustom"
                            st.session_state[f"w_preset_{page_slug}"] = None
                        elif len(res) == 1:
                            st.session_state["filter_start_date"] = res[0]
                            st.session_state["filter_end_date"] = res[0]
                            st.session_state["filter_preset"] = "Kustom"
                            st.session_state[f"w_preset_{page_slug}"] = None
                    elif isinstance(res, dt.date):
                        st.session_state["filter_start_date"] = res
                        st.session_state["filter_end_date"] = res
                        st.session_state["filter_preset"] = "Kustom"
                        st.session_state[f"w_preset_{page_slug}"] = None

                s_d = st.session_state["filter_start_date"]
                e_d = st.session_state["filter_end_date"]
                if s_d > e_d:
                    s_d, e_d = min_date, max_date

                if f"w_date_{page_slug}" not in st.session_state:
                    st.session_state[f"w_date_{page_slug}"] = (s_d, e_d)

                st.date_input(
                    "Rentang Tanggal:",
                    min_value=min_date,
                    max_value=max_date,
                    key=f"w_date_{page_slug}",
                    on_change=on_date_change
                )

        # 2. Segmen Kategori
        with c2:
            segmen_label("Kategori", not categories_is_all)
            with st.popover(cat_btn_label, use_container_width=True):
                st.markdown("<b style='font-size:13px;'>Pilih Kategori Produk</b>", unsafe_allow_html=True)
                
                search_kw = st.text_input(
                    "Cari kategori",
                    key=f"f_cari_kat_{page_slug}",
                    placeholder="Ketik nama kategori...",
                    label_visibility="collapsed"
                ).strip().lower()

                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("Pilih Semua", key=f"btn_all_cat_{page_slug}", use_container_width=True):
                        st.session_state["filter_categories"] = list(all_categories)
                        st.rerun()
                with col_b:
                    if st.button("Kosongkan", key=f"btn_none_cat_{page_slug}", use_container_width=True):
                        st.session_state["filter_categories"] = []
                        st.rerun()

                selected_set = set(st.session_state["filter_categories"])
                with st.container(height=260):
                    for kat_name in all_categories:
                        if search_kw and search_kw not in kat_name.lower():
                            continue
                        
                        is_checked = (kat_name in selected_set)
                        cb_val = st.checkbox(
                            kat_name,
                            value=is_checked,
                            key=f"d_kat_{page_slug}_{kat_name}"
                        )
                        if cb_val and kat_name not in selected_set:
                            selected_set.add(kat_name)
                        elif not cb_val and kat_name in selected_set:
                            selected_set.remove(kat_name)

                if st.button("Terapkan Kategori", key=f"apply_cat_{page_slug}", type="primary", use_container_width=True):
                    st.session_state["filter_categories"] = list(selected_set)
                    st.rerun()

        # 3. Segmen Pembayaran
        with c3:
            segmen_label("Pembayaran", not payments_is_all)
            with st.popover(pay_btn_label, use_container_width=True):
                st.markdown("<b style='font-size:13px;'>Metode Pembayaran</b>", unsafe_allow_html=True)
                
                sel_pay_set = set(st.session_state["filter_payment_methods"])
                with st.container(height=200):
                    for pay_name in all_payments:
                        is_pay_checked = (pay_name in sel_pay_set)
                        p_val = st.checkbox(
                            pay_name,
                            value=is_pay_checked,
                            key=f"d_pay_{page_slug}_{pay_name}"
                        )
                        if p_val and pay_name not in sel_pay_set:
                            sel_pay_set.add(pay_name)
                        elif not p_val and pay_name in sel_pay_set:
                            sel_pay_set.remove(pay_name)

                if st.button("Terapkan Pembayaran", key=f"apply_pay_{page_slug}", type="primary", use_container_width=True):
                    st.session_state["filter_payment_methods"] = list(sel_pay_set)
                    st.rerun()

        # 4. Segmen Input Manual (Khusus Ringkasan)
        if is_overview and c4 is not None:
            with c4:
                segmen_label("Input Manual", not manual_is_default)
                def on_manual_toggle():
                    val = st.session_state.get(f"w_manual_{page_slug}")
                    if val is not None:
                        st.session_state["filter_include_manual"] = val

                st.toggle(
                    "Termasuk",
                    value=st.session_state.get("filter_include_manual", True),
                    key=f"w_manual_{page_slug}",
                    on_change=on_manual_toggle,
                    help="Menyertakan transaksi input manual kasir tanpa rincian menu."
                )

    # Evaluasi Status Filter Aktif
    start_date = st.session_state["filter_start_date"]
    end_date = st.session_state["filter_end_date"]
    total_days = (end_date - start_date).days + 1
    selected_categories = st.session_state["filter_categories"]
    selected_payments = st.session_state["filter_payment_methods"]

    has_empty_selection = False
    if not selected_categories:
        st.warning("Pilih minimal satu kategori menu pada filter dock.")
        has_empty_selection = True
    if not selected_payments:
        st.warning("Pilih minimal satu metode pembayaran pada filter dock.")
        has_empty_selection = True

    meta_pills = [
        f"Periode: {format_date_id(start_date)} – {format_date_id(end_date)} ({total_days} hari)",
        f"Kategori: {'Semua (10)' if categories_is_all else f'{len(selected_categories)} Kategori'}",
        f"Pembayaran: {'Semua (4)' if payments_is_all else f'{len(selected_payments)} Metode'}"
    ]

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_days": total_days,
        "categories": tuple(selected_categories),
        "payment_methods": tuple(selected_payments),
        "include_manual": st.session_state.get("filter_include_manual", True),
        "categories_is_all": categories_is_all,
        "payments_is_all": payments_is_all,
        "is_empty_state": has_empty_selection,
        "meta_pills": meta_pills
    }
