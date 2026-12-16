"""Conteúdo oficial da homepage (spec 05).

Transcrição de `docs/referencias/conteudo-oficial-homepage.txt` (site
novadrivemotors.com.br). Nada aqui é inventado: os textos factuais são os
oficiais (inteiros ou trechos), e os destaques numéricos são *derivados*
deste conteúdo (contagem de modelos, menor preço), nunca digitados à mão.
Teste: tests/test_home.py confere modelos, preços e trechos contra o arquivo.

Fotos: os 8 modelos e os próximos lançamentos usam as fotos enviadas pelo
responsável do projeto em 16/12/2026 (JPEG 832×468, originais sem
recompressão). A do SpeedFury (também no hero) é a versão web, 1664×936 WebP,
gerada do original 4K em `docs/referencias/fotos-originais/`.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Modelo:
    nome: str
    categoria: str
    descricao: str
    preco: int
    imagem: str  # arquivo em static/img/


MODELOS: tuple[Modelo, ...] = (
    Modelo(
        "AgileXplorer",
        "SUV Compacta",
        "Uma SUV compacta que combina design moderno, eficiência no consumo de "
        "combustível e uma experiência de condução dinâmica, ideal para a vida "
        "urbana e escapadas de fim de semana.",
        250_000,
        "modelo-agilexplorer.jpg",
    ),
    Modelo(
        "VoyageRoamer",
        "SUV Média",
        "Esta SUV média oferece um equilíbrio perfeito entre conforto e "
        "versatilidade. Equipada com tecnologia avançada, é perfeita para "
        "famílias que procuram aventura com estilo e segurança.",
        350_000,
        "modelo-voyageroamer.jpg",
    ),
    Modelo(
        "EcoPrestige",
        "SUV Premium Híbrida",
        "Uma SUV premium híbrida que define novos padrões em luxo e "
        "sustentabilidade. Com um interior requintado e desempenho excepcional, "
        "proporciona uma experiência de condução silenciosa e eficiente.",
        500_000,
        "modelo-ecoprestige.jpg",
    ),
    Modelo(
        "WorkMaster",
        "Camionete Média",
        "A camionete média para quem valoriza confiabilidade e força. Com grande "
        "capacidade de carga e um motor robusto, está pronta para enfrentar "
        "qualquer desafio, seja no trabalho ou lazer.",
        280_000,
        "modelo-workmaster.jpg",
    ),
    Modelo(
        "DoubleDuty",
        "Camionete Cabine Dupla",
        "Esta camionete de cabine dupla combina funcionalidade e conforto. Ideal "
        "para quem precisa de um veículo de trabalho versátil durante a semana e "
        "uma opção confortável para a família nos fins de semana.",
        320_000,
        "modelo-doubleduty.jpg",
    ),
    Modelo(
        "SpeedFury",
        "Superesportivo",
        "Um superesportivo que oferece desempenho excepcional e um design "
        "arrojado. Com uma aceleração impressionante e manuseio preciso, é a "
        "escolha perfeita para os entusiastas da velocidade.",
        800_000,
        "modelo-speedfury.webp",
    ),
    Modelo(
        "TrailConqueror",
        "Off-road",
        "Projetado para os aventureiros, este veículo off-road combina "
        "durabilidade e capacidade. Pronto para enfrentar qualquer terreno, "
        "oferece uma experiência emocionante em trilhas e caminhos desafiadores.",
        400_000,
        "modelo-trailconqueror.jpg",
    ),
    Modelo(
        "ElegantCruise",
        "Sedã",
        "Um sedã elegante que se destaca pelo conforto e desempenho. Com um "
        "design sofisticado e recursos tecnológicos de ponta, oferece uma viagem "
        "tranquila e luxuosa, seja para negócios ou lazer.",
        300_000,
        "modelo-elegantcruise.jpg",
    ),
)


@dataclass(frozen=True)
class Lancamento:
    """Próximo lançamento: só nome e foto (não há preço nem ficha divulgados)."""

    nome: str
    imagem: str  # arquivo em static/img/


# Nomes como o responsável do projeto deu às fotos (16/12/2026). Ordem:
# superesportivos, cupês e motos.
LANCAMENTOS: tuple[Lancamento, ...] = (
    Lancamento("Royal Ruby Emerus", "lancamento-royal-ruby-emerus.jpg"),
    Lancamento("Seaspray Emerus", "lancamento-seaspray-emerus.jpg"),
    Lancamento("Dantes Vitello", "lancamento-dantes-vitello.jpg"),
    Lancamento("Zion", "lancamento-zion.jpg"),
    Lancamento("Sentinel 85", "lancamento-sentinel-85.jpg"),
    Lancamento("Alvino V1", "lancamento-alvino-v1.jpg"),
    Lancamento("Emilios Lectro", "lancamento-emilios-lectro.jpg"),
    Lancamento("Booty FCR 1000", "lancamento-booty-fcr-1000.jpg"),
)

# Trechos oficiais (frases inteiras do conteúdo).
FRASE_EXPORTACAO = (
    "A NovaDrive Motors, orgulhosamente brasileira, está na vanguarda da inovação "
    "automotiva, exportando veículos para mais de 50 países ao redor do mundo."
)
FRASE_ENGENHARIA = (
    "Com um compromisso profundo com a qualidade e a inovação, nossos veículos são "
    "mais do que apenas meios de transporte; eles são verdadeiras obras de "
    "engenharia de ponta."
)
FRASE_AUTONOMIA = (
    "Cada modelo da NovaDrive é equipado com tecnologias autônomas e semi-autônomas "
    "exclusivas, oferecendo uma experiência de condução revolucionária e segura."
)
FRASE_SEGURANCA = (
    "Nossos sistemas de segurança e prevenção de colisão superaram todos os "
    "benchmarks de performance."
)
FRASE_DIAGNOSTICO = (
    "integrado com inteligência artificial, que redefine o conceito de manutenção "
    "veicular."
)
FRASE_INOVACAO = "estamos constantemente superando os limites da inovação automotiva"
FRASE_MANIFESTO = (
    "não é apenas uma fabricante de automóveis; somos pioneiros em um futuro onde a "
    "tecnologia e o design se encontram para criar veículos que não apenas se "
    "movem, mas também inspiram."
)

PAISES_EXPORTACAO = 50  # "mais de 50 países" (conteúdo oficial)

CONTATO_ENDERECO = "Rua Santos da Siva, 123 - Cidade Intermediária, SP"
CONTATO_EMAIL = "contato@novadrivemotors.com"
CONTATO_TELEFONE = "(11) 1234-5678"
COPYRIGHT = "© 2024 NovaDrive Motors. Todos os direitos reservados."


def total_modelos() -> int:
    return len(MODELOS)


def menor_preco() -> int:
    return min(m.preco for m in MODELOS)


def modelo(nome: str) -> Modelo:
    return next(m for m in MODELOS if m.nome == nome)
