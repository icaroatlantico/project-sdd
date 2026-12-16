"""HTML da homepage NovaDrive Motors (spec 05). Função pura, sem Streamlit.

Estrutura: sub-navegação · hero · tecnologia · modelos · próximos lançamentos ·
presença global · manifesto · contato · rodapé. Estilos em `estilos.css_home()` (classes
`nd-*`). O HTML é renderizado com `st.html` (sanitizado, sem iframe, sem JS).
"""

from __future__ import annotations

from urllib.parse import quote

from src import conteudo_home as conteudo
from src.formatacao import formatar_moeda, formatar_moeda_compacta
from src.ui.componentes import esc, icone
from src.ui.tokens import CORES_SEMANTICAS as C

IMG = "app/static/img"
# Fotos de veículo em 16:9 (832×468; a do SpeedFury, 1664×936). width/height só reservam a proporção.
FOTO_LARGURA, FOTO_ALTURA = 832, 468

# Traços dos ícones (24x24). Viram <img> decorativo via `componentes.icone`,
# porque o sanitizador do `st.html` remove <svg> inline.
TRACOS = {
    "volante": (
        '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.2"/>'
        '<path d="M3.6 10.2c2.6-.7 5.4-1 8.4-1s5.8.3 8.4 1"/>'
        '<path d="M10.4 13.8 7 20.2M13.6 13.8 17 20.2"/>'
    ),
    "escudo": (
        '<path d="M12 3 4.5 6v5.4c0 4.6 3.1 8.4 7.5 9.6 4.4-1.2 7.5-5 7.5-9.6V6L12 3Z"/>'
        '<path d="m8.8 12.2 2.2 2.2 4.4-4.6"/>'
    ),
    "diagnostico": (
        '<rect x="3" y="4" width="18" height="14" rx="3"/>'
        '<path d="M6.5 11.5h2.6l1.6-3.4 2.6 6.4 1.6-3h2.6"/><path d="M8 21h8"/>'
    ),
    "seta": ('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    "local": (
        '<path d="M12 21s-7-6.2-7-11.6A7 7 0 0 1 19 9.4C19 14.8 12 21 12 21Z"/>'
        '<circle cx="12" cy="9.5" r="2.5"/>'
    ),
    "email": ('<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>'),
    "telefone": (
        '<path d="M5 4h3.2l1.6 4-2 1.3a11 11 0 0 0 6.9 6.9l1.3-2 4 1.6V19a2 2 0 0 1-2 2'
        'A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/>'
    ),
}


def _icone(nome: str, cor: str = C.home_destaque_suave, tamanho: int = 22) -> str:
    return icone(TRACOS[nome], cor, tamanho)


def _seta(cor: str) -> str:
    return icone(TRACOS["seta"], cor, 18, espessura=1.8)


_SECOES = (
    ("tecnologia", "Tecnologia"),
    ("modelos", "Modelos"),
    ("lancamentos", "Lançamentos"),
    ("presenca", "Presença global"),
    ("contato", "Contato"),
)


def mailto(assunto: str) -> str:
    """Link de e-mail para o contato oficial, com assunto (sem coletar dados)."""
    return f"mailto:{conteudo.CONTATO_EMAIL}?subject={quote(assunto)}"


def _tel() -> str:
    digitos = "".join(ch for ch in conteudo.CONTATO_TELEFONE if ch.isdigit())
    return f"tel:+55{digitos}"


def _subnav() -> str:
    links = "".join(f'<a href="#{ancora}">{esc(rotulo)}</a>' for ancora, rotulo in _SECOES)
    return (
        '<nav class="nd-subnav nd-anim" aria-label="Seções da página">'
        f'<div class="nd-subnav__trilho">{links}</div></nav>'
    )


def _hero() -> str:
    destaque = conteudo.modelo("SpeedFury")
    numeros = (
        (f"{conteudo.PAISES_EXPORTACAO}+", "países recebem veículos NovaDrive"),
        (str(conteudo.total_modelos()), "modelos na linha atual"),
        (formatar_moeda_compacta(conteudo.menor_preco()), "preço inicial da linha"),
    )
    numeros_html = "".join(
        f'<div><span class="nd-numero__valor">{esc(v)}</span>'
        f'<span class="nd-numero__rotulo">{esc(r)}</span></div>'
        for v, r in numeros
    )
    return f"""
<section class="nd-hero" aria-labelledby="nd-hero-titulo">
  <div class="nd-wrap nd-hero__grade">
    <div>
      <span class="nd-eyebrow nd-anim">Orgulhosamente brasileira</span>
      <h1 class="nd-hero__titulo nd-anim nd-anim--1" id="nd-hero-titulo">
        Veículos que não apenas se movem. <em class="nd-gradiente">Eles inspiram.</em>
      </h1>
      <p class="nd-lead nd-anim nd-anim--2">{esc(conteudo.FRASE_EXPORTACAO)}</p>
      <div class="nd-acoes nd-anim nd-anim--3">
        <a class="nd-btn nd-btn--primario" href="#modelos">Conheça os modelos {_seta(C.home_botao_texto)}</a>
        <a class="nd-btn nd-btn--fantasma" href="{esc(mailto("Solicitação de proposta"))}">Solicite uma proposta</a>
      </div>
      <div class="nd-numeros nd-anim nd-anim--4">{numeros_html}</div>
    </div>
    <figure class="nd-hero__visual nd-anim nd-anim--2">
      <img src="{IMG}/{destaque.imagem}" alt="{esc(destaque.nome)}, {esc(destaque.categoria.lower())} NovaDrive" width="{FOTO_LARGURA}" height="{FOTO_ALTURA}">
      <figcaption class="nd-hero__legenda">
        <div><strong>{esc(destaque.nome)}</strong><span>{esc(destaque.categoria)} · {esc(formatar_moeda(destaque.preco, casas=0))}</span></div>
        <span class="nd-pilula"><i></i>Tecnologia autônoma</span>
      </figcaption>
    </figure>
  </div>
</section>"""


def _tecnologia() -> str:
    pilares = (
        ("volante", "Condução autônoma e semi-autônoma", conteudo.FRASE_AUTONOMIA),
        ("escudo", "Segurança e prevenção de colisão", conteudo.FRASE_SEGURANCA),
        (
            "diagnostico",
            "Auto Diagnóstico e Manutenção Preditiva",
            "Sistema avançado " + conteudo.FRASE_DIAGNOSTICO,
        ),
    )
    cards = "".join(
        f"""<article class="nd-pilar"><span class="nd-pilar__num">0{i}</span>
<div class="nd-pilar__icone">{_icone(nome_icone, tamanho=26)}</div><h3>{esc(titulo)}</h3><p>{esc(texto)}</p></article>"""
        for i, (nome_icone, titulo, texto) in enumerate(pilares, start=1)
    )
    return f"""
<section class="nd-secao nd-secao--faixa" id="tecnologia" aria-labelledby="nd-tec-titulo">
  <div class="nd-wrap">
    <div class="nd-secao__cab">
      <div><span class="nd-eyebrow">Engenharia de ponta</span>
        <h2 class="nd-h2" id="nd-tec-titulo">Mais do que meios de transporte: verdadeiras obras de engenharia.</h2></div>
      <p class="nd-lead">{esc(conteudo.FRASE_ENGENHARIA)}</p>
    </div>
    <div class="nd-pilares">{cards}</div>
  </div>
</section>"""


def _card_modelo(m: conteudo.Modelo) -> str:
    return f"""<article class="nd-modelo">
  <div class="nd-modelo__foto">
    <img src="{IMG}/{m.imagem}" alt="{esc(m.nome)} — {esc(m.categoria)}" loading="lazy" width="{FOTO_LARGURA}" height="{FOTO_ALTURA}">
    <span class="nd-pilula">{esc(m.categoria)}</span>
  </div>
  <div class="nd-modelo__corpo">
    <h3 class="nd-modelo__nome">{esc(m.nome)}</h3>
    <p class="nd-modelo__desc">{esc(m.descricao)}</p>
    <div class="nd-modelo__rodape">
      <div class="nd-modelo__preco"><small>A partir de</small><strong>{esc(formatar_moeda(m.preco, casas=0))}</strong></div>
      <a class="nd-modelo__cta" href="{esc(mailto(f"Proposta - {m.nome}"))}">Solicite uma proposta {_seta(C.home_destaque_suave)}</a>
    </div>
  </div>
</article>"""


def _modelos() -> str:
    cards = "".join(_card_modelo(m) for m in conteudo.MODELOS)
    return f"""
<section class="nd-secao" id="modelos" aria-labelledby="nd-mod-titulo">
  <div class="nd-wrap">
    <div class="nd-secao__cab">
      <div><span class="nd-eyebrow">Linha NovaDrive</span>
        <h2 class="nd-h2" id="nd-mod-titulo">{conteudo.total_modelos()} modelos. Uma mesma engenharia.</h2></div>
      <p class="nd-lead">De SUVs compactas a superesportivos: escolha o seu NovaDrive e solicite uma proposta.</p>
    </div>
    <div class="nd-modelos">{cards}</div>
  </div>
</section>"""


def _card_lancamento(lanc: conteudo.Lancamento) -> str:
    return f"""<article class="nd-lanc">
  <div class="nd-lanc__foto">
    <img src="{IMG}/{lanc.imagem}" alt="{esc(lanc.nome)}, próximo lançamento NovaDrive" loading="lazy" width="{FOTO_LARGURA}" height="{FOTO_ALTURA}">
    <span class="nd-pilula"><i></i>Em breve</span>
  </div>
  <div class="nd-lanc__corpo"><h3 class="nd-lanc__nome">{esc(lanc.nome)}</h3></div>
</article>"""


def _lancamentos() -> str:
    cards = "".join(_card_lancamento(lanc) for lanc in conteudo.LANCAMENTOS)
    return f"""
<section class="nd-secao nd-secao--sequencia" id="lancamentos" aria-labelledby="nd-lanc-titulo">
  <div class="nd-wrap">
    <div class="nd-secao__cab">
      <div><span class="nd-eyebrow">Próximos lançamentos</span>
        <h2 class="nd-h2" id="nd-lanc-titulo">{len(conteudo.LANCAMENTOS)} novidades a caminho.</h2></div>
      <p class="nd-lead">Os próximos veículos da marca. Preços e especificações ainda não foram divulgados.</p>
    </div>
    <div class="nd-lancamentos">{cards}</div>
  </div>
</section>"""


def _presenca() -> str:
    return f"""
<section class="nd-secao nd-secao--faixa" id="presenca" aria-labelledby="nd-pre-titulo">
  <div class="nd-wrap nd-presenca">
    <div>
      <span class="nd-eyebrow">Presença global</span>
      <h2 class="nd-h2" id="nd-pre-titulo">Do Brasil para o mundo.</h2>
      <span class="nd-presenca__numero nd-gradiente">{conteudo.PAISES_EXPORTACAO}+</span>
      <span class="nd-presenca__numero-rotulo">países recebem veículos NovaDrive</span>
      <p class="nd-lead" style="margin-top:28px">{esc(conteudo.FRASE_EXPORTACAO)}</p>
    </div>
    <figure class="nd-presenca__mapa">
      <img src="{IMG}/mapa-presenca.webp" alt="Mapa de países com destaque para os mercados de exportação da NovaDrive Motors" loading="lazy" width="1048" height="529">
      <figcaption class="nd-mapa-legenda">
        <span><i style="background:{C.home_destaque}"></i>Países de exportação</span>
        <span><i style="background:{C.home_mapa_demais}"></i>Demais países</span>
      </figcaption>
    </figure>
  </div>
</section>"""


def _manifesto() -> str:
    return f"""
<section class="nd-manifesto" aria-label="Manifesto">
  <div class="nd-wrap">
    <img src="{IMG}/emblema-claro.png" alt="" width="64" height="64">
    <blockquote>“A NovaDrive Motors {esc(conteudo.FRASE_MANIFESTO.split("; ")[0])};
      <em class="nd-gradiente">{esc(conteudo.FRASE_MANIFESTO.split("; ")[1])}</em>”</blockquote>
    <cite>NovaDrive Motors</cite>
  </div>
</section>"""


def _contato() -> str:
    canais = (
        ("local", "Endereço", conteudo.CONTATO_ENDERECO, None),
        ("email", "E-mail", conteudo.CONTATO_EMAIL, mailto("Contato pelo site")),
        ("telefone", "Telefone", conteudo.CONTATO_TELEFONE, _tel()),
    )
    cards = []
    for nome_icone, rotulo, valor, link in canais:
        corpo = (
            f'<span class="nd-contato__icone">{_icone(nome_icone)}</span>'
            # <wbr> depois do "@": no celular o e-mail quebra ali, não no meio do domínio.
            f"<div><small>{esc(rotulo)}</small>"
            f"<strong>{esc(valor).replace('@', '@<wbr>')}</strong></div>"
        )
        if link:
            cards.append(f'<a class="nd-contato" href="{esc(link)}">{corpo}</a>')
        else:
            cards.append(f'<div class="nd-contato">{corpo}</div>')
    return f"""
<section class="nd-secao" id="contato" aria-labelledby="nd-con-titulo">
  <div class="nd-wrap">
    <div class="nd-secao__cab">
      <div><span class="nd-eyebrow">Fale com a NovaDrive</span>
        <h2 class="nd-h2" id="nd-con-titulo">Entre em Contato</h2></div>
      <p class="nd-lead">Solicite uma proposta, tire dúvidas sobre a linha ou fale com a nossa equipe.</p>
    </div>
    <div class="nd-contatos">{"".join(cards)}</div>
    <div class="nd-carreiras">
      <div><h3>Trabalhe Conosco</h3><p>Faça parte da equipe NovaDrive Motors.</p></div>
      <a class="nd-btn nd-btn--primario" href="{esc(mailto("Trabalhe Conosco"))}">Enviar currículo {_seta(C.home_botao_texto)}</a>
    </div>
  </div>
</section>"""


def _rodape() -> str:
    links = "".join(f'<a href="#{ancora}">{esc(rotulo)}</a>' for ancora, rotulo in _SECOES)
    return f"""
<footer class="nd-rodape">
  <div class="nd-wrap nd-rodape__linha">
    <img src="{IMG}/logo-horizontal-claro.png" alt="NovaDrive Motors" width="196" height="48">
    <nav aria-label="Rodapé">{links}</nav>
    <p>{esc(conteudo.COPYRIGHT)}</p>
  </div>
</footer>"""


def html_home() -> str:
    """HTML completo da homepage."""
    return (
        '<div class="nd-home">'
        + _subnav() + _hero() + _tecnologia() + _modelos() + _lancamentos()
        + _presenca() + _manifesto() + _contato() + _rodape()
        + "</div>"
    )
