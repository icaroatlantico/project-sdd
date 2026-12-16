"""Análise Comercial (spec 03) — ferramenta operacional para o time comercial."""

from __future__ import annotations

from datetime import date

import plotly.express as px
import streamlit as st

from src.database import DatabaseConnectionError
from src.formatacao import formatar_moeda, formatar_percentual
from src.queries import (
    comparacao_comercial_concessionarias_periodo,
    desconto_medio_por_vendedor_periodo,
    listar_concessionarias,
    modelos_mais_vendidos_periodo,
    ranking_vendedores_periodo,
    resumo_vendas_periodo,
)
from src.ui.componentes import css_base, chip, stat_tile
from src.ui.tema_graficos import aplicar_tema
from src.ui.tokens import CORES_SEMANTICAS as C
from src.ui.tokens import ORDEM_SERIES

st.set_page_config(page_title="NovaDrive — Análise Comercial", layout="wide")

st.markdown(css_base(), unsafe_allow_html=True)

st.title("Análise Comercial")
st.caption(
    "Ranking de vendedores, modelos mais vendidos e desconto praticado. "
    "Taxa de conversão de funil e veículos parados no pátio estão fora de escopo "
    "nesta versão: o banco não tem tabela de leads/visitas nem de estoque."
)

# ---------------------------------------------------------------------------
# Filtros (sidebar)
# ---------------------------------------------------------------------------

hoje = date.today()
inicio_mes_atual = hoje.replace(day=1)

st.sidebar.markdown("### Filtros")
periodo = st.sidebar.date_input(
    "Período",
    value=(inicio_mes_atual, hoje),
    max_value=hoje,
)
if not isinstance(periodo, tuple) or len(periodo) != 2:
    st.sidebar.info("Selecione a data final do período.")
    st.stop()
data_inicio, data_fim = periodo

try:
    concessionarias = listar_concessionarias()
except DatabaseConnectionError as exc:
    st.error(str(exc))
    st.stop()

opcoes_concessionaria = ["Todas"] + concessionarias["concessionaria"].tolist()
concessionaria_selecionada = st.sidebar.selectbox("Concessionária", opcoes_concessionaria)
if concessionaria_selecionada == "Todas":
    id_concessionaria = None
else:
    id_concessionaria = int(
        concessionarias.loc[
            concessionarias["concessionaria"] == concessionaria_selecionada,
            "id_concessionarias",
        ].iloc[0]
    )

# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------

try:
    ranking = ranking_vendedores_periodo(data_inicio, data_fim, id_concessionaria)
    modelos = modelos_mais_vendidos_periodo(data_inicio, data_fim, id_concessionaria)
    desconto = desconto_medio_por_vendedor_periodo(
        data_inicio, data_fim, id_concessionaria
    )
    comparacao = comparacao_comercial_concessionarias_periodo(data_inicio, data_fim)
    # Ticket médio geral do período (spec 03: "geral e por vendedor/
    # concessionária"). Filtro de concessionária também se aplica aqui.
    resumo_geral = resumo_vendas_periodo(data_inicio, data_fim)
except DatabaseConnectionError as exc:
    st.error(str(exc))
    st.stop()

if id_concessionaria is None:
    ticket_medio_geral = float(resumo_geral["ticket_medio"].iloc[0])
else:
    # Com concessionária filtrada, o ticket geral da rede não representaria a
    # seleção — recalcula a partir do ranking da unidade.
    fat_filtrado = float(ranking["faturamento"].sum())
    qtd_filtrado = int(ranking["quantidade"].sum())
    ticket_medio_geral = fat_filtrado / qtd_filtrado if qtd_filtrado > 0 else 0.0

st.markdown(
    stat_tile("Ticket médio geral do período", formatar_moeda(ticket_medio_geral)),
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="nd-root" style="height:12px;"></div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Ranking de vendedores
# ---------------------------------------------------------------------------

st.markdown("## Ranking de vendedores")

if ranking.empty:
    st.info("Nenhum vendedor cadastrado.")
else:
    ranking = ranking.copy()
    ranking["ticket_medio"] = (ranking["faturamento"] / ranking["quantidade"]).where(
        ranking["quantidade"] > 0, 0
    )
    ranking = ranking.reset_index(drop=True)
    ranking.index = ranking.index + 1  # posição no ranking (1-based)

    # Destaque top 3 com chips (identidade com label — nunca cor sozinha).
    # Apenas vendedores com vendas entram no pódio (LEFT JOIN traz zerados).
    pódio = ranking[ranking["faturamento"] > 0].head(3)
    chips_html = "".join(
        chip(
            f"#{pos} {linha['vendedor']} · {formatar_moeda(linha['faturamento'])}",
            cor=C.serie_1 if pos == 1 else C.texto_secundario,
        )
        for pos, (_, linha) in enumerate(pódio.iterrows(), start=1)
    )
    if chips_html:
        st.markdown(
            f'<div class="nd-root" style="display:flex;gap:8px;flex-wrap:wrap;'
            f'margin-bottom:12px;">{chips_html}</div>',
        unsafe_allow_html=True,
    )

    st.dataframe(
        ranking.rename(
            columns={
                "vendedor": "Vendedor",
                "concessionaria": "Concessionária",
                "faturamento": "Faturamento",
                "quantidade": "Veículos vendidos",
                "ticket_medio": "Ticket médio",
            }
        ).style.format(
            {
                "Faturamento": formatar_moeda,
                "Ticket médio": formatar_moeda,
            }
        ),
        width="stretch",
    )

# ---------------------------------------------------------------------------
# Modelos mais vendidos
# ---------------------------------------------------------------------------

st.markdown("## Modelos mais vendidos")

if modelos.empty:
    st.info("Nenhuma venda no período selecionado.")
else:
    # Pizza por decisão negociada da spec 03 ("por pedido da Gerente
    # Fernanda, para visualizar a particiação de cada modelo").
    # Categorias na ordem fixa de séries (nunca ciclar); 8+ modelos dobram
    # em "Outros" para não gerar hue fora da paleta.
    df_modelos = modelos.sort_values("quantidade", ascending=False)
    if len(df_modelos) > 8:
        top = df_modelos.head(7).copy()
        restante = df_modelos.iloc[7:]
        linha_outros = {
            "modelo": "Outros",
            "quantidade": int(restante["quantidade"].sum()),
            "faturamento": float(restante["faturamento"].sum()),
        }
        if "tipo" in df_modelos.columns:
            linha_outros["tipo"] = "—"
        df_modelos = top._append(linha_outros, ignore_index=True)
    fig_modelos = px.pie(
        df_modelos,
        values="quantidade",
        names="modelo",
        color_discrete_sequence=list(ORDEM_SERIES),
        hover_data=["faturamento"],
    )
    fig_modelos.update_traces(
        textinfo="percent",
        textfont=dict(color=C.texto_primario),
        hovertemplate="%{label}<br>Unidades: %{value}<extra></extra>",
    )
    fig_modelos = aplicar_tema(fig_modelos)
    st.plotly_chart(fig_modelos, width="stretch")

# ---------------------------------------------------------------------------
# Desconto médio por vendedor
# ---------------------------------------------------------------------------

st.markdown("## Desconto médio por vendedor")

if desconto.empty:
    st.info("Nenhuma venda no período selecionado.")
else:
    ha_acima_tabela = (desconto["desconto_medio"] < 0).any()
    if ha_acima_tabela:
        st.markdown(
            chip(
                "⚠ Inclui vendas acima do preço de tabela (desconto negativo) — "
                "exibidas, não escondidas",
                cor=C.atencao,
            ),
            unsafe_allow_html=True,
        )
    desconto = desconto.copy()
    desconto["desconto_medio"] = desconto["desconto_medio"].map(formatar_moeda)
    desconto["desconto_percentual_medio"] = desconto["desconto_percentual_medio"].map(
        lambda v: formatar_percentual(v, com_sinal=False)
    )
    st.dataframe(
        desconto.rename(
            columns={
                "vendedor": "Vendedor",
                "desconto_medio": "Desconto médio (R$)",
                "desconto_percentual_medio": "Desconto médio (%)",
            }
        ),
        width="stretch",
    )

# ---------------------------------------------------------------------------
# Comparação entre concessionárias
# ---------------------------------------------------------------------------

st.markdown("## Comparação entre concessionárias")

if comparacao.empty:
    st.info("Nenhuma concessionária cadastrada.")
else:
    st.dataframe(
        comparacao.rename(
            columns={
            "concessionaria": "Concessionária",
            "faturamento": "Faturamento",
            "quantidade": "Veículos vendidos",
            "ticket_medio": "Ticket médio",
            "desconto_medio": "Desconto médio",
        }
        ).style.format(
            {
                "Faturamento": formatar_moeda,
                "Ticket médio": formatar_moeda,
                "Desconto médio": formatar_moeda,
            }
        ),
        width="stretch",
    )
