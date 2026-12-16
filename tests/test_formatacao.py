"""Testes da formatação pt-BR (src/formatacao.py)."""

from datetime import date

import pytest

from src.formatacao import (
    formatar_data,
    formatar_inteiro,
    formatar_intervalo,
    formatar_moeda,
    formatar_moeda_compacta,
    formatar_numero_compacto,
    formatar_percentual,
    formatar_pontos_percentuais,
    nome_mes,
)


def test_moeda_pt_br():
    assert formatar_moeda(1234.56) == "R$ 1.234,56"
    assert formatar_moeda(1234.5, casas=0) == "R$ 1.234"
    assert formatar_moeda(-50) == "-R$ 50,00"
    assert formatar_moeda(-0.001) == "R$ 0,00"


@pytest.mark.parametrize(
    "valor, esperado",
    [
        (471_234_567, "R$ 471 mi"),
        (4_712_345, "R$ 4,7 mi"),
        (4_000_000, "R$ 4 mi"),
        (352_100, "R$ 352 mil"),
        (999_950, "R$ 1 mi"),
        (980, "R$ 980"),
        (-12_500, "-R$ 12,5 mil"),
    ],
)
def test_moeda_compacta(valor, esperado):
    assert formatar_moeda_compacta(valor) == esperado


def test_numero_e_inteiro():
    assert formatar_inteiro(1369) == "1.369"
    assert formatar_numero_compacto(1400) == "1,4 mil"


def test_percentual_recebe_fracao():
    assert formatar_percentual(0.123) == "+12,3%"
    assert formatar_percentual(-0.05) == "-5,0%"
    assert formatar_percentual(0.0291, com_sinal=False, casas=2) == "2,91%"


def test_pontos_percentuais():
    assert formatar_pontos_percentuais(0.004) == "+0,4 p.p."
    assert formatar_pontos_percentuais(-0.0123) == "-1,2 p.p."


def test_datas_e_intervalos():
    assert formatar_data(date(2026, 12, 1)) == "01/12/2026"
    assert formatar_data(date(2026, 12, 1), curta=True) == "01/12"
    assert formatar_intervalo(date(2026, 12, 1), date(2026, 12, 16)) == "01/12–16/12/2026"
    assert formatar_intervalo(date(2026, 12, 16), date(2026, 12, 16)) == "16/12/2026"
    assert (
        formatar_intervalo(date(2025, 12, 28), date(2026, 1, 3)) == "28/12/2025–03/01/2026"
    )
    assert nome_mes(date(2026, 3, 5)) == "março/2026"
