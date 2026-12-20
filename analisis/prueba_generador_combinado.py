"""Prueba 26: un GENERADOR COMBINADO sin significado.

Cada generador probado reproduce solo una parte de la huella del Voynich: la autocopia G4 (prueba 5) el vocabulario y
las repeticiones; la regla de encaje (prueba 18) el efecto de línea y parte de las letras de contacto; copiar tramos de
dos o tres palabras (prueba 24, tipo Bouchard) el orden débil, pero dejando demasiadas parejas repetidas en la página.
Aquí se combinan los tres en un solo copista:

  * G4 con encaje K = 4 (prueba 18), sin tocar sus parámetros;
  * «seguir copiando»: con probabilidad P_SUITE, si la palabra anterior se copió de un sitio, la siguiente es la que
    venía después en ese sitio;
  * esa palabra seguida se retoca (con h3.mutar) con probabilidad P_RETOQUE, para no repetir la pareja exacta.

Variantes (exploración declarada, no ajuste): P_SUITE 0,17 (el valor de Bouchard) y 0,30; P_RETOQUE 0 (copia exacta) y
1 (siempre retocada); después, puntos intermedios (retoque 0,5 y 0,75; seguir 0,45). Se mide como en las pruebas 17, 18 y 24, con el % de parejas repetidas en la página, en 10.000
palabras con páginas artificiales de 25 líneas; tres réplicas.

Uso:  python3 -I analisis/prueba_generador_combinado.py <carpeta_proyecto>
"""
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
SEED = 20261226
N = 10000
REPLICAS = 3


def combinada(n, rs, k=4, p_suite=0.17, p_retoque=1.0, p_nueva=0.45, p_exacta=0.85, p_local=0.3, ventana=300,
              p_ini=0.5, p_mut=0.3):
    """G4 + encaje (prueba 18) + seguir copiando la palabra siguiente de la fuente, opcionalmente retocada."""
    lineas = [list(pcl.lin_B[0]), list(pcl.lin_B[1])]
    todas_p = [w for L in lineas for w in L]
    inicio_linea = [0, len(lineas[0])]          # índice en todas_p de la primera palabra de cada línea
    fuente_ant = None                           # índice en todas_p de la fuente de la palabra anterior
    while len(todas_p) < n:
        nueva, largo = [], rs.choice(pcl.AC["LARGOS"])
        base = len(todas_p)
        previa = lineas[-1]
        ini_prev = inicio_linea[-1]
        for pos in range(largo):
            if fuente_ant is not None and fuente_ant + 1 < len(todas_p) and rs.random() < p_suite:
                fuente_ant += 1
                w = todas_p[fuente_ant]
                if rs.random() < p_retoque:
                    w = h3.mutar(w, rs)
                nueva.append(w)
                continue
            cands = []
            for _ in range(k):
                if pos == 0 and rs.random() < p_ini:
                    j = ini_prev
                elif rs.random() < p_nueva:
                    cands.append((pcl.AC["inventar"](rs), None))
                    continue
                elif rs.random() < p_local:
                    j = ini_prev + min(len(previa) - 1, max(0, pos + rs.choice([-1, 0, 0, 1])))
                else:
                    j = rs.randrange(max(0, len(todas_p) - ventana), len(todas_p))
                w = todas_p[j]
                if rs.random() >= p_exacta:
                    w = h3.mutar(w, rs)
                    while rs.random() < p_mut:
                        w = h3.mutar(w, rs)
                cands.append((w, j))
            ant = nueva[-1] if nueva else None
            w, j = rs.choices(cands, weights=[pcl.peso(c, ant, pos, largo) for c, _ in cands])[0]
            nueva.append(w)
            fuente_ant = j
        lineas.append(nueva)
        inicio_linea.append(base)
        todas_p.extend(nueva)
    return lineas[2:]


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    filas = []

    def anotar(tipo, nombre, items):
        m = pcl.medir(items)
        m["pares_repetidos_pagina_pct"] = pgb.pares_repetidos(items)
        filas.append({"tipo": tipo, "texto": nombre, **m})
        print(f"{nombre:44} voc={m['vocab']:5} rep={m['repes_por_mil']:5.1f} h2={m['h2']:.2f} vec={m['vecinos_razon']:.2f} "
              f"ini={m['efecto_linea']:.3f} fin={m['efecto_final']:.3f} oc={m['orden_controlado_bits']:+.3f} "
              f"osp={m['orden_controlado_sin_parecidas_bits']:+.3f} ct={m['contacto_bits']:+.3f} "
              f"pr={m['pares_repetidos_pagina_pct']:.2f}", flush=True)

    for x in "BA":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        for k, (p, lin, pgs) in enumerate(pe.ventanas(its, N)):
            anotar("Voynich", f"Voynich {x} #{k + 1}", list(zip(pgs, lin)))
    VARIANTES = [("G4 + encaje K=4 (prueba 18)", 0.0, 0.0),
                 ("Combinado: seguir 0,17, copia exacta", 0.17, 0.0),
                 ("Combinado: seguir 0,17, siempre retocada", 0.17, 1.0),
                 ("Combinado: seguir 0,30, copia exacta", 0.30, 0.0),
                 ("Combinado: seguir 0,30, siempre retocada", 0.30, 1.0),
                 # añadidas después, al final, para ver el punto intermedio (las filas anteriores no cambian)
                 ("Combinado: seguir 0,17, retocada la mitad", 0.17, 0.5),
                 ("Combinado: seguir 0,30, retocada la mitad", 0.30, 0.5),
                 ("Combinado: seguir 0,30, retocada el 75 %", 0.30, 0.75),
                 ("Combinado: seguir 0,45, retocada el 75 %", 0.45, 0.75)]
    for v, (nombre, ps, pr) in enumerate(VARIANTES):
        for i in range(REPLICAS):
            lin = combinada(N + 400, random.Random(SEED + 100 * v + i), 4, ps, pr)
            sel = pe.ventanas(pe.con_paginas(lin), N, 1)[0]
            anotar("Generador combinado", f"{nombre} #{i + 1}", list(zip(sel[2], sel[1])))

    with (RES / "prueba_generador_combinado.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
