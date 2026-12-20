"""Prueba 51: ¿COMPARTEN LOS ESCRIBAS DEL VOYNICH LOS «SUSTITUTOS» DE LA INICIAL DE LÍNEA?

La prueba 50 vio que el enlace de las iniciales tiene dos partes: evitar repetir la inicial de la línea anterior y
preferir ciertas parejas (o → q, q → c, d → q...). Su mejor escriba simulado (E7b) cambia la inicial repetida por un
sustituto fijo, pero cada escriba elige los suyos al azar. Aquí:

A. COMPARTIR. Para cada grupo de la prueba 47 (escriba de Davis, sección, lengua de Currier) se calcula, solo con las
   parejas de inicial distinta, el exceso de cada pareja a → b sobre lo esperado al barajar las líneas siguientes dentro
   de la página (200 veces). El esperado se reescala por fila para que la diagonal (la repetición, que todos evitan) no
   cuente: se mide qué otra inicial se prefiere, no cuánto se evita repetir. Entre cada dos grupos:
     r       correlación de los residuos estandarizados en las casillas con esperado ≥ 2 en ambos;
     z       frente a 200 versiones del mismo cálculo con uno de los grupos barajado;
     techo   correlación entre dos mitades del mismo grupo (por páginas, 50 cortes al azar): lo máximo esperable;
     igual   iniciales cuyo sucesor preferido coincide, frente a lo que da el barajado.
B. Si se comparten, el escriba E7 con una TABLA COMÚN de sustitutos sacada solo del escriba 1 (Currier A):
     calibrar   elige la probabilidad del cambio con César y Dante y escribe la predicción, con fecha, en
                resultados/prueba_sustitutos_prediccion.json (no la sobrescribe si ya existe);
     comprobar  la contrasta con textos nuevos (otras lenguas, otras semillas) y con los escribas 2 y 3 (Currier B),
                que no se usaron para la tabla.

Uso:  python3 -I analisis/prueba_sustitutos_comunes.py <carpeta_proyecto> [compartir|calibrar|comprobar]
"""
import collections
import csv
import datetime
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_iniciales_secciones as pis  # noqa: E402

pcl, pe = pis.pcl, pis.pe
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "compartir"
SEED = 20261251
VECES = 200
GRUPOS = [("1", "H", "A"), ("1", "P", "A"), ("3", "S", "B"), ("2", "B", "B"), ("2", "H", "B")]


def nombre(g):
    return f"Escriba {g[0]}, {pis.SECCION[g[1]]}, Currier {g[2]}"


def items_voynich():
    out = collections.defaultdict(list)
    for m, L in pcl.todas:
        out[(m.get("H"), m.get("I"), m.get("L"))].append(((m["folio"], m["ini"], m["fin"]), L))
    return out


def barajar(par, rs):
    cajas = collections.defaultdict(list)
    for pg, _, b in par:
        cajas[pg].append(b)
    copia = {k: rs.sample(v, len(v)) for k, v in cajas.items()}
    return [(pg, a, copia[pg].pop()) for pg, a, _ in par]


def esperado(par, rs, veces=VECES):
    c = collections.Counter()
    for _ in range(veces):
        c.update((a, b) for _, a, b in barajar(par, rs))
    return {k: v / veces for k, v in c.items()}


def residuos(obs_par, E):
    """Residuos estandarizados de las parejas a → b con a ≠ b, con el esperado reescalado por fila (sin diagonal)."""
    O = collections.Counter((a, b) for _, a, b in obs_par if a != b)
    fo, fe = collections.Counter(), collections.Counter()
    for (a, b), v in O.items():
        fo[a] += v
    for (a, b), v in E.items():
        if a != b:
            fe[a] += v
    R, Ee = {}, {}
    for (a, b), e in E.items():
        if a == b or not fe[a]:
            continue
        e2 = e * fo[a] / fe[a]
        Ee[(a, b)] = e2
        if e2 > 0:
            R[(a, b)] = (O[(a, b)] - e2) / math.sqrt(e2)
    return R, Ee


def corr(R1, E1, R2, E2, minimo=2.0):
    k = [c for c in R1 if c in R2 and E1.get(c, 0) >= minimo and E2.get(c, 0) >= minimo]
    if len(k) < 5:
        return float("nan"), len(k)
    x, y = [R1[c] for c in k], [R2[c] for c in k]
    return statistics.correlation(x, y), len(k)


def preferido(R, Ee, minimo=2.0):
    mejor = {}
    for (a, b), r in R.items():
        if Ee[(a, b)] >= minimo and (a not in mejor or r > mejor[a][1]):
            mejor[a] = (b, r)
    return {a: b for a, (b, _) in mejor.items()}


def coincidencias(P1, P2):
    k = [a for a in P1 if a in P2]
    return sum(P1[a] == P2[a] for a in k), len(k)


def parejas_interiores(items):
    """Como pis.parejas, pero sin las parejas cuya primera línea abre párrafo o cuya segunda lo cierra (control de
    posición: las líneas iniciales empiezan a menudo con un signo de patas y las finales son cortas)."""
    seg = pis.pl.seguidas(items)
    return [(items[i][0][0], items[i][1][0][0], items[i + 1][1][0][0]) for i in seg
            if not items[i][0][1] and not items[i + 1][0][2]]


def fase_compartir(interiores=False):
    rs = random.Random(SEED + interiores)
    V = items_voynich()
    par = {g: (parejas_interiores if interiores else pis.parejas)(V[g]) for g in GRUPOS}
    print("== solo parejas interiores del párrafo ==" if interiores else "== todas las parejas ==",
          {nombre(g): len(par[g]) for g in GRUPOS}, flush=True)
    E = {g: esperado(par[g], rs) for g in GRUPOS}
    RE = {g: residuos(par[g], E[g]) for g in GRUPOS}
    # versiones barajadas (para el nulo): cada una con su propio residuo frente al mismo esperado
    nulos = {g: [residuos(barajar(par[g], rs), E[g]) for _ in range(VECES)] for g in GRUPOS}
    filas = []
    for g1, g2 in itertools.combinations(GRUPOS, 2):
        r, n = corr(*RE[g1], *RE[g2])
        nul = [corr(*nulos[g1][i], *RE[g2])[0] for i in range(VECES // 2)] + \
              [corr(*RE[g1], *nulos[g2][i])[0] for i in range(VECES // 2)]
        nul = [x for x in nul if not math.isnan(x)]
        c, k = coincidencias(preferido(*RE[g1]), preferido(*RE[g2]))
        cn = [coincidencias(preferido(*nulos[g1][i]), preferido(*RE[g2]))[0] for i in range(VECES // 2)]
        filas.append({"grupo_1": nombre(g1), "grupo_2": nombre(g2),
                      "relacion": "mismo escriba" if g1[0] == g2[0] else ("misma lengua de Currier" if g1[2] == g2[2] else "escriba y lengua distintos"),
                      "casillas": n, "r": r, "r_nulo_media": statistics.mean(nul), "r_nulo_sd": statistics.stdev(nul),
                      "z": (r - statistics.mean(nul)) / statistics.stdev(nul),
                      "sucesor_igual": c, "iniciales_comparadas": k, "sucesor_igual_nulo": statistics.mean(cn)})
        f = filas[-1]
        print(f"{f['grupo_1']:34} ~ {f['grupo_2']:34} r={r:+.2f} (nulo {f['r_nulo_media']:+.2f}±{f['r_nulo_sd']:.2f}, z {f['z']:4.1f}) "
              f"n={n:3}  sucesor igual {c}/{k} (nulo {f['sucesor_igual_nulo']:.1f})", flush=True)
    # prueba global: media de las 10 correlaciones frente a la misma media con TODOS los grupos barajados a la vez
    real = statistics.mean(f["r"] for f in filas)
    nul = []
    for i in range(VECES):
        v = [corr(*nulos[g1][i], *nulos[g2][(i + 7) % VECES])[0] for g1, g2 in itertools.combinations(GRUPOS, 2)]
        nul.append(statistics.mean(x for x in v if not math.isnan(x)))
    mayor = sum(x >= real for x in nul)
    print(f"GLOBAL media r={real:+.3f}  nulo {statistics.mean(nul):+.3f}±{statistics.stdev(nul):.3f}  "
          f"z={(real - statistics.mean(nul)) / statistics.stdev(nul):.1f}  barajados >= real: {mayor}/{VECES}", flush=True)
    filas.append({"grupo_1": "MEDIA DE LAS 10 PAREJAS", "grupo_2": "", "relacion": "global", "casillas": "", "r": real,
                  "r_nulo_media": statistics.mean(nul), "r_nulo_sd": statistics.stdev(nul),
                  "z": (real - statistics.mean(nul)) / statistics.stdev(nul), "sucesor_igual": "", "iniciales_comparadas": "",
                  "sucesor_igual_nulo": mayor})
    # techo: dos mitades del mismo grupo, por páginas
    techo = []
    for g in GRUPOS:
        pags = sorted({pg for pg, _, _ in par[g]})
        rr = []
        for _ in range(50):
            mitad = set(rs.sample(pags, len(pags) // 2))
            p1 = [x for x in par[g] if x[0] in mitad]
            p2 = [x for x in par[g] if x[0] not in mitad]
            rr.append(corr(*residuos(p1, esperado(p1, rs, 50)), *residuos(p2, esperado(p2, rs, 50)), minimo=1.0)[0])
        rr = [x for x in rr if not math.isnan(x)]
        techo.append({"grupo": nombre(g), "parejas": len(par[g]), "techo_r_mitades": statistics.mean(rr),
                      "preferidos": ", ".join(f"{a}→{b}" for a, b in sorted(preferido(*RE[g]).items()))})
        print(f"techo {nombre(g):34} mitades r={techo[-1]['techo_r_mitades']:+.2f}  preferidos {techo[-1]['preferidos']}", flush=True)
    suf = "_interiores" if interiores else ""
    for f in filas:
        f["parejas_usadas"] = "interiores" if interiores else "todas"
    with (RES / f"prueba_sustitutos_compartir{suf}.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    with (RES / f"prueba_sustitutos_techo{suf}.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(techo[0]))
        wr.writeheader()
        wr.writerows(techo)


# ---------------------------------------------------------------------------------------------- B. tabla común
PRED = RES / "prueba_sustitutos_prediccion.json"
OBJETIVO = {"iniciales_bits": (0.110, 0.03), "misma_inicial_dif": (-10.2, 4.0), "sin_iguales_bits": (0.101, 0.03)}  # Voynich (prueba 50)
REJILLA = [0.3, 0.45, 0.6, 0.75, 0.9]
TEXTOS_CAL = [("César", "Latín (César)"), ("Dante", "Italiano antiguo (Dante)")]
TEXTOS_NUEVOS = [("Occitano", "Occitano (trovadores)"), ("Catalán", "Catalán (Muntaner)"),
                 ("Nibelungos", "Alemán medio (Nibelungos)"), ("Veneciano", "Veneciano antiguo")]


def tablas_escriba_1():
    """Tablas de sustitutos sacadas SOLO del escriba 1 (herbario A + farmacia A)."""
    rs = random.Random(SEED + 10)
    V = items_voynich()
    par = pis.parejas(V[GRUPOS[0]]) + pis.parejas(V[GRUPOS[1]])
    R, Ee = residuos(par, esperado(par, rs))
    unica = preferido(R, Ee)
    O = collections.Counter((a, b) for _, a, b in par if a != b)
    pesos = collections.defaultdict(dict)
    for (a, b), e in Ee.items():
        if O[(a, b)] - e > 0.5:
            pesos[a][b] = round(O[(a, b)] - e, 2)
    return {a: {b: 1.0} for a, b in unica.items()}, dict(pesos)


def modulos():
    import prueba_alternancia_iniciales as pai
    import escriba_cifrador as ec
    import prueba_escriba_secciones as pes
    import prueba_tablero_busqueda as tb

    class EscribaComun(pai.EscribaAlterna):
        def __init__(self, rs, tabla=None, **kw):
            super().__init__(rs, **kw)
            self.tabla_comun = tabla
            self.p_comun, self.p_cambio = self.p_cambio, 0.0   # la regla de E7 del padre queda desactivada

        def poner(self, w):
            if (self.tabla_comun is not None and not self.L and self.lineas and w[0] == self.lineas[-1][0][0]
                    and self.rs.random() < self.p_comun):
                g = w[0]
                if g in self.tabla_comun:
                    op = self.tabla_comun[g]
                    w = self.rs.choices(list(op), list(op.values()))[0] + w[1:]
                else:                      # signo sin entrada en la tabla: sustituto fijo al azar, como en E7
                    otras = sorted({x[0] for x in self.todas if x[0] != g})
                    if g not in self.cambio and otras:
                        self.cambio[g] = self.rs.choice(otras)
                    if g in self.cambio:
                        w = self.cambio[g] + w[1:]
                return pai.ec.Escriba.poner(self, w)
            return super().poner(w)
    return pai, ec, pes, tb, EscribaComun


def candidatos(pes):
    cand = {}
    for r in csv.DictReader((RES / "prueba_busqueda_comprobacion.csv").open(encoding="utf-8")):
        cand.setdefault(r["candidato"], {k: (r[k] if k == "modo" else int(r[k]) if k in ("ventana", "encaje") else float(r[k]))
                                         for k in pes.PARAMS})
    return cand


def textos(pai, lista):
    reales = {n: (f, d) for n, f, d in pai.pe.REALES}
    return {t: [w for w in (pai.pn.limpiar(w) for w in pai.h3.leer_texto(*reales[n])[:9000]) if w] for t, n in lista}


def correr(EscribaComun, ec, p, pal, rs, tabla, p_cambio):
    kw = {k: v for k, v in p.items() if k != "modo"}
    kw.update({"p_ini": 0.0, "p_cambio": p_cambio})
    return ec.items_de(EscribaComun(rs, tabla=tabla, **kw).cifrar([pal], p["modo"]))


def medidas_iniciales(pai, pes, its, rs):
    n = pes.nuevos(its, rs)
    sb, sz = pai.enlace_sin_iguales(its, rs)
    return {"iniciales_bits": n["iniciales_bits"], "iniciales_a2_bits": n["iniciales_a2_bits"],
            "misma_inicial_dif": n["misma_inicial_dif"], "sin_iguales_bits": sb, "sin_iguales_z": sz}


def distancia(filas):
    return sum(((statistics.mean(f[k] for f in filas) - m) / e) ** 2 for k, (m, e) in OBJETIVO.items())


def fase_calibrar():
    import hashlib
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    pai, ec, pes, tb, EscribaComun = modulos()
    pai.h3.rs = random.Random(SEED + 20)
    rs = random.Random(SEED + 21)
    unica, pesos = tablas_escriba_1()
    cand, tx = candidatos(pes), textos(pai, TEXTOS_CAL)
    variantes = {"C1": ("Tabla común, un sustituto por inicial", unica), "C2": ("Tabla común con pesos", pesos)}
    salida, filas_csv = {}, []
    for cod, (nom, tabla) in variantes.items():
        mejor = None
        for pc in REJILLA:
            filas = []
            for c, p in cand.items():
                for t, pal in tx.items():
                    its = correr(EscribaComun, ec, p, pal, random.Random(SEED + 100 + 10 * int(c) + len(t)), tabla, pc)
                    filas.append(medidas_iniciales(pai, pes, its, rs))
            d = distancia(filas)
            for f in filas:
                filas_csv.append({"variante": cod, "p_cambio": pc, **f})
            print(f"{cod} p={pc:.2f} enlace {statistics.mean(f['iniciales_bits'] for f in filas):.3f} "
                  f"misma {statistics.mean(f['misma_inicial_dif'] for f in filas):+.1f} "
                  f"sin iguales {statistics.mean(f['sin_iguales_bits'] for f in filas):.3f}  distancia {d:.2f}", flush=True)
            if mejor is None or d < mejor[0]:
                mejor = (d, pc, filas)
        d, pc, filas = mejor
        pred = {}
        for k in ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits", "iniciales_a2_bits"):
            v = [f[k] for f in filas]
            mu, sd = statistics.mean(v), statistics.stdev(v)
            pred[k] = {"media_calibracion": mu, "sd_calibracion": sd, "intervalo_por_texto": [mu - 2 * sd, mu + 2 * sd]}
        salida[cod] = {"nombre": nom, "p_cambio": pc, "distancia": d, "prediccion": pred}
    doc = {"fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "tabla_unica_escriba_1": unica, "tabla_pesos_escriba_1": pesos, "objetivo_voynich": OBJETIVO,
           "textos_calibracion": [n for _, n in TEXTOS_CAL], "textos_nuevos": [n for _, n in TEXTOS_NUEVOS],
           "variantes": salida,
           "predicciones": [
               "P1: en los textos nuevos, al menos el 80 % de las ejecuciones cae en el intervalo por texto (media ± 2 sd de la calibración) de enlace, misma inicial y enlace sin parejas iguales.",
               "P2: la media de los textos nuevos cae en el rango del Voynich (prueba 50): enlace 0,085-0,143; misma inicial de -13,6 a -5,7; enlace sin parejas iguales 0,095-0,113.",
               "P3: a dos líneas, media de los textos nuevos entre -0,02 y 0,02 bits (el Voynich no pasa de una línea).",
               "P4: los residuos de parejas del escriba con tabla común (textos nuevos juntos) correlacionan con los de los escribas 2 y 3 (Currier B, no usados para la tabla) con r > 0 y z > 2 en los tres grupos; el escriba E7b de la prueba 50 (sustitutos al azar) no (|z| < 2).",
               "P5: con la tabla común se mantienen al menos 8 de los 12 rasgos de la prueba 36 de media."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    with (RES / "prueba_sustitutos_calibracion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas_csv[0]))
        wr.writeheader()
        wr.writerows(filas_csv)
    print(json.dumps({k: (v["p_cambio"], {m: [round(x, 3) for x in w["intervalo_por_texto"]] for m, w in v["prediccion"].items()})
                      for k, v in salida.items()}, ensure_ascii=False))


def fase_comprobar():
    """Se escribió DESPUÉS de registrar la predicción; la copia del script al registrarla está en
    resultados/prueba_sustitutos_comunes_al_registrar.py.txt (su SHA-256 es el de la predicción)."""
    import hashlib
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    copia = RES / "prueba_sustitutos_comunes_al_registrar.py.txt"
    assert hashlib.sha256(copia.read_bytes()).hexdigest() == doc["script_sha256"], "la copia no es la registrada"
    pai, ec, pes, tb, EscribaComun = modulos()
    pai.h3.rs = random.Random(SEED + 30)
    rs = random.Random(SEED + 31)
    B = tb.bandas(random.Random(SEED + 32))
    cand, tx = candidatos(pes), textos(pai, TEXTOS_NUEVOS)
    V = items_voynich()
    var = {"C1": (doc["tabla_unica_escriba_1"], doc["variantes"]["C1"]["p_cambio"]),
           "C2": (doc["tabla_pesos_escriba_1"], doc["variantes"]["C2"]["p_cambio"]),
           "E7b": (None, 0.75)}
    filas, juntas = [], collections.defaultdict(list)
    for cod, (tabla, pc) in var.items():
        for c, p in cand.items():
            for t, pal in tx.items():
                semilla = random.Random(SEED + 500 + 10 * int(c) + len(t))
                if cod == "E7b":
                    kw = {k: v for k, v in p.items() if k != "modo"}
                    kw.update({"p_ini": 0.0, "p_cambio": 0.75})
                    its = ec.items_de(pai.EscribaAlterna(semilla, **kw).cifrar([pal], p["modo"]))
                else:
                    its = correr(EscribaComun, ec, p, pal, semilla, tabla, pc)
                m = pai.pcp.medir(its, rs)
                d = tb.dentro(m, B)
                filas.append({"variante": cod, "candidato": c, "texto": t, **medidas_iniciales(pai, pes, its, rs),
                              "dentro": sum(d.values()), "fuera": ",".join(k for k, v in d.items() if not v)})
                juntas[cod] += [((c, t, pg), a, b) for pg, a, b in pis.parejas(its)]
        sub = [f for f in filas if f["variante"] == cod]
        print(cod, {k: round(statistics.mean(f[k] for f in sub), 3) for k in
                    ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits", "iniciales_a2_bits", "dentro")}, flush=True)
    # P4: correlación de residuos con los grupos de Currier B (no usados para la tabla)
    corrs = []
    for cod in var:
        Rs = residuos(juntas[cod], esperado(juntas[cod], rs, 100))
        for g in GRUPOS[2:]:
            par = pis.parejas(V[g])
            Eg = esperado(par, rs)
            Rg = residuos(par, Eg)
            r, n = corr(*Rs, *Rg)
            nul = [corr(*Rs, *residuos(barajar(par, rs), Eg))[0] for _ in range(VECES)]
            nul = [x for x in nul if not math.isnan(x)]
            corrs.append({"variante": cod, "grupo": nombre(g), "r": r, "casillas": n, "r_nulo_media": statistics.mean(nul),
                          "r_nulo_sd": statistics.stdev(nul), "z": (r - statistics.mean(nul)) / statistics.stdev(nul)})
            print(f"P4 {cod} ~ {nombre(g):34} r={r:+.2f} z={corrs[-1]['z']:.1f} n={n}", flush=True)
    # veredictos
    ver = []
    VOY = {"iniciales_bits": (0.085, 0.143), "misma_inicial_dif": (-13.6, -5.7), "sin_iguales_bits": (0.095, 0.113)}
    for cod in ("C1", "C2"):
        sub = [f for f in filas if f["variante"] == cod]
        pr = doc["variantes"][cod]["prediccion"]
        for k in ("iniciales_bits", "misma_inicial_dif", "sin_iguales_bits"):
            lo, hi = pr[k]["intervalo_por_texto"]
            dentro = sum(lo <= f[k] <= hi for f in sub) / len(sub)
            ver.append({"variante": cod, "prediccion": "P1", "medida": k, "valor": f"{100 * dentro:.0f} % dentro de [{lo:.3f}; {hi:.3f}]",
                        "cumple": dentro >= 0.8})
            mu = statistics.mean(f[k] for f in sub)
            ver.append({"variante": cod, "prediccion": "P2", "medida": k, "valor": f"media {mu:.3f}; Voynich {VOY[k][0]} a {VOY[k][1]}",
                        "cumple": VOY[k][0] <= mu <= VOY[k][1]})
        a2 = statistics.mean(f["iniciales_a2_bits"] for f in sub)
        ver.append({"variante": cod, "prediccion": "P3", "medida": "iniciales_a2_bits", "valor": f"media {a2:.3f}", "cumple": -0.02 <= a2 <= 0.02})
        cc = [x for x in corrs if x["variante"] == cod]
        ver.append({"variante": cod, "prediccion": "P4", "medida": "r con escribas 2 y 3",
                    "valor": "; ".join(f"{x['r']:.2f} (z {x['z']:.1f})" for x in cc), "cumple": all(x["r"] > 0 and x["z"] > 2 for x in cc)})
        dn = statistics.mean(f["dentro"] for f in sub)
        ver.append({"variante": cod, "prediccion": "P5", "medida": "rasgos dentro", "valor": f"media {dn:.1f}", "cumple": dn >= 8})
    ce = [x for x in corrs if x["variante"] == "E7b"]
    ver.append({"variante": "E7b", "prediccion": "P4 (control)", "medida": "r con escribas 2 y 3",
                "valor": "; ".join(f"{x['r']:.2f} (z {x['z']:.1f})" for x in ce), "cumple": all(abs(x["z"]) < 2 for x in ce)})
    for v in ver:
        print(f"{v['variante']:4} {v['prediccion']:13} {v['medida']:22} {'SÍ' if v['cumple'] else 'NO':2}  {v['valor']}")
    for nom, datos in (("comprobacion", filas), ("correlaciones", corrs), ("veredicto", ver)):
        with (RES / f"prueba_sustitutos_{nom}.csv").open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(datos[0]))
            wr.writeheader()
            wr.writerows(datos)


if __name__ == "__main__":
    if FASE == "compartir":
        fase_compartir(False)
        fase_compartir(True)
    else:
        {"calibrar": fase_calibrar, "comprobar": fase_comprobar}[FASE]()
    print("FIN")
