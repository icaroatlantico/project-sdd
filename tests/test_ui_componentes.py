"""Testes dos componentes de UI (camada de componente da spec 04)."""

import re
from dataclasses import fields

from src.ui.componentes import chip, css_base, stat_tile
from src.ui.tokens import CoresPrimitivas

_HEX_NO_HTML = re.compile(r"#[0-9a-fA-F]{6}\b")

# Conjunto de cores legítimas: tudo o que existe nos primitivos + token de borda.
_CORES_LEGITIMAS = {f.default for f in fields(CoresPrimitivas) if isinstance(f.default, str) and f.default.startswith("#")}
_CORES_LEGITIMAS.add("rgba(11,11,11,0.10)")


def _hex_do_html(html: str) -> set[str]:
    return set(_HEX_NO_HTML.findall(html))


def test_stat_tile_sem_delta():
    html = stat_tile("Faturamento", "R$ 1.000,00")
    assert "Faturamento" in html
    assert "R$ 1.000,00" in html
    assert "nd-delta" not in html


def test_stat_tile_delta_positivo():
    html = stat_tile("Faturamento", "R$ 1.000,00", delta=0.123)
    assert "nd-delta-alta" in html
    assert "▲" in html
    assert "+12,3%" in html  # pt-BR: vírgula decimal


def test_stat_tile_delta_negativo():
    html = stat_tile("Faturamento", "R$ 1.000,00", delta=-0.05)
    assert "nd-delta-baixa" in html
    assert "▼" in html


def test_stat_tile_delta_zero_neutro():
    html = stat_tile("Faturamento", "R$ 1.000,00", delta=0.0)
    assert "nd-neutro" in html
    assert "nd-delta-alta" not in html
    assert "nd-delta-baixa" not in html


def test_stat_tile_rotulo_delta_neutro_definido_no_css():
    """O rótulo 'vs. período anterior' usa .nd-neutro — o CSS precisa definir."""
    css = css_base()
    assert ".nd-neutro" in css, "css_base não define .nd-neutro"


def test_stat_tile_nota():
    html = stat_tile("Projeção", "R$ 2.000,00", nota="estimativa simples")
    assert "estimativa simples" in html
    assert "nd-nota" in html


def test_chip_contem_texto():
    html = chip("#1 Ana")
    assert "#1 Ana" in html


def test_componentes_usam_apenas_cores_de_tokens():
    for html in (
        stat_tile("A", "B"),
        stat_tile("A", "B", delta=0.1),
        chip("texto"),
        css_base(),
    ):
        for hex_ in _hex_do_html(html):
            assert hex_.lower() in {c.lower() for c in _CORES_LEGITIMAS}, (
                f"hex fora dos tokens: {hex_}"
            )
