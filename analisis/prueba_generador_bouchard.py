"""Prueba 24: un generador sin significado al estilo del de Alex Bouchard, medido con nuestras pruebas.

Alex Bouchard publicó un generador de texto falso del Voynich basado en «seis gestos» de copista. Su repositorio no
declara licencia, así que NO se usa ni se copia su código: aquí se reimplementa a partir de la descripción de su
informe (fab_RAPPORT.md), con nuestras propias decisiones donde la descripción no basta (la equivalencia con su
generador queda NO VERIFICADA). El copista:

  1. parte de una reserva de 200 palabras (aquí, las 200 más frecuentes de Voynich B);
  2. para cada palabra copia una ya escrita en la página (si la página tiene al menos 5) o una de la reserva;
     a veces sigue copiando la palabra que venía después en el original (17 %), a veces escribe una variante de su
     vecina de la izquierda (4,5 %) o de la palabra de encima (1 %);
  3. deja la copia tal cual la mitad de las veces; si no, le hace 1 retoque (o 2, en un tercio de los casos) de una
     lista de 40 cambios pequeños de EVA (e↔ee, ch↔sh, k↔t, ol↔or, aiin↔ain...); en la variante «v3», en vez de
     retocar, el 30 % de las veces conserva el principio de la palabra hasta un punto al azar y lo completa con una
     cadena de letras de orden 2 aprendida de la reserva;
  4. concordancia: tras una palabra acabada en y, una o inicial pasa a qo; tras r, l, n o s, qo vuelve a o
     (con probabilidad 0,67);
  5. corta una palabra antes de un final (aiin, ain, ar, or, al, ol, dy, edy) el 7,5 % de las veces;
  6. pone un signo al principio de la línea (88 % de las líneas; letra sacada de las iniciales de línea de Voynich B)
     y una m o g al final (22 %).
Se conserva la maqueta de la sección: las mismas páginas, líneas y número de palabras por línea que Voynich B.

Variantes: los seis gestos con los valores del informe; la «v3» con la cadena de letras; y dos exploraciones
declaradas (no ajuste): la variante de la vecina baja del 4,5 % al 0,8 % (para acercar las repeticiones seguidas a
las del Voynich) y, además, sin «seguir copiando» (para ver de dónde sale el orden).

Se mide con las pruebas 17 y 18 en ventanas de 10.000 palabras: forma, agrupación de palabras parecidas, efecto de
principio y de final de línea, orden de la prueba 3, orden controlado (con las páginas reales de la maqueta),
orden sin parecidas, letras de contacto y % de parejas de palabras vecinas repetidas en la misma página. Referencias en la misma ejecución: Voynich B y G4 (prueba 5).

Uso:  python3 -I analisis/prueba_generador_bouchard.py <carpeta_proyecto>
"""
import collections
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_copiadora_linea as pcl  # noqa: E402  (carga también prueba_escribas y h3)

pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261224
REPLICAS = 3
N = 10000

PARES = [("e", "ee"), ("ch", "sh"), ("k", "t"), ("p", "f"), ("ol", "or"), ("al", "ar"), ("aiin", "ain"),
         ("ain", "an"), ("dy", "y"), ("chy", "chey"), ("ey", "eey"), ("ok", "ot"), ("qok", "qot"), ("ckh", "cth"),
         ("l", "r"), ("o", "a"), ("edy", "eedy"), ("d", "s"), ("chd", "ched"), ("od", "ol")]
CAMBIOS = PARES + [(b, a) for a, b in PARES]          # 40 retoques
FINALES = ("aiin", "edy", "ain", "ar", "or", "al", "ol", "dy")


def cadena(reserva):
    t = collections.defaultdict(collections.Counter)
    for w in reserva:
        s = "^^" + w + "$"
        for i in range(2, len(s)):
            t[s[i - 2:i]][s[i]] += 1
    return t


def completar(w, t, rs):
    """Conserva el principio de w hasta un punto al azar y lo completa con la cadena de orden 2."""
    corte = rs.randint(1, max(1, len(w) - 1))
    s = "^^" + w[:corte]
    while len(s) < 16:
        c = t.get(s[-2:])
        if not c:
            break
        x = rs.choices(list(c), weights=list(c.values()))[0]
        if x == "$":
            break
        s += x
    return s[2:] or w


def retocar(w, rs):
    for _ in range(2 if rs.random() < 1 / 3 else 1):
        posibles = [(a, b) for a, b in CAMBIOS if a in w]
        if not posibles:
            break
        a, b = rs.choice(posibles)
        i = rs.choice([k for k in range(len(w)) if w.startswith(a, k)])
        w = w[:i] + b + w[i + len(a):]
    return w


def generar(maqueta, reserva, rs, v3=False, p_tal_cual=0.5, p_suite=0.17, p_izq=0.045, p_arriba=0.01,
            p_acuerdo=0.67, p_corte=0.075, p_inicio=0.88, p_final=0.22):
    """maqueta: [(página, n.º de palabras)] en orden. Devuelve [(página, línea)]."""
    t = cadena(reserva)
    iniciales = collections.Counter(L[0][0] for L in pcl.lin_B)
    out, pagina_actual, en_pagina, anterior = [], None, [], []
    for pg, largo in maqueta:
        if pg[0] != pagina_actual:
            pagina_actual, en_pagina = pg[0], []
        linea, fuente = [], None
        while len(linea) < largo:
            pos = len(linea)
            r = rs.random()
            if fuente is not None and fuente[1] + 1 < len(fuente[0]) and r < p_suite:
                fuente = (fuente[0], fuente[1] + 1)                    # sigue copiando la siguiente
                w = fuente[0][fuente[1]]
            elif linea and r < p_suite + p_izq:
                w, fuente = linea[-1], None                            # variante de la vecina
            elif anterior and pos < len(anterior) and r < p_suite + p_izq + p_arriba:
                w, fuente = anterior[pos], None                        # variante de la de encima
            elif len(en_pagina) >= 5:
                k = rs.randrange(len(en_pagina))
                w, fuente = en_pagina[k], (en_pagina, k)
            else:
                k = rs.randrange(len(reserva))
                w, fuente = reserva[k], (reserva, k)
            if rs.random() >= p_tal_cual:
                w = completar(w, t, rs) if v3 and rs.random() < 0.3 else retocar(w, rs)
            if linea and rs.random() < p_acuerdo:                      # concordancia con la anterior
                if linea[-1].endswith("y") and w.startswith("o"):
                    w = "q" + w
                elif linea[-1][-1] in "rlns" and w.startswith("qo"):
                    w = w[1:]
            partes = [w]
            if rs.random() < p_corte:
                for f in FINALES:
                    if w.endswith(f) and len(w) - len(f) >= 2:
                        partes = [w[:-len(f)], f]
                        break
            for x in partes:
                if len(linea) < largo:
                    linea.append(x)
        if rs.random() < p_inicio:
            c = rs.choices(list(iniciales), weights=list(iniciales.values()))[0]
            if not linea[0].startswith(c):
                linea[0] = c + linea[0]
        if rs.random() < p_final:
            m = "g" if rs.random() < 0.2 else "m"
            linea[-1] = (linea[-1][:-1] if linea[-1][-1] in "nylr" else linea[-1]) + m
        en_pagina.extend(linea)
        anterior = linea
        out.append((pg, linea))
    return out


def pares_repetidos(items):
    """% de parejas de palabras vecinas (distintas) que ya habían salido en la misma página: la huella que deja
    copiar tramos de dos o tres palabras seguidas."""
    vistos, rep, tot = collections.defaultdict(set), 0, 0
    for pg, L in items:
        for a, b in zip(L, L[1:]):
            if a != b:
                tot += 1
                rep += (a, b) in vistos[pg[0]]
                vistos[pg[0]].add((a, b))
    return 100 * rep / tot


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    filas, muestras = [], {}
    itemsB = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == "B"]
    maqueta = [(pg, len(L)) for pg, L in itemsB]
    reserva = [w for w, _ in collections.Counter(w for _, L in itemsB for w in L).most_common(200)]

    def anotar(tipo, nombre, items):
        for k, (p, lin, pgs) in enumerate(pe.ventanas(items, N)):
            m = pcl.medir(list(zip(pgs, lin)))
            m["pares_repetidos_pagina_pct"] = pares_repetidos(list(zip(pgs, lin)))
            filas.append({"tipo": tipo, "texto": nombre, "ventana": k + 1, **m})
            print(f"{nombre:28} v{k + 1} voc={m['vocab']:5} L={m['long_media']:.2f} rep={m['repes_por_mil']:5.1f} "
                  f"h2={m['h2']:.2f} vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.3f} fin={m['efecto_final']:.3f} "
                  f"o3={m['orden_en_linea_bits']:+.3f} oc={m['orden_controlado_bits']:+.3f} "
                  f"osp={m['orden_controlado_sin_parecidas_bits']:+.3f} ct={m['contacto_bits']:+.3f} "
                  f"pr={m['pares_repetidos_pagina_pct']:.2f}", flush=True)

    anotar("Voynich", "Voynich B", itemsB)
    for i in range(REPLICAS):
        lin = pcl.copiadora(2 * N + 600, random.Random(SEED + 10 + i))
        anotar("Autocopia", f"G4 #{i + 1}", pe.con_paginas(lin))
    VARIANTES = [("Bouchard (seis gestos)", {}), ("Bouchard v3 (cadena)", {"v3": True}),
                 ("Seis gestos, vecina 0,8 %", {"p_izq": 0.008}),
                 ("Seis gestos, vecina 0,8 %, sin seguir copiando", {"p_izq": 0.008, "p_suite": 0.0})]
    for j, (nombre, kw) in enumerate(VARIANTES):
        for i in range(REPLICAS):
            gen = generar(maqueta, reserva, random.Random(SEED + 100 * (1 + j) + i), **kw)
            anotar("Generador tipo Bouchard", f"{nombre} #{i + 1}", gen)
            if i == 0:
                muestras[nombre] = [" ".join(L) for _, L in gen[40:44]]

    with (RES / "prueba_generador_bouchard.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    (RES / "prueba_generador_bouchard_muestras.json").write_text(json.dumps(
        {"semilla": SEED, "N": N, "variantes": VARIANTES, "muestras": muestras, "muestras_voynich_B": [" ".join(L) for _, L in itemsB[40:44]]},
        ensure_ascii=False, indent=1), encoding="utf-8")
