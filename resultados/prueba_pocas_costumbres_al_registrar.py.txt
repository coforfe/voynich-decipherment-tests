"""Prueba 106: EL HERBARIO A, ¿USA UNAS POCAS COSTUMBRES DE ESCRITURA QUE SE REPITEN? (PREDICCIÓN SELLADA)

La 90 lo dejó sin decidir: su clasificador reconocía «pocas costumbres» poco más de la mitad de las veces. Aquí se repite con una medida pensada
para eso (pliegos_fabricados.py): además de los rasgos de la 90, si el centro de un montón predice hojas que no ha visto, si una mezcla de
nubes explica los pliegos mejor que una sola, y si las dos hojas caen en el mismo sitio de cada eje.
Mismo conjunto: 23 pliegos del herbario en lengua A y mano 1. LO QUE SALGA VALE SOLO PARA ÉL.

Clasificador: bosque aleatorio con libros fabricados y libros de textos reales. Examen: fabricados nuevos y textos reales de una lengua no vista.
Cortes: 5 % de error a cada lado, en libros con una fuerza parecida a la del Voynich.
Antes de mirar se mide también cuánto mejora la medida a la de la 90 (con los mismos libros), y si con más pliegos se podría decidir: el mismo
examen con 92 pliegos fabricados, cuatro veces más.
Piloto (sin el Voynich): la medida nueva acierta más o menos lo mismo que la de la 90. El límite parece estar en los datos, no en la medida.

Uso:  python3 -I analisis/pliegos_fabricados.py <carpeta_proyecto> generar
      python3 -I analisis/prueba_pocas_costumbres.py <carpeta_proyecto> calibrar|comprobar
"""
import datetime
import json
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pliegos_fabricados as pf  # noqa: E402

p90, p84, RES = pf.p90, pf.p90.p84, pf.p90.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261306
PRED = RES / "prueba_pocas_costumbres_prediccion.json"
COPIA = RES / "prueba_pocas_costumbres_al_registrar.py.txt"
ERROR = 0.05
MAS = {92: 400}                 # pliegos: libros por clase para entrenar (y la mitad para examinar)


def bosque(X, y):
    return RandomForestClassifier(500, min_samples_leaf=4, class_weight="balanced", random_state=SEED, n_jobs=8).fit(X, y)


def examinar(filas, fuerza, clase="ESTADOS", solo90=False, positivas=None):
    """Cortes y aciertos. Los textos reales de cada lengua los juzga un bosque que no ha visto esa lengua."""
    positivas = positivas or (clase,)
    ks = pf.tabla(filas)[1]
    X = pf.tabla(filas, sin=[k for k in ks if k not in p90.RASGOS] if solo90 else ())[0]
    c, j, o = (np.array([f[k] for f in filas], dtype=object) for k in ("clase", "juego", "obras"))
    y = np.isin(c, positivas)
    fz = np.array([float(f["fuerza"]) for f in filas])
    entra = c != "SEGUIDO" if "SEGUIDO" not in positivas else np.ones(len(c), bool)
    P = np.full(len(y), np.nan)
    P[j == "examen"] = bosque(X[(j != "examen") & entra], y[(j != "examen") & entra]).predict_proba(X[j == "examen"])[:, 1]
    for l in sorted(set(o) - {""}):
        ve = (j != "examen") & (o != l) & entra
        P[o == l] = bosque(X[ve], y[ve]).predict_proba(X[o == l])[:, 1]
    cerca = (fz > fuerza / 2) & (fz < fuerza * 2) & entra
    J = ("examen", "real")
    si = max(float(np.quantile(P[cerca & ~y & (j == g)], 1 - ERROR)) for g in J)
    no = min(float(np.quantile(P[cerca & y & (j == g)], ERROR)) for g in J)
    out = []
    for g in J:
        for cl in sorted(set(c[j == g])):
            q = (j == g) & (c == cl) & ((fz > fuerza / 2) & (fz < fuerza * 2))
            if q.any():
                out.append({"libros": {"examen": "fabricados", "real": "textos reales, lengua no vista"}[g], "clase": cl, "n": int(q.sum()),
                            "dice_si": float((P[q] >= si).mean()), "dice_no": float((P[q] <= no).mean()), "nota_media": float(P[q].mean())})
    return si, no, out


def _mas(a):
    n, i, veces = a
    E = p90.base()
    if len(E["largo"]) == 23:
        E["largo23"] = E["largo"]
    E["largo"] = E["largo23"] * (n // 23)
    out = [{"juego": "entreno" if (i * veces + r) % 3 else "examen", "obras": "", **pf.fabricado(c, np.random.default_rng([SEED, 50, n, i, r]))}
           for r in range(veces) for c in pf.CLASES]
    E["largo"] = E["largo23"]
    return out


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t0, filas = time.time(), pf.leer()
    fuerza = pf.voynich()[0]["fuerza"]                                    # lo único que se mira del Voynich
    si, no, exa = examinar(filas, fuerza)
    si90, no90, exa90 = examinar(filas, fuerza, solo90=True)
    print("23 pliegos", round(time.time() - t0), flush=True)
    tabla = [{"medida": "nueva", "pliegos": 23, "corte_si": si, "corte_no": no, **f} for f in exa]
    tabla += [{"medida": "la de la prueba 90", "pliegos": 23, "corte_si": si90, "corte_no": no90, **f} for f in exa90]
    with ProcessPoolExecutor(10) as ex:
        T = {n: [ex.submit(_mas, (n, i, 15)) for i in range(int(v * 1.5) // 15)] for n, v in MAS.items()}
        for n, fs in T.items():
            G = [f for x in fs for f in x.result()]
            X, c, j = pf.tabla(G)[0], np.array([f["clase"] for f in G]), np.array([f["juego"] for f in G])
            fz = np.array([f["fuerza"] for f in G])
            P, y, q = bosque(X[j != "examen"], (c == "ESTADOS")[j != "examen"]).predict_proba(X)[:, 1], c == "ESTADOS", (j == "examen") & (fz > fuerza / 2) & (fz < fuerza * 2)
            s, o = float(np.quantile(P[q & ~y], 1 - ERROR)), float(np.quantile(P[q & y], ERROR))
            for cl in pf.CLASES:
                z = q & (c == cl)
                tabla.append({"medida": "nueva", "pliegos": n, "corte_si": s, "corte_no": o, "libros": "fabricados", "clase": cl, "n": int(z.sum()),
                              "dice_si": float((P[z] >= s).mean()), "dice_no": float((P[z] <= o).mean()), "nota_media": float(P[z].mean())})
            print(n, "pliegos", round(time.time() - t0), flush=True)
    for f in tabla:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in f.items()})
    if "--piloto" in sys.argv:
        return
    p84.escribir("prueba_pocas_costumbres_calibracion.csv", tabla)
    pot = {f"{f['libros']}: {f['clase']}": f["dice_si"] if f["clase"] == "ESTADOS" else f["dice_no"] for f in exa}
    doc = {"prueba": 106, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": p84.sha(__file__),
           "motor_sha256": p84.sha(pf.__file__), "libros_sha256": p84.sha(pf.LIBROS), "corte_si": si, "corte_no": no, "fuerza_voynich": fuerza, "acierta": pot,
           "lo_ya_visto": "La prueba 90: nota 0,678 con el corte en 0,675, es decir, sin decidir. Aquí, del Voynich solo se ha mirado la fuerza.",
           "regla": "Pocas costumbres: sí si la nota llega a corte_si y también en al menos una de las otras dos transliteraciones; no si no pasa de "
                    "corte_no; entre medias, sin decidir. Con estos aciertos, un «sin decidir» no dice nada en contra ni a favor.",
           "prediccion": ["La nota no llega a corte_si: no sale un sí a pocas costumbres."], "segundos": round(time.time() - t0)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def versiones():
    """Los 23 pliegos en tres transliteraciones, y sin el primer signo de cada palabra."""
    import prueba_transliteraciones as ptr
    E, out = p90.base(), {}
    out["ZL (EVA)"] = pf.voynich()[0]
    P = [(a, b, c, [{x: [w[1:] for w in h[x] if len(w) > 1] for x in "rv"} for h in hh]) for a, b, c, hh in E["P"]]
    voc = lambda P: p90.p88.Vocab([w for *_, hh in P for c in hh for x in "rv" for w in c[x]])   # noqa: E731
    V = voc(P)
    out["ZL sin el primer signo"] = pf.rasgos(V, p90.hojas_de(P, V))[0]
    pcl = p84.pis.pcl
    antes, metas = pcl.todas, {a["folio"]: a for a, _ in pcl.todas}
    for nom, lim in (("Takahashi IT2a (EVA)", ptr.h3.limpiar_eva), ("Claston GC2a (v101)", ptr.limpiar_general)):
        pcl.todas = [(metas[a["folio"]], L) for a, L in ptr.lineas_con_meta(ptr.FICHEROS[nom], lim) if a["folio"] in metas]
        P = p90.conjunto()
        pcl.todas = antes
        V = voc(P)
        out[nom] = pf.rasgos(V, p90.hojas_de(P, V))[0]
    return out


def notas(filas, clase=("ESTADOS",)):
    """Nota de cada versión del Voynich con el bosque de todos los libros de entreno y reales, y encaje frente a los libros."""
    q = [f for f in filas if f["juego"] != "examen" and (f["clase"] != "SEGUIDO" or "SEGUIDO" in clase)]
    X, ks = pf.tabla(q)
    cl = bosque(X, np.isin([f["clase"] for f in q], clase))
    m, e = X.mean(0), X.std(0) + 1e-9
    Z = (X - m) / e
    ref = np.array([np.sort(((Z - z) ** 2).mean(1))[1:51].mean() for z in Z[::7]])
    out = []
    for nom, f in versiones().items():
        x = np.array([[float(f[k]) for k in ks]])
        out.append({"version": nom, "nota": float(cl.predict_proba(x)[0, 1]), "fuerza": f["fuerza"],
                    "percentil_encaje": float(100 * (ref < np.sort(((Z - (x - m) / e) ** 2).mean(1))[:50].mean()).mean())})
    return out


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    assert p84.sha(pf.__file__) == doc["motor_sha256"] and p84.sha(pf.LIBROS) == doc["libros_sha256"], "cambiaron el motor o los libros"
    out, si, no = notas(pf.leer()), doc["corte_si"], doc["corte_no"]
    for f in out:
        f.update(corte_si=si, corte_no=no, dice="sí" if f["nota"] >= si else "no" if f["nota"] <= no else "sin decidir")
    otras = [f["dice"] for f in out if f["version"].startswith(("Tak", "Cla"))]
    v = out[0]["dice"] if out[0]["dice"] != "sí" or "sí" in otras else "sin decidir"
    out[0].update(veredicto=v, prediccion=1, se_cumple=out[0]["dice"] != "sí")
    p84.escribir("prueba_pocas_costumbres.csv", out)
    for f in out:
        print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
