"""Tokens do design system NovaDrive (spec 04-frontend-ui-ux).

Arquitetura em três camadas (primitivo -> semântico -> componente):
- PRIMITIVOS: valores brutos, sem significado (cores, espaçamentos, raios).
- SEMÂNTICOS: aliases com propósito (cores de texto, superfícies, séries).
- COMPONENTE: tokens específicos por componente (definidos em componentes.py,
  sempre referenciando os semânticos — nunca hex cru).

Fonte dos valores de cor: paleta validada do skill dataviz (CVD-safe,
contraste verificado contra as superfícies claro/escuro).
"""

from __future__ import annotations

from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Camada 1: Primitivos
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CoresPrimitivas:
    """Valores brutos. Referenciados apenas pelas camadas semânticas."""

    # Neutros (superfícies e tinta)
    branco: str = "#ffffff"
    cinza_0: str = "#f9f9f9"          # plano de página
    cinza_1: str = "#efefef"          # neutro divergente
    cinza_2: str = "#e7e7e7"          # gridline
    cinza_3: str = "#c2c2c2"          # baseline / eixo
    cinza_4: str = "#9c9c9c"          # tinta secundária (sobre escuro)
    cinza_5: str = "#666666"          # tinta secundária (sobre claro)
    cinza_6: str = "#191919"          # tinta primária / superfície escura
    preto: str = "#0b0b0b"            # plano escuro / tinta sobre amarelo

    # Hue primária da marca (azul) — rampa sequencial 100-700
    azul_100: str = "#cce3fd"
    azul_150: str = "#b6d5f8"
    azul_200: str = "#9dc8f7"
    azul_250: str = "#84b9f3"
    azul_300: str = "#6aabf1"
    azul_350: str = "#519ced"
    azul_400: str = "#338ced"
    azul_450: str = "#257de0"         # primária da marca
    azul_500: str = "#2370cd"
    azul_550: str = "#1b64be"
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

    # Deltas / variação
    delta_positivo: str = "#006c10"   # verde de texto de sucesso
    delta_negativo: str = "#dc3c3d"


# ---------------------------------------------------------------------------
# Camada 2: Semânticos
# ---------------------------------------------------------------------------

CORES = CoresPrimitivas()


@dataclass(frozen=True)
class CoresSemanticas:
    """Aliases com propósito. Referenciados pelos tokens de componente."""

    # Superfícies
    pagina: str = CORES.cinza_0
    superficie: str = CORES.branco
    marca: str = CORES.azul_450       # elementos de marca em destaque

    # Tinta (texto)
    texto_primario: str = CORES.cinza_6
    texto_secundario: str = CORES.cinza_5
    texto_sobre_marca: str = CORES.branco

    # Linhas e bordas
    grid: str = CORES.cinza_2
    eixo: str = CORES.cinza_3
    borda: str = "rgba(11,11,11,0.10)"

    # Séries categóricas — ordem fixa, nunca ciclar
    serie_1: str = CORES.azul_450
    serie_2: str = CORES.slot_2_laranja
    serie_3: str = CORES.slot_3_aqua
    serie_4: str = CORES.slot_4_amarelo
    serie_5: str = CORES.slot_5_magenta
    serie_6: str = CORES.slot_6_verde
    serie_7: str = CORES.slot_7_violeta
    serie_8: str = CORES.slot_8_vermelho

    # Divergente (polaridade) — azul <-> vermelho, neutro cinza no meio
    divergente_positivo: str = CORES.azul_400
    divergente_neutro: str = CORES.cinza_1
    divergente_negativo: str = CORES.slot_8_vermelho

    # Sequencial (magnitude) — rampa azul clara -> escura
    sequencial: tuple[str, ...] = (
        CORES.azul_100,
        CORES.azul_150,
        CORES.azul_200,
        CORES.azul_250,
        CORES.azul_300,
        CORES.azul_350,
        CORES.azul_400,
        CORES.azul_450,
        CORES.azul_500,
        CORES.azul_550,
        CORES.azul_600,
        CORES.azul_650,
        CORES.azul_700,
    )

    # Status (fixos; sempre acompanhados de ícone + label, nunca cor sozinha)
    bom: str = CORES.status_bom
    atencao: str = CORES.status_atencao
    serio: str = CORES.status_serio
    critico: str = CORES.status_critico

    # Delta / variação de KPI
    delta_alta: str = CORES.delta_positivo
    delta_baixa: str = CORES.delta_negativo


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
    nunca gerar hue novo (regra do skill dataviz). O módulo aqui apenas
    devolve o slot correspondente; `indice % 8` existe só para não estourar
    em chamadas acidentais durante desenvolvimento.
    """
    return ORDEM_SERIES[indice % len(ORDEM_SERIES)]


# ---------------------------------------------------------------------------
# Escalas de espaçamento, raios e tipografia (múltiplos de 4px)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Escala:
    espacamento: tuple[int, ...] = (0, 4, 8, 12, 16, 24, 32, 48, 64)
    raio: tuple[int, ...] = (0, 2, 4, 8, 16)

    fonte_ui: str = "system-ui, -apple-system, 'Segoe UI', sans-serif"
    tamanho_hero: int = 42          # número herói de KPI
    tamanho_metrica: int = 30       # valor de stat-tile
    tamanho_titulo: int = 20
    tamanho_corpo: int = 14
    tamanho_rodape: int = 12


ESCALA = Escala()
