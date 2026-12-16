"""Tokens do design system NovaDrive (spec 04-frontend-ui-ux).

Arquitetura em três camadas (primitivo -> semântico -> componente):
- PRIMITIVOS: valores brutos, sem significado (cores, espaçamentos, raios).
- SEMÂNTICOS: aliases com propósito (texto, superfícies, séries, status).
- COMPONENTE: medidas específicas de componentes (cards, controles, KPIs),
  sempre referenciando primitivos/semânticos — nunca valores soltos.

Fontes dos valores:
- Marca: fundo navy do logo oficial (#000d1b) e prata do emblema.
- Dados: paleta validada do skill dataviz (CVD-safe; contraste verificado
  contra a superfície branca dos gráficos). O azul da marca é o slot 1.

`.streamlit/config.toml` espelha estes valores (teste em test_ui_tokens.py).
"""

from __future__ import annotations

from dataclasses import dataclass, fields


# ---------------------------------------------------------------------------
# Camada 1: Primitivos
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CoresPrimitivas:
    """Valores brutos. Referenciados apenas pelas camadas semânticas."""

    branco: str = "#ffffff"

    # Ardósia — neutros frios do app claro (texto, superfícies, grade)
    ardosia_50: str = "#f5f7fa"       # plano de página
    ardosia_100: str = "#eef1f5"      # fundo de controles / cabeçalho de tabela
    ardosia_200: str = "#e3e7ee"      # gridline / borda de widget
    ardosia_300: str = "#c5ccd6"      # baseline / eixo
    ardosia_400: str = "#a3acba"      # de-ênfase ("Outros", contexto)
    ardosia_500: str = "#5b6474"      # tinta secundária (5,9:1 no branco)
    ardosia_700: str = "#2c3545"
    ardosia_900: str = "#141b2b"      # tinta primária

    # Navy da marca — fundo exato do logo oficial e degraus de superfície
    navy_950: str = "#000d1b"
    navy_900: str = "#06162b"
    navy_800: str = "#0b2140"
    navy_700: str = "#13305a"

    # Prata — emblema do logo (texto sobre o navy)
    prata_100: str = "#eef2f7"
    prata_300: str = "#c5cedb"        # ~12:1 sobre navy_950
    prata_500: str = "#8d9ab0"        # ~6,9:1 sobre navy_950

    # Hue primária (azul) — rampa sequencial 100-700 (validada)
    azul_100: str = "#cce3fd"
    azul_150: str = "#b6d5f8"
    azul_200: str = "#9dc8f7"
    azul_250: str = "#84b9f3"
    azul_300: str = "#6aabf1"
    azul_350: str = "#519ced"
    azul_400: str = "#338ced"         # slot 1 no escuro / acento da homepage
    azul_450: str = "#257de0"         # slot 1 no claro / azul da marca
    azul_500: str = "#2370cd"
    azul_550: str = "#1b64be"         # botões e links (5,8:1 com branco)
    azul_600: str = "#1757ac"
    azul_650: str = "#0f4a96"
    azul_700: str = "#0e3d7e"

    # Categóricas (slots na ordem fixa validada — nunca ciclar)
    slot_2_laranja: str = "#f47230"
    slot_3_aqua: str = "#00b894"
    slot_4_amarelo: str = "#f2a600"
    slot_5_magenta: str = "#ee7fac"
    slot_6_verde: str = "#008a17"
    slot_7_violeta: str = "#6a4ce2"
    slot_8_vermelho: str = "#ec4647"

    # Status (fixos — nunca reutilizados como série)
    status_bom: str = "#0aac23"
    status_atencao: str = "#fbb315"
    status_serio: str = "#f18a59"
    status_critico: str = "#dc3c3d"

    # Deltas / variação (tinta de texto)
    delta_positivo: str = "#006c10"
    delta_negativo: str = "#dc3c3d"

    # Translúcidos (bordas, washes, sombras, vidro)
    borda_clara: str = "rgba(20,27,43,0.10)"
    borda_escura: str = "rgba(255,255,255,0.09)"
    borda_escura_forte: str = "rgba(255,255,255,0.20)"
    grade_escura: str = "rgba(255,255,255,0.035)"
    vidro_escuro: str = "rgba(255,255,255,0.04)"
    wash_azul: str = "rgba(37,125,224,0.08)"
    wash_azul_escuro: str = "rgba(51,140,237,0.16)"
    brilho_azul: str = "rgba(37,125,224,0.45)"
    sombra_suave: str = "rgba(20,27,43,0.06)"
    branco_translucido: str = "rgba(255,255,255,0.88)"
    navy_translucido: str = "rgba(0,13,27,0.72)"
    navy_translucido_forte: str = "rgba(0,13,27,0.90)"


CORES = CoresPrimitivas()


def valores_primitivos() -> set[str]:
    """Todos os valores de cor primitivos (hex e rgba), em minúsculas."""
    return {
        str(getattr(CORES, f.name)).lower()
        for f in fields(CoresPrimitivas)
    }


# ---------------------------------------------------------------------------
# Camada 2: Semânticos
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CoresSemanticas:
    """Aliases com propósito. Referenciados pelos componentes."""

    # Superfícies (app claro)
    pagina: str = CORES.ardosia_50
    superficie: str = CORES.branco
    superficie_sutil: str = CORES.ardosia_100
    marca: str = CORES.azul_450
    marca_escura: str = CORES.navy_950
    acao: str = CORES.azul_550            # botões, links, seleção
    wash_marca: str = CORES.wash_azul

    # Tinta (texto)
    texto_primario: str = CORES.ardosia_900
    texto_secundario: str = CORES.ardosia_500
    texto_sobre_marca: str = CORES.branco

    # Linhas e bordas
    grid: str = CORES.ardosia_200
    eixo: str = CORES.ardosia_300
    borda: str = CORES.borda_clara
    sombra: str = CORES.sombra_suave
    cabecalho_fundo: str = CORES.branco_translucido

    # Séries categóricas — ordem fixa, nunca ciclar
    serie_1: str = CORES.azul_450
    serie_2: str = CORES.slot_2_laranja
    serie_3: str = CORES.slot_3_aqua
    serie_4: str = CORES.slot_4_amarelo
    serie_5: str = CORES.slot_5_magenta
    serie_6: str = CORES.slot_6_verde
    serie_7: str = CORES.slot_7_violeta
    serie_8: str = CORES.slot_8_vermelho
    outros: str = CORES.ardosia_400       # "Outros" e de-ênfase (contexto)

    # Divergente (polaridade) — azul <-> vermelho, neutro cinza no meio
    divergente_positivo: str = CORES.azul_450
    divergente_neutro: str = CORES.ardosia_100
    divergente_negativo: str = CORES.slot_8_vermelho

    # Sequencial (magnitude) — rampa azul clara -> escura
    sequencial: tuple[str, ...] = (
        CORES.azul_100, CORES.azul_150, CORES.azul_200, CORES.azul_250,
        CORES.azul_300, CORES.azul_350, CORES.azul_400, CORES.azul_450,
        CORES.azul_500, CORES.azul_550, CORES.azul_600, CORES.azul_650,
        CORES.azul_700,
    )

    # Status (fixos; sempre com ícone + rótulo, nunca cor sozinha)
    bom: str = CORES.status_bom
    atencao: str = CORES.status_atencao
    serio: str = CORES.status_serio
    critico: str = CORES.status_critico

    # Delta / variação de KPI
    delta_alta: str = CORES.delta_positivo
    delta_baixa: str = CORES.delta_negativo

    # Homepage (tema escuro da marca)
    home_fundo: str = CORES.navy_950
    home_superficie: str = CORES.navy_900
    home_superficie_elevada: str = CORES.navy_800
    home_superficie_destaque: str = CORES.navy_700
    home_borda: str = CORES.borda_escura
    home_borda_forte: str = CORES.borda_escura_forte
    home_grade: str = CORES.grade_escura
    home_vidro: str = CORES.vidro_escuro
    home_cabecalho: str = CORES.navy_translucido
    home_veu: str = CORES.navy_translucido_forte
    home_brilho: str = CORES.brilho_azul
    home_texto: str = CORES.branco
    home_texto_claro: str = CORES.prata_100
    home_texto_secundario: str = CORES.prata_300
    home_texto_terciario: str = CORES.prata_500
    home_destaque: str = CORES.azul_400
    home_destaque_suave: str = CORES.azul_300
    home_destaque_wash: str = CORES.wash_azul_escuro
    home_botao_fundo: str = CORES.branco
    home_botao_texto: str = CORES.navy_950
    home_mapa_demais: str = CORES.navy_700


CORES_SEMANTICAS = CoresSemanticas()

# Ordem fixa das séries categóricas (mecanismo de segurança CVD — não mexer).
ORDEM_SERIES = (
    CORES_SEMANTICAS.serie_1,
    CORES_SEMANTICAS.serie_2,
    CORES_SEMANTICAS.serie_3,
    CORES_SEMANTICAS.serie_4,
    CORES_SEMANTICAS.serie_5,
    CORES_SEMANTICAS.serie_6,
    CORES_SEMANTICAS.serie_7,
    CORES_SEMANTICAS.serie_8,
)


def cor_serie(indice: int) -> str:
    """Cor da i-ésima série (0-indexada), na ordem fixa validada.

    Acima de 8 séries, quem chama deve dobrar em 'Outros' ou facetar —
    nunca gerar hue novo (regra do skill dataviz). `indice % 8` existe só
    para não estourar em chamadas acidentais.
    """
    return ORDEM_SERIES[indice % len(ORDEM_SERIES)]


# ---------------------------------------------------------------------------
# Escalas (espaçamento, raio, tipografia) e Camada 3: Componente
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Escala:
    espacamento: tuple[int, ...] = (0, 4, 8, 12, 16, 20, 24, 32, 48, 64, 96)
    raio: tuple[int, ...] = (0, 4, 8, 14, 20, 999)

    fonte_ui: str = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    fonte_display: str = "Sora, Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"
    tamanho_hero: int = 48          # número herói (>= 48px, um por painel)
    tamanho_metrica: int = 30       # valor de stat tile
    tamanho_titulo: int = 18        # título de grupo
    tamanho_corpo: int = 14
    tamanho_rodape: int = 12


ESCALA = Escala()


@dataclass(frozen=True)
class TokensComponente:
    """Medidas de componente (px), derivadas da escala."""

    raio_card: int = ESCALA.raio[3]          # 14
    raio_controle: int = ESCALA.raio[2]      # 8
    raio_pill: int = ESCALA.raio[5]
    padding_grupo: int = ESCALA.espacamento[6]   # 24
    padding_tile: int = ESCALA.espacamento[5]    # 20
    gap_grade: int = ESCALA.espacamento[4]       # 16
    altura_sparkline: int = 36
    barra_espessura_max: int = 24            # dataviz: barras <= 24px
    barra_passo: int = 34                    # altura reservada por categoria
    linha_largura: int = 2
    marcador_tamanho: int = 8


COMPONENTE = TokensComponente()
