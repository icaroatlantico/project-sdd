"""CSS do design system NovaDrive, por contexto (spec 04/05).

As cores e medidas entram como variáveis CSS (`--nd-*`) geradas a partir de
`tokens.py`; o CSS abaixo só usa `var(--nd-…)`, nunca hex solto. Cada função
retorna um bloco `<style>` para `st.html` (bloco só de estilo vai para o
container de eventos do Streamlit e não ocupa espaço na página).

Seletores do Streamlit: apenas `data-testid` estáveis e classes `st-key-*`
de containers com `key` (risco documentado na spec 04: revisar em upgrades).
"""

from __future__ import annotations

from dataclasses import fields

from src.ui.tokens import COMPONENTE, CORES, CORES_SEMANTICAS, ESCALA, CoresSemanticas


def _variaveis() -> str:
    """Bloco :root com todos os tokens semânticos e de componente."""
    pares: dict[str, str] = {}
    for campo in fields(CoresSemanticas):
        valor = getattr(CORES_SEMANTICAS, campo.name)
        if isinstance(valor, str):
            pares[campo.name.replace("_", "-")] = valor
    pares.update(
        {
            "prata-100": CORES.prata_100,
            "fonte-ui": ESCALA.fonte_ui,
            "fonte-display": ESCALA.fonte_display,
            "raio-card": f"{COMPONENTE.raio_card}px",
            "raio-controle": f"{COMPONENTE.raio_controle}px",
            "padding-grupo": f"{COMPONENTE.padding_grupo}px",
            "padding-tile": f"{COMPONENTE.padding_tile}px",
            "gap": f"{COMPONENTE.gap_grade}px",
            "tam-heroi": f"{ESCALA.tamanho_hero}px",
            "tam-metrica": f"{ESCALA.tamanho_metrica}px",
            "tam-titulo": f"{ESCALA.tamanho_titulo}px",
            "tam-corpo": f"{ESCALA.tamanho_corpo}px",
            "tam-rodape": f"{ESCALA.tamanho_rodape}px",
        }
    )
    corpo = ";".join(f"--nd-{nome}:{valor}" for nome, valor in pares.items())
    return f":root{{{corpo}}}"


def _bloco(css: str) -> str:
    return f"<style>{_variaveis()}{css}</style>"


# ---------------------------------------------------------------------------
# Global (todas as páginas)
# ---------------------------------------------------------------------------

_CSS_GLOBAL = """
html, body { -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility; }
[data-testid="stHeader"] {
  background: var(--nd-cabecalho-fundo);
  backdrop-filter: saturate(160%) blur(14px);
  -webkit-backdrop-filter: saturate(160%) blur(14px);
  border-bottom: 1px solid var(--nd-borda);
}
[data-testid="stTopNavLink"] { font-weight: 500; }
[data-testid="stMainBlockContainer"] {
  max-width: 1320px;
  padding: 5.5rem 2.5rem 4rem;
}
@media (max-width: 640px) {
  [data-testid="stMainBlockContainer"] { padding: 5rem 1rem 3rem; }
}
.nd-num { font-variant-numeric: tabular-nums; }
.nd-ico { display: block; flex: none; }
"""


def css_global() -> str:
    """CSS comum a todas as páginas (cabeçalho, largura, tipografia)."""
    return _bloco(_CSS_GLOBAL)


# ---------------------------------------------------------------------------
# Painéis (dashboards, login e área corporativa — tema claro)
# ---------------------------------------------------------------------------

_CSS_PAINEL = """
.nd-cab { padding: 4px 0 2px; }
.nd-cab__eyebrow {
  font-size: var(--nd-tam-rodape); font-weight: 600; letter-spacing: .1em;
  text-transform: uppercase; color: var(--nd-acao);
}
.nd-cab__titulo {
  font-family: var(--nd-fonte-ui); font-size: 34px; font-weight: 700;
  letter-spacing: -0.025em; line-height: 1.15; margin: 6px 0 8px;
  color: var(--nd-texto-primario); padding: 0;
}
.nd-cab__proposito {
  font-size: 16px; line-height: 1.55; color: var(--nd-texto-secundario);
  max-width: 880px; margin: 0 0 14px;
}
.nd-cab__proposito strong { color: var(--nd-texto-primario); font-weight: 600; }
.nd-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.nd-chip {
  display: inline-flex; align-items: center; gap: 6px; padding: 4px 11px;
  border-radius: 999px; background: var(--nd-superficie);
  border: 1px solid var(--nd-borda); font-size: var(--nd-tam-rodape);
  color: var(--nd-texto-secundario); line-height: 1.6;
}
.nd-chip strong { color: var(--nd-texto-primario); font-weight: 600; }
.nd-chip__ponto { width: 8px; height: 8px; border-radius: 50%; background: var(--nd-marca); }
.nd-status {
  display: flex; flex-wrap: wrap; align-items: center; gap: 6px 18px;
  font-size: 12.5px; color: var(--nd-texto-secundario); padding: 2px 2px 0;
}
.nd-status strong { color: var(--nd-texto-primario); font-weight: 600; }

/* Controles segmentados quebram linha em vez de serem cortados (celular). */
[data-testid="stButtonGroup"] > div { flex-wrap: wrap; }

/* Barra de filtros (uma linha acima de tudo) */
.st-key-filtros_barra {
  background: var(--nd-superficie); border: 1px solid var(--nd-borda);
  border-radius: var(--nd-raio-card); padding: 14px 18px;
  box-shadow: 0 1px 2px var(--nd-sombra);
}

/* Grupos (DataDog: todo widget dentro de um grupo) */
[class*="st-key-grupo_"] {
  background: var(--nd-superficie);
  border: 1px solid var(--nd-borda) !important;
  border-radius: var(--nd-raio-card) !important;
  box-shadow: 0 1px 2px var(--nd-sombra), 0 10px 30px var(--nd-sombra);
  padding: 20px var(--nd-padding-grupo) 22px !important;
}
.nd-grupo__titulo {
  font-family: var(--nd-fonte-ui); font-size: var(--nd-tam-titulo); font-weight: 650;
  letter-spacing: -0.01em; color: var(--nd-texto-primario); margin: 0; padding: 0;
  line-height: 1.3;
}
.nd-grupo__sub {
  font-size: 13.5px; color: var(--nd-texto-secundario); margin: 3px 0 0; line-height: 1.45;
}

/* KPIs */
.nd-kpis { display: grid; grid-template-columns: var(--nd-cols, repeat(4, minmax(0, 1fr))); gap: var(--nd-gap); }
@media (max-width: 1100px) { .nd-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 560px) { .nd-kpis { grid-template-columns: minmax(0, 1fr); } }
.nd-kpi {
  display: flex; flex-direction: column; gap: 4px; min-width: 0;
  padding: 16px 18px 14px; border-radius: 12px;
  background: var(--nd-pagina); border: 1px solid var(--nd-borda);
}
.nd-kpi--heroi { background: var(--nd-wash-marca); }
.nd-kpi--inativo .nd-kpi__valor { color: var(--nd-texto-secundario); }
.nd-kpi__rotulo { font-size: 13px; font-weight: 600; color: var(--nd-texto-secundario); }
.nd-kpi__valor {
  font-size: var(--nd-tam-metrica); font-weight: 700; letter-spacing: -0.025em;
  line-height: 1.1; color: var(--nd-texto-primario); white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis;
}
.nd-kpi--heroi .nd-kpi__valor { font-size: var(--nd-tam-heroi); }
.nd-kpi__detalhe { font-size: 12.5px; color: var(--nd-texto-secundario); font-variant-numeric: tabular-nums; }
.nd-kpi__delta { font-size: 13px; font-weight: 600; margin-top: 6px; }
.nd-kpi__comparacao { font-weight: 500; color: var(--nd-texto-secundario); }
.nd-delta--alta { color: var(--nd-delta-alta); }
.nd-delta--baixa { color: var(--nd-delta-baixa); }
.nd-delta--neutra { color: var(--nd-texto-secundario); }
.nd-kpi__nota { font-size: var(--nd-tam-rodape); color: var(--nd-texto-secundario); line-height: 1.45; margin-top: 4px; }
.nd-spark { display: block; width: 100%; margin-top: auto; padding-top: 10px; }
.nd-spark__area { position: relative; height: 36px; }
.nd-spark__area img { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.nd-spark__ponto {
  position: absolute; width: 8px; height: 8px; border-radius: 50%; transform: translate(-50%, -50%);
  background: var(--nd-marca); box-shadow: 0 0 0 2px var(--nd-superficie);
}

/* Notas e estados */
.nd-nota {
  display: flex; gap: 10px; align-items: flex-start; padding: 12px 14px;
  border-radius: 10px; background: var(--nd-superficie-sutil);
  color: var(--nd-texto-secundario); font-size: 13.5px; line-height: 1.5;
}
.nd-nota strong { color: var(--nd-texto-primario); }
.nd-nota__icone { flex: none; color: var(--nd-acao); font-weight: 700; }
.nd-vazio {
  padding: 36px 20px; text-align: center; color: var(--nd-texto-secundario);
  border: 1px dashed var(--nd-eixo); border-radius: 12px; font-size: 14px;
}
.nd-legenda { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: var(--nd-tam-rodape); color: var(--nd-texto-secundario); }
.nd-legenda span { display: inline-flex; align-items: center; gap: 6px; }
.nd-legenda i { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

/* Área corporativa */
[class*="st-key-cartao_painel_"] {
  background: var(--nd-superficie); border: 1px solid var(--nd-borda) !important;
  border-radius: 16px !important; padding: 24px !important;
  box-shadow: 0 1px 2px var(--nd-sombra), 0 10px 30px var(--nd-sombra);
}
.nd-painel__icone {
  width: 44px; height: 44px; border-radius: 12px; display: grid; place-items: center;
  background: var(--nd-wash-marca); color: var(--nd-acao); margin-bottom: 14px;
}
.nd-painel__titulo { font-size: 20px; font-weight: 700; letter-spacing: -0.015em; margin: 0 0 6px; padding: 0; color: var(--nd-texto-primario); }
.nd-painel__texto { font-size: 14.5px; line-height: 1.55; color: var(--nd-texto-secundario); margin: 0 0 14px; }

/* Login */
.st-key-login_cartao {
  background: var(--nd-superficie); border: 1px solid var(--nd-borda) !important;
  border-radius: 20px !important; padding: 32px 32px 24px !important;
  box-shadow: 0 1px 2px var(--nd-sombra), 0 24px 60px var(--nd-sombra);
}
.nd-login { text-align: center; }
.nd-login img { width: 64px; height: 64px; }
.nd-login__titulo { font-size: 26px; font-weight: 700; letter-spacing: -0.02em; margin: 12px 0 6px; padding: 0; color: var(--nd-texto-primario); }
.nd-login__texto { font-size: 14.5px; color: var(--nd-texto-secundario); margin: 0 0 4px; line-height: 1.5; }
"""


def css_painel() -> str:
    """CSS dos painéis, do login e da área corporativa (tema claro)."""
    return _bloco(_CSS_PAINEL)


# ---------------------------------------------------------------------------
# Homepage (tema escuro da marca)
# ---------------------------------------------------------------------------

_CSS_HOME = """
/* Overrides do app, só na homepage */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: var(--nd-home-fundo) !important; }
[data-testid="stHeader"] {
  background: var(--nd-home-cabecalho) !important;
  border-bottom: 1px solid var(--nd-home-borda) !important;
}
[data-testid="stHeader"] [data-testid="stTopNavLink"],
[data-testid="stHeader"] [data-testid="stTopNavLink"] * { color: var(--nd-home-texto-secundario) !important; }
[data-testid="stHeader"] [data-testid="stTopNavLink"]:hover,
[data-testid="stHeader"] [data-testid="stTopNavLink"]:hover * { color: var(--nd-home-texto) !important; }
[data-testid="stHeader"] [data-testid="stTopNavLink"][aria-current="page"] { background: var(--nd-home-vidro) !important; }
[data-testid="stHeader"] [data-testid="stTopNavLink"][aria-current="page"] * { color: var(--nd-home-texto) !important; }
[data-testid="stToolbar"] button, [data-testid="stToolbar"] svg, [data-testid="stMainMenu"] svg { color: var(--nd-home-texto-secundario) !important; }
[data-testid="stExpandSidebarButton"], [data-testid="stExpandSidebarButton"] * { color: var(--nd-home-texto) !important; }
[data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: none !important; }
html, [data-testid="stMain"], [data-testid="stAppViewContainer"] { scroll-behavior: smooth; }

.nd-home {
  font-family: var(--nd-fonte-ui); color: var(--nd-home-texto);
  background: var(--nd-home-fundo); overflow: hidden; font-size: 16px; line-height: 1.5;
}
.nd-home *, .nd-home *::before, .nd-home *::after { box-sizing: border-box; }
.nd-home a { color: inherit; text-decoration: none; }
.nd-home a:focus-visible { outline: 2px solid var(--nd-home-destaque); outline-offset: 3px; border-radius: 10px; }
.nd-home h1, .nd-home h2, .nd-home h3, .nd-home p, .nd-home figure, .nd-home blockquote { margin: 0; padding: 0; }
.nd-home img { max-width: 100%; }
.nd-wrap { width: min(1240px, calc(100% - 48px)); margin: 0 auto; }
.nd-home section { scroll-margin-top: 64px; }

.nd-eyebrow {
  display: inline-flex; align-items: center; gap: 10px; font-size: 12.5px; font-weight: 600;
  letter-spacing: .16em; text-transform: uppercase; color: var(--nd-home-destaque-suave);
}
.nd-eyebrow::before { content: ""; width: 28px; height: 1px; background: currentColor; opacity: .7; }
.nd-h2 {
  font-family: var(--nd-fonte-display); font-weight: 600; font-size: clamp(30px, 4vw, 48px);
  line-height: 1.08; letter-spacing: -0.03em; color: var(--nd-home-texto); margin-top: 16px;
}
.nd-lead { font-size: clamp(16px, 1.35vw, 18px); line-height: 1.7; color: var(--nd-home-texto-secundario); max-width: 620px; }
.nd-gradiente {
  background: linear-gradient(100deg, var(--nd-home-destaque) 0%, var(--nd-home-destaque-suave) 45%, var(--nd-home-texto-claro) 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent; font-style: normal;
}

/* Botões */
.nd-acoes { display: flex; flex-wrap: wrap; gap: 12px; }
.nd-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 10px; height: 50px;
  padding: 0 24px; border-radius: 999px; font-weight: 600; font-size: 15px; white-space: nowrap;
  transition: transform .25s ease, background-color .25s ease, border-color .25s ease, box-shadow .25s ease;
}
.nd-btn .nd-ico { width: 18px; height: 18px; }
.nd-btn--primario { background: var(--nd-home-botao-fundo); color: var(--nd-home-botao-texto) !important; box-shadow: 0 10px 30px -10px var(--nd-home-brilho); }
.nd-btn--primario:hover { transform: translateY(-2px); box-shadow: 0 16px 40px -12px var(--nd-home-brilho); }
.nd-btn--fantasma { border: 1px solid var(--nd-home-borda-forte); background: var(--nd-home-vidro); color: var(--nd-home-texto) !important; }
.nd-btn--fantasma:hover { border-color: var(--nd-home-texto-terciario); transform: translateY(-2px); }

/* Sub-navegação */
.nd-subnav { display: flex; justify-content: center; padding-top: 84px; position: relative; z-index: 2; }
.nd-subnav__trilho {
  display: inline-flex; gap: 4px; padding: 5px; border-radius: 999px;
  background: var(--nd-home-vidro); border: 1px solid var(--nd-home-borda);
}
.nd-subnav a {
  padding: 8px 16px; border-radius: 999px; font-size: 13.5px; font-weight: 500;
  color: var(--nd-home-texto-secundario) !important; transition: background-color .2s, color .2s;
}
.nd-subnav a:hover { background: var(--nd-home-vidro); color: var(--nd-home-texto) !important; }
@media (max-width: 640px) { .nd-subnav { display: none; } }

/* Hero */
.nd-hero { position: relative; padding: 56px 0 88px; isolation: isolate; }
.nd-hero::before {
  content: ""; position: absolute; inset: -260px -10% auto -10%; height: 1100px; z-index: -2;
  background:
    radial-gradient(42% 38% at 72% 42%, var(--nd-home-destaque-wash), transparent 70%),
    radial-gradient(30% 30% at 12% 18%, var(--nd-home-destaque-wash), transparent 70%);
}
.nd-hero::after {
  content: ""; position: absolute; inset: -200px 0 0 0; z-index: -1;
  background-image:
    linear-gradient(var(--nd-home-grade) 1px, transparent 1px),
    linear-gradient(90deg, var(--nd-home-grade) 1px, transparent 1px);
  background-size: 72px 72px;
  -webkit-mask-image: radial-gradient(ellipse 70% 60% at 50% 20%, black 30%, transparent 75%);
  mask-image: radial-gradient(ellipse 70% 60% at 50% 20%, black 30%, transparent 75%);
}
.nd-hero__grade { display: grid; grid-template-columns: minmax(0, 1.02fr) minmax(0, 1fr); gap: 64px; align-items: center; padding-top: 48px; }
@media (max-width: 980px) { .nd-hero__grade { grid-template-columns: minmax(0, 1fr); gap: 48px; } }
.nd-hero__titulo {
  font-family: var(--nd-fonte-display); font-weight: 600; font-size: clamp(42px, 5.4vw, 76px);
  line-height: 1.02; letter-spacing: -0.04em; margin: 22px 0 24px !important; color: var(--nd-home-texto);
}
.nd-hero .nd-lead { margin-bottom: 36px; }
.nd-numeros {
  display: grid; grid-template-columns: repeat(3, minmax(0, max-content)); gap: 20px clamp(24px, 3vw, 44px);
  margin-top: 52px; padding-top: 28px;
  border-top: 1px solid var(--nd-home-borda);
}
.nd-numero__valor {
  display: block; font-family: var(--nd-fonte-display); font-weight: 600;
  font-size: clamp(26px, 2.5vw, 36px); letter-spacing: -0.03em; line-height: 1.1; white-space: nowrap;
}
.nd-numero__rotulo { display: block; font-size: 13px; color: var(--nd-home-texto-terciario); margin-top: 6px; max-width: 20ch; }
@media (max-width: 420px) { .nd-numeros { grid-template-columns: repeat(2, minmax(0, max-content)); } }
.nd-hero__visual {
  position: relative; border-radius: 28px; overflow: hidden; aspect-ratio: 10 / 7;
  border: 1px solid var(--nd-home-borda); background: var(--nd-home-superficie);
  box-shadow: 0 50px 120px -50px var(--nd-home-brilho);
}
.nd-hero__visual img { display: block; width: 100%; height: 100%; object-fit: cover; }
.nd-hero__visual::after {
  content: ""; position: absolute; inset: 0;
  background: linear-gradient(180deg, transparent 50%, var(--nd-home-veu) 100%);
}
.nd-hero__legenda {
  position: absolute; left: 22px; right: 22px; bottom: 20px; z-index: 1;
  display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; flex-wrap: wrap;
}
.nd-hero__legenda strong { display: block; font-family: var(--nd-fonte-display); font-size: 24px; font-weight: 600; letter-spacing: -0.02em; }
.nd-hero__legenda span { font-size: 13.5px; color: var(--nd-home-texto-secundario); }
@media (max-width: 560px) {
  .nd-hero__legenda .nd-pilula { display: none; }
  .nd-hero__legenda strong { font-size: 19px; }
}
.nd-pilula {
  display: inline-flex; align-items: center; gap: 8px; padding: 7px 13px; border-radius: 999px;
  background: var(--nd-home-cabecalho); border: 1px solid var(--nd-home-borda);
  backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  font-size: 12.5px; font-weight: 600; color: var(--nd-home-texto); white-space: nowrap;
}
.nd-pilula i { width: 7px; height: 7px; border-radius: 50%; background: var(--nd-home-destaque); }

/* Seções */
.nd-secao { position: relative; padding: 104px 0; }
.nd-secao--faixa { background: var(--nd-home-superficie); border-top: 1px solid var(--nd-home-borda); border-bottom: 1px solid var(--nd-home-borda); }
.nd-secao__cab { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 32px 64px; align-items: end; margin-bottom: 52px; }
@media (max-width: 900px) { .nd-secao__cab { grid-template-columns: minmax(0, 1fr); } .nd-secao { padding: 80px 0; } }

/* Tecnologia */
.nd-pilares { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px; }
@media (max-width: 900px) { .nd-pilares { grid-template-columns: minmax(0, 1fr); } }
.nd-pilar {
  position: relative; overflow: hidden; padding: 30px 28px 32px; border-radius: 22px;
  background: linear-gradient(180deg, var(--nd-home-superficie-elevada), var(--nd-home-superficie));
  border: 1px solid var(--nd-home-borda); transition: transform .35s ease, border-color .35s ease;
}
.nd-pilar:hover { transform: translateY(-4px); border-color: var(--nd-home-borda-forte); }
.nd-pilar::after {
  content: ""; position: absolute; width: 220px; height: 220px; right: -90px; top: -90px; border-radius: 50%;
  background: radial-gradient(circle, var(--nd-home-destaque-wash), transparent 70%);
}
.nd-pilar__icone {
  width: 52px; height: 52px; border-radius: 16px; display: grid; place-items: center; margin-bottom: 26px;
  background: var(--nd-home-destaque-wash); color: var(--nd-home-destaque-suave); border: 1px solid var(--nd-home-borda);
}
.nd-pilar__icone .nd-ico { width: 26px; height: 26px; }
.nd-pilar__num { position: absolute; top: 26px; right: 28px; font-family: var(--nd-fonte-display); font-size: 13px; color: var(--nd-home-texto-terciario); letter-spacing: .1em; }
.nd-pilar h3 { font-family: var(--nd-fonte-display); font-size: 21px; font-weight: 600; letter-spacing: -0.015em; line-height: 1.25; margin-bottom: 12px; }
.nd-pilar p { font-size: 15px; line-height: 1.65; color: var(--nd-home-texto-secundario); }

/* Modelos */
.nd-modelos { display: grid; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); gap: 20px; }
.nd-modelo {
  display: flex; flex-direction: column; overflow: hidden; border-radius: 22px;
  background: var(--nd-home-superficie); border: 1px solid var(--nd-home-borda);
  transition: transform .4s cubic-bezier(.2,.7,.2,1), border-color .4s ease, box-shadow .4s ease;
}
.nd-modelo:hover { transform: translateY(-6px); border-color: var(--nd-home-borda-forte); box-shadow: 0 36px 70px -36px var(--nd-home-brilho); }
.nd-modelo__foto { position: relative; aspect-ratio: 16 / 9; overflow: hidden; background: var(--nd-home-superficie-elevada); }
.nd-modelo__foto img { display: block; width: 100%; height: 100%; object-fit: cover; transition: transform .7s cubic-bezier(.2,.7,.2,1); }
.nd-modelo:hover .nd-modelo__foto img { transform: scale(1.05); }
.nd-modelo__foto .nd-pilula { position: absolute; top: 12px; left: 12px; }
.nd-modelo__corpo { display: flex; flex-direction: column; gap: 10px; flex: 1; padding: 20px 20px 18px; }
.nd-modelo__nome { font-family: var(--nd-fonte-display); font-size: 21px; font-weight: 600; letter-spacing: -0.02em; }
.nd-modelo__desc { flex: 1; font-size: 14px; line-height: 1.6; color: var(--nd-home-texto-secundario); }
.nd-modelo__rodape {
  display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px 16px;
  margin-top: 8px; padding-top: 16px; border-top: 1px solid var(--nd-home-borda);
}
.nd-modelo__preco small {
  display: block; font-size: 11px; font-weight: 600; letter-spacing: .1em; text-transform: uppercase;
  color: var(--nd-home-texto-terciario); margin-bottom: 2px;
}
.nd-modelo__preco { white-space: nowrap; }
.nd-modelo__preco strong { font-size: 19px; font-weight: 700; letter-spacing: -0.01em; }
.nd-modelo__cta {
  display: inline-flex; align-items: center; gap: 6px; font-size: 13.5px; font-weight: 600; white-space: nowrap;
  color: var(--nd-home-destaque-suave) !important; transition: color .2s ease, gap .2s ease;
}
.nd-modelo__cta:hover { color: var(--nd-home-texto) !important; gap: 10px; }
.nd-modelo__cta .nd-ico { width: 16px; height: 16px; transition: transform .2s ease; }

/* Próximos lançamentos (continuação da vitrine: sem padding no topo) */
.nd-secao--sequencia { padding-top: 0 !important; }
.nd-lancamentos { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 20px; }
@media (max-width: 980px) { .nd-lancamentos { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; } }
.nd-lanc {
  overflow: hidden; border-radius: 20px; background: var(--nd-home-superficie); border: 1px solid var(--nd-home-borda);
  transition: transform .4s cubic-bezier(.2,.7,.2,1), border-color .4s ease, box-shadow .4s ease;
}
.nd-lanc:hover { transform: translateY(-6px); border-color: var(--nd-home-borda-forte); box-shadow: 0 36px 70px -36px var(--nd-home-brilho); }
.nd-lanc__foto { position: relative; aspect-ratio: 16 / 9; overflow: hidden; background: var(--nd-home-superficie-elevada); }
.nd-lanc__foto img { display: block; width: 100%; height: 100%; object-fit: cover; transition: transform .7s cubic-bezier(.2,.7,.2,1); }
.nd-lanc:hover .nd-lanc__foto img { transform: scale(1.05); }
.nd-lanc__foto .nd-pilula { position: absolute; top: 12px; left: 12px; }
/* O espaçamento fica no div: o Streamlit sobrescreve padding/line-height de h3. */
.nd-lanc__corpo { padding: 16px 18px 18px; }
.nd-lanc__nome { font-family: var(--nd-fonte-display); font-size: 18px; font-weight: 600; letter-spacing: -0.015em; line-height: 1.3; }
@media (max-width: 560px) {
  .nd-lanc { border-radius: 16px; }
  .nd-lanc__foto .nd-pilula { top: 8px; left: 8px; padding: 5px 10px; font-size: 11.5px; }
  .nd-lanc__corpo { padding: 12px 12px 14px; }
  .nd-lanc__nome { font-size: 15px; }
}

/* Presença global */
.nd-presenca { display: grid; grid-template-columns: minmax(0, .82fr) minmax(0, 1.18fr); gap: 64px; align-items: center; }
@media (max-width: 980px) { .nd-presenca { grid-template-columns: minmax(0, 1fr); gap: 40px; } }
.nd-presenca__numero {
  display: block; font-family: var(--nd-fonte-display); font-weight: 600; line-height: .95;
  font-size: clamp(80px, 10vw, 140px); letter-spacing: -0.05em; margin: 28px 0 6px;
}
.nd-presenca__numero-rotulo { font-size: 15px; color: var(--nd-home-texto-terciario); }
.nd-presenca__mapa {
  position: relative; padding: 28px; border-radius: 26px; border: 1px solid var(--nd-home-borda);
  background: radial-gradient(60% 70% at 40% 40%, var(--nd-home-destaque-wash), transparent 75%), var(--nd-home-superficie);
}
.nd-presenca__mapa img { display: block; width: 100%; height: auto; }
.nd-mapa-legenda { display: flex; flex-wrap: wrap; gap: 8px 20px; margin-top: 18px; font-size: 12.5px; color: var(--nd-home-texto-secundario); }
.nd-mapa-legenda span { display: inline-flex; align-items: center; gap: 8px; }
.nd-mapa-legenda i { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }

/* Manifesto */
.nd-manifesto { padding: 120px 0; text-align: center; position: relative; }
.nd-manifesto img { width: 64px; height: 64px; margin: 0 auto 32px; display: block; opacity: .95; }
.nd-manifesto blockquote {
  font-family: var(--nd-fonte-display); font-weight: 500; font-size: clamp(26px, 3.3vw, 44px);
  line-height: 1.25; letter-spacing: -0.025em; max-width: 1000px; margin: 0 auto;
}
.nd-manifesto cite {
  display: block; margin-top: 30px; font-style: normal; font-size: 13px; font-weight: 600;
  letter-spacing: .16em; text-transform: uppercase; color: var(--nd-home-texto-terciario);
}

/* Contato */
.nd-contatos { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
@media (max-width: 900px) { .nd-contatos { grid-template-columns: minmax(0, 1fr); } }
.nd-contato {
  display: flex; gap: 16px; align-items: flex-start; padding: 24px; border-radius: 20px;
  background: var(--nd-home-superficie); border: 1px solid var(--nd-home-borda);
  transition: border-color .25s ease, transform .25s ease;
}
a.nd-contato:hover { border-color: var(--nd-home-borda-forte); transform: translateY(-2px); }
.nd-contato__icone {
  flex: none; width: 44px; height: 44px; border-radius: 14px; display: grid; place-items: center;
  background: var(--nd-home-destaque-wash); color: var(--nd-home-destaque-suave);
}
.nd-contato__icone .nd-ico { width: 22px; height: 22px; }
.nd-contato small { display: block; font-size: 11.5px; font-weight: 600; letter-spacing: .12em; text-transform: uppercase; color: var(--nd-home-texto-terciario); }
.nd-contato strong { display: block; margin-top: 6px; font-size: 15.5px; font-weight: 600; line-height: 1.45; overflow-wrap: anywhere; }
.nd-carreiras {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 24px;
  margin-top: 20px; padding: 34px 38px; border-radius: 26px; border: 1px solid var(--nd-home-borda);
  background: radial-gradient(70% 140% at 100% 0%, var(--nd-home-destaque-wash), transparent 60%),
              linear-gradient(120deg, var(--nd-home-superficie-destaque), var(--nd-home-superficie-elevada));
}
.nd-carreiras h3 { font-family: var(--nd-fonte-display); font-size: clamp(22px, 2.4vw, 30px); font-weight: 600; letter-spacing: -0.02em; margin-bottom: 6px; }
.nd-carreiras p { color: var(--nd-home-texto-secundario); font-size: 15px; }

/* Rodapé */
.nd-rodape { border-top: 1px solid var(--nd-home-borda); padding: 36px 0 44px; }
.nd-rodape__linha { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 20px 32px; }
.nd-rodape img { height: 34px; width: auto; display: block; }
.nd-rodape nav { display: flex; flex-wrap: wrap; gap: 6px 24px; font-size: 13.5px; }
.nd-rodape nav a { color: var(--nd-home-texto-secundario) !important; }
.nd-rodape nav a:hover { color: var(--nd-home-texto) !important; }
.nd-rodape p { font-size: 13px; color: var(--nd-home-texto-terciario); }

/* Movimento */
@keyframes nd-sobe { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
.nd-anim { animation: nd-sobe .9s cubic-bezier(.2,.7,.2,1) both; }
.nd-anim--1 { animation-delay: .08s; } .nd-anim--2 { animation-delay: .16s; }
.nd-anim--3 { animation-delay: .24s; } .nd-anim--4 { animation-delay: .32s; }
@media (prefers-reduced-motion: reduce) {
  .nd-home *, .nd-home *::before, .nd-home *::after { animation: none !important; transition: none !important; }
  html, [data-testid="stMain"], [data-testid="stAppViewContainer"] { scroll-behavior: auto; }
}
"""


def css_home() -> str:
    """CSS da homepage (tema escuro da marca) e overrides do app nesta página."""
    return _bloco(_CSS_HOME)
