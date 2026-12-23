"""Prueba 127: LA TINTA PALABRA A PALABRA, CON LAS FOTOS A RESOLUCIÓN COMPLETA Y DESCONTANDO LA FORMA (PREDICCIÓN SELLADA)

La 49, a 2000 px, no demostró que se recargara la pluma al empezar la línea: el lomo oscurece el principio en los rectos y el final en los versos, y las palabras no son iguales entre sí (una con
trazos altos o gruesos se ve distinta). Aquí se repite con las mismas 120 páginas del herbario a resolución completa (unos 2.700 px de ancho) y las tres cosas se separan a la vez:
  forma     ancho y alto de la palabra, parte de su caja con tinta, grosor medio del trazo y parte de la tinta en el tercio de arriba (trazos altos);
  lomo      distancia al lomo dentro de la página (cuadrática, igual en rectos y versos, que lo tienen en lados contrarios) y un desnivel propio de cada lado;
  orden     primera palabra, segunda, última y pendiente a lo largo de la línea.
OSCURIDAD: mediana del fondo de esas columnas menos la media de los píxeles del centro del trazo (los que tienen tinta por los cuatro lados), que no dependen de lo borroso del contorno.
Regresión con un nivel propio de cada línea: solo se comparan palabras de la misma línea. Intervalos del 95 % remuestreando hojas enteras, con sus dos caras (2.000 veces).
Medidas: PRIMERA, ÚLTIMA (cuánto se aparta cada una de lo que tocaría en su sitio) y BAJADA (principio menos final de la línea, todo sumado).
Control: a las mismas palabras se les barajan los sitios dentro de cada línea (así no queda orden ni lomo) y se les suma un lomo de 4 niveles y una recarga de 0, 1, 2 o 3 niveles en la primera
palabra, 100 veces cada una: se mira cuántas veces el intervalo la detecta y cuántas veces salta sin haberla.

Uso:  python3 -I analisis/prueba_tinta_completa.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_tinta as pt  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE, VECES = 20261327, "prueba_tinta_completa", 2000
FOTOS = td.ROOT / "datos" / "raw" / "beinecke"
FORMA = ["ancho", "alto", "llena", "grosor", "arriba"]
ORDEN = ["primera", "segunda", "ultima", "pendiente"]


def pagina(f):
    """Palabras de una página: sitio, forma y oscuridad."""
    p5 = FOTOS / "herbario_500" / f
    im5, im = Image.open(p5), Image.open(FOTOS / "herbario_full" / f)
    lin, _ = pt.lineas_de(np.asarray(im5.convert("L")), np.asarray(im5.convert("RGB")))
    rgb, gris = np.asarray(im.convert("RGB")).astype(int), np.asarray(im.convert("L")).astype(float)
    k, folio, out = gris.shape[1] / im5.size[0], f[:-4], []
    e = gris.shape[1] / 2000
    for n, L in enumerate(lin):
        x0, x1 = max(0, int(L["x0"] * k - 8 * e)), min(gris.shape[1], int(L["x1"] * k + 8 * e))
        y0, y1 = int(L["y0"] * k), int(L["y1"] * k)
        g, c = gris[y0:y1, x0:x1], rgb[y0:y1, x0:x1]
        t = (g < np.median(g) - 40) & (c[:, :, 0] - c[:, :, 1] >= 8) & (c[:, :, 1] >= c[:, :, 2])
        xs = np.where(t.sum(0) >= 2)[0]
        if not len(xs):
            continue
        cortes = np.where(np.diff(xs) > 14 * e)[0]
        ws = []
        for a, b in zip(np.r_[xs[0], xs[cortes + 1]], np.r_[xs[cortes], xs[-1]]):
            s, m = g[:, a:b + 1], t[:, a:b + 1]
            if b - a < 20 * e or m.sum() < 90 or (~m).sum() < 90:
                continue
            q = np.pad(m, 1)
            centro = m & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
            borde = m.sum() - centro.sum()
            if centro.sum() < 30:
                continue
            ys = np.where(m.any(1))[0]
            ws.append({"x": (x0 + (a + b) / 2) / gris.shape[1], "ancho": (b - a) / e, "alto": (ys[-1] - ys[0]) / e, "llena": m.mean(), "grosor": 2 * m.sum() / max(1, borde) / e,
                       "arriba": m[:m.shape[0] // 3].sum() / m.sum(), "oscuridad": float(np.median(s[~m]) - s[centro].mean())})
        if len(ws) >= 3:
            out += [{"folio": folio, "hoja": folio[:-1], "lado": folio[-1], "linea": n + 1, "palabra": j + 1, "de": len(ws), **w} for j, w in enumerate(ws)]
    return out


def palabras(guardar=False):
    ff = sorted(p.name for p in (FOTOS / "herbario_full").glob("f*.jpg") if (FOTOS / "herbario_500" / p.name).exists())
    with ProcessPoolExecutor(8) as ex:
        F = [w for x in ex.map(pagina, ff) for w in x]
    if guardar:
        td.pog.escribir(f"{NOMBRE}_detalle.csv", F)
    return F


class Regresion:
    """Mínimos cuadrados con un nivel por línea; guarda las sumas de cada hoja para remuestrear deprisa."""

    def __init__(self, F, con=("forma", "lomo")):
        lin, self.lin = {}, []
        for f in F:
            self.lin.append(lin.setdefault((f["folio"], f["linea"]), len(lin)))
        self.lin, self.n = np.array(self.lin), len(lin)
        col = {"primera": [f["palabra"] == 1 for f in F], "segunda": [f["palabra"] == 2 for f in F], "ultima": [f["palabra"] == f["de"] for f in F], "pendiente": [(f["palabra"] - 1) / (f["de"] - 1) for f in F]}
        if "lomo" in con:
            d = np.array([f["x"] if f["lado"] == "r" else 1 - f["x"] for f in F])
            col.update(lomo=d, lomo2=d ** 2)
        if "forma" in con:
            for k in FORMA:
                v = np.array([f[k] for f in F])
                z = (v - v.mean()) / v.std()
                col.update({k: z, f"{k}2": z ** 2})
        self.nombres, self.X = list(col), self.centrar(np.array(list(col.values()), float).T)
        hojas = {h: i for i, h in enumerate(dict.fromkeys(f["hoja"] for f in F))}
        self.hoja, self.nh = np.array([hojas[f["hoja"]] for f in F]), len(hojas)
        self.XX = np.array([self.X[self.hoja == h].T @ self.X[self.hoja == h] for h in range(self.nh)])

    def centrar(self, X):
        X = X.reshape(len(X), -1)
        s = np.zeros((self.n, X.shape[1]))
        np.add.at(s, self.lin, X)
        return X - (s / np.bincount(self.lin)[:, None])[self.lin]

    def ajustar(self, y, veces, rng):
        y = self.centrar(np.asarray(y, float))[:, 0]
        Xy = np.array([self.X[self.hoja == h].T @ y[self.hoja == h] for h in range(self.nh)])
        i = {n: k for k, n in enumerate(self.nombres)}

        def med(w):
            b = np.linalg.lstsq(np.tensordot(w, self.XX, 1), w @ Xy, rcond=None)[0]
            return np.array([b[i["primera"]], b[i["ultima"]], b[i["primera"]] - b[i["ultima"]] - b[i["pendiente"]]])
        v = med(np.ones(self.nh))
        B = np.array([med(np.bincount(rng.integers(self.nh, size=self.nh), minlength=self.nh).astype(float)) for _ in range(veces)])
        lo, hi = np.quantile(B, [.025, .975], axis=0)
        return {n: (float(a), float(b), float(c)) for n, a, b, c in zip(("PRIMERA", "ÚLTIMA", "BAJADA"), v, lo, hi)}


def baraja_lineas(F, rng):
    """La oscuridad de cada palabra viaja con su forma a otro sitio de su línea."""
    G, i = [], 0
    while i < len(F):
        n = F[i]["de"]
        for a, b in zip(range(i, i + n), rng.permutation(n) + i):
            G.append({**F[a], **{k: F[b][k] for k in FORMA + ["oscuridad"]}})
        i += n
    return G


_F = []


def plantado(a):
    recarga, r = a
    if not _F:
        with (td.RES / f"{NOMBRE}_detalle.csv").open(newline="", encoding="utf-8") as fh:
            _F.extend({k: (v if k in ("folio", "hoja", "lado") else float(v) if k in ("x", "oscuridad", *FORMA) else int(v)) for k, v in f.items()} for f in csv.DictReader(fh))
    rng = np.random.default_rng([SEED, int(10 * recarga), r])
    G = baraja_lineas(_F, rng)
    y = [f["oscuridad"] + 4 * (1 - (f["x"] if f["lado"] == "r" else 1 - f["x"])) + recarga * (f["palabra"] == 1) for f in G]
    v = Regresion(G).ajustar(y, 200, rng)
    return {"recarga": recarga, "repeticion": r, **{f"{k}: {n}": x for k, t in v.items() for n, x in zip(("valor", "inferior", "superior"), t)}}


def calibrar():
    F = palabras(not td.rutas(NOMBRE)[0].exists())
    print(len(F), "palabras", len({(f["folio"], f["linea"]) for f in F}), "líneas", len({f["folio"] for f in F}), "páginas", {k: round(statistics.mean(f[k] for f in F), 2) for k in FORMA + ["oscuridad"]})
    with ProcessPoolExecutor(10) as ex:
        P = list(ex.map(plantado, [(x, r) for x in (0, 1, 2, 3) for r in range(100)], chunksize=5))
    R = [{"recarga": x, "veces": len(g), "PRIMERA media": statistics.mean(f["PRIMERA: valor"] for f in g), "la detecta": statistics.mean(f["PRIMERA: inferior"] > 0 for f in g), "BAJADA media": statistics.mean(f["BAJADA: valor"] for f in g),
          "bajada detectada": statistics.mean(f["BAJADA: inferior"] > 0 for f in g), "salta la última": statistics.mean(f["ÚLTIMA: superior"] < 0 or f["ÚLTIMA: inferior"] > 0 for f in g)} for x in (0, 1, 2, 3) if (g := [f for f in P if f["recarga"] == x])]
    td.mostrar(R)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(127, NOMBRE, __file__, control=R, detalle_sha256=td.pog.sha(td.RES / f"{NOMBRE}_detalle.csv"), lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = ("Prueba 49, a 2000 px y sin descontar la forma: primera palabra frente a la media de su línea, -0,4 niveles [-1,2; 0,3]; última, -1,7 [-2,7; -0,7]; principio menos final, 1,3 [-0,3; 2,8] quitando el lomo. "
         "Aquí se han medido las palabras a resolución completa, pero no se ha mirado ninguna media por sitio en la línea.")
REGLA = "Hay recarga al empezar línea si el intervalo del 95 % de PRIMERA queda entero por encima de cero. La tinta se gasta a lo largo de la línea si queda por encima de cero el de BAJADA."
PREDICCION = ["PRIMERA no queda entera por encima de cero: no se demuestra recarga al empezar línea.", "ÚLTIMA queda entera por debajo de cero: la última palabra se ve más clara de lo que toca.", "Sin descontar la forma, BAJADA cambia en menos de un nivel."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    F = palabras()
    y = [f["oscuridad"] for f in F]
    R = []
    casos = {"completo": (F, ("forma", "lomo")), "sin descontar la forma": (F, ("lomo",)), "sin descontar el lomo": (F, ("forma",)), "líneas de 3 a 5 palabras": ([f for f in F if f["de"] <= 5], ("forma", "lomo")), "líneas de 6 o más": ([f for f in F if f["de"] >= 6], ("forma", "lomo"))}
    for k, (n, (G, con)) in enumerate(casos.items()):
        v = Regresion(G, con).ajustar([f["oscuridad"] for f in G], VECES, np.random.default_rng([SEED, k]))
        R.append({"modelo": n, "palabras": len(G), "lineas": len({(f["folio"], f["linea"]) for f in G}), **{f"{m}: {a}": x for m, t in v.items() for a, x in zip(("valor", "inferior", "superior"), t)}})
    v = {r["modelo"]: r for r in R}
    c = v["completo"]
    for i, s in enumerate((c["PRIMERA: inferior"] <= 0, c["ÚLTIMA: superior"] < 0, abs(c["BAJADA: valor"] - v["sin descontar la forma"]["BAJADA: valor"]) < 1)):
        R[i].update(prediccion=i + 1, se_cumple=bool(s))
    td.pog.escribir(f"{NOMBRE}.csv", R)
    td.mostrar(R)
    # cuánto explica la forma, dentro de la línea
    r = Regresion(F)
    yc = r.centrar(np.array(y))[:, 0]
    r2 = lambda cols: 1 - ((yc - r.X[:, cols] @ np.linalg.lstsq(r.X[:, cols], yc, rcond=None)[0]) ** 2).sum() / (yc ** 2).sum()   # noqa: E731
    f_ = [i for i, n in enumerate(r.nombres) if n.rstrip("2") in FORMA]
    print("parte de la variación dentro de la línea: forma", round(float(r2(f_)), 3), "todo", round(float(r2(list(range(len(r.nombres))))), 3), d["prediccion"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
