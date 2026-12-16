"""Dashboard Executivo (spec 02) — visão consolidada de vendas para o CEO.

Layout (skill dataviz): hero numbers -> trends -> breakdowns.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.database import DatabaseConnectionError
from src.formatacao import formatar_moeda, formatar_percentual
from src.projecao import calcular_run_rate
from src.queries import (
    evolucao_diaria_periodo,
    faturamento_por_estado_periodo,
    resumo_vendas_periodo,
    vendas_por_concessionaria_periodo,
)
from src.ui.componentes import css_base, stat_tile
from src.ui.tema_graficos import aplicar_tema
from src.ui.tokens import CORES_SEMANTICAS as C

st.set_page_config(page_title="NovaDrive — Dashboard Executivo", layout="wide")

# CSS do design system (uma injeção por página).
st.markdown(css_base(), unsafe_allow_html=True)

st.title("Dashboard Executivo")
st.caption(
    "Visão consolidada de vendas entre concessionárias — período, evolução e "
    "comparação por unidade e estado."
)

# ---------------------------------------------------------------------------
# Filtros (sidebar)
# ---------------------------------------------------------------------------

hoje = date.today()
inicio_mes_atual = hoje.replace(day=1)


def _datas_quick_pick(quick: str) -> tuple[date, date]:
    if quick == "Mês atual":
        return inicio_mes_atual, hoje
    if quick == "7 dias":
        return hoje - timedelta(days=6), hoje
    if quick == "30 dias":
        return hoje - timedelta(days=29), hoje
    return inicio_mes_atual, hoje  # "Personalizado" (usa o date_input abaixo)


st.sidebar.markdown("### Filtros")
quick_pick = st.sidebar.radio(
    "Período",
    ["Mês atual", "7 dias", "30 dias", "Personalizado"],
    horizontal=False,
    index=0,
    help="Atalhos de período. Use 'Personalizado' para escolher datas no campo abaixo.",
)

if quick_pick == "Personalizado":
    if "periodo_custom" not in st.session_state:
        st.session_state["periodo_custom"] = (inicio_mes_atual, hoje)
    periodo = st.sidebar.date_input(
        "Período",
        value=st.session_state["periodo_custom"],
        max_value=hoje,
    )
    if "periodo_custom" not in st.session_state or isinstance(periodo, tuple) and len(periodo) == 2:
        st.session_state["periodo_custom"] = periodo
else:
    # Quick-picks derivam as datas diretamente (o date_input fica oculto).
    periodo = _datas_quick_pick(quick_pick)

if not isinstance(periodo, tuple) or len(periodo) != 2:
    st.sidebar.info("Selecione a data final do período.")
    st.stop()
data_inicio, data_fim = periodo

if data_inicio > data_fim:
    st.sidebar.error("A data inicial não pode ser maior que a final.")
    st.stop()

# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------

try:
    resumo = resumo_vendas_periodo(data_inicio, data_fim)
    evolucao = evolucao_diaria_periodo(data_inicio, data_fim)
    por_concessionaria = vendas_por_concessionaria_periodo(data_inicio, data_fim)
    por_estado = faturamento_por_estado_periodo(data_inicio, data_fim)
except DatabaseConnectionError as exc:
    st.error(str(exc))
    st.stop()

faturamento_total = float(resumo["faturamento_total"].iloc[0])
quantidade_total = int(resumo["quantidade"].iloc[0])
ticket_medio = float(resumo["ticket_medio"].iloc[0])

# Período anterior de mesma duração — para delta dos KPIs.
duracao = (data_fim - data_inicio).days + 1
fim_anterior = data_inicio - timedelta(days=1)
inicio_anterior = fim_anterior - timedelta(days=duracao - 1)
deltas: dict[str, float | None] = {"faturamento": None, "quantidade": None, "ticket": None}
try:
    resumo_anterior = resumo_vendas_periodo(inicio_anterior, fim_anterior)
    fat_ant = float(resumo_anterior["faturamento_total"].iloc[0])
    qtd_ant = int(resumo_anterior["quantidade"].iloc[0])
    ticket_ant = float(resumo_anterior["ticket_medio"].iloc[0])
    if fat_ant > 0:
        deltas["faturamento"] = (faturamento_total - fat_ant) / fat_ant
    if qtd_ant > 0:
        deltas["quantidade"] = (quantidade_total - qtd_ant) / qtd_ant
    if ticket_ant > 0:
        deltas["ticket"] = (ticket_medio - ticket_ant) / ticket_ant
except DatabaseConnectionError:
    pass  # sem período anterior comparável: KPIs sem delta


# ---------------------------------------------------------------------------
# KPIs (hero numbers)
# ---------------------------------------------------------------------------

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        stat_tile("Faturamento total", formatar_moeda(faturamento_total), deltas["faturamento"]),
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        stat_tile("Veículos vendidos", f"{quantidade_total:,}".replace(",", "."), deltas["quantidade"]),
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        stat_tile("Ticket médio", formatar_moeda(ticket_medio), deltas["ticket"]),
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Projeção run-rate (só para mês corrente) — estimativa simples, com ressalva
# ---------------------------------------------------------------------------

if data_inicio.year == hoje.year and data_inicio.month == hoje.month and data_fim >= inicio_mes_atual:
    try:
        resumo_mes_atual = resumo_vendas_periodo(inicio_mes_atual, hoje)
        valor_vendido_ate_hoje = float(resumo_mes_atual["faturamento_total"].iloc[0])
        dias_no_mes = calendar.monthrange(hoje.year, hoje.month)[1]
        run_rate = calcular_run_rate(valor_vendido_ate_hoje, hoje.day, dias_no_mes)
        st.markdown(
            stat_tile(
                "Projeção de fechamento do mês",
                formatar_moeda(run_rate),
                nota="Estimativa simples de run-rate — não é uma previsão estatística.",
            ),
            unsafe_allow_html=True,
        )
    except DatabaseConnectionError as exc:
        st.warning(f"Não foi possível calcular a projeção do mês: {exc}")

# ---------------------------------------------------------------------------
# Evolução diária (trends)
# ---------------------------------------------------------------------------

st.markdown("## Evolução no período")
metrica_evolucao = st.radio(
    "Métrica",
    ["Faturamento", "Quantidade"],
    horizontal=True,
    label_visibility="collapsed",
)

if evolucao.empty:
    st.info("Nenhuma venda no período selecionado.")
else:
    coluna = "faturamento" if metrica_evolucao == "Faturamento" else "quantidade"
    rotulo = "Faturamento" if metrica_evolucao == "Faturamento" else "Quantidade vendida"
    fig_evolucao = go.Figure()
    fig_evolucao.add_trace(
        go.Scatter(
            x=evolucao["dia"],
            y=evolucao[coluna],
            mode="lines+markers" if len(evolucao) <= 60 else "lines",
            line=dict(width=2),
            marker=dict(size=8),
            name=rotulo,
            hovertemplate="%{x}<br>" + rotulo + ": %{y}<extra></extra>",
        )
    )
    fig_evolucao = aplicar_tema(fig_evolucao)
    st.plotly_chart(fig_evolucao, width="stretch")

# ---------------------------------------------------------------------------
# Comparação entre concessionárias (breakdown)
# ---------------------------------------------------------------------------

st.markdown("## Comparação entre concessionárias")
if por_concessionaria.empty:
    st.info("Nenhuma concessionária cadastrada.")
else:
    df_conc = por_concessionaria.sort_values("faturamento", ascending=True)
    fig_conc = go.Figure()
    fig_conc.add_trace(
        go.Bar(
            x=df_conc["faturamento"],
            y=df_conc["concessionaria"],
            orientation="h",
            marker=dict(
                color=C.serie_1,
                line=dict(width=0),
            ),
            hovertemplate="%{y}<br>Faturamento: %{x}<extra></extra>",
        )
    )
    # Rótulo direto seletivo: apenas a concessionária líder.
    lider = por_concessionaria.iloc[0]
    fig_conc.add_annotation(
        x=float(lider["faturamento"]),
        y=str(lider["concessionaria"]),
        text=formatar_moeda(float(lider["faturamento"])),
        showarrow=False,
        xanchor="left",
        xshift=6,
        font=dict(size=12, color=C.texto_secundario),
    )
    fig_conc.update_layout(yaxis=dict(categoryorder="total ascending"))
    fig_conc = aplicar_tema(fig_conc)
    st.plotly_chart(fig_conc, width="stretch")

# ---------------------------------------------------------------------------
# Comparação por estado (breakdown)
# ---------------------------------------------------------------------------

st.markdown("## Comparação por estado")
if por_estado.empty:
    st.info("Nenhuma venda no período selecionado.")
else:
    fig_estados = px.bar(
        por_estado,
        x="estado",
        y="faturamento",
        hover_data={"quantidade": True, "estado": False, "faturamento": True},
    )
    fig_estados.update_traces(
        marker=dict(color=C.serie_1, line=dict(width=0)),
        hovertemplate="%{x}<br>Faturamento: %{y}<br>Veículos: %{customdata[0]}<extra></extra>",
    )
    fig_estados = aplicar_tema(fig_estados)
    st.plotly_chart(fig_estados, width="stretch")
