"""Prueba 46: ¿UNA LENGUA MONOSILÁBICA CON TONOS ESCRITA CON UN ALFABETO? (idea «loca» C4)

Una vieja propuesta: el Voynich sería una lengua monosilábica y tonal (como el chino) escrita con un alfabeto inventado.
Cada «palabra» del Voynich sería una sílaba, con su inicial, su final y su tono en casillas fijas; eso explicaría las
palabras cortas y muy estructuradas, la entropía baja y las repeticiones. Se prueba con las *Analectas* de Confucio
(論語, chino clásico), pasadas a pinyin con su tono (pypinyin 0.56.0, con contexto de frase para los caracteres de varias
lecturas), una sílaba por palabra:

  Z1  sílaba + tono al final («xue2»);
  Z2  sílaba sin tono;
  Z3  tono al principio («2xue»);
  Z4  sílaba + tono, escrita con inicial, final y tono como tres signos (cada inicial y cada final del pinyin cuenta
      como un solo signo: «x+ue+2»), para acercar el tamaño del «alfabeto» al del Voynich.

Líneas como Voynich B, páginas de 25 líneas; 10.000 sílabas (las primeras de la obra, quitada la nota del transcriptor).
Tres cortes de línea distintos (réplicas).

Límite: el pinyin es la pronunciación del mandarín actual, no la del chino del siglo XV ni la del chino clásico; las
lenguas tonales de cualquier época tienen sílabas de forma parecida, pero las cifras exactas cambiarían.

Uso:  python3 -I analisis/prueba_chino_tonos.py <carpeta_proyecto>
"""
import csv
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "datos" / "raw" / "pypinyin" / "extraido"))
import escriba_cifrador as ec  # noqa: E402
from pypinyin import Style, pinyin  # noqa: E402

pcp, h3 = ec.pcp, ec.h3
RES = ROOT / "resultados"
SEED = 20261246
N = 10000
INI = "zh ch sh b p m f d t n l g k h j q x r z c s y w".split()


def silabas():
    t = (ROOT / "datos" / "raw" / "chino" / "pg23839.txt").read_text(encoding="utf-8")
    t = t[t.index("學而第一"):t.index("*** END OF")]
    frases = re.findall(r"[\u4e00-\u9fff]+", t)
    out = []
    for f in frases:
        out += [s[0] for s in pinyin(f, style=Style.TONE3, neutral_tone_with_five=True)]
    return [s for s in out if re.fullmatch(r"[a-zü]+[1-5]", s)]


def tres_signos(s):
    base, tono = s[:-1], s[-1]
    ini = next((i for i in INI if base.startswith(i)), "")
    fin = base[len(ini):]
    return (ini, fin, tono)


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    sil = silabas()[:N]
    print(f"{len(sil)} sílabas, {len(set(sil))} distintas con tono, {len({s[:-1] for s in sil})} sin tono")
    # Z4: cada inicial, cada final y cada tono, un solo signo (letras y signos arbitrarios, fijos)
    partes = sorted({p for s in sil for p in tres_signos(s) if p})
    SIG = dict(zip(partes, [chr(c) for c in range(0x0100, 0x0100 + len(partes))]))
    VAR = {"Z1": lambda s: s, "Z2": lambda s: s[:-1], "Z3": lambda s: s[-1] + s[:-1],
           "Z4": lambda s: "".join(SIG[p] for p in tres_signos(s) if p)}
    filas = []

    def anotar(tipo, variante, nombre, items):
        m = pcp.medir(items, rs_m)
        filas.append({"tipo": tipo, "variante": variante, "texto": nombre, **m})
        print(f"{nombre:28} voc={m['vocab']:5} L={m['long_media']:.2f} h2={m['h2']:.2f} rep={m['repes_por_mil']:5.1f} "
              f"vec={m['vecinos_razon']:.2f} ini={m['efecto_linea']:.2f} fin={m['efecto_final']:.2f} "
              f"oc={m['orden_controlado_bits']:+.3f} ct={m['contacto_bits']:+.3f} pr={m['pares_repetidos_pagina_pct']:.2f} "
              f"| cruce l={m['cruce_letras_bits']:+.3f} p={m['cruce_palabras_bits']:+.3f}", flush=True)

    for x in "BA":
        for k, its in enumerate(ec.voynich(x)):
            anotar("Voynich", "Voynich", f"Voynich {x} #{k + 1}", its)
    for i in range(3):
        for v, f in VAR.items():
            anotar("Chino clásico", v, f"{v} #{i + 1}", ec.items_de(h3.en_lineas([f(s) for s in sil])))
    print("signos por variante:", {v: len({c for s in sil for c in f(s)}) for v, f in VAR.items()})
    with (RES / "prueba_chino_tonos.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
