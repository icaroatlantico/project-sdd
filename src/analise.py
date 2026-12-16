"""Transformações de apresentação sobre resultados já agregados no SQL.

Só formatação/arranjo para exibição (spec 02: "agregação final em pandas
apenas para formatação"): completar dias sem venda, participação, top N +
"Outros", rótulos curtos. Nenhuma função aqui consulta o banco.
"""

from __future__ import annotations

from datetime import date

import pandas as pd

ROTULO_OUTROS = "Outros"
_PREFIXO_CONCESSIONARIA = "concessionária novadrive motors "


def variacao(atual: float, anterior: float) -> float | None:
    """Variação relativa (0.12 = +12%). None quando não há base (anterior <= 0)."""
    if anterior is None or anterior <= 0:
        return None
    return (atual - anterior) / anterior


def razao(numerador: float, denominador: float) -> float:
    """Divisão segura: 0 quando o denominador é 0."""
    return numerador / denominador if denominador else 0.0


def serie_diaria_completa(
    df: pd.DataFrame,
    inicio: date,
    fim: date,
    colunas: tuple[str, ...] = ("faturamento", "quantidade"),
) -> pd.DataFrame:
    """Uma linha por dia do período, com zero nos dias sem venda.

    Sem isso a linha "pularia" os dias vazios e sugeriria vendas que não
    existiram (interpolação visual).
    """
    dias = pd.date_range(inicio, fim, freq="D").date
    base = pd.DataFrame({"dia": dias})
    if df.empty:
        for coluna in colunas:
            base[coluna] = 0.0
        return base
    dados = df.copy()
    dados["dia"] = pd.to_datetime(dados["dia"]).dt.date
    completo = base.merge(dados[["dia", *colunas]], on="dia", how="left")
    completo[list(colunas)] = completo[list(colunas)].fillna(0).astype(float)
    return completo


def participacao(valores: pd.Series) -> pd.Series:
    """Fração de cada valor no total (0 quando o total é 0)."""
    total = float(valores.sum())
    if total == 0:
        return valores * 0.0
    return valores / total


def top_n_com_outros(
    df: pd.DataFrame,
    coluna_nome: str,
    coluna_valor: str,
    n: int = 4,
    colunas_soma: tuple[str, ...] = (),
) -> pd.DataFrame:
    """Mantém os `n` maiores por `coluna_valor` e dobra o resto em 'Outros'.

    Usado no donut (spec 04: no máximo 5 fatias = top 4 + Outros). Só cria a
    linha 'Outros' quando sobra pelo menos um item com valor > 0.
    """
    ordenado = df.sort_values(coluna_valor, ascending=False).reset_index(drop=True)
    topo = ordenado.head(n).copy()
    resto = ordenado.iloc[n:]
    if resto.empty or float(resto[coluna_valor].sum()) == 0:
        return topo
    linha = {coluna_nome: ROTULO_OUTROS, coluna_valor: resto[coluna_valor].sum()}
    for coluna in colunas_soma:
        linha[coluna] = resto[coluna].sum()
    return pd.concat([topo, pd.DataFrame([linha])], ignore_index=True)


def rotulo_curto_concessionaria(nome: str) -> str:
    """'Concessionária NovaDrive Motors Aracaju' -> 'Aracaju' (rótulo de gráfico)."""
    texto = str(nome).strip()
    if texto.lower().startswith(_PREFIXO_CONCESSIONARIA):
        return texto[len(_PREFIXO_CONCESSIONARIA):].strip() or texto
    return texto


def mapa_de_cores(nomes: list[str], paleta: tuple[str, ...]) -> dict[str, str]:
    """Cor fixa por entidade, na ordem recebida (a cor segue o nome, não o rank)."""
    return {nome: paleta[i % len(paleta)] for i, nome in enumerate(nomes)}
