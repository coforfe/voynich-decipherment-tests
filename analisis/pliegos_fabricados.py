"""Motor común de las pruebas 106 y 107: libros fabricados con las páginas de los 23 pliegos del herbario A (prueba 90) y rasgos nuevos,
pensados para ver dos cosas en la matriz de parecidos entre pliegos:
  montones   ¿predice mejor una hoja el centro de su montón que su propia compañera de pliego? (validación cruzada entre hojas), y
             ganancia de una mezcla de gaussianas frente a una sola nube;
  cadena     en un cambio gradual, el segundo eje es una curva del primero («herradura») y el parecido baja con la distancia en el orden
             recuperado.
Los libros salen de prueba_cambio_forma.fabricar (sin tocarla) y de textos reales; aquí se guarda además el orden verdadero de escritura.
La biblioteca de libros se hace una vez, y las dos pruebas la leen.

Uso:  python3 -I analisis/pliegos_fabricados.py <carpeta_proyecto> generar
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cambio_forma as p90  # noqa: E402

CLASES, OBRAS = p90.CLASES, p90.OBRAS
KS, DS = (2, 3, 4, 5), (1, 2, 3, 5)
_antes = p90.matriz
SEED = 20261306
LIBROS = p90.RES / "pliegos_fabricados_libros.csv"
ENTRENO, EXAMEN, REALES, PROCESOS = 1200, 300, 40, 10
PARTES_B = (0.0, 0.1, 0.2, 0.4)
_B = {}


def hacia_b():
    """Dirección que va del herbario A al herbario B (escriba 2) en el espacio de parejas de signos, y palabras de B que también usa A."""
    if not _B:
        E = p90.base()
        V, num = E["V"], {w: i for i, w in enumerate(E["V"].voc)}
        pal = [w for m, L in p90.p84.pis.pcl.todas if m.get("I") == "H" and m.get("H") == "2" and m.get("L") == "B" for w in L]
        big = {x: i for i, x in enumerate(sorted({x for w in V.voc for x in p90.p84.bolsas([w])[1]}))}
        f = np.zeros(len(big))
        for w in pal:
            for x, c in p90.p84.bolsas([w])[1].items():
                if x in big:
                    f[big[x]] += c
        a = np.asarray(V.F.B[np.concatenate([x for h in E["real"] for x in h])].sum(0)).ravel()
        d = np.sqrt(f / f.sum()) - np.sqrt(a / a.sum())
        _B.update(d=d / np.linalg.norm(d), palabras=np.array([num[w] for w in pal if w in num]))
    return _B


def parte_hacia_b(F):
    """Parte de la variación entre pliegos que va en la dirección A-B (hoja contra hoja, sin ruido de muestreo)."""
    d = hacia_b()["d"]
    a, b = F[:, 0], F[:, 1]
    return float(((a @ d) * (b @ d)).sum() / (a * b).sum())



def hojas_a_F(V, hojas):
    F = np.array([[np.asarray(V.F.B[x].sum(0)).ravel() for x in h] for h in hojas])
    F = np.sqrt(F / F.sum(-1, keepdims=True))
    return F - F.mean((0, 1))


def kmedias(X, k, vueltas=10):
    """k-medias con comienzos fijos (cada punto y, cada vez, el más lejano). Devuelve el mejor reparto."""
    n = len(X)
    D = ((X[:, None] - X[None]) ** 2).sum(-1)
    mejor, G = np.inf, None
    for s in np.unique(np.linspace(0, n - 1, min(n, 23)).astype(int)):
        c, m = [int(s)], D[s]
        while len(c) < k:
            c.append(int(np.argmax(m)))
            m = np.minimum(m, D[c[-1]])
        C = X[c]
        for _ in range(vueltas):
            g = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1)
            M = np.eye(k)[g]
            t = M.sum(0)
            C = np.where(t[:, None] > 0, M.T @ X / np.maximum(t, 1)[:, None], C)
        e = ((X - C[g]) ** 2).sum()
        if e < mejor:
            mejor, G = e, g
    return G


def mezcla(X, k):
    """Ganancia de verosimilitud por pliego de k nubes redondas iguales frente a una sola, en las coordenadas X."""
    n, d = X.shape
    g = kmedias(X, k)
    C = np.array([X[g == j].mean(0) if (g == j).any() else X.mean(0) for j in range(k)])
    p, v = np.maximum(np.bincount(g, minlength=k) / n, 1e-3), max(((X - C[g]) ** 2).mean(), 1e-9)
    v0 = ((X - X.mean(0)) ** 2).mean()
    v = max(v, .02 * v0)
    for _ in range(25):
        L = np.log(p) - ((X[:, None] - C[None]) ** 2).sum(-1) / (2 * v) - d / 2 * np.log(2 * np.pi * v)
        m = L.max(1, keepdims=True)
        ll = m[:, 0] + np.log(np.exp(L - m).sum(1))
        R = np.exp(L - ll[:, None])
        t = R.sum(0) + 1e-9
        p, C = t / t.sum(), R.T @ X / t[:, None]
        v = max((R * ((X[:, None] - C[None]) ** 2).sum(-1)).sum() / (n * d), .02 * v0)
    return float(ll.mean() + d / 2 * (np.log(2 * np.pi * v0) + 1))


def orden_recuperado(K):
    """Orden de los pliegos según el vector de Fiedler del parecido (seriación espectral)."""
    S = K - K.min()
    np.fill_diagonal(S, 0)
    w, U = np.linalg.eigh(np.diag(S.sum(1)) - S)
    return np.argsort(np.argsort(U[:, 1]))


def r2(y, *xs):
    A = np.column_stack([np.ones(len(y)), *xs])
    e = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
    return float(1 - (e @ e) / max(((y - y.mean()) ** 2).sum(), 1e-12))


def rasgos(V, hojas):
    F = hojas_a_F(V, hojas)
    n = len(F)
    K = _antes(V, hojas)
    f = p90.rasgos(K) if n == 23 else {k: v for k, v in p90.rasgos(K).items()}
    tr = float(np.trace(K)) / n
    e = abs(tr) + 1e-9
    a, b = F[:, 0], F[:, 1]
    w, U = np.linalg.eigh(K)
    w, U = w[::-1], U[:, ::-1]
    X = U * np.sqrt(np.maximum(w, 0))
    # --- montones: predecir la hoja b con el centro de su montón (sin su pliego) o con la hoja a
    m = (a + b) / 2
    for k in KS:
        g = kmedias(X[:, :max(k, 2)], k)
        s = 0.0
        for u in range(n):
            o = [i for i in range(n) if g[i] == g[u] and i != u]
            if o:
                c = m[o].mean(0)
                s += (2 * (m[u] @ c) - c @ c) / n
        f[f"cruzada_{k}"] = s / e
        t = np.bincount(g, minlength=k)
        f[f"menor_{k}"] = float(t.min() / n)
    pab = float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))
    f["hojas_r"] = pab
    for d in DS:
        f[f"variacion_{d}"] = float(np.maximum(w[:d], 0).sum() / np.maximum(w, 0).sum())
        for k in (2, 3, 4):
            f[f"mezcla_{d}_{k}"] = mezcla(X[:, :d] / (X[:, :d].std() + 1e-9), k)
    # --- la hoja a y la b, por separado, ¿caen en el mismo sitio del primer eje?
    for j in range(3):
        v = U[:, j] @ m
        f[f"eje_{j + 1}_r"] = float(np.corrcoef(a @ v, b @ v)[0, 1])
        x = np.sort(X[:, j])
        z = (x - x.mean()) / x.std()
        f[f"eje_{j + 1}_curtosis"] = float((z ** 4).mean())
        f[f"eje_{j + 1}_hueco"] = float(np.diff(z)[2:-2].max())
    # --- cadena
    o = orden_recuperado(K.copy())
    t = o / (n - 1)
    f["herradura_2"] = r2(U[:, 1], U[:, 0], U[:, 0] ** 2)
    f["herradura_3"] = r2(U[:, 2], U[:, 0], U[:, 0] ** 2, U[:, 0] ** 3)
    f["orden_2"] = r2(U[:, 1], t, t ** 2, np.cos(2 * np.pi * t))
    i, j = np.triu_indices(n, 1)
    dist, sim = np.abs(o[i] - o[j]) / (n - 1), K[i, j] / e
    f["baja_r"] = float(np.corrcoef(dist, sim)[0, 1])
    corte = np.digitize(dist, [.1, .2, .35, .5, .7])
    f.update({f"baja_{c}": float(sim[corte == c].mean()) for c in range(6)})
    return f, K


def _gancho(V, hojas):
    return V, hojas


def fabricado(clase, rng):
    """Un libro fabricado de la 90, con todos los rasgos y, si es gradual, el parecido entre el orden recuperado y el verdadero."""
    p90.matriz = _gancho
    try:
        (V, hojas), par = p90.fabricar(clase, rng)
    finally:
        p90.matriz = _antes
    f, K = rasgos(V, hojas)
    if clase == "PROPIO" and len(hojas) == 23:                              # control: pliegos con más o menos palabras de B
        pb, ts = hacia_b()["palabras"], rng.permutation(23) / 22
        for x in PARTES_B:
            hh = [[np.where(rng.random(len(h)) < x * t, pb[rng.integers(len(pb), size=len(h))], h) for h in hs] for t, hs in zip(ts, hojas)]
            par[f"hacia_b_{x}"] = parte_hacia_b(hojas_a_F(V, hh))
    return {"clase": clase, **par, "acierto_orden": rho(orden_recuperado(K.copy()), np.arange(len(K))), **f}


def rho(a, b):
    return float(abs(np.corrcoef(a, b)[0, 1]))


_T = {}


def vocab(nombre, textos):
    if nombre not in _T:
        V = p90.p88.Vocab([w for t in textos for w in t])
        num = {w: i for i, w in enumerate(V.voc)}
        _T[nombre] = V, [np.array([num[w] for w in t]) for t in textos]
    return _T[nombre]


def real(nombre, textos, clase, rng):
    """Un libro de pasajes reales, como en la 90, con el orden verdadero. SEGUIDO: una sola obra copiada en orden."""
    V, T = vocab(nombre, textos)
    largo = p90.base()["largo"]
    n = len(largo)
    orden, par = rng.permutation(n), rng.permutation(len(T))
    ini = int(rng.integers(len(T[par[0]])))
    tam = [sum(sum(x) for x in h) for h in largo]
    antes = {u: sum(tam[x] for x in range(n) if orden[x] < orden[u]) for u in range(n)}
    hojas = []
    for u in range(n):
        m = [sum(x) for x in largo[u]]
        if clase == "SEGUIDO":
            t = T[par[0]]
            t = t[np.arange(ini + antes[u], ini + antes[u] + sum(m)) % len(t)]
        else:
            if clase == "ESTADOS":
                p = np.eye(len(T))[int(rng.integers(len(T)))]
            elif clase == "GRADUAL":
                p = np.zeros(len(T))
                x = orden[u] / (n - 1)
                p[par[0]], p[par[1]] = 1 - x, x
            else:
                p = rng.dirichlet(np.ones(len(T)))
            tiras = np.array([t[np.arange(s := int(rng.integers(len(t))), s + sum(m)) % len(t)] for t in T])
            t = tiras[rng.choice(len(T), sum(m), p=p), np.arange(sum(m))]
        hojas.append([t[:m[0]], t[m[0]:]])
    f, K = rasgos(V, hojas)
    return {"clase": clase, "obras": nombre, "acierto_orden": rho(orden_recuperado(K.copy()), orden), **f}


def voynich():
    E = p90.base()
    f, K = rasgos(E["V"], E["real"])
    return {**f, "hacia_b_0.0": parte_hacia_b(hojas_a_F(E["V"], E["real"]))}, K


NO_RASGO = {"clase", "obras", "ejes", "parametro", "parte_propia", "fuerza_puesta", "acierto_orden", "lote", "vez", "juego", *(f"hacia_b_{x}" for x in PARTES_B)}


def tabla(filas, sin=()):
    ks = [k for k in filas[0] if k not in NO_RASGO and k not in sin]
    return np.array([[float(f[k]) for k in ks] for f in filas]), ks


def _lote(a):
    juego, i, n = a
    return [{"juego": juego, "obras": "", **fabricado(c, np.random.default_rng([SEED, ("entreno", "examen").index(juego), i, r]))} for r in range(n) for c in CLASES]


def _reales(a):
    k, nombre, textos, i, n = a
    return [{"juego": "real", **real(nombre, textos, c, np.random.default_rng([SEED, 9, k, j, i, r]))}
            for r in range(n) for j, c in enumerate((*CLASES, "SEGUIDO"))]


def generar():
    fu = {n: p for n, (c, p) in p90.p85.fuentes().items() if c == "con significado"}
    with ProcessPoolExecutor(PROCESOS) as ex:
        a = [ex.submit(_lote, ("entreno", i, 20)) for i in range(ENTRENO // 20)] + [ex.submit(_lote, ("examen", i, 20)) for i in range(EXAMEN // 20)]
        a += [ex.submit(_reales, (k, n, [fu[x] for x in o], i, 10)) for k, (n, o) in enumerate(OBRAS.items()) for i in range(REALES // 10)]
        filas = [f for x in a for f in x.result()]
    p90.p84.escribir(LIBROS.name, [{k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in f.items()} for f in filas])
    print(len(filas), "libros")


def leer():
    with LIBROS.open(encoding="utf-8") as fh:
        return [{k: v for k, v in f.items() if v != "" or k in ("obras", "clase")} for f in csv.DictReader(fh)]


if __name__ == "__main__":
    generar()
