"""Testes dos componentes HTML e do CSS do design system (spec 04)."""

import re
from urllib.parse import unquote

import pytest

from src.ui import componentes as ui
from src.ui.estilos import css_global, css_home, css_painel
from src.ui.home import html_home
from src.ui.tokens import ORDEM_SERIES, valores_primitivos

_COR = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)")


def _cores(texto: str) -> set[str]:
    return {re.sub(r"\s+", "", c).lower() for c in _COR.findall(texto)}


# ---------------------------------------------------------------------------
# Stat tile
# ---------------------------------------------------------------------------

def test_stat_tile_sem_comparacao_nao_mostra_delta():
    html = ui.stat_tile("Faturamento", "R$ 1,2 mi")
    assert "Faturamento" in html and "R$ 1,2 mi" in html
    assert "nd-kpi__delta" not in html


def test_stat_tile_delta_positivo_com_seta_texto_e_periodo():
    html = ui.stat_tile("Faturamento", "R$ 1,2 mi", delta=0.123, comparacao="01/11–16/11/2026")
    assert "nd-delta--alta" in html
    assert "▲" in html and "+12,3%" in html
    assert "vs. 01/11–16/11/2026" in html


def test_stat_tile_delta_negativo():
    html = ui.stat_tile("Faturamento", "R$ 1,2 mi", delta=-0.05, comparacao="período anterior")
    assert "nd-delta--baixa" in html and "▼" in html


def test_stat_tile_delta_zero_e_neutro():
    html = ui.stat_tile("Faturamento", "R$ 1,2 mi", delta=0.0, comparacao="período anterior")
    assert "nd-delta--neutra" in html and "■" in html


def test_stat_tile_sem_base_de_comparacao_nao_inventa_delta():
    html = ui.stat_tile("Faturamento", "R$ 1,2 mi", delta=None, comparacao="01/11–16/11/2026")
    assert "Sem base de comparação" in html
    assert "%" not in html.split("nd-kpi__delta", 1)[1]


def test_stat_tile_polaridade_negativa_inverte_a_cor_mas_nao_a_seta():
    html = ui.stat_tile("Custo", "R$ 10", delta=0.2, comparacao="x", polaridade="negativa")
    assert "▲" in html and "nd-delta--baixa" in html


def test_stat_tile_polaridade_neutra_nao_julga():
    html = ui.stat_tile("Desconto", "3%", delta=0.2, comparacao="x", polaridade="neutra")
    assert "nd-delta--neutra" in html and "▲" in html


def test_stat_tile_delta_em_pontos_percentuais():
    html = ui.stat_tile("Desconto", "3,0%", delta=0.004, comparacao="x", delta_em_pontos=True)
    assert "+0,4 p.p." in html


def test_stat_tile_heroi_inativo_nota_e_sparkline():
    html = ui.stat_tile("A", "B", heroi=True, nota="estimativa simples", tendencia=[1, 2, 3])
    assert "nd-kpi--heroi" in html
    assert "estimativa simples" in html and "nd-kpi__nota" in html
    assert "nd-spark" in html and 'role="img"' in html
    assert "nd-kpi--inativo" in ui.stat_tile("A", "—", inativo=True)


def test_stat_tile_escapa_texto_vindo_do_banco():
    html = ui.stat_tile("<script>", "1")
    assert "<script>" not in html and "&lt;script&gt;" in html


def test_linha_kpis_aplica_proporcoes_em_fr():
    html = ui.linha_kpis(["<i></i>", "<i></i>"], (4, 2.5))
    assert "minmax(0, 4fr) minmax(0, 2.5fr)" in html


# ---------------------------------------------------------------------------
# Sparkline
# ---------------------------------------------------------------------------

def test_sparkline_precisa_de_dois_pontos():
    assert ui.sparkline([1]) == ""
    assert ui.sparkline([None, 1, None]) == ""


def test_sparkline_none_interrompe_a_linha():
    continua = unquote(ui.sparkline([1, 2, 3, 4]))
    quebrada = unquote(ui.sparkline([1, 2, None, 3, 4]))
    assert continua.count("<polyline") == 1
    assert quebrada.count("<polyline") == 2


# ---------------------------------------------------------------------------
# Cabeçalhos, notas, estados
# ---------------------------------------------------------------------------

def test_cabecalho_painel_tem_titulo_proposito_e_chips():
    html = ui.cabecalho_painel("Área", "Título", "Propósito.", [ui.chip("Ana", "Responsável:")])
    assert "<h1" in html and "Título" in html and "Propósito." in html
    assert "<strong>Responsável:</strong> Ana" in html


def test_nota_tem_icone_e_papel_de_nota():
    html = ui.nota("texto", "Atenção:")
    assert 'role="note"' in html and "<strong>Atenção:</strong>" in html


# ---------------------------------------------------------------------------
# Cores: tudo o que é literal no CSS/HTML vem dos tokens primitivos
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "nome, gerar",
    [
        ("css_global", css_global),
        ("css_painel", css_painel),
        ("css_home", css_home),
        ("html_home", html_home),
        ("stat_tile", lambda: ui.stat_tile(
            "A", "B", delta=0.1, comparacao="x", tendencia=[1, 2, None, 3], heroi=True
        )),
        ("legenda", lambda: ui.legenda([(ORDEM_SERIES[0], "Série")])),
    ],
)
def test_cores_literais_existem_nos_tokens(nome, gerar):
    fora = _cores(gerar()) - valores_primitivos()
    assert not fora, f"{nome}: cores fora dos tokens {sorted(fora)}"


def test_css_e_so_style_sem_script():
    for css in (css_global(), css_painel(), css_home()):
        assert css.startswith("<style>") and css.endswith("</style>")
        assert "<script" not in css.lower()


def test_css_respeita_movimento_reduzido():
    assert "prefers-reduced-motion" in css_home()


# ---------------------------------------------------------------------------
# Sanitizador do st.html (DOMPurify, perfil HTML) remove <svg> inline
# ---------------------------------------------------------------------------

def test_sparkline_e_icones_sao_img_com_data_uri():
    for html in (ui.sparkline([1, 3, 2]), ui.icone('<path d="M0 0h1"/>', ORDEM_SERIES[0])):
        assert "<svg" not in html
        assert '<img' in html and 'src="data:image/svg+xml,' in html
        assert "xmlns" in unquote(html)


def test_icone_decorativo_tem_alt_vazio():
    html = ui.icone('<path d="M0 0h1"/>', ORDEM_SERIES[0])
    assert 'alt=""' in html and 'aria-hidden="true"' in html


@pytest.mark.parametrize(
    "gerar",
    [html_home, lambda: ui.stat_tile("A", "B", tendencia=[1, 2, 3])],
)
def test_html_renderizado_nao_tem_svg_inline(gerar):
    assert "<svg" not in gerar()
