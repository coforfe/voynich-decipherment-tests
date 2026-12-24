"""Prueba 134, cuentas añadidas TRAS VER LOS DATOS. En las palabras sin k, t, p ni f la subida real es de 25 puntos, no de los 8 con que se calibró. Aquí:
  1. los mismos controles con esa subida, en todo el manuscrito y por separado en el A y el B;
  2. cuántos puntos sube el «sh» en esas palabras según su sitio en la primera línea (segunda palabra, tercera...), y si queda algo en la segunda línea.

Uso:  python3 -I analisis/prueba_sh_primeras_adicional.py <carpeta_proyecto>
"""
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_sh_primeras as p134  # noqa: E402

td, SEED = p134.td, 20261339
TEXTOS = {"todo el manuscrito": "AB", "Voynich A": "A", "Voynich B": "B"}


def control(a):
    tipo, texto, r = a
    p134.SUBIDA = .25
    rs = random.Random(f"{SEED} {tipo} {texto} {r}")
    f = p134.medir({s: p134.tabla(p134.plantar(P, rs, tipo)) for s, P in p134.datos("sin horcas").items() if s[0] in TEXTOS[texto]}, np.random.default_rng([SEED, r, len(tipo), len(texto)]), 200)
    return {"control": tipo, "texto": texto, "replica": r, **f, "veredicto": p134.veredicto(f)}


def sitios(rng):
    """Parte de «sh» entre «ch» y «sh» por sitio, menos la de las líneas tercera y siguientes de los mismos párrafos y sección."""
    D, R = p134.p129.parrafos, []
    casos = {"primera línea, palabra 2": lambda k, j: k == 0 and j == 0, "primera línea, palabra 3": lambda k, j: k == 0 and j == 1, "primera línea, palabras 4 y 5": lambda k, j: k == 0 and j in (2, 3),
             "primera línea, palabra 6 y siguientes": lambda k, j: k == 0 and j > 3, "segunda línea": lambda k, j: k == 1}
    pag = {}
    for s in p134.SEC:
        for p, ls in D(td.voynich(*td.SECCIONES[s])):
            x = pag.setdefault((s, p), np.zeros((len(casos) + 1, 2)))
            for k, L in enumerate(ls):
                for j, w in enumerate(map(td.signos, L)):
                    if set(w) & set("ktpfTKPF"):
                        continue
                    c, n = w.count("C") + w.count("S"), w.count("S")
                    for q, f in enumerate(casos.values()):
                        if f(k, j):
                            x[q] += (n, c)
                    if k > 1:
                        x[-1] += (n, c)
    kk, M = list(pag), np.array(list(pag.values()))
    sec = np.array([p134.SEC.index(s) for s, _ in kk])

    def dif(M, sec):
        o = np.zeros(len(casos))
        n = np.zeros(len(casos))
        for s in range(len(p134.SEC)):
            t = M[sec == s].sum(0)
            if t[-1, 1]:
                o += t[:-1, 0] - t[:-1, 1] * t[-1, 0] / t[-1, 1]
                n += t[:-1, 1]
        return 100 * o / n
    v = dif(M, sec)
    b = []
    for _ in range(2000):
        i = np.concatenate([rng.choice(np.nonzero(sec == s)[0], (sec == s).sum()) for s in range(len(p134.SEC))])
        b.append(dif(M[i], sec[i]))
    lo, hi = np.quantile(b, [.025, .975], axis=0)
    t = M.sum(0)
    return [{"sitio": n, "ch_o_sh": int(t[q, 1]), "sh_pct": 100 * t[q, 0] / t[q, 1], "sh_pct_lineas_3_y_siguientes": 100 * t[-1, 0] / t[-1, 1], "diferencia": v[q], "ic95_inferior": lo[q], "ic95_superior": hi[q]} for q, n in enumerate(casos)]


if __name__ == "__main__":
    TT = ["adorno", "palabras", "mitad y mitad"]
    with ProcessPoolExecutor(8) as ex:
        F = list(ex.map(control, [(t, x, r) for t in TT for x in TEXTOS for r in range(60)], chunksize=4))
    R = []
    for t in TT:
        for x in TEXTOS:
            g = [f for f in F if (f["control"], f["texto"]) == (t, x)]
            R.append({"control": t, "texto": x, **{k: statistics.median(f[k] for f in g) for k in ("adorno", "cuenta", "bancos", "subida")}, **{f"dice «{v}»": statistics.mean(f["veredicto"] == v for f in g) for v in ("adorno", "otras palabras", "mezcla", "no se decide")}})
    S = sitios(np.random.default_rng([SEED, 1]))
    td.pog.escribir("prueba_sh_primeras_adicional.csv", R)
    td.pog.escribir("prueba_sh_primeras_adicional_sitios.csv", S)
    td.mostrar(R + S)
