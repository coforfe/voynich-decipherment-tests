"""Prueba 31: un CIFRADO QUE REINICIA LA CLAVE EN CADA LÍNEA.

La prueba 27 mostró que, en el Voynich, la dependencia entre palabras vecinas es muy fuerte dentro de la línea y nula
entre el final de una línea y el principio de la siguiente. Un cifrado que lo explique tendría que (1) crear dependencia
entre una palabra y la siguiente y (2) empezar cada línea desde el mismo estado, sin mirar la línea anterior. Se prueban
cuatro cifrados de ese tipo, todos a mano, con la clave reiniciada al empezar cada línea:

  C1  alfabeto por posición: cada palabra del texto se escribe con uno de tres alfabetos de sustitución según su lugar
      en la línea (1.º, 2.º, 3.º, 1.º...); cada línea vuelve a empezar por el primero (clave progresiva);
  C2  autoclave por la palabra anterior: el alfabeto de cada palabra lo decide la última letra de la palabra cifrada
      anterior (tres alfabetos); la primera palabra de la línea usa siempre el primero;
  N1  Naibbe con autoclave: el cifrado verboso de Greshko (prueba 28), pero la tabla de cada trozo ya no sale de un naipe
      sino del último signo de la palabra cifrada anterior; al empezar la línea, la tabla alfa;
  N2  Naibbe con clave por posición: la tabla sale del lugar de la palabra en la línea, siguiendo una clave de seis
      tablas que vuelve a empezar en cada línea;
  N3  autoclave solo al principio de la palabra: como N1 para la letra suelta y el prefijo (el principio de la palabra),
      pero el sufijo (el final) sale de un naipe, como en el Naibbe original. Se añadió después de ver N1, que tiene
      poco vocabulario y mucho orden entre palabras: es una exploración declarada, no un ajuste.

Como referencia, el Naibbe original con naipes (N0), en el mismo marco. C1 y C2 conservan los espacios del texto llano
y sus líneas se cortan como las de Voynich B en palabras del texto; en N0-N2 cada palabra cifrada es una letra o una
pareja de letras y las líneas se cortan con las longitudes de Voynich B en palabras cifradas, al escribir. En todos el
texto llano sigue de una línea a la siguiente, como en un manuscrito corriente.

Para que la regla de la tabla sea fija, cada signo final se asigna a una tabla al azar con los pesos de la baraja de
Naibbe (una vez por réplica: es la clave). Si una pareja coincide con una forma de letra suelta, se prueba la tabla de
sufijo siguiente (en lugar de robar otro naipe).

Textos llanos: César (latín) y Dante (italiano antiguo), los idiomas para los que están hechas las tablas de Naibbe; tres
réplicas (clave y cortes de línea distintos). Medidas de las pruebas 17, 24 y 27, en 10.000 palabras.

Uso:  python3 -I analisis/prueba_clave_por_linea.py <carpeta_proyecto>
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_naibbe as pn  # noqa: E402
import prueba_lineas as pl  # noqa: E402

pcl, pgb = pn.pcl, pn.pgb
pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261231
N = 10000
REPLICAS = 3
NOMBRES_T = list(pn.PESOS)
ORDEN_T = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]


# --------------------------------------------------------------------------- cifrados de palabra (C1, C2)
def alfabetos(rs, k=3):
    letras = sorted(set("abcdefghilmnopqrstuvxyz"))
    out = []
    for _ in range(k):
        p = letras[:]
        rs.shuffle(p)
        out.append(dict(zip(letras, p)))
    return out


def cifrar_palabras(pal, rs, modo):
    """pal: palabras limpias. Devuelve líneas de palabras cifradas (líneas como Voynich B en palabras del texto)."""
    alf = alfabetos(rs)
    ultima_a = {c: rs.randrange(3) for c in "abcdefghilmnopqrstuvxyz"}      # clave de C2
    lineas, i = [], 0
    while i < len(pal):
        largo = h3.rs.choice(h3.LARGOS_B)
        L = []
        for j, w in enumerate(pal[i:i + largo]):
            a = j % 3 if modo == "C1" else (0 if j == 0 else ultima_a[L[-1][-1]])
            L.append("".join(alf[a][c] for c in w))
        lineas.append(L)
        i += largo
    return lineas


# --------------------------------------------------------------------------- Naibbe por líneas (N0, N1, N2)
def asignar(rs):
    signos = sorted({g[-1] for g in pn.TABLAS.values()})
    pesos = [pn.PESOS[t] for t in NOMBRES_T]
    return {g: rs.choices(NOMBRES_T, pesos)[0] for g in signos}


def cifrar_naibbe(letras, rs, modo):
    baraja = pn.Baraja(rs)
    m_pre, m_suf = asignar(rs), asignar(rs)                    # clave de N1
    clave_pre = [rs.choice(ORDEN_T) for _ in range(6)]        # clave de N2
    clave_suf = [rs.choice(ORDEN_T) for _ in range(6)]

    def tabla(pos, prev, parte):
        if modo == "N0" or (modo == "N3" and parte == 1):
            return baraja.robar()
        if modo == "N3":
            return "alpha" if prev is None else m_pre[prev[-1]]
        if modo == "N1":
            return "alpha" if prev is None else (m_pre if parte == 0 else m_suf)[prev[-1]]
        return (clave_pre if parte == 0 else clave_suf)[pos % 6]

    lineas, i = [], 0
    while i < len(letras):
        largo, L = h3.rs.choice(h3.LARGOS_B), []
        while len(L) < largo and i < len(letras):
            pos, prev = len(L), (L[-1] if L else None)
            if i == len(letras) - 1 or rs.random() < pn.P_UNIGRAMA:
                L.append(pn.TABLAS[("unigram", tabla(pos, prev, 0), letras[i])])
                i += 1
                continue
            pre = pn.TABLAS[("prefix", tabla(pos, prev, 0), letras[i])]
            t = tabla(pos, prev, 1)
            for k in range(6):
                if modo in ("N0", "N3"):
                    t = t if k == 0 else baraja.robar()
                else:
                    t = t if k == 0 else ORDEN_T[(ORDEN_T.index(t) + 1) % 6]
                w = pre + pn.TABLAS[("suffix", t, letras[i + 1])]
                if w not in pn.UNIGRAMAS:
                    break
            L.append(w)
            i += 2
        lineas.append(L)
    return lineas


# --------------------------------------------------------------------------- medidas
def medir(items, rs):
    m = pcl.medir(items)
    out = {k: m[k] for k in ("vocab", "long_media", "h2", "repes_por_mil", "vecinos_razon", "efecto_linea", "efecto_final",
                             "orden_controlado_bits", "orden_controlado_sin_parecidas_bits", "contacto_bits")}
    out["pares_repetidos_pagina_pct"] = pgb.pares_repetidos(items)
    out["cruce_palabras_bits"] = pl.cruce(items, rs, lambda w, fin: w)
    out["cruce_letras_bits"] = pl.cruce(items, rs, lambda w, fin: w[-1] if fin else w[0])
    out["primera_pareja_letras_bits"] = pl.extremo(items, rs, 0)
    out["ultima_pareja_letras_bits"] = pl.extremo(items, rs, -1)
    return out


NOMBRE_V = {"C0": "Texto llano", "C1": "C1 alfabeto por posición", "C2": "C2 autoclave por la palabra anterior",
            "N0": "N0 Naibbe con naipes", "N1": "N1 Naibbe con autoclave", "N2": "N2 Naibbe con clave por posición",
            "N3": "N3 Naibbe con autoclave al principio de la palabra"}

if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = medir(items, rs_m)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:52} voc={m['vocab']:5} L={m['long_media']:.2f} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} "
              f"oc={m['orden_controlado_bits']:+.3f} ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} "
              f"| cruce l={m['cruce_letras_bits']:+.3f} p={m['cruce_palabras_bits']:+.3f} "
              f"1ª={m['primera_pareja_letras_bits']:+.3f} últ={m['ultima_pareja_letras_bits']:+.3f}", flush=True)

    def de_lineas(lineas):
        sel = pe.ventanas(pe.con_paginas(lineas), N, 1)[0]
        return list(zip(sel[2], sel[1]))

    for x in "BA":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", list(zip(pgs, lin)))

    reales = {n: (f, d) for n, f, d in pe.REALES}
    for v, nombre in enumerate(("Latín (César)", "Italiano antiguo (Dante)")):
        pal = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales[nombre])[:14000]) if w]
        anotar("Texto llano", "C0", f"Texto llano · {nombre}", de_lineas(h3.en_lineas(pal[:N + 400])))
        letras = "".join(pal[:6000])
        for i in range(REPLICAS):
            for modo in ("C1", "C2"):
                rs = random.Random(SEED + 1000 * v + 10 * i + (1 if modo == "C1" else 2))
                anotar("Cifrado de palabras", modo, f"{NOMBRE_V[modo]} · {nombre} #{i + 1}",
                       de_lineas(cifrar_palabras(pal[:N + 400], rs, modo)))
            for modo in ("N0", "N1", "N2", "N3"):
                rs = random.Random(SEED + 1000 * v + 10 * i + {"N0": 3, "N1": 4, "N2": 5, "N3": 6}[modo])
                anotar("Naibbe por líneas", modo, f"{NOMBRE_V[modo]} · {nombre} #{i + 1}",
                       de_lineas(cifrar_naibbe(letras, rs, modo)))

    with (RES / "prueba_clave_por_linea.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
