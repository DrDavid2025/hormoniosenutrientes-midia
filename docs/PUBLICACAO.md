# Como colocar o site novo no ar (troca do domínio)

Situação em 28/11/2026: o domínio `hormoniosenutrientes.com.br` aponta para o Canva
(registro A `103.169.142.0`). O DNS é administrado na **GoDaddy** (servidores
`ns37/ns38.domaincontrol.com`). O site novo fica neste repositório e é publicado pelo
GitHub Pages.

## Antes de começar — riscos

- **Alguns minutos de aviso de segurança.** O GitHub só emite o certificado HTTPS depois que
  o domínio já aponta para ele. Entre a troca do DNS e a emissão (em geral 5 a 30 minutos;
  o GitHub fala em até 24 h no pior caso), quem abrir o site pode ver um alerta de
  "conexão não segura". Faça a troca em horário de pouco movimento (noite ou domingo).
- **É reversível.** Para voltar atrás: recoloque os registros antigos (A `@` e A `www`
  → `103.169.142.0`) e apague o domínio personalizado no GitHub. Para isso funcionar, **não
  despublique o site no Canva** nas primeiras semanas.
- **E-mail não é afetado**, desde que os registros **MX** e **TXT** não sejam alterados.

## Passo a passo

1. **Publicar a versão de teste**: juntar a branch `site-otimizado` à `main`. Em 1 a 2 minutos
   o site aparece em <https://drdavid2025.github.io/hormoniosenutrientes-midia/>. Revisar.
2. **GitHub → repositório → Settings → Pages → Custom domain**: digitar
   `hormoniosenutrientes.com.br` e clicar em **Save** (isso cria o arquivo `CNAME`).
   A partir daqui o endereço de teste passa a redirecionar para o domínio — por isso o
   passo 3 deve vir logo em seguida.
3. **GoDaddy → Meus produtos → Domínios → hormoniosenutrientes.com.br → DNS**:

   | Tipo | Nome | Valor | Ação |
   |---|---|---|---|
   | A | @ | 103.169.142.0 | **apagar** |
   | A | @ | 185.199.108.153 | criar |
   | A | @ | 185.199.109.153 | criar |
   | A | @ | 185.199.110.153 | criar |
   | A | @ | 185.199.111.153 | criar |
   | A | www | 103.169.142.0 | **apagar** |
   | CNAME | www | drdavid2025.github.io | criar |
   | MX, TXT (SPF, google-site-verification) | — | — | **não mexer** |

   TTL: 600 segundos (ou "1/2 hora"). O registro TXT `canva-domain-verify` pode ficar.
4. **Aguardar** e, de volta em Settings → Pages, marcar **Enforce HTTPS** assim que a opção
   ficar disponível.
5. **Conferir**: abrir `https://hormoniosenutrientes.com.br/` e
   `https://www.hormoniosenutrientes.com.br/` (deve redirecionar para o endereço sem www).

## Logo depois da troca — Google Search Console

1. **Inspeção de URL** → `https://hormoniosenutrientes.com.br/` → *Testar URL publicada* →
   conferir que o HTML já traz o texto do site → **Solicitar indexação**. Repetir para as
   páginas novas (Santos, Praia Grande, bioimpedância, telemedicina, emagrecimento, guia).
2. **Sitemaps** → enviar `https://hormoniosenutrientes.com.br/sitemap.xml`.
3. **Indexação → Páginas → "Excluída pela tag noindex"** → *Validar correção*.

## Fora do site (o que mais pesa na busca local)

1. **Perfil da Empresa no Google** do consultório de Praia Grande: corrigir o nome do perfil,
   categorias (Endocrinologista, Nutrólogo), telefone, horário, e colocar o site no campo
   "Website". Avaliar criar o perfil de profissional nos endereços de Santos.
2. Colocar `https://hormoniosenutrientes.com.br/` na bio do Instagram e nos perfis da
   Doctoralia, LinkedIn e demais diretórios, sempre com os mesmos telefones e endereços do site.
3. Depois que os perfis estiverem certos, incluir os endereços deles em `sameAs`
   (`tools/build.py`, função `node_person`).
