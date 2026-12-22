"""Prueba 109, ANÁLISIS AÑADIDO TRAS VER EL RESULTADO (no es una comprobación registrada).

En los textos reales la última palabra del párrafo es más larga y, casi siempre, más rara; en el Voynich también, y en los escribas sin mensaje no.
1. ¿Es más larga solo por ser más rara? Largo frente a palabras de en medio del mismo tramo de frecuencia (1 vez, 2 a 9, 10 o más).
2. ¿Es cosa del final del párrafo o de cualquier final de línea? Las mismas cuentas con la última palabra de las líneas que siguen.
3. ¿Es solo la última palabra? Lo mismo con la penúltima y la antepenúltima de la línea de cierre.

Uso:  python3 -I analisis/prueba_cierre_lenguas_adicional.py <carpeta_proyecto>
"""
import collections
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cierre_lenguas as p109  # noqa: E402

VECES = 3000


def casos(ls):
    pag, out = collections.OrderedDict(), collections.defaultdict(list)
    for p, i, f, L in ls:
        pag.setdefault(p, []).append((i, f, L))
    for x in pag.values():
        sigue = [L for i, f, L in x if not f and not i and len(L) >= 3]
        if len(sigue) < 4:
            continue
        med = statistics.median(sum(map(len, L)) + len(L) - 1 for L in sigue)
        for i, f, L in x:
            if i:
                continue
            corta = f and sum(map(len, L)) + len(L) - 1 < p109.CORTA * med
            for nom, k in ((("última del párrafo", len(L) - 1), ("penúltima", len(L) - 2), ("antepenúltima", len(L) - 3)) if corta else (("última de línea que sigue", len(L) - 1),) if not f else ()):
                if k < 0:
                    continue
                m = [y[k] for y in sigue if k < len(y) - 1 and y is not L]
                if nom == "última de línea que sigue":       # casi ninguna línea tiene palabras de en medio en ese sitio: valen todas las de en medio de la página
                    m = [w for y in sigue for w in y[1:-1]]
                if len(m) >= 3:
                    out[nom].append((L[k], m))
    return out


def uno(a):
    k, nom = a
    ls = p109.cargar(nom)
    frec = collections.Counter(w for x in ls for w in x[3])
    tramo = lambda w: 0 if frec[w] == 1 else 1 if frec[w] < 10 else 2   # noqa: E731
    out, rng = [], np.random.default_rng([p109.SEED, 77, k])
    for caso, cc in casos(ls).items():
        rara = [np.array([frec[w] == 1 for w in m], float) for _, m in cc]
        lar = [np.array([len(w) for w in m], float) for _, m in cc]
        caja = collections.defaultdict(list)
        for _, m in cc:
            for w in m:
                caja[tramo(w)].append(len(w))
        igual = [np.array(caja[tramo(w)] or [len(w)], float) for w, _ in cc]
        f = {"texto": nom, "caso": caso, "casos": len(cc)}
        for n, v, e in (("rara", statistics.mean(frec[w] == 1 for w, _ in cc), rara), ("larga", statistics.mean(len(w) for w, _ in cc), lar), ("larga, misma frecuencia", statistics.mean(len(w) for w, _ in cc), igual)):
            nul = np.mean([x[rng.integers(len(x), size=VECES)] for x in e], 0)
            f.update({n: v, f"{n}: en medio": float(np.mean([x.mean() for x in e])), f"p {n}": float((1 + (nul >= v - 1e-12).sum()) / (1 + VECES))})
        out.append(f)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as ex:
        filas = [f for ff in ex.map(uno, enumerate(["Voynich B", "Voynich A"] + p109.NOMBRES)) for f in ff]
    p109.pog.escribir("prueba_cierre_lenguas_adicional.csv", filas)
    for f in filas:
        print(f"{f['texto'][:30]:30} {f['caso']:26} {f['casos']:5} rara {f['rara']:.2f}/{f['rara: en medio']:.2f} p{f['p rara']:.3f}  larga {f['larga']:.2f}/{f['larga: en medio']:.2f} p{f['p larga']:.3f}  "
              f"igual frec {f['larga, misma frecuencia: en medio']:.2f} p{f['p larga, misma frecuencia']:.3f}")
