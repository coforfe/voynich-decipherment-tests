"""Prueba 18: una COPIADORA SIN SIGNIFICADO con reglas de línea y de enlace.

La autocopia mejorada de la prueba 5 (G4) reproduce el vocabulario y las repeticiones, pero no el efecto de inicio de
línea, y la prueba 17 mostró que tampoco tiene la dependencia entre palabras vecinas del Voynich (que está concentrada
en la última letra de una palabra y la primera de la siguiente). Aquí se le añade un mecanismo sencillo, sin ningún
significado, que un escriba podría seguir: para cada hueco produce K candidatas con el procedimiento de G4 (copiar,
retocar o inventar) y se queda con una al azar, con peso según lo bien que «encaja» en su sitio:

  * principio de línea: peso P(1.ª letra | abre línea) / P(1.ª letra);
  * en mitad de línea: peso P(1.ª letra | última letra de la palabra anterior) / P(1.ª letra);
  * final de línea: además, peso P(última letra | cierra línea) / P(última letra).

Las tablas salen de Voynich B (como las tablas de la rejilla de la prueba 3). K = 1 es G4 sin cambios; se prueban
K = 2, 4, 6 y 8 (exploración declarada, no ajuste). Opcionalmente, un «núcleo» de palabras favoritas: con probabilidad
P_NUCLEO la palabra se copia de las 40 más frecuentes de lo ya escrito (idea de Alex Bouchard).

Los parámetros de G4 (p_nueva 0,45, p_exacta 0,85, p_local 0,3, p_linea 0, ventana 300, p_ini 0,5) no se tocan.
Se mide con las medidas de la prueba 17 en 10.000 palabras: la forma (vocabulario, longitud, repeticiones, h2), la
agrupación de palabras parecidas, el efecto de inicio y de final de línea, el orden de la prueba 3, el orden controlado
y las letras de contacto. Voynich B es la referencia (las tablas y G4 salen de él); Voynich A se da como comparación.

Uso:  python3 -I analisis/prueba_copiadora_linea.py <carpeta_proyecto>
"""
import collections
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_escribas as pe  # noqa: E402  (también fija ROOT y carga h3)

h3 = pe.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261221
N = 10000
REPLICAS = 3

todas = pe.lineas_con_meta()
h3.LARGOS_B = [len(L) for m, L in todas if m.get("L") == "B" and len(L) >= 3]
AC = pe.cargar_autocopia()
lin_B = [L for m, L in todas if m.get("L") == "B"]

# tablas de Voynich B ---------------------------------------------------------------------------------------------
primera = collections.Counter(w[0] for L in lin_B for w in L)
ultima = collections.Counter(w[-1] for L in lin_B for w in L)
abre = collections.Counter(L[0][0] for L in lin_B)
cierra = collections.Counter(L[-1][-1] for L in lin_B if len(L) >= 2)
enlace = collections.defaultdict(collections.Counter)
for L in lin_B:
    for a, b in zip(L, L[1:]):
        enlace[a[-1]][b[0]] += 1


def prob(c, clave, suave=0.5):
    tot = sum(c.values())
    return (c[clave] + suave) / (tot + suave * 30)


def peso(w, previa, pos, largo):
    if pos == 0:
        p = prob(abre, w[0]) / prob(primera, w[0])
    else:
        p = prob(enlace[previa[-1]], w[0]) / prob(primera, w[0])
    if pos == largo - 1 and largo >= 2:
        p *= prob(cierra, w[-1]) / prob(ultima, w[-1])
    return p


def copiadora(n, rs, k=1, p_nucleo=0.0, p_nueva=0.45, p_exacta=0.85, p_local=0.3, ventana=300, p_ini=0.5, p_mut=0.3):
    """G4 de la prueba 5 con selección entre k candidatas según su encaje en la línea (k=1: G4 tal cual)."""
    lineas = [list(lin_B[0]), list(lin_B[1])]
    todas_p = [w for L in lineas for w in L]
    nucleo = []
    while len(todas_p) < n:
        nueva, largo = [], rs.choice(AC["LARGOS"])
        if p_nucleo and len(lineas) % 10 == 2:
            nucleo = [w for w, _ in collections.Counter(todas_p[-3000:]).most_common(40)]
        for pos in range(largo):
            previa = lineas[-1]
            cands = []
            for _ in range(k):
                if pos == 0 and rs.random() < p_ini:
                    fuente = previa[0]
                elif p_nucleo and rs.random() < p_nucleo:
                    fuente = rs.choice(nucleo)
                elif rs.random() < p_nueva:
                    cands.append(AC["inventar"](rs))
                    continue
                elif rs.random() < p_local:
                    j = min(len(previa) - 1, max(0, pos + rs.choice([-1, 0, 0, 1])))
                    fuente = previa[j]
                else:
                    fuente = rs.choice(todas_p[-ventana:])
                w = fuente
                if rs.random() >= p_exacta:
                    w = h3.mutar(w, rs)
                    while rs.random() < p_mut:
                        w = h3.mutar(w, rs)
                cands.append(w)
            if k == 1:
                elegida = cands[0]
            else:
                ant = nueva[-1] if nueva else None
                elegida = rs.choices(cands, weights=[peso(c, ant, pos, largo) for c in cands])[0]
            nueva.append(elegida)
        lineas.append(nueva)
        todas_p.extend(nueva)
    return lineas[2:]


def efecto_final(lineas):
    lineas = [L for L in lineas if len(L) >= 2]
    fin = collections.Counter(L[-1][-1] for L in lineas)
    resto = collections.Counter(w[-1] for L in lineas for w in L[:-1])
    tf, tr = sum(fin.values()), sum(resto.values())
    return 0.5 * sum(abs(fin[c] / tf - resto[c] / tr) for c in set(fin) | set(resto))


def medir(items):
    pal = [w for _, L in items for w in L]
    lineas = [L for _, L in items]
    paginas = [pg for pg, _ in items]
    m = pe.medir(pal, lineas)
    m["vocab"] = len(set(pal[:N]))
    m["pct_hapax"] = 100 * sum(c == 1 for c in collections.Counter(pal[:N]).values()) / m["vocab"]
    m["efecto_final"] = efecto_final(lineas)
    m.update(pe.medir_orden(lineas, paginas))
    return m


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    filas, muestras = [], {}

    def anotar(tipo, nombre, items):
        m = medir(items)
        filas.append({"tipo": tipo, "texto": nombre, **m})
        print(f"{nombre:34} voc={m['vocab']:5} L={m['long_media']:.2f} rep={m['repes_por_mil']:5.1f} h2={m['h2']:.2f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.3f} fin={m['efecto_final']:.3f} "
              f"o3={m['orden_en_linea_bits']:+.3f} oc={m['orden_controlado_bits']:+.3f} "
              f"ct={m['contacto_bits']:+.3f}", flush=True)

    def item(m, L):
        return ((m["folio"], m["ini"], m["fin"]), L)
    for x in "BA":
        its = [item(m, L) for m, L in todas if m.get("L") == x]
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            anotar("Voynich", f"Voynich {x} #{k + 1}", list(zip(pgs, lin)))

    VARIANTES = [("G4 (prueba 5)", 1, 0.0), ("G4 + encaje K=2", 2, 0.0), ("G4 + encaje K=4", 4, 0.0),
                 ("G4 + encaje K=6", 6, 0.0), ("G4 + encaje K=8", 8, 0.0), ("G4 + encaje K=4 + núcleo", 4, 0.1)]
    for nombre, k, nucleo in VARIANTES:
        for i in range(REPLICAS):
            lin = copiadora(N + 300, random.Random(SEED + 100 * k + 10 * int(nucleo * 10) + i), k, nucleo)
            its = pe.con_paginas(lin)
            sel = pe.ventanas(its, N, 1)[0]
            anotar("Copiadora", f"{nombre} #{i + 1}", list(zip(sel[2], sel[1])))
            if i == 0:
                muestras[nombre] = [" ".join(L) for L in lin[40:44]]

    with (RES / "prueba_copiadora_linea.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=filas[0].keys())
        wr.writeheader()
        wr.writerows(filas)
    (RES / "prueba_copiadora_linea_muestras.json").write_text(json.dumps(
        {"semilla": SEED, "N": N, "variantes": VARIANTES, "muestras": muestras,
         "muestras_voynich_B": [" ".join(L) for L in lin_B[40:44]]}, ensure_ascii=False, indent=1), encoding="utf-8")
