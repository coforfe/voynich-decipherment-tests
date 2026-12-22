"""Prueba 113, ANÁLISIS AÑADIDO TRAS VER EL RESULTADO (no es una comprobación registrada).

El orden recuperado va con el tono de la tinta (tendencia, p 0,001). Antes de leerlo como un orden de escritura:
1. ¿Qué tono lleva el efecto? 2. ¿Aguanta sin cada cuadernillo, sin cada pliego y sin el grupo aparte de la prueba 90 (A f3-f6, C f17-f24, G f51-f54, G f52-f53)?
3. ¿Se repite con cada hoja y cada cara por separado, y al aprender el tono en una hoja y medirlo en la otra?
4. LOS SIGNOS. Unos signos dejan más tinta que otros, y el orden sale de los signos. Se estima cuánto cambia la tinta con los signos ENTRE LAS DOS CARAS DE LA MISMA
   HOJA (misma tinta, mismo pliego) y se descuenta. También, más duro: se quita todo lo que los signos predicen entre páginas (se lleva además lo que sea verdad).
5. ¿Es un cambio seguido o dos grupos?

Uso:  python3 -I analisis/prueba_orden_tinta_adicional.py <carpeta_proyecto>
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pliegos_fabricados as pf  # noqa: E402
import prueba_orden_tinta as p113  # noqa: E402

p91, p84, p87 = p113.p91, p113.p84, p113.p87
VECES = 20000
APARTE = {"A f3-f6", "C f17-f24", "G f51-f54", "G f52-f53"}


def paginas():
    """Por página: hoja, cara, tinta sin pergamino, signos (tres ejes) y sitio en la dirección del orden; y los pliegos con su puesto."""
    with p91.RASGOS.open(encoding="utf-8") as fh:
        R = list(csv.DictReader(fh))
    fol = [f["folio"] for f in R]
    T = np.array([[float(f[k]) if f[k] else np.nan for k in p91.TINTA] for f in R])
    P = np.asarray(p87.leer(p87.RASGOS.read_text(encoding="utf-8"))[1]["pergamino"], float)
    with p113.SERIE.open(encoding="utf-8") as fh:
        serie = {f["pliego"]: int(f["puesto"]) for f in csv.DictReader(fh)}
    E = pf.p90.base()
    V, num = E["V"], {w: i for i, w in enumerate(E["V"].voc)}
    cuenta = lambda ws: np.asarray(V.F.B[[num[w] for w in ws if w in num]].sum(0)).ravel()   # noqa: E731
    hojas = {h["n"]: h["caras"] for h in p84.cargar()}
    F = np.array([cuenta(hojas[int(f[:-1])][f[-1]]) for f in fol])
    F = np.sqrt(F / F.sum(1, keepdims=True))
    U = {}
    for x, puesto in serie.items():
        a, b = (int(v[1:]) for v in x.split()[1].split("-"))
        U[x] = (puesto, a, b)
    n = np.array([int(f[:-1]) for f in fol])
    X = np.array([F[np.isin(n, u[1:])].mean(0) for u in U.values() if np.isin(n, u[1:]).any()])
    o = np.array([u[0] for u in U.values() if np.isin(n, u[1:]).any()], float)
    w = p113.tipificar(o) @ (X - X.mean(0))
    return n, np.array([f[-1] for f in fol]), T, P, p91.signos_pagina(fol), F @ (w / np.linalg.norm(w)), U


def por_pliego(M, n, U, sel):
    """Media de cada pliego (de sus dos hojas) con las páginas elegidas."""
    nom, out, o = [], [], []
    for x, (puesto, a, b) in sorted(U.items(), key=lambda u: u[1][1]):
        hh = [M[sel & (n == h)] for h in (a, b)]
        hh = [h[~np.isnan(h).any(1)] for h in hh]
        hh = [h.mean(0) for h in hh if len(h)]
        if hh:
            nom.append(x)
            out.append(np.mean(hh, 0))
            o.append(puesto)
    return np.array(nom), np.array(out), np.array(o, float)


def quitar(T, C):
    A = np.column_stack([np.ones(len(C)), C])
    return T - A @ np.linalg.lstsq(A, T, rcond=None)[0]


def main():
    n, cara, T, P, S, s, U = paginas()
    rng, out = np.random.default_rng([p113.SEED, 5]), []
    todo = np.ones(len(n), bool)
    ok = ~np.isnan(T).any(1)

    def perg(sel):
        nom, p, o = por_pliego(P, n, U, sel & ok)
        p = p113.tipificar(p)
        u, d, _ = np.linalg.svd(p, full_matrices=False)
        return u[:, :2] * d[:2]

    def anota(nombre, Tm, sel=todo, quita=(), cols=(0, 1, 2), extra=None):
        nom, t, o = por_pliego(Tm, n, U, sel & ok)
        t = quitar(t, perg(sel))
        if extra is not None:
            t = quitar(t, por_pliego(extra, n, U, sel & ok)[1])
        v = ~np.isin(nom, list(quita))
        X, q = p113.tipificar(t[v][:, list(cols)]), np.array([x[0] for x in nom[v]])
        e = p113.examen(o[v], q, X, VECES, rng)
        f = {"analisis": nombre, "pliegos": int(v.sum()), "R2": float(e["libre"][0][0]), "azar": e["libre"][0][1], "p": e["libre"][0][2], "p_dentro_del_cuadernillo": e["dentro del cuadernillo"][0][2]}
        if len(cols) == 1:
            f["r"] = float(np.corrcoef(np.argsort(np.argsort(o[v])), X[:, 0])[0, 1])
        out.append(f)
        return nom[v], t[v], o[v]
    nom, t, o = anota("principal", T)
    for k, x in enumerate(("claridad", "a (verde-rojo)", "b (azul-amarillo)")):
        anota(f"solo {x}", T, cols=(k,))
    anota("solo a y b", T, cols=(1, 2))
    for q in "ABCDEFG":
        anota(f"sin el cuadernillo {q}", T, quita=[x for x in nom if x[0] == q])
    uno = [anota("x", T, quita=[x]) and out.pop() for x in nom]
    out.append({"analisis": "quitando cada pliego: el peor", "pliegos": len(nom) - 1, "R2": min(f["R2"] for f in uno), "p": max(f["p"] for f in uno), "p_dentro_del_cuadernillo": max(f["p_dentro_del_cuadernillo"] for f in uno)})
    anota("sin el grupo aparte de la prueba 90", T, quita=APARTE)
    pri = np.isin(n, [u[1] for u in U.values()])
    for nm, sel in (("solo la primera hoja de cada pliego", pri), ("solo la segunda hoja", ~pri), ("solo rectos", cara == "r"), ("solo versos", cara == "v")):
        anota(nm, T, sel=sel)
    # aprender en una hoja y medir en la otra
    A, B = (por_pliego(T, n, U, s_ & ok) for s_ in (pri, ~pri))
    com = [x for x in A[0] if x in set(B[0])]
    ta, tb = (quitar(M[1], perg(s_))[[list(M[0]).index(x) for x in com]] for M, s_ in ((A, pri), (B, ~pri)))
    oo = p113.tipificar(np.argsort(np.argsort([U[x][0] for x in com])).astype(float))
    ta, tb = p113.tipificar(ta), p113.tipificar(tb)
    r = lambda y: np.mean([np.corrcoef(M @ np.linalg.lstsq(L, y, rcond=None)[0], y)[0, 1] for L, M in ((ta, tb), (tb, ta))])   # noqa: E731
    nul = np.array([r(rng.permutation(oo)) for _ in range(5000)])
    out.append({"analisis": "tono aprendido en una hoja y medido en la otra (correlación)", "pliegos": len(com), "r": float(r(oo)), "azar": float(nul.mean()), "p": float((1 + (nul >= r(oo)).sum()) / 5001)})
    # los signos: efecto estimado entre las dos caras de cada hoja
    par = [(np.nonzero((n == h) & (cara == "r") & ok)[0], np.nonzero((n == h) & (cara == "v") & ok)[0]) for h in np.unique(n)]
    par = [(a[0], b[0]) for a, b in par if len(a) and len(b)]
    i, j = np.array(par).T
    for nm, C in (("dirección del orden", s[:, None]), ("tres ejes de signos", S), ("los dos", np.column_stack([s, S]))):
        X, Y = np.column_stack([C[i] - C[j], P[i] - P[j]]), T[i] - T[j]
        co = np.linalg.lstsq(X, Y, rcond=None)[0][:C.shape[1]]
        T2 = T - C @ co
        anota(f"descontando el efecto de los signos entre caras: {nm}", T2)
        out[-1]["hojas_con_dos_caras"] = len(i)
    Y, X = T[i] - T[j], s[i] - s[j]
    Y = quitar(Y, P[i] - P[j])
    for k, x in enumerate(("claridad", "a", "b")):
        v = np.corrcoef(X, Y[:, k])[0, 1]
        nu = np.array([np.corrcoef(X * rng.choice([-1, 1], len(X)), Y[:, k])[0, 1] for _ in range(5000)])
        out.append({"analisis": f"entre las caras de una hoja: signos del orden y {x} (correlación)", "pliegos": len(X), "r": float(v), "p": float((1 + (abs(nu) >= abs(v)).sum()) / 5001)})
    anota("quitando todo lo que los tres ejes de signos predicen entre pliegos (demasiado)", T, extra=S)
    # orden de hoy a la vez
    hoy = np.arange(len(nom), dtype=float)
    t2 = p113.tipificar(quitar(t, np.column_stack([hoy, hoy ** 2])))
    e = p113.examen(o, np.array([x[0] for x in nom]), t2, VECES, rng)
    out.append({"analisis": "descontando el sitio de hoy", "pliegos": len(nom), "R2": float(e["libre"][0][0]), "azar": e["libre"][0][1], "p": e["libre"][0][2], "p_dentro_del_cuadernillo": e["dentro del cuadernillo"][0][2]})
    p84.escribir("prueba_orden_tinta_adicional.csv", out)
    k = np.argsort(o)
    p84.escribir("prueba_orden_tinta_pliegos.csv", [{"puesto": int(o[x]), "pliego": nom[x], "claridad": float(t[x, 0]), "a": float(t[x, 1]), "b": float(t[x, 2])} for x in k])
    for f in out:
        print({a: (round(float(v), 3) if isinstance(v, float) else v) for a, v in f.items()})
    for x in k:
        print(int(o[x]), nom[x], t[x].round(2))


if __name__ == "__main__":
    main()
