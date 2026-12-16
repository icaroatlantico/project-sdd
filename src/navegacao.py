"""Mapa de navegação do app (spec 04): menu superior único, painéis por perfil.

Fonte única de títulos, URLs e propósito de cada painel: o `app.py` monta o
menu com `montar_paginas` e a área corporativa lista os cards com
`paineis_disponiveis`. Os perfis vêm do login mockado (`src/auth.py`).
"""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from src.auth import Sessao

PROPOSITO_EXECUTIVO = (
    "Este painel ajuda o CEO a responder se a rede está vendendo mais ou menos que "
    "antes e quais unidades carregam ou pesam o resultado, para decidir onde agir "
    "antes do fechamento do mês."
)
PROPOSITO_COMERCIAL = (
    "Este painel ajuda a gerência comercial a responder quem vende mais, a que preço "
    "e com quanto desconto — por vendedor, modelo e unidade —, para orientar o time "
    "e corrigir desvios de desconto no dia a dia."
)


@dataclass(frozen=True)
class InfoPainel:
    chave: str
    titulo: str
    url_path: str
    icone: str
    proposito: str
    publico: str
    roles: tuple[str, ...]


PAINEIS: tuple[InfoPainel, ...] = (
    InfoPainel(
        chave="executivo",
        titulo="Dashboard Executivo",
        url_path="dashboard-executivo",
        icone=":material/insights:",
        proposito=PROPOSITO_EXECUTIVO,
        publico="CEO · visão consolidada da rede",
        roles=("executivo", "admin"),
    ),
    InfoPainel(
        chave="comercial",
        titulo="Análise Comercial",
        url_path="analise-comercial",
        icone=":material/query_stats:",
        proposito=PROPOSITO_COMERCIAL,
        publico="Gerência comercial · operação diária",
        roles=("comercial", "admin"),
    ),
)


def paineis_do_perfil(role: str) -> list[InfoPainel]:
    """Painéis que um perfil pode abrir (função pura, testável)."""
    return [p for p in PAINEIS if role in p.roles]


def _pagina_do_painel(info: InfoPainel) -> st.Page:
    from src.paginas import analise_comercial, dashboard_executivo

    render = {"executivo": dashboard_executivo.render, "comercial": analise_comercial.render}
    return st.Page(render[info.chave], title=info.titulo, icon=info.icone, url_path=info.url_path)


def paineis_disponiveis(sessao: Sessao) -> list[tuple[st.Page, InfoPainel]]:
    """Pares (página, metadados) dos painéis do perfil logado."""
    return [(_pagina_do_painel(info), info) for info in paineis_do_perfil(sessao.role)]


def montar_paginas(sessao: Sessao | None) -> list[st.Page]:
    """Páginas do menu superior: Início, Área corporativa e os painéis do perfil."""
    from src.paginas import corporativo, home, login

    paginas = [
        st.Page(
            home.render, title="Início", icon=":material/home:", url_path="inicio", default=True
        )
    ]
    if sessao is None:
        paginas.append(
            st.Page(
                login.render, title="Área corporativa", icon=":material/lock:",
                url_path="corporativo",
            )
        )
        return paginas
    paginas.append(
        st.Page(
            corporativo.render, title="Área corporativa", icon=":material/apartment:",
            url_path="corporativo",
        )
    )
    paginas.extend(pagina for pagina, _ in paineis_disponiveis(sessao))
    return paginas
