"""Prueba 82: ¿SE RECONOCEN LOS PLIEGOS DEL HERBARIO SOLO POR LOS DIBUJOS? (PREDICCIÓN REGISTRADA)

Propuesta: Astra_6.3 (Codex_contribution/2026-12-21_09-14_tres_experimentos.md, experimento 1). Cambios de diseño y
ejecución: Claude. Es la versión automática; la de observadores humanos queda aparte.

Un pliego (bifolio) da dos hojas y cuatro páginas. Se ocultan los pliegos, se dan las hojas ya separadas por cuadernillo
y mano (atribuciones $Q, $B y $H de ZL3b) y se pregunta si las parejas verdaderas se parecen más, en el contorno de sus
plantas, que las demás maneras de emparejar las hojas del mismo grupo.

Cambios frente a la propuesta: se añaden los cuadernillos A, B y C (una sola mano): 23 pliegos en vez de 12; la medida
principal es el parecido medio de las parejas verdaderas, más sensible que contar aciertos (que también se dan); se
controla el pliego central, cuyas hojas se tocan, y se comparan páginas de la misma cara de la piel y de caras opuestas.

Dibujo: de la imagen completa a 1000 px se separan pintura y trazos de la planta del texto, del pergamino y de los calcos
de otras páginas (manchas pálidas y azuladas). Rasgos sin color y sin tamaño, en tres bloques de igual peso:
  silueta     proporción, relleno, simetría y perfiles vertical y de anchura;
  estructura  orientación de los bordes por tercios, grosores, perímetro, piezas y dimensión fractal;
  bordes      vocabulario de 40 formas locales de contorno, sin efecto del giro ni del reflejo.
Secundario: color de la pintura (12 tonos, viveza y parte pintada).

Fases:
  calibrar   Rasgos, comprobaciones que no miran los pliegos y potencia con pliegos FALSOS: se sortea un emparejamiento y en
             una parte de las parejas una página se cambia por una copia deformada de otra. Registra la predicción.
  comprobar  Recalcula los rasgos (deben coincidir), mira los pliegos verdaderos y aplica la regla.

Uso:  python3 -I analisis/prueba_pliegos.py <carpeta_proyecto> {calibrar|comprobar}
"""
import csv
import datetime
import hashlib
import io
import itertools
import json
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.cluster.vq import kmeans2, vq

ROOT = Path(sys.argv[1]).resolve()
FASE = sys.argv[2] if len(sys.argv) > 2 else "comprobar"
IMG = ROOT / "datos" / "raw" / "beinecke" / "herbario_full"
ZL = ROOT / "datos" / "raw" / "ZL3b-n.txt"
RES = ROOT / "resultados"
SEED = 20261282
ANCHO = 1000
COPIAS = 3                 # copias deformadas por página para el control positivo
NULO = 200000              # emparejamientos sorteados del nulo principal
REPLICAS = 400
ALFA = 0.05
PROCESOS = 6
PRED = RES / "prueba_pliegos_prediccion.json"
COPIA = RES / "prueba_pliegos_al_registrar.py.txt"
RASGOS = RES / "prueba_pliegos_rasgos.csv"


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- hojas y grupos

def hojas():
    """Hoja -> (cuadernillo, pliego, mano, {'r','v'} con dibujo) de los cuadernillos A a G."""
    out = {}
    for raw in ZL.read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<f(\d+)([rv])>\s+<!(.*)>", raw)
        if not m:
            continue
        d = dict(re.findall(r"\$(\w)=(\w+)", m.group(3)))
        if d.get("I") == "H" and d.get("Q") in "ABCDEFG":
            h = out.setdefault(int(m.group(1)), (d["Q"], d["B"], d["H"], set()))
            assert h[:3] == (d["Q"], d["B"], d["H"])
            h[3].add(m.group(2))
    return out


def grupos_de(H):
    """Grupos (cuadernillo, mano) con sus hojas; fuera las hojas sin pareja (13, porque falta la 12)."""
    por_pliego = {}
    for h, (q, b, _, _) in sorted(H.items()):
        por_pliego.setdefault((q, b), []).append(h)
    G = {}
    for (q, b), hs in sorted(por_pliego.items()):
        if len(hs) == 2:
            G.setdefault((q, H[hs[0]][2]), []).extend(hs)
    return {k: sorted(v) for k, v in G.items() if len(v) > 2}, {tuple(v) for v in por_pliego.values() if len(v) == 2}


def emparejamientos(hs):
    if not hs:
        yield ()
        return
    a = hs[0]
    for b in hs[1:]:
        resto = [x for x in hs if x not in (a, b)]
        for e in emparejamientos(resto):
            yield ((a, b),) + e


# ---------------------------------------------------------------- imagen

def aislar(f):
    """Máscaras de pintura y de tinta, sin pergamino ni calcos, y canales a, b sin el fondo."""
    im = Image.open(f).convert("RGB")
    im = im.resize((ANCHO, int(ANCHO * im.height / im.width)), Image.LANCZOS)
    lab = np.asarray(im.convert("LAB"))
    L = lab[..., 0].astype(np.float32)
    A, B = (lab[..., k].view(np.int8).astype(np.float32) for k in (1, 2))      # Pillow guarda a y b con signo
    m0, m1 = int(.05 * L.shape[0]), int(.07 * L.shape[1])
    s = (slice(m0, -m0), slice(m1, -m1))
    L, A, B = L[s], A[s], B[s]
    h, w = L.shape
    yy, xx = np.mgrid[0:h:8, 0:w:8]
    y, x = yy.ravel() / h - .5, xx.ravel() / w - .5
    M = np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], 1)
    V = np.stack([c[::8, ::8].ravel() for c in (L, A, B)], 1)
    ok = (V[:, 0] > np.percentile(V[:, 0], 35)) & (V[:, 1] >= np.percentile(V[:, 1], 35))
    for _ in range(6):                                                        # pergamino: superficie de grado 2
        C = np.linalg.lstsq(M[ok], V[ok], rcond=None)[0]
        R = V - M @ C
        ok = (np.abs(R[:, 0]) < 14) & (np.hypot(R[:, 1], R[:, 2]) < 6)
    Y, X = np.mgrid[0:h, 0:w]
    Y, X = Y / h - .5, X / w - .5
    F = [C[0, k] + C[1, k] * X + C[2, k] * Y + C[3, k] * X * X + C[4, k] * Y * Y + C[5, k] * X * Y for k in range(3)]
    dA, dB, dL = (nd.gaussian_filter(z, 1.5) for z in (A - F[1], B - F[2], F[0] - L))
    dc = np.hypot(dA, dB)
    fuerte = ((dc > 9) & (dL > 12)) | (dL > 62) | ((dA > 8) & (dL > 10)) | ((dB > 11) & (dL > 14))
    debil = ((dc > 5.4) & (dL > 12)) | (dL > 45)
    calco = (dL < 36) & (dB < .5) & (dA < 4)
    fuerte = nd.binary_opening(fuerte & ~calco, iterations=2)
    e, n = nd.label(debil & ~calco)
    c = np.bincount(e[fuerte], minlength=n + 1) / np.maximum(np.bincount(e.ravel(), minlength=n + 1), 1)
    c[0] = 0
    pint = nd.binary_opening((c > .35)[e], iterations=2)
    tinta = (nd.gaussian_filter(L, 6) - L > 14) & (F[0] - L > 28)
    lleno = (pint | (dL > 25)).mean(0) > .55                                   # canto de la hoja junto al marco
    lim = int(.12 * w)
    iz, de = np.nonzero(lleno[:lim])[0], np.nonzero(lleno[-lim:])[0]
    for z in (pint, tinta):
        if len(iz):
            z[:, :iz.max() + 6] = False
        if len(de):
            z[:, w - lim + de.min() - 5:] = False
    e, n = nd.label(pint)
    for i, o in enumerate(nd.find_objects(e), 1):
        alto, an = o[0].stop - o[0].start, o[1].stop - o[1].start
        if (o[1].start <= 2 or o[1].stop >= w - 2) and alto > 4 * an and an < .09 * w:
            pint[o] &= ~(e[o] == i)
    return pint, tinta, dA, dB


def dibujo(pint, tinta):
    """Planta: pintura más los trazos unidos a ella, los grandes y los que casi la tocan (el texto son trazos sueltos)."""
    h, w = pint.shape
    e, n = nd.label(pint)
    t = np.bincount(e.ravel())
    t[0] = 0
    pint = (t >= .0004 * pint.size)[e]
    e, n = nd.label(tinta | pint, np.ones((3, 3)))
    out = np.zeros(n + 1, bool)
    out[np.unique(e[pint])] = True
    for i, o in enumerate(nd.find_objects(e), 1):
        alto, an = o[0].stop - o[0].start, o[1].stop - o[1].start
        if alto > .06 * h or (an > .16 * w and alto > .03 * h):
            out[i] = True
        if (o[1].start <= 2 or o[1].stop >= w - 2) and an < .05 * w:
            out[i] = False
    out[0] = False
    d = out[e]
    for _ in range(3):
        out[np.unique(e[nd.binary_dilation(d, iterations=5) & (e > 0)])] = True
        out[0] = False
        d = out[e]
    return d, pint


def normalizar(d):
    """Recorta la planta y la lleva a un área de caja fija, sin cambiar su proporción."""
    ys, xs = np.nonzero(d)
    y0, y1 = np.percentile(ys, [.5, 99.5]).astype(int)
    x0, x1 = np.percentile(xs, [.5, 99.5]).astype(int)
    c = d[y0:y1 + 1, x0:x1 + 1]
    k = 400 / math.sqrt(c.size)
    im = Image.fromarray((c * 255).astype(np.uint8)).resize((max(int(c.shape[1] * k), 24), max(int(c.shape[0] * k), 24)), Image.BOX)
    return np.asarray(im) > 90


def deformar(d, rs):
    """Copia «redibujada»: giro, estirado, reflejo, deformación suave, trozos que faltan y otro grosor de trazo."""
    c = np.pad(normalizar(d), 60).astype(np.float32)
    h, w = c.shape
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    ang, ey = math.radians(rs.uniform(-12, 12)), math.exp(rs.uniform(-.22, .22))
    yc, xc = Y - h / 2, X - w / 2
    if rs.random() < .5:
        xc = -xc
    U = (math.cos(ang) * yc + math.sin(ang) * xc) * ey + h / 2
    V = (-math.sin(ang) * yc + math.cos(ang) * xc) / ey + w / 2
    for Z in (U, V):
        r = nd.gaussian_filter(rs.standard_normal((h, w)).astype(np.float32), 32)
        Z += 12 * r / r.std()
    o = nd.map_coordinates(c, [U, V], order=1) > .5
    r = nd.gaussian_filter(rs.standard_normal((h, w)).astype(np.float32), 22)
    o &= r < np.percentile(r, 82)
    g = rs.integers(3)
    return nd.binary_dilation(o) if g == 0 else (nd.binary_erosion(o) if g == 1 and nd.binary_erosion(o).sum() > .5 * o.sum() else o)


def rasgos(d, rs):
    """(silueta, estructura, puntos de contorno) de una planta."""
    c = normalizar(d)
    h, w = c.shape
    tot = c.sum()
    fil = np.array([x.sum() for x in np.array_split(c, 8)]) / tot
    anch = []
    for x in np.array_split(c, 8):
        k = np.nonzero(x.any(0))[0]
        anch.append((np.ptp(k) + 1) / w if len(k) else 0.0)
    ys, xs = np.nonzero(c)
    cx = int(np.clip(round(xs.mean()), 1, w - 1))
    m = min(cx, w - cx)
    izq, der = c[:, cx - m:cx][:, ::-1], c[:, cx:cx + m]
    sil = [math.log(h / w), tot / c.size, (izq & der).sum() / max((izq | der).sum(), 1), ys.mean() / h, *fil, *anch]
    p = np.pad(c, 60).astype(np.float32)
    G = [nd.gaussian_filter(p, s) for s in (2, 4, 8, 16, 32)]
    gy, gx = np.gradient(G[0])
    mod = np.hypot(gy, gx)
    ang = np.abs(np.arctan2(np.abs(gy), np.abs(gx)))                            # 0-90°: igual tras reflejar
    est = []
    for tercio in np.array_split(np.arange(60, 60 + h), 3):
        q = np.histogram(ang[tercio], bins=5, range=(0, math.pi / 2), weights=mod[tercio])[0]
        est += list(q / max(q.sum(), 1e-9))
    dt = nd.distance_transform_edt(p > 0)[p > 0]
    est += list(np.histogram(dt, bins=[0, 2, 4, 8, 16, 1e9])[0] / tot)
    borde = (p > 0) & ~nd.binary_erosion(p > 0)
    cajas = []
    for k in (4, 8, 16, 32, 64):
        z = borde[:p.shape[0] // k * k, :p.shape[1] // k * k]
        cajas.append(math.log(max(z.reshape(z.shape[0] // k, k, z.shape[1] // k, k).any(axis=(1, 3)).sum(), 1)))
    est += [math.log(borde.sum() / math.sqrt(tot)), math.log1p(nd.label(p > 0)[1]), math.log1p(nd.label(p == 0)[1]),
            float(np.polyfit([-math.log(k) for k in (4, 8, 16, 32, 64)], cajas, 1)[0])]
    by, bx = np.nonzero(borde)
    k = rs.choice(len(by), 600, replace=len(by) < 600)
    pts = []
    for s, g in zip((2, 4, 8, 16, 32), G):
        a, b = np.gradient(g)
        pts += [g[by[k], bx[k]], s * np.hypot(a, b)[by[k], bx[k]]]
    return np.array(sil), np.array(est), np.array(pts[2:]).T


def pagina(args):
    """Rasgos de una página y de sus copias deformadas."""
    folio, k = args
    pint, tinta, dA, dB = aislar(IMG / f"f{folio}.jpg")
    d, pint = dibujo(pint, tinta)
    rs = np.random.default_rng([SEED, k])
    tono = np.arctan2(dB[pint], dA[pint])
    q = np.histogram(tono, bins=12, range=(-math.pi, math.pi))[0]
    viv = np.hypot(dA[pint], dB[pint])
    color = np.array([*(q / max(q.sum(), 1)), viv.mean() if len(viv) else 0.0, pint.sum() / max(d.sum(), 1)])
    return folio, rasgos(d, rs), color, [rasgos(deformar(d, rs), rs) for _ in range(COPIAS)]


def extraer(H):
    folios = [f"{h}{c}" for h in sorted(H) for c in "rv" if c in H[h][3]]
    with ProcessPoolExecutor(PROCESOS) as ex:
        R = list(ex.map(pagina, [(f, k) for k, f in enumerate(folios)], chunksize=4))
    P = np.vstack([r[1][2] for r in R])
    mu, sd = P.mean(0), P.std(0) + 1e-9
    libro = kmeans2((P - mu) / sd, 40, seed=SEED, minit="++")[0]

    def bolsa(p):
        return np.sqrt(np.bincount(vq((p - mu) / sd, libro)[0], minlength=len(libro)) / len(p))
    orig = [np.array([r[1][0] for r in R]), np.array([r[1][1] for r in R]), np.array([bolsa(r[1][2]) for r in R])]
    cop = [[np.array([r[3][c][b] for r in R]) for b in (0, 1)] + [np.array([bolsa(r[3][c][2]) for r in R])]
           for c in range(COPIAS)]
    color = np.array([r[2] for r in R])

    def tip(bl, ref):
        return np.hstack([(b - r.mean(0)) / (r.std(0) + 1e-6) / math.sqrt(b.shape[1]) for b, r in zip(bl, ref)])
    red = [np.round(b, 6) for b in orig]
    return folios, tip(red, red), np.stack([tip(c, red) for c in cop]), tip([np.round(color, 6)], [np.round(color, 6)]), red + [np.round(color, 6)]


def texto_rasgos(folios, bloques):
    out = io.StringIO()
    wr = csv.writer(out, lineterminator="\n")
    wr.writerow(["folio"] + [f"{n}_{i + 1}" for n, b in zip(("silueta", "estructura", "bordes", "color"), bloques) for i in range(b.shape[1])])
    for i, f in enumerate(folios):
        wr.writerow([f] + [f"{v:.6f}" for b in bloques for v in b[i]])
    return out.getvalue()


# ---------------------------------------------------------------- medida

class Pliegos:
    def __init__(self, folios, G, verdad):
        self.pos = {f: i for i, f in enumerate(folios)}
        self.G = G
        self.nombres = sorted(G)
        self.E = {g: list(emparejamientos(G[g])) for g in self.nombres}
        self.real = {g: next(i for i, e in enumerate(self.E[g]) if set(e) <= verdad) for g in self.nombres}
        self.parejas = sum(len(G[g]) // 2 for g in self.nombres)

    def pag(self, a, b, S):
        """Parecidos de las páginas de dos hojas: (misma cara de la piel, caras opuestas)."""
        def v(x, y):
            i, j = self.pos.get(x), self.pos.get(y)
            return [] if i is None or j is None else [S[i, j]]
        return (v(f"{a}r", f"{b}v") + v(f"{a}v", f"{b}r"), v(f"{a}r", f"{b}r") + v(f"{a}v", f"{b}v"))

    def valores(self, S, modo):
        """Por grupo, valor de cada pareja posible de hojas."""
        out = {}
        for g in self.nombres:
            d = {}
            for a, b in itertools.combinations(self.G[g], 2):
                m, o = self.pag(a, b, S)
                d[a, b] = {"media": np.mean(m + o), "max": max(m + o), "cara": np.mean(m) - np.mean(o)}[modo]
            out[g] = d
        return out

    def sumas(self, V, fuera=()):
        return {g: np.array([sum(V[g][p] for p in e if p not in fuera) for e in self.E[g]]) for g in self.nombres}

    def p(self, sumas, elegido, rs, n, grupos=None):
        gs = [g for g in (grupos or self.nombres)]
        obs = sum(sumas[g][elegido[g]] for g in gs)
        nul = sum(sumas[g][rs.integers(len(sumas[g]), size=n)] for g in gs)
        return obs, nul, (1 + int((nul >= obs - 1e-12).sum())) / (n + 1)

    def aciertos(self, sumas):
        """Por grupo, aciertos de la mejor solución frente a cada emparejamiento posible tomado como verdad."""
        out = {}
        for g in self.nombres:
            mejor = set(self.E[g][int(np.argmax(sumas[g]))])
            out[g] = np.array([len(mejor & set(e)) for e in self.E[g]])
        return out


def potencia(P, X, XC, modo, parte, fuerza, semilla):
    """Parte de réplicas con p < 0,05 si en esa parte de las parejas (falsas) una página copia a otra."""
    rs = np.random.default_rng([SEED, 7, semilla])
    det = 0
    for _ in range(REPLICAS):
        falso = {g: int(rs.integers(len(P.E[g]))) for g in P.nombres}
        pares = [p for g in P.nombres for p in P.E[g][falso[g]]]
        Z = X.copy()
        for k in rs.choice(len(pares), round(parte * len(pares)), replace=False):
            a, b = pares[k]
            pa = [P.pos[f"{a}{c}"] for c in "rv" if f"{a}{c}" in P.pos]
            pb = [P.pos[f"{b}{c}"] for c in "rv" if f"{b}{c}" in P.pos]
            i, j = pa[rs.integers(len(pa))], pb[rs.integers(len(pb))]
            Z[j] = fuerza * XC[rs.integers(COPIAS), i] + (1 - fuerza) * X[j]
        s = P.sumas(P.valores(np.corrcoef(Z), modo))
        det += P.p(s, falso, rs, 1999)[2] < ALFA
    return det / REPLICAS


def comprobaciones(folios, H, X, verdad):
    """Lo que ven los rasgos sin mirar los pliegos: la mano (parejas de pliegos distintos) y las dos caras de una hoja."""
    S = np.corrcoef(X)
    n = len(folios)
    hj = np.array([int(f[:-1]) for f in folios])
    q = np.array([H[h][0] for h in hj])
    b = np.array([f"{H[h][0]}{H[h][1]}" for h in hj])
    m = np.array([H[h][2] for h in hj])
    iu = np.triu_indices(n, 1)
    mixto = np.isin(q, list("DEFG"))
    sel = (q[iu[0]] == q[iu[1]]) & (b[iu[0]] != b[iu[1]]) & mixto[iu[0]]
    i, j, s = iu[0][sel], iu[1][sel], S[iu][sel]
    rs = np.random.default_rng([SEED, 3])

    def dif(mm):
        k = mm[i] == mm[j]
        return s[k].mean() - s[~k].mean()
    obs, nul = dif(m), []
    pl = {x: sorted(set(b[q == x])) for x in "DEFG"}
    mano = {x: m[b == x][0] for x in sorted(set(b))}
    for _ in range(2000):
        mm = dict(mano)
        for x in pl:
            for k, v in zip(pl[x], rs.permutation([mano[z] for z in pl[x]])):
                mm[k] = v
        nul.append(dif(np.array([mm[z] for z in b])))
    filas = [{"comprobacion": "misma mano menos distinta mano (mismo cuadernillo, pliegos distintos, D a G)", "valor": obs,
              "nulo_medio": float(np.mean(nul)), "p": (1 + sum(x >= obs - 1e-12 for x in nul)) / 2001}]
    par = [(int(np.nonzero(hj == h)[0][0]), int(np.nonzero(hj == h)[0][1])) for h in sorted(set(hj)) if (hj == h).sum() == 2]
    obs = np.mean([S[x] for x in par])
    nul = []
    for _ in range(2000):                     # versos barajados entre hojas del mismo cuadernillo y mano
        v = np.array([y for _, y in par])
        est = np.array([f"{q[x]}{m[x]}" for x, _ in par])
        for e in sorted(set(est)):
            v[est == e] = rs.permutation(v[est == e])
        nul.append(np.mean([S[x, y] for (x, _), y in zip(par, v)]))
    filas.append({"comprobacion": "recto y verso de la misma hoja (nulo: versos del mismo cuadernillo y mano)", "valor": obs,
                  "nulo_medio": float(np.mean(nul)), "p": (1 + sum(x >= obs - 1e-12 for x in nul)) / 2001})
    return filas


def escribir(nombre, filas):
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


def _pot(a):
    return potencia(*a)


def fase_calibrar():
    if PRED.exists():
        sys.exit(f"Ya existe {PRED.name}: la predicción no se sobrescribe.")
    H = hojas()
    G, verdad = grupos_de(H)
    folios, X, XC, _, bloques = extraer(H)
    RASGOS.write_text(texto_rasgos(folios, bloques), encoding="utf-8")
    P = Pliegos(folios, G, verdad)
    soluciones = math.prod(len(P.E[g]) for g in P.nombres)
    esperado = sum(len(G[g]) / 2 / (len(G[g]) - 1) for g in P.nombres)
    print(f"82: {len(folios)} páginas, {P.parejas} pliegos en {len(G)} grupos, {soluciones} soluciones, {esperado:.2f} aciertos por azar", flush=True)
    filas = [{**f, "detalle": ""} for f in comprobaciones(folios, H, X, verdad)]
    casos = [(m, q, f) for m in ("media", "max") for q, f in ((0, 1.0), (.2, 1.0), (.3, 1.0), (.5, 1.0), (.3, .5), (.5, .5))]
    with ProcessPoolExecutor(PROCESOS) as ex:
        pot = dict(zip(casos, ex.map(_pot, [(P, X, XC, m, q, f, k) for k, (m, q, f) in enumerate(casos)])))
    for (m, q, f), v in pot.items():
        filas.append({"comprobacion": f"potencia con pliegos falsos, parecido entre hojas = {m}", "valor": v, "nulo_medio": "", "p": "",
                      "detalle": f"{q:.0%} de las parejas con una página copiada; fuerza {f}"})
    for f in filas:
        print("82 calibrar", f, flush=True)
    escribir("prueba_pliegos_calibracion.csv", filas)
    modo = "max" if pot["max", .3, 1.0] > pot["media", .3, 1.0] else "media"
    informativa = pot[modo, .3, 1.0] >= .8
    pred = {
        "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "propuesta": "Astra_6.3; cambios de diseño y ejecución: Claude",
        "script_sha256": sha256(Path(__file__)), "rasgos_sha256": sha256(RASGOS),
        "pliegos": P.parejas, "soluciones": soluciones, "aciertos_por_azar": round(esperado, 3),
        "parecido_entre_hojas": modo,
        "potencia": {f"{q:.0%} de parejas, fuerza {f}": v for (m, q, f), v in pot.items() if m == modo},
        "lo_ya_visto": ("Al ajustar las máscaras se vieron páginas de las dos hojas de siete pliegos (11-14, 17-24, 20-21, 27-30, "
                        "42-47, 49-56, 52-53), sin medir su parecido ni usarlo para ajustar nada. La propuesta ya señalaba 41-48 "
                        "(no evaluable) y Layfield y Davis (2026) citan 10v-15r y 33v-40r como parejas visuales. Las pruebas "
                        "23, 79 y 80 miraron el cuadernillo, no el pliego."),
        "regla": ("Principal: parecido medio de las 23 parejas verdaderas, en contorno, frente a emparejamientos al azar dentro "
                  "de cuadernillo y mano; una cola. Hay señal de pliego si p < 0,05, si sigue con p < 0,05 sin los pliegos "
                  "centrales y si al quitar cada cuadernillo p no pasa de 0,10. Si p < 0,05 pero falla algo de lo demás, "
                  "indicio sin confirmar. El resto (aciertos, 12 pliegos de la propuesta, distancia, caras, color) es "
                  "secundario y no decide. Informativa solo si la potencia es >= 0,8 con un 30 % de parejas copiadas."),
        "informativa": informativa,
        "prediccion": ("sin señal de pliego: p >= 0,05 en la medida principal" if informativa else "no informativa por falta de potencia"),
    }
    PRED.write_text(json.dumps(pred, ensure_ascii=False, indent=1), encoding="utf-8")
    COPIA.write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
    print(f"82 calibrar: modo {modo}, potencia {pot[modo, .3, 1.0]:.2f}; informativa: {informativa}; predicción guardada")


def fase_comprobar():
    pred = json.loads(PRED.read_text(encoding="utf-8"))
    if pred["script_sha256"] != sha256(COPIA) or pred["rasgos_sha256"] != sha256(RASGOS):
        sys.exit("La copia del script o los rasgos no coinciden con la huella registrada.")
    H = hojas()
    G, verdad = grupos_de(H)
    folios, X, _, XK, bloques = extraer(H)
    if texto_rasgos(folios, bloques) != RASGOS.read_text(encoding="utf-8"):
        sys.exit("Los rasgos recalculados no coinciden con los registrados.")
    P = Pliegos(folios, G, verdad)
    modo = pred["parecido_entre_hojas"]
    rs = np.random.default_rng([SEED, 1])
    S = np.corrcoef(X)
    V = P.valores(S, modo)
    s = P.sumas(V)
    centro = {p for p in verdad if p[1] == p[0] + 1}
    filas = []

    def anota(papel, medida, obs, nul, p, n):
        filas.append({"papel": papel, "medida": medida, "pliegos": n, "valor": obs, "nulo_medio": float(np.mean(nul)),
                      "nulo_p95": float(np.percentile(nul, 95)), "p_una_cola": p, "veredicto": ""})
        print(f"82 {papel:10} {medida:62} n {n:2} valor {obs:+.4f} (nulo {np.mean(nul):+.4f}) p {p:.4f}", flush=True)

    def parecido(papel, medida, sumas, grupos=None, fuera=0):
        n = sum(len(G[g]) // 2 for g in (grupos or P.nombres)) - fuera
        obs, nul, p = P.p(sumas, P.real, rs, NULO, grupos)
        anota(papel, medida, obs / n, nul / n, p, n)
        return p
    p0 = parecido("principal", "parecido de contorno", s)
    # sin los pliegos centrales: se quitan sus hojas y se vuelve a emparejar el resto
    G2 = {g: [h for h in hs if not any(h in c for c in centro)] for g, hs in G.items()}
    P2 = Pliegos(folios, {g: v for g, v in G2.items() if len(v) > 2}, verdad)
    s2 = P2.sumas(P2.valores(S, modo))
    obs, nul, p1 = P2.p(s2, P2.real, rs, NULO)
    anota("condición", "parecido de contorno sin las hojas de los pliegos centrales", obs / P2.parejas, nul / P2.parejas, p1, P2.parejas)
    pq = [parecido("condición", f"parecido de contorno sin el cuadernillo {q}", s, [g for g in P.nombres if g[0] != q]) for q in "ABCDEFG"]
    prop = [g for g in P.nombres if g[0] in "DEFG"]
    parecido("secundaria", "parecido de contorno en los pliegos de la propuesta (D a G)", s, prop)
    ac = P.aciertos(s)
    for med, gs in (("aciertos de la mejor solución", P.nombres), ("aciertos en los pliegos de la propuesta (D a G)", prop)):
        obs, nul, p = P.p(ac, P.real, rs, NULO, gs)
        anota("secundaria", med, float(obs), nul, p, sum(len(G[g]) // 2 for g in gs))
    pares = [(g, p) for g in P.nombres for p in V[g]]
    xx, yy = np.array([p[1] - p[0] for _, p in pares], float), np.array([V[g][p] for g, p in pares])
    a, b = np.polyfit(xx, yy, 1)
    VD = {g: {p: v - a * (p[1] - p[0]) - b for p, v in V[g].items()} for g in P.nombres}
    parecido("secundaria", "parecido de contorno sin el efecto de la distancia entre hojas", P.sumas(VD))
    parecido("secundaria", "misma cara de la piel menos caras opuestas", P.sumas(P.valores(S, "cara")))
    parecido("secundaria", "parecido de color", P.sumas(P.valores(np.corrcoef(XK), modo)))
    if not pred["informativa"]:
        ver = "no informativa (registrado antes de mirar)"
    elif p0 >= ALFA:
        ver = "sin señal de pliego: se cumple la predicción"
    elif p1 < ALFA and max(pq) <= .10:
        ver = "señal de pliego en el contorno (contra la predicción)"
    else:
        ver = "indicio sin confirmar (contra la predicción en la medida principal)"
    filas[0]["veredicto"] = ver
    escribir("prueba_pliegos.csv", filas)
    det = []
    for g in P.nombres:
        orden = sorted(V[g].values(), reverse=True)
        mejor = set(P.E[g][int(np.argmax(s[g]))])
        for par in P.E[g][P.real[g]]:
            det.append({"cuadernillo": g[0], "mano": g[1], "hoja_1": par[0], "hoja_2": par[1], "central": int(par in centro),
                        "parecido": V[g][par], "puesto": 1 + sum(v > V[g][par] for v in orden), "parejas_posibles": len(orden),
                        "acertada": int(par in mejor)})
    escribir("prueba_pliegos_detalle.csv", det)
    print("82 veredicto:", ver)


if __name__ == "__main__":
    {"calibrar": fase_calibrar, "comprobar": fase_comprobar}[FASE]()
