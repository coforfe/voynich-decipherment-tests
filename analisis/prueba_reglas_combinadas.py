"""Prueba 60: LAS DOS REGLAS DE INICIALES A LA VEZ (PREDICCIÓN REGISTRADA, MEDIDA CORREGIDA).

La prueba 51 (cambiar con la tabla común la inicial que se repetiría) dio la evitación pero no toda la fuerza; la 55
(elegir con la tabla común la inicial de una parte de las líneas) dio la fuerza pero perdió la evitación. Aquí el
escriba hace las dos cosas al empezar cada línea, con la inicial de la línea anterior g:
  1. con probabilidad q cambia la primera letra por una elegida con la tabla común a partir de g;
  2. si aun así la línea empezaría con g, con probabilidad p la cambia por una elegida con la misma tabla.
Las tablas son las de la prueba 51, sacadas SOLO del escriba 1 (T1 con pesos, T2 con un sucesor por inicial); ninguna
incluye la propia inicial. Control: la misma regla con una tabla de sucesores al azar (TA), que no debería predecir las
preferencias de los escribas 2 y 3.

Todas las medidas usan el barajado corregido de la prueba 59, también las del Voynich que sirven de objetivo, que se
calculan aquí y se guardan con la predicción.

Fases (las dos escritas antes de calibrar; la calibración guarda una copia del script con su huella):
  calibrar   rejilla q × p con César y Dante (los 5 escribas de la prueba 36, sin copiar la primera palabra) y predicción
             en resultados/prueba_reglas_combinadas_prediccion.json (no la sobrescribe);
  comprobar  cuatro textos que no usó ninguna prueba de iniciales: Ackermann (alemán temprano), milanés antiguo,
             hebreo (Albo) y árabe (Ibn al-Baytar), con semillas nuevas, y los escribas 2 y 3 (Currier B).

Uso:  python3 -I analisis/prueba_reglas_combinadas.py <carpeta_proyecto> calibrar|comprobar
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
import prueba_sustitutos_comunes as psc  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261260
PRED = RES / "prueba_reglas_combinadas_prediccion.json"
COPIA = RES / "prueba_reglas_combinadas_al_registrar.py.txt"
REJILLA_Q = [0.0, 0.1, 0.2, 0.3]
REJILLA_P = [0.5, 0.75, 1.0]
ESCALA = {"iniciales_bits": 0.03, "misma_inicial_dif": 2.5, "sin_iguales_bits": 0.015}
TEXTOS_CAL = psc.TEXTOS_CAL
TEXTOS_NUEVOS = [("Ackermann", "Alemán temprano (Ackermann)"), ("Milanés", "Milanés antiguo"),
                 ("Albo", "Hebreo (Albo)"), ("Baytar", "Árabe (Ibn al-Baytar)")]
MEDIDAS = ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits", "iniciales_a2_bits")


def preparar():
    pai, ec, pes, tb, _ = psc.modulos()
    assert not psc.pis.PERMITIR_AUTOPAREJA, "esta prueba usa el barajado corregido"

    class EscribaDoble(pai.EscribaAlterna):
        def __init__(self, rs, tabla=None, q=0.0, p=0.0, **kw):
            super().__init__(rs, **kw)
            self.tabla_comun, self.q, self.p = tabla, q, p

        def elegir(self, g, w):
            op = self.tabla_comun.get(g)
            return (self.rs.choices(list(op), list(op.values()))[0] + w[1:]) if op else w

        def poner(self, w):
            if not self.L and self.lineas:
                g = self.lineas[-1][0][0]
                if self.rs.random() < self.q:
                    w = self.elegir(g, w)
                if w[0] == g and self.rs.random() < self.p:
                    w = self.elegir(g, w)
            return pai.ec.Escriba.poner(self, w)

    def correr(par, pal, rs, tabla, q, p):
        kw = {k: v for k, v in par.items() if k != "modo"}
        kw.update({"p_ini": 0.0, "tabla": tabla, "q": q, "p": p})
        return ec.items_de(EscribaDoble(rs, **kw).cifrar([pal], par["modo"]))
    return pai, ec, pes, tb, correr


def tabla_azar(tabla, rs):
    """Misma forma que la tabla (cuántos sucesores y con qué pesos), pero con sucesores al azar (nunca la propia)."""
    letras = sorted({b for op in tabla.values() for b in op} | set(tabla))
    out = {}
    for a, op in tabla.items():
        cand = [x for x in letras if x != a]
        nuevos = rs.sample(cand, min(len(op), len(cand)))
        out[a] = dict(zip(nuevos, op.values()))
    return out


def objetivo_voynich(pai, pes, ec, rs):
    filas = [psc.medidas_iniciales(pai, pes, its, rs) for x in "AB" for its in ec.voynich(x)]
    return {k: {"min": min(f[k] for f in filas), "max": max(f[k] for f in filas), "media": statistics.mean(f[k] for f in filas)}
            for k in MEDIDAS}


def distancia(filas, obj):
    return sum(((statistics.mean(f[k] for f in filas) - obj[k]["media"]) / e) ** 2 for k, e in ESCALA.items())


def fase_calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    pai, ec, pes, tb, correr = preparar()
    pai.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    obj = objetivo_voynich(pai, pes, ec, rs)
    print("objetivo Voynich (barajado corregido):", {k: (round(v["min"], 3), round(v["max"], 3)) for k, v in obj.items()}, flush=True)
    reg51 = json.loads((RES / "prueba_sustitutos_prediccion.json").read_text(encoding="utf-8"))
    unica, pesos = reg51["tabla_unica_escriba_1"], reg51["tabla_pesos_escriba_1"]
    cand, tx = psc.candidatos(pes), psc.textos(pai, TEXTOS_CAL)
    salida, filas_csv = {}, []
    for cod, nom, tabla in (("T1", "Tabla común con pesos", pesos), ("T2", "Tabla común, un sucesor", unica)):
        mejor = None
        for q in REJILLA_Q:
            for p in REJILLA_P:
                filas = []
                for c, par in cand.items():
                    for t, pal in tx.items():
                        its = correr(par, pal, random.Random(SEED + 100 + 10 * int(c) + len(t)), tabla, q, p)
                        filas.append(psc.medidas_iniciales(pai, pes, its, rs))
                d = distancia(filas, obj)
                filas_csv += [{"variante": cod, "q": q, "p": p, **f} for f in filas]
                print(f"{cod} q={q:.1f} p={p:.2f} enlace {statistics.mean(f['iniciales_bits'] for f in filas):.3f} "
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
        salida[cod] = {"nombre": nom, "q": q, "p": p, "distancia": d, "prediccion": pred}
    doc = {"fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "barajado": "corregido (prueba 59)", "objetivo_voynich": obj, "escalas_distancia": ESCALA,
           "tabla_unica_escriba_1": unica, "tabla_pesos_escriba_1": pesos,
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
    with (RES / "prueba_reglas_combinadas_calibracion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas_csv[0]))
        wr.writeheader()
        wr.writerows(filas_csv)
    print({k: (v["q"], v["p"], round(v["distancia"], 2)) for k, v in salida.items()})


def fase_comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert hashlib.sha256(COPIA.read_bytes()).hexdigest() == doc["script_sha256"], "la copia no es la registrada"
    assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == doc["script_sha256"], "el script cambió tras registrar"
    pai, ec, pes, tb, correr = preparar()
    pai.h3.rs = random.Random(SEED + 30)
    rs = random.Random(SEED + 31)
    B = tb.bandas(random.Random(SEED + 32))
    cand, tx = psc.candidatos(pes), psc.textos(pai, TEXTOS_NUEVOS)
    V = psc.items_voynich()
    obj = doc["objetivo_voynich"]
    tablas = {"T1": (doc["tabla_pesos_escriba_1"], "T1"), "T2": (doc["tabla_unica_escriba_1"], "T2"),
              "TA": (tabla_azar(doc["tabla_unica_escriba_1"], random.Random(SEED + 40)), "T2")}
    filas, corrs, ver = [], [], []
    for cod, (tabla, ref) in tablas.items():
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
        with (RES / f"prueba_reglas_combinadas_{nom}.csv").open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(datos[0]))
            wr.writeheader()
            wr.writerows(datos)


if __name__ == "__main__":
    {"calibrar": fase_calibrar, "comprobar": fase_comprobar}[FASE]()
    print("FIN")
