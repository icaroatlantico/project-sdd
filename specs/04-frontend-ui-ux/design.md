# Design - Frontend UI/UX (design system e padrão de painéis)

## Visão geral da solução
A interface é montada em quatro camadas, cada uma usando só a camada abaixo dela:

```
tokens (src/ui/tokens.py)            cores, tipografia, espaçamento, raio (primitivo -> semântico -> componente)
  -> estilos + componentes (src/ui/)  CSS por contexto, stat tile, cabeçalho de painel/grupo, gráficos Plotly
    -> padrão de painel (src/ui/painel.py)  cabeçalho, descrição, barra de filtros, grupos, gráfico+tabela
      -> páginas (src/paginas/)        home, login, área corporativa, dashboard executivo, análise comercial
```

O `app.py` só configura a página, injeta o CSS global e monta a navegação (`st.navigation(position="top")`).

### Mapa de navegação (menu superior único)
| Sem login | Com login (perfil `executivo`) | Com login (perfil `comercial`) | Com login (perfil `admin`) |
|---|---|---|---|
| Início · Área corporativa (login) | Início · Área corporativa · Dashboard Executivo | Início · Área corporativa · Análise Comercial | Início · Área corporativa · os dois painéis |

## Identidade visual e tokens
Fonte das cores: o logo oficial (fundo navy `#000d1b`, emblema prata) e a paleta validada do skill de dataviz (CVD-safe, contraste verificado no fundo branco dos gráficos). O azul da marca (`#257de0`) é o mesmo slot 1 das séries, então marca e dado falam a mesma língua.

| Camada | Exemplos |
|---|---|
| Primitivo | `navy_950 #000d1b` (fundo do logo) · `navy_900 #06162b` · `navy_800 #0b2140` · `prata_300 #c5cedb` · `ardosia_50 #f5f7fa` (página) · `ardosia_200 #e3e7ee` (grade) · `ardosia_500 #5b6474` (texto secundário, 5,9:1) · `ardosia_900 #141b2b` (texto) · 8 slots categóricos · 4 status · deltas |
| Semântico | `pagina`, `superficie`, `texto_primario`, `texto_secundario`, `borda`, `grid`, `eixo`, `marca`, `serie_1..8`, `outros` (cinza de contexto), `divergente_*`, `bom/atencao/serio/critico`, `delta_alta/baixa`, `home_*` (tema escuro da homepage) |
| Componente | raio de card 14px, raio de controle 8px, sombra de card, padding de grupo 20–24px (múltiplos de 4) |

Tipografia: **Inter** (UI e todos os números, inclusive o número herói) e **Sora** (só títulos da homepage). As duas são auto-hospedadas em `static/fonts/` (licença OFL). Números grandes usam algarismos proporcionais; colunas de tabela e eixos usam `tabular-nums`.

## Padrão de painel (anatomia fixa)
1. **Cabeçalho**: título · frase de propósito · responsável · período aplicado, período de comparação, fuso e horário de geração.
2. **"Como ler este painel"** (expander, a "descrição" da DataDog): o que cada grupo responde, o que cada filtro faz e as regras de comparação.
3. **Barra de filtros** (uma linha, acima de tudo, o "template variable" da DataDog): período primeiro.
4. **Grupos** (`st.container(border=True, key="grupo-…")`), cada um com título (a pergunta que ele responde) e subtítulo. Ordem: KPIs → tendência → comparações → detalhe.
5. **Gráfico + tabela**: todo gráfico tem tabela equivalente, lado a lado (5 + 7 colunas, porque a tabela tem 6 colunas de dados; 4 + 8 na Análise Comercial, cujas tabelas têm colunas mais largas, como vendedor + unidade ou desconto em R$ e em %, e cortariam em 5 + 7 a 1440px) ou numa aba "Tabela".
6. **Estados**: vazio ("Nenhuma venda no período") e erro (mensagem de `DatabaseConnectionError`, nunca a do driver).

## Especificação dos painéis

### Dashboard Executivo (spec 02)
**Propósito**: Este painel ajuda o CEO a responder *se a rede está vendendo mais ou menos que antes e quais unidades carregam ou pesam o resultado*, para decidir onde agir antes do fechamento do mês.
**Usuário principal**: Ricardo Matos (CEO), uso diário/semanal e apresentação trimestral ao conselho. Pouca afinidade com planilha: visual primeiro.
**Responsável pelo painel**: Ricardo Matos · **Dono dos dados**: Bruno Tavares (CIO).

| Métrica | Definição | Fonte | Atualização (cache) |
|---|---|---|---|
| Faturamento | `SUM(vendas.valor_pago)` no período | `vendas` | 1 min |
| Veículos vendidos | `COUNT(vendas.id_vendas)` no período | `vendas` | 1 min |
| Ticket médio | `AVG(vendas.valor_pago)` no período | `vendas` | 1 min |
| Projeção do mês | run-rate: vendido no mês até hoje ÷ dia do mês × dias do mês | `vendas` | 1 min |
| Faturamento/veículos por unidade e participação | por `concessionarias`, todas as unidades (LEFT JOIN) | `vendas`, `concessionarias` | 15 min |
| Faturamento/veículos por estado ou cidade | por `estados`/`cidades` da unidade | `vendas`, `concessionarias`, `cidades`, `estados` | 15 min |

| Linha | Grupo (pergunta) | Conteúdo | Colunas |
|---|---|---|---|
| 1 | Indicadores do período | Faturamento (herói, com sparkline) · Veículos · Ticket médio · Projeção do mês | 4 + 2,5 + 2,5 + 3 |
| 2 | Evolução: o ritmo está acelerando? | linha + área da métrica escolhida por dia, com a média do período tracejada | 12 (abas Gráfico/Tabela) |
| 3 | Concessionárias: quem carrega e quem pesa? | barras horizontais ranqueadas (todas as unidades) + tabela detalhada | 5 + 7 |
| 4 | Estados e cidades: onde está o resultado? | barras ranqueadas por estado ou cidade + tabela | 5 + 7 |

**Sucesso**: em menos de 1 minuto o CEO responde "vendemos mais que no período anterior?" e "qual unidade lidera e qual está abaixo da média?".

### Análise Comercial (spec 03)
**Propósito**: Este painel ajuda a gerência comercial a responder *quem vende mais, a que preço e com quanto desconto, por vendedor, modelo e unidade*, para orientar o time e corrigir desvios de desconto no dia a dia.
**Usuária principal**: Fernanda Alves (Gerente Comercial), uso diário pela manhã; frescor de até uma hora é suficiente.
**Responsável pelo painel**: Fernanda Alves · **Dono dos dados**: Bruno Tavares (CIO).

| Métrica | Definição | Fonte | Atualização (cache) |
|---|---|---|---|
| Ticket médio | `AVG(vendas.valor_pago)` (filtrável por unidade) | `vendas` | 15 min |
| Faturamento / Veículos | `SUM(valor_pago)` / `COUNT(id_vendas)` (filtrável por unidade) | `vendas` | 15 min |
| Desconto médio (R$ e %) | `AVG(veiculos.valor - vendas.valor_pago)` e `AVG((valor - valor_pago) / valor)`; negativo = venda acima da tabela | `vendas`, `veiculos` | 15 min |
| Ranking de vendedores | faturamento, veículos, ticket e desconto por `id_vendedores` | `vendas`, `vendedores`, `concessionarias`, `veiculos` | 15 min |
| Modelos mais vendidos | unidades e faturamento por `veiculos.nome` | `vendas`, `veiculos` | 15 min |
| Comparação entre unidades | faturamento, veículos, ticket, desconto por unidade (sempre todas) | `vendas`, `concessionarias`, `veiculos` | 15 min |

| Linha | Grupo (pergunta) | Conteúdo | Colunas |
|---|---|---|---|
| 1 | Indicadores do período | Ticket médio (herói) · Faturamento · Veículos · Desconto médio | 4 + 2,67 + 2,67 + 2,67 |
| 2 | Ranking de vendedores: quem mais vende? | barras top 10 (ordenar por faturamento ou veículos) + tabela completa | 4 + 8 |
| 3 | Modelos: o que mais sai? · Desconto: onde está concentrado? | donut top 4 + Outros · barras divergentes por vendedor (10 maiores descontos + todos acima da tabela) | 6 · 6 (abas Gráfico/Tabela) |
| 4 | Concessionárias: como as unidades se comparam? | barras de todas as unidades pelo indicador escolhido, com a unidade filtrada em destaque + tabela | 4 + 8 |
| 5 | Nota | funil e pátio fora do escopo, por ausência de dados | 12 |

**Sucesso**: Fernanda identifica no início do dia os 3 melhores vendedores, o modelo líder e qualquer vendedor ou unidade com desconto fora do padrão, sem pedir relatório ad-hoc.

### Interatividade (os dois painéis)
| Recurso | Usa? | Observação |
|---|---|---|
| Período | Sim | Atalhos: Mês atual (padrão), Últimos 7, 30 e 90 dias, Personalizado. Afeta tudo e persiste entre os painéis. |
| Métrica (Executivo) | Sim | Faturamento ou Veículos. Afeta evolução, concessionárias e regiões; os KPIs mostram as duas sempre. |
| Concessionária (Comercial) | Sim | "Todas" ou uma unidade. Afeta tudo, exceto o grupo "Concessionárias", que sempre mostra todas e destaca a selecionada. |
| Ordenar por / Agrupar por / Comparar por | Sim | Trocam só a vista do próprio grupo, nunca o recorte de dados. |
| Drill-down / cross-filter | Não | Fora do escopo do MVP. |
| Exportação | Sim | CSV nativo de cada tabela. |
| Alertas | Não | Fora do escopo. |

**Período de comparação**: "Mês atual" compara com os mesmos dias do mês anterior (01/12–16/12 vs. 01/11–16/11, limitado ao último dia do mês). Os demais atalhos e o personalizado comparam com a janela imediatamente anterior de mesma duração. Sem vendas na comparação, o KPI mostra "sem base de comparação" em vez de inventar um delta.

## Regras de gráfico (aplicadas em `src/ui/graficos.py`)
- **Tendência**: linha de 2px + área com ~10% de opacidade; hover unificado com linha-guia no eixo X; média do período como linha de referência tracejada de 1,5px, com nome e valor.
- **Comparação de categorias**: barras horizontais ranqueadas (rótulos longos ou mais de 7 categorias; até 7 categorias com rótulo curto podem ser verticais), uma só cor (`serie_1`), ponta com 4px de raio, espessura ≤ 24px, eixo de valores sempre começando em zero, rótulo direto só no líder.
- **Ênfase**: a unidade selecionada em `serie_1`, as demais em `outros` (cinza).
- **Participação**: donut com no máximo 5 fatias (top 4 + "Outros" em cinza), total no centro e rótulo direto com nome e %. A cor segue a entidade (ordem fixa do catálogo `veiculos`), nunca a posição no ranking.
- **Polaridade (desconto)**: barras divergentes centradas em zero, azul para desconto e vermelho para venda acima da tabela, com legenda.
- **Proibido**: eixo duplo, 3D, grade tracejada, texto na cor da série, cor de status usada como série, número em todo ponto, barra de ferramentas/zoom do Plotly.
- **Formato pt-BR**: `R$ 1.234,56`; compacto `R$ 4,7 mi` / `R$ 352 mil` nos KPIs e eixos; datas `DD/MM/AAAA`; separadores do Plotly `",."`. O valor completo sempre aparece no hover e na tabela.

## Dados utilizados
Mesmas 7 tabelas de `docs/diagrama-banco-dados.png`. Toda consulta em `vendas` continua com `data_venda BETWEEN :inicio AND :fim` no SQL e cache por peso (spec `01`). Mudanças na camada de dados exigidas por este refactor:
- **Correção do período**: `data_venda` é `timestamptz`. Filtrar com `date` fazia `BETWEEN '2026-12-01' AND '2026-12-16'` terminar em 16/12 00:00 e **perder o último dia inteiro** (medido em 16/12/2026: 1.128 vendas no mês em vez de 1.369; selecionar um único dia retornava zero). As funções de `queries.py` passam a enviar `[início 00:00:00, fim 23:59:59.999999]`.
- **Vendedores homônimos**: há 53 vendedores e 42 nomes distintos. Ranking e desconto passam a agrupar por `id_vendedores` (antes o desconto agrupava só por nome e somava homônimos de unidades diferentes).
- **Novas consultas**: `faturamento_por_cidade_periodo` (a spec `02` pede estado/cidade; só estado existia), `resumo_comercial_periodo` (KPIs comerciais filtráveis por unidade, com desconto; também usado no período anterior) e `listar_veiculos` (mapa fixo modelo → cor; não toca `vendas`).
- **Colunas adicionadas**: `sigla` em estado, `desconto_percentual_medio` na comparação entre unidades.

## Fluxo
Barra de filtros → `Periodo` (início, fim, comparação) em `src/periodo.py` → funções de `src/queries.py` (spec 01, cache) → transformações só de formatação em `src/analise.py` (completar dias sem venda com zero, participação, top 4 + Outros) → componentes/gráficos de `src/ui/` → página.

## Decisões Técnicas
- **Menu superior** (`st.navigation(position="top")`) no lugar da sidebar. As páginas viram funções `render()` em `src/paginas/`, e a pasta `pages/` sai. Os painéis aparecem por perfil (`src/auth.py`, mantido).
- **Filtros no topo** em vez da sidebar das specs `02`/`03`: uma barra única acima do conteúdo (DataDog e dataviz). O período fica salvo em `st.session_state` (chave que não é de widget) para persistir entre painéis.
- **CSS via `st.html`** com só `<style>` (vai para o container de eventos e não ocupa espaço; não usa iframe). Seletores só por `data-testid` estáveis e pelas classes `st-key-*` dos containers com `key`.
- **Ícones e sparklines como `<img>`** com SVG em data URI: o `st.html` sanitiza o HTML (DOMPurify, perfil HTML) e remove `<svg>` inline. O ponto atual da sparkline é um elemento HTML posicionado, para continuar redondo com a linha esticada.
- **Tema nativo** em `.streamlit/config.toml` (cores, fontes, raio, cores categóricas) espelhando os tokens. Um teste garante que toda cor do config existe nos tokens.
- **Estáticos** em `static/` (`server.enableStaticServing = true`): fontes e imagens otimizadas, sem CDN em runtime.
- **Plotly** com `theme=None`, template próprio, `displayModeBar=False` e `dragmode=False`.
- **Rótulo curto de unidade** nos gráficos, tabelas e no filtro (remove o prefixo "Concessionária NovaDrive Motors ", idêntico nas 29 unidades e portanto sem informação). Um nome sem esse prefixo aparece inteiro.
- **Horário de geração** em hora local do servidor; vendas agrupadas por dia em UTC (fuso da sessão do banco), informado no cabeçalho.

## Riscos / pontos em aberto
- O CSS depende de `data-testid` internos do Streamlit. Por isso a versão fica em `streamlit>=1.68,<2`, e o CSS deve ser revisado em cada upgrade.
- **Fuso**: o banco agrupa em UTC, então vendas das 21h às 23h59 (horário de Brasília) caem no dia seguinte. Avaliar `timezone=America/Sao_Paulo` na conexão (decisão do CIO).
- A base atual começa em 12/12/2026, então as comparações com novembro aparecem como "sem base de comparação" até haver histórico.
- Com mais de 8 modelos no catálogo, as cores do donut se repetem (8 slots fixos); os rótulos diretos garantem a identidade.
- O login mockado contradiz o `CLAUDE.md` até o responsável atualizá-lo.
- **Celular**: o menu superior do Streamlit vira menu lateral e continua aberto depois de escolher a página (comportamento nativo, sem JS para fechar). Os gráficos de barras usam poucos ticks e rótulos em duas linhas para caber em 390px.
