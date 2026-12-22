"""Prueba 92, análisis AÑADIDOS TRAS VER LOS DATOS (no cambian el veredicto).

1. Caras exteriores sin los pliegos centrales, y recto de una hoja con el verso de la siguiente en general: en el pliego central (44r-45v) las
   dos caras exteriores están separadas solo por dos hojas y la pintura podría llegar a través de ellas.
2. Lo mismo descontando que dos plantas ocupen el mismo sitio de la página (solape), que sube un poco la nota.
3. Cuántos calcos caben todavía: límite superior del 95 % para el exceso de nota, en proporción al de las páginas que hoy se tocan.
   Las fotos de 44r y 45v muestran además arriba, en el mismo sitio, una mancha verdosa que atraviesa varias hojas: se repite todo sin el
   15 % superior de las páginas.
   Y con un detector más estricto: las páginas que hoy se tocan encajan casi sin desplazamiento vertical, así que se admite solo hasta 2 casillas.
4. La hoja 12, perdida: ¿se calcaron 11v y 13r, que hoy se tocan solo porque falta?

Uso:  python3 -I analisis/prueba_calcos_pliegos_adicional.py <carpeta_proyecto>
"""
import sys
from pathlib import Path

import numpy as np

sys.argv = [sys.argv[0], sys.argv[1], "adicional"]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_calcos_pliegos as p92  # noqa: E402


def main():
    L, rs, filas = p92.Libro(), np.random.default_rng([p92.SEED, 9]), []
    S = L.notas()
    P = L.src["pint"].reshape(len(L.F), -1)
    so = np.corrcoef(P)
    le = L.lejos() & ~np.isnan(S) & ~np.isnan(so)
    a, b = np.polyfit(so[le], S[le], 1)
    Sa = S - (a * so + b)
    central = lambda p: p[-1][0] == p[-2][0] + 1   # noqa: E731
    sig = [((f, "r"), (f + 1, "v")) for f in range(1, 57)]
    sig = [p for p in sig if p[0] in L.ix and p[1] in L.ix]
    grupos = [("caras interiores", L.dentro), ("caras exteriores", L.fuera), ("caras exteriores sin pliegos centrales", [p for p in L.fuera if not central(p)]),
              ("caras exteriores, solo centrales", [p for p in L.fuera if central(p)]),
              ("caras exteriores sin 44r-45v", [p for p in L.fuera if p[1] != (44, "r")]),
              ("recto de una hoja y verso de la siguiente, sin pliegos centrales", [p for p in sig if p[0][0] % 8 != 4]), ("se tocan hoy", L.hoy)]
    for n, M in (("tal cual", S), ("sin el solape de las plantas", Sa)):
        c = L.control(M)
        for g, ps in grupos:
            v, p, k = p92.p_lejos(L.de(M, ps), c, rs)
            filas.append({"analisis": n, "caso": g, "parejas": k, "nota": v, "p": p})
    x = S[L.ix[(11, "v")], L.ix[(13, "r")]]
    mk, pi, k = L.m.copy(), L.src["pint"].copy(), int(.15 * p92.AL)
    L.m, L.src["pint"] = mk.copy(), pi.copy()
    L.m[:, :k], L.src["pint"][:, :k] = False, 0
    S2 = L.notas()
    L.m, L.src["pint"] = mk, pi
    c2 = L.control(S2)
    for g, ps in grupos + [("44r-45v", [p for p in L.fuera if p[1] == (44, "r")])]:
        v, p, n = p92.p_lejos(L.de(S2, ps), c2, rs)
        filas.append({"analisis": "sin el 15 % superior de la página", "caso": g, "parejas": n, "nota": v, "p": p})
    B = p92.p_dentro(list(p92.bloques(L, S2).values()))
    filas.append({"analisis": "sin el 15 % superior de la página", "caso": "caras interiores, nulo dentro del cuadernillo", "parejas": 21, "nota": B[0], "p": B[2]})
    p92.PASOS = [(y, x) for y in range(-2, 3) for x in range(-12, 13, 2)]
    S3 = L.notas()
    c3 = L.control(S3)
    for g, ps in grupos + [("44r-45v", [p for p in L.fuera if p[1] == (44, "r")])]:
        v, p, n = p92.p_lejos(L.de(S3, ps), c3, rs)
        filas.append({"analisis": "desplazamiento vertical de hasta 2 casillas", "caso": g, "parejas": n, "nota": v, "p": p})
    B = p92.p_dentro(list(p92.bloques(L, S3).values()))
    filas.append({"analisis": "desplazamiento vertical de hasta 2 casillas", "caso": "caras interiores, nulo dentro del cuadernillo", "parejas": 21, "nota": B[0], "p": B[2]})
    for g, ps in (("interior", L.dentro), ("exterior", L.fuera)):
        d3 = L.de(S3, ps)
        for k in np.argsort(-d3)[:3]:
            (a, ca), (b, cb) = ps[k][1:]
            filas.append({"analisis": f"las tres mejores parejas, detector estricto ({g})", "caso": f"{a}{ca}-{b}{cb}", "parejas": 1, "nota": float(d3[k]), "p": float((1 + (c3 >= d3[k]).sum()) / (1 + len(c3)))})
    h3 = L.de(S3, L.hoy)
    filas.append({"analisis": "desplazamiento vertical de hasta 2 casillas", "caso": "parte de las páginas que se tocan por encima del percentil 95 del fondo", "parejas": 55, "nota": float((h3 > np.percentile(c3, 95)).mean())})
    c, hoy = L.control(S), L.de(S, L.hoy)
    hoy, ex = hoy[~np.isnan(hoy)], None
    for g, ps in grupos[:3]:
        v = L.de(S, ps)
        v = v[~np.isnan(v)]
        ex = [(rs.choice(v, len(v)).mean() - c.mean()) / (rs.choice(hoy, len(hoy)).mean() - c.mean()) for _ in range(20000)]
        filas.append({"analisis": "exceso en proporción al de las páginas que se tocan", "caso": g, "parejas": len(v), "nota": float((v.mean() - c.mean()) / (hoy.mean() - c.mean())), "limite_95": float(np.percentile(ex, 95))})
    filas.append({"analisis": "hoja 12 perdida", "caso": "11v-13r: parte de las páginas que se tocan con una nota igual o menor", "parejas": 1, "nota": float(x), "p": float((hoy <= x).mean())})
    for f in filas:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()})
    p92.escribir("prueba_calcos_pliegos_adicional.csv", filas)


if __name__ == "__main__":
    main()
    print("FIN")
