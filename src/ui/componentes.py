"""Componentes de UI do design system NovaDrive (camada de componente).

Cada componente referencia os tokens semânticos — nunca hex cru. Os
componentes retornam HTML que as páginas renderizam via
`st.markdown(..., unsafe_allow_html=True)` — e não `st.html`, que isolaria
o conteúdo num iframe onde o css_base injetado não alcança.
"""

from __future__ import annotations

from src.formatacao import formatar_percentual
from src.ui.tokens import CORES_SEMANTICAS as C
from src.ui.tokens import ESCALA


def css_base() -> str:
    """CSS do design system, escopado aos containers `.nd-*`."""
    return f"""
    <style>
      .nd-root {{
        font-family: {ESCALA.fonte_ui};
        color: {C.texto_primario};
      }}
      .nd-root * {{ box-sizing: border-box; }}
      .nd-hero {{
        font-size: {ESCALA.tamanho_hero}px;
        font-weight: 700;
        line-height: 1.1;
        letter-spacing: -0.5px;
      }}
      .nd-label {{
        font-size: {ESCALA.tamanho_rodape}px;
        color: {C.texto_secundario};
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600;
      }}
      .nd-card {{
        background: {C.superficie};
        border: 1px solid {C.borda};
        border-radius: 8px;
        padding: 20px 24px;
      }}
      .nd-delta {{
        font-size: {ESCALA.tamanho_rodape}px;
        font-weight: 600;
      }}
      .nd-nota {{
        font-size: {ESCALA.tamanho_rodape}px;
        color: {C.texto_secundario};
        margin-top: 6px;
      }}
      .nd-delta-alta {{ color: {C.delta_alta}; }}
      .nd-delta-baixa {{ color: {C.delta_baixa}; }}
      .nd-neutro {{ color: {C.texto_secundario}; }}
      .nd-chip {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: {ESCALA.tamanho_rodape}px;
        font-weight: 600;
      }}
    </style>
    """


def _esc(texto: str) -> str:
    """Escapa HTML básico para valores interpolados em templates."""
    return (
        str(texto)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def stat_tile(
    rotulo: str,
    valor: str,
    delta: float | None = None,
    delta_rotulo: str = "vs. período anterior",
    nota: str = "",
) -> str:
    """Stat tile com número em destaque e delta opcional (vs. período anterior).

    `delta` é a variação percentual (ex.: 0.12 para +12%). Seguindo o skill
    dataviz: valores em tinta de texto, nunca na cor da série; delta com
    seta + label, nunca cor sozinha. `nota` é um rodapé opcional (ex.:
    ressalva de estimativa).
    """
    delta_html = ""
    if delta is not None:
        if delta > 0:
            classe, seta = "nd-delta-alta", "▲"
        elif delta < 0:
            classe, seta = "nd-delta-baixa", "▼"
        else:
            classe, seta = "nd-neutro", "■"
        delta_texto = formatar_percentual(delta)  # pt-BR: +12,3%
        delta_html = (
            f'<div class="{classe} nd-delta">{seta} {_esc(delta_texto)} '
            f'<span class="nd-neutro">{_esc(delta_rotulo)}</span></div>'
        )
    nota_html = (
        f'<div class="nd-nota">{_esc(nota)}</div>' if nota else ""
    )
    return f"""
    <div class="nd-root nd-card">
      <div class="nd-label">{_esc(rotulo)}</div>
      <div class="nd-hero">{_esc(valor)}</div>
      {delta_html}
      {nota_html}
    </div>
    """


def chip(texto: str, cor: str = C.texto_secundario) -> str:
    """Chip/pill com bolinha de cor — identidade sempre com label, nunca cor sozinha."""
    return f"""
    <span class="nd-root nd-chip" style="border:1px solid {C.borda}">
      <span style="width:8px;height:8px;border-radius:50%;background:{cor}"></span>
      {_esc(texto)}
    </span>
    """
