"""Prueba 82, análisis AÑADIDO TRAS VER EL RESULTADO: de qué depende el indicio de los pliegos.

No cambia la regla ni el veredicto de prueba_pliegos.py (predicción sellada). Usa los rasgos ya guardados y mira:
  - el resultado al quitar cada pliego (sus dos hojas) y al quitar pliegos centrales, en contorno y en color;
  - cada bloque de rasgos por separado;
  - qué páginas dan el parecido de cada pareja verdadera y si son de la misma cara de la piel.

Uso:  python3 -I analisis/prueba_pliegos_adicional.py <carpeta_proyecto>
Escribe resultados/prueba_pliegos_adicional.csv y prueba_pliegos_adicional_paginas.csv.
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_pliegos as pp  # noqa: E402

N = 100000


def main():
    filas_r = list(csv.DictReader(open(pp.RASGOS, encoding="utf-8")))
    folios = [f["folio"] for f in filas_r]
    B = {}
    for n in ("silueta", "estructura", "bordes", "color"):
        b = np.array([[float(v) for k, v in f.items() if k.startswith(n + "_")] for f in filas_r])
        B[n] = (b - b.mean(0)) / (b.std(0) + 1e-6) / math.sqrt(b.shape[1])
    juegos = {"contorno": np.hstack([B[n] for n in ("silueta", "estructura", "bordes")]), **B}
    G, verdad = pp.grupos_de(pp.hojas())
    centro = {p for p in verdad if p[1] == p[0] + 1}
    rs = np.random.default_rng([pp.SEED, 11])
    out = []

    def mide(juego, caso, fuera):
        S = np.corrcoef(juegos[juego])
        G2 = {g: [h for h in hs if not any(h in c for c in fuera)] for g, hs in G.items()}
        P = pp.Pliegos(folios, {g: v for g, v in G2.items() if len(v) > 2}, verdad)
        obs, nul, p = P.p(P.sumas(P.valores(S, "max")), P.real, rs, N)
        out.append({"rasgos": juego, "caso": caso, "pliegos": P.parejas, "valor": obs / P.parejas, "nulo_medio": float(nul.mean()) / P.parejas, "p_una_cola": p})
    dentro = sorted(p for p in verdad if any(p[0] in hs for hs in G.values()))
    for j in juegos:
        mide(j, "todos", ())
        mide(j, "sin los pliegos centrales", centro)
    for j in ("contorno", "color"):
        for c in dentro:
            mide(j, f"sin el pliego {c[0]}-{c[1]}", {c})
        for q in "ABCDEFG":
            if j == "color":
                mide(j, f"sin el cuadernillo {q}", {c for c in dentro if pp.hojas()[c[0]][0] == q})
    pp.escribir("prueba_pliegos_adicional.csv", out)
    pag = []
    pos = {f: i for i, f in enumerate(folios)}
    S, SK = np.corrcoef(juegos["contorno"]), np.corrcoef(juegos["color"])
    for a, b in dentro:
        c = [(S[pos[f"{a}{x}"], pos[f"{b}{y}"]], f"{a}{x}", f"{b}{y}") for x in "rv" for y in "rv" if f"{a}{x}" in pos and f"{b}{y}" in pos]
        v, x, y = max(c)
        pag.append({"pliego": f"{a}-{b}", "central": int((a, b) in centro), "pagina_1": x, "pagina_2": y, "contorno": v,
                    "color_mismas_paginas": SK[pos[x], pos[y]], "misma_cara": int(x[-1] != y[-1])})
    pp.escribir("prueba_pliegos_adicional_paginas.csv", pag)
    for f in out + pag:
        print({k: (round(float(v), 4) if isinstance(v, float) else v) for k, v in f.items()})


if __name__ == "__main__":
    main()
