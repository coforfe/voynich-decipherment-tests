"""Prueba 47: EL ENLACE ENTRE INICIALES DE LÍNEA, POR ESCRIBA Y SECCIÓN.

La prueba 39 encontró que el primer signo de una línea depende del de la línea anterior (0,08-0,15 bits por encima del
azar en ventanas de 10.000 palabras), algo que no pasa en ninguna lengua medida. Aquí se separa por grupos homogéneos
de ZL3b (escriba de Davis, 2020: $H; sección por el dibujo: $I; lengua de Currier: $L), con los grupos de 150 parejas
de líneas seguidas o más:

  info_bits      información mutua entre el primer signo de la línea y el de la siguiente (misma página y párrafo), menos
                 la media de 200 barajados de las líneas siguientes dentro de la página;
  z              (real - media del barajado) / desviación típica del barajado;
  a_2_bits       lo mismo a dos líneas de distancia;
  misma_pct      % de parejas que empiezan con el mismo signo, y esperado_pct, el mismo % en los barajados;
  pareja_1..3    las tres parejas (inicial → inicial siguiente) más por encima de lo esperado, con su recuento.

Control: las 25 lenguas de la prueba 17 cortadas en líneas, en trozos del tamaño de cada grupo (mismo número de parejas),
para ver qué z da el azar con muestras de ese tamaño.

Uso:  python3 -I analisis/prueba_iniciales_secciones.py <carpeta_proyecto>
"""
import collections
import csv
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcl, pe, h3 = ec.pcl, ec.pe, ec.h3
pl = ec.pcp.pl
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261247
VECES = 200
SECCION = {"H": "herbario", "P": "farmacia", "S": "estrellas", "B": "balneológica", "T": "solo texto", "C": "cosmológica",
           "A": "astronómica", "Z": "zodiaco"}


def parejas(items, k=1):
    seg = set(pl.seguidas(items))
    idx = [i for i in range(len(items) - k) if all(j in seg for j in range(i, i + k))]
    return [(items[i][0][0], items[i][1][0][0], items[i + k][1][0][0]) for i in idx]


def medir(par, rs):
    real = pe.info_mutua([(a, b) for _, a, b in par])
    misma = 100 * sum(a == b for _, a, b in par) / len(par)
    cajas = collections.defaultdict(list)
    for pg, _, b in par:
        cajas[pg].append(b)
    bases, mismas, cuenta_b = [], [], collections.Counter()
    for _ in range(VECES):
        copia = {k: rs.sample(v, len(v)) for k, v in cajas.items()}
        bar = [(a, copia[pg].pop()) for pg, a, _ in par]
        bases.append(pe.info_mutua(bar))
        mismas.append(100 * sum(a == b for a, b in bar) / len(bar))
        cuenta_b.update(bar)
    mu, sd = statistics.mean(bases), statistics.stdev(bases)
    obs = collections.Counter((a, b) for _, a, b in par)
    exceso = sorted(((obs[p] - cuenta_b[p] / VECES) / math.sqrt(max(1.0, cuenta_b[p] / VECES)), p) for p in obs)[::-1]
    top = [f"{a}→{b} ({obs[(a, b)]}, esperado {cuenta_b[(a, b)] / VECES:.1f})" for _, (a, b) in exceso[:3]]
    return {"parejas": len(par), "info_bits": real - mu, "z": (real - mu) / sd if sd else float("nan"),
            "misma_pct": misma, "esperado_pct": statistics.mean(mismas), **{f"pareja_{i + 1}": t for i, t in enumerate(top)}}


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    grupos = collections.defaultdict(list)
    for m, L in pcl.todas:
        grupos[(m.get("H"), m.get("I"), m.get("L"))].append(((m["folio"], m["ini"], m["fin"]), L))
    filas = []
    for (h, i, lg), its in sorted(grupos.items(), key=lambda kv: -len(kv[1])):
        par = parejas(its)
        if len(par) < 150 or h is None:
            continue
        m = medir(par, rs)
        m2 = medir(parejas(its, 2), rs)
        nombre = f"Escriba {h}, {SECCION.get(i, i)}, Currier {lg}"
        filas.append({"tipo": "Voynich", "grupo": nombre, "lineas": len(its), **m, "a_2_bits": m2["info_bits"], "a_2_z": m2["z"]})
        print(f"{nombre:40} n={m['parejas']:4} info={m['info_bits']:+.3f} z={m['z']:5.1f} a2={m2['info_bits']:+.3f} "
              f"misma={m['misma_pct']:4.1f}% (esp {m['esperado_pct']:4.1f}) | {m['pareja_1']}; {m['pareja_2']}; {m['pareja_3']}",
              flush=True)
    # control: lenguas reales en trozos de 250 y de 700 parejas
    for nombre, f, d in pe.REALES:
        pal = h3.leer_texto(f, d)
        its = [(pg, L) for _, L, pgs in pe.ventanas(pe.con_paginas(h3.en_lineas(pal[:20050])), 20000, 1) for pg, L in zip(pgs, L)]
        par = parejas(its)
        for tam in (250, 700):
            if len(par) >= tam:
                k = rs.randrange(len(par) - tam + 1)
                m = medir(par[k:k + tam], rs)
                filas.append({"tipo": "Lengua real", "grupo": f"{nombre} ({tam} parejas)", "lineas": "", **m, "a_2_bits": "", "a_2_z": ""})
    zs = [r["z"] for r in filas if r["tipo"] == "Lengua real"]
    print(f"lenguas: z de {min(zs):.1f} a {max(zs):.1f}, mediana {statistics.median(zs):.1f}")
    with (RES / "prueba_iniciales_secciones.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
