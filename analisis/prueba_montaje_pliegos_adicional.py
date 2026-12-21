"""Prueba 85, ANÁLISIS AÑADIDO TRAS VER LOS DATOS: ¿por qué se parecen tanto las dos hojas de un pliego?

Los pliegos sueltos ganan con claridad, pero el Voynich tiene dentro del pliego un parecido mayor que casi todos esos libros. Se mira:
  1. qué páginas del pliego se parecen: las de la misma cara de la piel (1r con 8v, 1v con 8r) o las de caras opuestas; y las que
     quedan juntas al leer el pliego doblado (1v con 8r) o abierto (8v con 1r). Intervalos del 95 % remuestreando pliegos;
  2. un sexto tipo de libro sin significado: la copiadora G4 que solo copia del pliego que tiene delante (su memoria empieza de
     cero en cada pliego), en 240 libros con la misma mezcla de palabras que los demás (0 a 90 %); se comparan los que tienen
     un parecido de hoja como el del Voynich (0,79 ± 0,15);
  3. los libros SP de la prueba, con ese mismo parecido de hoja, por clase de texto.

Uso:  python3 -I analisis/prueba_montaje_pliegos_adicional.py <carpeta_proyecto>
"""
import collections
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_montaje_pliegos as p85  # noqa: E402
import prueba_texto_pliegos as p84  # noqa: E402

LIBROS = 240


def libro_hoja_delante(s):
    M = p85.maqueta()
    rs = random.Random(p85.SEED + 700 + s)
    caras, mezcla = {}, rs.uniform(0, 0.9)
    for g in M["G"]:
        grupo = []
        for u in g["unidades"]:
            n = sum(sum(M["largo"][h]) for h in u)
            t = [w for L in p84.pis.pcl.copiadora(n + 60, rs, 1) for w in L][:n]
            assert len(t) == n
            grupo.append((u, t))
        todo = [w for _, t in grupo for w in t]
        for u, t in grupo:
            t = [rs.choice(todo) if rs.random() < mezcla else w for w in t]
            a = 0
            for h in u:
                r, v = M["largo"][h]
                caras[h] = (t[a:a + r], t[a + r:a + r + v])
                a += r + v
    F = p85.Fuente([w for h in sorted(caras) for c in caras[h] for w in c])
    a, hojas = 0, []
    for h in sorted(caras):
        x = []
        for c in caras[h]:
            x.append(F.t[a:a + len(c)])
            a += len(c)
        hojas.append(tuple(x))
    return p85.medir(F, hojas, M)


def paginas_del_pliego(rng):
    """Parecido tipificado de cada clase de pareja de páginas dentro del pliego, con la misma medida."""
    H = p84.cargar()
    D, E = p84.Diseno(H), p84.Espacio(H)
    pag = [(i, c) for i, h in enumerate(H) for c in "rv" if len(h["caras"][c]) >= p84.MIN_PAL]
    X = E.mat([H[i]["caras"][c] for i, c in pag], "ambas")
    S, pos = X @ X.T, {x: k for k, x in enumerate(pag)}
    datos = collections.defaultdict(dict)
    for k, ii in D.grupos.items():
        idx = [pos[i, c] for i in ii for c in "rv" if (i, c) in pos]
        v = np.array([S[x, y] for a, x in enumerate(idx) for y in idx[a + 1:]])
        for i, j in D.pliegos[k]:
            cen = D.N[j] - D.N[i] == 1 or (D.N[i], D.N[j]) == (108, 111)
            for nom, a, b in (("1v-8r, misma cara, enfrentadas al abrir el pliego por dentro", "v", "r"), ("8v-1r, misma cara, por fuera", "r", "v"),
                              ("1r-8r, caras opuestas", "r", "r"), ("1v-8v, caras opuestas", "v", "v")):
                if (i, a) in pos and (j, b) in pos:
                    datos[nom][i, j, bool(cen)] = (S[pos[i, a], pos[j, b]] - v.mean()) / v.std()
    out = []
    us = sorted({u for d in datos.values() for u in d})
    q = rng.integers(0, len(us), size=(5000, len(us)))
    for nom, d in datos.items():
        for et, vale in (("todos", lambda u: True), ("sin centrales", lambda u: not u[2])):
            x = np.array([d.get(u, np.nan) if vale(u) else np.nan for u in us])
            b = np.sort(np.nanmean(x[q], axis=1))
            out.append({"analisis": "páginas del pliego", "caso": nom, "pliegos": et, "n": int(np.isfinite(x).sum()), "valor": float(np.nanmean(x)),
                        "ic95_inf": float(b[125]), "ic95_sup": float(b[4874])})
    misma = np.array([np.nanmean([datos[n].get(u, np.nan) for n in datos if "misma" in n]) - np.nanmean([datos[n].get(u, np.nan) for n in datos if "opuestas" in n])
                      for u in us if sum(u in datos[n] for n in datos) == 4])
    nul = (rng.choice([-1, 1], size=(20000, len(misma))) * misma).mean(1)
    out.append({"analisis": "misma cara menos caras opuestas", "caso": "p de dos colas, signos al azar", "pliegos": "todos", "n": len(misma),
                "valor": float(misma.mean()), "p": float(((np.abs(nul) >= abs(misma.mean()) - 1e-12).sum() + 1) / 20001)})
    return out


if __name__ == "__main__":
    import csv
    filas = paginas_del_pliego(np.random.default_rng(p85.SEED + 500))
    with ProcessPoolExecutor(p85.PROCESOS) as ex:
        L = [f for f in ex.map(libro_hoja_delante, range(LIBROS), chunksize=8) if abs(f["hoja"] - 0.79) < 0.15]
    for m in p85.MEDIDAS:
        x = np.sort([f[m] for f in L])
        filas.append({"analisis": "copiadora que solo copia del pliego que tiene delante", "caso": m, "n": len(L), "valor": float(x.mean()),
                      "ic95_inf": float(np.percentile(x, 2.5)), "ic95_sup": float(np.percentile(x, 97.5))})
    with p85.LIBROS.open(encoding="utf-8") as fh:
        B = [f for f in csv.DictReader(fh) if f["montaje"] == "SP" and abs(float(f["hoja"]) - 0.79) < 0.15]
    for cl in ("con significado", "sin significado"):
        x = [float(f["pliego"]) for f in B if f["clase"] == cl]
        filas.append({"analisis": "libros SP con parecido de hoja como el del Voynich", "caso": cl, "n": len(x), "valor": float(np.mean(x)),
                      "ic95_inf": float(np.percentile(x, 2.5)), "ic95_sup": float(np.percentile(x, 97.5)),
                      "p": float(np.mean([z >= 0.36 for z in x]))})
    p84.escribir("prueba_montaje_pliegos_adicional.csv", filas)
    for f in filas:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})
    print("FIN")
