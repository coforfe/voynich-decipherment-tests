"""Pruebas 52-54: ¿ES SÓLIDO EL ENLACE DE LAS INICIALES DE LÍNEA?

Las pruebas 39, 47, 50 y 51 encontraron que la primera letra de cada línea depende de la de la línea anterior (se evita
repetirla y hay parejas preferidas, comunes a los escribas). Aquí se busca lo que lo desharía:

52. OTRAS TRANSLITERACIONES. El mismo cálculo con la de Takahashi (IT2a, EVA) y la de Glen Claston (GC2a, alfabeto v101,
    que segmenta los glifos de otra manera), por lengua de Currier y por escriba. En las dos EVA, además, la correlación de
    las parejas preferidas con las de ZL (prueba 51).
53. POSICIÓN Y MAQUETA. El barajado de referencia mezcla las líneas siguientes dentro de la página. Como dentro de una
    página casi no hay dos líneas en el mismo lugar, el control de posición baraja ENTRE páginas, solo entre líneas del
    mismo escriba, la misma sección y el mismo lugar en el párrafo (2.ª ... 6.ª o más) o en la página; también con la
    misma longitud (tercios, dentro de la página), y por separado las parejas de líneas largas y las de líneas cortas
    (las que rodean un dibujo suelen ser cortas).
54. QUÉ LLEVA EL ENLACE. Información mutua (menos la del barajado dentro de la página) entre rasgos de una línea y de la
    siguiente: inicial, primera palabra, segunda letra, última letra, longitud. Lo que la palabra añade a su inicial se
    mide barajando solo entre líneas con la misma inicial (arriba o abajo, según el caso): si no añade nada, la regla es
    de la letra. Si la última letra de una línea se enlazara con la de la siguiente, habría también «rima». Control:
    las lenguas en líneas (las que tienen texto suficiente).

Uso:  python3 -I analisis/prueba_iniciales_robustez.py <carpeta_proyecto>
"""
import collections
import csv
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402
import prueba_iniciales_secciones as pis  # noqa: E402
import prueba_sustitutos_comunes as psc  # noqa: E402
import prueba_transliteraciones as ptr  # noqa: E402

pcl, pe, h3 = ec.pcl, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261252
VECES = 200


# --------------------------------------------------------------------------------------------- herramientas comunes
def lineas_numeradas(todas):
    """[(meta + pos_parrafo + pos_pagina, palabras)], con la posición de la línea en su párrafo y en su página."""
    out, folio, pp, pg = [], None, 0, 0
    for m, L in todas:
        if m["folio"] != folio:
            folio, pp, pg = m["folio"], 0, 0
        if m["ini"]:
            pp = 0
        pp += 1
        pg += 1
        out.append(({**m, "pos_parrafo": pp, "pos_pagina": pg, "n": len(out)}, L))
    return out


def parejas_lineas(lineas, k=1):
    """Parejas (meta_i, L_i, meta_j, L_j) de líneas a distancia k de la misma página y el mismo párrafo."""
    out = []
    for i in range(len(lineas) - k):
        cad = lineas[i:i + k + 1]
        if all(a[0]["folio"] == b[0]["folio"] and not a[0]["fin"] and not b[0]["ini"] and a[1] and b[1]
               for a, b in zip(cad, cad[1:])):
            out.append((lineas[i][0], lineas[i][1], lineas[i + k][0], lineas[i + k][1]))
    return out


def lineas_lengua(nombre_fichero, carpeta):
    pal = h3.leer_texto(nombre_fichero, carpeta)
    its = [(pg, L) for _, L, pgs in pe.ventanas(pe.con_paginas(h3.en_lineas(pal[:20050])), 20000, 1) for pg, L in zip(pgs, L)]
    return [({"folio": pg[0], "ini": False, "fin": False, "n": n}, L) for n, (pg, L) in enumerate(its)]


def enlace(par, f, g, rs, estrato=None, veces=VECES, sin_iguales=False, entre_paginas=False):
    """Información mutua entre f(línea i) y g(línea i+1), menos la media de barajar las líneas siguientes dentro de cada
    página (y, si se da, dentro de cada estrato), sin emparejar nunca una línea consigo misma. Devuelve bits, z, % misma (si f y g son comparables) y su esperado.
    Con entre_paginas, se baraja dentro de cada estrato sin atender a la página.
    Con sin_iguales, la información se calcula solo con las parejas de valor distinto, en el real y en cada barajado."""
    a = [f(mi, Li) for mi, Li, _, _ in par]
    b = [g(mj, Lj) for _, _, mj, Lj in par]
    clave = [((None if entre_paginas else mi["folio"]), estrato(mi, Li, mj, Lj) if estrato else 0) for mi, Li, mj, Lj in par]
    filtro = (lambda xs: [(x, y) for x, y in xs if x != y]) if sin_iguales else list
    real = pe.info_mutua(filtro(zip(a, b)))
    ids_a, ids_b = [mi.get("n") for mi, _, _, _ in par], [mj.get("n") for _, _, mj, _ in par]
    bases, mismas = [], []
    for _ in range(veces):
        bb = pis.barajar_abajo(clave, ids_a, ids_b, b, rs)       # sin emparejar nunca una línea consigo misma
        bases.append(pe.info_mutua(filtro(zip(a, bb))))
        mismas.append(100 * sum(x == y for x, y in zip(a, bb)) / len(a))
    mu, sd = statistics.mean(bases), statistics.stdev(bases)
    return {"parejas": len(par), "bits": real - mu, "z": (real - mu) / sd if sd else float("nan"),
            "misma_pct": 100 * sum(x == y for x, y in zip(a, b)) / len(a), "misma_esperada_pct": statistics.mean(mismas)}


INI = lambda m, L: L[0][0]                       # noqa: E731
PRIMERA = lambda m, L: L[0]                      # noqa: E731
DOS = lambda m, L: L[0][:2]                      # noqa: E731
ULT = lambda m, L: L[-1][-1]                     # noqa: E731
DOS_FIN = lambda m, L: L[-1][-2:]                # noqa: E731


def largo(m, L):
    return min(len(L), 12) // 3                  # 0-2, 3-5, 6-8, 9-11, 12+ palabras


def correlacion_parejas(par1, par2, rs):
    """Como la prueba 51: correlación de los residuos de parejas de iniciales distintas entre dos conjuntos de líneas."""
    p1 = [(mi["folio"], Li[0][0], Lj[0][0]) for mi, Li, mj, Lj in par1]
    p2 = [(mi["folio"], Li[0][0], Lj[0][0]) for mi, Li, mj, Lj in par2]
    r1 = psc.residuos(p1, psc.esperado(p1, rs))
    r2 = psc.residuos(p2, psc.esperado(p2, rs))
    return psc.corr(*r1, *r2)


def guardar(nombre, filas):
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


def muestra(d):
    return " ".join(f"{k}={v:+.3f}" if isinstance(v, float) else f"{k}={v}" for k, v in d.items())


# ------------------------------------------------------------------------------------------------------- pruebas
def prueba_52(rs):
    filas = []
    base_zl = {}
    for nombre, fichero in ptr.FICHEROS.items():
        todas = lineas_numeradas(ptr.lineas_con_meta(fichero, h3.limpiar_eva if "EVA" in nombre else ptr.limpiar_general))
        grupos = {f"Currier {x}": [t for t in todas if t[0].get("L") == x] for x in "AB"}
        grupos.update({f"Escriba {e}": [t for t in todas if t[0].get("H") == e] for e in "123"})
        for g, lin in grupos.items():
            par = parejas_lineas(lin)
            m = enlace(par, INI, INI, rs)
            m2 = enlace(parejas_lineas(lin, 2), INI, INI, rs, veces=100)
            m3 = enlace(par, INI, INI, rs, veces=100, sin_iguales=True)   # como la prueba 50: se barajan todas y se quitan las iguales
            fila = {"transliteracion": nombre, "grupo": g, **m, "a_dos_lineas_bits": m2["bits"], "a_dos_lineas_z": m2["z"],
                    "sin_iguales_bits": m3["bits"], "sin_iguales_z": m3["z"], "r_parejas_con_ZL": "", "r_casillas": ""}
            if nombre.startswith("ZL"):
                base_zl[g] = par
            elif "EVA" in nombre:
                r, n = correlacion_parejas(par, base_zl[g], rs)
                fila["r_parejas_con_ZL"], fila["r_casillas"] = r, n
            filas.append(fila)
            print("52", nombre[:12], g, muestra({k: v for k, v in fila.items() if k not in ("transliteracion", "grupo")}), flush=True)
    guardar("prueba_iniciales_transliteraciones.csv", filas)


def prueba_53(rs, lineas):
    filas = []
    grupos = {"Currier A": [t for t in lineas if t[0].get("L") == "A"], "Currier B": [t for t in lineas if t[0].get("L") == "B"]}
    for g, lin in grupos.items():
        par = parejas_lineas(lin)
        med = statistics.median(len(L) for _, L in lin)
        tercios = sorted(len(L) for _, L in lin)
        t1, t2 = tercios[len(tercios) // 3], tercios[2 * len(tercios) // 3]
        ter = lambda n: 0 if n <= t1 else (1 if n <= t2 else 2)      # noqa: E731
        mismo = lambda f: (lambda mi, Li, mj, Lj: (mj.get("H"), mj.get("I"), f(mj)))      # noqa: E731
        casos = [
            ("barajado en la página (referencia)", par, None, False),
            ("barajado entre páginas: mismo escriba, sección y lugar en el párrafo", par, mismo(lambda m: min(m["pos_parrafo"], 6)), True),
            ("barajado entre páginas: mismo escriba, sección y lugar en la página", par, mismo(lambda m: min(m["pos_pagina"], 12)), True),
            ("barajado entre páginas: mismo escriba y sección (sin lugar)", par, mismo(lambda m: 0), True),
            ("barajado en la página entre líneas de longitud parecida (tercios)", par, lambda mi, Li, mj, Lj: ter(len(Lj)), False),
            ("sin la primera línea del párrafo ni la última", [p for p in par if not p[0]["ini"] and not p[2]["fin"]], None, False),
            (f"solo líneas largas (las dos > {med:g} palabras)", [p for p in par if len(p[1]) > med and len(p[3]) > med], None, False),
            (f"solo líneas cortas (las dos ≤ {med:g} palabras)", [p for p in par if len(p[1]) <= med and len(p[3]) <= med], None, False),
        ]
        for nombre, pp, est, entre in casos:
            m = enlace(pp, INI, INI, rs, estrato=est, entre_paginas=entre)
            filas.append({"grupo": g, "control": nombre, **m})
            print("53", g, nombre[:40], muestra(m), flush=True)
    guardar("prueba_iniciales_posicion.csv", filas)


SEGUNDA = lambda m, L: L[0][1:2]                 # noqa: E731
RESTO = lambda m, L: L[0][1:]                    # noqa: E731
EST_I = lambda mi, Li, mj, Lj: Li[0][0]          # noqa: E731  barajar solo entre parejas con la misma inicial arriba
EST_J = lambda mi, Li, mj, Lj: Lj[0][0]          # noqa: E731  barajar solo entre líneas siguientes con la misma inicial
RASGOS_54 = [("inicial → inicial", INI, INI, None),
             ("primera palabra → inicial, más allá de su inicial", PRIMERA, INI, EST_I),
             ("inicial → segunda letra, más allá de la inicial", INI, SEGUNDA, EST_J),
             ("inicial → resto de la primera palabra, más allá de la inicial", INI, RESTO, EST_J),
             ("última letra → inicial", ULT, INI, None), ("última letra → última letra", ULT, ULT, None),
             ("dos últimas letras → dos últimas letras", DOS_FIN, DOS_FIN, None),
             ("longitud → inicial", largo, INI, None), ("inicial → longitud", INI, largo, None),
             ("inicial → longitud, más allá de la longitud de la línea de arriba", INI, largo, lambda mi, Li, mj, Lj: largo(mi, Li)),
             ("inicial → longitud, más allá de la de arriba y de si es la última del párrafo", INI, largo,
              lambda mi, Li, mj, Lj: (mj["fin"], largo(mi, Li))),
             ("longitud → longitud", largo, largo, None)]


def prueba_54(rs, lineas):
    filas = []
    fuentes = {"Voynich A": [t for t in lineas if t[0].get("L") == "A"], "Voynich B": [t for t in lineas if t[0].get("L") == "B"],
               "Voynich estrellas (texto corrido)": [t for t in lineas if t[0].get("I") == "S"]}
    for nombre, f, d in pe.REALES:
        fuentes[nombre] = lineas_lengua(f, d)
    for fuente, lin in fuentes.items():
        par = parejas_lineas(lin)
        if len(par) < 100:
            print("54", fuente, f"solo {len(par)} parejas: se omite", flush=True)
            continue
        for r, f, g, est in RASGOS_54:
            m = enlace(par, f, g, rs, estrato=est, veces=100 if fuente.startswith("Voynich") else 50)
            filas.append({"fuente": fuente, "tipo": "Voynich" if fuente.startswith("Voynich") else "Lengua real", "rasgo": r, **m})
        print("54", fuente, " | ".join(f"{x['rasgo'][:18]} {x['bits']:+.3f} ({x['z']:.1f})" for x in filas[-len(RASGOS_54):]), flush=True)
    guardar("prueba_iniciales_unidad.csv", filas)


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    lineas = lineas_numeradas(pcl.todas)
    prueba_52(rs)
    prueba_53(rs, lineas)
    prueba_54(rs, lineas)
    print("FIN")
