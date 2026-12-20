"""Resume resultados/hipotesis_verbosa.csv: para cada texto, la mejor segmentación BPE.

La misma regla (máximo sobre las segmentaciones probadas) se aplica a todos los textos,
así que el Voynich no tiene ventaja ni desventaja frente a los controles.
Uso:  python3 -I analisis/resumen_verbosa.py <carpeta_proyecto>
"""
import collections
import csv
import sys
from pathlib import Path

RES = Path(sys.argv[1]).resolve() / "resultados"
filas = list(csv.DictReader((RES / "hipotesis_verbosa.csv").open()))
mejor = collections.defaultdict(lambda: (-1, None))
for f in filas:
    clave = (f["lengua"], f["texto"])
    v = float(f["pct_palabras_en_diccionario"])
    if v > mejor[clave][0]:
        mejor[clave] = (v, f)

salida = []
for lengua in dict.fromkeys(f["lengua"] for f in filas):
    ctrl_v, ctrl = mejor[(lengua, "Control: texto real cifrado")]
    nulos = [v for (l, t), (v, _) in mejor.items() if l == lengua and t.startswith("Control nulo")]
    fila = {
        "lengua": lengua,
        "techo_sin_cifrar": float(ctrl["techo_texto_sin_cifrar"]),
        "control_diccionario": ctrl_v,
        "control_exactas": float(ctrl["pct_palabras_exactas"]),
        "nulo_media": sum(nulos) / len(nulos), "nulo_min": min(nulos), "nulo_max": max(nulos),
        "voynich_A": mejor[(lengua, "Voynich A")][0],
        "voynich_B": mejor[(lengua, "Voynich B")][0],
    }
    salida.append(fila)
    print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in fila.items()})

with (RES / "hipotesis_verbosa_resumen.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=salida[0].keys())
    w.writeheader()
    w.writerows(salida)
