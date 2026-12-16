# Tasks - Frontend UI/UX (design system e padrão de painéis)

## Design system
- [x] Reescrever `src/ui/tokens.py` com primitivos da marca (navy do logo, prata, ardósia), semânticos (incluindo `outros` e `home_*`) e tokens de componente.
- [x] Espelhar os tokens em `.streamlit/config.toml` (cores, fontes Inter/Sora, raio, cores categóricas) e habilitar `server.enableStaticServing`.
- [x] Auto-hospedar as fontes em `static/fonts/` com as licenças OFL.
- [x] Criar `src/ui/estilos.py` (CSS global, CSS de painel), injetado via `st.html`.
- [x] Reescrever `src/ui/componentes.py`: stat tile (herói, delta nomeado, polaridade, sparkline, nota), cabeçalho de painel, cabeçalho de grupo, nota, estado vazio.
- [x] Criar `src/ui/graficos.py` (substitui `tema_graficos.py`): template Plotly + construtores de linha/área, barras ranqueadas, donut, barras divergentes e eixo monetário compacto.

## Padrão de painel
- [x] Criar `src/periodo.py`: atalhos, período de comparação, rótulos e teste de mês corrente (funções puras).
- [x] Criar `src/analise.py`: variação %, série diária completa com zeros, participação, top N + Outros, rótulo curto de unidade.
- [x] Criar `src/ui/painel.py`: cabeçalho, "Como ler este painel", barra de filtros (período persistente entre painéis), grupo, gráfico+tabela.
- [x] Ampliar `src/formatacao.py`: moeda compacta, inteiro, data e intervalo em pt-BR.

## Camada de dados (ajustes exigidos)
- [x] Converter o período em intervalo inclusivo de timestamps em todas as consultas de `vendas` (correção do último dia).
- [x] Agrupar ranking e desconto por `id_vendedores`.
- [x] Adicionar `faturamento_por_cidade_periodo`, `resumo_comercial_periodo` e `listar_veiculos`, com cache pelo peso da consulta.

## Páginas
- [x] `app.py`: configuração da página, CSS global, menu superior por perfil.
- [x] Mover as páginas para `src/paginas/` (home, login, área corporativa, dashboard executivo, análise comercial) e remover `pages/`.
- [x] Refazer o Dashboard Executivo conforme a especificação do `design.md`.
- [x] Refazer a Análise Comercial conforme a especificação do `design.md` (donut top 4 + Outros).
- [x] Redesenhar o login e a área corporativa (cards por painel com propósito e link).

## Qualidade
- [x] Testes: tokens/config sem cores soltas, período, análise, formatação, componentes, gráficos (sem eixo duplo, donut ≤ 5 fatias).
- [x] Manter verdes os testes de somente leitura e de filtro de período.
- [x] Rodar o app e conferir cada página em screenshot (colisão de rótulos, overflow, estados vazios).
- [x] Atualizar `README.md`.

## Dependências
Depende de `01-acesso-dados`. Refaz a interface de `02-dashboard-executivo` e `03-analise-comercial`. É a base visual de `05-homepage`.
