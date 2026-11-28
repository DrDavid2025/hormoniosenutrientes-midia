#!/usr/bin/env python3
"""Gera o site estático de hormoniosenutrientes.com.br.

Uso:  python3 tools/build.py            (na raiz do repositório, depois de `npm install`)

Lê os modelos em src/ e escreve, na raiz do repositório, os arquivos publicados
pelo GitHub Pages: index.html, uma pasta por página, assets/css/site.css,
assets/js/site.js, sitemap.xml, robots.txt, site.webmanifest e 404.html.

Dependências: Python 3 com Jinja2 (`pip install jinja2`) e Node (Tailwind CSS via npx).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
IMG = json.loads((SRC / "img" / "manifest.json").read_text(encoding="utf-8"))
ORIGIN = SITE["origin"]
TODAY = dt.date.today().isoformat()

# --------------------------------------------------------------------------- links

def wa_url(message: str) -> str:
    return f"https://wa.me/{SITE['whatsapp']['number']}?text=" + quote(message, safe="!.()")


def maps_url(query: str) -> str:
    return "https://www.google.com/maps/search/?api=1&query=" + quote(query, safe=".")


WA = {key: wa_url(msg) for key, msg in SITE["whatsapp"]["messages"].items()}
MAPS = {key: maps_url(loc["maps_query"]) for key, loc in SITE["locations"].items()}
F = SITE["faq"]
L = SITE["locations"]
D = SITE["doctor"]
WHATS = SITE["whatsapp"]["display"]

# --------------------------------------------------------------------------- páginas

PAGES = [
    {
        "key": "home",
        "template": "pages/home.j2",
        "path": "",
        "nav": "Início",
        "title": "Dr. David Brito Jr: Endocrinologia e Nutrologia, Santos e Praia Grande",
        "description": "Endocrinologista (RQE 130.471) e Nutrólogo (RQE 33.420) em Santos, Praia Grande e Telemedicina. Bioimpedância, emagrecimento, diabetes e Projeto 90 Dias.",
        "faq": [F["convenio"], F["levar"], F["duracao"], F["telemedicina"], F["valor"], F["preparo"]],
    },
    {
        "key": "santos",
        "template": "pages/santos.j2",
        "path": "endocrinologista-nutrologo-santos/",
        "nav": "Endocrinologista e Nutrólogo em Santos",
        "crumb": "Santos",
        "title": "Endocrinologista e Nutrólogo em Santos | Dr. David Brito Jr",
        "description": "Consultas de Endocrinologia e Nutrologia no Gonzaga, em Santos, com o Dr. David Brito Jr (CRM-SP 112.166). Bioimpedância no local. Agende pelo WhatsApp.",
        "geo_place": "Santos",
        "wa": "santos",
        "faq": [
            {"q": "Onde o Dr. David Brito Jr atende em Santos?",
             "a": f"No bairro do Gonzaga, em dois endereços: Instituto Mendonça Costa ({L['mendonca_costa']['street']}) e Clínica Angiocorpore ({L['angiocorpore']['street']}), esta aos sábados."},
            {"q": "Como agendar uma consulta em Santos?",
             "a": f"No Instituto Mendonça Costa, o agendamento é feito pelo WhatsApp {WHATS} ou pelo telefone {L['mendonca_costa']['phone_display']}. Na Clínica Angiocorpore, o agendamento é direto com a recepção da clínica, pelo telefone {L['angiocorpore']['phone_display']}.",
             "link": ["Agendar pelo WhatsApp", "santos"]},
            F["convenio"], F["levar"], F["duracao"], F["valor"],
        ],
    },
    {
        "key": "praia_grande",
        "template": "pages/praia-grande.j2",
        "path": "endocrinologista-nutrologo-praia-grande/",
        "nav": "Endocrinologista e Nutrólogo em Praia Grande",
        "crumb": "Praia Grande",
        "title": "Endocrinologista e Nutrólogo em Praia Grande | Dr. David Brito Jr",
        "description": "Consultas de Endocrinologia e Nutrologia no Boqueirão, em Praia Grande, com o Dr. David Brito Jr (CRM-SP 112.166). Bioimpedância no consultório.",
        "geo_place": "Praia Grande",
        "wa": "praia_grande",
        "faq": [
            {"q": "Onde fica o consultório em Praia Grande?",
             "a": f"Na {L['praia_grande']['street']}, no bairro Boqueirão, em Praia Grande – SP."},
            {"q": "Como agendar uma consulta em Praia Grande?",
             "a": f"Pelo WhatsApp {WHATS} ou pelo telefone {L['praia_grande']['phone_display']}. A disponibilidade é mediante agendamento.",
             "link": ["Agendar pelo WhatsApp", "praia_grande"]},
            {"q": "A bioimpedância é feita no consultório de Praia Grande?",
             "a": "Sim. O exame é feito no local, durante a consulta."},
            F["convenio"], F["levar"], F["duracao"], F["valor"],
        ],
    },
    {
        "key": "bioimpedancia",
        "template": "pages/bioimpedancia.j2",
        "path": "bioimpedancia/",
        "nav": "Bioimpedância",
        "crumb": "Bioimpedância",
        "title": "Bioimpedância em Santos e Praia Grande | Dr. David Brito Jr",
        "description": "Bioimpedanciometria feita na consulta: massa muscular, gordura corporal e visceral, água e taxa metabólica basal. Veja o preparo e onde fazer o exame.",
        "wa": "bioimpedancia",
        "faq": [
            F["preparo"],
            {"q": "O exame de bioimpedância dói ou demora?",
             "a": "Não. É um exame rápido e indolor, feito na própria consulta."},
            {"q": "Onde é feita a bioimpedância?",
             "a": "No Consultório Praia Grande, no Boqueirão, e no Instituto Mendonça Costa, no Gonzaga, em Santos. Nos dois endereços o exame é feito no local."},
            {"q": "Dá para fazer bioimpedância na consulta por telemedicina?",
             "a": "Não há bioimpedância durante a consulta remota. Na telemedicina, a avaliação é adaptada à distância, e outras informações clínicas orientam o acompanhamento."},
        ],
    },
    {
        "key": "telemedicina",
        "template": "pages/telemedicina.j2",
        "path": "telemedicina/",
        "nav": "Telemedicina",
        "crumb": "Telemedicina",
        "title": "Endocrinologista e Nutrólogo Online | Dr. David Brito Jr",
        "description": "Consulta por vídeo com endocrinologista e nutrólogo para todo o Brasil. Envio prévio de exames e receita digital quando indicada. Agende pelo WhatsApp.",
        "geo_place": "Brasil",
        "wa": "telemedicina",
        "faq": [
            F["telemedicina"],
            {"q": "A receita da consulta on-line vale na minha cidade?",
             "a": "Quando indicada, a receita digital é válida em todo o Brasil."},
            {"q": "O que devo ter em mãos na consulta on-line?",
             "a": "Exames recentes que você tiver, a lista de medicamentos e suplementos em uso e, se possível, o questionário já preenchido."},
            F["duracao"], F["valor"],
        ],
    },
    {
        "key": "emagrecimento",
        "template": "pages/emagrecimento.j2",
        "path": "emagrecimento-e-obesidade/",
        "nav": "Emagrecimento e obesidade",
        "crumb": "Emagrecimento e obesidade",
        "title": "Tratamento da Obesidade e Emagrecimento | Dr. David Brito Jr",
        "description": "Tratamento individualizado para emagrecimento e obesidade em Santos, Praia Grande e telemedicina: composição corporal, nutroterapia e Projeto 90 Dias.",
        "wa": "emagrecimento",
        "faq": [
            {"q": "Preciso chegar ao \"peso ideal\" para ter benefícios?",
             "a": "Não. Em pessoas com excesso de peso, perder de 5% a 10% do peso costuma já melhorar glicemia, pressão arterial e colesterol."},
            {"q": "O tratamento sempre inclui medicamento?",
             "a": "Não. O tratamento é individualizado, com orientação alimentar e mudança de estilo de vida. As terapias farmacológicas entram quando indicadas, após avaliação médica."},
            {"q": "Por que o acompanhamento é organizado em ciclos de 90 dias?",
             "a": "É o intervalo médio em que costumamos conseguir comparar, com dados, a evolução de exames, composição corporal e sintomas: no controle do diabetes, nas deficiências nutricionais e no peso."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "guia",
        "template": "pages/guia.j2",
        "path": "medicamentos-antiobesidade/",
        "nav": "Guia: medicamentos antiobesidade",
        "crumb": "Medicamentos antiobesidade",
        "title": "Medicamentos antiobesidade: guia educativo | Dr. David Brito Jr",
        "description": "Como os medicamentos antiobesidade agem no corpo, para quem são indicados e como preservar a massa muscular. Guia educativo de um endocrinologista.",
        "faq": [],
    },
    {
        "key": "privacidade",
        "template": "pages/privacidade.j2",
        "path": "politica-de-privacidade/",
        "nav": "Política de Privacidade (LGPD)",
        "crumb": "Política de Privacidade",
        "title": "Política de Privacidade (LGPD) | Dr. David Brito Jr",
        "description": "Como o site do Dr. David Brito Jr trata dados pessoais, de acordo com a LGPD.",
        "footer": False,
        "faq": [],
    },
]

# --------------------------------------------------------------------------- dados estruturados (schema.org)

DOCTOR_ID = f"{ORIGIN}/#dr-david-brito-jr"
WEBSITE_ID = f"{ORIGIN}/#website"
PHOTO = f"{ORIGIN}/assets/img/dr-david-brito-jr-endocrinologista-nutrologo-900.jpg"
SPECIALTIES = ["https://schema.org/Endocrine", "https://schema.org/DietNutrition"]
LOCATION_PAGE = {
    "praia_grande": "endocrinologista-nutrologo-praia-grande/",
    "mendonca_costa": "endocrinologista-nutrologo-santos/",
    "angiocorpore": "endocrinologista-nutrologo-santos/",
}


def location_id(key: str) -> str:
    return f"{ORIGIN}/{LOCATION_PAGE[key]}#{L[key]['id']}"


def phone_intl(tel: str) -> str:
    # +551334739109 -> +55-13-3473-9109 ; +5513996655999 -> +55-13-99665-5999
    digits = tel.lstrip("+")
    cc, area, rest = digits[:2], digits[2:4], digits[4:]
    return f"+{cc}-{area}-{rest[:-4]}-{rest[-4:]}"


def node_person() -> dict:
    return {
        "@type": "Person",
        "@id": DOCTOR_ID,
        "name": "David Brito Jr",
        "honorificPrefix": "Dr.",
        "alternateName": [D["name"], D["full_name"]],
        "jobTitle": "Médico endocrinologista e nutrólogo",
        "description": "Médico com Registro de Qualificação de Especialista em Endocrinologia e Metabologia e em Nutrologia. Atende em Santos, Praia Grande e por telemedicina.",
        "url": f"{ORIGIN}/",
        "image": {"@type": "ImageObject", "url": PHOTO, "width": 900, "height": 865},
        "sameAs": [D["instagram_url"]],
        "knowsLanguage": "pt-BR",
        "knowsAbout": [
            "Endocrinologia e Metabologia", "Nutrologia", "Obesidade", "Emagrecimento",
            "Diabetes mellitus", "Pré-diabetes", "Colesterol e triglicerídeos",
            "Bioimpedanciometria", "Composição corporal", "Nutroterapia",
        ],
        "identifier": {"@type": "PropertyValue", "propertyID": "CRM-SP", "value": D["crm_number"]},
        "hasCredential": [
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Registro profissional",
             "name": D["crm"],
             "recognizedBy": {"@type": "Organization", "name": "Conselho Regional de Medicina do Estado de São Paulo (CREMESP)"}},
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Registro de Qualificação de Especialista",
             "name": f"{D['rqe_endo']} – Endocrinologia e Metabologia"},
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Registro de Qualificação de Especialista",
             "name": f"{D['rqe_nutro']} – Nutrologia"},
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Formação complementar",
             "name": "Preceptorship in Obesity Medicine and Nutrition",
             "recognizedBy": {"@type": "Organization", "name": "Massachusetts General Hospital"}},
        ],
        "memberOf": [
            {"@type": "Organization", "name": "Sociedade Brasileira de Endocrinologia e Metabologia (SBEM)"},
            {"@type": "Organization", "name": "Associação Brasileira de Nutrologia (ABRAN)"},
        ],
        "workLocation": [{"@id": location_id(k)} for k in L],
    }


def node_website() -> dict:
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": f"{ORIGIN}/",
        "name": SITE["site_name"],
        "alternateName": ["Dr. David Brito Jr", "Hormônios e Nutrientes"],
        "inLanguage": "pt-BR",
        "publisher": {"@id": DOCTOR_ID},
    }


def node_location(key: str) -> dict:
    loc = L[key]
    node = {
        "@type": "Physician",
        "@id": location_id(key),
        "name": f"Dr. David Brito Jr – Endocrinologia e Nutrologia – {loc['name']}",
        "description": f"Consultas de Endocrinologia e Metabologia e de Nutrologia com o Dr. David Brito Jr ({D['crm']}) em {loc['city']} – SP.",
        "url": f"{ORIGIN}/{LOCATION_PAGE[key]}",
        "image": PHOTO,
        "telephone": phone_intl(loc["phone_tel"]),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": loc["street"],
            "addressLocality": loc["city"],
            "addressRegion": loc["state"],
            "postalCode": loc["postal_code"],
            "addressCountry": "BR",
        },
        "hasMap": MAPS[key],
        "medicalSpecialty": SPECIALTIES,
        "areaServed": [{"@type": "City", "name": loc["city"]}],
        "employee": {"@id": DOCTOR_ID},
    }
    if loc["whatsapp_message"]:
        node["contactPoint"] = {
            "@type": "ContactPoint",
            "contactType": "Agendamento de consultas (WhatsApp)",
            "telephone": phone_intl(SITE["whatsapp"]["tel"]),
            "url": WA[loc["whatsapp_message"]],
            "availableLanguage": "pt-BR",
        }
    if loc["bio"]:
        node["availableService"] = {"@type": "MedicalTest", "name": "Bioimpedanciometria (avaliação da composição corporal)"}
    return node


def node_breadcrumb(page: dict) -> dict:
    return {
        "@type": "BreadcrumbList",
        "@id": f"{page['url']}#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{ORIGIN}/"},
            {"@type": "ListItem", "position": 2, "name": page["crumb"], "item": page["url"]},
        ],
    }


def node_webpage(page: dict) -> dict:
    types = ["WebPage"]
    node = {
        "@id": f"{page['url']}#webpage",
        "url": page["url"],
        "name": page["title"],
        "description": page["description"],
        "inLanguage": "pt-BR",
        "isPartOf": {"@id": WEBSITE_ID},
        "about": {"@id": DOCTOR_ID},
        "primaryImageOfPage": {"@type": "ImageObject", "url": PHOTO},
        "dateModified": page["lastmod"],
    }
    if page["key"] in ("guia", "emagrecimento", "bioimpedancia"):
        types = ["MedicalWebPage"]
        node["author"] = {"@id": DOCTOR_ID}
        node["reviewedBy"] = {"@id": DOCTOR_ID}
        node["audience"] = {"@type": "Patient"}
        if page["key"] in ("guia", "emagrecimento"):
            node["about"] = {"@type": "MedicalCondition", "name": "Obesidade"}
        else:
            node["about"] = {"@type": "MedicalTest", "name": "Bioimpedanciometria"}
    if page.get("crumb"):
        node["breadcrumb"] = {"@id": f"{page['url']}#breadcrumb"}
    if page["faq"]:
        types.append("FAQPage")
        node["mainEntity"] = [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in page["faq"]
        ]
    node = {"@type": types if len(types) > 1 else types[0], **node}
    return node


def jsonld(page: dict) -> str:
    graph = [node_webpage(page), node_website(), node_person()]
    if page.get("crumb"):
        graph.append(node_breadcrumb(page))
    if page["key"] == "home":
        graph += [node_location(k) for k in L]
    elif page["key"] == "santos":
        graph += [node_location("mendonca_costa"), node_location("angiocorpore")]
    elif page["key"] == "praia_grande":
        graph.append(node_location("praia_grande"))
    elif page["key"] == "bioimpedancia":
        graph += [node_location("praia_grande"), node_location("mendonca_costa")]
    data = {"@context": "https://schema.org", "@graph": graph}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")


# --------------------------------------------------------------------------- construção

def run(cmd: list[str]) -> None:
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        sys.stderr.write(result.stdout + result.stderr)
        raise SystemExit(f"falhou: {' '.join(cmd)}")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def main() -> None:
    # CSS (Tailwind) e JS
    (ROOT / "assets/css").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets/js").mkdir(parents=True, exist_ok=True)
    run(["npx", "tailwindcss", "-c", "tailwind.config.js", "-i", "src/css/site.css", "-o", "assets/css/site.css", "--minify"])
    shutil.copyfile(SRC / "js/site.js", ROOT / "assets/js/site.js")
    css_version, js_version = digest(ROOT / "assets/css/site.css"), digest(ROOT / "assets/js/site.js")
    # O CSS vai embutido em cada página (uma requisição a menos antes de o conteúdo aparecer).
    css_text = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")

    env = Environment(
        loader=FileSystemLoader(SRC),
        autoescape=select_autoescape(enabled_extensions=("j2",), default=True),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    footer_pages = [p for p in PAGES if p.get("footer", True)]

    # data da última alteração real de cada página (para o sitemap)
    lastmod_file = SRC / "lastmod.json"
    lastmod = json.loads(lastmod_file.read_text()) if lastmod_file.exists() else {}

    def render(page: dict) -> str:
        depth = page["path"].count("/")
        root = "../" * depth
        ctx = dict(site=SITE, img=IMG, wa=WA, maps=MAPS, page=page, root=root, home=root,
                   css_version=css_version, js_version=js_version, footer_pages=footer_pages,
                   jsonld=jsonld(page), inline_css=css_text.replace("../fonts/", f"{root}assets/fonts/"))
        return env.get_template(page["template"]).render(**ctx)

    for page in PAGES:
        page.setdefault("wa", None)
        page.setdefault("geo_place", None)
        page.setdefault("og_title", None)
        page.setdefault("robots", None)
        page["url"] = f"{ORIGIN}/{page['path']}"
        # 1ª passada com data provisória só para medir se o conteúdo mudou
        page["lastmod"] = "0000-00-00"
        stable = re.sub(r"\?v=[0-9a-f]+", "", render(page))  # ignora a versão do JS
        stable = re.sub(r"<style>.*?</style>", "", stable, flags=re.S)  # e o CSS embutido
        fingerprint = hashlib.sha256(stable.encode("utf-8")).hexdigest()[:16]
        record = lastmod.get(page["path"] or "/", {})
        if record.get("hash") != fingerprint:
            record = {"hash": fingerprint, "date": TODAY}
        lastmod[page["path"] or "/"] = record
        page["lastmod"] = record["date"]
        html = render(page)
        out = ROOT / page["path"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        print(f"{page['path'] or '/':45} {len(html.encode('utf-8')) / 1024:6.1f} KB  título {len(page['title'])} car. · descrição {len(page['description'])} car.")
    lastmod_file.write_text(json.dumps(lastmod, indent=1, ensure_ascii=False) + "\n")

    # página de erro (endereços absolutos, pois é servida em qualquer caminho)
    not_found = {
        "key": "404", "template": "pages/404.j2", "path": "404.html", "title": "Página não encontrada | Dr. David Brito Jr",
        "description": "A página procurada não existe ou mudou de endereço.", "url": f"{ORIGIN}/404.html",
        "wa": None, "geo_place": None, "og_title": None, "robots": "noindex, follow", "faq": [], "lastmod": TODAY,
    }
    # CSS embutido: a página de erro funciona em qualquer endereço, mesmo fora do domínio oficial
    inline_css = css_text.replace("../fonts/", f"{ORIGIN}/assets/fonts/")
    ctx = dict(site=SITE, img=IMG, wa=WA, maps=MAPS, page=not_found, root=f"{ORIGIN}/", home=f"{ORIGIN}/",
               css_version=css_version, js_version=js_version, footer_pages=footer_pages, jsonld="{}",
               inline_css=inline_css)
    (ROOT / "404.html").write_text(env.get_template("pages/404.j2").render(**ctx), encoding="utf-8")

    # sitemap, robots e manifesto
    urls = "\n".join(
        f"  <url>\n    <loc>{p['url']}</loc>\n    <lastmod>{p['lastmod']}</lastmod>\n  </url>" for p in PAGES
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "\n</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "# hormoniosenutrientes.com.br\nUser-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /tools/\n\n"
        f"Sitemap: {ORIGIN}/sitemap.xml\n", encoding="utf-8")
    manifest = {
        "name": SITE["site_name"],
        "short_name": "Dr. David Brito Jr",
        "lang": "pt-BR",
        "start_url": "./",
        "display": "browser",
        "background_color": "#F7F4EE",
        "theme_color": "#2C3A66",
        "icons": [
            {"src": "assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "assets/img/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"CSS {(ROOT / 'assets/css/site.css').stat().st_size / 1024:.1f} KB · JS {(ROOT / 'assets/js/site.js').stat().st_size / 1024:.1f} KB · {len(PAGES)} páginas")


if __name__ == "__main__":
    main()
