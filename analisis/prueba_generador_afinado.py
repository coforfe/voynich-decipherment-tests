"""Prueba 105: ¿PUEDE UN ESCRIBA SIN MENSAJE IMITAR TODOS LOS RASGOS A LA VEZ? (PREDICCIÓN SELLADA)

El escriba de la 78 falla sobre todo en tres cosas: palabras algo largas, demasiada variedad de letras (h2) y demasiado parecido entre
palabras cercanas. Aquí se afinan a la vez todos sus mandos (escriba_completo.py: contacto, espacios de más, seguir, elegir y añadir al
principio de línea, inercia de longitudes, baraja, copia y retoque) para meter 24 rasgos en las bandas del Voynich:
  los 19 de la 78, y cinco más: orden, cerca y lejos (97 y 102) y longitudes vecinas en la página y en la línea (103).
Búsqueda con los cuatro textos de calibrar: 1) configuraciones al azar; 2) vecinas de las mejores; 3) las finalistas, con más ejecuciones.

Afinar muchos mandos con los rasgos delante puede imitar por fuerza. Por eso el examen de verdad son OCHO RASGOS RESERVADOS, que la búsqueda no mira
y cuyos valores en el generador no se ven hasta comprobar:
  h1, h3 (entropía de una letra, y de una letra sabiendo las dos anteriores), hapax_pct (palabras que salen una vez), top10_pct (parte de las
  diez palabras más usadas), sd_long (variación del largo de las palabras), largas_letras (longitudes vecinas, descontadas las letras de los
  extremos), largas_a2 (longitudes a dos palabras de distancia) y penultima_segunda (penúltima letra con la segunda de la siguiente).
Bandas de todos: mínimo y máximo de las tres ventanas del Voynich, ± 2 desviaciones de 40 muestras de páginas del B.
Referencia: cuántos rasgos quedan dentro en esas 40 muestras del propio Voynich.
Comprobación: seis textos nuevos, 24 ejecuciones, y el mismo escriba quitándole cada gesto.

Uso:  python3 -I analisis/prueba_generador_afinado.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import math
import random
import shutil
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_completo as esc  # noqa: E402

pog = esc.pog
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261305
PRED = RES / "prueba_generador_afinado_prediccion.json"
COPIA = RES / "prueba_generador_afinado_al_registrar.py.txt"
RESERVADOS = ["h1", "h3", "hapax_pct", "top10_pct", "sd_long", "largas_letras", "largas_a2", "penultima_segunda"]
RANGOS = {"contacto": (0, 1.2), "espacios": (0, .15), "seguir": (0, .5), "elegir": (0, .6), "anadir": (0, .7), "inercia": (0, .35), "alfa": (20, 80),
          "p_copia": (.3, .75), "ventana": (30, 400), "p_local": (0, .5), "p_retoque": (.1, .7), "p_mut": (0, .5), "p_abrev": (0, .25), "p_unigrama": (.3, .7)}
ENTEROS = {"alfa", "ventana"}
GESTOS = ["contacto", "espacios", "seguir", "elegir", "anadir", "inercia"]
AZAR, MEJORES, VECINAS, FINAL, REPES = 300, 15, 10, 8, 12
NUEVAS, QUITANDO = 24, 12
PROCESOS = 10


# ------------------------------------------------------------------------------------------------ medidas
def reservados(its, sem):
    pal = [w for _, L in its for w in L]
    c = collections.Counter(pal)
    n = {k: collections.Counter() for k in (1, 2, 3)}
    for w in pal:
        x = "  " + w + " "
        for i in range(2, len(x)):
            for k in n:
                n[k][x[i - k + 1:i + 1]] += 1
    H = lambda q: -sum(v / sum(q.values()) * math.log2(v / sum(q.values())) for v in q.values())   # noqa: E731
    t, rs = esc.plv.Texto(its), np.random.default_rng(sem)
    inter = [L[1:-1] for _, L in its if len(L) >= 5]
    f = lambda ls: pog.pe.info_mutua([(a[-2:-1], b[1:2]) for L in ls for a, b in zip(L, L[1:]) if pog.pe.sin_parecidas(a, b)])   # noqa: E731
    r2 = random.Random(sem)
    todo, nul = [w for L in inter for w in L], []
    caja = collections.defaultdict(list)
    for i, w in enumerate(todo):
        caja[w[0], w[-1]].append(i)
    for _ in range(10):
        s = list(todo)
        for ii in caja.values():
            for i, j in zip(ii, r2.sample(ii, len(ii))):
                s[i] = todo[j]
        it = iter(s)
        nul.append(f([[next(it) for _ in L] for L in inter]))
    return {"h1": H(n[1]), "h3": H(n[3]) - H(n[2]), "hapax_pct": 100 * sum(v == 1 for v in c.values()) / len(c),
            "top10_pct": 100 * sum(v for _, v in c.most_common(10)) / len(pal), "sd_long": statistics.stdev(map(len, pal)),
            "largas_letras": float(t.nivel("línea y letras", rs, 30)[0]), "largas_a2": float(t.nivel("página", rs, 30, 2)[0]),
            "penultima_segunda": f(inter) - statistics.mean(nul)}


def medir_muestra(a):
    i, its = a
    E = esc.entorno()
    return {**esc.medir_24(its, SEED + i), **reservados(its, SEED + i)}


def tarea(a):
    fase, nombre, mandos, i, textos, con_res = a
    sem = SEED + 100000 * fase + 20 * i
    its = esc.generar(textos[i % len(textos)], mandos, sem)
    f = {"nombre": nombre, "ejecucion": i, "texto": textos[i % len(textos)][0], **esc.medir_24(its, sem)}
    return {**f, **reservados(its, sem)} if con_res else f


def distancia(f, B, rasgos):
    """Lo que cada rasgo se sale del 80 % central de su banda, en medias bandas (con tope de 2 por rasgo)."""
    d = 0.0
    for r in rasgos:
        lo, hi = B[r]
        h = (hi - lo) / 2
        d += min(2.0, max(0.0, abs(f[r] - (lo + hi) / 2) - 0.8 * h) / h)
    return d


def cuenta(f, B, rasgos):
    return sum(B[r][0] <= f[r] <= B[r][1] for r in rasgos)


def sorteo(rs):
    c = {k: rs.uniform(*v) for k, v in RANGOS.items()}
    return {k: round(v) if k in ENTEROS else round(v, 3) for k, v in c.items()}


def vecina(c, rs):
    n = dict(c)
    for k in rs.sample(list(RANGOS), 4):
        lo, hi = RANGOS[k]
        v = min(hi, max(lo, c[k] + rs.gauss(0, .15) * (hi - lo)))
        n[k] = round(v) if k in ENTEROS else round(v, 3)
    return n


# ------------------------------------------------------------------------------------------------ fases
def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t0, rs = time.time(), random.Random(SEED)
    B = {r: (b[0], b[1]) for r, b in esc.pgi.bandas78().items()}
    R19 = list(B)
    CAL = esc.pgi.CAL
    with ProcessPoolExecutor(PROCESOS) as ex:
        reales, casos = esc.bandas_extra(SEED)
        M = list(ex.map(medir_muestra, list(enumerate(reales + casos))))
        for r in esc.EXTRA + RESERVADOS:
            s = statistics.stdev(m[r] for m in M[3:])
            v = [m[r] for m in M[:3]]
            B[r] = (min(v) - 2 * s, max(v) + 2 * s)
        R24 = R19 + esc.EXTRA
        ref = {"24": sorted(cuenta(m, B, R24) for m in M[3:]), "reservados": sorted(cuenta(m, B, RESERVADOS) for m in M[3:])}
        print("referencia del Voynich", {k: (v[2], statistics.mean(v)) for k, v in ref.items()}, round(time.time() - t0), flush=True)
        ini = {**{k: esc.entorno()["base36"].get(k, 0) for k in RANGOS}, "alfa": 20, "p_mut": .3}
        C, punt = [ini] + [sorteo(rs) for _ in range(AZAR)], {}

        def evaluar(cc, fase, repes):
            ff = list(ex.map(tarea, [(fase, str(j), c, i + 4 * j if fase == 1 else i, CAL, False) for j, c in enumerate(cc) for i in range(repes)], chunksize=2))
            out = []
            for j, c in enumerate(cc):
                x = [f for f in ff if f["nombre"] == str(j)]
                out.append((statistics.mean(distancia(f, B, R24) for f in x), statistics.mean(cuenta(f, B, R24) for f in x), c, x))
            return sorted(out, key=lambda o: o[0])
        r1 = evaluar(C, 1, 1)
        print("al azar", [(round(d, 2), n) for d, n, *_ in r1[:6]], round(time.time() - t0), flush=True)
        r2 = evaluar([c for _, _, c, _ in r1[:MEJORES]] + [vecina(c, rs) for _, _, c, _ in r1[:MEJORES] for _ in range(VECINAS)], 2, 2)
        print("vecinas", [(round(d, 2), n) for d, n, *_ in r2[:6]], round(time.time() - t0), flush=True)
        r3 = evaluar([c for _, _, c, _ in r2[:6]] + [vecina(c, rs) for _, _, c, _ in r2[:6] for _ in range(VECINAS)], 3, 4)
        print("vecinas 2", [(round(d, 2), n) for d, n, *_ in r3[:6]], round(time.time() - t0), flush=True)
        r4 = evaluar([c for _, _, c, _ in r3[:FINAL]], 4, REPES)
    d, n, mejor, x = r4[0]
    pog.escribir("prueba_generador_afinado_calibracion.csv", [{"fase": k, "puesto": j + 1, "distancia": o[0], "dentro_de_24": o[1], **o[2]}
                                                                for k, r in enumerate((r1[:50], r2, r3, r4), 1) for j, o in enumerate(r)])
    fallos = {r: sum(not B[r][0] <= f[r] <= B[r][1] for f in x) for r in R24}
    print("elegido", round(d, 2), round(n, 2), mejor)
    print("fallos en 12:", {k: v for k, v in fallos.items() if v}, round(time.time() - t0))
    doc = {"prueba": 105, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__),
           "motor_sha256": pog.sha(esc.__file__), "bandas": B, "referencia_voynich": ref, "corte": {k: v[2] for k, v in ref.items()},
           "elegido": mejor, "calibracion": {"distancia": d, "dentro_de_24": n, "fallos_en_12_ejecuciones": fallos},
           "lo_ya_visto": "Las bandas y los valores del Voynich en los 24 rasgos. De los reservados, en el Voynich se habían medido casi todos "
                          "en otras pruebas (3, 97, 102 y 103), pero en este generador afinado no se ha mirado ninguno.",
           "regla": "Imita los 24 rasgos si, en 24 ejecuciones con textos nuevos, la media de rasgos dentro llega al corte (el 5 % más bajo de 40 "
                    "muestras del propio Voynich). Imita también lo reservado si llega a su corte en los ocho reservados. Solo si cumple las dos se "
                    "dirá que un escriba sin mensaje imita al Voynich en todo lo medido aquí.",
           **PREDICCION, "segundos": round(time.time() - t0)}
    if "--piloto" not in sys.argv:
        PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        shutil.copy2(__file__, COPIA)


PREDICCION = {"prediccion": ["Mejora al escriba de la 78 en al menos dos rasgos de los 24, con textos nuevos.",
                             "No llega al corte del propio Voynich en los 24 rasgos.",
                             "No llega al corte en los ocho reservados."]}


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    assert pog.sha(esc.__file__) == doc["motor_sha256"], "cambió el generador"
    B, c = doc["bandas"], doc["elegido"]
    R24 = [r for r in B if r not in RESERVADOS]
    S = {"afinado": (c, NUEVAS), "escriba de la 78": ({}, NUEVAS), **{f"sin {g}": ({**c, g: 0}, QUITANDO) for g in GESTOS if c[g]}}
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, [(9, s, m, i, esc.pgi.NUEVOS, True) for s, (m, n) in S.items() for i in range(n)], chunksize=2))
    for f in filas:
        f.update(dentro_de_24=cuenta(f, B, R24), dentro_reservados=cuenta(f, B, RESERVADOS), fuera=",".join(r for r in B if not B[r][0] <= f[r] <= B[r][1]))
    pog.escribir("prueba_generador_afinado.csv", filas)
    G = {s: [f for f in filas if f["nombre"] == s] for s in S}
    pog.escribir("prueba_generador_afinado_rasgos.csv", [
        {"sistema": s, "rasgo": r, "reservado": r in RESERVADOS, "banda_inferior": B[r][0], "banda_superior": B[r][1], "media": statistics.mean(f[r] for f in ff),
         "dentro": sum(B[r][0] <= f[r] <= B[r][1] for f in ff), "ejecuciones": len(ff)} for s, ff in G.items() for r in B])
    res = [{"sistema": s, "dentro_de_24": statistics.mean(f["dentro_de_24"] for f in ff), "maximo_de_24": max(f["dentro_de_24"] for f in ff),
            "dentro_reservados": statistics.mean(f["dentro_reservados"] for f in ff), "maximo_reservados": max(f["dentro_reservados"] for f in ff),
            "ejecuciones": len(ff)} for s, ff in G.items()]
    ref = doc["referencia_voynich"]
    res.append({"sistema": "40 muestras del Voynich B", "dentro_de_24": statistics.mean(ref["24"]), "maximo_de_24": max(ref["24"]),
                "dentro_reservados": statistics.mean(ref["reservados"]), "maximo_reservados": max(ref["reservados"]), "ejecuciones": 40})
    a, b, k = res[0], res[1], doc["corte"]
    for i, v in enumerate((a["dentro_de_24"] - b["dentro_de_24"] >= 2, a["dentro_de_24"] < k["24"], a["dentro_reservados"] < k["reservados"])):
        res[i].update(prediccion=i + 1, se_cumple=v)
    pog.escribir("prueba_generador_afinado_resumen.csv", res)
    for f in res:
        print({x: (round(y, 2) if isinstance(y, float) else y) for x, y in f.items()})
    print("cortes", k)
    for r in B:
        print(f"{r:28} [{B[r][0]:.3f}, {B[r][1]:.3f}]", *(f"{s}: {statistics.mean(f[r] for f in G[s]):.3f} ({sum(B[r][0] <= f[r] <= B[r][1] for f in G[s])}/{len(G[s])})" for s in ("afinado", "escriba de la 78")))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
