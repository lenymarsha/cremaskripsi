# filters.py
# Komponen Filter Bar Terpadu Sesuai Desain Referensi Crema Coffee Sales Intelligence.
# Menggunakan selectbox dan pills yang sinkron secara instan tanpa popover berbelit.

import datetime as dt
import re
from typing import Dict, Any, List, Tuple
import streamlit as st

from database import get_date_bounds, get_filter_options
from metrics import format_date_id, format_integer, format_rupiah_compact


def init_filter_state():
    """Inisialisasi filter state default jika belum ada di session state."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    if "filter_start_date" not in st.session_state:
        st.session_state["filter_start_date"] = min_date
    if "filter_end_date" not in st.session_state:
        st.session_state["filter_end_date"] = max_date
    if "filter_preset" not in st.session_state:
        st.session_state["filter_preset"] = "Semua"
    if "filter_categories" not in st.session_state:
        st.session_state["filter_categories"] = list(categories)
    if "filter_payment_methods" not in st.session_state:
        st.session_state["filter_payment_methods"] = list(payment_methods)
    if "filter_include_manual" not in st.session_state:
        st.session_state["filter_include_manual"] = True


def reset_filters_to_default():
    """Mengembalikan seluruh filter ke kondisi bawaan awal (Seluruh Data)."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    st.session_state["filter_start_date"] = min_date
    st.session_state["filter_end_date"] = max_date
    st.session_state["filter_preset"] = "Semua"
    st.session_state["filter_categories"] = list(categories)
    st.session_state["filter_payment_methods"] = list(payment_methods)
    st.session_state["filter_include_manual"] = True

    for k in list(st.session_state.keys()):
        if any(k.startswith(p) for p in [
            "w_preset_", "w_sel_period_", "w_sel_cat_", "w_sel_pay_",
            "w_manual_", "w_custom_date_"
        ]):
            del st.session_state[k]


def render_filter_bar(page_name: str) -> Dict[str, Any]:
    """Menampilkan Filter Dock terpadu persis reference.html:
    - Baris Atas: Pills (Semua, 30H, 7H, Bulan Ini, Bulan Lalu)
    - Baris Bawah: 4 Dropdown Elegan (Periode | Kategori | Pembayaran | Input Manual)
    """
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
    is_overview = (page_slug == "overview")

    # 1. Baris Atas: Preset Pills & Reset
    col_pills, col_reset = st.columns([5, 1], vertical_alignment="center")
    with col_pills:
        preset_options = ["Semua", "30H", "7H", "Bulan Ini", "Bulan Lalu"]
        default_preset = cur_preset if cur_preset in preset_options else "Semua"

        def on_preset_change():
            preset = st.session_state.get(f"w_preset_{page_slug}")
            if not preset:
                return
            st.session_state["filter_preset"] = preset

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
            else:  # Semua
                s_date = min_date
                e_date = max_date

            st.session_state["filter_start_date"] = s_date
            st.session_state["filter_end_date"] = e_date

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

    # 2. Baris Kontrol Filter: Periode | Kategori | Pembayaran | Input Manual (Tanpa Kartu Pembungkus)
    if is_overview:
        c1, c2, c3, c4 = st.columns([1.6, 1.2, 1.2, 0.9], vertical_alignment="top")
    else:
        c1, c2, c3 = st.columns([1.6, 1.3, 1.3], vertical_alignment="top")
        c4 = None

    # Kontrol Periode
    with c1:
        st.markdown("<label class='fb-label'>Periode</label>", unsafe_allow_html=True)
        period_opts = [
            f"Semua ({min_date.strftime('%d %b %Y')} – {max_date.strftime('%d %b %Y')})",
            "30 hari terakhir",
            "7 hari terakhir",
            "Bulan Ini",
            "Bulan Lalu",
            "Rentang Kustom..."
        ]
        curr_p_idx = 0
        if cur_preset == "30H":
            curr_p_idx = 1
        elif cur_preset == "7H":
            curr_p_idx = 2
        elif cur_preset == "Bulan Ini":
            curr_p_idx = 3
        elif cur_preset == "Bulan Lalu":
            curr_p_idx = 4
        elif cur_start != min_date or cur_end != max_date:
            curr_p_idx = 5

        def on_period_select():
            val = st.session_state.get(f"w_sel_period_{page_slug}")
            if not val:
                return
            if val.startswith("Semua"):
                st.session_state["filter_preset"] = "Semua"
                st.session_state["filter_start_date"] = min_date
                st.session_state["filter_end_date"] = max_date
                st.session_state[f"w_preset_{page_slug}"] = "Semua"
            elif val == "30 hari terakhir":
                st.session_state["filter_preset"] = "30H"
                st.session_state["filter_start_date"] = max_date - dt.timedelta(days=29)
                st.session_state["filter_end_date"] = max_date
                st.session_state[f"w_preset_{page_slug}"] = "30H"
            elif val == "7 hari terakhir":
                st.session_state["filter_preset"] = "7H"
                st.session_state["filter_start_date"] = max_date - dt.timedelta(days=6)
                st.session_state["filter_end_date"] = max_date
                st.session_state[f"w_preset_{page_slug}"] = "7H"
            elif val == "Bulan Ini":
                st.session_state["filter_preset"] = "Bulan Ini"
                st.session_state["filter_start_date"] = dt.date(max_date.year, max_date.month, 1)
                st.session_state["filter_end_date"] = max_date
                st.session_state[f"w_preset_{page_slug}"] = "Bulan Ini"
            elif val == "Bulan Lalu":
                st.session_state["filter_preset"] = "Bulan Lalu"
                first_of_curr = dt.date(max_date.year, max_date.month, 1)
                last_of_prev = first_of_curr - dt.timedelta(days=1)
                st.session_state["filter_start_date"] = dt.date(last_of_prev.year, last_of_prev.month, 1)
                st.session_state["filter_end_date"] = last_of_prev
                st.session_state[f"w_preset_{page_slug}"] = "Bulan Lalu"

        sel_p = st.selectbox(
            "Periode:",
            options=period_opts,
            index=curr_p_idx,
            key=f"w_sel_period_{page_slug}",
            on_change=on_period_select,
            label_visibility="collapsed"
        )
        if sel_p == "Rentang Kustom...":
            def on_custom_date():
                res = st.session_state.get(f"w_custom_date_{page_slug}")
                if res and isinstance(res, (list, tuple)) and len(res) == 2:
                    s_d, e_d = res
                    if s_d > e_d:
                        s_d, e_d = e_d, s_d
                    st.session_state["filter_start_date"] = s_d
                    st.session_state["filter_end_date"] = e_d
                    st.session_state["filter_preset"] = "Kustom"
                    st.session_state[f"w_preset_{page_slug}"] = None
            st.date_input(
                "Pilih Rentang:",
                value=(cur_start, cur_end),
                min_value=min_date,
                max_value=max_date,
                key=f"w_custom_date_{page_slug}",
                on_change=on_custom_date,
                label_visibility="collapsed"
            )

    # Kontrol Kategori
    with c2:
        st.markdown("<label class='fb-label'>Kategori</label>", unsafe_allow_html=True)
        cat_options = [f"Semua ({len(all_categories)})"] + list(all_categories)
        curr_cat_idx = 0
        if len(cur_cats) == 1 and cur_cats[0] in all_categories:
            curr_cat_idx = cat_options.index(cur_cats[0])

        def on_cat_select():
            val = st.session_state.get(f"w_sel_cat_{page_slug}")
            if not val or val.startswith("Semua"):
                st.session_state["filter_categories"] = list(all_categories)
            else:
                st.session_state["filter_categories"] = [val]

        st.selectbox(
            "Kategori:",
            options=cat_options,
            index=curr_cat_idx,
            key=f"w_sel_cat_{page_slug}",
            on_change=on_cat_select,
            label_visibility="collapsed"
        )

    # Kontrol Pembayaran
    with c3:
        st.markdown("<label class='fb-label'>Pembayaran</label>", unsafe_allow_html=True)
        pay_options = [f"Semua ({len(all_payments)})"] + list(all_payments)
        curr_pay_idx = 0
        if len(cur_pays) == 1 and cur_pays[0] in all_payments:
            curr_pay_idx = pay_options.index(cur_pays[0])

        def on_pay_select():
            val = st.session_state.get(f"w_sel_pay_{page_slug}")
            if not val or val.startswith("Semua"):
                st.session_state["filter_payment_methods"] = list(all_payments)
            else:
                st.session_state["filter_payment_methods"] = [val]

        st.selectbox(
            "Pembayaran:",
            options=pay_options,
            index=curr_pay_idx,
            key=f"w_sel_pay_{page_slug}",
            on_change=on_pay_select,
            label_visibility="collapsed"
        )

    # Kontrol Input Manual (Khusus Ringkasan)
    if is_overview and c4 is not None:
        with c4:
            st.markdown("<label class='fb-label'>Input Manual</label>", unsafe_allow_html=True)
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

    start_date = st.session_state["filter_start_date"]
    end_date = st.session_state["filter_end_date"]
    total_days = (end_date - start_date).days + 1
    selected_categories = st.session_state["filter_categories"]
    selected_payments = st.session_state["filter_payment_methods"]

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_days": total_days,
        "categories": tuple(selected_categories),
        "payment_methods": tuple(selected_payments),
        "include_manual": st.session_state.get("filter_include_manual", True),
        "categories_is_all": categories_is_all,
        "payments_is_all": payments_is_all,
        "is_empty_state": False,
        "is_filtered": is_filtered,
        "meta_pills": [
            f"Periode: {format_date_id(start_date)} – {format_date_id(end_date)} ({total_days} hari)",
            f"Kategori: {'Semua (' + str(len(all_categories)) + ')' if categories_is_all else f'{len(selected_categories)} Kategori'}",
            f"Pembayaran: {'Semua (' + str(len(all_payments)) + ')' if payments_is_all else f'{len(selected_payments)} Metode'}"
        ]
    }
