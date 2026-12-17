
import streamlit as st
import pandas as pd
import plotly.express as px

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="Earthquake Monitoring",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Global Earthquake Monitoring Dashboard")

st.caption(
    "Pipeline: USGS API → PySpark (Google Colab) "
    "→ Supabase PostgreSQL → Streamlit Cloud"
)


# ==========================================
# 2. KONEKSI DATABASE SUPABASE
# ==========================================

@st.cache_resource
def get_engine():
    cfg = st.secrets["database"]

    url = URL.create(
        drivername="postgresql+psycopg2",
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=int(cfg["port"]),
        database=cfg["dbname"],
        query={"sslmode": "require"}
    )

    engine = create_engine(
        url,
        pool_pre_ping=True
    )

    return engine


# ==========================================
# 3. LOAD DATA DARI SUPABASE
# ==========================================

@st.cache_data(ttl=60)
def load_data():
    engine = get_engine()

    with engine.connect() as conn:

        # Mengambil data gempa yang sudah dibersihkan
        df_clean = pd.read_sql(
            text("""
                SELECT *
                FROM public.earthquakes_clean
                ORDER BY event_time DESC
            """),
            conn
        )

        # Mengambil data ringkasan gempa
        df_summary = pd.read_sql(
            text("""
                SELECT *
                FROM public.earthquakes_summary
                ORDER BY total_events DESC
            """),
            conn
        )

    return df_clean, df_summary


# ==========================================
# 4. REFRESH DATA
# ==========================================

if st.button("🔄 Refresh Data from Supabase"):
    st.cache_data.clear()


# ==========================================
# 5. MENAMPILKAN DATA
# ==========================================

df_clean, df_summary = load_data()


# ==========================================
# 6. FILTER SIDEBAR
# ==========================================

st.sidebar.header("🔎 Filter Data")
