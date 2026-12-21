"""Prueba 77: EL DICCIONARIO ESTRICTO EN TODAS LAS LENGUAS DEL DESCIFRADO VERBOSO.

En el descifrado verboso (hipótesis 2 y pruebas 8-15), una palabra descifrada cuenta como acierto si está en el
diccionario de la lengua, que era el conjunto de TODAS las palabras del texto de entrenamiento, aunque aparecieran una
sola vez. En textos de OCR eso incluye restos que no son palabras. Las pruebas 14, 15 y 22 repitieron el recuento con un
diccionario estricto (solo palabras vistas al menos dos veces) en alemánico, romanche, turco, persa y chagatai. Aquí se
completa con las diez lenguas que faltaban (latín, italiano, alemán, alemán medieval, occitano, italiano medieval,
hebreo, árabe, catalán y norte de Italia), con el mismo script sin cambios
(`prueba_alpino_diccionario_estricto.py . <lengua>`, tres semillas, ejecutado antes de este resumen), y se resumen las
quince lenguas.

Para cada lengua, semilla y diccionario: aciertos (%) del control cifrado, de Voynich A y B y de los ocho textos sin
significado (cuatro Voynich falsos de Markov y cuatro autocopias G4). Exceso = Voynich − el mejor de los ocho. El
Voynich «supera» a los textos sin significado en una lengua si lo hace en las tres semillas.

Uso:  python3 -I analisis/prueba_diccionario_estricto_todas.py <carpeta_proyecto>
"""
import collections
import csv
import statistics
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
ARCHIVOS = ["prueba_alpino_diccionario_estricto.csv", "prueba_diccionario_estricto_turco_anatolio.csv",
            "prueba_diccionario_estricto_persa_medieval-chagatai.csv"]
NUEVAS = ["latín", "italiano", "alemán", "alemán_medieval", "occitano_medieval", "italiano_medieval", "hebreo_medieval",
          "arabe_medieval", "catalan_medieval", "norte_italia_medieval"]


def main():
    filas = []
    for f in ARCHIVOS + [f"prueba_diccionario_estricto_{x}.csv" for x in NUEVAS]:
        filas += list(csv.DictReader((RES / f).open(encoding="utf-8")))
    datos = collections.defaultdict(dict)       # (lengua, semilla) -> texto -> fila
    for r in filas:
        datos[(r["lengua"], r["semilla"])][r["texto"]] = r
    salida = []
    for lengua in dict.fromkeys(r["lengua"] for r in filas):
        for dic in ("todas", "estricto"):
            col = f"pct_dicc_{dic}"
            por_sem = []
            for (lg, sem), t in datos.items():
                if lg != lengua:
                    continue
                nulos = [float(v[col]) for k, v in t.items() if k.startswith(("Voynich falso", "Autocopia"))]
                por_sem.append({"control": float(t["Control: texto real cifrado"][col]), "A": float(t["Voynich A"][col]),
                                "B": float(t["Voynich B"][col]), "mejor_nulo": max(nulos), "nulo_medio": statistics.mean(nulos)})
            fila = {"lengua": lengua, "diccionario": dic, "semillas": len(por_sem),
                    "nueva_en_esta_prueba": lengua in NUEVAS}
            for k in ("control", "A", "B", "mejor_nulo", "nulo_medio"):
                fila[f"{k}_media"] = statistics.mean(s[k] for s in por_sem)
            for x in "AB":
                ex = [s[x] - s["mejor_nulo"] for s in por_sem]
                fila[f"exceso_{x}_min"], fila[f"exceso_{x}_max"] = min(ex), max(ex)
                fila[f"{x}_supera_en"] = sum(e > 0 for e in ex)
            fila["veredicto"] = ("el Voynich supera a los textos sin significado en todas las semillas"
                                 if fila["A_supera_en"] == len(por_sem) or fila["B_supera_en"] == len(por_sem)
                                 else "el Voynich no supera a los textos sin significado")
            salida.append(fila)
            print(f"77 {lengua:22} {dic:9} control {fila['control_media']:5.1f}  A {fila['A_media']:5.1f}  B {fila['B_media']:5.1f}  "
                  f"mejor nulo {fila['mejor_nulo_media']:5.1f}  exceso A {fila['exceso_A_min']:+5.1f}..{fila['exceso_A_max']:+5.1f} "
                  f"B {fila['exceso_B_min']:+5.1f}..{fila['exceso_B_max']:+5.1f}  ({fila['A_supera_en']}/{fila['B_supera_en']} de {len(por_sem)})",
                  flush=True)
    with (RES / "prueba_diccionario_estricto_todas.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(salida[0]))
        wr.writeheader()
        wr.writerows(salida)


if __name__ == "__main__":
    main()
    print("FIN")
