"""Prueba 88, ANÁLISIS AÑADIDO TRAS VER LOS DATOS: ¿qué más podría dar una «costumbre de forma»?

  1. miscelánea: libros con sentido en los que cada pliego lleva un pasaje, tal cual, de una de varias obras de la misma lengua o de
     dialectos vecinos. ¿Los toma el clasificador por COSTUMBRE? Se cuentan también los que tienen una sola obra;
  2. transliteraciones: la misma clasificación con Takahashi (IT2a) y Claston (GC2a);
  3. partes del libro: sin los pliegos centrales, y herbario (A-G) frente al resto (M-T);
  4. signos: qué parejas de signos cambian más de un pliego a otro que lo que cambian al repartir las hojas al azar en su grupo.
Clasificador, libros y medidas: los de la prueba 88, sin cambios.

Uso:  python3 -I analisis/prueba_union_pliegos_adicional.py <carpeta_proyecto>
"""
import collections
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_transliteraciones as ptr  # noqa: E402
import prueba_union_pliegos as m  # noqa: E402

SEED = m.SEED + 500
OBRAS = {"italiano (Dante, Boccaccio)": ("Italiano antiguo (Dante)", "Italiano antiguo (Boccaccio)"),
         "catalán (Muntaner, Curial)": ("Catalán (Muntaner)", "Catalán (Curial e Güelfa)"),
         "hebreo (Albo, Nissim)": ("Hebreo (Albo)", "Hebreo (Nissim de Gerona)"),
         "árabe (Ibn Battuta, Ibn al-Baytar)": ("Árabe (Ibn Battuta)", "Árabe (Ibn al-Baytar)"),
         "persa (Saadi, Hafez)": ("Persa (Saadi)", "Persa (Hafez)"),
         "turco (Korkut, verso)": ("Turco anatolio (Dede Korkut)", "Turco anatolio en verso"),
         "dialectos del norte de Italia": ("Veneciano antiguo", "Milanés antiguo", "Piamontés antiguo"),
         "alemán (Ackermann, Nibelungos, Justinger)": ("Alemán temprano (Ackermann)", "Alemán medio (Nibelungos)", "Alemánico (Justinger)")}
REPLICAS = 40
_L = {}


def libros():
    if not _L:
        with m.LIBROS.open(encoding="utf-8") as fh:
            f = list(csv.DictReader(fh))
        X = m.matriz(f)
        _L.update(X=X, y=np.array([m.MODOS.index(x["modo"]) for x in f]), esc=X.std(0), t=np.array([x["texto"] for x in f]))
    return _L


def clasificar(v, fuera=()):
    L = libros()
    P, enc = m.votos(L["X"], L["y"], m.matriz([v])[0], L["esc"], np.isin(L["t"], fuera))
    return {**{k: float(P[i]) for i, k in enumerate(m.MODOS)}, "forma": float(P[m.FORMA].sum()), "vocabulario": float(P[m.VOCAB].sum())}


def _misc(a):
    k, nom, obras, textos = a
    M = m.voynich()["M"]
    V = m.Vocab([w for t in textos for w in t])
    num = {w: i for i, w in enumerate(V.voc)}
    T = [np.array([num[w] for w in t]) for t in textos]
    out = []
    for tipo in ("varias obras", "una obra"):
        for r in range(REPLICAS):
            rng = np.random.default_rng([SEED, k, tipo == "una obra", r])
            hojas = [None] * len(M["largo"])
            sola, mezcla = int(rng.integers(len(T))), rng.uniform(0, .6)
            for g in M["G"]:
                for u in g["unidades"]:
                    t = T[sola if tipo == "una obra" else int(rng.integers(len(T)))]
                    n = sum(sum(M["largo"][h]) for h in u)
                    p, i = t[np.arange(a := int(rng.integers(len(t))), a + n) % len(t)], 0
                    for h in u:
                        x, y = M["largo"][h]
                        hojas[h] = (p[i:i + x], p[i + x:i + x + y])
                        i += x + y
                todo = np.concatenate([c for h in g["hojas"] for c in hojas[h]])      # una parte de las palabras, de cualquier sitio del grupo
                for h in g["hojas"]:
                    hojas[h] = tuple(np.where(rng.random(len(c)) < mezcla, rng.choice(todo, len(c)), c) for c in hojas[h])
            v = m.medir(V, hojas, M)
            out.append({"tipo": tipo, "obras": nom, **v, **clasificar(v, obras)})
    return out


def signos(E, veces=4000):
    """Varianza entre pliegos de la parte de cada pareja de signos, frente a emparejar las hojas al azar."""
    rng, V, M = np.random.default_rng([SEED, 4]), E["V"], E["M"]
    big = sorted({x for w in V.voc for x in m.p84.bolsas([w])[1]})
    n = np.array([np.asarray(V.F.B[np.concatenate(h)].sum(0)).ravel() for h in E["hojas"]])
    f = n / n.sum(1, keepdims=True)
    ok = n.sum(0) >= 400
    f, big = np.sqrt(f[:, ok]), [b for b, k in zip(big, ok) if k]
    gr = [np.array([u for u in g["unidades"] if len(u) == 2]) for g in M["G"]]
    gr = [u for u in gr if len(u) >= 2]
    f = f.copy()
    for u in gr:
        f[u.ravel()] -= f[u.ravel()].mean(0)
    cov = lambda P: sum(f[p[..., 0]] * f[p[..., 1]] for p in P)   # noqa: E731
    obs = sum(cov([u]).sum(0) for u in gr)
    nul = np.zeros((veces, len(big)))
    for u in gr:
        p = rng.permuted(np.tile(u.ravel(), (veces, 1)), axis=1).reshape(veces, -1, 2)
        nul += (f[p[..., 0]] * f[p[..., 1]]).sum(1)
    z = (obs - nul.mean(0)) / nul.std(0)
    pv = ((nul >= obs - 1e-15).sum(0) + 1) / (veces + 1)
    todo = np.concatenate([u.ravel() for u in gr])
    var = (f[todo] ** 2).sum(0)
    return [{"analisis": "parejas de signos", "caso": big[i], "n": int(n.sum(0)[ok][i]), "valor": float(2 * obs[i] / var[i]), "z": float(z[i]), "p": float(pv[i])}
            for i in np.argsort(-z)]


def main():
    fu = {n: p for n, (c, p) in m.p85.fuentes().items()}
    with ProcessPoolExecutor(m.PROCESOS) as ex:
        filas = [f for r in ex.map(_misc, [(k, n, o, [fu[x] for x in o]) for k, (n, o) in enumerate(OBRAS.items())]) for f in r]
    m.p84.escribir("prueba_union_pliegos_miscelanea.csv", filas)
    out = []
    vx = {r["fuente"]: r for r in csv.DictReader((m.RES / "prueba_union_pliegos_medidas.csv").open(encoding="utf-8"))}["Voynich"]
    un = np.mean([float(vx[r + "_pliego"]) for r in m.RASGOS])
    for tipo in ("varias obras", "una obra"):
        for o in (*OBRAS, "todas"):
            s = [f for f in filas if f["tipo"] == tipo and o in ("todas", f["obras"])]
            out.append({"analisis": tipo, "caso": o, "n": len(s), **{k: float(np.mean([f[k] for f in s])) for k in (*m.MEDIDAS[:4], *m.MODOS)},
                        "forma_si": float(np.mean([f["forma"] >= .8 for f in s])), "vocabulario_no": float(np.mean([f["vocabulario"] <= .2 for f in s])),
                        "como_voynich": float(np.mean([f["forma"] >= .8 and f["vocabulario"] <= .2 for f in s])),
                        "forma_mayor_que_voynich": float(np.mean([f["forma_pliego"] >= float(vx["forma_pliego"]) for f in s]))})
    for nom, limpiar in (("ZL3b", None), ("Takahashi IT2a (EVA)", ptr.h3.limpiar_eva), ("Claston GC2a (v101)", ptr.limpiar_general)):
        pcl = m.p84.pis.pcl
        antes = pcl.todas
        if limpiar:
            metas = {a["folio"]: a for a, _ in antes}
            pcl.todas = [({**metas[a["folio"]]}, L) for a, L in ptr.lineas_con_meta(ptr.FICHEROS[nom], limpiar) if a["folio"] in metas]
        m._E.clear()
        E = m.voynich()
        pcl.todas = antes
        casos = [("todo", lambda k, g: True)]
        if not limpiar:
            casos += [("sin los pliegos centrales", lambda k, g: k[0] != "central"), ("herbario (A-G)", lambda k, g: g[0] in "ABCDEFG"), ("resto (M-T)", lambda k, g: g[0] not in "ABCDEFG")]
        for c, q in casos:
            pares = {k: v for k, v in E["M"]["pares"].items() if q(k, E["M"]["G"][k[1]]["nombre"])}
            gs = [i for i in range(len(E["M"]["G"])) if any(k[1] == i for k in pares)]
            M2 = {**E["M"], "G": [E["M"]["G"][i] for i in gs], "pares": {(k[0], gs.index(k[1])): v for k, v in pares.items()}}
            v = m.medir(E["V"], E["hojas"], M2)
            out.append({"analisis": "Voynich", "caso": f"{nom}, {c}", "n": 1, **{k: v[k] for k in m.MEDIDAS[:4]}, **clasificar(v)})
        if not limpiar:
            sg = signos(E)
    for f in out + sg[:14]:
        print({k: (round(z, 3) if isinstance(z, float) else z) for k, z in f.items()})
    print("parejas de signos", len(sg), "con p < 0,05:", sum(f["p"] < .05 for f in sg), "Bonferroni:", sum(f["p"] * len(sg) < .05 for f in sg))
    m.p84.escribir("prueba_union_pliegos_adicional.csv", out + sg)


if __name__ == "__main__":
    main()
    print("FIN")
