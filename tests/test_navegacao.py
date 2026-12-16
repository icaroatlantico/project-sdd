"""Testes da montagem do menu por perfil (src/navegacao.py)."""

import pytest

from src.navegacao import PAINEIS, paineis_do_perfil


@pytest.mark.parametrize(
    "role, esperado",
    [
        ("executivo", ["executivo"]),
        ("comercial", ["comercial"]),
        ("admin", ["executivo", "comercial"]),
        ("visitante", []),
    ],
)
def test_paineis_do_perfil(role, esperado):
    assert [p.chave for p in paineis_do_perfil(role)] == esperado


def test_paineis_tem_proposito_e_url_unica():
    assert len({p.url_path for p in PAINEIS}) == len(PAINEIS)
    for painel in PAINEIS:
        assert painel.proposito.startswith("Este painel ajuda")
        assert painel.url_path and painel.titulo
