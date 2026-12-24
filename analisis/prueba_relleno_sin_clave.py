"""Prueba 135: ¿HABRÍAMOS LEÍDO, SIN LA CLAVE, UN MENSAJE CIFRADO Y ESCONDIDO ENTRE RELLENO COPIADO? (PREDICCIÓN SELLADA)

La 130 vio que quien tuviera la clave leería un mensaje escondido entre un 80 % de relleno. Aquí no se tiene. Se cifran textos en latín e italiano como en la 130 (una pieza por letra, distinta al principio, en
medio y al final de la palabra; todas las letras) con relleno copiado del 0, 50, 80 y 90 %, y se intenta leerlos con:
  piezas     las que se usan, pero no lo que vale cada una (es la ventaja que se da a quien ataca): cada palabra se parte en principio, medios y final, del modo más corriente;
  búsqueda   una letra por pieza en cada uno de los tres sitios, sin repetir; recocido con el modelo de cuatro letras de la lengua (con los espacios), que no ha visto el texto; dieciséis arranques. No sabe qué es relleno, pero lo
             sospecha: una palabra que no se parece a la lengua cuenta como ruido y no arrastra a las demás. Con la clave encontrada se vuelven a partir las palabras y se afina, tres veces;
  LEE        parte de las palabras con mensaje, de cuatro letras o más, que salen bien (solo se puede medir en los controles);
  DICCIONARIO  de las palabras distintas de cuatro a siete letras que salen, cuántas están en la lengua. Es lo que se puede medir también en el Voynich.
Se lee un control si LEE llega a la mitad. Negativos: los escribas sin mensaje de la 110 y la 131. El Voynich se parte con sus propias piezas, que son las mismas con que se hacen los controles.
Regla: un texto PARECE UN MENSAJE si su DICCIONARIO llega a la mitad del camino entre el mayor de los negativos y el control con un 80 % de relleno, en la misma lengua.
Al lado, el método de la 95 (orden de palabras más allá del contacto, antes y después de quitar lo que parece copiado): ¿lo habría visto?

Uso:  python3 -I analisis/prueba_relleno_sin_clave.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import math
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cifrado_relleno as p130  # noqa: E402
import prueba_escriba_corregido as p131  # noqa: E402
import prueba_quitar_relleno as p95  # noqa: E402

p125, td = p130.p125, p130.td
SEED, NOMBRE, ARRANQUES, PASOS, PROCESOS, NP, T0, SUELO = 20261335, "prueba_relleno_sin_clave", 16, 300000, 8, 26, 150.0, -4.5
LENGUAS = {"latín": (["Latín (César)", "Latín (Plinio, árboles)"], "Latín (Descartes)"), "italiano": (["Italiano antiguo (Dante)"], "Italiano antiguo (Boccaccio)")}
RELLENO = [0.0, .5, .8, .9]
NEG = ["escriba de la 110", "escriba de la 131"]
_M = {}


def palabras(nom):
    if nom == "Italiano antiguo (Dante)":
        return p95.h3.leer_texto(*{n: (f, d) for n, f, d in td.pe.REALES}[nom])
    return [w for p in p125.p115.parrafos(nom) for w in p]


def modelo(l):
    """(tabla de cuatro letras con espacio, alfabeto, diccionario). El símbolo 0 es el espacio."""
    if l not in _M:
        tr = [w for n in LENGUAS[l][0] for w in palabras(n)]
        _M["t", l] = tr
        alf = [x for x, _ in collections.Counter("".join(tr)).most_common(NP) if x.isalpha()]
        ix = {x: i + 1 for i, x in enumerate(alf)}
        s = [0, 0, 0]
        for w in tr:
            s += [ix[x] for x in w if x in ix] + [0]
        A = NP + 1
        C, P = np.array(s), None
        for n in range(1, 5):                     # Witten-Bell, como en la 99
            c = np.zeros(len(C) - n + 1, dtype=np.int64)
            for k in range(n):
                c = c * A + C[k:len(C) - n + 1 + k]
            M = np.bincount(c, minlength=A ** n).reshape(-1, A).astype(float)
            if P is None:
                P = ((M + .5) / (M + .5).sum()).reshape(1, A)
                continue
            T, N = (M > 0).sum(1, keepdims=True), M.sum(1, keepdims=True)
            b = np.tile(P, (A, 1))
            P = np.where(N + T > 0, (M + T * b) / np.maximum(N + T, 1e-12), b)
        _M[l] = np.log2(np.maximum(P, 1e-12)).astype(np.float32).ravel(), alf, {w for w, n in collections.Counter(tr).items() if n >= 2 or len(w) > 5}
    return _M[l]


def partir(ws, inv):
    """Principio, medios y final de cada palabra distinta, del modo más probable con las piezas inv (tres listas); None si no se puede. Las frecuencias se aprenden en seis vueltas."""
    c = collections.Counter(ws)
    p = [{x: 1 / len(I) for x in I} for I in inv]
    out = {}
    for _ in range(6):
        out, n = {}, [collections.Counter() for _ in inv]
        lp = [{x: math.log(v) for x, v in q.items()} for q in p]
        for w in c:
            L = len(w)
            mej = [(-1e9, None)] * (L + 1)                     # mejor modo de llegar a i con principio y medios
            for k in range(1, min(6, L) + 1):
                if w[:k] in lp[0]:
                    mej[k] = (lp[0][w[:k]], [(0, w[:k])])
            for i in range(1, L):
                if mej[i][1]:
                    for k in range(1, min(6, L - i) + 1):
                        x = w[i:i + k]
                        if x in lp[1] and mej[i][0] + lp[1][x] > mej[i + k][0] and i + k < L:
                            mej[i + k] = (mej[i][0] + lp[1][x], mej[i][1] + [(1, x)])
            b = (lp[0][w] - 1, [(0, w)]) if w in lp[0] else (-1e9, None)
            for k in range(1, min(6, L - 1) + 1):
                x = w[L - k:]
                if x in lp[2] and mej[L - k][1] and mej[L - k][0] + lp[2][x] > b[0]:
                    b = (mej[L - k][0] + lp[2][x], mej[L - k][1] + [(2, x)])
            out[w] = b[1]
            for j, x in b[1] or []:
                n[j][x] += min(c[w], 5)
        p = [{x: (q[x] + .5) / (sum(q.values()) + .5 * len(I)) for x in I} for q, I in zip(n, inv)]
    return out


@njit(cache=False)
def recocer(T, ini, peso, K, LP, A, np_, pasos, t0, t1, sem, de, dini, suelo):
    """Cambia entre sí las letras de dos piezas del mismo sitio. de/dini: palabras en que sale cada pieza."""
    np.random.seed(sem)
    n = len(ini) - 1

    def una(i):
        a = b = c = 0
        t = 0.0
        for j in range(ini[i], ini[i + 1]):
            x = K[T[j]]
            t += LP[((a * A + b) * A + c) * A + x]
            a, b, c = b, c, x
        t += LP[((a * A + b) * A + c) * A]
        n0 = suelo * (ini[i + 1] - ini[i] + 1)                 # lo que valdría como palabra sin sentido
        x = max(t, n0)
        return peso[i] * (x + np.log2(2.0 ** (t - x) + 2.0 ** (n0 - x)))
    v = np.zeros(n)
    for i in range(n):
        v[i] = una(i)
    marca, lista, nuevo = np.full(n, -1, np.int64), np.zeros(n, np.int64), np.zeros(n)
    for q in range(pasos):
        s = np.random.randint(3) * np_
        u, w = s + np.random.randint(np_), s + np.random.randint(np_)
        if u == w:
            continue
        K[u], K[w] = K[w], K[u]
        d, m = 0.0, 0
        for z in (u, w):
            for j in range(dini[z], dini[z + 1]):
                i = de[j]
                if marca[i] != q:
                    marca[i] = q
                    lista[m] = i
                    nuevo[m] = una(i)
                    d += nuevo[m] - v[i]
                    m += 1
        if d >= 0 or np.random.random() < np.exp(d / (t0 * (t1 / t0) ** (q / pasos))):
            for k in range(m):
                v[lista[k]] = nuevo[k]
        else:
            K[u], K[w] = K[w], K[u]
    return v.sum()


def texto(caso, l):
    """(palabras, por cada una la palabra llana o None, piezas de cada sitio)."""
    F = p125.fondo()["piezas"]
    inv = [list(F[j][:NP]) for j in (0, 1, 2)]
    if caso.startswith("relleno"):
        nom = LENGUAS[l][1]
        r, sem = float(caso.split()[1]), SEED + 17
        its, marcas, f, _ = p130.generar(nom, "completo", r, sem)
        ws = p130.llano(nom)
        n = len(collections.Counter(x for w in ws for x in w))
        return its, [None if k is None else ws[k % len(ws)] for k in marcas], [I[:n] for I in inv]
    if caso.startswith("Voynich"):
        c = [collections.Counter() for _ in range(3)]                  # como en la 125: cadenas de uno a tres signos por sitio, las más usadas en ese mismo texto
        for _, L in td.voynich(caso[-1]):
            for w in map(td.signos, L):
                for k in (1, 2, 3):
                    for i in range(len(w) - k + 1):
                        c[0 if i == 0 else 2 if i + k == len(w) else 1][w[i:i + k]] += 1
        return td.recortar(td.voynich(caso[-1]), p130.N), None, [[td.eva(x) for x, _ in y.most_common(NP)] for y in c]
    if caso == "escriba de la 131":
        m = td.json.loads(td.rutas(p131.NOMBRE)[0].read_text(encoding="utf-8"))["elegido"]
        return p131.generar(m, p131.NUEVOS[1], SEED + 40), None, inv
    return td.escriba(caso, SEED + 40, p130.N), None, inv


def repartir(tipos, inv, K, LP):
    """Vuelve a partir cada palabra con la clave K, del modo que más se parece a la lengua (si no se puede de ninguno, None)."""
    A, val = NP + 1, [{x: int(K[j * NP + i]) for i, x in enumerate(I)} for j, I in enumerate(inv)]
    out = {}
    for w in tipos:
        L, est = len(w), [dict() for _ in range(len(w) + 1)]

        def meter(i, e, v, camino):
            if e not in est[i] or est[i][e][0] < v:
                est[i][e] = (v, camino)
        for k in range(1, min(6, L) + 1):
            x = val[0].get(w[:k])
            if x is not None:
                meter(k, (0, 0, x), LP[x], [(0, w[:k])])
        fin = [(v + LP[x], c) for (_, _, x), (v, c) in est[L].items()]
        est[L] = {}
        for i in range(1, L):
            for (a, b, c), (v, cam) in est[i].items():
                h = ((a * A + b) * A + c) * A
                for k in range(1, min(6, L - i) + 1):
                    p = w[i:i + k]
                    if i + k < L and p in val[1]:
                        meter(i + k, (b, c, val[1][p]), v + LP[h + val[1][p]], cam + [(1, p)])
                    if i + k == L and p in val[2]:
                        x = val[2][p]
                        fin.append((v + LP[h + x] + LP[((b * A + c) * A + x) * A], cam + [(2, p)]))
        out[w] = max(fin, key=lambda f: f[0])[1] if fin else None
    return out


def tarea(a):
    caso, l, k = a
    LP, alf, dic = modelo(l)
    its, ver, inv = texto(caso, l)
    ws = [w for _, L in its for w in L]
    c, P, K = collections.Counter(ws), partir(ws, inv), None
    ix, rng = {(j, x): j * NP + i for j, I in enumerate(inv) for i, x in enumerate(I)}, np.random.default_rng([SEED, k])
    for ronda in range(4):
        tipos = [w for w in c if P[w]]
        T = np.array([ix[p] for w in tipos for p in P[w]], np.int64)
        ini = np.r_[0, np.cumsum([len(P[w]) for w in tipos])]
        peso = np.array([1 + math.log2(c[w]) for w in tipos])
        pal = np.repeat(np.arange(len(tipos)), np.diff(ini))
        q = [np.unique(pal[T == u]) for u in range(3 * NP)]
        if K is None:
            u1 = np.bincount(np.array([alf.index(x) + 1 for w in _M["t", l] for x in w if x in alf]), minlength=NP + 1)
            K = np.zeros(3 * NP, np.int64)
            for j in range(3):                                         # la pieza más usada, con la letra más usada, con algo de azar
                n = np.array([peso[pal[T == j * NP + i]].sum() for i in range(NP)]) + 1.0
                K[j * NP + np.argsort(-n * np.exp(rng.normal(0, .5, NP)))] = np.argsort(-u1[1:], kind="stable") + 1
        v = recocer(T, ini, peso, K, LP, NP + 1, NP, PASOS if ronda == 0 else PASOS // 4, T0 if ronda == 0 else 15.0, 1.0, SEED + 10 * k + ronda, np.concatenate(q).astype(np.int64), np.r_[0, np.cumsum([len(x) for x in q])], SUELO)
        letra = [" "] + alf + ["?"] * (NP - len(alf))
        sale = {w: "".join(letra[K[u]] for u in T[ini[i]:ini[i + 1]]) for i, w in enumerate(tipos)}
        nota = v / float((peso * (np.diff(ini) + 1)).sum())
        if ronda < 3:
            P = {**P, **repartir(tipos, inv, K, LP)}
    s = {x for x in sale.values() if 4 <= len(x) <= 7}
    f = {"lengua": l, "caso": caso, "arranque": k, "se_parten": sum(c[w] for w in tipos) / len(ws), "nota": nota, "distintas_4_a_7": len(s), "diccionario": sum(x in dic for x in s) / max(1, len(s))}
    if ver:
        m = [(sale.get(w), y) for w, y in zip(ws, ver) if y and len(y) >= 4]
        f["lee"] = sum(x == y for x, y in m) / len(m)
        f["parte_con_mensaje"] = sum(y is not None for y in ver) / len(ver)
    f["ejemplo"] = " ".join(sale.get(w, "·") for w in ws[300:312])
    return f


def orden(a):
    """Método de la 95: orden más allá del contacto, antes y después del filtro."""
    caso, l = a
    its = texto(caso, l)[0]
    m = p95.filtrar([L for _, L in its])
    fil = [(pg, [w for w, x in zip(L, z) if not x]) for (pg, L), z in zip(its, m)]
    o = {"lengua": l, "caso": caso, "quitadas": sum(map(sum, m)) / sum(len(L) for _, L in its)}
    for n, x in (("antes", its), ("despues", fil)):
        x = p95.recortar(x)
        o[f"orden_{n}"] = p95.orden_sin_contacto([L for _, L in x], [pg for pg, _ in x], random.Random(SEED))
    return o


def correr(casos):
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(tarea, [(c, l, k) for c, l in casos for k in range(2 if td.PILOTO else ARRANQUES)]))
        O = {(o["caso"], o["lengua"]): o for o in ex.map(orden, casos)}
    R = []
    for c, l in casos:
        g = max((f for f in F if (f["caso"], f["lengua"]) == (c, l)), key=lambda f: f["nota"])
        R.append({**{k: g.get(k, "") for k in ("lengua", "caso", "parte_con_mensaje", "se_parten", "nota", "lee", "distintas_4_a_7", "diccionario")}, **{k: O[c, l][k] for k in ("quitadas", "orden_antes", "orden_despues")}, "ejemplo": g["ejemplo"]})
    return F, R


def calibrar():
    F, R = correr([(c, l) for l in LENGUAS for c in [f"relleno {r}" for r in RELLENO] + NEG])
    td.mostrar(R)
    neg = {l: max(f["diccionario"] for f in R if f["lengua"] == l and f["caso"] in NEG) for l in LENGUAS}
    umbral = {l: (neg[l] + next(f["diccionario"] for f in R if (f["lengua"], f["caso"]) == (l, "relleno 0.8"))) / 2 for l in LENGUAS}
    print(neg, umbral)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    td.pog.escribir(f"{NOMBRE}_calibracion_resumen.csv", R)
    td.registrar(135, NOMBRE, __file__, controles=R, mayor_negativo=neg, umbral=umbral, script_130_sha256=td.pog.sha(p130.__file__), script_131_sha256=td.pog.sha(p131.__file__), script_95_sha256=td.pog.sha(p95.__file__), lo_ya_visto=VISTO, regla=__doc__.split("Regla: ")[1].split("Al lado")[0], prediccion=PREDICCION)


VISTO = "Los controles se han visto en la calibración: esta prueba solo registra lo que se espera del Voynich."
PREDICCION = ["El Voynich B no parece un mensaje en ninguna de las dos lenguas.", "El Voynich A tampoco."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F, R = correr([(f"Voynich {x}", l) for l in LENGUAS for x in "AB"])
    for f in R:
        f.update(mayor_negativo=d["mayor_negativo"][f["lengua"]], umbral=d["umbral"][f["lengua"]], parece_mensaje=bool(f["diccionario"] >= d["umbral"][f["lengua"]]))
    for i, x in enumerate("BA"):
        R[i].update(prediccion=i + 1, se_cumple=not any(f["parece_mensaje"] for f in R if f["caso"][-1] == x))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(R)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
