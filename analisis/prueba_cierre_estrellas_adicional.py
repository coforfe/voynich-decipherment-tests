"""Prueba 108, ANÁLISIS AÑADIDO TRAS VER EL RESULTADO (no es una comprobación registrada).

Las palabras que cierran párrafo se distinguen de las de en medio en las tres partes del libro, y se parecen algo más a las etiquetas.
1. ¿Es cosa del cierre o de cualquier final de línea? Las mismas cuentas con las palabras de borde de líneas que siguen.
2. ¿Se parecen a las etiquetas solo por ser palabras raras? Nota comparada entre palabras que salen lo mismo en el libro (una vez; de 2 a 9;
   10 o más), sorteando la palabra de en medio del mismo tramo.
3. Sin las palabras acabadas en «m».
4. Qué primeros signos y qué largos tienen de más los cierres; parte de palabras únicas.

Uso:  python3 -I analisis/prueba_cierre_estrellas_adicional.py <carpeta_proyecto>
"""
import collections
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cierre_estrellas as pce  # noqa: E402

FREC = collections.Counter(w for _, L in pce.pcl.todas for w in L)
VECES = 5000


def tramo(w):
    return 0 if FREC[w] == 1 else 1 if FREC[w] < 10 else 2


def nota_por_tramos(M, ws, medios, rng):
    """Nota media de ws frente a palabras de en medio del mismo tramo de frecuencia (de todo el grupo si en su sitio no hay)."""
    todas = [[w for m in medios for w in m if tramo(w) == k] for k in range(3)]
    pares = [(M.nota(w), [M.nota(x) for x in todas[tramo(w)]]) for w in ws]
    v = statistics.mean(a for a, _ in pares)
    n = np.mean([rng.choice(b, VECES) for _, b in pares], axis=0)
    return v, float(n.mean()), float(min(1, 2 * min((n >= v).mean(), (n <= v).mean()) + 1 / VECES))


def grupo(a):
    k, nom = a
    rng = np.random.default_rng([pce.SEED, 900, k])
    cc = pce.cierres(pce.GRUPOS[nom])
    M = pce.Medidor(cc, rng).preparar(VECES)
    medios = [c["medio"] for c in M.cortas]
    casos = {"cierres cortos": [c["w"] for c in M.cortas]}
    bordes = [c["borde"] for c in M.cortas]
    casos["borde de líneas que siguen"] = [b[rng.integers(len(b))] for b in bordes]
    out = []
    for caso, ws in casos.items():
        v, p = M.medir(ws)
        f = {"grupo": nom, "caso": caso, "palabras": len(ws), **{f"p {x}": p[x] for x in p}, "nota etiqueta": v["etiqueta"], "nota en medio": float(M.nul["etiqueta"].mean())}
        a_, b_, c_ = nota_por_tramos(M, ws, medios, rng)
        f.update({"nota en medio, misma frecuencia": b_, "p misma frecuencia": c_})
        sm = [w for w in ws if w[-1] != "m"]
        a_, b_, c_ = nota_por_tramos(M, sm, medios, rng)
        f.update({"nota sin m": a_, "nota en medio sin m, misma frecuencia": b_, "p sin m, misma frecuencia": c_})
        f["únicas en el libro (%)"] = 100 * statistics.mean(FREC[w] == 1 for w in ws)
        f["únicas en medio (%)"] = 100 * statistics.mean(statistics.mean(FREC[w] == 1 for w in m) for m in medios)
        f["largo"] = statistics.mean(map(len, ws))
        f["largo en medio"] = statistics.mean(statistics.mean(map(len, m)) for m in medios)
        for s in "oqscdaly":
            f[f"empieza por {s} (%)"] = 100 * statistics.mean(w[0] == s for w in ws)
            f[f"en medio empieza por {s} (%)"] = 100 * M.esp["primer signo"][s] / len(medios)
        out.append(f)
    return out


def main():
    with ProcessPoolExecutor(3) as ex:
        filas = [f for ff in ex.map(grupo, enumerate(pce.GRUPOS)) for f in ff]
    pce.pog.escribir("prueba_cierre_estrellas_adicional.csv", filas)
    for f in filas:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()}, "\n")


if __name__ == "__main__":
    main()
