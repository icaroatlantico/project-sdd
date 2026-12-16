"""Testes da autenticação mockada (st.session_state fora do runtime é mockado)."""

import pytest
import streamlit as st

from src.auth import autenticar, sair, sessao_atual, tem_role


@pytest.fixture(autouse=True)
def _session_state_dict(monkeypatch):
    """Substitui st.session_state por um dict simples durante os testes."""
    estado = {}
    monkeypatch.setattr(st, "session_state", estado, raising=False)
    yield estado


def test_autenticar_credenciais_corretas_retorna_role_esperada():
    casos = [
        ("ricardo", "executivo"),
        ("fernanda", "comercial"),
        ("admin", "admin"),
    ]
    for usuario, role_esperada in casos:
        sessao = autenticar(usuario, "novadrive")
        assert sessao is not None
        assert sessao.role == role_esperada


def test_autenticar_grava_session_state():
    sessao = autenticar("ricardo", "novadrive")
    dados = st.session_state["auth_sessao"]
    assert dados["usuario"] == sessao.usuario
    assert dados["nome"] == "Ricardo Matos"
    assert dados["role"] == "executivo"


def test_autenticar_senha_errada():
    assert autenticar("ricardo", "errada") is None


def test_autenticar_usuario_inexistente():
    assert autenticar("ninguem", "novadrive") is None


def test_autenticar_usuario_case_insensitive():
    sessao = autenticar("Ricardo", "novadrive")
    assert sessao is not None
    assert sessao.usuario == "ricardo"


def test_sessao_atual_sem_login():
    assert sessao_atual() is None


def test_sessao_apos_login():
    autenticar("fernanda", "novadrive")
    sessao = sessao_atual()
    assert sessao is not None
    assert sessao.nome == "Fernanda Alves"


def test_tem_role_logado():
    autenticar("ricardo", "novadrive")
    assert tem_role("executivo") is True
    assert tem_role("comercial") is False


def test_tem_role_nao_logado():
    assert tem_role("executivo") is False


def test_sair_limpa_sessao():
    autenticar("admin", "novadrive")
    sair()
    assert sessao_atual() is None
