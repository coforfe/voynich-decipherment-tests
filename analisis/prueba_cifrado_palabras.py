"""Prueba 125: ¿HAY UN CIFRADO QUE RESPETE LAS PALABRAS Y DÉ LAS DEMÁS RAREZAS DEL VOYNICH? (PREDICCIÓN SELLADA)

La 115 vio que los finales de párrafo se conservan si a cada palabra del texto le corresponde una palabra cifrada. Aquí se busca, entre los cifrados de ese tipo, el que más se parece al Voynich en los
32 rasgos de la 105, los mismos con que se afinaron los escribas sin mensaje. Cada letra se escribe con una pieza de uno a tres signos (cadenas frecuentes del Voynich). Mandos:
  tablas      una sola, o tres: principio, medio y final de palabra;         fondo     cuántas piezas entran en el reparto;       economia   las letras más usadas, las piezas más usadas;
  homofonos   piezas por letra (1 a 4);     habito   probabilidad de repetir la última pieza usada para esa letra;               ordenar    letras de cada palabra en orden alfabético;
  vocales     quitar las vocales de dentro; corta    largo máximo en letras (abreviar por el final);                              nula       signo sin valor delante de la palabra;
  contacto    la pieza que abre la palabra se elige según la última letra de la anterior (tabla del Voynich B);                  deriva     y según el sitio en la línea, como en la 124;
  bordes      signo sin valor en la primera y en la última palabra de la línea.
Búsqueda con cuatro textos (César, Quijote, Manzoni, Muntaner): 900 cifrados al azar con siete cuentas rápidas, vecinos de los mejores y medida completa. Comprobación con cinco textos nuevos y cuatro
claves por texto. Se comparan: el mejor cifrado, el mismo con las palabras del texto barajadas (sin mensaje), el mismo con una sola pieza por letra, el texto sin cifrar y el escriba de la 110.
Examen: 32 rasgos ajustados; ocho reservados de la 110 y once de la línea (examen_rasgos.py), que la búsqueda no mira.

Uso:  python3 -I analisis/prueba_cifrado_palabras.py <carpeta_proyecto> calibrar|comprobar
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
import examen_rasgos as er  # noqa: E402
import prueba_cierre_cifrado as p115  # noqa: E402

td, p109 = er.td, p115.p109
SEED, NOMBRE, N, PROCESOS = 20261325, "prueba_cifrado_palabras", 10000, 10
CAL = ["Latín (César)", "Español (Quijote)", "Italiano (Manzoni)", "Catalán (Muntaner)"]
NUEVOS = ["Latín (Descartes)", "Latín (Plinio, árboles)", "Alemán (Fontane)", "Inglés (Austen)", "Italiano antiguo (Boccaccio)"]
RANGOS = {"tablas": [1, 3], "fondo": (25, 120), "economia": [0, 1], "homofonos": [1, 2, 3, 4], "habito": (0, 1), "ordenar": [0, 1], "vocales": [0, 1], "corta": (3, 12), "nula": (0, .5), "contacto": (0, 1.5), "deriva": (0, .8),
          "borde_inicial": (0, .4), "borde_final": (0, .4)}
ENTEROS = {"fondo", "corta"}
RAPIDOS = ["vocab", "hapax_pct", "top10_pct", "vecinos_razon", "h2", "long_media", "sd_long"]
CLAVES = 4
_C = {}
_cerca_lejos = td.esc.pao.cerca_lejos


def cerca_lejos(*a):
    """Algunos cifrados casi no repiten parejas de palabras y la razón no existe: se da un valor fuera de toda banda."""
    try:
        return _cerca_lejos(*a)
    except ZeroDivisionError:
        return 99.0, 99.0


td.esc.pao.cerca_lejos = cerca_lejos


def fondo():
    """Piezas del Voynich B por sitio (principio, medio, final de palabra) y en general, de más a menos usadas; y la tabla de sitios de la 121."""
    if not _C:
        c = [collections.Counter() for _ in range(4)]
        for _, L in td.voynich("B"):
            for w in map(td.signos, L):
                for k in (1, 2, 3):
                    for i in range(len(w) - k + 1):
                        c[3][w[i:i + k]] += 1
                        c[0 if i == 0 else 2 if i + k == len(w) else 1][w[i:i + k]] += 1
        _C["piezas"] = [[td.eva(x) for x, _ in y.most_common(130)] for y in c]
        s, n = collections.defaultdict(float), collections.Counter()
        for _, b, w in er.p121.interior(td.voynich("B"), False):
            s[w[0]] += b - .5
            n[w[0]] += 1
        t = {a: s[a] / (n[a] + 20) for a in n}
        sd = math.sqrt(sum(n[a] * t[a] ** 2 for a in n) / sum(n.values()))
        _C["sitio"], _C["contacto"], _C["texto"] = {a: v / sd for a, v in t.items()}, td.esc.entorno()["contacto"], {}
    return _C


def llano(nom, barajar, sem):
    C = fondo()
    if nom not in C["texto"]:
        rs, out, t = random.Random(f"{SEED} {nom}"), [], 0
        for p, i, f, L in p109.en_lineas(p115.parrafos(nom), rs):
            if t >= N:
                break
            out.append(((p, i, f), L))
            t += len(L)
        C["texto"][nom] = out
    its = C["texto"][nom]
    if barajar:
        pal = [w for _, L in its for w in L]
        random.Random(sem).shuffle(pal)
        it = iter(pal)
        its = [(pg, [next(it) for _ in L]) for pg, L in its]
    return its


def cifrar(its, m, sem):
    C, rs = fondo(), random.Random(sem)
    frec = collections.Counter(x for _, L in its for w in L for x in w)
    orden = [x for x, _ in frec.most_common()]
    T = []
    for j in ((0, 1, 2) if m["tablas"] == 3 else (3,)):
        P = C["piezas"][j][:max(m["fondo"], len(orden) * m["homofonos"])]
        P = P[:len(orden) * m["homofonos"]] if m["economia"] else P
        if not m["economia"]:
            rs.shuffle(P)
        while len(P) < len(orden) * m["homofonos"]:
            P = P + [rs.choice(P) + rs.choice(P)]
        T.append({x: P[i::len(orden)][:m["homofonos"]] for i, x in enumerate(orden)})
    nulas, ult, out = [td.eva(x) for x in rs.sample([w for w in C["piezas"][0][:20]], 3)], {}, []

    def pieza(x, j, prev, pos):
        op = T[j][x]
        if len(op) == 1:
            return op[0]
        if (x, j) in ult and rs.random() < m["habito"]:
            return ult[x, j]
        if prev is None:
            w = rs.choice(op)
        else:
            w = rs.choices(op, [C["contacto"].get((prev, y[0]), .5) ** m["contacto"] * math.exp(m["deriva"] * pos * C["sitio"].get(y[0], 0)) for y in op])[0]
        ult[x, j] = w
        return w
    for pg, L in its:
        R = []
        for i, w in enumerate(L):
            if m["vocales"] and len(w) > 2:
                w = w[0] + "".join(x for x in w[1:-1] if x not in "aeiou") + w[-1]
            w = w[:m["corta"]]
            if m["ordenar"]:
                w = "".join(sorted(w))
            pos, prev = 2 * i / max(1, len(L) - 1) - 1, R[-1][-1] if R else "$"
            c = "".join(pieza(x, 0 if len(T) == 1 or k == 0 else 2 if k == len(w) - 1 else 1, prev if k == 0 else None, pos) for k, x in enumerate(w))
            if rs.random() < m["nula"] or (i == 0 and rs.random() < m["borde_inicial"]):
                c = rs.choice(nulas) + c
            if i == len(L) - 1 and rs.random() < m["borde_final"]:
                c = c + rs.choice(nulas)
            R.append(c)
        out.append((pg, R))
    return out


def texto(a):
    sistema, m, nom, sem = a
    if sistema == "escriba de la 110":
        return td.escriba(sistema, sem, N, texto=sem // 20)
    its = llano(nom, sistema == "barajado", sem)
    return its if sistema == "sin cifrar" else cifrar(its, m, sem)


def rapida(a):
    j, m, nom, sem = a
    its = texto(("x", m, nom, sem))
    pal = [w for _, L in its for w in L]
    c, x = collections.Counter(pal), td.pe.medir(pal, [L for _, L in its])
    return {"j": j, "vocab": len(c), "hapax_pct": 100 * sum(v == 1 for v in c.values()) / len(c), "top10_pct": 100 * sum(v for _, v in c.most_common(10)) / len(pal), "vecinos_razon": x["vecinos_razon"], "h2": x["h2"],
            "long_media": statistics.mean(map(len, pal)), "sd_long": statistics.stdev(map(len, pal))}


def completa(a):
    j, sistema, m, nom, sem, todo = a
    its = texto((sistema, m, nom, sem))
    return {"nombre": j, "texto": nom, "semilla": sem, **(er.completo(its, sem) if todo else er.p105.medir_muestra((sem, its)))}


def sorteo(rs):
    return {k: rs.choice(v) if isinstance(v, list) else round(rs.uniform(*v), 0 if k in ENTEROS else 3) for k, v in RANGOS.items()}


def vecina(c, rs, cuantos=4):
    n = dict(c)
    for k in rs.sample(list(RANGOS), cuantos):
        v = RANGOS[k]
        n[k] = rs.choice(v) if isinstance(v, list) else round(min(v[1], max(v[0], c[k] + rs.gauss(0, .15) * (v[1] - v[0]))), 0 if k in ENTEROS else 3)
    return n


def limpio(c):
    return {k: int(v) if k in ENTEROS else v for k, v in c.items()}


def calibrar():
    t0, rs = time.time(), random.Random(SEED)
    with ProcessPoolExecutor(PROCESOS) as ex:
        B, ref, corte = er.bandas(ex)

        def cribar(cc, fase, repes):
            d = collections.defaultdict(list)
            for f in ex.map(rapida, [(j, c, CAL[(i + j) % 4], SEED + 10000 * fase + i) for j, c in enumerate(cc) for i in range(repes)], chunksize=5):
                d[f["j"]].append(sum(min(3.0, max(0.0, abs(f[r] - sum(B[r]) / 2) / ((B[r][1] - B[r][0]) / 2) - .8)) for r in RAPIDOS))
            o = sorted((statistics.mean(v), j) for j, v in d.items())
            print("criba", fase, [round(x, 2) for x, _ in o[:5]], round(time.time() - t0), flush=True)
            return [cc[j] for _, j in o]

        def evaluar(cc, fase, repes):
            F, out = list(ex.map(completa, [(j, "x", c, CAL[i % 4], SEED + 10000 * fase + i, False) for j, c in enumerate(cc) for i in range(repes)], chunksize=2)), []
            for j, c in enumerate(cc):
                x = [f for f in F if f["nombre"] == j]
                out.append((statistics.mean(er.p105.distancia(f, B, er.R32) for f in x), statistics.mean(er.p105.cuenta(f, B, er.R32) for f in x), c, x))
            out.sort(key=lambda o: o[0])
            print(fase, [(round(d, 2), round(n, 1)) for d, n, _, _ in out[:5]], round(time.time() - t0), flush=True)
            return out
        q1 = cribar([limpio(sorteo(rs)) for _ in range(900)], 1, 1)
        q2 = cribar(q1[:20] + [limpio(vecina(c, rs)) for c in q1[:20] for _ in range(14)], 2, 4)
        r1 = evaluar(q2[:30], 3, 2)
        r2 = evaluar([o[2] for o in r1[:7]] + [limpio(vecina(o[2], rs)) for o in r1[:7] for _ in range(8)], 4, 2)
        r3 = evaluar([o[2] for o in r2[:5]] + [limpio(vecina(o[2], rs, 3)) for o in r2[:5] for _ in range(7)], 5, 4)
        r4 = evaluar([o[2] for o in r3[:4]], 6, 12)
    d, n, mejor, x = r4[0]
    fallos = {r: sum(not B[r][0] <= f[r] <= B[r][1] for f in x) for r in er.R32}
    print("elegido", round(d, 2), round(n, 2), mejor)
    print("fallos en 12:", {k: (v, round(statistics.mean(f[k] for f in x), 3), [round(y, 3) for y in B[k]]) for k, v in fallos.items() if v})
    print("ejemplo", [w for _, L in texto(("x", mejor, CAL[0], SEED))[:3] for w in L][:24], round(time.time() - t0))
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", [{"fase": k, "puesto": j + 1, "distancia": o[0], "dentro_de_32": o[1], **o[2]} for k, r in enumerate((r1, r2, r3, r4), 1) for j, o in enumerate(r)])
    td.registrar(125, NOMBRE, __file__, bandas=B, corte=corte, referencia_voynich=ref, elegido=mejor, calibracion={"distancia": d, "dentro_de_32": n, "fallos_en_12": fallos}, examen_sha256=td.pog.sha(er.__file__), script_115_sha256=td.pog.sha(p115.__file__),
                 lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = "El escriba sin mensaje de la 110 da 25,2 de 32 y 4,2 de los ocho reservados. Los rasgos reservados no se han medido en ningún texto cifrado de esta prueba. Los textos de comprobar no se han medido con el examen."
REGLA = "Un cifrado imita al Voynich si la media de rasgos dentro llega al corte (el 5 % más bajo de 40 muestras del Voynich) en los 32, en los ocho de la 110 y en los ocho de la línea."
PREDICCION = ["El mejor cifrado no llega al corte en los 32 rasgos.", "Se queda por debajo del escriba sin mensaje de la 110 en los 32 rasgos.", "Con las palabras del texto barajadas, el mismo cifrado pierde menos de dos de los 32 rasgos: casi ninguno depende de que haya mensaje."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(er.__file__) == d["examen_sha256"] and td.pog.sha(p115.__file__) == d["script_115_sha256"], "cambió un módulo"
    B, m, k = d["bandas"], d["elegido"], d["corte"]
    S = {"mejor cifrado": m, "barajado": m, "una pieza por letra": {**m, "homofonos": 1}, "sin cifrar": m, "escriba de la 110": m}
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(completa, [(s, s, x, n if s != "escriba de la 110" else "", SEED + 90000 + 20 * (5 * c + i), True) for s, x in S.items() for i, n in enumerate(NUEVOS) for c in range(CLAVES)], chunksize=2))
    G = {"32": er.R32, "8": er.R8, "línea": er.RESERVADOS, "objetivos": er.OBJETIVOS}
    for f in F:
        f.update({f"dentro, {n}": er.p105.cuenta(f, B, r) for n, r in G.items()})
    td.pog.escribir(f"{NOMBRE}.csv", F)
    R, T = [], []
    for s in S:
        ff = [f for f in F if f["nombre"] == s]
        R.append({"sistema": s, **{f"dentro, {n}": statistics.mean(f[f"dentro, {n}"] for f in ff) for n in G}, "máximo de 32": max(f["dentro, 32"] for f in ff)})
        T += [{"sistema": s, "rasgo": r, "grupo": next(n for n, x in G.items() if r in x), "banda_inferior": B[r][0], "banda_superior": B[r][1], "media": statistics.mean(f[r] for f in ff), "dentro": sum(B[r][0] <= f[r] <= B[r][1] for f in ff), "ejecuciones": len(ff)} for r in B]
    a = [r["dentro, 32"] for r in R]
    for i, v in enumerate((a[0] < k["32"], a[0] < a[4], a[0] - a[1] < 2)):
        R[i].update(prediccion=i + 1, se_cumple=v)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.pog.escribir(f"{NOMBRE}_rasgos.csv", T)
    td.mostrar(R)
    print("cortes", k)
    for r in B:
        print(f"{r:26} [{B[r][0]:.3f}, {B[r][1]:.3f}]", *(f"{t['media']:.3f} ({t['dentro']})" for t in T if t["rasgo"] == r))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
