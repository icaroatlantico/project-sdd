"""Formatação de valores para exibição nas páginas Streamlit."""


def formatar_moeda(valor: float) -> str:
    """Formata um número como moeda no padrão brasileiro (R$ 1.234,56)."""
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_percentual(valor: float, com_sinal: bool = True) -> str:
    """Formata uma fração como percentual pt-BR (ex.: 0.123 -> '+12,3%').

    Recebe a fração (0.123 = 12,3%), não o valor já multiplicado por 100.
    """
    texto = f"{valor:+.1%}" if com_sinal else f"{valor:.1%}"
    return texto.replace(".", ",")
