"""Smoke test da camada de acesso a dados (spec 01). Dashboards reais ficam nas specs 02/03."""

import streamlit as st
from sqlalchemy import text

from src.database import DatabaseConnectionError, get_engine

st.set_page_config(page_title="NovaDrive - Teste de Conexão")
st.title("Teste de conexão com o banco de dados")

try:
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    st.success("Conexão com o banco de dados estabelecida com sucesso.")
except DatabaseConnectionError as exc:
    st.error(str(exc))
