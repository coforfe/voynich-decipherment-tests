"""Prueba 138: LA TINTA DE LAS MISMAS PALABRAS EN HOJAS DISTINTAS, ¿VA CON LA COSTUMBRE DE CADA HOJA? (PREDICCIÓN SELLADA)

La 100 encontró que las hojas que prefieren unos signos a otros tienen también otra tinta (p 0,0045), pero unos signos dejan más tinta que otros y con el tono medio de la página no se podían separar. Aquí
se sabe qué palabra es cada mancha: se emparejan por su forma las palabras medidas en las fotos a resolución completa (prueba 127) con las de la transliteración (emparejar_fotos.py) y se
compara la misma palabra, o los mismos signos, entre hojas.
Tinta de una palabra: OSCURIDAD de la 127 (fondo de al lado menos centro del trazo). Tinta de una hoja, según lo que se le descuenta a cada palabra:
  tal cual           nada, salvo el sitio en la página (lomo, lado) y en la línea (primera, última);
  mismos signos      además, lo que deja cada signo: regresión con cuántos lleva de cada uno, y un nivel por hoja;
  mismas palabras    solo palabras que salen en dos hojas o más, con un nivel propio por palabra y otro por hoja.
Costumbres: las cinco parejas de signos de la 100 (ch/d, k/t, r/s, a/o, cth/e), por hoja. Relación: suma de las correlaciones al cuadrado entre las cinco preferencias y la tinta de la hoja, dentro de cada
grupo de cuadernillo, escriba y lengua, frente a 10.000 cambios de sitio de pliegos enteros, como en la 100. También con caras cruzadas: costumbres de una cara y tinta de la otra.
Regla: la tinta VA CON LA COSTUMBRE si p < 0,05 con los mismos signos, en las dos caras juntas. Las cruzadas, que en el piloto tienen mucha menos potencia, se dan como orientación.
Controles, sobre las mismas palabras: tinta que solo depende de los signos (no debe salir nada con los mismos signos, y se mira cuánto sale tal cual) y tinta de hoja que sigue a las costumbres con correlación
0,5, 0,7 y 0,9, con el ruido real de las palabras.

Uso:  python3 -I analisis/prueba_tinta_mismas_palabras.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import emparejar_fotos as ef  # noqa: E402
import prueba_costumbre_hoja as p100  # noqa: E402

td = ef.td
SEED, NOMBRE, VECES, COSTE = 20261338, "prueba_tinta_mismas_palabras", 10000, 1.6
FORMAS = ["tal cual", "mismos signos", "mismas palabras"]
_D = {}


def palabras():
    """Palabras emparejadas: página, hoja, lado, palabra, sitio y oscuridad. Se guardan para no repetir el emparejado."""
    f = td.RES / f"{NOMBRE}_parejas.csv"
    if not f.exists():
        F, Z = ef.fotos(), ef.texto()
        o, _, _ = ef.emparejar(F, Z)
        with (td.RES / ef.DETALLE).open(newline="", encoding="utf-8") as fh:
            det = list(csv.DictReader(fh))
        td.pog.escribir(f.name, [{"folio": p, "linea_zl": j + 1, "palabra_zl": b + 1, "palabra": td.eva(Z[p][j][b]), "coste_linea": c, "x": float(det[k]["x"]), "primera": int(b == 0), "ultima": int(b == len(Z[p][j]) - 1),
                                  "oscuridad": float(det[k]["oscuridad"])} for k, (p, j, b, c, _, _) in sorted(o.items()) if c < COSTE])
    with f.open(newline="", encoding="utf-8") as fh:
        return [{**x, **{k: float(x[k]) for k in ("x", "oscuridad", "primera", "ultima")}, "hoja": x["folio"][1:-1], "lado": x["folio"][-1], "w": td.signos(x["palabra"])} for x in csv.DictReader(fh)]


def entorno():
    if not _D:
        H = p100.Hojas(p100.hojas_voynich())
        _D.update(H=H, X=H.preferencias(p100.parejas_94()), F=palabras())
    return _D


def nivel(F, y, forma, cara=None):
    """{hoja: tinta}, por mínimos cuadrados con un poco de freno en los signos y en las palabras."""
    ii = [i for i, f in enumerate(F) if cara is None or f["lado"] == cara]
    if forma == "mismas palabras":
        hh = collections.defaultdict(set)
        for i in ii:
            hh[F[i]["w"]].add(F[i]["hoja"])
        ii = [i for i in ii if len(hh[F[i]["w"]]) > 1]
    hojas = {h: k for k, h in enumerate(sorted({F[i]["hoja"] for i in ii}, key=int))}
    d = np.array([F[i]["x"] if F[i]["lado"] == "r" else 1 - F[i]["x"] for i in ii])
    C = [d - d.mean(), (d - d.mean()) ** 2, np.array([F[i]["lado"] == "r" for i in ii], float), np.array([F[i]["primera"] for i in ii]), np.array([F[i]["ultima"] for i in ii])]
    freno = [1e-6] * 5
    if forma == "mismos signos":
        for s in sorted({x for i in ii for x in F[i]["w"]}):
            C.append(np.array([F[i]["w"].count(s) for i in ii], float))
            freno.append(1.0)
    if forma == "mismas palabras":
        for w in sorted({F[i]["w"] for i in ii}):
            C.append(np.array([F[i]["w"] == w for i in ii], float))
            freno.append(.3)
    A = np.zeros((len(ii), len(hojas)))
    A[np.arange(len(ii)), [hojas[F[i]["hoja"]] for i in ii]] = 1
    M = np.c_[np.array(C).T, A]
    R = np.diag(np.r_[freno, np.full(len(hojas), 1e-3)])
    z = np.asarray(y)[ii]
    b = np.linalg.solve(M.T @ M + R, M.T @ (z - z.mean()))
    return dict(zip(hojas, b[len(C):]))


def cruce(T, X):
    """Como datos_tinta de la 100: (preferencias, tinta, cortes) de los pliegos completos con tinta en sus dos hojas, centradas en el grupo."""
    H = entorno()["H"]
    con = {i: T[str(h["n"])] for i, h in enumerate(H.H) if str(h["n"]) in T}
    gr = [np.array([p for p in pl if p[0] in con and p[1] in con]) for pl in H.D.pliegos.values()]
    gr = [g for g in gr if len(g) >= 2]
    P, I = [], []
    for g in gr:
        ii = g.ravel()
        v = np.array([con[i] for i in ii])
        P.append(X[ii] - X[ii].mean(0))
        I.append(v - v.mean())
    return np.concatenate(P), np.concatenate(I)[:, None], np.cumsum([0] + [len(g) for g in gr])


def relacion(F, y, forma, rng, veces):
    X = entorno()["X"]
    P, I, c = cruce(nivel(F, y, forma), X.mean(0))
    v, p = p100.p_tinta(P, I, c, rng, veces)
    pr, ir, cr = cruce(nivel(F, y, forma, "v"), X[0])
    pv, iv, cv = cruce(nivel(F, y, forma, "r"), X[1])
    a = p100.suma_r2(pr, ir) + p100.suma_r2(pv, iv)
    n = [p100.suma_r2(pr, p100.mover(ir, cr, rng)) + p100.suma_r2(pv, p100.mover(iv, cv, rng)) for _ in range(veces)]
    return {"forma": forma, "pliegos": int(c[-1]), "suma_r2": v, "p": p, "suma_r2_cruzadas": a, "p_cruzadas": (sum(x >= a for x in n) + 1) / (veces + 1)}


def descomponer():
    """Lo que deja cada signo, el sitio y la palabra (ruido), para fabricar tinta de mentira."""
    F = entorno()["F"]
    y = np.array([f["oscuridad"] for f in F])
    T = nivel(F, y, "mismos signos")
    y0 = y - np.array([T[f["hoja"]] for f in F])
    sig = sorted({x for f in F for x in f["w"]})
    M = np.array([[f["w"].count(s) for s in sig] + [1] for f in F], float)
    b = np.linalg.solve(M.T @ M + np.diag([1.0] * len(sig) + [1e-6]), M.T @ y0)
    s = M @ b
    return F, y, T, s, y0 - s


def plantado(a):
    r, k = a
    F, y, T, s, ruido = descomponer()
    rng = np.random.default_rng([SEED, k, int(10 * (r or 0))])
    X, H = entorno()["X"].mean(0), entorno()["H"]
    nn = [str(h["n"]) for h in H.H]
    U = X @ rng.normal(size=X.shape[1]) if r else np.zeros(len(X))                 # mezcla al azar de las cinco costumbres
    z = {h: i for i, h in enumerate(nn)}
    hojas = sorted(T, key=int)
    u = np.array([U[z[h]] if h in z else 0.0 for h in hojas])
    u = (u - u.mean()) / (u.std() or 1)
    sd = statistics.pstdev(T.values())
    t = dict(zip(hojas, sd * ((r or 0) * u + (1 - (r or 0) ** 2) ** .5 * rng.normal(size=len(hojas))) if r is not None else np.zeros(len(hojas))))
    yy = s + np.array([t[f["hoja"]] for f in F]) + rng.permutation(ruido)
    return [{"control": "solo los signos" if r is None else f"sigue la costumbre, {r}", "replica": k, **relacion(F, yy, f, rng, 200)} for f in FORMAS]


def fiabilidad():
    F = entorno()["F"]
    y = np.array([f["oscuridad"] for f in F])
    R = []
    for f in FORMAS:
        a, b = nivel(F, y, f, "r"), nivel(F, y, f, "v")
        k = [h for h in a if h in b]
        t = nivel(F, y, f)
        n = collections.Counter(x["hoja"] for x in F)
        R.append({"forma": f, "hojas": len(t), "palabras_por_hoja": statistics.mean(n[h] for h in t), "desviacion_entre_hojas": statistics.pstdev(t.values()), "recto_con_verso": float(np.corrcoef([a[h] for h in k], [b[h] for h in k])[0, 1])})
    return R


def calibrar():
    F = palabras()
    n = collections.defaultdict(set)
    for f in F:
        n[f["w"]].add(f["hoja"])
    print(len(F), "palabras emparejadas;", sum(len(n[f["w"]]) > 1 for f in F), "de tipos que salen en dos hojas o más")
    Q = fiabilidad()
    td.mostrar(Q)
    with ProcessPoolExecutor(8) as ex:
        P = [x for y in ex.map(plantado, [(r, k) for r in (None, 0.0, .5, .7, .9) for k in range(100)], chunksize=5) for x in y]
    R = [{"control": c, "forma": f, "p<0,05": statistics.mean(x["p"] < .05 for x in g), "cruzadas p<0,05": statistics.mean(x["p_cruzadas"] < .05 for x in g), "las dos": statistics.mean(max(x["p"], x["p_cruzadas"]) < .05 for x in g)}
         for c in dict.fromkeys(x["control"] for x in P) for f in FORMAS for g in [[x for x in P if (x["control"], x["forma"]) == (c, f)]]]
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(138, NOMBRE, __file__, controles=R, fiabilidad=Q, emparejar_sha256=td.pog.sha(ef.__file__), script_100_sha256=td.pog.sha(p100.__file__), parejas_sha256=td.pog.sha(td.RES / f"{NOMBRE}_parejas.csv"), lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = ("Prueba 100: con el tono de la página tal cual, p 0,0045; sin los signos de la página, p 0,30. Prueba 91: la tinta va por pliegos. Aquí se ha visto cuánto cambia la tinta de una hoja a otra y si coinciden sus dos caras, "
         "pero no su relación con ninguna costumbre.")
REGLA = "La tinta va con la costumbre si p < 0,05 con los mismos signos, en las dos caras juntas. Las cruzadas son orientativas."
PREDICCION = ["Con los mismos signos no hay relación entre la tinta y las costumbres (p de 0,05 o más).", "Tampoco comparando las mismas palabras (las dos caras juntas, p de 0,05 o más)."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F = entorno()["F"]
    y = np.array([f["oscuridad"] for f in F])
    R = [relacion(F, y, f, np.random.default_rng([SEED, 9, k]), VECES) for k, f in enumerate(FORMAS)]
    s, m = R[1], R[2]
    for i, v in enumerate((s["p"] >= .05, m["p"] >= .05)):
        R[i].update(prediccion=i + 1, se_cumple=bool(v))
    td.pog.escribir(f"{NOMBRE}.csv", R)
    X, C = entorno()["X"].mean(0), []
    for f in FORMAS:
        P, I, _ = cruce(nivel(F, y, f), X)
        C += [{"forma": f, "pareja": "/".join(td.eva(z) for z in p), "correlacion": float(np.corrcoef(P[:, j], I[:, 0])[0, 1])} for j, p in enumerate(p100.parejas_94())]
    td.pog.escribir(f"{NOMBRE}_correlaciones.csv", C)
    td.mostrar(R + C)
    print(d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
