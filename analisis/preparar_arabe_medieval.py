"""Extrae y translitera dos textos en árabe medieval del corpus OpenITI.

  - Ibn Battuta, Rihla (dictada en 1355, Fez; prosa narrativa), versión Shamela0011769 (ed. de la
    Academia del Reino de Marruecos, Rabat).
  - Ibn al-Baytar, al-Jami' li-mufradat al-adwiya wa-l-aghdhiya (h. 1240, andalusí; diccionario
    de plantas medicinales, remedios y alimentos), versión JK009278 (Dar al-Kutub al-'Ilmiyya,
    Beirut, 2001).

OpenITI ya quitó las introducciones, notas e índices de los editores (operación «Clean», 2023).
En Ibn Battuta se quitan además los capítulos modernos con su resumen y los títulos entre corchetes
del editor; en Ibn al-Baytar, los títulos de sección del editor. Después se descarta la cabecera
#META# y todo lo que no sea letra árabe (marcas de página «PageV..», hitos «ms..», «~~», «#», «|»,
cifras, puntuación), se quita el tatweel y se translitera cada letra a una letra latina fija:

  vocales largas y similares: ا آ أ إ ء ى → a, و ؤ → u, ي ئ → i, ع → o, ه ة → e
  consonantes: ب b, ت ث t, ج j, ح h, خ w, د ذ d, ر r, ز z, س s, ش c, ص y, ض ظ p, ط g, غ v, ف f,
               ق q, ك k, ل l, م m, ن n

Se unen tres pares de consonantes interdentales con sus oclusivas (ث→ت, ذ→د, ظ→ض), como en el árabe
hablado del Magreb, para que quepan en 25 letras latinas sin usar la «x» (el lector común descarta
palabras con aspecto de número romano). Las letras persas (گ, پ…) cortan la palabra.

Uso:  python3 -I analisis/preparar_arabe_medieval.py <carpeta_proyecto>
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"

LETRAS = {}
for grupo, lat in (("اآأإءى", "a"), ("وؤ", "u"), ("يئ", "i"), ("ع", "o"), ("هة", "e"), ("ب", "b"), ("تث", "t"),
                   ("ج", "j"), ("ح", "h"), ("خ", "w"), ("دذ", "d"), ("ر", "r"), ("ز", "z"), ("س", "s"),
                   ("ش", "c"), ("ص", "y"), ("ضظ", "p"), ("ط", "g"), ("غ", "v"), ("ف", "f"), ("ق", "q"),
                   ("ك", "k"), ("ل", "l"), ("م", "m"), ("ن", "n")):
    for c in grupo:
        LETRAS[c] = lat
assert len(set(LETRAS.values())) == 25 and "x" not in LETRAS.values()


def transliterar(linea):
    linea = re.sub(r"[ً-ٰٟـ]", "", linea)      # harakat y tatweel
    return "".join(LETRAS.get(c, " ") for c in linea)


def cuerpo(nombre):
    t = (REF / nombre).read_text(encoding="utf-8")
    return t[t.index("#META#Header#End#") + len("#META#Header#End#"):].splitlines()


def battuta():
    """Quita los capítulos modernos («### | الفصل…») y el resumen del editor que los sigue hasta la
    siguiente marca de página, y los títulos añadidos por el editor entre corchetes."""
    out, resumen = [], False
    for l in cuerpo("openiti_ar_ibnbattuta_rihla.txt"):
        if l.startswith("### | "):
            resumen = True
            continue
        if resumen and (l.startswith("# PageV") or l.startswith("### ||")):
            resumen = False
        if resumen:
            continue
        out.append(re.sub(r"\[[^\]]*\]", " ", l))
    return out


def baytar():
    """Quita los títulos de sección del editor («# | 1 ( حرف الألف ) 1»)."""
    return [l for l in cuerpo("openiti_ar_ibnbaytar_jami.txt") if not re.match(r"#\s*\|\s*\d+\s*\(", l)]


for nombre, f in (("ibnbattuta_rihla_texto.txt", battuta), ("ibnbaytar_jami_texto.txt", baytar)):
    lineas = [re.sub(r" +", " ", transliterar(l)).strip() for l in f()]
    texto = "\n".join(l for l in lineas if l)
    (DER / nombre).write_text("*** START derivado\n" + texto + "\n*** END derivado\n", encoding="utf-8")
    pal = re.findall(r"[a-z]+", texto)
    print(nombre, len(pal), "palabras; empieza:", " ".join(pal[:6]))
