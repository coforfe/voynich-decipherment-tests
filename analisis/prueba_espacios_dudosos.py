"""Prueba 122: ¿QUÉ SON LOS ESPACIOS DUDOSOS, Y CUÁNTAS PALABRAS SE PARTEN EN DOS POR AZAR? (PREDICCIÓN SELLADA)

La transliteración ZL marca con coma los espacios que no están claros. Rozanova y Temerev (2026) ven que las letras que los rodean se parecen a las de dentro de una palabra. Zattera (2022) cuenta
que el 37 % de las palabras distintas se parte en dos palabras corrientes, sin dar lo que saldría por azar. Aquí, con palabras de párrafo y ch, sh, cth, ckh, cph y cfh como un signo:
  A. PARTIBLES  parte de las palabras repetidas que son dos palabras repetidas seguidas (dos signos o más cada una), y lo mismo en palabras falsas del mismo largo hechas con los tríos
                de letras de ese vocabulario; también en 26 textos reales;
  B. UNIDAS     al quitar el espacio dudoso, ¿sale una palabra que existe en otro sitio? Se compara con espacios seguros entre trozos del mismo largo (hasta seis signos) y con las mismas
                letras a los dos lados;
  C. JUNTA      para cada pareja de signos, log2 de lo frecuente que es dentro de palabra entre lo frecuente que es en un espacio seguro. Se compara la media en los espacios dudosos, en los
                seguros, y en la costura de las palabras pegadas (de un solo uso, partibles en dos corrientes y que no son retoque de una común, prueba 111), con las tablas hechas sin esos folios;
  D. SITIO      parte de espacios dudosos en la segunda mitad de la línea, contra repartirlos al azar entre los espacios de su línea: si faltara sitio, estarían al final.
Controles de B y C, en el propio texto: positivo, palabras repetidas partidas por dentro y marcadas como dudosas; negativo, espacios seguros marcados al azar como dudosos.

Uso:  python3 -I analisis/prueba_espacios_dudosos.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tanda_diez as td  # noqa: E402

SEED, NOMBRE = 20261322, "prueba_espacios_dudosos"
N, DUDOSOS, REPES = 23000, 0.08, 10


# ------------------------------------------------------------------------------------------------ A
def falsas(voc, largos, rs, minimo=0):
    tr, vo = collections.defaultdict(list), set(voc)
    for w in voc:
        x = "^^" + w + "$"
        for i in range(2, len(x)):
            tr[x[i - 2:i]].append(x[i])
    falta, out = collections.Counter(largos), []
    for _ in range(400 * len(largos)):
        if not falta:
            break
        w = "^^"
        while w[-1] != "$" and len(w) < 25:
            w += rs.choice(tr[w[-2:]])
        w = w[2:].rstrip("$")
        if falta.get(len(w)) and w not in vo:
            out.append(w)
            falta[len(w)] -= 1
            falta += collections.Counter()
    return out


def partibles(pal, sem):
    c, rs = collections.Counter(pal), random.Random(sem)
    voc = sorted(w for w, n in c.items() if n >= 2)
    s = set(voc)
    corta = lambda w: any(w[:i] in s and w[i:] in s for i in range(2, len(w) - 1))   # noqa: E731
    v = [corta(w) for w in voc]
    f = [corta(w) for _ in range(5) for w in falsas(voc, [len(w) for w in voc], rs)]
    return {"palabras": len(pal), "repetidas": len(voc), "partibles_pct": 100 * statistics.mean(v), "falsas_partibles_pct": 100 * statistics.mean(f), "veces": statistics.mean(v) / max(statistics.mean(f), 1e-9)}


def uno(a):
    k, nom = a
    its = td.escriba(nom, SEED, N) if nom in td.ESCRIBAS else td.real(nom, SEED, N)
    uni = td.signos if nom in td.ESCRIBAS else str
    return {"parte": "A", "tipo": "escriba sin mensaje" if nom in td.ESCRIBAS else "texto real", "texto": nom, **partibles([uni(w) for _, L in its for w in L], SEED + k)}


# ------------------------------------------------------------------------------------------------ B, C y D
def cargar(lengua):
    """Líneas: (folio, [(palabra en signos, separador anterior)])"""
    return [(m["folio"], [(td.signos(w), s) for w, s in L]) for m, L in td.con_separadores() if m.get("L") == lengua]


def solo_seguros(ls):
    """Texto sin espacios dudosos, para los controles: se quitan las dos palabras de cada espacio dudoso."""
    out = []
    for f, L in ls:
        mal = {i for i, (_, s) in enumerate(L) if s == ","} | {i - 1 for i, (_, s) in enumerate(L) if s == ","}
        n, corte = [], False
        for i, (w, s) in enumerate(L):
            if i in mal:
                corte = True
                continue
            n.append((w, "" if not n else "-" if corte else s))
            corte = False
        out.append((f, n))
    return out


def plantar(ls, modo, rs):
    c = collections.Counter(w for _, L in ls for w, _ in L)
    out = []
    for f, L in ls:
        n = []
        for w, s in L:
            if modo == "partidas" and len(w) >= 4 and c[w] >= 3 and rs.random() < DUDOSOS * 1.5:
                i = rs.randrange(2, len(w) - 1)
                n += [(w[:i], s), (w[i:], ",")]
            else:
                n.append((w, "," if modo == "al azar" and s == "." and rs.random() < DUDOSOS else s))
        out.append((f, n))
    return out


def pegadas(c):
    """Palabras de un solo uso que son dos comunes seguidas y no son un retoque de una común: {palabra: corte}."""
    com, letras, out = {w for w, n in c.items() if n >= 10}, sorted(set("".join(c))), {}
    for w, n in c.items():
        if n != 1:
            continue
        cam = {w[:i] + w[i + 1:] for i in range(len(w))} | {w[:i] + x + w[i + d:] for i in range(len(w) + 1) for x in letras for d in (0, 1)}
        if cam & com:
            continue
        k = [i for i in range(2, len(w) - 1) if w[:i] in com and w[i:] in com]
        if k:
            out[w] = max(k, key=lambda i: c[w[:i]] * c[w[i:]])
    return out


def medir(ls, sem, veces=500):
    rng = np.random.default_rng(sem)
    c = collections.Counter(w for _, L in ls for w, _ in L)
    E = [(f, L[i - 1][0], L[i][0], L[i][1], i, len(L)) for f, L in ls for i in range(1, len(L)) if L[i][1] in ".,"]
    D, S = [e for e in E if e[3] == ","], [e for e in E if e[3] == "."]
    out = {"dudosos": len(D), "seguros": len(S), "dudosos_pct": 100 * len(D) / len(E)}
    # B
    g = collections.defaultdict(list)
    k = lambda a, b: (min(len(a), 6), min(len(b), 6), a[-1], b[0])   # noqa: E731
    for _, a, b, *_ in S:
        g[k(a, b)].append(float(c[a + b] > 0))
    u = [(float(c[a + b] > 0), g[k(a, b)]) for _, a, b, *_ in D if len(g[k(a, b)]) >= 3]
    v, e = statistics.mean(x for x, _ in u), statistics.mean(statistics.mean(y) for _, y in u)
    nul = np.mean([np.array(y)[rng.integers(len(y), size=veces)] for _, y in u], 0)
    out.update({"B: casos": len(u), "B: existe unida": v, "B: igual en seguros": e, "B: veces": v / max(e, 1e-9), "B: p": float((1 + (nul >= v - 1e-12).sum()) / (1 + veces)), "B: dudosos, sin igualar": statistics.mean(float(c[a + b] > 0) for _, a, b, *_ in D), "B: seguros, sin igualar": statistics.mean(float(c[a + b] > 0) for _, a, b, *_ in S)})
    # C, en cinco partes por folios
    fol = sorted({f for f, _ in ls})
    parte = {f: i % 5 for i, f in enumerate(fol)}
    peg = pegadas(c)
    val = collections.defaultdict(list)
    for q in range(5):
        den, sep, n1, n2 = collections.Counter(), collections.Counter(), 0, 0
        for f, L in ls:
            if parte[f] != q:
                for w, _ in L:
                    if w not in peg:
                        den.update(zip(w, w[1:]))
        for f, a, b, s, *_ in E:
            if parte[f] != q and s == ".":
                sep[a[-1], b[0]] += 1
        n1, n2 = sum(den.values()), sum(sep.values())
        r = lambda x, y: float(np.log2(((den[x, y] + .5) / (n1 + 200)) / ((sep[x, y] + .5) / (n2 + 200))))   # noqa: E731
        for f, a, b, s, *_ in E:
            if parte[f] == q:
                val["dudosos" if s == "," else "seguros"].append(r(a[-1], b[0]))
        for f, L in ls:
            if parte[f] == q:
                for w, _ in L:
                    if w in peg:
                        val["costura de pegadas"].append(r(w[peg[w] - 1], w[peg[w]]))
                        val["otros cortes de pegadas"] += [r(w[i - 1], w[i]) for i in range(2, len(w) - 1) if i != peg[w]]
                    elif len(w) >= 4:
                        i = int(rng.integers(2, len(w) - 1))
                        val["dentro de palabra"].append(r(w[i - 1], w[i]))
    for n, x in val.items():
        out[f"C: {n}"] = statistics.mean(x)
    s0, s1 = out["C: seguros"], out["C: dentro de palabra"]
    out["C: dudosos, de 0 (seguro) a 1 (dentro)"] = (out["C: dudosos"] - s0) / (s1 - s0)
    out["C: costura, de 0 (seguro) a 1 (dentro)"] = (out["C: costura de pegadas"] - s0) / (s1 - s0)
    out["pegadas"] = len(peg)
    # D
    v = statistics.mean(e[4] > e[5] / 2 for e in D)
    pos = [[j > n / 2 for j in range(1, n)] for *_, n in D]
    nul = np.mean([np.array(x, float)[rng.integers(len(x), size=2000)] for x in pos], 0)
    out.update({"D: segunda mitad": v, "D: al azar": float(nul.mean()), "D: z": float((v - nul.mean()) / nul.std())})
    return out


def control(a):
    l, modo, r = a
    ls = solo_seguros(cargar(l))
    return {"parte": "B y C", "tipo": f"control: {modo}", "texto": f"Voynich {l}", "repeticion": r, **medir(plantar(ls, modo, random.Random(f"{SEED} {l} {modo} {r}")), SEED + r)}


def calibrar():
    with ProcessPoolExecutor(9) as ex:
        A = list(ex.map(uno, enumerate(td.REALES + list(td.ESCRIBAS))))
        C = list(ex.map(control, [(l, m, r) for l in "BA" for m in ("partidas", "al azar") for r in range(REPES)]))
    td.mostrar(A)
    for l in "BA":
        for m in ("partidas", "al azar"):
            g = [f for f in C if f["texto"][-1] == l and f["tipo"].endswith(m)]
            print(l, m, {k: round(statistics.mean(f[k] for f in g), 3) for k in ("dudosos", "B: casos", "B: existe unida", "B: igual en seguros", "B: veces", "C: dudosos, de 0 (seguro) a 1 (dentro)")}, "p<0,01:", sum(f["B: p"] < .01 for f in g), "de", len(g))
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_referencia.csv", A)
    td.pog.escribir(f"{NOMBRE}_controles.csv", C)
    td.registrar(122, NOMBRE, __file__, textos_reales={"veces": [min(f["veces"] for f in A if f["tipo"] == "texto real"), max(f["veces"] for f in A if f["tipo"] == "texto real")]},
                 lo_ya_visto="Publicado: los espacios dudosos quedan a mitad de camino (0,49) entre dentro de palabra (1) y pareja al azar (0) (Rozanova y Temerev, 2026); el 37 % de las palabras distintas es partible (Zattera, 2022). Prueba 111: 14 % de las únicas del B y 12 % del A son pegadas, y sus dos trozos casi nunca salen seguidos en otro sitio. "
                             "Los controles usan el Voynich sin los espacios dudosos, así que se han visto los valores de sus espacios seguros; los dudosos y las costuras, no.",
                 regla="Las palabras partibles son cosa del azar si las verdaderas no llegan a 1,5 veces las falsas. Los dudosos esconden palabras enteras si «B» sale con p < 0,01 y dos veces o más lo de los seguros.", prediccion=PREDICCION)


PREDICCION = ["En el Voynich B las palabras partibles verdaderas no llegan a 1,5 veces las falsas: que tantas se partan es cosa de sus pocas letras y su regularidad.",
              "Al unir un espacio dudoso sale una palabra existente dos veces o más lo que en los espacios seguros iguales (p < 0,01), en el B.",
              "En el B, la costura de las palabras pegadas se parece más a un espacio dudoso que al interior de una palabra.",
              "Los espacios dudosos del B no se amontonan en la segunda mitad de la línea (z < 3)."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F, G = [], []
    for k, l in enumerate("BA"):
        F.append({"texto": f"Voynich {l}", **partibles([td.signos(w) for _, L in td.voynich(l) for w in L][:N], SEED + 90 + k)})
        G.append({"texto": f"Voynich {l}", **medir(cargar(l), SEED + 95 + k, 5000)})
    td.pog.escribir(f"{NOMBRE}_partibles.csv", F)
    td.pog.escribir(f"{NOMBRE}.csv", G)
    td.mostrar(F + G)
    print(d["prediccion"], d["textos_reales"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
