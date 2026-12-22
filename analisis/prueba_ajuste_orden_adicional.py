"""Prueba 102, ANÁLISIS AÑADIDO TRAS VER EL RESULTADO (no es una comprobación registrada).

La variante «final · todo» cumplió las tres condiciones, pero la de «cerca» por poco. Aquí:
1. «Cerca» y «lejos» del Voynich B con 400 barajados y 72 ventanas nuevas de cada variante (otras semillas, los seis textos nuevos).
2. Rasgos del orden que la prueba 97 encontró en el Voynich B y que el ajuste no usa: longitudes de las dos palabras, penúltima letra
   con la segunda de la siguiente, y «gallows». Exceso sobre el barajado de bloque, en ventanas de 7.000 palabras.
3. Los mismos rasgos en las ocho lenguas, y el signo de la relación entre longitudes: correlación de las dos longitudes menos la del
   barajado (positiva, largas con largas; negativa, largas con cortas).
Criterio: el mismo intervalo de predicción del 95 % para la media de tres ventanas.

Uso:  python3 -I analisis/prueba_ajuste_orden_adicional.py <carpeta_proyecto>
"""
import collections
import json
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_ajuste_orden as pao  # noqa: E402
import prueba_orden_generador_adicional as poa  # noqa: E402

pog, pe = pao.pog, pao.pe
SEED = pao.SEED + 900000
NUEVAS = 72
RASGOS = {k: f for k, f in poa.RASGOS.items() if k != "palabra entera"}


def rasgos(items, rs, veces=50):
    inter = [(b, L[1:-1]) for b, (_, L) in zip(pog.bloques(items), items) if len(L) >= 4]
    claves = [[(b, w[0], w[-1]) for w in L] for b, L in inter]

    def info(ls):
        pp = [(a, c) for L in ls for a, c in zip(L, L[1:]) if pe.sin_parecidas(a, c)]
        return {**{r: pe.info_mutua([f(*p) for p in pp]) for r, f in RASGOS.items()},
                "correlación de longitudes": statistics.correlation([len(a) for a, _ in pp], [len(c) for _, c in pp])}
    nul = []
    for _ in range(veces):
        c = collections.defaultdict(list)
        for ks, (_, L) in zip(claves, inter):
            for k, w in zip(ks, L):
                c[k].append(w)
        for v in c.values():
            rs.shuffle(v)
        nul.append(info([[c[k].pop() for k in ks] for ks in claves]))
    r = info([L for _, L in inter])
    return {k: r[k] - statistics.mean(n[k] for n in nul) for k in r}


def tarea(a):
    v, p, i = a
    if v == "lengua":
        ww = [{**rasgos(w, random.Random(SEED + 50 * i + j)), **dict(zip(("cerca", "lejos"), pao.cerca_lejos(w, random.Random(SEED + 60 * i + j))))}
              for j, w in enumerate(pog.lengua(p, pog.W, 3))]
        return {"variante": p, "p": "", "ventana": "", **{k: statistics.mean(x[k] for x in ww) for k in ww[0]}}
    if v == "Voynich B":
        w = pog.ventanas(pog.lineas_voynich("B"))[i]
        n1, n2 = 400, 400
    else:
        t = pao.pgi.NUEVOS[i % 6]
        c, d = v.split(" · ") if p else ("palabra", "cerca")
        w, n1, n2 = pao.pqr.recortar(pao.generar(t, c, d, p, SEED + 20 * i), pog.W), 50, 50
    c, l = pao.cerca_lejos(w, random.Random(SEED + i + 1), n1)
    return {"variante": v, "p": p, "ventana": i, "cerca": c, "lejos": l, **rasgos(w, random.Random(SEED + i + 2), n2)}


def main():
    el = json.loads(pao.PRED.read_text(encoding="utf-8"))["elegido"]
    T = [("Voynich B", "", i) for i in range(3)] + [(v, p, i) for v, p in [("sin gesto", 0.0)] + [(v, e["p"]) for v, e in el.items()]
                                                    for i in range(NUEVAS)]
    T += [("lengua", n, i) for i, n in enumerate(pao.pqr.LENGUAS)]
    with ProcessPoolExecutor(10) as ex:
        filas = list(ex.map(tarea, T, chunksize=2))
    med = ["cerca", "lejos"] + list(RASGOS) + ["correlación de longitudes"]
    V = {k: statistics.mean(f[k] for f in filas[:3]) for k in med}
    out = []
    for v in ["sin gesto"] + list(el):
        ff = [f for f in filas if f["variante"] == v]
        for k in med:
            ok, lo, hi = pao.dentro(ff, k, V[k], 0.025, 0.975)
            out.append({"variante": v, "medida": k, "voynich_b": V[k], "media_variante": statistics.mean(f[k] for f in ff), "minimo": lo,
                        "maximo": hi, "voynich_dentro": ok})
            print({a: (round(b, 4) if isinstance(b, float) else b) for a, b in out[-1].items()})
    for f in filas[-len(pao.pqr.LENGUAS):]:
        for k in med:
            out.append({"variante": f["variante"], "medida": k, "voynich_b": V[k], "media_variante": f[k]})
        print(f["variante"], {k: round(f[k], 4) for k in med})
    pog.escribir("prueba_ajuste_orden_adicional.csv", out)


if __name__ == "__main__":
    main()
