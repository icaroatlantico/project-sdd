"""Projeção simples (run-rate) de fechamento do mês. Sem I/O, apenas cálculo."""


def calcular_run_rate(
    valor_vendido_ate_hoje: float, dia_do_mes: int, dias_no_mes: int
) -> float:
    """Estima o fechamento do mês por regra de três sobre o ritmo atual.

    `run_rate = valor_vendido_ate_hoje / dia_do_mes * dias_no_mes`.
    Retorna 0 se `dia_do_mes` for 0 (evita divisão por zero).
    """
    if dia_do_mes <= 0:
        return 0.0
    return valor_vendido_ate_hoje / dia_do_mes * dias_no_mes
