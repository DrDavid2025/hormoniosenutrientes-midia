# Publicação e domínio

## Situação atual

Desde **28/11/2026, 21h27 (horário de Brasília)**, o endereço `hormoniosenutrientes.com.br`
aponta para este site, publicado pelo **GitHub Pages** a partir da raiz da branch `main`.
Antes disso ele apontava para o Canva. O DNS é administrado na **GoDaddy** (servidores
`ns37/ns38.domaincontrol.com`).

O certificado de segurança (HTTPS) foi emitido no mesmo dia, às 22h13, e a opção **Enforce
HTTPS** está ligada desde as 22h17: quem digita `http://` ou `www.` é levado para
`https://hormoniosenutrientes.com.br/`. Em Settings → Pages o GitHub mostra
*DNS check successful*.

O endereço de teste `drdavid2025.github.io/hormoniosenutrientes-midia/` agora apenas
redireciona para o domínio oficial.

## Registros de DNS na GoDaddy

Só dois registros foram alterados (e três criados):

| Nome | Antes (Canva) | Agora (GitHub Pages) |
|---|---|---|
| `@` | A `103.169.142.0` | A `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` |
| `www` | A `103.169.142.0` | CNAME `drdavid2025.github.io` |

Todos com TTL de 1 hora. **Não foram tocados** (e não devem ser): NS, SOA, os dois MX
(`smtp.secureserver.net` e `mailstore1.secureserver.net`), os três TXT (SPF,
`google-site-verification` e `canva-domain-verify`), os CNAME `email` e `_domainconnect` e o
SRV `_autodiscover`. É deles que dependem o e-mail e o Search Console.

## Cuidados

- **Nunca apagar nem alterar o arquivo `CNAME`** da raiz do repositório. É ele que informa ao
  GitHub qual é o domínio do site. Sem ele o endereço oficial sai do ar e, enquanto o DNS
  apontar para o GitHub, outra pessoa poderia associar o domínio a outro site.
- **Manter o site publicado no Canva por algumas semanas.** É o que permite voltar atrás.
- O certificado de segurança (HTTPS) é emitido e renovado sozinho pelo GitHub.

## Como voltar atrás

1. GoDaddy → domínio → DNS: deixar um único registro A `@` com `103.169.142.0` (apagar os
   outros três) e trocar o `www` de volta para A `103.169.142.0`.
2. Apagar o arquivo `CNAME` deste repositório (commit na `main`).

A volta leva até 1 hora para valer em toda a internet (TTL dos registros).

## Conferências depois da troca

1. **HTTPS** — conferido em 28/11/2026: `https://hormoniosenutrientes.com.br/` abre com
   cadeado, `https://www.hormoniosenutrientes.com.br/` redireciona para ele e, em GitHub →
   repositório → Settings → Pages, aparecem *DNS check successful* e **Enforce HTTPS** marcado.
   Se um dia o certificado faltar (por exemplo, depois de mexer no DNS):
   - **Primeiro**, em Settings → Pages, clicar em **Check again** ao lado do aviso
     *DNS check unsuccessful*. O GitHub confere o DNS de novo e pede o certificado, sem tirar o
     site do ar. Foi o que resolveu em 28/11/2026: o aviso tinha ficado parado mesmo com o DNS
     já correto e, depois do clique, o cadeado apareceu em cerca de 1 minuto.
   - **Só se isso não bastar**, remover e recadastrar o domínio: pelo site (Settings → Pages →
     *Remove* ao lado do domínio, digitar de novo e salvar) ou por commits (apagar o arquivo
     `CNAME`, esperar a publicação e recriá-lo em seguida). Entre um passo e outro o endereço
     oficial fica fora do ar por 1 a 2 minutos. Em 28/11/2026 esse caminho foi tentado antes,
     por commits, e não trouxe o certificado em 12 minutos.
   - Com o certificado emitido, marcar **Enforce HTTPS**.
2. **Google Search Console**:
   - **Inspeção de URL** → `https://hormoniosenutrientes.com.br/` → *Testar URL publicada* →
     conferir que o HTML já traz o texto do site → **Solicitar indexação**. Repetir para as
     páginas novas (Santos, Praia Grande, bioimpedância, telemedicina, emagrecimento, guia).
   - **Sitemaps** → enviar `https://hormoniosenutrientes.com.br/sitemap.xml`.
   - **Indexação → Páginas → "Excluída pela tag noindex"** → *Validar correção*.
3. **Proteção do domínio no GitHub** (recomendado): no perfil → Settings → Pages →
   *Add a domain*, verificar `hormoniosenutrientes.com.br` com o registro TXT indicado. Isso
   impede que outra conta use o domínio.

## Fora do site

1. Colocar `https://hormoniosenutrientes.com.br/` na bio do Instagram e nos perfis em
   diretórios médicos e no LinkedIn, sempre com os mesmos telefones e endereços do site.
2. Depois que os perfis estiverem certos, incluir os endereços deles em `sameAs`
   (`tools/build.py`, função `node_person`).

**Google Maps fica fora do roteiro:** em 28/11/2026 o Dr. David decidiu não ter Perfil da
Empresa no Google. Não criar, editar nem sugerir perfil lá.
