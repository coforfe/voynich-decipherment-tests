"""Imágenes del manuscrito para los README y el informe: una por grupo de pruebas, con lo que se mide marcado sobre la página.

Usa solo fotos ya guardadas en datos/raw/beinecke (Beinecke MS 408, Yale University Library; ver datos/PROCEDENCIA.md) y no descarga nada.
Las marcas se han puesto a mano sobre la foto, con la transliteración ZL3b delante. No llevan texto: sirven para los dos idiomas.

Uso: python3 -I analisis/imagenes_readme.py .      → docs/img/pruebas/*.jpg
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(sys.argv[1]).resolve()
FOTOS, OUT = ROOT / "datos/raw/beinecke", ROOT / "docs/img/pruebas"
AZUL, ANCHO = (37, 125, 224), 1200


def foto(carpeta, folio, caja=None, marcas=(), origen=(0, 0)):
    """Recorta la foto y rodea con un recuadro azul lo que se mide. Las marcas van en píxeles desde «origen»."""
    im = Image.open(FOTOS / carpeta / f"{folio}.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in marcas:
        d.rounded_rectangle([x0 + origen[0], y0 + origen[1], x1 + origen[0], y1 + origen[1]], radius=10, outline=AZUL, width=6)
    return im.crop(caja) if caja else im


def juntas(ims, alto=1100, hueco=0):
    ims = [i.resize((round(i.width * alto / i.height), alto), Image.LANCZOS) for i in ims]
    W = Image.new("RGB", (sum(i.width for i in ims) + hueco * (len(ims) - 1), alto), "white")
    x = 0
    for i in ims:
        W.paste(i, (x, 0))
        x += i.width + hueco
    return W


def guardar(nombre, im):
    ancho = 1600 if nombre.startswith("../") else ANCHO
    im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    im.save(OUT / f"{nombre}.jpg", quality=82, optimize=True, progressive=True)
    print(nombre, im.size, f"{(OUT / f'{nombre}.jpg').stat().st_size // 1024} KB")


OUT.mkdir(parents=True, exist_ok=True)

# Portada de la introducción: cinco páginas enteras, una por sección (f2r, f71r, f78r, f88r, f103r)
guardar("../intro_secciones", juntas([foto("herbario_2000", "f2r", (60, 60, 1840, 2700)), foto("secciones_2000", "f71r", (30, 60, 1850, 2600)),
        *[foto("secciones_2000", f, (60, 60, 1840, 2640)) for f in ("f78r", "f88r", "f103r")]], hueco=14))

# 1 a 22: ¿hay una lengua debajo? f75r, línea 38: qokeedy qokeedy qokedy qokedy qokeedy
guardar("001_022_palabras_repetidas_f75r", foto("secciones_2000", "f75r", (240, 1575, 1860, 2300),
        [(82, 425, 258, 480), (268, 428, 430, 486), (442, 438, 594, 494), (610, 438, 756, 494), (764, 434, 916, 490)], (200, 1450)))

# 23 a 46: dibujos, etiquetas y otras explicaciones. f71r, una rueda del zodíaco
guardar("023_046_zodiaco_f71r", foto("secciones_2000", "f71r", (60, 560, 1860, 1800)))

# 47 a 71: las iniciales de línea. f44v
guardar("047_071_iniciales_f44v", foto("herbario_2000", "f44v", (540, 240, 1800, 970),
        [(122, y - 26, 176, y + 22) for y in (166, 222, 272, 330, 380, 426, 468, 536, 590, 636, 682, 736, 780)], (500, 150)))

# 72 a 84: plantas parecidas, ¿textos parecidos? f23r y f57r, de cuadernillos distintos
guardar("072_084_plantas_f23r_f57r", juntas([foto("herbario_2000", "f23r", (90, 60, 1880, 2700)), foto("herbario_2000", "f57r", (90, 60, 1800, 2582))], hueco=16))

# 85 a 91: las dos hojas de un mismo pliego. f40v y f33r, la cara exterior del pliego f33-f40
guardar("085_091_pliego_f40v_f33r", juntas([foto("herbario_2000", "f40v", (110, 60, 1900, 2560)), foto("herbario_2000", "f33r", (90, 60, 1880, 2640))]))

# 92 a 101: las etiquetas de la farmacia. f88r
guardar("092_101_etiquetas_f88r", foto("secciones_2000", "f88r", (60, 110, 1860, 930),
        [(436, 240, 616, 304), (680, 284, 784, 338), (824, 296, 948, 356), (994, 306, 1118, 362), (1260, 290, 1370, 360), (1510, 276, 1640, 344)]))

# 102 a 113: la palabra que cierra el párrafo. f103r
guardar("102_113_finales_f103r", foto("secciones_2000", "f103r", (170, 560, 1780, 1380),
        [(1165, 438, 1278, 486), (798, 556, 918, 604), (1190, 618, 1304, 666), (1102, 748, 1192, 798), (796, 896, 878, 944), (1082, 1006, 1204, 1054), (976, 1142, 1084, 1190)], (0, 150)))

# 114 a 123: las «p» y «f» de la primera línea de cada párrafo. f22r, líneas 1 y 4
guardar("114_123_pyf_f22r", foto("herbario_2000", "f22r", (230, 262, 1560, 690),
        [(250, 286, 338, 378), (466, 292, 606, 378), (700, 300, 816, 386), (1186, 318, 1314, 394), (1336, 334, 1452, 408),
         (250, 484, 414, 566), (412, 490, 516, 566), (652, 510, 748, 576), (946, 508, 1072, 584)]))

# 124 a 128: la primera y la última palabra de cada línea, donde se busca la recarga de la pluma (prueba 127). f10r, líneas 1 a 5
guardar("124_128_bordes_f10r", foto("herbario_full", "f10r", (340, 365, 2060, 885),
        [(38, 58, 304, 206), (1396, 28, 1650, 180), (84, 208, 240, 268), (1514, 176, 1652, 250), (78, 274, 266, 350), (1574, 266, 1646, 324),
         (98, 368, 198, 428), (1562, 342, 1674, 398), (94, 430, 284, 498), (706, 416, 842, 498)], (330, 360)))

# 129 a 138: el «sh» de más en la primera línea de cada párrafo (pruebas 129 y 134). f39r, líneas 1, 6 y 10; solo palabras sin k, t, p ni f, desde la segunda
guardar("129_138_sh_f39r", foto("herbario_2000", "f39r", (170, 215, 1620, 1050),
        [(712, 164, 796, 222), (1304, 160, 1396, 222), (346, 424, 496, 484), (678, 422, 784, 482), (1396, 402, 1512, 460), (308, 620, 434, 676), (894, 614, 1004, 670)], (0, 100)))

# 139 a 143: las palabras de una línea, una tras otra: lo que se mide es si las de antes ayudan a acertar la siguiente (pruebas 139 a 143). f103r, línea 14 (sección de las estrellas)
guardar("139_143_orden_f103r", foto("secciones_2000", "f103r", (200, 80, 1790, 960),
        [(244, 606, 340, 668), (362, 606, 476, 668), (504, 606, 600, 668), (614, 606, 750, 672), (778, 600, 856, 668), (868, 604, 950, 666), (980, 604, 1060, 662), (1070, 600, 1176, 660),
         (1198, 598, 1282, 660), (1304, 596, 1420, 656), (1434, 594, 1554, 656), (1560, 590, 1646, 656)], (60, 60)))
