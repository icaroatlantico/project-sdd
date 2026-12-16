# Design - Análise Comercial

## Visão geral da solução
Página ou seção Streamlit com ranking de vendedores, ticket médio, modelos mais vendidos e desconto médio, todos filtráveis por concessionária e período.

## Dados utilizados
`vendas` unidos a `vendedores`, `veiculos` e `concessionarias`. Desconto = `veiculos.valor - vendas.valor_pago`, agregado com `AVG()`.

## Fluxo
Filtro (concessionária + período) -> queries agregadas (spec `01-acesso-dados`) -> cache (~15 min, múltiplos joins) -> tabelas/gráficos.

## Decisões Técnicas
- Ranking: tabela ordenável (`st.dataframe`) ou gráfico de barras horizontal (Plotly).
- Desconto: exibir também o percentual (`desconto / veiculo.valor`), além do valor absoluto.
- Nenhuma tentativa de estimar funil a partir de proxies.
- Modelos mais vendidos: gráfico de pizza (Plotly `px.pie`), não mais barras, por pedido da Gerente Fernanda para visualizar a particiação de cada modelo.

## Riscos / pontos em aberto
- Se `veiculo.valor` mudar ao longo do tempo (sem histórico de preço no modelo atual), o desconto de vendas antigas pode ficar impreciso. Assumir que `veiculos.valor` é o preço vigente, documentar limitação.

## Atualizações (spec `04-frontend-ui-ux`, 16/12/2026)
- Modelos mais vendidos: donut com os 4 mais vendidos + "Outros" (5 fatias), com a tabela completa dos modelos ao lado. Mantém o pedido de "participação" da Fernanda dentro do limite de fatias das guidelines de qualidade.
- Filtros (período + concessionária) saem da sidebar e vão para a barra de filtros no topo.
- Ranking e desconto por vendedor agrupados por `id_vendedores` (há vendedores homônimos em unidades diferentes).
- Especificação completa do painel (propósito, métricas, layout, interatividade): `specs/04-frontend-ui-ux/design.md`.
