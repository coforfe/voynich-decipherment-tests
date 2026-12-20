"""Prueba 61: ¿DE DÓNDE SALE LA TABLA DE INICIALES?

Las pruebas 47-59 muestran que la inicial de una línea prefiere ciertos sucesores en la línea siguiente (o → q, d → q,
s → q, q → c, y → o...), y que esa tabla es común a todos los escribas. ¿Es una tabla propia del margen, o la misma
gramática que ya rige dentro de las líneas? Se compara la tabla de iniciales de líneas seguidas con cuatro tablas
de la misma página:
  a. inicial de una palabra → inicial de la palabra siguiente, en la misma línea;
  b. inicial de la 1.ª palabra → inicial de la 2.ª palabra de la misma línea;
  c. última letra de una palabra → primera de la siguiente (contacto), en la misma línea;
  d. letra → letra siguiente dentro de una palabra.
Todas como residuos estandarizados sin la diagonal (prueba 51: esperado por barajado dentro de la página, reescalado por
fila), y correlación en las casillas con esperado ≥ 2 en las dos tablas. Nulo: la misma correlación con las parejas de
líneas barajadas dentro de la página (200 veces). Techo: correlación entre dos mitades de las páginas de la propia
tabla de líneas (50 particiones). Para Currier A y B por separado, y además «la tabla de líneas de A frente a la de B».

Si la tabla de las líneas fuera la de las palabras seguidas (a, b), el margen izquierdo se leería en vertical como una
línea más del texto; si fuera la de las letras (d), la columna de iniciales se escribiría como una «palabra».

Uso:  python3 -I analisis/prueba_origen_tabla.py <carpeta_proyecto>
"""
import collections
import csv
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_sustitutos_comunes as psc  # noqa: E402

pis = psc.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261261
VECES = 200


def items_grupo(lg):
    return [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas if m.get("L") == lg]


def tablas_internas(its):
    t = {"a": [], "b": [], "c": [], "d": []}
    for (folio, _, _), L in its:
        for j in range(len(L) - 1):
            t["a"].append((folio, L[j][0], L[j + 1][0]))
            t["c"].append((folio, L[j][-1], L[j + 1][0]))
        if len(L) >= 2:
            t["b"].append((folio, L[0][0], L[1][0]))
        for w in L:
            t["d"] += [(folio, x, y) for x, y in zip(w, w[1:])]
    return t


NOMBRES = {"a": "inicial de palabra → inicial de la siguiente (misma línea)",
           "b": "inicial de la 1.ª palabra → inicial de la 2.ª (misma línea)",
           "c": "última letra de palabra → primera de la siguiente (misma línea)",
           "d": "letra → letra siguiente dentro de la palabra"}


def main():
    rs = random.Random(SEED)
    filas, pref = [], []
    lineas = {}
    for lg in "AB":
        its = items_grupo(lg)
        par = pis.parejas(its)
        E = psc.esperado(par, rs)
        R = psc.residuos(par, E)
        lineas[lg] = (par, E, R)
        nulos = [psc.residuos(psc.barajar(par, rs), E) for _ in range(VECES)]
        # techo: mitades de páginas
        pags = sorted({p[0] for p in par})
        techo = []
        for _ in range(50):
            mitad = set(rs.sample(pags, len(pags) // 2))
            p1 = [x for x in par if x[0] in mitad]
            p2 = [x for x in par if x[0] not in mitad]
            techo.append(psc.corr(*psc.residuos(p1, psc.esperado(p1, rs, 50)), *psc.residuos(p2, psc.esperado(p2, rs, 50)), minimo=1.0)[0])
        techo = statistics.mean(x for x in techo if not math.isnan(x))
        P_l = psc.preferido(*R)
        for k, tab in tablas_internas(its).items():
            Et = psc.esperado(tab, rs, 20)
            Rt = psc.residuos(tab, Et)
            r, n = psc.corr(*R, *Rt)
            nul = [x for x in (psc.corr(*nr, *Rt)[0] for nr in nulos) if not math.isnan(x)]
            mu, sd = statistics.mean(nul), statistics.stdev(nul)
            P_t = psc.preferido(*Rt)
            iguales, comp = psc.coincidencias(P_l, P_t)
            filas.append({"grupo": f"Currier {lg}", "comparacion": NOMBRES[k], "clave": k, "parejas_tabla": len(tab),
                          "parejas_lineas": len(par), "casillas": n, "r": r, "r_nulo_media": mu, "r_nulo_sd": sd,
                          "z": (r - mu) / sd if sd else float("nan"), "techo_mitades": techo,
                          "mismo_sucesor_preferido": iguales, "iniciales_comparadas": comp})
            pref.append({"grupo": f"Currier {lg}", "tabla": NOMBRES[k],
                         "preferidos": ", ".join(f"{a}→{b}" for a, b in sorted(P_t.items()) if a in P_l)})
            f = filas[-1]
            print(f"61 Currier {lg} {k}: r {r:+.2f} (nulo {mu:+.2f}±{sd:.2f}, z {f['z']:.1f}) casillas {n}  techo {techo:.2f}  "
                  f"mismo sucesor {iguales}/{comp}", flush=True)
        pref.append({"grupo": f"Currier {lg}", "tabla": "iniciales de líneas seguidas", "preferidos": ", ".join(f"{a}→{b}" for a, b in sorted(P_l.items()))})
    # A frente a B (referencia: lo que comparten dos tablas de líneas)
    (pA, EA, RA), (pB, EB, RB) = lineas["A"], lineas["B"]
    r, n = psc.corr(*RA, *RB)
    nul = [x for x in (psc.corr(*psc.residuos(psc.barajar(pA, rs), EA), *RB)[0] for _ in range(VECES)) if not math.isnan(x)]
    mu, sd = statistics.mean(nul), statistics.stdev(nul)
    filas.append({"grupo": "A frente a B", "comparacion": "iniciales de líneas seguidas: A frente a B", "clave": "AB",
                  "parejas_tabla": len(pB), "parejas_lineas": len(pA), "casillas": n, "r": r, "r_nulo_media": mu, "r_nulo_sd": sd,
                  "z": (r - mu) / sd, "techo_mitades": "", "mismo_sucesor_preferido": psc.coincidencias(psc.preferido(*RA), psc.preferido(*RB))[0],
                  "iniciales_comparadas": psc.coincidencias(psc.preferido(*RA), psc.preferido(*RB))[1]})
    print(f"61 A frente a B: r {r:+.2f} z {(r - mu) / sd:.1f} casillas {n}", flush=True)
    for nom, datos in (("prueba_origen_tabla.csv", filas), ("prueba_origen_tabla_preferidos.csv", pref)):
        with (RES / nom).open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(datos[0]))
            wr.writeheader()
            wr.writerows(datos)
    for p in pref:
        print(p["grupo"], "|", p["tabla"][:40], "|", p["preferidos"])


if __name__ == "__main__":
    main()
    print("FIN")
