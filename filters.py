# Komponen filter sidebar untuk Overview, Menu Performance, dan Market Basket Analysis.

import calendar
import datetime as dt
import re
from typing import Dict, Any, List, Tuple
import streamlit as st

from config import MONTH_SHORT_NAMES_ID
from database import get_date_bounds, get_filter_options
from metrics import format_date_id
from ui import render_theme_toggle


def init_filter_state():
    """Menginisialisasi nilai default filter global di st.session_state jika belum ada."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    if "filter_period_mode" not in st.session_state:
        st.session_state["filter_period_mode"] = "Rentang tanggal"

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

    if "filter_years" not in st.session_state:
        st.session_state["filter_years"] = [2025, 2026]

    if "filter_months" not in st.session_state:
        st.session_state["filter_months"] = list(range(1, 13))

    if "filter_include_manual" not in st.session_state:
        st.session_state["filter_include_manual"] = True


def reset_filters_to_default():
    """Mengembalikan seluruh filter ke kondisi bawaan awal (Seluruh Data) dan menyinkronkan seluruh widget."""
    min_date, max_date = get_date_bounds()
    categories, payment_methods = get_filter_options()

    st.session_state["filter_period_mode"] = "Rentang tanggal"
    st.session_state["filter_preset"] = "Semua"
    st.session_state["filter_start_date"] = min_date
    st.session_state["filter_end_date"] = max_date
    st.session_state["filter_categories"] = list(categories)
    st.session_state["filter_payment_methods"] = list(payment_methods)
    st.session_state["filter_years"] = [2025, 2026]
    st.session_state["filter_months"] = list(range(1, 13))
    st.session_state["filter_include_manual"] = True

    # Hapus kunci widget halaman agar diinisialisasi ulang dengan nilai default
    for k in list(st.session_state.keys()):
        if any(k.startswith(p) for p in [
            "w_mode_", "w_preset_", "w_date_", "w_cats_", "w_pays_",
            "w_years_", "w_months_", "w_manual_"
        ]):
            del st.session_state[k]


def render_filter_bar(page_name: str) -> Dict[str, Any]:
    """Menampilkan panel filter permanen di sidebar dengan persistensi global antar-halaman."""
    init_filter_state()
    min_date, max_date = get_date_bounds()
    all_categories, all_payments = get_filter_options()

    page_slug = re.sub(r'[^a-zA-Z0-9_]', '_', page_name.lower())

    with st.sidebar:
        # Tombol Mini Filter khusus saat Sidebar dalam mode ciut (Mini Rail)
        st.markdown(
            '<div class="sidebar-mini-filter-trigger" title="Buka Filter Data" '
            'onclick="document.querySelector(\'[data-testid=stExpandSidebarButton]\')?.click()">'
            '<span class="material-symbols-rounded">tune</span>'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown('<div class="sidebar-filter-box"></div>', unsafe_allow_html=True)

        # 1. Judul Bagian Filter & Tombol Atur Ulang
        col_hdr, col_btn = st.columns([1.6, 1.4])
        with col_hdr:
            st.markdown('<div class="sidebar-filter-title">Filter Data</div>', unsafe_allow_html=True)
        with col_btn:
            if st.button("Atur Ulang", key=f"btn_reset_{page_slug}", use_container_width=True, help="Kembalikan semua filter ke awal"):
                reset_filters_to_default()
                st.rerun()

        # 2. Mode Periode
        def on_mode_change():
            val = st.session_state.get(f"w_mode_{page_slug}")
            if val is not None:
                st.session_state["filter_period_mode"] = val

        selected_mode = st.segmented_control(
            "Mode Periode:",
            options=["Rentang tanggal", "Bulan & tahun"],
            default=st.session_state["filter_period_mode"],
            key=f"w_mode_{page_slug}",
            on_change=on_mode_change
        )
        effective_mode = selected_mode if selected_mode else st.session_state["filter_period_mode"]

        # 3. Kontrol Tanggal Sesuai Mode
        if effective_mode == "Rentang tanggal":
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
                # Sinkronkan nilai widget date picker halaman ini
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
                    elif len(res) == 1:
                        st.session_state["filter_start_date"] = res[0]
                        st.session_state["filter_end_date"] = res[0]
                elif isinstance(res, dt.date):
                    st.session_state["filter_start_date"] = res
                    st.session_state["filter_end_date"] = res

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

        else:
            available_years = [2025, 2026]

            def on_years_change():
                val = st.session_state.get(f"w_years_{page_slug}")
                if val is not None:
                    st.session_state["filter_years"] = val

            sel_years = st.multiselect(
                "Pilih Tahun:",
                options=available_years,
                default=st.session_state.get("filter_years", available_years),
                key=f"w_years_{page_slug}",
                on_change=on_years_change
            )

            possible_months = set()
            if 2025 in sel_years:
                possible_months.update(range(8, 13))
            if 2026 in sel_years:
                possible_months.update(range(1, 9))

            avail_months = sorted(list(possible_months)) if possible_months else list(range(1, 13))
            month_labels = {m: f"{MONTH_SHORT_NAMES_ID[m]} ({m})" for m in avail_months}

            def on_months_change():
                val = st.session_state.get(f"w_months_{page_slug}")
                if val is not None:
                    st.session_state["filter_months"] = val

            cur_sel_months = [m for m in st.session_state.get("filter_months", avail_months) if m in avail_months]
            if not cur_sel_months:
                cur_sel_months = avail_months

            sel_months = st.multiselect(
                "Pilih Bulan:",
                options=avail_months,
                default=cur_sel_months,
                format_func=lambda m: month_labels.get(m, str(m)),
                key=f"w_months_{page_slug}",
                on_change=on_months_change
            )

            if sel_years and sel_months:
                min_y = min(sel_years)
                min_m = min([m for m in sel_months if (min_y == 2025 and m >= 8) or (min_y == 2026 and m <= 8)] or [min(sel_months)])
                calc_start = max(min_date, dt.date(min_y, min_m, 1))

                max_y = max(sel_years)
                max_m = max([m for m in sel_months if (max_y == 2025 and m >= 8) or (max_y == 2026 and m <= 8)] or [max(sel_months)])
                _, last_day = calendar.monthrange(max_y, max_m)
                calc_end = min(max_date, dt.date(max_y, max_m, last_day))

                st.session_state["filter_start_date"] = calc_start
                st.session_state["filter_end_date"] = calc_end

        # 4. Kategori Menu & Metode Pembayaran (Persistensi Antar-Halaman)
        def on_cats_change():
            val = st.session_state.get(f"w_cats_{page_slug}")
            if val is not None:
                st.session_state["filter_categories"] = val

        cur_cats = [c for c in st.session_state["filter_categories"] if c in all_categories]
        if not cur_cats:
            cur_cats = list(all_categories)
            st.session_state["filter_categories"] = cur_cats

        selected_categories = st.multiselect(
            "Kategori Menu:",
            options=all_categories,
            default=cur_cats,
            key=f"w_cats_{page_slug}",
            on_change=on_cats_change
        )

        def on_pays_change():
            val = st.session_state.get(f"w_pays_{page_slug}")
            if val is not None:
                st.session_state["filter_payment_methods"] = val

        cur_pays = [p for p in st.session_state["filter_payment_methods"] if p in all_payments]
        if not cur_pays:
            cur_pays = list(all_payments)
            st.session_state["filter_payment_methods"] = cur_pays

        selected_payments = st.multiselect(
            "Metode Pembayaran:",
            options=all_payments,
            default=cur_pays,
            key=f"w_pays_{page_slug}",
            on_change=on_pays_change
        )

        # 5. Saklar Input Manual
        if page_name == "Overview":
            def on_manual_change():
                val = st.session_state.get(f"w_manual_{page_slug}")
                if val is not None:
                    st.session_state["filter_include_manual"] = val

            inc_manual = st.checkbox(
                "Sertakan INPUT MANUAL",
                value=st.session_state["filter_include_manual"],
                key=f"w_manual_{page_slug}",
                on_change=on_manual_change,
                help="Menyertakan transaksi kasir di luar menu resmi."
            )
        else:
            st.caption("Khusus menu resmi (Input Manual kasir diabaikan).")

        # 6. Pengaturan Tema Tampilan (Light & Dark Mode)
        st.markdown('<div style="border-top:1px solid rgba(255,255,255,0.12); margin:16px 0 10px 0;"></div>', unsafe_allow_html=True)
        render_theme_toggle(page_slug)

    # Evaluasi Status Filter
    start_date = st.session_state["filter_start_date"]
    end_date = st.session_state["filter_end_date"]
    total_days = (end_date - start_date).days + 1
    categories_is_all = (set(selected_categories) == set(all_categories))
    payments_is_all = (set(selected_payments) == set(all_payments))

    has_empty_selection = False
    if not selected_categories:
        st.sidebar.warning("Pilih minimal satu kategori menu.")
        has_empty_selection = True
    if not selected_payments:
        st.sidebar.warning("Pilih minimal satu metode pembayaran.")
        has_empty_selection = True

    # Bangun metadata pills untuk Executive Header (Tipografi Bersih)
    meta_pills = [
        f"Periode: {format_date_id(start_date)} – {format_date_id(end_date)} ({total_days} hari)",
        f"Kategori: {'Semua (4)' if categories_is_all else f'{len(selected_categories)} Kategori'}",
        f"Pembayaran: {'Semua (3)' if payments_is_all else f'{len(selected_payments)} Metode'}"
    ]
    if page_name == "Overview":
        meta_pills.append(f"Input Manual: {'Aktif' if st.session_state['filter_include_manual'] else 'Nonaktif'}")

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
