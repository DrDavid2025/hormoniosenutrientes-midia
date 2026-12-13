# Site hormoniosenutrientes.com.br

Site do consultório do **Dr. David Brito Jr** — Endocrinologia e Metabologia · Nutrologia
(Santos, Praia Grande e telemedicina).

É um site estático: páginas HTML prontas, sem banco de dados e sem serviços de terceiros
(fontes, imagens e vídeo ficam todos neste repositório). É isso que permite ao Google ler
todo o texto do site — na versão anterior, o conteúdo ficava dentro de um quadro (`iframe`)
do Canva marcado como `noindex`.

## Páginas

| Endereço | Conteúdo |
|---|---|
| `/` | Página inicial |
| `/endocrinologista-nutrologo-santos/` | Atendimento em Santos (Gonzaga) |
| `/endocrinologista-nutrologo-praia-grande/` | Atendimento em Praia Grande (Boqueirão) |
| `/bioimpedancia/` | Bioimpedanciometria: o que mostra, preparo e onde fazer |
| `/telemedicina/` | Consulta on-line |
| `/emagrecimento-e-obesidade/` | Emagrecimento e tratamento da obesidade |
| `/diabetes-e-pre-diabetes/` | Diabetes, pré-diabetes e resistência à insulina |
| `/tireoide-e-hormonios/` | Tireoide, metabolismo e distúrbios hormonais |
| `/nutrologia-e-massa-magra/` | Nutrologia médica, ganho de massa magra e metabolismo |
| `/colesterol-e-gordura-no-figado/` | Colesterol, triglicerídeos e esteatose hepática |
| `/menopausa-e-climaterio/` | Menopausa e climatério |
| `/sindrome-dos-ovarios-policisticos/` | Síndrome ovariana metabólica poliendócrina (SOMP), antes SOP |
| `/ansiedade-humor-e-alimentacao/` | Ansiedade, humor e alimentação (fome emocional) |
| `/medicamentos-antiobesidade/` | Guia educativo |
| `/politica-de-privacidade/` | Política de Privacidade (LGPD) |

## Como o repositório está organizado

- **Arquivos publicados** (não editar à mão — são gerados): `index.html`, as pastas de cada
  página, `assets/`, `sitemap.xml`, `robots.txt`, `site.webmanifest`, `404.html`, `favicon.*`.
- **`src/`** — a fonte do site:
  - `site.json`: telefones, endereços, mensagens do WhatsApp, textos de serviços, curiosidades,
    mitos, guia e perguntas frequentes. **Para mudar um telefone ou endereço, é aqui.**
  - `pages/*.j2`: o texto e a estrutura de cada página; `layout.j2`: cabeçalho, rodapé e `<head>`;
    `macros.j2`: blocos reutilizados (cartões de endereço, FAQ etc.).
  - `css/site.css`, `js/site.js`, `img/` (fotos originais).
- **`tools/`** — scripts: `build.py` (gera o site), `check.py` (confere o resultado),
  `build_images.mjs`, `build_fonts.py`, `build_icons.py`, `build_og.mjs`.
- **`video/`** — a faixa de vídeo "Na sua rotina" e a imagem exibida antes de o vídeo carregar.

## Como alterar o site

```bash
npm install                 # só na primeira vez
pip install jinja2 beautifulsoup4
python3 tools/build.py      # gera as páginas
python3 tools/check.py      # confere títulos, links, dados estruturados etc.
```

Depois é só enviar as alterações para o GitHub (branch `main`): o GitHub Pages publica sozinho
em 1 a 2 minutos. Quem não usa git pode pedir a alteração ao Claude, apontando este repositório.

Se trocar uma foto em `src/img/`, rode também `node tools/build_images.mjs`.

## Publicação

O site é servido pelo **GitHub Pages** a partir da raiz da branch `main`, no endereço
`hormoniosenutrientes.com.br` (desde 28/11/2026). O arquivo `CNAME` informa esse domínio ao
GitHub e **não deve ser apagado**. Registros de DNS e como voltar atrás estão em
[`docs/PUBLICACAO.md`](docs/PUBLICACAO.md).

## Créditos

- Fotos ilustrativas: Pexels (licença gratuita para uso comercial).
- Vídeo: cenas Mixkit e Coverr (licenças gratuitas para uso comercial); trilha "Dreaming Big"
  (Mixkit Stock Music Free License); cenas do consultório geradas com IA no Canva.
- Fontes: Fraunces e DM Sans (SIL Open Font License 1.1 — textos em `assets/fonts/`).
- Ícones: Lucide (licença ISC).

© 2026 D. de Almeida Brito Junior LTDA.
