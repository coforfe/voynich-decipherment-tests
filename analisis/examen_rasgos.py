"""Examen común de las pruebas 124 y 125: los 32 rasgos de la 105 y los ocho reservados de la 110, más los del sitio en la línea. No mide nada por sí solo.

  objetivos     unicas_inicio y unicas_final (parte de palabras de un solo uso en el borde de la línea, entre la de en medio) y deriva_primera (bits que dice el sitio en la línea
                sobre la primera letra de la palabra, prueba 121);
  reservados    ocho rasgos de la línea que no se usan para ajustar nada: largo de la primera y de la última palabra y cambio del largo a lo largo de la línea (en desviaciones), deriva de la
                última y de la segunda letra, «k» más a la izquierda que «t», únicas en la segunda palabra (entre la de en medio) y parte de las únicas del borde que son variantes de una
                palabra común, menos la de las de en medio.
Bandas: mínimo y máximo de las tres ventanas de 10.000 palabras del Voynich, ± 2 desviaciones de 40 muestras de páginas del B, como en la 105 y la 110.
"""
import collections
import json
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_sitio_en_linea as p121  # noqa: E402
import prueba_vocabulario_inventado as p110  # noqa: E402
import tanda_diez as td  # noqa: E402

p105, esc = p110.p105, td.esc
D110 = json.loads(p110.PRED.read_text(encoding="utf-8"))
R8 = p110.NUEVOS8
R32 = [r for r in D110["bandas"] if r not in R8]
OBJETIVOS = ["unicas_inicio", "unicas_final", "deriva_primera"]
RESERVADOS = ["largo_primera", "largo_ultima", "largo_pendiente", "deriva_ultima", "deriva_segunda", "k_antes_que_t", "unicas_segunda", "variantes_borde"]


def linea(its, sem, veces=60):
    pal = [w for _, L in its for w in L]
    c, letras = collections.Counter(pal), sorted(set("".join(pal)))
    com = {w for w, n in c.items() if n >= 5}
    LL = [L for _, L in its if len(L) >= 5]
    med = [w for L in LL for w in L[2:-1]]
    u = lambda ws: sum(c[w] == 1 for w in ws) / max(1, len(ws))   # noqa: E731
    memo = {}

    def var(ws):
        ws = [w for w in ws if c[w] == 1]
        for w in ws:
            if w not in memo:
                memo[w] = any(x in com for x in p110.a_un_cambio(w, letras))
        return sum(memo[w] for w in ws) / max(1, len(ws))
    sd, lm, um = statistics.pstdev(map(len, pal)), statistics.mean(map(len, med)), max(u(med), 1e-9)
    x, rng = p121.interior(its, False), np.random.default_rng(sem)
    lin, sit = np.array([a for a, _, _ in x]), np.array([b for _, b, _ in x])
    q, bar = np.minimum(4, (5 * sit).astype(int)), p121.barajador(lin, rng)
    g = {n: np.unique([h(w) for _, _, w in x], return_inverse=True)[1] for n, h in (("deriva_primera", lambda w: w[0]), ("deriva_ultima", lambda w: w[-1]), ("deriva_segunda", lambda w: w[1:2]))}
    nul = {n: [] for n in g}
    for _ in range(veces):
        o = bar()
        for n, v in g.items():
            nul[n].append(p121.mi(v[o], q, v.max() + 1, 5))
    L = np.array([len(w) for _, _, w in x], float)
    k, t = (np.array([a in w and b not in w for _, _, w in x]) for a, b in ("kt", "tk"))
    return {"unicas_inicio": u([L[0] for L in LL]) / um, "unicas_final": u([L[-1] for L in LL]) / um, **{n: p121.mi(v, q, v.max() + 1, 5) - statistics.mean(nul[n]) for n, v in g.items()},
            "largo_primera": (statistics.mean(len(L[0]) for L in LL) - lm) / sd, "largo_ultima": (statistics.mean(len(L[-1]) for L in LL) - lm) / sd, "largo_pendiente": float(np.polyfit(sit, L, 1)[0]) / sd,
            "k_antes_que_t": float(sit[t].mean() - sit[k].mean()) if k.sum() > 20 and t.sum() > 20 else 0.0, "unicas_segunda": u([L[1] for L in LL]) / um,
            "variantes_borde": var([w for L in LL for w in (L[0], L[-1])]) - var(med)}


def completo(its, sem):
    return {**esc.medir_24(its, sem), **p105.reservados(its, sem), **p110.nuevos(its, sem), **linea(its, sem)}


def _muestra(a):
    i, its = a
    return linea(its, p110.SEED + i)


def bandas(ex):
    """Bandas de la 110 y, hechas igual, las de los rasgos de línea. Devuelve también lo que sacan las 40 muestras del Voynich."""
    reales, casos = esc.bandas_extra(p105.SEED)
    M = list(ex.map(_muestra, list(enumerate(reales + casos))))
    B = {k: tuple(v) for k, v in D110["bandas"].items()}
    for r in OBJETIVOS + RESERVADOS:
        s, v = statistics.stdev(m[r] for m in M[3:]), [m[r] for m in M[:3]]
        B[r] = (min(v) - 2 * s, max(v) + 2 * s)
    n = sorted(p105.cuenta(m, B, RESERVADOS) for m in M[3:])
    return B, {"línea": n}, {"32": D110["corte"]["32"], "8": D110["corte"]["nuevos"], "línea": n[2]}
