"""Prueba 65: ¿SE ESCRIBIÓ APARTE LA COLUMNA DE INICIALES? (LA TINTA DEL MARGEN IZQUIERDO)

Si el escriba hubiera escrito primero, de arriba abajo, la palabra inicial de cada línea (o su primer signo) y después
el resto de las líneas, las primeras palabras de líneas seguidas compartirían carga de tinta: se parecerían entre sí más
que a la segunda palabra de su propia línea. Se usa la oscuridad palabra a palabra de la prueba 49 (120 páginas del
herbario a 2000 px; resultados/prueba_tinta_palabras_detalle.csv), sin volver a leer imágenes.

La sombra del lomo y la iluminación cambian con la posición en la página, así que en cada página se quita a la
oscuridad un ajuste por mínimos cuadrados en la posición horizontal (centro de la palabra, grado 2) y vertical (número de
línea, grado 2). Con el residuo se mide:
  - columna: correlación entre la palabra 1 de una línea y la palabra 1 de la línea siguiente;
  - controles verticales: lo mismo con la palabra 2, y con la última palabra;
  - fila: correlación entre la palabra 1 y la palabra 2 de la misma línea, y entre la 2 y la 3;
  - corte: diferencia absoluta media de oscuridad entre las palabras 1 y 2, frente a la de las palabras 2 y 3.
Predicción de una pasada aparte: columna > controles verticales, columna > fila (1-2), y corte 1-2 > corte 2-3.
Intervalos del 95 % remuestreando páginas (2000 veces).

Uso:  python3 -I analisis/prueba_tinta_margen.py <carpeta_proyecto>
"""
import collections
import csv
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261265
VECES = 2000


def residuos(filas):
    x = np.array([(int(f["x0"]) + int(f["x1"])) / 2 for f in filas], float)
    y = np.array([int(f["linea"]) for f in filas], float)
    d = np.array([float(f["oscuridad"]) for f in filas])
    x, y = (x - x.mean()) / (x.std() or 1), (y - y.mean()) / (y.std() or 1)
    X = np.column_stack([np.ones_like(x), x, x * x, y, y * y])
    b, *_ = np.linalg.lstsq(X, d, rcond=None)
    return d - X @ b


def paginas():
    filas = list(csv.DictReader((RES / "prueba_tinta_palabras_detalle.csv").open(encoding="utf-8")))
    por = collections.defaultdict(list)
    for f in filas:
        por[f["folio"]].append(f)
    out = {}
    for fol, fs in por.items():
        if len(fs) < 20:
            continue
        r = residuos(fs)
        lin = collections.defaultdict(dict)
        for f, v in zip(fs, r):
            lin[int(f["linea"])][int(f["palabra"])] = (v, int(f["de"]))
        out[fol] = [lin[k] for k in sorted(lin)]
    return out


def pares(pags, tipo):
    """Pares (a, b) de residuos para cada tipo de medida, por página."""
    out = {}
    for fol, lineas in pags.items():
        p = []
        for i, L in enumerate(lineas):
            n = max(v[1] for v in L.values())
            sig = lineas[i + 1] if i + 1 < len(lineas) else None
            if tipo == "columna" and sig and 1 in L and 1 in sig:
                p.append((L[1][0], sig[1][0]))
            elif tipo == "vertical_2" and sig and 2 in L and 2 in sig:
                p.append((L[2][0], sig[2][0]))
            elif tipo == "vertical_ultima" and sig and n >= 3 and n in L:
                m = max(v[1] for v in sig.values())
                if m >= 3 and m in sig:
                    p.append((L[n][0], sig[m][0]))
            elif tipo == "fila_1_2" and 1 in L and 2 in L:
                p.append((L[1][0], L[2][0]))
            elif tipo == "fila_2_3" and 2 in L and 3 in L:
                p.append((L[2][0], L[3][0]))
        out[fol] = p
    return out


def corr(p):
    a = np.array(p)
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


def corte(p):
    a = np.array(p)
    return float(np.mean(np.abs(a[:, 0] - a[:, 1])))


def main():
    rs = random.Random(SEED)
    pags = paginas()
    tipos = ["columna", "vertical_2", "vertical_ultima", "fila_1_2", "fila_2_3"]
    por = {t: pares(pags, t) for t in tipos}
    fols = sorted(pags)

    def medidas(muestra):
        junta = {t: [x for f in muestra for x in por[t][f]] for t in tipos}
        m = {f"r_{t}": corr(junta[t]) for t in tipos}
        m["corte_1_2"], m["corte_2_3"] = corte(junta["fila_1_2"]), corte(junta["fila_2_3"])
        m["columna_menos_vertical_2"] = m["r_columna"] - m["r_vertical_2"]
        m["columna_menos_vertical_ultima"] = m["r_columna"] - m["r_vertical_ultima"]
        m["columna_menos_fila_1_2"] = m["r_columna"] - m["r_fila_1_2"]
        m["corte_1_2_menos_2_3"] = m["corte_1_2"] - m["corte_2_3"]
        return m

    real = medidas(fols)
    boot = [medidas([rs.choice(fols) for _ in fols]) for _ in range(VECES)]
    filas = []
    for k, v in real.items():
        vs = sorted(b[k] for b in boot)
        filas.append({"medida": k, "valor": v, "ic95_inferior": vs[int(0.025 * VECES)], "ic95_superior": vs[int(0.975 * VECES) - 1],
                      "parejas": len([x for f in fols for x in por[k[2:]][f]]) if k.startswith("r_") else ""})
        print(f"{k:32} {v:+.3f}  [{filas[-1]['ic95_inferior']:+.3f}, {filas[-1]['ic95_superior']:+.3f}]  {filas[-1]['parejas']}")
    print("páginas:", len(fols))
    with (RES / "prueba_tinta_margen.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
