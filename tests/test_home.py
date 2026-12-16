"""Testes da homepage (spec 05): conteúdo oficial, acessibilidade e ausência de coleta."""

import re
from pathlib import Path

import pytest

from src import conteudo_home as ch
from src.formatacao import formatar_moeda
from src.ui.home import html_home

_RAIZ = Path(__file__).resolve().parents[1]
_OFICIAL = _RAIZ / "docs" / "referencias" / "conteudo-oficial-homepage.txt"


def _normalizar(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


@pytest.fixture(scope="module")
def oficial() -> str:
    return _normalizar(_OFICIAL.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def html() -> str:
    return html_home()


def test_oito_modelos_com_nomes_unicos():
    assert ch.total_modelos() == 8
    assert len({m.nome for m in ch.MODELOS}) == 8


@pytest.mark.parametrize("modelo", ch.MODELOS, ids=lambda m: m.nome)
def test_modelo_igual_ao_conteudo_oficial(modelo, oficial):
    assert f"{modelo.nome}: {_normalizar(modelo.descricao)}" in oficial
    assert modelo.categoria in oficial
    assert formatar_moeda(modelo.preco, casas=0) in oficial


@pytest.mark.parametrize(
    "trecho",
    [
        ch.FRASE_EXPORTACAO, ch.FRASE_ENGENHARIA, ch.FRASE_AUTONOMIA, ch.FRASE_SEGURANCA,
        ch.FRASE_DIAGNOSTICO, ch.FRASE_INOVACAO, ch.FRASE_MANIFESTO,
        ch.CONTATO_ENDERECO, ch.CONTATO_EMAIL, ch.CONTATO_TELEFONE, ch.COPYRIGHT,
        f"mais de {ch.PAISES_EXPORTACAO} países",
    ],
)
def test_trechos_existem_no_conteudo_oficial(trecho, oficial):
    assert _normalizar(trecho) in oficial


def test_destaques_numericos_derivados_do_conteudo():
    assert ch.menor_preco() == min(m.preco for m in ch.MODELOS)


def test_home_mostra_todos_os_modelos_com_preco(html):
    for m in ch.MODELOS:
        assert m.nome in html
        assert formatar_moeda(m.preco, casas=0) in html


def test_toda_imagem_tem_alt_e_arquivo_local(html):
    imagens = re.findall(r"<img\b[^>]*>", html)
    assert imagens
    for tag in imagens:
        assert re.search(r'\balt="[^"]*"', tag), f"<img> sem alt: {tag}"
        if 'src="data:image/svg+xml,' in tag:
            # Ícone de traço embutido: só decorativo.
            assert 'alt=""' in tag and 'aria-hidden="true"' in tag, tag[:80]
            continue
        src = re.search(r'\bsrc="app/(static/[^"]+)"', tag)
        assert src, f"<img> fora de static/: {tag}"
        assert (_RAIZ / src.group(1)).is_file(), f"arquivo ausente: {src.group(1)}"


def test_home_nao_coleta_dados_nem_executa_script(html):
    minusculo = html.lower()
    for proibido in ("<form", "<input", "<textarea", "<script", "javascript:"):
        assert proibido not in minusculo


def test_ctas_usam_o_contato_oficial(html):
    for link in re.findall(r'href="(mailto:[^"?]+)', html):
        assert link == f"mailto:{ch.CONTATO_EMAIL}"
    assert 'href="tel:+551112345678"' in html


def test_ancoras_da_navegacao_existem(html):
    for ancora in re.findall(r'href="#([\w-]+)"', html):
        assert f'id="{ancora}"' in html, f"âncora sem destino: #{ancora}"
