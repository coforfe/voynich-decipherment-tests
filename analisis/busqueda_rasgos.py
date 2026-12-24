"""Búsqueda común de las pruebas 136 y 137: la de la 131 (cribas rápidas, vecinos y medida completa) para cualquier generador. No mide nada por sí sola."""
import collections
import math
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_escriba_corregido as p131  # noqa: E402

er, td, p105 = p131.er, p131.td, p131.p105
AJUSTE, R6 = p131.AJUSTE, p131.R6
GRUPOS = {"32": er.R32, "8": er.R8, "6": R6, "ajustados": AJUSTE}


def rapida(its):
    """Las doce cuentas rápidas de la 131."""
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
    return {"vocab": len(c), "hapax_pct": 100 * sum(v == 1 for v in c.values()) / len(c), "top10_pct": 100 * sum(v for _, v in c.most_common(10)) / len(pal), "vecinos_razon": x["vecinos_razon"], "h2": x["h2"], "h3": H(n[3]) - H(n[2]),
            "long_media": statistics.mean(map(len, pal)), "sd_long": statistics.stdev(map(len, pal)), "largo_primera": (statistics.mean(len(L[0]) for L in LL) - med) / sd, "largo_ultima": (statistics.mean(len(L[-1]) for L in LL) - med) / sd,
            "unicas_inicio": u([L[0] for L in LL]) / um, "unicas_final": u([L[-1] for L in LL]) / um}


def completa(its, sem, todo):
    x = er.completo(its, sem) if todo else {**p105.medir_muestra((sem, its)), **er.linea(its, sem, 20)}
    return x if todo else {k: x[k] for k in AJUSTE}


def fuera(f, B, rr):
    return sum(min(3.0, max(0.0, abs(f[r] - sum(B[r]) / 2) / ((B[r][1] - B[r][0]) / 2) - .7)) for r in rr)


def buscar(ex, criba, medir, azar, vecina, B, piloto=False):
    """criba((j, mandos, repetición, fase)) -> (j, cuentas); medir((j, mandos, repetición, fase)) -> (j, rasgos). Devuelve las cuatro rondas de la medida completa."""
    t0, p, rr = time.time(), 6 if piloto else 1, p131.RAPIDOS + p131.LARGOS + er.OBJETIVOS[:2]

    def cribar(cc, fase, repes):
        d = collections.defaultdict(list)
        for j, f in ex.map(criba, [(j, c, i + j, fase) for j, c in enumerate(cc) for i in range(repes)], chunksize=4):
            d[j].append(fuera(f, B, rr))
        o = sorted((statistics.mean(v), j) for j, v in d.items())
        print("criba", fase, len(cc), [round(x, 2) for x, _ in o[:5]], round(time.time() - t0), flush=True)
        return [cc[j] for _, j in o]

    def evaluar(cc, fase, repes):
        d, out = collections.defaultdict(list), []
        for j, f in ex.map(medir, [(j, c, i, fase) for j, c in enumerate(cc) for i in range(repes)], chunksize=2):
            d[j].append(f)
        for j, c in enumerate(cc):
            out.append((statistics.mean(p105.distancia(f, B, AJUSTE) for f in d[j]), statistics.mean(p105.cuenta(f, B, er.R32) for f in d[j]), statistics.mean(p105.cuenta(f, B, AJUSTE) for f in d[j]), c, d[j]))
        out.sort(key=lambda o: o[0])
        print(fase, len(cc), [(round(o[0], 2), round(o[1], 1), round(o[2], 1)) for o in out[:4]], round(time.time() - t0), flush=True)
        return out
    q = cribar([azar() for _ in range(320 // p)], 1, 1)
    for fase, cuantos in ((2, 5), (3, 4)):
        q = cribar(q[:18] + [vecina(c, cuantos) for c in q[:18] for _ in range(max(1, 10 // p))], fase, 2)
    R = [evaluar(q[:32 // p], 4, 2)]
    R.append(evaluar([o[3] for o in R[-1][:7]] + [vecina(o[3], 4) for o in R[-1][:7] for _ in range(max(1, 8 // p))], 5, 2))
    R.append(evaluar([o[3] for o in R[-1][:5]] + [vecina(o[3], 3) for o in R[-1][:5] for _ in range(max(1, 8 // p))], 6, 3))
    R.append(evaluar([o[3] for o in R[-1][:4]], 7, 12 if not piloto else 4))
    return R


def fallos(x, B):
    return {r: (sum(not B[r][0] <= f[r] <= B[r][1] for f in x), round(statistics.mean(f[r] for f in x), 3), [round(v, 3) for v in B[r]]) for r in AJUSTE if any(not B[r][0] <= f[r] <= B[r][1] for f in x)}


def filas(R):
    return [{"fase": k, "puesto": j + 1, "distancia": o[0], "dentro_de_32": o[1], "dentro_de_37": o[2], **o[3]} for k, r in enumerate(R, 1) for j, o in enumerate(r)]
