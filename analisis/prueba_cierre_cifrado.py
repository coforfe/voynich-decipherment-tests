"""Prueba 115: ¿CONSERVA UN TEXTO REAL CIFRADO CON UNA TABLA ESOS FINALES DE PÁRRAFO? (PREDICCIÓN SELLADA)

La última palabra del párrafo es más rara y más larga en el Voynich y en muchos textos reales (109). Si el Voynich fuera un texto cifrado, el cifrado tendría que conservarlo. Se cifran los nueve
textos de la 109 en alfabeto latino con párrafos bastantes, de cuatro maneras:
  una pieza     cada letra, siempre la misma pieza de uno a tres signos; se conservan las palabras;
  tres piezas   cada letra, una de tres piezas al azar; se conservan las palabras;
  libro         cada palabra distinta, una palabra inventada, con el largo echado a suertes;
  Naibbe        tablas de Greshko (2025): cada palabra cifrada lleva una o dos letras del texto, así que las palabras de origen se pierden.
Las piezas salen del Voynich (cadenas frecuentes de uno a tres signos), repartidas al azar en cada texto. Cada cifrado se repite con cinco claves.
Medida y regla de la 109: el rasgo está si p < 0,01; se cuenta la mediana de p de las cinco claves. Muestras de hasta 25.000 palabras cifradas (90.000 en el Naibbe,
que gasta unas tres por palabra de origen, para que haya los mismos párrafos).

Uso:  python3 -I analisis/prueba_cierre_cifrado.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cierre_lenguas as p109  # noqa: E402
import tanda_diez as td  # noqa: E402

pn = td.esc.entorno()["pai"].pn
SEED, NOMBRE, N, N_NAIBBE, CLAVES = 20261315, "prueba_cierre_cifrado", 25000, 90000, 5
TEXTOS = ["Latín (César)", "Latín (Descartes)", "Latín (Plinio, árboles)", "Español (Quijote)", "Italiano (Manzoni)", "Alemán (Fontane)", "Inglés (Austen)", "Italiano antiguo (Boccaccio)", "Catalán (Muntaner)"]
SISTEMAS = ["una pieza", "tres piezas", "libro", "Naibbe"]


def piezas():
    c = collections.Counter(td.signos(w)[i:i + k] for _, L in td.voynich("B") for w in L for k in (1, 2, 3) for i in range(len(td.signos(w)) - k + 1))
    return [td.eva(x) for x, _ in c.most_common(90)]


def parrafos(nom):
    ps, n = [], 0
    for ws in p109.parrafos(*next(t for t in p109.TEXTOS if t[0] == nom)[1:]):
        ws = [x for x in map(pn.limpiar, ws) if x]
        if ws:
            ps.append(ws)
            n += len(ws)
        if n >= N:
            break
    return ps


def cifrar(ps, sistema, rs):
    letras = sorted({x for p in ps for w in p for x in w})
    if sistema in ("una pieza", "tres piezas"):
        k, P = 1 if sistema == "una pieza" else 3, piezas()
        P = P[:max(len(letras) * k, 40)]
        rs.shuffle(P)
        T = {x: P[i * k:i * k + k] for i, x in enumerate(letras)}
        return [["".join(rs.choice(T[x]) for x in w) for w in p] for p in ps]
    if sistema == "libro":
        voc, L = {}, [len(w) for _, l in td.voynich("B") for w in l]
        P = piezas()[:40]

        def nueva():
            while True:
                n, w = rs.choice(L), ""
                while len(w) < n:
                    w += rs.choice(P)
                if w not in usadas:
                    usadas.add(w)
                    return w
        usadas = set()
        return [[voc[w] if w in voc else voc.setdefault(w, nueva()) for w in p] for p in ps]
    return [pn.cifrar("".join(p), rs) for p in ps]


def uno(a):
    k, nom, sistema, clave = a
    rs = random.Random(f"{SEED} {nom} {sistema} {clave}")
    ps = parrafos(nom)
    if sistema != "sin cifrar":
        ps = cifrar(ps, sistema, rs)
    out, n = [], 0
    for p in ps:
        if n < (N_NAIBBE if sistema == "Naibbe" else N):
            out.append(p)
            n += len(p)
    ls = p109.en_lineas(out, rs)
    frec = collections.Counter(w for x in ls for w in x[3])
    cc = p109.cierres(ls)
    return {"texto": nom, "sistema": sistema, "clave": clave, "palabras": n, **p109.medir(cc, frec, np.random.default_rng([SEED, k, clave]), 2000)}


def calibrar():
    """Solo se mira el tamaño de las muestras y el control: los párrafos acabados en un punto cualquiera no deben dar los rasgos."""
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(control, [(n, s, c) for n in TEXTOS for s in SISTEMAS for c in range(CLAVES)]))
    R = [{"sistema": s, "textos_y_claves": len(g := [f for f in F if f["sistema"] == s]), "cierres_minimo": min(f["cierres"] for f in g), "palabras_minimo": min(f["palabras"] for f in g),
          "falsos_rara": statistics.mean(f["p rara"] < .01 for f in g), "falsos_larga": statistics.mean(f["p larga"] < .01 for f in g)} for s in SISTEMAS]
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(115, NOMBRE, __file__, motor_109_sha256=td.pog.sha(p109.__file__),
                 lo_ya_visto="Prueba 109: los mismos textos, sin cifrar. Al calibrar solo se han medido los textos cifrados con los finales de párrafo cambiados por palabras de en medio.",
                 regla="Un sistema conserva los finales en un texto si, teniéndolos el texto sin cifrar (p < 0,01), los tiene el cifrado (mediana de cinco claves).",
                 prediccion=["Con una pieza por letra se conservan los dos rasgos en todos los textos que tienen los dos sin cifrar, menos uno como mucho.",
                             "Con tres piezas por letra se conserva el largo, pero la rareza se pierde en la mayoría: casi todas las palabras pasan a ser únicas.",
                             "Con el Naibbe se pierden los dos rasgos a la vez en la mayoría de los textos."])


def control(a):
    nom, sistema, clave = a
    rs = random.Random(f"{SEED} control {nom} {sistema} {clave}")
    out, n = [], 0
    for p in cifrar(parrafos(nom), sistema, rs):
        if n < (N_NAIBBE if sistema == "Naibbe" else N):
            out.append(p)
            n += len(p)
    ls = p109.en_lineas(out, rs)
    frec, cc = collections.Counter(w for x in ls for w in x[3]), p109.cierres(ls)
    return {"sistema": sistema, "palabras": n, **p109.medir([(rs.choice(m), m) for _, m in cc], frec, np.random.default_rng([SEED, 77, clave]), 1000)}


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(uno, [(k, n, s, c) for k, n in enumerate(TEXTOS) for s in ["sin cifrar", *SISTEMAS] for c in range(CLAVES)]))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    M = {}
    for n in TEXTOS:
        for s in ["sin cifrar", *SISTEMAS]:
            g = [f for f in F if f["texto"] == n and f["sistema"] == s]
            M[n, s] = {k: statistics.median(f[k] for f in g) for k in ("p rara", "p larga", "veces_mas_raras", "diferencia_de_largo", "rara: en medio", "rara: cierres")}
    R = []
    for s in ["sin cifrar", *SISTEMAS]:
        base_r, base_l = [n for n in TEXTOS if M[n, "sin cifrar"]["p rara"] < .01], [n for n in TEXTOS if M[n, "sin cifrar"]["p larga"] < .01]
        ambos = [n for n in base_r if n in base_l]
        R.append({"sistema": s, "rara, de los que la tenían": f"{sum(M[n, s]['p rara'] < .01 for n in base_r)} de {len(base_r)}", "larga, de los que la tenían": f"{sum(M[n, s]['p larga'] < .01 for n in base_l)} de {len(base_l)}",
                  "las dos, de los que tenían las dos": f"{sum(M[n, s]['p rara'] < .01 and M[n, s]['p larga'] < .01 for n in ambos)} de {len(ambos)}",
                  **{k: statistics.median(M[n, s][k] for n in TEXTOS) for k in ("veces_mas_raras", "diferencia_de_largo", "rara: en medio", "rara: cierres")}})
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar([{"texto": n, "sistema": s, **M[n, s]} for n in TEXTOS for s in ["sin cifrar", *SISTEMAS]] + R)
    print(d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
