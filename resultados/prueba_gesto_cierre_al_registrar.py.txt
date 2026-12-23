"""Prueba 114: ¿BASTA UN GESTO AL CERRAR EL PÁRRAFO PARA QUE UN TEXTO SIN MENSAJE ACABE COMO EL VOYNICH? (PREDICCIÓN SELLADA)

En el Voynich, como en muchas lenguas, la última palabra del párrafo es más rara y más larga que las de en medio (109); los escribas sin mensaje no lo hacen. Aquí se le da al escriba de la 110
un solo gesto, que usa con probabilidad q en la última palabra de cada párrafo. Los gestos:
  larga   mira seis palabras de las últimas 200 y pone la más larga;     rara     mira doce y pone la que menos ha escrito;
  nueva   retoca dos veces una palabra de las últimas 200;               junta    junta dos palabras de las últimas 200;
  cola    añade a una palabra las dos últimas letras de otra.
Medida de la 109 (cierres cortos contra las palabras del mismo sitio en líneas de su página): parte de palabras de un solo uso y diferencia de largo.
Bandas: 95 % central de 2.000 remuestreos de los cierres del Voynich B. Para cada gesto se elige la q (0,1 a 1) más cercana con cuatro textos; se comprueba con doce nuevos.
SEIS RASGOS RESERVADOS del cierre, medidos en el Voynich para hacer sus bandas y en ningún escriba: información de la primera y de la última letra (bits); diferencia de rareza y de largo de la
penúltima palabra; diferencia en la parte que está a una letra de una palabra común (10 usos); y diferencia en la parte que tiene otra palabra a una letra en su misma página.
Regla: un gesto IMITA el cierre si la media de los doce textos cae en las dos bandas; y lo explica bien si además caen en su banda cinco de los seis reservados.

Uso:  python3 -I analisis/prueba_gesto_cierre.py <carpeta_proyecto> calibrar|comprobar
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
import prueba_palabras_unicas as p111  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE, N = 20261314, "prueba_gesto_cierre", 23000
GESTOS, QS, CAL, NUEVOS = ["larga", "rara", "nueva", "junta", "cola"], [.1, .2, .3, .4, .6, .8, 1.0], 4, 12
DOS = ["rareza", "largo"]
RESERVADOS = ["bits primera", "bits última", "rareza penúltima", "largo penúltima", "cerca de común", "parecida en la página"]


def con_gesto(ls, gesto, q, sem):
    rs, escritas, cuenta, out = random.Random(sem), [], collections.Counter(), []
    for p, i, f, L in ls:
        L = list(L)
        if f and gesto and len(escritas) > 200 and rs.random() < q:
            v = escritas[-200:]
            if gesto == "larga":
                w = max((rs.choice(v) for _ in range(6)), key=len)
            elif gesto == "rara":
                w = min((rs.choice(v) for _ in range(12)), key=lambda x: cuenta[x])
            elif gesto == "nueva":
                w = td.h3.mutar(td.h3.mutar(rs.choice(v), rs), rs)
            elif gesto == "junta":
                w = rs.choice(v) + rs.choice(v)
            else:
                w = rs.choice(v) + rs.choice(v)[-2:]
            L[-1] = w
        for w in L:
            escritas.append(w)
            cuenta[w] += 1
        out.append((p, i, f, L))
    return out


def cierres(ls):
    """Como p109.cierres, con la penúltima palabra y la página: (última, en medio del mismo sitio, penúltima, en medio del sitio de la penúltima, página)."""
    pag, out = collections.OrderedDict(), []
    for p, i, f, L in ls:
        pag.setdefault(p, []).append((i, f, L))
    for p, x in pag.items():
        sigue = [L for i, f, L in x if not f and not i and len(L) >= 3]
        if len(sigue) < 4:
            continue
        med = statistics.median(sum(map(len, L)) + len(L) - 1 for L in sigue)
        for i, f, L in x:
            k = len(L) - 1
            if f and not i and sum(map(len, L)) + len(L) - 1 < p109.CORTA * med:
                m = [y[k] for y in sigue if k < len(y) - 1]
                if len(m) >= 3:
                    out.append((L[-1], m, L[-2] if k >= 2 else None, [y[k - 1] for y in sigue if k < len(y) - 1] if k >= 2 else [], p))
    return out


def tabla(ls):
    """Una fila por cierre con todo lo necesario para remuestrear."""
    frec = collections.Counter(w for x in ls for w in x[3])
    letras, com = sorted(set("".join(frec))), {w for w, n in frec.items() if n >= 10}
    en = collections.defaultdict(collections.Counter)
    for p, _, _, L in ls:
        en[p].update(L)
    memo = {}

    def vec(w):
        if w not in memo:
            memo[w] = p111.a_un_cambio(w, letras)
        return memo[w]
    u, c = lambda w: float(frec[w] == 1), lambda w: float(bool(vec(w) & com))   # noqa: E731
    F = []
    for w, m, w2, m2, p in cierres(ls):
        e = lambda x: float(any(y in en[p] for y in vec(x)))   # noqa: E731
        F.append({"w": w, "m": m, "rareza": u(w) - statistics.mean(map(u, m)), "largo": len(w) - statistics.mean(map(len, m)), "largos": [len(x) for x in m],
                  "rareza penúltima": u(w2) - statistics.mean(map(u, m2)) if w2 else np.nan, "largo penúltima": len(w2) - statistics.mean(map(len, m2)) if w2 else np.nan,
                  "cerca de común": c(w) - statistics.mean(map(c, m)), "parecida en la página": e(w) - statistics.mean(map(e, m))})
    return F


def bits(F, g, rng):
    e = collections.Counter()
    for f in F:
        for w in f["m"]:
            e[g(w)] += 1 / len(f["m"])
    h = lambda s: sum(n * np.log2(n / max(e[x], .5)) for x, n in collections.Counter(s).items()) / len(s)   # noqa: E731
    return h([g(f["w"]) for f in F]) - statistics.mean(h([g(f["m"][rng.integers(len(f["m"]))]) for f in F]) for _ in range(40))


def resumen(F, rng):
    sd = statistics.pstdev([x for f in F for x in f["largos"]])
    r = {k: float(np.nanmean([f[k] for f in F])) / (sd if k.startswith("largo") else 1) for k in DOS + RESERVADOS[2:]}
    return {"cierres": len(F), **r, "bits primera": bits(F, lambda w: w[0], rng), "bits última": bits(F, lambda w: w[-1], rng)}


def voynich():
    return [(pg[0], pg[1], pg[2], L) for pg, L in td.voynich("B")]


def remuestra(a):
    s, n = a
    rng, F = np.random.default_rng([SEED, s]), tabla(voynich())
    return [resumen([F[i] for i in rng.integers(len(F), size=len(F))], rng) for _ in range(n)]


def uno(a):
    fase, gesto, q, r, todo = a
    sem = SEED + 1000 * fase + 10 * r
    ls = con_gesto([(pg[0], pg[1], pg[2], L) for pg, L in td.escriba("escriba de la 110", sem, N, texto=r)], gesto, q, sem + 7)
    x = resumen(tabla(ls), np.random.default_rng(sem))
    return {"gesto": gesto or "ninguno", "q": q, "texto": r, **{k: v for k, v in x.items() if todo or k in DOS + ["cierres"]}}


def calibrar():
    with ProcessPoolExecutor(9) as ex:
        B = [f for ff in ex.map(remuestra, [(s, 250) for s in range(8)]) for f in ff]
        F = list(ex.map(uno, [(1, g, q, r, False) for g in GESTOS for q in QS for r in range(CAL)] + [(1, None, 0, r, False) for r in range(CAL)]))
    banda = {k: [float(np.quantile([b[k] for b in B], q)) for q in (.025, .975)] for k in DOS + RESERVADOS}
    G = collections.defaultdict(list)
    for f in F:
        G[f["gesto"], f["q"]].append(f)
    T = [{"gesto": g, "q": q, **{k: statistics.mean(f[k] for f in v) for k in DOS + ["cierres"]}} for (g, q), v in G.items()]
    for t in T:
        t["distancia"] = sum(abs(t[k] - sum(banda[k]) / 2) / ((banda[k][1] - banda[k][0]) / 2) for k in DOS)
    elegido = {g: min((t for t in T if t["gesto"] == g), key=lambda t: t["distancia"])["q"] for g in GESTOS}
    td.mostrar(T)
    print({k: [round(x, 3) for x in v] for k, v in banda.items()}, elegido)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", T)
    td.registrar(114, NOMBRE, __file__, bandas=banda, elegido=elegido, motor_109_sha256=td.pog.sha(p109.__file__),
                 lo_ya_visto="Prueba 109: en el Voynich B, 25 % de palabras de un solo uso en el cierre y 10 % en medio, y 0,26 desviaciones más de largo. Los seis reservados se han medido en el Voynich para hacer las bandas y en ningún escriba.",
                 regla="Imita el cierre si la media de doce textos cae en las bandas de rareza y de largo; lo explica bien si además caen cinco de los seis reservados.",
                 prediccion=["Al menos un gesto imita el cierre (rareza y largo a la vez).", "Ningún gesto lo explica bien.", "Sin gesto, el escriba no llega a ninguna de las dos bandas."])


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(uno, [(2, g, q, r, True) for g, q in [(None, 0), *d["elegido"].items()] for r in range(NUEVOS)]))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    R, b = [], d["bandas"]
    for g in ["ninguno", *GESTOS]:
        v = [f for f in F if f["gesto"] == g]
        m = {k: statistics.mean(f[k] for f in v) for k in DOS + RESERVADOS}
        en = {k: b[k][0] <= m[k] <= b[k][1] for k in m}
        R.append({"gesto": g, "q": v[0]["q"], **m, "imita": all(en[k] for k in DOS), "reservados_dentro": sum(en[k] for k in RESERVADOS), "fuera": ", ".join(k for k in en if not en[k])})
    V = resumen(tabla(voynich()), np.random.default_rng(SEED))
    R.append({"gesto": "Voynich B", **{k: V[k] for k in DOS + RESERVADOS}})
    R += [{"gesto": f"banda, {n}", **{k: b[k][i] for k in DOS + RESERVADOS}} for i, n in enumerate(("inferior", "superior"))]
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(R)
    print([any(r.get("imita") for r in R[1:6]), not any(r.get("imita") and r["reservados_dentro"] >= 5 for r in R[1:6]), all(not b[k][0] <= R[0][k] <= b[k][1] for k in DOS)])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
