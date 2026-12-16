"""Formatação de valores para exibição (padrão brasileiro). Sem I/O."""

from __future__ import annotations

from datetime import date

_MESES = (
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
)


def _pt_br(texto: str) -> str:
    """Troca separadores en-US (1,234.5) pelos pt-BR (1.234,5)."""
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_moeda(valor: float, casas: int = 2) -> str:
    """Formata um número como moeda no padrão brasileiro (R$ 1.234,56; -R$ 50,00)."""
    sinal = "-" if round(valor, casas) < 0 else ""
    return f"{sinal}R$ " + _pt_br(f"{abs(valor):,.{casas}f}")


def formatar_numero(valor: float, casas: int = 0) -> str:
    """Número com separadores pt-BR (1.369 / 12,5)."""
    return _pt_br(f"{valor:,.{casas}f}")


def formatar_inteiro(valor: float) -> str:
    """Inteiro com separador de milhar pt-BR (1.369)."""
    return formatar_numero(round(valor), 0)


def _compacto(valor: float) -> tuple[str, str]:
    """Valor compacto e sufixo pt-BR (mil / mi / bi), ~2-3 algarismos significativos."""
    absoluto = abs(valor)
    for limite, sufixo in ((1e9, "bi"), (1e6, "mi"), (1e3, "mil")):
        # 0,9995 × limite: 999.950 vira "1 mi", não "1.000 mil" (arredondamento).
        if absoluto >= limite * 0.9995:
            n = valor / limite
            casas = 0 if abs(n) >= 100 else 1
            texto = formatar_numero(n, casas)
            if texto.endswith(",0"):
                texto = texto[:-2]
            return texto, sufixo
    return formatar_numero(valor, 0), ""


def formatar_moeda_compacta(valor: float) -> str:
    """Moeda compacta: R$ 471 mi · R$ 4,7 mi · R$ 352 mil · R$ 980 · -R$ 12,5 mil."""
    numero, sufixo = _compacto(abs(valor))
    sinal = "-" if valor < 0 and numero != "0" else ""
    return f"{sinal}R$ {numero} {sufixo}".rstrip()


def formatar_numero_compacto(valor: float) -> str:
    """Número compacto: 1,4 mil · 980."""
    numero, sufixo = _compacto(valor)
    return f"{numero} {sufixo}".rstrip()


def formatar_percentual(valor: float, com_sinal: bool = True, casas: int = 1) -> str:
    """Formata uma fração como percentual pt-BR (ex.: 0.123 -> '+12,3%').

    Recebe a fração (0.123 = 12,3%), não o valor já multiplicado por 100.
    """
    texto = f"{valor:+.{casas}%}" if com_sinal else f"{valor:.{casas}%}"
    return texto.replace(".", ",")


def formatar_pontos_percentuais(valor: float, casas: int = 1) -> str:
    """Diferença entre duas frações em pontos percentuais (0.004 -> '+0,4 p.p.')."""
    return f"{valor * 100:+.{casas}f} p.p.".replace(".", ",", 1)


def formatar_data(dia: date, curta: bool = False) -> str:
    """Data pt-BR: 16/12/2026 (ou 16/12 com `curta=True`)."""
    return dia.strftime("%d/%m") if curta else dia.strftime("%d/%m/%Y")


def formatar_intervalo(inicio: date, fim: date) -> str:
    """Intervalo pt-BR: '01/12–16/12/2026', ou '28/12/2025–03/01/2026' se cruza o ano."""
    if inicio == fim:
        return formatar_data(inicio)
    if inicio.year == fim.year:
        return f"{formatar_data(inicio, curta=True)}–{formatar_data(fim)}"
    return f"{formatar_data(inicio)}–{formatar_data(fim)}"


def nome_mes(dia: date) -> str:
    """Nome do mês com ano: 'dezembro/2026'."""
    return f"{_MESES[dia.month - 1]}/{dia.year}"
