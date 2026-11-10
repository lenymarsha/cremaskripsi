# filters.py
# Komponen filter horizontal 1 baris (sticky top bar) untuk seluruh halaman dashboard.
# Pendekatan Clean Business Intelligence: Rapi, minimalis, dan tidak memakan ruang sidebar.

import calendar
import datetime as dt
import re
from typing import Dict, Any, List, Tuple
import streamlit as st

from config import MONTH_SHORT_NAMES_ID
from database import get_date_bounds, get_filter_options
from metrics import format_date_id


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
    """Mengembalikan seluruh filter ke kondisi bawaan awal (Seluruh Data) dan menyinkronkan seluruh widget."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    st.session_state["filter_preset"] = "Semua"
    st.session_state["filter_start_date"] = min_date
    st.session_state["filter_end_date"] = max_date
    st.session_state["filter_categories"] = list(categories)
    st.session_state["filter_payment_methods"] = list(payment_methods)
    st.session_state["filter_include_manual"] = True

    # Hapus kunci widget halaman agar diinisialisasi ulang dengan nilai default
    for k in list(st.session_state.keys()):
        if any(k.startswith(p) for p in [
            "w_mode_", "w_preset_", "w_date_", "w_cats_", "w_pays_",
            "w_years_", "w_months_", "w_manual_"
        ]):
            del st.session_state[k]


def render_filter_bar(page_name: str) -> Dict[str, Any]:
    """Menampilkan 1 baris filter bar di atas konten (sticky) dengan persistensi session state."""
    init_filter_state()
    min_date, max_date = get_date_bounds()
    all_categories, all_payments = get_filter_options()

    if page_name.lower() in ["overview", "ringkasan"]:
        page_slug = "overview"
    else:
        page_slug = re.sub(r'[^a-zA-Z0-9_]', '_', page_name.lower())

    # Ambil nilai saat ini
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

    # Format label ringkas untuk popover button
    if cur_preset != "Semua" and (cur_start > min_date or cur_end < max_date):
        period_btn_label = f"Periode: {cur_preset} ▾"
    elif cur_start == min_date and cur_end == max_date:
        period_btn_label = "Periode: Semua ▾"
    else:
        period_btn_label = f"Periode: {cur_start.strftime('%d/%m/%y')} – {cur_end.strftime('%d/%m/%y')} ▾"

    if categories_is_all:
        cat_btn_label = f"Kategori: Semua ({len(all_categories)}) ▾"
    else:
        cat_btn_label = f"Kategori: {len(cur_cats)} dipilih ▾"

    if payments_is_all:
        pay_btn_label = f"Pembayaran: Semua ({len(all_payments)}) ▾"
    else:
        pay_btn_label = f"Pembayaran: {len(cur_pays)} dipilih ▾"

    is_overview = page_name.lower() in ["overview", "ringkasan"]

    # RENDER HORIZONTAL FILTER BAR (STICKY)
    with st.container():
        st.markdown('<div class="filter-bar-sentinel"></div>', unsafe_allow_html=True)
        
        # Grid kolom: Periode | Kategori | Pembayaran | Manual Input | Reset
        if is_overview:
            c1, c2, c3, c4, c5 = st.columns([1.6, 1.3, 1.3, 1.6, 0.7], vertical_alignment="center")
        else:
            c1, c2, c3, c4 = st.columns([1.6, 1.3, 1.3, 0.7], vertical_alignment="center")
            c5 = None

        # 1. Popover Periode
        with c1:
            with st.popover(period_btn_label, use_container_width=True):
                st.markdown("**Pilih Periode Analisis**")
                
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

                st.pills(
                    "Preset Cepat:",
                    options=["Semua", "30H", "7H", "Bulan Ini", "Bulan Lalu"],
                    default=st.session_state.get("filter_preset", "Semua"),
                    key=f"w_preset_{page_slug}",
                    on_change=on_preset_change
                )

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
                        elif len(res) == 1:
                            st.session_state["filter_start_date"] = res[0]
                            st.session_state["filter_end_date"] = res[0]
                            st.session_state["filter_preset"] = "Kustom"
                    elif isinstance(res, dt.date):
                        st.session_state["filter_start_date"] = res
                        st.session_state["filter_end_date"] = res
                        st.session_state["filter_preset"] = "Kustom"

                s_d = st.session_state["filter_start_date"]
                e_d = st.session_state["filter_end_date"]
                if s_d > e_d:
                    s_d, e_d = min_date, max_date

                if f"w_date_{page_slug}" not in st.session_state:
                    st.session_state[f"w_date_{page_slug}"] = (s_d, e_d)

                st.date_input(
                    "Pilih Tanggal Kustom:",
                    min_value=min_date,
                    max_value=max_date,
                    key=f"w_date_{page_slug}",
                    on_change=on_date_change
                )

        # 2. Popover Kategori
        with c2:
            with st.popover(cat_btn_label, use_container_width=True):
                st.markdown("**Pilih Kategori Menu**")
                
                def on_cats_change():
                    val = st.session_state.get(f"w_cats_{page_slug}")
                    if val is not None:
                        st.session_state["filter_categories"] = val

                st.multiselect(
                    "Kategori:",
                    options=all_categories,
                    default=cur_cats,
                    key=f"w_cats_{page_slug}",
                    on_change=on_cats_change,
                    label_visibility="collapsed"
                )

        # 3. Popover Pembayaran
        with c3:
            with st.popover(pay_btn_label, use_container_width=True):
                st.markdown("**Pilih Metode Pembayaran**")
                
                def on_pays_change():
                    val = st.session_state.get(f"w_pays_{page_slug}")
                    if val is not None:
                        st.session_state["filter_payment_methods"] = val

                st.multiselect(
                    "Pembayaran:",
                    options=all_payments,
                    default=cur_pays,
                    key=f"w_pays_{page_slug}",
                    on_change=on_pays_change,
                    label_visibility="collapsed"
                )

        # 4. Input Manual Toggle (Khusus Ringkasan / Overview)
        if is_overview:
            with c4:
                def on_manual_change():
                    val = st.session_state.get(f"w_manual_{page_slug}")
                    if val is not None:
                        st.session_state["filter_include_manual"] = val

                st.checkbox(
                    "Termasuk input manual",
                    value=st.session_state["filter_include_manual"],
                    key=f"w_manual_{page_slug}",
                    on_change=on_manual_change,
                    help="Menyertakan transaksi kasir di luar menu resmi YouTap."
                )
            btn_col = c5
        else:
            btn_col = c4

        # 5. Tombol Reset Text
        with btn_col:
            if st.button("Reset", key=f"btn_reset_{page_slug}", use_container_width=True, help="Kembalikan semua filter ke awal"):
                reset_filters_to_default()
                st.rerun()

    # Evaluasi Status Filter
    start_date = st.session_state["filter_start_date"]
    end_date = st.session_state["filter_end_date"]
    total_days = (end_date - start_date).days + 1
    selected_categories = st.session_state["filter_categories"]
    selected_payments = st.session_state["filter_payment_methods"]

    has_empty_selection = False
    if not selected_categories:
        st.warning("Pilih minimal satu kategori menu.")
        has_empty_selection = True
    if not selected_payments:
        st.warning("Pilih minimal satu metode pembayaran.")
        has_empty_selection = True

    # Metadata pills untuk kompatibilitas
    meta_pills = [
        f"Periode: {format_date_id(start_date)} – {format_date_id(end_date)} ({total_days} hari)",
        f"Kategori: {'Semua (4)' if categories_is_all else f'{len(selected_categories)} Kategori'}",
        f"Pembayaran: {'Semua (3)' if payments_is_all else f'{len(selected_payments)} Metode'}"
    ]

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_days": total_days,
        "categories": tuple(selected_categories),
        "payment_methods": tuple(selected_payments),
        "include_manual": st.session_state["filter_include_manual"],
        "categories_is_all": categories_is_all,
        "payments_is_all": payments_is_all,
        "is_empty_state": has_empty_selection,
        "meta_pills": meta_pills
    }
