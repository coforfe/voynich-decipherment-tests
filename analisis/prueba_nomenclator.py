"""Prueba 41: NOMENCLÁTOR CON PALABRAS DE CASILLAS.

Los nomencládores de la época sustituían palabras enteras por códigos. La prueba 4 probó códigos de palabra sin
estructura. Aquí cada palabra del texto llano (César, Dante) recibe un código inventado con una gramática de casillas
genérica (no la del Voynich): inicio opcional + una a tres sílabas (consonante + vocal) + final opcional, más corto
cuanto más frecuente es la palabra; y cada palabra tiene de una a tres variantes que solo cambian el final (homófonos
que el escriba elige al azar). Variantes:

  K1  un código por palabra, sin variantes;
  K3  hasta tres variantes por palabra (cambia el final);
  K3L K3, pero el escriba elige, entre las variantes, una cuyo final «encaje» con el principio del código siguiente
      según una tabla fija y arbitraria (cada signo inicial admite tres finales): letras de contacto creadas por la
      elección de homófonos, sin cambiar el texto.

Líneas como Voynich B, páginas de 25 líneas; tres réplicas (claves distintas); 10.000 palabras.

Uso:  python3 -I analisis/prueba_nomenclator.py <carpeta_proyecto>
"""
import collections
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pn, pe, h3 = ec.pcp, ec.pn, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261241
REPLICAS = 3
INICIO = ["", "", "", "b", "g", "v", "h"]
CONS = list("ktpfdlrsnm")
VOC = list("aoeiy")
FINAL = ["", "n", "r", "l", "s", "m", "in", "y"]


def diccionario(pal, rs, variantes):
    frec = [w for w, _ in collections.Counter(pal).most_common()]
    usados, dic = set(), {}
    for rango, w in enumerate(frec):
        sil = 1 if rango < 30 else 2 if rango < 600 else 3
        while True:
            raiz = rs.choice(INICIO) + "".join(rs.choice(CONS) + rs.choice(VOC) for _ in range(sil))
            if raiz not in usados:
                usados.add(raiz)
                break
        fines = rs.sample(FINAL, rs.randint(1, variantes))
        dic[w] = [raiz + f for f in fines]
    return dic


def cifrar(pal, dic, rs, encaje):
    out = []
    for j, w in enumerate(pal):
        cand = dic[w]
        if encaje and j + 1 < len(pal):
            sig = dic[pal[j + 1]][0][0]
            pref = [c for c in cand if c[-1] in ENLACE.get(sig, "")]
            if pref:
                cand = pref
        out.append(rs.choice(cand))
    return out


ENLACE = {}      # se rellena con una regla fija y arbitraria: cada signo inicial «prefiere» tres finales

if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = pcp.medir(items, rs_m)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:36} voc={m['vocab']:5} L={m['long_media']:.2f} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} "
              f"oc={m['orden_controlado_bits']:+.3f} ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} "
              f"| cruce l={m['cruce_letras_bits']:+.3f} p={m['cruce_palabras_bits']:+.3f}", flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", its)
    reales = {n: (f, d) for n, f, d in pe.REALES}
    for v, nombre in enumerate(("Latín (César)", "Italiano antiguo (Dante)")):
        pal = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales[nombre])[:10400]) if w]
        for i in range(REPLICAS):
            for var, (nv, enc) in {"K1": (1, False), "K3": (3, False), "K3L": (3, True)}.items():
                rs = random.Random(SEED + 1000 * v + 10 * i)
                ENLACE.clear()
                fin_signos = sorted({f[-1] for f in FINAL if f} | set(VOC))
                for c in set(INICIO[3:]) | set(CONS):
                    ENLACE[c] = "".join(rs.sample(fin_signos, 3))
                dic = diccionario(pal, rs, nv)
                anotar("Nomenclátor", var, f"{var} · {nombre} #{i + 1}", ec.items_de(h3.en_lineas(cifrar(pal, dic, rs, enc))))

    with (RES / "prueba_nomenclator.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
