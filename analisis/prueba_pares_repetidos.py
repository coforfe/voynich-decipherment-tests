"""Prueba 24 (referencias): % de parejas de palabras vecinas repetidas en la misma página en Voynich A y B y en las
lenguas reales, con las mismas ventanas de 10.000 palabras que la prueba 17. Completa la columna
«pares_repetidos_pagina_pct» de prueba_generador_bouchard.csv, que solo tiene Voynich B, G4 y los generadores.

Uso:  python3 -I analisis/prueba_pares_repetidos.py <carpeta_proyecto>
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_generador_bouchard as pgb  # noqa: E402  (no ejecuta su bloque principal)

pcl, pe, h3 = pgb.pcl, pgb.pe, pgb.h3
SEED = 20261225
N = 10000

if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    todas = pcl.todas
    h3.LARGOS_B = [len(L) for m, L in todas if m.get("L") == "B" and len(L) >= 3]
    filas = []
    for lengua in ("A", "B"):
        items = [((m["folio"], m["ini"], m["fin"]), L) for m, L in todas if m.get("L") == lengua]
        for k, (_, lin, pgs) in enumerate(pe.ventanas(items, N)):
            filas.append({"tipo": "Voynich", "texto": f"Voynich {lengua}", "ventana": k + 1,
                          "pares_repetidos_pagina_pct": round(pgb.pares_repetidos(list(zip(pgs, lin))), 3)})
    for nombre, f, d in pe.REALES:
        pal = h3.leer_texto(f, d)
        lin = h3.en_lineas(pal[:N + 50])
        for k, (_, L, pgs) in enumerate(pe.ventanas(pe.con_paginas(lin), N, 1)):
            filas.append({"tipo": "Lengua real", "texto": nombre, "ventana": k + 1,
                          "pares_repetidos_pagina_pct": round(pgb.pares_repetidos(list(zip(pgs, L))), 3)})
    for f in filas:
        print(f"{f['texto']:32} v{f['ventana']} {f['pares_repetidos_pagina_pct']:.2f}")
    with (pgb.RES / "prueba_pares_repetidos.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
