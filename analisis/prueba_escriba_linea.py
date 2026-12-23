"""Prueba 124: ¿QUÉ LE FALTA AL ESCRIBA SIN MENSAJE PARA QUE SUS LÍNEAS SEAN COMO LAS DEL VOYNICH? (PREDICCIÓN SELLADA)

El escriba de la 110 no junta palabras raras en los extremos de la línea (111) ni cambia de letras a lo largo de ella (121). Aquí se le dan los dos gestos:
  deriva   d: entre las seis palabras que piensa prefiere, al principio de la línea, las que empiezan por letras que tiran a la izquierda, y al final las otras. La tabla de letras sale del
           Voynich B (sitio medio de cada primera letra): el gesto se pone a propósito, no se descubre;
  bordes   con probabilidad q1 en la primera palabra de la línea y q2 en la última pone una palabra fuera de lo corriente: «nueva» (retoca dos veces una de las últimas 200), «junta» (dos de las
           últimas 200) o «letra» (le pone delante, o detrás si es la última, una letra más).
Ajuste con cuatro textos: d para la deriva de la primera letra; q1 y q2, de cada gesto, para las palabras únicas en cada borde; y entre las nueve parejas de gestos, la que más conserva de
los 32 rasgos de la 105. Comprobación: 24 ejecuciones con seis textos nuevos.
Examen: los tres objetivos, los 32 rasgos, los ocho reservados de la 110 y OCHO RESERVADOS NUEVOS de la línea (examen_rasgos.py), que no se miran al ajustar.

Uso:  python3 -I analisis/prueba_escriba_linea.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import math
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import examen_rasgos as er  # noqa: E402

td, eh = er.td, er.td.eh
SEED, NOMBRE, N = 20261324, "prueba_escriba_linea", 10000
DS, QS, GESTOS = [0, .15, .3, .45, .6, .8, 1.0, 1.3], [.05, .1, .15, .2, .3, .4], ["nueva", "junta", "letra"]
CAL, NUEVOS, REPES, NUEVAS, PROCESOS = td.esc.pgi.CAL, td.esc.pgi.NUEVOS, 8, 24, 10
_C = {}


def clase():
    if _C:
        return _C["c"]
    x = er.p121.interior(td.voynich("B"), False)
    s, n = collections.defaultdict(float), collections.Counter()
    for _, b, w in x:
        s[w[0]] += b - .5
        n[w[0]] += 1
    t = {a: s[a] / (n[a] + 20) for a in n}
    sd = math.sqrt(sum(n[a] * t[a] ** 2 for a in n) / sum(n.values()))
    t = {a: v / sd for a, v in t.items()}
    base = eh.clase()

    class EscribaLinea(base):
        def __init__(self, rs, letras, deriva=0.0, **kw):
            super().__init__(rs, letras, **kw)
            self.deriva = deriva

        def otra(self):
            if not self.deriva or not self.L:
                return super().otra()
            hacer = lambda: (self.nula if self.todas and self.rs.random() < self.p_copia else self.cifrada)()   # noqa: E731
            op, u, k = [hacer() for _ in range(td.esc.CANDIDATAS)], self.L[-1][-1], len(self.L[-1])
            pos, c = 2 * min(1, len(self.L) / max(1, self.largo - 1)) - 1, td.esc._E["contacto"]
            return self.rs.choices(op, [c.get((u, w[0]), .5) ** self.g * math.exp(-self.inercia * abs(len(w) - k) + self.deriva * pos * t.get(w[0], 0)) for w in op])[0]
    _C["c"] = EscribaLinea
    return EscribaLinea


def bordes(its, g1, q1, g2, q2, sem):
    rs, v, out = random.Random(sem), collections.deque(maxlen=200), []

    def rara(g, final):
        w = rs.choice(v)
        if g == "nueva":
            return td.h3.mutar(td.h3.mutar(w, rs), rs)
        if g == "junta":
            return w + rs.choice(v)
        x = rs.choice(rs.choice(v))
        return w + x if final else x + w
    for pg, L in its:
        L = list(L)
        if len(v) > 100 and len(L) >= 3:
            if rs.random() < q1:
                L[0] = rara(g1, False)
            if rs.random() < q2:
                L[-1] = rara(g2, True)
        v.extend(L)
        out.append((pg, L))
    return out


def generar(m, texto, sem):
    E, c = td.esc.entorno(), clase()
    E["pai"].h3.rs = random.Random(sem + 3)
    if texto[0] not in E["letras"]:
        E["letras"][texto[0]] = "".join(td.esc.psc.textos(E["pai"], [texto])[texto[0]])
    x = c(random.Random(sem + 1), E["letras"][texto[0]], deriva=m["d"], **{**E["base36"], **er.D110["elegido"]})
    its = td.esc.pgc.con_parrafos(E["ec"].items_de(x.escribir(N + 300), N), E["largos"], random.Random(sem + 2))
    return bordes(its, m["g1"], m["q1"], m["g2"], m["q2"], sem + 4)


def tarea(a):
    fase, nombre, m, i, textos, que = a
    sem = SEED + 100000 * fase + 20 * i
    its = generar(m, textos[i % len(textos)], sem)
    f = {"nombre": nombre, "ejecucion": i, "texto": textos[i % len(textos)][0], **m}
    if que == "linea":                    # al ajustar, solo los tres objetivos
        x = er.linea(its, sem)
        return {**f, **{k: x[k] for k in er.OBJETIVOS}}
    if que == "32":
        return {**f, **er.p105.medir_muestra((sem, its))}
    return {**f, **er.completo(its, sem)}


def calibrar():
    nada = {"d": 0, "g1": "nueva", "q1": 0, "g2": "nueva", "q2": 0}
    with ProcessPoolExecutor(PROCESOS) as ex:
        B, ref, corte = er.bandas(ex)
        cen = {r: sum(B[r]) / 2 for r in er.OBJETIVOS}
        med = lambda F, k: statistics.mean(f[k] for f in F)   # noqa: E731
        D = list(ex.map(tarea, [(1, "d", {**nada, "d": d}, i, CAL, "linea") for d in DS for i in range(12)]))
        T = [{"mando": "d", "gesto": "", "valor": d, "medida": med([f for f in D if f["d"] == d], "deriva_primera")} for d in DS]
        d = min(T, key=lambda t: abs(t["medida"] - cen["deriva_primera"]))["valor"]
        G = list(ex.map(tarea, [(2, f"{g}", {"d": d, "g1": g, "q1": q, "g2": g, "q2": q}, i, CAL, "linea") for g in GESTOS for q in QS for i in range(REPES)]))
        el = {}
        for lado, r in ((1, "unicas_inicio"), (2, "unicas_final")):
            for g in GESTOS:
                t = [{"mando": f"q{lado}", "gesto": g, "valor": q, "medida": med([f for f in G if f["nombre"] == g and f["q1"] == q], r)} for q in QS]
                el[lado, g] = min(t, key=lambda x: abs(x["medida"] - cen[r]))["valor"]
                T += t
        P = list(ex.map(tarea, [(3, f"{a}+{b}", {"d": d, "g1": a, "q1": el[1, a], "g2": b, "q2": el[2, b]}, i, CAL, "32") for a in GESTOS for b in GESTOS for i in range(4)] + [(3, "sin gestos", nada, i, CAL, "32") for i in range(4)]))
        for n in dict.fromkeys(f["nombre"] for f in P):
            ff = [f for f in P if f["nombre"] == n]
            T.append({"mando": "pareja", "gesto": n, "medida": statistics.mean(er.p105.cuenta(f, B, er.R32) for f in ff), "distancia": statistics.mean(er.p105.distancia(f, B, er.R32) for f in ff)})
        mejor = min((t for t in T if t["mando"] == "pareja" and t["gesto"] != "sin gestos"), key=lambda t: t["distancia"])["gesto"].split("+")
    elegido = {"d": d, "g1": mejor[0], "q1": el[1, mejor[0]], "g2": mejor[1], "q2": el[2, mejor[1]]}
    td.mostrar(T)
    print({r: [round(x, 4) for x in B[r]] for r in er.OBJETIVOS + er.RESERVADOS}, corte, ref, elegido)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", T)
    td.registrar(124, NOMBRE, __file__, bandas=B, referencia_voynich=ref, corte=corte, elegido=elegido, examen_sha256=td.pog.sha(er.__file__), lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = ("Pruebas 110, 111 y 121: el escriba de la 110 da 25,2 de 32 y 4,2 de 8; no cambia las letras a lo largo de la línea y sus únicas no se juntan en los bordes. En la 121 se midió en él la deriva de la última letra (casi nula). "
         "Los ocho reservados de la línea se han medido en el Voynich para hacer sus bandas y en ningún escriba.")
REGLA = "Consigue los dos rasgos si las medias de las 24 ejecuciones caen en las tres bandas de los objetivos. Imita al Voynich si la media de rasgos dentro llega al corte (el 5 % más bajo de 40 muestras del Voynich) en los 32, en los ocho de la 110 y en los ocho de la línea."
PREDICCION = ["Consigue los dos rasgos a la vez.", "No llega al corte en los 32 rasgos ni pierde más de dos de los 25,2 del escriba de la 110.", "Tampoco llega al corte en los ocho reservados de la línea."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(er.__file__) == d["examen_sha256"], "cambió el examen"
    B, m, k = d["bandas"], d["elegido"], d["corte"]
    S = {"con los dos gestos": m, "solo la deriva": {**m, "q1": 0, "q2": 0}, "solo los bordes": {**m, "d": 0}, "escriba de la 110": {**m, "d": 0, "q1": 0, "q2": 0}}
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(tarea, [(9, s, x, i, NUEVOS, "todo") for s, x in S.items() for i in range(NUEVAS)], chunksize=2))
    G = {"32": er.R32, "8": er.R8, "línea": er.RESERVADOS, "objetivos": er.OBJETIVOS}
    for f in F:
        f.update({f"dentro, {n}": er.p105.cuenta(f, B, r) for n, r in G.items()})
    td.pog.escribir(f"{NOMBRE}.csv", F)
    R, T = [], []
    for s in S:
        ff = [f for f in F if f["nombre"] == s]
        mm = {r: statistics.mean(f[r] for f in ff) for r in B}
        R.append({"sistema": s, **{f"dentro, {n}": statistics.mean(f[f"dentro, {n}"] for f in ff) for n in G}, "objetivos con la media en banda": sum(B[r][0] <= mm[r] <= B[r][1] for r in er.OBJETIVOS), **{r: mm[r] for r in er.OBJETIVOS}})
        T += [{"sistema": s, "rasgo": r, "grupo": next(n for n, x in G.items() if r in x), "banda_inferior": B[r][0], "banda_superior": B[r][1], "media": mm[r], "dentro": sum(B[r][0] <= f[r] <= B[r][1] for f in ff), "ejecuciones": len(ff)} for r in B]
    a, base = R[0], R[3]
    for i, v in enumerate((a["objetivos con la media en banda"] == 3, a["dentro, 32"] < k["32"] and a["dentro, 32"] >= base["dentro, 32"] - 2, a["dentro, línea"] < k["línea"])):
        R[i].update(prediccion=i + 1, se_cumple=v)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.pog.escribir(f"{NOMBRE}_rasgos.csv", T)
    td.mostrar(R)
    print("cortes", k)
    for r in B:
        print(f"{r:26} [{B[r][0]:.3f}, {B[r][1]:.3f}]", *(f"{t['media']:.3f} ({t['dentro']})" for t in T if t["rasgo"] == r))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
