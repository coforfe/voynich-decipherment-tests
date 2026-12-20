"""Prueba 64: ¿CRUZA LA CADENA DE INICIALES LOS PÁRRAFOS Y LAS PÁGINAS?

Hasta ahora el enlace de las iniciales se medía solo entre dos líneas seguidas del mismo párrafo. Aquí se mide también:
  - entre la última línea de un párrafo y la primera del párrafo siguiente, en la misma página;
  - entre la última línea de una página y la primera de la página siguiente (en el orden del manuscrito, misma lengua
    de Currier).
Si la cadena sigue al cruzar, el escriba recordaba la inicial anterior al escribir (memoria de escritura). Si se corta,
la regla vive dentro del párrafo (regla de maqueta).
Las primeras líneas de párrafo empiezan casi siempre por un signo de horca (p, t, k, f); el barajado conserva esa
distribución porque reparte solo las iniciales de abajo del mismo tipo de pareja dentro de cada caja (lengua de Currier
y sección). Para comparar en igualdad, las parejas dentro del párrafo se miden también con esas mismas cajas.
Potencia: se toman 40 submuestras de parejas de dentro del párrafo del mismo tamaño que cada cruce y se cuenta en cuántas
el enlace sale con z > 2.

Uso:  python3 -I analisis/prueba_cadena_margen.py <carpeta_proyecto>
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_iniciales_secciones as pis  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261264
REPLICAS = 40


def lineas(lengua):
    return [(m, L) for m, L in pis.pcl.todas if m.get("L") == lengua and L]


def par(caja, its, i, j):
    p = pis.Par((caja, its[i][1][0][0], its[j][1][0][0]))
    p.ia, p.ib = i, j
    return p


def tipos(its):
    caja = [(m.get("L"), m.get("I")) for m, _ in its]
    dentro_pagina, dentro_caja, parrafo, pagina = [], [], [], []
    for i in range(len(its) - 1):
        (m1, _), (m2, _) = its[i], its[i + 1]
        if m1["folio"] == m2["folio"]:
            if not m1["fin"] and not m2["ini"]:
                dentro_pagina.append(par(m1["folio"], its, i, i + 1))
                dentro_caja.append(par(caja[i], its, i, i + 1))
            elif m1["fin"] or m2["ini"]:
                parrafo.append(par(caja[i], its, i, i + 1))
        else:
            pagina.append(par((m1.get("L"),), its, i, i + 1))
    return {"Dentro del párrafo (barajado en la página)": dentro_pagina,
            "Dentro del párrafo (barajado en lengua y sección)": dentro_caja,
            "Entre párrafos de la misma página": parrafo,
            "Entre páginas seguidas": pagina}


def main():
    pis.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    filas = []
    for lengua in "AB":
        its = lineas(lengua)
        for tipo, pares in tipos(its).items():
            m = pis.medir(pares, rs)
            filas.append({"grupo": f"Currier {lengua}", "tipo": tipo, "parejas": m["parejas"], "enlace_bits": m["info_bits"],
                          "z": m["z"], "misma_pct": m["misma_pct"], "misma_esperada_pct": m["esperado_pct"],
                          "misma_dif": m["misma_pct"] - m["esperado_pct"],
                          "pareja_1": m.get("pareja_1", ""), "pareja_2": m.get("pareja_2", ""), "pareja_3": m.get("pareja_3", "")})
            f = filas[-1]
            f["potencia_bits_media"], f["potencia_pct_z2"] = "", ""
            if not tipo.startswith("Dentro"):
                # potencia: submuestras del mismo tamaño de parejas de dentro del párrafo (cajas de lengua y sección)
                base, zs, bits = tipos(its)["Dentro del párrafo (barajado en lengua y sección)"], [], []
                for _ in range(REPLICAS):
                    sub = rs.sample(base, len(pares))
                    ms = pis.medir(sub, rs)
                    zs.append(ms["z"]), bits.append(ms["info_bits"])
                f["potencia_bits_media"] = sum(bits) / REPLICAS
                f["potencia_pct_z2"] = 100 * sum(z > 2 for z in zs) / REPLICAS
            print(f"Currier {lengua} {tipo:50} parejas {f['parejas']:5} enlace {f['enlace_bits']:+.3f} (z {f['z']:5.1f}) "
                  f"misma {f['misma_pct']:4.1f}/{f['misma_esperada_pct']:4.1f} ({f['misma_dif']:+.1f})  {f['pareja_1']}  potencia {f['potencia_pct_z2']}", flush=True)
    with (RES / "prueba_cadena_margen.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
