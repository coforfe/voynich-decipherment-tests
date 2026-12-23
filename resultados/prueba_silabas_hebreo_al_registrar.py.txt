"""Prueba 128: UN MÉTODO QUE SÍ LEE LOS CONTROLES EN HEBREO Y POR SÍLABAS, Y LO QUE DICE DEL VOYNICH (PREDICCIÓN SELLADA)

La 99 dejó sin comprobar el hebreo y las piezas que valen una sílaba: no recuperaba sus propios controles (4 % de las palabras en hebreo, 38 % en italiano y 11 % en latín). El modelo es el mismo; cambian:
  búsqueda  en cada paso se quita la lectura de una pieza y se calcula a la vez la nota de todas las letras (o de las 301 sílabas); se sortea una según su nota, con temperatura cada vez más
            baja. La 99 probaba una al azar;
  texto     23.000 palabras cifradas en vez de 10.000 (el Voynich B entero). El Voynich A solo tiene unas 11.000: se prueba aparte, con controles de su tamaño;
  modelo    para el latín por sílabas se añaden a César y Plinio los manuscritos medievales de CREMMA.
Medida de la 99: nota de la mejor clave con el orden real menos la de la mejor con las palabras barajadas, en bits por letra o por sílaba.
Controles positivos: Nissim de Gerona, Boccaccio y Descartes, cifrados como en la 99, que el modelo no ha visto. Negativos: los escribas sin mensaje de la 78 y la 110.
Un modelo CUENTA si su control se lee (la mitad de las palabras o más bien leídas) y su diferencia pasa en 0,1 bits a la del mayor negativo. Los que no leen su control no se aplican al Voynich.
Regla: un texto ENCAJA si su diferencia llega a la mitad de la del control y pasa en 0,05 bits a la del mayor negativo.

Uso:  python3 -I analisis/prueba_silabas_hebreo.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_piezas_lenguas as p99  # noqa: E402
import tanda_diez as td  # noqa: E402

pni, pn = p99.pni, p99.pn
SEED, NOMBRE = 20261328, "prueba_silabas_hebreo"
MODELOS = {"hebreo, letras": dict(orden=4, mu=1.0, vueltas=1500, t0=60.0, arranques=16), "italiano, sílabas": dict(orden=2, mu=0.0, vueltas=500, t0=60.0, arranques=10),
           "latín, sílabas": dict(orden=2, mu=0.0, vueltas=600, t0=60.0, arranques=14)}
TAM = {"B": 23000, "A": 11000}
LEE = .5
NEGATIVOS = ["escriba de la 78", "escriba de la 110"]
_M = {}


def modelo(m):
    """(tabla, frecuencias, tamaño del alfabeto, símbolos del texto del control)."""
    if m not in _M:
        if m == "latín, sílabas":
            tr, te = p99.corpus("sílabas", "latín")
            tr = tr + [w for _, L in td.manuscritos(10 ** 9) for w in L]
            sa, sb = ([s for w in x for s in p99.pef.silabas(pn.limpiar(w)) if s] for x in (tr, te))
            ix = {s: i for i, (s, _) in enumerate(collections.Counter(sa).most_common(p99.S))}
            _M[m] = *p99.witten_bell(np.array([ix.get(s, p99.S) for s in sa]), p99.S + 1, 2), p99.S + 1, [ix.get(s, p99.S) for s in sb]
        else:
            _M[m] = p99.modelo(*(("letras", "hebreo") if m[0] == "h" else ("sílabas", "italiano")))
    return _M[m]


def texto(caso, m, n):
    """(palabras, verdad o None)."""
    if caso == "control":
        _, _, A, ids = modelo(m)
        if m == "hebreo, letras":
            pni.N, viejo = n, pni.N
            c, v = pni.naibbe("".join(pni.ALF[i] for i in ids[:2 * n]), random.Random(SEED))
            pni.N = viejo
            return c, [[pni.IDX[x] for x in t] for t in v]
        p99.N, viejo = n, p99.N
        c, v = p99.cifrar_silabas(ids, A, SEED)
        p99.N = viejo
        return c, v
    its = td.voynich(caso[-1]) if caso.startswith("Voynich") else td.escriba(caso, SEED, n + 500)
    return [w for _, L in its for w in L][:n], None


@njit(fastmath=True)
def buscar(let, clave, ini, pos, LP, A, orden, cnt, logq, mu, vueltas, t0, t1, frec, sem):
    np.random.seed(sem)
    L, S, pot = len(let), np.empty(A), np.ones(orden, np.int64)
    lg = np.zeros(L + 2)
    for i in range(1, L + 2):
        lg[i] = i * np.log2(i / L)
    for k in range(orden - 2, -1, -1):
        pot[k] = pot[k + 1] * A
    for v in range(vueltas):
        t = t0 * (t1 / t0) ** (v / max(1, vueltas - 1))
        for u in np.random.permutation(len(clave)):
            a, f = clave[u], frec[u]
            cnt[a] -= f
            for c in range(A):
                S[c] = lg[cnt[c]] - lg[cnt[c] + f] + mu * f * logq[c]
            for j in range(ini[u], ini[u + 1]):
                for k in range(orden):                 # la pieza ocupa el lugar k de la ventana
                    s = pos[j] - k
                    if s < 0 or s + orden > L:
                        continue
                    x = 0
                    for m in range(orden):
                        if m != k:
                            x += let[s + m] * pot[m]
                    for c in range(A):
                        S[c] += LP[x + c * pot[k]]
            mx, tot = S.max(), 0.0
            for c in range(A):
                S[c] = 2.0 ** ((S[c] - mx) / t)
                tot += S[c]
            r, c = np.random.random() * tot, 0
            while c < A - 1 and r > S[c]:
                r -= S[c]
                c += 1
            clave[u] = c
            cnt[c] += f
            if c != a:
                for j in range(ini[u], ini[u + 1]):
                    let[pos[j]] = c


def tarea(a):
    caso, m, tam, barajar, k = a
    LP, q, A, _ = modelo(m)
    P, n = MODELOS[m], TAM[tam]
    pal, ver = texto(caso, m, n)
    corte = pni.segmentar(pal, round(pni.UMBRAL_UNIDAD * n / 10000))
    if barajar:
        pal = random.Random(SEED + 9).sample(pal, len(pal))
    nu, tok = pni.unidades(pal, corte)
    flujo = np.array([u for t in tok for u in t], dtype=np.int64)
    sem = SEED + 1000 * list(MODELOS).index(m) + 100 * barajar + k
    pp = [np.nonzero(flujo == u)[0] for u in range(nu)]
    frec = np.array([len(p) for p in pp])
    clave = np.random.default_rng(sem).choice(A, size=nu, p=q)
    let = clave[flujo]
    buscar(let, clave, np.r_[0, np.cumsum(frec)], np.concatenate(pp), LP, A, P["orden"], np.bincount(let, minlength=A), np.log2(q), P["mu"], P["vueltas"], P["t0"], 1.0, frec, sem)
    f = {"caso": caso, "modelo": m, "tamano": tam, "orden": "barajado" if barajar else "real", "arranque": k, "palabras": len(pal), "piezas": nu, "nota": p99.nota(clave[flujo], LP, q, A, P["orden"], P["mu"])}
    if ver and not barajar:
        f["acierto"] = float(np.mean([[int(clave[u]) for u in t] == y for t, y in zip(tok, ver)]))
        f["nota_verdadera"] = p99.nota(np.array([z for y in ver for z in y]), LP, q, A, P["orden"], P["mu"])
    return f


def correr(casos):
    """casos: (texto, tamaño, modelo)."""
    T = sorted(((c, m, t, b, k) for c, t, m in casos for b in (0, 1) for k in range(MODELOS[m]["arranques"])), key=lambda a: a[1][0] == "h")
    with ProcessPoolExecutor(10) as ex:
        F = list(ex.map(tarea, T))
    R = []
    for c, t, m in casos:
        g = [f for f in F if (f["caso"], f["modelo"], f["tamano"]) == (c, m, t)]
        r, b = (max((f for f in g if f["orden"] == o), key=lambda f: f["nota"]) for o in ("real", "barajado"))
        R.append({"modelo": m, "tamano": t, "caso": c, "palabras": r["palabras"], "piezas": r["piezas"], "nota_real": r["nota"], "nota_barajada": b["nota"], "diferencia": r["nota"] - b["nota"],
                  "acierto": r.get("acierto", ""), "nota_verdadera": r.get("nota_verdadera", ""),
                  "arranques_cerca_de_la_mejor": sum(f["orden"] == "real" and f["nota"] > r["nota"] - .05 for f in g)})
    return F, R


def calibrar():
    F, R = correr([("control", t, m) for t in TAM for m in MODELOS])
    F2, R2 = correr([(c, f["tamano"], f["modelo"]) for f in R if f["acierto"] >= LEE for c in NEGATIVOS])      # solo los modelos que leen su control
    F, R, reglas = F + F2, R + R2, {}
    for t in TAM:
        for m in MODELOS:
            c = next(f for f in R if (f["caso"], f["modelo"], f["tamano"]) == ("control", m, t))
            if c["acierto"] < LEE:
                reglas[f"{m} · {t}"] = {"control": c["diferencia"], "acierto_control": c["acierto"], "cuenta": False}
                continue
            neg = max(f["diferencia"] for f in R if f["caso"] != "control" and (f["modelo"], f["tamano"]) == (m, t))
            reglas[f"{m} · {t}"] = {"control": c["diferencia"], "acierto_control": c["acierto"], "mayor_negativo": neg, "umbral": max(.5 * c["diferencia"], neg + .05), "cuenta": bool(c["diferencia"] >= neg + .1)}
    td.mostrar(R)
    for k, v in reglas.items():
        print(k, {a: round(b, 3) for a, b in v.items()})
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    td.pog.escribir(f"{NOMBRE}_calibracion_resumen.csv", R)
    td.registrar(128, NOMBRE, __file__, reglas=reglas, script_99_sha256=td.pog.sha(p99.__file__), lo_ya_visto=VISTO, regla=__doc__.split("Un modelo CUENTA")[1].split("Uso:")[0], prediccion=PREDICCION)


VISTO = ("Prueba 99, con la búsqueda anterior y 10.000 palabras: en el Voynich B, 0,030 bits en hebreo, 0,051 en italiano por sílabas y 0,096 en latín por sílabas; en el A, 0,003, 0,032 y 0,008. Aquí la búsqueda se ha elegido solo con "
         "textos cifrados por nosotros.")
PREDICCION = ["El Voynich B no encaja con ningún modelo que cuente.", "El Voynich A, tampoco.", "En todos los modelos que cuenten, el Voynich B se queda por debajo de la tercera parte de la diferencia del control."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F, R = correr([(f"Voynich {t}", t, m) for t in TAM for m in MODELOS if d["reglas"][f"{m} · {t}"]["cuenta"]])
    for f in R:
        r = d["reglas"][f"{f['modelo']} · {f['tamano']}"]
        f.update({k: r[k] for k in ("control", "acierto_control", "mayor_negativo", "umbral", "cuenta")}, encaja=bool(f["diferencia"] >= r["umbral"]))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    en = lambda x: [f for f in R if f["tamano"] == x and f["cuenta"]]   # noqa: E731
    for i, v in enumerate((not any(f["encaja"] for f in en("B")), not any(f["encaja"] for f in en("A")), all(f["diferencia"] < f["control"] / 3 for f in en("B")))):
        R[i].update(prediccion=i + 1, se_cumple=v)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(R)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
