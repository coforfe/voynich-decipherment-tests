"""Prueba 34: TRES GESTOS DEL ESCRIBA sobre el sistema de la prueba 32 (N3 + 40 % de nulas copiadas).

A la prueba 32 le faltaban el final de línea marcado, las letras de contacto sin diluir y la agrupación de palabras
parecidas. Se prueba un gesto para cada una (motor: escriba_cifrador.py):

  abreviar  la mitad de las veces, la última palabra de la línea se abrevia para no pasar del margen: pierde su último
            signo y lleva una marca de abreviatura (un signo fijo de la clave), como hacían los copistas latinos (en
            CREMMA, prueba 29, el final de línea está marcado: 0,16-0,21 frente a 0,08-0,11 con líneas recortadas);
  encaje    las nulas también obedecen a la autoclave: el escriba prueba hasta cuatro copias y se queda con la primera
            que empiece por un signo que la tabla vigente podría producir (la regla sale del cifrado, no del Voynich);
  local     las nulas se copian de las 8 palabras anteriores (no de las 300) y la mitad de las veces retocadas;
  todo      los tres a la vez.

César y Dante, tres réplicas; 10.000 palabras.

Uso:  python3 -I analisis/prueba_mecanismos_escriba.py <carpeta_proyecto>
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
SEED = 20261234
REPLICAS = 3
LOCAL = {"ventana": 8, "p_local": 0.0, "p_retoque": 0.5}
VARIANTES = {"base": {}, "abreviar": {"p_abrev": 0.5}, "encaje": {"encaje": 4}, "local": LOCAL,
             "todo": {"p_abrev": 0.5, "encaje": 4, **LOCAL}}

if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = pcp.medir(items, rs_m)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:40} voc={m['vocab']:5} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} vec={m['vecinos_razon']:.2f} "
              f"ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} oc={m['orden_controlado_bits']:+.3f} "
              f"ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} | cruce l={m['cruce_letras_bits']:+.3f} "
              f"p={m['cruce_palabras_bits']:+.3f}", flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", its)
    reales = {n: (f, d) for n, f, d in pe.REALES}
    for v, nombre in enumerate(("Latín (César)", "Italiano antiguo (Dante)")):
        pal = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales[nombre])[:9000]) if w]
        for i in range(REPLICAS):
            for var, kw in VARIANTES.items():
                rs = random.Random(SEED + 1000 * v + 10 * i)
                lineas = ec.Escriba(rs, **kw).cifrar([pal], "libre")
                anotar("Gestos del escriba", var, f"{var} · {nombre} #{i + 1}", ec.items_de(lineas))

    with (RES / "prueba_mecanismos_escriba.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
