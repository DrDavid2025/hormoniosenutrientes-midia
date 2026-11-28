#!/usr/bin/env python3
"""Gera o favicon (monograma "DB") em SVG, PNG e ICO a partir da fonte Fraunces.

Requer: fonttools, brotli, pillow e o Chrome/sharp para rasterizar (usa sharp via node).
Uso: python3 tools/build_icons.py
"""
from pathlib import Path
import subprocess, json
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = Path(__file__).resolve().parent.parent
NAVY, CREAM = "#2C3A66", "#F7F4EE"
src = ROOT / "node_modules/@fontsource-variable/fraunces/files/fraunces-latin-full-normal.woff2"
font = instancer.instantiateVariableFont(TTFont(src), {"opsz": 72, "SOFT": 0, "WONK": 0, "wght": 600})
gs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]

def layout(text, tracking):
    x, items = 0, []
    for ch in text:
        g = cmap[ord(ch)]
        items.append((g, x))
        x += hmtx[g][0] + tracking
    return items, x - tracking

def paths(text, size, cx, cy, tracking=-40):
    items, width = layout(text, tracking)
    # limites reais do desenho
    bp = BoundsPen(gs)
    for g, x in items:
        gs[g].draw(TransformPen(bp, (1, 0, 0, 1, x, 0)))
    xmin, ymin, xmax, ymax = bp.bounds
    scale = size / (ymax - ymin)
    tx = cx - (xmin + xmax) / 2 * scale
    ty = cy + (ymin + ymax) / 2 * scale
    out = []
    for g, x in items:
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (scale, 0, 0, -scale, tx + x * scale, ty)))
        out.append(pen.getCommands())
    return " ".join(out), (xmax - xmin) * scale

def svg(size=512, radius=112, text="DB", cap=210, maskable=False):
    d, w = paths(text, cap, size / 2, size / 2)
    rx = 0 if maskable else radius
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
            f'<rect width="{size}" height="{size}" rx="{rx}" fill="{NAVY}"/>'
            f'<path d="{d}" fill="{CREAM}"/></svg>')

(ROOT / "favicon.svg").write_text(svg(), encoding="utf-8")
(ROOT / "src/img/icon-maskable.svg").write_text(svg(cap=170, maskable=True), encoding="utf-8")
# iOS arredonda os cantos sozinho: o ícone da Apple é quadrado, sem transparência
(ROOT / "src/img/icon-square.svg").write_text(svg(cap=210, maskable=True), encoding="utf-8")
# versão simplificada para 16–32 px: letras maiores
(ROOT / "src/img/icon-small.svg").write_text(svg(radius=96, cap=250), encoding="utf-8")

node = r"""
import sharp from 'sharp'; import fs from 'node:fs';
const jobs = JSON.parse(process.argv[2]);
for (const [src, out, size] of jobs) { await sharp(src, { density: 384 }).resize(size, size).png({ compressionLevel: 9 }).toFile(out); }
"""
jobs = [
    ["src/img/icon-square.svg", "apple-touch-icon.png", 180],
    ["favicon.svg", "assets/img/icon-192.png", 192],
    ["favicon.svg", "assets/img/icon-512.png", 512],
    ["src/img/icon-maskable.svg", "assets/img/icon-maskable-512.png", 512],
    ["src/img/icon-small.svg", "src/img/_ico-48.png", 48],
    ["src/img/icon-small.svg", "src/img/_ico-32.png", 32],
    ["src/img/icon-small.svg", "src/img/_ico-16.png", 16],
]
(ROOT / "tools/_icons.mjs").write_text(node)
subprocess.run(["node", "tools/_icons.mjs", json.dumps(jobs)], cwd=ROOT, check=True)
(ROOT / "tools/_icons.mjs").unlink()

from PIL import Image
imgs = [Image.open(ROOT / f"src/img/_ico-{s}.png").convert("RGBA") for s in (48, 32, 16)]
imgs[0].save(ROOT / "favicon.ico", format="ICO", sizes=[(48, 48), (32, 32), (16, 16)], append_images=imgs[1:])
for s in (48, 32, 16):
    (ROOT / f"src/img/_ico-{s}.png").unlink()
print("ícones gerados")
