"""Recuento previo a una posible prueba 83 (propuesta de Astra_6.3): correspondencias publicadas entre los fragmentos de
plantas de la sección farmacéutica y las plantas del herbario, y potencia que tendría la prueba. NO es la prueba 83.

La propuesta: si los fragmentos de una misma fila (junto a un mismo recipiente) remiten a plantas de un mismo pliego del
herbario más de lo esperado, la farmacia conservaría un índice visual del herbario.

Fuentes: R. Zandbergen, voynich.nu/q15 y /q19 (numeración de Th. Petersen, filas y correspondencias; leídas el 2026-12-21),
J. Stolfi, Note 091 (citada en esas páginas), y los comentarios de ZL3b. Cuadernillo, pliego y mano: ZL3b.

Uso:  python3 -I analisis/recuento_farmacia.py <carpeta_proyecto>
Escribe resultados/recuento_farmacia_{correspondencias,resumen,potencia}.csv.
"""
import csv
import itertools
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261283
REPLICAS, BARAJADOS = 500, 999

# filas de fragmentos: (primero, último) de cada tramo; los números 39 y 228 no existen
FILAS = {
    "88r": [[(1, 5)], [(6, 9)], [(10, 11)], [(12, 12)]], "88v": [[(13, 16)], [(17, 19)], [(20, 22)]],
    "89r1": [[(23, 26)], [(27, 29)], [(30, 32)]], "89r2": [[(33, 36)], [(37, 38)], [(40, 45)], [(46, 49)]],
    "89v2": [[(50, 54)], [(55, 57)], [(58, 61)]], "89v1": [[(62, 64)], [(65, 67)]],
    "99r": [[(68, 76)], [(77, 79)], [(80, 86)], [(87, 93)], [(94, 94)]],
    "99v": [[(95, 102)], [(103, 108)], [(109, 113)], [(114, 114)]],
    "100r": [[(115, 119)], [(120, 125)], [(126, 130)]], "100v": [[(131, 134)], [(135, 139)], [(140, 143)]],
    "101r": [[(144, 148), (158, 162)], [(149, 153), (163, 167)], [(154, 157), (168, 172)]],
    "101v": [[(173, 176), (186, 190)], [(177, 180), (191, 195)], [(181, 185), (196, 200)]],
    "102r1": [[(201, 201)], [(202, 202)], [(203, 204)]], "102r2": [[(205, 206)], [(207, 211)], [(212, 213)]],
    "102v2": [[(214, 220)], [(221, 227)], [(229, 233)]], "102v1": [[(234, 238)], [(239, 241)]],
}
MISMA = {54: "48v", 61: "48r", 203: "37v", 204: "1v", 205: "47v", 206: "32v", 212: "18v", 213: "23r", 240: "19r"}
PARECIDA = {11: "90r2", 22: "94v", 25: "57r", 28: "30r", 31: "33r", 35: "35v", 50: "10v", 56: "24r", 80: "51r", 94: "96v",
            95: "44r", 110: "34v", 116: "96v", 133: "13v", 136: "90v2", 150: "30v", 155: "49r", 168: "4v", 188: "37r",
            209: "53r", 225: "36r"}
PARECIDA_2 = {150: "55v"}                                   # segunda planta propuesta para el mismo fragmento
PETERSEN = {8: "15v", 26: "43v", 40: "87v", 52: "40v"}      # solo Petersen; Zandbergen, sin comprobar


def cabeceras():
    out = {}
    for raw in (ROOT / "datos/raw/ZL3b-n.txt").read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<f(\w+)>\s+<!(.*)>", raw)
        if m:
            out[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
    return out


def mide(pares, dest, estr, rs, n):
    """Parejas de la misma fila con el mismo pliego de herbario y p al barajar los destinos dentro de cada estrato."""
    i, j = pares
    obs = int((dest[i] == dest[j]).sum())
    k = np.argsort(rs.random((n, len(dest))) + estr * 10, axis=1)       # permuta dentro de estrato
    base = np.argsort(estr, kind="stable")
    d = np.empty((n, len(dest)), dest.dtype)
    d[:, base] = dest[k]
    nul = (d[:, i] == d[:, j]).sum(1)
    return obs, float(nul.mean()), (1 + int((nul >= obs).sum())) / (n + 1)


def parejas(filas):
    t = [(a, b) for a, b in itertools.combinations(range(len(filas)), 2) if filas[a] == filas[b]]
    return np.array(t, int).reshape(-1, 2).T


def simula(a):
    """Potencia: a cada fragmento emparejado le toca una planta; con prob. theta, una del pliego que «lleva» su fila."""
    nombre, frag, theta, acierto, hojas, semilla = a
    rs = np.random.default_rng([SEED, semilla])
    todos = [(p, f"{p}:{k}") for p, fs in FILAS.items() for k, f in enumerate(fs) for a_, b_ in f for _ in range(a_, b_ + 1)]
    pags = {p: k for k, p in enumerate(FILAS)}
    det = pr = 0
    for _ in range(REPLICAS):
        sel = frag if not isinstance(frag, int) else [todos[k] for k in rs.choice(len(todos), frag, replace=False)]
        fil = [f for _, f in sel]
        estr = np.array([pags[p] for p, _ in sel])
        pares = parejas(fil)
        pr += pares.shape[1]
        if not pares.shape[1]:
            continue
        lleva = {f: hojas[rs.integers(len(hojas))] for f in sorted(set(fil))}
        dest = np.array([lleva[f] if rs.random() < theta and rs.random() < acierto else hojas[rs.integers(len(hojas))] for f in fil])
        det += mide(pares, dest, estr, rs, BARAJADOS)[2] < .05
    return nombre, theta, acierto, pr / REPLICAS, det / REPLICAS


def escribir(nombre, filas):
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


def main():
    cab = cabeceras()
    donde = {x: (p, k + 1) for p, fs in FILAS.items() for k, f in enumerate(fs) for a, b in f for x in range(a, b + 1)}
    assert len(donde) == 239
    pliego = {f: d["Q"] + d["B"] for f, d in cab.items() if d.get("I") == "H"}
    num = {}
    for f, b in pliego.items():
        num.setdefault(b, len(num))
    C = []
    for grado, dic in (("misma planta", MISMA), ("cierto parecido", PARECIDA), ("cierto parecido (2.ª opción)", PARECIDA_2), ("solo Petersen", PETERSEN)):
        for it, h in dic.items():
            p, r = donde[it]
            C.append({"item": it, "farmacia": p, "fila": r, "pliego_farmacia": cab[p]["Q"] + cab[p]["B"], "herbario": h,
                      "pliego_herbario": pliego[h], "mano_herbario": cab[h].get("H", ""), "lengua_herbario": cab[h].get("L", ""), "grado": grado})
    C.sort(key=lambda c: (c["item"], c["grado"]))
    escribir("recuento_farmacia_correspondencias.csv", C)
    rs = np.random.default_rng([SEED, 1])
    pags = {p: k for k, p in enumerate(FILAS)}
    res = []
    conj = {"misma planta": [c for c in C if c["grado"] == "misma planta"],
            "misma planta o cierto parecido": [c for c in C if c["grado"] in ("misma planta", "cierto parecido")],
            "todas (una por fragmento)": [c for c in C if "2.ª" not in c["grado"]]}
    for nom, cs in conj.items():
        fil = [f"{c['farmacia']}:{c['fila']}" for c in cs]
        pares = parejas(fil)
        dest = np.array([num[c["pliego_herbario"]] for c in cs])
        o, m1, p1 = mide(pares, dest, np.array([pags[c["farmacia"]] for c in cs]), rs, 99999)
        _, m2, p2 = mide(pares, dest, np.zeros(len(cs), int), rs, 99999)
        por = {b: sum(c["pliego_farmacia"] == b for c in cs) for b in ("O2", "S1", "S2")}
        res.append({"conjunto": nom, "correspondencias": len(cs), "de_fragmentos": 239, "filas_con_dos_o_mas": len({f for f in fil if fil.count(f) > 1}),
                    "parejas_en_la_misma_fila": pares.shape[1], "en_pliego_88-89": por["O2"], "en_pliego_99-102": por["S1"], "en_pliego_100-101": por["S2"],
                    "parejas_mismo_pliego_herbario": o, "azar_dentro_de_pagina": m1, "p_dentro_de_pagina": p1, "azar_entre_paginas": m2, "p_entre_paginas": p2})
        for r in [f"{c['farmacia']} fila {c['fila']}: {c['herbario']} ({c['pliego_herbario']})" for c, f in zip(cs, fil) if fil.count(f) > 1]:
            print("   ", nom, r)
    escribir("recuento_farmacia_resumen.csv", res)
    for r in res:
        print(r)
    hojas = np.array([num[pliego[f]] for f in sorted(pliego)])
    print(len(hojas), "páginas de herbario en", len(num), "pliegos")
    casos = [(f"publicadas: {nom}", [(c["farmacia"], f"{c['farmacia']}:{c['fila']}") for c in cs]) for nom, cs in conj.items()]
    casos += [(f"{k} fragmentos al azar de los 239", k) for k in (40, 80, 120, 239)]
    tareas = [(n, f, th, ac, hojas) for n, f in casos for th in (.3, .5, .8) for ac in ((1.0,) if n.startswith("publicadas") else (1.0, .5))]
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(simula, [(*t, k) for k, t in enumerate(tareas)]))
    pot = [{"caso": n, "fragmentos_del_pliego_de_su_fila": th, "correspondencias_correctas": ac, "parejas_en_la_misma_fila": pr, "potencia": po} for n, th, ac, pr, po in R]
    escribir("recuento_farmacia_potencia.csv", pot)
    for p in pot:
        print(p)


if __name__ == "__main__":
    main()
