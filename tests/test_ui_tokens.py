"""Testes dos tokens do design system (spec 04)."""

import re
import tomllib
from pathlib import Path

from src.ui.tokens import (
    COMPONENTE,
    CORES_SEMANTICAS,
    ESCALA,
    ORDEM_SERIES,
    cor_serie,
    valores_primitivos,
)

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_CONFIG = Path(__file__).resolve().parents[1] / ".streamlit" / "config.toml"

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


def test_outros_e_cinza_fora_da_paleta_de_series():
    assert CORES_SEMANTICAS.outros not in ORDEM_SERIES


def test_semanticos_apontam_para_primitivos():
    primitivos = valores_primitivos()
    for nome, valor in vars(CORES_SEMANTICAS).items():
        valores = valor if isinstance(valor, tuple) else (valor,)
        for cor in valores:
            assert str(cor).lower() in primitivos, f"{nome} = {cor} não é primitivo"


def test_escala_tipografia_decrescente_e_heroi_de_48px():
    assert ESCALA.tamanho_hero >= 48
    assert (
        ESCALA.tamanho_hero
        > ESCALA.tamanho_metrica
        > ESCALA.tamanho_titulo
        > ESCALA.tamanho_corpo
        > ESCALA.tamanho_rodape
    )


def test_barras_finas():
    assert COMPONENTE.barra_espessura_max <= 24
    assert COMPONENTE.linha_largura == 2
    assert COMPONENTE.marcador_tamanho >= 8


def test_cores_do_config_toml_existem_nos_tokens():
    tema = tomllib.loads(_CONFIG.read_text(encoding="utf-8"))["theme"]
    primitivos = valores_primitivos()
    cores = [v for v in tema.values() if isinstance(v, str) and v.startswith("#")]
    cores += tema["chartCategoricalColors"]
    assert cores
    for cor in cores:
        assert cor.lower() in primitivos, f"config.toml usa {cor}, fora dos tokens"


def test_config_toml_categoricas_na_ordem_dos_slots():
    tema = tomllib.loads(_CONFIG.read_text(encoding="utf-8"))["theme"]
    assert tuple(c.lower() for c in tema["chartCategoricalColors"]) == tuple(
        c.lower() for c in ORDEM_SERIES
    )


def test_config_toml_fontes_locais_existem():
    raiz = _CONFIG.parents[1]
    tema = tomllib.loads(_CONFIG.read_text(encoding="utf-8"))["theme"]
    for fonte in tema["fontFaces"]:
        caminho = raiz / fonte["url"].removeprefix("app/")
        assert caminho.is_file(), f"fonte ausente: {caminho}"
