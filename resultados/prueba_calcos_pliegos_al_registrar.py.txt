"""Prueba 92: ¿ESTUVIERON EN CONTACTO LAS DOS CARAS INTERIORES DE CADA PLIEGO? (PREDICCIÓN SELLADA)

Propuesta: Astra_6.3 (Codex_contribution/2026-12-22_00-12_plan_fabricacion_voynich.md, propuesta 1). Diseño acotado y ejecución: Claude.

Un pliego suelto y doblado tiene en contacto sus dos caras interiores (en el pliego 1-8, 1v y 8r). Dentro del cuadernillo, solo las del
pliego central se tocan. Si los demás pasaron tiempo sueltos, la pintura de una cara pudo dejar un calco en la otra. Hay una sola
candidata por página: no se busca en todo el libro.

Detector: cada página se lleva a una rejilla de unos 0,8 mm medida desde el borde exterior y el superior, donde dos caras que se tocan
coinciden punto a punto. En el pergamino libre (sin dibujo ni escritura) se toma el tono (claridad, a, b) sin sus cambios suaves, y se le
quita por regresión lo que predicen el reverso de la hoja, que se transparenta, y el halo del propio dibujo. El encaje es la mejor
correlación entre la pintura de la otra página y ese tono, al desplazarla hasta 9 mm. Nota: media de «oscurece» y «amarillea», cada una
en desviaciones típicas frente a páginas a más de 8 hojas, con el efecto propio de cada página descontado.
Pareja: media de los dos sentidos.

Nulo principal: dentro de cada cuadernillo, los rectos interiores se reparten de todas las maneras entre los versos (6 por cuadernillo).
Regla: sí si p < 0,05, p < 0,05 frente a páginas lejanas, p <= 0,10 quitando cada cuadernillo y sin señal (p >= 0,05) sin espejo.

Fases: calibrar (contactos de hoy, controles y potencia; no muestra ninguna nota de los pliegos) y comprobar.
Uso:  python3 -I analisis/prueba_calcos_pliegos.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import datetime
import itertools
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_pliegos as pp  # noqa: E402

RES = pp.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261292
PRED = RES / "prueba_calcos_pliegos_prediccion.json"
COPIA = RES / "prueba_calcos_pliegos_al_registrar.py.txt"
AL, AN = 264, 200                          # casillas de alto y ancho
PROCESOS, NULO, REPLICAS = 8, 100000, 1000
gf = nd.gaussian_filter
PASOS = [(y, x) for y in range(-12, 13, 2) for x in range(-12, 13, 2)]
CANALES = (("pint", 0, -1), ("pint", 2, 1))    # la pintura oscurece (L baja) y amarillea (b sube)


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with open(RES / nombre, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, campos, lineterminator="\n")
        w.writeheader()
        w.writerows([{k: (round(v, 6) if isinstance(v, float) else v) for k, v in f.items()} for f in filas])


# ---------------------------------------------------------------- de la imagen a la rejilla

def pagina(fo):
    """Rejilla (alto, distancia al borde exterior): parte libre, tono L, a, b del pergamino libre, y pintura y tinta propias."""
    im = Image.open(pp.IMG / f"f{fo}.jpg").convert("RGB")
    im = im.resize((pp.ANCHO, int(pp.ANCHO * im.height / im.width)), Image.LANCZOS)
    lab = np.asarray(im.convert("LAB"))
    L = lab[..., 0].astype(np.float32)
    A, B = (lab[..., k].view(np.int8).astype(np.float32) for k in (1, 2))
    h, w = L.shape
    y = np.nonzero(np.median(L[:, int(.3 * w):int(.7 * w)], 1) > 95)[0]
    x = np.nonzero(np.median(L[int(.3 * h):int(.7 * h)], 0) > 95)[0]
    pi, ti, _, _ = pp.aislar(pp.IMG / f"f{fo}.jpg")
    s = (slice(int(.05 * h), int(.05 * h) + pi.shape[0]), slice(int(.07 * w), int(.07 * w) + pi.shape[1]))
    P, T, dentro = (np.zeros(L.shape, bool) for _ in range(3))
    P[s], T[s], dentro[s] = pi, ti, True
    osc = gf(L, 8) - gf(L, 1) > 16
    libre = dentro & ~nd.binary_dilation(P, iterations=7) & ~nd.binary_dilation(T | osc, iterations=3)
    esc = (y.max() - y.min()) / AL
    yy = y.min() + (np.arange(AL) + .5) * esc
    xx = x.min() + (np.arange(AN) + .5) * esc if fo[-1] == "v" else x.max() - (np.arange(AN) + .5) * esc
    ma = np.meshgrid(yy, xx, indexing="ij")

    def rej(Z):
        return nd.map_coordinates(gf(Z.astype(np.float32), esc / 2), ma, order=1, mode="constant")
    n = rej(libre)
    return np.stack([n, *(rej(Z * libre) / np.maximum(n, 1e-3) for Z in (L, A, B)), rej(P), rej(T),
                     *(rej((Z - np.median(Z[libre])) * P) for Z in (L, A, B))]).astype(np.float32)


def corta(M, dy, dx):
    """Desplaza sin interpolar y rellena con ceros."""
    o = np.zeros_like(M)
    o[max(dy, 0):AL + min(dy, 0), max(dx, 0):AN + min(dx, 0)] = M[max(-dy, 0):AL + min(-dy, 0), max(-dx, 0):AN + min(-dx, 0)]
    return o


def corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-9))


class Libro:
    def __init__(self):
        H = pp.hojas()
        self.F = [(h, c) for h in sorted(H) for c in "rv" if (pp.IMG / f"f{h}{c}.jpg").exists()] + [(57, "r")]
        self.ix = {f: i for i, f in enumerate(self.F)}
        with ProcessPoolExecutor(PROCESOS) as ex:
            Z = np.stack(list(ex.map(pagina, [f"{h}{c}" for h, c in self.F], chunksize=3)))
        marg = np.zeros((AL, AN), bool)
        marg[8:-10, 16:-6] = True
        n = np.where((Z[:, 0] > .5) & marg, Z[:, 0], 0).astype(np.float32)
        self.m = n > 0
        tono = []
        for k, t in ((1, 25), (2, 9), (3, 9)):
            X = np.where(self.m, Z[:, k], 0)
            X = np.clip(X - np.array([np.median(a[b]) for a, b in zip(X, self.m)])[:, None, None], -t, t) * self.m
            su = [gf(X * n, (0, s, s)) / np.maximum(gf(n, (0, s, s)), 1e-3) for s in (1, 9)]
            tono.append(np.where(self.m, su[0] - su[1], 0))
        self.tono = np.stack(tono, 1)
        self.src = {k: gf(Z[:, i], (0, 1, 1)) for i, k in enumerate(("pint", "tinta", "pL", "pa", "pb"), 4)}
        self.propio = Z[:, 4:6]
        with ThreadPoolExecutor(6) as ex:
            R = list(ex.map(self.limpiar, range(len(self.F))))
        self.limpio, self.registro = np.stack([r[0] for r in R]), [r[1] for r in R]
        # pares que hoy se tocan y pares interiores y exteriores de cada pliego, A a G
        hay = lambda *p: all(f in self.ix for f in p)   # noqa: E731
        self.hoy = [((f, "v"), (13 if f == 11 else f + 1, "r")) for f in range(1, 57)]                     # falta la hoja 12
        self.hoy = [p for p in self.hoy if hay(*p)]
        pl = [(q, i + k, i + 7 - k) for q, i in zip("ABCDEFG", range(1, 57, 8)) for k in range(4)]
        self.dentro = [(q, (a, "v"), (b, "r")) for q, a, b in pl if b > a + 1 and hay((a, "v"), (b, "r"))]
        self.fuera = [(q, (a, "r"), (b, "v")) for q, a, b in pl if hay((a, "r"), (b, "v"))]

    def limpiar(self, i):
        m, R = self.m[i], self.tono[i].copy()
        f, c = self.F[i]
        j, cols, reg = self.ix.get((f, "v" if c == "r" else "r")), [np.ones(self.m[i].sum())], None
        if j is not None:
            q = self.src["pint"][j] + .6 * self.src["tinta"][j]
            y0, x0 = max((corr(-R[0][m], corta(q, y, x)[m]), (y, x)) for y in range(-6, 7, 2) for x in range(-26, 27, 2))[1]
            r, p = max((corr(-R[0][m], corta(q, y0 + a, x0 + b)[m]), (y0 + a, x0 + b)) for a in (-1, 0, 1) for b in (-1, 0, 1))
            reg = (r, *p)
            for k in self.src.values():
                M = corta(k[j], *p)
                cols += [M[m], gf(M, 2.5)[m]]
        cols += [gf(z, s)[m] for z in self.propio[i] for s in (1.5, 4)]
        D = np.stack(cols, 1)
        for k in range(3):
            R[k][m] -= D @ np.linalg.lstsq(D, R[k][m], rcond=None)[0]
        return R, reg

    def encaje(self, fuente, canal, signo, espejo=True):
        """Mejor correlación de cada destino (filas) con cada fuente (columnas)."""
        N = len(self.F)
        mk = self.m.astype(np.float32).reshape(N, -1)
        T, n = (self.limpio[:, canal] * signo).reshape(N, -1).astype(np.float32) * mk, mk.sum(1)
        T = (T - (T.sum(1) / n)[:, None]) * mk
        T /= np.sqrt((T ** 2).sum(1))[:, None]
        C = np.full((N, N), np.nan)
        for j in range(N):
            s = self.src[fuente][j]
            if np.abs(s).sum() < 150:                                         # sin pintura no hay calco posible
                continue
            B = np.stack([corta(s if espejo else s[:, ::-1], *p).ravel() for p in PASOS]).astype(np.float32)
            sb = B @ mk.T
            C[:, j] = ((B @ T.T) / np.sqrt(np.maximum((B ** 2) @ mk.T - sb ** 2 / n, 1e-3))).max(0)
        return C

    def lejos(self):
        h, c = np.array([f for f, _ in self.F]), np.array([c for _, c in self.F])
        return (np.abs(h[:, None] - h) > 8) & (c[:, None] != c)

    def notas(self, espejo=True):
        """Nota de cada pareja: doble centrado y escala con las páginas lejanas, media de canales y de los dos sentidos."""
        with ThreadPoolExecutor(4) as ex:
            Cs = list(ex.map(lambda o: self.encaje(*o, espejo), CANALES))
        S = []
        for C in Cs:
            D = np.where(self.lejos(), C, np.nan)
            f = np.nanmean(D, 0)
            E = D - f
            S.append((C - f - np.nanmean(E, 1)[:, None]) / np.nanstd(E, 1)[:, None])
        S = np.mean(S, 0)
        return np.nanmean(np.stack([S, S.T]), 0)

    def de(self, S, pares):
        return np.array([S[self.ix[p[-2]], self.ix[p[-1]]] for p in pares])

    def control(self, S):
        """Parejas verso-recto lejanas."""
        c = np.array([k for _, k in self.F])
        v = S[self.lejos() & (c[:, None] == "v")]
        return v[~np.isnan(v)]


# ---------------------------------------------------------------- estadística

PERM = [np.array(p) for p in itertools.permutations(range(3))]


def bloques(L, S):
    """Por cuadernillo, notas de cada verso interior con cada recto interior (la diagonal son los pliegos)."""
    out = {}
    for q in "ABCDEFG":
        p = [x for x in L.dentro if x[0] == q]
        assert len(p) == 3, q
        out[q] = np.array([[S[L.ix[a[1]], L.ix[b[2]]] for b in p] for a in p])
    return out


def p_dentro(Bs):
    """Nulo exacto: la distribución de la suma de los repartos de cada cuadernillo."""
    s = np.zeros(1)
    for B in Bs:
        s = np.add.outer(s, np.array([np.nansum(B[np.arange(3), p]) for p in PERM])).ravel()
    obs = sum(np.nansum(np.diag(B)) for B in Bs)
    return float(obs / (3 * len(Bs))), float(s.mean() / (3 * len(Bs))), float((s >= obs - 1e-9).mean())


def p_lejos(v, c, rs, n=NULO):
    v = v[~np.isnan(v)]
    x = rs.choice(c, (n, len(v))).mean(1)
    return float(v.mean()), float((1 + (x >= v.mean()).sum()) / (1 + n)), len(v)


def regla(Bs, Be, c, ce, rs, n=2000):
    """(p principal, cumple la regla entera)."""
    p = p_dentro(Bs)[2]
    if p >= .05:
        return p, False
    d = np.concatenate([np.diag(B) for B in Bs])
    ok = p_lejos(d, c, rs, n)[1] < .05 and max(p_dentro(Bs[:i] + Bs[i + 1:])[2] for i in range(7)) <= .10
    return p, bool(ok and p_lejos(np.concatenate([np.diag(B) for B in Be]), ce, rs, n)[1] >= .05)


def _pot(a):
    """Cuadernillos falsos: fondo de parejas lejanas; una parte de los pliegos toma el exceso de una pareja que hoy se toca."""
    c, ce, hoy, parte, fuerza, sem = a
    rs, n1, n2 = np.random.default_rng([SEED, 5, sem]), 0, 0
    for _ in range(REPLICAS):
        B = rs.choice(c, (7, 3, 3))
        k = rs.random((7, 3)) < parte
        B[:, range(3), range(3)] += k * fuerza * rs.choice(hoy, (7, 3))
        p, ok = regla(list(B), list(rs.choice(ce, (7, 3, 3))), c, ce, rs, 500)
        n1, n2 = n1 + (p < .05), n2 + ok
    return {"analisis": "potencia", "caso": f"{parte:.0%} de los pliegos con calcos al {fuerza:.0%} de los de hoy", "n": REPLICAS, "p < 0,05": n1 / REPLICAS, "regla entera": n2 / REPLICAS}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    L = Libro()
    S, Se = L.notas(), L.notas(False)
    c, ce, rs, filas = L.control(S), L.control(Se), np.random.default_rng([SEED, 1]), []
    dos = [((f, "v"), (f + 2, "r")) for f in range(1, 56)]
    dos = [p for p in dos if p[0] in L.ix and p[1] in L.ix and p not in L.hoy]
    cua = [p for p in L.hoy if p[0][0] % 8 == 0]
    cen = [p for p in L.hoy if p[0][0] % 8 == 4]
    for n, ps in (("se tocan hoy", L.hoy), ("se tocan hoy, cambio de cuadernillo", cua), ("se tocan hoy, centro del cuadernillo", cen), ("cercanas que no se tocan (dos hojas)", dos)):
        for e, M, k in (("en espejo", S, c), ("sin espejo", Se, ce)):
            v, p, m = p_lejos(L.de(M, ps), k, rs)
            filas.append({"analisis": "control", "caso": f"{n}, {e}", "n": m, "nota": v, "p": p, "parte > percentil 95 del fondo": float(np.nanmean(L.de(M, ps) > np.percentile(k, 95)))})
    # ¿se parece a un calco que las dos plantas ocupen el mismo sitio?
    P = L.src["pint"].reshape(len(L.F), -1)
    so = np.corrcoef(P)
    le = L.lejos() & ~np.isnan(S) & ~np.isnan(so)
    filas.append({"analisis": "control", "caso": "correlación entre la nota y el solape de las dos plantas, páginas lejanas", "n": int(le.sum() // 2), "nota": corr(S[le], so[le])})
    filas.append({"analisis": "control", "caso": "registro con el reverso, r mediana", "n": sum(r is not None for r in L.registro), "nota": float(np.median([r[0] for r in L.registro if r]))})
    hoy = L.de(S, L.hoy)
    hoy = hoy[~np.isnan(hoy)] - c.mean()
    casos = [(0, 1)] + [(x, f) for f in (1, .5) for x in (.1, .2, .3, .5, 1)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas += list(ex.map(_pot, [(c, ce, hoy, *k, i) for i, k in enumerate(casos)]))
    for f in filas:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()})
    escribir("prueba_calcos_pliegos_calibracion.csv", filas)
    doc = {"prueba": 92, "propuesta": "Astra_6.3", "seed": SEED, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pp.sha256(__file__),
           "parejas": [f"{a}{x}-{b}{y}" for _, (a, x), (b, y) in L.dentro], "calibracion": filas,
           "lo_ya_visto": "Los calcos entre páginas que hoy se tocan y entre versos y rectos separados por dos hojas, usados para ajustar el detector. Stolfi y Pelling ya "
                          "describen calcos entre páginas enfrentadas. Las parejas interiores no centrales no se han mirado.",
           "regla": "Sí si p < 0,05 con el nulo dentro del cuadernillo, p < 0,05 frente a páginas lejanas, p <= 0,10 quitando cada cuadernillo y p >= 0,05 sin espejo. Si solo se "
                    "cumple lo primero, indicio sin confirmar. Lo secundario (caras exteriores, otras parejas del cuadernillo, parejas sueltas) no cambia el veredicto. Una pareja suelta solo "
                    "se señala si su p frente al fondo queda por debajo de 0,05 dividido por las parejas de su tipo. Un resultado negativo solo descarta calcos como los de hoy en la "
                    "mitad o más de los pliegos; no descarta que estuvieran sueltos sin dejar marca, ni pintados después.",
           "prediccion": ["P1: sin señal en las caras interiores: los calcos que se ven son del orden actual.", "P2: sin señal en las caras exteriores (p >= 0,05).",
                          "P3: sin señal en las demás parejas verso-recto del cuadernillo que hoy no se tocan (p >= 0,05)."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pp.sha256(__file__) == doc["script_sha256"] == pp.sha256(COPIA), "el script cambió tras registrar"
    L, rs, filas = Libro(), np.random.default_rng([SEED, 2]), []
    S, Se = L.notas(), L.notas(False)
    c, ce = L.control(S), L.control(Se)

    def anota(papel, caso, v, p, n, nulo=None):
        filas.append({"papel": papel, "caso": caso, "parejas": n, "nota": v, "nulo": nulo, "p": p})
        print(f"{papel:11} {caso:62} n {n:3} nota {v:+.2f} p {p:.4f}")
        return p
    B, Be = bloques(L, S), bloques(L, Se)
    v, nu, p0 = p_dentro(list(B.values()))
    anota("principal", "caras interiores, nulo dentro del cuadernillo", v, p0, 21, nu)
    v, p1, n = p_lejos(L.de(S, L.dentro), c, rs)
    anota("condición", "caras interiores frente a páginas lejanas", v, p1, n, float(c.mean()))
    pq = []
    for q in B:
        v, nu, p = p_dentro([b for k, b in B.items() if k != q])
        pq.append(anota("condición", f"sin el cuadernillo {q}", v, p, 18, nu))
    v, p2, n = p_lejos(L.de(Se, L.dentro), ce, rs)
    anota("condición", "sin espejo, frente a páginas lejanas", v, p2, n, float(ce.mean()))
    v, p, n = p_lejos(L.de(S, L.fuera), c, rs)
    pf = anota("secundaria", "caras exteriores del pliego", v, p, n, float(c.mean()))
    ya = set(L.hoy) | {x[1:] for x in L.dentro}
    otras = [((a, "v"), (b, "r")) for a, x in L.F if x == "v" for b, y in L.F if y == "r" and a != b and (a - 1) // 8 == (b - 1) // 8 and ((a, "v"), (b, "r")) not in ya]
    v, p, n = p_lejos(L.de(S, otras), c, rs)
    po = anota("secundaria", "otras parejas verso-recto del cuadernillo que hoy no se tocan", v, p, n, float(c.mean()))
    v, p, n = p_lejos(L.de(S, L.hoy), c, rs)
    anota("referencia", "páginas que hoy se tocan", v, p, n, float(c.mean()))
    ok = p0 < .05 and p1 < .05 and max(pq) <= .10 and p2 >= .05
    filas[0]["veredicto"] = "sí" if ok else "indicio sin confirmar" if p0 < .05 else "sin señal"
    escribir("prueba_calcos_pliegos.csv", filas)
    det = []
    for t, ps in (("interior", L.dentro), ("exterior", L.fuera), ("otra del cuadernillo", [("", *x) for x in otras]), ("se tocan hoy", [("", *x) for x in L.hoy])):
        for q, a, b in ps:
            s = S[L.ix[a], L.ix[b]]
            if not np.isnan(s):
                det.append({"tipo": t, "cuadernillo": q or "ABCDEFGH"[(a[0] - 1) // 8], "pagina_1": f"{a[0]}{a[1]}", "pagina_2": f"{b[0]}{b[1]}", "nota": float(s), "p_fondo": float((1 + (c >= s).sum()) / (1 + len(c)))})
    escribir("prueba_calcos_pliegos_parejas.csv", det)
    print("VEREDICTO:", filas[0]["veredicto"], "| predicciones:", [p0 >= .05, pf >= .05, po >= .05])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
