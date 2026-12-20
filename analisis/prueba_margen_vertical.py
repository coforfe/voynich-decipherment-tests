"""Pruebas 56-58: ¿HAY ESTRUCTURA VERTICAL EN LA PÁGINA?

56. REJILLA. Si el texto se escribiera en una tabla (para leerse también en vertical), la palabra k de una línea
    dependería de la palabra k de la línea siguiente, no solo la primera. Para k = 1..6 desde la izquierda y las tres
    últimas desde la derecha: información mutua entre la primera letra de las dos palabras alineadas (menos la del
    barajado de líneas dentro de la página) y % de veces que la palabra de abajo es la misma que la de arriba, frente a
    su esperado. Control de alineación: palabra k arriba con palabra k+1 abajo. Control: las lenguas en líneas.
57. COLUMNAS QUE SE REPITEN. La secuencia de iniciales del margen izquierdo de cada párrafo, ¿tiene más estructura que la
    que dan las parejas? Medidas: información mutua condicional I(x[t-1]; x[t+1] | x[t]) y número de tríos y cuartetos de
    iniciales que se repiten en páginas distintas. Nulos: (a) barajar las líneas dentro de la página (sin enlace) y
    (b) una cadena de Markov de orden 1 con las transiciones del propio grupo (conserva las parejas y nada más).
58. ¿UN CONTADOR OCULTO? Información mutua entre la inicial y el lugar de la línea en el párrafo, en la página, la paridad
    del número de línea, la posición del folio en el libro (deciles dentro de su grupo) y el cuadernillo ($Q). Sin las
    primeras líneas de párrafo (que suelen empezar con un signo de patas). Nulo: barajar las iniciales dentro de la
    página para lo que cambia dentro de la página, y dentro del grupo escriba-sección para lo que cambia entre páginas.
    Para lo que cambia dentro de la página hay un segundo nulo: la cadena de Markov de orden 1 del propio grupo, que
    parte de la inicial real de cada tramo de líneas (si el «contador» fuera solo el eco de las parejas, sobre ese nulo
    quedaría ≈ 0). Control de la deriva entre páginas: lo mismo en las lenguas, por deciles del texto.

Uso:  python3 -I analisis/prueba_margen_vertical.py <carpeta_proyecto>
"""
import collections
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_iniciales_robustez as pir  # noqa: E402

pe, h3, pcl = pir.pe, pir.h3, pir.pcl
SEED = 20261256
VECES = 200


# ------------------------------------------------------------------------------------------------------- 56 rejilla
def palabra(k):
    """k ≥ 1: k-ésima desde la izquierda; k ≤ -1: desde la derecha."""
    return lambda m, L: L[k - 1] if k > 0 else L[k]


def letra(k):
    return lambda m, L: (L[k - 1] if k > 0 else L[k])[0]


def prueba_56(rs, fuentes):
    filas = []
    posiciones = [(k, k) for k in range(1, 7)] + [(-1, -1), (-2, -2), (-3, -3)] + [(k, k + 1) for k in (1, 2, 3)]
    for fuente, lin in fuentes.items():
        par = pir.parejas_lineas(lin)
        for ka, kb in posiciones:
            n = max(abs(ka), abs(kb))
            pp = [p for p in par if len(p[1]) >= n + 1 and len(p[3]) >= n + 1]   # sin tocar el otro extremo de la línea
            if len(pp) < 100:
                continue
            m = pir.enlace(pp, letra(ka), letra(kb), rs, veces=100 if fuente.startswith("Voynich") else 40)
            w = pir.enlace(pp, palabra(ka), palabra(kb), rs, veces=100 if fuente.startswith("Voynich") else 40)
            filas.append({"fuente": fuente, "tipo": "Voynich" if fuente.startswith("Voynich") else "Lengua real",
                          "arriba": ka, "abajo": kb, "alineadas": ka == kb, "parejas": len(pp), "letra_bits": m["bits"],
                          "letra_z": m["z"], "misma_palabra_pct": w["misma_pct"], "misma_palabra_esperada_pct": w["misma_esperada_pct"]})
        if fuente.startswith("Voynich"):
            for f in filas[-len(posiciones):]:
                if f["fuente"] == fuente:
                    print(f"56 {fuente:10} {f['arriba']:+d}→{f['abajo']:+d} letra {f['letra_bits']:+.3f} ({f['letra_z']:.1f}) "
                          f"misma palabra {f['misma_palabra_pct']:.1f} % (esp {f['misma_palabra_esperada_pct']:.1f})", flush=True)
    pir.guardar("prueba_rejilla.csv", filas)


# -------------------------------------------------------------------------------------------- 57 columnas repetidas
def tiradas(lin):
    """Secuencias de iniciales de líneas seguidas del mismo párrafo y la misma página, con su folio."""
    out, cur, folio = [], [], None
    for i, (m, L) in enumerate(lin):
        nuevo = (m["folio"] != folio) or m["ini"] or (i > 0 and lin[i - 1][0]["fin"])
        if nuevo and cur:
            out.append((folio, cur))
            cur = []
        folio = m["folio"]
        cur.append(L[0][0])
    if cur:
        out.append((folio, cur))
    return out


def mi_condicional(tir):
    """I(x[t-1]; x[t+1] | x[t]) en bits, con estimación directa."""
    tri = collections.Counter((s[i - 1], s[i], s[i + 1]) for _, s in tir for i in range(1, len(s) - 1))
    n = sum(tri.values())
    if not n:
        return float("nan")
    c_ab, c_bc, c_b = collections.Counter(), collections.Counter(), collections.Counter()
    for (a, b, c), v in tri.items():
        c_ab[(a, b)] += v
        c_bc[(b, c)] += v
        c_b[b] += v
    return sum(v / n * math.log2(v * c_b[b] / (c_ab[(a, b)] * c_bc[(b, c)])) for (a, b, c), v in tri.items())


def repetidos(tir, n):
    """Número de n-gramas de iniciales que aparecen en dos páginas distintas o más."""
    paginas = collections.defaultdict(set)
    for folio, s in tir:
        for i in range(len(s) - n + 1):
            paginas[tuple(s[i:i + n])].add(folio)
    return sum(len(v) >= 2 for v in paginas.values())


def nulo_pagina(tir, rs):
    por_folio = collections.defaultdict(list)
    for folio, s in tir:
        por_folio[folio] += s
    mezcla = {f: rs.sample(v, len(v)) for f, v in por_folio.items()}
    return [(folio, [mezcla[folio].pop() for _ in s]) for folio, s in tir]


def nulo_markov(tir, rs):
    trans = collections.defaultdict(collections.Counter)
    for _, s in tir:
        for a, b in zip(s, s[1:]):
            trans[a][b] += 1
    out = []
    for folio, s in tir:
        x = [s[0]]
        for _ in s[1:]:
            op = trans[x[-1]] or collections.Counter({s[0]: 1})
            x.append(rs.choices(list(op), list(op.values()))[0])
        out.append((folio, x))
    return out


def prueba_57(rs, lineas):
    filas = []
    for g, cond in (("Currier A", lambda m: m.get("L") == "A"), ("Currier B", lambda m: m.get("L") == "B")):
        tir = [t for t in tiradas([x for x in lineas if cond(x[0])]) if len(t[1]) >= 2]
        real = {"cmi": mi_condicional(tir), "rep3": repetidos(tir, 3), "rep4": repetidos(tir, 4)}
        for nombre, nulo in (("barajado en la página", nulo_pagina), ("Markov de orden 1", nulo_markov)):
            sim = [(lambda t: {"cmi": mi_condicional(t), "rep3": repetidos(t, 3), "rep4": repetidos(t, 4)})(nulo(tir, rs)) for _ in range(VECES)]
            for k in real:
                v = [s[k] for s in sim]
                mu, sd = statistics.mean(v), statistics.stdev(v)
                filas.append({"grupo": g, "nulo": nombre, "medida": k, "real": real[k], "nulo_media": mu, "nulo_sd": sd,
                              "z": (real[k] - mu) / sd if sd else float("nan"),
                              "p_una_cola": (sum(x >= real[k] for x in v) + 1) / (len(v) + 1)})
                print(f"57 {g} {nombre:22} {k:4} real {real[k]:.3f} nulo {mu:.3f}±{sd:.3f} z {filas[-1]['z']:.1f}", flush=True)
    pir.guardar("prueba_columnas.csv", filas)


# --------------------------------------------------------------------------------------------- 58 contador oculto
def info_vs(pares_lin, clave_x, caja, rs, veces=VECES):
    """MI(inicial; X) menos la media de barajar las iniciales dentro de cada caja."""
    x = [clave_x(m) for m, L in pares_lin]
    y = [L[0][0] for m, L in pares_lin]
    k = [caja(m) for m, L in pares_lin]
    real = pe.info_mutua(list(zip(x, y)))
    cajas = collections.defaultdict(list)
    for kk, yy in zip(k, y):
        cajas[kk].append(yy)
    bases = []
    for _ in range(veces):
        copia = {kk: rs.sample(v, len(v)) for kk, v in cajas.items()}
        bases.append(pe.info_mutua(list(zip(x, [copia[kk].pop() for kk in k]))))
    mu, sd = statistics.mean(bases), statistics.stdev(bases)
    return real - mu, (real - mu) / sd if sd else float("nan")


def info_markov(lin, clave_x, rs, veces=VECES):
    """MI(inicial; X) menos la media de una cadena de Markov de orden 1 (transiciones del propio grupo) que conserva la
    inicial real de la primera línea de cada tramo (líneas seguidas de la misma página y el mismo párrafo)."""
    tramos, cur = [], []
    for i, (m, L) in enumerate(lin):
        if cur and not (m["folio"] == cur[-1][0]["folio"] and m.get("n", -9) == cur[-1][0].get("n", -9) + 1 and not cur[-1][0]["fin"]):
            tramos.append(cur)
            cur = []
        cur.append((m, L))
    if cur:
        tramos.append(cur)
    trans = collections.defaultdict(collections.Counter)
    for t in tramos:
        for (_, a), (_, b) in zip(t, t[1:]):
            trans[a[0][0]][b[0][0]] += 1
    real = pe.info_mutua([(clave_x(m), L[0][0]) for t in tramos for m, L in t])
    bases = []
    for _ in range(veces):
        par = []
        for t in tramos:
            x = t[0][1][0][0]
            par.append((clave_x(t[0][0]), x))
            for m, _ in t[1:]:
                op = trans[x]
                x = rs.choices(list(op), list(op.values()))[0] if op else x
                par.append((clave_x(m), x))
        bases.append(pe.info_mutua(par))
    mu, sd = statistics.mean(bases), statistics.stdev(bases)
    return real - mu, (real - mu) / sd if sd else float("nan")


def prueba_58(rs, lineas, lenguas):
    orden = {f: i for i, f in enumerate(dict.fromkeys(m["folio"] for m, _ in lineas))}
    filas = []
    for g, cond in (("Currier A", lambda m: m.get("L") == "A"), ("Currier B", lambda m: m.get("L") == "B")):
        lin = [(m, L) for m, L in lineas if cond(m) and not m["ini"]]
        folios = sorted({m["folio"] for m, _ in lin}, key=orden.get)
        decil = {f: 10 * i // len(folios) for i, f in enumerate(folios)}
        pagina = lambda m: m["folio"]                                     # noqa: E731
        grupo = lambda m: (m.get("H"), m.get("I"))                        # noqa: E731
        casos = [("lugar en el párrafo (2.ª a 6.ª o más)", lambda m: min(m["pos_parrafo"], 6), pagina),
                 ("lugar en la página (1.ª a 12.ª o más)", lambda m: min(m["pos_pagina"], 12), pagina),
                 ("paridad del número de línea en la página", lambda m: m["pos_pagina"] % 2, pagina),
                 ("paridad del número de línea en el párrafo", lambda m: m["pos_parrafo"] % 2, pagina),
                 ("posición del folio en el libro (deciles)", lambda m: decil[m["folio"]], grupo),
                 ("cuadernillo ($Q)", lambda m: m.get("Q"), grupo)]
        for nombre, cx, caja in casos:
            b, z = info_vs(lin, cx, caja, rs)
            fila = {"grupo": g, "variable": nombre, "lineas": len(lin), "bits": b, "z": z,
                    "nulo": "barajado dentro de la página" if caja is pagina else "barajado dentro de escriba y sección",
                    "bits_sobre_markov": "", "z_sobre_markov": ""}
            if caja is pagina:          # lo que cambia dentro de la página: ¿algo más que la cadena de parejas?
                fila["bits_sobre_markov"], fila["z_sobre_markov"] = info_markov(lin, cx, rs)
            filas.append(fila)
            print(f"58 {g} {nombre:42} {b:+.4f} bits z {z:.1f}  sobre Markov {fila['bits_sobre_markov'] or 0:+.4f} "
                  f"z {fila['z_sobre_markov'] or 0:.1f}", flush=True)
    # control: deriva de las iniciales a lo largo de un texto corriente (deciles del texto; barajado en todo el texto)
    for nombre, lin in lenguas.items():
        n = len(lin)
        b, z = info_vs(lin, lambda m: 10 * m["n"] // n, lambda m: 0, rs, veces=100)
        filas.append({"grupo": nombre, "variable": "posición en el texto (deciles)", "lineas": n, "bits": b, "z": z,
                      "nulo": "barajado en todo el texto", "bits_sobre_markov": "", "z_sobre_markov": ""})
    le = [f for f in filas if f["variable"] == "posición en el texto (deciles)"]
    print(f"58 lenguas: deriva por deciles {min(f['bits'] for f in le):+.4f}..{max(f['bits'] for f in le):+.4f} bits, "
          f"z {min(f['z'] for f in le):.1f}..{max(f['z'] for f in le):.1f}", flush=True)
    pir.guardar("prueba_contador.csv", filas)


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    lineas = pir.lineas_numeradas(pcl.todas)
    fuentes = {"Voynich A": [t for t in lineas if t[0].get("L") == "A"], "Voynich B": [t for t in lineas if t[0].get("L") == "B"]}
    for nombre, f, d in pe.REALES:
        fuentes[nombre] = pir.lineas_lengua(f, d)
    prueba_56(rs, fuentes)
    prueba_57(rs, lineas)
    prueba_58(rs, lineas, {k: v for k, v in fuentes.items() if not k.startswith("Voynich")})
    print("FIN")
