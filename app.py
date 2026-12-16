"""NovaDrive Motors: ponto de entrada (roteador do `st.navigation`).

Menu superior único (spec 04):
- Início: homepage institucional (spec 05), pública.
- Área corporativa: login mockado e, depois de entrar, o hub dos painéis.
- Dashboard Executivo / Análise Comercial: conforme o perfil (`src/auth.py`).

As páginas são funções `render()` em `src/paginas/`; a montagem fica em
`src/navegacao.py`.
"""

from __future__ import annotations

import streamlit as st

from src.auth import sessao_atual
from src.navegacao import montar_paginas
from src.ui.estilos import css_global

st.set_page_config(
    page_title="NovaDrive Motors",
    page_icon="static/img/favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# CSS comum a todas as páginas (cabeçalho, menu, largura do conteúdo). Cada
# página injeta o seu complemento (painéis claros ou homepage escura).
st.html(css_global())

# Execução incondicional: o Streamlit roda o script de entrada sem definir
# __name__ == "__main__", então um guard nunca dispararia. `st.navigation`
# só declara as páginas; `.run()` renderiza a página atual.
st.navigation(montar_paginas(sessao_atual()), position="top").run()
