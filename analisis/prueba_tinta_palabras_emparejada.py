"""Prueba 49, CORRECCIÓN: PRIMERA Y ÚLTIMA PALABRA EN LAS MISMAS LÍNEAS.

La tabla de la prueba 49 da la primera palabra sobre las 910 líneas con 3 palabras o más, y la última solo sobre las 438
que tienen 6 o más: las dos cifras no salen de las mismas líneas y no se pueden restar. Lo señaló la revisión externa de
Astra_6.3 (2026-12-21). Aquí se comparan dentro de cada línea, sin volver a leer las fotos:

  - primera menos última palabra de la misma línea (positivo: el principio se ve más oscuro);
  - primera y última frente a la media de su línea, las dos en las mismas líneas;
  - recto, verso, escritura (media de los dos lados) y lomo (mitad de su diferencia), como en la prueba 49.

Intervalos del 95 % remuestreando hojas físicas enteras (sus dos caras juntas) y, para comparar con los publicados,
también páginas sueltas; 2000 veces cada uno. Es un análisis posterior a los datos, sin predicción registrada.

Uso:  python3 -I analisis/prueba_tinta_palabras_emparejada.py <carpeta_proyecto>
"""
import csv
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261249
VECES = 2000
GRUPOS = [("todas", 3, 999), ("3 a 5 palabras", 3, 5), ("6 o más palabras", 6, 999)]
MEDIDAS = {"primera_menos_ultima": lambda w: w[0] - w[-1],
           "primera_frente_a_media": lambda w: w[0] - statistics.mean(w),
           "ultima_frente_a_media": lambda w: w[-1] - statistics.mean(w)}
EFECTOS = ("recto", "verso", "escritura", "lomo")


def efectos(sumas):
    """sumas: lista de {lado: (suma, n)}."""
    m = {}
    for lado in ("recto", "verso"):
        n = sum(s[lado][1] for s in sumas if lado in s)
        if not n:
            return None
        m[lado] = sum(s[lado][0] for s in sumas if lado in s) / n
    m["escritura"] = (m["recto"] + m["verso"]) / 2
    m["lomo"] = (m["recto"] - m["verso"]) / 2
    return m


if __name__ == "__main__":
    lineas = {}
    with (RES / "prueba_tinta_palabras_detalle.csv").open(newline="") as fh:
        for r in csv.DictReader(fh):
            lineas.setdefault((r["folio"], r["lado"], int(r["linea"])), []).append((int(r["palabra"]), float(r["oscuridad"])))
    lineas = {k: [o for _, o in sorted(v)] for k, v in lineas.items()}
    filas = []
    for grupo, lo, hi in GRUPOS:
        sel = {k: w for k, w in lineas.items() if lo <= len(w) <= hi}
        for med, fun in MEDIDAS.items():
            fila = {"lineas": grupo, "medida": med, "n_recto": sum(k[1] == "recto" for k in sel),
                    "n_verso": sum(k[1] == "verso" for k in sel)}
            for unidad, clave in (("hojas", lambda f: f[:-1]), ("paginas", lambda f: f)):
                por = {}
                for (f, lado, _), w in sorted(sel.items()):
                    s, n = por.setdefault(clave(f), {}).get(lado, (0.0, 0))
                    por[clave(f)][lado] = (s + fun(w), n + 1)
                ids = sorted(por)
                base = efectos([por[i] for i in ids])
                rs = random.Random(SEED)
                boot = [b for b in (efectos([por[rs.choice(ids)] for _ in ids]) for _ in range(VECES)) if b]
                fila[f"n_{unidad}"] = len(ids)
                for e in EFECTOS:
                    v = sorted(b[e] for b in boot)
                    fila[e] = round(base[e], 4)
                    fila[f"{e}_ic95_inf_{unidad}"] = round(v[int(0.025 * len(v))], 4)
                    fila[f"{e}_ic95_sup_{unidad}"] = round(v[int(0.975 * len(v)) - 1], 4)
            filas.append(fila)
            print(f"{grupo:17} {med:23} " + "  ".join(
                f"{e} {fila[e]:+.2f} [{fila[e + '_ic95_inf_hojas']:+.2f}, {fila[e + '_ic95_sup_hojas']:+.2f}]" for e in EFECTOS),
                f" n={fila['n_recto']}+{fila['n_verso']} hojas={fila['n_hojas']}")
    with (RES / "prueba_tinta_palabras_emparejada.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
