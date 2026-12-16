"""NovaDrive Motors — entry point (home pública + área corporativa com login).

Estrutura de navegação (st.navigation):
- Home pública (spec 05): institucional NovaDrive + vitrine de modelos.
- Área corporativa: login mockado (spec 04) e dashboards por role.
"""

from __future__ import annotations

import streamlit as st

from src.auth import autenticar, sair, sessao_atual
from src.formatacao import formatar_moeda
from src.ui.componentes import css_base
from src.ui.tokens import CORES_SEMANTICAS as C

st.set_page_config(
    page_title="NovaDrive Motors",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS do design system — injetado uma vez no entry point. Como st.markdown não
# persiste entre páginas do st.navigation, cada página de pages/ injeta o seu
# (padrão "uma injeção por página"); este cobre home/login/corporativo, que
# vivem neste arquivo.
st.markdown(css_base(), unsafe_allow_html=True)

_COR_TEXTO_SECUNDARIO = C.texto_secundario
_COR_BORDA = C.borda

# ---------------------------------------------------------------------------
# Home pública (spec 05 — specs/05-homepage/conteudo.txt)
# ---------------------------------------------------------------------------

_MODELOS = [
    {
        "nome": "AgileXplorer",
        "categoria": "SUV Compacta",
        "preco": 250_000,
        "descricao": "Combina design moderno, eficiência no consumo e condução "
                     "dinâmica — ideal para a vida urbana e escapadas de fim de semana.",
    },
    {
        "nome": "VoyageRoamer",
        "categoria": "SUV Média",
        "preco": 350_000,
        "descricao": "Equilíbrio perfeito entre conforto e versatilidade, com "
                     "tecnologia avançada — perfeita para famílias aventureiras.",
    },
    {
        "nome": "EcoPrestige",
        "categoria": "SUV Premium Híbrida",
        "preco": 500_000,
        "descricao": "Define novos padrões em luxo e sustentabilidade. Interior "
                     "requintado, desempenho excepcional e condução silenciosa.",
    },
    {
        "nome": "WorkMaster",
        "categoria": "Camionete Média",
        "preco": 280_000,
        "descricao": "Para quem valoriza confiabilidade e força. Grande capacidade "
                     "de carga e motor robusto para qualquer desafio.",
    },
    {
        "nome": "DoubleDuty",
        "categoria": "Camionete Cabine Dupla",
        "preco": 320_000,
        "descricao": "Funcionalidade e conforto em um só veículo: trabalho "
                     "versátil na semana, conforto para a família no fim de semana.",
    },
    {
        "nome": "SpeedFury",
        "categoria": "Superesportivo",
        "preco": 800_000,
        "descricao": "Desempenho excepcional e design arrojado. Aceleração "
                     "impressionante e manuseio preciso para entusiastas da velocidade.",
    },
    {
        "nome": "TrailConqueror",
        "categoria": "Off-road",
        "preco": 400_000,
        "descricao": "Projetado para aventureiros: durabilidade e capacidade "
                     "para qualquer terreno, trilha ou caminho desafiador.",
    },
    {
        "nome": "ElegantCruise",
        "categoria": "Sedã",
        "preco": 300_000,
        "descricao": "Elegância, conforto e desempenho. Design sofisticado e "
                     "recursos tecnológicos de ponta para viagens tranquilas.",
    },
]


def _home() -> None:
    """Home pública (spec 05) — institucional + vitrine de modelos."""
    st.markdown(
        f"""
        <div class="nd-root" style="text-align:center;padding:48px 24px 24px;">
          <div style="font-size:56px">🚗</div>
          <h1 style="margin:8px 0;font-size:36px;letter-spacing:-0.5px;">
            NovaDrive Motors
          </h1>
          <p style="max-width:720px;margin:0 auto;color:{_COR_TEXTO_SECUNDARIO};font-size:16px;line-height:1.6;">
            Orgulhosamente brasileira, a NovaDrive Motors está na vanguarda da
            inovação automotiva, exportando veículos para mais de 50 países.
            Cada modelo é equipado com tecnologias autônomas e semi-autônomas
            exclusivas — nossos sistemas de segurança superaram todos os
            benchmarks de performance.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _render_modelos()
    _render_diferenciais()
    _render_contato()
    _render_footer()


def _render_modelos() -> None:
    st.markdown(
        f"""
        <div class="nd-root" style="margin:48px 0 16px;">
          <h2>Nossos modelos</h2>
          <p style="color:{_COR_TEXTO_SECUNDARIO};">Tecnologia e design que inspiram.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for linha in range(0, len(_MODELOS), 3):
        cols = st.columns(3)
        for col, modelo in zip(cols, _MODELOS[linha:linha + 3]):
            with col:
                st.markdown(
                    f"""
                    <div class="nd-root nd-card" style="height:100%;display:flex;flex-direction:column;">
                      <h3 style="margin:0 0 2px;">{modelo["nome"]}</h3>
                      <div class="nd-label" style="margin-bottom:12px;">{modelo["categoria"]}</div>
                      <p style="color:{_COR_TEXTO_SECUNDARIO};flex:1;margin:0;">{modelo["descricao"]}</p>
                      <div style="margin-top:16px;display:flex;justify-content:space-between;align-items:baseline;">
                        <span class="nd-hero" style="font-size:22px;">{formatar_moeda(modelo["preco"])}</span>
                        <span class="nd-label" style="letter-spacing:0;">Solicite uma proposta</span>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def _render_diferenciais() -> None:
    st.markdown(
        f"""
        <div class="nd-root" style="margin:56px 0 16px;">
          <h2>Por que NovaDrive</h2>
          <p style="color:{_COR_TEXTO_SECUNDARIO};max-width:720px;">
            Estamos constantemente superando os limites da inovação automotiva.
            Nosso sistema avançado de Auto Diagnóstico e Manutenção Preditiva,
            integrado com inteligência artificial, redefine o conceito de
            manutenção veicular. Não somos apenas uma fabricante de automóveis:
            somos pioneiros em um futuro onde tecnologia e design se encontram
            para criar veículos que não apenas se movem, mas também inspiram.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_contato() -> None:
    st.markdown(
        f"""
        <div class="nd-root" style="margin:56px 0 16px;">
          <h2>Entre em contato</h2>
          <p style="color:{_COR_TEXTO_SECUNDARIO};margin:0;">
            Rua Santos da Silva, 123 — Cidade Intermediária, SP
          </p>
          <p style="color:{_COR_TEXTO_SECUNDARIO};margin-bottom:0;">
            contato@novadrivemotors.com · (11) 1234-5678
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_footer() -> None:
    st.markdown(
        f"""
        <div class="nd-root" style="border-top:1px solid {_COR_BORDA};margin-top:64px;padding:24px 0 40px;">
          <p style="color:{_COR_TEXTO_SECUNDARIO};font-size:12px;margin:0;text-align:center;">
            © 2024 NovaDrive Motors. Todos os direitos reservados.
            Trabalhe Conosco · Entre em Contato
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Login / Área corporativa
# ---------------------------------------------------------------------------


def _login() -> None:
    """Tela de login mockado (app local, dados mocados)."""
    st.markdown(
        f"""
        <div class="nd-root" style="text-align:center;padding:32px 0;">
          <h2>Área corporativa</h2>
          <p style="color:{_COR_TEXTO_SECUNDARIO};">
            Acesso restrito à equipe NovaDrive (usuários de demonstração).
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("login", border=False):
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar", use_container_width=True, type="primary")
        if entrar:
            sessao = autenticar(usuario, senha)
            if sessao is None:
                st.error("Usuário ou senha inválidos.")
            else:
                st.rerun()


def _corporativo() -> None:
    """Landing da área corporativa (pós-login)."""
    sessao = sessao_atual()
    st.title(f"Bem-vindo(a), {sessao.nome}")
    st.caption(
        f"Você está na área corporativa com o perfil **{sessao.role}**. "
        "Use o menu lateral para navegar entre os painéis."
    )

    st.markdown("### Painéis disponíveis")
    cards = [
        ("📊", "Dashboard Executivo", "Visão consolidada de vendas para a liderança."),
        ("📈", "Análise Comercial", "Ranking de vendedores, modelos e descontos."),
    ]
    cols = st.columns(2)
    for col, (icone, titulo, descricao) in zip(cols, cards):
        with col:
            st.markdown(
                f"""
                <div class="nd-root nd-card" style="height:100%;">
                  <div style="font-size:28px">{icone}</div>
                  <h3 style="margin:8px 0 4px;">{titulo}</h3>
                  <p style="color:{_COR_TEXTO_SECUNDARIO};margin:0;">{descricao}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    if st.button("Sair", type="secondary"):
        sair()
        st.rerun()


# ---------------------------------------------------------------------------
# Navegação (st.navigation) com gate de login
# ---------------------------------------------------------------------------

def _montar_navegacao() -> None:
    paginas = [st.Page(_home, title="Home", default=True, icon=":material/home:")]
    sessao = sessao_atual()
    if sessao is None:
        paginas.append(
            st.Page(
                _login,
                title="Área Corporativa",
                icon=":material/lock:",
                url_path="corporativo",
            )
        )
    else:
        paginas.append(
            st.Page(
                _corporativo,
                title="Área Corporativa",
                icon=":material/business:",
                url_path="corporativo",
            )
        )
        if sessao.role in ("executivo", "admin"):
            paginas.append(
                st.Page(
                    "pages/1_Dashboard_Executivo.py",
                    title="Dashboard Executivo",
                    icon=":material/insights:",
                )
            )
        if sessao.role in ("comercial", "admin"):
            paginas.append(
                st.Page(
                    "pages/2_Analise_Comercial.py",
                    title="Análise Comercial",
                    icon=":material/query_stats:",
                )
            )
    return st.navigation(paginas)


# Execução incondicional: o runtime do Streamlit executa o script de entrada
# como módulo fake `__main__` SEM definir __name__ == "__main__" (ver
# script_runner.py:798), portanto um guard `if __name__ == "__main__"` nunca
# dispararia e a navegação nunca seria montada (tela branca).
#
# st.navigation() apenas DECLARA as páginas — na API v2 de multipage apps o
# entry point é um roteador: é preciso chamar .run() na Page retornada para
# renderizar a página atual (navigation/page.py:540). Sem isso o app compila
# sem erro e o menu aparece, mas a área principal fica vazia (tela branca).
_montar_navegacao().run()
