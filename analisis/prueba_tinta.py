"""Prueba 43: ¿LA LÍNEA ES UNA UNIDAD DE ESCRITURA? La tinta al principio y al final de cada línea (idea «loca»).

Si el escriba mojaba la pluma al empezar cada línea, la tinta sería más oscura al principio de la línea que al final de
la anterior: la línea sería también una unidad física del trabajo, lo que encajaría con que la dependencia entre
palabras se corte en el salto de línea (prueba 27). Si mojaba la pluma cada pocas palabras, sin mirar la línea, no
habría salto.

Con las 120 imágenes del herbario ya descargadas (500 px de ancho; prueba 23):
  1. tinta: píxeles al menos 40 niveles más oscuros que el fondo de la página y de color pardo (rojo > verde >= azul,
     con al menos 8 niveles entre rojo y verde: así quedan fuera las hojas verdes, las flores azules y casi toda la
     pintura ocre);
  2. filas de texto: filas con muchos trazos separados (al menos 18 cambios de fondo a tinta), lo que deja fuera la
     pintura de las plantas, que forma manchas;
  3. líneas: grupos de 2 a 12 filas de texto seguidas (el cuerpo de la letra), ampliados 3 filas arriba y abajo (con
     un 3-35 % de tinta, dentro de la página: se quitan el
     borde oscuro de la foto y el lomo); extensión horizontal: el tramo de tinta seguida más largo (huecos de menos de
     20 px), para no unir el texto con un dibujo que tenga al lado;
  4. oscuridad: fondo local menos gris, media de los píxeles de tinta en el primer 20 % de la línea, en el 60 % central
     y en el último 20 %; el fondo local es la mediana de los píxeles sin tinta de ese mismo tramo (la iluminación de
     la foto cambia de un lado a otro de la página, y con el fondo de toda la página domina sobre la tinta).
Control de la iluminación: en el recto el lomo queda a la izquierda y en el verso a la derecha; una sombra del lomo
oscurecería el principio de las líneas en los rectos y el final en los versos. Si el principio es más oscuro en los
dos, no es la sombra.

Límite: 500 px es poca resolución (unos 12 px por línea); la detección de líneas no es perfecta y se guarda una imagen
de comprobación. Esta prueba no puede relacionar la tinta con los signos.

Uso:  python3 -I analisis/prueba_tinta.py <carpeta_proyecto>
"""
import csv
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
IMG = ROOT / "datos" / "raw" / "beinecke" / "herbario_500"


def lineas_de(gris, rgb):
    fondo = float(np.median(gris))
    r, v, a = (rgb[:, :, k].astype(int) for k in range(3))
    color_tinta = (r - v >= 8) & (v >= a)        # tinta parda: rojo > verde >= azul (las hojas verdes, las flores
    #                                                azules y la pintura ocre de las hojas no lo cumplen)
    # fuera de la página (borde oscuro de la foto, lomo): columnas y filas cuya mediana es oscura
    dentro_x = np.median(gris, axis=0) > fondo - 40
    dentro_y = np.median(gris, axis=1) > fondo - 40
    tinta = (gris < fondo - 40) & color_tinta & dentro_x[None, :] & dentro_y[:, None]
    cambios = (tinta[:, 1:] & ~tinta[:, :-1]).sum(axis=1)
    frac = tinta.sum(axis=1) / max(1, dentro_x.sum())
    filas = (cambios >= 18) & (frac > 0.03) & (frac < 0.35)
    bandas, y = [], 0
    while y < len(filas):
        if filas[y]:
            y0 = y
            while y < len(filas) and (filas[y] or (y + 1 < len(filas) and filas[y + 1])):
                y += 1
            if 2 <= y - y0 <= 12:                       # cuerpo de la línea (altura de la «x»), más 3 filas a cada lado
                bandas.append((max(0, y0 - 3), min(len(filas), y + 3)))
        y += 1
    out = []
    for y0, y1 in bandas:
        cols = np.where(tinta[y0:y1].any(axis=0))[0]
        if len(cols) < 40:
            continue
        tramos, ini = [], cols[0]          # tramo continuo de tinta más largo (huecos de menos de 20 px)
        for a, b in zip(cols, cols[1:]):
            if b - a > 20:
                tramos.append((ini, a))
                ini = b
        tramos.append((ini, cols[-1]))
        x0, x1 = max(tramos, key=lambda t: t[1] - t[0])
        x0, x1 = int(x0), int(x1)
        if x1 - x0 < 120:
            continue
        g = gris[y0:y1, x0:x1].astype(float)
        msk = tinta[y0:y1, x0:x1]
        w = x1 - x0
        partes = []
        for a, b in ((0, 0.2), (0.2, 0.8), (0.8, 1.0)):
            sg, sm = g[:, int(a * w):int(b * w)], msk[:, int(a * w):int(b * w)]
            if sm.sum() > 20 and (~sm).sum() > 20:
                partes.append(float(np.median(sg[~sm]) - sg[sm].mean()))
            else:
                partes.append(float("nan"))
        out.append({"y0": y0, "y1": y1, "x0": x0, "x1": x1, "inicio": partes[0], "centro": partes[1], "final": partes[2]})
    return out, fondo


if __name__ == "__main__":
    filas = []
    for f in sorted(IMG.glob("f*.jpg")):
        im = Image.open(f).convert("L")
        gris = np.asarray(im)
        lin, fondo = lineas_de(gris, np.asarray(Image.open(f).convert("RGB")))
        lado = "recto" if f.stem.endswith("r") else "verso"
        for k, L in enumerate(lin):
            filas.append({"folio": f.stem, "lado": lado, "linea": k + 1, "fondo": fondo, **L})
        if f.stem in ("f10r", "f20v"):
            rgb = Image.open(f).convert("RGB")
            d = ImageDraw.Draw(rgb)
            for L in lin:
                d.rectangle([L["x0"], L["y0"], L["x1"], L["y1"]], outline=(255, 0, 0))
            rgb.save(RES / f"prueba_tinta_{f.stem}.png")
    ok = [r for r in filas if not any(np.isnan([r["inicio"], r["centro"], r["final"]]))]
    print(f"líneas detectadas: {len(filas)} en {len({r['folio'] for r in filas})} páginas; válidas {len(ok)}")
    resumen = []
    for lado in ("recto", "verso", "todas"):
        rr = [r for r in ok if lado == "todas" or r["lado"] == lado]
        dif = [r["inicio"] - r["final"] for r in rr]
        dc = [r["inicio"] - r["centro"] for r in rr]
        # salto entre el final de una línea y el principio de la siguiente (misma página, líneas seguidas)
        salto = [b["inicio"] - a["final"] for a, b in zip(rr, rr[1:]) if a["folio"] == b["folio"] and b["linea"] == a["linea"] + 1]
        fila = {"lado": lado, "lineas": len(rr), "inicio_menos_final_media": statistics.mean(dif),
                "inicio_menos_final_mediana": statistics.median(dif),
                "pct_inicio_mas_oscuro": 100 * sum(x > 0 for x in dif) / len(dif),
                "inicio_menos_centro_media": statistics.mean(dc),
                "salto_al_cambiar_de_linea_media": statistics.mean(salto) if salto else float("nan"),
                "oscuridad_media": statistics.mean(r["centro"] for r in rr)}
        resumen.append(fila)
        print(" ".join(f"{k}={v:.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in fila.items()))
    # separar escritura y foto: la sombra del lomo cambia de signo entre recto y verso; la escritura no.
    # escritura = media de (inicio - final) en rectos y en versos; lomo = media de rectos menos versos, entre dos.
    # Intervalo del 95 % por remuestreo de páginas (2000 veces).
    import random
    rs = random.Random(20261243)
    por_folio = {}
    for r in ok:
        por_folio.setdefault((r["folio"], r["lado"]), []).append(r["inicio"] - r["final"])
    claves = list(por_folio)

    def efectos(cl):
        rec = [x for c in cl if c[1] == "recto" for x in por_folio[c]]
        ver = [x for c in cl if c[1] == "verso" for x in por_folio[c]]
        return (statistics.mean(rec) + statistics.mean(ver)) / 2, (statistics.mean(rec) - statistics.mean(ver)) / 2

    esc, lomo = efectos(claves)
    boot = sorted(efectos([rs.choice(claves) for _ in claves]) for _ in range(2000))
    be, bl = sorted(b[0] for b in boot), sorted(b[1] for b in boot)
    fila = {"lado": "escritura (recto y verso)", "lineas": len(ok), "inicio_menos_final_media": esc,
            "inicio_menos_final_mediana": float("nan"), "pct_inicio_mas_oscuro": float("nan"),
            "inicio_menos_centro_media": float("nan"), "salto_al_cambiar_de_linea_media": float("nan"),
            "oscuridad_media": float("nan"), "ic95_inferior": be[50], "ic95_superior": be[1949]}
    fila_l = dict(fila, lado="lomo (recto menos verso)", inicio_menos_final_media=lomo, ic95_inferior=bl[50],
                  ic95_superior=bl[1949])
    for r in resumen:
        r["ic95_inferior"] = r["ic95_superior"] = float("nan")
    resumen += [fila, fila_l]
    print(f"escritura {esc:+.2f} [{be[50]:+.2f}, {be[1949]:+.2f}]   lomo {lomo:+.2f} [{bl[50]:+.2f}, {bl[1949]:+.2f}]")
    with (RES / "prueba_tinta_lineas.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    with (RES / "prueba_tinta.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(resumen[0]))
        wr.writeheader()
        wr.writerows(resumen)
    print("FIN")
