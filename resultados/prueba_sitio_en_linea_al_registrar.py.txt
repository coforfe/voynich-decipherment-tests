"""Prueba 121: ¿CAMBIAN LAS LETRAS A LO LARGO DE LA LÍNEA, Y SOLO EN EL VOYNICH? (PREDICCIÓN SELLADA)

Feaster (2022) vio que, también lejos de los bordes, las palabras con Sh- van más a la izquierda que las de ch-, las de qo- más que las de o- y las de k más que las de t. Dejó sin mirar si
depende de la sección y del largo de la línea, y de lengua real solo dio ejemplos de poesía. Aquí, siempre sin la primera ni la última palabra de cada línea (líneas de seis o más):
  PAREJAS  sitio medio (0 a 1) de las palabras de un grupo menos el del otro, en cada sección del Voynich y en líneas cortas, medias y largas;
  DERIVA   información (bits) entre la primera letra de la palabra y el quinto de la línea en que está, y lo mismo con la última letra, menos la media de barajar las palabras
           interiores de cada línea (500 veces). Vale para cualquier texto.
Comparación de la deriva: siete textos en verso con sus versos, el latín de manuscritos con sus líneas, tres escribas sin mensaje y doce textos en prosa cortados en líneas como las del
Voynich (control negativo: ahí no puede haber deriva). Control positivo: en la prosa se intercambian palabras hasta mover 0,03 y 0,06 el sitio medio de la primera letra más usada.
Tamaño: hasta 20.000 palabras; además, trozos del Voynich B del tamaño de cada verso.

Uso:  python3 -I analisis/prueba_sitio_en_linea.py <carpeta_proyecto> calibrar|comprobar
"""
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_largos_verso as p112  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE = 20261321, "prueba_sitio_en_linea"
N, VECES, MIN = 20000, 500, 6
PAREJAS = {"Sh- y ch-": (lambda w: w[0] == "S", lambda w: w[0] == "C"), "qo- y o-": (lambda w: w[:2] == "qo", lambda w: w[0] == "o"),
           "k y t": (lambda w: "k" in w and "t" not in w, lambda w: "t" in w and "k" not in w)}


def interior(its, unir=True):
    """(línea, sitio de 0 a 1, palabra) de las palabras interiores."""
    out = []
    for i, (_, L) in enumerate(x for x in its if len(x[1]) >= MIN):
        n = len(L) - 2
        out += [(i, j / (n - 1), td.signos(w) if unir else w) for j, w in enumerate(L[1:-1])]
    return out


def mi(a, b, na, nb):
    c = np.bincount(a * nb + b, minlength=na * nb).reshape(na, nb).astype(float)
    p = c / c.sum()
    e = p.sum(1, keepdims=True) * p.sum(0, keepdims=True)
    m = p > 0
    return float((p[m] * np.log2(p[m] / e[m])).sum())


def barajador(lin, rng):
    base = np.arange(len(lin))
    return lambda: base[np.argsort(lin + rng.random(len(lin)))]


def deriva(its, sem, unir=False, veces=VECES):
    x, rng = interior(its, unir), np.random.default_rng(sem)
    lin, q = np.array([a for a, _, _ in x]), np.array([min(4, int(5 * b)) for _, b, _ in x])
    f, bar = {"palabras": len(x)}, barajador(lin, rng)
    g = {n: np.unique([h(w) for _, _, w in x], return_inverse=True)[1] for n, h in (("primera letra", lambda w: w[0]), ("última letra", lambda w: w[-1]))}
    r = {n: mi(v, q, v.max() + 1, 5) for n, v in g.items()}
    nul = {n: [] for n in g}
    for _ in range(veces):
        o = bar()
        for n, v in g.items():
            nul[n].append(mi(v[o], q, v.max() + 1, 5))
    for n in g:
        f.update({f"{n}: bits": r[n] - statistics.mean(nul[n]), f"{n}: z": (r[n] - statistics.mean(nul[n])) / statistics.pstdev(nul[n]), f"{n}: p": (1 + sum(v >= r[n] for v in nul[n])) / (1 + veces)})
    return f


def parejas(its, sem, veces=2000):
    x, rng = interior(its), np.random.default_rng(sem)
    lin, s = np.array([a for a, _, _ in x]), np.array([b for _, b, _ in x])
    bar, out = barajador(lin, rng), {}
    m = {n: (np.array([a(w) for _, _, w in x]), np.array([b(w) for _, _, w in x])) for n, (a, b) in PAREJAS.items()}
    nul = {n: [] for n in m}
    for _ in range(veces):
        o = bar()
        for n, (a, b) in m.items():
            nul[n].append(s[b[o]].mean() - s[a[o]].mean())
    for n, (a, b) in m.items():
        v = s[b].mean() - s[a].mean()
        out.update({f"{n}: usos": int(a.sum() + b.sum()), f"{n}: diferencia": float(v), f"{n}: z": float(v / np.std(nul[n])), f"{n}: p": (1 + sum(z >= v for z in nul[n])) / (1 + veces)})
    return out


def textos(tipo, nom):
    if tipo == "verso":
        return td.verso(nom, N)
    if tipo == "manuscritos":
        return td.manuscritos(N)
    if tipo == "escriba sin mensaje":
        return td.escriba(nom, SEED, N)
    if tipo.startswith("prosa"):
        its = td.real(nom, SEED, N)
        d = float(tipo.split()[-1]) if tipo != "prosa" else 0
        if d:                                     # mueve la primera letra más usada hacia la izquierda dentro de cada línea
            rs = random.Random(f"{SEED} {nom} {d}")
            its = [(pg, list(L)) for pg, L in its]
            c = statistics.mode(w[0] for _, L in its for w in L)
            m = lambda: statistics.mean(b for _, b, w in interior(its, False) if w[0] == c)   # noqa: E731
            meta = m() - d
            lar = [L for _, L in its if len(L) >= MIN]
            while m() > meta:
                for _ in range(len(lar) // 30):
                    L = rs.choice(lar)
                    i, j = sorted(rs.sample(range(1, len(L) - 1), 2))
                    if L[j][0] == c and L[i][0] != c:
                        L[i], L[j] = L[j], L[i]
        return its
    return td.voynich(nom[-1])


def uno(a):
    k, tipo, nom = a
    return {"tipo": tipo, "texto": nom, **deriva(textos(tipo, nom), SEED + k)}


def calibrar():
    T = [("verso", n) for n in td.VERSOS] + [("manuscritos", "Latín de CREMMA")] + [("escriba sin mensaje", n) for n in td.ESCRIBAS] + [(t, n) for t in ("prosa", "prosa movida 0.03", "prosa movida 0.06") for n in p112.PROSA]
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(uno, [(k, *t) for k, t in enumerate(T)]))
    td.mostrar(F)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_referencia.csv", F)
    otros = [f for f in F if f["tipo"] in ("verso", "manuscritos", "escriba sin mensaje")]
    td.registrar(121, NOMBRE, __file__, maximos={t: {l: max(f[f"{l}: bits"] for f in F if f["tipo"] == t) for l in ("primera letra", "última letra")} for t in dict.fromkeys(f["tipo"] for f in otros)},
                 lo_ya_visto="Publicado (Feaster, 2022), con todo el Voynich: diferencias de sitio medio de unas 0,07, 0,03 y 0,05 en las tres parejas, sin las palabras de los bordes. Aquí se han medido los textos de comparación; el Voynich, por secciones y por largo de línea, no.",
                 regla="Una pareja se repite en una sección si la diferencia tiene el signo de Feaster y p < 0,01. La deriva del Voynich B es mayor que la de otro texto si pasa la suya con un trozo del B del mismo tamaño.", prediccion=PREDICCION)


PREDICCION = ["En al menos doce de las quince combinaciones de pareja y sección la diferencia tiene el signo de Feaster.",
              "Las tres parejas tienen ese signo en las líneas cortas, medias y largas del B.",
              "La deriva de la primera letra del Voynich B pasa la del latín de manuscritos y la de los tres escribas, pero no la de todos los versos."]


def trozo(a):
    k, nom, n = a
    its, rs = td.voynich("B"), random.Random(SEED + k)
    out = []
    for r in range(20):
        i = rs.randrange(len(its))
        t, c = [], 0
        for it in its[i:] + its[:i]:
            if c >= n:
                break
            t.append(it)
            c += max(0, len(it[1]) - 2) if len(it[1]) >= MIN else 0
        out.append(deriva(t, SEED + r, True, 60))
    return {"tipo": "trozos del Voynich B", "texto": f"como {nom}", "palabras": n, **{f"{l}: bits": statistics.mean(f[f"{l}: bits"] for f in out) for l in ("primera letra", "última letra")},
            **{f"{l}: z": statistics.mean(f[f"{l}: z"] for f in out) for l in ("primera letra", "última letra")}}


def tarea(a):
    k, que, nom = a
    if que == "deriva":
        return {"tipo": "Voynich", "texto": nom, **deriva(td.voynich(nom[-1]), SEED + 50 + k, True)}
    its = td.voynich("B") if que == "largo" else td.voynich(*td.SECCIONES[nom]) if nom in td.SECCIONES else td.voynich(nom[-1])
    if que == "largo":
        a, b = {"cortas (6 a 8)": (6, 8), "medias (9 y 10)": (9, 10), "largas (11 o más)": (11, 99)}[nom]
        its = [x for x in its if a <= len(x[1]) <= b]
    return {"grupo": nom, "lineas": sum(len(L) >= MIN for _, L in its), **parejas(its, SEED + 70 + k)}


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    import csv
    ref = list(csv.DictReader(open(td.RES / f"{NOMBRE}_referencia.csv", encoding="utf-8")))
    T = [("deriva", "Voynich B"), ("deriva", "Voynich A")] + [("pareja", n) for n in ["Voynich B", "Voynich A", *td.SECCIONES]] + [("largo", n) for n in ("cortas (6 a 8)", "medias (9 y 10)", "largas (11 o más)")]
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(tarea, [(k, *t) for k, t in enumerate(T)]))
        Z = list(ex.map(trozo, [(k, f["texto"], int(f["palabras"])) for k, f in enumerate(ref) if f["tipo"] in ("verso", "manuscritos")]))
    td.pog.escribir(f"{NOMBRE}.csv", F[:2] + Z)
    P = F[2:]
    td.pog.escribir(f"{NOMBRE}_parejas.csv", P)
    td.mostrar(F[:2] + Z + P)
    print(d["maximos"], d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
