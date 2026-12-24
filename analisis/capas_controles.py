"""Textos de control de las pruebas 139 a 143 y su medida con el modelo de capas (capas.py). No mide nada por sí solo.

Cada texto se reparte en páginas del tamaño de las de un bloque del Voynich, con sus mismos pliegos (del Voynich solo se usa cuántas palabras hay en cada página y a qué pliego pertenece).
  mezcla        texto real cifrado palabra a palabra, con relleno copiado entre medias (el generador de la prueba 130): se pide la parte de palabras con mensaje, de 0 a 1
  escriba       los escribas sin mensaje de las pruebas 78, 105, 110 y 131
  galimatías    los 38 textos sin sentido escritos a mano por voluntarios (Gaskell y Bowern 2022; prueba 35). No lo hemos fabricado nosotros
  llano         texto real sin cifrar, partido en líneas
  manuscritos   manuscritos medievales latinos con sus líneas reales (prueba 40). No los hemos fabricado nosotros
"""
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas  # noqa: E402
import prueba_cifrado_relleno as p130  # noqa: E402
import prueba_escriba_corregido as p131  # noqa: E402

td = p130.td
N = 11000
p130.N = p131.N = N                      # los generadores escriben 10.000 palabras; aquí hacen falta algunas más para llenar el formato de las estrellas (10.361)
CAL, NUEVOS = p130.p125.CAL, p130.p125.NUEVOS
ESCRIBAS = ["escriba de la 78", "escriba de la 105", "escriba de la 110", "escriba de la 131"]
OTRAS = ["Alemán temprano (Ackermann)", "Occitano (trovadores)", "Hebreo (Albo)", "Árabe (Ibn Battuta)", "Turco anatolio (Dede Korkut)", "Persa (Saadi)"]
SIN_MENSAJE = ("relleno solo", "escriba", "galimatías")


def texto(caso):
    """→ (líneas con su página, parte de las palabras que lleva mensaje, si está en EVA, si puede quedarse corto)"""
    k = caso[0]
    if k == "mezcla":
        _, nom, cif, f, sem = caso
        its, marcas, _, _ = p130.generar(nom, cif, 1 - f, sem)
        return its, sum(x is not None for x in marcas) / len(marcas), True, False
    if k == "escriba":
        _, nom, sem = caso
        if nom == "escriba de la 131":
            m = json.loads(td.rutas(p131.NOMBRE)[0].read_text(encoding="utf-8"))["elegido"]
            T = p131.CAL + p131.NUEVOS
            return p131.generar(m, T[sem % len(T)], sem), 0.0, True, False
        return td.escriba(nom, sem, N), 0.0, True, False
    if k == "galimatías":
        import prueba_galimatias_humano as pgh
        return [x for f in sorted(pgh.GB.glob("*.txt")) for x in pgh.leer(f)], 0.0, False, True
    if k == "llano":
        if caso[1] in td.REALES:
            its = td.real(caso[1], caso[2], N)
        else:                                                   # textos que solo están en la lista de los que tienen párrafos (Descartes, Plinio): las mismas líneas, con sus palabras seguidas
            td.h3.rs = random.Random(f"{caso[2]} {caso[1]}")
            its = td.pog.pqr.con_paginas(td.h3.en_lineas(p130.llano(caso[1])[:N]))
        return its, 1.0, False, sum(len(L) for _, L in its) < N         # un texto con menos palabras (Plinio, Ackermann) se queda sin las últimas páginas del formato
    if k == "manuscritos":
        return td.manuscritos(N), 1.0, False, False
    raise ValueError(caso)


def familia(caso):
    return "relleno solo" if caso[0] == "mezcla" and caso[3] == 0 else caso[0]


def ficha(caso, blo):
    return {"formato": blo, "familia": familia(caso), "texto": caso[1] if len(caso) > 1 else "", "cifrado": caso[2] if caso[0] == "mezcla" else "", "mensaje_pedido": caso[3] if caso[0] == "mezcla" else "",
            "semilla": caso[-1] if len(caso) > 2 else ""}


def preparar(caso, blo, cambiar=None, identidad=True):
    """Texto de control puesto en el formato de un bloque. cambiar: función que se aplica a cada palabra ya escrita."""
    its, men, eva, corto = texto(caso)
    if cambiar:
        its = [(m, [cambiar(w) for w in L]) for m, L in its]
    its, pl = capas.calzar(its, capas.formato(blo, td.pcl.todas), corto)
    return capas.Texto(its, pl, capas.PLIEGUES[blo], td.signos if eva else None, identidad), men


def resumen(T, o, sem):
    """Fila con la nota de cada escalón y las ganancias de la capa de identidad."""
    b = o["bits"]
    f = {"palabras": T.n, "distintas": T.V, **{f"bits, {n}": float(x) for n, x in zip(o["escalones"], b.mean(1))}}
    if len(b) == 8:
        for n, d in (("ganancia", b[5] - b[7]), ("ganancia_orden", b[5] - b[6]), ("ganancia_asunto", b[6] - b[7])):
            m, lo, hi = capas.intervalo(d, T.pg, np.random.default_rng(sem))
            f.update({n: m, f"{n}_inf": lo, f"{n}_sup": hi})
    return f


def medir(a):
    caso, blo, sem = a
    T, men = preparar(caso, blo)
    return {**ficha(caso, blo), "parte_con_mensaje": men, **resumen(T, T.ajustar(), sem)}
