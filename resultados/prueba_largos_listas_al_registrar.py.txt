"""Prueba 117: ¿JUNTAN LAS LISTAS PALABRAS DE LARGO PARECIDO, COMO EL VOYNICH? (PREDICCIÓN SELLADA)

En el Voynich una palabra larga atrae a otra larga a su lado (103), y no pasa ni en la prosa ni en el verso (112). Quedaban las listas, donde palabras de la misma clase van seguidas.
Hay cinco en local, todas medievales o de tradición medieval:
  las voces mágicas del Ars notoria (392 palabras seguidas, sin sentido); el glosario de la Lingua ignota de Hildegarda (812 nombres inventados, por temas); los nombres que abren los artículos del
  diccionario de plantas de Ibn al-Baytar (la primera palabra de cada uno); y, como textos técnicos, los manuscritos médicos latinos de CREMMA, con sus líneas, y los árboles de Plinio.
Las listas se cortan en líneas como las del Voynich B. Medida de la 103: correlación entre los largos de dos palabras seguidas, menos la media de barajar dentro de la línea (nivel «línea») y dentro de
unas 1.000 palabras (nivel «bloque»), sin contar parejas casi iguales. Cada texto se compara con 200 trozos del Voynich B con el mismo número de palabras.
Regla: ALCANZA al Voynich si en el nivel de línea p < 0,01 y llega a la mitad del valor del B (0,11); queda POR DEBAJO si no llega al 2,5 % más bajo de los trozos del B; si no, NO SE PUEDE DECIR.
Control: a las mismas listas, barajadas, se les plantan vecinas de largo parecido (+0,11). Sin recetas ni tablas: no hay en local.

Uso:  python3 -I analisis/prueba_largos_listas.py <carpeta_proyecto> calibrar|comprobar
"""
import random
import re
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cierre_lenguas as p109  # noqa: E402
import tanda_diez as td  # noqa: E402

plv = td.plv
SEED, NOMBRE, VOYNICH_B, REPES, VECES, TROZOS = 20261317, "prueba_largos_listas", 0.11, 60, 1000, 200
MEDICOS = ["Egerton821", "H318", "CLM13027", "Latin16195", "Phi_10a135"]
LISTAS = ["Ars notoria (voces mágicas)", "Lingua ignota (nombres inventados)", "Ibn al-Baytar (nombres de plantas y remedios)"]
TODOS = LISTAS + ["Latín médico en manuscrito", "Latín (Plinio, árboles)"]


def en_lineas(ws, sem):
    td.h3.rs = random.Random(sem)
    return td.pog.pqr.con_paginas(td.h3.en_lineas(ws))


def textos(nom):
    D = td.ROOT / "datos/derivados"
    if nom.startswith("Ars"):
        return en_lineas((D / "ars_notoria_voces.txt").read_text(encoding="utf-8").split(), SEED)
    if nom.startswith("Lingua"):
        return en_lineas((D / "lingua_ignota_palabras.txt").read_text(encoding="utf-8").split(), SEED)
    if nom.startswith("Ibn"):
        ps = p109.parrafos(*next(t for t in p109.TEXTOS if t[0].startswith("Árabe (Ibn al-Baytar"))[1:])
        return en_lineas([ws[0] for ws in ps], SEED)
    if nom.startswith("Latín médico"):
        return [it for it in td.plr.pla.corpus() if any(m in str(it[0][0]) for m in MEDICOS)]
    ws = [w for p in p109.parrafos(*next(t for t in p109.TEXTOS if t[0] == nom)[1:]) for w in p]
    return en_lineas(ws[:25000], SEED)


def nivel(its, sem, veces):
    t, rng = plv.Texto(its), np.random.default_rng(sem)
    a, b = t.nivel("línea", rng, veces), t.nivel("bloque", rng, veces)
    return {"palabras_medidas": t.n, "linea": float(a[0]), "p_linea": float(a[1]), "bloque": float(b[0]), "p_bloque": float(b[1])}


def control(a):
    nom, planta, r = a
    its, rs = [(pg, list(L)) for pg, L in textos(nom)], random.Random(f"{SEED} {nom} {planta} {r}")
    s = [(L, j) for _, L in its for j in range(len(L))]
    v = [L[j] for L, j in s]
    rs.shuffle(v)
    for (L, j), w in zip(s, v):
        L[j] = w
    if planta:
        lar = [L for _, L in its if len(L) >= 5]

        def corr():
            x = [(len(a), len(b)) for L in lar for a, b in zip(L[1:-1], L[2:-1])]
            return np.corrcoef(np.array(x, float).T)[0, 1]
        c0 = corr()
        for _ in range(4000):
            if corr() - c0 >= VOYNICH_B:
                break
            for _ in range(max(1, len(lar) // 40)):        # cambia dos palabras de la misma línea si así las vecinas se parecen más
                L = rs.choice(lar)
                i, j = rs.sample(range(1, len(L) - 1), 2)
                f = lambda: sum(len(a) * len(b) for a, b in zip(L[1:-1], L[2:-1]))   # noqa: E731
                x = f()
                L[i], L[j] = L[j], L[i]
                if f() < x:
                    L[i], L[j] = L[j], L[i]
    return {"texto": nom, "plantado": planta, "repeticion": r, **nivel(its, SEED + r, 200)}


def calibrar():
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(control, [(n, p, r) for n in TODOS for p in (False, True) for r in range(REPES if n in LISTAS else 20)], chunksize=4))
    R = [{"texto": n, "plantado": p, "palabras_medidas": (g := [f for f in F if f["texto"] == n and f["plantado"] == p])[0]["palabras_medidas"], "detecta": statistics.mean(f["p_linea"] < .01 for f in g), "linea": statistics.mean(f["linea"] for f in g)} for n in TODOS for p in (False, True)]
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(117, NOMBRE, __file__, potencia=R,
                 lo_ya_visto="Pruebas 103 y 112: Voynich B +0,11 en el nivel de línea; prosa y verso, nada. Plinio y los manuscritos médicos forman parte de textos ya medidos juntos; las tres listas no se han medido.",
                 regla="Alcanza al Voynich si p < 0,01 en el nivel de línea y el valor llega a 0,055. Por debajo, si no llega al 2,5 % más bajo de 200 trozos del Voynich B del mismo tamaño. Si no, no se puede decir.",
                 prediccion=["Ninguna de las tres listas alcanza al Voynich B.", "Los dos textos técnicos tampoco, y quedan por debajo de sus trozos."])


def trozos(a):
    k, n = a
    its, rs, v = td.voynich("B"), random.Random(SEED + k), []
    lar = [sum(1 for _ in L[1:-1]) if len(L) >= 5 else 0 for _, L in its]
    for r in range(TROZOS // 4):
        i, t, c = rs.randrange(len(its)), [], 0
        while c < n:
            t.append(its[i % len(its)])
            c += lar[i % len(its)]
            i += 1
        v.append(nivel(t, SEED + 7 * k + r, 40)["linea"])
    return v


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    with ProcessPoolExecutor(9) as ex:
        F = [{"texto": n, **f} for n, f in zip(TODOS, ex.map(nivel, map(textos, TODOS), [SEED + 5] * 5, [VECES] * 5))]
        Z = list(ex.map(trozos, [(10 * i + j, f["palabras_medidas"]) for i, f in enumerate(F) for j in range(4)]))
    for i, f in enumerate(F):
        z = [x for j in range(4) for x in Z[4 * i + j]]
        lo, md, hi = (float(q) for q in np.quantile(z, (.025, .5, .975)))
        f.update(voynich_igual_tamano=md, voynich_minimo=lo, voynich_maximo=hi, veredicto="alcanza" if f["p_linea"] < .01 and f["linea"] >= VOYNICH_B / 2 else "por debajo" if f["linea"] < lo else "no se puede decir")
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.mostrar(F)
    print(d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
