REVISÃO DE ARTIGO

16 DE DEZEMBRO DE 2026

Resumo e introdução

Where Should Testers Start? A Prioritized, Literature-Grounded Checklist for the Manual Testing of

LLM-Based Chatbots

Manuscrito: JSS2027_Checklist.pdf · Versão recebida em 16/12/2026. Páginas conforme a numeração

impressa do manuscrito. Os números dos pontos seguem a ordem em que foram discutidos.

02 Distinguir curadoria de execução de testes
Resumo, introdução e Tabela 1

A curadoria descrita na Tabela 1 é a revisão humana dos casos e das notas automatizadas; não
equivale à execução de testes de regressão ou exploratórios. Apresentar as três como atividades do
processo de teste e usar a mesma terminologia na introdução e na tabela.

Sugestão em inglês: The checklist brings together three activities: human review of automatically scored
test cases, regression testing, and exploratory testing.

03 Explicitar o problema da priorização
Resumo, p. 1

Enxugar a enumeração de desafios e trazer para o resumo a questão prática do título: quando o
tempo é curto, o que testar primeiro e que evidências reunir antes da liberação?

Sugestão em inglês: When testing time is limited, QA engineers need guidance on which checks to run
first and what evidence to collect before release.

04 Explicar a classificação P0
Resumo e Tabela 4, pp. 1 e 5

Deixar claro que os 25 itens P0 são a classificação proposta pelo checklist. Na metodologia, explicar
como a prioridade foi atribuída e como pode ser adaptada ao risco do produto, preservando a
distinção entre prioridade da verificação e gravidade da falha.

Sugestão em inglês: The checklist includes 66 items, 25 of which it classifies as release-blocking checks.

13 Antecipar o conteúdo das próximas seções
Final da Introdução, p. 2

Em vez de apenas nomear as seções, resumir o que cada uma entrega: conceitos e trabalhos
relacionados; como o checklist foi construído e avaliado; checklist e planilha (RQ1), mapeamento de
cobertura (RQ2); implicações, ameaças à validade e próximos passos. Atualizar os números após
separar Background de Related Work.

Checklist para testes manuais de chatbots com LLM

1

REVISÃO DE ARTIGO

16 DE DEZEMBRO DE 2026

Fundamentação e trabalhos relacionados

14 Separar Background de Related Work e mover a Tabela 1
Seção 2 e apresentação do checklist, pp. 2–3 e 5–6

Reservar Background aos conceitos necessários para entender o trabalho. Mover a Tabela 1, que
define curadoria, regressão e testes exploratórios, para a apresentação do checklist (atual Seção
4.1). Em Related Work, discutir os trabalhos mais próximos e usar a tabela comparativa do ponto 12.
Atualizar as chamadas e a numeração.

12 Mostrar o diferencial em uma tabela comparativa
Trabalhos relacionados, pp. 2–3

Comparar pelo menos quatro trabalhos próximos pelos critérios de apoio ao teste manual, revisão de
avaliações automatizadas, regressão com respostas variáveis e ordem de execução. Sintetizar o que
a comparação revela sobre a contribuição do checklist e limitar a afirmação de novidade aos
trabalhos examinados.

15 Evitar subseções de um único parágrafo
Estrutura do manuscrito

Agrupar os parágrafos curtos que tratam do mesmo tema, especialmente na reorganização do
Background. Aplicar o mesmo critério ao restante do artigo e manter subtítulos apenas quando
ajudarem a leitura.

16 Desenvolver a seção de riscos e referenciais
Seção 2.4, p. 3

Agrupar os riscos por tema e mostrar, com exemplos, por que importam para quem testa o chatbot.
Explicar o papel de cada fonte: OWASP e NIST organizam riscos; as normas de teste e qualidade dão
apoio conceitual; os pontos de falha ajudam a entender problemas específicos de RAG. Distinguir os
referenciais usados para construir o checklist dos usados para analisar sua cobertura.

Checklist para testes manuais de chatbots com LLM

2

REVISÃO DE ARTIGO

16 DE DEZEMBRO DE 2026

Metodologia e avaliação

05 Documentar como as fontes foram selecionadas
Seção 3.2, pp. 3–4

Informar bases e outras fontes consultadas, como os trabalhos iniciais foram escolhidos, como a
busca foi ampliada, o papel da IA e quem decidiu a inclusão final dos 49 estudos e quatro normas ou
guias. Se houve critério de encerramento, registrá-lo. Não é necessário reclassificar a busca como
revisão sistemática.

06 Mostrar como uma fonte virou uma verificação
Seção 3.3 e Tabela 3, p. 4

Usar o exemplo da pergunta cuja resposta não está na base para ligar um achado da fonte ao item e
ao critério de aprovação. Explicar o que conta como fonte nos itens motivados pela prática e
diferenciá-los dos apoiados por normas ou estudos.

07 Separar cobertura de validação independente
Seções 3.6 e 3.7, p. 5

Descrever os percentuais como alinhamento aos referenciais, alguns dos quais também embasaram
a construção. Explicar se houve classificação separada, como divergências foram resolvidas e como a
proposta de mapeamento assistida por IA foi conferida. Se viável, fazer uma segunda codificação
independente de uma amostra.

01 Verificar a viabilidade de uma aplicação piloto
Avaliação e próximos passos; não incluir no resumo

Pedir ao Ícaro que veja se consegue aplicar o checklist a um chatbot disponível, por exemplo ChatGPT
ou chat de banco, somente em tarefas comuns e sem dados pessoais. Para verificações que
dependem de configuração, respostas esperadas ou acesso interno, usar um chatbot próprio ou
autorizado. Distinguir os resultados observados no piloto do mapeamento analítico de cobertura.

Checklist para testes manuais de chatbots com LLM

3

REVISÃO DE ARTIGO

16 DE DEZEMBRO DE 2026

Aplicação, resultados e transparência

08 Distinguir acesso à interface de acesso aos artefatos internos
Seção 3.1 e Tabela 5, pp. 3 e 6

Indicar o que pode ser verificado apenas pelo chat e o que exige apoio da equipe, como versão e
configuração (PRE-01), respostas esperadas (PRE-04) e parâmetros do avaliador (PRE-05). Explicar
como registrar um item não executado por falta de acesso sem tratá-lo como aprovado ou reprovado.

09 Delimitar a interpretação dos indicadores de concordância
Seção 4.1, p. 6

Explicar como se selecionam os casos de cada faixa de nota e reportar quantos foram avaliados. Se
as faixas forem amostradas em proporções diferentes das do conjunto completo, o kappa e a taxa de
aprovações indevidas descrevem a amostra revisada, não necessariamente o desempenho geral do
avaliador.

10 Mostrar o efeito de um P0 instável na decisão de liberação
Tabela 8, p. 8

Mostrar que sinal o painel emite quando um P0 que antes passava falha em uma de três execuções.
Explicitar se a instabilidade bloqueia ou não a liberação. Recomenda-se manter o bloqueio de P0 até
investigar a falha.

11 Harmonizar as descrições de uso de IA
Seção 3.7 e declaração final, pp. 5 e 11

A metodologia relata apoio da IA à primeira versão do mapeamento; a declaração final não menciona
essa etapa. Explicitar o que a IA propôs e os autores conferiram ou decidiram. Se a revista distinguir
pesquisa de redação, preservar a distinção e remeter à Seção 3.7.

17 Incluir o DOI da versão usada no artigo
Disponibilidade dos artefatos, pp. 10–11

Adicionar o link do Zenodo para o pacote com checklist, planilha com fórmulas, mapeamento de
cobertura e base de referências. Confirmar antes da submissão que o link abre para o leitor e leva à
versão descrita no manuscrito.

Checklist para testes manuais de chatbots com LLM

4

REVISÃO DE ARTIGO

16 DE DEZEMBRO DE 2026

Ajustes de inglês

Trechos do manuscrito e sugestões de redação.

01 Resumo, p. 1
Original: are increasingly handed over to quality assurance (QA) engineers who must test them
manually and under tight schedules

Sugestão: are often tested manually by quality assurance (QA) engineers working under tight deadlines

02 Resumo, p. 1
Original: organized them into seven dependency-ordered phases

Sugestão: organized them into seven phases based on their dependencies

03 Introdução, p. 1
Original: Before such a chatbot is released, someone has to decide whether it is good enough.

Sugestão: Before release, the team must decide whether the chatbot meets its acceptance criteria.

04 Resultados, p. 8
Original: how to separate regressions from non-determinism

Sugestão: how to distinguish consistent failures from outcomes that vary across runs

05 Discussão, p. 9
Original: which avoids results that cannot be compared

Sugestão: which helps keep results comparable across test runs

Checklist para testes manuais de chatbots com LLM

5

