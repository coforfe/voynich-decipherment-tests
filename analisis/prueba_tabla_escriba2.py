"""Prueba 70: ¿ES DISTINTA LA TABLA DE INICIALES DEL ESCRIBA 2 EN EL HERBARIO B, O SOLO TIENE POCAS PAREJAS?

En las pruebas 60 y 67 la regla combinada (con la tabla del escriba 1) se parece a los escribas 2 y 3, pero falla por poco
la predicción P4 en el herbario B del escriba 2 (z 1,3 a 1,8). Ese grupo es el más pequeño (unas 210 parejas de líneas
seguidas) y su techo de fiabilidad, el más bajo (r 0,19 entre dos mitades en la prueba 51). Dos explicaciones:
  1. su tabla es de verdad distinta (otra regla, u otra persona);
  2. es la misma tabla y solo falta muestra.
Tabla de residuos como en las pruebas 51, 61 y 68 (parejas de inicial distinta, esperado reescalado por fila sin la
diagonal, casillas con esperado ≥ 2 en las dos tablas). El esperado es el valor exacto del barajado de las líneas de
abajo dentro de la página, sin dar a una pareja su propia línea de arriba (corrección de la prueba 59).

  A. REPARTOS DE PÁGINAS. Para cada dos grupos de la prueba 51, se juntan sus páginas y se reparten al azar en dos
     grupos con el mismo número de páginas que los reales (1000 veces). Si los dos grupos comparten tabla, la
     correlación real entre sus tablas debe ser como la de los repartos al azar (que tienen el mismo ruido); si sus
     tablas son distintas, la real sale más baja. p = parte de repartos con r ≤ la real. Lo mismo con el número de
     iniciales cuyo sucesor preferido coincide.
     Añadido después de ver la primera ejecución (a posteriori; las cuatro comparaciones con las estrellas salían
     bajas): cada grupo frente a los otros cuatro juntos, con el mismo reparto de páginas.
  B. POTENCIA AL TAMAÑO DEL HERBARIO B. Se sacan 300 submuestras de páginas de otros grupos (escriba 2 en la
     balneológica, escriba 3 en las estrellas, escriba 1 en el herbario A) con tantas parejas como el herbario B, y se
     mide su correlación con la tabla del escriba 1 (herbario A + farmacia A, sin las páginas de la submuestra), con z
     frente a 60 barajados de la submuestra en la página. Si el herbario B cae dentro de esas distribuciones, su
     resultado es el esperable con tan pocas parejas.

Uso:  python3 -I analisis/prueba_tabla_escriba2.py <carpeta_proyecto>
"""
import collections
import csv
import itertools
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_sustitutos_comunes as psc  # noqa: E402

pis = psc.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261270
REPARTOS = 1000
MITADES = 100
SUBMUESTRAS = 300
BARAJADOS = 60
HERBARIO_B = ("2", "H", "B")


def esperado_exacto(par):
    """Esperado de cada pareja a → b al barajar las líneas de abajo dentro de la página, quitando del reparto de cada
    pareja su propia línea de arriba cuando también es línea de abajo (como el barajado corregido de la prueba 59)."""
    por_pag = collections.defaultdict(list)
    for p in par:
        por_pag[p[0]].append(p)
    E = collections.Counter()
    for ps in por_pag.values():
        abajo = collections.Counter(p[2] for p in ps)
        valor_b = {p.ib: p[2] for p in ps}
        n = len(ps)
        for p in ps:
            quita = valor_b.get(p.ia)
            m = n - (quita is not None)
            if m <= 0:
                continue
            for b, k in abajo.items():
                k2 = k - (b == quita)
                if k2 > 0:
                    E[(p[1], b)] += k2 / m
    return E


def tabla(par):
    return psc.residuos(par, esperado_exacto(par))


def por_paginas(par):
    out = collections.defaultdict(list)
    for p in par:
        out[p[0]].append(p)
    return out


def coincide(T1, T2):
    return psc.coincidencias(psc.preferido(*T1), psc.preferido(*T2))


def techo(par, rs):
    pags = por_paginas(par)
    claves = sorted(pags)
    rr = []
    for _ in range(MITADES):
        mitad = set(rs.sample(claves, len(claves) // 2))
        p1 = [p for k in claves if k in mitad for p in pags[k]]
        p2 = [p for k in claves if k not in mitad for p in pags[k]]
        r = psc.corr(*tabla(p1), *tabla(p2), minimo=1.0)[0]
        if r == r:
            rr.append(r)
    return statistics.mean(rr)


def parte_a(V, rs):
    par = {g: pis.parejas(V[g]) for g in psc.GRUPOS}
    T = {g: tabla(par[g]) for g in psc.GRUPOS}
    techos = {g: techo(par[g], rs) for g in psc.GRUPOS}
    for g in psc.GRUPOS:
        print(f"70a techo {psc.nombre(g):36} parejas {len(par[g]):5}  mitades r {techos[g]:+.2f}", flush=True)
    filas = []
    for g1, g2 in itertools.combinations(psc.GRUPOS, 2):
        r, n = psc.corr(*T[g1], *T[g2])
        c, k = coincide(T[g1], T[g2])
        P1, P2 = por_paginas(par[g1]), por_paginas(par[g2])
        todas = {**{("1", k_): v for k_, v in P1.items()}, **{("2", k_): v for k_, v in P2.items()}}
        claves = sorted(todas)
        nul_r, nul_c = [], []
        for _ in range(REPARTOS):
            orden = rs.sample(claves, len(claves))
            x = [p for k_ in orden[:len(P1)] for p in todas[k_]]
            y = [p for k_ in orden[len(P1):] for p in todas[k_]]
            Tx, Ty = tabla(x), tabla(y)
            v = psc.corr(*Tx, *Ty)[0]
            if v == v:
                nul_r.append(v)
                nul_c.append(coincide(Tx, Ty)[0])
        mu, sd = statistics.mean(nul_r), statistics.stdev(nul_r)
        fila = {"grupo_1": psc.nombre(g1), "grupo_2": psc.nombre(g2), "parejas_1": len(par[g1]), "parejas_2": len(par[g2]),
                "paginas_1": len(P1), "paginas_2": len(P2), "techo_1": techos[g1], "techo_2": techos[g2],
                "casillas": n, "r": r, "r_repartos_media": mu, "r_repartos_sd": sd, "z": (r - mu) / sd,
                "p_bajo": (1 + sum(v <= r for v in nul_r)) / (1 + len(nul_r)),
                "sucesor_igual": c, "iniciales_comparadas": k, "sucesor_igual_repartos": statistics.mean(nul_c),
                "p_bajo_sucesor": (1 + sum(v <= c for v in nul_c)) / (1 + len(nul_c)),
                "con_herbario_B": HERBARIO_B in (g1, g2)}
        filas.append(fila)
        print(f"70a {fila['grupo_1']:34} ~ {fila['grupo_2']:34} r {r:+.2f} (repartos {mu:+.2f}±{sd:.2f}, z {fila['z']:+.1f}, "
              f"p {fila['p_bajo']:.3f})  sucesor igual {c}/{k} (repartos {fila['sucesor_igual_repartos']:.1f}, "
              f"p {fila['p_bajo_sucesor']:.3f})", flush=True)
    # a posteriori: cada grupo frente a los otros cuatro juntos
    for g in psc.GRUPOS:
        resto = [p for h in psc.GRUPOS if h != g for p in par[h]]
        Tr = tabla(resto)
        r, n = psc.corr(*T[g], *Tr)
        c, k = coincide(T[g], Tr)
        P1, P2 = por_paginas(par[g]), por_paginas(resto)
        todas = {**{("1", k_): v for k_, v in P1.items()}, **{("2", k_): v for k_, v in P2.items()}}
        claves = sorted(todas)
        nul_r, nul_c = [], []
        for _ in range(REPARTOS):
            orden = rs.sample(claves, len(claves))
            Tx = tabla([p for k_ in orden[:len(P1)] for p in todas[k_]])
            Ty = tabla([p for k_ in orden[len(P1):] for p in todas[k_]])
            v = psc.corr(*Tx, *Ty)[0]
            if v == v:
                nul_r.append(v)
                nul_c.append(coincide(Tx, Ty)[0])
        mu, sd = statistics.mean(nul_r), statistics.stdev(nul_r)
        fila = {"grupo_1": psc.nombre(g), "grupo_2": "los otros cuatro grupos (a posteriori)", "parejas_1": len(par[g]),
                "parejas_2": len(resto), "paginas_1": len(P1), "paginas_2": len(P2), "techo_1": techos[g], "techo_2": "",
                "casillas": n, "r": r, "r_repartos_media": mu, "r_repartos_sd": sd, "z": (r - mu) / sd,
                "p_bajo": (1 + sum(v <= r for v in nul_r)) / (1 + len(nul_r)),
                "sucesor_igual": c, "iniciales_comparadas": k, "sucesor_igual_repartos": statistics.mean(nul_c),
                "p_bajo_sucesor": (1 + sum(v <= c for v in nul_c)) / (1 + len(nul_c)), "con_herbario_B": g == HERBARIO_B}
        filas.append(fila)
        print(f"70a {fila['grupo_1']:34} ~ resto r {r:+.2f} (repartos {mu:+.2f}±{sd:.2f}, z {fila['z']:+.1f}, "
              f"p {fila['p_bajo']:.3f})  sucesor igual {c}/{k} (repartos {fila['sucesor_igual_repartos']:.1f})", flush=True)
    return filas, par


def r_y_z(sub, ref, rs):
    """Correlación de la tabla de la submuestra con la de referencia y z frente a barajados de la submuestra."""
    E = esperado_exacto(sub)
    R, Ee = psc.residuos(sub, E)
    r = psc.corr(R, Ee, *ref)[0]
    claves = [p[0] for p in sub]
    ids_a, ids_b, valores = [p.ia for p in sub], [p.ib for p in sub], [p[2] for p in sub]
    nul = []
    for _ in range(BARAJADOS):
        abajo = pis.barajar_abajo(claves, ids_a, ids_b, valores, rs)
        v = psc.corr(*psc.residuos([(p[0], p[1], b) for p, b in zip(sub, abajo)], E), *ref)[0]
        if v == v:
            nul.append(v)
    return r, (r - statistics.mean(nul)) / statistics.stdev(nul)


def parte_b(par, rs):
    obj = len(par[HERBARIO_B])
    ref_total = par[psc.GRUPOS[0]] + par[psc.GRUPOS[1]]
    ref = tabla(ref_total)
    r_hb, z_hb = r_y_z(par[HERBARIO_B], ref, rs)
    print(f"70b herbario B: {obj} parejas  r con el escriba 1 {r_hb:+.2f}  z {z_hb:+.1f}", flush=True)
    filas = [{"origen": psc.nombre(HERBARIO_B) + " (real)", "submuestras": 1, "parejas_media": obj, "r_mediana": r_hb,
              "r_p10": "", "r_p90": "", "z_mediana": z_hb, "pct_z_mayor_2": 100.0 * (z_hb > 2), "percentil_r_herbario_B": "",
              "percentil_z_herbario_B": ""}]
    for g in (("2", "B", "B"), ("3", "S", "B"), ("1", "H", "A")):
        pags = por_paginas(par[g])
        claves = sorted(pags)
        rs_, zs, ns = [], [], []
        for _ in range(SUBMUESTRAS):
            orden, sub, usadas = rs.sample(claves, len(claves)), [], set()
            for k in orden:
                if len(sub) >= obj:
                    break
                sub += pags[k]
                usadas.add(k)
            if g == psc.GRUPOS[0]:     # sin solapar con la referencia
                ref_g = tabla([p for p in ref_total if p[0] not in usadas])
            else:
                ref_g = ref
            r, z = r_y_z(sub, ref_g, rs)
            if r == r and z == z:
                rs_.append(r)
                zs.append(z)
                ns.append(len(sub))
        q = statistics.quantiles(rs_, n=10)
        fila = {"origen": psc.nombre(g), "submuestras": len(rs_), "parejas_media": statistics.mean(ns),
                "r_mediana": statistics.median(rs_), "r_p10": q[0], "r_p90": q[-1], "z_mediana": statistics.median(zs),
                "pct_z_mayor_2": 100 * sum(z > 2 for z in zs) / len(zs),
                "percentil_r_herbario_B": 100 * sum(x <= r_hb for x in rs_) / len(rs_),
                "percentil_z_herbario_B": 100 * sum(x <= z_hb for x in zs) / len(zs)}
        filas.append(fila)
        print(f"70b {fila['origen']:36} r mediana {fila['r_mediana']:+.2f} [{fila['r_p10']:+.2f}, {fila['r_p90']:+.2f}]  "
              f"z mediana {fila['z_mediana']:+.1f}  z>2 en {fila['pct_z_mayor_2']:.0f} %  herbario B en el percentil "
              f"{fila['percentil_r_herbario_B']:.0f} (r) / {fila['percentil_z_herbario_B']:.0f} (z)", flush=True)
    return filas


def main():
    rs = random.Random(SEED)
    V = psc.items_voynich()
    filas_a, par = parte_a(V, rs)
    filas_b = parte_b(par, rs)
    for nom, datos in (("prueba_tabla_escriba2_repartos.csv", filas_a), ("prueba_tabla_escriba2_potencia.csv", filas_b)):
        with (RES / nom).open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(datos[0]))
            wr.writeheader()
            wr.writerows(datos)


if __name__ == "__main__":
    main()
    print("FIN")
