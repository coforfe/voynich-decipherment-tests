"""Prueba 97: ¿PRODUCE UN TEXTO SIN SIGNIFICADO EL ORDEN DE PALABRAS DEL VOYNICH B? (PREDICCIÓN SELLADA)

La prueba 95 encontró en las primeras 7.000 palabras del Voynich B un orden entre palabras vecinas que no se explica por las
letras donde se tocan (0,078 bits), por encima de tres textos de autocopia. Tres textos son pocos: aquí se compara con cientos
de ventanas de cuatro generadores, y en las partes del Voynich B que no se habían medido.

Medida: la de la prueba 95 (información mutua entre palabras vecinas de la misma línea, sin la primera ni la última y sin
parejas casi iguales, menos la media de barajados que solo cambian de sitio palabras con la misma primera y última letra en
bloques de unas 1.000 palabras), con 50 barajados en vez de 10, en ventanas de 7.000 palabras.

Generadores (todos anteriores a esta prueba, sin ajustar nada):
  - Autocopia G4 (prueba 5).
  - Copiadora de línea (prueba 21), con K = 1, 4 y 8.
  - Escriba de la prueba 78 (copia, retoque, clave que empieza en cada línea, regla del margen), que cifra textos reales.
  - El mismo escriba cifrando los mismos textos con las palabras barajadas: no queda mensaje.
Control positivo: ocho lenguas, dos ventanas de cada una.

Dato principal: media de las ventanas 2 y 3 del Voynich B. Para cada generador, reparto de las medias de dos ventanas
independientes (todas las parejas de ventanas). Un generador reproduce el orden si su reparto llega al valor del Voynich
al menos el 5 % de las veces.

Fases: calibrar (generadores, lenguas y predicción) y comprobar (Voynich).
Uso:  python3 -I analisis/prueba_orden_generador.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import hashlib
import itertools
import json
import random
import shutil
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_gesto_inicio as pgi  # noqa: E402
import prueba_quitar_relleno as pqr  # noqa: E402

pe, h3, pcl = pqr.pe, pqr.h3, pqr.pcl
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261297
PRED = RES / "prueba_orden_generador_prediccion.json"
COPIA = RES / "prueba_orden_generador_al_registrar.py.txt"
W = 7000
VECES = 50
VENTANAS = 48
PROCESOS = 10
TEXTOS = pgi.CAL + pgi.NUEVOS[:2]
GENERADORES = ["autocopia", "copiadora", "escriba", "escriba barajado"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ medida
def bloques(items):
    """Bloque de unas 1.000 palabras (páginas enteras) de cada línea, como en la prueba 95."""
    out, n, b, previa = [], 0, 0, None
    for pg, L in items:
        if pg[0] != previa and n >= pqr.BLOQUE:
            b, n = b + 1, 0
        previa = pg[0]
        out.append(b)
        n += len(L)
    return out


CAJAS = {
    "bloque": lambda b, pg, j, n, w: (b, w[0], w[-1]),
    "página": lambda b, pg, j, n, w: (pg[0], w[0], w[-1]),
    "posición": lambda b, pg, j, n, w: (pg[0], pg[1], 0 if j == 0 else 2 if j == n - 1 else 1, w[0], w[-1]),
    "dos letras": lambda b, pg, j, n, w: (b, w[:2], w[-2:]),
}


def exceso(items, caja, rs, veces=VECES):
    """Orden interior menos la media de barajados que solo cambian de sitio palabras de la misma caja. (bits, z)"""
    inter = [(b, pg, L[1:-1]) for b, (pg, L) in zip(bloques(items), items) if len(L) >= 4]

    def mi(ls):
        return pe.info_mutua([(a, c) for L in ls for a, c in zip(L, L[1:]) if pe.sin_parecidas(a, c)])
    claves = [[caja(b, pg, j, len(L), w) for j, w in enumerate(L)] for b, pg, L in inter]
    nul = []
    for _ in range(veces):
        c = collections.defaultdict(list)
        for ks, (_, _, L) in zip(claves, inter):
            for k, w in zip(ks, L):
                c[k].append(w)
        for v in c.values():
            rs.shuffle(v)
        nul.append(mi([[c[k].pop() for k in ks] for ks in claves]))
    real, m = mi([L for *_, L in inter]), statistics.mean(nul)
    return real - m, (real - m) / (statistics.stdev(nul) or float("nan"))


# ------------------------------------------------------------------------------------------------ textos
def generar(tipo, k):
    """Una ventana de W palabras del generador, con semilla propia."""
    sem = SEED + 1000 * (1 + GENERADORES.index(tipo)) + k
    rs = random.Random(sem)
    if tipo == "autocopia":
        _, L = pe.cargar_autocopia()["autocopia"](W + 1500, rs, 0.45, 0.85, 0.3, 0.0, 300, 0.5)
        return "", pqr.recortar(pqr.con_paginas([x for x in L[2:] if x]), W)
    if tipo == "copiadora":
        K = (1, 4, 8)[k % 3]
        L = pcl.copiadora(W + 500, rs, k=K)
        L = L[1] if isinstance(L, tuple) else L
        return f"K={K}", pqr.recortar(pqr.con_paginas([x for x in L if x]), W)
    E = pgi.entorno()
    corto, largo = TEXTOS[k % len(TEXTOS)]
    E["pai"].h3.rs = random.Random(sem + 3)
    pal = list(pgi.psc.textos(E["pai"], [(corto, largo)])[corto])
    if tipo == "escriba barajado":
        rs.shuffle(pal)
    its = pgi.pgc.con_parrafos(E["correr"](pal, random.Random(sem + 1), "D", 0.0), E["largos"], random.Random(sem + 2))
    return corto, pqr.recortar(its, W)


def ventanas(items, w=W):
    out, act, n = [], [], 0
    for pg, L in items:
        if L:
            act.append((pg, L))
            n += len(L)
        if n >= w:
            out.append(act)
            act, n = [], 0
    return out


def lengua(nombre, w=W, cuantas=2):
    reales = {n: (f, d) for n, f, d in pe.REALES}
    h3.rs = random.Random(SEED + pqr.LENGUAS.index(nombre))
    pal = h3.leer_texto(*reales[nombre])[:cuantas * w + 500]
    return ventanas(pqr.con_paginas(h3.en_lineas(pal)), w)[:cuantas]


def tarea(a):
    tipo, k = a
    if tipo in GENERADORES:
        det, its = generar(tipo, k)
        casos = [(tipo, det, k, its)]
    else:
        casos = [("lengua", tipo, i, its) for i, its in enumerate(lengua(tipo))]
    out = []
    for t, det, i, its in casos:
        v, z = exceso(its, CAJAS["bloque"], random.Random(SEED + 77 * k + i))
        out.append({"tipo": t, "texto": det, "ventana": i, "palabras": sum(len(L) for _, L in its), "orden_bits": v, "z": z})
    return out


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


def pares(v):
    return sorted((a + b) / 2 for a, b in itertools.combinations(v, 2))


def cuantil(v, q):
    return sorted(v)[min(len(v) - 1, int(q * len(v)))]


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    tareas = [(g, k) for g in GENERADORES for k in range(VENTANAS)] + [(n, k) for k, n in enumerate(pqr.LENGUAS)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = [f for ff in ex.map(tarea, tareas) for f in ff]
    escribir("prueba_orden_generador_calibracion.csv", filas)
    G = {g: [f["orden_bits"] for f in filas if f["tipo"] == g] for g in GENERADORES}
    res = {g: {"media": statistics.mean(v), "sd": statistics.stdev(v), "maximo": max(v), "p95_media_de_dos": cuantil(pares(v), 0.95)}
           for g, v in G.items()}
    leng = {n: [f["orden_bits"] for f in filas if f["texto"] == n] for n in pqr.LENGUAS}
    techo = max(r["p95_media_de_dos"] for r in res.values())
    pasan = sum(statistics.mean(v) > techo for v in leng.values())
    dif = res["escriba"]["media"] - res["escriba barajado"]["media"]
    ee = (res["escriba"]["sd"] ** 2 / VENTANAS + res["escriba barajado"]["sd"] ** 2 / VENTANAS) ** 0.5
    doc = {"prueba": 97, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": sha(__file__),
           "parametros": {"palabras": W, "barajados": VECES, "ventanas_por_generador": VENTANAS},
           "generadores": res, "lenguas": leng, "techo_bits": techo, "lenguas_sobre_techo": f"{pasan} de {len(leng)}",
           "escriba_con_mensaje_menos_sin_mensaje": {"diferencia": dif, "error_estandar": ee},
           "informativa": pasan >= 6,
           "lo_ya_visto": "La ventana 1 del Voynich B (0,078) y la del A (0,023) en la prueba 95, con 10 barajados. De la ventana 2 del "
                          "B solo se vio lo que quedaba tras el filtro de la 95, mezclado con la 1 (0,039). En el piloto, con "
                          "lenguas y generadores, ninguna de 26 ventanas sin significado pasó de 0,054.",
           "regla": "Dato principal: media de las ventanas 2 y 3 del Voynich B. Un generador lo reproduce si al menos el 5 % de las "
                    "medias de dos ventanas suyas llegan a ese valor. El orden queda sin explicar si no lo reproduce ninguno de los "
                    "cuatro (hay que superarlos a todos, así que no se corrige por comparaciones). Informativa si al menos 6 de 8 "
                    "lenguas pasan el techo (el mayor de los cuatro percentiles 95).",
           "prediccion": ["El Voynich B queda por encima del techo: ningún generador reproduce su orden.",
                          "El Voynich A (una ventana) queda dentro de lo que dan los generadores.",
                          "El Voynich B queda por debajo de la mediana de las ocho lenguas."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print(json.dumps({k: doc[k] for k in ("generadores", "lenguas", "techo_bits", "lenguas_sobre_techo",
                                          "escriba_con_mensaje_menos_sin_mensaje", "informativa", "segundos")}, ensure_ascii=False, indent=1))


def lineas_voynich(x, cond=lambda m: True):
    return [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x and L and cond(m)]


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert sha(__file__) == doc["script_sha256"] == sha(COPIA), "el script cambió tras registrar"
    with (RES / "prueba_orden_generador_calibracion.csv").open(encoding="utf-8") as fh:
        cal = list(csv.DictReader(fh))
    G = {g: [float(f["orden_bits"]) for f in cal if f["tipo"] == g] for g in GENERADORES}
    filas = []
    for x in "BA":
        for i, its in enumerate(ventanas(lineas_voynich(x))):
            v, z = exceso(its, CAJAS["bloque"], random.Random(SEED + 500 + i + 10 * (x == "A")))
            filas.append({"tipo": f"Voynich {x}", "texto": f"{its[0][0][0]} a {its[-1][0][0]}", "ventana": i + 1,
                          "palabras": sum(len(L) for _, L in its), "orden_bits": v, "z": z})
    escribir("prueba_orden_generador.csv", filas)
    B = [f["orden_bits"] for f in filas if f["tipo"] == "Voynich B"]
    A = [f["orden_bits"] for f in filas if f["tipo"] == "Voynich A"]
    med = statistics.median(statistics.mean(v) for v in doc["lenguas"].values())
    res = []
    for nombre, v, dos in (("Voynich B, ventanas 2 y 3", statistics.mean(B[1:3]), True),
                           ("Voynich B, ventana 1 (ya vista)", B[0], False), ("Voynich A, ventana 1 (ya vista)", A[0], False)):
        for g in GENERADORES:
            ref = pares(G[g]) if dos else G[g]
            p = sum(r >= v for r in ref) / len(ref)
            res.append({"dato": nombre, "orden_bits": v, "generador": g, "parte_que_llega": p, "reproduce": p >= 0.05,
                        "techo_bits": doc["techo_bits"], "mediana_lenguas": med})
    escribir("prueba_orden_generador_resumen.csv", res)
    for f in filas + res:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
