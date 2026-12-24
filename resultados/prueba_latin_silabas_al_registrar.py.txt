"""Prueba 132: ¿ENCAJA EL VOYNICH CON UN LATÍN CIFRADO POR SÍLABAS, CON UN MÉTODO QUE SÍ LO LEE? (PREDICCIÓN SELLADA)

La 128 dejó sin comprobar el latín por sílabas: solo leía el 20 % de las palabras de su control. El modelo es el mismo (cada pieza de palabra vale una de las 300 sílabas más frecuentes u «otra»; la nota
mira parejas de sílabas y el reparto). Cambian, elegido solo con textos cifrados por nosotros:
  modelo    los manuscritos medievales de CREMMA entran sin sus palabras abreviadas (quedan 24.801 de 57.292), que ensuciaban el modelo, y se escriben igual u y v, i y j;
  búsqueda  la misma, escrita para leer la memoria seguida: unas quince veces más rápida. Se dan 24.000 vueltas en vez de 600.
Medida: nota de la mejor clave con el orden real menos la de la mejor con las palabras barajadas, en bits por sílaba.
Control positivo: Descartes, que el modelo no ha visto, con una clave distinta de la usada al ajustar. Negativos: los escribas sin mensaje de la 78 y la 110.
Un modelo CUENTA si su control se lee (la mitad de las palabras o más bien leídas) y su diferencia pasa en 0,1 bits a la del mayor negativo. Si no lee su control no se aplica al Voynich.
Regla: un texto ENCAJA si su diferencia llega a la mitad de la del control y pasa en 0,05 bits a la del mayor negativo.

Uso:  python3 -I analisis/prueba_latin_silabas.py <carpeta_proyecto> calibrar|comprobar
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
SEED, NOMBRE, VUELTAS, T0, ARRANQUES, PROCESOS, LEE = 20261332, "prueba_latin_silabas", 24000, 60.0, 8, 8, .5
TAM = {"B": 23000, "A": 11000}
NEGATIVOS = ["escriba de la 78", "escriba de la 110"]
_M = {}


def silabas(ws):
    return [s for w in ws for s in p99.pef.silabas(pn.limpiar(w).replace("v", "u").replace("j", "i")) if s]


def modelo():
    """(tabla de parejas, frecuencias, tamaño, sílabas del texto del control)."""
    if not _M:
        tr, te = p99.corpus("sílabas", "latín")
        limpias = [w for _, L in td.manuscritos(10 ** 9) for w in L if len(pn.limpiar(w)) == len(w)]
        sa, sb = silabas(tr + limpias), silabas(te)
        ix = {s: i for i, (s, _) in enumerate(collections.Counter(sa).most_common(p99.S))}
        LP, q = p99.witten_bell(np.array([ix.get(s, p99.S) for s in sa]), p99.S + 1, 2)
        _M["m"] = LP, q, p99.S + 1, [ix.get(s, p99.S) for s in sb], len(sa)
    return _M["m"][:4]


def texto(caso, n):
    if caso == "control":
        _, _, A, ids = modelo()
        p99.N, viejo = n, p99.N
        c, v = p99.cifrar_silabas(ids, A, SEED)
        p99.N = viejo
        return c, v
    its = td.voynich(caso[-1]) if caso.startswith("Voynich") else td.escriba(caso, SEED, n + 500)
    return [w for _, L in its for w in L][:n], None


@njit(fastmath=True)
def buscar(let, clave, ini, pos, F, G, cnt, vueltas, t0, t1, frec, sem):
    """F[a, b] = log2 P(b | a); G es F traspuesta. En cada paso se sortea la lectura de una pieza según la nota de todas las sílabas."""
    np.random.seed(sem)
    L, A = len(let), F.shape[0]
    S, lg = np.empty(A, np.float32), np.zeros(L + 2, np.float32)
    for i in range(1, L + 2):
        lg[i] = i * np.log2(i / L)
    for v in range(vueltas):
        t = t0 * (t1 / t0) ** (v / max(1, vueltas - 1))
        for u in np.random.permutation(len(clave)):
            a, f = clave[u], frec[u]
            cnt[a] -= f
            for c in range(A):
                S[c] = lg[cnt[c]] - lg[cnt[c] + f]
            for j in range(ini[u], ini[u + 1]):
                q = pos[j]
                if q > 0:
                    r = F[let[q - 1]]
                    for c in range(A):
                        S[c] += r[c]
                if q < L - 1:
                    r = G[let[q + 1]]
                    for c in range(A):
                        S[c] += r[c]
            mx, tot = S.max(), 0.0
            for c in range(A):
                S[c] = np.exp((S[c] - mx) * 0.6931472 / t)
                tot += S[c]
            x, c = np.random.random() * tot, 0
            while c < A - 1 and x > S[c]:
                x -= S[c]
                c += 1
            clave[u] = c
            cnt[c] += f
            if c != a:
                for j in range(ini[u], ini[u + 1]):
                    let[pos[j]] = c


def tarea(a):
    caso, tam, barajar, k = a
    LP, q, A, _ = modelo()
    n = TAM[tam]
    pal, ver = texto(caso, n)
    corte = pni.segmentar(pal, round(pni.UMBRAL_UNIDAD * n / 10000))
    if barajar:
        pal = random.Random(SEED + 9).sample(pal, len(pal))
    nu, tok = pni.unidades(pal, corte)
    flujo = np.array([u for t in tok for u in t], dtype=np.int64)
    sem = SEED + 100 * barajar + k
    pp = [np.nonzero(flujo == u)[0] for u in range(nu)]
    frec = np.array([len(p) for p in pp])
    clave = np.random.default_rng(sem).choice(A, size=nu, p=q)
    let, F = clave[flujo], LP.reshape(A, A).copy()
    buscar(let, clave, np.r_[0, np.cumsum(frec)], np.concatenate(pp), F, F.T.copy(), np.bincount(let, minlength=A), 30 if td.PILOTO else VUELTAS, T0, 1.0, frec, sem)
    f = {"caso": caso, "tamano": tam, "orden": "barajado" if barajar else "real", "arranque": k, "palabras": len(pal), "piezas": nu, "nota": p99.nota(clave[flujo], LP, q, A, 2, 0.0)}
    if ver and not barajar:
        f["acierto"] = float(np.mean([[int(clave[u]) for u in t] == y for t, y in zip(tok, ver)]))
        f["nota_verdadera"] = p99.nota(np.array([z for y in ver for z in y]), LP, q, A, 2, 0.0)
    return f


def correr(casos):
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(tarea, [(c, t, b, k) for c, t in casos for b in (0, 1) for k in range(ARRANQUES)]))
    R = []
    for c, t in casos:
        g = [f for f in F if (f["caso"], f["tamano"]) == (c, t)]
        r, b = (max((f for f in g if f["orden"] == o), key=lambda f: f["nota"]) for o in ("real", "barajado"))
        R.append({"tamano": t, "caso": c, "palabras": r["palabras"], "piezas": r["piezas"], "nota_real": r["nota"], "nota_barajada": b["nota"], "diferencia": r["nota"] - b["nota"], "acierto": r.get("acierto", ""),
                  "nota_verdadera": r.get("nota_verdadera", "")})
    return F, R


def calibrar():
    F, R = correr([("control", t) for t in TAM])
    td.mostrar(R)
    F2, R2 = correr([(c, f["tamano"]) for f in R if f["acierto"] >= LEE or td.PILOTO for c in NEGATIVOS])
    td.mostrar(R2)
    F, R, reglas = F + F2, R + R2, {}
    for t in TAM:
        c = next(f for f in R if (f["caso"], f["tamano"]) == ("control", t))
        neg = [f["diferencia"] for f in R if f["caso"] != "control" and f["tamano"] == t]
        reglas[t] = {"control": c["diferencia"], "acierto_control": c["acierto"], "cuenta": False}
        if neg:
            reglas[t].update(mayor_negativo=max(neg), umbral=max(.5 * c["diferencia"], max(neg) + .05), cuenta=bool(c["acierto"] >= LEE and c["diferencia"] >= max(neg) + .1))
    print(reglas)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    td.pog.escribir(f"{NOMBRE}_calibracion_resumen.csv", R)
    td.registrar(132, NOMBRE, __file__, reglas=reglas, script_99_sha256=td.pog.sha(p99.__file__), lo_ya_visto=VISTO, regla=__doc__.split("Un modelo CUENTA")[1].split("Uso:")[0], prediccion=PREDICCION)


VISTO = ("Prueba 99, con 10.000 palabras y un método que no leía su control: 0,096 bits en el Voynich B y 0,008 en el A. En la 128 el latín no se aplicó al Voynich. El modelo, la temperatura y las vueltas se han elegido con Descartes "
         "cifrado con otra clave, sin mirar el Voynich.")
PREDICCION = ["El Voynich B no encaja con el latín por sílabas.", "Se queda por debajo de la tercera parte de la diferencia del control."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F, R = correr([(f"Voynich {t}", t) for t in TAM if d["reglas"][t]["cuenta"]])
    for f in R:
        r = d["reglas"][f["tamano"]]
        f.update({k: r[k] for k in ("control", "acierto_control", "mayor_negativo", "umbral")}, encaja=bool(f["diferencia"] >= r["umbral"]))
    b = next((f for f in R if f["tamano"] == "B"), None)
    if b:
        b.update(prediccion_1_se_cumple=not b["encaja"], prediccion_2_se_cumple=bool(b["diferencia"] < b["control"] / 3))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(R)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
