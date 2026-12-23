"""Prueba 123: ¿EXISTEN LAS «CLAVES DE NEAL»? (PREDICCIÓN SELLADA)

Philip Neal notó, y Nick Pelling lo publicó, que en la primera línea de los párrafos las palabras con p o f, sin contar la primera, suelen ir seguidas: en las estrellas, 126 parejas de unas
2.336 (5,4 %) donde el producto de las frecuencias daría 2,7 %. Esa cuenta no separa tres causas:
  LÍNEAS   unas primeras líneas tienen más p y f que otras;
  SITIO    hay partes de la línea con más p y f que otras;
  VECINAS  una palabra con p o f atrae a otra a su lado (la clave de Neal).
Medida: parejas seguidas en que las dos palabras llevan p o f (también dentro de cph o cfh), entre las esperadas al azar:
  1. producto de frecuencias, como Pelling;
  2. barajando las palabras de cada línea (quita LÍNEAS);
  3. además, eligiendo el orden según la parte de la línea en que suelen estar (quita LÍNEAS y SITIO). Es la que decide: p < 0,01, una cola.
Lo mismo con k o t en las primeras líneas y en las demás, para ver si es cosa de la p y la f. Grupos: estrellas, resto del B y Voynich A.
Y las dos «mitades» de la clave que da Pelling: que la palabra de la izquierda acabe en -dy y la de la derecha empiece por o- o qo-, contra las demás palabras con p o f de esas líneas.
Controles: con las palabras de cada línea ordenadas según el nulo 3 (negativo), y juntando parejas hasta que salgan 1,25 y 1,5 veces las esperadas (positivo).

Uso:  python3 -I analisis/prueba_claves_neal.py <carpeta_proyecto> calibrar|comprobar
"""
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tanda_diez as td  # noqa: E402

SEED, NOMBRE = 20261323, "prueba_claves_neal"
VECES, REPES, PARTES = 5000, 40, 6
GRUPOS = {"estrellas": lambda m: m.get("L") == "B" and m.get("I") == "S", "resto del B": lambda m: m.get("L") == "B" and m.get("I") != "S", "Voynich A": lambda m: m.get("L") == "A"}


def lineas(grupo, primeras=True):
    """Líneas de cuatro palabras o más; en las primeras, sin la palabra que abre el párrafo."""
    return [L[1:] if primeras else L for m, L in td.pcl.todas if L and GRUPOS[grupo](m) and bool(m["ini"]) == primeras and len(L) >= 5]


def tiene(w, signos):
    return bool(set(w) & set(signos))


def matriz(ls, signos):
    """Unos y ceros por línea, y sitio en la línea (de 0 a PARTES-1)."""
    X = [np.array([tiene(w, signos) for w in L]) for L in ls]
    S = [np.minimum(PARTES - 1, PARTES * np.arange(len(L)) // len(L)) for L in ls]
    return X, S


def seguidas(X):
    return sum(int((x[1:] & x[:-1]).sum()) for x in X)


def pesos(X, S):
    a, b = np.zeros(PARTES) + .5, np.zeros(PARTES) + 1
    for x, s in zip(X, S):
        np.add.at(a, s, x)
        np.add.at(b, s, 1)
    p = a / b
    return np.log(p / (1 - p))


def nulos(X, S, rng, veces, sitio):
    """Parejas seguidas al recolocar las palabras con p o f de cada línea. Con sitio, por aceptación de intercambios (Metropolis) con el peso de cada parte de la línea."""
    if not sitio:
        out = np.zeros(veces, int)
        for x in X:
            if x.sum() >= 2:
                o = np.argsort(rng.random((veces, len(x))), 1)
                y = x[o]
                out += (y[:, 1:] & y[:, :-1]).sum(1)
        return out
    h, out = pesos(X, S), np.zeros(veces, int)
    for x, s in zip(X, S):
        k = int(x.sum())
        if k >= 2:
            # muestreo exacto de k sitios con probabilidad proporcional al producto de sus pesos (recursión de Poisson condicionada)
            w = np.exp(h[s])
            n = len(w)
            R = np.zeros((n + 1, k + 1))
            R[n, 0] = 1
            for i in range(n - 1, -1, -1):
                R[i] = R[i + 1]
                R[i, 1:] += w[i] * R[i + 1, :-1]
            falta, y = np.full(veces, k), np.zeros((veces, n), bool)
            for i in range(n):
                p = np.where(falta > 0, w[i] * R[i + 1, np.maximum(falta - 1, 0)] / R[i, falta], 0)
                y[:, i] = rng.random(veces) < p
                falta = falta - y[:, i]
            out += (y[:, 1:] & y[:, :-1]).sum(1)
    return out


def medir(ls, signos, sem, veces=VECES):
    rng = np.random.default_rng(sem)
    X, S = matriz(ls, signos)
    v, par, f = seguidas(X), sum(len(x) - 1 for x in X), sum(x.sum() for x in X) / sum(map(len, X))
    out = {"lineas": len(ls), "con_signo_pct": float(100 * f), "parejas": par, "seguidas": v, "veces 1 (producto)": float(v / (par * f * f))}
    for n, sitio in (("2 (línea)", False), ("3 (línea y sitio)", True)):
        nul = nulos(X, S, rng, veces, sitio)
        out.update({f"esperadas {n}": float(nul.mean()), f"veces {n}": float(v / max(nul.mean(), 1e-9)), f"p {n}": float((1 + (nul >= v).sum()) / (1 + veces))})
    return out


def control(a):
    grupo, meta, r = a
    rs, rng = random.Random(f"{SEED} {grupo} {meta} {r}"), np.random.default_rng([SEED, r, int(100 * meta), len(grupo)])
    # negativo: cada línea recolocada según su sitio, con los marcadores «p» y «.»
    X, S = matriz(lineas(grupo), "pf")
    h = pesos(X, S)
    Y = []
    for x, s in zip(X, S):
        k, y = int(x.sum()), np.zeros(len(x), bool)
        y[np.argsort(-(h[s] + rng.gumbel(size=len(x))))[:k]] = True
        Y.append(y)
    esperado = nulos(Y, S, rng, 200, True).mean()
    for _ in range(100000):
        if meta <= 1 or seguidas(Y) >= meta * esperado:
            break
        y = rs.choice(Y)
        i, j = rs.sample(range(len(y)), 2)
        if y[i] and not y[j]:
            z = y.copy()
            z[i], z[j] = False, True
            if (z[1:] & z[:-1]).sum() > (y[1:] & y[:-1]).sum():
                y[:] = z
    f = medir([["p" if v else "x" for v in y] for y in Y], "p", SEED + r, 400)
    return {"grupo": grupo, "plantado": meta, "repeticion": r, **f}


def calibrar():
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(control, [(g, m, r) for g in GRUPOS for m in (1, 1.25, 1.5) for r in range(REPES)], chunksize=6))
    R = []
    for g in GRUPOS:
        for m in (1, 1.25, 1.5):
            x = [f for f in F if f["grupo"] == g and f["plantado"] == m]
            R.append({"grupo": g, "plantado": m, "detecta": sum(f["p 3 (línea y sitio)"] < .01 for f in x) / len(x), "veces": statistics.mean(f["veces 3 (línea y sitio)"] for f in x), "esperadas": statistics.mean(f["esperadas 3 (línea y sitio)"] for f in x), "lineas": x[0]["lineas"]})
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(123, NOMBRE, __file__, potencia=R,
                 lo_ya_visto="Publicado (Pelling, 2020 y 2026), en las estrellas: 5,4 % de parejas frente a 2,7 %; a la izquierda, -dy en el 41 % frente al 32 % de las palabras con p o f; a la derecha, o- o qo- en el 61 % frente al 52 %. Al calibrar se ha usado cuántas palabras con p o f hay en cada línea y en qué parte suelen estar, no si van seguidas. Las parejas esperadas en las estrellas con el nulo de línea y sitio son unas 96; como Pelling contó 126, la relación rondará 1,3.",
                 regla="Hay clave de Neal en un grupo si p < 0,01 con el nulo de línea y sitio.", prediccion=PREDICCION)


PREDICCION = ["En las estrellas hay clave (p < 0,01), pero queda por debajo de 1,5 veces lo esperado: parte del doble publicado viene de la línea y del sitio.",
              "No la hay en los tres grupos: falla al menos uno de los otros dos.",
              "En las primeras líneas de las estrellas, las palabras con k o t no van más seguidas de lo esperado (p >= 0,01)."]


def mitades(ls, sem, veces=5000):
    """Final de la izquierda y principio de la derecha en las parejas, contra las otras palabras con p o f de esas líneas."""
    rng = np.random.default_rng(sem)
    izq, der, sueltas = [], [], []
    for L in ls:
        x = [tiene(w, "pf") for w in L]
        for i, w in enumerate(L):
            if x[i]:
                a, b = i + 1 < len(L) and x[i + 1], i > 0 and x[i - 1]
                izq += [w] if a else []
                der += [w] if b else []
                sueltas += [w] if not a and not b else []
    out = {"parejas": len(izq), "sueltas": len(sueltas)}
    for n, g, f in (("izquierda en -dy", izq, lambda w: w.endswith("dy")), ("derecha en o- o qo-", der, lambda w: w[0] == "o" or w[:2] == "qo")):
        a, b = np.array([f(w) for w in g], float), np.array([f(w) for w in sueltas], float)
        t, v = np.concatenate([a, b]), a.mean() - b.mean()
        nul = [(lambda o: o[:len(a)].mean() - o[len(a):].mean())(rng.permutation(t)) for _ in range(veces)]
        out.update({f"{n}: parejas": float(a.mean()), f"{n}: sueltas": float(b.mean()), f"{n}: p": (1 + sum(z >= v - 1e-12 for z in nul)) / (1 + veces)})
    return out


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F, M = [], []
    for k, g in enumerate(GRUPOS):
        F.append({"grupo": g, "que": "p o f, primeras líneas", **medir(lineas(g), "pf", SEED + 10 * k)})
        F.append({"grupo": g, "que": "k o t, primeras líneas", **medir(lineas(g), "kt", SEED + 10 * k + 1)})
        F.append({"grupo": g, "que": "k o t, demás líneas", **medir(lineas(g, False), "kt", SEED + 10 * k + 2, 1000)})
        M.append({"grupo": g, **mitades(lineas(g), SEED + 10 * k + 3)})
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_mitades.csv", M)
    td.mostrar(F + M)
    print(d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
