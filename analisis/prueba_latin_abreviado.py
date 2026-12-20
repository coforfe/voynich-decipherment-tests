"""Prueba 29: LATÍN MEDIEVAL CON SUS ABREVIATURAS, línea a línea como en el manuscrito.

Hasta aquí, los textos reales eran ediciones modernas: abreviaturas desarrolladas, ortografía normalizada y líneas
cortadas por nosotros. Los copistas de la época abreviaban mucho (ẽ por est, ꝑ por per, q꯬ por que...), y eso acorta
las palabras, reduce el número de signos distintos por palabra y puede crear repeticiones. CREMMA Medii Aevi (HTR-United,
CC BY 4.0) transcribe 18 manuscritos latinos de los siglos XII a XVI de forma grafemática: conserva cada signo de
abreviatura y cada línea del original.

Preparación:
  * solo las líneas normales (DefaultLine) de las zonas de texto principal; fuera márgenes, títulos, iniciales y
    numeración;
  * un signo es una letra con sus marcas (por ejemplo, e con tilde); cada combinación distinta cuenta como un signo;
  * se quitan la puntuación, las cifras y las marcas de párrafo (¶, ⁋), que marcan el principio de párrafo;
  * la inicial separada al principio del verso («A ccedat») se une a su palabra; todo a minúsculas;
  * páginas reales (manuscrito y folio).

Se mide como en las pruebas 17 y 27 con las líneas reales y, para separar el efecto de las líneas, con las mismas
palabras recortadas en líneas como las de Voynich B. Ventanas de 10.000 palabras; aparte, los manuscritos médicos.
Referencia: César (edición moderna) con líneas recortadas.

Uso:  python3 -I analisis/prueba_latin_abreviado.py <carpeta_proyecto>
"""
import csv
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_copiadora_linea as pcl  # noqa: E402
import prueba_generador_bouchard as pgb  # noqa: E402
import prueba_lineas as pl  # noqa: E402

pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
CR = ROOT / "datos" / "raw" / "cremma" / "repo"
SEED = 20261229
N = 10000
PARRAFO = set("¶⁋")
FUERA = set(".:;,/&|#*-+?`\\()0123456789‸¬")
SIGNOS = {}


def signo(g):
    """Un código por combinación (letra + marcas)."""
    if len(g) == 1:
        return g
    if g not in SIGNOS:
        SIGNOS[g] = chr(0xE000 + len(SIGNOS))
    return SIGNOS[g]


def palabra(tok):
    t = unicodedata.normalize("NFD", tok.lower())
    out, g = [], ""
    for c in t:
        if unicodedata.category(c) == "Mn":
            g += c
            continue
        if g:
            out.append(signo(g))
        g = c if c not in FUERA and c not in PARRAFO and not c.isspace() else ""
    if g:
        out.append(signo(g))
    return "".join(out)


def leer_pagina(f):
    s = f.read_text(encoding="utf-8")
    etiqueta = dict(re.findall(r'<OtherTag ID="([^"]*)"[^>]*LABEL="([^"]*)"', s))
    lineas = []
    for bloque in re.finditer(r'<TextBlock([^>]*)>(.*?)</TextBlock>', s, re.S):
        zona = re.search(r'TAGREFS="([^"]*)"', bloque.group(1))
        if zona and etiqueta.get(zona.group(1)) not in (None, "MainZone"):
            continue
        for ln in re.finditer(r'<TextLine([^>]*)>(.*?)</TextLine>', bloque.group(2), re.S):
            tipo = re.search(r'TAGREFS="([^"]*)"', ln.group(1))
            if tipo and etiqueta.get(tipo.group(1)) not in (None, "DefaultLine"):
                continue
            texto = " ".join(re.findall(r'<String[^>]*CONTENT="([^"]*)"', ln.group(2)))
            texto = texto.replace("&amp;", "&").replace("&quot;", '"').replace("&apos;", "'")
            toks = texto.split()
            if len(toks) >= 2 and len(toks[0]) == 1 and toks[0].isupper() and toks[1][:1].islower():
                toks = [toks[0] + toks[1]] + toks[2:]
            ini = any(c in PARRAFO for c in texto[:3])
            ws = [w for w in (palabra(t) for t in toks) if w]
            if ws:
                lineas.append([ini, ws])
    return lineas


def corpus(tipos=None):
    reg = list(csv.DictReader((CR / "data-registry.csv").open(encoding="utf-8")))
    items = []
    for r in reg:
        if tipos and r["Type"] not in tipos:
            continue
        carpeta = CR / r["Folder"]
        for f in sorted(carpeta.glob("*.xml")):
            if "chocomufin" in f.name:
                continue
            lin = leer_pagina(f)
            for k, (ini, ws) in enumerate(lin):
                fin = k + 1 < len(lin) and lin[k + 1][0]
                items.append(((f"{r['Folder']}/{f.stem}", ini, fin), ws))
    return items


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, nombre, items):
        m = pcl.medir(items)
        m["pares_repetidos_pagina_pct"] = pgb.pares_repetidos(items)
        m["cruce_palabras_bits"] = pl.cruce(items, rs_m, lambda w, fin: w)
        m["cruce_letras_bits"] = pl.cruce(items, rs_m, lambda w, fin: w[-1] if fin else w[0])
        m["primera_pareja_letras_bits"] = pl.extremo(items, rs_m, 0)
        m["ultima_pareja_letras_bits"] = pl.extremo(items, rs_m, -1)
        m["signos_distintos"] = len({c for _, L in items for w in L for c in w})
        m["palabras_por_linea"] = sum(len(L) for _, L in items) / len(items)
        filas.append({"tipo": tipo, "texto": nombre, **m})
        print(f"{nombre:44} sig={m['signos_distintos']:3} ppl={m['palabras_por_linea']:4.1f} L={m['long_media']:.2f} "
              f"rep={m['repes_por_mil']:5.1f} h2={m['h2']:.2f} vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} "
              f"fin={m['efecto_final']:.2f} o3={m['orden_en_linea_bits']:+.3f} oc={m['orden_controlado_bits']:+.3f} "
              f"ct={m['contacto_bits']:+.3f} cruce={m['cruce_letras_bits']:+.3f} 1ª={m['primera_pareja_letras_bits']:+.3f} "
              f"últ={m['ultima_pareja_letras_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f}", flush=True)

    for x in "BA":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            anotar("Voynich", f"Voynich {x} #{k + 1}", list(zip(pgs, lin)))

    todos = corpus()
    print("CREMMA:", len(todos), "líneas,", sum(len(L) for _, L in todos), "palabras", flush=True)
    for k, (p, lin, pgs) in enumerate(pe.ventanas(todos, N)):
        anotar("Latín con abreviaturas", f"CREMMA, líneas reales #{k + 1}", list(zip(pgs, lin)))
        pal = [w for L in lin for w in L]
        rec = pe.ventanas(pe.con_paginas(h3.en_lineas(pal)), N - 300, 1)[0]
        anotar("Latín con abreviaturas", f"CREMMA, líneas recortadas #{k + 1}", list(zip(rec[2], rec[1])))
    medicos = corpus({"Medic."})
    print("CREMMA médicos:", len(medicos), "líneas,", sum(len(L) for _, L in medicos), "palabras", flush=True)
    for k, (p, lin, pgs) in enumerate(pe.ventanas(medicos, N)):
        anotar("Latín con abreviaturas", f"CREMMA médicos, líneas reales #{k + 1}", list(zip(pgs, lin)))
    reales = {n: (f, d) for n, f, d in pe.REALES}
    pal = h3.leer_texto(*reales["Latín (César)"])
    sel = pe.ventanas(pe.con_paginas(h3.en_lineas(pal[:N + 50])), N, 1)[0]
    anotar("Lengua real", "Latín (César), edición moderna", list(zip(sel[2], sel[1])))

    with (RES / "prueba_latin_abreviado.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
