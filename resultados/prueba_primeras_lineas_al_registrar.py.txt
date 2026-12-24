"""Prueba 129: ¿TIENEN LAS PRIMERAS LÍNEAS DEL PÁRRAFO UN VOCABULARIO PROPIO, Y ES EL MISMO EN TODAS LAS SECCIONES? (PREDICCIÓN SELLADA)

Las pruebas 119 y 126 vieron que la «p» de las primeras líneas no es otra letra disfrazada: iría en palabras propias de esas líneas. Aquí se mide sin mirar letra a letra.
Con unas páginas se aprende cuánto más sale cada palabra en la primera línea que en las de en medio (logaritmo de la razón, suavizado); en las demás páginas se puntúa cada línea con la media de sus
palabras. ACIERTO: de cada cien parejas (primera línea, línea de en medio del mismo párrafo), en cuántas puntúa más la primera. 50 es azar. Se quitan la primera palabra de cada línea y la última
línea del párrafo; párrafos de tres líneas o más.
  dentro    se aprende y se examina en la misma sección, por páginas (diez partes);
  cruzado   se aprende en una sección y se examina en otra.
Tres formas de leer las palabras:
  todas      tal cual;
  unidas     k, t, p y f son el mismo signo, y también cth, ckh, cph y cfh: si la «p» solo cambiara de cara, aquí no quedaría nada;
  sin horcas solo las palabras que no llevan ninguno de esos signos: la prueba estricta.
Nulo: sortear cuál de las líneas del párrafo (sin la última) es la primera, 2.000 veces, sin volver a aprender.
Regla (forma «sin horcas»): una sección tiene VOCABULARIO PROPIO si p < 0,01 dentro. Es EL MISMO si la media de los veinte cruces pasa de 50 con p < 0,01 y su exceso llega a la mitad del exceso medio de dentro.
Controles: en líneas de en medio tomadas como si fueran primeras se cambia una parte de las palabras por otras de una lista de encabezamiento, la misma en todas las secciones o una por sección.
Comparación: nueve textos reales con sus párrafos, cortados en líneas como las del Voynich, y dos escribas sin mensaje.

Uso:  python3 -I analisis/prueba_primeras_lineas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import math
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cierre_cifrado as p115  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE, VECES, PARTES, SUAVE = 20261329, "prueba_primeras_lineas", 2000, 10, 2.0
FORMAS, REPLICAS, PLANTA = ["todas", "unidas", "sin horcas"], 40, [0.0, 0.05, 0.1, 0.2, 0.4]
SEC = list(td.SECCIONES)


def parrafos(its):
    """[(página, [líneas sin su primera palabra])], sin la última línea, con dos líneas o más después de quitarla."""
    P = []
    for pg, L in its:
        if pg[1] or not P or P[-1][0] != pg[0]:
            P.append((pg[0], [], pg[1]))
        P[-1][1].append(L[1:])
    return [(p, ls[:-1]) for p, ls, abre in P if abre and len(ls) >= 3]


def leer(P, forma):
    """Palabras en signos, según la forma. Las líneas que se quedan vacías se conservan (puntúan 0)."""
    def f(w):
        w = td.signos(w)
        if forma == "unidas":
            return "".join("k" if x in "ktpf" else "K" if x in "TKPF" else x for x in w)
        return None if forma == "sin horcas" and set(w) & set("ktpfTKPF") else w
    return [(p, [[y for y in map(f, L) if y] for L in ls]) for p, ls in P]


def aprender(P):
    a, b = collections.Counter(), collections.Counter()
    for _, ls in P:
        a.update(ls[0])
        for L in ls[1:]:
            b.update(L)
    r = sum(a.values()) / (sum(a.values()) + sum(b.values()))      # el suavizado sigue el reparto general: una palabra vista una vez pesa poco
    return {w: math.log((a[w] + SUAVE * r) / (b[w] + SUAVE * (1 - r)) * (1 - r) / r) for w in sorted(a.keys() | b.keys())}


def puntuar(P, t):
    return [np.array([statistics.mean(t.get(w, 0.0) for w in L) if L else 0.0 for L in ls]) for _, ls in P]


def acierto(S, sorteo):
    """Parte de las parejas primera-media en que gana la primera (empate, medio), y lo mismo con las primeras sorteadas (sorteo: una fila por párrafo)."""
    M = []
    for s in S:
        d = np.sign(s[:, None] - s[None, :])
        M.append((d.sum(1) + len(s) - 1) / 2)          # a cuántas de las otras gana cada línea
    n = sum(len(s) - 1 for s in S)
    return sum(m[0] for m in M) / n, sum(m[k] for m, k in zip(M, sorteo)) / n


def sortear(P, rng, veces):
    return [rng.integers(len(ls), size=veces) for _, ls in P]


def dentro(P):
    pag = {p: i % PARTES for i, p in enumerate(dict.fromkeys(p for p, _ in P))}
    S = [None] * len(P)
    for k in range(PARTES):
        t = aprender([x for x in P if pag[x[0]] != k])
        ii = [i for i, x in enumerate(P) if pag[x[0]] == k]
        for i, s in zip(ii, puntuar([P[i] for i in ii], t)):
            S[i] = s
    return S


def examinar(D, rng, veces):
    """D: {sección: párrafos}. Devuelve {(a, b): (acierto, nulo)}, con a = b para dentro."""
    T, K = {a: aprender(P) for a, P in D.items()}, {b: sortear(P, rng, veces) for b, P in D.items()}     # el mismo sorteo para todas las secciones de las que se aprende
    return {(a, b): acierto(dentro(D[b]) if a == b else puntuar(D[b], T[a]), K[b]) for a in D for b in D}


def resumen(R):
    p = lambda v, n: float((1 + (n >= v - 1e-12).sum()) / (1 + len(n)))   # noqa: E731
    den = {a: (v, p(v, n)) for (a, b), (v, n) in R.items() if a == b}
    cr = [(v, n) for (a, b), (v, n) in R.items() if a != b]
    f = {"secciones_con_vocabulario": sum(q < .01 for _, q in den.values()), "acierto_dentro": statistics.mean(v for v, _ in den.values())}
    if cr:
        m, nm = statistics.mean(v for v, _ in cr), np.mean([n for _, n in cr], 0)
        ex = f["acierto_dentro"] - .5
        f.update(acierto_cruzado=m, p_cruzado=p(m, nm), mismo=bool(p(m, nm) < .01 and m - .5 >= ex / 2 and ex > 0))
    return f, den


def falsos(P, rs, cambio, lista):
    """Una línea de en medio pasa por primera, con parte de sus palabras cambiada por otras de la lista; la primera de verdad se quita."""
    out = []
    for p, ls in P:
        ls = [list(L) for L in ls[1:]]
        if len(ls) < 2:
            continue
        i = rs.randrange(len(ls))
        ls.insert(0, ls.pop(i))
        ls[0] = [rs.choice(lista) if rs.random() < cambio else w for w in ls[0]]
        out.append((p, ls))
    return out


def control(a):
    tipo, cambio, r = a
    rs, rng = random.Random(f"{SEED} {tipo} {cambio} {r}"), np.random.default_rng([SEED, 1, r, int(cambio * 100), tipo == "misma lista"])
    D = {s: leer(parrafos(td.voynich(*td.SECCIONES[s])), "sin horcas") for s in SEC}
    voc = collections.Counter(w for P in D.values() for _, ls in P for L in ls[1:] for w in L)
    tipos = sorted(w for w, n in voc.items() if n >= 3)
    E, com = {}, set(rs.sample(tipos, len(tipos) // 3))
    for s in SEC:
        mia = com if tipo == "misma lista" else set(rs.sample(tipos, len(tipos) // 3))
        lista = [w for _, ls in D[s] for L in ls[1:] for w in L if w in mia]
        E[s] = falsos(D[s], rs, cambio, lista)
    f, den = resumen(examinar(E, rng, 500))
    return {"control": tipo, "parte_cambiada": cambio, "replica": r, **f, **{f"p, {s}": den[s][1] for s in SEC}}


def calibrar():
    with ProcessPoolExecutor(8) as ex:
        F = list(ex.map(control, [(t, c, r) for t in ("misma lista", "lista de cada sección") for c in PLANTA for r in range(REPLICAS)], chunksize=4))
    R = []
    for t in dict.fromkeys(f["control"] for f in F):
        for c in PLANTA:
            g = [f for f in F if (f["control"], f["parte_cambiada"]) == (t, c)]
            R.append({"control": t, "parte_cambiada": c, "acierto_dentro": statistics.mean(f["acierto_dentro"] for f in g), "acierto_cruzado": statistics.mean(f["acierto_cruzado"] for f in g),
                      "dice_el_mismo": statistics.mean(f["mismo"] for f in g), **{s: statistics.mean(f[f"p, {s}"] < .01 for f in g) for s in SEC}})
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    td.registrar(129, NOMBRE, __file__, potencia=R, script_115_sha256=td.pog.sha(p115.__file__), lo_ya_visto=VISTO, regla=__doc__.split("Regla ")[1].split("Controles")[0], prediccion=PREDICCION)


VISTO = ("Pruebas 119, 123 y 126: en las primeras líneas sobran «p» y «f», en el A faltan «k», y ningún cambio fijo lo explica. No se ha medido ninguna puntuación de líneas enteras, ni qué pasa con las palabras sin horcas, "
         "ni ningún cruce entre secciones. La calibración solo usa líneas de en medio.")
PREDICCION = ["Al menos tres de las cinco secciones tienen vocabulario propio en las primeras líneas, también sin las palabras con horcas.", "Es el mismo en todas las secciones, según la regla.",
              "Con las horcas unidas, el acierto medio de dentro baja respecto a leerlas todas, pero sigue por encima de 55 de cada 100."]


def comparar(a):
    nom, que = a
    if que == "real":
        rs = random.Random(f"{SEED} {nom}")
        its = [((p, i, f), L) for p, i, f, L in p115.p109.en_lineas(p115.parrafos(nom), rs)]
    else:
        its = td.escriba(nom, SEED, 23000)
    P = parrafos(its)
    v, n = acierto(dentro(P), sortear(P, np.random.default_rng([SEED, 3]), VECES))
    return {"texto": nom, "tipo": que, "parrafos": len(P), "acierto": v, "p": float((1 + (n >= v - 1e-12).sum()) / (1 + VECES))}


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F, R, W = [], [], []
    for k, forma in enumerate(FORMAS):
        D = {s: leer(parrafos(td.voynich(*td.SECCIONES[s])), forma) for s in SEC}
        X = examinar(D, np.random.default_rng([SEED, 2, k]), VECES)
        r, _ = resumen(X)
        R.append({"forma": forma, **r})
        F += [{"forma": forma, "aprende_en": a, "examina_en": b, "parrafos": len(D[b]), "acierto": v, "azar": float(n.mean()), "p": float((1 + (n >= v - 1e-12).sum()) / (1 + VECES))} for (a, b), (v, n) in X.items()]
        # añadido descriptivo: las palabras que más pesan en todo el manuscrito
        a, b = collections.Counter(), collections.Counter()
        for P in D.values():
            for _, ls in P:
                a.update(ls[0])
                for L in ls[1:]:
                    b.update(L)
        A, B = sum(a.values()), sum(b.values())
        z = {w: (a[w] - (a[w] + b[w]) * A / (A + B)) / math.sqrt((a[w] + b[w]) * A * B / (A + B) ** 2) for w in sorted(a.keys() | b.keys()) if a[w] + b[w] >= 15}
        o = sorted(z, key=z.get)
        W += [{"forma": forma, "palabra": td.eva(w), "en_primeras_por_mil": 1000 * a[w] / A, "en_medio_por_mil": 1000 * b[w] / B, "z": z[w]} for w in o[::-1][:12] + o[:12]]
    s, t, u = R[2], R[0], R[1]
    for i, v in enumerate((s["secciones_con_vocabulario"] >= 3, s["mismo"], .55 < u["acierto_dentro"] < t["acierto_dentro"])):
        R[i].update(prediccion=i + 1, se_cumple=bool(v))
    with ProcessPoolExecutor(8) as ex:
        C = list(ex.map(comparar, [(n, "real") for n in p115.TEXTOS] + [(n, "escriba") for n in ("escriba de la 78", "escriba de la 110")]))
    for n, x in (("", F), ("_resumen", R), ("_palabras", W), ("_comparacion", C)):
        td.pog.escribir(f"{NOMBRE}{n}.csv", x)
        td.mostrar(x)
    print(d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
