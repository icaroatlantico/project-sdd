"""Gráficos Plotly do design system NovaDrive (spec 04) — regras do skill dataviz.

Regras aplicadas em todos os construtores:
- Um único eixo de valores (nunca eixo duplo), começando em zero nas barras.
- Grade hairline sólida e recessiva só no eixo de valores; sem 3D.
- Barras <= 24px, ponta com 4px de raio, 2px de "respiro" entre marcas;
  linha de 2px, marcadores de 8px com anel na cor da superfície.
- Texto (eixos, rótulos, anotações) em tinta de texto, nunca na cor da série.
- Rótulo direto seletivo (líder/pico), referência tracejada com nome e valor.
- Formato pt-BR (separadores ",."; R$ compacto nos eixos; valor cheio no hover).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import date

import plotly.graph_objects as go

from src.formatacao import (
    formatar_inteiro,
    formatar_moeda,
    formatar_moeda_compacta,
    formatar_numero_compacto,
    formatar_percentual,
)
from src.ui.tokens import COMPONENTE, ESCALA
from src.ui.tokens import CORES_SEMANTICAS as C

MOEDA = "moeda"
INTEIRO = "inteiro"
PERCENTUAL = "percentual"

# Config do st.plotly_chart: sem barra de ferramentas, zoom ou arraste.
CONFIG = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "showTips": False,
    "responsive": True,
}

_TRACO_REFERENCIA = "6px,4px"
_ESPESSURA_BARRA = COMPONENTE.barra_espessura_max - 2   # 22px <= 24px
_BARGAP = 1 - _ESPESSURA_BARRA / COMPONENTE.barra_passo


# ---------------------------------------------------------------------------
# Formatação de valores e eixos
# ---------------------------------------------------------------------------

def formatar_valor(valor: float, formato: str) -> str:
    """Valor completo (hover, tabela, rótulo direto)."""
    if formato == MOEDA:
        return formatar_moeda(valor)
    if formato == PERCENTUAL:
        return formatar_percentual(valor, com_sinal=False, casas=2)
    return formatar_inteiro(valor)


def formatar_valor_curto(valor: float, formato: str) -> str:
    """Valor compacto (rótulo de eixo e rótulo direto)."""
    if formato == MOEDA:
        return formatar_moeda_compacta(valor)
    if formato == PERCENTUAL:
        casas = 0 if abs(valor) >= 0.1 or valor == 0 else 1
        return formatar_percentual(valor, com_sinal=False, casas=casas)
    return formatar_numero_compacto(valor)


def passo_bonito(amplitude: float, divisoes: int = 4) -> float:
    """Passo "redondo" (1, 2, 2,5, 5 × 10^n) para ~`divisoes` intervalos."""
    if amplitude <= 0:
        return 1.0
    bruto = amplitude / divisoes
    base = 10 ** math.floor(math.log10(bruto))
    for mult in (1, 2, 2.5, 5, 10):
        if bruto <= mult * base:
            return mult * base
    return 10 * base


def ticks_valores(
    minimo: float, maximo: float, formato: str, divisoes: int = 4
) -> tuple[list[float], list[str]]:
    """Ticks redondos cobrindo [minimo, maximo], com rótulos pt-BR compactos."""
    minimo = min(0.0, minimo)
    maximo = max(0.0, maximo)
    if minimo == maximo:
        maximo = 1.0 if formato != PERCENTUAL else 0.01
    passo = passo_bonito(maximo - minimo, divisoes)
    inicio = math.floor(minimo / passo) * passo
    fim = math.ceil(maximo / passo) * passo
    valores: list[float] = []
    atual = inicio
    while atual <= fim + passo / 1000:
        valores.append(round(atual, 10))
        atual += passo
    return valores, [formatar_valor_curto(v, formato) for v in valores]


def escala_justa(
    minimo: float, maximo: float, formato: str, divisoes: int = 3
) -> tuple[list[float], list[str], list[float]]:
    """Ticks redondos só dentro de [minimo, maximo] e a faixa do eixo.

    O eixo termina no dado (já com a folga de quem chama), não no próximo tick
    redondo: com poucas divisões isso deixava até metade da largura vazia.
    """
    minimo = min(0.0, minimo)
    maximo = max(0.0, maximo)
    valores, rotulos = ticks_valores(minimo, maximo, formato, divisoes)
    if minimo == maximo:
        return valores, rotulos, [valores[0], valores[-1]]
    folga = (maximo - minimo) / 1000
    pares = [(v, r) for v, r in zip(valores, rotulos) if minimo - folga <= v <= maximo + folga]
    return [v for v, _ in pares], [r for _, r in pares], [minimo, maximo]


def _layout_base(fig: go.Figure, altura: int) -> go.Figure:
    fig.update_layout(
        template="none",
        height=altura,
        autosize=True,
        separators=",.",
        font=dict(family=ESCALA.fonte_ui, size=12.5, color=C.texto_secundario),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=4, r=12, t=28, b=8),
        hoverlabel=dict(
            bgcolor=C.superficie,
            bordercolor=C.eixo,
            font=dict(family=ESCALA.fonte_ui, size=13, color=C.texto_primario),
            align="left",
        ),
        showlegend=False,
        dragmode=False,
    )
    return fig


def _eixo_valores(**extra) -> dict:
    eixo = dict(
        showgrid=True, gridcolor=C.grid, gridwidth=1, zeroline=False,
        showline=False, ticks="", tickfont=dict(color=C.texto_secundario), tickangle=0,
        fixedrange=True, automargin=True,
    )
    eixo.update(extra)
    return eixo


def _eixo_categorias(**extra) -> dict:
    eixo = dict(
        showgrid=False, zeroline=False, showline=True, linecolor=C.eixo,
        linewidth=1, ticks="", tickfont=dict(color=C.texto_primario, size=12.5),
        fixedrange=True, automargin=True,
    )
    eixo.update(extra)
    return eixo


# ---------------------------------------------------------------------------
# Tendência (linha + área)
# ---------------------------------------------------------------------------

def linha_tendencia(
    dias: Sequence[date],
    valores: Sequence[float],
    formato: str,
    nome: str,
    media: float | None = None,
    altura: int = 320,
) -> go.Figure:
    """Série diária: linha 2px + área ~10%, crosshair unificado, média tracejada."""
    valores = [float(v) for v in valores]
    fig = go.Figure(
        go.Scatter(
            x=list(dias),
            y=valores,
            name=nome,
            mode="lines+markers" if len(valores) <= 45 else "lines",
            line=dict(color=C.serie_1, width=COMPONENTE.linha_largura),
            marker=dict(
                size=COMPONENTE.marcador_tamanho, color=C.serie_1,
                line=dict(color=C.superficie, width=2),
            ),
            fill="tozeroy",
            fillcolor=C.wash_marca,
            customdata=[formatar_valor(v, formato) for v in valores],
            hovertemplate=f"<b>%{{customdata}}</b>  {nome}<extra></extra>",
        )
    )
    _layout_base(fig, altura)
    maximo = max(valores) if valores else 0
    tickvals, ticktext = ticks_valores(0, maximo * 1.12, formato)
    fig.update_layout(
        hovermode="x unified",
        xaxis=dict(
            type="date", tickformat="%d/%m", hoverformat="%d/%m/%Y",
            showgrid=False, zeroline=False, showline=True, linecolor=C.eixo, ticks="",
            tickfont=dict(color=C.texto_secundario), fixedrange=True, automargin=True,
            showspikes=True, spikemode="across", spikesnap="data",
            spikethickness=1, spikecolor=C.eixo, spikedash="solid",
        ),
        yaxis=_eixo_valores(tickvals=tickvals, ticktext=ticktext, range=[0, tickvals[-1]]),
    )
    if media is not None and maximo > 0:
        fig.add_hline(
            y=media,
            line=dict(color=C.texto_secundario, width=1.5, dash=_TRACO_REFERENCIA),
            annotation_text=f"Média diária: {formatar_valor_curto(media, formato)}",
            annotation_position="top left",
            annotation_font=dict(size=12, color=C.texto_secundario),
        )
    if maximo > 0:
        i_pico = valores.index(maximo)
        fig.add_annotation(
            x=list(dias)[i_pico], y=maximo, yshift=12, showarrow=False,
            text=f"Pico: {formatar_valor_curto(maximo, formato)}",
            font=dict(size=12, color=C.texto_primario),
        )
    return fig


# ---------------------------------------------------------------------------
# Barras ranqueadas (comparação de categorias)
# ---------------------------------------------------------------------------

def altura_barras(n: int) -> int:
    """Altura que mantém cada barra <= 24px (passo fixo por categoria).

    Sem altura mínima: com poucas categorias o gráfico fica baixo, em vez de
    engordar as barras (regra de marca fina do skill dataviz).
    """
    return max(1, n) * COMPONENTE.barra_passo + 64


def barras_ranking(
    rotulos: Sequence[str],
    valores: Sequence[float],
    formato: str,
    *,
    detalhes: Sequence[str] | None = None,
    destaque: set[str] | None = None,
    media: float | None = None,
    rotulo_media: str = "Média",
) -> go.Figure:
    """Barras horizontais, maior no topo, uma cor (ou ênfase na seleção).

    `destaque`: rótulos em `serie_1`; os demais ficam em `outros` (cinza).
    `detalhes`: texto extra por barra para o hover (ex.: veículos, ticket).
    """
    rotulos = list(rotulos)
    valores = [float(v) for v in valores]
    cores = [
        C.serie_1 if (destaque is None or r in destaque) else C.outros for r in rotulos
    ]
    textos = [formatar_valor(v, formato) for v in valores]
    extra = list(detalhes) if detalhes is not None else [""] * len(rotulos)
    fig = go.Figure(
        go.Bar(
            x=valores,
            y=rotulos,
            orientation="h",
            marker=dict(color=cores, cornerradius=4, line=dict(width=0)),
            customdata=list(zip(textos, extra)),
            hovertemplate="<b>%{customdata[0]}</b><br>%{y}%{customdata[1]}<extra></extra>",
        )
    )
    maximo = max(valores) if valores else 0
    com_media = media is not None and maximo > 0
    # O rótulo da média vai na base (o eixo de valores fica no topo): +28px.
    _layout_base(fig, altura_barras(len(rotulos)) + (28 if com_media else 0))
    # Margem direita para o rótulo direto do líder caber mesmo em tela estreita.
    fig.update_layout(margin=dict(r=64, b=32 if com_media else 8))
    # Duas divisões: o ranking fica em 4 ou 5 de 12 colunas (rótulos sem colidir).
    tickvals, ticktext, faixa = escala_justa(0, maximo * 1.18, formato, divisoes=2)
    fig.update_layout(
        hovermode="closest",
        bargap=_BARGAP,
        xaxis=_eixo_valores(tickvals=tickvals, ticktext=ticktext, range=faixa, side="top"),
        yaxis=_eixo_categorias(autorange="reversed"),
    )
    if com_media:
        fig.add_vline(
            x=media,
            line=dict(color=C.texto_secundario, width=1.5, dash=_TRACO_REFERENCIA),
        )
        # Centralizado sob a linha; perto da borda direita, alinhado à direita (não corta).
        lado = "center" if media <= 0.6 * faixa[1] else "right"
        fig.add_annotation(
            x=media, y=0, yref="paper", yanchor="top", xanchor=lado, yshift=-6,
            showarrow=False, text=f"{rotulo_media}: {formatar_valor_curto(media, formato)}",
            font=dict(size=12, color=C.texto_secundario),
        )
    # Rótulo direto seletivo: o líder e as barras em destaque.
    rotular = {0} if valores else set()
    if destaque:
        rotular |= {i for i, r in enumerate(rotulos) if r in destaque}
    for i in sorted(rotular):
        if valores[i] <= 0:
            continue
        fig.add_annotation(
            x=valores[i], y=rotulos[i], xanchor="left", xshift=6, showarrow=False,
            text=formatar_valor_curto(valores[i], formato),
            font=dict(size=12, color=C.texto_primario),
        )
    return fig


# ---------------------------------------------------------------------------
# Participação (donut <= 5 fatias)
# ---------------------------------------------------------------------------

MAX_FATIAS = 5


def donut(
    nomes: Sequence[str],
    valores: Sequence[float],
    cores: Sequence[str],
    centro_valor: str,
    centro_rotulo: str,
    detalhes: Sequence[str] | None = None,
    altura: int = 360,
) -> go.Figure:
    """Donut de participação com no máximo 5 fatias e rótulo direto (nome + %).

    Quem chama dobra o excedente em "Outros" (`analise.top_n_com_outros`).
    """
    if len(nomes) > MAX_FATIAS:
        raise ValueError(f"Donut aceita no máximo {MAX_FATIAS} fatias (recebeu {len(nomes)}).")
    extra = list(detalhes) if detalhes is not None else [""] * len(nomes)
    fig = go.Figure(
        go.Pie(
            labels=list(nomes),
            values=[float(v) for v in valores],
            hole=0.64,
            sort=False,
            direction="clockwise",
            rotation=90,
            marker=dict(colors=list(cores), line=dict(color=C.superficie, width=2)),
            texttemplate="<b>%{label}</b><br>%{percent:.1%}",
            textposition="outside",
            textfont=dict(color=C.texto_primario, size=12.5, family=ESCALA.fonte_ui),
            customdata=extra,
            hovertemplate="<b>%{label}</b><br>%{customdata}<extra></extra>",
            automargin=True,
        )
    )
    _layout_base(fig, altura)
    fig.update_layout(
        margin=dict(l=24, r=24, t=24, b=24),
        annotations=[
            dict(
                text=(
                    f"<span style='font-size:26px;font-weight:700'>{centro_valor}</span>"
                    f"<br><span style='font-size:12.5px'>{centro_rotulo}</span>"
                ),
                x=0.5, y=0.5, showarrow=False,
                font=dict(color=C.texto_primario, family=ESCALA.fonte_ui),
            )
        ],
    )
    return fig


# ---------------------------------------------------------------------------
# Polaridade (barras divergentes centradas em zero)
# ---------------------------------------------------------------------------

def barras_divergentes(
    rotulos: Sequence[str],
    valores: Sequence[float],
    formato: str,
    *,
    nome_positivo: str,
    nome_negativo: str,
    detalhes: Sequence[str] | None = None,
) -> go.Figure:
    """Barras horizontais a partir de zero: positivo em azul, negativo em vermelho.

    Legenda só quando os dois sinais aparecem (uma série não precisa de legenda).
    """
    rotulos = list(rotulos)
    valores = [float(v) for v in valores]
    extra = list(detalhes) if detalhes is not None else [""] * len(rotulos)
    fig = go.Figure()
    sinais = (
        (nome_positivo, C.divergente_positivo, lambda v: v >= 0),
        (nome_negativo, C.divergente_negativo, lambda v: v < 0),
    )
    presentes = 0
    for nome, cor, filtro in sinais:
        idx = [i for i, v in enumerate(valores) if filtro(v)]
        if not idx:
            continue
        presentes += 1
        fig.add_trace(
            go.Bar(
                x=[valores[i] for i in idx],
                y=[rotulos[i] for i in idx],
                orientation="h",
                name=nome,
                marker=dict(color=cor, cornerradius=4, line=dict(width=0)),
                customdata=[(formatar_valor(valores[i], formato), extra[i]) for i in idx],
                hovertemplate="<b>%{customdata[0]}</b><br>%{y}%{customdata[1]}<extra></extra>",
            )
        )
    _layout_base(fig, altura_barras(len(rotulos)) + (28 if presentes > 1 else 0))
    minimo = min(valores + [0.0])
    maximo = max(valores + [0.0])
    tickvals, ticktext, faixa = escala_justa(minimo * 1.15, maximo * 1.15, formato)
    fig.update_layout(
        hovermode="closest",
        bargap=_BARGAP,
        barmode="overlay",
        showlegend=presentes > 1,
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", font=dict(size=12)),
        xaxis=_eixo_valores(
            tickvals=tickvals, ticktext=ticktext, range=faixa,
            zeroline=True, zerolinecolor=C.eixo, zerolinewidth=1, side="top",
        ),
        yaxis=_eixo_categorias(
            autorange="reversed", categoryorder="array", categoryarray=rotulos, showline=False,
        ),
    )
    return fig
