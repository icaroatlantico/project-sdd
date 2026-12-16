"""Testes das regras de período e comparação (spec 04)."""

from datetime import date

import pytest

from src.periodo import (
    ATALHO_PADRAO,
    ATALHOS,
    MES_ATUAL,
    PERSONALIZADO,
    ULTIMOS_7,
    ULTIMOS_30,
    ULTIMOS_90,
    inclui_mes_corrente,
    intervalo_do_atalho,
    montar_periodo,
    periodo_de_comparacao,
)

HOJE = date(2026, 12, 16)


def test_padrao_e_mes_atual_e_personalizado_e_o_ultimo():
    assert ATALHO_PADRAO == MES_ATUAL
    assert ATALHOS[-1] == PERSONALIZADO


@pytest.mark.parametrize(
    "atalho, inicio",
    [
        (MES_ATUAL, date(2026, 12, 1)),
        (ULTIMOS_7, date(2026, 12, 10)),
        (ULTIMOS_30, date(2026, 11, 17)),
        (ULTIMOS_90, date(2026, 9, 18)),
    ],
)
def test_intervalo_do_atalho_termina_hoje(atalho, inicio):
    assert intervalo_do_atalho(atalho, HOJE) == (inicio, HOJE)


def test_ultimos_n_dias_tem_n_dias():
    for atalho, n in ((ULTIMOS_7, 7), (ULTIMOS_30, 30), (ULTIMOS_90, 90)):
        assert montar_periodo(atalho, HOJE).dias == n


def test_personalizado_nao_tem_intervalo_proprio():
    with pytest.raises(ValueError):
        intervalo_do_atalho(PERSONALIZADO, HOJE)


def test_mes_atual_compara_com_os_mesmos_dias_do_mes_anterior():
    periodo = montar_periodo(MES_ATUAL, HOJE)
    assert (periodo.inicio_comparacao, periodo.fim_comparacao) == (
        date(2026, 11, 1), date(2026, 11, 16)
    )


def test_mes_atual_limita_ao_ultimo_dia_do_mes_anterior():
    inicio, fim = periodo_de_comparacao(MES_ATUAL, date(2026, 3, 1), date(2026, 3, 31))
    assert (inicio, fim) == (date(2026, 2, 1), date(2026, 2, 28))


def test_mes_atual_em_janeiro_compara_com_dezembro_do_ano_anterior():
    inicio, fim = periodo_de_comparacao(MES_ATUAL, date(2027, 1, 1), date(2027, 1, 10))
    assert (inicio, fim) == (date(2026, 12, 1), date(2026, 12, 10))


def test_demais_atalhos_comparam_com_a_janela_anterior_de_mesma_duracao():
    periodo = montar_periodo(ULTIMOS_7, HOJE)
    assert (periodo.inicio_comparacao, periodo.fim_comparacao) == (
        date(2026, 12, 3), date(2026, 12, 9)
    )


def test_personalizado_de_um_dia_compara_com_o_dia_anterior():
    periodo = montar_periodo(PERSONALIZADO, HOJE, (date(2026, 12, 14), date(2026, 12, 14)))
    assert periodo.dias == 1
    assert (periodo.inicio_comparacao, periodo.fim_comparacao) == (
        date(2026, 12, 13), date(2026, 12, 13)
    )


def test_personalizado_exige_intervalo_valido():
    with pytest.raises(ValueError):
        montar_periodo(PERSONALIZADO, HOJE)
    with pytest.raises(ValueError):
        montar_periodo(PERSONALIZADO, HOJE, (date(2026, 12, 10), date(2026, 12, 1)))


def test_inclui_mes_corrente_so_quando_comeca_no_mes():
    assert inclui_mes_corrente(montar_periodo(MES_ATUAL, HOJE), HOJE)
    assert inclui_mes_corrente(montar_periodo(ULTIMOS_7, HOJE), HOJE)
    assert not inclui_mes_corrente(montar_periodo(ULTIMOS_30, HOJE), HOJE)
