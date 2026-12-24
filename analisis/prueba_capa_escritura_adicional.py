"""Cuentas añadidas a la prueba 140 DESPUÉS de ver sus resultados (no forman parte de la predicción sellada).

La prueba 140 dio que copiar o retocar lo ya escrito en la página ahorra muy poco en el Voynich (0,03-0,07 bits por palabra), menos que en cualquier texto de control. Dos comprobaciones:
  1. ¿Depende del orden de la escalera? Allí la copia se añadía después del sitio en la línea. Aquí se añade antes: justo detrás de las palabras sueltas.
  2. ¿Qué pone el LÉXICO? El primer escalón de la 140 juntaba dos cosas: deletrear la palabra signo a signo (trigramas de signos aprendidos en otros pliegos) y conocerla de otros pliegos
     (su frecuencia). Aquí se separan: primero solo el deletreo y luego el léxico. Lo que ahorra el léxico dice cuánto vale haber visto antes la palabra entera.
Escalera de esta cuenta: deletreo, + léxico, + copia y retoque, + sitio en la línea, + páginas vecinas, + forma de la anterior. El último escalón es el mismo modelo que en la 140.
Se mide en los tres bloques del Voynich y, en su mismo formato, en los cuatro escribas sin mensaje, cinco textos de lengua llana, los manuscritos y dos textos cifrados enteros (prueba 139).

Uso:  python3 -I analisis/prueba_capa_escritura_adicional.py <carpeta_proyecto>
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas  # noqa: E402
import capas_controles as cc  # noqa: E402

td = cc.td
SEED, NOMBRE = 20261344, "prueba_capa_escritura_adicional"
OTRA = [("deletreo", ["nuevo"]), ("+ léxico", ["frecuencia"]), ("+ copia y retoque", ["rep1", "rep2_4", "arriba", "pagina", "sigue", "ret_cerca", "ret_pagina", "ret_sigue"]), ("+ sitio en la línea", ["nuevo_sitio", "sitio"]),
        ("+ páginas vecinas", ["vecinas"]), ("+ forma de la anterior", ["contacto", "inercia", "forma"])]
AH = ["léxico", "copia y retoque", "sitio en la línea", "páginas vecinas", "forma de la anterior"]
CASOS = [("escriba", e, 20261339 + 120) for e in cc.ESCRIBAS] + [("llano", n, 20261339 + 130) for n in cc.NUEVOS] + [("manuscritos",)] + [("mezcla", n, "completo", 1.0, 20261339 + 101) for n in cc.NUEVOS[:2]]


def medir(a):
    caso, blo = a
    cc.p130.N = cc.p131.N = cc.N
    capas.ESCALERA = OTRA + capas.ESCALERA[6:]
    if caso == "Voynich":
        its, pl = capas.bloque(blo, td.pcl.todas)
        T, f = capas.Texto(its, pl, capas.PLIEGUES[blo], td.signos, identidad=False), {"formato": blo, "familia": "Voynich", "texto": blo}
    else:
        T, f = cc.preparar(caso, blo, identidad=False)[0], {k: v for k, v in cc.ficha(caso, blo).items() if k in ("formato", "familia", "texto")}
    b, rs = T.ajustar()["bits"], np.random.default_rng(SEED)
    f.update({"palabras": T.n, "distintas": T.V, **{f"bits, {n}": float(x) for (n, _), x in zip(OTRA, b.mean(1))}})
    for i, a_ in enumerate(AH):
        m, lo, hi = capas.intervalo(b[i] - b[i + 1], T.pg, rs)
        f.update({f"ahorro, {a_}": m, f"ahorro, {a_}, inf": lo, f"ahorro, {a_}, sup": hi})
    return f


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        F = list(ex.map(medir, [(c, blo) for blo in capas.BLOQUES for c in ["Voynich"] + CASOS]))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    for f in F:
        print(f["formato"][:10], f["familia"][:10].ljust(10), f["texto"][:26].ljust(26), "deletreo %.2f" % f["bits, deletreo"], " ".join(f"{a} %.3f" % f[f"ahorro, {a}"] for a in AH), "queda %.2f" % f["bits, + forma de la anterior"])
