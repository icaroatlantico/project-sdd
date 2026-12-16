"""Textos "Como ler este painel" (a descrição exigida pela spec 04).

Prosa em Markdown, separada do código das páginas. Cada texto diz para que
serve o painel, o que cada grupo responde, o que cada filtro faz e as regras
de cálculo (comparação, projeção, desconto, fuso e atualização).
"""

COMO_LER_EXECUTIVO = """
**Para que serve.** Ver em poucos segundos se a rede está vendendo mais ou menos que antes e quais unidades sustentam ou puxam o resultado para baixo.

**Grupos**
1. **Indicadores do período**: faturamento (número principal), veículos vendidos e ticket médio, cada um com a variação contra o período de comparação e a tendência diária. A projeção do mês aparece quando o período começa no mês corrente.
2. **Evolução diária**: a métrica escolhida dia a dia. A linha tracejada é a média diária do período; dias sem venda aparecem como zero.
3. **Concessionárias**: todas as unidades, inclusive as sem venda no período, ordenadas pela métrica. A linha tracejada é a média por unidade.
4. **Estados e cidades**: o mesmo resultado agrupado pela localização da unidade.

**Filtros**
- **Período**: atalhos (Mês atual, Últimos 7/30/90 dias) ou intervalo personalizado. Vale para todo o painel e é mantido ao trocar de painel.
- **Métrica dos gráficos**: Faturamento ou Veículos. Muda os gráficos dos grupos 2 a 4; os indicadores mostram sempre as duas.
- **Agrupar por** (grupo 4): Estado ou Cidade. Muda só a vista do grupo.

**Regras**
- *Comparação*: "Mês atual" compara com os mesmos dias do mês anterior; os demais períodos, com a janela imediatamente anterior de mesma duração. Sem vendas na comparação, o indicador mostra "sem base de comparação".
- *Projeção*: run-rate = vendido no mês até hoje ÷ dia do mês × dias do mês. É uma estimativa simples, não uma previsão estatística; meses com sazonalidade forte podem distorcê-la.
- *Fuso e atualização*: datas de venda em UTC (fuso do banco). Indicadores e evolução atualizam a cada 1 min; comparações por unidade e região, a cada 15 min.
- *Fora do escopo*: metas e orçamento (não existem no banco).
"""

COMO_LER_COMERCIAL = """
**Para que serve.** Ver no início do dia quem vende mais, a que preço e com quanto desconto, e quais vendedores ou unidades fogem do padrão.

**Grupos**
1. **Indicadores do período**: ticket médio (número principal), faturamento, veículos vendidos e desconto médio, comparados ao período anterior.
2. **Ranking de vendedores**: os 10 primeiros pela ordem escolhida (gráfico) e a tabela completa, com todos os vendedores do recorte, inclusive os sem venda, com ticket e desconto.
3. **Modelos**: participação de cada modelo nas unidades vendidas, com os 4 primeiros e "Outros". A cor de cada modelo é fixa.
4. **Desconto por vendedor**: desconto médio em % do preço de tabela, com os 10 maiores e todo vendedor que vendeu acima da tabela (em vermelho).
5. **Concessionárias**: todas as unidades comparadas pelo indicador escolhido; a unidade filtrada aparece em destaque.

**Filtros**
- **Período**: atalhos (Mês atual, Últimos 7/30/90 dias) ou intervalo personalizado. Vale para todo o painel e é mantido ao trocar de painel.
- **Concessionária**: "Todas as unidades" ou uma unidade. Vale para os grupos 1 a 4; o grupo 5 mostra sempre todas e destaca a escolhida.
- **Ordenar por** (grupo 2) e **Comparar por** (grupo 5) mudam só a vista do próprio grupo.

**Regras**
- *Desconto*: preço de tabela do modelo (`veiculos.valor`) menos o valor pago. O desconto em % é a média, venda a venda, do desconto dividido pelo preço de tabela. Negativo = venda acima da tabela. A variação do desconto é mostrada em pontos percentuais (p.p.).
- *Vendedores*: identificados pelo cadastro, porque há nomes repetidos em unidades diferentes. Por isso o nome aparece sempre com a unidade.
- *Comparação*: "Mês atual" compara com os mesmos dias do mês anterior; os demais períodos, com a janela imediatamente anterior de mesma duração.
- *Fuso e atualização*: datas de venda em UTC (fuso do banco). Os dados atualizam a cada 15 min.
- *Fora do escopo*: funil de vendas (leads, test-drives, propostas) e estoque do pátio (não existem no banco).
"""
