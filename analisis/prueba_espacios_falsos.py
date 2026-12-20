"""Prueba 25: ¿ESPACIOS FALSOS? Las disfraces de la prueba 7 medidos con las medidas de la prueba 17.

La prueba 17 mostró que la poca dependencia entre palabras vecinas del Voynich está sobre todo en la última letra de una
palabra y la primera de la siguiente («letras de contacto»), más que en ninguna lengua. Eso es lo que cabría esperar si
los espacios del Voynich no separan palabras, sino que cortan por dentro unidades más largas: la dependencia entre letras
de la misma palabra quedaría repartida a ambos lados del espacio. Aquí se toman textos reales y se les cambian los
espacios de sitio de tres maneras:

  E1  espacios al azar: se quitan todos y se vuelven a poner con la distribución de longitudes de Voynich B
      (la transformación T3 de la prueba 7);
  E2  la mitad: cada espacio real se quita con probabilidad 0,5 y se añaden cortes al azar dentro de las palabras hasta
      tener el mismo número de «palabras» que el original;
  E3  sílabas: el texto se corta en sílabas aproximadas (núcleo vocálico con sus consonantes de arranque) y se juntan
      de una a tres sílabas seguidas, sin mirar los espacios reales.

Se mide con las medidas de la prueba 17 (orden controlado, sin parejas parecidas, letras de contacto, efecto de línea)
y la forma (h2, repeticiones, palabras parecidas cerca) en 10.000 palabras con páginas artificiales de 25 líneas.
Ninguna transformación tiene un mecanismo de línea, así que el efecto de línea no debe aparecer: lo que se mira es la
relación entre orden y letras de contacto.

Uso:  python3 -I analisis/prueba_espacios_falsos.py <carpeta_proyecto>
"""
import csv
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_copiadora_linea as pcl  # noqa: E402

pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261225
N = 10000

TEXTOS = ["Latín (César)", "Español (Quijote)", "Italiano antiguo (Dante)", "Alemán medio (Nibelungos)",
          "Catalán (Muntaner)", "Hebreo (Albo)", "Árabe (Ibn Battuta)", "Turco anatolio (Dede Korkut)", "Persa (Saadi)"]
LONG_B = [len(w) for L in pcl.lin_B for w in L]
VOC = set("aeiouy")


def e1_azar(pal, rs):
    letras, out, i = "".join(pal), [], 0
    while i < len(letras):
        k = rs.choice(LONG_B)
        out.append(letras[i:i + k])
        i += k
    return out


def e2_mitad(pal, rs):
    """Quita la mitad de los espacios y corta al azar dentro de las palabras hasta igualar el número de palabras."""
    trozos = [pal[0]]
    for w in pal[1:]:
        if rs.random() < 0.5:
            trozos[-1] += w
        else:
            trozos.append(w)
    faltan = len(pal) - len(trozos)
    while faltan > 0:
        j = rs.randrange(len(trozos))
        w = trozos[j]
        if len(w) >= 2:
            c = rs.randrange(1, len(w))
            trozos[j:j + 1] = [w[:c], w[c:]]
            faltan -= 1
    return trozos


def silabas(letras):
    """Sílabas aproximadas: consonantes iniciales + vocales + (si no siguen vocales) una consonante de cierre."""
    return re.findall(r"[^aeiouy]*[aeiouy]+(?:[^aeiouy](?![aeiouy]))?|[^aeiouy]+$", letras)


def e3_silabas(pal, rs):
    s = silabas("".join(pal))
    out, i = [], 0
    while i < len(s):
        k = rs.choice((1, 2, 2, 3))
        out.append("".join(s[i:i + k]))
        i += k
    return out


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    filas = []

    def anotar(texto, variante, pal):
        lin = h3.en_lineas(pal[:N + 400])
        sel = pe.ventanas(pe.con_paginas(lin), N, 1)[0]
        m = pcl.medir(list(zip(sel[2], sel[1])))
        filas.append({"texto": texto, "variante": variante, **m})
        print(f"{texto:30} {variante:22} L={m['long_media']:.2f} rep={m['repes_por_mil']:5.1f} h2={m['h2']:.2f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.3f} o3={m['orden_en_linea_bits']:+.3f} "
              f"oc={m['orden_controlado_bits']:+.3f} osp={m['orden_controlado_sin_parecidas_bits']:+.3f} "
              f"ct={m['contacto_bits']:+.3f}", flush=True)

    for x in "AB":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            m = pcl.medir(list(zip(pgs, lin)))
            filas.append({"texto": f"Voynich {x}", "variante": f"líneas reales #{k + 1}", **m})
    reales = {n: (f, d) for n, f, d in pe.REALES}
    for t in TEXTOS:
        pal = h3.leer_texto(*reales[t])[:3 * N]
        anotar(t, "Original", pal)
        anotar(t, "E1 Espacios al azar", e1_azar(pal, rs))
        anotar(t, "E2 Mitad de espacios", e2_mitad(pal, rs))
        anotar(t, "E3 Grupos de sílabas", e3_silabas(pal, rs))

    with (RES / "prueba_espacios_falsos.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
