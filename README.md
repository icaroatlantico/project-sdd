# Dashboard de Concessionárias

Painel somente leitura sobre o banco de dados PostgreSQL de uma rede de concessionárias, construído em Python + Streamlit. Projeto utilizando técnicas de Spec-Driven Development (SDD) com Claude Code.

![Homepage da NovaDrive Motors: chamada principal, foto do SpeedFury e destaques numéricos](docs/prints/home-hero.webp)

<sub>Prints da versão atual, tirados em 16/12/2026 com o período padrão "Mês atual" (a base tem vendas a partir de 12/12/2026). As demais telas estão em [Funcionalidades](#funcionalidades).</sub>

## Status do projeto

As 5 specs estão implementadas:

- [x] **`01-acesso-dados`**: camada de conexão e consultas somente leitura (fundação das demais).
- [x] **`02-dashboard-executivo`**: visão executiva de vendas para o CEO.
- [x] **`03-analise-comercial`**: ferramenta operacional para o time comercial.
- [x] **`04-frontend-ui-ux`**: design system, padrão de painel e especificação dos dois painéis.
- [x] **`05-homepage`**: homepage institucional NovaDrive Motors.

Referências de qualidade usadas na spec 04: [DataDog Effective Dashboards](https://github.com/DataDog/effective-dashboards/blob/main/guidelines.md) e [Dashboard Specification](https://github.com/nimrodfisher/data-analytics-skills/blob/main/04-data-storytelling-visualization/dashboard-specification/SKILL.md) (cópia em `docs/referencias/`).

## Funcionalidades

Navegação por um menu superior único (no celular, ele vira um menu lateral).

### Início (homepage pública)
Página institucional escura da NovaDrive Motors: hero com o SpeedFury, pilares de tecnologia, vitrine com os 8 modelos (categoria, descrição oficial, preço e "Solicite uma proposta" por e-mail), próximos lançamentos (8 veículos com foto e nome, sem preço), presença global com o mapa de exportação, manifesto, contato e "Trabalhe Conosco". Todo o texto factual vem do conteúdo oficial (`docs/referencias/conteudo-oficial-homepage.txt`), transcrito em `src/conteudo_home.py`. A página não tem formulário nem script.

![Vitrine com os 8 modelos: foto, categoria, descrição oficial, preço e "Solicite uma proposta"](docs/prints/home-modelos.webp)

![Próximos lançamentos: 8 veículos com foto, nome e selo "Em breve", sem preço](docs/prints/home-lancamentos.webp)

### Área corporativa
Login mockado (app local, sem backend): `ricardo`/`novadrive` (perfil executivo), `fernanda`/`novadrive` (perfil comercial), `admin`/`novadrive` (acesso total). Depois de entrar, um hub mostra os painéis do perfil, com o propósito de cada um.

<p>
  <img src="docs/prints/login.webp" width="32%" alt="Login da área corporativa, com a lista de usuários de demonstração">
  <img src="docs/prints/area-corporativa.webp" width="65%" alt="Hub da área corporativa com os dois painéis e o propósito de cada um">
</p>

### Dashboard Executivo
Responde se a rede está vendendo mais ou menos que antes e quais unidades carregam ou pesam o resultado. Os grupos aparecem nesta ordem:
1. **Indicadores:** faturamento (número principal, com sparkline), veículos e ticket médio, cada um com a variação contra o período de comparação, mais a projeção de fechamento do mês (run-rate).
2. **Evolução diária:** com a média do período.
3. **Concessionárias:** todas, inclusive as sem venda.
4. **Estados ou cidades.**

Cada gráfico tem tabela equivalente.

![Dashboard Executivo: cabeçalho com propósito e responsáveis, barra de filtros, indicadores com sparkline e evolução diária com a média](docs/prints/executivo-visao-geral.webp)

![Dashboard Executivo: todas as concessionárias ranqueadas, com a média por unidade e a tabela equivalente](docs/prints/executivo-concessionarias.webp)

### Análise Comercial
Responde quem vende mais, a que preço e com quanto desconto. Os grupos aparecem nesta ordem:
1. **Indicadores:** ticket médio (número principal), faturamento, veículos e desconto médio, com a variação em p.p.
2. **Ranking de vendedores:** os 10 primeiros no gráfico e a tabela completa.
3. **Modelos:** donut com os 4 primeiros e "Outros".
4. **Desconto por vendedor:** barras divergentes.
5. **Comparação entre todas as unidades:** com a unidade filtrada em destaque.

A taxa de conversão de funil e os veículos parados no pátio estão fora do escopo, porque o banco não tem tabela de leads/visitas nem de estoque.

![Análise Comercial: indicadores com o ticket médio em destaque e ranking de vendedores com a tabela completa](docs/prints/comercial-visao-geral.webp)

![Análise Comercial: donut dos modelos (4 primeiros e "Outros") e desconto médio por vendedor](docs/prints/comercial-modelos-desconto.webp)

### Filtros e regras comuns
- Barra única de filtros acima do conteúdo. **Período:** Mês atual, Últimos 7/30/90 dias ou Personalizado. O período é mantido ao trocar de painel.
- **Comparação:** "Mês atual" usa os mesmos dias do mês anterior; os demais períodos, a janela anterior de mesma duração. Sem vendas na comparação, o painel mostra "sem base de comparação".
- **Cabeçalho de cada painel:** traz propósito, responsável, dono dos dados, período, comparação, fuso (UTC, o do banco), hora de geração e frequência de atualização. Cada painel também tem um "Como ler este painel".

### No celular
O layout se adapta a telas estreitas: as colunas se empilham, o menu superior vira menu lateral e as tabelas rolam na horizontal.

<p>
  <img src="docs/prints/celular-home.webp" width="32%" alt="Homepage no celular">
  <img src="docs/prints/celular-executivo.webp" width="32%" alt="Indicadores do Dashboard Executivo no celular">
  <img src="docs/prints/celular-comercial.webp" width="32%" alt="Ranking de vendedores da Análise Comercial no celular">
</p>

## Estrutura

```
app.py                          # Ponto de entrada: st.navigation (menu superior por perfil)
src/
  database.py                   # Engine SQLAlchemy + psycopg2, guarda de somente leitura
  queries.py                    # Consultas agregadas por período (cache por peso da consulta)
  auth.py                       # Login mockado com perfis (uso local)
  navegacao.py                  # Monta as páginas do menu conforme o perfil
  periodo.py                    # Atalhos de período e período de comparação (funções puras)
  analise.py                    # Variação, série diária com zeros, top N + Outros, rótulos
  projecao.py                   # Run-rate (função pura)
  formatacao.py                 # Moeda, número, percentual, p.p. e datas em pt-BR
  conteudo_home.py              # Conteúdo oficial da homepage (modelos, textos, contato)
  textos_paineis.py             # Textos "Como ler este painel"
  paginas/                      # Uma função render() por página
    home.py  login.py  corporativo.py  dashboard_executivo.py  analise_comercial.py
  ui/                           # Design system (spec 04)
    tokens.py                   #   tokens: primitivo, semântico e componente
    estilos.py                  #   CSS global, dos painéis e da homepage (via st.html)
    componentes.py              #   stat tile, sparkline, ícones, cabeçalhos, notas
    graficos.py                 #   Plotly: linha, barras ranqueadas, donut, divergentes
    painel.py                   #   anatomia de painel: cabeçalho, filtros, grupos, tabelas
    home.py                     #   HTML da homepage (função pura)
static/
  fonts/                        # Inter e Sora (WOFF2, licença OFL)
  img/                          # Logo, emblema, favicon, fotos (modelo-*, lancamento-*), mapa
tests/                          # Testes automatizados (pytest)
specs/<pasta>/                  # requirements.md, design.md, tasks.md por spec
docs/diagrama-banco-dados.png   # Diagrama do banco de dados
docs/referencias/               # Guias de referência, conteúdo oficial da homepage e fotos originais
docs/prints/                    # Prints da versão atual (usados neste README)
.streamlit/config.toml          # Tema nativo (espelha os tokens), arquivos estáticos
CLAUDE.md                       # Regras técnicas não negociáveis do projeto
prompts.md                      # Prompts prontos para implementar cada spec
```

## Como rodar

### Pré-requisitos
- Python 3.11+
- Acesso de rede ao PostgreSQL da rede de concessionárias (usuário somente leitura)

### Instalação

```bash
python -m venv .venv
.venv/Scripts/activate          # Windows (no Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

### Configuração

Crie um arquivo `.env` na raiz do projeto com as credenciais do banco. Nunca faça commit desse arquivo; ele já está no `.gitignore`.

```
DB_HOST=...
DB_PORT=5432
DB_NAME=...
DB_USER=...
DB_PASSWORD=...
```

Alternativa: usar `st.secrets` (arquivo `.streamlit/secrets.toml`) com as mesmas chaves. O `src/database.py` tenta `st.secrets` primeiro e, se não achar, usa as variáveis de ambiente.

### Executar o painel

```bash
streamlit run app.py
```

Abre em `http://localhost:8501`. A homepage aparece primeiro; entre pela "Área corporativa" do menu superior para acessar os painéis. Fontes e imagens são servidas localmente de `static/` (`server.enableStaticServing`), sem CDN.

### Rodar os testes

```bash
pytest tests/
```

Os testes cobrem:
- **Banco:** bloqueio de qualquer SQL de escrita e filtro de período em toda consulta que toca `vendas`.
- **Regras de negócio:** períodos e comparação, projeção (run-rate) e formatação pt-BR.
- **Design system:** nenhuma cor fora dos tokens no CSS, no HTML, nos gráficos e no `config.toml`.
- **Gráficos:** sem eixo duplo, donut com no máximo 5 fatias, barras com até 24px e linha de 2px.
- **Homepage:** modelos, preços e textos idênticos ao conteúdo oficial, `alt` em toda imagem, nenhum `<form>`/`<input>`/`<script>`; cada foto de veículo usada uma vez, nenhuma sobrando em `static/img/`, lançamentos sem preço.
- **Acesso:** menu por perfil e login mockado.

## Regras técnicas

Este projeto segue as regras não negociáveis do `CLAUDE.md`:
- acesso somente leitura ao banco;
- credenciais fora do código-fonte;
- filtro de período sempre na query SQL, com início às 00:00:00 e fim às 23:59:59.999999, porque `data_venda` é `timestamptz`;
- cache (`st.cache_data`) de 1 min para agregações simples e de 15 min para consultas com vários joins.

O login é mockado (app local de uso interno, sem backend de autenticação); ver `src/auth.py`.

**Manutenção do CSS:** o CSS usa os `data-testid` do Streamlit (`stHeader`, `stTopNavLink`, `stMain`…) e as classes `st-key-*` dos containers com `key`. Por isso a versão fica em `streamlit>=1.68,<2`, e o visual deve ser revisado a cada upgrade. O `st.html` remove `<svg>` inline, então ícones e sparklines são `<img>` com SVG em data URI.

## Como implementar/revisar uma spec

Abra o Claude Code na raiz desta pasta e use os prompts de `prompts.md`, um por spec, na ordem numérica (`specs/01-acesso-dados` a `specs/05-homepage`).
