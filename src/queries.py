"""Consultas agregadas base sobre `vendas`, reutilizáveis pelos dashboards.

Regras (spec 01): somente leitura, período sempre filtrado no SQL, nunca
`SELECT *`, cache por peso da consulta (~1 min agregação simples; 15 min
para consultas com vários joins).

Período: `vendas.data_venda` é `timestamptz`. As funções recebem datas e as
convertem num intervalo inclusivo de timestamps (`_intervalo`), para que o
último dia do período entre inteiro na consulta.
"""

from datetime import date, datetime, time

import pandas as pd
import streamlit as st

from src.database import run_query

_TTL_SIMPLES = 60
_TTL_JOINS = 900

_FATURAMENTO_TOTAL_SQL = """
    SELECT COALESCE(SUM(valor_pago), 0) AS faturamento_total
    FROM vendas
    WHERE data_venda BETWEEN :inicio AND :fim
"""

_QUANTIDADE_VENDAS_SQL = """
    SELECT COUNT(*) AS quantidade
    FROM vendas
    WHERE data_venda BETWEEN :inicio AND :fim
"""

_RESUMO_VENDAS_SQL = """
    SELECT
        COALESCE(SUM(valor_pago), 0) AS faturamento_total,
        COUNT(*) AS quantidade,
        COALESCE(AVG(valor_pago), 0) AS ticket_medio
    FROM vendas
    WHERE data_venda BETWEEN :inicio AND :fim
"""

_EVOLUCAO_DIARIA_SQL = """
    SELECT
        DATE(data_venda) AS dia,
        SUM(valor_pago) AS faturamento,
        COUNT(*) AS quantidade
    FROM vendas
    WHERE data_venda BETWEEN :inicio AND :fim
    GROUP BY DATE(data_venda)
    ORDER BY dia
"""

_VENDAS_POR_CONCESSIONARIA_SQL = """
    SELECT
        c.id_concessionarias,
        c.concessionaria,
        e.sigla AS uf,
        COALESCE(SUM(v.valor_pago), 0) AS faturamento,
        COUNT(v.id_vendas) AS quantidade
    FROM concessionarias c
    JOIN cidades ci ON ci.id_cidades = c.id_cidades
    JOIN estados e ON e.id_estados = ci.id_estados
    LEFT JOIN vendas v
        ON v.id_concessionarias = c.id_concessionarias
        AND v.data_venda BETWEEN :inicio AND :fim
    GROUP BY c.id_concessionarias, c.concessionaria, e.sigla
    ORDER BY faturamento DESC
"""

_FATURAMENTO_POR_ESTADO_SQL = """
    SELECT
        e.estado,
        e.sigla AS uf,
        SUM(v.valor_pago) AS faturamento,
        COUNT(*) AS quantidade
    FROM vendas v
    JOIN concessionarias c ON c.id_concessionarias = v.id_concessionarias
    JOIN cidades ci ON ci.id_cidades = c.id_cidades
    JOIN estados e ON e.id_estados = ci.id_estados
    WHERE v.data_venda BETWEEN :inicio AND :fim
    GROUP BY e.id_estados, e.estado, e.sigla
    ORDER BY faturamento DESC
"""

_FATURAMENTO_POR_CIDADE_SQL = """
    SELECT
        ci.cidade,
        e.sigla AS uf,
        SUM(v.valor_pago) AS faturamento,
        COUNT(*) AS quantidade
    FROM vendas v
    JOIN concessionarias c ON c.id_concessionarias = v.id_concessionarias
    JOIN cidades ci ON ci.id_cidades = c.id_cidades
    JOIN estados e ON e.id_estados = ci.id_estados
    WHERE v.data_venda BETWEEN :inicio AND :fim
    GROUP BY ci.id_cidades, ci.cidade, e.sigla
    ORDER BY faturamento DESC
"""

_LISTAR_CONCESSIONARIAS_SQL = """
    SELECT id_concessionarias, concessionaria
    FROM concessionarias
    ORDER BY concessionaria
"""

_LISTAR_VEICULOS_SQL = """
    SELECT id_veiculos, nome, tipo, valor
    FROM veiculos
    ORDER BY nome
"""

_RESUMO_COMERCIAL_SQL = """
    SELECT
        COALESCE(SUM(v.valor_pago), 0) AS faturamento_total,
        COUNT(v.id_vendas) AS quantidade,
        COALESCE(AVG(v.valor_pago), 0) AS ticket_medio,
        COALESCE(AVG(vz.valor - v.valor_pago), 0) AS desconto_medio,
        COALESCE(AVG((vz.valor - v.valor_pago) / NULLIF(vz.valor, 0)), 0)
            AS desconto_percentual_medio
    FROM vendas v
    JOIN veiculos vz ON vz.id_veiculos = v.id_veiculos
    WHERE v.data_venda BETWEEN :inicio AND :fim
        AND (:id_concessionaria IS NULL OR v.id_concessionarias = :id_concessionaria)
"""

_RANKING_VENDEDORES_SQL = """
    SELECT
        vd.id_vendedores,
        vd.nome AS vendedor,
        c.concessionaria,
        COALESCE(SUM(v.valor_pago), 0) AS faturamento,
        COUNT(v.id_vendas) AS quantidade
    FROM vendedores vd
    JOIN concessionarias c ON c.id_concessionarias = vd.id_concessionarias
    LEFT JOIN vendas v
        ON v.id_vendedores = vd.id_vendedores
        AND v.data_venda BETWEEN :inicio AND :fim
    WHERE (:id_concessionaria IS NULL OR vd.id_concessionarias = :id_concessionaria)
    GROUP BY vd.id_vendedores, vd.nome, c.concessionaria
    ORDER BY faturamento DESC
"""

_MODELOS_MAIS_VENDIDOS_SQL = """
    SELECT
        vz.nome AS modelo,
        vz.tipo,
        COUNT(v.id_vendas) AS quantidade,
        COALESCE(SUM(v.valor_pago), 0) AS faturamento
    FROM vendas v
    JOIN veiculos vz ON vz.id_veiculos = v.id_veiculos
    WHERE v.data_venda BETWEEN :inicio AND :fim
        AND (:id_concessionaria IS NULL OR v.id_concessionarias = :id_concessionaria)
    GROUP BY vz.nome, vz.tipo
    ORDER BY quantidade DESC
"""

_DESCONTO_MEDIO_POR_VENDEDOR_SQL = """
    SELECT
        vd.id_vendedores,
        vd.nome AS vendedor,
        COALESCE(AVG(vz.valor - v.valor_pago), 0) AS desconto_medio,
        COALESCE(AVG((vz.valor - v.valor_pago) / NULLIF(vz.valor, 0)), 0)
            AS desconto_percentual_medio
    FROM vendas v
    JOIN vendedores vd ON vd.id_vendedores = v.id_vendedores
    JOIN veiculos vz ON vz.id_veiculos = v.id_veiculos
    WHERE v.data_venda BETWEEN :inicio AND :fim
        AND (:id_concessionaria IS NULL OR v.id_concessionarias = :id_concessionaria)
    GROUP BY vd.id_vendedores, vd.nome
    ORDER BY desconto_medio DESC
"""

_COMPARACAO_COMERCIAL_CONCESSIONARIAS_SQL = """
    SELECT
        c.id_concessionarias,
        c.concessionaria,
        COALESCE(SUM(v.valor_pago), 0) AS faturamento,
        COUNT(v.id_vendas) AS quantidade,
        COALESCE(AVG(v.valor_pago), 0) AS ticket_medio,
        COALESCE(AVG(vz.valor - v.valor_pago), 0) AS desconto_medio,
        COALESCE(AVG((vz.valor - v.valor_pago) / NULLIF(vz.valor, 0)), 0)
            AS desconto_percentual_medio
    FROM concessionarias c
    LEFT JOIN vendas v
        ON v.id_concessionarias = c.id_concessionarias
        AND v.data_venda BETWEEN :inicio AND :fim
    LEFT JOIN veiculos vz ON vz.id_veiculos = v.id_veiculos
    GROUP BY c.id_concessionarias, c.concessionaria
    ORDER BY faturamento DESC
"""


def _intervalo(data_inicio: date, data_fim: date) -> dict[str, datetime]:
    """Converte o período em datas num intervalo inclusivo de timestamps.

    `data_venda` é `timestamptz`: comparar com uma `date` faria o fim valer
    00:00 do último dia, deixando de fora todas as vendas desse dia.
    """
    return {
        "inicio": datetime.combine(data_inicio, time.min),
        "fim": datetime.combine(data_fim, time.max),
    }


@st.cache_data(ttl=_TTL_SIMPLES)
def faturamento_total_periodo(data_inicio: date, data_fim: date) -> pd.DataFrame:
    """Faturamento total (soma de `valor_pago`) no período informado."""
    return run_query(_FATURAMENTO_TOTAL_SQL, _intervalo(data_inicio, data_fim))


@st.cache_data(ttl=_TTL_SIMPLES)
def quantidade_vendas_periodo(data_inicio: date, data_fim: date) -> pd.DataFrame:
    """Quantidade de vendas realizadas no período informado."""
    return run_query(_QUANTIDADE_VENDAS_SQL, _intervalo(data_inicio, data_fim))


@st.cache_data(ttl=_TTL_SIMPLES)
def resumo_vendas_periodo(data_inicio: date, data_fim: date) -> pd.DataFrame:
    """Faturamento total, quantidade e ticket médio no período informado."""
    return run_query(_RESUMO_VENDAS_SQL, _intervalo(data_inicio, data_fim))


@st.cache_data(ttl=_TTL_SIMPLES)
def evolucao_diaria_periodo(data_inicio: date, data_fim: date) -> pd.DataFrame:
    """Faturamento e quantidade por dia (UTC, fuso do banco) no período."""
    return run_query(_EVOLUCAO_DIARIA_SQL, _intervalo(data_inicio, data_fim))


@st.cache_data(ttl=_TTL_JOINS)
def vendas_por_concessionaria_periodo(
    data_inicio: date, data_fim: date
) -> pd.DataFrame:
    """Faturamento e quantidade por concessionária no período informado.

    Usa LEFT JOIN a partir de `concessionarias` para que toda concessionária
    apareça mesmo sem nenhuma venda no período (faturamento/quantidade = 0).
    """
    return run_query(_VENDAS_POR_CONCESSIONARIA_SQL, _intervalo(data_inicio, data_fim))


@st.cache_data(ttl=_TTL_JOINS)
def faturamento_por_estado_periodo(data_inicio: date, data_fim: date) -> pd.DataFrame:
    """Faturamento e quantidade por estado no período informado (consulta com joins)."""
    return run_query(_FATURAMENTO_POR_ESTADO_SQL, _intervalo(data_inicio, data_fim))


@st.cache_data(ttl=_TTL_JOINS)
def faturamento_por_cidade_periodo(data_inicio: date, data_fim: date) -> pd.DataFrame:
    """Faturamento e quantidade por cidade da concessionária no período (joins)."""
    return run_query(_FATURAMENTO_POR_CIDADE_SQL, _intervalo(data_inicio, data_fim))


@st.cache_data(ttl=_TTL_SIMPLES)
def listar_concessionarias() -> pd.DataFrame:
    """Lista todas as concessionárias (id e nome), para uso em filtros."""
    return run_query(_LISTAR_CONCESSIONARIAS_SQL)


@st.cache_data(ttl=_TTL_SIMPLES)
def listar_veiculos() -> pd.DataFrame:
    """Catálogo de veículos (id, nome, tipo, preço de tabela), em ordem de nome.

    Usado para fixar a cor de cada modelo nos gráficos (a cor segue o modelo,
    não a posição no ranking).
    """
    return run_query(_LISTAR_VEICULOS_SQL)


@st.cache_data(ttl=_TTL_JOINS)
def resumo_comercial_periodo(
    data_inicio: date, data_fim: date, id_concessionaria: int | None = None
) -> pd.DataFrame:
    """Faturamento, quantidade, ticket médio e desconto médio (R$ e %) no período.

    Filtrável por concessionária (a da venda). Desconto negativo = venda acima
    do preço de tabela; não é filtrado.
    """
    return run_query(
        _RESUMO_COMERCIAL_SQL,
        {**_intervalo(data_inicio, data_fim), "id_concessionaria": id_concessionaria},
    )


@st.cache_data(ttl=_TTL_JOINS)
def ranking_vendedores_periodo(
    data_inicio: date, data_fim: date, id_concessionaria: int | None = None
) -> pd.DataFrame:
    """Faturamento e quantidade por vendedor (`id_vendedores`) no período.

    Usa LEFT JOIN a partir de `vendedores` para que todo vendedor apareça
    mesmo sem nenhuma venda no período (faturamento/quantidade = 0). Agrupa
    por id porque há vendedores homônimos em unidades diferentes.
    """
    return run_query(
        _RANKING_VENDEDORES_SQL,
        {**_intervalo(data_inicio, data_fim), "id_concessionaria": id_concessionaria},
    )


@st.cache_data(ttl=_TTL_JOINS)
def modelos_mais_vendidos_periodo(
    data_inicio: date, data_fim: date, id_concessionaria: int | None = None
) -> pd.DataFrame:
    """Modelos de veículo mais vendidos (quantidade e faturamento) no período."""
    return run_query(
        _MODELOS_MAIS_VENDIDOS_SQL,
        {**_intervalo(data_inicio, data_fim), "id_concessionaria": id_concessionaria},
    )


@st.cache_data(ttl=_TTL_JOINS)
def desconto_medio_por_vendedor_periodo(
    data_inicio: date, data_fim: date, id_concessionaria: int | None = None
) -> pd.DataFrame:
    """Desconto médio (`veiculos.valor - vendas.valor_pago`) por vendedor no período.

    Valores negativos (venda acima do preço de tabela) não são filtrados.
    """
    return run_query(
        _DESCONTO_MEDIO_POR_VENDEDOR_SQL,
        {**_intervalo(data_inicio, data_fim), "id_concessionaria": id_concessionaria},
    )


@st.cache_data(ttl=_TTL_JOINS)
def comparacao_comercial_concessionarias_periodo(
    data_inicio: date, data_fim: date
) -> pd.DataFrame:
    """Faturamento, quantidade, ticket médio e desconto médio por concessionária.

    Sempre inclui todas as concessionárias, para comparação entre unidades.
    """
    return run_query(
        _COMPARACAO_COMERCIAL_CONCESSIONARIAS_SQL, _intervalo(data_inicio, data_fim)
    )
