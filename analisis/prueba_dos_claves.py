"""Prueba 37: ¿SON VOYNICH A Y B EL MISMO CIFRADO CON DOS CLAVES?

Las dos «lenguas» de Currier (A y B) difieren en la frecuencia de palabras y de signos. Si el Voynich fuera un cifrado,
A y B podrían ser el mismo procedimiento con dos claves, o dos textos distintos (o dos lenguas) con el mismo
procedimiento. Se mide la distancia entre dos muestras de 10.000 palabras (divergencia de Jensen-Shannon, en bits) en
cuatro distribuciones: palabras, parejas de signos dentro de la palabra (con sus bordes), primer signo y último signo.

Con el sistema de la prueba 32 (N3 + 40 % de nulas), cuatro situaciones, tres réplicas:
  mismo texto, misma clave     César, palabras 1-9.000 frente a 9.001-18.000, con la misma clave;
  mismo texto, dos claves      lo mismo, con claves distintas;
  dos lenguas, misma clave     César frente a Dante, con la misma clave;
  dos lenguas, dos claves      César frente a Dante, con claves distintas.
La clave es el reparto de signos finales entre tablas (autoclave), la marca de abreviatura y los pesos de la baraja
(una permutación de 20, 8, 8, 8, 4, 4 entre las seis tablas). Referencias: Voynich A frente a cada ventana de B, y las
dos ventanas de B entre sí.

Uso:  python3 -I analisis/prueba_dos_claves.py <carpeta_proyecto>
"""
import collections
import csv
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pn, pe, h3 = ec.pcp, ec.pn, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261237
REPLICAS = 3


def js(a, b):
    ta, tb = sum(a.values()), sum(b.values())
    d = 0.0
    for k in set(a) | set(b):
        p, q = a[k] / ta, b[k] / tb
        m = (p + q) / 2
        if p:
            d += 0.5 * p * math.log2(p / m)
        if q:
            d += 0.5 * q * math.log2(q / m)
    return d


def perfiles(items):
    pal = [w for _, L in items for w in L]
    big = collections.Counter(x + y for w in pal for x, y in zip("^" + w, w + "$"))
    return {"palabras": collections.Counter(pal), "parejas_signos": big,
            "primer_signo": collections.Counter(w[0] for w in pal), "ultimo_signo": collections.Counter(w[-1] for w in pal)}


def distancias(a, b):
    pa, pb = perfiles(a), perfiles(b)
    return {k: js(pa[k], pb[k]) for k in pa}


def clave(rs):
    pesos = list(pn.PESOS.values())
    rs.shuffle(pesos)
    return {"m_pre": pcp.asignar(rs), "marca": rs.choice(ec.SIGNOS), "pesos": dict(zip(pn.PESOS, pesos))}


def cifrar(pal, k, rs):
    e = ec.Escriba(rs, pesos=k["pesos"])
    e.m_pre, e.marca = k["m_pre"], k["marca"]
    return ec.items_de(e.cifrar([pal], "libre"))


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    filas = []

    def anotar(situacion, nombre, d):
        filas.append({"situacion": situacion, "pareja": nombre, **d})
        print(f"{situacion:28} {nombre:28} " + " ".join(f"{k}={v:.3f}" for k, v in d.items()), flush=True)

    A = ec.voynich("A")[0]
    Bs = ec.voynich("B")
    for k, b in enumerate(Bs):
        anotar("Voynich A frente a B", f"A frente a B #{k + 1}", distancias(A, b))
    anotar("Voynich B frente a B", "B #1 frente a B #2", distancias(Bs[0], Bs[1]))

    reales = {n: (f, d) for n, f, d in pe.REALES}
    cesar = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales["Latín (César)"])[:19000]) if w]
    dante = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales["Italiano antiguo (Dante)"])[:12000]) if w]
    c1, c2 = cesar[:9000], cesar[9000:18000]
    for i in range(REPLICAS):
        rs = random.Random(SEED + 10 * i)
        k1, k2 = clave(rs), clave(rs)
        x_c1 = cifrar(c1, k1, rs)
        anotar("mismo texto, misma clave", f"César 1 / César 2 #{i + 1}", distancias(x_c1, cifrar(c2, k1, rs)))
        anotar("mismo texto, dos claves", f"César 1 / César 2 #{i + 1}", distancias(x_c1, cifrar(c2, k2, rs)))
        anotar("dos lenguas, misma clave", f"César / Dante #{i + 1}", distancias(x_c1, cifrar(dante[:9000], k1, rs)))
        anotar("dos lenguas, dos claves", f"César / Dante #{i + 1}", distancias(x_c1, cifrar(dante[:9000], k2, rs)))

    with (RES / "prueba_dos_claves.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
