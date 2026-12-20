"""Comprobación de las pruebas 10 y 11: ¿la agrupación de palabras parecidas del hebreo (y del árabe) se
debe a los prefijos?

En hebreo, «y», «el», «a», «en»… son letras pegadas al principio de la palabra (ו, ה, ל, ב), así
que la misma palabra aparece cerca con y sin prefijo (hwa / whwa) y cuenta como «palabra parecida».
Aquí se repite la medida de la prueba 3 (proporción de palabras con otra a distancia de edición 1
entre las 10 anteriores, dividida por la del texto barajado) y después sin contar los pares que
solo difieren en una letra añadida al principio. Primeras 10.000 palabras; 3 barajados.

Añadido en la prueba 11 (árabe): la misma medida sin prefijos, pero contando solo palabras de 4 o
más letras, para dejar fuera las palabras gramaticales cortas que se diferencian en una letra
(árabe mn / an / on, «de» / «que» / «sobre»). Va después de las otras dos con el mismo generador,
así que no cambia sus valores.

Añadido en la prueba 15 (turco anatolio): el turco no tiene prefijos, sino sufijos, así que la misma palabra
aparece cerca con terminaciones distintas. Última medida, con 4+ letras y sin los pares que difieren en una letra
añadida al principio ni en la última letra (añadida o cambiada). Se calcula después de las demás con el mismo
generador, así que no cambia sus valores; los textos turcos van al final.

Uso:  python3 -I analisis/prueba_hebreo_prefijos.py <carpeta_proyecto>
Escribe resultados/prueba_hebreo_prefijos.csv. Semilla 20261218.
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hipotesis_sin_significado as h  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
SEED = 20261218
N, VENTANA, BARAJADOS = 10000, 10, 3


def es_prefijo(a, b):
    return (len(a) == len(b) + 1 and a[1:] == b) or (len(b) == len(a) + 1 and b[1:] == a)


def es_final(a, b):
    return (len(a) == len(b) + 1 and a[:-1] == b) or (len(b) == len(a) + 1 and b[:-1] == a) or (
        len(a) == len(b) and a[:-1] == b[:-1])


def proporcion(pal, sin_prefijos, minimo=1, sin_finales=False):
    return sum(len(pal[i]) >= minimo and
               any(len(pal[j]) >= minimo and h.dist1(pal[i], pal[j]) and not (sin_prefijos and es_prefijo(pal[i], pal[j]))
                   and not (sin_finales and es_final(pal[i], pal[j]))
                   for j in range(max(0, i - VENTANA), i)) for i in range(len(pal))) / len(pal)


def medir(pal, sin_prefijos, rs, minimo=1, sin_finales=False):
    pal = pal[:N]
    base = []
    for _ in range(BARAJADOS):
        s = pal[:]
        rs.shuffle(s)
        base.append(proporcion(s, sin_prefijos, minimo, sin_finales))
    p = proporcion(pal, sin_prefijos, minimo, sin_finales)
    return p, p / (sum(base) / len(base))


TEXTOS = {
    "Voynich B (real)": [w for L in h.lineas_voynich("B") for w in L],
    "Voynich A (real)": [w for L in h.lineas_voynich("A") for w in L],
    "Hebreo (Albo, 1425)": h.leer_texto("../derivados/albo_ikkarim_texto.txt", ["lmh", "vhyth", "hhcljh"]),
    "Hebreo (Nissim de Gerona, s. XIV)": h.leer_texto("../derivados/ran_derashot_texto.txt", ["bravyt", "bra", "alqym"]),
    "Italiano (Manzoni)": h.leer_texto("pg45334_it_promessi_sposi.txt", ["quel", "ramo", "del"]),
    # árabe medieval (prueba 11), añadido al final; cada texto se baraja con su propia semilla
    "Árabe (Ibn Battuta, 1355)": h.leer_texto("../derivados/ibnbattuta_rihla_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "uyla"]),
    "Árabe (Ibn al-Baytar, h. 1240)": h.leer_texto("../derivados/ibnbaytar_jami_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "alhmd"]),
    # turco anatolio antiguo (prueba 15), añadido al final
    "Turco anatolio (Dede Korkut, s. XV)": h.leer_texto("../derivados/dede_korkut_texto.txt", ["hanqm", "hey", "bir", "gun"]),
    "Turco anatolio en verso (Ahmedî y S. Çelebi, 1390-1409)": h.leer_texto("../derivados/turco_verso_texto.txt", ["zikr", "i", "bismillahi", "rahmani"]),
}
filas = []
for nombre, pal in TEXTOS.items():
    rs = random.Random(SEED)
    p1, r1 = medir(pal, False, rs)
    p2, r2 = medir(pal, True, rs)
    p3, r3 = medir(pal, True, rs, minimo=4)      # añadido en la prueba 11: solo palabras de 4+ letras
    p4, r4 = medir(pal, True, rs, minimo=4, sin_finales=True)   # añadido en la prueba 15: tampoco finales
    filas.append({"texto": nombre, "prop_todos": round(p1, 4), "razon_todos": round(r1, 3),
                  "prop_sin_prefijos": round(p2, 4), "razon_sin_prefijos": round(r2, 3),
                  "prop_largas": round(p3, 4), "razon_largas": round(r3, 3),
                  "prop_sin_extremos": round(p4, 4), "razon_sin_extremos": round(r4, 3)})
    print(filas[-1], flush=True)
with (ROOT / "resultados" / "prueba_hebreo_prefijos.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
