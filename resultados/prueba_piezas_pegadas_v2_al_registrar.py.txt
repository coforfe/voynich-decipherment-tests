"""Prueba 116: ¿QUÉ TROZOS SE JUNTAN EN LAS PALABRAS «PEGADAS», Y DÓNDE? (PREDICCIÓN SELLADA)

Una de cada siete palabras de un solo uso del Voynich son dos palabras comunes seguidas (111), más del doble que en los textos reales. ¿Hay una regla?
Comparación: palabras falsas de los mismos largos, hechas con los tríos de letras del vocabulario, que también se parten en dos comunes (y, como las verdaderas, no son un retoque de una común).
  PIEZAS    parte de las pegadas que cubren las diez primeras piezas más usadas, y las diez segundas;
  PAPEL     si cada pieza va siempre delante o siempre detrás: media de |delante - detrás| / total en piezas con cinco usos o más;
  ACUERDO   si las piezas preferidas (verdaderas entre falsas) en los folios pares son las mismas que en los impares: correlación de Spearman, con p por permutación;
  SITIO     parte de las pegadas en cada sitio (principio, final, primera línea de párrafo, línea que cierra párrafo, junto a un dibujo) frente a las demás palabras únicas; p barajando la
            etiqueta entre las únicas;
  LÍNEA LLENA  letras de la línea entre la mediana de su página: si se juntaran por falta de sitio, estarían en líneas más cargadas.
Alfa 0,01. Controles: positivo, cambiar un tercio de las pegadas falsas para que su primera pieza sea una de cinco; negativo, falsas contra falsas.

Primer sello: 805cf3d. Se paró sin resultados (folio sin número); el segundo solo corrige eso (archivos _v2).

Uso:  python3 -I analisis/prueba_piezas_pegadas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_espacios_dudosos as p122  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE, VECES, VUELTAS = 20261316, "prueba_piezas_pegadas", 2000, 27
SELLO = f"{NOMBRE}_v2"


def fabricar(a):
    """Una vuelta de pegadas falsas: [(primera, segunda)]."""
    lengua, vuelta = a
    c = collections.Counter(w for _, L in p122.cargar(lengua) for w, _ in L)
    com, letras, rs = {w for w, n in c.items() if n >= 10}, sorted(set("".join(c))), random.Random(f"{SEED} {lengua} {vuelta}")
    fal = []
    for w in p122.falsas(sorted(c), [len(w) for w, n in c.items() if n == 1], rs):
        k = [i for i in range(2, len(w) - 1) if w[:i] in com and w[i:] in com]
        if k and not ({w[:i] + w[i + 1:] for i in range(len(w))} | {w[:i] + x + w[i + d:] for i in range(len(w) + 1) for x in letras for d in (0, 1)}) & com:
            i = max(k, key=lambda i: c[w[:i]] * c[w[i:]])
            fal.append((w[:i], w[i:]))
    return fal


def preparar(ex):
    """{lengua: muchas pegadas falsas}"""
    T = [(l, v) for l in "BA" for v in range(VUELTAS)]
    F = list(ex.map(fabricar, T))
    return {l: [x for (m, _), f in zip(T, F) if m == l for x in f] for l in "BA"}


def diez(x):
    return sum(n for _, n in collections.Counter(x).most_common(10)) / len(x)


def papel(ps):
    a, b = collections.Counter(p for p, _ in ps), collections.Counter(s for _, s in ps)
    v = [abs(a[x] - b[x]) / (a[x] + b[x]) for x in sorted(set(a) | set(b)) if a[x] + b[x] >= 5]
    return statistics.mean(v) if v else 0.0


def piezas(ps, fal, rng, veces=VECES):
    m = {"diez primeras": lambda x: diez([a for a, _ in x]), "diez segundas": lambda x: diez([b for _, b in x]), "papel": papel}
    nul = [[fal[i] for i in rng.integers(len(fal), size=len(ps))] for _ in range(veces)]
    out = {"pegadas": len(ps)}
    for n, f in m.items():
        v, z = f(ps), [f(x) for x in nul]
        out.update({n: v, f"{n}, falsas": statistics.mean(z), f"p {n}": (1 + sum(y >= v - 1e-12 for y in z)) / (1 + veces)})
    return out


def control(a):
    l, tipo, r, n, fal = a
    rng, rs = np.random.default_rng([SEED, r, len(tipo)]), random.Random(f"{SEED} {l} {tipo} {r}")
    ps = [fal[i] for i in rng.integers(len(fal), size=n)]
    if tipo == "un tercio con cinco piezas":
        cinco = rs.sample(sorted({a for a, _ in fal}), 5)
        ps = [(rs.choice(cinco), b) if rs.random() < 1 / 3 else (a, b) for a, b in ps]
    return {"texto": f"Voynich {l}", "control": tipo, "repeticion": r, **piezas(ps, fal, rng, 300)}


def calibrar():
    with ProcessPoolExecutor(9) as ex:
        P = {l: (len(p122.pegadas(collections.Counter(w for _, L in p122.cargar(l) for w, _ in L))), fal) for l, fal in preparar(ex).items()}
        F = list(ex.map(control, [(l, t, r, *P[l]) for l in "BA" for t in ("nada", "un tercio con cinco piezas") for r in range(25)]))
    R = [{"texto": f"Voynich {l}", "control": t, "pegadas": (g := [f for f in F if f["texto"][-1] == l and f["control"] == t])[0]["pegadas"], **{f"detecta {k}": statistics.mean(f[f"p {k}"] < .01 for f in g) for k in ("diez primeras", "diez segundas", "papel")},
          "diez primeras": statistics.mean(f["diez primeras"] for f in g)} for l in "BA" for t in ("nada", "un tercio con cinco piezas")]
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(116, SELLO, __file__, correccion="Segundo sello. El primero (805cf3d) se paró al comprobar, antes de dar ningún resultado, porque el desplegable de las rosetas no tiene número de folio; ahora cuenta como f86. Nada más cambia, ni la predicción ni la regla.", motor_122_sha256=td.pog.sha(p122.__file__),
                 lo_ya_visto="Prueba 111: las pegadas son el 14 % de las únicas del B y el 12 % del A; las únicas en general abundan en los dos extremos de la línea. Prueba 122: la costura de las pegadas es como la de las falsas. No se ha mirado qué piezas son ni dónde están.",
                 regla="Hay regla de piezas en un texto si «diez primeras» o «diez segundas» da p < 0,005 (dos cuentas) y el acuerdo entre folios pares e impares da p < 0,01. Hay sitio propio si alguno de los cinco da p < 0,002.",
                 prediccion=["En el Voynich B hay regla de piezas: las primeras se concentran más que en las falsas, y pares e impares están de acuerdo.",
                             "Las pegadas no tienen sitio propio frente a las demás palabras únicas, ni en el B ni en el A.", "Las líneas con pegadas no están más cargadas que las de otras únicas (p >= 0,01)."])


def acuerdo(ps_par, ps_imp, fal, rng):
    from scipy.stats import rankdata
    out = {}
    for n, k in (("primeras", 0), ("segundas", 1)):
        F = collections.Counter(x[k] for x in fal)
        voc = [x for x, m in F.most_common(60)]
        tot = sum(F.values())
        r = lambda ps: np.array([(sum(y[k] == x for y in ps) + .5) / (F[x] / tot * len(ps) + .5) for x in voc])   # noqa: E731
        a, b = rankdata(r(ps_par)), rankdata(r(ps_imp))
        v = float(np.corrcoef(a, b)[0, 1])
        nul = [np.corrcoef(a, rng.permutation(b))[0, 1] for _ in range(VECES)]
        out.update({f"acuerdo {n}": v, f"p acuerdo {n}": (1 + sum(z >= v for z in nul)) / (1 + VECES)})
    return out


def analizar(a):
    l, fal = a
    ls = p122.cargar(l)
    c = collections.Counter(w for _, L in ls for w, _ in L)
    meta = [m for m, _ in td.con_separadores() if m.get("L") == l]
    peg, rng = p122.pegadas(c), np.random.default_rng([SEED, ord(l)])
    par = lambda f: int("".join(x for x in f if x.isdigit())[:3] or 86) % 2 == 0   # noqa: E731
    ps, pp, pi, U = [], [], [], []
    med = collections.defaultdict(list)
    for (f, L) in ls:
        med[f].append(sum(len(w) for w, _ in L))
    for (f, L), m in zip(ls, meta):
        n = len(L)
        for i, (w, s) in enumerate(L):
            if c[w] == 1:
                g = w in peg
                if g:
                    x = (w[:peg[w]], w[peg[w]:])
                    ps.append(x)
                    (pp if par(f) else pi).append(x)
                U.append((g, i == 0, i == n - 1, bool(m["ini"]), bool(m["fin"]), s == "-" or (i + 1 < n and L[i + 1][1] == "-"), sum(len(y) for y, _ in L) / statistics.median(med[f]), len(w)))
    A = {"texto": f"Voynich {l}", **piezas(ps, fal, rng), **acuerdo(pp, pi, fal, rng), "primeras más usadas": " ".join(f"{td.eva(x)}:{n}" for x, n in collections.Counter(a for a, _ in ps).most_common(12)),
         "segundas más usadas": " ".join(f"{td.eva(x)}:{n}" for x, n in collections.Counter(b for _, b in ps).most_common(12))}
    u = np.array(U, float)
    B, g = [], u[:, 0] == 1
    # las pegadas son más largas que las demás únicas: se baraja la etiqueta entre únicas del mismo largo
    largo = u[:, 7]
    for k, n in enumerate(("principio de línea", "final de línea", "primera línea del párrafo", "línea que cierra el párrafo", "junto a un dibujo", "letras de la línea entre la mediana de la página"), 1):
        v, nul = u[g, k].mean(), []
        for _ in range(VECES):
            z = np.zeros(len(u), bool)
            for x in np.unique(largo[g]):
                i = np.nonzero(largo == x)[0]
                z[rng.choice(i, int((g & (largo == x)).sum()), replace=False)] = True
            nul.append(u[z, k].mean())
        nul = np.array(nul)
        mas = (1 + (nul >= v - 1e-12).sum()) / (1 + VECES)
        menos = (1 + (nul <= v + 1e-12).sum()) / (1 + VECES)
        B.append({"texto": f"Voynich {l}", "sitio": n, "pegadas": float(v), "otras_unicas_del_mismo_largo": float(nul.mean()), "p_dos_colas": float(min(1, 2 * min(mas, menos))), "p_mas": float(mas)})
    return A, B


def comprobar():
    d = td.abrir(SELLO, __file__)
    with ProcessPoolExecutor(9) as ex:
        X = list(ex.map(analizar, preparar(ex).items()))
    td.pog.escribir(f"{NOMBRE}.csv", [a for a, _ in X])
    td.pog.escribir(f"{NOMBRE}_sitio.csv", [f for _, b in X for f in b])
    td.mostrar([a for a, _ in X] + [f for _, b in X for f in b])
    print(d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
