"""Área corporativa (pós-login): os painéis do perfil, com propósito e link."""

from __future__ import annotations

import streamlit as st

from src import navegacao
from src.auth import sair, sessao_atual
from src.ui import componentes as ui
from src.ui import painel
from src.ui.tokens import CORES_SEMANTICAS as C

_ROTULO_PERFIL = {"executivo": "Executivo", "comercial": "Comercial", "admin": "Administrador"}

# Traços dos ícones (24x24); viram <img> porque o `st.html` remove <svg> inline.
_TRACOS = {
    "executivo": '<path d="M4 19V5M4 19h16"/><path d="m7 15 4-4 3 3 5-6"/>',
    "comercial": '<path d="M5 20V10M12 20V4M19 20v-7"/>',
}


def _icone(chave: str) -> str:
    return ui.icone(_TRACOS.get(chave, ""), C.acao, 22, espessura=1.8)


def render() -> None:
    painel.preparar_pagina()
    sessao = sessao_atual()
    if sessao is None:  # sessão expirou entre o menu e o clique
        st.rerun()
    primeiro_nome = sessao.nome.split()[0]
    st.html(
        ui.cabecalho_painel(
            "Área corporativa",
            f"Olá, {primeiro_nome}",
            "Escolha um painel. Cada um responde uma pergunta de negócio e mostra, "
            "no topo, o período, a comparação e a hora da atualização.",
            [
                ui.chip(sessao.nome, "Conectado:"),
                ui.chip(_ROTULO_PERFIL.get(sessao.role, sessao.role), "Perfil:"),
            ],
        )
    )
    st.space("small")
    disponiveis = navegacao.paineis_disponiveis(sessao)
    if not disponiveis:
        st.info("Seu perfil ainda não tem painéis liberados.")
    colunas = st.columns(max(len(disponiveis), 2), gap="medium")
    for coluna, (pagina, info) in zip(colunas, disponiveis):
        with coluna, st.container(key=f"cartao_painel_{info.chave}"):
            st.html(
                f'<div class="nd-painel__icone">{_icone(info.chave)}</div>'
                f'<h3 class="nd-painel__titulo">{ui.esc(info.titulo)}</h3>'
                f'<p class="nd-painel__texto">{ui.esc(info.proposito)}</p>'
                f'<div class="nd-chips">{ui.chip(info.publico)}</div>'
            )
            st.page_link(pagina, label="Abrir painel", icon=":material/arrow_forward:")
    st.space("medium")
    if st.button("Sair", icon=":material/logout:"):
        sair()
        st.rerun()
