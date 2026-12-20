"""Prueba 33: TEXTO LLANO DE ENTRADAS CORTAS.

En las pruebas 31 y 32 el texto llano sigue de una línea a otra, y algo cruza todavía el salto de línea en palabras
completas. Aquí el texto llano son los cinco manuscritos médicos de CREMMA (prueba 29), escritos como los dejó el
copista, con sus abreviaturas, pero quitando las marcas de abreviatura y con los signos especiales escritos con letras
(⁊ et, ꝑ per, ꝓ pro, ꝯ con, ꝰ us, ꝵ rum, ł uel, ꝗ qui, ꝙ quod, ℥ unc, ẜ s, ħ h; los demás se quitan). Los puntos del
copista cortan el texto en segmentos cortos (unas tres palabras: «Recipe salvie. rute. ana unc i.»), del tamaño de una
línea del cifrado.

Se cifra con el sistema de la prueba 32 (N3 + 40 % de nulas) y cuatro maneras de cortar las líneas:
  V0  libre: el texto seguido, la línea se cierra al llegar a su longitud (como en la prueba 32);
  V1  palabra: la línea solo se cierra entre palabras del texto llano;
  V2  segmento: cada segmento empieza en línea nueva (si no cabe, sigue en la siguiente);
  V3  un segmento por línea;
  V4  lista: un segmento por línea, con los segmentos barajados (elementos sin relación entre sí; control);
  V5  un segmento corto por línea: solo los segmentos de 12 letras o menos, en su orden, para que la línea cifrada
      tenga una longitud parecida a la del Voynich (los segmentos medios tienen unas 25 letras: V3 y V4 dan líneas de
      23-30 palabras);
  V6  como V5, con los segmentos cortos barajados;
  V7  como V6, pero sin nulas (solo N3): separa lo que cruza el salto por el texto llano de lo que cruza por las nulas
      copiadas de la línea de arriba. Sin nulas no hay letras para 6.000 palabras, así que se usan dos copias barajadas
      de los segmentos cortos (sirve para el cruce, no para las repeticiones).
Cinco réplicas (el cruce de palabras es ruidoso con pocas parejas de líneas). Medidas de las pruebas 17, 24, 27 y 31, en ventanas de 6.000 palabras (los segmentos cortos no dan para 10.000);
el Voynich se mide igual.

Uso:  python3 -I analisis/prueba_entradas_cortas.py <carpeta_proyecto>
"""
import csv
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pn = ec.pcp, ec.pn
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
CR = ROOT / "datos" / "raw" / "cremma" / "repo"
SEED = 20261233
REPLICAS = 5
N = 6000
ESPECIALES = {"⁊": "et", "ꝑ": "per", "ꝓ": "pro", "ꝯ": "con", "ꝰ": "us", "ꝵ": "rum", "ł": "uel", "ꝗ": "qui",
              "ꝙ": "quod", "℥": " unc ", "ẜ": "s", "ħ": "h", "ſ": "s", "đ": "d", "ᵈ": "d", "ᵖ": "p"}
CORTE = set(".:¶⁋")


def texto_medico():
    """Segmentos (listas de palabras a-z) de los manuscritos médicos, en orden."""
    reg = [r for r in csv.DictReader((CR / "data-registry.csv").open(encoding="utf-8")) if r["Type"] == "Medic."]
    segs, act = [], []
    for r in reg:
        for f in sorted((CR / r["Folder"]).glob("*.xml")):
            if "chocomufin" in f.name:
                continue
            s = f.read_text(encoding="utf-8")
            etiqueta = dict(re.findall(r'<OtherTag ID="([^"]*)"[^>]*LABEL="([^"]*)"', s))
            for b in re.finditer(r'<TextBlock([^>]*)>(.*?)</TextBlock>', s, re.S):
                z = re.search(r'TAGREFS="([^"]*)"', b.group(1))
                if z and etiqueta.get(z.group(1)) not in (None, "MainZone"):
                    continue
                for ln in re.finditer(r'<TextLine([^>]*)>(.*?)</TextLine>', b.group(2), re.S):
                    tp = re.search(r'TAGREFS="([^"]*)"', ln.group(1))
                    if tp and etiqueta.get(tp.group(1)) not in (None, "DefaultLine"):
                        continue
                    t = " ".join(re.findall(r'<String[^>]*CONTENT="([^"]*)"', ln.group(2)))
                    t = unicodedata.normalize("NFD", t.replace("&amp;", "&").lower())
                    limpio = ""
                    for c in t:
                        if unicodedata.category(c) == "Mn":
                            continue
                        if c in CORTE:
                            limpio += " | "
                        else:
                            limpio += ESPECIALES.get(c, c if ("a" <= c <= "z" or c.isspace()) else "")
                    for tok in limpio.split():
                        if tok == "|":
                            if act:
                                segs.append(act)
                            act = []
                        else:
                            w = pn.limpiar(tok)
                            if w:
                                act.append(w)
    if act:
        segs.append(act)
    return segs


if __name__ == "__main__":
    ec.h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    segs = texto_medico()
    largos = sorted(len(s) for s in segs)
    print(f"segmentos {len(segs)}, palabras {sum(largos)}, mediana {largos[len(largos) // 2]} palabras, "
          f"media {sum(largos) / len(largos):.1f}, letras por segmento {sum(len(''.join(s)) for s in segs) / len(segs):.1f}")
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = pcp.medir(items, rs_m)
        m["palabras_por_linea"] = sum(len(L) for _, L in items) / len(items)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:40} ppl={m['palabras_por_linea']:4.1f} voc={m['vocab']:5} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} "
              f"oc={m['orden_controlado_bits']:+.3f} ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} "
              f"| cruce l={m['cruce_letras_bits']:+.3f} p={m['cruce_palabras_bits']:+.3f}", flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x, N)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", its)
    VARS = [("V0", "libre", False), ("V1", "palabra", False), ("V2", "unidad", False), ("V3", "una_linea", False),
            ("V4", "una_linea", True), ("V5", "una_linea", False), ("V6", "una_linea", True),
            ("V7", "una_linea", True)]
    cortos = [sg for sg in segs if len("".join(sg)) <= 12]
    print(f"segmentos cortos {len(cortos)}, letras {sum(len(''.join(sg)) for sg in cortos)}")
    for i in range(REPLICAS):
        for var, modo, barajar in VARS:
            rs = random.Random(SEED + 10 * i + int(var[1]))
            u = list(cortos if var in ("V5", "V6", "V7") else segs)
            if var == "V7":
                u = u + u
            if barajar:
                rs.shuffle(u)
            if modo == "palabra":
                u = [[w for s in u for w in s]]
            lineas = ec.Escriba(rs, p_copia=0.0 if var == "V7" else 0.40).cifrar(u, modo)
            anotar("Entradas cortas", var, f"{var} {modo}{' barajado' if barajar else ''} #{i + 1}", ec.items_de(lineas, N))

    with (RES / "prueba_entradas_cortas.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
