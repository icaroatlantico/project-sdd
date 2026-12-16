"""Dashboard Executivo (spec 02; padrão e especificação na spec 04).

Hierarquia: indicadores (herói = faturamento) -> evolução diária ->
concessionárias -> estados/cidades. Todo gráfico tem tabela equivalente.
"""

from __future__ import annotations

import calendar
from datetime import date

import pandas as pd
import streamlit as st

from src.analise import (
    participacao,
    razao,
    rotulo_curto_concessionaria,
    serie_diaria_completa,
    variacao,
)
from src.database import DatabaseConnectionError
from src.formatacao import (
    formatar_data,
    formatar_inteiro,
    formatar_intervalo,
    formatar_moeda,
    formatar_moeda_compacta,
    formatar_numero,
    formatar_percentual,
    nome_mes,
)
from src.navegacao import PROPOSITO_EXECUTIVO
from src.periodo import Periodo, inclui_mes_corrente
from src.projecao import calcular_run_rate
from src.queries import (
    evolucao_diaria_periodo,
    faturamento_por_cidade_periodo,
    faturamento_por_estado_periodo,
    resumo_vendas_periodo,
    vendas_por_concessionaria_periodo,
)
from src.textos_paineis import COMO_LER_EXECUTIVO
from src.ui import componentes as ui
from src.ui import graficos as g
from src.ui import painel

FATURAMENTO, VEICULOS = "Faturamento", "Veículos"
METRICAS = (FATURAMENTO, VEICULOS)

# Coluna do DataFrame -> cabeçalho da tabela (um único lugar para os rótulos).
ROTULOS = {
    "dia": "Dia",
    "unidade": "Concessionária",
    "estado": "Estado",
    "cidade": "Cidade",
    "uf": "UF",
    "faturamento": FATURAMENTO,
    "quantidade": VEICULOS,
    "ticket_medio": "Ticket médio",
    "participacao": "Participação",
}
FORMATOS = {
    ROTULOS["faturamento"]: formatar_moeda,
    ROTULOS["quantidade"]: formatar_inteiro,
    ROTULOS["ticket_medio"]: formatar_moeda,
    ROTULOS["participacao"]: lambda v: formatar_percentual(v, com_sinal=False),
}
_COLUNAS_DETALHE = ("uf", "faturamento", "quantidade", "ticket_medio", "participacao")


def _metrica(filtro: str) -> tuple[str, str, str]:
    """(coluna, formato, rótulo) da métrica escolhida."""
    if filtro == VEICULOS:
        return "quantidade", g.INTEIRO, "Veículos vendidos"
    return "faturamento", g.MOEDA, FATURAMENTO


def _valores(resumo: pd.DataFrame) -> tuple[float, int, float]:
    linha = resumo.iloc[0]
    return (
        float(linha["faturamento_total"]),
        int(linha["quantidade"]),
        float(linha["ticket_medio"]),
    )


def _tabela(dados: pd.DataFrame, colunas: tuple[str, ...]) -> pd.DataFrame:
    return dados[list(colunas)].rename(columns=ROTULOS)


# ---------------------------------------------------------------------------
# Grupo 1 — Indicadores
# ---------------------------------------------------------------------------

def _tile_projecao(periodo: Periodo, hoje: date, mes: pd.DataFrame | None) -> str:
    if mes is None or not inclui_mes_corrente(periodo, hoje):
        return ui.stat_tile(
            "Projeção do mês", "—", inativo=True,
            nota="Disponível quando o período começa no mês corrente.",
        )
    vendido = float(mes["faturamento_total"].iloc[0])
    dias_mes = calendar.monthrange(hoje.year, hoje.month)[1]
    projecao = calcular_run_rate(vendido, hoje.day, dias_mes)
    return ui.stat_tile(
        f"Projeção de fechamento — {nome_mes(hoje)}",
        formatar_moeda_compacta(projecao),
        detalhe=(
            f"Realizado: {formatar_moeda_compacta(vendido)} · dia {hoje.day} de {dias_mes}"
        ),
        nota=(
            "Estimativa simples (run-rate): ritmo atual × dias do mês. "
            "Não é previsão estatística; sazonalidade pode distorcer."
        ),
        ajuda=(
            f"{formatar_moeda(vendido)} ÷ {hoje.day} dias × {dias_mes} dias = "
            f"{formatar_moeda(projecao)}"
        ),
    )


def _grupo_indicadores(
    periodo: Periodo,
    hoje: date,
    resumo: pd.DataFrame,
    resumo_cmp: pd.DataFrame,
    serie: pd.DataFrame,
    mes: pd.DataFrame | None,
) -> None:
    fat, qtd, ticket = _valores(resumo)
    fat_c, qtd_c, ticket_c = _valores(resumo_cmp)
    comparacao = formatar_intervalo(periodo.inicio_comparacao, periodo.fim_comparacao)
    # Ticket por dia: dia sem venda não tem ticket (interrompe a linha, não vira zero).
    ticket_diario = [
        razao(f, q) if q > 0 else None
        for f, q in zip(serie["faturamento"], serie["quantidade"])
    ]
    tiles = [
        ui.stat_tile(
            "Faturamento", formatar_moeda_compacta(fat), detalhe=formatar_moeda(fat),
            delta=variacao(fat, fat_c), comparacao=comparacao,
            tendencia=serie["faturamento"].tolist(), heroi=True,
        ),
        ui.stat_tile(
            "Veículos vendidos", formatar_inteiro(qtd),
            detalhe=f"{formatar_numero(razao(qtd, periodo.dias), 1)} por dia em média",
            delta=variacao(qtd, qtd_c), comparacao=comparacao,
            tendencia=serie["quantidade"].tolist(),
        ),
        ui.stat_tile(
            "Ticket médio", formatar_moeda_compacta(ticket), detalhe=formatar_moeda(ticket),
            delta=variacao(ticket, ticket_c), comparacao=comparacao, tendencia=ticket_diario,
        ),
        _tile_projecao(periodo, hoje, mes),
    ]
    with painel.grupo(
        "indicadores", "Indicadores do período",
        "Faturamento, volume e ticket médio no período, comparados ao período anterior.",
    ):
        st.html(ui.linha_kpis(tiles, (4, 2.5, 2.5, 3)))   # 12 colunas (spec 04)


# ---------------------------------------------------------------------------
# Grupo 2 — Evolução
# ---------------------------------------------------------------------------

def _grupo_evolucao(serie: pd.DataFrame, coluna: str, formato: str, rotulo: str) -> None:
    with painel.grupo(
        "evolucao", "Evolução: o ritmo está acelerando?",
        f"{rotulo} por dia no período. A linha tracejada é a média diária.",
    ):
        if float(serie[coluna].sum()) == 0:
            painel.vazio()
            return
        aba_grafico, aba_tabela = st.tabs(["Gráfico", "Tabela"])
        with aba_grafico:
            fig = g.linha_tendencia(
                serie["dia"], serie[coluna], formato,
                nome=rotulo, media=float(serie[coluna].mean()),
            )
            painel.grafico(fig, "exec_evolucao")
        with aba_tabela:
            dados = serie.assign(
                dia=[formatar_data(d) for d in serie["dia"]],
                ticket_medio=[
                    razao(f, q) for f, q in zip(serie["faturamento"], serie["quantidade"])
                ],
            )
            painel.tabela(
                _tabela(dados, ("dia", "faturamento", "quantidade", "ticket_medio")),
                FORMATOS, chave="exec_tab_evolucao",
            )


# ---------------------------------------------------------------------------
# Grupos 3 e 4 — Concessionárias e regiões (gráfico + tabela, 6 + 6 colunas)
# ---------------------------------------------------------------------------

def _preparar(df: pd.DataFrame, coluna: str) -> pd.DataFrame:
    dados = df.copy()
    dados["faturamento"] = dados["faturamento"].astype(float)
    dados["quantidade"] = dados["quantidade"].astype(int)
    dados["ticket_medio"] = [
        razao(f, q) for f, q in zip(dados["faturamento"], dados["quantidade"])
    ]
    dados["participacao"] = participacao(dados[coluna])
    return dados.sort_values(coluna, ascending=False).reset_index(drop=True)


def _detalhes_hover(dados: pd.DataFrame, coluna: str) -> list[str]:
    """Texto extra do hover: a outra métrica, ticket e participação."""
    if coluna == "faturamento":
        outra = dados["quantidade"].map(lambda q: f"{formatar_inteiro(q)} veículos")
    else:
        outra = dados["faturamento"].map(formatar_moeda_compacta)
    return [
        f"<br>{o} · ticket {formatar_moeda_compacta(t)} · "
        f"{formatar_percentual(p, com_sinal=False)} do total"
        for o, t, p in zip(outra, dados["ticket_medio"], dados["participacao"])
    ]


def _grafico_e_tabela(
    dados: pd.DataFrame,
    rotulos: pd.Series,
    colunas_tabela: tuple[str, ...],
    coluna: str,
    formato: str,
    rotulo_media: str,
    chave: str,
) -> None:
    tem_venda = float(dados[coluna].sum()) > 0
    if not tem_venda:
        st.html(ui.nota("Nenhuma venda no período: a tabela mostra todas as linhas com zero."))
    # 5 + 7 colunas: a tabela (>= 6 colunas de dados) precisa de mais largura.
    esquerda, direita = st.columns([5, 7], gap="large")
    with esquerda:
        if tem_venda:
            fig = g.barras_ranking(
                rotulos, dados[coluna], formato,
                detalhes=_detalhes_hover(dados, coluna),
                media=float(dados[coluna].mean()), rotulo_media=rotulo_media,
            )
            painel.grafico(fig, f"{chave}_grafico")
        else:
            painel.vazio()
    with direita:
        painel.tabela(
            _tabela(dados, colunas_tabela), FORMATOS,
            altura=g.altura_barras(len(dados)), chave=f"{chave}_tabela",
        )


def _grupo_concessionarias(
    por_conc: pd.DataFrame, coluna: str, formato: str, rotulo: str
) -> None:
    dados = _preparar(por_conc, coluna)
    # Nome curto: o prefixo "Concessionária NovaDrive Motors" é igual em todas.
    dados["unidade"] = dados["concessionaria"].map(rotulo_curto_concessionaria)
    with painel.grupo(
        "concessionarias", "Concessionárias: quem carrega e quem pesa?",
        f"Todas as {len(dados)} unidades, inclusive as sem venda no período, por "
        f"{rotulo.lower()}. A linha tracejada é a média por unidade.",
    ):
        _grafico_e_tabela(
            dados,
            dados["unidade"],
            ("unidade", *_COLUNAS_DETALHE),
            coluna, formato, "Média por unidade", "exec_conc",
        )


def _grupo_regioes(periodo: Periodo, coluna: str, formato: str, rotulo: str) -> None:
    with painel.grupo(
        "regioes", "Estados e cidades: onde está o resultado?",
        f"{rotulo} pela localização da concessionária (só locais com venda no período).",
    ):
        agrupar = st.segmented_control(
            "Agrupar por", ["Estado", "Cidade"], default="Estado",
            required=True, key="exec_regiao",
        )
        nome = "cidade" if agrupar == "Cidade" else "estado"
        consulta = (
            faturamento_por_cidade_periodo if nome == "cidade"
            else faturamento_por_estado_periodo
        )
        try:
            bruto = consulta(periodo.inicio, periodo.fim)
        except DatabaseConnectionError as exc:
            painel.erro(exc)
            return
        if bruto.empty:
            painel.vazio()
            return
        dados = _preparar(bruto, coluna)
        _grafico_e_tabela(
            dados,
            dados[nome] + " (" + dados["uf"] + ")",
            (nome, *_COLUNAS_DETALHE),
            coluna, formato, f"Média por {nome}", f"exec_{nome}",
        )


# ---------------------------------------------------------------------------
# Página
# ---------------------------------------------------------------------------

def render() -> None:
    painel.preparar_pagina()
    hoje = date.today()
    painel.cabecalho(
        titulo="Dashboard Executivo",
        proposito=PROPOSITO_EXECUTIVO,
        responsavel="Ricardo Matos (CEO)",
        dono_dados="Bruno Tavares (CIO)",
        como_ler=COMO_LER_EXECUTIVO,
    )
    filtros = painel.barra_filtros("exec", hoje=hoje, metricas=METRICAS)
    periodo = filtros.periodo
    coluna, formato, rotulo = _metrica(filtros.metrica or FATURAMENTO)

    try:
        resumo = resumo_vendas_periodo(periodo.inicio, periodo.fim)
        resumo_cmp = resumo_vendas_periodo(periodo.inicio_comparacao, periodo.fim_comparacao)
        evolucao = evolucao_diaria_periodo(periodo.inicio, periodo.fim)
        por_conc = vendas_por_concessionaria_periodo(periodo.inicio, periodo.fim)
        mes = (
            resumo_vendas_periodo(hoje.replace(day=1), hoje)
            if inclui_mes_corrente(periodo, hoje) else None
        )
    except DatabaseConnectionError as exc:
        painel.erro(exc)
        return

    painel.linha_status(periodo, "indicadores a cada 1 min · comparações a cada 15 min")
    serie = serie_diaria_completa(evolucao, periodo.inicio, periodo.fim)

    _grupo_indicadores(periodo, hoje, resumo, resumo_cmp, serie, mes)
    _grupo_evolucao(serie, coluna, formato, rotulo)
    _grupo_concessionarias(por_conc, coluna, formato, rotulo)
    _grupo_regioes(periodo, coluna, formato, rotulo)
