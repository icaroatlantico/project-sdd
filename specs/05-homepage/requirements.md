# Requirements - Homepage NovaDrive Motors

**Stakeholder** Responsável pelo projeto (pedido de 16/12/2026) · Público: visitantes da marca e equipe NovaDrive

## Objetivo
Criar a página inicial pública do app, a porta de entrada para a área corporativa, com a identidade da NovaDrive Motors e muito mais bonita e moderna que o site atual (`novadrivemotors.com.br`), usando só o conteúdo oficial da marca.

## Contexto do Pedido
O site atual é da própria marca: mesmo logo, mesmos 8 modelos, mesmo texto institucional. Mas o visual é datado: coluna única de 600px, cabeçalho azul chapado (`#007bff`), cards empilhados, Arial, imagens PNG de ~800 KB sem otimização, mapa com bordas e sombras pesadas e nenhuma navegação entre seções. O pedido é uma homepage nova, com a mesma marca e um visual premium e atual.

O conteúdo oficial (textos, modelos, preços e contato) está em `docs/referencias/conteudo-oficial-homepage.txt`, extraído do site. Logo e mapa vêm do mesmo site. As fotos dos veículos foram trocadas em 16/12/2026 por fotos enviadas pelo responsável do projeto, porque as do site são "feias, feitas claramente por IA"; as fotos que sobraram viraram a seção de próximos lançamentos.

## Perguntas de esclarecimento e Respostas
Pergunta: O site atual pode servir de base (conteúdo e imagens)? Resposta (no próprio pedido): sim, o site "é exatamente da nossa marca", mas a nova homepage "tem que ser algo bem mais bonito e moderno". Logo, fotos e mapa são tratados como assets oficiais. (16/12/2026)

Pergunta: As 14 fotos novas substituem as 8 dos modelos? Resposta: sim, "substituir todas as imagens de veículos atuais"; as que sobrarem vão para "uma lista de próximos lançamentos da marca". (16/12/2026)

Pergunta: Nenhuma foto nova é de SUV compacta (AgileXplorer) nem de camionete média (WorkMaster). O que fazer com esses dois? Resposta: manter as imagens antigas. (16/12/2026) Atualização: o responsável enviou depois as fotos dos dois (SUV compacta e picape média) e uma versão 4K da foto do SpeedFury, para usar no lugar da de 832px. (16/12/2026)

## User stories
- O sistema deve exibir um hero com o logo, uma chamada principal derivada do conteúdo oficial, o texto de proposta de valor e botões para "Conheça os modelos" e "Solicite uma proposta" quando a homepage for aberta.
- O sistema deve exibir destaques numéricos tirados do próprio conteúdo (mais de 50 países, 8 modelos, preço inicial da linha), sem nenhum número inventado.
- O sistema deve apresentar os três pilares de tecnologia do conteúdo oficial: condução autônoma e semi-autônoma; segurança e prevenção de colisão; Auto Diagnóstico e Manutenção Preditiva com IA.
- O sistema deve exibir a presença global com o mapa oficial de países.
- O sistema deve exibir a vitrine com os 8 modelos (foto, categoria, nome, descrição, preço e "Solicite uma proposta") exatamente como no conteúdo oficial.
- O sistema deve exibir os próximos lançamentos da marca (foto, nome e selo "Em breve") logo depois da vitrine, sem preço nem descrição, porque não há conteúdo oficial sobre eles.
- O sistema deve abrir o e-mail de contato com o assunto já preenchido com o nome do modelo quando o visitante clicar em "Solicite uma proposta".
- O sistema deve exibir os canais de contato (endereço, e-mail, telefone clicáveis) e a chamada "Trabalhe Conosco".
- O sistema deve permitir pular para cada seção (tecnologia, modelos, lançamentos, presença global, contato) por links âncora.
- O sistema deve dar acesso à área corporativa pelo menu superior do app.
- O sistema deve adaptar o layout para desktop, tablet e celular.

## Fora do Escopo / decisões negociadas
- **Formulário de proposta com envio ou armazenamento**: fora do escopo. O app é somente leitura e não tem backend de envio; o CTA abre um e-mail (`mailto:`) com o assunto preenchido.
- **Página de vagas** (`vagas.html` no site atual): fora do escopo. "Trabalhe Conosco" abre um e-mail com o assunto "Trabalhe Conosco".
- **Preços vindos do banco** (`veiculos.valor`): fora do escopo. A homepage é conteúdo institucional estático e não depende da conexão com o banco; os preços são os do conteúdo oficial (hoje iguais aos do banco).
- **Multi-idioma**: fora do escopo.
- **Textos novos com afirmações** (prêmios, depoimentos, números de clientes): proibido. Só o conteúdo oficial, reorganizado.
- **Ficha dos lançamentos** (preço, categoria, descrição, data): fora do escopo. Não há conteúdo oficial; o card mostra só foto e nome, com os nomes dados pelo responsável do projeto.

## Critérios de Aceite
- [ ] Todo texto factual da página vem do conteúdo oficial; nenhum número, prêmio ou depoimento é inventado.
- [ ] Os 8 modelos aparecem com nome, categoria, descrição e preço idênticos ao conteúdo oficial.
- [ ] As imagens são otimizadas (WebP/JPEG/PNG, menos de 150 KB cada) e servidas localmente, sem CDN externo em runtime.
- [ ] Cada foto de veículo aparece em um único card (o hero repete a do SpeedFury) e nenhuma sobra sem uso em `static/img/`.
- [ ] Os lançamentos aparecem com foto e nome, sem preço.
- [ ] O layout cai para 1 coluna em telas estreitas (< 640px) sem rolagem horizontal.
- [ ] O texto atinge contraste AA sobre o fundo escuro, e todas as imagens têm `alt`.
- [ ] Nenhum formulário coleta ou grava dados.
- [ ] Os links de contato funcionam (`mailto:` e `tel:`), e os links âncora levam à seção certa.
- [ ] As animações respeitam `prefers-reduced-motion`.
