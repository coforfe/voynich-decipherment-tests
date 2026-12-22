"""Prueba 93 (PILOTO, sin predicción sellada): ¿SE VE EN LAS FOTOS QUÉ SE HIZO PRIMERO, EL DIBUJO, LA ESCRITURA O LA PINTURA?

Propuesta: Astra_6.3 (Codex_contribution/2026-12-22_00-12_plan_fabricacion_voynich.md, propuesta 2). Piloto y ejecución: Claude.

Antes de clasificar cruces hay que saber si las fotos permiten hacerlo. Tres partes, sobre 120 páginas a resolución completa (unos 17 px/mm):

  cruces   Trazos que pasan de pergamino a pintura en línea recta. Medida r: contraste (logaritmo de la luz) dentro de la pintura entre
           contraste fuera, en el canal más claro de esa pintura. Una capa opaca encima del trazo lo apaga (r cerca de 0); una
           transparente, o la tinta encima, lo dejan igual (r cerca de 1).
  controles «pergamino»: los mismos trazos con la máscara de pintura de OTRA página, donde no hay ninguna capa (r debe ser 1 y su dispersión
           es el error de la medida). «encima»: además se multiplica el pergamino por el color de esa pintura, como si la tinta fuera encima.
  letras   Letras de renglón que tocan pintura con color, para saber cuántos encuentros hay. LECTURA es la clasificación a ojo de un solo
           lector (Claude), sin cegar, sobre recortes ampliados de todos los candidatos.
  esquiva  Letras de renglón que caen sobre la pintura, y las que caerían al desplazar la pintura de 10 a 29 mm en ocho direcciones.

Uso:  python3 -I analisis/prueba_orden_trazos.py <carpeta_proyecto>          (menos de 2 minutos con 8 procesos)
"""
import csv
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_pliegos as pp  # noqa: E402

RES = pp.RES
SEED = 20261293
PROCESOS = 8
OCHO = np.ones((3, 3))
LUT = np.log(np.where(np.arange(256) <= 10.31, np.arange(256) / 255 / 12.92, ((np.arange(256) / 255 + .055) / 1.055) ** 2.4)
             + .004).astype(np.float32)
MINP, RADIO, ALCANCE = 8, 60, 32           # puntos mínimos por lado; alcance del cruce (px de la imagen completa)
# Encuentros de letra y pintura vistos a ojo en los candidatos: página -> (tipo, qué se ve). Lo demás es dibujo, no letra, o no se tocan.
LECTURA = {
    "f4r": ("cubre", "goterones azul y rojo sobre dos renglones; el azul tapa el pie de una letra (accidente, no relleno)"),
    "f49r": ("cubre", "el azul de la flor corta el remate de la última letra; puede ser también el contorno de la flor"),
    "f87v": ("indeterminado", "el rojizo del tallo tiñe una letra alta que sigue viéndose"),
    "f24r": ("indeterminado", "dos letras cruzan el contorno de la hoja y apenas rozan el verde"),
    "f93r": ("indeterminado", "mancha parda y verdosa sobre muchos renglones; las letras se ven igual dentro y fuera"),
    "f8r": ("indeterminado", "mancha ocre sobre letras"), "f25r": ("indeterminado", "mancha ocre sobre letras"),
    "f27v": ("indeterminado", "mancha ocre sobre letras"), "f30r": ("indeterminado", "mancha ocre sobre letras"),
    "f1v": ("roce", ""), "f6v": ("roce", ""), "f7v": ("roce", ""), "f14r": ("roce", ""), "f16r": ("roce", ""), "f17v": ("roce", ""),
    "f26r": ("roce", ""), "f27r": ("roce", ""), "f39r": ("roce", ""), "f42r": ("roce", ""), "f47v": ("roce", ""), "f49v": ("roce", ""),
    "f52v": ("roce", ""), "f93v": ("roce", ""), "f96r": ("roce", ""), "f96v": ("roce", ""),
}


def orden(p):
    return int(re.findall(r"\d+", p.stem)[0]), p.stem


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with open(RES / nombre, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, campos, lineterminator="\n")
        w.writeheader()
        w.writerows([{k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in f.items()} for f in filas])


# ---------------------------------------------------------------- escala de 1000 px: pintura, letras y esquiva

def pagina_mil(p):
    """Máscara de pintura, letras que tocan pintura con color y letras sobre la pintura al desplazarla."""
    pint, tinta, dA, dB = pp.aislar(p)
    e, n = nd.label(pint)
    t = np.bincount(e.ravel(), minlength=n + 1)
    t[0] = 0
    grande = (t >= .0002 * pint.size)[e]
    ix = np.arange(n + 1)
    viva, a, b = (nd.median(z, e, ix) for z in (np.hypot(dA, dB), dA, dB))
    color = ((t >= 150) & ((viva > 9) | (b < -4) | (a < -5)))[e]                  # fuera los borrones de tinta parda
    g, n = nd.label(tinta, OCHO)
    t = np.bincount(g.ravel(), minlength=n + 1)
    dist = nd.distance_transform_edt(~color)
    G = []
    for i, o in enumerate(nd.find_objects(g), 1):
        al, an = o[0].stop - o[0].start, o[1].stop - o[1].start
        if 5 <= al <= 34 and 3 <= an <= 70 and t[i] >= 12:
            G.append(((o[0].start + o[0].stop) / 2, (o[1].start + o[1].stop) / 2, dist[o][g[o] == i].min()))
    G = np.array(G).reshape(-1, 3)
    limpias = G[G[:, 2] > 6]

    def renglon(q):
        return max((((limpias[:, 1] - q[1]) * s > 4) & ((limpias[:, 1] - q[1]) * s < 120) & (np.abs(limpias[:, 0] - q[0]) < 8)).sum()
                   for s in (-1, 1))
    R = G[[renglon(q) >= 5 for q in G]] if len(G) else G
    toca = []
    for q in R[R[:, 2] <= 2]:
        if all(abs(q[0] - d[0]) > 18 or abs(q[1] - d[1]) > 18 for d in toca):
            toca.append((q[0], q[1]))
    y, x = R[:, 0].astype(int), R[:, 1].astype(int)
    h, w = color.shape

    def sobre(dy, dx):
        yy, xx = y - dy, x - dx
        d = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
        return int(color[yy[d], xx[d]].sum())
    mov = [sobre(int(k * sy), int(k * sx)) for k in (60, 90, 120, 150, 180)
           for sy, sx in ((0, 1), (0, -1), (1, 0), (-1, 0), (.7, .7), (.7, -.7), (-.7, .7), (-.7, -.7))]
    return grande, toca, len(R), sobre(0, 0), float(np.mean(mov))


# ---------------------------------------------------------------- imagen completa: cruces

def crestas(lum):
    """Centro de los trazos oscuros y su normal."""
    s = 2.6
    Hyy, Hxx, Hxy = (nd.gaussian_filter(lum, s, order=o) for o in ((2, 0), (0, 2), (1, 1)))
    lam = ((Hxx + Hyy) / 2 + np.sqrt(((Hxx - Hyy) / 2) ** 2 + Hxy ** 2)) * s * s
    ang = .5 * np.arctan2(2 * Hxy, Hxx - Hyy)
    nx, ny = np.cos(ang), np.sin(ang)
    y, x = np.nonzero(lam > .05)
    v = [nd.map_coordinates(lam, [y + k * ny[y, x], x + k * nx[y, x]], order=1, mode="nearest") for k in (1, -1)]
    ok = (lam[y, x] >= v[0]) & (lam[y, x] >= v[1])
    m = np.zeros(lum.shape, bool)
    m[y[ok], x[ok]] = True
    return m, nx, ny


def medir(canales, pint, cre, nx, ny, pagina, tipo):
    y, x = np.nonzero(cre)

    def en(M, k, o=1):
        return nd.map_coordinates(M.astype(np.float32), [y + k * ny[y, x], x + k * nx[y, x]], order=o, mode="nearest")
    lados = np.stack([en(pint, k, 0) > .5 for k in (-11, -8, 8, 11)])
    dentro, fuera = lados.all(0), ~lados.any(0)
    fondo = np.stack([(en(c, -11) + en(c, 11)) / 2 for c in canales], 1)
    C = fondo - np.stack([c[y, x] for c in canales], 1)
    g = nd.label(nd.binary_dilation(cre, OCHO), OCHO)[0][y, x]
    out = []
    for k in np.unique(g[dentro]):
        q = np.nonzero(g == k)[0]
        a, b = q[dentro[q]], q[fuera[q]]
        if len(a) < MINP or len(b) < MINP or len(a) * len(b) > 4e7:
            continue
        d = np.hypot(y[a][:, None] - y[b][None], x[a][:, None] - x[b][None])
        cerca, quien, usados = d.min(1), d.argmin(1), np.zeros(len(a), bool)
        while True:
            z = np.where(usados, 1e9, cerca)
            i = int(z.argmin())
            if z[i] > 30:
                break
            j = b[quien[i]]
            cy, cx = (y[a[i]] + y[j]) / 2, (x[a[i]] + x[j]) / 2
            da, db = np.hypot(y[a] - cy, x[a] - cx), np.hypot(y[b] - cy, x[b] - cx)
            A, B = a[(da < ALCANCE) & ~usados], b[db < ALCANCE]
            usados |= da < 1.5 * RADIO
            if len(A) < MINP or len(B) < MINP:
                continue
            X = np.stack([y[B], x[B]], 1).astype(float)
            m = X.mean(0)
            v = np.linalg.svd(X - m, full_matrices=False)[2][0]

            def lejos(q):
                return np.abs((y[q] - m[0]) * v[1] - (x[q] - m[1]) * v[0])
            if np.sqrt((lejos(B) ** 2).mean()) > 3:
                continue
            A = A[lejos(A) < 6]                                       # la parte de dentro continúa la recta de fuera
            if len(A) < MINP or np.ptp((y[A] - m[0]) * v[0] + (x[A] - m[1]) * v[1]) < 9:
                continue
            tA, tB = (np.angle(np.mean(np.exp(2j * np.arctan2(ny[y[q], x[q]], nx[y[q], x[q]])))) for q in (A, B))
            giro = np.degrees(abs(np.angle(np.exp(1j * (tA - tB)))) / 2)
            c = int(np.median(fondo[A], 0).argmax())
            ci, co = np.median(C[A, c]), np.median(C[B, c])
            if co >= .25 and giro < 30:
                out.append(dict(pagina=pagina, tipo=tipo, y=int(cy), x=int(cx), canal="RGB"[c], contraste_dentro=ci, contraste_fuera=co, r=ci / co))
    return out


def completa(p, chica):
    im = Image.open(p).convert("RGB")
    w, h = im.size
    h1 = int(pp.ANCHO * h / w)
    M = np.zeros((h1, pp.ANCHO), np.uint8)
    y0, x0 = int(.05 * h1), int(.07 * pp.ANCHO)
    M[y0:y0 + chica.shape[0], x0:x0 + chica.shape[1]] = chica * 255
    P = np.asarray(Image.fromarray(M).resize((w, h), Image.BILINEAR)) > 127
    k = w / pp.ANCHO
    ma = np.zeros((h, w), bool)
    ma[int(y0 * k):-int(y0 * k), int(x0 * k):-int(x0 * k)] = True
    return LUT[np.asarray(im)], P, ma


def pagina_completa(a):
    p, chica, otra, chica2 = a
    lum, P, ma = completa(p, chica)

    def suave(z):
        return [nd.gaussian_filter(z[..., k], 1.2) for k in range(3)]
    cre, nx, ny = crestas(lum.mean(2))
    can = suave(lum)
    out = medir(can, P, cre & ma, nx, ny, p.stem, "pintura")
    lo, Q, _ = completa(otra, chica2)
    h, w = min(P.shape[0], Q.shape[0]), min(P.shape[1], Q.shape[1])
    Z = np.zeros_like(P)
    Z[:h, :w] = Q[:h, :w]
    libre = ma & ~nd.binary_dilation(P, iterations=14)
    out += medir(can, Z, cre & libre, nx, ny, p.stem, "pergamino")
    m = lo[::9, ::9]
    base = np.array([np.median(m[..., k][~Q[::9, ::9] & (m.mean(2) > -1.6)]) for k in range(3)], np.float32)
    sim = lum.copy()
    sim[:h, :w][Z[:h, :w]] += (lo[:h, :w] - base)[Z[:h, :w]]
    cre, nx, ny = crestas(sim.mean(2))
    return out + medir(suave(sim), Z, cre & libre, nx, ny, p.stem, "encima")


def main():
    fs = sorted(pp.IMG.glob("*.jpg"), key=orden)
    H = pp.hojas()
    with ProcessPoolExecutor(PROCESOS) as ex:
        M = list(ex.map(pagina_mil, fs))
        T = [(p, M[i][0], fs[(i + 37) % len(fs)], M[(i + 37) % len(fs)][0]) for i, p in enumerate(fs)]
        cruces = [c for r in ex.map(pagina_completa, T) for c in r]
    escribir("prueba_orden_trazos_cruces.csv", cruces)

    filas, por_pliego = [], {}
    for p, (_, toca, n, s0, s1) in zip(fs, M):
        tipo, nota = LECTURA.get(p.stem, ("", ""))
        filas.append(dict(pagina=p.stem, letras_en_renglon=n, candidatos_junto_a_pintura=len(toca), letras_sobre_pintura=s0,
                          letras_sobre_pintura_desplazada=s1, lectura=tipo, nota=nota))
        hoja = H.get(orden(p)[0])
        v = por_pliego.setdefault((hoja[0], hoja[1]) if hoja else p.stem[:-1], [0, 0.])
        v[0] += s0
        v[1] += s1
    escribir("prueba_orden_trazos_paginas.csv", filas)

    res = []
    r = {t: np.array([c["r"] for c in cruces if c["tipo"] == t]) for t in ("pintura", "pergamino", "encima")}
    for t, v in r.items():
        res.append(dict(medida=f"cruces: {t}", n=len(v), paginas=len({c["pagina"] for c in cruces if c["tipo"] == t}), mediana=np.median(v),
                        p5=np.percentile(v, 5), p95=np.percentile(v, 95)))
    u = np.percentile(r["pergamino"], 5)
    res.append(dict(medida="opacidad mínima para ver un cruce suelto (1 - p5 de pergamino)", mediana=1 - u))
    for t in ("cubre", "indeterminado", "roce"):
        res.append(dict(medida=f"lectura: {t}", paginas=sum(f["lectura"] == t for f in filas)))
    s0, s1 = sum(f["letras_sobre_pintura"] for f in filas), sum(f["letras_sobre_pintura_desplazada"] for f in filas)
    rs = np.random.default_rng(SEED)
    V = np.array([por_pliego[k] for k in sorted(por_pliego, key=str)])
    b = V[rs.integers(0, len(V), (4000, len(V)))].sum(1)
    b = b[:, 0] / b[:, 1]
    con = V[V[:, 1] >= 1]
    res += [dict(medida="candidatos junto a pintura", n=sum(f["candidatos_junto_a_pintura"] for f in filas)),
            dict(medida="letras en renglón", n=sum(f["letras_en_renglon"] for f in filas)),
            dict(medida="esquiva: letras sobre la pintura", n=s0), dict(medida="esquiva: letras sobre la pintura desplazada (media)", mediana=s1),
            dict(medida="esquiva: cociente real / desplazada (IC 95 % por pliegos)", n=len(V), mediana=s0 / s1, p5=np.percentile(b, 2.5),
                 p95=np.percentile(b, 97.5)),
            dict(medida="esquiva: pliegos con menos letras de lo esperado", n=int((con[:, 0] < con[:, 1]).sum()), paginas=len(con))]
    escribir("prueba_orden_trazos.csv", res)
    for f in res:
        print({k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in f.items()})


if __name__ == "__main__":
    main()
