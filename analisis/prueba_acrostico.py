"""Prueba 39: ¿UN ACRÓSTICO? El mensaje solo en las primeras letras (de las líneas o de las palabras).

Si el texto verdadero estuviera solo en el primer signo de cada línea (acróstico) o de cada palabra, y el resto fuera
relleno, la sucesión de esos signos tendría la dependencia de una lengua: el signo inicial de una línea diría algo
sobre el de la siguiente. Se mide la información mutua, por encima de un barajado, entre:

  iniciales de línea   el primer signo de una línea y el de la línea siguiente (misma página y párrafo; barajado de
                       las líneas siguientes dentro de la página);
  finales de línea     el último signo de una línea y el de la siguiente (un «telestiquio»);
  (también con un barajado que solo mezcla líneas con el mismo papel en el párrafo: 2.ª, última u otra), y el % de
  líneas seguidas que empiezan con la misma palabra, frente a dos líneas cualesquiera de la misma página; y la misma
  información entre líneas a dos y a tres de distancia (si es una deriva lenta dentro de la página, decae poco; si es
  un enlace de cada línea con la anterior, cae a cero);
  iniciales de palabra el primer signo de una palabra y el de la siguiente en la línea (barajado que conserva página,
                       posición y papel de la línea, como el orden controlado).

Textos: Voynich A y B; las lenguas de la prueba 17 cortadas en líneas; la autocopia G4 (sin mensaje); y dos controles
positivos: G4 con un acróstico de César en el primer signo de cada línea, y G4 con César en el primer signo de cada
palabra (cada letra latina cambiada por un signo del Voynich con una sustitución fija). 10.000 palabras.

Uso:  python3 -I analisis/prueba_acrostico.py <carpeta_proyecto>
"""
import collections
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pn, pcl, pe, h3 = ec.pcp, ec.pn, ec.pcl, ec.pe, ec.h3
pl = pcp.pl
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261239
VECES = 20


def papel(items, j):
    """Lugar de la línea j en su párrafo: 2.ª, última u otra (las parejas nunca empiezan un párrafo)."""
    return (items[j - 1][0][2] if j else True, items[j][0][2])


def a_distancia(items, k):
    """Índices i tales que las líneas i..i+k son de la misma página y del mismo párrafo."""
    seg = set(pl.seguidas(items))
    return [i for i in range(len(items) - k) if all(j in seg for j in range(i, i + k))]


def entre_lineas(items, rs, rasgo, con_papel=False, k=1):
    idx = a_distancia(items, k)
    pares = [(rasgo(items[i][1], True), rasgo(items[i + k][1], False)) for i in idx]
    real = pe.info_mutua(pares)
    paginas = [(items[i][0][0], papel(items, i + k) if con_papel else None) for i in idx]
    base = 0.0
    for _ in range(VECES):
        cajas = collections.defaultdict(list)
        for pg, (_, b) in zip(paginas, pares):
            cajas[pg].append(b)
        for c in cajas.values():
            rs.shuffle(c)
        base += pe.info_mutua([(a, cajas[pg].pop()) for pg, (a, _) in zip(paginas, pares)]) / VECES
    return real - base


def medir(items, rs):
    lineas, paginas = [L for _, L in items], [pg for pg, _ in items]
    idx = pl.seguidas(items)
    misma = sum(items[i][1][0] == items[i + 1][1][0] for i in idx) / len(idx)
    # base: probabilidad de que la línea i y otra línea cualquiera de su página (ni ella ni la siguiente) empiecen igual
    por_pag = collections.defaultdict(list)
    for j, (pg, L) in enumerate(items):
        if L:
            por_pag[pg[0]].append(j)
    tot = n = 0
    for i in idx:
        otras = [j for j in por_pag[items[i][0][0]] if j not in (i, i + 1)]
        if otras:
            tot += sum(items[j][1][0] == items[i][1][0] for j in otras) / len(otras)
            n += 1
    base = tot / n
    return {"iniciales_linea_bits": entre_lineas(items, rs, lambda L, prim: L[0][0]),
            "iniciales_linea_papel_bits": entre_lineas(items, rs, lambda L, prim: L[0][0], True),
            "iniciales_a_2_lineas_bits": entre_lineas(items, rs, lambda L, prim: L[0][0], k=2),
            "iniciales_a_3_lineas_bits": entre_lineas(items, rs, lambda L, prim: L[0][0], k=3),
            "misma_primera_palabra_pct": 100 * misma, "misma_primera_palabra_barajado_pct": 100 * base,
            "finales_linea_bits": entre_lineas(items, rs, lambda L, prim: L[-1][-1]),
            "iniciales_palabra_bits": pe.orden_controlado(lineas, paginas, rasgo=lambda a, b: (a[0], b[0]), rs=rs),
            "contacto_bits": pe.orden_controlado(lineas, paginas, rasgo=lambda a, b: (a[-1], b[0]), rs=rs)}


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, nombre, items):
        m = medir(items, rs)
        filas.append({"tipo": tipo, "texto": nombre, **m})
        print(f"{nombre:40} " + " ".join(f"{k}={v:+.3f}" for k, v in m.items()), flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", f"Voynich {x} #{k + 1}", its)
    for nombre, f, d in pe.REALES:
        pal = h3.leer_texto(f, d)
        for _, L, pgs in pe.ventanas(pe.con_paginas(h3.en_lineas(pal[:10050])), 10000, 1):
            anotar("Lengua real", nombre, list(zip(pgs, L)))

    reales = {n: (f, d) for n, f, d in pe.REALES}
    letras = pn.limpiar("".join(h3.leer_texto(*reales["Latín (César)"])[:9000]))
    iniciales_voy = [c for c, _ in collections.Counter(w[0] for _, L in ec.voynich("B")[0] for w in L).most_common()]
    iniciales_voy += [c for c in ec.SIGNOS + list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") if c not in iniciales_voy]
    iniciales_voy = iniciales_voy[:len(set(letras))]
    for i in range(3):
        r = random.Random(SEED + 100 + i)
        lin = pcl.copiadora(10300, r, 1)
        anotar("Autocopia G4", f"G4 #{i + 1}", ec.items_de(lin))
        sust = dict(zip(sorted(set(letras)), r.sample(iniciales_voy, len(iniciales_voy))))
        pos = r.randrange(len(letras) // 2)
        acro = [[sust[letras[pos + j]] + L[0][1:]] + L[1:] for j, L in enumerate(lin)]
        anotar("Control positivo", f"G4 + acróstico de líneas #{i + 1}", ec.items_de(acro))
        k = pos
        acro_p = []
        for L in lin:
            nueva = []
            for w in L:
                nueva.append(sust[letras[k % len(letras)]] + w[1:])
                k += 1
            acro_p.append(nueva)
        anotar("Control positivo", f"G4 + acróstico de palabras #{i + 1}", ec.items_de(acro_p))

    with (RES / "prueba_acrostico.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
