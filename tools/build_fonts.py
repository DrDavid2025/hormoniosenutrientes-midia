#!/usr/bin/env python3
"""Gera as fontes do site (assets/fonts/*.woff2) a partir dos pacotes Fontsource.

Só precisa ser executado se as fontes mudarem. Requer: npm install (pacotes
@fontsource-variable/*) e `pip install fonttools brotli`.

- Fraunces: eixo óptico fixado em 9 (mesmo desenho usado no site original),
  SOFT 0, WONK 0; peso variável de 400 a 700.
- Fraunces Italic: instância estática 400.
- DM Sans: peso variável de 400 a 700.
Ambas as famílias são distribuídas sob a SIL Open Font License 1.1.
"""
from pathlib import Path
import shutil
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
NM = ROOT / "node_modules" / "@fontsource-variable"
OUT = ROOT / "assets" / "fonts"
OUT.mkdir(parents=True, exist_ok=True)


def make(src: Path, limits: dict, dest: str) -> None:
    font = TTFont(src)
    font = instancer.instantiateVariableFont(font, limits)
    font.flavor = "woff2"
    font.save(OUT / dest)
    print(f"{dest}: {(OUT / dest).stat().st_size / 1024:.1f} KB")


make(NM / "fraunces/files/fraunces-latin-full-normal.woff2",
     {"opsz": 9, "SOFT": 0, "WONK": 0, "wght": (400, 700)}, "fraunces-latin.woff2")
make(NM / "fraunces/files/fraunces-latin-full-italic.woff2",
     {"opsz": 9, "SOFT": 0, "WONK": 0, "wght": 400}, "fraunces-italic-latin.woff2")
make(NM / "dm-sans/files/dm-sans-latin-wght-normal.woff2",
     {"wght": (400, 700)}, "dm-sans-latin.woff2")

for fam in ("fraunces", "dm-sans"):
    lic = NM / fam / "LICENSE"
    if lic.exists():
        shutil.copyfile(lic, OUT / f"LICENSE-{fam}.txt")
        print("licença copiada:", fam)
