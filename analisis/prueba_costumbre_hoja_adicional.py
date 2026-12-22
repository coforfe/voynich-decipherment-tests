"""Prueba 100, ANÁLISIS AÑADIDO TRAS VER EL RESULTADO (no es una comprobación registrada).

La 100 dio relación entre las costumbres de signos y la tinta (p 0,0045), contra la predicción. Usó el tono medido tal cual, y la
prueba 91 ya advertía que unos signos dejan más tinta que otros y que el pergamino influye. Se repite:
  - con el tono de la 91 sin el pergamino, y sin el pergamino ni los signos de la página;
  - con caras cruzadas: las costumbres de una cara con la tinta de la OTRA cara de la hoja, que no comparte signos con ella;
  - descontando la posición del pliego en el cuadernillo (número de la primera hoja, lineal, dentro de su grupo);
  - quitando cada cuadernillo.
Azar: pliegos enteros cambiados de sitio dentro de su grupo, 10.000 veces.

Uso:  python3 -I analisis/prueba_costumbre_hoja_adicional.py <carpeta_proyecto>
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_costumbre_hoja as pch  # noqa: E402

VECES = 10000
TONOS = ["tinta tal cual", "tinta sin pergamino", "tinta sin pergamino ni signos"]


def preparar():
    import prueba_tinta_pliegos as p91
    H = pch.Hojas(pch.hojas_voynich())
    X = H.preferencias(pch.parejas_94())
    _, _, _, folios, _, J = p91.cargar()
    pos = {f: i for i, f in enumerate(folios)}
    caras = [[pos.get(f'{h["n"]}{c}') for c in "rv"] for h in H.H]
    pl = [(k, p) for k, pp in H.D.pliegos.items() for p in pp if all(any(z is not None for z in caras[i]) for i in p)]
    n = {k: sum(q == k for q, _ in pl) for k, _ in pl}
    return H, X, caras, [(k, p) for k, p in pl if n[k] >= 2], {t: J[t] for t in TONOS}


def analisis(a):
    nombre, tono, cruz, posicion, fuera, quita = a
    H, X, caras, pl, J = preparar()
    pl = [(k, p) for k, p in pl if k[0] != fuera]
    P, I = [], []
    for _, p in pl:
        for i in p:
            cc = [c for c in (0, 1) if caras[i][c] is not None]
            I.append(np.mean([J[tono][caras[i][c]] for c in cc], axis=0))
            P.append(np.mean([X[1 - c, i] for c in cc] if cruz else [X[c, i] for c in (0, 1)], axis=0))
    P, I = np.array(P), np.array(I)
    gr = [k for k, _ in pl]
    cortes = [0] + [i for i in range(1, len(gr)) if gr[i] != gr[i - 1]] + [len(gr)]
    for x, y in zip(cortes, cortes[1:]):
        s = slice(2 * x, 2 * y)
        t = np.repeat([H.H[p[0]]["n"] for _, p in pl[x:y]], 2).astype(float)
        for M in (P, I):
            M[s] -= M[s].mean(axis=0)
            if posicion and y - x >= 3:
                t0 = t - t.mean()
                M[s] -= np.outer(t0, t0 @ M[s]) / (t0 @ t0)
    if quita is not None:
        P = P[:, [quita]]
    v, p = pch.p_tinta(P, I, np.array(cortes), np.random.default_rng([pch.SEED, 9]), VECES)
    return {"analisis": nombre, "tono": tono, "pliegos": len(pl), "suma_r2": v, "p": p}


def main():
    par = ["/".join(p) for p in pch.parejas_94()]
    T = [("dos caras juntas", t, False, False, None, None) for t in TONOS]
    T += [("caras cruzadas", t, True, False, None, None) for t in TONOS]
    T += [("dos caras, sin la posición en el cuadernillo", t, False, True, None, None) for t in TONOS]
    T += [("caras cruzadas, sin la posición", TONOS[2], True, True, None, None)]
    T += [(f"dos caras, sin el cuadernillo {q}", TONOS[2], False, False, q, None) for q in "ABCDEFG"]
    T += [(f"dos caras, solo {x}", TONOS[2], False, False, None, j) for j, x in enumerate(par)]
    with ProcessPoolExecutor(10) as ex:
        filas = list(ex.map(analisis, T))
    pch.escribir("prueba_costumbre_hoja_adicional.csv", filas)
    for f in filas:
        print({k: (round(x, 4) if isinstance(x, float) else x) for k, x in f.items()})


if __name__ == "__main__":
    main()
