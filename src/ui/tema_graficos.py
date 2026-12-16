"""Tema dos gráficos Plotly — aplica as regras do skill dataviz.

Regras aplicadas:
- Grid recessivo (hairline) sempre no EIXO DE VALORES: em barras verticais e
  linhas o grid fica no y; em barras horizontais o eixo de valores é o x, e o
  grid vai para lá (por-orientação, não uma regra fixa).
- Eixos discretos, uma única escala por eixo (nunca eixo duplo).
- Texto (valores, rótulos) sempre em tinta de texto — nunca na cor da série.
- Cores das séries na ordem fixa validada (tokens), nunca ciclar.
"""

from __future__ import annotations

import plotly.graph_objects as go

from src.ui.tokens import CORES_SEMANTICAS as C
from src.ui.tokens import ESCALA, ORDEM_SERIES


def _eixo_de_valores_e_x(fig: go.Figure) -> bool:
    """True quando a figura plota valores no eixo x (barras horizontais)."""
    for trace in fig.data:
        if getattr(trace, "orientation", None) == "h":
            return True
    return False


def aplicar_tema(fig: go.Figure) -> go.Figure:
    """Aplica o tema do design system a uma figura Plotly (mutação in place)."""
    grid = dict(
        gridcolor=C.grid,
        gridwidth=1,
        zeroline=False,
        showline=False,
        ticks="",
    )
    eixo_texto = dict(
        tickfont=dict(color=C.texto_secundario),
        title_font=dict(color=C.texto_secundario),
    )

    if _eixo_de_valores_e_x(fig):
        # Barras horizontais: valores no x -> grid no x, categorias no y limpas.
        eixo_valores, eixo_categorias = "x", "y"
    else:
        # Linhas e barras verticais: valores no y -> grid no y.
        eixo_valores, eixo_categorias = "y", "x"

    fig.update_layout(
        template="plotly_white",
        font=dict(
            family=ESCALA.fonte_ui,
            size=ESCALA.tamanho_corpo,
            color=C.texto_primario,
        ),
        title=dict(font=dict(size=ESCALA.tamanho_titulo, color=C.texto_primario)),
        colorway=list(ORDEM_SERIES),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=40, b=8),
        hoverlabel=dict(
            font=dict(family=ESCALA.fonte_ui, size=ESCALA.tamanho_corpo),
            bgcolor=C.superficie,
            bordercolor=C.eixo,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            x=0,
            font=dict(size=ESCALA.tamanho_rodape, color=C.texto_secundario),
        ),
        dragmode=False,
        **{
            f"{eixo_valores}axis": dict(**grid, **eixo_texto),
            f"{eixo_categorias}axis": dict(
                showgrid=False, showline=False, ticks="", zeroline=False, **eixo_texto
            ),
        },
    )
    return fig
