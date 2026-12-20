"""Extrae y translitera dos textos en hebreo medieval de la exportación de Sefaria.

  - Joseph Albo, Sefer ha-Ikkarim (1425; edición de I. Husik, 1929-1930): desde la «פתיחה» hasta
    el final, sin la cabecera de Sefaria ni los títulos «Chapter n».
  - Nissim de Gerona, Derashot ha-Ran (siglo XIV; texto de Wikisource hebrea): sin cabecera,
    etiquetas HTML ni referencias entre paréntesis (citas de folios, lecturas descartadas); de
    las correcciones entre corchetes se conserva el texto.

Las pruebas trabajan con letras latinas a-z, así que cada letra hebrea se escribe con una letra
latina fija. Las formas finales cuentan como la letra normal, se quitan los puntos vocálicos y de
cantilación, y las comillas de las abreviaturas (הקב"ה) se eliminan, uniendo la abreviatura. Solo
álef y áyin usan vocales latinas (a, o); la «x» se evita porque el lector común descarta palabras
que parecen números romanos.

Uso:  python3 -I analisis/preparar_hebreo_medieval.py <carpeta_proyecto>
"""
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"

LETRAS = {"א": "a", "ב": "b", "ג": "g", "ד": "d", "ה": "h", "ו": "w", "ז": "z", "ח": "j", "ט": "f",
          "י": "y", "כ": "k", "ך": "k", "ל": "l", "מ": "m", "ם": "m", "נ": "n", "ן": "n", "ס": "s",
          "ע": "o", "פ": "p", "ף": "p", "צ": "c", "ץ": "c", "ק": "q", "ר": "r", "ש": "v", "ת": "t"}


def transliterar(linea):
    linea = re.sub(r"[֑-ׇ]", "", unicodedata.normalize("NFD", linea))   # puntos y acentos
    linea = re.sub("[\"'׳״]", "", linea)                                 # abreviaturas
    linea = linea.replace("־", " ")                                           # maqaf
    return "".join(LETRAS.get(c, " " if not c.isspace() else c) for c in linea)


def albo():
    lineas = (REF / "sefaria_he_albo_ikkarim.txt").read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.strip() == "פתיחה")
    return [l for l in lineas[ini + 1:] if not re.search(r"[A-Za-z]", l)]


def ran():
    lineas = (REF / "sefaria_he_ran_derashot.txt").read_text(encoding="utf-8").splitlines()
    out = []
    for l in lineas[7:]:
        if re.fullmatch(r"\s*Chapter \d+\s*", l):
            continue
        l = re.sub(r"<[^>]+>", " ", l)
        l = re.sub(r"\([^)]*\)", " ", l)
        out.append(l.replace("[", "").replace("]", ""))
    return out


for nombre, f in (("albo_ikkarim_texto.txt", albo), ("ran_derashot_texto.txt", ran)):
    lineas = [transliterar(l) for l in f()]
    texto = "\n".join(re.sub(r" +", " ", l).strip() for l in lineas)
    (DER / nombre).write_text("*** START derivado\n" + texto + "\n*** END derivado\n", encoding="utf-8")
    pal = re.findall(r"[a-z]+", texto)
    print(nombre, len(pal), "palabras; empieza:", " ".join(pal[:6]))
