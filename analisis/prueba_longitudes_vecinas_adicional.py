"""Prueba 103, ANÁLISIS AÑADIDO TRAS VER EL RESULTADO (no es una comprobación registrada).

Las palabras vecinas del Voynich se parecen en longitud mucho más que en las lenguas. ¿De dónde puede salir?
1. CONTACTO. Exceso en el nivel de página con el barajado corriente y con otro que solo cambia palabras con la misma primera y última
   letra: lo que baja es lo que ya va con las letras que se tocan.
2. TRAMOS. Parejas corta (1-3 letras), media (4-5) y larga (6 o más), frente a lo que da barajar dentro de la línea.
3. PALABRAS PARTIDAS. Si se escribieran espacios de más, dos trozos cortos quedarían juntos. Se parte al azar una fracción de las
   palabras de cuatro letras o más del escriba sin mensaje y de tres lenguas, y se mide igual.


Uso:  python3 -I analisis/prueba_longitudes_vecinas_adicional.py <carpeta_proyecto>
"""
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_longitudes_vecinas as plv  # noqa: E402

pog = plv.pog
SEED = plv.SEED + 900000
VECES = 300
PARTIR = [0.0, 0.1, 0.2, 0.3, 0.4]
TRAMOS = ["corta", "media", "larga"]


def voynich(x):
    return [((m["folio"], m["ini"], m["fin"]), L) for m, L in plv.pcl.todas if m.get("L") == x and L]


def partir(items, q, sem):
    """Parte una fracción q de las palabras de cuatro letras o más por un punto al azar; las líneas conservan sus palabras."""
    rs, out = random.Random(sem), []
    for pg, L in items:
        M = []
        for w in L:
            if len(w) >= 4 and rs.random() < q:
                k = rs.randrange(1, len(w))
                M += [w[:k], w[k:]]
            else:
                M.append(w)
        out.append((pg, M))
    return pog.pqr.recortar(out, plv.GRANDE * pog.W)


def contacto(t, rs):
    """Nivel de página, barajando solo entre palabras con la misma primera y última letra."""
    voc = np.array([hash_letras(w) for w in t.voc])[t.w]
    g = np.unique(t.pagina * 2_000_000_000_000 + voc, return_inverse=True)[1].ravel()
    base, real, nul = np.argsort(g, kind="stable"), t.corr(t.w, t.largo), []
    for _ in range(VECES):
        o = np.empty(t.n, dtype=np.int64)
        o[base] = np.argsort(g + rs.random(t.n))
        nul.append(t.corr(t.w[o], t.largo[o]))
    return real - np.mean(nul), (1 + sum(n >= real for n in nul)) / (VECES + 1)


def hash_letras(w):
    return ord(w[0]) * 1_000_000 + ord(w[-1])


def tramos(t, rs):
    c = np.digitize(t.largo, [3.5, 5.5]).astype(int)

    def cuenta(w, c):
        ok = t.linea[1:] == t.linea[:-1]
        k = w[:-1] * t.V + w[1:]
        ok &= t.casi[np.minimum(np.searchsorted(t.casi, k), len(t.casi) - 1)] != k
        return np.bincount(c[:-1][ok] * 3 + c[1:][ok], minlength=9)
    esp = np.zeros(9)
    for _ in range(VECES):
        o = np.argsort(t.linea + rs.random(t.n))
        esp += cuenta(t.w[o], c[o])
    r = cuenta(t.w, c)
    return {f"{a} + {b}": (int(r[3 * i + j]), r[3 * i + j] * VECES / esp[3 * i + j])
            for i, a in enumerate(TRAMOS) for j, b in enumerate(TRAMOS) if esp[3 * i + j]}


def con_voc(items):
    t = plv.Texto(items)
    t.voc = sorted({w for _, L in items if len(L) >= 5 for w in L[1:-1]})
    return t


def tarea(a):
    tipo, nom, k = a
    rs = np.random.default_rng(SEED + k)
    if tipo == "partir":
        base, q = nom
        its = plv.sin_mensaje(700, plv.GRANDE) if base == "Escriba sin mensaje" else plv.lengua(base)
        t = con_voc(partir(its, q, SEED + k))
        return [{"analisis": "palabras partidas al azar", "texto": base, "dato": f"{q:.1f}", "página": t.nivel("página", rs, VECES)[0],
                 "línea": t.nivel("línea", rs, VECES)[0], "línea y letras": t.nivel("línea y letras", rs, VECES)[0],
                 "corta + corta": tramos(t, rs)["corta + corta"][1], "larga + larga": tramos(t, rs)["larga + larga"][1]}]
    its = voynich(nom[-1]) if tipo == "voynich" else plv.sin_mensaje(700, plv.GRANDE) if nom == "Escriba sin mensaje" else plv.lengua(*nom)
    t = con_voc(its)
    nombre = nom if isinstance(nom, str) else nom[0] + (f", {nom[1]}" if nom[1] else "")
    p = t.nivel("página", rs, VECES)[0]
    c, pc = contacto(t, rs)
    out = [{"analisis": "contacto", "texto": nombre, "página": p, "sin lo que va con las letras": c, "p": pc}]
    out += [{"analisis": "tramos", "texto": nombre, "dato": d, "parejas": n, "veces lo esperado": v} for d, (n, v) in tramos(t, rs).items()]
    return out


def main():
    T = [("voynich", "Voynich B"), ("voynich", "Voynich A"), ("otro", "Escriba sin mensaje")]
    T += [("otro", (n, "")) for n in ("Latín (César)", "Italiano antiguo (Dante)", "Hebreo (Albo)", "Árabe (Ibn Battuta)")]
    T += [("otro", (n, "partículas pegadas")) for n in ("Catalán (Muntaner)", "Occitano (trovadores)")]
    T += [("partir", (b, q)) for b in ("Escriba sin mensaje", "Latín (César)", "Italiano antiguo (Dante)", "Hebreo (Albo)") for q in PARTIR]
    with ProcessPoolExecutor(plv.PROCESOS) as ex:
        filas = [f for ff in ex.map(tarea, [(a, b, k) for k, (a, b) in enumerate(T)]) for f in ff]
    pog.escribir("prueba_longitudes_vecinas_adicional.csv", filas)
    for f in filas:
        print(*[f"{k}={v:.3f}" if isinstance(v, float) else v for k, v in f.items()], sep=" | ")


if __name__ == "__main__":
    main()
