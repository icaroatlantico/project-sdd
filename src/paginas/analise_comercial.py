"""Análise Comercial (spec 03; padrão e especificação na spec 04).

Hierarquia: indicadores (herói = ticket médio) -> ranking de vendedores ->
modelos · desconto -> comparação entre unidades -> nota de escopo.
O filtro de concessionária vale para tudo, exceto a comparação entre
unidades, que mostra sempre todas e destaca a selecionada.
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from src.analise import (
    ROTULO_OUTROS,
    mapa_de_cores,
    participacao,
    razao,
    rotulo_curto_concessionaria,
    top_n_com_outros,
    variacao,
)
from src.database import DatabaseConnectionError
from src.formatacao import (
    formatar_inteiro,
    formatar_intervalo,
    formatar_moeda,
    formatar_moeda_compacta,
    formatar_numero,
    formatar_percentual,
)
from src.navegacao import PROPOSITO_COMERCIAL
from src.periodo import Periodo
from src.queries import (
    comparacao_comercial_concessionarias_periodo,
    desconto_medio_por_vendedor_periodo,
    listar_concessionarias,
    listar_veiculos,
    modelos_mais_vendidos_periodo,
    ranking_vendedores_periodo,
    resumo_comercial_periodo,
)
from src.textos_paineis import COMO_LER_COMERCIAL
from src.ui import componentes as ui
from src.ui import graficos as g
from src.ui import painel
from src.ui.tokens import CORES_SEMANTICAS as C
from src.ui.tokens import ORDEM_SERIES

TOP_VENDEDORES = 10
TOP_MODELOS = 4          # + "Outros" = 5 fatias (spec 04)
TOP_DESCONTOS = 10
# Gráfico + tabela em 4 + 8 (spec 04): as tabelas daqui têm colunas mais largas
# (vendedor e unidade; desconto em R$ e em %) e cortariam em 5 + 7 a 1440px.
LADO_A_LADO = (4, 8)

FATURAMENTO, VEICULOS = "Faturamento", "Veículos"
TICKET, DESCONTO_PCT = "Ticket médio", "Desconto médio (%)"

ROTULOS = {
    "vendedor": "Vendedor",
    "unidade": "Unidade",
    "modelo": "Modelo",
    "tipo": "Tipo",
    "faturamento": FATURAMENTO,
    "quantidade": VEICULOS,
    "ticket_medio": TICKET,
    "desconto_medio": "Desconto (R$)",
    "desconto_percentual_medio": "Desconto (%)",
    "participacao": "Participação",
}


def _percentual(valor: float) -> str:
    return formatar_percentual(valor, com_sinal=False)


def _percentual_fino(valor: float) -> str:
    return formatar_percentual(valor, com_sinal=False, casas=2)


FORMATOS = {
    ROTULOS["faturamento"]: formatar_moeda,
    ROTULOS["quantidade"]: formatar_inteiro,
    ROTULOS["ticket_medio"]: formatar_moeda,
    ROTULOS["desconto_medio"]: formatar_moeda,
    ROTULOS["desconto_percentual_medio"]: _percentual_fino,
    ROTULOS["participacao"]: _percentual,
}

# "Comparar por" (grupo 5): rótulo -> (coluna, formato do gráfico)
INDICADORES_UNIDADE = {
    FATURAMENTO: ("faturamento", g.MOEDA),
    VEICULOS: ("quantidade", g.INTEIRO),
    TICKET: ("ticket_medio", g.MOEDA),
    DESCONTO_PCT: ("desconto_percentual_medio", g.PERCENTUAL),
}
# Indicadores que não existem sem venda (média de vendas): unidade sem venda
# fica fora da média e aparece como "—" na tabela, nunca como zero.
_POR_VENDA = {"ticket_medio", "desconto_medio", "desconto_percentual_medio"}


def _tabela(dados: pd.DataFrame, colunas: tuple[str, ...]) -> pd.DataFrame:
    return dados[list(colunas)].rename(columns=ROTULOS)


def _rotulos_vendedores(df: pd.DataFrame) -> pd.Series:
    """Rótulo de eixo em duas linhas: nome e, abaixo, a unidade (em cinza).

    A unidade desambigua homônimos; se ainda repetir, acrescenta o id. Duas
    linhas deixam o rótulo estreito, sobrando largura para as barras.
    """
    unidade = df["unidade"].astype(str)
    repetido = (df["vendedor"].astype(str) + unidade).duplicated(keep=False)
    unidade[repetido] = unidade[repetido] + " · #" + df["id_vendedores"].astype(str)
    return (
        df["vendedor"].astype(str)
        + f"<br><span style='font-size:11px;color:{C.texto_secundario}'>"
        + unidade
        + "</span>"
    )


# ---------------------------------------------------------------------------
# Grupo 1 — Indicadores
# ---------------------------------------------------------------------------

def _grupo_indicadores(
    periodo: Periodo, resumo: pd.DataFrame, resumo_cmp: pd.DataFrame
) -> None:
    atual, anterior = resumo.iloc[0], resumo_cmp.iloc[0]
    comparacao = formatar_intervalo(periodo.inicio_comparacao, periodo.fim_comparacao)
    fat, qtd, ticket = (
        float(atual["faturamento_total"]), int(atual["quantidade"]), float(atual["ticket_medio"])
    )
    desc, desc_pct = float(atual["desconto_medio"]), float(atual["desconto_percentual_medio"])
    tem_base = int(anterior["quantidade"]) > 0
    sentido = "abaixo" if desc >= 0 else "acima"

    tiles = [
        ui.stat_tile(
            TICKET, formatar_moeda_compacta(ticket), detalhe=formatar_moeda(ticket),
            delta=variacao(ticket, float(anterior["ticket_medio"])),
            comparacao=comparacao, heroi=True,
        ),
        ui.stat_tile(
            FATURAMENTO, formatar_moeda_compacta(fat), detalhe=formatar_moeda(fat),
            delta=variacao(fat, float(anterior["faturamento_total"])), comparacao=comparacao,
        ),
        ui.stat_tile(
            "Veículos vendidos", formatar_inteiro(qtd),
            detalhe=f"{formatar_numero(razao(qtd, periodo.dias), 1)} por dia em média",
            delta=variacao(qtd, int(anterior["quantidade"])), comparacao=comparacao,
        ),
        ui.stat_tile(
            "Desconto médio", formatar_percentual(desc_pct, com_sinal=False),
            detalhe=f"do preço de tabela · {formatar_moeda(abs(desc))} {sentido} por veículo",
            delta=(desc_pct - float(anterior["desconto_percentual_medio"])) if tem_base else None,
            delta_em_pontos=True, comparacao=comparacao, polaridade="neutra",
            ajuda="Média, venda a venda, de (preço de tabela − valor pago) ÷ preço de tabela.",
        ),
    ]
    with painel.grupo(
        "indicadores", "Indicadores do período",
        "Preço médio de venda, volume e desconto concedido, comparados ao período anterior.",
    ):
        st.html(ui.linha_kpis(tiles, (4, 2.67, 2.67, 2.67)))   # 12 colunas (spec 04)


# ---------------------------------------------------------------------------
# Grupo 2 — Ranking de vendedores
# ---------------------------------------------------------------------------

def _vendedores(ranking: pd.DataFrame, descontos: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por vendedor (id) com vendas, ticket e desconto."""
    dados = ranking.copy()
    dados["faturamento"] = dados["faturamento"].astype(float)
    dados["quantidade"] = dados["quantidade"].astype(int)
    dados["unidade"] = dados["concessionaria"].map(rotulo_curto_concessionaria)
    dados["rotulo"] = _rotulos_vendedores(dados)
    dados["ticket_medio"] = [
        razao(f, q) if q > 0 else None for f, q in zip(dados["faturamento"], dados["quantidade"])
    ]
    colunas_desconto = ["id_vendedores", "desconto_medio", "desconto_percentual_medio"]
    dados = dados.merge(descontos[colunas_desconto], on="id_vendedores", how="left")
    for coluna in ("ticket_medio", "desconto_medio", "desconto_percentual_medio"):
        dados[coluna] = pd.to_numeric(dados[coluna], errors="coerce").astype(float)
    return dados


def _subtitulo_ranking(total: int, rotulo_unidade: str) -> str:
    if total == 1:
        return f"O único vendedor de {rotulo_unidade}, com vendas, ticket e desconto."
    if total <= TOP_VENDEDORES:
        return (
            f"Os {total} vendedores de {rotulo_unidade}, inclusive os sem venda no período."
        )
    return (
        f"Os {TOP_VENDEDORES} primeiros no gráfico; a tabela traz todos os {total} "
        f"vendedores de {rotulo_unidade}, inclusive os sem venda."
    )


def _grupo_ranking(vendedores: pd.DataFrame, rotulo_unidade: str) -> None:
    with painel.grupo(
        "ranking", "Ranking de vendedores: quem mais vende?",
        _subtitulo_ranking(len(vendedores), rotulo_unidade),
    ):
        ordem = st.segmented_control(
            "Ordenar por", [FATURAMENTO, VEICULOS], default=FATURAMENTO,
            required=True, key="com_ordem",
        )
        coluna, formato = (
            ("quantidade", g.INTEIRO) if ordem == VEICULOS else ("faturamento", g.MOEDA)
        )
        dados = vendedores.sort_values(
            [coluna, "faturamento"], ascending=False
        ).reset_index(drop=True)
        topo = dados[dados[coluna] > 0].head(TOP_VENDEDORES)
        esquerda, direita = st.columns(LADO_A_LADO, gap="large")
        with esquerda:
            if topo.empty:
                painel.vazio()
            else:
                outra = (
                    topo["quantidade"].map(lambda q: f"{formatar_inteiro(q)} veículos")
                    if coluna == "faturamento"
                    else topo["faturamento"].map(formatar_moeda_compacta)
                )
                detalhes = [
                    f"<br>{o} · ticket {formatar_moeda_compacta(t)}"
                    for o, t in zip(outra, topo["ticket_medio"].fillna(0))
                ]
                fig = g.barras_ranking(topo["rotulo"], topo[coluna], formato, detalhes=detalhes)
                painel.grafico(fig, "com_ranking")
        with direita:
            painel.tabela(
                _tabela(dados, (
                    "vendedor", "unidade", "faturamento", "quantidade", "ticket_medio",
                    "desconto_percentual_medio",
                )),
                FORMATOS,
                # Mesma altura do gráfico; com poucas linhas, a tabela encolhe.
                altura=g.altura_barras(min(len(dados), TOP_VENDEDORES)) + 28,
                chave="com_tab_ranking",
            )


# ---------------------------------------------------------------------------
# Grupo 3 — Modelos (donut top 4 + Outros)
# ---------------------------------------------------------------------------

def _grupo_modelos(modelos: pd.DataFrame, veiculos: pd.DataFrame) -> None:
    with painel.grupo(
        "modelos", "Modelos: o que mais sai?",
        f"Participação nas unidades vendidas: os {TOP_MODELOS} primeiros e \"Outros\".",
    ):
        dados = modelos.copy()
        dados["quantidade"] = dados["quantidade"].astype(int)
        dados["faturamento"] = dados["faturamento"].astype(float)
        total = int(dados["quantidade"].sum())
        if total == 0:
            painel.vazio()
            return
        aba_grafico, aba_tabela = st.tabs(["Gráfico", "Tabela"])
        with aba_grafico:
            fatias = top_n_com_outros(
                dados, "modelo", "quantidade", n=TOP_MODELOS, colunas_soma=("faturamento",)
            )
            # A cor segue o modelo (ordem fixa do catálogo), nunca a posição no ranking.
            cores_modelo = mapa_de_cores(list(veiculos["nome"]), ORDEM_SERIES)
            cores = [
                C.outros if nome == ROTULO_OUTROS else cores_modelo.get(nome, C.outros)
                for nome in fatias["modelo"]
            ]
            detalhes = [
                f"{formatar_inteiro(q)} unidades · {formatar_moeda_compacta(f)}"
                for q, f in zip(fatias["quantidade"], fatias["faturamento"])
            ]
            fig = g.donut(
                fatias["modelo"], fatias["quantidade"], cores,
                centro_valor=formatar_inteiro(total), centro_rotulo="veículos",
                detalhes=detalhes,
            )
            painel.grafico(fig, "com_modelos")
        with aba_tabela:
            dados["participacao"] = participacao(dados["quantidade"])
            painel.tabela(
                _tabela(dados.sort_values("quantidade", ascending=False), (
                    "modelo", "tipo", "quantidade", "participacao", "faturamento",
                )).rename(columns={VEICULOS: "Unidades"}),
                {**FORMATOS, "Unidades": formatar_inteiro},
                chave="com_tab_modelos",
            )


# ---------------------------------------------------------------------------
# Grupo 4 — Desconto por vendedor (barras divergentes)
# ---------------------------------------------------------------------------

def _grupo_desconto(vendedores: pd.DataFrame) -> None:
    with painel.grupo(
        "desconto", "Desconto: onde está concentrado?",
        f"Desconto médio em % do preço de tabela: os {TOP_DESCONTOS} maiores e todo "
        "vendedor que vendeu acima da tabela.",
    ):
        com_venda = vendedores[vendedores["quantidade"] > 0].dropna(
            subset=["desconto_percentual_medio"]
        )
        if com_venda.empty:
            painel.vazio()
            return
        ordenado = com_venda.sort_values("desconto_percentual_medio", ascending=False)
        acima_tabela = ordenado[ordenado["desconto_percentual_medio"] < 0]
        selecao = ordenado.head(TOP_DESCONTOS).index.union(acima_tabela.index)
        destaque = ordenado.loc[ordenado.index.isin(selecao)]
        aba_grafico, aba_tabela = st.tabs(["Gráfico", "Tabela"])
        with aba_grafico:
            if acima_tabela.empty:
                st.html(ui.nota("Nenhum vendedor vendeu acima do preço de tabela no período."))
            detalhes = [
                f"<br>{formatar_moeda(d)} por veículo · {formatar_inteiro(q)} veículos"
                for d, q in zip(destaque["desconto_medio"], destaque["quantidade"])
            ]
            fig = g.barras_divergentes(
                destaque["rotulo"], destaque["desconto_percentual_medio"], g.PERCENTUAL,
                nome_positivo="Desconto (abaixo da tabela)", nome_negativo="Acima da tabela",
                detalhes=detalhes,
            )
            painel.grafico(fig, "com_desconto")
        with aba_tabela:
            painel.tabela(
                _tabela(ordenado, (
                    "vendedor", "unidade", "desconto_percentual_medio", "desconto_medio",
                    "quantidade",
                )),
                FORMATOS, chave="com_tab_desconto",
            )


# ---------------------------------------------------------------------------
# Grupo 5 — Comparação entre concessionárias (sempre todas)
# ---------------------------------------------------------------------------

def _grupo_unidades(comparacao: pd.DataFrame, id_concessionaria: int | None) -> None:
    with painel.grupo(
        "unidades", "Concessionárias: como as unidades se comparam?",
        f"Todas as {len(comparacao)} unidades, independentemente do filtro; a unidade "
        "filtrada aparece em destaque. A linha tracejada é a média das unidades com venda.",
    ):
        escolha = st.segmented_control(
            "Comparar por", list(INDICADORES_UNIDADE), default=FATURAMENTO,
            required=True, key="com_comparar",
        )
        coluna, formato = INDICADORES_UNIDADE[escolha or FATURAMENTO]
        dados = comparacao.copy()
        dados["quantidade"] = dados["quantidade"].astype(int)
        for col in ("faturamento", *_POR_VENDA):
            dados[col] = dados[col].astype(float)
        dados.loc[dados["quantidade"] == 0, list(_POR_VENDA)] = float("nan")
        dados["unidade"] = dados["concessionaria"].map(rotulo_curto_concessionaria)
        dados = dados.sort_values(coluna, ascending=False, na_position="last")
        dados = dados.reset_index(drop=True)

        valores = dados[coluna].fillna(0)
        if float(valores.abs().sum()) == 0:
            painel.vazio()
            return
        # Ticket e desconto só existem com venda: a média ignora unidades sem venda.
        com_venda = dados["quantidade"] > 0
        base_media = dados.loc[com_venda, coluna] if coluna in _POR_VENDA else dados[coluna]
        destaque = None
        if id_concessionaria is not None:
            selecionada = dados.loc[dados["id_concessionarias"] == id_concessionaria, "unidade"]
            destaque = set(selecionada)
        detalhes = [
            "<br>sem venda no período" if q == 0
            else (
                f"<br>{formatar_inteiro(q)} veículos · ticket {formatar_moeda_compacta(t)} · "
                f"desconto {_percentual(d)}"
            )
            for q, t, d in zip(
                dados["quantidade"], dados["ticket_medio"], dados["desconto_percentual_medio"]
            )
        ]
        esquerda, direita = st.columns(LADO_A_LADO, gap="large")
        with esquerda:
            fig = g.barras_ranking(
                dados["unidade"], valores, formato, detalhes=detalhes, destaque=destaque,
                media=float(base_media.mean()), rotulo_media="Média das unidades",
            )
            painel.grafico(fig, "com_unidades")
        with direita:
            painel.tabela(
                _tabela(dados, (
                    "unidade", "faturamento", "quantidade", "ticket_medio",
                    "desconto_medio", "desconto_percentual_medio",
                )),
                FORMATOS, altura=g.altura_barras(len(dados)), chave="com_tab_unidades",
            )


# ---------------------------------------------------------------------------
# Página
# ---------------------------------------------------------------------------

def render() -> None:
    painel.preparar_pagina()
    hoje = date.today()
    painel.cabecalho(
        titulo="Análise Comercial",
        proposito=PROPOSITO_COMERCIAL,
        responsavel="Fernanda Alves (Gerente Comercial)",
        dono_dados="Bruno Tavares (CIO)",
        como_ler=COMO_LER_COMERCIAL,
    )
    try:
        concessionarias = listar_concessionarias()
    except DatabaseConnectionError as exc:
        painel.erro(exc)
        return

    filtros = painel.barra_filtros("com", hoje=hoje, concessionarias=concessionarias)
    periodo, id_c = filtros.periodo, filtros.id_concessionaria
    inicio, fim = periodo.inicio, periodo.fim
    try:
        resumo = resumo_comercial_periodo(inicio, fim, id_c)
        resumo_cmp = resumo_comercial_periodo(
            periodo.inicio_comparacao, periodo.fim_comparacao, id_c
        )
        ranking = ranking_vendedores_periodo(inicio, fim, id_c)
        descontos = desconto_medio_por_vendedor_periodo(inicio, fim, id_c)
        modelos = modelos_mais_vendidos_periodo(inicio, fim, id_c)
        veiculos = listar_veiculos()
        comparacao = comparacao_comercial_concessionarias_periodo(inicio, fim)
    except DatabaseConnectionError as exc:
        painel.erro(exc)
        return

    unidade = (
        rotulo_curto_concessionaria(filtros.concessionaria) if filtros.concessionaria else None
    )
    painel.linha_status(
        periodo, "a cada 15 min", extra=(("Unidade", unidade or "Todas as unidades"),)
    )

    vendedores = _vendedores(ranking, descontos)
    _grupo_indicadores(periodo, resumo, resumo_cmp)
    _grupo_ranking(vendedores, unidade or "todas as unidades")
    esquerda, direita = st.columns(2, gap="medium")
    with esquerda:
        _grupo_modelos(modelos, veiculos)
    with direita:
        _grupo_desconto(vendedores)
    _grupo_unidades(comparacao, id_c)
    st.html(ui.nota(
        "Funil de vendas (leads, test-drives, propostas) e estoque do pátio não aparecem "
        "porque esses dados não existem no banco.",
        "Fora do escopo:",
    ))
