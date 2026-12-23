"""Prueba 119: ¿SON «p» Y «f» OTRAS LETRAS DISFRAZADAS EN LA PRIMERA LÍNEA? (PREDICCIÓN SELLADA)

Las «p» y «f» están sobre todo en la primera línea del párrafo. Stafford (2022) nombra dos mecanismos sin probarlos: que una «k» se convierta en «p», o que lo haga «ke».
Si la «p» es un disfraz de X, al deshacerlo las palabras de la primera línea vuelven a ser las de las demás líneas.
Datos: palabras con p (o f) de la primera línea, sin la primera del párrafo. Signos: ch, sh, cth, ckh cuentan como uno.
Modelo de las demás líneas: P(palabra) = 0,8 * su frecuencia + 0,2 * una cadena de tríos de signos.
Para cada X (todas las cadenas de uno a tres signos con 150 usos o más, «ke», «te» y las mezclas «k o t» y «ke o te»):
  PUNTOS   media de log2 P(palabra con X en vez de p) + log2 q + (n_X/n_p) log2(1-q), con q = parte de las X de esas líneas que se habría disfrazado: así una X que sigue
           apareciendo en la primera línea pierde puntos. Gana la X con más puntos;
  ENCAJE   media de log2 P de las palabras restauradas, menos la de las palabras de las otras líneas que llevan X (sin contarse a sí mismas), menos lo mismo en las palabras
           sin p ni f de la primera línea (que ya son algo distintas). Cero: las restauradas son como las demás palabras con X.
  CUENTA   las X que faltan en la primera línea (según lo que hay en las demás), entre las p que hay de más. En un disfraz de verdad, cada p de más es una X de menos: cerca de 1.
Controles positivos: en líneas cualesquiera (no primeras) se disfraza de p el 90 % de una X conocida: hay que recuperarla, y da el ENCAJE de un disfraz de verdad.
Controles negativos: letras que nadie propone como disfraz (t, k, d, ch, sh, l, r) se tratan como si fueran desconocidas: dan el ENCAJE y la CUENTA de una letra propia.
En el piloto se vio que dos letras propias pero gemelas (t y k, sh y ch) encajan casi como un disfraz: el ENCAJE solo sirve para descartar, y por eso se añadió la CUENTA.
Regla, con la mejor X: DESCARTADO si el ENCAJE no llega al 5 % más bajo de los positivos; DISFRAZ si llega y la CUENTA cae en el 95 % central de los positivos; si no, GEMELA: letra
propia que se usa como X, o disfraz solo a medias.

Uso:  python3 -I analisis/prueba_letras_disfrazadas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tanda_diez as td  # noqa: E402

SEED, NOMBRE = 20261319, "prueba_letras_disfrazadas"
PLANTADAS, REPES, PARTE = ["k", "t", "ke", "te", "k|t", "ke|te"], 20, 0.9
PROPIAS = ["t", "k", "d", "C", "S", "l", "r"]


def lineas(lengua):
    """(primeras sin su primera palabra, demás líneas), en signos."""
    a, b = [], []
    for pg, L in td.voynich(lengua):
        L = [td.signos(w) for w in L]
        (a if pg[1] else b).append(L[1:] if pg[1] else L)
    return a, b


class Modelo:
    def __init__(self, palabras):
        self.c, self.n = collections.Counter(palabras), len(palabras)
        self.t3, self.t2 = collections.Counter(), collections.Counter()
        for w, k in self.c.items():
            x = "^^" + w + "$"
            for i in range(2, len(x)):
                self.t3[x[i - 2:i + 1]] += k
                self.t2[x[i - 2:i]] += k
        self.V = len({x for w in self.c for x in w}) + 1
        self.memo = {}

    def cadena(self, w):
        if w not in self.memo:
            x, v = "^^" + w + "$", 1.0
            for i in range(2, len(x)):
                v *= (self.t3[x[i - 2:i + 1]] + .1) / (self.t2[x[i - 2:i]] + .1 * self.V)
            self.memo[w] = v
        return self.memo[w]

    def p(self, w, fuera=0):
        return .8 * max(self.c[w] - fuera, 0) / self.n + .2 * self.cadena(w)


def candidatas(resto, letra):
    c = collections.Counter(w[i:i + k] for L in resto for w in L for k in (1, 2, 3) for i in range(len(w) - k + 1))
    return sorted(x for x, n in c.items() if (n >= 150 or x in PLANTADAS) and letra not in x) + [x for x in PLANTADAS if "|" in x and letra not in x]


def medir(prim, resto, letra, cand=None):
    M = Modelo([w for L in resto for w in L if letra not in w])
    pal = [w for L in prim for w in L]
    con = [w for w in pal if letra in w]
    sin = [w for w in pal if not set(w) & {letra, "p", "f"}]
    otras = [w for w in M.c.elements() if not set(w) & {"p", "f"}]
    cero = statistics.mean(np.log2(M.p(w)) for w in sin) - statistics.mean(np.log2(M.p(w, 1)) for w in otras)
    todas = [w for L in resto for w in L]
    de_mas = len(con) - len(pal) * sum(letra in w for w in todas) / len(todas)
    out = []
    for X in cand or candidatas(resto, letra):
        xs = X.split("|")
        lp = statistics.mean(np.log2(sum(M.p(w.replace(letra, x)) for x in xs)) for w in con)
        nx = sum(sum(w.count(x) for x in xs) for w in pal if letra not in w)
        q = len(con) / (len(con) + nx)
        esperadas = len(pal) * sum(sum(w.count(x) for x in xs) for w in todas if letra not in w) / len(todas)
        canal = np.log2(q) + (nx / len(con) * np.log2(1 - q) if nx else 0)
        refx = [w for w in otras if any(x in w for x in xs)]
        if len(refx) < 30:
            continue
        ref = statistics.mean(np.log2(M.p(w, 1)) for w in refx)
        out.append({"X": X, "casos": len(con), "puntos": float(lp + canal), "encaje": float(lp - ref - cero), "conocidas": sum(any(M.c[w.replace(letra, x)] for x in xs) for w in con) / len(con),
                    "conocidas_ref": sum(M.c[w] > 1 for w in refx) / len(refx), "disfrazadas": q, "cuenta": float((esperadas - nx) / de_mas) if de_mas >= 10 else float("nan"), "X_en_primera": nx, "X_esperadas": esperadas, "letra_de_mas": de_mas})
    return sorted(out, key=lambda f: -f["puntos"])


def plantar(a):
    lengua, X, r = a
    rs = random.Random(f"{SEED} {lengua} {X} {r}")
    prim, resto = lineas(lengua)
    n = len(prim)
    sel = set(rs.sample(range(len(resto)), n))
    P, R, xs = [], [L for i, L in enumerate(resto) if i not in sel], X.split("|")
    R = [[w for w in L if "p" not in w] for L in R]
    for i in sorted(sel):
        P.append([])
        for w in resto[i][1:]:
            if "p" in w or "f" in w:
                continue
            x = [x for x in xs if x in w]
            P[-1].append(w.replace(rs.choice(x), "p") if x and rs.random() < PARTE else w)
    f = medir(P, R, "p")
    ver = next(g for g in f if g["X"] == X)
    return {"tipo": "disfraz plantado", "texto": f"Voynich {lengua}", "verdad": X, "repeticion": r, "gana": f[0]["X"], "acierta": f[0]["X"] == X, "encaje_mejor": f[0]["encaje"], "encaje_verdad": ver["encaje"], "cuenta": f[0]["cuenta"], "casos": f[0]["casos"]}


def propia(a):
    lengua, x = a
    prim, resto = lineas(lengua)
    f = medir(prim, resto, x)
    return {"tipo": "letra propia", "texto": f"Voynich {lengua}", "verdad": x, "gana": f[0]["X"], "encaje_mejor": f[0]["encaje"], "cuenta": f[0]["cuenta"], "casos": f[0]["casos"], "conocidas": f[0]["conocidas"]}


def calibrar():
    with ProcessPoolExecutor(9) as ex:
        A = list(ex.map(plantar, [(l, X, r) for l in "BA" for X in PLANTADAS for r in range(REPES)], chunksize=4))
        N = list(ex.map(propia, [(l, x) for l in "BA" for x in PROPIAS]))
    res = {}
    for l in "BA":
        s = [f for f in A if f["texto"][-1] == l]
        res[l] = {"corte": float(np.quantile([f["encaje_mejor"] for f in s], .05)), "aciertos": sum(f["acierta"] for f in s) / len(s), "cuenta_minima": float(np.quantile([f["cuenta"] for f in s], .025)), "cuenta_maxima": float(np.quantile([f["cuenta"] for f in s], .975))}
        for X in PLANTADAS:
            g = [f for f in s if f["verdad"] == X]
            print(l, X, "aciertos", sum(f["acierta"] for f in g), "de", len(g), dict(collections.Counter(f["gana"] for f in g).most_common(3)), "encaje", round(min(f["encaje_mejor"] for f in g), 2), round(statistics.mean(f["encaje_mejor"] for f in g), 2), "cuenta", round(min(f["cuenta"] for f in g), 2), round(statistics.mean(f["cuenta"] for f in g), 2), "casos", g[0]["casos"])
    td.mostrar(N)
    print(res)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", A + N)
    td.registrar(119, NOMBRE, __file__, umbrales=res,
                 lo_ya_visto="Publicado: del 46 al 63 % de las p y del 63 al 75 % de las f están en la primera línea (Stafford, 2022); se sabe que tras p casi nunca va e. Aquí no se han mirado las palabras con p o f de la primera línea.",
                 regla="Con la X de más puntos y en la misma lengua de Currier: descartado si el encaje no llega al 5 % más bajo de los disfraces plantados; disfraz si llega y la cuenta cae en el 95 % central de los plantados; gemela en otro caso.",
                 prediccion=["En el Voynich B, la p no sale como disfraz simple.", "En el Voynich A, tampoco.",
                             "La X con más puntos para la p del B lleva k o t."])


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    filas = []
    for l in "BA":
        prim, resto = lineas(l)
        for x in "pf":
            for k, f in enumerate(medir(prim, resto, x)[:12]):
                filas.append({"texto": f"Voynich {l}", "letra": x, "puesto": k + 1, **f, **(u := d["umbrales"][l]),
                              "veredicto": "descartado" if f["encaje"] < u["corte"] else "disfraz" if u["cuenta_minima"] <= f["cuenta"] <= u["cuenta_maxima"] else "gemela"})
    td.pog.escribir(f"{NOMBRE}.csv", filas)
    td.mostrar([f for f in filas if f["puesto"] <= 6])
    g = {(f["texto"][-1], f["letra"]): f for f in filas if f["puesto"] == 1}
    res = [{"prediccion": 1, "se_cumple": g["B", "p"]["veredicto"] != "disfraz"}, {"prediccion": 2, "se_cumple": g["A", "p"]["veredicto"] != "disfraz"}, {"prediccion": 3, "se_cumple": bool(set("kt") & set(g["B", "p"]["X"]))}]
    td.pog.escribir(f"{NOMBRE}_resumen.csv", res)
    td.mostrar(res)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
