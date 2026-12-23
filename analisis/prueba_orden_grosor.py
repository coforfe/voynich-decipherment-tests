"""Prueba 118: ¿VA TAMBIÉN EL GROSOR DEL TRAZO CON EL ORDEN DE LOS PLIEGOS? (PREDICCIÓN SELLADA)

La 113 vio que el matiz de la tinta acompaña al orden de los pliegos del herbario A que la 107 sacó solo de las palabras. Si ese orden es el de trabajo, también pueden seguirlo cosas de la pluma y
de la mano: aquí, el grosor del trazo, el alto de la letra y la separación de los renglones, medidos en la 91 en las mismas fotos y no usados en la 113.
Media por pliego (21 con fotos), quitado lo que explican el pergamino y la claridad de la tinta (un trazo oscuro se mide más ancho). Mismas cuentas que en la 113:
  TRES      parte del puesto en el orden que explican juntos grosor, alto y renglón (R²);
  GROSOR    lo mismo con el grosor solo.
Regla: sí, si alguna da p < 0,025 repartiendo los pliegos al azar (20.000 veces) y p <= 0,10 repartiéndolos dentro de su cuadernillo. Potencia: se plantan cambios que siguen el orden.

Uso:  python3 -I analisis/prueba_orden_grosor.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_orden_tinta as p113  # noqa: E402
import tanda_diez as td  # noqa: E402

p91, p87 = p113.p91, p113.p87
SEED, NOMBRE, VECES, SIMS, VECES_POT = 20261318, "prueba_orden_grosor", 20000, 400, 999
RASGOS, PARTES = ["grosor", "alto_letra", "renglon"], [0.0, 0.2, 0.35, 0.5, 0.7]


def datos(quitar=("claridad",), hoja_unica=None):
    """Por pliego: cuadernillo, puesto recuperado y los tres rasgos de la escritura, sin pergamino ni lo pedido en «quitar»."""
    with p91.RASGOS.open(encoding="utf-8") as fh:
        R = list(csv.DictReader(fh))
    _, B = p87.leer(p87.RASGOS.read_text(encoding="utf-8"))
    hoja = np.array([int(f["folio"][:-1]) for f in R])
    num = lambda k: np.array([float(f[k]) if f[k] else np.nan for f in R])   # noqa: E731
    X, T, P = np.column_stack([num(k) for k in RASGOS]), np.column_stack([num(k) for k in p91.TINTA]), np.asarray(B["pergamino"], float)
    U = []
    with p113.SERIE.open(encoding="utf-8") as fh:
        for f in csv.DictReader(fh):
            q, r = f["pliego"].split()
            a, b = (int(v[1:]) for v in r.split("-"))
            s = np.isin(hoja, (a, b)) & ~np.isnan(X).any(1) & ~np.isnan(T).any(1)
            if set(hoja[s]) == {a, b}:
                U.append((a, q, int(f["puesto"]), s))
    U.sort(key=lambda u: u[0])

    def med(M):
        return np.array([np.mean([M[u[3] & (hoja == h)].mean(0) for h in (sorted(set(hoja[u[3]])) if hoja_unica is None else [sorted(set(hoja[u[3]]))[hoja_unica]])], 0) for u in U])
    x, t, p = med(X), med(T), med(P)
    p = (p - p.mean(0)) / (p.std(0) + 1e-9)
    u_, d, _ = np.linalg.svd(p, full_matrices=False)
    cols = [np.ones(len(x)), u_[:, :2] * d[:2]]
    if "claridad" in quitar:
        cols.append(t[:, 0])
    if "tinta" in quitar:
        cols.append(t)
    if "sitio de hoy" in quitar:
        cols.append(np.arange(len(x), dtype=float))
    A = np.column_stack(cols)
    x = x - A @ np.linalg.lstsq(A, x, rcond=None)[0]
    return np.array([u[1] for u in U]), np.array([u[2] for u in U], float), p113.tipificar(x), [int(u[0]) for u in U]


def cuentas(orden, q, X, veces, rng):
    """{medida: (valor, azar, p, p dentro del cuadernillo)}"""
    out = {}
    libre, dentro = p113.barajar(orden, q, veces, rng, False), p113.barajar(orden, q, veces, rng, True)
    for n, Y in (("tres", X), ("grosor", X[:, :1])):
        v = p113.medidas(orden[None], Y)[0][0]
        a, b = p113.medidas(libre, Y)[0], p113.medidas(dentro, Y)[0]
        out[n] = (float(v), float(a.mean()), float((1 + (a >= v - 1e-12).sum()) / (1 + veces)), float((1 + (b >= v - 1e-12).sum()) / (1 + veces)))
    return out


def pasa(c):
    return c[2] < .025 and c[3] <= .10


def calibrar():
    q, o, X, _ = datos()
    rng, n, R = np.random.default_rng([SEED, 1]), len(q), []
    for donde in ("los tres rasgos", "solo el grosor"):
        for parte in PARTES:
            c = np.zeros(3)
            for _ in range(SIMS):
                s = p113.tipificar(np.argsort(np.argsort(o)).astype(float))
                Y = X[rng.permutation(n)]
                k = slice(0, 3) if donde == "los tres rasgos" else slice(0, 1)
                Y[:, k] = np.sqrt(1 - parte) * Y[:, k] + np.sqrt(parte) * s[:, None] * rng.choice([-1, 1], Y[:, k].shape[1])
                e = cuentas(o, q, p113.tipificar(Y), VECES_POT, rng)
                a = [pasa(e["tres"]), pasa(e["grosor"])]
                c += [*a, any(a)]
            R.append({"cambio_en": donde, "parte": parte, "tres": c[0] / SIMS, "grosor": c[1] / SIMS, "alguna": c[2] / SIMS})
    td.mostrar(R)
    print(n, "pliegos")
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(118, NOMBRE, __file__, pliegos=n, potencia=R, motor_113_sha256=td.pog.sha(p113.__file__), seriacion_sha256=td.pog.sha(p113.SERIE), rasgos_sha256=td.pog.sha(p91.RASGOS),
                 lo_ya_visto="Prueba 91: la claridad de la tinta (z 3,5) y el grosor del trazo (z 3,1) van por pliegos. Prueba 113: el matiz de la tinta va con el orden (p 0,0015), y con el sitio de hoy descontado baja a p 0,053. El grosor, el alto y el renglón no se han cruzado con el orden.",
                 regla="Sí si alguna de las dos cuentas da p < 0,025 al azar y p <= 0,10 dentro de los cuadernillos.", prediccion=["El orden recuperado no va con la escritura (ninguna de las dos cuentas pasa la regla)."])


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(p113.SERIE) == d["seriacion_sha256"] and td.pog.sha(p91.RASGOS) == d["rasgos_sha256"], "cambiaron los datos"
    rng, F = np.random.default_rng([SEED, 2]), []
    for nom, kw, hoy in (("orden recuperado", {}, False), ("orden de hoy", {}, True), ("añadido: sin los tres tonos de la tinta", {"quitar": ("claridad", "tinta")[1:]}, False), ("añadido: sin el sitio de hoy", {"quitar": ("claridad", "sitio de hoy")}, False),
                         ("añadido: primera hoja de cada pliego", {"hoja_unica": 0}, False), ("añadido: segunda hoja de cada pliego", {"hoja_unica": 1}, False)):
        q, o, X, _ = datos(**kw)
        orden = np.arange(len(q), dtype=float) if hoy else o
        for m, c in cuentas(orden, q, X, VECES, rng).items():
            F.append({"comparacion": nom, "medida": m, "pliegos": len(q), "valor": c[0], "azar": c[1], "p": c[2], "p_dentro_del_cuadernillo": c[3], "pasa": pasa(c)})
    q, o, X, _ = datos()
    for k, n in enumerate(RASGOS):
        F.append({"comparacion": "añadido: rasgo suelto", "medida": n, "pliegos": len(q), "valor": float(np.corrcoef(o, X[:, k])[0, 1])})
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.mostrar(F)
    print(d["prediccion"], "se cumple:", not (F[0]["pasa"] or F[1]["pasa"]))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
