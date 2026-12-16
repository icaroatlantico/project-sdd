"""Componentes HTML do design system NovaDrive (camada de componente).

Funções puras que devolvem HTML para `st.html` (sem iframe). As cores vêm
das classes de `estilos.py` (variáveis `--nd-*`) ou, quando precisam ir
inline (SVG), dos tokens semânticos — nunca hex solto.
"""

from __future__ import annotations

from collections.abc import Sequence
from html import escape
from urllib.parse import quote

from src.formatacao import formatar_percentual, formatar_pontos_percentuais
from src.ui.tokens import CORES_SEMANTICAS as C

SETA_ALTA, SETA_BAIXA, SETA_ESTAVEL = "▲", "▼", "■"


def esc(texto: object) -> str:
    """Escapa texto para HTML (nomes vindos do banco são dados, não markup)."""
    return escape(str(texto), quote=True)


# ---------------------------------------------------------------------------
# SVG como imagem
# ---------------------------------------------------------------------------
# `st.html` sanitiza o HTML com DOMPurify no perfil HTML, que remove <svg>
# inline. <img> com SVG em data URI passa pelo sanitizador e não executa nada.

def svg_como_img(svg: str, *, classe: str = "", largura: int | None = None,
                 altura: int | None = None, alt: str = "") -> str:
    """`<img>` com o SVG em data URI. `alt` vazio = decorativo."""
    if 'xmlns="' not in svg:
        svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    atributos = [f'src="data:image/svg+xml,{quote(svg)}"', f'alt="{esc(alt)}"']
    if classe:
        atributos.insert(0, f'class="{classe}"')
    if not alt:
        atributos.append('aria-hidden="true"')
    if largura:
        atributos.append(f'width="{largura}"')
    if altura:
        atributos.append(f'height="{altura}"')
    return f"<img {' '.join(atributos)}>"


def icone(tracos: str, cor: str, tamanho: int = 20, espessura: float = 1.6) -> str:
    """Ícone de traço 24x24 (decorativo) na cor de um token."""
    svg = (
        f'<svg viewBox="0 0 24 24" fill="none" stroke="{cor}" stroke-width="{espessura}" '
        f'stroke-linecap="round" stroke-linejoin="round">{tracos}</svg>'
    )
    return svg_como_img(svg, classe="nd-ico", largura=tamanho, altura=tamanho)


# ---------------------------------------------------------------------------
# Sparkline (tendência do KPI)
# ---------------------------------------------------------------------------

def sparkline(valores: Sequence[float | None], largura: int = 240, altura: int = 36) -> str:
    """Mini-linha: série em cinza de contexto, ponto atual na cor da marca.

    A linha é um SVG esticado na largura do tile (traço sem distorção via
    `non-scaling-stroke`); o ponto atual é um elemento HTML posicionado, para
    continuar redondo. Pontos `None` interrompem a linha (sem interpolar).
    """
    pontos = [v for v in valores if v is not None]
    if len(valores) < 2 or len(pontos) < 2:
        return ""
    minimo, maximo = min(pontos), max(pontos)
    amplitude = (maximo - minimo) or 1.0
    passo = largura / (len(valores) - 1)
    margem = 4

    def y(valor: float) -> float:
        return margem + (altura - 2 * margem) * (1 - (valor - minimo) / amplitude)

    segmentos: list[list[str]] = [[]]
    for i, valor in enumerate(valores):
        if valor is None:
            if segmentos[-1]:
                segmentos.append([])
            continue
        segmentos[-1].append(f"{i * passo:.1f},{y(valor):.1f}")
    linhas = "".join(
        f'<polyline points="{" ".join(s)}" fill="none" stroke="{C.outros}" '
        'stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round" '
        'vector-effect="non-scaling-stroke"/>'
        for s in segmentos
        if len(s) > 1
    )
    ultimo_i = max(i for i, v in enumerate(valores) if v is not None)
    ux, uy = ultimo_i * passo, y(valores[ultimo_i])  # type: ignore[arg-type]
    svg = f'<svg viewBox="0 0 {largura} {altura}" preserveAspectRatio="none">{linhas}</svg>'
    return (
        '<div class="nd-spark" role="img" aria-label="Tendência diária no período">'
        f'<div class="nd-spark__area">{svg_como_img(svg)}'
        f'<span class="nd-spark__ponto" style="left:{ux / largura * 100:.1f}%;'
        f'top:{uy / altura * 100:.1f}%"></span></div></div>'
    )


# ---------------------------------------------------------------------------
# Stat tile (KPI)
# ---------------------------------------------------------------------------

def _delta_html(
    delta: float | None, comparacao: str, polaridade: str, em_pontos: bool = False
) -> str:
    if not comparacao:
        return ""
    if delta is None:
        return (
            '<div class="nd-kpi__delta nd-delta--neutra">'
            '<span class="nd-kpi__comparacao">'
            f"Sem base de comparação ({esc(comparacao)} sem vendas)</span>"
            "</div>"
        )
    if delta > 0:
        seta, direcao = SETA_ALTA, "alta"
    elif delta < 0:
        seta, direcao = SETA_BAIXA, "baixa"
    else:
        seta, direcao = SETA_ESTAVEL, "neutra"
    if polaridade == "neutra":
        classe = "neutra"
    elif polaridade == "negativa" and direcao != "neutra":
        classe = "baixa" if direcao == "alta" else "alta"
    else:
        classe = direcao
    texto = formatar_pontos_percentuais(delta) if em_pontos else formatar_percentual(delta)
    return (
        f'<div class="nd-kpi__delta nd-delta--{classe}">{seta} {esc(texto)} '
        f'<span class="nd-kpi__comparacao">vs. {esc(comparacao)}</span></div>'
    )


def stat_tile(
    rotulo: str,
    valor: str,
    *,
    delta: float | None = None,
    comparacao: str = "",
    polaridade: str = "positiva",
    delta_em_pontos: bool = False,
    detalhe: str = "",
    nota: str = "",
    tendencia: Sequence[float | None] | None = None,
    heroi: bool = False,
    inativo: bool = False,
    ajuda: str = "",
) -> str:
    """KPI: rótulo · valor · detalhe · delta vs. período nomeado · sparkline · nota.

    - `delta`: variação relativa (0.12 = +12%); `None` com `comparacao`
      informada vira "sem base de comparação" (nunca um delta inventado).
    - `polaridade`: "positiva" (subir é bom), "negativa" (subir é ruim) ou
      "neutra" (sem julgamento de cor). Delta sempre com seta + texto.
    - `delta_em_pontos`: `delta` é uma diferença absoluta entre frações,
      mostrada em pontos percentuais (para métricas que já são %).
    - `heroi`: o número principal do painel (>= 48px; um por painel).
    """
    classes = ["nd-kpi"]
    if heroi:
        classes.append("nd-kpi--heroi")
    if inativo:
        classes.append("nd-kpi--inativo")
    titulo = f' title="{esc(ajuda)}"' if ajuda else ""
    partes = [
        f'<div class="{" ".join(classes)}"{titulo}>',
        f'<div class="nd-kpi__rotulo">{esc(rotulo)}</div>',
        f'<div class="nd-kpi__valor">{esc(valor)}</div>',
    ]
    if detalhe:
        partes.append(f'<div class="nd-kpi__detalhe">{esc(detalhe)}</div>')
    partes.append(_delta_html(delta, comparacao, polaridade, delta_em_pontos))
    if nota:
        partes.append(f'<div class="nd-kpi__nota">{esc(nota)}</div>')
    if tendencia:
        partes.append(sparkline(tendencia))
    partes.append("</div>")
    return "".join(partes)


def linha_kpis(tiles: Sequence[str], proporcoes: Sequence[float] | None = None) -> str:
    """Linha de KPIs em grade CSS (alturas iguais; 2 colunas no tablet, 1 no celular)."""
    estilo = ""
    if proporcoes:
        colunas = " ".join(f"minmax(0, {p:g}fr)" for p in proporcoes)
        estilo = f' style="--nd-cols: {colunas}"'
    return f'<div class="nd-kpis"{estilo}>{"".join(tiles)}</div>'


# ---------------------------------------------------------------------------
# Cabeçalhos, chips, notas e estados
# ---------------------------------------------------------------------------

def chip(texto: str, destaque: str = "") -> str:
    """Chip/pill neutro. `destaque` (opcional) vira o trecho em negrito."""
    forte = f"<strong>{esc(destaque)}</strong> " if destaque else ""
    return f'<span class="nd-chip">{forte}{esc(texto)}</span>'


def cabecalho_painel(
    eyebrow: str, titulo: str, proposito: str, chips: Sequence[str] = ()
) -> str:
    """Cabeçalho do painel: contexto · título · propósito em uma frase · chips."""
    chips_html = f'<div class="nd-chips">{"".join(chips)}</div>' if chips else ""
    return (
        '<header class="nd-cab">'
        f'<div class="nd-cab__eyebrow">{esc(eyebrow)}</div>'
        f'<h1 class="nd-cab__titulo">{esc(titulo)}</h1>'
        f'<p class="nd-cab__proposito">{esc(proposito)}</p>'
        f"{chips_html}</header>"
    )


def cabecalho_grupo(titulo: str, subtitulo: str = "") -> str:
    """Título do grupo (a pergunta que ele responde) + subtítulo."""
    sub = f'<p class="nd-grupo__sub">{esc(subtitulo)}</p>' if subtitulo else ""
    return f'<div class="nd-grupo"><h3 class="nd-grupo__titulo">{esc(titulo)}</h3>{sub}</div>'


def linha_status(itens: Sequence[tuple[str, str]]) -> str:
    """Linha de contexto do painel: pares (rótulo, valor)."""
    corpo = "".join(f"<span>{esc(r)}: <strong>{esc(v)}</strong></span>" for r, v in itens)
    return f'<div class="nd-status">{corpo}</div>'


def nota(texto: str, titulo: str = "") -> str:
    """Nota informativa (ícone + texto, nunca cor sozinha)."""
    forte = f"<strong>{esc(titulo)}</strong> " if titulo else ""
    return (
        '<div class="nd-nota" role="note"><span class="nd-nota__icone" aria-hidden="true">i</span>'
        f"<span>{forte}{esc(texto)}</span></div>"
    )


def estado_vazio(texto: str) -> str:
    """Estado vazio de um gráfico/tabela."""
    return f'<div class="nd-vazio">{esc(texto)}</div>'


def legenda(itens: Sequence[tuple[str, str]]) -> str:
    """Legenda HTML: pares (cor do token, rótulo)."""
    corpo = "".join(
        f'<span><i style="background:{cor}"></i>{esc(rotulo)}</span>' for cor, rotulo in itens
    )
    return f'<div class="nd-legenda">{corpo}</div>'
