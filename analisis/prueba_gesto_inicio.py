"""Prueba 83: EL GENERADOR CON UN GESTO PROPIO AL EMPEZAR LA LÍNEA (PREDICCIÓN SELLADA).

El generador sin significado de la prueba 78 (escriba de la 36, candidato 1, más la regla del margen de la 67) deja 14,5
de 19 rasgos dentro de las bandas del Voynich, y lo que más falla es el efecto de principio de línea: las palabras que
abren línea no tienen iniciales propias. Aquí se le añade UN gesto con UN parámetro: con probabilidad e, el escriba marca
la primera palabra de la línea con un signo de principio de línea, sacado de una lista fija de pesos; después se aplica la
regla del margen sin cambios.
  - Lista: el sobrante de cada signo al abrir línea frente al resto de las palabras, max(0, P(abre) - P(resto)), medido
    SOLO en las líneas del escriba 1 (Currier A). Los escribas 2 y 3 quedan para comprobar.
  - D (principal): el signo se pone DELANTE de la palabra. C (secundaria): el signo CAMBIA la primera letra.
    Si la palabra ya empieza por ese signo, se deja como está.
  - e se elige en una rejilla con cuatro textos (César, Dante, occitano, Nibelungos), mirando SOLO el efecto de principio
    de línea y acercándolo a la mediana de las tres ventanas del Voynich. Nada más se ajusta.
Rasgos y bandas: los 19 de la prueba 78, con sus mismas bandas (resultados/prueba_generador_completo_rasgos.csv). Y dos
medidas que el ajuste no usa:
  - cuánto más larga es la primera palabra de la línea que las demás (líneas que no abren párrafo);
  - el perfil del sobrante por signo, comparado con el de los escribas 2 y 3 (correlación; p barajando los signos).

Fases: calibrar (elige e y escribe la predicción; no la sobrescribe) y comprobar, con seis textos que no usó ninguna prueba
de iniciales ni del generador: Boccaccio, Curial e Güelfa (catalán), Justinger (alemánico), Chiampel (romanche), Saadi
(persa) y Sayf Sarayi (chagatai), dos semillas cada uno, con D, C y sin gesto.

Uso:  python3 -I analisis/prueba_gesto_inicio.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import hashlib
import json
import random
import shutil
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_generador_completo as pgc  # noqa: E402

prc, psc, pis = pgc.prc, pgc.psc, pgc.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261283
PRED = RES / "prueba_gesto_inicio_prediccion.json"
COPIA = RES / "prueba_gesto_inicio_al_registrar.py.txt"
REJILLA = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
CAL = [("César", "Latín (César)"), ("Dante", "Italiano antiguo (Dante)"), ("Occitano", "Occitano (trovadores)"),
       ("Nibelungos", "Alemán medio (Nibelungos)")]
NUEVOS = [("Boccaccio", "Italiano antiguo (Boccaccio)"), ("Curial", "Catalán (Curial e Güelfa)"),
          ("Justinger", "Alemánico (Justinger)"), ("Chiampel", "Romanche (Chiampel)"), ("Saadi", "Persa (Saadi)"),
          ("Sarayi", "Chagatai (Sayf Sarayi)")]
PROCESOS = 6
_E = {}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def perfil(lineas):
    """Sobrante de cada signo al abrir línea: P(abre) - P(resto)."""
    ls = [L for L in lineas if len(L) >= 2]
    a, r = collections.Counter(L[0][0] for L in ls), collections.Counter(w[0] for L in ls for w in L[1:])
    ta, tr = sum(a.values()), sum(r.values())
    return {g: a[g] / ta - r[g] / tr for g in sorted(set(a) | set(r))}


def lineas_escriba(h):
    return [L for m, L in pis.pcl.todas if m.get("H") == h and L]


def larga_primera(its):
    """Longitud media de la primera palabra menos la de las demás, en líneas que no abren párrafo."""
    ls = [L for k, L in its if len(L) >= 2 and not k[1]]
    return statistics.mean(len(L[0]) for L in ls) - statistics.mean(len(w) for L in ls for w in L[1:])


def entorno():
    if _E:
        return _E
    pai, ec, pes, tb, _ = prc.preparar()
    base = json.loads((RES / "prueba_ajuste_reglas_prediccion.json").read_text(encoding="utf-8"))["variantes"]["T3"]
    pesos = {g: v for g, v in perfil(lineas_escriba("1")).items() if v > 0}
    par = psc.candidatos(pes)["1"]

    class EscribaGesto(pai.EscribaAlterna):
        """El escriba doble de la prueba 60 (regla del margen) con el gesto de principio de línea por delante."""
        def __init__(self, rs, modo_gesto="D", e=0.0, **kw):
            super().__init__(rs, **kw)
            self.modo_gesto, self.e = modo_gesto, e

        def elegir(self, g, w):
            op = base["tabla"].get(g)
            return (self.rs.choices(list(op), list(op.values()))[0] + w[1:]) if op else w

        def poner(self, w):
            if not self.L:
                if self.e and self.rs.random() < self.e:
                    s = self.rs.choices(list(pesos), list(pesos.values()))[0]
                    if w[0] != s:
                        w = s + (w if self.modo_gesto == "D" else w[1:])
                if self.lineas:
                    g = self.lineas[-1][0][0]
                    if self.rs.random() < base["q"]:
                        w = self.elegir(g, w)
                    if w[0] == g and self.rs.random() < base["p"]:
                        w = self.elegir(g, w)
            return pai.ec.Escriba.poner(self, w)

    def correr(pal, rs, modo, e):
        kw = {k: v for k, v in par.items() if k != "modo"}
        return ec.items_de(EscribaGesto(rs, modo_gesto=modo, e=e, p_ini=0.0,
                                        **{k: v for k, v in kw.items() if k != "p_ini"}).cifrar([pal], par["modo"]))
    _E.update(pai=pai, ec=ec, pes=pes, tb=tb, pesos=pesos, correr=correr, largos=pgc.largos_parrafo(), textos={})
    return _E


def tarea(a):
    """Una ejecución: (texto corto, nombre largo, modo, e, semilla, todo). El azar depende solo de la semilla."""
    corto, largo, modo, e, semilla, todo = a
    E = entorno()
    E["pai"].h3.rs = random.Random(semilla + 3)
    if corto not in E["textos"]:
        E["textos"].update(psc.textos(E["pai"], [(corto, largo)]))
    its = pgc.con_parrafos(E["correr"](E["textos"][corto], random.Random(semilla), modo, e), E["largos"], random.Random(semilla + 1))
    f = {"texto": corto, "gesto": modo if e else "sin gesto", "e": e, "semilla": semilla}
    if todo:
        f.update(pgc.medir_todo(E["pai"], E["pes"], E["tb"], its, random.Random(semilla + 2)))
        f["perfil"] = perfil([L for _, L in its])
    else:
        f["efecto_linea"] = pis.pe.efecto_linea([L for _, L in its])
    f["larga_primera"] = larga_primera(its)
    return f


def voynich_larga(rs):
    """Banda de la longitud de la primera palabra, hecha como las demás: tres ventanas ± 2 sd de 40 muestras de B."""
    E = entorno()
    reales = [larga_primera(its) for x in "AB" for its in E["ec"].voynich(x)]
    pag = collections.defaultdict(list)
    for m, L in pis.pcl.todas:
        if m.get("L") == "B" and L:
            pag[m["folio"]].append(((m["folio"], m["ini"], m["fin"]), L))
    mu = []
    for _ in range(40):
        sel, n = [], 0
        for p in rs.sample(list(pag), len(pag)):
            sel += pag[p]
            n += sum(len(L) for _, L in pag[p])
            if n >= 10000:
                break
        mu.append(larga_primera(sel))
    sd = statistics.stdev(mu)
    return min(reales) - 2 * sd, max(reales) + 2 * sd, reales


def bandas78():
    with (RES / "prueba_generador_completo_rasgos.csv").open(encoding="utf-8") as fh:
        return {r["rasgo"]: (float(r["banda_inferior"]), float(r["banda_superior"]), float(r["mediana_voynich"]))
                for r in csv.DictReader(fh)}


def semilla(fase, corto, s, orden):
    return SEED + 1000 * fase + 10 * orden + s


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    B = bandas78()
    objetivo = B["efecto_linea"][2]
    E = entorno()
    print("pesos del gesto (escriba 1):", {k: round(v, 3) for k, v in E["pesos"].items()}, " objetivo", round(objetivo, 3), flush=True)
    tareas = [(c, l, m, e, semilla(1, c, s, i), False) for m in "DC" for e in REJILLA for i, (c, l) in enumerate(CAL) for s in range(2)]
    tareas += [(c, l, "D", 0.0, semilla(1, c, s, i), False) for i, (c, l) in enumerate(CAL) for s in range(2)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, tareas))
    escribir("prueba_gesto_inicio_calibracion.csv", filas)
    elegido = {}
    for m in "DC":
        med = {e: statistics.mean(f["efecto_linea"] for f in filas if f["gesto"] == m and f["e"] == e) for e in REJILLA}
        elegido[m] = min(REJILLA, key=lambda e: abs(med[e] - objetivo))
        print(m, {e: round(v, 3) for e, v in med.items()}, "->", elegido[m], flush=True)
    print("sin gesto", round(statistics.mean(f["efecto_linea"] for f in filas if f["gesto"] == "sin gesto"), 3))
    lo, hi, reales = voynich_larga(random.Random(SEED + 5))
    print("larga_primera Voynich", [round(x, 2) for x in reales], "banda", round(lo, 2), round(hi, 2))
    doc = {"prueba": 83, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "script_sha256": sha(__file__), "script_prueba_78_sha256": sha(pgc.__file__),
           "e": elegido, "pesos_escriba_1": E["pesos"], "objetivo_efecto_linea": objetivo,
           "banda_larga_primera": [lo, hi], "voynich_larga_primera": reales, "textos_nuevos": [l for _, l in NUEVOS],
           "lo_ya_visto": "Los 19 rasgos del generador sin gesto (prueba 78) y sus bandas. Que la primera palabra del Voynich es "
                          "algo más larga (bibliografía, y la banda calculada aquí), y que en la calibración, ya elegido e, D da "
                          "+0,56 (0,41 a 0,68) y C -0,06: P5 está medio vista. Una primera rejilla llegaba solo a 0,5 y se "
                          "amplió porque el mejor valor caía en el borde. El perfil de los escribas 2 y 3 no se ha "
                          "mirado, aunque el efecto de línea de Currier B entra en la banda y en el objetivo.",
           "principal": "D (el signo se pone delante)", "secundaria": "C (el signo cambia la primera letra)",
           "predicciones": [
               "P1: con D, el efecto de principio de línea cae en su banda en al menos 10 de 12 ejecuciones.",
               "P2: con D, la media de rasgos dentro sube al menos 0,7 frente a las mismas ejecuciones sin gesto.",
               "P3: con D, la media de los otros 18 rasgos dentro no baja más de 0,5 frente a sin gesto.",
               "P4: con D, el perfil del sobrante por signo correlaciona con el de los escribas 2 y 3 con r > 0,5 y p < 0,05 "
               "(una cola, Bonferroni x2) en los dos.",
               "P5: con D, la diferencia de longitud de la primera palabra cae en la banda del Voynich en al menos 10 de 12.",
               "P6: ninguna ejecución, con D ni con C, llega a los 19 rasgos."],
           "regla": "El gesto se da por bueno si se cumplen P1 a P4 con D; P5 dice si ponerlo delante es la forma acertada; P6 es "
                    "el límite que se espera. C es secundaria y no cambia el veredicto."}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def corr_perfil(P, Q, rs, veces=10000):
    ks = sorted(set(P) & set(Q))
    x, y = [P[k] for k in ks], [Q[k] for k in ks]
    r = statistics.correlation(x, y)
    n = sum(statistics.correlation(x, rs.sample(y, len(y))) >= r for _ in range(veces))
    return r, (n + 1) / (veces + 1), len(ks)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert sha(__file__) == doc["script_sha256"] == sha(COPIA), "el script cambió tras registrar"
    assert sha(pgc.__file__) == doc["script_prueba_78_sha256"], "cambió el script de la 78"
    B = bandas78()
    tareas = [(c, l, m, e, semilla(2, c, s, i), True) for m, e in (("D", doc["e"]["D"]), ("C", doc["e"]["C"]), ("D", 0.0))
              for i, (c, l) in enumerate(NUEVOS) for s in range(2)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, tareas))
    rasgos = list(B)
    lo, hi = doc["banda_larga_primera"]
    perf = collections.defaultdict(lambda: collections.Counter())
    for f in filas:
        d = {r: B[r][0] <= f[r] <= B[r][1] for r in rasgos}
        f.update(dentro_total=sum(d.values()), dentro_sin_efecto=sum(v for r, v in d.items() if r != "efecto_linea"),
                 larga_dentro=lo <= f["larga_primera"] <= hi, fuera=",".join(r for r in rasgos if not d[r]))
        for g, v in f.pop("perfil").items():
            perf[f["gesto"]][g] += v / 12
        print(f"{f['gesto']:9} {f['texto']:10} {f['dentro_total']}/19 efecto {f['efecto_linea']:.3f} larga {f['larga_primera']:+.2f} fuera: {f['fuera']}", flush=True)
    escribir("prueba_gesto_inicio.csv", filas)
    G = {g: [f for f in filas if f["gesto"] == g] for g in ("D", "C", "sin gesto")}
    med = lambda g, k: statistics.mean(f[k] for f in G[g])   # noqa: E731
    escribir("prueba_gesto_inicio_rasgos.csv", [
        {"gesto": g, "rasgo": r, "banda_inferior": b[0], "banda_superior": b[1], "media": med(g, r),
         "dentro": sum(b[0] <= f[r] <= b[1] for f in G[g]), "ejecuciones": len(G[g])}
        for g in G for r, b in [*B.items(), ("larga_primera", (lo, hi))]])
    rs = random.Random(SEED + 9)
    ver, corrs = [], []
    for g in G:
        for h in ("2", "3"):
            r, p, n = corr_perfil(dict(perf[g]), perfil(lineas_escriba(h)), rs)
            corrs.append({"gesto": g, "escriba": h, "r": r, "p_una_cola": p, "p_bonferroni_2": min(1, 2 * p), "signos": n})
    r, p, n = 0, 0, 0
    for h in ("2", "3"):            # referencia: el escriba 1, de donde sale la lista
        r, p, n = corr_perfil(perfil(lineas_escriba("1")), perfil(lineas_escriba(h)), rs)
        corrs.append({"gesto": "escriba 1 (referencia)", "escriba": h, "r": r, "p_una_cola": p, "p_bonferroni_2": min(1, 2 * p), "signos": n})
    escribir("prueba_gesto_inicio_perfil.csv", corrs)
    for g in ("D", "C"):
        n1 = sum(B["efecto_linea"][0] <= f["efecto_linea"] <= B["efecto_linea"][1] for f in G[g])
        dt = med(g, "dentro_total") - med("sin gesto", "dentro_total")
        ds = med(g, "dentro_sin_efecto") - med("sin gesto", "dentro_sin_efecto")
        cc = [c for c in corrs if c["gesto"] == g]
        n5 = sum(f["larga_dentro"] for f in G[g])
        mx = max(f["dentro_total"] for f in G[g])
        for cod, val, ok in (("P1", f"{n1} de 12 dentro", n1 >= 10),
                             ("P2", f"{med(g, 'dentro_total'):.2f} frente a {med('sin gesto', 'dentro_total'):.2f} ({dt:+.2f})", dt >= 0.7),
                             ("P3", f"{ds:+.2f}", ds >= -0.5),
                             ("P4", "; ".join(f"escriba {c['escriba']}: r {c['r']:.2f}, p {c['p_bonferroni_2']:.4f}" for c in cc),
                              all(c["r"] > 0.5 and c["p_bonferroni_2"] < 0.05 for c in cc)),
                             ("P5", f"{n5} de 12 dentro; media {med(g, 'larga_primera'):+.2f}, banda {lo:.2f} a {hi:.2f}", n5 >= 10),
                             ("P6", f"máximo {mx} de 19", mx < 19)):
            ver.append({"gesto": g, "papel": "principal" if g == "D" else "secundaria", "prediccion": cod, "valor": val, "cumple": ok})
            print(g, cod, "SÍ" if ok else "NO", val)
    escribir("prueba_gesto_inicio_veredicto.csv", ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
