# Instruções para o Claude neste repositório

Site estático do consultório do Dr. David Brito Jr (hormoniosenutrientes.com.br), publicado
pelo GitHub Pages a partir da raiz da branch `main`. O dono do site é médico e não usa git:
explique o que foi feito em linguagem simples e entregue tudo pronto.

## Fluxo de trabalho

1. Edite somente `src/` (e `tools/` quando necessário). **Nunca edite à mão** `index.html`,
   as pastas das páginas, `assets/css`, `assets/js`, `sitemap.xml`, `robots.txt`, `404.html`.
2. `npm install` (uma vez) · `pip install jinja2 beautifulsoup4`
3. `python3 tools/build.py` e depois `python3 tools/check.py` — só faça commit com 0 erros.
4. Faça commit dos arquivos-fonte **e** dos arquivos gerados no mesmo commit.
5. Fotos novas: coloque o original em `src/img/`, registre em `tools/build_images.mjs` e rode
   `node tools/build_images.mjs`.

## Regras que não podem ser quebradas

- **Nada de `noindex`** em páginas publicadas, e nada de `<iframe>` com o conteúdo do site:
  foi exatamente isso que impedia o Google de indexar a versão anterior (Canva Code).
  `tools/check.py` falha se encontrar qualquer um dos dois.
- **Sem recursos de terceiros** (Google Fonts, CDNs, scripts de rastreamento, imagens externas).
  A Política de Privacidade afirma que o site não coleta dados; mantenha isso verdadeiro.
- **Todos os links e arquivos são relativos** (`{{ root }}assets/...`), para o site funcionar
  tanto no domínio oficial quanto no endereço de teste do GitHub Pages. Endereços absolutos
  só em canonical, Open Graph, sitemap e JSON-LD (sempre `https://hormoniosenutrientes.com.br`).
- **Perguntas frequentes**: o texto visível e o JSON-LD saem da mesma lista (`PAGES[...]["faq"]`
  em `tools/build.py` e `faq` em `src/site.json`). Não escreva FAQ direto no HTML.
- **Vocabulário**: use sempre "nutroterapia" — nunca "dieta" nem "plano alimentar".
- **Publicidade médica (CFM)**: sem promessa de resultado, sem "o melhor", sem preços ou
  promoções, sem nomes comerciais de medicamentos; CRM-SP e RQEs aparecem em todas as páginas.
  Texto médico novo precisa da aprovação do Dr. David antes de ir ao ar — avise o que é novo.
- **Dados de contato** (telefones, endereços, CEPs, mensagens do WhatsApp) ficam só em
  `src/site.json`. Devem ser idênticos aos dos outros perfis públicos dele (ex.: Instagram).
- **Google Maps**: em 28/11/2026 o Dr. David decidiu não ter Perfil da Empresa no Google.
  Não criar, editar nem sugerir perfil no Google Maps.

## Aparência

O visual usa DM Sans para texto, Fraunces (eixo óptico 9) para títulos, verde botânico
`#1B4D3E`, areia quente `#F6F5EF` e âmbar queimado `#AD5616`. O tamanho base do texto é fluido
(12px no celular → 16px em telas de 1366px ou mais), igual ao original. Não usar vermelho.

## Publicação e domínio

Desde 28/11/2026 o domínio oficial `hormoniosenutrientes.com.br` aponta para este site (DNS
na GoDaddy → GitHub Pages). O arquivo `CNAME` na raiz registra o domínio no GitHub: **nunca
apague nem altere esse arquivo** (`tools/check.py` confere). Única exceção, e só como último
recurso: reiniciar a emissão do certificado HTTPS, conforme `docs/PUBLICACAO.md` — remover o
arquivo num commit e recriá-lo no commit seguinte, sem intervalo (entre os dois o `check.py`
acusa a falta). Antes disso, usar o botão *Check again* em Settings → Pages, que não tira o site
do ar e foi o que resolveu em 28/11/2026. O HTTPS está ativo e forçado (*Enforce HTTPS*). O endereço
`drdavid2025.github.io/hormoniosenutrientes-midia/` só redireciona para o domínio oficial.
Google Search Console: a propriedade é `https://hormoniosenutrientes.com.br/` (prefixo de URL),
fica na conta Google pessoal do Dr. David (não na do consultório) e é verificada pelo registro
TXT `google-site-verification` do DNS; em 28/11/2026 o sitemap foi reenviado e a indexação das
8 páginas, pedida.
Registros de DNS, como voltar atrás e conferências pendentes: `docs/PUBLICACAO.md`.
