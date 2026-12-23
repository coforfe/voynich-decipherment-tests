"""Cuentas AÑADIDAS TRAS VER LOS DATOS de las pruebas 114 a 118 (sin predicción registrada).

  cierres   114: ¿los cierres del Voynich son palabras pegadas? Parte de pegadas en el cierre y en medio, y sin contarlas, qué queda de la rareza y del largo;
  naibbe    115: el Naibbe con los espacios movidos como en su receta (se juntan algunas palabras seguidas);
  sitio     116: el sitio de las pegadas del B y del A comparado con únicas del mismo largo, la misma primera letra y sin «p» ni «f», que abundan en las primeras líneas;
  voces     117: las voces del Ars notoria con otras maneras de cortar las líneas, sin líneas, sin palabras cortas (restos de OCR), sin vecinas que empiezan igual y por mitades;
  altura    118: p de cada rasgo suelto con el orden.

Uso:  python3 -I analisis/prueba_tanda_114_adicional.py <carpeta_proyecto>
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cierre_cifrado as p115  # noqa: E402
import prueba_espacios_dudosos as p122  # noqa: E402
import prueba_gesto_cierre as p114  # noqa: E402
import prueba_largos_listas as p117  # noqa: E402
import prueba_orden_grosor as p118  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, VECES = 20261330, 5000


def cierres(l):
    ls = [(pg[0], pg[1], pg[2], L) for pg, L in td.voynich(l)]
    c = collections.Counter(w for x in ls for w in x[3])
    peg, cc = p122.pegadas(c), p114.cierres(ls)
    rng, out = np.random.default_rng([SEED, ord(l)]), []
    for nom, f in (("palabra pegada de un solo uso", lambda w: w in peg), ("única que no es pegada", lambda w: c[w] == 1 and w not in peg)):
        v, e = statistics.mean(f(w) for w, *_ in cc), statistics.mean(statistics.mean(map(f, m)) for _, m, *_ in cc)
        nul = [statistics.mean(f([w, *m][rng.integers(len(m) + 1)]) for w, m, *_ in cc) for _ in range(VECES // 2)]
        out.append({"texto": f"Voynich {l}", "cuenta": nom, "cierres": len(cc), "valor": v, "en_medio": e, "p": (1 + sum(x >= v for x in nul)) / (1 + len(nul))})
    s = [(w, m) for w, m, *_ in cc if w not in peg]
    v = statistics.mean(len(w) - statistics.mean(map(len, m)) for w, m in s)
    nul = [statistics.mean((len((t := [w, *m])[(j := rng.integers(len(t)))]) - (sum(map(len, t)) - len(t[j])) / (len(t) - 1)) for w, m in s) for _ in range(VECES // 5)]
    out.append({"texto": f"Voynich {l}", "cuenta": "letras de más, sin las pegadas", "cierres": len(s), "valor": v, "en_medio": 0.0, "p": (1 + sum(x >= v for x in nul)) / (1 + len(nul))})
    return out


def naibbe(a):
    k, nom, clave = a
    rs, out, n = random.Random(f"{SEED} {nom} {clave}"), [], 0
    for p in p115.cifrar(p115.parrafos(nom), "Naibbe", rs):
        if n < p115.N_NAIBBE:
            out.append(p115.pn.reespaciar(p, rs))
            n += len(out[-1])
    ls = p115.p109.en_lineas(out, rs)
    m = p115.p109.medir(p115.p109.cierres(ls), collections.Counter(w for x in ls for w in x[3]), np.random.default_rng([SEED, k, clave]), 2000)
    return {"texto": nom, "cuenta": "Naibbe con espacios movidos", "clave": clave, **{x: m[x] for x in ("cierres", "p rara", "p larga", "veces_mas_raras", "diferencia_de_largo")}}


def sitio(a):
    l, igual = a
    ls = p122.cargar(l)
    c, meta = collections.Counter(w for _, L in ls for w, _ in L), [m for m, _ in td.con_separadores() if m.get("L") == l]
    peg, U, G = p122.pegadas(c), [], []
    for (f, L), m in zip(ls, meta):
        for i, (w, _) in enumerate(L):
            if c[w] == 1 and not (igual and set("pfPF") & set(w)):
                U.append((w in peg, i == 0, i == len(L) - 1, bool(m["ini"]), bool(m["fin"]), bool(m["fin"]) and i == len(L) - 1))
                G.append((len(w), w[0]) if igual else (len(w),))
    u, rng = np.array(U, float), np.random.default_rng([SEED, ord(l), igual])
    g, cl = u[:, 0] == 1, collections.defaultdict(list)
    for i, x in enumerate(G):
        cl[x].append(i)
    cl = [(np.array(v), int(g[v].sum())) for v in cl.values() if g[v].any()]
    nul = np.array([u[np.concatenate([rng.choice(v, k, replace=False) for v, k in cl]), 1:].mean(0) for _ in range(VECES)])
    v, out = u[g, 1:].mean(0), []
    for k, n in enumerate(("principio de línea", "final de línea", "primera línea del párrafo", "línea que cierra el párrafo", "última palabra del párrafo")):
        p = min(1, 2 * min((1 + (nul[:, k] >= v[k] - 1e-12).sum()) / (1 + VECES), (1 + (nul[:, k] <= v[k] + 1e-12).sum()) / (1 + VECES)))
        out.append({"texto": f"Voynich {l}", "cuenta": n, "comparadas_con": "mismo largo y primera letra, sin p ni f" if igual else "mismo largo", "pegadas": int(g.sum()), "valor": v[k], "otras": nul[:, k].mean(), "p": p})
    return out


def seguida(ws, rng, saltar=lambda a, b: False, veces=20000):
    """Correlación entre los largos de palabras seguidas, sin líneas; p por permutación."""
    x, casi = np.array([len(w) for w in ws], float), td.plv.casi_iguales(sorted(set(ws)))
    voc = {w: i for i, w in enumerate(sorted(set(ws)))}
    V, cs = len(voc), set(int(c) for c in casi)
    M = np.array([[voc[a] * V + voc[b] in cs or saltar(a, b) for b in ws] for a in ws])

    def c(o):
        ok = ~M[o[:-1], o[1:]]
        return np.corrcoef(x[o[:-1]][ok], x[o[1:]][ok])[0, 1]
    v = c(np.arange(len(ws)))
    nul = np.array([c(rng.permutation(len(ws))) for _ in range(veces // 4)])
    return float(v - nul.mean()), float((1 + (nul >= v).sum()) / (1 + len(nul)))


def voces(a):
    tipo, k = a
    ws, rng = (td.ROOT / "datos/derivados/ars_notoria_voces.txt").read_text(encoding="utf-8").split(), np.random.default_rng([SEED, k])
    if tipo == "corte":
        r = p117.nivel(p117.en_lineas(ws, SEED + k), SEED + k, 1000)
        return {"texto": "Ars notoria", "cuenta": "otro corte de líneas", "clave": k, "palabras": len(ws), "valor": r["linea"], "p": r["p_linea"]}
    f = {"sin líneas": (ws, None), "sin líneas ni palabras de 4 letras o menos": ([w for w in ws if len(w) > 4], None), "sin líneas ni vecinas con las dos mismas primeras letras": (ws, lambda a, b: a[:2] == b[:2]),
         "sin líneas, primera mitad": (ws[:len(ws) // 2], None), "sin líneas, segunda mitad": (ws[len(ws) // 2:], None), "sin líneas ni las 30 últimas (restos de latín e inglés)": (ws[:-30], None)}[tipo]
    v, p = seguida(f[0], rng, f[1] or (lambda a, b: False))
    return {"texto": "Ars notoria", "cuenta": tipo, "clave": 0, "palabras": len(f[0]), "valor": v, "p": p}


def altura(quitar):
    _, o, X, _ = p118.datos(quitar=quitar)
    rng, out = np.random.default_rng([SEED, len(quitar)]), []
    for k, n in enumerate(p118.RASGOS):
        r = np.corrcoef(o, X[:, k])[0, 1]
        nul = np.array([np.corrcoef(rng.permutation(o), X[:, k])[0, 1] for _ in range(VECES)])
        out.append({"cuenta": n, "quitado": "claridad" if quitar == ("claridad",) else "los tres tonos de la tinta", "correlacion": r, "p": (1 + (abs(nul) >= abs(r)).sum()) / (1 + VECES)})
    return out


if __name__ == "__main__":
    otros = ["sin líneas", "sin líneas ni palabras de 4 letras o menos", "sin líneas ni vecinas con las dos mismas primeras letras", "sin líneas, primera mitad", "sin líneas, segunda mitad", "sin líneas ni las 30 últimas (restos de latín e inglés)"]
    with ProcessPoolExecutor(9) as ex:
        V = ex.map(voces, [(t, 0) for t in otros] + [("corte", k) for k in range(1, 21)])
        C, S = ex.map(cierres, "BA"), ex.map(sitio, [(l, i) for l in "BA" for i in (0, 1)])
        A = ex.map(altura, [("claridad",), ("tinta",)])
        N = ex.map(naibbe, [(k, n, c) for k, n in enumerate(p115.TEXTOS) for c in range(5)])
        R = {"gesto_cierre": [f for x in C for f in x], "cierre_cifrado": list(N), "piezas_pegadas": [f for x in S for f in x], "largos_listas": list(V), "orden_grosor": [f for x in A for f in x]}
    for n, F in R.items():
        td.pog.escribir(f"prueba_{n}_adicional.csv", F)
        if n == "cierre_cifrado":
            G = [[f for f in F if f["texto"] == t] for t in p115.TEXTOS]
            F = [{"texto": g[0]["texto"], **{k: statistics.median(f[k] for f in g) for k in ("cierres", "p rara", "p larga", "veces_mas_raras", "diferencia_de_largo")}} for g in G]
        print("==", n)
        td.mostrar(F)
