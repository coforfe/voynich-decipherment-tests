"""Prueba 104: LETRAS DE CONTACTO Y ESPACIOS DE MÁS, JUNTOS, ¿HACEN QUE LAS PALABRAS LARGAS VAYAN CON LARGAS? (PREDICCIÓN SELLADA)

La 103 vio que en el Voynich las palabras vecinas se parecen en longitud, y que la mitad del efecto va con las letras que se tocan y otra
parte puede venir de espacios de más. Aquí las dos causas se ponen a la vez en el escriba sin mensaje de la 78 (escriba_completo.py).

Ajuste, SIN mirar las longitudes de palabras vecinas:
  contacto   se elige g para que las letras de contacto valgan como en el Voynich B (contacto_bits);
  espacios   se elige q para que la palabra media mida como en el Voynich B (el escriba de la 78 las hace algo largas).
Los dos a la vez, en una rejilla, con cuatro textos (que solo dan la frecuencia de las letras).
Comprobación con seis textos nuevos y cinco sistemas: sin causas, solo contacto, solo espacios, las dos, y el punto de la rejilla que más
relación entre longitudes da (elegido a propósito, a favor del generador).
Medidas: relación entre longitudes en los niveles de página y de línea (prueba 103), en textos de 10.000 palabras, y los 19 rasgos de la 78.
Un sistema EXPLICA el rasgo si las medias de las dos ventanas del Voynich B caen en su intervalo de predicción del 95 % en los dos niveles y no
pierde más de un rasgo de los 19 frente al escriba sin causas.
Control positivo: el mismo escriba con «inercia», un gesto que prefiere palabras de largo parecido, debe alcanzar el valor del Voynich B; y
cada sistema debe reconocerse a sí mismo.

Uso:  python3 -I analisis/prueba_dos_causas.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import datetime
import json
import random
import shutil
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_completo as esc  # noqa: E402

pog = esc.pog
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261304
PRED = RES / "prueba_dos_causas_prediccion.json"
COPIA = RES / "prueba_dos_causas_al_registrar.py.txt"
CONTACTO, ESPACIOS, INERCIA = [0.0, 0.4, 0.7, 1.0, 2.0], [0.0, 0.03, 0.06, 0.09, 0.12], [0.15, 0.2, 0.25, 0.3]
POR_PUNTO, NUEVAS, VECES = 16, 24, 60
MED = ["largas_pagina", "largas_linea"]
PROCESOS = 10


def largas(its, sem):
    import numpy as np
    t, rs = esc.plv.Texto(its), np.random.default_rng(sem)
    return {"largas_pagina": float(t.nivel("página", rs, VECES)[0]), "largas_linea": float(t.nivel("línea", rs, VECES)[0])}


def tarea(a):
    tipo, sistema, mandos, i = a
    if tipo == "voynich":
        its = esc.entorno()["ec"].voynich("B")[i]
        return {"tipo": "Voynich B", "sistema": sistema, "ventana": i, **medir_basico(its), **largas(its, SEED + i)}
    textos = esc.pgi.CAL if tipo == "rejilla" else esc.pgi.NUEVOS
    sem = SEED + (1000 if tipo == "rejilla" else 500000) + 20 * i
    its = esc.generar(textos[i % len(textos)], mandos, sem)
    f = {"tipo": tipo, "sistema": sistema, **{k: mandos.get(k, 0) for k in ("contacto", "espacios", "inercia")}, "ventana": i,
         "texto": textos[i % len(textos)][0], **medir_basico(its), **largas(its, sem)}
    if tipo == "nueva":
        E, B = esc.entorno(), esc.pgi.bandas78()
        m = esc.pgc.medir_todo(E["pai"], E["pes"], E["tb"], its, random.Random(sem + 13))
        f.update(dentro=sum(B[r][0] <= m[r] <= B[r][1] for r in B), fuera=",".join(r for r in B if not B[r][0] <= m[r] <= B[r][1]))
    return f


def medir_basico(its):
    pe = pog.pe
    pal = [w for _, L in its for w in L]
    return {"long_media": statistics.mean(map(len, pal)), "contacto_bits": contacto(its, pe)}


def contacto(its, pe):
    """Información entre la última letra de una palabra y la primera de la siguiente, dentro de la línea."""
    return pe.info_mutua([(a[-1], b[0]) for _, L in its for a, b in zip(L, L[1:])])


def intervalo(x, n, q=0.975):
    """Intervalo de predicción para la media de n ventanas nuevas."""
    e = statistics.stdev(x) * (1 / n + 1 / len(x)) ** 0.5 * float(student.ppf(q, len(x) - 1))
    return statistics.mean(x) - e, statistics.mean(x) + e


def correr(T):
    with ProcessPoolExecutor(PROCESOS) as ex:
        return list(ex.map(tarea, T, chunksize=4))


def objetivo():
    """Longitud media y contacto de las dos ventanas del Voynich B. No mide las longitudes vecinas (ya vistas en la 103)."""
    v = [medir_basico(x) for x in esc.entorno()["ec"].voynich("B")]
    return {k: statistics.mean(x[k] for x in v) for k in v[0]}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t0, O = time.time(), objetivo()
    with (RES / "prueba_longitudes_vecinas.csv").open(encoding="utf-8") as fh:
        b = next(r for r in csv.DictReader(fh) if r["texto"] == "Voynich B")
    visto = {"largas_pagina": float(b["página"]), "largas_linea": float(b["línea"])}
    filas = correr([("rejilla", "rejilla", {"contacto": g, "espacios": q}, i) for g in CONTACTO for q in ESPACIOS for i in range(POR_PUNTO)]
                   + [("rejilla", "inercia", {"inercia": x}, i) for x in INERCIA for i in range(POR_PUNTO)])
    pog.escribir("prueba_dos_causas_calibracion.csv", filas)
    G = {(g, q): [f for f in filas if f["sistema"] == "rejilla" and (f["contacto"], f["espacios"]) == (g, q)] for g in CONTACTO for q in ESPACIOS}
    M = {k: {m: statistics.mean(f[m] for f in ff) for m in ("long_media", "contacto_bits", *MED)} for k, ff in G.items()}
    error = {k: ((m["long_media"] - O["long_media"]) / 0.25) ** 2 + ((m["contacto_bits"] - O["contacto_bits"]) / 0.05) ** 2 for k, m in M.items()}
    dos, tope = min(error, key=error.get), max(M, key=lambda k: M[k]["largas_linea"])
    for k, m in M.items():
        print(k, {a: round(x, 3) for a, x in m.items()}, round(error[k], 2))
    I = {x: [f for f in filas if f["sistema"] == "inercia" and f["inercia"] == x] for x in INERCIA}
    im = {x: {m: statistics.mean(f[m] for f in ff) for m in MED} for x, ff in I.items()}
    ine = min(im, key=lambda x: abs(im[x]["largas_linea"] - visto["largas_linea"]))
    rs, propia = random.Random(SEED), {}
    for nom, ff in (("las dos", G[dos]), ("tope", G[tope]), ("inercia", I[ine])):
        ok = 0
        for _ in range(200):
            s = set(rs.sample(range(POR_PUNTO), 2))
            ok += all((lambda lh: lh[0] <= statistics.mean(ff[i][m] for i in s) <= lh[1])(
                intervalo([f[m] for i, f in enumerate(ff) if i not in s], 2)) for m in MED)
        propia[nom] = ok / 200
    doc = {"prueba": 104, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__),
           "motor_sha256": pog.sha(esc.__file__), "objetivo": O, "voynich_b_ya_visto_prueba_103": visto,
           "sistemas": {"sin causas": {}, "solo contacto": {"contacto": dos[0]}, "solo espacios": {"espacios": dos[1]},
                        "las dos": {"contacto": dos[0], "espacios": dos[1]}, "tope de la rejilla": {"contacto": tope[0], "espacios": tope[1]},
                        "control: inercia": {"inercia": ine}},
           "calibracion": {"las dos": M[dos], "tope": M[tope], "inercia": im}, "control_se_reconoce": propia,
           "lo_ya_visto": "Los valores del Voynich B (prueba 103). En un piloto con estos cuatro textos, la rejilla daba como mucho +0,07 en el "
                          "nivel de página y +0,05 en el de línea.",
           "regla": "Un sistema explica el rasgo si el Voynich B (media de dos ventanas) cae en su intervalo de predicción del 95 % en los dos "
                    "niveles y pierde como mucho uno de los 19 rasgos. El control de inercia tiene que caer dentro en los dos niveles; si no, la prueba no vale.",
           "prediccion": ["Las dos causas juntas dan más relación que cada una por separado, en el nivel de línea.",
                          "Las dos juntas no explican el rasgo: dan menos de la mitad del Voynich B en el nivel de línea.",
                          "Tampoco lo explica el punto de la rejilla que más relación da."], "segundos": round(time.time() - t0)}
    if "--piloto" not in sys.argv:
        PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        shutil.copy2(__file__, COPIA)
    print(json.dumps({k: doc[k] for k in ("objetivo", "sistemas", "calibracion", "control_se_reconoce", "segundos")}, ensure_ascii=False, indent=1))


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    assert pog.sha(esc.__file__) == doc["motor_sha256"], "cambió el generador"
    S = doc["sistemas"]
    filas = correr([("voynich", "", {}, i) for i in range(2)] + [("nueva", s, m, i) for s, m in S.items() for i in range(NUEVAS)])
    pog.escribir("prueba_dos_causas.csv", filas)
    V = {m: statistics.mean(f[m] for f in filas[:2]) for m in (*MED, "long_media", "contacto_bits")}
    base = statistics.mean(f["dentro"] for f in filas if f["sistema"] == "sin causas")
    res = [{"sistema": "Voynich B", **V}]
    for s, m in S.items():
        ff = [f for f in filas if f["sistema"] == s]
        r = {"sistema": s, **{k: m.get(k, 0) for k in ("contacto", "espacios", "inercia")}, **{k: statistics.mean(f[k] for f in ff) for k in V}}
        ok = True
        for k in MED:
            lo, hi = intervalo([f[k] for f in ff], 2)
            r.update({f"{k}_min": lo, f"{k}_max": hi})
            ok &= lo <= V[k] <= hi
        d = statistics.mean(f["dentro"] for f in ff)
        res.append({**r, "rasgos": d, "alcanza": ok, "explica": ok and d >= base - 1, "parte_del_voynich_linea": r["largas_linea"] / V["largas_linea"]})
    R = {r["sistema"]: r for r in res}
    v = [R["las dos"]["largas_linea"] > max(R["solo contacto"]["largas_linea"], R["solo espacios"]["largas_linea"]),
         not R["las dos"]["explica"] and R["las dos"]["parte_del_voynich_linea"] < 0.5, not R["tope de la rejilla"]["explica"]]
    for k, x in enumerate(v):
        res[k + 1]["prediccion"], res[k + 1]["se_cumple"] = k + 1, x
    pog.escribir("prueba_dos_causas_resumen.csv", res)
    for f in res:
        print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in f.items()})
    print("control válido:", R["control: inercia"]["alcanza"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
