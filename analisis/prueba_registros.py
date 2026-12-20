"""Prueba 40: ¿CADA LÍNEA ES UN REGISTRO DE TABLA (planta, cualidad, grado, virtud, dosis)?

Los tratados de simples medicinales ordenan cada entrada en campos fijos. Si cada línea del Voynich fuera un registro
así, las palabras de una misma posición en la línea (2.ª, 3.ª...) se parecerían más entre sí que a las de otras
posiciones. Se mide la información mutua entre la posición de la palabra en el interior de la línea (sin la primera
ni la última, que ya se sabe que son especiales; posiciones 2.ª a 6.ª) y tres rasgos de la palabra (su primer signo,
su último signo y la palabra entera, entre las 200 más frecuentes), por encima de un barajado del orden de las
palabras interiores dentro de cada línea (que conserva las palabras de la línea y borra la posición).

Textos: Voynich A y B; las lenguas de la prueba 17 cortadas en líneas; y registros latinos sintéticos de nueve
palabras: «nomen est calida in gradu secundo et valet contra ...», con los campos sacados al azar de listas fijas,
en claro, cifrados palabra a palabra con una sustitución fija, y cifrados con el escriba de la prueba 32 (un registro
por línea). Solo líneas de 7 palabras o más. 10.000 palabras.

Uso:  python3 -I analisis/prueba_registros.py <carpeta_proyecto>
"""
import collections
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pn, pe, h3 = ec.pcp, ec.pn, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261240
VECES = 20
PLANTAS = ("absinthium rosa viola malva salvia ruta menta lilium papaver plantago betonica artemisia mandragora "
           "aloe piper zinziber cinnamomum crocus nardus mirra thus galbanum opium squilla cucumer melo cicuta "
           "hedera laurus mirtus oliva ficus amigdala nux castanea sambucus urtica caulis porrum allium cepa "
           "lactuca endivia portulaca sinapis anisum feniculum cyminum apium petroselinum").split()
CUALIDAD = "calida frigida sicca humida temperata".split()
GRADO = "primo secundo tertio quarto".split()
VERBO = "valet prodest confert iuvat sanat mitigat purgat".split()
MAL = ("dolorem capitis stomachi ventris oculorum dentium febrem tussim vulnera morsum venenum fluxum "
       "sanguinis lapidem renum matricis splenis epatis pectoris").split()


def registros(n, rs):
    out = []
    for _ in range(n):
        out.append([rs.choice(PLANTAS), "est", rs.choice(CUALIDAD), "in", "gradu", rs.choice(GRADO), "et",
                    rs.choice(VERBO), "contra", rs.choice(MAL), rs.choice(MAL)][:rs.choice([9, 10, 11])])
    return out


def posicional(items, rs):
    lineas = [L for _, L in items if len(L) >= 7]
    frec = {w for w, _ in collections.Counter(w for L in lineas for w in L).most_common(200)}
    rasgos = {"primer_signo": lambda w: w[0], "ultimo_signo": lambda w: w[-1],
              "palabra": lambda w: w if w in frec else "#"}
    out = {}
    for nombre, f in rasgos.items():
        def mi(ls):
            return pe.info_mutua([(min(k, 5), f(w)) for L in ls for k, w in enumerate(L[1:-1], 1)])
        real = mi(lineas)
        base = sum(mi([[L[0]] + rs.sample(L[1:-1], len(L) - 2) + [L[-1]] for L in lineas]) for _ in range(VECES)) / VECES
        out[f"posicion_{nombre}_bits"] = real - base
    out["lineas_usadas"] = len(lineas)
    return out


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, nombre, items):
        m = posicional(items, rs)
        filas.append({"tipo": tipo, "texto": nombre, **m})
        print(f"{nombre:44} " + " ".join(f"{k}={v:+.3f}" if isinstance(v, float) else f"{k}={v}" for k, v in m.items()),
              flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", f"Voynich {x} #{k + 1}", its)
    for nombre, f, d in pe.REALES:
        pal = h3.leer_texto(f, d)
        for _, L, pgs in pe.ventanas(pe.con_paginas(h3.en_lineas(pal[:10050])), 10000, 1):
            anotar("Lengua real", nombre, list(zip(pgs, L)))
    for i in range(3):
        r = random.Random(SEED + 100 + i)
        reg = registros(1200, r)
        anotar("Registros", f"Registros en claro #{i + 1}", ec.items_de(reg))
        letras = sorted({c for R in reg for w in R for c in w})
        sust = dict(zip(letras, r.sample(letras, len(letras))))
        anotar("Registros", f"Registros, sustitución palabra a palabra #{i + 1}",
               ec.items_de([["".join(sust[c] for c in w) for w in R] for R in reg]))
        lineas = ec.Escriba(r).cifrar([[pn.limpiar(w) for w in R] for R in registros(3000, r)], "una_linea")
        anotar("Registros", f"Registros cifrados con el escriba #{i + 1}", ec.items_de(lineas))

    with (RES / "prueba_registros.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
