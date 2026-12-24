"""Cuentas añadidas a la prueba 141 DESPUÉS de ver sus resultados (no forman parte de la predicción sellada).

La prueba 141 dio que la ganancia de orden del Voynich es nula (el extremo superior del intervalo del 95 % es 0,001-0,004 bits por palabra). Aquí se cuenta, grupo por grupo, cuántos de
los textos de control de la prueba 139 (los cinco textos nuevos, en el mismo formato) tienen una ganancia de orden igual o menor que ese extremo superior. Sirve para ver con qué
textos se confunde el Voynich y con cuáles no. No es una cota: el relleno de las mezclas (el generador de la prueba 130) pone orden por su cuenta, y otro relleno daría otras cifras.

Uso:  python3 -I analisis/prueba_cota_mensaje_adicional.py <carpeta_proyecto>
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas_controles as cc  # noqa: E402

td = cc.td
NOMBRE = "prueba_cota_mensaje_adicional"
GRUPOS = [("escribas sin mensaje", lambda f: f["familia"] == "escriba"), ("relleno solo", lambda f: f["familia"] == "relleno solo"), ("galimatías de voluntarios", lambda f: f["familia"] == "galimatías")] + \
         [(f"cifrado {c}, {round(100 * p)} % de palabras con mensaje", lambda f, c=c, p=p: f["familia"] == "mezcla" and f["cifrado"] == c and float(f["mensaje_pedido"]) == p) for c in ("completo", "abreviado") for p in (0.1, 0.2, 0.5, 1.0)] + \
         [("lengua llana", lambda f: f["familia"] == "llano"), ("manuscritos latinos", lambda f: f["familia"] == "manuscritos")]

if __name__ == "__main__":
    C = list(csv.DictReader((td.RES / "prueba_vara_controles.csv").open(encoding="utf-8")))
    V = {f["bloque"]: {"ganancia_orden": f["ganancia_orden"], "sup": f["ganancia_orden_sup"]} for f in csv.DictReader((td.RES / "prueba_cota_mensaje.csv").open(encoding="utf-8")) if f["texto"] == "Voynich"}
    F = []
    for blo, v in V.items():
        for g, es in GRUPOS:
            x = sorted(float(f["ganancia_orden"]) for f in C if f["formato"] == blo and es(f))
            F.append({"bloque": blo, "grupo": g, "textos": len(x), "voynich_orden": float(v["ganancia_orden"]), "voynich_sup": float(v["sup"]), "con_orden_igual_o_menor": sum(a <= float(v["sup"]) for a in x), "orden_min": x[0], "orden_mediana": x[len(x) // 2], "orden_max": x[-1]})
    td.pog.escribir(f"{NOMBRE}.csv", F)
    for f in F:
        print(f["bloque"][:12], f["grupo"].ljust(50), f"{f['con_orden_igual_o_menor']} de {f['textos']}", "min %.4f max %.4f | Voynich sup %.4f" % (f["orden_min"], f["orden_max"], f["voynich_sup"]))
