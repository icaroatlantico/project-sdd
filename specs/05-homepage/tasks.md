# Tasks - Homepage NovaDrive Motors

- [x] Processar os assets oficiais em `static/img/` (logo transparente claro/escuro, emblema, favicon, 8 fotos 16:9 em WebP, hero e mapa recolorido).
- [x] Transcrever o conteúdo oficial para `src/conteudo_home.py` (textos, 8 modelos, contato), com destaques derivados (contagem de modelos, menor preço).
- [x] Criar `html_home()` em `src/ui/home.py` (função pura): sub-navegação, hero, tecnologia, modelos, presença global, manifesto, contato e rodapé.
- [x] Criar o CSS da homepage em `src/ui/estilos.py` (tema escuro, cabeçalho translúcido, grade responsiva, animações com `prefers-reduced-motion`).
- [x] Criar `src/paginas/home.py` (`render()`) e registrá-la como página padrão do menu superior.
- [x] Links: âncoras das seções, `mailto:` com assunto por modelo, `tel:`, "Trabalhe Conosco" por e-mail.
- [x] Testes: os 8 modelos e preços idênticos ao conteúdo oficial, nenhum hex fora dos tokens, `alt` em todas as imagens, nenhum `<form>`/`<input>`.
- [x] Conferir em screenshot nos tamanhos desktop (1440px) e celular (390px).
- [x] Trocar as fotos dos modelos pelas fotos novas (16/12/2026): 6 por categoria, hero reusando a do SpeedFury, originais JPEG sem recompressão; AgileXplorer e WorkMaster mantêm as antigas.
- [x] Criar a seção "Próximos lançamentos" (`#lancamentos`) com as 8 fotos que sobraram: foto, nome, selo "Em breve", sem preço; âncora na sub-navegação e no rodapé.
- [x] Fotos do AgileXplorer e do WorkMaster (Allander e Reclaimer) e versão web 1664×936 WebP da foto 4K do SpeedFury; original 4K em `docs/referencias/fotos-originais/` (16/12/2026).
- [x] Testes: cada foto usada uma vez, nenhuma sobrando em `static/img/`, fotos < 150 KB, hero com a foto do SpeedFury, lançamentos únicos, fora da linha atual e sem preço.

## Dependências
Usa o design system de `04-frontend-ui-ux`. Não depende do banco de dados.
