"""Testes dos tokens do design system (spec 04)."""

import re

from src.ui.tokens import (
    CORES_SEMANTICAS,
    ESCALA,
    ORDEM_SERIES,
    cor_serie,
)

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")

_STATUS = (
    CORES_SEMANTICAS.bom,
    CORES_SEMANTICAS.atencao,
    CORES_SEMANTICAS.serio,
    CORES_SEMANTICAS.critico,
)


def test_ordem_series_oito_slots_hex_validos_sem_duplicados():
    assert len(ORDEM_SERIES) == 8
    for cor in ORDEM_SERIES:
        assert _HEX.match(cor), f"hex inválido: {cor}"
    assert len(set(ORDEM_SERIES)) == 8, "slots de série duplicados"


def test_cor_serie_ordem_fixa():
    for i in range(8):
        assert cor_serie(i) == ORDEM_SERIES[i]
    # Índice além dos slots não gera hue novo: dobra no slot 1.
    assert cor_serie(8) == ORDEM_SERIES[0]


def test_status_nunca_e_serie():
    for status in _STATUS:
        assert status not in ORDEM_SERIES


def test_escala_tipografia_decrescente():
    assert (
        ESCALA.tamanho_hero
        > ESCALA.tamanho_metrica
        > ESCALA.tamanho_titulo
        > ESCALA.tamanho_corpo
        > ESCALA.tamanho_rodape
    )
