"""
utils/db.py
===========
Koneksi database yang dipakai bersama oleh semua halaman dashboard.
Satu engine di-cache (st.cache_resource) supaya tidak bikin koneksi baru
setiap kali halaman di-reload / widget di-klik.
"""

import os
import streamlit as st
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()


@st.cache_resource
def get_engine():
    return create_engine(
        f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@"
        f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )