"""Testes das regras de gráfico (spec 04, skill dataviz) em src/ui/graficos.py."""

import re
from datetime import date, timedelta

import pytest

from src.ui import graficos as g
from src.ui.tokens import COMPONENTE, ORDEM_SERIES, valores_primitivos

_COR = re.compile(r"#[0-9a-fA-F]{6}\b|rgba?\([^)]*\)")
_TRANSPARENTE = "rgba(0,0,0,0)"


def _figuras():
    dias = [date(2026, 12, 1) + timedelta(days=i) for i in range(5)]
    return {
        "linha": g.linha_tendencia(dias, [1, 3, 2, 5, 4], g.MOEDA, "Faturamento", media=3),
        "barras": g.barras_ranking(
            ["A", "B", "C"], [30, 20, 10], g.INTEIRO, destaque={"B"}, media=20
        ),
        "donut": g.donut(
            ["A", "B", "Outros"], [5, 3, 2], [ORDEM_SERIES[0], ORDEM_SERIES[1], "#a3acba"],
            "10", "veículos",
        ),
        "divergentes": g.barras_divergentes(
            ["A", "B"], [0.03, -0.01], g.PERCENTUAL,
            nome_positivo="Desconto", nome_negativo="Acima da tabela",
        ),
    }


@pytest.mark.parametrize("nome", list(_figuras()))
def test_nunca_eixo_duplo(nome):
    layout = _figuras()[nome].to_plotly_json()["layout"]
    assert "yaxis2" not in layout and "xaxis2" not in layout


@pytest.mark.parametrize("nome", list(_figuras()))
def test_cores_dos_graficos_vem_dos_tokens(nome):
    texto = str(_figuras()[nome].to_plotly_json())
    cores = {re.sub(r"\s+", "", c).lower() for c in _COR.findall(texto)}
    fora = cores - valores_primitivos() - {_TRANSPARENTE}
    assert not fora, f"{nome}: cores fora dos tokens {sorted(fora)}"


@pytest.mark.parametrize("nome", list(_figuras()))
def test_sem_zoom_nem_arraste(nome):
    layout = _figuras()[nome].to_plotly_json()["layout"]
    assert layout.get("dragmode") is False
    assert g.CONFIG["displayModeBar"] is False


def test_donut_aceita_no_maximo_cinco_fatias():
    with pytest.raises(ValueError):
        g.donut(list("ABCDEF"), [1] * 6, list(ORDEM_SERIES[:6]), "6", "total")


def test_linha_de_2px_com_media_tracejada_nomeada():
    fig = _figuras()["linha"]
    assert fig.data[0].line.width == COMPONENTE.linha_largura
    tracejadas = [s for s in fig.layout.shapes if s.line.dash]
    assert tracejadas, "média sem linha de referência tracejada"
    assert any("Média" in (a.text or "") for a in fig.layout.annotations)


def test_barras_partem_de_zero_com_ponta_arredondada():
    fig = _figuras()["barras"]
    assert fig.layout.xaxis.range[0] == 0
    assert fig.data[0].marker.cornerradius == 4
    assert fig.data[0].orientation == "h"


def test_barras_destaque_usa_serie_1_e_demais_em_cinza():
    cores = list(_figuras()["barras"].data[0].marker.color)
    assert cores[1] == ORDEM_SERIES[0]
    assert cores[0] == cores[2] != ORDEM_SERIES[0]


def test_altura_mantem_barra_fina():
    for n in (1, 10, 29):
        espessura = (g.altura_barras(n) - 64) / n * (1 - g._BARGAP)
        assert espessura <= COMPONENTE.barra_espessura_max


def test_divergentes_legenda_so_com_os_dois_sinais():
    com_dois = _figuras()["divergentes"]
    assert com_dois.layout.showlegend is True
    so_positivo = g.barras_divergentes(
        ["A"], [0.03], g.PERCENTUAL, nome_positivo="Desconto", nome_negativo="Acima"
    )
    assert so_positivo.layout.showlegend is False


@pytest.mark.parametrize(
    "minimo, maximo",
    [(0, 471_000_000), (0, 37), (-0.012, 0.035), (0, 0)],
)
def test_ticks_redondos_cobrem_o_intervalo(minimo, maximo):
    valores, rotulos = g.ticks_valores(minimo, maximo, g.MOEDA)
    assert valores[0] <= min(0, minimo) and valores[-1] >= maximo
    assert len(valores) == len(rotulos) >= 2


@pytest.mark.parametrize(
    "minimo, maximo",
    [(0, 28_700_000), (0, 0.0414), (-0.012, 0.035), (0, 0)],
)
def test_escala_justa_termina_no_dado_e_tem_ticks_dentro(minimo, maximo):
    valores, rotulos, faixa = g.escala_justa(minimo, maximo, g.MOEDA)
    assert len(valores) == len(rotulos) >= 2
    assert faixa[0] <= valores[0] and valores[-1] <= faixa[1]
    if maximo > minimo:
        assert faixa == [min(0, minimo), maximo]
        assert 0 in valores


def test_barras_ranking_sem_largura_vazia_apos_o_lider():
    fig = g.barras_ranking(["A", "B"], [24_300_000, 12_000_000], g.MOEDA)
    assert fig.layout.xaxis.range[1] <= 24_300_000 * 1.2
