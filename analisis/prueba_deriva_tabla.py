"""Prueba 76: ¿CAMBIA LA TABLA DE INICIALES A LO LARGO DEL LIBRO?

Si la regla del margen fuera un hábito que se va formando, la tabla de parejas cambiaría poco a poco: páginas cercanas
en el libro se parecerían más que páginas lejanas. Si fuera una regla fija, la distancia no importaría.

Para cada grupo de la prueba 51 con páginas suficientes (escriba 1 en el herbario A, escriba 2 en la balneológica,
escriba 3 en las estrellas), las páginas en el orden del libro se cortan en bloques seguidos con parecido número de
parejas (6, 4 y 4). Tabla de residuos de cada bloque (parejas de inicial distinta, esperado exacto del barajado en la
página, como en la prueba 70) y correlación r entre las tablas de cada dos bloques (casillas con esperado ≥ 1).

  pendiente = cambio de r por cada bloque de distancia (mínimos cuadrados sobre todas las parejas de bloques);
  nulo: las mismas páginas en orden al azar antes de cortar los bloques (1000 veces); p = parte con pendiente ≤ la real
  (una deriva da pendiente negativa). También la diferencia entre bloques vecinos y los más alejados.
  Además, para ver si la medida ve una deriva cuando la hay, la misma cuenta con la frecuencia de las iniciales (sin la
  tabla), que en la prueba 58 sí cambia a lo largo del libro.

Uso:  python3 -I analisis/prueba_deriva_tabla.py <carpeta_proyecto>
"""
import collections
import csv
import itertools
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_tabla_escriba2 as pte  # noqa: E402

psc, pis = pte.psc, pte.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261276
PERMUTACIONES = 1000
BLOQUES = {("1", "H", "A"): 6, ("2", "B", "B"): 4, ("3", "S", "B"): 4}


def bloques(par, orden_paginas, k):
    """Corta las páginas (en el orden dado) en k bloques seguidos con parecido número de parejas."""
    por_pag = collections.defaultdict(list)
    for p in par:
        por_pag[p[0]].append(p)
    total = len(par)
    out, actual, n = [], [], 0
    for pg in orden_paginas:
        actual.extend(por_pag.get(pg, []))
        n += len(por_pag.get(pg, []))
        if n >= total * (len(out) + 1) / k and len(out) < k - 1:
            out.append(actual)
            actual = []
    out.append(actual)
    return out


def r_tablas(T1, T2):
    return psc.corr(*T1, *T2, minimo=1.0)[0]


def r_frecuencias(b1, b2):
    c1, c2 = collections.Counter(p[2] for p in b1), collections.Counter(p[2] for p in b2)
    signos = sorted(set(c1) | set(c2))
    n1, n2 = sum(c1.values()), sum(c2.values())
    return statistics.correlation([c1[s] / n1 for s in signos], [c2[s] / n2 for s in signos])


def pendiente(bls, medida):
    xs, ys = [], []
    for i, j in itertools.combinations(range(len(bls)), 2):
        r = medida(bls[i], bls[j])
        if r == r:
            xs.append(j - i)
            ys.append(r)
    mx, my = statistics.mean(xs), statistics.mean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    vecinos = statistics.mean(y for x, y in zip(xs, ys) if x == 1)
    lejos = statistics.mean(y for x, y in zip(xs, ys) if x == max(xs))
    return b, vecinos, lejos


def main():
    rs = random.Random(SEED)
    V = psc.items_voynich()
    filas = []
    for g, k in BLOQUES.items():
        its = V[g]
        par = pis.parejas(its)
        orden = list(dict.fromkeys(it[0][0] for it in its))      # orden del libro (orden de la transliteración)
        for etiqueta, medida in (("tabla de parejas (residuos)", lambda a, b: r_tablas(pte.tabla(a), pte.tabla(b))),
                                 ("frecuencia de las iniciales (control)", r_frecuencias)):
            real_b, vec, lej = pendiente(bloques(par, orden, k), medida)
            nul, nul_dif = [], []
            for _ in range(PERMUTACIONES):
                o = rs.sample(orden, len(orden))
                b, v, l_ = pendiente(bloques(par, o, k), medida)
                nul.append(b)
                nul_dif.append(v - l_)
            mu, sd = statistics.mean(nul), statistics.stdev(nul)
            p = (1 + sum(x <= real_b for x in nul)) / (1 + PERMUTACIONES)
            fila = {"grupo": psc.nombre(g), "medida": etiqueta, "parejas": len(par), "paginas": len(orden), "bloques": k,
                    "r_vecinos": vec, "r_mas_lejos": lej, "pendiente": real_b, "pendiente_azar": mu,
                    "z": (real_b - mu) / sd, "p_deriva": p,
                    "vecinos_menos_lejos": vec - lej, "vecinos_menos_lejos_azar": statistics.mean(nul_dif)}
            filas.append(fila)
            print(f"76 {psc.nombre(g):38} {etiqueta:38} r vecinos {vec:+.2f}, más lejos {lej:+.2f}; pendiente "
                  f"{real_b:+.3f} (azar {mu:+.3f}, z {fila['z']:+.1f}, p {p:.3f})", flush=True)
    with (RES / "prueba_deriva_tabla.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
