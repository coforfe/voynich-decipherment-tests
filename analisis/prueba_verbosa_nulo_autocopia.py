"""Comprobación de las pruebas 10 a 12: ¿el exceso del Voynich sobre el «Voynich falso» en el
descifrado verboso se debe a sus repeticiones y no a un contenido?

El «Voynich falso» de la prueba 2 es una cadena de Markov de letras: imita las letras del Voynich,
pero no repite palabras enteras como él. Si un texto sin significado que SÍ repite como el Voynich
(la autocopia mejorada G4 de la prueba 5, calibrada con su vocabulario, longitud, repeticiones y
palabras únicas) obtiene en el descifrado lo mismo que el Voynich, el exceso no indica lengua.

Se usa el mismo código de hipotesis_verbosa.py (se ejecuta su parte de definiciones, sin el
experimento) con 4 réplicas de G4 como nulo, para el árabe, el hebreo, el catalán (prueba 12), el norte de Italia (prueba 13), el arco
alpino (prueba 14) y el turco anatolio antiguo (prueba 15), con tres semillas.

Uso:  python3 -I analisis/prueba_verbosa_nulo_autocopia.py <carpeta_proyecto>
"""
import csv
import random
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
LENGUAS_PRUEBA = ["arabe_medieval", "hebreo_medieval", "catalan_medieval",   # catalán: prueba 12; norte de Italia: 13
                  "norte_italia_medieval", "aleman_alpino", "romanche_alpino",   # arco alpino: prueba 14
                  "turco_anatolio"]   # prueba 15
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

vms = hv["leer_voynich"]()
filas = []
t0 = time.time()
for semilla in SEMILLAS:
    rs = random.Random(semilla)
    textos = {"Voynich A": vms["A"], "Voynich B": vms["B"][:N]}
    for i in range(4):
        t, _ = ha["autocopia"](N, random.Random(semilla + 100 + i), **G4)
        textos[f"Nulo autocopia G4 {i + 1}"] = t
    for lengua in LENGUAS_PRUEBA:
        entreno, _ = hv["LENGUAS"][lengua]
        LP3 = hv["modelo_trigramas"](entreno)
        f1 = hv["collections"].Counter(c for w in entreno for c in w)
        np = hv["np"]
        P1 = np.array([0] + [f1[c] + 1 for c in hv["ALFA"][1:]], float)
        P1 = P1 / P1[1:].sum()
        vocab = set(entreno)
        for nombre, txt in textos.items():
            mejor = (-1, None)
            for nm in hv["MERGES"]:
                segs = hv["bpe"](txt, nm)
                clave, _ = hv["resolver_homofono"](segs, LP3, P1, rs)
                dec = ["".join(clave[u] for u in w) for w in segs]
                pct, _ = hv["aciertos"](dec, vocab)
                mejor = max(mejor, (pct, nm))
            filas.append({"semilla": semilla, "lengua": lengua, "texto": nombre,
                          "mejor_pct_diccionario": round(mejor[0], 2), "uniones_bpe": mejor[1]})
            print(f"[{time.time() - t0:5.0f}s] {semilla} {lengua:16} {nombre:22} {mejor[0]:5.1f}% (bpe={mejor[1]})",
                  flush=True)

with (ROOT / "resultados" / "prueba_verbosa_nulo_autocopia.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
