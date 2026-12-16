# Dashboard de Concessionárias

Painel somente leitura sobre o banco de dados PostgreSQL de uma rede de concessionárias, construído em Python + Streamlit. Projeto utilizando técnicas de Spec-Driven Development (SDD) com Claude Code.

## Status do projeto

As 3 specs estão implementadas:

- [x] **`01-acesso-dados`** — camada de conexão e consultas somente leitura (fundação das demais).
- [x] **`02-dashboard-executivo`** — visão executiva de vendas para o CEO.
- [x] **`03-analise-comercial`** — ferramenta operacional para o time comercial.

## Funcionalidades

### Home pública e login (`app.py`)
Página institucional NovaDrive Motors (spec 05): apresentação da marca, vitrine com os 8 modelos (categoria, preço, descrição), seção de contato e rodapé. A área corporativa exige login mockado (app local, sem backend): `ricardo`/`novadrive` (perfil executivo), `fernanda`/`novadrive` (perfil comercial), `admin`/`novadrive` (acesso total). O perfil controla quais painéis aparecem na navegação.

### Dashboard Executivo (`pages/1_Dashboard_Executivo.py`)
Faturamento total, quantidade vendida e ticket médio no período selecionado; evolução diária (faturamento ou quantidade); comparação entre concessionárias (todas, mesmo sem vendas no período) e por estado; projeção simples de fechamento do mês (run-rate) quando o período selecionado é o mês corrente.

### Análise Comercial (`pages/2_Analise_Comercial.py`)
Ranking de vendedores por faturamento/quantidade (filtrável por concessionária), modelos de veículo mais vendidos, desconto médio por vendedor (`veiculos.valor - vendas.valor_pago`, incluindo vendas acima da tabela) e comparação comercial entre todas as concessionárias. Taxa de conversão de funil e veículos parados no pátio estão fora de escopo — o banco não tem tabela de leads/visitas nem de estoque.

## Estrutura

```
app.py                          # Entry point: home pública + navegação com login
pages/                          # Páginas do dashboard (multipage Streamlit)
  1_Dashboard_Executivo.py
  2_Analise_Comercial.py
src/
  database.py                   # Engine SQLAlchemy + psycopg2, guarda de somente-leitura
  queries.py                    # Consultas agregadas parametrizadas por período
  auth.py                       # Login mockado com roles (uso local)
  projecao.py                   # Cálculo de run-rate (função pura)
  formatacao.py                 # Formatação de moeda/percentual (pt-BR)
  ui/                           # Design system (spec 04-frontend-ui-ux)
    tokens.py                   #   tokens em 3 camadas (primitivo/semântico/componente)
    componentes.py              #   componentes HTML (stat_tile, chip, css_base)
    tema_graficos.py            #   tema Plotly (paleta validada, grid recessivo)
tests/                          # Testes automatizados (pytest)
specs/<pasta>/                  # requirements.md, design.md, tasks.md por spec
docs/diagrama-banco-dados.png   # Diagrama do banco de dados
.streamlit/config.toml          # Tema visual do Streamlit (claro, paleta NovaDrive)
CLAUDE.md                       # Regras técnicas não-negociáveis do projeto
prompts.md                      # Prompts prontos para implementar cada spec
```

## Como rodar

### Pré-requisitos
- Python 3.11+
- Acesso de rede ao PostgreSQL da rede de concessionárias (usuário somente leitura)

### Instalação

```bash
pip install -r requirements.txt
```

### Configuração

Crie um arquivo `.env` na raiz do projeto com as credenciais do banco (nunca commitar este arquivo — já está no `.gitignore`):

```
DB_HOST=...
DB_PORT=5432
DB_NAME=...
DB_USER=...
DB_PASSWORD=...
```

Alternativa: usar `st.secrets` (arquivo `.streamlit/secrets.toml`) com as mesmas chaves — `src/database.py` tenta `st.secrets` primeiro e cai para variáveis de ambiente automaticamente.

### Executar o painel

```bash
streamlit run app.py
```

Abre em `http://localhost:8501`. A home pública aparece primeiro; faça login pela página "Área Corporativa" da barra lateral para acessar os painéis.

### Rodar os testes

```bash
pytest tests/
```

Cobrem: bloqueio de qualquer SQL de escrita, presença de filtro de período em toda consulta que toca `vendas`, a fórmula de projeção (run-rate), os tokens do design system (ordem de séries, status nunca como série), os componentes de UI (cores só de tokens) e o login mockado (roles por usuário).

## Regras técnicas

Este projeto segue regras não-negociáveis definidas em `CLAUDE.md`: acesso somente leitura ao banco, credenciais fora do código-fonte, filtro de período sempre na query SQL, cache (`st.cache_data`) com TTL de ~1 min para agregações simples e 15 min para consultas com múltiplos joins. O login é mockado (app local de uso interno, sem backend de autenticação) — ver `src/auth.py`.

## Como implementar/revisar uma spec

Abra o Claude Code na raiz desta pasta e use os prompts de `prompts.md`, um por spec, na ordem numérica (`specs/01-acesso-dados`, `specs/02-dashboard-executivo`, `specs/03-analise-comercial`).
