"""Prueba 55: EL ESCRIBA ELIGE LA INICIAL DE CADA LÍNEA CON LA TABLA COMÚN, EN TODAS LAS LÍNEAS.

La prueba 51 vio que cambiar la inicial solo cuando repetiría la de la línea anterior no alcanza la fuerza de las
preferencias del Voynich (el enlace sin parejas iguales se queda corto). Aquí, al empezar cada línea, con probabilidad q
el escriba cambia la primera letra de la palabra por una elegida con la tabla común sacada SOLO del escriba 1 (prueba 51):
T1 con pesos (todos los sucesores con exceso) y T2 con un único sucesor por inicial. La tabla no incluye la propia
inicial, así que la regla también evita repetir.

Fases (el código de las dos está escrito antes de calibrar; la calibración guarda una copia del script con su huella):
  calibrar   elige q en una rejilla con César y Dante (los mismos 5 escribas de la prueba 36, sin copiar la primera palabra)
             y escribe la predicción en resultados/prueba_tabla_todas_prediccion.json (no la sobrescribe);
  comprobar  la contrasta con cuatro textos que no usó ninguna prueba de iniciales (Boccaccio, Curial e Güelfa,
             Justinger, Chiampel) y con los escribas 2 y 3 (Currier B), no usados para la tabla.

Uso:  python3 -I analisis/prueba_tabla_todas_lineas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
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
SEED = 20261255
PRED = RES / "prueba_tabla_todas_prediccion.json"
COPIA = RES / "prueba_tabla_todas_lineas_al_registrar.py.txt"
REJILLA = [0.2, 0.35, 0.5, 0.65, 0.8]
TEXTOS_CAL = psc.TEXTOS_CAL
TEXTOS_NUEVOS = [("Boccaccio", "Italiano antiguo (Boccaccio)"), ("Curial", "Catalán (Curial e Güelfa)"),
                 ("Justinger", "Alemánico (Justinger)"), ("Chiampel", "Romanche (Chiampel)")]
VOY = {"iniciales_bits": (0.085, 0.143), "misma_inicial_dif": (-13.6, -5.7), "sin_iguales_bits": (0.095, 0.113)}


def preparar():
    pai, ec, pes, tb, _ = psc.modulos()

    class EscribaTodas(pai.EscribaAlterna):
        def __init__(self, rs, tabla=None, q=0.0, **kw):
            super().__init__(rs, **kw)
            self.tabla_comun, self.q = tabla, q

        def poner(self, w):
            if not self.L and self.lineas and self.rs.random() < self.q:
                g = self.lineas[-1][0][0]
                op = self.tabla_comun.get(g)
                if op:
                    w = self.rs.choices(list(op), list(op.values()))[0] + w[1:]
            return pai.ec.Escriba.poner(self, w)

    def correr(p, pal, rs, tabla, q):
        kw = {k: v for k, v in p.items() if k != "modo"}
        kw.update({"p_ini": 0.0, "tabla": tabla, "q": q})
        return ec.items_de(EscribaTodas(rs, **kw).cifrar([pal], p["modo"]))
    return pai, ec, pes, tb, correr


def fase_calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    pai, ec, pes, tb, correr = preparar()
    pai.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    unica, pesos = psc.tablas_escriba_1()
    cand, tx = psc.candidatos(pes), psc.textos(pai, TEXTOS_CAL)
    variantes = {"T1": ("Tabla común con pesos, en todas las líneas", pesos), "T2": ("Tabla común, un sucesor, en todas las líneas", unica)}
    salida, filas_csv = {}, []
    for cod, (nom, tabla) in variantes.items():
        mejor = None
        for q in REJILLA:
            filas = []
            for c, p in cand.items():
                for t, pal in tx.items():
                    its = correr(p, pal, random.Random(SEED + 100 + 10 * int(c) + len(t)), tabla, q)
                    filas.append(psc.medidas_iniciales(pai, pes, its, rs))
            d = psc.distancia(filas)
            filas_csv += [{"variante": cod, "q": q, **f} for f in filas]
            print(f"{cod} q={q:.2f} enlace {statistics.mean(f['iniciales_bits'] for f in filas):.3f} "
                  f"misma {statistics.mean(f['misma_inicial_dif'] for f in filas):+.1f} "
                  f"sin iguales {statistics.mean(f['sin_iguales_bits'] for f in filas):.3f}  distancia {d:.2f}", flush=True)
            if mejor is None or d < mejor[0]:
                mejor = (d, q, filas)
        d, q, filas = mejor
        pred = {}
        for k in ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits", "iniciales_a2_bits"):
            v = [f[k] for f in filas]
            mu, sd = statistics.mean(v), statistics.stdev(v)
            pred[k] = {"media_calibracion": mu, "sd_calibracion": sd, "intervalo_por_texto": [mu - 2 * sd, mu + 2 * sd]}
        salida[cod] = {"nombre": nom, "q": q, "distancia": d, "prediccion": pred}
    doc = {"fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "tabla_unica_escriba_1": unica, "tabla_pesos_escriba_1": pesos, "objetivo_voynich": psc.OBJETIVO,
           "textos_calibracion": [n for _, n in TEXTOS_CAL], "textos_nuevos": [n for _, n in TEXTOS_NUEVOS], "variantes": salida,
           "predicciones": [
               "P1: en los textos nuevos, al menos el 80 % de las ejecuciones cae en el intervalo por texto de la calibración (media ± 2 sd) en enlace, misma inicial y enlace sin parejas iguales.",
               "P2: las medias de los textos nuevos caen en el rango del Voynich: enlace 0,085-0,143; misma inicial de -13,6 a -5,7; enlace sin parejas iguales 0,095-0,113 (la prueba 51 no lo logró en este último).",
               "P3: a dos líneas, media entre -0,02 y 0,02 bits.",
               "P4: las preferencias de parejas (textos nuevos juntos) correlacionan con las de los escribas 2 y 3 con r > 0 y z > 2 en los tres grupos.",
               "P5: se mantienen al menos 8 de los 12 rasgos de la prueba 36 de media."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copy2(Path(__file__), COPIA)
    with (RES / "prueba_tabla_todas_calibracion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas_csv[0]))
        wr.writeheader()
        wr.writerows(filas_csv)
    print({k: (v["q"], {m: [round(x, 3) for x in w["intervalo_por_texto"]] for m, w in v["prediccion"].items()}) for k, v in salida.items()})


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
    tablas = {"T1": doc["tabla_pesos_escriba_1"], "T2": doc["tabla_unica_escriba_1"]}
    filas, juntas, corrs, ver = [], collections.defaultdict(list), [], []
    for cod, tabla in tablas.items():
        q = doc["variantes"][cod]["q"]
        for c, p in cand.items():
            for t, pal in tx.items():
                its = correr(p, pal, random.Random(SEED + 500 + 10 * int(c) + len(t)), tabla, q)
                m = pai.pcp.medir(its, rs)
                d = tb.dentro(m, B)
                filas.append({"variante": cod, "candidato": c, "texto": t, **psc.medidas_iniciales(pai, pes, its, rs),
                              "dentro": sum(d.values()), "fuera": ",".join(k for k, v in d.items() if not v)})
                juntas[cod] += [((c, t, pg), a, b) for pg, a, b in psc.pis.parejas(its)]
        Rs = psc.residuos(juntas[cod], psc.esperado(juntas[cod], rs, 100))
        for g in psc.GRUPOS[2:]:
            par = psc.pis.parejas(V[g])
            Eg = psc.esperado(par, rs)
            r, n = psc.corr(*Rs, *psc.residuos(par, Eg))
            nul = [x for x in (psc.corr(*Rs, *psc.residuos(psc.barajar(par, rs), Eg))[0] for _ in range(psc.VECES)) if not math.isnan(x)]
            corrs.append({"variante": cod, "grupo": psc.nombre(g), "r": r, "casillas": n,
                          "z": (r - statistics.mean(nul)) / statistics.stdev(nul)})
        sub = [f for f in filas if f["variante"] == cod]
        pr = doc["variantes"][cod]["prediccion"]
        for k in ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits"):
            lo, hi = pr[k]["intervalo_por_texto"]
            dentro = sum(lo <= f[k] <= hi for f in sub) / len(sub)
            mu = statistics.mean(f[k] for f in sub)
            ver.append({"variante": cod, "prediccion": "P1", "medida": k, "valor": f"{100 * dentro:.0f} % dentro de [{lo:.3f}; {hi:.3f}]", "cumple": dentro >= 0.8})
            ver.append({"variante": cod, "prediccion": "P2", "medida": k, "valor": f"media {mu:.3f}; Voynich {VOY[k][0]} a {VOY[k][1]}",
                        "cumple": VOY[k][0] <= mu <= VOY[k][1]})
        a2 = statistics.mean(f["iniciales_a2_bits"] for f in sub)
        ver.append({"variante": cod, "prediccion": "P3", "medida": "iniciales_a2_bits", "valor": f"media {a2:.3f}", "cumple": -0.02 <= a2 <= 0.02})
        cc = [x for x in corrs if x["variante"] == cod]
        ver.append({"variante": cod, "prediccion": "P4", "medida": "r con escribas 2 y 3",
                    "valor": "; ".join(f"{x['r']:.2f} (z {x['z']:.1f})" for x in cc), "cumple": all(x["r"] > 0 and x["z"] > 2 for x in cc)})
        dn = statistics.mean(f["dentro"] for f in sub)
        ver.append({"variante": cod, "prediccion": "P5", "medida": "rasgos dentro", "valor": f"media {dn:.1f}", "cumple": dn >= 8})
    for v in ver:
        print(f"{v['variante']:3} {v['prediccion']:3} {v['medida']:22} {'SÍ' if v['cumple'] else 'NO':2}  {v['valor']}")
    for nom, datos in (("comprobacion", filas), ("correlaciones", corrs), ("veredicto", ver)):
        with (RES / f"prueba_tabla_todas_{nom}.csv").open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(datos[0]))
            wr.writeheader()
            wr.writerows(datos)


if __name__ == "__main__":
    {"calibrar": fase_calibrar, "comprobar": fase_comprobar}[FASE]()
    print("FIN")
