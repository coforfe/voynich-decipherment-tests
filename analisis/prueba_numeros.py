"""Prueba 42: ¿PALABRAS QUE SON NÚMEROS? (idea «loca»)

Las palabras del Voynich tienen casillas ordenadas (ciertos signos solo al principio, otros solo al final), como las
cifras romanas (M, D, C, L, X, V, I, siempre en ese orden). Una tabla astronómica o de dosis escrita con números
aditivos tendría palabras con casillas, mucha repetición, palabras parecidas seguidas (XII, XIII) y una primera
columna especial (el número de día). Se generan tablas sintéticas y se miden como el Voynich:

  R1  efemérides en cifras romanas: cada línea es un día (1-365) seguido de grados (0-29) y minutos (0-59) de cinco
      astros que avanzan a su ritmo (Sol 0,986°/día, Luna 13,18°, Mercurio 1,38°, Venus 1,2°, Marte 0,52°), con el
      cero escrito como «n» (nulla);
  R2  la misma tabla con números alfabéticos de casillas (unidades, decenas y centenas, un signo por cifra, como el
      sistema griego o hebreo);
  R3  R1 con el día escrito al final y dos columnas en otro orden (para ver qué hace la columna «índice»).

Cada signo romano o alfabético se escribe con una letra; las medidas no dependen de qué letra sea. Páginas de 25
líneas; 10.000 palabras. Sin descargas: la tabla es sintética.

Uso:  python3 -I analisis/prueba_numeros.py <carpeta_proyecto>
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pe, h3 = ec.pcp, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261242
RITMOS = [0.9856, 13.176, 1.383, 1.2, 0.524]


def romano(n):
    if n == 0:
        return "n"
    out = ""
    for v, s in ((100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out += s
            n -= v
    return out


UNI, DEC, CEN = "abgdezhqt", "iklmnjopr", "stu"


def alfabetico(n):
    if n == 0:
        return "w"
    return (CEN[n // 100 - 1] if n >= 100 else "") + (DEC[n // 10 % 10 - 1] if n // 10 % 10 else "") + \
        (UNI[n % 10 - 1] if n % 10 else "")


def tabla(dias, rs, escribir, orden=None):
    pos = [rs.uniform(0, 360) for _ in RITMOS]
    lineas = []
    for d in range(dias):
        dia = d % 365 + 1
        fila = [escribir(dia)]
        for j, r in enumerate(RITMOS):
            x = (pos[j] + r * d) % 360
            fila += [escribir(int(x % 30)), escribir(int((x % 1) * 60))]
        if orden:
            fila = [fila[k] for k in orden]
        lineas.append(fila)
    return lineas


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = pcp.medir(items, rs_m)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:28} voc={m['vocab']:5} L={m['long_media']:.2f} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} "
              f"oc={m['orden_controlado_bits']:+.3f} ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} "
              f"| cruce l={m['cruce_letras_bits']:+.3f} p={m['cruce_palabras_bits']:+.3f}", flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", its)
    orden3 = [3, 4, 1, 2, 5, 6, 7, 8, 9, 10, 0]
    for i in range(3):
        r = random.Random(SEED + 10 * i)
        anotar("Números", "R1", f"R1 romanos #{i + 1}", ec.items_de(tabla(1000, r, romano)))
        anotar("Números", "R2", f"R2 alfabéticos #{i + 1}", ec.items_de(tabla(1000, r, alfabetico)))
        anotar("Números", "R3", f"R3 romanos, día al final #{i + 1}", ec.items_de(tabla(1000, r, romano, orden3)))

    with (RES / "prueba_numeros.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
