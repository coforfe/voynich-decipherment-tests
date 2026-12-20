"""Extrae el texto en turco anatolio antiguo de tres fuentes (Wikisource en turco e Internet Archive).

  - *Kitâb-ı Dedem Korkut* (manuscrito de Dresde, copia del s. XVI de relatos compuestos h. s. XV), transcripción
    de Wikisource. Solo los 12 relatos: sin la página «Giriş» (notas árabes y persas de las guardas e introducción)
    ni la última página. Se quitan la cabecera de navegación y las marcas de página.
  - Ahmedî, *İskendernâme* (h. 1390), dísticos 1-700 de Wikisource. Se quitan los números de dístico.
  - Süleyman Çelebi, *Vesîletü'n-necât* o *Mevlid* (1409), ed. F. K. Timurtaş (MEB, 1990; OCR de Internet Archive).
    Solo el «texto antiguo y original» (no la versión posterior que la edición añade después). Se conservan solo los
    dísticos: bloques de dos líneas que empiezan por mayúscula, sin dos puntos ni guion final. Así se quedan fuera
    los títulos (en turco moderno), la traducción moderna de las aleyas y los hadices, las notas y el glosario.

Las dos obras en verso se juntan en una sola muestra de 1390-1409.

Escritura: se pasa a minúsculas con las reglas del turco («I»→«ı», «İ»→«i») y la «ı» sin punto se escribe «q»,
una letra que el turco no usa, para no confundirla con la «i». El resto de las letras con signos («ş», «ç», «ğ»,
«ö», «ü», «ñ», «â»...) pierden el signo al leer los textos, como en las demás lenguas. El texto del *Mevlid* conserva
errores de OCR.

Uso:  python3 -I analisis/preparar_turco_anatolio.py <carpeta_proyecto>
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"


def minusculas_turco(t):
    return t.replace("I", "ı").replace("İ", "i").lower().replace("i̇", "i").replace("ı", "q")


class Texto(HTMLParser):
    """Texto visible de una página de Wikisource sin cabecera, sin marcas de página y sin notas."""

    SALTAR = ("ws-noexport", "headertemplate", "pagenum", "reference", "mw-references")

    def __init__(self):
        super().__init__()
        self.partes, self.pila, self.saltando = [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("br", "p", "div"):
            self.partes.append("\n")
        if tag in ("br", "link", "meta", "img", "wbr", "hr"):
            return
        salta = self.saltando or tag in ("style", "script", "sup") or any(
            s in (a.get("class") or "") for s in self.SALTAR) or a.get("id") == "headerContainer"
        self.pila.append(bool(salta) and not self.saltando)
        if salta and not self.saltando:
            self.saltando = 1
        elif self.saltando:
            self.saltando += 1

    def handle_endtag(self, tag):
        if tag in ("br", "link", "meta", "img", "wbr", "hr") or not self.pila:
            return
        self.pila.pop()
        if self.saltando:
            self.saltando -= 1

    def handle_data(self, data):
        if not self.saltando:
            self.partes.append(data)


def paginas(nombre):
    t = (REF / nombre).read_text(encoding="utf-8")
    trozos = re.split(r"<!-- PAGINA (\d+): [^\n]*-->\n", t)
    return {int(trozos[i]): trozos[i + 1] for i in range(1, len(trozos), 2)}


def visible(html):
    p = Texto()
    p.feed(html)
    return "".join(p.partes)


# --------------------------------------------------------------- Dede Korkut: relatos 1-12 (páginas 2-13)
DK = paginas("ws_ota_dede_korkut_dresde.html")
dk = "\n".join(visible(DK[i]) for i in range(2, 14))
dk = minusculas_turco(dk)

# --------------------------------------------------------------- İskendernâme: dísticos 1-700 (páginas 2-8)
IS = paginas("ws_ota_ahmedi_iskendername_1_700.html")
isk = "\n".join(visible(IS[i]) for i in range(2, 9))
isk = re.sub(r"(?m)^\s*\d+\.\s*", "", isk)

# --------------------------------------------------------------- Mevlid: solo los dísticos del texto antiguo
ls = (REF / "ia_ota_timurtas_mevlid.txt").read_text(encoding="utf-8").splitlines()
i0 = next(k for k, l in enumerate(ls) if l.startswith("BU, PEYGAMBERİN - ONA SELÂM"))
i1 = next(k for k, l in enumerate(ls) if l.strip() == "(Yeni ve değişik metin)")
bloques, actual = [], []
for l in ls[i0:i1] + [""]:
    if l.strip():
        actual.append(l.strip())
    elif actual:
        bloques.append(actual)
        actual = []


def es_verso(l):
    s = re.sub(r"^\d+\s+", "", l)
    letras = [c for c in s if c.isalpha()]
    return (bool(letras) and letras[0].isupper() and s[0].isalpha() and any(c.islower() for c in letras)
            and ":" not in l and not l.endswith("-") and "“" not in l and '"' not in l and len(l) < 60
            and not re.fullmatch(r"[A-ZÇĞİÖŞÜÂÎÛ ]+\d*", l))


mev = [l for b in bloques if len(b) == 2 and all(es_verso(l) for l in b) for l in b]
mev = "\n".join(re.sub(r"^\d+\s+", "", l) for l in mev)

verso = minusculas_turco(isk + "\n" + mev)

DER.mkdir(exist_ok=True)
for nombre, t in (("dede_korkut_texto.txt", dk), ("turco_verso_texto.txt", verso)):
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t).strip() + "\n"
    (DER / nombre).write_text("*** START derivado\n" + t + "*** END derivado\n", encoding="utf-8")
    n = len(re.findall(r"[^\W\d_]+", t))
    print(nombre, n, "palabras")
print("Mevlid:", len(re.findall(r"[^\W\d_]+", mev)), "palabras en", len(mev.splitlines()), "versos;",
      "İskendernâme:", len(re.findall(r"[^\W\d_]+", isk)), "palabras")
