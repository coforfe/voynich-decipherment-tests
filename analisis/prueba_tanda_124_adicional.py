"""Cuentas AÑADIDAS TRAS VER LOS DATOS para las pruebas 124 y 126. Sin predicción registrada.

126  letras altas de la primera línea (sin la primera palabra del párrafo): palabras con k o t, con p o f, con cth o ckh, con cph o cfh, y con cualquiera de ellas, por cada cien, frente a las demás líneas,
     con intervalo del 95 % remuestreando páginas; y las palabras que más faltan y más sobran en la primera línea.
     Además, el reparto de todas las palabras en clases que no se solapan (la que empieza por ch o por sh sin letra alta, «p» o «f» seguida de ch o sh, otras con p o f, con k o t...), para ver de dónde
     salen las «pch» de más: si «opchedy» fuera «op» pegado a «chedy», en la primera línea faltarían tantas palabras en ch como «pch» sobran. Y, de las palabras con «pch», cuántas dejan al quitarles
     todo hasta la p una palabra corriente (10 usos o más en las demás líneas), frente a las palabras con «kch» o «tch» de las demás líneas.
124  rasgos de la 110 dentro de banda sin contar unicas_borde, que es casi el mismo rasgo que se ajustó.

Uso:  python3 -I analisis/prueba_tanda_124_adicional.py <carpeta_proyecto>
"""
import collections
import csv
import math
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tanda_diez as td  # noqa: E402

SEED = 20261334
CLASES = {"k o t": "kt", "p o f": "pf", "cth o ckh": "TK", "cph o cfh": "PF", "cualquier letra alta": "ktpfTKPF"}


REPARTO = [("pch, psh, fch, fsh", lambda w: any(x in w for x in ("pC", "pS", "fC", "fS"))), ("otras con p o f", lambda w: bool(set(w) & set("pfPF"))), ("con k o t, sola o con ch", lambda w: bool(set(w) & set("ktKT"))),
           ("ch-, sin letra alta", lambda w: w[0] == "C"), ("sh-, sin letra alta", lambda w: w[0] == "S"), ("las demás", lambda w: True)]


def reparto(l):
    pag = collections.defaultdict(lambda: np.zeros((2, 1 + len(REPARTO))))
    a, b = [], collections.Counter()
    for pg, L in td.voynich(l):
        for w in map(td.signos, L[1:]):
            j = next(j for j, (_, f) in enumerate(REPARTO) if f(w))
            pag[pg[0]][0 if pg[1] else 1, [0, j + 1]] += 1
            if pg[1]:
                a.append(w)
            else:
                b[w] += 1
    M, rng = np.array(list(pag.values())), np.random.default_rng(SEED)
    d = lambda x: (lambda q: 100 * (q[0] - q[1]))(x.sum(0)[:, 1:] / x.sum(0)[:, :1])   # noqa: E731
    v, B = d(M), np.array([d(M[rng.integers(len(M), size=len(M))]) for _ in range(2000)])
    lo, hi = np.quantile(B, [.025, .975], axis=0)
    t = M.sum(0)
    F = [{"texto": f"Voynich {l}", "que": n, "primera_por_cien": 100 * t[0, j + 1] / t[0, 0], "demas_por_cien": 100 * t[1, j + 1] / t[1, 0], "diferencia": v[j], "ic95_inferior": lo[j], "ic95_superior": hi[j]} for j, (n, _) in enumerate(REPARTO)]
    com = {w for w, n in b.items() if n >= 10}
    p = [w[w.index("pC") + 1:] for w in a if "pC" in w]
    k = [w[i + 1:] for w, n in b.items() for i in range(len(w) - 1) if w[i:i + 2] in ("kC", "tC") for _ in range(n)]
    F.append({"texto": f"Voynich {l}", "que": "lo que sigue a «p» es palabra corriente (primera línea) y lo que sigue a «k» o «t» (demás)", "primera_por_cien": 100 * sum(w in com for w in p) / len(p), "demas_por_cien": 100 * sum(w in com for w in k) / len(k)})
    return F


def altas(l):
    pag = collections.defaultdict(lambda: np.zeros((2, 1 + len(CLASES))))
    a, b = collections.Counter(), collections.Counter()
    for pg, L in td.voynich(l):
        for w in L[1:]:
            s = set(td.signos(w))
            pag[pg[0]][0 if pg[1] else 1] += [1] + [bool(s & set(c)) for c in CLASES.values()]
            (a if pg[1] else b)[w] += 1
    M, rng = np.array(list(pag.values())), np.random.default_rng(SEED)
    r = lambda x: x.sum(0)[:, 1:] / x.sum(0)[:, :1]   # noqa: E731
    v = r(M)
    B = np.array([(lambda q: q[0] / q[1])(r(M[rng.integers(len(M), size=len(M))])) for _ in range(2000)])
    lo, hi = np.quantile(B, [.025, .975], axis=0)
    F = [{"texto": f"Voynich {l}", "que": c, "primera_por_cien": 100 * v[0, i], "demas_por_cien": 100 * v[1, i], "razon": v[0, i] / v[1, i], "ic95_inferior": lo[i], "ic95_superior": hi[i]} for i, c in enumerate(CLASES)]
    na, nb = sum(a.values()), sum(b.values())
    W = []
    for w in sorted(set(a) | {x for x, n in b.items() if n >= 15}):
        e = na * (a[w] + b[w]) / (na + nb)
        g = 2 * sum(o * math.log(o / x) for o, x in ((a[w], e), (b[w], a[w] + b[w] - e)) if o)
        W.append({"texto": f"Voynich {l}", "palabra": w, "en_primera": a[w], "esperadas": e, "g": g if a[w] > e else -g})
    W.sort(key=lambda f: f["g"])
    return F, W[:10] + W[-10:][::-1]


if __name__ == "__main__":
    F, W, Q = [], [], []
    for l in "AB":
        x, y = altas(l)
        F += x
        W += y
        Q += reparto(l)
    td.pog.escribir("prueba_k_y_p_adicional.csv", F)
    td.pog.escribir("prueba_k_y_p_adicional_palabras.csv", W)
    td.pog.escribir("prueba_k_y_p_adicional_reparto.csv", Q)
    td.mostrar(F + W + Q)
    with (td.RES / "prueba_escriba_linea_rasgos.csv").open(encoding="utf-8") as fh:
        T = [t for t in csv.DictReader(fh) if t["grupo"] == "8" and t["rasgo"] != "unicas_borde"]
    R = [{"sistema": s, "dentro_de_7": sum(int(t["dentro"]) / int(t["ejecuciones"]) for t in T if t["sistema"] == s)} for s in dict.fromkeys(t["sistema"] for t in T)]
    td.pog.escribir("prueba_escriba_linea_adicional.csv", R)
    td.mostrar(R)
