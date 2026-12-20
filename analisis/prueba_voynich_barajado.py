"""Prueba 16: el Voynich con las palabras barajadas, descifrado con el modelo turco.

En la prueba 15, el Voynich A y B superaron a todos los textos sin significado, pero solo con cadenas de tres letras.
Esos textos sin significado (Voynich falso de Markov, autocopia G4) se inventan las palabras. Aquí el testigo sin
mensaje conserva exactamente las palabras del Voynich y su frecuencia, y solo destruye su orden: se barajan las
palabras de cada texto (4 réplicas por semilla).

- Si el Voynich barajado acierta lo mismo, el exceso de la prueba 15 viene de la forma de las palabras, no de la
  secuencia.
- Si acierta claramente menos, la secuencia aporta algo.

El método de descifrado solo ve el orden de las palabras a través de los trigramas que cruzan el espacio (última
unidad de una palabra, espacio, primera de la siguiente). Por eso se mide también algo que depende directamente del
orden: el porcentaje de pares de palabras seguidas del descifrado (ambas de 3+ letras) que aparecen como par seguido en
el texto turco de entrenamiento. En el control (turco real cifrado) debe ser alto; en un texto sin frases, bajo.

Mismo código, textos, semillas y regla de mejor segmentación que prueba_turco_aciertos.py. Usa hipotesis_verbosa.py
sin cambiarlo (se ejecutan sus definiciones).

Prueba 20 (2026-12-20): el mismo experimento con otros modelos de lengua, pasando la lengua como segundo argumento
(arabe_medieval, aleman_alpino, catalan_medieval). Las columnas «pct_pares_turcos» y «pares_largos_turcos» miden
entonces los pares seguidos que existen en el texto de entrenamiento de ESA lengua (se conserva el nombre de columna).

Uso:  python3 -I analisis/prueba_voynich_barajado.py <carpeta_proyecto> [lengua]
Escribe resultados/prueba_voynich_barajado[_lengua].csv y resultados/prueba_voynich_barajado[_lengua]_ejemplos.json
(sin sufijo para el turco, la prueba 16).
"""
import collections
import csv
import json
import random
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
LENGUA = sys.argv[2] if len(sys.argv) > 2 else "turco_anatolio"
SUFIJO = "" if LENGUA == "turco_anatolio" else f"_{LENGUA}"
SEMILLAS = [20261210, 20261216, 20261217]
REPLICAS = 4


def definiciones(fichero, marca, argv):
    """Ejecuta un script del proyecto hasta la línea `marca` y devuelve su espacio de nombres."""
    src = (AQUI / fichero).read_text(encoding="utf-8")
    sys.argv = argv
    ns = {"__name__": "definiciones", "__file__": str(AQUI / fichero)}
    exec(compile(src[:src.index(marca)], fichero, "exec"), ns)
    return ns


hv = definiciones("hipotesis_verbosa.py", "# Experimento", ["x", str(ROOT), LENGUA])
N = hv["N_PRUEBA"]
np = hv["np"]

vms = hv["leer_voynich"]()
entreno, prueba = hv["LENGUAS"][LENGUA]
frec = collections.Counter(entreno)
pares_entreno = set(zip(entreno, entreno[1:]))


def medir(dec, minimo):
    """% de palabras de 3+ letras en el diccionario, por longitud, y % de pares seguidos que existen en turco."""
    largas = [w for w in dec if len(w) >= 3]
    ok = [w for w in largas if frec.get(w, 0) >= minimo]
    t = max(1, len(largas))
    pares = [(a, b) for a, b in zip(dec, dec[1:]) if len(a) >= 3 and len(b) >= 3]
    en_turco = [p for p in pares if p in pares_entreno]
    return {"pct": 100 * len(ok) / t,
            "pct_3": 100 * sum(len(w) == 3 for w in ok) / t,
            "pct_4": 100 * sum(len(w) == 4 for w in ok) / t,
            "pct_5mas": 100 * sum(len(w) >= 5 for w in ok) / t,
            "pct_pares_turcos": 100 * len(en_turco) / max(1, len(pares)),
            "pares_largos_turcos": sum(len(a) >= 4 and len(b) >= 4 for a, b in en_turco)}, en_turco


plano = [(a, b) for a, b in zip(prueba[:N], prueba[1:N]) if len(a) >= 3 and len(b) >= 3]
filas = []
ejemplos = {"_referencia": {"pct_pares_turcos_texto_sin_cifrar": round(100 * sum(x in pares_entreno for x in plano) / len(plano), 2)}}
t0 = time.time()
LP3 = hv["modelo_trigramas"](entreno)
f1 = collections.Counter(c for w in entreno for c in w)
P1 = np.array([0] + [f1[c] + 1 for c in hv["ALFA"][1:]], float)
P1 = P1 / P1[1:].sum()
for semilla in SEMILLAS:
    rs = random.Random(semilla)
    base = {"Voynich A": list(vms["A"]), "Voynich B": list(vms["B"][:N])}
    for _ in range(4):   # mismo consumo de `rs` que prueba_turco_aciertos.py: control, A y B salen idénticos
        hv["markov_nulo"](vms["B"], N, rs)
    textos = {"Control: texto real cifrado": hv["cifrar"](prueba[:N], hv["codigo_verboso"](entreno, rs), rs), **base}
    for nombre in ("Voynich A", "Voynich B"):
        for i in range(REPLICAS):
            barajado = list(base[nombre])
            random.Random(semilla + 300 + 10 * (nombre == "Voynich B") + i).shuffle(barajado)
            textos[f"{nombre} barajado {i + 1}"] = barajado
    for nombre, txt in textos.items():
        mejor = {1: (-1, None, None, None), 2: (-1, None, None, None)}
        for nm in hv["MERGES"]:
            segs = hv["bpe"](txt, nm)
            clave, _ = hv["resolver_homofono"](segs, LP3, P1, rs)
            dec = ["".join(clave[u] for u in w) for w in segs]
            for minimo in (1, 2):
                d, pares = medir(dec, minimo)
                if d["pct"] > mejor[minimo][0]:
                    mejor[minimo] = (d["pct"], nm, d, (pares, dec[:40]))
        for minimo, etiqueta in ((1, "todas"), (2, "estricto")):
            _, nm, d, (pares, inicio) = mejor[minimo]
            filas.append({"semilla": semilla, "texto": nombre, "diccionario": etiqueta, "uniones_bpe": nm,
                          **{k: round(v, 2) for k, v in d.items()}})
            if etiqueta == "todas":
                ejemplos[f"{semilla} | {nombre}"] = {
                    "inicio_descifrado": " ".join(inicio),
                    "pares_turcos_mas_frecuentes": [" ".join(p) + f" ({c})"
                                                    for p, c in collections.Counter(pares).most_common(15)]}
        f = filas[-2]
        print(f"[{time.time() - t0:5.0f}s] {semilla} {nombre:28} todas {f['pct']:5.1f} (3: {f['pct_3']:4.1f}, "
              f"5+: {f['pct_5mas']:3.1f}) | estricto {filas[-1]['pct']:5.1f} | pares turcos {f['pct_pares_turcos']:4.1f} %",
              flush=True)

with (ROOT / "resultados" / f"prueba_voynich_barajado{SUFIJO}.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
(ROOT / "resultados" / f"prueba_voynich_barajado{SUFIJO}_ejemplos.json").write_text(
    json.dumps(ejemplos, ensure_ascii=False, indent=1), encoding="utf-8")
