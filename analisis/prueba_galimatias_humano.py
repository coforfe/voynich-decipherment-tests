"""Prueba 35: GALIMATÍAS ESCRITO POR PERSONAS.

Gaskell, D. E. y Bowern, C. L. (2022). Gibberish after all? Voynichese is statistically similar to human-produced
samples of meaningless text. CEUR Workshop Proceedings, International Conference on the Voynich Manuscript 2022,
University of Malta. Datos: 38 transcripciones anónimas de textos sin sentido escritos a mano por voluntarios
(licencia MIT modificada, que obliga a citar el artículo), en el repositorio de Naibbe
(figure_utils/gaskell_bowern_2022/data/gibberish_transcriptions).

¿Tiene el galimatías humano los rasgos de secuencia y de línea del Voynich (efecto de inicio y final de línea, letras
de contacto, líneas cerradas, agrupación de palabras parecidas)? Cada texto conserva sus líneas; las líneas en blanco
separan párrafos; cada texto es una «página» (o varias, de 25 líneas), de modo que los barajados de las medidas de
orden y de cruce solo mezclan palabras de la misma persona. Se quitan los signos que no son letras.

Los textos son cortos (79-640 palabras): juntos suman unas 10.000, así que forman una sola ventana que mezcla 38
manos. El vocabulario y la entropía de la mezcla no son los de una persona; por eso se da también la mediana de
algunas medidas texto a texto (las que tienen sentido con unos cientos de palabras).

Con 20-40 líneas por texto, el efecto de inicio y de final de línea sale alto solo por azar (la distancia entre una
muestra pequeña y el resto es grande). Por eso, texto a texto, se da el exceso sobre el mismo cálculo con las palabras
barajadas dentro de cada línea (media de 20), y el Voynich se mide igual en trozos del mismo tamaño (unas 270
palabras, páginas seguidas).

Uso:  python3 -I analisis/prueba_galimatias_humano.py <carpeta_proyecto>
"""
import csv
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pcl, pe, h3 = ec.pcp, ec.pcl, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
GB = ROOT / "datos" / "raw" / "naibbe" / "repo" / "figure_utils" / "gaskell_bowern_2022" / "data" / "gibberish_transcriptions"
SEED = 20261235


def leer(f):
    """[(página, inicio_párrafo, fin_párrafo), palabras] de un texto."""
    lineas, nuevo = [], True
    for crudo in f.read_text(encoding="utf-8").splitlines():
        ws = ["".join(c for c in w.lower() if c.isalpha()) for w in crudo.split()]
        ws = [w for w in ws if w]
        if not ws:
            nuevo = True
            continue
        lineas.append([nuevo, ws])
        nuevo = False
    out = []
    for k, (ini, ws) in enumerate(lineas):
        fin = k + 1 == len(lineas) or lineas[k + 1][0]
        out.append(((f"{f.stem}/{k // 25}", ini, fin), ws))
    return out


def tv(a, b):
    ta, tb = sum(a.values()), sum(b.values())
    return 0.5 * sum(abs(a[k] / ta - b[k] / tb) for k in set(a) | set(b))


def efectos(lineas):
    import collections
    ini = collections.Counter(L[0][0] for L in lineas)
    resto_i = collections.Counter(w[0] for L in lineas for w in L[1:])
    fin = collections.Counter(L[-1][-1] for L in lineas if len(L) >= 2)
    resto_f = collections.Counter(w[-1] for L in lineas if len(L) >= 2 for w in L[:-1])
    return tv(ini, resto_i), tv(fin, resto_f)


def efectos_ajustados(lineas, rs, veces=20):
    lineas = [L for L in lineas if len(L) >= 2]
    ri, rf = efectos(lineas)
    bi = bf = 0.0
    for _ in range(veces):
        x, y = efectos([rs.sample(L, len(L)) for L in lineas])
        bi += x / veces
        bf += y / veces
    return ri - bi, rf - bf


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, nombre, items):
        m = pcp.medir(items, rs_m)
        m["palabras_por_linea"] = sum(len(L) for _, L in items) / len(items)
        filas.append({"tipo": tipo, "texto": nombre, "palabras": sum(len(L) for _, L in items), **m})
        print(f"{nombre:34} n={filas[-1]['palabras']:5} ppl={m['palabras_por_linea']:4.1f} voc={m['vocab']:5} "
              f"L={m['long_media']:.2f} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} vec={m['vecinos_razon']:.2f} "
              f"ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} oc={m['orden_controlado_bits']:+.3f} "
              f"ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} | cruce l={m['cruce_letras_bits']:+.3f} "
              f"p={m['cruce_palabras_bits']:+.3f}", flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", f"Voynich {x} #{k + 1}", its)
    textos = {f.stem: leer(f) for f in sorted(GB.glob("*.txt"))}
    todos = [it for t in textos.values() for it in t]
    anotar("Galimatías humano", "38 textos juntos", todos)

    # texto a texto: medidas que no dependen mucho del tamaño (mediana y rango entre personas)
    por_texto = []
    for nombre, its in textos.items():
        pal = [w for _, L in its for w in L]
        if len(pal) < 150:
            continue
        m = pcp.medir(its, rs_m)
        por_texto.append(m)
    for c in ("h2", "long_media", "vecinos_razon", "efecto_linea", "efecto_final", "contacto_bits", "repes_por_mil"):
        v = sorted(m[c] for m in por_texto)
        filas.append({"tipo": "Galimatías humano, texto a texto", "texto": f"mediana {c}", "palabras": len(v),
                      c: statistics.median(v)})
        print(f"texto a texto ({len(v)} textos) {c}: mediana {statistics.median(v):.3f}, rango {v[0]:.3f}-{v[-1]:.3f}")
        filas.append({"tipo": "Galimatías humano, texto a texto", "texto": f"mínimo {c}", c: v[0]})
        filas.append({"tipo": "Galimatías humano, texto a texto", "texto": f"máximo {c}", c: v[-1]})

    # efectos de línea ajustados por el azar: texto a texto y Voynich en trozos del mismo tamaño
    aj = [efectos_ajustados([L for _, L in its], rs_m) for its in textos.values()
          if sum(len(L) for _, L in its) >= 150]
    tam = statistics.median(sum(len(L) for _, L in its) for its in textos.values())
    for nombre, x in (("Voynich B", "B"), ("Voynich A", "A")):
        its = [L for m, L in pcl.todas if m.get("L") == x and L]
        trozos, act, n = [], [], 0
        for L in its:
            act.append(L)
            n += len(L)
            if n >= tam:
                trozos.append(act)
                act, n = [], 0
        v = [efectos_ajustados(t, rs_m) for t in trozos]
        for k, c in enumerate(("efecto_linea_ajustado", "efecto_final_ajustado")):
            vals = sorted(e[k] for e in v)
            filas.append({"tipo": "Voynich, trozos", "texto": f"{nombre} mediana {c}", "palabras": len(vals),
                          c: statistics.median(vals)})
            print(f"{nombre} trozos de {tam:.0f} palabras ({len(vals)}): {c} mediana {statistics.median(vals):.3f} "
                  f"(p10 {vals[len(vals) // 10]:.3f}, p90 {vals[9 * len(vals) // 10]:.3f})")
    for k, c in enumerate(("efecto_linea_ajustado", "efecto_final_ajustado")):
        vals = sorted(e[k] for e in aj)
        filas.append({"tipo": "Galimatías humano, texto a texto", "texto": f"mediana {c}", "palabras": len(vals),
                      c: statistics.median(vals)})
        print(f"galimatías texto a texto ({len(vals)}): {c} mediana {statistics.median(vals):.3f} "
              f"(p10 {vals[len(vals) // 10]:.3f}, p90 {vals[9 * len(vals) // 10]:.3f}); "
              f"textos por encima de 0,10: {sum(x > 0.10 for x in vals)}")

    campos = []
    for f in filas:
        campos += [k for k in f if k not in campos]
    with (RES / "prueba_galimatias_humano.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos, restval="")
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
