"""Prueba 120: ¿PUEDE UN TEXTO SIN MENSAJE TENER «PALABRAS DE TEMA»? (PREDICCIÓN SELLADA)

Montemurro y Zanette (2013) parten un texto en trozos iguales y miden cuánta información da cada palabra sobre el trozo en que está, menos lo que sale al barajar. En las lenguas esa
información tiene un máximo en trozos de cientos de palabras: son las palabras de cada tema. El Voynich también lo tiene (807 palabras), y se toma como señal de mensaje. Gaskell y Bowern
(2022) dejan sin comprobar si un galimatías lo da. Aquí se mide en nuestros tres escribas sin mensaje, en tres formas:
  seguido        un solo escriba de principio a fin, que copia de lo que tiene a la vista;
  por tandas     empieza de cero cada 5.700 palabras (cuatro tandas), como quien cambia de sección o de día;
  memoria larga  copia de todo lo escrito: control negativo, sin nada que haga cambiar el vocabulario de sitio.
Referencia: 26 textos reales. Muestras de 23.000 palabras, como el Voynich B entero.
Medidas: ALTURA (bits por palabra en el máximo), ESCALA (tamaño del trozo en el máximo) y REPARTO (parte de la altura que dan las 30 palabras que más aportan).
Regla: un escriba DA PALABRAS DE TEMA como el Voynich si su altura llega a la del Voynich B y su escala está entre la mitad y el doble de la del B.

Uso:  python3 -I analisis/prueba_palabras_tema.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tanda_diez as td  # noqa: E402

SEED, NOMBRE = 20261320, "prueba_palabras_tema"
N, TROZOS, BARAJAS, REPES, TANDAS = 23000, [50, 100, 150, 200, 300, 400, 550, 750, 1000, 1400, 2000, 2800, 4000, 5700], 20, 6, 4


def info(x, V, s):
    """Aportación de cada palabra a la información entre palabra y trozo (bits por palabra del texto)."""
    P = len(x) // s
    y = x[:P * s]
    c = np.bincount(y * P + np.repeat(np.arange(P), s), minlength=V * P).reshape(V, P)
    n = c.sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(c > 0, c * np.log2(c * P / np.maximum(n, 1)[:, None]), 0.0)
    return t.sum(1) / len(y)


def medir(pal, sem):
    rng = np.random.default_rng(sem)
    voc = sorted(set(pal))
    num = {w: i for i, w in enumerate(voc)}
    x, V, curva, ap = np.array([num[w] for w in pal]), len(voc), {}, {}
    for s in TROZOS:
        nul = np.mean([info(rng.permutation(x), V, s) for _ in range(BARAJAS)], 0)
        ap[s] = info(x, V, s) - nul
        curva[s] = float(ap[s].sum())
    m = max(curva, key=curva.get)
    o = np.argsort(-ap[m])[:30]
    return {"palabras": len(pal), "altura": curva[m], "escala": m, "reparto": float(ap[m][o].sum() / curva[m]), **{f"trozo {s}": v for s, v in curva.items()}, "claves": " ".join(voc[i] for i in o)}


def uno(a):
    tipo, nom, r = a
    sem = SEED + 1000 * r
    if tipo == "texto real":
        its = td.real(nom, SEED, N)
    elif tipo == "por tandas":
        its = [it for k in range(TANDAS) for it in td.escriba(nom, sem + 37 * k + 5, N // TANDAS, texto=r)]
    else:
        its = td.escriba(nom, sem, N, {"ventana": 10 ** 6, "p_local": 0.0} if tipo == "memoria larga" else None, r)
    return {"tipo": tipo, "texto": nom, "repeticion": r, **medir([w for _, L in its for w in L][:N], sem + 1)}


def calibrar():
    T = [("texto real", n, 0) for n in td.REALES] + [(t, n, r) for t in ("seguido", "por tandas", "memoria larga") for n in td.ESCRIBAS for r in range(REPES if t != "memoria larga" else 3)]
    with ProcessPoolExecutor(9) as ex:
        F = list(ex.map(uno, T))
    g = collections.defaultdict(list)
    for f in F:
        g[f["tipo"], f["texto"] if f["tipo"] != "texto real" else "todos"].append(f)
    for k, v in g.items():
        print(k, "altura", [round(q(f["altura"] for f in v), 3) for q in (min, statistics.median, max)], "escala", sorted(f["escala"] for f in v), "reparto", round(statistics.median(f["reparto"] for f in v), 2))
    if td.PILOTO:
        td.mostrar([{k: f[k] for k in ("texto", "palabras", "altura", "escala", "reparto")} for f in F if f["tipo"] == "texto real"])
        return
    td.pog.escribir(f"{NOMBRE}_referencia.csv", F)
    td.registrar(120, NOMBRE, __file__, medias={f"{a} · {b}": {"altura": statistics.mean(f["altura"] for f in v), "escala_mediana": statistics.median(f["escala"] for f in v)} for (a, b), v in g.items()},
                 lo_ya_visto="Publicado (Montemurro y Zanette, 2013): el máximo del Voynich entero está en 807 palabras, con una altura algo mayor que la del inglés y menor que la del chino. Los textos reales y los escribas se han medido al calibrar; el Voynich, con esta muestra y estos trozos, no.",
                 regla="Da palabras de tema como el Voynich si la media de sus alturas llega a la del Voynich B y la mediana de su escala está entre la mitad y el doble.", prediccion=PREDICCION)


PREDICCION = ["Al menos uno de los tres escribas sin mensaje, seguido o por tandas, da palabras de tema como el Voynich B (altura y escala).",
              "La altura del Voynich B cae entre la menor y la mayor de los 26 textos reales.",
              "Con memoria larga ningún escriba llega a la altura del Voynich B."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    V = {"Voynich B": [w for _, L in td.voynich("B") for w in L], "Voynich A": [w for _, L in td.voynich("A") for w in L], "Voynich entero": [w for _, L in td.voynich() for w in L]}
    F = [{"tipo": "Voynich", "texto": n, **medir(p[:N] if n != "Voynich entero" else p, SEED + 9)} for n, p in V.items()]
    for sec, (l, i) in td.SECCIONES.items():
        F.append({"tipo": "Voynich, sección", "texto": sec, **medir([w for _, L in td.voynich(l, i) for w in L], SEED + 10)})
    B = F[0]
    R = [{"sistema": k, **m, "da_palabras_de_tema": m["altura"] >= B["altura"] and B["escala"] / 2 <= m["escala_mediana"] <= 2 * B["escala"]} for k, m in d["medias"].items()]
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(F + R)
    print(d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
