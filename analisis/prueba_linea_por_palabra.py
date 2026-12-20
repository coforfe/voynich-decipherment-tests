"""Prueba 38: CADA LÍNEA CIFRA UNA SOLA PALABRA DEL TEXTO LLANO (cifrado ultraverboso).

Si cada línea del Voynich escondiera una sola palabra (o dos) del texto llano, la línea sería una unidad por
construcción: el principio y el final de la línea vendrían del principio y del final de esa palabra (las
terminaciones latinas -us, -um, -is...), y entre una línea y la siguiente solo quedaría la dependencia, débil, entre
palabras seguidas. Con el escriba de las pruebas 32-34 (N3 + nulas copiadas), cada palabra llana (o pareja de
palabras) ocupa exactamente una línea:

  P1      una palabra por línea, con 40 % de nulas;
  P1-60   una palabra por línea, con 60 % de nulas (líneas más largas);
  P2      dos palabras por línea, con 40 % de nulas;
  P1-0    una palabra por línea, sin nulas (control: líneas muy cortas).

César y Dante, tres réplicas; 10.000 palabras con páginas de 25 líneas.

Uso:  python3 -I analisis/prueba_linea_por_palabra.py <carpeta_proyecto>
"""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pn, pe, h3 = ec.pcp, ec.pn, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261238
REPLICAS = 3
VARIANTES = {"P1": (1, 0.40), "P1-60": (1, 0.60), "P2": (2, 0.40), "P1-0": (1, 0.0)}

if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = pcp.medir(items, rs_m)
        m["palabras_por_linea"] = sum(len(L) for _, L in items) / len(items)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:36} ppl={m['palabras_por_linea']:4.1f} voc={m['vocab']:5} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} "
              f"oc={m['orden_controlado_bits']:+.3f} ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} "
              f"| cruce l={m['cruce_letras_bits']:+.3f} p={m['cruce_palabras_bits']:+.3f}", flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", its)
    reales = {n: (f, d) for n, f, d in pe.REALES}
    for v, nombre in enumerate(("Latín (César)", "Italiano antiguo (Dante)")):
        pal = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales[nombre])[:20000]) if w]
        for i in range(REPLICAS):
            for var, (k, p) in VARIANTES.items():
                rs = random.Random(SEED + 1000 * v + 10 * i)
                unidades = [pal[j:j + k] for j in range(0, len(pal), k)]
                lineas = ec.Escriba(rs, p_copia=p).cifrar(unidades, "una_linea")
                anotar("Línea por palabra", var, f"{var} · {nombre} #{i + 1}", ec.items_de(lineas))

    with (RES / "prueba_linea_por_palabra.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
