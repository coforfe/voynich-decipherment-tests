"""Prueba 133: ¿CAMBIAN LOS DIBUJOS DEL HERBARIO SIGUIENDO EL ORDEN DE LOS PLIEGOS? (PREDICCIÓN SELLADA)

La 107 sacó un orden posible de los pliegos del herbario A solo de la forma de las palabras. El matiz de la tinta va con él (113); el grosor del trazo, no (118). Quedan los dibujos: si ese orden es el
de trabajo y quien dibujaba fue cambiando de costumbres, los dibujos también tendrían que cambiar a lo largo de él.
Rasgos por página ya medidos en las fotos, media de cada pliego, sin lo que predice el color del pergamino:
  FORMA     once de la prueba 79 (raíz, hojas, flores, porte, simetría, centro) y ocho de la 80 (densidad de tinta, borde, dimensión fractal, nervios, textura, detalle, trazos finos);
  PINTURA   de la prueba 87: tono del verde (claridad, a, b, dispersión), parte de verde, azul, rojo y ocre, y parte pintada.
Cada juego se resume en sus tres primeros componentes principales. Medida de la 113: parte del puesto en el orden que explican los tres (R²).
Regla: sí, si algún juego da p < 0,025 repartiendo los pliegos al azar (20.000 veces) y p <= 0,10 repartiéndolos dentro de su cuadernillo. Potencia: se planta en los rasgos sueltos, antes de
resumirlos, un cambio que sigue el orden en la mitad de ellos.

Uso:  python3 -I analisis/prueba_orden_dibujos.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_orden_tinta as p113  # noqa: E402
import tanda_diez as td  # noqa: E402

p87 = p113.p87
SEED, NOMBRE, VECES, SIMS, VECES_POT = 20261333, "prueba_orden_dibujos", 20000, 400, 999
FINAS, DETALLE = td.RES / "prueba_plantas_finas_rasgos.csv", td.RES / "prueba_plantas_detalle_rasgos.csv"
F79 = ["raiz_tercio_abajo", "raiz_franja_baja", "hojas_manchas", "hojas_tamano_log", "hojas_borde", "hojas_relleno", "flores_manchas", "flores_area", "porte_alto_ancho_log", "simetria", "centro_vertical"]
F80 = ["tinta_densidad", "tinta_raiz", "borde_rugosidad_log", "dimension_fractal", "nervios", "textura_fina", "detalle_relativo", "trazos_finos_log"]
PARTES = [0.0, 0.2, 0.35, 0.5, 0.7]


def leer(f, ks):
    with f.open(encoding="utf-8") as fh:
        return {r["folio"]: [float(r[k]) if r[k] else np.nan for k in ks] for r in csv.DictReader(fh)}


def datos(hoja_unica=None):
    """Por pliego, en el orden de hoy: cuadernillo, puesto recuperado y los rasgos de cada juego sin pergamino."""
    a, b = leer(FINAS, F79), leer(DETALLE, F80)
    fol, P = p87.leer(p87.RASGOS.read_text(encoding="utf-8"))
    verde = [p87.TONO.index(f"verde_{m}") for m in ("claridad", "a", "b", "dispersion")]
    fs = [f for f in fol if f in a and f in b]
    ii = [fol.index(f) for f in fs]
    J = {"forma": np.array([a[f] + b[f] for f in fs]), "pintura": np.column_stack([np.asarray(P["tono"], float)[ii][:, verde], np.asarray(P["paleta"], float)[ii]])}
    perg, hoja, U = np.asarray(P["pergamino"], float)[ii], np.array([int(f[:-1]) for f in fs]), []
    with p113.SERIE.open(encoding="utf-8") as fh:
        for f in csv.DictReader(fh):
            q, r = f["pliego"].split()
            x = sorted(int(v[1:]) for v in r.split("-"))
            if set(x) <= set(hoja):
                U.append((x[0], q, int(f["puesto"]), x if hoja_unica is None else [x[hoja_unica]]))
    U.sort(key=lambda u: u[0])
    med = lambda M: np.array([np.mean([np.nanmean(M[hoja == h], 0) for h in u[3]], 0) for u in U])   # noqa: E731
    p = p113.tipificar(med(perg))
    u_, d, _ = np.linalg.svd(p, full_matrices=False)
    A = np.column_stack([np.ones(len(p)), u_[:, :2] * d[:2]])
    out = {}
    for n, M in J.items():
        x = med(M)
        assert not np.isnan(x).any(), n
        out[n] = p113.tipificar(x - A @ np.linalg.lstsq(A, x, rcond=None)[0])
    return np.array([u[1] for u in U]), np.array([u[2] for u in U], float), out


def resumir(X):
    u, d, _ = np.linalg.svd(X - X.mean(0), full_matrices=False)
    return p113.tipificar(u[:, :3] * d[:3])


def cuenta(orden, q, X, veces, rng):
    Y = resumir(X)
    v = float(p113.medidas(orden[None], Y)[0][0])
    n = [p113.medidas(p113.barajar(orden, q, veces, rng, d), Y)[0] for d in (False, True)]
    return (v, float(n[0].mean()), *(float((1 + (x >= v - 1e-12).sum()) / (1 + veces)) for x in n))


def pasa(c):
    return bool(c[2] < .025 and c[3] <= .10)


def calibrar():
    q, o, D = datos()
    rng, n, R = np.random.default_rng([SEED, 1]), len(q), []
    s = p113.tipificar(np.argsort(np.argsort(o)).astype(float))
    for j, X in D.items():
        for parte in PARTES:
            c = 0
            for _ in range(SIMS):
                Y = X[rng.permutation(n)]
                k = rng.choice(X.shape[1], X.shape[1] // 2, replace=False)
                Y[:, k] = np.sqrt(1 - parte) * Y[:, k] + np.sqrt(parte) * s[:, None] * rng.choice([-1, 1], len(k))
                c += pasa(cuenta(o, q, p113.tipificar(Y), VECES_POT, rng))
            R.append({"juego": j, "rasgos": X.shape[1], "parte": parte, "detecta": c / SIMS})
    td.mostrar(R)
    print(n, "pliegos")
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(133, NOMBRE, __file__, pliegos=n, potencia=R, motor_113_sha256=td.pog.sha(p113.__file__), datos_sha256={f.name: td.pog.sha(f) for f in (p113.SERIE, FINAS, DETALLE, p87.RASGOS)},
                 lo_ya_visto="Pruebas 82 y 87: el tono del verde se parece más dentro del pliego, y el contorno quizá. Prueba 113: el matiz de la tinta va con el orden (p 0,0015); prueba 118: el trazo no. Ningún rasgo de los dibujos se ha cruzado con el orden.",
                 regla="Sí si algún juego da p < 0,025 al azar y p <= 0,10 dentro de los cuadernillos. Un no solo descarta cambios de la fuerza que la calibración detecta.",
                 prediccion=["La forma de los dibujos no va con el orden recuperado.", "La pintura tampoco."])


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    for f in (p113.SERIE, FINAS, DETALLE, p87.RASGOS):
        assert td.pog.sha(f) == d["datos_sha256"][f.name], "cambiaron los datos"
    rng, F = np.random.default_rng([SEED, 2]), []
    for nom, kw, hoy in (("orden recuperado", {}, False), ("orden de hoy", {}, True), ("añadido: primera hoja de cada pliego", {"hoja_unica": 0}, False), ("añadido: segunda hoja de cada pliego", {"hoja_unica": 1}, False)):
        q, o, D = datos(**kw)
        for j, X in D.items():
            c = cuenta(np.arange(len(q), dtype=float) if hoy else o, q, X, VECES, rng)
            F.append({"comparacion": nom, "juego": j, "pliegos": len(q), "valor": c[0], "azar": c[1], "p": c[2], "p_dentro_del_cuadernillo": c[3], "pasa": pasa(c)})
    for k in (0, 1):
        F[k].update(prediccion=k + 1, se_cumple=not F[k]["pasa"])
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.mostrar(F)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
