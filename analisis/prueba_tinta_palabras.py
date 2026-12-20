"""Prueba 49: LA TINTA PALABRA A PALABRA, CON LAS IMÁGENES A 2000 PX.

La prueba 43, a 500 px (unos 12 px por línea), no vio recargas de pluma al empezar la línea: la diferencia entre el
principio y el final de la línea era la sombra del lomo. Con las mismas 120 páginas del herbario a 2000 px de ancho
(unos 50 px por línea) se puede medir la tinta de cada palabra:

  1. líneas: las mismas cajas de la prueba 43 (detectadas a 500 px), pasadas a 2000 px;
  2. palabras: dentro de la caja, tramos de columnas con tinta separados por huecos de 14 px o más (el hueco entre
     letras de una palabra rara vez pasa de 8-10 px a esta escala); se quedan las de 20 px de ancho o más;
  3. oscuridad de cada palabra: mediana del fondo (píxeles sin tinta de esas mismas columnas) menos la media de los
     píxeles de tinta. Tinta: 40 niveles más oscura que el fondo local y de color pardo, como en la prueba 43.

Medidas:
  - perfil a lo largo de la línea: oscuridad de la palabra 1, 2, 3... y de las tres últimas, menos la media de su línea;
  - salto entre palabras seguidas: dentro de la línea, y del final de una línea al principio de la siguiente;
  - recargas: subidas de oscuridad mayores que 2 desviaciones típicas de los saltos dentro de la línea, en el
    salto de línea y dentro de ella; y bajadas del mismo tamaño, como control: si el salto de línea solo fuera más
    ruidoso (las dos palabras están lejos en la página), subirían las dos por igual;
  - parecido entre palabras: correlación de la oscuridad (descontada la media de la página) entre palabras seguidas
    de la misma línea, a 2 y 3 palabras, y entre la última de una línea y la primera de la siguiente.
Control del lomo como en la prueba 43: en el recto el lomo queda a la izquierda y en el verso a la derecha; el efecto de
la escritura es la media de recto y verso, y el del lomo, la mitad de su diferencia. Intervalos del 95 % remuestreando
páginas (2000 veces).

Uso:  python3 -I analisis/prueba_tinta_palabras.py <carpeta_proyecto>
"""
import csv
import random
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_tinta as pt  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
IMG5 = ROOT / "datos" / "raw" / "beinecke" / "herbario_500"
IMG2 = ROOT / "datos" / "raw" / "beinecke" / "herbario_2000"
SEED = 20261249
HUECO = 14


def palabras_de(gris, rgb, caja):
    x0, y0, x1, y1 = caja
    g = gris[y0:y1, x0:x1].astype(float)
    r, v, a = (rgb[y0:y1, x0:x1, k].astype(int) for k in range(3))
    fondo = float(np.median(g))
    tinta = (g < fondo - 40) & (r - v >= 8) & (v >= a)
    col = tinta.sum(axis=0) >= 2
    xs = np.where(col)[0]
    if len(xs) == 0:
        return []
    tramos, ini = [], xs[0]
    for p, q in zip(xs, xs[1:]):
        if q - p > HUECO:
            tramos.append((ini, p))
            ini = q
    tramos.append((ini, xs[-1]))
    out = []
    for a0, a1 in tramos:
        if a1 - a0 < 20:
            continue
        sg, sm = g[:, a0:a1 + 1], tinta[:, a0:a1 + 1]
        if sm.sum() < 50 or (~sm).sum() < 50:
            continue
        out.append({"x0": x0 + int(a0), "x1": x0 + int(a1), "oscuridad": float(np.median(sg[~sm]) - sg[sm].mean())})
    return out


def corr(pares):
    if len(pares) < 30:
        return float("nan")
    a, b = zip(*pares)
    return float(np.corrcoef(a, b)[0, 1])


def medidas(lineas):
    """lineas: lista de (folio, lado, nº de línea, [oscuridad de cada palabra]) de las páginas elegidas."""
    perfil = {}
    dentro, cambio, sube_d, sube_c = [], [], 0, 0
    pares = {1: [], 2: [], 3: [], "salto": []}
    media_pag = {}
    for f, _, _, w in lineas:
        media_pag.setdefault(f, []).extend(w)
    media_pag = {f: statistics.mean(v) for f, v in media_pag.items()}
    for f, _, _, w in lineas:
        m = statistics.mean(w)
        for k in range(min(4, len(w))):
            perfil.setdefault(f"p{k + 1}", []).append(w[k] - m)
        for k in range(1, 4):
            if len(w) >= 6:
                perfil.setdefault(f"u{k}", []).append(w[-k] - m)
        dentro += [b - a for a, b in zip(w, w[1:])]
        c = [x - media_pag[f] for x in w]
        for k in (1, 2, 3):
            pares[k] += list(zip(c, c[k:]))
    for (f, _, n, w), (f2, _, n2, w2) in zip(lineas, lineas[1:]):
        if f == f2 and n2 == n + 1:
            cambio.append(w2[0] - w[-1])
            pares["salto"].append((w[-1] - media_pag[f], w2[0] - media_pag[f]))
    sd = statistics.pstdev(dentro)
    sube_d = sum(d > 2 * sd for d in dentro) / len(dentro)
    sube_c = sum(d > 2 * sd for d in cambio) / len(cambio)
    baja_d = sum(d < -2 * sd for d in dentro) / len(dentro)
    baja_c = sum(d < -2 * sd for d in cambio) / len(cambio)
    out = {k: statistics.mean(v) for k, v in sorted(perfil.items())}
    out.update({"salto_dentro_media": statistics.mean(dentro), "salto_cambio_linea_media": statistics.mean(cambio),
                "recargas_dentro_pct": 100 * sube_d, "recargas_cambio_linea_pct": 100 * sube_c,
                "bajadas_dentro_pct": 100 * baja_d, "bajadas_cambio_linea_pct": 100 * baja_c,
                "asimetria_dentro": 100 * (sube_d - baja_d), "asimetria_cambio_linea": 100 * (sube_c - baja_c),
                "asimetria_exceso": 100 * ((sube_c - baja_c) - (sube_d - baja_d)),
                "corr_1": corr(pares[1]), "corr_2": corr(pares[2]), "corr_3": corr(pares[3]), "corr_salto": corr(pares["salto"]),
                "palabras": sum(len(w) for *_, w in lineas), "lineas": len(lineas), "cambios": len(cambio)})
    return out


if __name__ == "__main__":
    filas, lineas = [], []
    for f2 in sorted(IMG2.glob("f*.jpg")):
        f5 = IMG5 / f2.name
        if not f5.exists():
            continue
        g5 = np.asarray(Image.open(f5).convert("L"))
        lin, _ = pt.lineas_de(g5, np.asarray(Image.open(f5).convert("RGB")))
        rgb = np.asarray(Image.open(f2).convert("RGB"))
        gris = np.asarray(Image.open(f2).convert("L"))
        k = gris.shape[1] / g5.shape[1]
        lado = "recto" if f2.stem.endswith("r") else "verso"
        dib = []
        for n, L in enumerate(lin):
            caja = (int(L["x0"] * k) - 8, int(L["y0"] * k), int(L["x1"] * k) + 8, int(L["y1"] * k))
            ws = palabras_de(gris, rgb, caja)
            dib.append((caja, ws))
            if len(ws) >= 3:
                lineas.append((f2.stem, lado, n + 1, [w["oscuridad"] for w in ws]))
                for j, w in enumerate(ws):
                    filas.append({"folio": f2.stem, "lado": lado, "linea": n + 1, "palabra": j + 1, "de": len(ws), **w})
        if f2.stem in ("f10r", "f20v"):
            im = Image.open(f2).convert("RGB")
            d = ImageDraw.Draw(im)
            for caja, ws in dib:
                d.rectangle(caja, outline=(220, 30, 30), width=3)
                for w in ws:
                    d.rectangle([w["x0"], caja[1] + 4, w["x1"], caja[3] - 4], outline=(30, 90, 220), width=2)
            im.save(RES / f"prueba_tinta_palabras_{f2.stem}.jpg", quality=88)
    print(f"{len(lineas)} líneas con 3 o más palabras, {len(filas)} palabras, {len({x[0] for x in lineas})} páginas")
    with (RES / "prueba_tinta_palabras_detalle.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)

    res = []
    for lado in ("recto", "verso", "todas"):
        m = medidas([x for x in lineas if lado == "todas" or x[1] == lado])
        res.append({"grupo": lado, **m})
        print(lado, {k: round(v, 3) for k, v in m.items()})
    # escritura y lomo, con intervalos por remuestreo de páginas
    rs = random.Random(SEED)
    pags = sorted({(x[0], x[1]) for x in lineas})
    por = {p: [x for x in lineas if (x[0], x[1]) == p] for p in pags}
    claves = ["p1", "p2", "u1", "salto_dentro_media", "salto_cambio_linea_media", "recargas_dentro_pct",
              "recargas_cambio_linea_pct", "bajadas_dentro_pct", "bajadas_cambio_linea_pct", "asimetria_dentro", "asimetria_cambio_linea", "asimetria_exceso", "corr_1", "corr_2", "corr_salto"]

    def efectos(sel):
        # sel: páginas (con repetición); se renumeran para que las repetidas no se tomen por seguidas
        rec, ver = [], []
        for i, p in enumerate(sel):
            dest = rec if p[1] == "recto" else ver
            dest += [(f"{p[0]}#{i}", p[1], n, w) for _, _, n, w in por[p]]
        a, b = medidas(rec), medidas(ver)
        return {c: ((a[c] + b[c]) / 2, (a[c] - b[c]) / 2) for c in claves}

    base = efectos(pags)
    boot = [efectos([rs.choice(pags) for _ in pags]) for _ in range(2000)]
    for c in claves:
        e = sorted(b[c][0] for b in boot)
        lo = sorted(b[c][1] for b in boot)
        res.append({"grupo": f"escritura · {c}", "valor": base[c][0], "ic95_inferior": e[50], "ic95_superior": e[1949]})
        res.append({"grupo": f"lomo · {c}", "valor": base[c][1], "ic95_inferior": lo[50], "ic95_superior": lo[1949]})
        print(f"{c:28} escritura {base[c][0]:+.3f} [{e[50]:+.3f}, {e[1949]:+.3f}]  lomo {base[c][1]:+.3f} [{lo[50]:+.3f}, {lo[1949]:+.3f}]")
    campos = list(dict.fromkeys(k for r in res for k in r))
    with (RES / "prueba_tinta_palabras.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(res)
    print("FIN")
