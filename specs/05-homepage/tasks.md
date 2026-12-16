# Tasks - Homepage NovaDrive Motors

- [x] Processar os assets oficiais em `static/img/` (logo transparente claro/escuro, emblema, favicon, 8 fotos 16:9 em WebP, hero e mapa recolorido).
- [x] Transcrever o conteúdo oficial para `src/conteudo_home.py` (textos, 8 modelos, contato), com destaques derivados (contagem de modelos, menor preço).
- [x] Criar `html_home()` em `src/ui/home.py` (função pura): sub-navegação, hero, tecnologia, modelos, presença global, manifesto, contato e rodapé.
- [x] Criar o CSS da homepage em `src/ui/estilos.py` (tema escuro, cabeçalho translúcido, grade responsiva, animações com `prefers-reduced-motion`).
- [x] Criar `src/paginas/home.py` (`render()`) e registrá-la como página padrão do menu superior.
- [x] Links: âncoras das seções, `mailto:` com assunto por modelo, `tel:`, "Trabalhe Conosco" por e-mail.
- [x] Testes: os 8 modelos e preços idênticos ao conteúdo oficial, nenhum hex fora dos tokens, `alt` em todas as imagens, nenhum `<form>`/`<input>`.
- [x] Conferir em screenshot nos tamanhos desktop (1440px) e celular (390px).

## Dependências
Usa o design system de `04-frontend-ui-ux`. Não depende do banco de dados.
