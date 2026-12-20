"""Vídeo resumen de las 49 pruebas, narrado en inglés o en español con voz femenina.

Desde el 2026-12-20 el vídeo empieza con la introducción del usuario (`video/index.html`; en inglés, la copia
traducida `video/intro_en.html`) y lleva imágenes del manuscrito; esa parte está en `analisis/video_49.py`. Los
vídeos anteriores de quince pruebas (`voynich_15_*`) se conservan tal cual.

Genera, a partir de los resultados del proyecto, una diapositiva de 1920x1080 por apartado (con las figuras del informe
y una gráfica propia para la prueba 15), la narración frase a frase con la voz «Samantha» de macOS (`say`), los
subtítulos en inglés (.srt) y el montaje con ffmpeg (H.264 + AAC, subtítulos como pista aparte).

Los números de la narración salen de los mismos CSV que el informe o están copiados del informe en inglés ya
comprobado. No descarga nada ni usa imágenes del manuscrito.

Uso:  python3 -I analisis/generar_video.py <carpeta_proyecto> [en|es] [voz]
En inglés (por defecto, voz «Samantha») escribe video/voynich_15_tests_en.mp4, .srt, video/guion_voynich_15_tests_en.md
y las diapositivas en video/diapositivas/. En español (voz «Mónica») escribe video/voynich_15_pruebas_es.mp4, .srt,
video/guion_voynich_15_pruebas_es.md y las diapositivas en video/diapositivas_es/. Tarda unos 2 minutos por idioma.
Necesita macOS (`say`) y ffmpeg con libx264.
"""
import base64
import collections
import csv
import glob
import io
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

AQUI = Path(__file__).resolve().parent
SOLO_DIAP = "--diapositivas" in sys.argv     # dibuja las diapositivas y para, sin voz ni montaje
sys.argv = [a for a in sys.argv if a != "--diapositivas"]
ROOT = Path(sys.argv[1]).resolve()
L = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] in ("en", "es") else "en"
_resto = sys.argv[3:] if len(sys.argv) > 2 and sys.argv[2] in ("en", "es") else sys.argv[2:]
VOZ = _resto[0] if _resto else {"en": "Samantha", "es": "Mónica"}[L]
RES = ROOT / "resultados"
OUT = ROOT / "video"
DIAP = OUT / ("diapositivas_49" if L == "en" else "diapositivas_49_es")
TRAB = OUT / ("trabajo_49" if L == "en" else "trabajo_49_es")
NOMBRE = "voynich_49_tests_en" if L == "en" else "voynich_49_pruebas_es"
for d in (OUT, DIAP, TRAB):
    d.mkdir(exist_ok=True)

# ----------------------------------------------------------------------------------------- datos y figuras del informe
src = (AQUI / "generar_informes.py").read_text(encoding="utf-8")
G = {"__name__": "video", "__file__": str(AQUI / "generar_informes.py")}
sys.argv = ["x", str(ROOT)]
exec(compile(src[:src.index("def informe(")], "generar_informes.py", "exec"), G)
RC_INFORME = {k: v for k, v in plt.rcParams.items() if k not in ("backend",)}


def figura(nombre):
    with plt.rc_context(RC_INFORME):
        uri = G[nombre](L)
    return Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1]))).convert("RGB")


V3 = list(csv.DictReader((RES / "hipotesis_sin_significado.csv").open()))
# la prueba 3 se hizo con 23 lenguas; el persa y el chagatai (prueba 22) se añadieron después al final del CSV
reales = [r for r in V3 if r["tipo"] == "Lengua real" and not r["texto"].startswith(("Persa", "Chagatai"))]
ord_l = [float(r["orden_en_linea_bits"]) for r in reales]
voy = {r["texto"]: r for r in V3 if r["tipo"] == "Voynich"}
n_reales = len(reales)

# controles del descifrado en las lenguas medievales (palabras exactas del mejor resultado)
EUROPEAS = ["alemán_medieval", "occitano_medieval", "italiano_medieval", "catalan_medieval", "norte_italia_medieval",
            "aleman_alpino", "romanche_alpino"]
exactas = [G["mejor_verbosa"](Path(f))["exactas"] for lg in EUROPEAS
           for f in glob.glob(str(RES / f"hipotesis_verbosa_{lg}.csv")) + glob.glob(str(RES / f"hipotesis_verbosa_{lg}_semilla*.csv"))]

# prueba 15
tur = {r["texto"]: r for r in V3 if r["texto"].startswith("Turco")}
dede = tur["Turco anatolio (Dede Korkut, s. XV)"]
ac = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader((RES / "prueba_turco_aciertos.csv").open()):
    if r["diccionario"] != "todas":
        continue
    g = ("Control" if r["texto"].startswith("Control") else "Fake Voynich" if r["texto"].startswith("Voynich falso")
         else "Self-citation" if r["texto"].startswith("Autocopia") else r["texto"])
    for c in ("pct_3", "pct_4", "pct_5mas"):
        ac[g][c].append(float(r[c]))
v5 = ac["Voynich A"]["pct_5mas"] + ac["Voynich B"]["pct_5mas"]


def f1(x):
    return f"{x:.1f}"


def rng(v, d=1):
    a, b = min(v), max(v)
    return f"{a:.{d}f}" if f"{a:.{d}f}" == f"{b:.{d}f}" else f"{a:.{d}f} to {b:.{d}f}"


def es(x):
    """Número del texto inglés escrito a la española: coma decimal y signo menos tipográfico."""
    return x.replace(".", ",").replace("-", "−").replace(" to ", " a ")


# ----------------------------------------------------------------------------------------- gráfica de la prueba 15
def fig_turco():
    fig, ax = plt.subplots(figsize=(7, 4.4), dpi=150)
    grupos = ["Control", "Fake Voynich", "Self-citation", "Voynich A", "Voynich B"]
    etiq = grupos if L == "en" else ["Control", "Voynich falso", "Autocopia", "Voynich A", "Voynich B"]
    cols = ([("pct_3", "3 letters", "#9bb7d4"), ("pct_4", "4 letters", "#257de0"), ("pct_5mas", "5+ letters", "#f47230")]
            if L == "en" else
            [("pct_3", "3 letras", "#9bb7d4"), ("pct_4", "4 letras", "#257de0"), ("pct_5mas", "5 o más letras", "#f47230")])
    x = range(len(grupos))
    for j, (c, lab, col) in enumerate(cols):
        vals = [sum(ac[g][c]) / len(ac[g][c]) for g in grupos]
        ax.bar([i + (j - 1) * 0.26 for i in x], vals, width=0.25, color=col, label=lab)
    ax.set_xticks(list(x), etiq, fontsize=9)
    ax.set_ylabel("% of deciphered words found in the dictionary" if L == "en"
                  else "% de palabras descifradas que están en el diccionario")
    ax.legend(frameon=False)
    ax.grid(axis="y", color="#eeeeee")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return Image.open(buf).convert("RGB")


# ----------------------------------------------------------------------------------------- guion
NO, MAL, PARC, DATO = ("#e5484d", "#e5484d", "#f2a600", "#4da3ff")
SLIDES_EN = [
    dict(etiqueta="", titulo="The Voynich Manuscript", sub="Fifteen tests. No translation.",
         puntos=["A reproducible investigation, December 2026", "Narrated summary of the full report"],
         eva=True,
         voz=["The Voynich manuscript is a fifteenth-century book written in a script that no one has ever read.",
              "According to published radiocarbon studies, its vellum dates from between fourteen oh four and fourteen thirty-eight.",
              "Over fifteen tests, we asked a simple question: what kind of text is it?",
              "Every test came with controls, so that we knew what our methods could detect, and what they could not."]),
    dict(etiqueta="THE DATA", titulo="The whole text, transliterated",
         puntos=["Landini-Zandbergen transliteration (EVA), May 2025", "227 pages, 5,385 lines",
                 "34,774 words in paragraphs: 11,194 in «language A», 23,033 in «language B»", "No images of the manuscript were used"],
         eva=True,
         voz=["We worked with the complete Landini-Zandbergen transliteration, which writes each glyph with Latin letters.",
              "That gives almost thirty-five thousand words, split between the two dialects that Prescott Currier called language A and language B.",
              "The readable shapes you see are only a convention: a word like daiin means nothing by itself."]),
    dict(etiqueta="FIRST LOOK", titulo="It looks like a language… almost", fig="fig_zipf",
         puntos=["Word frequencies follow Zipf's law, like real languages",
                 "But letters are too predictable: 2.11 bits vs 3.04–3.32",
                 "The same word repeats immediately ~20× more often",
                 "Lines start differently: «p» begins 9.1% of first words, 0.5% elsewhere"],
         voz=["At first glance, the text behaves like a language: its word frequencies follow Zipf's law.",
              "But its letters are far too predictable.",
              "The entropy of letter pairs is about two point one bits, against three to three point three in Latin, Spanish and English.",
              "Its words are rigidly built, the same word is repeated immediately about twenty times more often than in real languages, and the first word of each line behaves differently from the rest."]),
    dict(etiqueta="TEST 1 OF 15", titulo="Simple substitution", veredicto=("Rejected", NO),
         puntos=["Our solver recovers enciphered Latin and Spanish: 99.8% and 100% of words",
                 "On the Voynich: 1.5% and 7.2% real words, short coincidences",
                 "Substitution cannot change letter predictability"],
         voz=["Test one: a simple substitution cipher, one symbol for each letter.",
              "Our solver recovers a Latin or Spanish text enciphered this way almost perfectly: ninety-nine point eight and one hundred percent of the words.",
              "On the Voynich it produces neither Latin nor Spanish.",
              "And it could not: a substitution keeps the predictability of the letters, so it can never turn a language into this text."]),
    dict(etiqueta="TEST 2 OF 15", titulo="A verbose cipher with homophones", veredicto=("Rejected", NO),
         puntos=["Each letter written as a group of 1–3 glyphs", "Breaks real texts enciphered this way",
                 "On the Voynich: no more words than a random «fake Voynich»", "Deciphered words are about 2 letters long"],
         voz=["Test two: a verbose cipher, where each letter is written as a group of one to three glyphs, and frequent letters have several alternatives.",
              "This idea would explain the low entropy, and our method breaks real texts enciphered this way.",
              "But on the Voynich it finds no more real words than on a fake Voynich: a meaningless text generated at random from its letters.",
              "The words it produces are about two letters long."]),
    dict(etiqueta="TEST 3 OF 15", titulo="Could it be meaningless?", fig="fig_prueba3", veredicto=("Best fit, not proven", PARC),
         puntos=[f"Word order within a line: {rng(ord_l, 2)} bits in {n_reales} real texts",
                 f"Voynich: {rng([float(r['orden_en_linea_bits']) for r in voy.values()], 3)} bits, like gibberish",
                 "Near-identical words cluster, as if copied and modified"],
         voz=["Test three asked whether the text could be meaningless.",
              "That cannot be proven, but every meaningful text shares one feature: the order of its words carries information.",
              f"In {n_reales} real texts, word order within a line carries between {rng(ord_l, 2).replace(' to ', ' and ')} bits.",
              "In the Voynich it carries nothing at all, exactly like gibberish generators.",
              "And near-identical words appear close together, as if a scribe were copying and modifying words already written.",
              "This became our best description, though not a proof."]),
    dict(etiqueta="TEST 4 OF 15", titulo="A syllabic code", veredicto=("Very unlikely", NO),
         puntos=["Each Voynich word = one syllable, with several forms", "Matches the vocabulary and erases word order",
                 "But almost never repeats a word: 0–0.4 per 1,000 vs 8.4–9.9"],
         voz=["Test four: maybe each Voynich word is a syllable, written with several alternative forms.",
              "Such a code matches the size of the vocabulary and erases word order, as in the Voynich.",
              "But it almost never repeats the same word immediately: zero to zero point four times per thousand words, against eight to ten in the manuscript."]),
    dict(etiqueta="TEST 5 OF 15", titulo="A copying machine", fig="fig_prueba5", veredicto=("Does not reproduce it", NO),
         puntos=["A scribe copies earlier words with small changes", "Invent more words, and the clustering disappears",
                 "The line-start effect never appears: 0.04–0.08 vs 0.29–0.37"],
         voz=["We then tried to build the Voynich with a copying machine: a scribe who copies earlier words with small changes.",
              "It reproduces the repeats and the clustering.",
              "But when the copier invents enough new words to match the Voynich's rich vocabulary, the clustering disappears.",
              "And no version reproduces the special behaviour of the first word of each line."]),
    dict(etiqueta="TEST 6 OF 15", titulo="Labels and drawings", veredicto=("Weak link", PARC),
         puntos=["Jar and root labels appear in their own page's text: 5.7% vs 4.7% elsewhere",
                 "Zodiac labels are variants of one another",
                 "First word of each herbal page: unique in 55% of cases, like a plant name"],
         voz=["Test six looked at the labels beside the drawings.",
              "In a real herbal, a label usually appears in the text of its own page.",
              "In the Voynich, labels in the pharmaceutical section appear on their own page no more often than on another: five point seven against four point seven percent.",
              "Only the first word of each herbal page stands out: it is unique in fifty-five percent of cases, like the name of a plant."]),
    dict(etiqueta="TEST 7 OF 15", titulo="Ciphers and disguises of the period", fig="fig_prueba7", veredicto=("Almost all rejected", NO),
         puntos=["7 procedures known around 1400, applied to 23 real texts",
                 "No vowels, abbreviations, false spaces, scrambled order…",
                 "Closest: a nomenclator with copied null words", "…but it cannot match both halves of the manuscript"],
         voz=["Test seven applied seven disguises known around fourteen hundred to twenty-three real texts.",
              "Removing vowels, abbreviating, false spaces, scrambling the order, one code word per letter, a word code with null words, and a polyalphabetic cipher.",
              "None produces the Voynich fingerprint.",
              "Only the word code with copied null words comes close, and even it cannot match both halves of the manuscript at once."]),
    dict(etiqueta="TESTS 8 – 15", titulo="Languages of the period, one by one", tabla=True,
         voz=["Then we tested the candidate languages of the period, one by one, always with the same tools.",
              "Medieval German, Occitan and early Italian, Hebrew and Arabic, Catalan, Venetian and Milanese, the languages of the Alps, and finally Old Anatolian Turkish.",
              "Each language got its own fingerprint, its own decipherment model, and the same meaningless controls."]),
    dict(etiqueta="TESTS 8, 9, 12, 13, 14", titulo="European languages", veredicto=("No sign", NO),
         puntos=["They keep word order and rarely repeat a word",
                 f"Decipherment breaks every control: {rng(exactas, 0)}% of words",
                 "On the Voynich: loose short words, no sentences",
                 "Alemannic: a small excess that vanished with a stricter dictionary"],
         voz=["All the European texts behave the same way: they keep word order, do not cluster similar words, and rarely repeat a word.",
              f"Each decipherment model breaks its control, recovering {rng(exactas, 0).replace(' to ', ' to ')} percent of the words.",
              "On the Voynich, the same models produce loose short words and no sentences.",
              "With Alemannic from Bern, the Voynich briefly beat our strongest meaningless control, but the excess came from scanning errors in the source text, and it vanished with a stricter dictionary."]),
    dict(etiqueta="TESTS 10 – 11", titulo="Hebrew and Arabic", veredicto=("No sign", NO),
         puntos=["They do cluster similar words, like the Voynich", "Cause: one-letter prefixes («and», «the», «in»)",
                 "Longer words with a near twin nearby: 0.8–1.3% vs 12.5–16% in the Voynich",
                 "They keep word order"],
         voz=["Hebrew and Arabic do cluster similar words, like the Voynich, but for a reason we can trace.",
              "Their one-letter prefixes, such as and, the, or in, make the same word reappear with and without a prefix.",
              "In absolute terms, only about one percent of their longer words have a near twin nearby, against twelve to sixteen percent in the Voynich.",
              "And both keep the word order of a language."]),
    dict(etiqueta="TEST 15 OF 15", titulo="Old Anatolian Turkish", fig="turco", veredicto=("No sign", NO),
         puntos=["Book of Dede Korkut; verse of Ahmedî and Süleyman Çelebi",
                 f"Closest so far: {f1(float(dede['repes_por_mil']))} repeats per 1,000, clustering {float(dede['vecinos_razon']):.2f}",
                 "But it keeps word order and a language's entropy",
                 f"Voynich «hits»: 3-letter strings; 5+ letters: {rng(v5)}%"],
         voz=["The last test used Old Anatolian Turkish from the manuscript's own time: the Book of Dede Korkut, and verse written between thirteen ninety and fourteen oh nine.",
              "Turkish builds words from suffixes, and its epics repeat words, so it comes closer to the Voynich than any other language in repeats and clustering.",
              "But it keeps word order and the entropy of a language.",
              "In decipherment, the Voynich beat the meaningless controls in every run, yet only through three-letter strings, such as dan and den, which are often suffixes.",
              "Words of five letters or more: almost none. No sentences."]),
    dict(etiqueta="WHAT REMAINS", titulo="So what is the Voynich?",
         puntos=["No language found underneath, in 15 tests", "Simple and verbose ciphers: ruled out for the languages tried",
                 "Words behave as if copied and varied, without syntax", "…but no simple mechanism reproduces all of it"],
         voz=["So what is the Voynich?",
              "None of the fifteen tests found a language underneath.",
              "A simple cipher is ruled out, and so is a verbose cipher in every language we tried.",
              "The best description is a text whose words behave as if they were copied and varied, without syntax.",
              "But no simple copying mechanism reproduces all of it either.",
              "The manuscript combines features that appear together neither in real languages, nor in any generator we built."]),
    dict(etiqueta="LIMITS", titulo="What these tests do not say",
         puntos=["They cover only the languages, ciphers and generators described",
                 "Every text is kept with its source and checksum", "Fixed random seeds: every test can be rerun",
                 "Full reports in English and Spanish"],
         voz=["These results only cover the languages, ciphers and generators we described.",
              "Every text is kept with its source and checksum, and every test uses fixed random seeds, so it can be run again.",
              "The full reports, in English and Spanish, go with this video.",
              "The manuscript is still unread."]),
]

# Versión española. Los números leídos en voz alta van en letra (como en inglés); los que salen de los CSV se comprueban
# antes de escribirlos.
assert (rng(ord_l, 2), n_reales, rng(exactas, 0)) == ("0.17 to 0.57", 23, "71 to 85"), (rng(ord_l, 2), n_reales, rng(exactas, 0))
AGRUP = f"{float(dede['vecinos_razon']):.2f}"
SLIDES_ES = [
    dict(etiqueta="", titulo="El manuscrito Voynich", sub="Quince pruebas. Ninguna traducción.",
         puntos=["Una investigación reproducible, diciembre de 2026", "Resumen narrado del informe completo"],
         eva=True,
         voz=["El manuscrito Voynich es un libro del siglo quince, escrito en una escritura que nadie ha conseguido leer.",
              "Según los estudios de radiocarbono publicados, su pergamino data de entre 1404 y 1438.",
              "A lo largo de quince pruebas nos hicimos una pregunta sencilla: ¿qué clase de texto es?",
              "Cada prueba llevaba sus controles, para saber qué podían detectar nuestros métodos y qué no."]),
    dict(etiqueta="LOS DATOS", titulo="El texto completo, transliterado",
         puntos=["Transliteración Landini-Zandbergen (EVA), mayo de 2025", "227 páginas, 5.385 líneas",
                 "34.774 palabras en párrafos: 11.194 en la «lengua A», 23.033 en la «lengua B»",
                 "No se ha usado ninguna imagen del manuscrito"],
         eva=True,
         voz=["Trabajamos con la transliteración completa de Landini y Zandbergen, que escribe cada signo con letras latinas.",
              "Eso da casi treinta y cinco mil palabras, repartidas entre los dos dialectos que Prescott Currier llamó lengua A y lengua B.",
              "Las formas legibles que se ven son solo una convención: una palabra como daiin no significa nada por sí misma."]),
    dict(etiqueta="PRIMERA MIRADA", titulo="Parece una lengua… casi", fig="fig_zipf",
         puntos=["Frecuencias de palabras según la ley de Zipf, como una lengua",
                 "Letras demasiado previsibles: 2,11 bits frente a 3,04–3,32",
                 "La misma palabra se repite seguida unas 20 veces más",
                 "«p» abre el 9,1 % de las líneas y el 0,5 % del resto de palabras"],
         voz=["A primera vista, el texto se comporta como una lengua: las frecuencias de sus palabras siguen la ley de Zipf.",
              "Pero sus letras son demasiado previsibles.",
              "La entropía de los pares de letras es de algo más de dos bits, frente a entre tres y tres coma tres en latín, castellano e inglés.",
              "Sus palabras tienen una construcción rígida, la misma palabra se repite seguida unas veinte veces más que en las lenguas reales, y la primera palabra de cada línea se comporta de forma distinta al resto."]),
    dict(etiqueta="PRUEBA 1 DE 15", titulo="Sustitución simple", veredicto=("Descartada", NO),
         puntos=["Nuestro programa recupera latín y castellano cifrados: el 99,8 % y el 100 % de las palabras",
                 "En el Voynich: 1,5 % y 7,2 % de palabras reales, coincidencias cortas",
                 "Una sustitución no puede cambiar lo previsibles que son las letras"],
         voz=["Prueba uno: un cifrado de sustitución simple, un símbolo por cada letra.",
              "Nuestro programa recupera casi a la perfección un texto latino o castellano cifrado así: el noventa y nueve coma ocho y el cien por cien de las palabras.",
              "En el Voynich no produce ni latín ni castellano.",
              "Y no podría: una sustitución conserva lo previsibles que son las letras, así que nunca puede convertir una lengua en este texto."]),
    dict(etiqueta="PRUEBA 2 DE 15", titulo="Un cifrado verboso con homófonos", veredicto=("Descartado", NO),
         puntos=["Cada letra se escribe con un grupo de 1 a 3 signos", "Rompe los textos reales cifrados así",
                 "En el Voynich: no más palabras que un «Voynich falso» aleatorio",
                 "Las palabras descifradas tienen unas 2 letras"],
         voz=["Prueba dos: un cifrado verboso, en el que cada letra se escribe con un grupo de uno a tres signos, y las letras frecuentes tienen varias alternativas.",
              "Esta idea explicaría la baja entropía, y nuestro método rompe los textos reales cifrados así.",
              "Pero en el Voynich no encuentra más palabras reales que en un Voynich falso: un texto sin significado generado al azar a partir de sus letras.",
              "Las palabras que produce tienen unas dos letras."]),
    dict(etiqueta="PRUEBA 3 DE 15", titulo="¿Podría no tener significado?", fig="fig_prueba3",
         veredicto=("Mejor ajuste, sin demostrar", PARC),
         puntos=[f"Orden de las palabras en la línea: {es(rng(ord_l, 2))} bits en {n_reales} textos reales",
                 f"Voynich: {es(rng([float(r['orden_en_linea_bits']) for r in voy.values()], 3))} bits, como un galimatías",
                 "Las palabras casi idénticas se agrupan, como si se copiaran y modificaran"],
         voz=["La prueba tres se preguntó si el texto podría no tener significado.",
              "Eso no se puede demostrar, pero todos los textos con significado comparten un rasgo: el orden de sus palabras lleva información.",
              "En veintitrés textos reales, el orden de las palabras dentro de la línea aporta entre cero coma diecisiete y cero coma cincuenta y siete bits.",
              "En el Voynich no aporta nada, exactamente igual que en los generadores de galimatías.",
              "Y las palabras casi idénticas aparecen cerca unas de otras, como si un escriba copiara y modificara palabras ya escritas.",
              "Esta se convirtió en nuestra mejor descripción, aunque no es una demostración."]),
    dict(etiqueta="PRUEBA 4 DE 15", titulo="Un código silábico", veredicto=("Muy improbable", NO),
         puntos=["Cada palabra del Voynich = una sílaba, con varias formas",
                 "Encaja con el vocabulario y borra el orden de las palabras",
                 "Pero casi nunca repite una palabra: 0–0,4 por 1.000 frente a 8,4–9,9"],
         voz=["Prueba cuatro: quizá cada palabra del Voynich sea una sílaba, escrita con varias formas alternativas.",
              "Un código así encaja con el tamaño del vocabulario y borra el orden de las palabras, como en el Voynich.",
              "Pero casi nunca repite seguida la misma palabra: de cero a cero coma cuatro veces por cada mil palabras, frente a entre ocho y diez en el manuscrito."]),
    dict(etiqueta="PRUEBA 5 DE 15", titulo="Una máquina de copiar", fig="fig_prueba5", veredicto=("No lo reproduce", NO),
         puntos=["Un escriba copia palabras anteriores con pequeños cambios",
                 "Si inventa más palabras, la agrupación desaparece",
                 "El efecto del inicio de línea nunca aparece: 0,04–0,08 frente a 0,29–0,37"],
         voz=["Después intentamos construir el Voynich con una máquina de copiar: un escriba que copia palabras anteriores con pequeños cambios.",
              "Reproduce las repeticiones y la agrupación.",
              "Pero cuando el copista inventa suficientes palabras nuevas para igualar el rico vocabulario del Voynich, la agrupación desaparece.",
              "Y ninguna versión reproduce el comportamiento especial de la primera palabra de cada línea."]),
    dict(etiqueta="PRUEBA 6 DE 15", titulo="Etiquetas y dibujos", veredicto=("Vínculo débil", PARC),
         puntos=["Las etiquetas de tarros y raíces aparecen en el texto de su página: 5,7 % frente a 4,7 % en otras",
                 "Las etiquetas del zodiaco son variantes unas de otras",
                 "Primera palabra de cada página del herbario: única en el 55 % de los casos, como un nombre de planta"],
         voz=["La prueba seis examinó las etiquetas que acompañan a los dibujos.",
              "En un herbario real, una etiqueta suele aparecer en el texto de su propia página.",
              "En el Voynich, las etiquetas de la sección farmacéutica no aparecen en su propia página más a menudo que en otra: cinco coma siete frente a cuatro coma siete por ciento.",
              "Solo destaca la primera palabra de cada página del herbario: es única en el cincuenta y cinco por ciento de los casos, como el nombre de una planta."]),
    dict(etiqueta="PRUEBA 7 DE 15", titulo="Cifrados y disfraces de la época", fig="fig_prueba7",
         veredicto=("Casi todos descartados", NO),
         puntos=["7 procedimientos conocidos hacia 1400, aplicados a 23 textos reales",
                 "Sin vocales, abreviaturas, espacios falsos, orden revuelto…",
                 "El más cercano: un nomenclátor con palabras nulas copiadas",
                 "…pero no encaja a la vez con las dos mitades del manuscrito"],
         voz=["La prueba siete aplicó siete disfraces conocidos hacia el año 1400 a veintitrés textos reales.",
              "Quitar las vocales, abreviar, espacios falsos, revolver el orden, una palabra clave por letra, un código de palabras con palabras nulas y un cifrado polialfabético.",
              "Ninguno produce la huella del Voynich.",
              "Solo el código de palabras con nulas copiadas se acerca, y ni siquiera él encaja a la vez con las dos mitades del manuscrito."]),
    dict(etiqueta="PRUEBAS 8 – 15", titulo="Las lenguas de la época, una a una", tabla=True,
         voz=["Después probamos las lenguas candidatas de la época, una a una, siempre con las mismas herramientas.",
              "Alemán medieval, occitano e italiano antiguos, hebreo y árabe, catalán, veneciano y milanés, las lenguas de los Alpes y, por último, el turco anatolio antiguo.",
              "Cada lengua tuvo su propia huella, su propio modelo de desciframiento y los mismos controles sin significado."]),
    dict(etiqueta="PRUEBAS 8, 9, 12, 13, 14", titulo="Lenguas europeas", veredicto=("Sin indicios", NO),
         puntos=["Conservan el orden de las palabras y rara vez repiten una palabra",
                 f"El desciframiento rompe todos los controles: {es(rng(exactas, 0))} % de las palabras",
                 "En el Voynich: palabras cortas sueltas, sin frases",
                 "Alemánico: un pequeño exceso que desapareció con un diccionario más estricto"],
         voz=["Todos los textos europeos se comportan igual: conservan el orden de las palabras, no agrupan palabras parecidas y rara vez repiten una palabra.",
              "Cada modelo de desciframiento rompe su control y recupera entre el setenta y uno y el ochenta y cinco por ciento de las palabras.",
              "En el Voynich, los mismos modelos producen palabras cortas sueltas y ninguna frase.",
              "Con el alemánico de Berna, el Voynich superó por poco a nuestro control sin significado más fuerte, pero el exceso venía de errores de escaneo del texto fuente, y desapareció con un diccionario más estricto."]),
    dict(etiqueta="PRUEBAS 10 – 11", titulo="Hebreo y árabe", veredicto=("Sin indicios", NO),
         puntos=["Sí agrupan palabras parecidas, como el Voynich", "Causa: prefijos de una letra («y», «el», «en»)",
                 "Palabras largas con un gemelo cercano: 0,8–1,3 % frente a 12,5–16 % en el Voynich",
                 "Conservan el orden de las palabras"],
         voz=["El hebreo y el árabe sí agrupan palabras parecidas, como el Voynich, pero por una razón que podemos rastrear.",
              "Sus prefijos de una sola letra, que equivalen a «y», «el» o «en», hacen que la misma palabra reaparezca con prefijo y sin él.",
              "En términos absolutos, solo alrededor del uno por ciento de sus palabras largas tiene un gemelo cercano, frente a entre el doce y el dieciséis por ciento en el Voynich.",
              "Y las dos conservan el orden de las palabras de una lengua."]),
    dict(etiqueta="PRUEBA 15 DE 15", titulo="Turco anatolio antiguo", fig="turco", veredicto=("Sin indicios", NO),
         puntos=["Dede Korkut y versos de Ahmedî y Süleyman Çelebi",
                 f"El más cercano: {es(f1(float(dede['repes_por_mil'])))} repeticiones por 1.000, agrupación {es(AGRUP)}",
                 "Pero conserva el orden y la entropía de una lengua",
                 f"Aciertos: cadenas de 3 letras; de 5 o más: {es(rng(v5))} %"],
         voz=["La última prueba usó turco anatolio antiguo de la misma época que el manuscrito: el Libro de Dede Korkut y versos escritos entre 1390 y 1409.",
              "El turco forma las palabras con sufijos, y sus epopeyas repiten palabras, así que se acerca al Voynich más que ninguna otra lengua en repeticiones y agrupación.",
              "Pero conserva el orden de las palabras y la entropía de una lengua.",
              "En el desciframiento, el Voynich superó a los controles sin significado en todas las ejecuciones, pero solo con cadenas de tres letras, como dan y den, que a menudo son sufijos.",
              "Palabras de cinco letras o más: casi ninguna. Ninguna frase."]),
    dict(etiqueta="LO QUE QUEDA", titulo="Entonces, ¿qué es el Voynich?",
         puntos=["Ninguna lengua debajo, en 15 pruebas", "Cifrados simples y verbosos: descartados para las lenguas probadas",
                 "Las palabras se comportan como copiadas y variadas, sin sintaxis",
                 "…pero ningún mecanismo sencillo lo reproduce todo"],
         voz=["Entonces, ¿qué es el Voynich?",
              "Ninguna de las quince pruebas encontró una lengua debajo.",
              "Un cifrado simple queda descartado, y también un cifrado verboso en todas las lenguas que probamos.",
              "La mejor descripción es la de un texto cuyas palabras se comportan como si se copiaran y variaran, sin sintaxis.",
              "Pero tampoco ningún mecanismo sencillo de copia lo reproduce todo.",
              "El manuscrito combina rasgos que no aparecen juntos ni en las lenguas reales ni en ningún generador que hayamos construido."]),
    dict(etiqueta="LÍMITES", titulo="Lo que estas pruebas no dicen",
         puntos=["Solo cubren las lenguas, los cifrados y los generadores descritos",
                 "Cada texto se guarda con su fuente y su suma de control",
                 "Semillas aleatorias fijas: cada prueba se puede repetir", "Informes completos en español e inglés"],
         voz=["Estos resultados solo cubren las lenguas, los cifrados y los generadores que hemos descrito.",
              "Cada texto se guarda con su fuente y su suma de control, y cada prueba usa semillas aleatorias fijas, así que se puede volver a ejecutar.",
              "Los informes completos, en español y en inglés, acompañan a este vídeo.",
              "El manuscrito sigue sin leerse."]),
]
assert len(SLIDES_ES) == len(SLIDES_EN)
SLIDES = SLIDES_EN if L == "en" else SLIDES_ES
exec(compile((AQUI / "video_49.py").read_text(encoding="utf-8"), str(AQUI / "video_49.py"), "exec"))
SLIDES = ampliar(SLIDES)

# ----------------------------------------------------------------------------------------- dibujo
FONDO, TINTA, TENUE, ACENTO = "#0f141c", "#f2f4f7", "#9aa4b2", "#4da3ff"
plt.rcParams.update({"font.family": "Avenir Next"})
EVA = ["fachys ykal ar ataiin shol shory cthres y kor sholdy", "sory ckhar or y kair chtaiin shar ase cthar cthar dan",
       "syaiir sheky or ykaiin shod cthoary cthes daraiin sy"]
LENGUAS = [("8", "Medieval German", "c. 1200 and c. 1400"), ("9", "Old Occitan, Old Italian", "c. 1100–1360"),
           ("10", "Medieval Hebrew", "14th c., 1425"), ("11", "Medieval Arabic", "c. 1240, 1355"),
           ("12", "Medieval Catalan", "1325–1462"), ("13", "Old Venetian, Old Milanese", "c. 1280–1300"),
           ("14", "Piedmontese, Alemannic, Romansh", "c. 1200, 1420, 1562"), ("15", "Old Anatolian Turkish", "1390–15th c.")]
LENGUAS_ES = [("8", "Alemán medieval", "h. 1200 y h. 1400"), ("9", "Occitano e italiano antiguos", "h. 1100–1360"),
              ("10", "Hebreo medieval", "s. XIV, 1425"), ("11", "Árabe medieval", "h. 1240, 1355"),
              ("12", "Catalán medieval", "1325–1462"), ("13", "Veneciano y milanés antiguos", "h. 1280–1300"),
              ("14", "Piamontés, alemánico, romanche", "h. 1200, 1420, 1562"), ("15", "Turco anatolio antiguo", "1390–s. XV")]
TXT = {"en": dict(intro="Introduction · The Voynich enigma", eva="Folio 1r, first lines (EVA)", prueba="Test", sin="no sign", ancho_sin=0.10,
                  pie="Voynich manuscript · 49 tests", x_fecha=0.62, ancho_eva=62),
       "es": dict(intro="Introducción · El enigma Voynich", eva="Folio 1r, primeras líneas (EVA)", prueba="Prueba", sin="sin indicios", ancho_sin=0.12,
                  pie="Manuscrito Voynich · 49 pruebas", x_fecha=0.585, ancho_eva=40)}[L]
if L == "es":
    LENGUAS = LENGUAS_ES


def dibujar(i, s, total):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    fig.patch.set_facecolor(FONDO)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    if s.get("captura") is not None:              # apartado de la introducción del usuario, a toda pantalla
        fig.patch.set_facecolor(PAPEL)
        img = s["captura"]
        w, h = img.size
        esc = min(1920 / w, 1030 / h)
        iw, ih = w * esc / 1920, h * esc / 1080
        ax.imshow(img, extent=(0.5 - iw / 2, 0.5 + iw / 2, 1 - ih, 1), aspect="auto")
        ax.text(0.97, 0.012, f"{TXT['intro']} · {i + 1}/{total}", color="#8a7a62", fontsize=14, ha="right")
        ruta = DIAP / f"{i + 1:02d}.png"
        fig.savefig(ruta, facecolor=PAPEL, dpi=100)
        plt.close(fig)
        return ruta
    ax.add_patch(plt.Rectangle((0.045, 0.885), 0.04, 0.006, color=ACENTO, transform=ax.transAxes))
    if s.get("etiqueta"):
        ax.text(0.045, 0.905, s["etiqueta"], color=ACENTO, fontsize=20, fontweight="demibold", va="bottom")
    portada = bool(s.get("portada"))
    ax.text(0.045, 0.80 if not portada else 0.62, s["titulo"], color=TINTA, fontsize=56 if not portada else 82,
            fontweight="bold", va="top")
    if s.get("sub"):
        ax.text(0.047, 0.50, s["sub"], color=ACENTO, fontsize=40, va="top")
    con_fig = bool(s.get("fig")) or bool(s.get("img"))
    ancho = 34 if con_fig else TXT["ancho_eva"] if s.get("eva") else 62
    y = 0.64 if not portada else 0.38
    for p in s.get("puntos", []):
        lineas = textwrap.wrap(p.replace(" %", "\u00a0%"), ancho)
        ax.add_patch(plt.Circle((0.053, y - 0.018), 0.0055, color=ACENTO, transform=ax.transAxes))
        for k, l in enumerate(lineas):
            ax.text(0.07, y - 0.045 * k, l, color=TINTA if not portada else TENUE, fontsize=30 if not portada else 26, va="top")
        y -= 0.045 * len(lineas) + 0.045
    if s.get("eva"):
        x0, y0 = (0.53, 0.34) if not portada else (0.53, 0.30)
        ax.add_patch(FancyBboxPatch((x0, y0 - 0.20), 0.43, 0.25, boxstyle="round,pad=0.012,rounding_size=0.02",
                                    fc="#18202c", ec="#2a3646", lw=1.5))
        ax.text(x0 + 0.015, y0 + 0.03, TXT["eva"], color=TENUE, fontsize=18, va="top")
        for k, l in enumerate(EVA):
            ax.text(x0 + 0.015, y0 - 0.03 - 0.055 * k, l, color="#e8d8a8", fontsize=16, family="Menlo", va="top")
    if s.get("tabla"):
        y = 0.66
        for num, nom, fecha in LENGUAS:
            ax.text(0.07, y, f"{TXT['prueba']} {num}", color=ACENTO, fontsize=26, va="center", fontweight="demibold")
            ax.text(0.20, y, nom, color=TINTA, fontsize=30, va="center")
            ax.text(TXT["x_fecha"], y, fecha, color=TENUE, fontsize=26, va="center")
            a = TXT["ancho_sin"]
            ax.add_patch(FancyBboxPatch((0.87 - a / 2, y - 0.021), a, 0.042, boxstyle="round,pad=0.004,rounding_size=0.02",
                                        fc="#3a1d22", ec=NO, lw=1.5))
            ax.text(0.87, y, TXT["sin"], color="#ff9a9d", fontsize=22, ha="center", va="center")
            y -= 0.072
    if con_fig:
        if s.get("img"):
            img, folios = IMG[s["img"]]
            x0, x1, y0, y1 = 0.52, 0.955, 0.10, 0.72
            ax.text(x1, y0 - 0.025, f"{CREDITO} · {folios}", color=TENUE, fontsize=15, ha="right", va="top")
        else:
            img = fig_turco() if s["fig"] == "turco" else figura(s["fig"])
            x0, x1, y0, y1 = 0.50, 0.955, 0.08, 0.68
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.008,rounding_size=0.015",
                                    fc="white" if not s.get("img") else "#18202c", ec="none"))
        w, h = img.size
        caja_w, caja_h = (x1 - x0) * 1920, (y1 - y0) * 1080
        esc = min(caja_w / w, caja_h / h) * 0.96
        iw, ih = w * esc / 1920, h * esc / 1080
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ax.imshow(img, extent=(cx - iw / 2, cx + iw / 2, cy - ih / 2, cy + ih / 2), aspect="auto", zorder=3)
    if s.get("veredicto"):
        txt, col = s["veredicto"]
        anchura = 0.02 + 0.0125 * len(txt)
        ax.add_patch(FancyBboxPatch((0.045, 0.06), anchura, 0.06, boxstyle="round,pad=0.006,rounding_size=0.03",
                                    fc=col, ec="none", alpha=0.95))
        ax.text(0.045 + anchura / 2, 0.09, txt, color="white", fontsize=27, fontweight="demibold", ha="center", va="center")
    ax.text(0.955, 0.035, f"{TXT['pie']} · {i + 1}/{total}", color="#5d6878", fontsize=15, ha="right")
    ruta = DIAP / f"{i + 1:02d}.png"
    fig.savefig(ruta, facecolor=FONDO, dpi=100)
    plt.close(fig)
    return ruta


# ----------------------------------------------------------------------------------------- voz y montaje
def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ruta)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def srt_t(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


PAUSA, INICIO, FINAL = 0.45, 0.9, 1.3
segmentos, subs, t = [], [], 0.0
guion = (["# The Voynich Manuscript: 49 tests, no translation", "",
          f"Narration script (voice: {VOZ}, macOS). Generated by `analisis/generar_video.py`.", ""] if L == "en" else
         ["# El manuscrito Voynich: 49 pruebas, ninguna traducción", "",
          f"Guion de la narración (voz: {VOZ}, macOS). Generado por `analisis/generar_video.py . es`.", ""])
if SOLO_DIAP:
    for i, s in enumerate(SLIDES):
        dibujar(i, s, len(SLIDES))
    print("diapositivas:", len(SLIDES), DIAP)
    sys.exit(0)
for i, s in enumerate(SLIDES):
    png = dibujar(i, s, len(SLIDES))
    trozos = []
    tt = INICIO
    for k, frase in enumerate(s["voz"]):
        aiff = TRAB / f"{i + 1:02d}_{k + 1:02d}.aiff"
        for intento in range(4):  # `say` se queda colgado de vez en cuando: tiempo límite y reintento
            try:
                subprocess.run(["say", "-v", VOZ, "-r", "168", "-o", str(aiff), frase], check=True, timeout=60)
                break
            except subprocess.TimeoutExpired:
                print(f"  say no respondió ({i + 1:02d}_{k + 1:02d}), reintento {intento + 1}", flush=True)
        else:
            raise RuntimeError(f"say no consiguió leer la frase {i + 1:02d}_{k + 1:02d}")
        d = duracion(aiff)
        trozos.append((aiff, tt))
        subs.append((t + tt, t + tt + d, frase))
        tt += d + PAUSA
    dur = tt - PAUSA + FINAL
    # pista de audio de la diapositiva: silencio + frases en su sitio
    wav = TRAB / f"{i + 1:02d}.wav"
    entradas, filtros = [], []
    for k, (aiff, ini) in enumerate(trozos):
        entradas += ["-i", str(aiff)]
        filtros.append(f"[{k}:a]adelay={int(ini * 1000)}|{int(ini * 1000)},aresample=44100[a{k}]")
    mezcla = "".join(f"[a{k}]" for k in range(len(trozos)))
    filtros.append(f"{mezcla}amix=inputs={len(trozos)}:normalize=0,apad,atrim=0:{dur:.3f}[out]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros), "-map", "[out]",
                    "-ac", "2", "-ar", "44100", str(wav)], check=True)
    mp4 = TRAB / f"{i + 1:02d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "25", "-i", str(png), "-i", str(wav),
                    "-vf", f"fade=t=in:st=0:d=0.4,fade=t=out:st={dur - 0.4:.3f}:d=0.4,format=yuv420p",
                    "-c:v", "libx264", "-tune", "stillimage", "-preset", "medium", "-crf", "20", "-r", "25",
                    "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.3f}", str(mp4)], check=True)
    segmentos.append(mp4)
    t += dur
    nombre_d = s.get('etiqueta') or (('INTRODUCTION' if L == 'en' else 'INTRODUCCIÓN') if s.get('captura') is not None else ('TITLE' if L == 'en' else 'PORTADA'))
    guion += [f"## {i + 1}. {nombre_d} — {s['titulo'] or ('Infographic' if L == 'en' else 'Infografía')}", ""] + [" ".join(s["voz"]), ""]
    print(f"diapositiva {i + 1:2d}: {dur:5.1f} s", flush=True)

lista = TRAB / "lista.txt"
lista.write_text("".join(f"file '{p.name}'\n" for p in segmentos))
srt = OUT / f"{NOMBRE}.srt"
srt.write_text("\n".join(f"{k + 1}\n{srt_t(a)} --> {srt_t(b)}\n{x}\n" for k, (a, b, x) in enumerate(subs)), encoding="utf-8")
unido = TRAB / "unido.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(unido)],
               check=True, cwd=TRAB)
final = OUT / f"{NOMBRE}.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(unido), "-i", str(srt), "-map", "0", "-map", "1", "-c", "copy",
                "-c:s", "mov_text", "-metadata:s:s:0", f"language={'eng' if L == 'en' else 'spa'}", "-movflags", "+faststart", str(final)], check=True)
(OUT / f"guion_{NOMBRE}.md").write_text("\n".join(guion), encoding="utf-8")
for p in TRAB.glob("*.aiff"):
    p.unlink()
print("escrito", final, f"({t / 60:.1f} min)")
n_portada = next(k for k, s in enumerate(SLIDES) if s.get("portada")) + 1
shutil.copy(DIAP / f"{n_portada:02d}.png", OUT / ("portada_49.png" if L == "en" else "portada_49_es.png"))
shutil.rmtree(TRAB)  # segmentos intermedios (se rehacen en cada ejecución)
