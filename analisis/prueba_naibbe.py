"""Prueba 28: el CIFRADO NAIBBE (Greshko, 2025) medido con nuestras pruebas.

Greshko, Michael A. (2025). The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich
Manuscript-like ciphertext. Cryptologia. https://doi.org/10.1080/01611194.2025.2566408

Es un cifrado verboso con homófonos, hecho a mano con dados y naipes: el texto (sin espacios, con j→i, k→c, w→uu) se
corta al azar en letras sueltas (probabilidad 17/36) y parejas de letras; cada trozo es una «palabra» del cifrado. Para
cada letra se roba un naipe de una baraja de 52 que dice cuál de seis tablas usar (alfa 20 cartas; beta1-3, 8 cada una;
gamma1-2, 4 cada una; se baraja de nuevo al acabarse). Una letra suelta se escribe con su forma «unigrama» de la tabla;
una pareja, con el «prefijo» de la primera letra y el «sufijo» de la segunda (si la pareja coincidiera con una forma de
letra suelta, se roban otras cartas). La versión «reespaciada» quita un 3 % de los espacios al azar.

Aquí se reimplementa ese procedimiento siguiendo el código publicado por el autor (naibbe.py, licencia MIT modificada)
y se usan sus tablas sin cambios (datos/raw/naibbe/repo/references/naibbe_tables.csv). Como comprobación, se miden
también tres de sus 20 textos cifrados de referencia y su cifrado de Plinio, tal cual los publica.

Se cifran César (latín), Plinio (latín, libro 16 de la Historia natural, el texto de entrada del autor), Dante y
Boccaccio (italiano antiguo), tres réplicas cada uno. Las líneas se cortan como Voynich B y las páginas son de 25 líneas
(el cifrado no tiene ningún mecanismo de línea). Medidas de las pruebas 3, 17, 24 y 27, en 10.000 palabras.

Uso:  python3 -I analisis/prueba_naibbe.py <carpeta_proyecto>
"""
import csv
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_copiadora_linea as pcl  # noqa: E402
import prueba_generador_bouchard as pgb  # noqa: E402
import prueba_lineas as pl  # noqa: E402

pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
NB = ROOT / "datos" / "raw" / "naibbe" / "repo"
SEED = 20261228
N = 10000
REPLICAS = 3
PESOS = {"alpha": 20, "beta1": 8, "beta2": 8, "beta3": 8, "gamma1": 4, "gamma2": 4}   # baraja de 52
P_UNIGRAMA = 17 / 36
QUITAR_ESPACIOS = 0.03

TABLAS = {}
for fila in csv.DictReader((NB / "references" / "naibbe_tables.csv").open(encoding="utf-8-sig")):
    estado, tabla, letra = fila["code"].split("_")
    TABLAS[(estado, tabla, letra)] = fila["glyphs"]
UNIGRAMAS = {g for (e, _, _), g in TABLAS.items() if e == "unigram"}


def limpiar(texto):
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace("æ", "ae").replace("œ", "oe").replace("ß", "ss")
    t = "".join(c for c in t if "a" <= c <= "z")
    return t.replace("w", "uu").replace("j", "i").replace("k", "c")


class Baraja:
    def __init__(self, rs):
        self.rs, self.cartas = rs, []

    def robar(self):
        if not self.cartas:
            self.cartas = [t for t, k in PESOS.items() for _ in range(k)]
            self.rs.shuffle(self.cartas)
        return self.cartas.pop()


def cifrar(letras, rs):
    baraja, out, i = Baraja(rs), [], 0
    while i < len(letras):
        if i == len(letras) - 1 or rs.random() < P_UNIGRAMA:
            out.append(TABLAS[("unigram", baraja.robar(), letras[i])])
            i += 1
        else:
            while True:
                w = TABLAS[("prefix", baraja.robar(), letras[i])] + TABLAS[("suffix", baraja.robar(), letras[i + 1])]
                if w not in UNIGRAMAS:
                    break
            out.append(w)
            i += 2
    return out


def reespaciar(pal, rs):
    out = [pal[0]]
    for w in pal[1:]:
        if rs.random() < QUITAR_ESPACIOS:
            out[-1] += w
        else:
            out.append(w)
    return out


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, nombre, pal):
        lin = h3.en_lineas(pal[:N + 400])
        sel = pe.ventanas(pe.con_paginas(lin), N, 1)[0]
        items = list(zip(sel[2], sel[1]))
        m = pcl.medir(items)
        m["pares_repetidos_pagina_pct"] = pgb.pares_repetidos(items)
        m["cruce_letras_bits"] = pl.cruce(items, rs_m, lambda w, fin: w[-1] if fin else w[0])
        filas.append({"tipo": tipo, "texto": nombre, **m})
        print(f"{nombre:36} voc={m['vocab']:5} L={m['long_media']:.2f} rep={m['repes_por_mil']:5.1f} h2={m['h2']:.2f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} "
              f"o3={m['orden_en_linea_bits']:+.3f} oc={m['orden_controlado_bits']:+.3f} "
              f"osp={m['orden_controlado_sin_parecidas_bits']:+.3f} ct={m['contacto_bits']:+.3f} "
              f"pr={m['pares_repetidos_pagina_pct']:.2f} cruce={m['cruce_letras_bits']:+.3f}", flush=True)

    for x in "BA":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            items = list(zip(pgs, lin))
            m = pcl.medir(items)
            m["pares_repetidos_pagina_pct"] = pgb.pares_repetidos(items)
            m["cruce_letras_bits"] = pl.cruce(items, rs_m, lambda w, fin: w[-1] if fin else w[0])
            filas.append({"tipo": "Voynich", "texto": f"Voynich {x} #{k + 1}", **m})

    # textos cifrados publicados por el autor (comprobación de la reimplementación)
    ref = list(csv.reader((NB / "figure_utils" / "entropy" / "data" / "naibbe_reference_ciphertexts.csv")
                          .open(encoding="utf-8-sig")))
    for j in range(3):
        col = ref[0].index(f"52_0{j + 1}")
        anotar("Naibbe del autor", f"Referencia del autor 52_0{j + 1}", [r[col] for r in ref[1:] if r[col]])
    plinio_cif = (NB / "encrypted" / "nathist_output_ciphertext.txt").read_text(encoding="utf-8").split()
    anotar("Naibbe del autor", "Plinio cifrado por el autor", plinio_cif)

    plinio = re.findall(r"[a-z]+", unicodedata.normalize("NFD", (NB / "input" / "examples" / "nathist_book16.txt")
                                                         .read_text(encoding="utf-8").lower()))
    reales = {n: (f, d) for n, f, d in pe.REALES}
    LLANOS = {"Latín (César)": h3.leer_texto(*reales["Latín (César)"]),
              "Latín (Plinio, libro 16)": plinio,
              "Italiano antiguo (Dante)": h3.leer_texto(*reales["Italiano antiguo (Dante)"]),
              "Italiano antiguo (Boccaccio)": h3.leer_texto(*reales["Italiano antiguo (Boccaccio)"])}
    for v, (nombre, pal) in enumerate(LLANOS.items()):
        letras = limpiar("".join(pal[:12000]))
        for i in range(REPLICAS):
            rs = random.Random(SEED + 100 * v + i)
            cif = cifrar(letras, rs)
            anotar("Naibbe reimplementado", f"Naibbe · {nombre} #{i + 1}", cif)
            anotar("Naibbe reimplementado", f"Naibbe reespaciado · {nombre} #{i + 1}", reespaciar(cif, rs))

    with (RES / "prueba_naibbe.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
