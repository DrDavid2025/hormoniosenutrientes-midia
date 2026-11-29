#!/usr/bin/env python3
"""Confere o site gerado antes de publicar.  Uso: python3 tools/check.py

Verifica, em cada página publicada: título, descrição, canonical, um único <h1>,
ausência de "noindex", dados estruturados válidos e iguais ao texto visível,
links internos e âncoras, imagens com texto alternativo e medidas, e ausência de
recursos de terceiros (fontes, scripts, imagens externas).
Requer: pip install beautifulsoup4
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = json.loads((ROOT / "src/site.json").read_text(encoding="utf-8"))["origin"]
errors: list[str] = []
warnings: list[str] = []


def err(page: str, msg: str) -> None:
    errors.append(f"[{page}] {msg}")


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


pages = sorted(p for p in ROOT.glob("**/index.html") if "node_modules" not in p.parts and "src" not in p.parts)
sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
sitemap_urls = set(re.findall(r"<loc>(.*?)</loc>", sitemap))
soups = {p: BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser") for p in pages}
titles, descriptions = {}, {}

for path, soup in soups.items():
    rel = path.parent.relative_to(ROOT).as_posix()
    rel = "" if rel == "." else rel + "/"
    name = "/" + rel
    url = f"{ORIGIN}/{rel}"

    # --- cabeçalho
    title = norm(soup.title.string if soup.title else "")
    desc = soup.find("meta", attrs={"name": "description"})
    desc = norm(desc["content"]) if desc else ""
    if not title:
        err(name, "sem <title>")
    if not 50 <= len(desc) <= 160:
        err(name, f"descrição com {len(desc)} caracteres (ideal: 50 a 160)") if name != "/politica-de-privacidade/" else None
    if len(title) > 70:
        err(name, f"título com {len(title)} caracteres")
    titles.setdefault(title, []).append(name)
    descriptions.setdefault(desc, []).append(name)
    canonical = soup.find("link", rel="canonical")
    if not canonical or canonical.get("href") != url:
        err(name, f"canonical incorreto: {canonical.get('href') if canonical else None} (esperado {url})")
    robots = soup.find("meta", attrs={"name": "robots"})
    if robots is None or "noindex" in robots.get("content", "").lower() or "index" not in robots.get("content", ""):
        err(name, "meta robots ausente ou com noindex")
    if soup.html.get("lang") != "pt-BR":
        err(name, "atributo lang diferente de pt-BR")
    for prop in ("og:title", "og:description", "og:url", "og:image"):
        if not soup.find("meta", property=prop):
            err(name, f"falta {prop}")
    if url not in sitemap_urls:
        err(name, "página fora do sitemap.xml")

    # --- conteúdo
    h1 = soup.find_all("h1")
    if len(h1) != 1:
        err(name, f"{len(h1)} elementos <h1> (deve haver exatamente 1)")
    levels = [int(h.name[1]) for h in soup.find_all(re.compile(r"^h[1-6]$"))]
    for a, b in zip(levels, levels[1:]):
        if b - a > 1:
            err(name, f"salto de título h{a} → h{b}")
            break
    if len(norm(soup.find("main").get_text(" "))) < 600:
        err(name, "pouco texto no <main>")
    if soup.find("iframe"):
        err(name, "há <iframe> na página")

    # --- imagens
    for img in soup.find_all("img"):
        if not img.get("alt"):
            err(name, f"imagem sem alt: {img.get('src')}")
        if not (img.get("width") and img.get("height")):
            err(name, f"imagem sem width/height: {img.get('src')}")

    # --- recursos e links
    for tag, attr in (("img", "src"), ("script", "src"), ("link", "href"), ("source", "src"), ("video", "poster"), ("a", "href")):
        for el in soup.find_all(tag):
            ref = el.get(attr)
            if not ref:
                continue
            if tag == "link" and "canonical" in (el.get("rel") or []):
                continue
            parsed = urlparse(ref)
            if parsed.scheme in ("http", "https"):
                if tag != "a":
                    err(name, f"recurso externo em <{tag}>: {ref}")
                continue
            if parsed.scheme in ("tel", "mailto"):
                continue
            target_path = unquote(parsed.path)
            if target_path:
                target = (path.parent / target_path).resolve()
                if target.is_dir():
                    target = target / "index.html"
                if not target.exists():
                    err(name, f"link quebrado: {ref}")
                    continue
            else:
                target = path
            if parsed.fragment and target.suffix == ".html":
                other = soups.get(target) or BeautifulSoup(target.read_text(encoding="utf-8"), "html.parser")
                if not other.find(id=parsed.fragment):
                    err(name, f"âncora inexistente: {ref}")
    for el in soup.find_all(["source", "img"]):
        for candidate in (el.get("srcset") or "").split(","):
            ref = candidate.strip().split(" ")[0]
            if ref and not (path.parent / ref).resolve().exists():
                err(name, f"imagem do srcset não encontrada: {ref}")
    for a in soup.find_all("a", target="_blank"):
        if "noopener" not in (a.get("rel") or []):
            err(name, f"link externo sem rel=noopener: {a.get('href')}")

    # --- dados estruturados
    blocks = soup.find_all("script", type="application/ld+json")
    if len(blocks) != 1:
        err(name, f"{len(blocks)} blocos JSON-LD")
        continue
    try:
        data = json.loads(blocks[0].string)
    except json.JSONDecodeError as exc:
        err(name, f"JSON-LD inválido: {exc}")
        continue
    graph = data.get("@graph", [])
    ids = [n.get("@id") for n in graph if n.get("@id")]
    if len(ids) != len(set(ids)):
        err(name, "JSON-LD com @id repetido")
    known = set(ids)

    def refs(node):
        if isinstance(node, dict):
            if set(node.keys()) == {"@id"}:
                yield node["@id"]
            for value in node.values():
                yield from refs(value)
        elif isinstance(node, list):
            for item in node:
                yield from refs(item)

    for ref in set(refs(graph)):
        local = ref.startswith(url + "#")
        if ref not in known and local:
            err(name, f"JSON-LD aponta para @id inexistente: {ref}")
    visible_q = [norm(s.get_text(" ")) for s in soup.select(".faq summary")]
    visible_a = [norm(d.find("p").get_text(" ")) for d in soup.select(".faq details")]
    faq_nodes = [n for n in graph if "FAQPage" in (n.get("@type") if isinstance(n.get("@type"), list) else [n.get("@type")])]
    marked = faq_nodes[0]["mainEntity"] if faq_nodes else []
    if [norm(q["name"]) for q in marked] != visible_q:
        err(name, "perguntas do JSON-LD diferentes das perguntas visíveis")
    if [norm(q["acceptedAnswer"]["text"]) for q in marked] != visible_a:
        err(name, "respostas do JSON-LD diferentes das respostas visíveis")

    # --- vocabulário preferido (usar "nutroterapia")
    text = norm(soup.find("main").get_text(" ")).lower()
    for banned in ("dieta", "plano alimentar"):
        if banned in text:
            err(name, f'termo a evitar no texto: "{banned}"')

for label, groups in (("título", titles), ("descrição", descriptions)):
    for value, where in groups.items():
        if len(where) > 1:
            errors.append(f"{label} repetido em {where}: {value[:60]}")

# --- arquivos gerais
robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
if f"Sitemap: {ORIGIN}/sitemap.xml" not in robots:
    errors.append("robots.txt sem a linha do sitemap")
if re.search(r"^Disallow:\s*/\s*$", robots, flags=re.M):
    errors.append("robots.txt bloqueia o site inteiro")
if len(sitemap_urls) != len(pages):
    errors.append(f"sitemap com {len(sitemap_urls)} URLs para {len(pages)} páginas")
for required in ("favicon.ico", "favicon.svg", "apple-touch-icon.png", "site.webmanifest", "404.html", ".nojekyll",
                 "assets/img/og-dr-david-brito-jr.jpg", "video/faixa-na-sua-rotina-v2.mp4", "video/faixa-poster.jpg"):
    if not (ROOT / required).exists():
        errors.append(f"arquivo ausente: {required}")
cname = ROOT / "CNAME"
if not cname.exists() or cname.read_text(encoding="utf-8").strip() != ORIGIN.split("//", 1)[1]:
    errors.append("arquivo CNAME ausente ou diferente do domínio oficial (não apagar nem alterar)")
for html in ROOT.glob("**/*.html"):
    if "node_modules" in html.parts or "src" in html.parts or html.name == "404.html":
        continue
    if "noindex" in html.read_text(encoding="utf-8").lower():
        errors.append(f'"noindex" encontrado em {html.relative_to(ROOT)}')

print(f"{len(pages)} páginas conferidas · {len(errors)} erro(s)")
for line in errors:
    print("  ERRO:", line)
sys.exit(1 if errors else 0)
