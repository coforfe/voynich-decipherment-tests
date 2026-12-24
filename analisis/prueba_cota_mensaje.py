"""Prueba 141: ¿CUÁNTO ORDEN DE PALABRAS TIENE EL VOYNICH, EN LA ESCALA DE LA VARA? (PREDICCIÓN SELLADA)

Tercer paso del replanteo. Se añade al Voynich la capa de IDENTIDAD del modelo de capas (capas.py) y se mide la vara de la prueba 139: la GANANCIA DE ORDEN, lo que baja la nota (bits por
palabra, en pliegos no vistos) al saber cuáles son las palabras de antes, una vez descontado todo lo que explica la capa de escritura (prueba 140). La ganancia de asunto se da al lado.

La escala la ponen los textos de control de la prueba 139, en el formato de cada bloque (las dos fases juntas):
  ESCRIBAS         la mayor ganancia de orden de los escribas sin mensaje de las pruebas 78, 105, 110 y 131;
  TECHO SIN MENSAJE la mayor de todos los textos sin mensaje (escribas, relleno solo y galimatías de los voluntarios);
  MENSAJE ENTERO   la menor de los textos con todas las palabras con mensaje y cifrado completo, y de la lengua llana (textos sin cifrar y manuscritos).
La puerta anunciada (distinguir un 20 % de palabras con mensaje) no se pasó en la 139, así que aquí no se puede decir «cabe en menos del x %»: solo en qué zona de la escala cae cada bloque.

Regla: un bloque queda POR DEBAJO DE UN MENSAJE ENTERO si el extremo superior de su intervalo del 95 % no llega al menor mensaje entero; POR ENCIMA DE LOS ESCRIBAS si su ganancia
supera a la mayor de ellos; NO SE DISTINGUE DE UN TEXTO SIN MENSAJE si su ganancia no supera el techo sin mensaje. Al lado: el mismo bloque con las palabras barajadas dentro de cada línea, dejando
la primera y la última en su sitio (cinco barajados), que no debe tener orden.

Uso:  python3 -I analisis/prueba_cota_mensaje.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE, BARAJADOS, PROCESOS = 20261341, "prueba_cota_mensaje", 5, 6
P139 = [td.RES / "prueba_vara_controles.csv", td.RES / "prueba_vara_controles_calibracion.csv"]
SIN = ("relleno solo", "escriba", "galimatías")


def escala():
    F = [f for p in P139 for f in csv.DictReader(p.open(encoding="utf-8"))]
    E = {}
    for blo in capas.BLOQUES:
        G = [f for f in F if f["formato"] == blo]
        g = lambda ok: [float(f["ganancia_orden"]) for f in G if ok(f)]   # noqa: E731
        entero = lambda f: f["familia"] in ("llano", "manuscritos") or (f["familia"] == "mezcla" and f["cifrado"] == "completo" and f["mensaje_pedido"] == "1.0")   # noqa: E731
        E[blo] = {"escribas": max(g(lambda f: f["familia"] == "escriba")), "techo sin mensaje": max(g(lambda f: f["familia"] in SIN)), "mensaje entero": min(g(entero)),
                  "medias": {k: statistics.mean(g(ok)) for k, ok in (("escribas", lambda f: f["familia"] == "escriba"), ("relleno solo", lambda f: f["familia"] == "relleno solo"), ("galimatías", lambda f: f["familia"] == "galimatías"),
                                                                   ("20 % completo", lambda f: f["cifrado"] == "completo" and f["mensaje_pedido"] == "0.2"), ("50 % completo", lambda f: f["cifrado"] == "completo" and f["mensaje_pedido"] == "0.5"),
                                                                   ("100 % completo", lambda f: f["cifrado"] == "completo" and f["mensaje_pedido"] == "1.0"), ("100 % abreviado", lambda f: f["cifrado"] == "abreviado" and f["mensaje_pedido"] == "1.0"),
                                                                   ("lengua llana", lambda f: f["familia"] == "llano"), ("manuscritos", lambda f: f["familia"] == "manuscritos"))}}
    return E


def calibrar():
    E = escala()
    for blo, e in E.items():
        print(blo, {k: (round(v, 4) if isinstance(v, float) else {a: round(b, 4) for a, b in v.items()}) for k, v in e.items()})
    td.registrar(141, NOMBRE, __file__, capas_sha256=td.pog.sha(capas.__file__), controles_139_sha256=[td.pog.sha(p) for p in P139], escala=E, lo_ya_visto=VISTO, regla=__doc__.split("Regla: ")[1].split("\n\nUso")[0], prediccion=PREDICCION)


VISTO = ("Los controles de la prueba 139 y la capa de escritura del Voynich (prueba 140: el sitio en la línea ahorra 0,26-0,34 bits por palabra; la copia y el retoque, 0,03-0,07; la forma de la anterior, 0,01-0,06). "
         "La capa de identidad no se ha calculado nunca con el Voynich. De pruebas anteriores (95 a 98) se sabe que el orden de sus palabras, medido con barajados, es pequeño pero no nulo.")
PREDICCION = ["Los tres bloques quedan por debajo de un mensaje entero.", "Los tres bloques quedan por encima de los escribas sin mensaje: al Voynich le queda algo de orden que ellos no tienen.",
              "Ninguno de los tres bloques se distingue de un texto sin mensaje: su ganancia de orden no supera el techo sin mensaje."]


def medir(a):
    blo, k = a
    its, pl = capas.bloque(blo, td.pcl.todas)
    if k:                                                     # barajado: dentro de cada línea, dejando la primera y la última palabra
        rs, nuevo = random.Random(f"{SEED} {blo} {k}"), []
        for m, L in its:
            x = L[1:-1]
            rs.shuffle(x)
            nuevo.append((m, L[:1] + x + L[-1:] if len(L) > 2 else L))
        its = nuevo
    T = capas.Texto(its, pl, capas.PLIEGUES[blo], td.signos)
    o, rs = T.ajustar(), np.random.default_rng(SEED)
    b = o["bits"]
    f = {"bloque": blo, "texto": f"barajado {k}" if k else "Voynich", "palabras": T.n, "distintas": T.V, **{f"bits, {e}": float(x) for e, x in zip(o["escalones"], b.mean(1))}}
    for n, d in (("ganancia_orden", b[5] - b[6]), ("ganancia_asunto", b[6] - b[7]), ("ganancia", b[5] - b[7])):
        m, lo, hi = capas.intervalo(d, T.pg, rs)
        f.update({n: m, f"{n}_inf": lo, f"{n}_sup": hi})
    P = o["parte"]["todo"].mean(0)
    f.update({f"parte, {c}": float(P[capas.IX[c]]) for c in capas.IDENTIDAD})
    pares = []
    if not k:
        d, a1 = b[5] - b[6], T.ant(1)
        s, n = collections.Counter(), collections.Counter()
        for i in range(T.n):
            if a1[i] >= 0:
                s[int(a1[i]), int(T.w[i])] += float(d[i])
                n[int(a1[i]), int(T.w[i])] += 1
        tot = float(d.sum())
        for j, ((u, w), x) in enumerate(sorted(s.items(), key=lambda kv: -kv[1])[:20]):
            pares.append({"bloque": blo, "puesto": j + 1, "palabra_anterior": td.eva(T.tipos[u]), "palabra": td.eva(T.tipos[w]), "veces": n[u, w], "bits_ganados": x, "parte_de_la_ganancia": x / tot if tot else 0.0})
    return f, pares


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(capas.__file__) == d["capas_sha256"] and [td.pog.sha(p) for p in P139] == d["controles_139_sha256"], "cambió el modelo o los controles"
    with ProcessPoolExecutor(PROCESOS) as ex:
        X = list(ex.map(medir, [(blo, k) for blo in capas.BLOQUES for k in range(BARAJADOS + 1)]))
    F, pares, R = [f for f, _ in X], [p for _, P in X for p in P], []
    for blo in capas.BLOQUES:
        e, v = d["escala"][blo], next(f for f in F if f["bloque"] == blo and f["texto"] == "Voynich")
        bar = [f["ganancia_orden"] for f in F if f["bloque"] == blo and f["texto"] != "Voynich"]
        R.append({"bloque": blo, "ganancia_orden": v["ganancia_orden"], "inf": v["ganancia_orden_inf"], "sup": v["ganancia_orden_sup"], "ganancia_asunto": v["ganancia_asunto"], "asunto_inf": v["ganancia_asunto_inf"], "asunto_sup": v["ganancia_asunto_sup"],
                  "barajado_media": statistics.mean(bar), "barajado_max": max(bar), "escribas": e["escribas"], "techo_sin_mensaje": e["techo sin mensaje"], "mensaje_entero": e["mensaje entero"],
                  "por_debajo_de_un_mensaje_entero": bool(v["ganancia_orden_sup"] < e["mensaje entero"]), "por_encima_de_los_escribas": bool(v["ganancia_orden"] > e["escribas"]),
                  "no_se_distingue_de_sin_mensaje": bool(v["ganancia_orden"] <= e["techo sin mensaje"]), "por_encima_de_sus_barajados": bool(v["ganancia_orden"] > max(bar)), **{f"media, {k}": x for k, x in e["medias"].items()}})
    for i, k in enumerate(("por_debajo_de_un_mensaje_entero", "por_encima_de_los_escribas", "no_se_distingue_de_sin_mensaje")):
        R[i].update(prediccion=i + 1, se_cumple=all(r[k] for r in R))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_pares.csv", pares)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(R)
    for blo in capas.BLOQUES:
        print(blo, [(p["palabra_anterior"], p["palabra"], p["veces"], round(p["bits_ganados"], 1)) for p in pares if p["bloque"] == blo][:12])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
