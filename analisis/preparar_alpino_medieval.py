"""Extrae el texto en lengua vernácula de tres ediciones del arco alpino (OCR de Internet Archive).

  - *Sermoni subalpini*: 22 sermones en piamontés antiguo (fines del s. XII o principios del XIII), ed. W. Foerster,
    «Galloitalische Predigten», *Romanische Studien* 4 (1879-80), pp. 1-36. Desde «Sermo de decimis» hasta el final
    del último sermón. La edición reproduce la «ſ» larga del manuscrito, que el OCR lee siempre como «f» («fo» por
    «ſo»): se deja así, como una convención de escritura (la «s» final sigue siendo «s»).
  - Conrad Justinger, *Berner Chronik* (alemánico de Berna, h. 1420), ed. G. Studer (1871). Desde «Cronicka der
    Stadt Bern» hasta las correcciones del editor, sin las crónicas latinas y anónimas de los apéndices. Se quitan
    las notas de variantes a pie de página (líneas con siglas de manuscritos: A., B., T., Sch., «...», ergänzt...).
  - Durich Chiampel, *Vn cudesch da Psalms* (romanche de la Baja Engadina, Basilea, 1562), ed. J. Ulrich (1906).
    Desde el prólogo original hasta el índice. Se quitan los títulos de página, los íncipits latinos de los salmos
    («Beatus vir ... &c.») y las indicaciones de melodía con títulos de canciones alemanas.

En los sermones y en la crónica hay citas y documentos en latín. Se separan frase a frase: cada palabra se marca
como latina o vernácula si es al menos 8 veces más frecuente (relativamente) en un léxico que en el otro, y la frase
se descarta si tiene más palabras latinas que vernáculas. Léxico latino: César, Descartes y la *Cronica de Berno*
latina del mismo volumen de Justinger. Léxicos vernáculos: los textos románicos o alemanes ya preparados. Para
comparar, en los dos léxicos se escribe «s»→«f», «v»→«u» y «j»→«i».

Se descartan también números de página, línea y folio, títulos de página y restos de OCR; se unen las palabras
partidas a final de línea. El texto conserva los errores de OCR.

Uso:  python3 -I analisis/preparar_alpino_medieval.py <carpeta_proyecto>
"""
import collections
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"


def pal(t):
    return re.findall(r"[a-zà-ÿ]+", t.lower())


def norm(w):
    return w.replace("s", "f").replace("v", "u").replace("j", "i")


def lineas(nombre):
    return (REF / nombre).read_text(encoding="utf-8").splitlines()


def tramo(ls, inicio, fin):
    i = next(k for k, l in enumerate(ls) if inicio in l)
    j = next(k for k in range(i + 1, len(ls)) if fin in ls[k])
    return ls[i:j]


# --------------------------------------------------------------- léxicos para separar el latín
JUST = lineas("ia_gsw_justinger_berner_chronik.txt")
LATIN = collections.Counter()
for f in ("pg218_latin_caesar.txt", "pg23306_latin_descartes.txt"):
    LATIN.update(norm(w) for w in pal((REF / f).read_text(encoding="utf-8", errors="ignore")))
LATIN.update(norm(w) for w in pal("\n".join(tramo(JUST, "Cronica de Berno.", "Anonyme $Stadtehronik."))))


def lexico(archivos):
    c = collections.Counter()
    for f in archivos:
        c.update(norm(w) for w in pal((DER / f).read_text(encoding="utf-8")))
    return c


ROMANCE = lexico(["lommatzsch_texto.txt", "peire_raimon_texto.txt", "muntaner_texto.txt", "curial_texto.txt",
                  "dante_texto.txt", "boccaccio_texto.txt", "ulrich_veneciano_texto.txt", "bonvesin_milanes_texto.txt"])
ALEMAN = lexico(["ackermann_texto.txt", "nibelunge_texto.txt"])


def sin_latin(texto, vern):
    nl, nv = sum(LATIN.values()), sum(vern.values())

    def lado(w):
        a, b = (LATIN[w] + 0.5) / nl, (vern[w] + 0.5) / nv
        return 1 if a > 8 * b and LATIN[w] >= 2 else -1 if b > 8 * a and vern[w] >= 2 else 0
    quedan, fuera = [], []
    for frase in re.split(r"(?<=[.?!])\s+", texto.replace("\n", " ")):
        v = [lado(norm(w)) for w in pal(frase)]
        (fuera if v.count(1) > v.count(-1) else quedan).append(frase)
    return " ".join(quedan), len(pal(" ".join(fuera)))


def basico(ls, quitar=()):
    out = []
    for l in ls:
        s = l.strip()
        if not s or not re.search(r"[a-zà-ÿ]{2}", s) or s.startswith("Digitized") or any(q in s for q in quitar):
            continue
        letras = re.sub(r"[^A-Za-zÀ-ÿ]", "", s)
        if len(letras) >= 4 and letras.upper() == letras:
            continue
        out.append(s)
    t = "\n".join(out)
    t = re.sub(r"\[\s*\d+\s*[rvT]?\s*\]", " ", t)          # folios y páginas del original
    t = re.sub(r"-\s*\n\s*", "", t)                          # palabras partidas
    t = re.sub(r"[\[\]]", "", t)                              # añadidos del editor: se conservan
    t = re.sub(r"ı(?=\d)|(?<=\d)ı", "", t).replace("ı", "i")  # el OCR lee a veces «1» o «i» como «ı»
    return re.sub(r"[0-9]+", " ", t)


# --------------------------------------------------------------- sermones subalpinos
RS4 = lineas("ia_pms_romanische_studien4.txt")
ser = tramo(RS4, "Sermo de decimis et primiciis", "Die Handschrift and deren")
ser = basico(ser, quitar=("Studien", "Ptudien", "Google"))
ser = re.sub(r"^.*?Decimas debetis", "Decimas debetis", ser, flags=re.S)   # quita el rótulo «L Sermo de decimis»
sermones, fuera_s = sin_latin(ser, ROMANCE)

# --------------------------------------------------------------- Justinger
SIGLA = re.compile(r"(?:\b(?:A|B|C|D|M|T|W|St|Sp|Sch|Bl|Tsch|Cod|Hdschr|Handschr)\.|\bABC|«|»|ergänzt|fehlt|\blies\b|\bst\.)")
jus, nota = [], False
for l in tramo(JUST, "Oronicka der Stadt Bern.", "Berichtigungen und Zusätze."):
    s = l.strip()
    marcas = len(SIGLA.findall(s))
    if marcas >= 2 or (marcas >= 1 and re.match(r"\d+\s*\.?\s", s)):
        nota = True
    elif nota and not re.search(r"[a-zäöüß]{3}", s):     # fin del bloque de notas: restos de página
        nota = False
    if not nota:
        jus.append(l)
jus = basico(jus, quitar=("Oronicka der Stadt",))
justinger, fuera_j = sin_latin(jus, ALEMAN)

# --------------------------------------------------------------- Chiampel
ALEM = re.compile(r"\b(?:und|der|die|das|ist|unser|gott|herr|mit|ich|ein|selbst|spricht|sun|dich|mein|wir)\b", re.I)
chi = []
for l in tramo(lineas("ia_roh_chiampel_psalter.txt"), "[1] Vn cudesch da", "[26] Aqui uain huossa"):
    s = l.strip()
    if "&c" in s or "Psalter" in s or "H. C." in s or len(ALEM.findall(s)) >= 2 or \
            (ALEM.search(s) and re.match(r"S'?chiaunta|S'poa", s)):
        continue
    chi.append(l)
chiampel = basico(chi, quitar=("Google", "Ulrich"))

for salida, t, fuera in (("sermoni_piemontes_texto.txt", sermones, fuera_s),
                         ("justinger_bernes_texto.txt", justinger, fuera_j),
                         ("chiampel_romanche_texto.txt", chiampel, 0)):
    t = re.sub(r"[ \t]+", " ", t).strip()
    (DER / salida).write_text("*** START derivado\n" + t + "\n*** END derivado\n", encoding="utf-8")
    p = pal(t)
    print(f"{salida}: {len(p)} palabras (latín descartado: {fuera}); empieza: {' '.join(p[:8])}")
