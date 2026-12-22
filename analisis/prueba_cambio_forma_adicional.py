"""Prueba 90, análisis AÑADIDO TRAS VER EL RESULTADO (nota 0,678 con el corte en 0,675: demasiado justo).

  1. semillas: el mismo examen con otras cinco semillas del clasificador, cada una con sus propios cortes;
  2. pliego a pliego: cuánto pesa cada uno en la variación (parte de los dos primeros ejes) y qué montones forman 2, 3 y 4 grupos;
  3. pliegos raros: si se sustituye uno por la media de los demás, ¿cambia la nota?;
  4. estabilidad: los montones de ZL3b frente a los de las otras transliteraciones y frente a los de cada hoja por separado
     (recto y verso del pliego); nulo: repartos al azar con los mismos tamaños.
  5. potencia de la regla del orden entera (p < 0,05 y p <= 0,10 sin cada cuadernillo), que no se calibró antes de sellar, y del orden en
     los cuadernillos A a G solos, con libros fabricados nuevos de fuerza parecida a la del Voynich.
Uso:  python3 -I analisis/prueba_cambio_forma_adicional.py <carpeta_proyecto>
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else ".", "adicional"]
import prueba_cambio_forma as m  # noqa: E402
import prueba_transliteraciones as ptr  # noqa: E402

p84, p88 = m.p84, m.p88
CASOS = (("Takahashi IT2a (EVA)", ptr.h3.limpiar_eva), ("Claston GC2a (v101)", ptr.limpiar_general))


def grupos(X, k):
    """k-medias con los mismos comienzos fijos que la prueba; devuelve el grupo de cada pliego."""
    mejor, out = np.inf, None
    for s in range(len(X)):
        c = [s]
        while len(c) < k:
            c.append(int(np.argmax(np.min([((X - X[i]) ** 2).sum(1) for i in c], 0))))
        C = X[c]
        for _ in range(30):
            g = np.argmin(((X[:, None] - C[None]) ** 2).sum(-1), 1)
            C = np.array([X[g == j].mean(0) if (g == j).any() else C[j] for j in range(k)])
        e = float(((X - C[g]) ** 2).sum())
        if e < mejor - 1e-12:
            mejor, out = e, g
    return out


def coord(K, k):
    w, U = np.linalg.eigh(K)
    return U[:, ::-1][:, :k] * np.sqrt(np.maximum(w[::-1][:k], 0))


def acuerdo(a, b, rng, veces=5000):
    """Parejas de pliegos juntas o separadas en los dos repartos; nulo, repartos al azar."""
    i, j = np.triu_indices(len(a), 1)
    obs = float(((a[i] == a[j]) == (b[i] == b[j])).mean())
    P = rng.permuted(np.tile(b, (veces, 1)), axis=1)
    nul = ((a[i] == a[j]) == (P[:, i] == P[:, j])).mean(1)
    return obs, float(nul.mean()), p84.p_sup(nul, obs)


def hoja_sola(V, hojas, h):
    F = np.array([np.asarray(V.F.B[x[h]].sum(0)).ravel() for x in hojas])
    F = np.sqrt(F / F.sum(1, keepdims=True))
    F -= F.mean(0)
    return F @ F.T


def _potencia(a):
    clase, i, v = a
    E, orig, out = m.base(), m.matriz, []
    for r in range(25):
        rng = np.random.default_rng([m.SEED, 21, m.CLASES.index(clase), i, r])
        m.matriz = lambda V, h: h                       # para quedarse con las hojas y no con la matriz
        hojas, par = m.fabricar(clase, rng)
        m.matriz = orig
        K = m.matriz(E["V"], hojas)
        if not v / 2 < np.trace(K) / len(K) < v * 2:
            continue

        def p(u):
            return m.orden_libro(orig(E["V"], [hojas[j] for j in u]), E["q"][u], np.random.default_rng([m.SEED, 22]), 1000)[2]
        todo = p(np.arange(len(K)))
        sin = max(p(np.nonzero(E["q"] != c)[0]) for c in range(len(m.CUADERNILLOS))) if todo < .05 else 1.
        out.append({"clase": clase, "todo": todo, "sin": sin, "AG": p(np.nonzero(E["q"] < m.CUADERNILLOS.index("O"))[0])})
    return out


def main():
    E = m.base()
    K, nom = m.matriz(E["V"], E["real"]), [f"{p[0]} f{p[1]}-f{p[2]}" for p in E["P"]]
    Ks = {"ZL3b": K}
    pcl = p84.pis.pcl
    antes = pcl.todas
    metas = {a["folio"]: a for a, _ in antes}
    for n, limpiar in CASOS:
        pcl.todas = [({**metas[a["folio"]]}, L) for a, L in ptr.lineas_con_meta(ptr.FICHEROS[n], limpiar) if a["folio"] in metas]
        P = m.conjunto()
        pcl.todas = antes
        V = p88.Vocab([w for *_, hh in P for c in hh for x in "rv" for w in c[x]])
        Ks[n] = m.matriz(V, m.hojas_de(P, V))
    out, rng = [], np.random.default_rng([m.SEED, 20])
    # 2 y 4
    w = np.linalg.eigvalsh(K)[::-1]
    print("valores propios:", np.round(w[:6] / np.trace(K), 2))
    G = {k: grupos(coord(K, k), k) for k in (2, 3, 4)}
    X = coord(K, 2)
    pli = [{"pliego": n, "largo": sum(len(x) for x in E["real"][i]), "propio": float(K[i, i] / np.trace(K)), "eje_1": float(X[i, 0]), "eje_2": float(X[i, 1]),
            **{f"grupo_de_{k}": int(G[k][i]) for k in G}} for i, n in enumerate(nom)]
    p84.escribir("prueba_cambio_forma_pliegos.csv", pli)
    for k in G:
        print(k, "montones:", [[nom[i] for i in np.nonzero(G[k] == j)[0]] for j in range(k)])
        for n, K2 in list(Ks.items())[1:]:
            o, a, p = acuerdo(G[k], grupos(coord(K2, k), k), rng)
            out.append({"analisis": "mismos montones", "caso": f"{k} montones, ZL3b y {n}", "valor": o, "azar": a, "p": p})
        r, v = (grupos(coord(hoja_sola(E["V"], E["real"], h), k), k) for h in (0, 1))
        o, a, p = acuerdo(r, v, rng)
        out.append({"analisis": "mismos montones", "caso": f"{k} montones, primera hoja y segunda hoja", "valor": o, "azar": a, "p": p})
    # 1 y 3
    filas = m.leer_libros()
    A, C = [f for f in filas if not f["obras"]], [f for f in filas if f["obras"]]
    with ProcessPoolExecutor(m.PROCESOS) as ex:
        B = [f for r in ex.map(m._lote, [(2, i, 50) for i in range(m.NUEVOS // 50)]) for f in r]
        T = [f for r in ex.map(_potencia, [(c, i, m.rasgos(K)["fuerza"]) for c in m.CLASES for i in range(18)]) for f in r]
    for c in m.CLASES:
        t = [f for f in T if f["clase"] == c]
        out.append({"analisis": "potencia del orden", "caso": c, "libros": len(t), "p < 0,05": float(np.mean([f["todo"] < .05 for f in t])),
                    "regla entera": float(np.mean([f["todo"] < .05 and f["sin"] <= .10 for f in t])), "solo A-G, p < 0,05": float(np.mean([f["AG"] < .05 for f in t])),
                    "como el Voynich (p < 0,05 y no la regla)": float(np.mean([f["todo"] < .05 and f["sin"] > .10 for f in t]))})
    sin = []
    for i in range(len(K)):                             # el pliego i pasa a ser uno corriente: sin rasgos propios
        L = K.copy()
        L[i, :] = L[:, i] = 0
        L[i, i] = 0
        sin.append(m.rasgos(L))
    F = B + C
    y = np.array([f["clase"] == "ESTADOS" for f in F])
    fz = np.array([float(f["fuerza"]) for f in F])
    v = m.rasgos(K)["fuerza"]
    cerca, fab, ob = (fz > v / 2) & (fz < v * 2), np.arange(len(F)) < len(B), np.array([f["obras"] for f in C])
    vx = [m.rasgos(x) for x in Ks.values()] + sin
    S = []
    for s in range(1, 6):
        m_seed, m.SEED = m.SEED, m.SEED + 1000 * s      # solo cambia el azar del bosque
        cl = m.bosque(A + C)
        P = np.concatenate([m.nota(cl, B), np.zeros(len(C))])
        for o in m.OBRAS:
            q = ob == o
            P[len(B):][q] = m.nota(m.bosque(A + [f for f, k in zip(C, q) if not k]), [f for f, k in zip(C, q) if k])
        m.SEED = m_seed
        si = max(float(np.quantile(P[cerca & ~y & g], 1 - m.ERROR)) for g in (fab, ~fab))
        n = m.nota(cl, vx)
        S.append(n)
        fila = {"analisis": "otra semilla", "caso": s, "corte_si": si, **{f"nota {k}": float(x) for k, x in zip(Ks, n)}, "libros sin pocas costumbres que llegan a esa nota": float((P[cerca & ~y] >= n[0]).mean()),
                "libros con pocas costumbres que llegan a esa nota": float((P[cerca & y] >= n[0]).mean())}
        out.append(fila)
        print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in fila.items()}, flush=True)
    d = np.mean(S, 0)
    for i in np.argsort(d[3:]):
        out.append({"analisis": "un pliego sin rasgos propios", "caso": nom[i], "valor": float(d[3 + i])})
    for f in out:
        if f["analisis"] != "otra semilla":
            print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in f.items()})
    for f in pli:
        print(f["pliego"], f["largo"], round(f["propio"], 3), round(f["eje_1"], 2), round(f["eje_2"], 2), f["grupo_de_2"], f["grupo_de_3"], f["grupo_de_4"])
    p84.escribir("prueba_cambio_forma_adicional.csv", out)


if __name__ == "__main__":
    main()
