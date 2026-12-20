"""Extrae el texto dialectal de dos ediciones del norte de Italia (OCR de Internet Archive).

  - J. Ulrich (ed.), *Trattati religiosi e Libro de li exempli in antico dialetto veneziano* (Bolonia, 1891):
    sermones y ejemplos en veneciano antiguo (manuscrito de fines del s. XIII o principios del XIV).
    Se toma desde el primer sermón («Fradeli Karissimi») hasta el glosario del editor.
  - Bonvesin da la Riva, *Il libro delle tre scritture* y *Il volgare delle vanità* (milanés antiguo, verso,
    h. 1270-1300), ed. V. De Bartholomaeis (Roma, 1901). Desde «In nome de Yesu Cristo» hasta las notas, sin la
    «Scrittura rossa», la única parte con un aparato de variantes a pie de página mezclado con el texto.

Se descartan la introducción, las erratas, las notas, el glosario y el índice de los editores, los números de
página, de verso y de línea, los títulos de página en mayúsculas, las referencias a folios del manuscrito
(«c. 21 a.») y las cifras; se unen las palabras partidas a final de línea. Convenciones de Ulrich: lo que va
entre ( ) es texto que el editor suprime (se quita) y lo que va entre [ ] es texto que añade (se conserva).
El OCR suele leer la «ç» como «9», «^» o «(,»: se restituye como «ç».

La tercera edición descargada (Novati, *Navigatio Sancti Brendani* en veneciano antiguo, 1892) no se usa: el OCR
confunde la «ſ» larga con «f» y «st» con «ll»/«lt» de forma irregular, lo que crearía palabras casi iguales falsas.

Uso:  python3 -I analisis/preparar_norte_italia_medieval.py <carpeta_proyecto>
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"


def tramo(nombre, inicio, fin):
    lineas = (REF / nombre).read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lineas) if inicio in l)
    j = next(k for k in range(i, len(lineas)) if lineas[k].strip().startswith(fin))
    return lineas[i:j]


def sin_tramo(lineas, desde, hasta):
    i = next(k for k, l in enumerate(lineas) if desde in l)
    j = next(k for k in range(i, len(lineas)) if hasta in lineas[k])
    return lineas[:i] + lineas[j:]


def limpiar(lineas, ulrich):
    out = []
    for l in lineas:
        s = l.strip()
        if not s or re.fullmatch(r"[\W\dIVXLCivxlc]*", s):            # números de página, restos de OCR
            continue
        letras = re.sub(r"[^A-Za-zÀ-ÿ]", "", s)
        if len(letras) >= 4 and letras.upper() == letras:               # títulos de página / de sección
            continue
        if s.startswith(("Cod.", "Digitized", "Varianti")):
            continue
        out.append(s)
    t = "\n".join(out)
    t = re.sub(r"-\s*\n\s*", "", t)                                      # palabras partidas
    t = re.sub(r"\(\s*,\s*['\"]?\s*|<\s*[;,]\s*|\(\s*;\s*", "ç", t)       # «ç» leída como «(,», «<;», «(;»
    t = re.sub(r"(?<=[A-Za-zÀ-ÿ])[9^](?=[A-Za-zÀ-ÿ])|(?<![\wÀ-ÿ])[9^](?=[aeiouàèéìòóù])", "ç", t)
    t = re.sub(r"\b[ec]\.\s*\d+\s*[ab]\.", " ", t)                     # folios del manuscrito
    if ulrich:
        t = re.sub(r"\([^()\n]*\)", "", t)                              # supresiones del editor
    t = re.sub(r"[\[\]()]", "", t)
    t = re.sub(r"[0-9]+", " ", t)
    return t


for salida, fuente, ini, fin, ulr in (
        ("ulrich_veneciano_texto.txt", "ia_vec_ulrich_trattati.txt", "Fradeli  Karissimi", "GLOSSARIO", True),
        ("bonvesin_milanes_texto.txt", "ia_lmo_bonvesin_tre_scritture.txt", "In  nome  de  Vesu", "NOTE", False)):
    lineas = tramo(fuente, ini, fin)
    if not ulr:
        lineas = sin_tramo(lineas, "DE  LA  SCRIGIURA  ROSSA.", "LA  SCRITTURA  DORATA.")
    t = limpiar(lineas, ulr)
    lineas = [re.sub(r"[ \t]+", " ", l).strip() for l in t.splitlines()]
    t = "\n".join(l for l in lineas if l)
    (DER / salida).write_text("*** START derivado\n" + t + "\n*** END derivado\n", encoding="utf-8")
    pal = re.findall(r"[^\W\d_]+", t.lower())
    print(salida, len(pal), "palabras; empieza:", " ".join(pal[:8]))
