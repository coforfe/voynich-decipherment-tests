"""Comprobación de la prueba 14: ¿el exceso del Voynich con el modelo alemánico se debe a restos de OCR?

En el descifrado verboso, el diccionario es el conjunto de todas las palabras del texto de entrenamiento, aunque
aparezcan una sola vez. En un texto de OCR eso incluye fragmentos de tres letras que no son palabras («een», «ern»),
y los aciertos del Voynich con el alemánico son sobre todo palabras de tres letras. Aquí se repite el descifrado,
en una misma ejecución y con los mismos textos, contando los aciertos con dos diccionarios: el de siempre y uno
estricto (solo palabras que aparecen al menos dos veces en el entrenamiento). Textos: control cifrado, 4 Voynich
falsos (Markov), 4 autocopias sin significado (G4, prueba 5), Voynich A y B; tres semillas; mejor de las cinco
segmentaciones para cada diccionario por separado.

Usa el código de hipotesis_verbosa.py y hipotesis_autocopia.py sin cambiarlo (se ejecutan sus definiciones).

Uso:  python3 -I analisis/prueba_alpino_diccionario_estricto.py <carpeta_proyecto> [lenguas]

Con [lenguas] (separadas por comas; añadido en la prueba 15, p. ej. «turco_anatolio») se hace lo mismo con esos
modelos y se escribe resultados/prueba_diccionario_estricto_<lenguas>.csv; sin él, todo queda como en la prueba 14.
"""
import collections
import csv
import random
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
LENGUAS_PRUEBA = ["aleman_alpino", "romanche_alpino"] if len(sys.argv) <= 2 else sys.argv[2].split(",")
SALIDA = ("prueba_alpino_diccionario_estricto.csv" if len(sys.argv) <= 2
          else f"prueba_diccionario_estricto_{sys.argv[2].replace(',', '-')}.csv")
SEMILLAS = [20261210, 20261216, 20261217]


def definiciones(fichero, marca, argv):
    """Ejecuta un script del proyecto hasta la línea `marca` y devuelve su espacio de nombres."""
    src = (AQUI / fichero).read_text(encoding="utf-8")
    sys.argv = argv
    ns = {"__name__": "definiciones", "__file__": str(AQUI / fichero)}
    exec(compile(src[:src.index(marca)], fichero, "exec"), ns)
    return ns


hv = definiciones("hipotesis_verbosa.py", "# Experimento", ["x", str(ROOT), ",".join(LENGUAS_PRUEBA)])
ha = definiciones("hipotesis_autocopia.py", "# Calibración", ["x", str(ROOT)])
G4 = dict(p_nueva=0.45, p_exacta=0.85, p_local=0.3, p_linea=0.0, ventana=300, p_ini=0.5)  # prueba 5
N = hv["N_PRUEBA"]
np = hv["np"]

vms = hv["leer_voynich"]()
filas = []
t0 = time.time()
for semilla in SEMILLAS:
    rs = random.Random(semilla)
    base = {"Voynich A": vms["A"], "Voynich B": vms["B"][:N]}
    for i in range(4):
        base[f"Voynich falso {i + 1}"] = hv["markov_nulo"](vms["B"], N, rs)
    for i in range(4):
        base[f"Autocopia G4 {i + 1}"] = ha["autocopia"](N, random.Random(semilla + 100 + i), **G4)[0]
    for lengua in LENGUAS_PRUEBA:
        entreno, prueba = hv["LENGUAS"][lengua]
        LP3 = hv["modelo_trigramas"](entreno)
        f1 = collections.Counter(c for w in entreno for c in w)
        P1 = np.array([0] + [f1[c] + 1 for c in hv["ALFA"][1:]], float)
        P1 = P1 / P1[1:].sum()
        frec = collections.Counter(entreno)
        dics = {"todas": set(frec), "estricto": {w for w, c in frec.items() if c >= 2}}
        plano = prueba[:N]
        textos = {"Control: texto real cifrado": hv["cifrar"](plano, hv["codigo_verboso"](entreno, rs), rs), **base}
        for nombre, txt in textos.items():
            mejor = {k: (-1, None) for k in dics}
            for nm in hv["MERGES"]:
                segs = hv["bpe"](txt, nm)
                clave, _ = hv["resolver_homofono"](segs, LP3, P1, rs)
                dec = ["".join(clave[u] for u in w) for w in segs]
                for k, voc in dics.items():
                    mejor[k] = max(mejor[k], (hv["aciertos"](dec, voc)[0], nm))
            filas.append({"semilla": semilla, "lengua": lengua, "texto": nombre,
                          "pct_dicc_todas": round(mejor["todas"][0], 2), "bpe_todas": mejor["todas"][1],
                          "pct_dicc_estricto": round(mejor["estricto"][0], 2), "bpe_estricto": mejor["estricto"][1]})
            print(f"[{time.time() - t0:5.0f}s] {semilla} {lengua:16} {nombre:28} todas {mejor['todas'][0]:5.1f}% "
                  f"estricto {mejor['estricto'][0]:5.1f}%", flush=True)

with (ROOT / "resultados" / SALIDA).open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
