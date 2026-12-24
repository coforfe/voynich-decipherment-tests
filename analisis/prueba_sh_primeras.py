"""Prueba 134: EL «sh» DE MÁS EN LAS PRIMERAS LÍNEAS, ¿ES UN ADORNO DE «ch» O SON OTRAS PALABRAS? (PREDICCIÓN SELLADA)

La 129 vio que en las primeras líneas de párrafo hay más «sh» y menos «ch». Puede ser que se escriban las mismas palabras con un trazo de más (chol -> shol), un ADORNO, o que se pongan OTRAS PALABRAS, de
las que ya llevan «sh» en cualquier línea.
Marco: la palabra con un hueco en el sitio de «ch» o «sh» (_ol, _edy...). Un adorno cae sobre las palabras con «ch», así que los «sh» de más irán en marcos propios de «ch»; si se eligen más palabras con
«sh», irán en los marcos de siempre de «sh». (Mirar solo si cada marco lleva más «sh» que antes no sirve: pasa en los dos casos; se descartó en el piloto.)
  nota      de cada marco: logaritmo de su parte entre los «ch» frente a su parte entre los «sh», aprendida en líneas de en medio de otras páginas de la misma sección (cinco partes);
  mezcla    dónde queda la nota media de los «sh» de la primera línea entre la de los «sh» (0) y la de los «ch» (1) de en medio, descontando lo que se mueva la de los «ch» de la primera línea;
  PARECIDO  la mezcla dividida por la que tocaría si todo el «sh» de más fueran «ch» adornados (la subida entre la parte de «sh» de la primera línea);
  bancos    «ch» y «sh» juntos por palabra, primera línea entre líneas de en medio. Un adorno no los cambia; poner más palabras con «sh» los aumenta;
  CUENTA    1 si los bancos son los mismos, 0 si aumentan lo que tocaría eligiendo palabras.
  ADORNO    las dos juntas, 0,1 PARECIDO + 0,9 CUENTA (la segunda es unas tres veces más precisa): 1, las mismas palabras cambiadas; 0, otras palabras.
Cada párrafo pesa lo mismo en la primera línea que en las de en medio.
Se quitan la primera palabra de cada línea y la última línea del párrafo, como en la 129. Lectura principal, todas las palabras, que en el piloto es la que distingue; al lado, solo las que no llevan k, t, p ni f. Intervalos del 95 % remuestreando páginas (1.000 veces).
Regla: es un ADORNO si el intervalo queda por encima de 0 y contiene el 1 o lo pasa; son OTRAS PALABRAS si queda por debajo de 1 y contiene el 0 o baja de él; MEZCLA si queda entre los dos sin tocarlos; si toca los dos,
no se decide. PARECIDO tiene que ser compatible con el veredicto (su intervalo contiene o pasa el 1, o el 0).
Controles, en líneas de en medio tomadas como si fueran primeras, con la misma subida que la real: cambiar «ch» por «sh» al azar (adorno); cambiar palabras por otras de la sección que llevan «sh»
(palabras); y mitad y mitad.

Uso:  python3 -I analisis/prueba_sh_primeras.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_primeras_lineas as p129  # noqa: E402

td = p129.td
SEED, NOMBRE, VECES, REPLICAS, SUBIDA, PESO = 20261334, "prueba_sh_primeras", 1000, 100, .079, 4.0
SEC = p129.SEC


def huecos(w):
    return [(w[:i] + "_" + w[i + 1:], (w[i - 1] if i else "^") + (w[i + 1] if i + 1 < len(w) else "$"), w[i] == "S") for i in range(len(w)) if w[i] in "CS"]


def tabla(P):
    """Una fila por página: por cada clase (sh primera, ch primera, sh en medio, ch en medio), cuántos y suma de notas; y palabras de la primera línea y de en medio."""
    pag = {p: i for i, p in enumerate(dict.fromkeys(p for p, _ in P))}
    H = [(pag[p], k > 0, m, c, y, 1 / (len(ls) - 1) if k else 1) for p, ls in P for k, L in enumerate(ls) for w in L for m, c, y in huecos(w)]     # cada párrafo pesa lo mismo arriba que en medio
    T = np.zeros((len(pag), 10))
    for parte in range(5):
        n, nc = collections.Counter(), collections.Counter()
        for g, med, m, c, y, u in H:
            if med and g % 5 != parte:
                n[m, y] += 1
                nc[c, y] += 1
        N = {y: sum(v for (_, z), v in n.items() if z == y) for y in (True, False)}
        memo = {}
        for g, med, m, c, y, u in H:
            if g % 5 == parte:
                if m not in memo:
                    lc = {z: (nc[c, z] + .5) / (N[z] + 20) for z in N}                          # parte de los que tienen los mismos signos a los lados
                    q = {z: (n[m, z] + PESO * lc[z]) / (N[z] + PESO) for z in N}
                    r = (n[m, True] + n[m, False]) / (n[m, True] + n[m, False] + PESO)
                    memo[m] = r * float(np.log(q[False] / q[True])) + (1 - r) * float(np.log(lc[False] / lc[True]))
                k = 2 * (2 * med + (not y))
                T[g, k] += u
                T[g, k + 1] += u * memo[m]
    for p, ls in P:
        for k, L in enumerate(ls):
            T[pag[p], 8 + (k > 0)] += len(L) / (len(ls) - 1 if k else 1)
    return T


def cuentas(X):
    """X: una fila por sección (sumas de sus páginas)."""
    num = den = sub = prim = esp = otras = 0.0
    for x in X:
        if min(x[0], x[2], x[4], x[6]) < 1:
            continue
        s1, c1, s0, c0 = (x[i + 1] / x[i] for i in (0, 2, 4, 6))
        n1, r = x[0] + x[2], x[4] / (x[4] + x[6])
        d = c0 - s0
        num += x[0] * d * ((s1 - s0) - (c1 - c0))
        den += d * d * (x[0] - r * n1)                                  # mezcla que tocaría = subida / parte de sh en la primera
        sub += x[0] - r * n1
        prim += n1
        dens, z = (x[4] + x[6]) / x[9], min(.9 - r, max(0.0, x[0] / n1 - r))
        esp += dens * x[8]
        k = z * dens / (z * dens + 1.05 * (1 - r - z))                   # parte de las palabras que habría que cambiar por otras con sh
        otras += dens * x[8] * (1 - k) * (1 + (z + k * r) / (1 - r - z))     # y los bancos que habría entonces
    if not (den and esp and prim and otras > esp):
        return np.full(5, np.nan)
    par, cu = num / den, (otras - prim) / (otras - esp)
    return np.array([.1 * par + .9 * cu, par, cu, prim / esp, 100 * sub / prim])


def medir(T, rng, veces):
    """T: {sección: tabla}."""
    T = list(T.values())
    v = cuentas([x.sum(0) for x in T])
    b = np.array([cuentas([x[rng.integers(len(x), size=len(x))].sum(0) for x in T]) for _ in range(veces)])
    lo, hi = np.nanquantile(b, [.025, .975], axis=0)
    o = {}
    for k, n in enumerate(("adorno", "parecido", "cuenta", "bancos", "subida")):
        o.update({n: float(v[k]), f"{n}_inferior": float(lo[k]), f"{n}_superior": float(hi[k])})
    return o


def veredicto(f):
    a, b, p, q = (f[k] for k in ("adorno_inferior", "adorno_superior", "parecido_inferior", "parecido_superior"))
    return "adorno" if a > 0 and b >= 1 and q >= 1 else "otras palabras" if b < 1 and a <= 0 and p <= 0 else "mezcla" if a > 0 and b < 1 else "no se decide"


def datos(forma):
    return {s: p129.leer(p129.parrafos(td.voynich(*td.SECCIONES[s])), forma) for s in SEC}


def plantar(P, rs, tipo):
    """Una línea de en medio pasa por primera y recibe la subida; la primera de verdad se quita."""
    con = [w for _, ls in P for L in ls[1:] for w in L if "S" in w]
    ban = [y for _, ls in P for L in ls[1:] for w in L for _, _, y in huecos(w)]
    nw = sum(len(L) for _, ls in P for L in ls[1:])
    r, dens = statistics.mean(ban), len(ban) / nw
    mezcla = {"adorno": 1.0, "palabras": 0.0, "mitad y mitad": .5}[tipo]
    a = mezcla * SUBIDA / (1 - r)                                       # parte de los ch que pasan a sh
    d = (1 - mezcla) * SUBIDA
    b = d * dens / (d * dens + 1.05 * (1 - r - d))                       # parte de las palabras que se cambian por una con sh
    out = []
    for p, ls in P:
        ls = [list(L) for L in ls[1:]]
        if len(ls) < 2:
            continue
        ls.insert(0, ls.pop(rs.randrange(len(ls))))
        L = [rs.choice(con) if rs.random() < b else w for w in ls[0]]
        ls[0] = ["".join("S" if x == "C" and rs.random() < a else x for x in w) for w in L]
        out.append((p, ls))
    return out


def control(a):
    tipo, forma, r = a
    rs = random.Random(f"{SEED} {tipo} {forma} {r}")
    f = medir({s: tabla(plantar(P, rs, tipo)) for s, P in datos(forma).items()}, np.random.default_rng([SEED, r, len(tipo)]), 200)
    return {"control": tipo, "forma": forma, "replica": r, **f, "veredicto": veredicto(f)}


def calibrar():
    TT = ["adorno", "palabras", "mitad y mitad"]
    with ProcessPoolExecutor(8) as ex:
        F = list(ex.map(control, [(t, f, r) for t in TT for f in ("sin horcas", "todas") for r in range(REPLICAS)], chunksize=4))
    R = []
    for t in TT:
        for fo in ("sin horcas", "todas"):
            g = [f for f in F if (f["control"], f["forma"]) == (t, fo)]
            R.append({"control": t, "forma": fo, **{k: statistics.median(f[k] for f in g) for k in ("adorno", "parecido", "cuenta", "bancos", "subida")}, "desv_adorno": float(np.subtract(*np.quantile([f["adorno"] for f in g], [.84, .16]))) / 2, "desv_parecido": float(np.subtract(*np.quantile([f["parecido"] for f in g], [.84, .16]))) / 2, "desv_cuenta": float(np.subtract(*np.quantile([f["cuenta"] for f in g], [.84, .16]))) / 2, **{f"dice «{v}»": statistics.mean(f["veredicto"] == v for f in g) for v in ("adorno", "otras palabras", "mezcla", "no se decide")}})
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    td.registrar(134, NOMBRE, __file__, controles=R, script_129_sha256=td.pog.sha(p129.__file__), lo_ya_visto=VISTO, regla=__doc__.split("Regla: ")[1].split("Controles")[0], prediccion=PREDICCION)


VISTO = ("Prueba 129, cuentas añadidas: de cada cien «ch» o «sh», 34 son «sh» en la primera línea y 27 en las de en medio; shor y shol suben, chol y chedy bajan. No se ha mirado cuánto cambia cada marco por dentro, ni cuántos «ch» y «sh» "
         "hay juntos. La calibración solo usa líneas de en medio.")
PREDICCION = ["Leyendo todas las palabras, el «sh» de más es un adorno, según la regla.", "En las palabras sin horcas los bancos por palabra no cambian: su intervalo contiene el 1.", "Ni en el Voynich A ni en el B por separado salen «otras palabras» (todas las palabras)."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    R, M = [], []
    for k, forma in enumerate(("todas", "sin horcas")):
        T = {s: tabla(P) for s, P in datos(forma).items()}
        for j, (n, ss) in enumerate([("todo el manuscrito", SEC), ("Voynich A", [s for s in SEC if s[0] == "A"]), ("Voynich B", [s for s in SEC if s[0] == "B"])] + [(s, [s]) for s in SEC]):
            f = medir({s: T[s] for s in ss}, np.random.default_rng([SEED, 9, k, j]), VECES)
            R.append({"forma": forma, "texto": n, **f, "veredicto": veredicto(f)})
        # descriptivo: los marcos más usados
        n = collections.defaultdict(lambda: [0, 0, 0, 0])
        for P in datos(forma).values():
            for _, ls in P:
                for k2, L in enumerate(ls):
                    for w in L:
                        for m, _, y in huecos(w):
                            n[m][2 * (k2 > 0)] += 1
                            n[m][2 * (k2 > 0) + 1] += y
        M += [{"forma": forma, "marco": td.eva(m), "en_primera": a, "sh_pct_primera": 100 * b / a, "en_medio": c, "sh_pct_en_medio": 100 * e / c} for m, (a, b, c, e) in sorted(n.items(), key=lambda x: (-x[1][0], x[0]))[:15] if a and c]
    x = {(r["forma"], r["texto"]): r for r in R}
    s = x["sin horcas", "todo el manuscrito"]
    for i, v in enumerate((x["todas", "todo el manuscrito"]["veredicto"] == "adorno", s["bancos_inferior"] <= 1 <= s["bancos_superior"], all(x["todas", f"Voynich {l}"]["veredicto"] != "otras palabras" for l in "AB"))):
        R[i].update(prediccion=i + 1, se_cumple=bool(v))
    td.pog.escribir(f"{NOMBRE}.csv", R)
    td.pog.escribir(f"{NOMBRE}_marcos.csv", M)
    td.mostrar(R + M)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
