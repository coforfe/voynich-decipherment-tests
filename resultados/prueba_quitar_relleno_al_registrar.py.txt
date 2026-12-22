"""Prueba 95: ¿APARECE UNA LENGUA AL QUITAR LAS PALABRAS QUE PARECEN COPIADAS? (PREDICCIÓN SELLADA)

Entre los cifrados de la época que se han probado, los que más se acercan al Voynich mezclan el mensaje con palabras de
relleno (nulas) copiadas de lo ya escrito, a veces con un signo cambiado: el nomenclátor con nulas (prueba 7) y el escriba
de las pruebas 32-36. Hasta ahora solo se habían FABRICADO textos así. Aquí se intenta deshacerlos: se quita lo que parece
relleno y se mira si lo que queda tiene el orden de una lengua.

Filtro: una palabra de cuatro signos o más se quita si es igual a otra, o difiere en un solo signo, de alguna palabra de la
línea anterior o de lo que va de su propia línea. Es el relleno que se puede ver; el que se copia de más lejos no se
distingue de una palabra frecuente. El mínimo de cuatro signos se eligió en el piloto, con lenguas y controles (sin él, el
filtro se lleva las palabras cortas que una lengua repite de verdad); no se ha pasado ningún filtro por el Voynich.

Medida principal: ORDEN MÁS ALLÁ DEL CONTACTO. Información mutua entre cada palabra y la siguiente (orden interior de la
prueba 17), sin la primera ni la última palabra de la línea y sin parejas iguales o casi iguales, frente a diez barajados que solo
cambian de sitio palabras con la MISMA primera y última letra dentro de un bloque de unas 1.000 palabras: las letras de
contacto de cada pareja no cambian, así que lo que queda es orden de palabras más allá del contacto. (Un primer intento,
la información mutua condicionada al contacto, daba valores negativos en todas las lenguas por el sesgo de la estimación,
y se descartó en el piloto.) El orden del Voynich que ya se conoce está casi todo en las letras de contacto (pruebas 17 y
24). Se mide en las primeras 7.000 palabras, en líneas enteras, antes y después del filtro (de hasta 20.000 de entrada).
Secundarias: el orden controlado y el contacto de la prueba 17.

Textos: Voynich B y A (sus primeras 20.000 palabras de párrafo, o todas si son menos, con sus páginas). Ocho textos reales (latín, italiano antiguo
dos veces, occitano, catalán dos veces, alemán medio, hebreo), cortados en líneas como el Voynich B y en páginas de 25
líneas: tal cual (lengua) y con relleno (control positivo: un 40 % de nulas copiadas como en el escriba de la prueba 32, y
una versión en que todas las nulas salen de la línea anterior). Sin significado: la autocopia G4 (prueba 5), tres veces.

Fases: calibrar (lenguas, controles y predicción) y comprobar (Voynich).
Uso:  python3 -I analisis/prueba_quitar_relleno.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import hashlib
import json
import math
import random
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_copiadora_linea as pcl  # noqa: E402

pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261295
PRED = RES / "prueba_quitar_relleno_prediccion.json"
COPIA = RES / "prueba_quitar_relleno_al_registrar.py.txt"
W = 7000
N_ENTRADA = 20000
MIN_LARGO = 4
VECES = 10
BLOQUE = 1000
LENGUAS = ["Latín (César)", "Italiano antiguo (Dante)", "Italiano antiguo (Boccaccio)", "Occitano (trovadores)",
           "Catalán (Muntaner)", "Catalán (Curial e Güelfa)", "Alemán medio (Nibelungos)", "Hebreo (Albo)"]
RELLENO = {"escriba": dict(p_copia=0.4, p_local=0.3, p_ini=0.5), "línea anterior": dict(p_copia=0.4, p_local=1.0, p_ini=0.5)}
PROCESOS = 10
MARGEN = 0.02


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ relleno
def mutar(w, rs):
    """Un signo cambiado, añadido o quitado, con las letras de la propia palabra o del alfabeto del texto."""
    letras = "abcdefghijklmnopqrstuvwxyz"
    i = rs.randrange(len(w) + 1)
    r = rs.random()
    if r < 0.4 and len(w) > 1:
        return w[:min(i, len(w) - 1)] + w[min(i, len(w) - 1) + 1:]
    if r < 0.7:
        return w[:i] + rs.choice(letras) + w[i:]
    j = min(i, len(w) - 1)
    return w[:j] + rs.choice(letras) + w[j + 1:]


def con_relleno(mensaje, rs, p_copia, p_local, p_ini, ventana=300, p_retoque=0.15, p_mut=0.3):
    """Mensaje palabra a palabra con nulas copiadas (reglas del escriba de la prueba 32, a nivel de palabra).
    Devuelve las líneas y, para cada palabra, si es nula."""
    lineas, nulas, L, N, todas = [], [], [], [], []
    largo = rs.choice(h3.LARGOS_B)
    i = 0
    while i < len(mensaje):
        if len(L) >= largo:
            lineas.append(L)
            nulas.append(N)
            L, N = [], []
            largo = rs.choice(h3.LARGOS_B)
        if todas and rs.random() < p_copia:
            previa = lineas[-1] if lineas else None
            if previa and not L and rs.random() < p_ini:
                w = previa[0]
            elif previa and rs.random() < p_local:
                w = previa[min(len(previa) - 1, max(0, len(L) + rs.choice([-1, 0, 0, 1])))]
            else:
                w = rs.choice(todas[-ventana:])
            if rs.random() < p_retoque:
                w = mutar(w, rs)
                while rs.random() < p_mut:
                    w = mutar(w, rs)
            L.append(w)
            N.append(True)
        else:
            L.append(mensaje[i])
            N.append(False)
            i += 1
        todas.append(L[-1])
    if L:
        lineas.append(L)
        nulas.append(N)
    return lineas, nulas


# ------------------------------------------------------------------------------------------------ filtro y medidas
def filtrar(lineas):
    """Marca como relleno la palabra de MIN_LARGO signos o más igual, o a un signo, de una de la línea anterior o de lo que
    va de la suya."""
    marcas, previa = [], []
    for L in lineas:
        m = []
        for j, w in enumerate(L):
            m.append(len(w) >= MIN_LARGO and any(v == w or h3.dist1(v, w) for v in previa + L[:j]))
        marcas.append(m)
        previa = L
    return marcas


def recortar(items, w=W):
    """Primeras líneas enteras hasta llegar a w palabras (sin líneas vacías)."""
    out, n = [], 0
    for pg, L in items:
        if not L:
            continue
        out.append((pg, L))
        n += len(L)
        if n >= w:
            break
    return out


def orden_sin_contacto(lineas, paginas, rs, veces=VECES):
    """Orden interior (sin primera ni última palabra de la línea, sin parejas iguales o casi iguales) frente a un barajado
    que solo cambia de sitio palabras con la MISMA primera y última letra, dentro del mismo bloque de unas 1.000 palabras:
    las letras de contacto de cada pareja no cambian, así que lo que queda es orden de palabras más allá del contacto."""
    blo, n, b, previa = [], 0, 0, None
    for pg, L in zip(paginas, lineas):
        if pg[0] != previa and n >= BLOQUE:
            b, n = b + 1, 0
        previa = pg[0]
        blo.append(b)
        n += len(L)
    inter = [(bb, L[1:-1]) for bb, L in zip(blo, lineas) if len(L) >= 4]

    def mi(ls):
        return pe.info_mutua([(a, c) for L in ls for a, c in zip(L, L[1:]) if pe.sin_parecidas(a, c)])
    base = []
    for _ in range(veces):
        cajas = collections.defaultdict(list)
        for bb, L in inter:
            for w in L:
                cajas[(bb, w[0], w[-1])].append(w)
        for c in cajas.values():
            rs.shuffle(c)
        base.append(mi([[cajas[(bb, w[0], w[-1])].pop() for w in L] for bb, L in inter]))
    return mi([L for _, L in inter]) - sum(base) / veces


def medir(items, rs):
    lineas = [L for _, L in items]
    paginas = [pg for pg, _ in items]
    return {"palabras": sum(map(len, lineas)), "lineas": len(lineas),
            "orden_sin_contacto_bits": orden_sin_contacto(lineas, paginas, rs),
            "orden_controlado_bits": pe.orden_controlado(lineas, paginas, rs=rs),
            "orden_controlado_sin_parecidas_bits": pe.orden_controlado(lineas, paginas, pe.sin_parecidas, rs=rs),
            "contacto_bits": pe.orden_controlado(lineas, paginas, rasgo=pe.letras_de_contacto, rs=rs)}


def caso(a):
    """a: (tipo, nombre, items, nulas o None, semilla). Mide antes y después del filtro."""
    tipo, nombre, items, nulas, sem = a
    rs = random.Random(sem)
    marcas = filtrar([L for _, L in items])
    filtrado = [(pg, [w for w, m in zip(L, mm) if not m]) for (pg, L), mm in zip(items, marcas)]
    antes, despues = medir(recortar(items), rs), medir(recortar(filtrado), rs)
    fila = {"tipo": tipo, "texto": nombre, "quitadas_pct": 100 * sum(map(sum, marcas)) / sum(len(L) for _, L in items)}
    if nulas is not None:
        tp = sum(m and n for mm, nn in zip(marcas, nulas) for m, n in zip(mm, nn))
        fila["nulas_pct"] = 100 * sum(map(sum, nulas)) / sum(len(L) for _, L in items)
        fila["precision"] = tp / max(1, sum(map(sum, marcas)))
        fila["exhaustividad"] = tp / max(1, sum(map(sum, nulas)))
        limpio = [(pg, [w for w, n in zip(L, nn) if not n]) for (pg, L), nn in zip(items, nulas)]
        fila.update({f"sin_nulas_{k}": v for k, v in medir(recortar(limpio), rs).items() if k.endswith("bits")})
    fila.update({f"antes_{k}": v for k, v in antes.items()})
    fila.update({f"despues_{k}": v for k, v in despues.items()})
    fila["ganancia_bits"] = despues["orden_sin_contacto_bits"] - antes["orden_sin_contacto_bits"]
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in fila.items()}, flush=True)
    return fila


def con_paginas(lineas):
    return list(zip(pe.paginas_artificiales(lineas), lineas))


def tareas_calibracion():
    rs = random.Random(SEED)
    reales = {n: (f, d) for n, f, d in pe.REALES}
    out = []
    for k, nombre in enumerate(LENGUAS):
        pal = h3.leer_texto(*reales[nombre])
        h3.rs = random.Random(SEED + k)
        lin = h3.en_lineas(pal[:N_ENTRADA])
        out.append(("Lengua", nombre, con_paginas(lin), None, SEED + 10 + k))
        for j, (var, par) in enumerate(RELLENO.items()):
            lineas, nulas = con_relleno(pal[:N_ENTRADA], random.Random(SEED + 100 * (j + 1) + k), **par)
            out.append((f"Con relleno ({var})", nombre, con_paginas(lineas), nulas, SEED + 1000 * (j + 1) + k))
    AC = pe.cargar_autocopia()
    for i in range(3):
        _, L = AC["autocopia"](N_ENTRADA + 2000, random.Random(SEED + 50 + i), 0.45, 0.85, 0.3, 0.0, 300, 0.5)
        lin, n = [], 0
        for x in L[2:]:
            lin.append(x)
            n += len(x)
            if n >= N_ENTRADA:
                break
        out.append(("Sin significado", f"Autocopia G4 #{i + 1}", con_paginas(lin), None, SEED + 60 + i))
    del rs
    return out


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(caso, tareas_calibracion()))
    escribir("prueba_quitar_relleno_calibracion.csv", filas)
    pos = [f for f in filas if f["tipo"].startswith("Con relleno")]
    leng = [f for f in filas if f["tipo"] == "Lengua"]
    g4 = [f for f in filas if f["tipo"] == "Sin significado"]
    techo = max(f["despues_orden_sin_contacto_bits"] for f in g4) + MARGEN
    potencia = {v: float(np.mean([f["despues_orden_sin_contacto_bits"] >= techo for f in pos if f["tipo"] == f"Con relleno ({v})"]))
                for v in RELLENO}
    doc = {"prueba": 95, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": sha(__file__),
           "parametros": {"palabras": W, "entrada": N_ENTRADA, "minimo_signos_filtro": MIN_LARGO, "bloque": BLOQUE, "barajados": VECES},
           "lenguas": {f["texto"]: {"antes": f["antes_orden_sin_contacto_bits"], "despues": f["despues_orden_sin_contacto_bits"],
                                    "quitadas_pct": f["quitadas_pct"]} for f in leng},
           "con_relleno": {f'{f["tipo"]} · {f["texto"]}': {"antes": f["antes_orden_sin_contacto_bits"],
                                                          "despues": f["despues_orden_sin_contacto_bits"],
                                                          "sin_nulas": f["sin_nulas_orden_sin_contacto_bits"],
                                                          "precision": f["precision"], "exhaustividad": f["exhaustividad"]} for f in pos},
           "autocopia": {f["texto"]: {"antes": f["antes_orden_sin_contacto_bits"], "despues": f["despues_orden_sin_contacto_bits"],
                                      "quitadas_pct": f["quitadas_pct"]} for f in g4},
           "techo_sin_significado_bits": techo, "potencia": potencia,
           "informativa": max(potencia.values()) >= 0.5,
           "lo_ya_visto": "Pruebas 16, 17 y 24: el orden de las palabras del Voynich es débil y casi todo está en las letras de "
                          "contacto (en el Voynich B, el contacto da 0,22-0,25 bits y el orden controlado 0,10-0,14). Prueba 32: un "
                          "40 % de nulas copiadas diluye las letras de contacto. Prueba 41: un nomenclátor sin nulas conserva el orden "
                          "de la lengua. En el piloto (lenguas, controles y autocopia, no el Voynich) se vio que el relleno del escriba, "
                          "que copia sobre todo de lejos, apenas se puede quitar. No se ha medido el orden más allá del contacto en el "
                          "Voynich ni se ha pasado el filtro por él.",
           "regla": "Techo sin significado: el mayor orden más allá del contacto de la autocopia después del filtro, más 0,02 bits. "
                    "Potencia: parte de los controles con relleno que pasan el techo después del filtro; la prueba es informativa si "
                    "alguna de las dos versiones llega al 50 %, y solo para esa versión. Para cada lengua de Currier (A y B): aparece "
                    "orden de lengua al quitar el relleno si, después del filtro, su orden más allá del contacto pasa el techo. Si no "
                    "lo pasa, no aparece (con la potencia medida).",
           "prediccion": ["Ni en A ni en B aparece orden de lengua al quitar el relleno: después del filtro quedan por debajo del techo.",
                          "Antes del filtro también están por debajo del techo: el orden del Voynich es de contacto.",
                          "El filtro quita en el Voynich más palabras que en cualquiera de las ocho lenguas tal cual."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print(json.dumps({k: doc[k] for k in ("techo_sin_significado_bits", "potencia", "informativa")}))


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert sha(__file__) == doc["script_sha256"] == sha(COPIA), "el script cambió tras registrar"
    tareas = []
    for k, x in enumerate("BA"):
        its, n = [], 0
        for m, L in pcl.todas:
            if m.get("L") == x and n < N_ENTRADA:
                its.append(((m["folio"], m["ini"], m["fin"]), L))
                n += len(L)
        tareas.append(("Voynich", f"Voynich {x}", its, None, SEED + 70 + k))
    with ProcessPoolExecutor(2) as ex:
        filas = list(ex.map(caso, tareas))
    maximo_lenguas = max(v["quitadas_pct"] for v in doc["lenguas"].values())
    for f in filas:
        f["techo_sin_significado_bits"] = doc["techo_sin_significado_bits"]
        f["aparece_orden_de_lengua"] = f["despues_orden_sin_contacto_bits"] >= doc["techo_sin_significado_bits"]
        f["antes_bajo_techo"] = f["antes_orden_sin_contacto_bits"] < doc["techo_sin_significado_bits"]
        f["quita_mas_que_las_lenguas"] = f["quitadas_pct"] > maximo_lenguas
    escribir("prueba_quitar_relleno.csv", filas)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
