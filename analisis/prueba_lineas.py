"""Prueba 27: ¿LA LÍNEA COMO UNIDAD?

En el Voynich, el principio y el final de cada línea tienen letras propias (efecto de línea, pruebas 5 y 17). Si cada
línea fuera una unidad independiente (una entrada de lista o de tabla, o un renglón generado aparte), no habría
dependencia entre el final de una línea y el principio de la siguiente. En un texto que fluye de una línea a otra, como
los manuscritos de la época, esa dependencia es la misma que dentro de la línea. Y un copista que copia de la línea de
arriba dejaría líneas vecinas más parecidas entre sí que dos líneas cualesquiera de la página.

Medidas, solo con parejas de líneas seguidas de la misma página y del mismo párrafo:

  * cruce, palabras: información mutua entre la última palabra de una línea y la primera de la siguiente, menos la que
    queda al barajar las primeras palabras entre las líneas de la misma página (todas son principios de línea, así que
    el efecto de línea queda descontado);
  * cruce, letras: lo mismo con la última letra y la primera letra (comparable con las letras de contacto);
  * control: las letras de contacto de la primera y de la última pareja de palabras de cada línea, con el mismo
    barajado; si siguen altas y el cruce es cero, lo que corta la dependencia es el salto de línea;
  * parecido de líneas vecinas: Jaccard de los vocabularios de dos líneas seguidas dividido por el de dos líneas de la
    misma página separadas por al menos una línea;
  * herencia: % de palabras de una línea que están, igual o con una letra de diferencia, en la línea anterior, dividido
    por lo mismo con una línea no vecina de la misma página.

Textos: Voynich A y B (líneas y páginas reales), las lenguas de la prueba 17 (líneas cortadas como Voynich B y páginas
de 25 líneas; en ellas las líneas son cortes arbitrarios de un texto continuo), la autocopia G4 y G4 con encaje
(prueba 18), y el generador de seis gestos (prueba 24, con la maqueta de Voynich B). 10.000 palabras.

Uso:  python3 -I analisis/prueba_lineas.py <carpeta_proyecto>
"""
import collections
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_copiadora_linea as pcl  # noqa: E402
import prueba_generador_bouchard as pgb  # noqa: E402

pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261227
N = 10000
VECES = 20


def seguidas(items):
    """Índices i tales que las líneas i e i+1 son de la misma página y del mismo párrafo."""
    return [i for i in range(len(items) - 1)
            if items[i][0][0] == items[i + 1][0][0] and not items[i][0][2] and not items[i + 1][0][1]
            and items[i][1] and items[i + 1][1]]


def cruce(items, rs, rasgo):
    idx = seguidas(items)
    pares = [(rasgo(items[i][1][-1], True), rasgo(items[i + 1][1][0], False)) for i in idx]
    real = pe.info_mutua(pares)
    paginas = [items[i][0][0] for i in idx]
    base = []
    for _ in range(VECES):
        cajas = collections.defaultdict(list)
        for pg, (_, b) in zip(paginas, pares):
            cajas[pg].append(b)
        for c in cajas.values():
            rs.shuffle(c)
        base.append(pe.info_mutua([(a, cajas[pg].pop()) for pg, (a, _) in zip(paginas, pares)]))
    return real - sum(base) / VECES


def extremo(items, rs, cual):
    """Control: letras de contacto en la primera pareja (cual=0: palabras 1.ª y 2.ª) o en la última (cual=-1:
    penúltima y última) de cada línea, con el mismo barajado por página que el cruce. Si el cruce es cero pero estas
    no, lo que corta la dependencia es el salto de línea y no lo especial de las palabras de los extremos."""
    sel = [(pg[0], L) for pg, L in items if len(L) >= 3]
    if cual == 0:
        pares = [(L[0][-1], L[1][0]) for _, L in sel]
    else:
        pares = [(L[-2][-1], L[-1][0]) for _, L in sel]
    real = pe.info_mutua(pares)
    paginas = [pg for pg, _ in sel]
    base = []
    for _ in range(VECES):
        cajas = collections.defaultdict(list)
        for pg, (_, b) in zip(paginas, pares):
            cajas[pg].append(b)
        for c in cajas.values():
            rs.shuffle(c)
        base.append(pe.info_mutua([(a, cajas[pg].pop()) for pg, (a, _) in zip(paginas, pares)]))
    return real - sum(base) / VECES


def otra_linea(items, i, rs, por_pagina):
    """Una línea de la misma página a dos o más líneas de distancia de i y de i+1 (o None)."""
    cands = [j for j in por_pagina[items[i][0][0]] if abs(j - i) >= 2 and abs(j - (i + 1)) >= 2]
    return rs.choice(cands) if cands else None


def parecido(items, rs):
    por_pagina = collections.defaultdict(list)
    for j, (pg, _) in enumerate(items):
        por_pagina[pg[0]].append(j)
    jv, jo, hv, ho = [], [], [], []
    for i in seguidas(items):
        j = otra_linea(items, i, rs, por_pagina)
        if j is None:
            continue
        a, b, c = items[i][1], items[i + 1][1], items[j][1]

        def jac(x, y):
            x, y = set(x), set(y)
            return len(x & y) / len(x | y)

        def her(x, y):          # palabras de y que están (igual o a una letra) en x
            return sum(any(w == v or h3.dist1(w, v) for v in x) for w in y) / len(y)
        jv.append(jac(a, b))
        jo.append(jac(c, b))
        hv.append(her(a, b))
        ho.append(her(c, b))
    m = lambda v: sum(v) / len(v)          # noqa: E731
    return {"parejas_lineas": len(jv), "jaccard_vecinas": m(jv), "jaccard_otras": m(jo),
            "parecido_vecinas_razon": m(jv) / m(jo) if m(jo) else float("nan"),
            "herencia_vecinas_pct": 100 * m(hv), "herencia_otras_pct": 100 * m(ho),
            "herencia_razon": m(hv) / m(ho) if m(ho) else float("nan")}


def medir(items, rs):
    m = pcl.medir(items)
    out = {k: m[k] for k in ("h2", "repes_por_mil", "vecinos_razon", "efecto_linea", "efecto_final",
                             "orden_controlado_bits", "contacto_bits")}
    out["cruce_palabras_bits"] = cruce(items, rs, lambda w, fin: w)
    out["cruce_letras_bits"] = cruce(items, rs, lambda w, fin: w[-1] if fin else w[0])
    out["primera_pareja_letras_bits"] = extremo(items, rs, 0)
    out["ultima_pareja_letras_bits"] = extremo(items, rs, -1)
    out.update(parecido(items, rs))
    return out


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, nombre, items):
        m = medir(items, rs)
        filas.append({"tipo": tipo, "texto": nombre, **m})
        print(f"{nombre:36} ini={m['efecto_linea']:.2f} oc={m['orden_controlado_bits']:+.3f} ct={m['contacto_bits']:+.3f} "
              f"| cruce pal={m['cruce_palabras_bits']:+.3f} letras={m['cruce_letras_bits']:+.3f} "
              f"1ª={m['primera_pareja_letras_bits']:+.3f} últ={m['ultima_pareja_letras_bits']:+.3f} "
              f"| jac {m['jaccard_vecinas']:.3f}/{m['jaccard_otras']:.3f}={m['parecido_vecinas_razon']:.2f} "
              f"her {m['herencia_vecinas_pct']:.1f}/{m['herencia_otras_pct']:.1f}={m['herencia_razon']:.2f} "
              f"n={m['parejas_lineas']}", flush=True)

    itemsB = []
    for x in "AB":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        if x == "B":
            itemsB = its
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            anotar("Voynich", f"Voynich {x} #{k + 1}", list(zip(pgs, lin)))
    for nombre, f, d in pe.REALES:
        pal = h3.leer_texto(f, d)
        lin = h3.en_lineas(pal[:N + 50])
        for p, L, pgs in pe.ventanas(pe.con_paginas(lin), N, 1):
            anotar("Lengua real", nombre, list(zip(pgs, L)))
    for nombre, k in (("G4 (prueba 5)", 1), ("G4 + encaje K=4 (prueba 18)", 4)):
        for i in range(3):
            lin = pcl.copiadora(N + 300, random.Random(SEED + 100 * k + i), k)
            sel = pe.ventanas(pe.con_paginas(lin), N, 1)[0]
            anotar("Sin significado", f"{nombre} #{i + 1}", list(zip(sel[2], sel[1])))
    maqueta = [(pg, len(L)) for pg, L in itemsB]
    reserva = [w for w, _ in collections.Counter(w for _, L in itemsB for w in L).most_common(200)]
    for i in range(3):
        gen = pgb.generar(maqueta, reserva, random.Random(SEED + 500 + i))
        sel = pe.ventanas(gen, N, 1)[0]
        anotar("Sin significado", f"Seis gestos (prueba 24) #{i + 1}", list(zip(sel[2], sel[1])))

    with (RES / "prueba_lineas.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
