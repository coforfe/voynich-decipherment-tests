"""Pruebas 97 y 98, ANÁLISIS AÑADIDO TRAS VER LOS RESULTADOS (no es una comprobación registrada).

1. El Voynich B superó el techo de la 97 por menos de una milésima, menos que el ruido de los barajados. Se repite con 1.000
   barajados para el Voynich y 200 ventanas nuevas (otras semillas) de cada generador.
2. Qué parte del orden se ve en rasgos sencillos de las dos palabras: longitud, letra siguiente a la primera, letra anterior a la
   última y si llevan «gallow» (k, t, p, f). Exceso de información sobre el barajado de posición de la 98, en todo el B.
3. Las parejas de palabras que más se repiten por encima de lo esperado con ese barajado.

Uso:  python3 -I analisis/prueba_orden_generador_adicional.py <carpeta_proyecto>
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_orden_generador as pog  # noqa: E402

pe = pog.pe
SEED = 20261297 + 500000
NUEVAS = 200
BARAJ = 1000


def generador(a):
    g, k = a
    det, its = pog.generar(g, k)
    return g, det, k, pog.exceso(its, pog.CAJAS["bloque"], random.Random(SEED + k))[0]


def voynich(a):
    x, i = a
    its = pog.ventanas(pog.lineas_voynich(x))[i]
    return x, i, pog.exceso(its, pog.CAJAS["bloque"], random.Random(SEED + 10 * i + (x == "A")), BARAJ)[0]


RASGOS = {
    "palabra entera": lambda a, b: (a, b),
    "longitudes": lambda a, b: (min(len(a), 8), min(len(b), 8)),
    "penúltima letra y segunda letra": lambda a, b: (a[-2:-1], b[1:2]),
    "gallow en las dos": lambda a, b: (any(c in a for c in "ktpf"), any(c in b for c in "ktpf")),
}


def rasgos():
    its = pog.lineas_voynich("B")
    caja = pog.CAJAS["posición"]
    inter = [(b, pg, L[1:-1]) for b, (pg, L) in zip(pog.bloques(its), its) if len(L) >= 4]
    claves = [[caja(b, pg, j, len(L), w) for j, w in enumerate(L)] for b, pg, L in inter]

    def parejas(ls):
        return [(a, c) for L in ls for a, c in zip(L, L[1:]) if pe.sin_parecidas(a, c)]
    rs = random.Random(SEED)
    real = parejas([L for *_, L in inter])
    nul, esp = collections.defaultdict(list), collections.Counter()
    n = 200
    for _ in range(n):
        c = collections.defaultdict(list)
        for ks, (*_, L) in zip(claves, inter):
            for k, w in zip(ks, L):
                c[k].append(w)
        for v in c.values():
            rs.shuffle(v)
        pp = parejas([[c[k].pop() for k in ks] for ks in claves])
        esp.update(pp)
        for r, f in RASGOS.items():
            nul[r].append(pe.info_mutua([f(*p) for p in pp]))
    filas = []
    for r, f in RASGOS.items():
        v, m, s = pe.info_mutua([f(*p) for p in real]), statistics.mean(nul[r]), statistics.stdev(nul[r])
        filas.append({"analisis": "rasgos (todo el B, barajado de posición)", "dato": r, "valor": v - m, "z": (v - m) / s,
                      "parejas": len(real)})
    cnt = collections.Counter(real)
    top = sorted((p for p in cnt if cnt[p] >= 8), key=lambda p: (-(cnt[p] - esp[p] / n) / max(esp[p] / n, 1) ** 0.5, p))[:12]
    filas += [{"analisis": "parejas más repetidas de lo esperado", "dato": " ".join(p), "valor": cnt[p], "esperado": esp[p] / n}
              for p in top]
    return filas


def main():
    with ProcessPoolExecutor(10) as ex:
        fg = [ex.submit(generador, (g, 1000 + k)) for g in pog.GENERADORES for k in range(NUEVAS)]
        fv = list(ex.map(voynich, [("B", 0), ("B", 1), ("B", 2), ("A", 0)]))
        G = collections.defaultdict(list)
        for f in fg:
            g, _, _, v = f.result()
            G[g].append(v)
    V = {(x, i): v for x, i, v in fv}
    filas = [{"analisis": f"Voynich, {BARAJ} barajados", "dato": f"{x}, ventana {i + 1}", "valor": v} for (x, i), v in V.items()]
    for nombre, v, tam in (("B, ventanas 2 y 3", (V[("B", 1)] + V[("B", 2)]) / 2, 2),
                           ("B, las tres ventanas", sum(V[("B", i)] for i in range(3)) / 3, 3)):
        for g, xs in G.items():
            rs = random.Random(SEED + tam)
            med = [statistics.mean(rs.sample(xs, tam)) for _ in range(20000)]
            filas.append({"analisis": f"{nombre} frente a {NUEVAS} ventanas nuevas", "dato": g, "valor": v,
                          "media_generador": statistics.mean(xs), "p95": pog.cuantil(med, 0.95),
                          "parte_que_llega": sum(m >= v for m in med) / len(med)})
    filas += rasgos()
    pog.escribir("prueba_orden_generador_adicional.csv", filas)
    for f in filas:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()})


if __name__ == "__main__":
    main()
