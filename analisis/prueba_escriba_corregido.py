"""Prueba 131: ¿SE PUEDE CORREGIR LO QUE AÚN LE FALLA AL ESCRIBA SIN MENSAJE? (PREDICCIÓN SELLADA)

El escriba de la 124 falla en que usa demasiadas palabras distintas, con letras demasiado sueltas (h2 y h3 altas), y en que alarga la primera y la última palabra de la línea. Se le dan dos gestos:
  oído     o: entre las palabras que piensa prefiere las que suenan a lo ya escrito: peso exp(o * m), con m la media, letra a letra, del logaritmo de la probabilidad de cada letra sabiendo las dos
           anteriores, contada en lo que él mismo lleva escrito. Piensa diez palabras en vez de seis;
  medida   al poner una palabra rara en el borde de la línea piensa ocho (y otras hechas con el principio de una y el final de otra) y se queda con la de
           largo más parecido al de la palabra a la que sustituye, más un pico (e letras).
Los mandos del escriba de la 110 y los gestos de la 124 se vuelven a ajustar a la vez, con cuatro textos, para acercar a sus bandas los 32 rasgos de la 105, los tres objetivos de la 124 y el largo de
la primera y de la última palabra: 37 rasgos.
Reservados, que la búsqueda no mira: los ocho de la 110 y los otros seis de la línea de la 124. Comprobación: 24 ejecuciones con seis textos nuevos, y el mismo escriba sin cada gesto.

Uso:  python3 -I analisis/prueba_escriba_corregido.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import math
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_escriba_linea as p124  # noqa: E402

er, td = p124.er, p124.td
p105, p110 = er.p105, er.p110
SEED, NOMBRE, N, PROCESOS = 20261331, "prueba_escriba_corregido", 10000, 8
PENSADAS, RARAS = 10, 8
LARGOS = ["largo_primera", "largo_ultima"]
AJUSTE = er.R32 + er.OBJETIVOS + LARGOS
R6 = [r for r in er.RESERVADOS if r not in LARGOS]
RANGOS = {**p110.RANGOS, "oido": (0, .6), "deriva": (0, .8), "q1": (0, .4), "q2": (0, .4), "e1": (0, 2), "e2": (-1, 1)}
ENTEROS = p110.ENTEROS
SUYOS = ("oido", "deriva", "q1", "q2", "e1", "e2")
RAPIDOS = ["vocab", "hapax_pct", "top10_pct", "vecinos_razon", "h2", "h3", "long_media", "sd_long"]
CAL, NUEVOS = td.esc.pgi.CAL, td.esc.pgi.NUEVOS
_C = {}


def clase():
    if _C:
        return _C["c"]
    p124.clase()
    _, b, w = zip(*er.p121.interior(td.voynich("B"), False))      # la tabla de sitios de la 124
    s, n = collections.defaultdict(float), collections.Counter()
    for y, x in zip(b, w):
        s[x[0]] += y - .5
        n[x[0]] += 1
    t = {a: s[a] / (n[a] + 20) for a in n}
    sd = math.sqrt(sum(n[a] * t[a] ** 2 for a in n) / sum(n.values()))
    t = {a: v / sd for a, v in t.items()}
    base = td.eh.clase()

    class EscribaOido(base):
        def __init__(self, rs, letras, oido=0.0, deriva=0.0, **kw):
            super().__init__(rs, letras, **kw)
            self.oido, self.deriva, self.tri, self.bi = oido, deriva, collections.Counter(), collections.Counter()

        def apuntar(self, w):
            x = "^^" + w + "$"
            for i in range(2, len(x)):
                self.tri[x[i - 2:i + 1]] += 1
                self.bi[x[i - 2:i]] += 1
            super().apuntar(w)

        def suena(self, w):
            x = "^^" + w + "$"
            return sum(math.log((self.tri[x[i - 2:i + 1]] + .5) / (self.bi[x[i - 2:i]] + 12)) for i in range(2, len(x))) / (len(x) - 2)

        def otra(self):
            hacer = lambda: (self.nula if self.todas and self.rs.random() < self.p_copia else self.cifrada)()   # noqa: E731
            op, c = [hacer() for _ in range(PENSADAS)], td.esc._E["contacto"]
            p = [math.exp(self.oido * self.suena(w)) for w in op] if self.oido and len(self.todas) > 100 else [1.0] * len(op)
            if self.L:
                u, k, pos = self.L[-1][-1], len(self.L[-1]), 2 * min(1, len(self.L) / max(1, self.largo - 1)) - 1
                p = [v * c.get((u, w[0]), .5) ** self.g * math.exp(-self.inercia * abs(len(w) - k) + self.deriva * pos * t.get(w[0], 0)) for v, w in zip(p, op)]
            return self.rs.choices(op, p)[0]
    _C["c"] = EscribaOido
    return EscribaOido


def bordes(its, m, sem):
    """Como en la 124: junta dos palabras al principio de la línea, o añade una letra al final; pero de largo medido."""
    rs, v, out = random.Random(sem), collections.deque(maxlen=200), []

    def rara(w0, final, pico):
        if final:
            op = [rs.choice(v) + rs.choice(rs.choice(v)) for _ in range(m["raras"])]
        else:
            op = [rs.choice(v) + rs.choice(v) for _ in range(m["raras"])]
        op += [x[:k] + y[-k:] for x, y in ((rs.choice(v), rs.choice(v)) for _ in range(m["raras"])) for k in (2, 3)] if m["raras"] > 1 else []      # trozos de dos palabras: lo mismo, pero corto
        meta = len(w0) + pico
        return min(op, key=lambda x: (abs(len(x) - meta), rs.random())) if m["raras"] > 1 else op[0]
    for pg, L in its:
        L = list(L)
        if len(v) > 100 and len(L) >= 3:
            if rs.random() < m["q1"]:
                L[0] = rara(L[0], False, m["e1"])
            if rs.random() < m["q2"]:
                L[-1] = rara(L[-1], True, m["e2"])
        v.extend(L)
        out.append((pg, L))
    return out


def generar(m, texto, sem):
    if m.get("viejo"):
        return p124.generar(td.json.loads(td.rutas(p124.NOMBRE)[0].read_text(encoding="utf-8"))["elegido"], texto, sem)
    E, c = td.esc.entorno(), clase()
    E["pai"].h3.rs = random.Random(sem + 3)
    if texto[0] not in E["letras"]:
        E["letras"][texto[0]] = "".join(td.esc.psc.textos(E["pai"], [texto])[texto[0]])
    x = c(random.Random(sem + 1), E["letras"][texto[0]], **{**E["base36"], **{k: v for k, v in m.items() if k not in ("q1", "q2", "e1", "e2", "raras")}})
    its = td.esc.pgc.con_parrafos(E["ec"].items_de(x.escribir(N + 300), N), E["largos"], random.Random(sem + 2))
    return bordes(its, m, sem + 4)


def rapida(a):
    j, m, i, fase = a
    its = generar(m, CAL[i % 4], SEED + 100000 * fase + 20 * i)
    pal = [w for _, L in its for w in L]
    c, x, LL = collections.Counter(pal), td.pe.medir(pal, [L for _, L in its]), [L for _, L in its if len(L) >= 5]
    n = {k: collections.Counter() for k in (2, 3)}
    for w in pal:
        y = "  " + w + " "
        for q in range(2, len(y)):
            for k in n:
                n[k][y[q - k + 1:q + 1]] += 1
    H = lambda q: -sum(v / sum(q.values()) * math.log2(v / sum(q.values())) for v in q.values())   # noqa: E731
    med, sd = statistics.mean(len(w) for L in LL for w in L[2:-1]), statistics.pstdev(map(len, pal))
    u = lambda ws: sum(c[w] == 1 for w in ws) / len(ws)   # noqa: E731
    um = max(u([w for L in LL for w in L[2:-1]]), 1e-9)
    return j, {"vocab": len(c), "hapax_pct": 100 * sum(v == 1 for v in c.values()) / len(c), "top10_pct": 100 * sum(v for _, v in c.most_common(10)) / len(pal), "vecinos_razon": x["vecinos_razon"], "h2": x["h2"], "h3": H(n[3]) - H(n[2]),
               "long_media": statistics.mean(map(len, pal)), "sd_long": statistics.stdev(map(len, pal)), "largo_primera": (statistics.mean(len(L[0]) for L in LL) - med) / sd, "largo_ultima": (statistics.mean(len(L[-1]) for L in LL) - med) / sd,
               "unicas_inicio": u([L[0] for L in LL]) / um, "unicas_final": u([L[-1] for L in LL]) / um}


def medir(a):
    """todo: con los reservados. Al ajustar no se guardan."""
    nombre, m, i, fase, textos, todo = a
    sem = SEED + 100000 * fase + 20 * i
    its = generar(m, textos[i % len(textos)], sem)
    x = er.completo(its, sem) if todo else {**p105.medir_muestra((sem, its)), **er.linea(its, sem, 20)}
    return {"nombre": nombre, "ejecucion": i, "texto": textos[i % len(textos)][0], **(x if todo else {k: x[k] for k in AJUSTE})}


def sorteo(rs):
    return {k: rs.uniform(*v) for k, v in RANGOS.items()}


def limpio(c):
    return {**{k: (int(round(v)) if k in ENTEROS else round(v, 3)) for k, v in c.items() if k != "raras"}, "raras": RARAS}


def vecina(c, rs, cuantos):
    n = dict(c)
    for k in rs.sample(list(RANGOS), cuantos):
        lo, hi = RANGOS[k]
        n[k] = min(hi, max(lo, c[k] + rs.gauss(0, .15) * (hi - lo)))
    return limpio(n)


def media(FF, k):
    return statistics.mean(f[k] for f in FF)


def calibrar():
    t0, rs, B = time.time(), random.Random(SEED), td.json.loads(td.rutas(p124.NOMBRE)[0].read_text(encoding="utf-8"))["bandas"]
    p = 6 if td.PILOTO else 1
    with ProcessPoolExecutor(PROCESOS) as ex:
        reales, casos = er.esc.bandas_extra(p105.SEED)
        M = list(ex.map(er._muestra, list(enumerate(reales + casos))))[3:]
        ref6 = sorted(p105.cuenta(m, B, R6) for m in M)

        def fuera(f, rr):
            return sum(min(3.0, max(0.0, abs(f[r] - sum(B[r]) / 2) / ((B[r][1] - B[r][0]) / 2) - .7)) for r in rr)

        def cribar(cc, fase, repes):
            d = collections.defaultdict(list)
            for j, f in ex.map(rapida, [(j, c, i + j, fase) for j, c in enumerate(cc) for i in range(repes)], chunksize=4):
                d[j].append(fuera(f, RAPIDOS + LARGOS + er.OBJETIVOS[:2]))
            o = sorted((statistics.mean(v), j) for j, v in d.items())
            print("criba", fase, len(cc), [round(x, 2) for x, _ in o[:5]], round(time.time() - t0), flush=True)
            return [cc[j] for _, j in o]

        def evaluar(cc, fase, repes):
            F, out = list(ex.map(medir, [(j, c, i, fase, CAL, False) for j, c in enumerate(cc) for i in range(repes)], chunksize=2)), []
            for j, c in enumerate(cc):
                x = [f for f in F if f["nombre"] == j]
                out.append((statistics.mean(p105.distancia(f, B, AJUSTE) for f in x), statistics.mean(p105.cuenta(f, B, er.R32) for f in x), statistics.mean(p105.cuenta(f, B, AJUSTE) for f in x), c, x))
            out.sort(key=lambda o: o[0])
            print(fase, len(cc), [(round(o[0], 2), round(o[1], 1), round(o[2], 1)) for o in out[:4]], round(time.time() - t0), flush=True)
            return out
        base = {**er.D110["elegido"], "oido": .15, "deriva": .3, "q1": .15, "q2": .2, "e1": .5, "e2": 0}
        mezcla = lambda: limpio({**vecina(base, rs, 5), **{k: v for k, v in sorteo(rs).items() if k in SUYOS + ("p_retoque", "p_mut", "p_copia", "habito", "ventana")}})   # noqa: E731
        q1 = cribar([mezcla() for _ in range(400 // p)], 1, 1)
        q2 = cribar(q1[:20] + [vecina(c, rs, 5) for c in q1[:20] for _ in range(12 // p)], 2, 2)
        q3 = cribar(q2[:20] + [vecina(c, rs, 4) for c in q2[:20] for _ in range(12 // p)], 3, 2)
        r1 = evaluar(q3[:40 // p], 4, 2)
        r2 = evaluar([o[3] for o in r1[:8]] + [vecina(o[3], rs, 4) for o in r1[:8] for _ in range(9 // p)], 5, 2)
        r3 = evaluar([o[3] for o in r2[:6]] + [vecina(o[3], rs, 3) for o in r2[:6] for _ in range(9 // p)], 6, 3)
        r4 = evaluar([o[3] for o in r3[:5]], 7, 12)
    d, n32, n37, mejor, x = r4[0]
    fallos = {r: (sum(not B[r][0] <= f[r] <= B[r][1] for f in x), round(media(x, r), 3), [round(v, 3) for v in B[r]]) for r in AJUSTE}
    print("elegido", round(d, 2), n32, n37, mejor)
    print("fallos en 12:", {k: v for k, v in fallos.items() if v[0]})
    corte = {"32": er.D110["corte"]["32"], "8": er.D110["corte"]["nuevos"], "6": ref6[2]}
    print(corte, ref6)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", [{"fase": k, "puesto": j + 1, "distancia": o[0], "dentro_de_32": o[1], "dentro_de_37": o[2], **o[3]} for k, r in enumerate((r1, r2, r3, r4), 1) for j, o in enumerate(r)])
    td.registrar(131, NOMBRE, __file__, bandas=B, corte=corte, elegido=mejor, calibracion={"distancia": d, "dentro_de_32": n32, "dentro_de_37": n37, "fallos_en_12": fallos}, examen_sha256=td.pog.sha(er.__file__), motor_124_sha256=td.pog.sha(p124.__file__),
                 lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = ("Prueba 124: 23,5 de 32, 5,9 de ocho y 4,8 de ocho; se conoce lo que saca aquel escriba en cada rasgo, también en los reservados. De este escriba solo se han visto, con los textos de calibrar, los 37 rasgos que se ajustan.")
REGLA = "Está corregido si las medias de vocab, h2, h3, largo_primera y largo_ultima caen en sus bandas. Imita al Voynich si la media de rasgos dentro llega al corte (el 5 % más bajo de 40 muestras del Voynich) en los 32, en los ocho de la 110 y en los seis de la línea."
PREDICCION = ["Queda corregido: los cinco rasgos que fallaban caen en su banda.", "Acierta más de los 32 que el escriba de la 124, pero no llega al corte de 30.", "No llega a la vez a los dos cortes de los reservados."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(er.__file__) == d["examen_sha256"] and td.pog.sha(p124.__file__) == d["motor_124_sha256"], "cambió un módulo"
    B, m, k = d["bandas"], d["elegido"], d["corte"]
    S = {"corregido": (m, 24), "sin oído": ({**m, "oido": 0}, 12), "sin medida en los bordes": ({**m, "raras": 1}, 12), "escriba de la 124": ({"viejo": 1}, 24)}
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(medir, [(s, x, i, 9, NUEVOS, True) for s, (x, n) in S.items() for i in range(n)], chunksize=2))
    G = {"32": er.R32, "8": er.R8, "6": R6, "ajustados": AJUSTE}
    for f in F:
        f.update({f"dentro, {n}": p105.cuenta(f, B, r) for n, r in G.items()})
    td.pog.escribir(f"{NOMBRE}.csv", F)
    R, T, ARR = [], [], ["vocab", "h2", "h3", *LARGOS]
    for s in S:
        ff = [f for f in F if f["nombre"] == s]
        mm = {r: media(ff, r) for r in B}
        R.append({"sistema": s, "ejecuciones": len(ff), **{f"dentro, {n}": media(ff, f"dentro, {n}") for n in G}, "máximo de 32": max(f["dentro, 32"] for f in ff), "corregidos": sum(B[r][0] <= mm[r] <= B[r][1] for r in ARR), **{r: mm[r] for r in ARR}})
        T += [{"sistema": s, "rasgo": r, "grupo": "32" if r in er.R32 else "8" if r in er.R8 else "6" if r in R6 else "objetivos", "banda_inferior": B[r][0], "banda_superior": B[r][1], "media": mm[r], "dentro": sum(B[r][0] <= f[r] <= B[r][1] for f in ff), "ejecuciones": len(ff)} for r in B]
    a, v = R[0], R[3]
    for i, x in enumerate((a["corregidos"] == 5, v["dentro, 32"] < a["dentro, 32"] < k["32"], a["dentro, 8"] < k["8"] or a["dentro, 6"] < k["6"])):
        R[i].update(prediccion=i + 1, se_cumple=bool(x))
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.pog.escribir(f"{NOMBRE}_rasgos.csv", T)
    td.mostrar(R)
    print("cortes", k)
    for r in B:
        print(f"{r:26} [{B[r][0]:.3f}, {B[r][1]:.3f}]", *(f"{t['media']:.3f} ({t['dentro']}/{t['ejecuciones']})" for t in T if t["rasgo"] == r))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
