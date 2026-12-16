# Requirements - Frontend UI/UX (design system e padrão de painéis)

**Stakeholders** CEO - Ricardo Matos (usuário do Dashboard Executivo) · Gerente Comercial - Fernanda Alves (usuária da Análise Comercial) · Regras técnicas: CIO - Bruno Tavares

## Objetivo
Refatorar toda a camada de interface para um padrão único de qualidade: um design system com a identidade NovaDrive, painéis construídos segundo boas práticas de dashboard e uma navegação coesa entre a homepage pública (spec `05-homepage`) e a área corporativa.

## Contexto do Pedido
Os painéis das specs `02` e `03` funcionam, mas cresceram sem padrão: filtros na barra lateral diferentes em cada página, KPIs sem período de comparação nomeado, gráficos sem tabela equivalente, pizza com 8 fatias e nenhuma explicação de como ler cada painel. O pedido é refazer o frontend usando duas referências como régua de qualidade:

- **DataDog — Effective Dashboards** (`github.com/DataDog/effective-dashboards/blob/main/guidelines.md`): todo painel tem um objetivo claro; a descrição é obrigatória; as variáveis de filtro são descritas; widgets sempre agrupados (mesmo quando sozinhos); grade de 12 colunas; série temporal com no mínimo 4 colunas; tabelas/listas com no mínimo 6.
- **Dashboard Specification** (`github.com/nimrodfisher/data-analytics-skills/.../dashboard-specification/SKILL.md`, cópia em `docs/referencias/dashboard-specification-skill.md`): propósito em uma frase; perfil de usuário; 3 a 5 KPIs herói, sempre com comparação; layout herói → tendência → detalhamento → tabela, mais importante no canto superior esquerdo; cada filtro justificado; definição, fonte, responsável e atualização por métrica; no máximo 10 a 12 métricas.

## Perguntas de esclarecimento e Respostas
Pergunta: O login mockado (`src/auth.py`) contradiz o `CLAUDE.md` ("sem autenticação/login nesta versão"). Mantém ou remove? Resposta: Manter o login mockado com perfis; só redesenhar a tela. (16/12/2026)
Pergunta: A spec `03` pede pizza para "modelos mais vendidos" (pedido da Fernanda, "não mais barras"), mas as referências tratam pizza com mais de 5 fatias como anti-padrão, e o catálogo tem 8 modelos. Qual formato? Resposta: Donut com os 4 modelos mais vendidos + "Outros" (5 fatias), com a tabela completa dos modelos ao lado. (16/12/2026)

## User stories
- O sistema deve exibir, no topo de cada painel, o título, o propósito em uma frase, o responsável, o período aplicado, o período de comparação e o horário de geração quando o painel for aberto.
- O sistema deve exibir a descrição "Como ler este painel", que explica cada grupo e cada filtro, quando o usuário expandi-la.
- O sistema deve reunir os filtros em uma única barra acima do conteúdo, com o período primeiro (atalhos + intervalo personalizado), e aplicá-los a todos os elementos abaixo dela quando um filtro for alterado.
- O sistema deve manter o período escolhido ao navegar entre os painéis.
- O sistema deve exibir de 3 a 5 KPIs por painel, cada um comparado ao período anterior com o período de comparação nomeado, quando um período for selecionado.
- O sistema deve organizar o conteúdo em grupos com cabeçalho (KPIs → tendência → comparações → detalhe) quando o painel for renderizado.
- O sistema deve oferecer uma visão em tabela equivalente a cada gráfico quando o usuário escolher "Tabela".
- O sistema deve aplicar o design system (tokens de cor, tipografia, espaçamento e raio) em todas as páginas.
- O sistema deve navegar entre homepage, área corporativa e painéis por um menu superior único, exibindo apenas os painéis permitidos ao perfil logado.
- O sistema deve exibir estados vazios e de erro com mensagem amigável quando não houver dados no período ou a conexão com o banco falhar.

## Fora do Escopo / decisões negociadas
- **Login mockado**: mantido por decisão do responsável (ver perguntas). Continua sendo só controle de navegação de uma app local, não segurança. O `CLAUDE.md` precisa ser atualizado pelo responsável para refletir a decisão.
- **Metas/orçamento**: os KPIs comparam com o período anterior, não com meta. Não há meta no banco (spec `02`).
- **Alertas e exportação em PDF**: fora do escopo. A exportação em CSV vem nativa nas tabelas (`st.dataframe`).
- **Modo escuro nos painéis**: fora do escopo nesta versão. Os painéis usam tema claro; a homepage usa o tema escuro da marca.
- **Funil e pátio**: continuam fora do escopo (spec `03`), por ausência de dados.

## Critérios de Aceite
- [ ] Todo painel exibe a frase "Este painel ajuda [público] a responder [pergunta] para [decisão]" no cabeçalho.
- [ ] Todo KPI exibe a comparação com o período anterior nomeado (ex.: "vs. 01/11–16/11"), ou "sem base de comparação" quando o período anterior não tem vendas.
- [ ] Nenhum gráfico usa eixo duplo, 3D, eixo Y truncado em barras, ou pizza/donut com mais de 5 fatias.
- [ ] Todo gráfico tem uma tabela equivalente acessível sem hover.
- [ ] Todo gráfico e toda tabela estão dentro de um grupo com cabeçalho.
- [ ] O período aplicado, o fuso (UTC, o do banco) e o horário de geração aparecem em todos os painéis.
- [ ] Nenhuma cor fora dos tokens nos componentes nem no tema do Streamlit (teste automatizado).
- [ ] No máximo 12 métricas distintas por painel.
- [ ] Séries temporais ocupam ao menos 4 das 12 colunas, e tabelas ao menos 6.
- [ ] Todas as regras do `CLAUDE.md` seguem valendo: somente leitura, período filtrado no SQL, cache por peso da consulta.
