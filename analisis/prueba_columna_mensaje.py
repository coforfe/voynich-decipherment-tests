"""Prueba 69: ¿ES UN MENSAJE LA COLUMNA DE INICIALES? (DESCIFRADO POR SUSTITUCIÓN CON TRIGRAMAS)

Las pruebas 39 y 57 midieron la columna de iniciales con información mutua y con modelos de Markov: no hay nada más
allá de las parejas de líneas seguidas. Aquí se hace la prueba más directa: leer la columna de iniciales (de arriba
abajo, párrafo tras párrafo, en el orden del manuscrito) como un texto cifrado por sustitución simple y descifrarlo
con cada una de las 26 lenguas de referencia del proyecto.

Un solver que use solo parejas de letras (bigramas) no puede ir más allá de la tabla de parejas, que ya se conoce. Por
eso el solver puntúa con TRIGRAMAS de letras de cada lengua: un mensaje real tiene estructura de tres en tres que una
cadena de Markov de las parejas no tiene. Para cada lengua:
  - se descifra la columna real (Currier A y B por separado) y se anota la puntuación (log-probabilidad media por
    signo con el modelo de trigramas de esa lengua, tras el mejor descifrado);
  - se descifran 10 columnas sustitutas, generadas con una cadena de Markov de primer orden con las mismas parejas
    que la columna real (mismo largo); z = (real - media de las sustitutas) / sd;
  - control positivo: un trozo de la propia lengua del mismo largo (letras seguidas, sin espacios), cifrado con una
    sustitución al azar, frente a sus 10 sustitutas de Markov: mide si con ese largo el método ve un mensaje.
Solver: ascenso de colina sobre la clave (signo → letra, sin repetir letra), 8 arranques de 6000 pasos; el modelo de
la lengua sale de su texto sin el trozo del control positivo.

Uso:  python3 -I analisis/prueba_columna_mensaje.py <carpeta_proyecto>
"""
import collections
import csv
import random
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_alternancia_iniciales as pai  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261269
SUSTITUTAS = 10
ARRANQUES = 8
PASOS = 6000


def columna(lengua):
    return [L[0][0] for m, L in pai.pcl.todas if m.get("L") == lengua and L]


def letras_de(nombre, fichero, desde):
    pal = [w for w in (pai.pn.limpiar(w) for w in pai.h3.leer_texto(fichero, desde)) if w]
    return [c for w in pal for c in w if c.isalpha()]


def modelo(letras):
    alfa = sorted(set(letras))
    ix = {c: i for i, c in enumerate(alfa)}
    V = len(alfa)
    n3 = np.full((V, V, V), 0.5)
    for a, b, c in zip(letras, letras[1:], letras[2:]):
        n3[ix[a], ix[b], ix[c]] += 1
    return alfa, np.log(n3 / n3.sum(2, keepdims=True))


def resolver(cad, LP3, rs):
    simb = [c for c, _ in collections.Counter(cad).most_common()]
    k, V = len(simb), LP3.shape[0]
    if k > V:
        return float("nan")
    ix = {c: i for i, c in enumerate(simb)}
    tri = collections.Counter((ix[a], ix[b], ix[c]) for a, b, c in zip(cad, cad[1:], cad[2:]))
    T = np.array(list(tri.keys()))
    W = np.array(list(tri.values()), float)
    N = W.sum()
    mejor = -np.inf
    for _ in range(ARRANQUES):
        letras = list(range(V))
        rs.shuffle(letras)
        m, libres = np.array(letras[:k]), letras[k:]
        g = (W * LP3[m[T[:, 0]], m[T[:, 1]], m[T[:, 2]]]).sum()
        for _ in range(PASOS):
            m2, libres2 = m.copy(), libres
            i = rs.randrange(k)
            if libres and rs.random() < 0.3:
                j = rs.randrange(len(libres))
                m2[i] = libres[j]
                libres2 = libres[:j] + [int(m[i])] + libres[j + 1:]
            else:
                j = rs.randrange(k)
                m2[i], m2[j] = m[j], m[i]
            g2 = (W * LP3[m2[T[:, 0]], m2[T[:, 1]], m2[T[:, 2]]]).sum()
            if g2 >= g:
                m, g, libres = m2, g2, libres2
        mejor = max(mejor, g)
    return mejor / N


def markov(cad, rs):
    """Cadena de primer orden con las mismas parejas (y el mismo largo) que cad."""
    sig = collections.defaultdict(list)
    for a, b in zip(cad, cad[1:]):
        sig[a].append(b)
    out = [cad[0]]
    while len(out) < len(cad):
        op = sig.get(out[-1]) or cad
        out.append(rs.choice(op))
    return out


def comparar(cad, LP3, rs):
    real = resolver(cad, LP3, rs)
    sus = [resolver(markov(cad, rs), LP3, rs) for _ in range(SUSTITUTAS)]
    mu, sd = statistics.mean(sus), statistics.stdev(sus)
    return real, mu, sd, (real - mu) / sd if sd else float("nan")


def main():
    pai.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    col = {x: columna(x) for x in "AB"}
    largo = max(len(c) for c in col.values())
    filas = []
    for nombre, fichero, desde in pai.pe.REALES:
        letras = letras_de(nombre, fichero, desde)
        if len(letras) < largo + 20000:
            print("corto:", nombre, len(letras), flush=True)
            continue
        trozo, resto = letras[-largo:], letras[:-largo]
        alfa, LP3 = modelo(resto)
        clave = dict(zip(alfa, rs.sample(range(1000, 1000 + len(alfa)), len(alfa))))
        cifrado = [clave[c] for c in trozo if c in clave]
        f = {"lengua": nombre, "letras_modelo": len(resto), "alfabeto": len(alfa)}
        for cod, cad in (("A", col["A"]), ("B", col["B"]), ("control", cifrado[:len(col["B"])])):
            real, mu, sd, z = comparar(cad, LP3, rs)
            f.update({f"{cod}_real": real, f"{cod}_sustitutas_media": mu, f"{cod}_sustitutas_sd": sd, f"{cod}_z": z})
        filas.append(f)
        print(f"{nombre:32} alfabeto {len(alfa):2}  A z {f['A_z']:+5.1f}  B z {f['B_z']:+5.1f}  control z {f['control_z']:+6.1f}"
              f"  (A {f['A_real']:.3f} vs {f['A_sustitutas_media']:.3f})", flush=True)
    with (RES / "prueba_columna_mensaje.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("símbolos en la columna:", {x: len(set(c)) for x, c in col.items()}, "largo:", {x: len(c) for x, c in col.items()})


if __name__ == "__main__":
    main()
    print("FIN")
