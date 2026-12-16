# Design - Homepage NovaDrive Motors

## Visão geral da solução
Página inicial (`/`) do app Streamlit, primeira entrada do menu superior. Uma página longa com 8 seções, montada como um único bloco HTML/CSS (`st.html`, sem iframe) gerado por função pura em `src/ui/home.py`, a partir do conteúdo estruturado em `src/conteudo_home.py`. Sem consulta ao banco: a página abre mesmo com o banco fora do ar.

## Direção visual
- **Tema escuro de marca**, nascido do logo oficial: fundo navy `#000d1b` (o fundo exato do logo, então o emblema transparente se funde ao fundo), superfícies `#06162b`/`#0b2140`, prata `#c5cedb` para texto secundário e azul NovaDrive (`#338ced` sobre escuro; `#257de0` no app claro) como único acento.
- **Tipografia**: Sora (títulos, geométrica como o wordmark do logo) + Inter (texto e números). Escala: H1 clamp(40px, 6vw, 72px), H2 clamp(30px, 4vw, 48px), corpo 16–18px.
- **Linguagem**: muito respiro, cantos de 16–24px, bordas finas translúcidas (`rgba(255,255,255,0.08)`), brilho radial azul sutil no hero, nada de sombras pesadas. Movimento discreto (entrada fade-up, hover com elevação e zoom de 4% na foto), desligado em `prefers-reduced-motion`.

## Estrutura (de cima para baixo)
| # | Seção (âncora) | Conteúdo (fonte: conteúdo oficial) |
|---|---|---|
| 0 | Sub-navegação | links âncora: Tecnologia · Modelos · Lançamentos · Presença global · Contato |
| 1 | Hero | selo "Orgulhosamente brasileira"; H1 "Veículos que não apenas se movem. Eles inspiram."; texto sobre inovação e tecnologias autônomas; CTAs "Conheça os modelos" (âncora) e "Solicite uma proposta" (e-mail); foto do SpeedFury com legenda (modelo, categoria, preço); faixa de números: **50+** países, **8** modelos, **R$ 250 mil** preço inicial |
| 2 | Tecnologia (`#tecnologia`) | H2 "Mais do que meios de transporte: obras de engenharia de ponta."; 3 cards com ícone: Condução autônoma e semi-autônoma · Segurança e prevenção de colisão · Auto Diagnóstico e Manutenção Preditiva com IA |
| 3 | Modelos (`#modelos`) | H2 "Oito modelos. Uma mesma engenharia."; grade de 8 cards: foto 16:9, selo de categoria, nome, descrição, preço, CTA "Solicite uma proposta →" (e-mail com o modelo no assunto) |
| 3b | Próximos lançamentos (`#lancamentos`) | continuação da vitrine (sem padding no topo); H2 "8 novidades a caminho." (contagem derivada); texto "Preços e especificações ainda não foram divulgados."; grade de 8 cards (4 colunas; 2 abaixo de 980px): foto 16:9, selo "Em breve", nome. Sem preço, sem CTA |
| 4 | Presença global (`#presenca`) | H2 "Do Brasil para mais de 50 países."; texto de exportação; mapa oficial recolorido (países de exportação em azul, demais em ardósia) com legenda |
| 5 | Manifesto | citação grande: "Não somos apenas uma fabricante de automóveis; somos pioneiros em um futuro onde a tecnologia e o design se encontram." |
| 6 | Contato (`#contato`) | cards de endereço, e-mail (`mailto:`) e telefone (`tel:`); faixa "Trabalhe Conosco" com CTA por e-mail |
| 7 | Rodapé | logo horizontal, links âncora, "© 2024 NovaDrive Motors. Todos os direitos reservados." |

## Dados utilizados
Nenhuma tabela do banco. Conteúdo em `src/conteudo_home.py` (transcrição de `docs/referencias/conteudo-oficial-homepage.txt`): textos institucionais, os 8 modelos (nome, categoria, descrição, preço, foto), o contato e os 8 lançamentos (`LANCAMENTOS`: só nome e foto, nomes dados pelo responsável do projeto). Os destaques numéricos são derivados desse conteúdo (contagem de modelos e menor preço calculados, não digitados).

## Fluxo
Menu superior → página Início → `render()` em `src/paginas/home.py` → CSS da homepage (`src/ui/estilos.py`) + `html_home()` (`src/ui/home.py`) → `st.html`.

## Assets (`static/img/`, servidos em `app/static/img/…`)
| Arquivo | Origem e tratamento |
|---|---|
| `logo-horizontal-claro.png` / `-escuro.png` | logo oficial: fundo removido por "color to alpha" sobre `#000d1b`, emblema + wordmark lado a lado; versão escura tingida de navy para o app claro |
| `emblema-claro.png` / `-escuro.png`, `favicon.png` | emblema recortado (ícone da aba e da área corporativa) |
| `logo-vertical-claro.png` | logo completo transparente (login) |
| `modelo-<nome>.jpg` (7) | fotos enviadas pelo responsável do projeto (16/12/2026), renders de estúdio 832×468 (16:9), mantidas byte a byte (sem recompressão), 40–50 KB. Escolhidas pela categoria: AgileXplorer ← Allander, VoyageRoamer ← Charred Toros, EcoPrestige ← Big Shot Baller, WorkMaster ← Reclaimer, DoubleDuty ← Smuggler Caracara, TrailConqueror ← Canis Mesa, ElegantCruise ← "Ford Taurus" |
| `modelo-speedfury.webp` | versão web da foto 4K do SpeedFury (Thrax): 1664×936 (2× de 832, nítida no hero em tela retina), Lanczos, WebP q86, ~90 KB. O original (2688×1512, 1,9 MB) fica fora do `static/`, em `docs/referencias/fotos-originais/modelo-speedfury-4k.jpeg`, para gerar novas versões |
| `lancamento-<nome>.jpg` (8) | as fotos novas que sobraram (mesmo formato), usadas nos próximos lançamentos |
| hero | reusa `modelo-speedfury.webp`, recortada por `object-fit: cover` na moldura 10:7 |
| `mapa-presenca.webp` | mapa oficial recolorido: laranja → azul da marca, cinza → ardósia, branco → transparente |

## Decisões Técnicas
- **Um bloco `st.html`** em vez de vários `st.markdown`: o markdown do Streamlit pode quebrar HTML indentado, e o bloco único permite CSS grid, âncoras e hover reais. O HTML é sanitizado (DOMPurify) e não executa JS, que não é necessário.
- **CSS escopado** em `.nd-home`, com overrides do app (fundo, cabeçalho translúcido com blur, largura total) injetados só nesta página.
- **Responsivo**: grade de modelos `repeat(auto-fill, minmax(260px, 1fr))`; hero em 2 colunas que viram 1 abaixo de 900px; tipografia fluida com `clamp()`.
- **Acessibilidade**: `alt` em todas as imagens, foco visível nos links, contraste AA (texto prata `#c5cedb` sobre `#000d1b` ≈ 12:1), ícones decorativos com `aria-hidden`.
- **CTA de proposta**: `mailto:contato@novadrivemotors.com?subject=Proposta - <Modelo>`; nenhum dado coletado pelo app.
- **Sem dependência de rede em runtime**: fontes e imagens locais.

## Riscos / pontos em aberto
- O endereço oficial diz "Rua Santos da **Siva**" (provável erro de digitação de "Silva"). Mantido como no conteúdo oficial até a marca confirmar.
- O e-mail oficial é `contato@novadrivemotors.com` (sem `.br`), diferente do domínio do site. Mantido como no conteúdo.
- O rodapé oficial diz "© 2024". Mantido como no conteúdo; atualizar o ano é decisão da marca.
- As fotos dos cards têm 832×468, a maior resolução enviada; ampliar não acrescenta detalhe. Nos cards (~300px) isso basta até em tela retina. O hero usa a versão de 1664px do SpeedFury.
- O original 4K do SpeedFury tem uma credencial de conteúdo C2PA da Google ("Google Media Processing Services"), o que indica ampliação ou processamento por IA. A versão web não carrega essa credencial, porque redimensionar invalida a assinatura; o original continua com ela.
- Direito de uso das fotos novas: confirmar antes de publicar fora do uso interno. Elas parecem renders de jogo, e a foto da DoubleDuty mostra a marca "VAPID" na grade e na porta.
- O mapa não diz explicitamente quais países são de exportação; a legenda "países de exportação" interpreta o destaque do mapa oficial, que aparece ao lado do texto sobre exportação.
