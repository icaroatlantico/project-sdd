"""Regras de período dos painéis (spec 04): atalhos e período de comparação.

Funções puras (sem Streamlit, sem I/O). A barra de filtros em
`src/ui/painel.py` usa estas regras; as consultas recebem só as datas.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date, timedelta

MES_ATUAL = "Mês atual"
ULTIMOS_7 = "Últimos 7 dias"
ULTIMOS_30 = "Últimos 30 dias"
ULTIMOS_90 = "Últimos 90 dias"
PERSONALIZADO = "Personalizado"

ATALHOS = (MES_ATUAL, ULTIMOS_7, ULTIMOS_30, ULTIMOS_90, PERSONALIZADO)
ATALHO_PADRAO = MES_ATUAL

_DIAS_ATALHO = {ULTIMOS_7: 7, ULTIMOS_30: 30, ULTIMOS_90: 90}


@dataclass(frozen=True)
class Periodo:
    """Período aplicado ao painel e o período usado na comparação dos KPIs."""

    atalho: str
    inicio: date
    fim: date
    inicio_comparacao: date
    fim_comparacao: date

    @property
    def dias(self) -> int:
        return (self.fim - self.inicio).days + 1


def intervalo_do_atalho(atalho: str, hoje: date) -> tuple[date, date]:
    """Datas (início, fim) de um atalho. 'Personalizado' não tem datas próprias."""
    if atalho == MES_ATUAL:
        return hoje.replace(day=1), hoje
    if atalho in _DIAS_ATALHO:
        return hoje - timedelta(days=_DIAS_ATALHO[atalho] - 1), hoje
    raise ValueError(f"Atalho sem intervalo próprio: {atalho!r}")


def _mesmo_dia_no_mes_anterior(dia: date) -> date:
    """O mesmo dia no mês anterior, limitado ao último dia daquele mês."""
    ano, mes = (dia.year, dia.month - 1) if dia.month > 1 else (dia.year - 1, 12)
    ultimo = calendar.monthrange(ano, mes)[1]
    return date(ano, mes, min(dia.day, ultimo))


def periodo_de_comparacao(atalho: str, inicio: date, fim: date) -> tuple[date, date]:
    """Período de comparação dos KPIs.

    - 'Mês atual': os mesmos dias do mês anterior (01/12–16/12 vs. 01/11–16/11).
    - Demais: a janela imediatamente anterior, de mesma duração.
    """
    if atalho == MES_ATUAL:
        return _mesmo_dia_no_mes_anterior(inicio), _mesmo_dia_no_mes_anterior(fim)
    duracao = (fim - inicio).days + 1
    fim_anterior = inicio - timedelta(days=1)
    return fim_anterior - timedelta(days=duracao - 1), fim_anterior


def montar_periodo(
    atalho: str,
    hoje: date,
    intervalo_personalizado: tuple[date, date] | None = None,
) -> Periodo:
    """Monta o `Periodo` a partir do atalho (ou do intervalo personalizado)."""
    if atalho == PERSONALIZADO:
        if intervalo_personalizado is None:
            raise ValueError("Período personalizado exige início e fim.")
        inicio, fim = intervalo_personalizado
    else:
        inicio, fim = intervalo_do_atalho(atalho, hoje)
    if inicio > fim:
        raise ValueError("A data inicial não pode ser maior que a final.")
    inicio_cmp, fim_cmp = periodo_de_comparacao(atalho, inicio, fim)
    return Periodo(atalho, inicio, fim, inicio_cmp, fim_cmp)


def inclui_mes_corrente(periodo: Periodo, hoje: date) -> bool:
    """True quando o período começa no mês corrente (regra da projeção, spec 02)."""
    return (periodo.inicio.year, periodo.inicio.month) == (hoje.year, hoje.month)
