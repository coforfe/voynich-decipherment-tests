"""Prueba 86: ¿CÓMO SE ELIGE LA PRIMERA PALABRA DE CADA LÍNEA? (PREDICCIÓN SELLADA)

El generador sin significado de la prueba 78 no reproduce el principio de línea. En la 83, poner un signo delante de la primera
palabra lo arreglaba, pero en el 60 % de las líneas y a costa del vocabulario. El análisis añadido de la 83 sugirió otra
cosa: en el Voynich muchas primeras palabras son corrientes. Aquí el escriba tiene un gesto con dos partes:
  - ELEGIR, con probabilidad s: al empezar una línea, antes de seguir cifrando, escribe una nula: una palabra que ya ha escrito
    (en su ventana de copia) y que empieza por un signo de principio de línea. El signo sale de la lista del escriba 1 (la
    misma de la 83) y la regla del margen se aplica a esa elección, así que no inventa palabras;
  - AÑADIR, con probabilidad e, en las demás líneas: pone un signo de la lista delante de la primera palabra (gesto D de la 83).
En las líneas con palabra elegida no se cambia ninguna letra; en las demás, la regla del margen sigue como en la prueba 78.
  EA (principal): elegir y añadir, con s y e ajustados.   E (secundaria): solo elegir (e = 0), con el s que mejor da
  el efecto de principio de línea.   D (referencia): el gesto de la prueba 83 (s = 0, e = 0,6).   Y sin gesto.
s y e se eligen en una rejilla con cuatro textos (César, Dante, occitano, Nibelungos) mirando SOLO tres medidas de la primera
palabra: el efecto de principio de línea, cuánto más larga es que las demás y qué parte de las que empiezan por un signo de la
lista son palabras corrientes. Los otros 18 rasgos no se miran al ajustar.
Rasgos y bandas: los 19 de la prueba 78, sin cambios.

Fases: calibrar (elige s y e, y escribe la predicción) y comprobar, con seis textos que no usó ninguna prueba del generador ni de
sus reglas: persa (Hafez), turco en verso, y cuatro modernos, español (Quijote), italiano (Manzoni), alemán (Fontane) e inglés
(Austen), que aquí solo hacen de texto llano; dos semillas cada uno.

Uso:  python3 -I analisis/prueba_eleccion_inicio.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import json
import random
import shutil
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_gesto_inicio as g83  # noqa: E402
import prueba_gesto_inicio_adicional as g83a  # noqa: E402

RES, pgc, psc = g83.RES, g83.pgc, g83.psc
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261286
PRED = RES / "prueba_eleccion_inicio_prediccion.json"
COPIA = RES / "prueba_eleccion_inicio_al_registrar.py.txt"
REJILLA_S = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
REJILLA_E = [0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
CAL = g83.CAL
NUEVOS = [("Hafez", "Persa (Hafez)"), ("Verso", "Turco anatolio en verso"), ("Quijote", "Español (Quijote)"),
          ("Manzoni", "Italiano (Manzoni)"), ("Fontane", "Alemán (Fontane)"), ("Austen", "Inglés (Austen)")]
PROCESOS = 6
_E = {}


def entorno():
    if _E:
        return _E
    E = dict(g83.entorno())
    pai, ec = E["pai"], E["ec"]
    base = json.loads((RES / "prueba_ajuste_reglas_prediccion.json").read_text(encoding="utf-8"))["variantes"]["T3"]
    par, pesos = psc.candidatos(E["pes"])["1"], E["pesos"]
    signos, val = list(pesos), list(pesos.values())

    class EscribaElige(pai.EscribaAlterna):
        def __init__(self, rs, s=0.0, e=0.0, **kw):
            super().__init__(rs, **kw)
            self.s, self.e, self.elegidas, self.abiertas = s, e, 0, 0

        def otra(self, g, x):
            """Regla del margen (prueba 67) sobre la inicial x, con g la inicial de la línea de arriba."""
            for p in (base["q"], base["p"] if x == g else None):
                if p is not None and self.rs.random() < p and g in base["tabla"]:
                    x = self.rs.choices(list(base["tabla"][g]), list(base["tabla"][g].values()))[0]
            return x

        def cerrar(self):
            super().cerrar()
            self.abiertas += 1
            if self.lineas and self.s and self.rs.random() < self.s:
                g = self.lineas[-1][0][0]
                x = self.otra(g, self.rs.choices(signos, val)[0])
                op = [w for w in self.todas[-self.ventana:] if w[0] == x]
                if op:
                    self.elegidas += 1
                    pai.ec.Escriba.poner(self, self.rs.choice(op))

        def poner(self, w):
            if not self.L:
                if self.e and self.rs.random() < self.e:
                    x = self.rs.choices(signos, val)[0]
                    w = w if w[0] == x else x + w
                if self.lineas:
                    g = self.lineas[-1][0][0]
                    if self.rs.random() < base["q"] and g in base["tabla"]:
                        w = self.cambiar(g, w)
                    if w[0] == g and self.rs.random() < base["p"]:
                        w = self.cambiar(g, w)
            return pai.ec.Escriba.poner(self, w)

        def cambiar(self, g, w):
            op = base["tabla"].get(g)
            return (self.rs.choices(list(op), list(op.values()))[0] + w[1:]) if op else w

    def correr(pal, rs, s, e):
        kw = {k: v for k, v in par.items() if k not in ("modo", "p_ini")}
        x = EscribaElige(rs, s=s, e=e, p_ini=0.0, **kw)
        return ec.items_de(x.cifrar([pal], par["modo"])), x.elegidas / max(x.abiertas, 1)
    _E.update(E, correr=correr, textos={})
    return _E


def tarea(a):
    """Una ejecución: (texto corto, nombre largo, variante, s, e, semilla, todo). El azar depende solo de la semilla."""
    corto, largo, var, s, e, semilla, todo = a
    E = entorno()
    E["pai"].h3.rs = random.Random(semilla + 3)
    if corto not in E["textos"]:
        E["textos"].update(psc.textos(E["pai"], [(corto, largo)]))
    its, elegidas = E["correr"](E["textos"][corto], random.Random(semilla), s, e)
    its = pgc.con_parrafos(its, E["largos"], random.Random(semilla + 1))
    f = {"texto": corto, "variante": var, "s": s, "e": e, "semilla": semilla, "lineas_con_palabra_elegida": elegidas}
    if todo:
        f.update(pgc.medir_todo(E["pai"], E["pes"], E["tb"], its, random.Random(semilla + 2)))
        f["perfil"] = g83.perfil([L for _, L in its])
    else:
        f["efecto_linea"] = g83.pis.pe.efecto_linea([L for _, L in its])
    f["larga_primera"] = g83.larga_primera(its)
    m = g83a.medir(its, set(E["pesos"]))
    f.update({k: m[k] for k in ("conocida_primera_pct", "conocida_sobrante_pct", "sin_primer_signo_pct")})
    return f


def objetivos():
    """Medias del Voynich (tres ventanas) de las tres medidas del ajuste y su escala (media banda o 10 puntos)."""
    B = g83.bandas78()
    d83 = json.loads(g83.PRED.read_text(encoding="utf-8"))
    with (RES / "prueba_gesto_inicio_adicional.csv").open(encoding="utf-8") as fh:
        con = [float(r["conocida_sobrante_pct"]) for r in csv.DictReader(fh) if r["sistema"] == "Voynich"]
    lo, hi = d83["banda_larga_primera"]
    return {"efecto_linea": (B["efecto_linea"][2], (B["efecto_linea"][1] - B["efecto_linea"][0]) / 2),
            "larga_primera": (statistics.mean(d83["voynich_larga_primera"]), (hi - lo) / 2),
            "conocida_sobrante_pct": (statistics.mean(con), 10.0)}


def semilla(fase, orden, s):
    return SEED + 1000 * fase + 10 * orden + s


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    O = objetivos()
    print("objetivos", {k: tuple(round(x, 3) for x in v) for k, v in O.items()}, flush=True)
    tareas = [(c, l, "rejilla", s, e, semilla(1, i, k), False) for s in REJILLA_S for e in REJILLA_E for i, (c, l) in enumerate(CAL) for k in range(2)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, tareas, chunksize=8))
    g83.escribir("prueba_eleccion_inicio_calibracion.csv", filas)
    T = {}
    for s in REJILLA_S:
        for e in REJILLA_E:
            ff = [f for f in filas if f["s"] == s and f["e"] == e]
            m = {k: statistics.mean(f[k] for f in ff) for k in O}
            T[s, e] = (sum(((m[k] - O[k][0]) / O[k][1]) ** 2 for k in O), m)
    for (s, e), (d, m) in sorted(T.items(), key=lambda x: x[1][0])[:8]:
        print(f"s {s} e {e} distancia {d:.2f}", {k: round(v, 3) for k, v in m.items()})
    ea = min((k for k in T if k[0] > 0 and k[1] > 0), key=lambda k: T[k][0])
    so = min((k for k in T if k[1] == 0 and k[0] > 0), key=lambda k: abs(T[k][1]["efecto_linea"] - O["efecto_linea"][0]))
    for s in REJILLA_S:
        print("solo elegir, s", s, round(T[s, 0.0][0], 2), {k: round(v, 3) for k, v in T[s, 0.0][1].items()},
              "líneas con palabra elegida", round(statistics.mean(f["lineas_con_palabra_elegida"] for f in filas if f["s"] == s and f["e"] == 0), 2))
    print("EA", ea, "E", so, {k: round(v, 3) for k, v in T[so][1].items()}, "sin gesto", {k: round(v, 3) for k, v in T[0.0, 0.0][1].items()})
    d83 = json.loads(g83.PRED.read_text(encoding="utf-8"))
    doc = {"prueba": 86, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": g83.sha(__file__),
           "script_prueba_83_sha256": g83.sha(g83.__file__), "script_prueba_78_sha256": g83.sha(pgc.__file__),
           "variantes": {"EA": ea, "E": so, "D": [0.0, d83["e"]["D"]], "sin gesto": [0.0, 0.0]}, "objetivos": O,
           "ajuste_EA": T[ea][1], "ajuste_E": T[so][1], "banda_larga_primera": d83["banda_larga_primera"], "textos_nuevos": [l for _, l in NUEVOS],
           "lo_ya_visto": "Los rasgos del generador sin gesto y con el gesto D en otros textos (pruebas 78 y 83). Las tres medidas del ajuste, así que "
                          "P1 y P5 están medio vistas. Una primera rejilla llegaba solo a e = 0,5 y se amplió porque el mejor valor caía en el borde. "
                          "Los otros 18 rasgos no se han mirado con EA ni con E en ningún texto.",
           "predicciones": ["P1: con EA, el efecto de principio de línea cae en su banda en al menos 10 de 12 ejecuciones.",
                            "P2: con EA, la media de rasgos dentro sube al menos 0,7 frente a las mismas ejecuciones sin gesto.",
                            "P3: con EA, la media de los otros 18 rasgos dentro no baja más de 0,5 frente a sin gesto.",
                            "P4: con EA, el perfil del sobrante por signo correlaciona con el de los escribas 2 y 3 con r > 0,5 y p < 0,05 (una cola, "
                            "Bonferroni x2) en los dos.",
                            "P5: con EA, la diferencia de longitud de la primera palabra cae en la banda del Voynich en al menos 10 de 12.",
                            "P6: ninguna ejecución, con EA ni con E, llega a los 19 rasgos.",
                            "P7: EA deja de media al menos 0,5 rasgos dentro más que D, el gesto de la prueba 83, en los mismos textos."],
           "regla": "El gesto se da por bueno si se cumplen P1 a P4 con EA. P7 dice si mejora el de la 83. E y D no cambian el veredicto."}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert g83.sha(__file__) == doc["script_sha256"] == g83.sha(COPIA), "el script cambió tras registrar"
    assert g83.sha(g83.__file__) == doc["script_prueba_83_sha256"] and g83.sha(pgc.__file__) == doc["script_prueba_78_sha256"]
    B, V = g83.bandas78(), doc["variantes"]
    tareas = [(c, l, v, *V[v], semilla(2, i, k), True) for v in V for i, (c, l) in enumerate(NUEVOS) for k in range(2)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, tareas))
    lo, hi = doc["banda_larga_primera"]
    perf = collections.defaultdict(collections.Counter)
    for f in filas:
        d = {r: B[r][0] <= f[r] <= B[r][1] for r in B}
        f.update(dentro_total=sum(d.values()), dentro_sin_efecto=sum(x for r, x in d.items() if r != "efecto_linea"),
                 larga_dentro=lo <= f["larga_primera"] <= hi, fuera=",".join(r for r in B if not d[r]))
        for g, x in f.pop("perfil").items():
            perf[f["variante"]][g] += x / 12
        print(f"{f['variante']:9} {f['texto']:10} {f['dentro_total']}/19 efecto {f['efecto_linea']:.3f} larga {f['larga_primera']:+.2f} fuera: {f['fuera']}", flush=True)
    g83.escribir("prueba_eleccion_inicio.csv", filas)
    G = {v: [f for f in filas if f["variante"] == v] for v in V}
    med = lambda v, k: statistics.mean(f[k] for f in G[v])   # noqa: E731
    g83.escribir("prueba_eleccion_inicio_rasgos.csv", [
        {"variante": v, "rasgo": r, "banda_inferior": b[0], "banda_superior": b[1], "media": med(v, r), "dentro": sum(b[0] <= f[r] <= b[1] for f in G[v]),
         "ejecuciones": len(G[v])} for v in G for r, b in [*B.items(), ("larga_primera", (lo, hi))]])
    rs = random.Random(SEED + 9)
    corrs = []
    for v in G:
        for h in ("2", "3"):
            r, p, n = g83.corr_perfil(dict(perf[v]), g83.perfil(g83.lineas_escriba(h)), rs)
            corrs.append({"variante": v, "escriba": h, "r": r, "p_una_cola": p, "p_bonferroni_2": min(1, 2 * p), "signos": n})
    g83.escribir("prueba_eleccion_inicio_perfil.csv", corrs)
    ver = []
    for v in ("EA", "E", "D"):
        n1 = sum(B["efecto_linea"][0] <= f["efecto_linea"] <= B["efecto_linea"][1] for f in G[v])
        dt = med(v, "dentro_total") - med("sin gesto", "dentro_total")
        ds = med(v, "dentro_sin_efecto") - med("sin gesto", "dentro_sin_efecto")
        cc = [c for c in corrs if c["variante"] == v]
        n5, mx = sum(f["larga_dentro"] for f in G[v]), max(f["dentro_total"] for f in G[v])
        d7 = med(v, "dentro_total") - med("D", "dentro_total")
        for cod, val, ok in (("P1", f"{n1} de 12 dentro", n1 >= 10),
                             ("P2", f"{med(v, 'dentro_total'):.2f} frente a {med('sin gesto', 'dentro_total'):.2f} ({dt:+.2f})", dt >= 0.7 - 1e-9),
                             ("P3", f"{ds:+.2f}", ds >= -0.5 - 1e-9),
                             ("P4", "; ".join(f"escriba {c['escriba']}: r {c['r']:.2f}, p {c['p_bonferroni_2']:.4f}" for c in cc),
                              all(c["r"] > 0.5 and c["p_bonferroni_2"] < 0.05 for c in cc)),
                             ("P5", f"{n5} de 12 dentro; media {med(v, 'larga_primera'):+.2f}", n5 >= 10),
                             ("P6", f"máximo {mx} de 19", mx < 19), ("P7", f"{d7:+.2f} frente a D", d7 >= 0.5 - 1e-9)):
            if v == "D" and cod == "P7":
                continue
            ver.append({"variante": v, "papel": {"EA": "principal", "E": "secundaria", "D": "referencia"}[v], "prediccion": cod, "valor": val, "cumple": ok})
            print(v, cod, "SÍ" if ok else "NO", val)
    g83.escribir("prueba_eleccion_inicio_veredicto.csv", ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
