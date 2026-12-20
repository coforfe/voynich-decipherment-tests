"""Extrae el texto medieval de las dos ediciones de Gutenberg en alemán medieval.

  - Ackermann (Knieschek, 1877): desde la rúbrica «In dem buchlein» hasta el «Amen» final del
    capítulo 34, sin el aparato crítico (líneas sangradas con 5 espacios), las marcas de línea
    [Z. n], las llamadas a nota [n] ni los títulos de capítulo.
  - Nibelunge liet (Simrock, 1892): desde la primera estrofa («Uns ist in alten mæren») hasta
    el final, sin números de estrofa ni títulos de «Âventiure».

Las ligaduras æ y œ se escriben ae y oe. Los archivos resultantes conservan las marcas
«*** START / *** END» para que los lea `hipotesis_sin_significado.leer_texto`.

Uso:  python3 -I analisis/preparar_aleman_medieval.py <carpeta_proyecto>
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"


def ligaduras(t):
    return t.replace("æ", "ae").replace("Æ", "Ae").replace("œ", "oe").replace("Œ", "Oe")


def ackermann():
    lineas = (REF / "pg47465_gmh_ackermann.txt").read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.startswith("_In dem buchlein"))
    fin = next(i for i, l in enumerate(lineas) if l.strip() == "ABHANDLUNG.")
    out = []
    for l in lineas[ini:fin]:
        if l.startswith("     "):                 # aparato crítico
            continue
        if re.fullmatch(r"\s*_(Des|Hie|Der)[^_]*capitel\._\s*", l):
            continue
        l = re.sub(r"\[Z\. \d+\]", " ", l)
        l = re.sub(r"\[\d+\]", "", l)
        out.append(l.replace("_", ""))
    return out


def nibelunge():
    lineas = (REF / "pg48888_gmh_nibelunge.txt").read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if "Uns ist in alten" in l)
    fin = next(i for i, l in enumerate(lineas) if l.startswith("*** END"))
    out = []
    for l in lineas[ini:fin]:
        if "ventiure" in l and not l.startswith("  ") or l.strip().startswith(("Âventiure", "Aventiure")):
            continue
        out.append(re.sub(r"\s+(A\.)?\d+\s*$", "", l).replace("~", ""))
    return out


for nombre, f in (("ackermann_texto.txt", ackermann), ("nibelunge_texto.txt", nibelunge)):
    texto = ligaduras("\n".join(f()))
    (DER / nombre).write_text("*** START derivado\n" + texto + "\n*** END derivado\n", encoding="utf-8")
    print(nombre, len(re.findall(r"\w+", texto)), "palabras")
