"""Padrão de painel (spec 04): cabeçalho, descrição, filtros, grupos, gráfico+tabela.

Única camada da UI que chama Streamlit além das páginas. Garante que os dois
painéis tenham a mesma anatomia (DataDog "Effective Dashboards" + Dashboard
Specification): propósito, descrição, filtros descritos numa barra única,
widgets sempre agrupados, tabela equivalente para todo gráfico.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime
from typing import Callable

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analise import rotulo_curto_concessionaria
from src.formatacao import formatar_intervalo
from src.periodo import ATALHO_PADRAO, ATALHOS, PERSONALIZADO, Periodo, montar_periodo
from src.ui import componentes as ui
from src.ui import graficos
from src.ui.estilos import css_painel

LOGO_ESCURO = "static/img/logo-horizontal-escuro.png"
EMBLEMA_ESCURO = "static/img/emblema-escuro.png"

# Estado compartilhado entre painéis (chaves que não são de widget, para
# sobreviver à troca de página).
_ESTADO_ATALHO = "nd_periodo_atalho"
_ESTADO_INTERVALO = "nd_periodo_intervalo"


@dataclass(frozen=True)
class Filtros:
    periodo: Periodo
    id_concessionaria: int | None = None
    concessionaria: str | None = None       # nome completo da unidade filtrada
    metrica: str | None = None


def preparar_pagina() -> None:
    """Logo escuro no cabeçalho e CSS dos painéis (tema claro)."""
    st.logo(LOGO_ESCURO, size="large", icon_image=EMBLEMA_ESCURO)
    st.html(css_painel())


def cabecalho(
    *,
    titulo: str,
    proposito: str,
    responsavel: str,
    dono_dados: str,
    como_ler: str,
    eyebrow: str = "Área corporativa",
) -> None:
    """Título, propósito em uma frase, responsáveis e "Como ler este painel"."""
    chips = [ui.chip(responsavel, "Responsável:"), ui.chip(dono_dados, "Dados:")]
    st.html(ui.cabecalho_painel(eyebrow, titulo, proposito, chips))
    with st.expander("Como ler este painel", icon=":material/menu_book:"):
        st.markdown(como_ler)


def _guardar(chave_widget: str, chave_estado: str) -> None:
    st.session_state[chave_estado] = st.session_state.get(chave_widget)


def barra_filtros(
    prefixo: str,
    *,
    hoje: date,
    concessionarias: pd.DataFrame | None = None,
    metricas: tuple[str, ...] | None = None,
) -> Filtros:
    """Barra única de filtros acima do conteúdo. Período primeiro.

    O período escolhido fica salvo em `st.session_state` e é reaplicado ao
    abrir o outro painel ("filtros pegajosos").
    """
    with st.container(
        horizontal=True, vertical_alignment="bottom", gap="medium", key="filtros_barra"
    ):
        chave_atalho = f"{prefixo}_atalho"
        atalho = st.segmented_control(
            "Período",
            ATALHOS,
            default=st.session_state.get(_ESTADO_ATALHO, ATALHO_PADRAO),
            required=True,
            key=chave_atalho,
            on_change=_guardar,
            args=(chave_atalho, _ESTADO_ATALHO),
        )
        intervalo = None
        if atalho == PERSONALIZADO:
            chave_intervalo = f"{prefixo}_intervalo"
            salvo = st.session_state.get(_ESTADO_INTERVALO)
            padrao = salvo if isinstance(salvo, tuple) and len(salvo) == 2 else (
                hoje.replace(day=1), hoje
            )
            valor = st.date_input(
                "Intervalo",
                value=padrao,
                max_value=hoje,
                format="DD/MM/YYYY",
                key=chave_intervalo,
                on_change=_guardar,
                args=(chave_intervalo, _ESTADO_INTERVALO),
                width=240,
            )
            if not isinstance(valor, tuple) or len(valor) != 2:
                st.caption("Selecione a data final do intervalo.")
                st.stop()
            intervalo = (valor[0], valor[1])

        id_concessionaria, nome_concessionaria = None, None
        if concessionarias is not None:
            ids = concessionarias["id_concessionarias"].astype(int)
            nomes = dict(zip(ids, concessionarias["concessionaria"]))
            escolha = st.selectbox(
                "Concessionária",
                [None, *nomes.keys()],
                format_func=lambda i: "Todas as unidades" if i is None
                else rotulo_curto_concessionaria(nomes[i]),
                key=f"{prefixo}_concessionaria",
                width=260,
            )
            if escolha is not None:
                id_concessionaria, nome_concessionaria = int(escolha), str(nomes[escolha])

        metrica = None
        if metricas:
            metrica = st.segmented_control(
                "Métrica dos gráficos",
                metricas,
                default=metricas[0],
                required=True,
                key=f"{prefixo}_metrica",
            )

    periodo = montar_periodo(atalho or ATALHO_PADRAO, hoje, intervalo)
    return Filtros(periodo, id_concessionaria, nome_concessionaria, metrica)


def linha_status(
    periodo: Periodo, atualizacao: str, extra: tuple[tuple[str, str], ...] = ()
) -> None:
    """Contexto que torna os números verificáveis: período, comparação, fuso, geração."""
    itens = [
        ("Período", f"{formatar_intervalo(periodo.inicio, periodo.fim)} ({periodo.dias} dias)"),
        ("Comparação", formatar_intervalo(periodo.inicio_comparacao, periodo.fim_comparacao)),
        *extra,
        ("Fuso das vendas", "UTC (banco)"),
        ("Gerado às", datetime.now().strftime("%H:%M")),
        ("Atualização", atualizacao),
    ]
    st.html(ui.linha_status(itens))


@contextmanager
def grupo(chave: str, titulo: str, subtitulo: str = "") -> Iterator[None]:
    """Grupo com cabeçalho (a pergunta que o grupo responde)."""
    with st.container(border=True, key=f"grupo_{chave}"):
        st.html(ui.cabecalho_grupo(titulo, subtitulo))
        yield


def grafico(fig: go.Figure, chave: str) -> None:
    st.plotly_chart(fig, theme=None, config=graficos.CONFIG, width="stretch", key=chave)


def tabela(
    df: pd.DataFrame,
    formatos: Mapping[str, Callable[[float], str]] | None = None,
    altura: int | None = None,
    chave: str | None = None,
) -> None:
    """Tabela (visão equivalente do gráfico), com formatação pt-BR e CSV nativo."""
    dados = df.style.format(dict(formatos or {}), na_rep="—")
    st.dataframe(dados, hide_index=True, width="stretch", height=altura or "auto", key=chave)


def vazio(texto: str = "Nenhuma venda no período selecionado.") -> None:
    st.html(ui.estado_vazio(texto))


def erro(exc: Exception) -> None:
    """Erro amigável (a mensagem já vem sem detalhes do banco)."""
    st.error(f"Não foi possível carregar os dados. {exc}", icon=":material/cloud_off:")
