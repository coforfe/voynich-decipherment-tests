"""Prueba 113: EL ORDEN DE LOS PLIEGOS RECUPERADO EN LA 107, ¿VA CON LA TINTA? (PREDICCIÓN SELLADA)

La 107 dejó un orden posible de los pliegos del herbario A, sacado solo de la forma de las palabras, y avisó de que el texto no puede demostrar que
sea el de escritura. La tinta es una pista ajena al texto: si se escribieron en ese orden y la tinta fue cambiando, tendrá que ir con él.
Datos: tinta de la prueba 91 (claridad, a y b respecto al pergamino de al lado), media de cada pliego, sin lo que predice el color del pergamino. Hay fotos
de 21 de los 23 pliegos (cuadernillos A a G).
Dos medidas, cada una con p < 0,025:
  TENDENCIA   parte de la tinta que explica el puesto en el orden (R² del puesto con los tres tonos);
  CADENA      diferencia de tinta entre pliegos seguidos en ese orden (menor que al azar).
Nulo: 20.000 repartos de los pliegos. Condición: p <= 0,10 barajando solo dentro de cada cuadernillo, para que no baste con que los cuadernillos
de hoy tengan tintas distintas. El mismo examen con el orden de hoy y con el color del pergamino sirve de comparación.
Potencia: se añade a tintas barajadas un cambio que sigue el orden.

Uso:  python3 -I analisis/prueba_orden_tinta.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import datetime
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_tinta_pliegos as p91  # noqa: E402

p84, p87, RES = p91.p84, p91.p87, p91.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261313
PRED = RES / "prueba_orden_tinta_prediccion.json"
COPIA = RES / "prueba_orden_tinta_al_registrar.py.txt"
SERIE = RES / "prueba_orden_pliegos_seriacion.csv"
VECES, SIMS, VECES_POT = 20000, 400, 999
PARTES = [0.0, 0.2, 0.35, 0.5, 0.7]


def datos():
    """Por pliego con fotos, en el orden de hoy: cuadernillo, puesto recuperado, tinta (tres tonos) y pergamino."""
    with p91.RASGOS.open(encoding="utf-8") as fh:
        R = list(csv.DictReader(fh))
    f87, B = p87.leer(p87.RASGOS.read_text(encoding="utf-8"))
    assert f87 == [f["folio"] for f in R]
    hoja = np.array([int(f["folio"][:-1]) for f in R])
    T = np.array([[float(f[k]) if f[k] else np.nan for k in p91.TINTA] for f in R])
    P = np.asarray(B["pergamino"], float)
    with SERIE.open(encoding="utf-8") as fh:
        serie = [(int(f["puesto"]), f["pliego"]) for f in csv.DictReader(fh)]
    U = []
    for puesto, x in serie:
        q, r = x.split()
        a, b = (int(v[1:]) for v in r.split("-"))
        s = np.isin(hoja, (a, b)) & ~np.isnan(T).any(1)
        if set(hoja[s]) == {a, b}:
            U.append((a, q, puesto, s))
    U.sort(key=lambda u: u[0])
    med = lambda M: np.array([np.mean([M[u[3] & (hoja == h)].mean(0) for h in sorted(set(hoja[u[3]]))], 0) for u in U])   # noqa: E731
    t, p = med(T), med(P)
    p = (p - p.mean(0)) / (p.std(0) + 1e-9)
    u_, d, _ = np.linalg.svd(p, full_matrices=False)
    p3 = u_[:, :2] * d[:2]
    A = np.column_stack([np.ones(len(t)), p3])
    t = t - A @ np.linalg.lstsq(A, t, rcond=None)[0]
    return np.array([u[1] for u in U]), np.array([u[2] for u in U], float), tipificar(t), tipificar(p3)


def tipificar(x):
    return (x - x.mean(0)) / x.std(0)


def medidas(orden, X):
    """orden: matriz veces x pliegos. Devuelve tendencia (R²) y cadena (menos la diferencia media entre seguidos)."""
    r = np.argsort(np.argsort(orden, axis=1), axis=1).astype(float)
    z = tipificar(r.T).T
    Q = np.linalg.qr(X - X.mean(0))[0]
    r2 = ((z @ Q) ** 2).sum(1) / X.shape[0]
    Y = X[np.argsort(r, axis=1)]
    return r2, -(np.diff(Y, axis=1) ** 2).mean((1, 2))


def barajar(orden, q, veces, rng, dentro):
    M = np.tile(orden, (veces, 1))
    if not dentro:
        return rng.permuted(M, axis=1)
    for c in np.unique(q):
        i = np.nonzero(q == c)[0]
        M[:, i] = rng.permuted(M[:, i], axis=1)
    return M


def examen(orden, q, X, veces, rng):
    v = [x[0] for x in medidas(orden[None], X)]
    out = {}
    for nom, d in (("libre", False), ("dentro del cuadernillo", True)):
        n = medidas(barajar(orden, q, veces, rng, d), X)
        out[nom] = [(v[k], float(n[k].mean()), float((1 + (n[k] >= v[k] - 1e-12).sum()) / (1 + veces))) for k in (0, 1)]
    return out


def pasa(e, k):
    return e["libre"][k][2] < .025 and e["dentro del cuadernillo"][k][2] <= .10


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    q, o, X, _ = datos()
    rng, n, pot = np.random.default_rng([SEED, 1]), len(q), []
    for forma in ("tendencia", "ida y vuelta"):
        for parte in PARTES:
            c = np.zeros(3)
            for _ in range(SIMS):
                t = np.argsort(np.argsort(o)) / (n - 1)
                s = tipificar(np.cos(np.pi * t * (1 if forma == "tendencia" else 2)))
                Y = tipificar(np.sqrt(1 - parte) * X[rng.permutation(n)] + np.sqrt(parte) * s[:, None] * rng.choice([-1, 1], 3))
                e = examen(o, q, Y, VECES_POT, rng)
                a = [pasa(e, k) for k in (0, 1)]
                c += [*a, any(a)]
            pot.append({"cambio": forma, "parte_de_la_tinta": parte, "tendencia": c[0] / SIMS, "cadena": c[1] / SIMS, "alguna": c[2] / SIMS})
            print(pot[-1])
    if "--piloto" in sys.argv:
        return print(n, "pliegos")
    p84.escribir("prueba_orden_tinta_calibracion.csv", pot)
    doc = {"prueba": 113, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": p84.sha(__file__), "pliegos": n,
           "seriacion_sha256": p84.sha(SERIE), "tinta_sha256": p84.sha(p91.RASGOS), "potencia": pot,
           "lo_ya_visto": "Prueba 91: la tinta va por pliegos, y los pliegos de signos parecidos tienen tintas algo parecidas dentro del cuadernillo sin llegar al corte "
                          "(p 0,0535). Con esos mismos datos, una relación débil es posible. No se ha cruzado la tinta con el orden recuperado.",
           "regla": "Sí si alguna de las dos medidas da p < 0,025 con el reparto libre y p <= 0,10 dentro de los cuadernillos. Un no solo descarta que la tinta siga ese "
                    "orden con la fuerza que la calibración detecta.",
           "prediccion": ["El orden recuperado no va con la tinta (ninguna medida pasa la regla)."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    assert p84.sha(SERIE) == doc["seriacion_sha256"] and p84.sha(p91.RASGOS) == doc["tinta_sha256"], "cambiaron los datos"
    q, o, X, P = datos()
    rng, out = np.random.default_rng([SEED, 2]), []
    for nom, orden, Y in (("orden recuperado y tinta", o, X), ("orden recuperado y claridad sola", o, X[:, :1]), ("orden recuperado y pergamino", o, P),
                          ("orden de hoy y tinta", np.arange(len(q), dtype=float), X)):
        e = examen(orden, q, Y, VECES, rng)
        for k, m in enumerate(("tendencia", "cadena")):
            a, b = e["libre"][k], e["dentro del cuadernillo"][k]
            out.append({"comparacion": nom, "medida": m, "pliegos": len(q), "valor": a[0], "azar": a[1], "p": a[2], "p_dentro_del_cuadernillo": b[2], "pasa": pasa(e, k)})
    out[0].update(prediccion=1, se_cumple=not (out[0]["pasa"] or out[1]["pasa"]))
    p84.escribir("prueba_orden_tinta.csv", out)
    for f in out:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
