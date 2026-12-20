"""Extrae el texto medieval de cuatro ediciones en occitano antiguo e italiano del siglo XIV.

  - Peire Raimon de Toulouse (Anglade, 1920; Gutenberg 9053): solo los versos occitanos (líneas
    sangradas con 4 espacios) desde la pieza I hasta los apéndices, sin la traducción francesa,
    las notas ni los números de verso.
  - Provenzalisches Liederbuch (Lommatzsch, 1917; OCR de Internet Archive): antología de
    trovadores (h. 1100-1290) desde «Lieder der Troubadours» hasta la sección de Dante. Se
    eliminan las glosas a pie de página en alemán (líneas con palabras alemanas o con dos o más
    cifras), los números de verso y de estrofa y las llamadas a nota (^, cifras). Al ser OCR,
    quedan errores de lectura (p. ej. «uii» por «un»).
  - Dante, Divina Commedia (Gutenberg 1012; h. 1306-1321, florentino): todos los versos, sin
    los títulos de canto.
  - Boccaccio, Trattatello y comienzo del Comento (Guerri, 1918; Gutenberg 21424; h. 1351-1373,
    prosa florentina): sin títulos, sin la «Avvertenza» del editor y sin las citas latinas en
    cursiva (_..._).

Los archivos resultantes conservan las marcas «*** START / *** END» para que los lea
`hipotesis_sin_significado.leer_texto`.

Uso:  python3 -I analisis/preparar_romance_medieval.py <carpeta_proyecto>
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"


def leer(nombre):
    return (REF / nombre).read_text(encoding="utf-8").replace("\r", "").splitlines()


def peire_raimon():
    lineas = leer("pg9053_oc_peire_raimon.txt")
    ini = next(i for i, l in enumerate(lineas) if l.startswith("I [No. 1 de Bartsch]"))
    fin = next(i for i, l in enumerate(lineas) if l.strip() == "APPENDICES")
    out = []
    for l in lineas[ini:fin]:
        if re.match(r"^    \S", l):
            out.append(re.sub(r"\s+\d+\s*$", "", l).replace("_", ""))
    return out


ALEMAN = set("""der die und ist nicht ein eine einen einem von zu mit sich auf wir ich wird werden
nach auch wie bei dass daß oder seine seiner hat haben war zum zur im vgl herr herrin gibt über
für dort nur nie um biographie anm sehr schon noch wohl kann soll ihm ihn ihre ihren mich mir
dich dir uns euch welche welcher welches diese dieser dieses jetzt hier hin weg wenn denn sind
seite zeit liebe herz frau""".split())
NUM_ESTROFA = re.compile(r"^(I{1,3}|IV|VI{0,3}|IX|X|n|ni|in|m|lU|Ill|lll|ni\.|II\.)$")


def lommatzsch():
    lineas = leer("ia_oc_lommatzsch_liederbuch.txt")
    ini = next(i for i, l in enumerate(lineas) if i > 1300 and l.strip() == "Lieder  der  Troubadours")
    fin = next(i for i, l in enumerate(lineas) if i > ini and l.startswith("Die  Troubadours"))
    out = []
    for l in lineas[ini + 1:fin]:
        toks = l.split()
        if not toks:
            continue
        if sum(bool(re.search(r"\d", t)) for t in toks) >= 2:          # glosas: «1 Weise 2 Herr»
            continue
        if any(re.sub(r"[^\wäöüß]", "", t).lower() in ALEMAN for t in toks):
            continue
        if re.search(r"[äöüß]", l):                                    # el occitano no los usa
            continue
        if NUM_ESTROFA.match(toks[0]):
            toks = toks[1:]
        l = " ".join(toks)
        l = re.sub(r"[\^\d*•■]+", "", l)                               # llamadas y números de verso
        out.append(l)
    return out


def dante():
    lineas = leer("pg1012_it_dante_commedia.txt")
    ini = next(i for i, l in enumerate(lineas) if "Nel mezzo del cammin" in l)
    fin = next(i for i, l in enumerate(lineas) if l.startswith("*** END"))
    return [l for l in lineas[ini:fin] if "•" not in l and l.strip() not in ("PURGATORIO", "PARADISO")]


def boccaccio():
    lineas = leer("pg21424_it_boccaccio_comento1.txt")
    ini = next(i for i, l in enumerate(lineas) if l.startswith("Solone, il cui petto"))
    fin = next(i for i, l in enumerate(lineas) if l.strip() == "INDICE")
    out, saltar = [], False
    for l in lineas[ini:fin]:
        s = l.strip()
        if s == "AVVERTENZA":
            saltar = True
            continue
        if saltar and s == "I":
            saltar = False
        if saltar:
            continue
        if s and s == s.upper():                                       # títulos y numerales
            continue
        out.append(re.sub(r"\[\d+\]", "", l).replace("[", "").replace("]", ""))
    texto = "\n".join(out)
    texto = re.sub(r"_[^_]*_", " ", texto)                             # citas latinas en cursiva
    return texto.splitlines()


SALIDAS = (("peire_raimon_texto.txt", peire_raimon), ("lommatzsch_texto.txt", lommatzsch),
           ("dante_texto.txt", dante), ("boccaccio_texto.txt", boccaccio))
for nombre, f in SALIDAS:
    texto = "\n".join(f())
    (DER / nombre).write_text("*** START derivado\n" + texto + "\n*** END derivado\n", encoding="utf-8")
    print(nombre, len(re.findall(r"\w+", texto)), "palabras")
