"""Prueba 126: ¿QUÉ CAMBIA ENTRE LA «k» Y LA «p» EN LAS PRIMERAS LÍNEAS? (PREDICCIÓN SELLADA)

La 119 cambió la «p» por otras cadenas dejando igual lo que la sigue. En el Voynich A faltan «k» donde sobran «p», pero ante letras distintas. Aquí se cambia el GRUPO entero, la letra y el signo que la
sigue: «pch», «psh», «po», «pa»... (y lo mismo con f), por cualquier cadena de uno a tres signos: «ke», «kee», «cth», «tch»... Así entran cambios como «ke» -> «pch» o «cth» -> «pch».
Medida: la de la 119 (PUNTOS, ENCAJE y CUENTA), tratando el grupo como una letra desconocida.
Regla, con la cadena de más puntos: el grupo tiene EQUIVALENTE si
  1. el encaje llega al 5 % más bajo de los cambios plantados y la cuenta cae en su 95 % central;
  2. y al repetirlo en dos mitades de las páginas (una sí y otra no), esa cadena queda entre las tres primeras en las dos.
Controles positivos: en líneas cualesquiera (no primeras) se cambia por un signo nuevo el 90 % de una cadena conocida. Negativos: grupos corrientes («tch», «ko», «da»...) tratados como desconocidos.
Segunda parte: palabras con k (sin p ni f) por cada cien en la primera línea del párrafo (sin su primera palabra), la segunda, la tercera y las demás: ¿la «k» que falta en la primera se recupera en
la segunda? Razón frente a las demás líneas, con intervalo del 95 % remuestreando páginas (2.000 veces). Lo mismo con t, con cth y con ckh.

Uso:  python3 -I analisis/prueba_k_y_p.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_letras_disfrazadas as p119  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE, REPES, PARTE, MIN_CASOS = 20261326, "prueba_k_y_p", 12, 0.9, 25
PLANTADAS = ["ke", "kee", "kC", "tC", "T", "K", "ko", "ka", "te", "Ce"]
CORRIENTES = ["tC", "kC", "ke", "to", "ko", "ka", "da", "Co", "So", "ol", "Se"]
OTRO = "Ω"


def lineas(lengua, mitad=None):
    """(primeras sin su primera palabra, demás líneas), en signos; mitad: 0 o 1, páginas alternas."""
    its = td.voynich(lengua)
    pag = {p: i % 2 for i, p in enumerate(dict.fromkeys(pg[0] for pg, _ in its))}
    a, b = [], []
    for pg, L in its:
        if mitad is None or pag[pg[0]] == mitad:
            L = [td.signos(w) for w in L]
            (a if pg[1] else b).append(L[1:] if pg[1] else L)
    return a, b


def medir(prim, resto, grupo):
    """p119.medir con el grupo convertido en un signo nuevo. El equivalente no puede contener la letra del grupo si es p o f."""
    c = lambda LL: [[w.replace(grupo, OTRO) for w in L] for L in LL]   # noqa: E731
    a, b = c(prim), c(resto)
    if sum(OTRO in w for L in a for w in L) < 10:
        return []
    cad = collections.Counter(w[i:i + k] for L in b for w in L for k in (1, 2, 3) for i in range(len(w) - k + 1))
    n = sum(cad[x] for x in cad if len(x) == 1)
    cand = sorted(x for x, m in cad.items() if m >= max(40, n / 1000) and not set(x) & {OTRO, "p", "f"})
    return p119.medir(a, b, OTRO, cand)


def plantar(prim, resto, X, rs):
    """Cambia X por el signo nuevo en tantas líneas no primeras como primeras hay."""
    sel = set(rs.sample(range(len(resto)), min(len(prim), len(resto) // 3)))
    P = [[(w.replace(X, OTRO) if rs.random() < PARTE else w) for w in resto[i][1:]] for i in sorted(sel)]
    return P, [L for i, L in enumerate(resto) if i not in sel]


def puesto(F, X):
    return next((i + 1 for i, f in enumerate(F) if f["X"] == X), 999)


def control(a):
    tipo, l, X, r = a
    rs = random.Random(f"{SEED} {l} {X} {r}")
    if tipo == "plantado":
        F = medir(*plantar(*lineas(l), X, rs), OTRO)
        h = [medir(*plantar(*lineas(l, m), X, rs), OTRO) for m in (0, 1)]
    else:
        F, h = medir(*lineas(l), X), [medir(*lineas(l, m), X) for m in (0, 1)]
    if not F:
        return {"tipo": tipo, "texto": l, "verdad": X, "repeticion": r, "casos": 0}
    f = F[0]
    return {"tipo": tipo, "texto": l, "verdad": X, "repeticion": r, "casos": f["casos"], "gana": f["X"], "acierta": f["X"] == X, "encaje": f["encaje"], "cuenta": f["cuenta"], "peor_puesto_mitades": max(puesto(x, f["X"]) for x in h)}


def pasa(f, u):
    return bool(f["encaje"] >= u["corte"] and u["cuenta_minima"] <= f["cuenta"] <= u["cuenta_maxima"] and f["peor_puesto_mitades"] <= 3)


def calibrar():
    with ProcessPoolExecutor(10) as ex:
        F = list(ex.map(control, [("plantado", l, X, r) for l in "AB" for X in PLANTADAS for r in range(REPES)] + [("corriente", l, X, 0) for l in "AB" for X in CORRIENTES]))
    F = [f for f in F if f["casos"] >= MIN_CASOS]
    U = {}
    for l in "AB":
        s = [f for f in F if f["texto"] == l and f["tipo"] == "plantado"]
        U[l] = {"corte": float(np.quantile([f["encaje"] for f in s], .05)), "cuenta_minima": float(np.nanquantile([f["cuenta"] for f in s], .025)), "cuenta_maxima": float(np.nanquantile([f["cuenta"] for f in s], .975))}
    for f in F:
        f["pasa"] = pasa(f, U[f["texto"]])
    R = [{"texto": l, "tipo": t, "verdad": X, "n": len(g), "casos": statistics.mean(f["casos"] for f in g), "acierta": statistics.mean(f["acierta"] for f in g), "pasa": statistics.mean(f["pasa"] for f in g),
          "pasa_y_acierta": statistics.mean(f["pasa"] and f["acierta"] for f in g), "encaje": statistics.mean(f["encaje"] for f in g), "cuenta": statistics.mean(f["cuenta"] for f in g), "gana": dict(collections.Counter(f["gana"] for f in g).most_common(2))}
         for l in "AB" for t, XX in (("plantado", PLANTADAS), ("corriente", CORRIENTES)) for X in XX if (g := [f for f in F if (f["texto"], f["tipo"], f["verdad"]) == (l, t, X)])]
    td.mostrar(R)
    print(U)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    td.registrar(126, NOMBRE, __file__, umbrales=U, motor_119_sha256=td.pog.sha(p119.__file__), controles=R, lo_ya_visto=VISTO, regla=__doc__.split("Regla, ")[1].split("Controles")[0], prediccion=PREDICCION)


VISTO = ("Prueba 119: en las primeras líneas del A hay la mitad de las k esperadas y las t normales; en el B no faltan k ni t. Las k que faltan iban sobre todo ante e y a; las p que sobran van ante ch. Cambiar solo la letra no da un disfraz "
         "en el B; en el A pasa «k o t» por poco. No se ha probado ningún cambio del grupo entero, ni se ha mirado la segunda línea.")
PREDICCION = ["En el Voynich A, «pch» no tiene un equivalente que pase la regla.", "En el Voynich B, tampoco.", "En el Voynich A, la «k» que falta en la primera línea no se recupera en la segunda: su razón no pasa de 1 con claridad (el intervalo no queda entero por encima de 1)."]


def grupos(l):
    c = collections.Counter(w[i:i + 2] for L in lineas(l)[0] for w in L for i in range(len(w)) if w[i] in "pf")
    return [g for g, n in c.most_common() if n >= MIN_CASOS and len(g) == 2]


def por_linea(l):
    its, pag, n = td.voynich(l), collections.defaultdict(lambda: np.zeros((4, 5))), 0
    es = [lambda w: True, lambda w: "k" in w and not set(w) & set("pf"), lambda w: "t" in w and not set(w) & set("pf"), lambda w: "T" in w, lambda w: "K" in w]
    for pg, L in its:
        n = 1 if pg[1] else n + 1
        for w in map(td.signos, L[1:]):
            pag[pg[0]][min(n, 4) - 1] += [e(w) for e in es]
    M, rng = np.array(list(pag.values())), np.random.default_rng(SEED)

    def razones(x):
        t = x.sum(0)
        r = t[:, 1:] / t[:, :1]
        return r, r[:3] / r[3]
    r, z = razones(M)
    b = np.array([razones(M[rng.integers(len(M), size=len(M))])[1] for _ in range(2000)])
    lo, hi = np.quantile(b, [.025, .975], axis=0)
    return [{"texto": f"Voynich {l}", "signo": s, "linea": k + 1, "por_cien": 100 * r[k, j], "por_cien_demas": 100 * r[3, j], "razon": z[k, j], "ic95_inferior": lo[k, j], "ic95_superior": hi[k, j]}
            for j, s in enumerate(("k", "t", "cth", "ckh")) for k in range(3)]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F = []
    for l in "AB":
        for g in grupos(l):
            x, h = medir(*lineas(l), g), [medir(*lineas(l, m), g) for m in (0, 1)]
            for i, f in enumerate(x[:8]):
                f.update(peor_puesto_mitades=max(puesto(y, f["X"]) for y in h))
                F.append({"texto": f"Voynich {l}", "grupo": g, "puesto": i + 1, **f, **d["umbrales"][l], "equivalente": pasa(f, d["umbrales"][l]) if i == 0 else ""})
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.mostrar([{k: f[k] for k in ("texto", "grupo", "puesto", "X", "casos", "puntos", "encaje", "cuenta", "peor_puesto_mitades", "equivalente")} for f in F if f["puesto"] <= 3])
    P = por_linea("A") + por_linea("B")
    td.pog.escribir(f"{NOMBRE}_por_linea.csv", P)
    td.mostrar(P)
    e = lambda l: any(f["equivalente"] is True for f in F if f["texto"][-1] == l and f["grupo"] == "pC")   # noqa: E731
    k2 = next(f for f in P if f["texto"][-1] == "A" and f["signo"] == "k" and f["linea"] == 2)
    R = [{"prediccion": i + 1, "se_cumple": v} for i, v in enumerate((not e("A"), not e("B"), k2["ic95_inferior"] <= 1))]
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(R)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
