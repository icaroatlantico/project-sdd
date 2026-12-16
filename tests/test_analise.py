"""Testes das transformações de apresentação (src/analise.py)."""

from datetime import date

import pandas as pd

from src.analise import (
    ROTULO_OUTROS,
    mapa_de_cores,
    participacao,
    razao,
    rotulo_curto_concessionaria,
    serie_diaria_completa,
    top_n_com_outros,
    variacao,
)


def test_variacao_relativa_e_sem_base():
    assert variacao(110, 100) == 0.1
    assert variacao(90, 100) == -0.1
    assert variacao(100, 0) is None


def test_razao_segura():
    assert razao(10, 4) == 2.5
    assert razao(10, 0) == 0.0


def test_serie_diaria_completa_preenche_dias_sem_venda_com_zero():
    df = pd.DataFrame(
        {"dia": [date(2026, 12, 2)], "faturamento": [500.0], "quantidade": [2]}
    )
    serie = serie_diaria_completa(df, date(2026, 12, 1), date(2026, 12, 3))
    assert list(serie["dia"]) == [date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 3)]
    assert list(serie["faturamento"]) == [0.0, 500.0, 0.0]
    assert list(serie["quantidade"]) == [0.0, 2.0, 0.0]


def test_serie_diaria_completa_aceita_resultado_vazio():
    serie = serie_diaria_completa(pd.DataFrame(), date(2026, 12, 1), date(2026, 12, 2))
    assert len(serie) == 2 and serie["faturamento"].sum() == 0


def test_participacao_soma_um_e_zero_sem_total():
    assert participacao(pd.Series([1.0, 3.0])).tolist() == [0.25, 0.75]
    assert participacao(pd.Series([0.0, 0.0])).tolist() == [0.0, 0.0]


def test_top_n_com_outros_dobra_o_resto():
    df = pd.DataFrame({"modelo": list("ABCDEF"), "qtd": [10, 8, 6, 4, 2, 1], "fat": [1] * 6})
    resultado = top_n_com_outros(df, "modelo", "qtd", n=4, colunas_soma=("fat",))
    assert list(resultado["modelo"]) == ["A", "B", "C", "D", ROTULO_OUTROS]
    assert resultado["qtd"].iloc[-1] == 3
    assert resultado["fat"].iloc[-1] == 2
    assert len(resultado) <= 5


def test_top_n_sem_resto_nao_cria_outros():
    df = pd.DataFrame({"modelo": ["A", "B"], "qtd": [2, 1]})
    assert ROTULO_OUTROS not in set(top_n_com_outros(df, "modelo", "qtd", n=4)["modelo"])


def test_rotulo_curto_remove_prefixo_da_rede():
    assert rotulo_curto_concessionaria("Concessionária NovaDrive Motors Aracaju") == "Aracaju"
    assert rotulo_curto_concessionaria("concessionária novadrive motors São Paulo") == "São Paulo"
    assert rotulo_curto_concessionaria("Outra Loja") == "Outra Loja"


def test_mapa_de_cores_segue_a_entidade_nao_o_rank():
    paleta = ("#1", "#2", "#3")
    cores = mapa_de_cores(["A", "B", "C"], paleta)
    assert cores == {"A": "#1", "B": "#2", "C": "#3"}
    # Reordenar o ranking não muda a cor de cada nome.
    assert [cores[n] for n in ["C", "A"]] == ["#3", "#1"]
