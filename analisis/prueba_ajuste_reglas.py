"""Prueba 67: AJUSTE FINO DE LA REGLA COMBINADA (PREDICCIÓN REGISTRADA, TEXTOS NUEVOS).

La prueba 60 (el escriba cambia la inicial con la tabla común del escriba 1: con probabilidad q en cualquier línea y, si
aun así repetiría la inicial anterior, con probabilidad p) llegó al rango del Voynich con la tabla de un sucesor (T2),
pero la predicción falló por dos cosas: los textos nuevos variaron más que los dos de calibración (P1), y el enlace sin
parejas iguales se pasó un poco (P2). Aquí:
  - se calibra con cuatro textos en vez de dos (César, Dante, occitano y Nibelungos), para estimar mejor cuánto varía
    la medida de un texto a otro;
  - la rejilla es más fina alrededor de lo elegido en la 60: q en {0,05; 0,075; 0,1; 0,125}, p en {0,5; 0,75};
  - además de T2 se prueba una tabla intermedia T3: para cada inicial, sus dos sucesores de más peso en la tabla T1
    del escriba 1, con sus pesos (T1 y T2 están registradas en resultados/prueba_sustitutos_prediccion.json);
  - control TA como en la 60 (sucesores al azar con la forma de T2, mismos q y p).
Se reutiliza sin cambios el código de la prueba 60 (analisis/prueba_reglas_combinadas.py, cuya huella también se guarda),
con sus medidas, su objetivo del Voynich y su distancia. Predicciones P1-P5 y control iguales que en la 60.

Fases: calibrar (escribe la predicción y no la sobrescribe) y comprobar con cuatro textos que no usó ninguna prueba de
iniciales: piamontés antiguo, hebreo (Nissim de Gerona), árabe (Ibn Battuta) y turco anatolio (Dede Korkut).

Uso:  python3 -I analisis/prueba_ajuste_reglas.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import datetime
import hashlib
import json
import math
import random
import shutil
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_reglas_combinadas as prc  # noqa: E402

psc = prc.psc
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261267
PRED = RES / "prueba_ajuste_reglas_prediccion.json"
COPIA = RES / "prueba_ajuste_reglas_al_registrar.py.txt"
REJILLA_Q = [0.05, 0.075, 0.1, 0.125]
REJILLA_P = [0.5, 0.75]
TEXTOS_CAL = [("César", "Latín (César)"), ("Dante", "Italiano antiguo (Dante)"),
              ("Occitano", "Occitano (trovadores)"), ("Nibelungos", "Alemán medio (Nibelungos)")]
TEXTOS_NUEVOS = [("Piamontés", "Piamontés antiguo"), ("Nissim", "Hebreo (Nissim de Gerona)"),
                 ("Battuta", "Árabe (Ibn Battuta)"), ("Korkut", "Turco anatolio (Dede Korkut)")]
MEDIDAS = prc.MEDIDAS


def tabla_dos(pesos):
    return {a: dict(sorted(op.items(), key=lambda kv: -kv[1])[:2]) for a, op in pesos.items()}


def tablas(reg51):
    return {"T2": ("Tabla común, un sucesor", reg51["tabla_unica_escriba_1"]),
            "T3": ("Tabla común, dos sucesores con pesos", tabla_dos(reg51["tabla_pesos_escriba_1"]))}


def fase_calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    pai, ec, pes, tb, correr = prc.preparar()
    pai.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    obj = prc.objetivo_voynich(pai, pes, ec, rs)
    print("objetivo Voynich:", {k: (round(v["min"], 3), round(v["max"], 3)) for k, v in obj.items()}, flush=True)
    reg51 = json.loads((RES / "prueba_sustitutos_prediccion.json").read_text(encoding="utf-8"))
    cand, tx = psc.candidatos(pes), psc.textos(pai, TEXTOS_CAL)
    salida, filas_csv = {}, []
    for cod, (nom, tabla) in tablas(reg51).items():
        mejor = None
        for q in REJILLA_Q:
            for p in REJILLA_P:
                filas = []
                for c, par in cand.items():
                    for t, pal in tx.items():
                        its = correr(par, pal, random.Random(SEED + 100 + 10 * int(c) + len(t)), tabla, q, p)
                        filas.append({"texto": t, **psc.medidas_iniciales(pai, pes, its, rs)})
                d = prc.distancia(filas, obj)
                filas_csv += [{"variante": cod, "q": q, "p": p, **f} for f in filas]
                print(f"{cod} q={q:.3f} p={p:.2f} enlace {statistics.mean(f['iniciales_bits'] for f in filas):.3f} "
                      f"misma {statistics.mean(f['misma_inicial_dif'] for f in filas):+.1f} "
                      f"sin iguales {statistics.mean(f['sin_iguales_bits'] for f in filas):.3f}  distancia {d:.2f}", flush=True)
                if mejor is None or d < mejor[0]:
                    mejor = (d, q, p, filas)
        d, q, p, filas = mejor
        pred = {}
        for k in MEDIDAS:
            v = [f[k] for f in filas]
            mu, sd = statistics.mean(v), statistics.stdev(v)
            pred[k] = {"media_calibracion": mu, "sd_calibracion": sd, "intervalo_por_texto": [mu - 2 * sd, mu + 2 * sd]}
        salida[cod] = {"nombre": nom, "q": q, "p": p, "distancia": d, "prediccion": pred, "tabla": tabla}
    doc = {"fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "script_prueba_60_sha256": hashlib.sha256(Path(prc.__file__).read_bytes()).hexdigest(),
           "barajado": "corregido (prueba 59)", "objetivo_voynich": obj, "escalas_distancia": prc.ESCALA,
           "textos_calibracion": [n for _, n in TEXTOS_CAL], "textos_nuevos": [n for _, n in TEXTOS_NUEVOS], "variantes": salida,
           "predicciones": [
               "P1: en los textos nuevos, al menos el 80 % de las ejecuciones cae en el intervalo por texto de la calibración (media ± 2 sd) en enlace, misma inicial y enlace sin parejas iguales.",
               "P2: las medias de los textos nuevos caen en el rango de los tres tramos del Voynich (barajado corregido) en las tres medidas a la vez.",
               "P3: a dos líneas, media entre -0,02 y 0,04 bits.",
               "P4: las preferencias de parejas (textos nuevos juntos) correlacionan con las de los escribas 2 y 3 con r > 0 y z > 2 en los tres grupos.",
               "P5: se mantienen al menos 8 de los 12 rasgos de la prueba 36 de media.",
               "Control: con la tabla de sucesores al azar (TA, mismos q y p que T2), las correlaciones de P4 no pasan de |z| 2."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copy2(Path(__file__), COPIA)
    with (RES / "prueba_ajuste_reglas_calibracion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas_csv[0]))
        wr.writeheader()
        wr.writerows(filas_csv)
    print({k: (v["q"], v["p"], round(v["distancia"], 2)) for k, v in salida.items()})


def fase_comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert hashlib.sha256(COPIA.read_bytes()).hexdigest() == doc["script_sha256"], "la copia no es la registrada"
    assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == doc["script_sha256"], "el script cambió tras registrar"
    assert hashlib.sha256(Path(prc.__file__).read_bytes()).hexdigest() == doc["script_prueba_60_sha256"], "cambió el script de la 60"
    pai, ec, pes, tb, correr = prc.preparar()
    pai.h3.rs = random.Random(SEED + 30)
    rs = random.Random(SEED + 31)
    B = tb.bandas(random.Random(SEED + 32))
    cand, tx = psc.candidatos(pes), psc.textos(pai, TEXTOS_NUEVOS)
    V = psc.items_voynich()
    obj = doc["objetivo_voynich"]
    tab = {cod: (v["tabla"], cod) for cod, v in doc["variantes"].items()}
    tab["TA"] = (prc.tabla_azar(doc["variantes"]["T2"]["tabla"], random.Random(SEED + 40)), "T2")
    filas, corrs, ver = [], [], []
    for cod, (tabla, ref) in tab.items():
        q, p = doc["variantes"][ref]["q"], doc["variantes"][ref]["p"]
        juntas = []
        for c, par in cand.items():
            for t, pal in tx.items():
                its = correr(par, pal, random.Random(SEED + 500 + 10 * int(c) + len(t)), tabla, q, p)
                m = pai.pcp.medir(its, rs)
                d = tb.dentro(m, B)
                filas.append({"variante": cod, "candidato": c, "texto": t, **psc.medidas_iniciales(pai, pes, its, rs),
                              "dentro": sum(d.values()), "fuera": ",".join(k for k, v in d.items() if not v)})
                juntas += [((c, t, pg), a, b) for pg, a, b in psc.pis.parejas(its)]
        Rs = psc.residuos(juntas, psc.esperado(juntas, rs, 100))
        for g in psc.GRUPOS[2:]:
            par_g = psc.pis.parejas(V[g])
            Eg = psc.esperado(par_g, rs)
            r, n = psc.corr(*Rs, *psc.residuos(par_g, Eg))
            nul = [x for x in (psc.corr(*Rs, *psc.residuos(psc.barajar(par_g, rs), Eg))[0] for _ in range(psc.VECES)) if not math.isnan(x)]
            corrs.append({"variante": cod, "grupo": psc.nombre(g), "r": r, "casillas": n,
                          "z": (r - statistics.mean(nul)) / statistics.stdev(nul)})
        sub = [f for f in filas if f["variante"] == cod]
        cc = [x for x in corrs if x["variante"] == cod]
        if cod == "TA":
            ver.append({"variante": cod, "prediccion": "Control", "medida": "r con escribas 2 y 3",
                        "valor": "; ".join(f"{x['r']:.2f} (z {x['z']:.1f})" for x in cc), "cumple": all(abs(x["z"]) < 2 for x in cc)})
            continue
        pr = doc["variantes"][cod]["prediccion"]
        for k in ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits"):
            lo, hi = pr[k]["intervalo_por_texto"]
            dentro = sum(lo <= f[k] <= hi for f in sub) / len(sub)
            ver.append({"variante": cod, "prediccion": "P1", "medida": k, "valor": f"{100 * dentro:.0f} % dentro de [{lo:.3f}; {hi:.3f}]",
                        "cumple": dentro >= 0.8})
        for k in ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits"):
            mu = statistics.mean(f[k] for f in sub)
            ver.append({"variante": cod, "prediccion": "P2", "medida": k, "valor": f"media {mu:.3f}; Voynich {obj[k]['min']:.3f} a {obj[k]['max']:.3f}",
                        "cumple": obj[k]["min"] <= mu <= obj[k]["max"]})
        a2 = statistics.mean(f["iniciales_a2_bits"] for f in sub)
        ver.append({"variante": cod, "prediccion": "P3", "medida": "iniciales_a2_bits", "valor": f"media {a2:.3f}", "cumple": -0.02 <= a2 <= 0.04})
        ver.append({"variante": cod, "prediccion": "P4", "medida": "r con escribas 2 y 3",
                    "valor": "; ".join(f"{x['r']:.2f} (z {x['z']:.1f})" for x in cc), "cumple": all(x["r"] > 0 and x["z"] > 2 for x in cc)})
        dn = statistics.mean(f["dentro"] for f in sub)
        ver.append({"variante": cod, "prediccion": "P5", "medida": "rasgos dentro", "valor": f"media {dn:.1f}", "cumple": dn >= 8})
    for v in ver:
        print(f"{v['variante']:3} {v['prediccion']:7} {v['medida']:22} {'SÍ' if v['cumple'] else 'NO':2}  {v['valor']}")
    for nom, datos in (("comprobacion", filas), ("correlaciones", corrs), ("veredicto", ver)):
        with (RES / f"prueba_ajuste_reglas_{nom}.csv").open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(datos[0]))
            wr.writeheader()
            wr.writerows(datos)


if __name__ == "__main__":
    {"calibrar": fase_calibrar, "comprobar": fase_comprobar}[FASE]()
    print("FIN")
