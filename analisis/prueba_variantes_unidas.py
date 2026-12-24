"""Prueba 142: ¿APARECE ORDEN AL UNIR LAS VARIANTES DE LOS SIGNOS? (PREDICCIÓN SELLADA)

Cuarto paso del replanteo. Hasta aquí se ha dado por hecho que cada signo es una letra. La tabla de retoques que aprendió el modelo (prueba 140) dice que cuatro pares de signos se cambian
uno por otro mucho más que los demás, y son los mismos en los tres bloques: a/o, ch/sh, l/r y k/t. Si son dos maneras de escribir lo mismo y debajo hay un mensaje, cada palabra está
repartida en varias formas y su orden queda escondido: al unir cada par en un solo signo, la ganancia de orden (la vara de la prueba 139) tendría que subir. Si no hay mensaje, no sube.

  CONTROL POSITIVO  un texto real cifrado palabra a palabra (cifrado completo, todas las palabras con mensaje) al que se le PLANTAN dos pares de variantes: sus dos signos más usados se
                    escriben, en una parte de las palabras que cambia cada 400 palabras (entre el 20 y el 80 %), con un signo nuevo. Se mira si la tabla de retoques pone esos dos pares
                    los primeros y si al unirlos vuelve la ganancia de orden que tenía el texto sin plantar.
  CONTROL NEGATIVO  los escribas sin mensaje y el relleno solo de la prueba 139, con los cuatro pares del Voynich unidos: dan el techo sin mensaje para un texto unido.
  VOYNICH           los tres bloques con cada par unido por separado y con los cuatro a la vez.
  LECTURA           el lector sin clave de la prueba 135 (latín e italiano) con el Voynich A y el B con los cuatro pares unidos; sus piezas se sacan, como allí, del propio texto.
                    Al lado, los dos escribas sin mensaje de aquella prueba, unidos igual.

Regla: unir los pares DESCUBRE ORDEN en un bloque si su ganancia de orden supera el techo sin mensaje de los textos unidos de su formato. La lectura PARECE UN MENSAJE si la parte de
diccionario llega al umbral que se selló en la prueba 135 (5,2 % en latín y 13,6 % en italiano).

Uso:  python3 -I analisis/prueba_variantes_unidas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas  # noqa: E402
import capas_controles as cc  # noqa: E402
import prueba_vara_controles as pv  # noqa: E402

td = cc.td
SEED, NOMBRE, PROCESOS, TRAMO = 20261342, "prueba_variantes_unidas", 6, 400
PARES = [("a", "o"), ("S", "C"), ("r", "l"), ("t", "k")]            # en signos (S es sh, C es ch): el primero se escribe como el segundo
NOMBRES = ["a con o", "sh con ch", "r con l", "t con k"]
VARIANTES = {**{n: [p] for n, p in zip(NOMBRES, PARES)}, "los cuatro": PARES}
CALV = td.RES / "prueba_vara_controles_calibracion.csv"


def tabla(pares):
    return str.maketrans({a: b for a, b in pares})


def unir_eva(w, t):
    return td.eva(td.signos(w).translate(t))


class Plantar:
    """Escribe dos signos, en una parte de las palabras que cambia cada TRAMO palabras, con un signo nuevo."""
    def __init__(self, signos, sem):
        self.rs, self.signos, self.n, self.q = random.Random(sem), signos, 0, None

    def __call__(self, w):
        if self.n % TRAMO == 0:
            self.q = [self.rs.uniform(.2, .8) for _ in self.signos]
        self.n += 1
        s = td.signos(w)
        for j, x in enumerate(self.signos):
            if self.rs.random() < self.q[j]:
                s = s.replace(x, "12"[j])
        return td.eva(s)


def orden(T, sem=SEED):
    o = T.ajustar()
    b = o["bits"]
    m, lo, hi = capas.intervalo(b[5] - b[6], T.pg, np.random.default_rng(sem))
    return o, b[5] - b[6], {"palabras": T.n, "distintas": T.V, "bits_escritura": float(b[5].mean()), "ganancia_orden": m, "inf": lo, "sup": hi}


def positivo(a):
    nom, blo, sem = a
    cc.p130.N = cc.p131.N = cc.N
    caso = ("mezcla", nom, "completo", 1.0, sem)
    its = cc.texto(caso)[0]
    c = collections.Counter(x for _, L in its for w in L for x in td.signos(w))
    dos = [x for x, _ in c.most_common(2)]
    T, _ = cc.preparar(caso, blo, Plantar(dos, sem + 7))
    o, _, f = orden(T)
    S, s = o["cambios"], T.signos
    pares = sorted(((S[i, j] + S[j, i], s[i], s[j]) for i in range(T.A) for j in range(i + 1, T.A)), reverse=True)[:2]
    hallados = sorted("".join(sorted((x, y))) for _, x, y in pares)
    puestos = sorted("".join(sorted((x, "12"[j]))) for j, x in enumerate(dos))
    t = tabla([(max(x, y), min(x, y)) if min(x, y) in "12" else (x, y) for _, x, y in pares])        # el signo nuevo ('1', '2') es el que se queda si está en el par: da igual cuál
    T2, _ = cc.preparar(caso, blo, lambda w, p=Plantar(dos, sem + 7): unir_eva(p(w), t))
    _, _, g = orden(T2)
    return {"formato": blo, "texto": nom, "signos_plantados": " ".join(td.eva(x) for x in dos), "pares_hallados": " ".join(hallados), "son_los_plantados": hallados == puestos, "orden_plantado": f["ganancia_orden"],
            "orden_unido": g["ganancia_orden"], "unido_inf": g["inf"], "unido_sup": g["sup"], "distintas_plantado": f["distintas"], "distintas_unido": g["distintas"]}


def negativo(a):
    caso, blo = a
    cc.p130.N = cc.p131.N = cc.N
    t = tabla(PARES)
    T, _ = cc.preparar(caso, blo, lambda w: unir_eva(w, t))
    return {**cc.ficha(caso, blo), **orden(T)[2]}


def sin_plantar(fichero):
    return {(f["formato"], f["texto"]): float(f["ganancia_orden"]) for f in csv.DictReader(fichero.open(encoding="utf-8")) if f["familia"] == "mezcla" and f["cifrado"] == "completo" and f["mensaje_pedido"] == "1.0"}


def controles(fase):
    T, sem, ref = (cc.CAL, pv.SEED + 1, sin_plantar(CALV)) if fase == "calibrar" else (cc.NUEVOS, pv.SEED + 101, sin_plantar(td.RES / "prueba_vara_controles.csv"))
    neg = [c for c in pv.casos(fase) if cc.familia(c) in ("escriba", "relleno solo")]
    with ProcessPoolExecutor(PROCESOS) as ex:
        P = list(ex.map(positivo, [(n, blo, sem) for blo in capas.BLOQUES for n in T]))
        N = list(ex.map(negativo, [(c, blo) for blo in capas.BLOQUES for c in neg]))
    for p in P:
        p["orden_sin_plantar"] = ref[p["formato"], p["texto"]]
        p["recupera"] = (p["orden_unido"] - p["orden_plantado"]) / (p["orden_sin_plantar"] - p["orden_plantado"])
    return P, N


def calibrar():
    P, N = controles("calibrar")
    td.mostrar(P)
    techo = {blo: max(f["ganancia_orden"] for f in N if f["formato"] == blo) for blo in capas.BLOQUES}
    escribas = {blo: max(f["ganancia_orden"] for f in N if f["formato"] == blo and f["familia"] == "escriba") for blo in capas.BLOQUES}
    print("techo unido", techo, "escribas unidos", escribas)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", P)
    td.pog.escribir(f"{NOMBRE}_calibracion_negativos.csv", N)
    d135 = json.loads((td.RES / "prueba_relleno_sin_clave_prediccion.json").read_text(encoding="utf-8"))
    td.registrar(142, NOMBRE, __file__, capas_sha256=td.pog.sha(capas.__file__), controles_sha256=td.pog.sha(cc.__file__), script_139_sha256=td.pog.sha(pv.__file__), techo_unido=techo, escribas_unidos=escribas,
                 umbral_135=d135["umbral"], positivo_en_calibracion={"son_los_plantados": sum(p["son_los_plantados"] for p in P), "textos": len(P), "recupera_min": min(p["recupera"] for p in P)},
                 lo_ya_visto=VISTO, regla=__doc__.split("Regla: ")[1].split("\n\nUso")[0], prediccion=PREDICCION)


VISTO = ("La tabla de retoques del Voynich (prueba 140), de donde salen los cuatro pares, y su ganancia de orden sin unir (prueba 141: 0,000 en los tres bloques). Los controles de esta prueba con los cuatro textos de calibrar. "
         "Con las variantes unidas no se ha medido nada del Voynich, ni la ganancia de orden ni la lectura.")
PREDICCION = ["Con los textos nuevos, el control positivo funciona: la tabla de retoques pone los dos pares plantados los primeros en todos los textos y, al unirlos, se recupera al menos la mitad del orden perdido.",
              "Unir los pares no descubre orden en ningún bloque del Voynich, ni por separado ni los cuatro juntos.",
              "La lectura sin clave del Voynich A y del B con los cuatro pares unidos no parece un mensaje, ni en latín ni en italiano."]


def bloque(a):
    blo, nom = a
    its, pl = capas.bloque(blo, td.pcl.todas)
    T0 = capas.Texto(its, pl, capas.PLIEGUES[blo], td.signos)
    _, d0, f0 = orden(T0)
    if nom == "sin unir":
        return {"bloque": blo, "unido": nom, **f0}
    t = tabla(VARIANTES[nom])
    T = capas.Texto(its, pl, capas.PLIEGUES[blo], lambda w: td.signos(w).translate(t))
    _, d, f = orden(T)
    m, lo, hi = capas.intervalo(d - d0, T.pg, np.random.default_rng(SEED))
    return {"bloque": blo, "unido": nom, **f, "cambio": m, "cambio_inf": lo, "cambio_sup": hi}


def leer(a):
    """El lector de la prueba 135 con los cuatro pares unidos; las piezas del Voynich se sacan del texto unido, como allí."""
    import prueba_relleno_sin_clave as p135
    p135.p130.N = p135.p131.N = 10000
    t, original = tabla(PARES), getattr(p135, "_texto_original", p135.texto)
    p135._texto_original = original

    def texto(caso, l):
        if caso.startswith("Voynich"):
            its = [(m, [unir_eva(w, t) for w in L]) for m, L in td.voynich(caso[-1])]
            c = [collections.Counter() for _ in range(3)]
            for _, L in its:
                for w in map(td.signos, L):
                    for k in (1, 2, 3):
                        for i in range(len(w) - k + 1):
                            c[0 if i == 0 else 2 if i + k == len(w) else 1][w[i:i + k]] += 1
            return td.recortar(its, 10000), None, [[td.eva(x) for x, _ in y.most_common(p135.NP)] for y in c]
        its, ver, inv = original(caso, l)
        return [(m, [unir_eva(w, t) for w in L]) for m, L in its], ver, [list(dict.fromkeys(unir_eva(x, t) for x in I)) for I in inv]
    p135.texto = texto
    return p135.tarea(a)


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(capas.__file__) == d["capas_sha256"] and td.pog.sha(cc.__file__) == d["controles_sha256"] and td.pog.sha(pv.__file__) == d["script_139_sha256"], "cambió un módulo"
    P, N = controles("comprobar")
    with ProcessPoolExecutor(PROCESOS) as ex:
        V = list(ex.map(bloque, [(blo, n) for blo in capas.BLOQUES for n in ["sin unir"] + list(VARIANTES)]))
        casos = [(c, l) for l in ("latín", "italiano") for c in ("Voynich A", "Voynich B", "escriba de la 110", "escriba de la 131")]
        L = list(ex.map(leer, [(c, l, k) for c, l in casos for k in range(16)]))
    techo = {blo: max([f["ganancia_orden"] for f in N if f["formato"] == blo] + [d["techo_unido"][blo]]) for blo in capas.BLOQUES}
    for v in V:
        v.update(techo_sin_mensaje_unido=techo[v["bloque"]], descubre_orden=bool(v["unido"] != "sin unir" and v["ganancia_orden"] > techo[v["bloque"]]))
    R = []
    for c, l in casos:
        g = max((f for f in L if (f["caso"], f["lengua"]) == (c, l)), key=lambda f: f["nota"])
        R.append({"lengua": l, "caso": c + ", cuatro pares unidos", "se_parten": g["se_parten"], "nota": g["nota"], "distintas_4_a_7": g["distintas_4_a_7"], "diccionario": g["diccionario"], "umbral_135": d["umbral_135"][l],
                  "parece_mensaje": bool(g["diccionario"] >= d["umbral_135"][l]), "ejemplo": g["ejemplo"]})
    cumple = [all(p["son_los_plantados"] for p in P) and min(p["recupera"] for p in P) >= .5, not any(v["descubre_orden"] for v in V), not any(r["parece_mensaje"] for r in R if r["caso"].startswith("Voynich"))]
    res = [{"prediccion": i + 1, "texto": p, "se_cumple": bool(c)} for i, (p, c) in enumerate(zip(d["prediccion"], cumple))]
    td.pog.escribir(f"{NOMBRE}.csv", V)
    td.pog.escribir(f"{NOMBRE}_positivo.csv", P)
    td.pog.escribir(f"{NOMBRE}_negativos.csv", N)
    td.pog.escribir(f"{NOMBRE}_lectura.csv", R)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", res)
    td.mostrar(P), td.mostrar(V), td.mostrar(R), td.mostrar(res)
    print("techo unido", techo)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
