"""Prueba 102: ¿ALCANZA EL ORDEN DE PALABRAS DEL VOYNICH B UN ESCRIBA SIN MENSAJE, SIN ESTROPEAR LO DEMÁS? (PREDICCIÓN SELLADA)

La 97 dejó al escriba de la prueba 78 a las puertas del orden de palabras del Voynich B sin haberlo ajustado para ello. Aquí se le añade
UN gesto con UN parámetro: cuando va a copiar una palabra de relleno, con probabilidad p copia la que ya siguió, en lo escrito, a una
palabra como la que acaba de escribir. Cuatro variantes:
  qué se busca    la misma palabra, o cualquiera que acabe en las mismas dos letras;
  dónde           cerca (las últimas 50 palabras, la ventana de copia del escriba) o en todo lo escrito.
El texto llano son letras al azar (las de un texto real, barajadas): no hay mensaje. Lo demás queda como en la prueba 78.

Ajuste: p se elige para que el orden (medida de la 97, ventanas de 7.000 palabras) se acerque a la media de las tres ventanas del
Voynich B, 0,0666 bits, ya conocida. Nada más se ajusta.
Comprobación, con seis textos que el ajuste no usa. Una variante EXPLICA el orden si cumple las tres:
  1. ORDEN     la media del Voynich B está en el intervalo de predicción del 90 % de la variante, para tres ventanas nuevas;
  2. RASGOS    de los 19 de la prueba 78 conserva, de media, como mucho uno menos que el mismo escriba sin el gesto;
  3. CERCA Y LEJOS (no usado en el ajuste ni medido antes en el Voynich)  cuántas veces más de lo esperado se repite una pareja de
     palabras vecinas dentro del mismo bloque de 1.000 palabras (cerca) y en bloques separados por otro al menos (lejos). Los dos
     valores del Voynich B, en los intervalos de predicción del 95 % de la variante.
Lo esperado sale de barajar, dentro de cada bloque, palabras con la misma primera y última letra.

Controles del método, con la rejilla de calibración: (a) cada variante, tratada como si fuera el Voynich, debe reconocerse a sí misma;
(b) las lenguas, con el orden de cada una como objetivo: cuántas rechaza la condición 3. Si una variante imita también a las lenguas,
que explique el Voynich B no dice que no haya mensaje; solo que este orden no sirve para distinguirlo.
Cambio en la calibración: la banda era la de los percentiles de las medias de tres ventanas y solo se reconocía a sí misma del 52 al
78 % de las veces, porque con pocas ventanas sale demasiado estrecha.

Fases: calibrar (elige p, controles y predicción) y comprobar.
Uso:  python3 -I analisis/prueba_ajuste_orden.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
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
import prueba_orden_generador as pog  # noqa: E402

pgi, pqr, pe = pog.pgi, pog.pqr, pog.pe
pgc, psc = pgi.pgc, pgi.psc
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261302
PRED = RES / "prueba_ajuste_orden_prediccion.json"
COPIA = RES / "prueba_ajuste_orden_al_registrar.py.txt"
OBJETIVO = 0.0666                       # media de las tres ventanas del Voynich B con 1.000 barajados (prueba 97, añadido)
VARIANTES = [("palabra", "cerca"), ("palabra", "todo"), ("final", "cerca"), ("final", "todo")]
REJILLA = [0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6]
POR_PUNTO = 12
NUEVAS = 24
VECES = 50
PROCESOS = 10
_E = {}


# ------------------------------------------------------------------------------------------------ generador
def escriba():
    if _E:
        return _E
    E = pgi.entorno()
    pai = E["pai"]
    base = json.loads((RES / "prueba_ajuste_reglas_prediccion.json").read_text(encoding="utf-8"))["variantes"]["T3"]

    class EscribaOrden(pai.EscribaAlterna):
        """El escriba de la prueba 78 (con la regla del margen) y el gesto de seguir una pareja ya escrita."""
        def __init__(self, rs, clave, donde, p, **kw):
            super().__init__(rs, **kw)
            self.clave, self.donde, self.p_seguir = clave, donde, p
            self.siguientes, self.n = collections.defaultdict(list), 0

        def llave(self, w):
            return w if self.clave == "palabra" else w[-2:]

        def elegir(self, g, w):
            op = base["tabla"].get(g)
            return (self.rs.choices(list(op), list(op.values()))[0] + w[1:]) if op else w

        def nula(self):
            if self.L and self.p_seguir and self.rs.random() < self.p_seguir:
                c = self.siguientes.get(self.llave(self.L[-1]), [])
                if self.donde == "cerca":
                    c = [x for x in c[-self.ventana:] if x[0] >= self.n - self.ventana]
                if c:
                    return self.rs.choice(c)[1]
            return super().nula()

        def poner(self, w):
            if not self.L and self.lineas:
                g = self.lineas[-1][0][0]
                if self.rs.random() < base["q"]:
                    w = self.elegir(g, w)
                if w[0] == g and self.rs.random() < base["p"]:
                    w = self.elegir(g, w)
            if self.L:
                self.siguientes[self.llave(self.L[-1])].append((self.n, w))
            self.n += 1
            pai.ec.Escriba.poner(self, w)
    _E.update(E, clase=EscribaOrden, par=psc.candidatos(E["pes"])["1"], llanos={})
    return _E


def generar(texto, clave, donde, p, sem):
    """10.000 palabras del escriba sin mensaje. El azar depende solo de la semilla."""
    E = escriba()
    E["pai"].h3.rs = random.Random(sem + 3)
    if texto[0] not in E["llanos"]:
        E["llanos"].update(psc.textos(E["pai"], [texto]))
    letras = list("".join(E["llanos"][texto[0]]))
    random.Random(sem).shuffle(letras)
    kw = {k: v for k, v in E["par"].items() if k != "modo"}
    kw["p_ini"] = 0.0
    e = E["clase"](random.Random(sem + 1), clave, donde, p, **kw)
    return pgc.con_parrafos(E["ec"].items_de(e.cifrar([["".join(letras)]], E["par"]["modo"])), E["largos"], random.Random(sem + 2))


# ------------------------------------------------------------------------------------------------ cerca y lejos
def cerca_lejos(items, rs, veces=VECES):
    """Repeticiones de parejas interiores en el mismo bloque y en bloques no contiguos, divididas por lo que da el barajado."""
    inter = [(b, L[1:-1]) for b, (_, L) in zip(pog.bloques(items), items) if len(L) >= 4]

    def contar(ls):
        c = collections.defaultdict(collections.Counter)
        for b, L in ls:
            for a, d in zip(L, L[1:]):
                if pe.sin_parecidas(a, d):
                    c[(a, d)][b] += 1
        cerca = lejos = 0
        for k in c.values():
            v = list(k.items())
            for i, (x, n) in enumerate(v):
                cerca += n * (n - 1) // 2
                lejos += sum(n * o for y, o in v[i + 1:] if abs(x - y) >= 2)
        return cerca, lejos
    claves = [[(b, w[0], w[-1]) for w in L] for b, L in inter]
    nul = []
    for _ in range(veces):
        c = collections.defaultdict(list)
        for ks, (_, L) in zip(claves, inter):
            for k, w in zip(ks, L):
                c[k].append(w)
        for v in c.values():
            rs.shuffle(v)
        nul.append(contar([(b, [c[k].pop() for k in ks]) for ks, (b, _) in zip(claves, inter)]))
    r = contar(inter)
    e = [statistics.mean(x) for x in zip(*nul)]
    return r[0] / e[0], r[1] / e[1]


def medir(its, sem):
    w = pqr.recortar(its, pog.W)
    o, _ = pog.exceso(w, pog.CAJAS["bloque"], random.Random(sem + 11), VECES)
    c, l = cerca_lejos(w, random.Random(sem + 12))
    return {"orden_bits": o, "cerca": c, "lejos": l}


def tarea(a):
    tipo, clave, donde, p, i = a
    if tipo == "lengua":
        return [{"tipo": tipo, "variante": clave, "p": "", "ventana": k, **medir(w, SEED + 100 * i + k)}
                for k, w in enumerate(pog.lengua(clave, pog.W, 3))]
    textos = pgi.CAL if tipo == "rejilla" else pgi.NUEVOS
    sem = SEED + (1000 if tipo == "rejilla" else 500000) + 20 * i        # mismas semillas y textos para todas las variantes
    its = generar(textos[i % len(textos)], clave, donde, p, sem)
    f = {"tipo": tipo, "variante": f"{clave} · {donde}" if p else "sin gesto", "p": p, "ventana": i, "texto": textos[i % len(textos)][0], **medir(its, sem)}
    if tipo == "nueva":
        E, B = escriba(), pgi.bandas78()
        m = pgc.medir_todo(E["pai"], E["pes"], E["tb"], its, random.Random(sem + 13))
        f.update({r: m[r] for r in B}, dentro=sum(B[r][0] <= m[r] <= B[r][1] for r in B), fuera=",".join(r for r in B if not B[r][0] <= m[r] <= B[r][1]))
    return [f]


def correr(T):
    with ProcessPoolExecutor(PROCESOS) as ex:
        return [f for ff in ex.map(tarea, T, chunksize=2) for f in ff]


def dentro(filas, k, v, a, b):
    """¿Está v (media de tres ventanas) en el intervalo de predicción de la variante para la media de tres ventanas nuevas?"""
    x = [f[k] for f in filas]
    e = statistics.stdev(x) * (1 / 3 + 1 / len(x)) ** 0.5
    lo, hi = (statistics.mean(x) + e * float(student.ppf(q, len(x) - 1)) for q in (a, b))
    return lo <= v <= hi, lo, hi


def elegir_p(R, objetivo):
    """p de la rejilla cuyo orden medio queda más cerca del objetivo (solo si la rejilla lo alcanza)."""
    m = {p: statistics.mean(f["orden_bits"] for f in ff) for p, ff in R.items()}
    p = min(m, key=lambda x: abs(m[x] - objetivo))
    return p, m[p], min(m.values()) <= objetivo <= max(m.values())


def condicion3(filas, v):
    return all(dentro(filas, k, v[k], 0.025, 0.975)[0] for k in ("cerca", "lejos"))


# ------------------------------------------------------------------------------------------------ fases
def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    filas = correr([("rejilla", "palabra", "cerca", 0.0, i) for i in range(POR_PUNTO)]
                   + [("rejilla", c, d, p, i) for c, d in VARIANTES for p in REJILLA for i in range(POR_PUNTO)]
                   + [("lengua", n, "", 0, i) for i, n in enumerate(pqr.LENGUAS)])
    pog.escribir("prueba_ajuste_orden_calibracion.csv", filas)
    base = [f for f in filas if f["variante"] == "sin gesto"]
    R = {f"{c} · {d}": {0.0: base, **{p: [f for f in filas if f["variante"] == f"{c} · {d}" and f["p"] == p] for p in REJILLA}} for c, d in VARIANTES}
    elegido = {}
    for v, r in R.items():
        p, m, llega = elegir_p(r, OBJETIVO)
        elegido[v] = {"p": p, "orden_medio": m, "llega": llega}
    # (a) cada variante como si fuera el Voynich: medias de tres ventanas frente a las otras nueve
    rs = random.Random(SEED + 5)
    propia = {}
    for v, r in R.items():
        ff, ok = r[elegido[v]["p"]], 0
        for _ in range(100):
            s = set(rs.sample(range(POR_PUNTO), 3))
            x = {k: statistics.mean(ff[i][k] for i in s) for k in ("cerca", "lejos")}
            ok += condicion3([f for i, f in enumerate(ff) if i not in s], x)
        propia[v] = ok / 100
    # (b) lenguas
    leng = {}
    for n in pqr.LENGUAS:
        ff = [f for f in filas if f["variante"] == n]
        x = {k: statistics.mean(f[k] for f in ff) for k in ("orden_bits", "cerca", "lejos")}
        exp = [v for v, r in R.items() if elegir_p(r, x["orden_bits"])[2] and condicion3(r[elegir_p(r, x["orden_bits"])[0]], x)]
        leng[n] = {**x, "ventanas": len(ff), "variantes_que_la_explican": exp}
    rechaza = {v: sum(v not in l["variantes_que_la_explican"] for l in leng.values()) for v in R}
    doc = {"prueba": 102, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__),
           "script_prueba_97_sha256": pog.sha(pog.__file__), "objetivo_bits": OBJETIVO, "elegido": elegido,
           "control_se_reconoce_a_si_misma": propia, "control_lenguas": leng, "lenguas_rechazadas_por_variante_de_8": rechaza,
           "sin_gesto": {k: statistics.mean(f[k] for f in base) for k in ("orden_bits", "cerca", "lejos")},
           "lo_ya_visto": "El orden de las tres ventanas del Voynich B (pruebas 95, 97 y 98), que es el objetivo del ajuste, y sus 19 rasgos, "
                          "entre ellos las parejas repetidas en la misma página (1,6-2,4 %). La prueba 26 ya vio, con otro generador, que "
                          "copiar parejas exactas da orden pero repite demasiadas en la página. Cerca y lejos no se han medido en el Voynich.",
           "regla": "Una variante explica el orden si cumple las condiciones 1, 2 y 3 de la cabecera del script. El orden del Voynich B "
                    "deja de ser un argumento a favor de una lengua si al menos una variante las cumple. Son cuatro intentos a favor del "
                    "generador: no se corrigen, y se dirá. Cumplirlas no demuestra que no haya mensaje: la variante «palabra · todo» "
                    "imita también a la mayoría de las lenguas en la condición 3 (ver control_lenguas).",
           "prediccion": ["Las cuatro variantes alcanzan el orden del Voynich B en textos nuevos (condición 1).",
                          "Ninguna de las dos que copian de cerca lo explica: repiten demasiado cerca (condición 3).",
                          "Al menos una de las dos que miran todo lo escrito cumple las tres condiciones."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    for v, r in R.items():
        for p, ff in r.items():
            print(v, p, [round(statistics.mean(f[k] for f in ff), 3) for k in ("orden_bits", "cerca", "lejos")])
    print(json.dumps({k: doc[k] for k in ("elegido", "control_se_reconoce_a_si_misma", "control_lenguas", "lenguas_rechazadas_por_variante_de_8",
                                          "segundos")}, ensure_ascii=False, indent=1))


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    assert pog.sha(pog.__file__) == doc["script_prueba_97_sha256"]
    voy = [{"tipo": "Voynich B", "variante": "", "p": "", "ventana": i + 1, **medir(w, SEED + 900 + i)}
           for i, w in enumerate(pog.ventanas(pog.lineas_voynich("B")))]
    filas = correr([("nueva", "palabra", "cerca", 0.0, i) for i in range(NUEVAS)]
                   + [("nueva", *v.split(" · "), e["p"], i) for v, e in doc["elegido"].items() for i in range(NUEVAS)])
    pog.escribir("prueba_ajuste_orden.csv", voy + filas)
    V = {"orden_bits": OBJETIVO, **{k: statistics.mean(f[k] for f in voy) for k in ("cerca", "lejos")}}
    base = [f for f in filas if f["variante"] == "sin gesto"]
    res = [{"variante": "Voynich B", "p": "", **V}]
    for v in ["sin gesto"] + list(doc["elegido"]):
        ff = [f for f in filas if f["variante"] == v]
        c1, a1, b1 = dentro(ff, "orden_bits", V["orden_bits"], 0.05, 0.95)
        (cc, ac, bc), (cl, al, bl) = (dentro(ff, k, V[k], 0.025, 0.975) for k in ("cerca", "lejos"))
        d, d0 = (statistics.mean(f["dentro"] for f in x) for x in (ff, base))
        res.append({"variante": v, "p": ff[0]["p"], **{k: statistics.mean(f[k] for f in ff) for k in V}, "orden_min": a1, "orden_max": b1,
                    "cerca_min": ac, "cerca_max": bc, "lejos_min": al, "lejos_max": bl, "rasgos_dentro": d, "rasgos_sin_gesto": d0,
                    "pares_repetidos_pagina_pct": statistics.mean(f["pares_repetidos_pagina_pct"] for f in ff),
                    "cond1_orden": c1, "cond2_rasgos": d >= d0 - 1, "cond3_cerca": cc, "cond3_lejos": cl,
                    "explica": c1 and d >= d0 - 1 and cc and cl if v != "sin gesto" else ""})
    pog.escribir("prueba_ajuste_orden_resumen.csv", res)
    for f in voy + res:
        print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
