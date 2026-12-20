"""Prueba 32: AUTOCLAVE POR LÍNEA + AUTOCOPIA.

La prueba 31 halló un cifrado (N3: Naibbe con autoclave al principio de la palabra, reiniciada en cada línea) que da a
la vez la forma de las palabras, las letras de contacto dentro de la línea y su corte en el salto de línea, pero no las
repeticiones ni la agrupación de palabras parecidas, y con demasiado orden entre palabras. La autocopia (pruebas 5 y
18) da justo lo contrario. Aquí se combinan como lo haría un escriba que intercala NULAS (palabras sin valor, un recurso
de los cifrados de la época) copiadas de lo que ya tiene escrito:

  * con probabilidad 1 - p_copia escribe la palabra cifrada siguiente (N3, tal cual en la prueba 31);
  * con probabilidad p_copia escribe una nula copiada con las reglas de la autocopia G4 (prueba 5): al principio de la
    línea, la primera palabra de la línea anterior (la mitad de las veces); si no, una palabra de la línea de arriba
    cerca de la misma posición (30 %) o una de las 300 últimas; el 15 % de las veces, retocada en una o más letras.
  * la autoclave sigue con lo escrito, nulas incluidas: la tabla de la palabra cifrada la decide el último signo de la
    palabra anterior, sea cifrada o nula; al empezar la línea, la tabla alfa.

En G4 la probabilidad de inventar una palabra es 0,45 (copiar, 0,55); aquí la palabra «inventada» es la cifrada. Se
prueban p_copia 0,25, 0,40 y 0,55 (exploración declarada, no ajuste); 0 es N3 sin nulas. Textos llanos: César y Dante,
tres réplicas. Referencias: Voynich A y B, y la autocopia G4 sin cifrado. Medidas de las pruebas 17, 24, 27 y 31.

Uso:  python3 -I analisis/prueba_autoclave_autocopia.py <carpeta_proyecto>
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_clave_por_linea as pcp  # noqa: E402

pn, pcl = pcp.pn, pcp.pcl
pe, h3 = pcl.pe, pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261232
N = 10000
REPLICAS = 3
P_COPIAS = (0.0, 0.25, 0.40, 0.55)
P_EXACTA, P_LOCAL, VENTANA, P_INI, P_MUT = 0.85, 0.3, 300, 0.5, 0.3      # los de G4


def cifrar(letras, rs, p_copia):
    baraja = pn.Baraja(rs)
    m_pre = pcp.asignar(rs)              # la clave: a qué tabla lleva cada signo final
    lineas, todas, i = [], [], 0

    def nula(pos):
        previa = lineas[-1] if lineas else None
        if previa and pos == 0 and rs.random() < P_INI:
            w = previa[0]
        elif previa and rs.random() < P_LOCAL:
            w = previa[min(len(previa) - 1, max(0, pos + rs.choice([-1, 0, 0, 1])))]
        else:
            w = rs.choice(todas[-VENTANA:])
        if rs.random() >= P_EXACTA:
            w = h3.mutar(w, rs)
            while rs.random() < P_MUT:
                w = h3.mutar(w, rs)
        return w

    while i < len(letras):
        largo, L = h3.rs.choice(h3.LARGOS_B), []
        while len(L) < largo and i < len(letras):
            pos, prev = len(L), (L[-1] if L else None)
            if todas and rs.random() < p_copia:
                L.append(nula(pos))
                todas.append(L[-1])
                continue
            t_pre = "alpha" if prev is None else m_pre[prev[-1]]
            if i == len(letras) - 1 or rs.random() < pn.P_UNIGRAMA:
                w = pn.TABLAS[("unigram", t_pre, letras[i])]
                i += 1
            else:
                pre, t = pn.TABLAS[("prefix", t_pre, letras[i])], baraja.robar()
                for k in range(6):
                    t = t if k == 0 else baraja.robar()
                    w = pre + pn.TABLAS[("suffix", t, letras[i + 1])]
                    if w not in pn.UNIGRAMAS:
                        break
                i += 2
            L.append(w)
            todas.append(w)
        lineas.append(L)
    return lineas


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = pcp.medir(items, rs_m)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:44} voc={m['vocab']:5} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} vec={m['vecinos_razon']:.2f} "
              f"ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} oc={m['orden_controlado_bits']:+.3f} "
              f"osp={m['orden_controlado_sin_parecidas_bits']:+.3f} ct={m['contacto_bits']:+.3f} "
              f"pr={m['pares_repetidos_pagina_pct']:.2f} | cruce l={m['cruce_letras_bits']:+.3f} "
              f"p={m['cruce_palabras_bits']:+.3f}", flush=True)

    def de_lineas(lineas):
        sel = pe.ventanas(pe.con_paginas(lineas), N, 1)[0]
        return list(zip(sel[2], sel[1]))

    for x in "BA":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", list(zip(pgs, lin)))
    for i in range(REPLICAS):
        anotar("Autocopia", "G4", f"Autocopia G4 (prueba 5) #{i + 1}",
               de_lineas(pcl.copiadora(N + 300, random.Random(SEED + 50 + i), 1)))

    reales = {n: (f, d) for n, f, d in pe.REALES}
    for v, nombre in enumerate(("Latín (César)", "Italiano antiguo (Dante)")):
        pal = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales[nombre])[:14000]) if w]
        letras = "".join(pal[:6000])
        for i in range(REPLICAS):
            for p_copia in P_COPIAS:
                rs = random.Random(SEED + 1000 * v + 10 * i)
                var = f"p_copia {p_copia:.2f}"
                anotar("Autoclave + autocopia", var, f"{var} · {nombre} #{i + 1}", de_lineas(cifrar(letras, rs, p_copia)))

    with (RES / "prueba_autoclave_autocopia.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
