"""Empareja las palabras medidas en las fotos del herbario (prueba 127) con las de la transliteración ZL3b, por su forma: anchura, altura y tinta en el tercio de arriba. No mira la oscuridad.

Las tres se predicen con los signos de la palabra (cuántos y cuáles), y se aprende de las propias parejas (cuatro rondas solo con la anchura, desde anchuras iguales, y tres con todo). Dentro de una línea, cada mancha es una, dos o tres palabras
seguidas (los huecos estrechos no se ven) y puede quedar suelta, igual que una palabra; las líneas se emparejan en orden, y también pueden quedar sueltas. Se da por buena la pareja mancha-palabra si la mancha es una
sola palabra, su anchura cuadra y la línea entera cuadra.
"""
import collections
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tanda_diez as td  # noqa: E402

HUECO, SUELTA_M, SUELTA_P, SUELTA_L = 16.0, 5.0, 2.5, 1.2
DETALLE = "prueba_tinta_completa_detalle.csv"


def fotos():
    D = collections.defaultdict(lambda: collections.defaultdict(list))
    with (td.RES / DETALLE).open(newline="", encoding="utf-8") as fh:
        for i, f in enumerate(csv.DictReader(fh)):
            D[f["folio"]][int(f["linea"])].append((i, (float(f["ancho"]), float(f["alto"]), 100 * float(f["arriba"]))))
    return {p: [x[k] for k in sorted(x)] for p, x in D.items()}


def texto():
    Z = collections.defaultdict(list)
    for pg, L in td.voynich():
        Z[pg[0]].append([td.signos(w) for w in L])
    return Z


def prever(w, an):
    """(anchura, altura, parte de arriba) de una palabra."""
    if not an:
        return 20.0 * len(w), None, None
    v = rasgos(w, an["ix"]) @ an["B"]
    return (max(15.0, float(v[0])), float(v[1]), float(v[2])) if an["todo"] else (max(15.0, float(v[0])), None, None)


def rasgos(w, ix):
    x, n = np.zeros(2 * len(ix) + 1), len(ix)
    x[-1] = 1
    for s in w:
        if s in ix:
            x[ix[s]] += 1
            x[n + ix[s]] = 1
    return x


def coste(m, p, solo_ancho, an):
    z = ((m[0] - p[0]) / (.13 * p[0] + 5)) ** 2
    if p[1] is not None:
        z += 1.6 if solo_ancho else min(9, ((m[1] - p[1]) / an["sd"][0]) ** 2) + min(9, ((m[2] - p[2]) / an["sd"][1]) ** 2)
    return min(12.0, .5 * z)


def linea(M, W, an):
    """M: manchas; W: palabras. Devuelve (coste, [(mancha, primera palabra, cuántas)])."""
    pr = [prever(w, an) for w in W]
    m, n, ex = len(M), len(W), 1.0 if an and an["todo"] else 0.0
    C, B = np.full((m + 1, n + 1), 1e9), {}
    C[0, 0] = 0
    for i in range(m + 1):
        for j in range(n + 1):
            c = C[i, j]
            if c >= 1e9:
                continue
            if j < n and c + SUELTA_P + ex / 2 < C[i, j + 1]:
                C[i, j + 1], B[i, j + 1] = c + SUELTA_P + ex / 2, (i, j, 0)
            if i < m and c + SUELTA_M + ex < C[i + 1, j]:
                C[i + 1, j], B[i + 1, j] = c + SUELTA_M + ex, (i, j, 0)
            if i < m:
                for k in (1, 2, 3):
                    if j + k <= n:
                        x = c + coste(M[i], pr[j] if k == 1 else (sum(q[0] for q in pr[j:j + k]) + HUECO * (k - 1), pr[j][1]), k > 1, an) + (0, 1.0, 2.5)[k - 1]
                        if x < C[i + 1, j + k]:
                            C[i + 1, j + k], B[i + 1, j + k] = x, (i, j, k)
    out, i, j = [], m, n
    while (i, j) != (0, 0):
        a, b, k = B[i, j]
        if k:
            out.append((a, b, k))
        i, j = a, b
    return float(C[m, n]), out[::-1]


def pagina(F, Z, an):
    """Empareja en orden las líneas de una página. Devuelve [(línea de foto, línea de texto, coste por palabra, parejas)]."""
    m, n, sl = len(F), len(Z), SUELTA_L + (.9 if an and an["todo"] else 0)
    X = {}
    for i in range(m):
        for j in range(n):
            c, par = linea([w for _, w in F[i]], Z[j], an)
            X[i, j] = c / max(1, len(Z[j])), par
    C, B = np.full((m + 1, n + 1), 1e9), {}
    C[0, 0] = 0
    for i in range(m + 1):
        for j in range(n + 1):
            c = C[i, j]
            for a, b, x in ((i + 1, j, sl), (i, j + 1, sl), (i + 1, j + 1, X[i, j][0] if i < m and j < n else 1e9)):
                if a <= m and b <= n and c + x < C[a, b]:
                    C[a, b], B[a, b] = c + x, (i, j)
    out, i, j = [], m, n
    while (i, j) != (0, 0):
        a, b = B[i, j]
        if a < i and b < j:
            out.append((a, b, *X[a, b]))
        i, j = a, b
    return out[::-1], float(C[m, n]) / max(1, m + n)


def emparejar(F, Z, rondas=7, an=None):
    """Devuelve ({número de fila del detalle: (página, línea, palabra, coste de la línea, anchura, prevista)}, anchuras, coste de cada página)."""
    fijo, an = an is not None, an or {}
    for r in range(1 if fijo else rondas):
        P = {p: pagina(F[p], Z[p], an) for p in F if Z.get(p)}
        A, y, ix = [], [], {}
        for p, (LL, _) in P.items():
            for i, j, c, par in LL:
                if c < (1.6 if an and an["todo"] else .8):
                    for a, b, k in par:
                        if k == 1:
                            A.append(Z[p][j][b])
                            y.append(F[p][i][a][1])
        if fijo:
            break
        sig = sorted({x for c in A for x in c})
        ix = {x: q for q, x in enumerate(sig)}
        M, Y = np.array([rasgos(w, ix) for w in A]), np.array(y)
        R = 5 * np.eye(M.shape[1])
        R[-1, -1] = 1e-3
        ini = np.zeros((M.shape[1], 3))
        ini[:len(ix), 0] = 20.0
        co = np.linalg.solve(M.T @ M + R, M.T @ Y + R @ ini)
        d = np.abs(Y - M @ co)
        an = {"ix": ix, "B": co, "todo": r >= 3, "sd": [float(d[:, k].std() + d[:, k].mean()) / 1.4 for k in (1, 2)]}
    out = {}
    for p, (LL, _) in P.items():
        for i, j, c, par in LL:
            for a, b, k in par:
                if k == 1:
                    n, w = F[p][i][a]
                    out[n] = (p, j, b, c, w, prever(Z[p][j][b], an))
    return out, an, {p: c for p, (_, c) in P.items()}
