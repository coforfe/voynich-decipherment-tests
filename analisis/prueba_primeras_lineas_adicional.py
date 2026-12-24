"""Prueba 129, AÑADIDO TRAS VER LOS DATOS (no estaba en la predicción).

Entre las palabras sin horcas que más distinguen a las primeras líneas están «shor» y «shol» por arriba y «chol», «chedy» y «cheey» por abajo. ¿Es un vocabulario o un solo cambio, «sh» donde
otras líneas ponen «ch»? Se repite el examen de la 129, solo con palabras sin horcas:
  sh = ch      los dos signos leídos como uno;
  sin sh ni ch solo palabras que no llevan ninguno de los dos;
  segunda línea  la segunda del párrafo tomada como primera, frente a las que siguen (la primera de verdad se quita): ¿acaba el efecto en la primera línea?
Se da también la parte de «sh» entre sh y ch en la primera línea y en las de en medio, por sección, con intervalo del 95 % remuestreando párrafos.

Uso:  python3 -I analisis/prueba_primeras_lineas_adicional.py <carpeta_proyecto>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_primeras_lineas as p129  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED = 20261335


def main():
    R, S = [], []
    base = {s: p129.leer(p129.parrafos(td.voynich(*td.SECCIONES[s])), "sin horcas") for s in p129.SEC}
    todo = {s: p129.leer(p129.parrafos(td.voynich(*td.SECCIONES[s])), "todas") for s in p129.SEC}
    otra = lambda D, f: {s: [(p, [[y for y in map(f, L) if y] for L in ls]) for p, ls in P] for s, P in D.items()}   # noqa: E731
    D = {"sin horcas (la de la prueba)": base, "sin horcas, sh = ch": otra(base, lambda w: w.replace("S", "C")), "sin horcas, sin sh ni ch": otra(base, lambda w: None if set(w) & set("SC") else w),
         "todas, segunda línea como primera": {s: [(p, ls[1:]) for p, ls in P if len(ls) >= 3] for s, P in todo.items()},
         "sin horcas, segunda línea como primera": {s: [(p, ls[1:]) for p, ls in P if len(ls) >= 3] for s, P in base.items()}}
    for k, (n, x) in enumerate(D.items()):
        r, den = p129.resumen(p129.examinar(x, np.random.default_rng([SEED, k]), 2000))
        R.append({"lectura": n, **r, **{f"{a}, {s}": den[s][i] for s in p129.SEC for i, a in enumerate(("acierto", "p"))}})
    rng = np.random.default_rng([SEED, 99])
    for s, P in {**todo, "todo el manuscrito": [x for P in todo.values() for x in P]}.items():
        c = np.array([[sum(w.count("S") for w in ls[0]), sum(w.count("C") for w in ls[0]), sum(w.count("S") for L in ls[1:] for w in L), sum(w.count("C") for L in ls[1:] for w in L)] for _, ls in P], float)
        f = lambda t: (t[0] / (t[0] + t[1]), t[2] / (t[2] + t[3]))   # noqa: E731
        b = np.array([f(c[rng.integers(len(c), size=len(c))].sum(0)) for _ in range(2000)])
        a, m = f(c.sum(0))
        lo, hi = np.quantile(b[:, 0] - b[:, 1], [.025, .975])
        S.append({"seccion": s, "parrafos": len(c), "sh_pct_primera": 100 * a, "sh_pct_en_medio": 100 * m, "diferencia": 100 * (a - m), "ic95_inferior": 100 * lo, "ic95_superior": 100 * hi})
    td.pog.escribir("prueba_primeras_lineas_adicional.csv", R)
    td.pog.escribir("prueba_primeras_lineas_adicional_sh.csv", S)
    td.mostrar(R + S)


if __name__ == "__main__":
    main()
