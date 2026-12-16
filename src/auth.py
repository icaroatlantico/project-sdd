"""Autenticação mockada para uso local (spec 04/05 — app sem backend de auth).

Usuários são mocados. As roles espelham os stakeholders reais das specs:
- CEO (Ricardo Matos, spec 02)       -> role `executivo`
- Gerente Comercial (Fernanda, 03)   -> role `comercial`
- Administrador                      -> role `admin` (acesso total)

IMPORTANTE: isto NÃO é segurança — é controle de navegação para uma app
local de uso interno. Qualquer checagem real de acesso continua sendo
feita no banco (usuário somente leitura). Nunca usar este módulo como
camada de segurança em produção.
"""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

# Usuários mocados (app local). Em produção, viriam de um IdP/BD com hash.
USUARIOS: dict[str, dict[str, str]] = {
    "ricardo": {
        "nome": "Ricardo Matos",
        "senha": "novadrive",
        "role": "executivo",
    },
    "fernanda": {
        "nome": "Fernanda Alves",
        "senha": "novadrive",
        "role": "comercial",
    },
    "admin": {
        "nome": "Administrador",
        "senha": "novadrive",
        "role": "admin",
    },
}


@dataclass(frozen=True)
class Sessao:
    """Sessão autenticada — identidade e role do usuário logado."""

    usuario: str
    nome: str
    role: str


def _carregar_sessao() -> Sessao | None:
    dados = st.session_state.get("auth_sessao")
    if isinstance(dados, dict) and {"usuario", "nome", "role"} <= set(dados):
        # Só as chaves conhecidas: uma chave extra no estado não deve quebrar.
        return Sessao(
            usuario=str(dados["usuario"]),
            nome=str(dados["nome"]),
            role=str(dados["role"]),
        )
    return None


def sessao_atual() -> Sessao | None:
    """Retorna a sessão autenticada, ou None se não houver login."""
    return _carregar_sessao()


def autenticar(usuario: str, senha: str) -> Sessao | None:
    """Valida credenciais mocadas. Retorna a sessão ou None."""
    registro = USUARIOS.get(usuario.strip().lower())
    if registro is None or senha != registro["senha"]:
        return None
    sessao = Sessao(
        usuario=usuario.strip().lower(),
        nome=registro["nome"],
        role=registro["role"],
    )
    st.session_state["auth_sessao"] = {
        "usuario": sessao.usuario,
        "nome": sessao.nome,
        "role": sessao.role,
    }
    return sessao


def sair() -> None:
    """Encerra a sessão atual."""
    st.session_state.pop("auth_sessao", None)


def tem_role(*roles: str) -> bool:
    """True se o usuário logado tem uma das roles informadas."""
    sessao = sessao_atual()
    return sessao is not None and sessao.role in roles
