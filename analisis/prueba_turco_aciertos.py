"""Comprobación de la prueba 15: ¿de dónde sale el exceso del Voynich con el modelo turco?

Con el modelo turco, el Voynich A y B superan a la autocopia sin significado (G4) en las tres semillas, también con
el diccionario estricto. Aquí se repite el descifrado (mismo código, mismos textos y semillas que la comprobación con
diccionario estricto) y se separan los aciertos por longitud de palabra: 3 letras, 4 letras y 5 o más. Si el exceso
está solo en palabras de 3 letras, lo explica la forma de las palabras; si aparece en palabras largas, sería más
difícil de explicar sin una lengua. Se cuentan también las palabras largas distintas acertadas y si se repiten las
mismas en las tres semillas.

Usa el código de hipotesis_verbosa.py y hipotesis_autocopia.py sin cambiarlo (se ejecutan sus definiciones).

Uso:  python3 -I analisis/prueba_turco_aciertos.py <carpeta_proyecto>
Escribe resultados/prueba_turco_aciertos.csv y resultados/prueba_turco_aciertos_palabras.json.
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
LENGUA = "turco_anatolio"
SEMILLAS = [20261210, 20261216, 20261217]


def definiciones(fichero, marca, argv):
    """Ejecuta un script del proyecto hasta la línea `marca` y devuelve su espacio de nombres."""
    src = (AQUI / fichero).read_text(encoding="utf-8")
    sys.argv = argv
    ns = {"__name__": "definiciones", "__file__": str(AQUI / fichero)}
    exec(compile(src[:src.index(marca)], fichero, "exec"), ns)
    return ns


hv = definiciones("hipotesis_verbosa.py", "# Experimento", ["x", str(ROOT), LENGUA])
ha = definiciones("hipotesis_autocopia.py", "# Calibración", ["x", str(ROOT)])
G4 = dict(p_nueva=0.45, p_exacta=0.85, p_local=0.3, p_linea=0.0, ventana=300, p_ini=0.5)  # prueba 5
N = hv["N_PRUEBA"]
np = hv["np"]


def desglose(dec, frec, minimo):
    """% de palabras de 3+ letras acertadas, y aciertos por longitud (sobre el total de palabras de 3+ letras)."""
    largas = [w for w in dec if len(w) >= 3]
    ok = [w for w in largas if frec.get(w, 0) >= minimo]
    t = max(1, len(largas))
    return {"pct": 100 * len(ok) / t,
            "pct_3": 100 * sum(len(w) == 3 for w in ok) / t,
            "pct_4": 100 * sum(len(w) == 4 for w in ok) / t,
            "pct_5mas": 100 * sum(len(w) >= 5 for w in ok) / t,
            "distintas_5mas": len({w for w in ok if len(w) >= 5})}, [w for w in ok if len(w) >= 5]


vms = hv["leer_voynich"]()
entreno, prueba = hv["LENGUAS"][LENGUA]
frec = dict(collections.Counter(entreno))
filas, palabras = [], collections.defaultdict(dict)
t0 = time.time()
for semilla in SEMILLAS:
    rs = random.Random(semilla)
    base = {"Voynich A": vms["A"], "Voynich B": vms["B"][:N]}
    for i in range(4):
        base[f"Voynich falso {i + 1}"] = hv["markov_nulo"](vms["B"], N, rs)
    for i in range(4):
        base[f"Autocopia G4 {i + 1}"] = ha["autocopia"](N, random.Random(semilla + 100 + i), **G4)[0]
    LP3 = hv["modelo_trigramas"](entreno)
    f1 = collections.Counter(c for w in entreno for c in w)
    P1 = np.array([0] + [f1[c] + 1 for c in hv["ALFA"][1:]], float)
    P1 = P1 / P1[1:].sum()
    plano = prueba[:N]
    textos = {"Control: texto real cifrado": hv["cifrar"](plano, hv["codigo_verboso"](entreno, rs), rs), **base}
    for nombre, txt in textos.items():
        mejor = {1: (-1, None, None, None), 2: (-1, None, None, None)}
        for nm in hv["MERGES"]:
            segs = hv["bpe"](txt, nm)
            clave, _ = hv["resolver_homofono"](segs, LP3, P1, rs)
            dec = ["".join(clave[u] for u in w) for w in segs]
            for minimo in (1, 2):
                d, ok5 = desglose(dec, frec, minimo)
                if d["pct"] > mejor[minimo][0]:
                    mejor[minimo] = (d["pct"], nm, d, ok5)
        for minimo, etiqueta in ((1, "todas"), (2, "estricto")):
            pct, nm, d, ok5 = mejor[minimo]
            filas.append({"semilla": semilla, "texto": nombre, "diccionario": etiqueta, "uniones_bpe": nm,
                          **{k: round(v, 2) for k, v in d.items()}})
            palabras[f"{semilla} | {nombre} | {etiqueta}"] = collections.Counter(ok5).most_common(25)
        print(f"[{time.time() - t0:5.0f}s] {semilla} {nombre:28} " + " | ".join(
            f"{e}: {f['pct']:.1f} (3: {f['pct_3']:.1f}, 4: {f['pct_4']:.1f}, 5+: {f['pct_5mas']:.1f})"
            for e, f in (("todas", filas[-2]), ("estricto", filas[-1]))), flush=True)

with (ROOT / "resultados" / "prueba_turco_aciertos.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
(ROOT / "resultados" / "prueba_turco_aciertos_palabras.json").write_text(
    json.dumps(palabras, ensure_ascii=False, indent=1), encoding="utf-8")
