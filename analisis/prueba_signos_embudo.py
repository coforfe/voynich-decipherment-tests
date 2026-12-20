"""Prueba 71: LOS SIGNOS «EMBUDO» (q, o, d) DE LA TABLA DE INICIALES.

La prueba 68 vio que los sucesores preferidos de la tabla del margen se concentran en pocos signos: muchas iniciales
llevan, en la línea siguiente, a q, o o d (5 a 7 sucesores distintos para 9 a 11 iniciales). Se pregunta si esos
signos forman una clase con papel propio o si es un efecto de que son las iniciales más frecuentes. Tabla de residuos y
esperado como en la prueba 70 (barajado exacto de las líneas de abajo dentro de la página, sin la diagonal).

  A. CONCENTRACIÓN. Sucesores preferidos distintos y cuántos de ellos son q, o o d, frente a 300 barajados en la página
     (sin enlace: dice qué concentración dan solas las frecuencias, porque los signos frecuentes tienen más casillas con
     esperado ≥ 2).
  B. ¿CLASE BINARIA? Bits del enlace (divergencia entre lo observado y lo esperado, parejas de inicial distinta) con el
     sucesor exacto y con el sucesor reducido a dos clases: {q, o, d} frente al resto. Se compara {q, o, d} con todas
     las particiones en dos clases de los sucesores frecuentes (búsqueda exhaustiva) y se valida la mejor partición de A
     en B y la de B en A. Bits «en exceso» = menos la media de 200 barajados. Añadido después de ver la primera
     ejecución (a posteriori): cada sucesor frecuente solo frente al resto, todos.
  C. ¿ALTERNANCIA? Clase de la línea de arriba → clase de la de abajo (2 × 2): si la regla fuera «alternar embudo y no
     embudo», la tabla 2 × 2 recogería casi todo el enlace.
  D. MAQUETA. En las líneas interiores del párrafo (ni la primera ni la última), diferencia de longitud (palabras) entre
     las que empiezan por q, o o d y las demás, y de la longitud de la línea de arriba; nulo: se reparten las clases al
     azar entre las líneas interiores de la misma página (2000 veces).

Uso:  python3 -I analisis/prueba_signos_embudo.py <carpeta_proyecto>
"""
import collections
import csv
import itertools
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_tabla_escriba2 as pte  # noqa: E402

psc, pis = pte.psc, pte.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261271
EMBUDO = frozenset("qod")
BARAJADOS = 300
BARAJADOS_BITS = 200
PERMUTACIONES = 2000
MIN_FILA = 30
MIN_SUCESOR = 0.02


def items(lenguas):
    return [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas if (m.get("L") or "-") in lenguas]


def cuentas_sin_diagonal(par, E):
    """Observado y esperado (reescalado por fila) de las parejas a → b con a ≠ b."""
    O = collections.Counter((a, b) for _, a, b in par if a != b)
    fo, fe = collections.Counter(), collections.Counter()
    for (a, b), v in O.items():
        fo[a] += v
    for (a, b), v in E.items():
        if a != b:
            fe[a] += v
    Ee = {(a, b): e * fo[a] / fe[a] for (a, b), e in E.items() if a != b and fe[a]}
    return O, Ee


def bits(O, Ee, clase=None):
    """Divergencia (bits por pareja) entre lo observado y lo esperado, con el sucesor exacto o agrupado por clase."""
    if clase is not None:
        O2, E2 = collections.Counter(), collections.Counter()
        for (a, b), v in O.items():
            O2[(a, clase(b))] += v
        for (a, b), v in Ee.items():
            E2[(a, clase(b))] += v
        O, Ee = O2, E2
    n = sum(O.values())
    return sum(v / n * math.log2(v / Ee[k]) for k, v in O.items() if v > 0 and Ee.get(k, 0) > 0)


def barajados(par, rs, veces):
    claves = [p[0] for p in par]
    ids_a, ids_b, valores = [p.ia for p in par], [p.ib for p in par], [p[2] for p in par]
    for _ in range(veces):
        abajo = pis.barajar_abajo(claves, ids_a, ids_b, valores, rs)
        yield [(p[0], p[1], b) for p, b in zip(par, abajo)]


def preferidos(R, Ee, filas_ok):
    return {a: b for a, b in psc.preferido(R, Ee).items() if a in filas_ok}


def parte_a(nombre, par, E, rs):
    fila_n = collections.Counter(a for _, a, _ in par)
    filas_ok = {a for a, c in fila_n.items() if c >= MIN_FILA}
    pref = preferidos(*psc.residuos(par, E), filas_ok)
    distintos, en_embudo = len(set(pref.values())), sum(b in EMBUDO for b in pref.values())
    nd, ne = [], []
    for bar in barajados(par, rs, BARAJADOS):
        pn = preferidos(*psc.residuos(bar, E), filas_ok)
        nd.append(len(set(pn.values())))
        ne.append(sum(b in EMBUDO for b in pn.values()))
    fila = {"grupo": nombre, "iniciales": len(pref), "sucesores_distintos": distintos,
            "distintos_barajado": statistics.mean(nd), "p_distintos": (1 + sum(x <= distintos for x in nd)) / (1 + len(nd)),
            "preferidos_q_o_d": en_embudo, "q_o_d_barajado": statistics.mean(ne),
            "p_q_o_d": (1 + sum(x >= en_embudo for x in ne)) / (1 + len(ne)),
            "preferidos": ", ".join(f"{a}→{b}" for a, b in sorted(pref.items()))}
    print(f"71a {nombre:10} sucesores distintos {distintos}/{len(pref)} (barajado {fila['distintos_barajado']:.1f}, "
          f"p {fila['p_distintos']:.3f})  en q/o/d {en_embudo} (barajado {fila['q_o_d_barajado']:.1f}, p {fila['p_q_o_d']:.3f})  "
          f"{fila['preferidos']}", flush=True)
    return fila


def frecuentes(par):
    c = collections.Counter(b for _, _, b in par)
    n = sum(c.values())
    return sorted(b for b, v in c.items() if v / n >= MIN_SUCESOR)


def mejor_particion(O, Ee, signos):
    """Partición en dos clases de los sucesores frecuentes (los raros van con el resto) con más bits."""
    mejor = (-1.0, None)
    base = signos[0]          # para no contar dos veces cada partición
    for k in range(1, len(signos)):
        for S in itertools.combinations(signos, k):
            if base not in S:
                continue
            S = frozenset(S)
            v = bits(O, Ee, lambda b, S=S: b in S)
            if v > mejor[0]:
                mejor = (v, S)
    return mejor


def exceso(par, E, rs, clase=None):
    O, Ee = cuentas_sin_diagonal(par, E)
    real = bits(O, Ee, clase)
    nul = [bits(*cuentas_sin_diagonal(bar, E), clase) for bar in barajados(par, rs, BARAJADOS_BITS)]
    return real, real - statistics.mean(nul), (real - statistics.mean(nul)) / statistics.stdev(nul)


def texto_clase(S, signos):
    S = sorted(S)
    resto = sorted(set(signos) - set(S))
    return "{" + ", ".join(S) + "} frente a {" + ", ".join(resto) + ", raros}"


def parte_b_c(datos, rs):
    filas, mejores = [], {}
    for nombre, (par, E) in datos.items():
        O, Ee = cuentas_sin_diagonal(par, E)
        signos = frecuentes(par)
        v, S = mejor_particion(O, Ee, signos)
        S = S if len(S) <= len(signos) / 2 else frozenset(signos) - S
        mejores[nombre] = (S, signos)
        # rango de {q, o, d} entre las particiones de 3 sucesores frecuentes frente al resto
        trios = sorted((bits(O, Ee, lambda b, T=frozenset(T): b in T), "".join(T)) for T in itertools.combinations(signos, 3))[::-1]
        rango = 1 + [t for _, t in trios].index("".join(sorted(EMBUDO))) if EMBUDO <= set(signos) else ""
        print(f"71b {nombre:10} sucesores frecuentes {''.join(signos)}; mejor partición {texto_clase(S, signos)} "
              f"({v:.4f} bits brutos); q/o/d en el puesto {rango} de {len(trios)} tríos (mejor trío {trios[0][1]})", flush=True)
        mejores[nombre] += (rango, len(trios), trios[0][1])
    otro = {"Currier A": "Currier B", "Currier B": "Currier A"}
    for nombre, (par, E) in datos.items():
        S_mejor, signos, rango, ntrios, trio = mejores[nombre]
        S_otro = mejores[otro[nombre]][0]
        _, ex_full, z_full = exceso(par, E, rs)
        casos = [("sucesor exacto", None, ""),
                 ("dos clases: {q, o, d} frente al resto", lambda b: b in EMBUDO, f"puesto {rango} de {ntrios} tríos"),
                 (f"dos clases: la mejor de {nombre} (elegida aquí)", lambda b, S=S_mejor: b in S, texto_clase(S_mejor, signos)),
                 (f"dos clases: la mejor de {otro[nombre]} (validación)", lambda b, S=S_otro: b in S, texto_clase(S_otro, signos))]
        casos += [(f"dos clases: {x} frente al resto (a posteriori)", lambda b, x=x: b == x, "un signo") for x in signos]
        for etiqueta, clase, nota in casos:
            real, ex, z = (None, ex_full, z_full) if clase is None else exceso(par, E, rs, clase)
            filas.append({"grupo": nombre, "parte": "B", "medida": etiqueta, "bits_exceso": ex, "z": z,
                          "parte_del_enlace_pct": 100 * ex / ex_full, "nota": nota})
            print(f"71b {nombre:10} {etiqueta:52} exceso {ex:.4f} bits (z {z:5.1f})  {100 * ex / ex_full:5.1f} % del enlace  {nota}",
                  flush=True)
        # C: clase de arriba → clase de abajo
        O, Ee = cuentas_sin_diagonal(par, E)
        O2, E2 = collections.Counter(), collections.Counter()
        for (a, b), v in O.items():
            O2[(a in EMBUDO, b in EMBUDO)] += v
        for (a, b), v in Ee.items():
            E2[(a in EMBUDO, b in EMBUDO)] += v
        n = sum(O2.values())
        real = sum(v / n * math.log2(v / E2[k]) for k, v in O2.items() if v)
        nul = []
        for bar in barajados(par, rs, BARAJADOS_BITS):
            Ob, Eb = cuentas_sin_diagonal(bar, E)
            O3, E3 = collections.Counter(), collections.Counter()
            for (a, b), v in Ob.items():
                O3[(a in EMBUDO, b in EMBUDO)] += v
            for (a, b), v in Eb.items():
                E3[(a in EMBUDO, b in EMBUDO)] += v
            m = sum(O3.values())
            nul.append(sum(v / m * math.log2(v / E3[k]) for k, v in O3.items() if v))
        ex = real - statistics.mean(nul)
        razones = {k: O2[k] / E2[k] for k in E2}
        nota = (f"q/o/d → q/o/d {razones[(True, True)]:.2f}; q/o/d → otro {razones[(True, False)]:.2f}; "
                f"otro → q/o/d {razones[(False, True)]:.2f}; otro → otro {razones[(False, False)]:.2f} (observado/esperado)")
        filas.append({"grupo": nombre, "parte": "C", "medida": "alternancia: clase de arriba → clase de abajo (2 × 2)",
                      "bits_exceso": ex, "z": ex / statistics.stdev(nul), "parte_del_enlace_pct": 100 * ex / ex_full, "nota": nota})
        print(f"71c {nombre:10} 2×2 exceso {ex:.4f} bits (z {ex / statistics.stdev(nul):.1f}), {100 * ex / ex_full:.1f} % del enlace; {nota}",
              flush=True)
    return filas


def parte_d(nombre, its, rs):
    """Longitud (palabras) de las líneas interiores que empiezan por q, o o d frente a las demás, y de su línea de arriba."""
    por_pag = collections.defaultdict(list)
    for i, ((pg, ini, fin), L) in enumerate(its):
        if ini or fin or not L or i == 0 or its[i - 1][0][0] != pg or its[i - 1][0][2] or not its[i - 1][1]:
            continue
        por_pag[pg].append((L[0][0] in EMBUDO, len(L), len(its[i - 1][1])))
    filas = []
    for etiqueta, idx in (("longitud de la línea (palabras)", 1), ("longitud de la línea de arriba (palabras)", 2)):
        def dif(asignar):
            e = [x[idx] for pg, xs in por_pag.items() for x, c in zip(xs, asignar[pg]) if c]
            o = [x[idx] for pg, xs in por_pag.items() for x, c in zip(xs, asignar[pg]) if not c]
            return statistics.mean(e) - statistics.mean(o), len(e), len(o)
        real_asig = {pg: [x[0] for x in xs] for pg, xs in por_pag.items()}
        real, ne, no = dif(real_asig)
        nul = [dif({pg: rs.sample(v, len(v)) for pg, v in real_asig.items()})[0] for _ in range(PERMUTACIONES)]
        mu, sd = statistics.mean(nul), statistics.stdev(nul)
        filas.append({"grupo": nombre, "parte": "D", "medida": etiqueta, "bits_exceso": "", "z": (real - mu) / sd,
                      "parte_del_enlace_pct": "",
                      "nota": f"q/o/d − resto {real:+.2f} palabras (barajado {mu:+.2f}); {ne} líneas q/o/d, {no} otras",
                      "diferencia": real})
        print(f"71d {nombre:10} {etiqueta:42} dif {real:+.2f} (barajado {mu:+.2f}±{sd:.2f}, z {(real - mu) / sd:+.1f})  "
              f"{ne} q/o/d, {no} otras", flush=True)
    return filas


def main():
    rs = random.Random(SEED)
    datos, filas_a, filas = {}, [], []
    for nombre, lenguas in (("Currier A", "A"), ("Currier B", "B")):
        its = items(lenguas)
        par = pis.parejas(its)
        E = pte.esperado_exacto(par)
        datos[nombre] = (par, E)
        filas_a.append(parte_a(nombre, par, E, rs))
        filas += parte_d(nombre, its, rs)
    filas = parte_b_c(datos, rs) + filas
    for f in filas:
        f.setdefault("diferencia", "")
    for nom, d in (("prueba_signos_embudo_concentracion.csv", filas_a), ("prueba_signos_embudo.csv", filas)):
        with (RES / nom).open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(d[0]))
            wr.writeheader()
            wr.writerows(d)


if __name__ == "__main__":
    main()
    print("FIN")
