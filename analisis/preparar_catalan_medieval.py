"""Extrae el texto de dos obras en catalán medieval descargadas de Viquitexts (Wikisource catalana).

  - *Curial e Güelfa* (anónimo, h. 1435-1462), edición de A. Rubió y Lluch (Barcelona, 1901): libros I-III,
    sin las «Observacions preliminars» ni las «Notes i errates» del editor.
  - Ramon Muntaner, *Crònica* (1325-1328), edición de K. Lanz (Stuttgart, 1844): páginas 37-586 del facsímil
    (prólogo y capítulos I-CCXCVIII), sin la portada, el índice ni el prefacio en alemán («Vorrede»).

Originales en datos/referencia/, con las páginas en orden de lectura y una línea de separación con el título
y la revisión de cada página: para Curial, el HTML que devuelve la API de Viquitexts (action=parse); para
Muntaner, el wikitexto de las páginas del facsímil (espacio «Pàgina:»), porque la API limita el número de
peticiones. Aquí se quitan estilos, comentarios, números de página, notas y llamadas a notas del editor,
tablas, rótulos «CAPITOL ...» y cifras; la letra capital ilustrada de Curial se recupera de su texto
alternativo y, en las plantillas de corrección y de palabra partida entre páginas, se toma la forma completa.
La ortografía es la de las ediciones (sin apóstrofos: «lamor», «sen»).

Uso:  python3 -I analisis/preparar_catalan_medieval.py <carpeta_proyecto>
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"
SEP = re.compile(r"^<!-- PAGINA: .* -->$", re.M)


def texto(h):
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    h = re.sub(r"<style.*?</style>", "", h, flags=re.S)
    i = h.find('class="pagenum"')                      # empieza el texto transcluido (sin cabecera)
    h = h[h.rfind("<", 0, i):] if i >= 0 else h
    h = re.sub(r'<div class="[^"]*noprint[^"]*".*?</div>', "", h, flags=re.S)
    h = re.sub(r"\(\s*<sup>.*?</sup>\s*\)|<sup>.*?</sup>", "", h, flags=re.S)   # llamadas a notas
    h = re.sub(r'<img [^>]*alt="([A-ZÇ])"[^>]*>', r"\1", h)                       # capital ilustrada
    h = re.sub(r"</?(p|div|br|h\d|li|tr|table|figure)\b[^>]*>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", "", h))
    t = re.sub(r"\bCAPITOL\s+[IVXLC]+\s*\.", " ", t)
    t = re.sub(r"[0-9]+", " ", t)
    return t


def wikitexto(w):
    w = re.sub(r"<noinclude>.*?</noinclude>", "", w, flags=re.S)
    w = re.sub(r"<ref[^>/]*>.*?</ref>|<ref[^>]*/>|<references\s*/>", "", w, flags=re.S)
    w = re.sub(r"^\{\|.*?^\|\}", "", w, flags=re.S | re.M)                     # tablas
    while True:                                                                  # plantillas, de dentro afuera
        m = re.search(r"\{\{([^{}]*)\}\}", w)
        if not m:
            break
        partes = m.group(1).split("|")
        nombre, args = partes[0].strip().lower(), [a for a in partes[1:] if "=" not in a]
        if nombre in ("pt", "corr"):
            rep = args[1] if len(args) > 1 else ""
        elif nombre in ("gap", "nop", "np", "línia"):
            rep = " "
        else:
            rep = args[0] if args else ""
        w = w[:m.start()] + rep + w[m.end():]
    w = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]", r"\1", w)                     # enlaces: texto visible
    w = re.sub(r"<(br|center|/center|p|/p|div|/div|poem|/poem)\b[^>]*>", "\n", w)
    w = re.sub(r"<[^>]+>", "", w).replace("''", "")
    w = re.sub(r"\bCAPITOL\s+[IVXLC]+\s*\.", " ", w)
    return re.sub(r"[0-9]+", " ", html.unescape(w))


def unir(nombre):
    partes = SEP.split((REF / nombre).read_text(encoding="utf-8"))
    f = wikitexto if nombre.endswith(".txt") else texto
    return "\n".join(f(p) for p in partes if p.strip())


for salida, fuente in (("curial_texto.txt", "viquitexts_ca_curial_guelfa.html"),
                       ("muntaner_texto.txt", "viquitexts_ca_muntaner_cronica_pagines.txt")):
    t = unir(fuente)
    lineas = [re.sub(r"[ \t]+", " ", l).strip() for l in t.splitlines()]
    t = "\n".join(l for l in lineas if l)
    (DER / salida).write_text("*** START derivado\n" + t + "\n*** END derivado\n", encoding="utf-8")
    pal = re.findall(r"[^\W\d_]+", t.lower())
    print(salida, len(pal), "palabras; empieza:", " ".join(pal[:8]))
