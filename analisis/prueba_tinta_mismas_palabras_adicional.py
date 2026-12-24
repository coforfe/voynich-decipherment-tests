"""Prueba 138, cuentas añadidas TRAS VER LOS DATOS: ¿se pierde la relación de la 100 por medir mejor o por tener menos pliegos?
Con el tono de página de la 100 (claridad del trazo respecto al pergamino) se repite la relación en sus 23 pliegos y en los de la 138, y se mira si las dos tintas coinciden hoja a hoja.
Para no perder pliegos, se mide también con las 4.303 manchas de la 127, emparejadas o no, descontando la forma de cada una (ancho, alto, parte con tinta, grosor y tinta de arriba) en lugar de sus signos.

Uso:  python3 -I analisis/prueba_tinta_mismas_palabras_adicional.py <carpeta_proyecto>
"""
import collections
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_tinta_mismas_palabras as p138  # noqa: E402

td, p100, SEED = p138.td, p138.p100, 20261340

if __name__ == "__main__":
    E = p138.entorno()
    F, X = E["F"], E["X"].mean(0)
    y = np.array([f["oscuridad"] for f in F])
    T = collections.defaultdict(list)
    with (td.RES / "prueba_tinta_pliegos_rasgos.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            T[r["folio"][:-1]].append([float(r[t]) for t in p100.TINTA])
    pag = {h: np.mean(v, 0) for h, v in T.items()}
    nueva, R = p138.nivel(F, y, "mismos signos"), []
    comunes = [h for h in nueva if h in pag]
    for n, hh in (("los pliegos de la 100", list(pag)), ("los de la 138", comunes)):
        for m, k in (("claridad, a y b", (0, 1, 2)), ("solo claridad", (0,))):
            I = []
            for j in k:
                P, i, c = p138.cruce({h: pag[h][j] for h in hh}, X)
                I.append(i)
            v, p = p100.p_tinta(P, np.hstack(I), c, np.random.default_rng([SEED, len(k), len(hh)]), 10000)
            R.append({"pliegos_de": n, "tinta": f"tono de la página: {m}", "pliegos": int(c[-1]), "suma_r2": v, "p": p})
    P, i, c = p138.cruce({h: nueva[h] for h in comunes}, X)
    v, p = p100.p_tinta(P, i, c, np.random.default_rng([SEED, 9]), 10000)
    R.append({"pliegos_de": "los de la 138", "tinta": "mismos signos", "pliegos": int(c[-1]), "suma_r2": v, "p": p})
    _, i2, _ = p138.cruce({h: pag[h][0] for h in comunes}, X)
    R.append({"pliegos_de": "los de la 138", "tinta": "correlación entre la claridad de la página y la oscuridad con los mismos signos", "pliegos": int(c[-1]), "suma_r2": float(np.corrcoef(i[:, 0], i2[:, 0])[0, 1])})
    with (td.RES / p138.ef.DETALLE).open(newline="", encoding="utf-8") as fh:
        W = [{**f, **{k: float(f[k]) for k in ("x", "ancho", "alto", "llena", "grosor", "arriba", "oscuridad")}} for f in csv.DictReader(fh)]
    hojas = {h: k for k, h in enumerate(sorted({f["hoja"][1:] for f in W}, key=int))}
    d = np.array([f["x"] if f["lado"] == "r" else 1 - f["x"] for f in W])
    z = np.array([[f[k] for k in ("ancho", "alto", "llena", "grosor", "arriba")] for f in W])
    z = (z - z.mean(0)) / z.std(0)
    base = np.c_[d, d ** 2, [f["lado"] == "r" for f in W], [f["palabra"] == "1" for f in W], [f["palabra"] == f["de"] for f in W]].astype(float)
    A = np.zeros((len(W), len(hojas)))
    A[np.arange(len(W)), [hojas[f["hoja"][1:]] for f in W]] = 1
    for n, C in (("todas las manchas, tal cual", base), ("todas las manchas, descontando la forma", np.c_[base, z, z ** 2])):
        b = np.linalg.lstsq(np.c_[C, A], np.array([f["oscuridad"] for f in W]), rcond=None)[0][C.shape[1]:]
        P, i, c = p138.cruce(dict(zip(hojas, b)), X)
        v, p = p100.p_tinta(P, i, c, np.random.default_rng([SEED, 10, C.shape[1]]), 10000)
        R.append({"pliegos_de": "todos los que tienen foto a resolución completa", "tinta": n, "pliegos": int(c[-1]), "suma_r2": v, "p": p})
    td.pog.escribir("prueba_tinta_mismas_palabras_adicional.csv", R)
    td.mostrar(R)
