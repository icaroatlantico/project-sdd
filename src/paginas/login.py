"""Login mockado da área corporativa (spec 04: mantido por decisão do responsável).

Controle de navegação de uma app local — não é segurança (ver src/auth.py).
"""

from __future__ import annotations

import streamlit as st

from src.auth import autenticar
from src.ui import painel

_USUARIOS_DEMO = """
| Usuário | Senha | Perfil |
|---|---|---|
| `ricardo` | `novadrive` | Executivo (Dashboard Executivo) |
| `fernanda` | `novadrive` | Comercial (Análise Comercial) |
| `admin` | `novadrive` | Administrador (os dois painéis) |
"""


def render() -> None:
    painel.preparar_pagina()
    _, centro, _ = st.columns([1, 1.15, 1])
    with centro:
        st.space("medium")
        with st.container(key="login_cartao"):
            st.html(
                '<div class="nd-login">'
                '<img src="app/static/img/emblema-escuro.png" alt="NovaDrive Motors">'
                '<h1 class="nd-login__titulo">Área corporativa</h1>'
                '<p class="nd-login__texto">'
                "Acesso aos painéis de vendas da rede NovaDrive Motors.</p>"
                "</div>"
            )
            with st.form("login", border=False):
                usuario = st.text_input("Usuário", placeholder="ex.: ricardo")
                senha = st.text_input("Senha", type="password")
                entrar = st.form_submit_button("Entrar", type="primary", width="stretch")
            if entrar:
                if autenticar(usuario, senha) is None:
                    st.error("Usuário ou senha inválidos.", icon=":material/error:")
                else:
                    st.rerun()
            with st.expander("Usuários de demonstração", icon=":material/badge:"):
                st.markdown(_USUARIOS_DEMO)
        st.caption(
            "Login de demonstração para uso local: controla só a navegação, não é um "
            "controle de segurança."
        )
