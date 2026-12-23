"""Cuentas añadidas a las pruebas 119, 121, 122 y 123 DESPUÉS de ver sus resultados. No son predicciones.

  119  qué signo sigue a las k y t que faltan en la primera línea y a las p y f que hay de más: si la p fuera una k o una t disfrazada, las dos listas serían iguales. Y la cuenta,
       remuestreando párrafos, en cada sección;
  121  la deriva sin las primeras líneas de los párrafos;
  122  la costura en palabras falsas (tríos de letras) que también se parten en dos comunes: lo que da el azar;
  123  si acabar en -dy antes de o- o qo- pasa también entre palabras sin p ni f de las mismas primeras líneas.

Uso:  python3 -I analisis/prueba_tanda_119_adicional.py <carpeta_proyecto>
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_claves_neal as p123  # noqa: E402
import prueba_espacios_dudosos as p122  # noqa: E402
import prueba_sitio_en_linea as p121  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED = 20261329


def t119(_):
    filas = []
    for nom, sel in [("Voynich B", ("B", None)), ("Voynich A", ("A", None)), *td.SECCIONES.items()]:
        its = [(pg, [td.signos(w) for w in L]) for pg, L in td.voynich(*sel)]
        P, R = [L[1:] for pg, L in its if pg[1]], [L for pg, L in its if not pg[1]]
        nP, nR = sum(map(len, P)), sum(map(len, R))

        def sig(ls, letras):
            return collections.Counter((w[i + 1] if i + 1 < len(w) else "fin") for L in ls for w in L for i, x in enumerate(w) if x in letras)
        f = {}
        for n, letras in (("kt", "kt"), ("k", "k"), ("t", "t"), ("pf", "pf")):
            f[n] = (sig(P, letras), sig(R, letras))
        rng = np.random.default_rng(SEED)
        a = np.array([[len(L), sum(w.count("k") + w.count("t") for w in L), sum(w.count("p") + w.count("f") for w in L), sum(w.count("k") for w in L)] for L in P], float)
        r = np.array([[len(L), sum(w.count("k") + w.count("t") for w in L), sum(w.count("p") + w.count("f") for w in L), sum(w.count("k") for w in L)] for L in R], float)
        b = []
        for _ in range(2000):
            x, y = a[rng.integers(len(a), size=len(a))].sum(0), r[rng.integers(len(r), size=len(r))].sum(0)
            k = x[0] / y[0]
            b.append(((y[1] * k - x[1]) / (x[2] - y[2] * k), x[3] / (y[3] * k), (x[1] - x[3]) / ((y[1] - y[3]) * k)))
        x, y = a.sum(0), r.sum(0)
        k = x[0] / y[0]
        b = np.array(b)
        q = lambda i: [float(v) for v in np.quantile(b[:, i], (.025, .975))]   # noqa: E731
        filas.append({"grupo": nom, "signo_siguiente": "todos", "palabras_primera": nP, "faltan_kt": y[1] * k - x[1], "de_mas_pf": x[2] - y[2] * k, "cuenta": (y[1] * k - x[1]) / (x[2] - y[2] * k), "cuenta_2,5": q(0)[0], "cuenta_97,5": q(0)[1],
                      "k_entre_esperadas": x[3] / (y[3] * k), "k_2,5": q(1)[0], "k_97,5": q(1)[1], "t_entre_esperadas": (x[1] - x[3]) / ((y[1] - y[3]) * k), "t_2,5": q(2)[0], "t_97,5": q(2)[1]})
        for s in ("C", "S", "e", "a", "o", "d", "y", "fin"):
            e = lambda n: f[n][1][s] * nP / nR   # noqa: E731
            filas.append({"grupo": nom, "signo_siguiente": td.eva(s) if s != "fin" else "fin de palabra", "faltan_kt": e("kt") - f["kt"][0][s], "de_mas_pf": f["pf"][0][s] - e("pf"), "parte_en_kt_pct": 100 * f["kt"][1][s] / sum(f["kt"][1].values()),
                          "parte_en_pf_pct": 100 * f["pf"][0][s] / sum(f["pf"][0].values())})
    return "prueba_letras_disfrazadas_adicional.csv", filas


def t121(_):
    return "prueba_sitio_en_linea_adicional.csv", [{"texto": f"Voynich {l}, sin las primeras líneas de párrafo", **p121.deriva([x for x in td.voynich(l) if not x[0][1]], SEED, True), **p121.parejas([x for x in td.voynich(l) if not x[0][1]], SEED)} for l in "BA"]


def t122(_):
    filas = []
    for l in "BA":
        ls = p122.cargar(l)
        c = collections.Counter(w for _, L in ls for w, _ in L)
        com, peg, rs = {w for w, n in c.items() if n >= 10}, p122.pegadas(c), random.Random(SEED)
        den, sep = collections.Counter(), collections.Counter()
        for _, L in ls:
            for w, _ in L:
                if w not in peg:
                    den.update(zip(w, w[1:]))
            for i in range(1, len(L)):
                if L[i][1] == ".":
                    sep[L[i - 1][0][-1], L[i][0][0]] += 1
        n1, n2 = sum(den.values()), sum(sep.values())
        r = lambda x, y: float(np.log2(((den[x, y] + .5) / (n1 + 200)) / ((sep[x, y] + .5) / (n2 + 200))))   # noqa: E731

        def corte(w):
            k = [i for i in range(2, len(w) - 1) if w[:i] in com and w[i:] in com]
            return max(k, key=lambda i: c[w[:i]] * c[w[i:]]) if k else None
        unicas = [w for w, n in c.items() if n == 1]
        F = [w for _ in range(20) for w in p122.falsas(sorted(c), [len(w) for w in unicas], rs)]
        letras = sorted(set("".join(c)))
        fal = []
        for w in F:
            k = corte(w)
            if k and not ({w[:i] + w[i + 1:] for i in range(len(w))} | {w[:i] + x + w[i + d:] for i in range(len(w) + 1) for x in letras for d in (0, 1)}) & com:
                fal.append(r(w[k - 1], w[k]))
        real = [r(w[k - 1], w[k]) for w, k in peg.items()]
        rng = np.random.default_rng(SEED)
        d = [np.mean(rng.choice(real, len(real))) - np.mean(rng.choice(fal, len(fal))) for _ in range(2000)]
        s = statistics.mean(r(L[i - 1][0][-1], L[i][0][0]) for _, L in ls for i in range(1, len(L)) if L[i][1] == ".")
        t = statistics.mean(r(L[i - 1][0][-1], L[i][0][0]) for _, L in ls for i in range(1, len(L)) if L[i][1] == ",")
        filas.append({"texto": f"Voynich {l}", "pegadas": len(real), "pegadas_pct_de_unicas": 100 * len(real) / len(unicas), "falsas": len(fal), "falsas_pct": 100 * len(fal) / len(F), "costura_pegadas": statistics.mean(real), "costura_falsas": statistics.mean(fal),
                      "diferencia_2,5": float(np.quantile(d, .025)), "diferencia_97,5": float(np.quantile(d, .975)), "espacio_seguro": s, "espacio_dudoso": t})
    return "prueba_espacios_dudosos_adicional.csv", filas


def t123(_):
    filas = []
    for g in p123.GRUPOS:
        for prim in (True, False):
            a, b = [], []
            for L in p123.lineas(g, prim):
                for x, y in zip(L, L[1:]):
                    if not p123.tiene(x + y, "pf"):
                        (a if y[0] == "o" or y[:2] == "qo" else b).append(x.endswith("dy"))
            filas.append({"grupo": g, "lineas": "primeras" if prim else "demás", "antes de o- o qo-: -dy": statistics.mean(a), "casos": len(a), "antes de otras: -dy": statistics.mean(b), "otros casos": len(b)})
    return "prueba_claves_neal_adicional.csv", filas


def correr(f):
    return f(0)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        for nombre, filas in ex.map(correr, (t119, t121, t122, t123)):
            td.pog.escribir(nombre, filas)
            print("==", nombre)
            td.mostrar(filas)
