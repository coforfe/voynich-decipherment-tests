"""Extrae y translitera cuatro textos persas y chagatais de finales del s. XIII al s. XV (prueba 22).

Persa (Wikisource en persa, ed. de M. A. Forughi y de M. Qazvini y Q. Ghani):
  - Saadi, *Golestán* (1258, prosa con versos), prefacio y ocho capítulos. Del texto visible de cada página se quitan
    la barra de navegación (la página anterior y la flecha), las notas y la lista de notas.
  - Hafez, *Diván* (h. 1340-1390, gazales y otros poemas), solo los versos: las plantillas de dístico «{{ب|...|...}}»
    y de hemistiquio «{{م|...}}» de las páginas 110-515 del libro escaneado. Así se quedan fuera la introducción del
    editor, los títulos, las notas y los índices.
  Transliteración: el mismo esquema que el árabe (preparar_arabe_medieval.py), más ی→i y ک→k (formas persas de ي y ك)
  y ۀ→e. Las cuatro letras propias del persa se escriben como en los manuscritos medievales, que a menudo no las
  distinguían: پ→b, چ→j, ژ→z, گ→k. El separador de morfemas (ZWNJ) se quita y une la palabra, como se escribía
  entonces («میرود»).

Chagatai:
  - Sayf Sarayi, *Gulistan bit-Turki* (1391, adaptación del *Golestán*), ed. de N. Davron (Taskent, 1989; OCR de
    Internet Archive) en cirílico uzbeko. La edición está abreviada y adapta la ortografía al uzbeko moderno.
    Se toma desde el prólogo del autor hasta el final del *Gulistan*, sin el poema *Suhayl y Guldursun* que la
    edición añade. Se quitan el prefacio del editor, los encabezados en mayúsculas, las notas, los números de
    página y las marcas de agua del escaneo, y se unen las palabras cortadas a final de línea.
    Transliteración al alfabeto latino uzbeko: қ→q, ғ→g, ў→o, ҳ y х→h (sin «x»), ш→sh, ч→ch, ж→j, ё→yo, ю→yu,
    я→ya, ц→ts, й→y; ъ y ь se quitan.
  - Atayî, gazales (s. XV), ed. de K. Eraslan (OCR de Internet Archive), en transcripción turca. Solo el texto
    («METİN») hasta la traducción («TERCÜME»): se quitan las líneas de metro y las notas (llevan «:»), los números,
    los encabezados de página, las llamadas de nota y lo que el editor añadió entre corchetes. El signo de la ʿayn,
    que el OCR lee como una «c» suelta, se quita. Minúsculas con las reglas del turco y la «ı» sin punto como «q»,
    igual que en el turco anatolio.

Uso:  python3 -I analisis/preparar_persa_chagatai.py <carpeta_proyecto>
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"

# --- persa ---------------------------------------------------------------------------------------------------------
LETRAS = {}
for grupo, lat in (("اآأإءىی", "a"), ("وؤ", "u"), ("يئ", "i"), ("ع", "o"), ("هةۀ", "e"), ("بپ", "b"), ("تث", "t"),
                   ("جچ", "j"), ("ح", "h"), ("خ", "w"), ("دذ", "d"), ("ر", "r"), ("زژ", "z"), ("س", "s"),
                   ("ش", "c"), ("ص", "y"), ("ضظ", "p"), ("ط", "g"), ("غ", "v"), ("ف", "f"), ("ق", "q"),
                   ("كکگ", "k"), ("ل", "l"), ("م", "m"), ("ن", "n")):
    for c in grupo:
        LETRAS[c] = lat
LETRAS["ی"] = "i"           # ی persa = ي árabe (la «ى» final árabe sigue siendo «a»)
assert len(set(LETRAS.values())) == 25 and "x" not in LETRAS.values()


def persa(linea):
    linea = re.sub(r"[ً-ٰٟـ‌]", "", linea)      # harakat, tatweel y ZWNJ
    return re.sub(r" +", " ", "".join(LETRAS.get(c, " ") for c in linea)).strip()


def golestan():
    lineas = (REF / "ws_fa_golestan_saadi.txt").read_text(encoding="utf-8").splitlines()
    out = []
    for i, l in enumerate(lineas):
        if l.startswith("=== PÁGINA") or l.strip() == "←" or (i + 1 < len(lineas) and lineas[i + 1].strip() == "←"):
            continue
        out.append(l)
    return out


def hafez():
    src = (REF / "ws_fa_divan_hafez.txt").read_text(encoding="utf-8")
    out = []
    trozos = re.split(r"^=== PÁGINA (\d+):.*$", src, flags=re.M)
    for num, cuerpo in zip(trozos[1::2], trozos[2::2]):
        if not 110 <= int(num) <= 515:
            continue
        cuerpo = re.sub(r"<noinclude>.*?</noinclude>", " ", cuerpo, flags=re.S)
        cuerpo = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^>]*/>", " ", cuerpo, flags=re.S)
        for m in re.finditer(r"\{\{([بم])\|(.*?)\}\}", cuerpo):
            partes = [p for p in m.group(2).split("|") if "=" not in p]
            out.extend(re.sub(r"\{\{[^{}|]*\|?|\}\}|'''|''", " ", p) for p in partes)
    return out


# --- chagatai ------------------------------------------------------------------------------------------------------
CIR = {"а": "a", "б": "b", "в": "v", "г": "g", "ғ": "g", "д": "d", "е": "e", "ё": "yo", "ж": "j", "з": "z", "и": "i",
       "й": "y", "к": "k", "қ": "q", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
       "у": "u", "ў": "o", "ӱ": "o", "ф": "f", "х": "h", "ҳ": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh",
       "ъ": "", "ь": "", "э": "e", "ю": "yu", "я": "ya", "ы": "i", "і": "i"}


def sayfi():
    lineas = [l.strip() for l in (REF / "ia_chg_sayfi_saroyi_guliston.txt").read_text(encoding="utf-8").splitlines()]
    lineas = [l for l in lineas if l]
    ini = next(i for i, l in enumerate(lineas) if l.startswith("Илиқ ёз кунларинда"))
    fin = next(i for i, l in enumerate(lineas) if l.startswith("СУХАЙЛ ВА ГУЛДУРСУН"))
    texto = []
    for l in lineas[ini:fin]:
        if re.search(r"[A-Za-z$]", l) or re.fullmatch(r"[\d\s.,]+", l) or l.startswith("1 Асар айрим"):
            continue                                       # marcas de agua, números de página, nota del editor
        letras = re.sub(r"[^А-Яа-яЁёЎўҚқҒғҲҳӰӱ]", "", l)
        if len(letras) >= 2 and letras == letras.upper():
            continue                                       # encabezados en mayúsculas
        texto.append(l)
    t = "\n".join(texto)
    t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", t)            # palabras cortadas a final de línea
    t = t.lower()
    return ["".join(CIR.get(c, c if c in " \n" else " ") for c in l) for l in t.splitlines()]


def atayi():
    lineas = (REF / "ia_chg_atayi_gazelleri.txt").read_text(encoding="utf-8").splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.strip() == "M E T î N")
    fin = next(i for i in range(ini, len(lineas)) if lineas[i].strip() == "TERCÜME")
    out = []
    for l in lineas[ini + 1:fin]:
        if ":" in l or re.search(r"Metinde|şeklinde|okunmal|gereği|yazılmış|KEMAL ERASLAN|GAZELLERİ", l):
            continue
        l = re.sub(r"\[[^\]]*\]|\(\d+\)", " ", l)          # añadidos del editor y llamadas de nota
        l = re.sub(r"-i c ", "-i ", l)
        l = re.sub(r"(?<=\w) c (?=\w)", "", l)              # ʿayn leída como «c» suelta
        l = re.sub(r"[\d]+", " ", l)
        pal = re.findall(r"[^\W\d_]+", l)
        if len(pal) < 3:
            continue                                       # números romanos, restos de una o dos letras
        out.append(l.replace("I", "ı").replace("İ", "i").lower().replace("i̇", "i").replace("ı", "q"))
    return out


for nombre, f, conv in (("golestan_saadi_texto.txt", golestan, persa), ("hafez_divan_texto.txt", hafez, persa),
                        ("sayfi_gulistan_texto.txt", sayfi, None), ("atayi_gazeller_texto.txt", atayi, None)):
    lineas = [re.sub(r" +", " ", conv(l) if conv else l).strip() for l in f()]
    texto = "\n".join(l for l in lineas if l)
    (DER / nombre).write_text("*** START derivado\n" + texto + "\n*** END derivado\n", encoding="utf-8")
    pal = re.findall(r"[^\W\d_]+", texto)
    print(nombre, len(pal), "palabras; empieza:", " ".join(pal[:8]))
