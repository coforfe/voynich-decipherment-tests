"""Prueba 125, comprobación AÑADIDA TRAS VER LOS DATOS: los mismos textos, con todo el azar fijado.

Al repetir la 125, tres medidas de los textos cifrados (vecinos_razon, orden_controlado_bits y contacto_bits) cambiaban un poco: se calculan con un generador de azar que los escribas ponen a cero antes de escribir y los
cifrados no, así que su estado dependía de qué textos hubiera medido antes el mismo proceso. El script sellado no se toca. Aquí se fija ese generador antes de medir cada texto y se vuelven a contar los rasgos.

Uso:  python3 -I analisis/prueba_cifrado_palabras_adicional.py <carpeta_proyecto>
"""
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cifrado_palabras as p125  # noqa: E402

td, er = p125.td, p125.er


def medir(a):
    s, m, nom, sem = a
    its = p125.texto((s, m, nom, sem))
    td.esc.entorno()["pai"].h3.rs = random.Random(sem + 3)
    return {"sistema": s, "texto": nom, "semilla": sem, **er.completo(its, sem)}


if __name__ == "__main__":
    d = td.abrir(p125.NOMBRE, p125.__file__)
    B, m = d["bandas"], d["elegido"]
    with ProcessPoolExecutor(p125.PROCESOS) as ex:
        F = list(ex.map(medir, [(s, m, n, p125.SEED + 90000 + 20 * (5 * c + i)) for s in ("mejor cifrado", "barajado", "sin cifrar") for i, n in enumerate(p125.NUEVOS) for c in range(p125.CLAVES)], chunksize=2))
    G = {"32": er.R32, "8": er.R8, "línea": er.RESERVADOS}
    R = []
    for s in ("mejor cifrado", "barajado", "sin cifrar"):
        ff = [f for f in F if f["sistema"] == s]
        R.append({"sistema": s, **{f"dentro, {n}": statistics.mean(er.p105.cuenta(f, B, r) for f in ff) for n, r in G.items()}, **{k: round(statistics.mean(f[k] for f in ff), 9) for k in ("vecinos_razon", "orden_controlado_bits", "contacto_bits")}})
    td.pog.escribir("prueba_cifrado_palabras_adicional.csv", R)
    td.mostrar(R)
