# filters.py
# Komponen Filter Bar Terpadu Sesuai Desain Referensi Crema Coffee Sales Intelligence.
# Menggunakan selectbox dan pills yang sinkron secara instan tanpa popover berbelit.

import datetime as dt
import re
from typing import Dict, Any, List, Tuple
import streamlit as st

try:
    from core.database import get_date_bounds, get_filter_options
    from core.metrics import format_date_id, format_integer, format_rupiah_compact
except ImportError:
    from database import get_date_bounds, get_filter_options
    from metrics import format_date_id, format_integer, format_rupiah_compact


def init_filter_state():
    """Menyiapkan nilai awal filter di session_state supaya filter tetap sinkron saat pindah halaman."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    # Simpan state filter secara global agar pilihan di satu halaman ikut terbawa ke halaman lain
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
    """Mengembalikan seluruh filter ke bawaan awal (Semua Data) supaya user bisa pulih dari empty state."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    st.session_state["filter_start_date"] = min_date
    st.session_state["filter_end_date"] = max_date
    st.session_state["filter_preset"] = "Semua"
    st.session_state["filter_categories"] = list(categories)
    st.session_state["filter_payment_methods"] = list(payment_methods)
    st.session_state["filter_include_manual"] = True

    # Hapus key widget lama supaya UI langsung merender ulang posisi default
    for k in list(st.session_state.keys()):
        if any(k.startswith(p) for p in [
            "w_preset_", "w_sel_period_", "w_sel_cat_", "w_sel_pay_",
            "w_manual_", "w_custom_date_", "w_date_"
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

    # Pastikan kategori & pembayaran tetap valid jika ada perubahan master data di database
    cur_cats = [c for c in st.session_state["filter_categories"] if c in all_categories]
    if not cur_cats:
        cur_cats = list(all_categories)
        st.session_state["filter_categories"] = cur_cats

    cur_pays = [p for p in st.session_state["filter_payment_methods"] if p in all_payments]
    if not cur_pays:
        cur_pays = list(all_payments)
        st.session_state["filter_payment_methods"] = cur_pays

    # Tandai apakah filter sedang di posisi default supaya komponen UI tahu kapan menampilkan reset/catatan
    categories_is_all = (set(cur_cats) == set(all_categories))
    payments_is_all = (set(cur_pays) == set(all_payments))
    period_is_default = (cur_start == min_date and cur_end == max_date and cur_preset == "Semua")
    manual_is_default = st.session_state.get("filter_include_manual", True)

    is_filtered = (not period_is_default) or (not categories_is_all) or (not payments_is_all) or (not manual_is_default)
    is_overview = (page_slug == "overview")

    # Baris Filter Terpadu 1 Baris: Filter Cepat (Pills) + Rentang Waktu (Date Range) + Kategori + Pembayaran
    if is_overview:
        col_pills, c1, c2, c3, c4 = st.columns([3.3, 2.5, 1.5, 1.5, 1.2], vertical_alignment="bottom")
    else:
        col_pills, c1, c2, c3 = st.columns([3.5, 2.7, 1.9, 1.9], vertical_alignment="bottom")
        c4 = None

    with col_pills:
        st.markdown("<label class='fb-label'>Filter Cepat</label>", unsafe_allow_html=True)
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
            st.session_state[f"w_date_{page_slug}"] = (s_date, e_date)

        if f"w_preset_{page_slug}" not in st.session_state:
            st.pills(
                "Filter Cepat:",
                options=preset_options,
                default=default_preset,
                key=f"w_preset_{page_slug}",
                on_change=on_preset_change,
                label_visibility="collapsed"
            )
        else:
            st.pills(
                "Filter Cepat:",
                options=preset_options,
                key=f"w_preset_{page_slug}",
                on_change=on_preset_change,
                label_visibility="collapsed"
            )

    # Kontrol Rentang Waktu (Langsung Date Range Picker, Bukan Dropdown Redundan)
    with c1:
        st.markdown("<label class='fb-label'>Rentang Waktu</label>", unsafe_allow_html=True)

        def on_date_change():
            val = st.session_state.get(f"w_date_{page_slug}")
            if val and isinstance(val, (list, tuple)) and len(val) == 2:
                s_d, e_d = val
                if s_d > e_d:
                    s_d, e_d = e_d, s_d
                st.session_state["filter_start_date"] = s_d
                st.session_state["filter_end_date"] = e_d

                # Deteksi sinkronisasi ke Filter Cepat
                matched = None
                if s_d == min_date and e_d == max_date:
                    matched = "Semua"
                elif s_d == max_date - dt.timedelta(days=29) and e_d == max_date:
                    matched = "30H"
                elif s_d == max_date - dt.timedelta(days=6) and e_d == max_date:
                    matched = "7H"
                elif s_d == dt.date(max_date.year, max_date.month, 1) and e_d == max_date:
                    matched = "Bulan Ini"
                else:
                    first_of_curr = dt.date(max_date.year, max_date.month, 1)
                    last_of_prev = first_of_curr - dt.timedelta(days=1)
                    s_prev = dt.date(last_of_prev.year, last_of_prev.month, 1)
                    if s_d == s_prev and e_d == last_of_prev:
                        matched = "Bulan Lalu"

                st.session_state["filter_preset"] = matched if matched else "Kustom"
                if f"w_preset_{page_slug}" in st.session_state:
                    st.session_state[f"w_preset_{page_slug}"] = matched

        if f"w_date_{page_slug}" not in st.session_state:
            st.date_input(
                "Rentang Waktu:",
                value=(cur_start, cur_end),
                min_value=min_date,
                max_value=max_date,
                format="DD/MM/YYYY",
                key=f"w_date_{page_slug}",
                on_change=on_date_change,
                label_visibility="collapsed"
            )
        else:
            st.date_input(
                "Rentang Waktu:",
                min_value=min_date,
                max_value=max_date,
                format="DD/MM/YYYY",
                key=f"w_date_{page_slug}",
                on_change=on_date_change,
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
                on_change=on_manual_toggle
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
