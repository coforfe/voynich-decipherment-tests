"""Ampliación del vídeo a las 71 pruebas (el archivo conserva su nombre). Se ejecuta dentro de `generar_video.py` (comparte sus variables).

Añade:
  1. la introducción del usuario (`video/index.html` en español, `video/intro_en.html` en inglés): capturas de cada
     apartado con Google Chrome sin ventana, a 1920 px de ancho, y una narración que resume su texto;
  2. imágenes del manuscrito (Beinecke MS 408, Yale University Library; descargadas a 2000 px, ver
     datos/PROCEDENCIA.md) en las diapositivas de los hallazgos: iniciales de línea (f44v), secciones y escribas,
     zodiaco, tinta palabra a palabra, dibujos del herbario;
  3. las diapositivas de las pruebas 16-71 y unas conclusiones nuevas.
La captura de la introducción necesita Google Chrome en /Applications; las fuentes de la página se cargan de Google Fonts.
"""
import csv as _csv
import statistics
import json as _json
import re as _re

import numpy as _np
from PIL import ImageDraw as _Draw

sys.path.insert(0, str(AQUI))
import prueba_tinta as _pt  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
B2000 = ROOT / "datos" / "raw" / "beinecke"
CREDITO = "Beinecke MS 408 · Yale University Library"
PAPEL = "#f3ecdc"


# ----------------------------------------------------------------------------------------- introducción del usuario
def capturas_intro():
    html = OUT / ("index.html" if L == "es" else "intro_en.html")
    trab = TRAB / "intro"
    trab.mkdir(exist_ok=True)
    extra = """<script>window.addEventListener('load',()=>{const n=document.querySelector('nav.scroll');if(n)n.style.position='static';
const o={H:document.documentElement.scrollHeight};
for(const s of ['body > :first-child','#historia','#texto','#hipotesis','#fallidas','#frontera','#ia']){const e=document.querySelector(s);
const r=e.getBoundingClientRect();o[s]=[r.top+scrollY,r.height];}
o.filas=[...document.querySelectorAll('#aitab tr')].map(e=>e.getBoundingClientRect().top+scrollY);
const p=document.createElement('pre');p.id='cajas';p.textContent=JSON.stringify(o);document.body.appendChild(p);});</script></body>"""
    pag = trab / "pagina.html"
    pag.write_text(html.read_text(encoding="utf-8").replace("</body>", extra), encoding="utf-8")
    comun = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=8000"]
    dom = subprocess.run(comun + ["--window-size=1500,844", "--dump-dom", pag.as_uri()], capture_output=True, text=True,
                         timeout=120).stdout
    cajas = _json.loads(_re.search(r'<pre id="cajas">([^<]*)', dom).group(1).replace("&gt;", ">"))
    png = trab / "pagina.png"
    subprocess.run(comun + ["--force-device-scale-factor=1.28", f"--window-size=1500,{int(cajas['H'])}",
                            f"--screenshot={png}", pag.as_uri()], capture_output=True, timeout=120, check=True)
    im = Image.open(png).convert("RGB")
    k = im.width / 1500
    out = []
    for sel in ("body > :first-child", "#historia", "#texto", "#hipotesis", "#fallidas", "#frontera"):
        y, h = cajas[sel]
        out.append(im.crop((0, int(y * k), im.width, int((y + h) * k))))
    y, h = cajas["#ia"]
    corte = cajas["filas"][3] - 6                     # la tabla de la IA, en dos: 3 filas y 4 filas
    out.append(im.crop((0, int(y * k), im.width, int(corte * k))))
    cab = (int(y * k), int(cajas["filas"][0] * k) - 70)  # se repite la cabecera de la tabla en la segunda parte
    parte = im.crop((0, int(corte * k), im.width, int((y + h) * k)))
    tit = im.crop((0, cab[0], im.width, cab[0] + 150))
    junta = Image.new("RGB", (im.width, tit.height + parte.height), PAPEL)
    junta.paste(tit, (0, 0))
    junta.paste(parte, (0, tit.height))
    out.append(junta)
    return out


# ----------------------------------------------------------------------------------------- imágenes del libro
def libro(nombre, caja=None, carpeta="secciones_2000"):
    im = Image.open(B2000 / carpeta / f"{nombre}.jpg").convert("RGB")
    if caja:
        w, h = im.size
        im = im.crop((int(caja[0] * w), int(caja[1] * h), int(caja[2] * w), int(caja[3] * h)))
    return im


def juntas(ims, alto=1400, hueco=30):
    ims = [i.resize((round(i.width * alto / i.height), alto)) for i in ims]
    out = Image.new("RGB", (sum(i.width for i in ims) + hueco * (len(ims) - 1), alto), "#18202c")
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + hueco
    return out


def iniciales_f44v():
    """f44v a 2000 px: la primera letra de cada línea, recuadrada, con su inicial en la transliteración al lado."""
    fol = "f44v"
    im5 = Image.open(B2000 / "herbario_500" / f"{fol}.jpg").convert("RGB")
    lin, _ = _pt.lineas_de(_np.asarray(im5.convert("L")), _np.asarray(im5))
    lin = [x for x in lin if x["y0"] < 300]                      # se quita el borde inferior de la foto
    paso = statistics.median(b["y0"] - a["y0"] for a, b in zip(lin, lin[1:]))
    filas = [r for r in _csv.DictReader((ROOT / "datos" / "derivados" / "voynich_eva_limpio.tsv").open(encoding="utf-8"),
                                       delimiter="\t") if r["folio"] == fol and r["tipo"].startswith("P")]
    while len(lin) < len(filas):                                 # la última línea, corta, no se detecta: se extrapola
        u = lin[-1]
        lin.append({**u, "y0": u["y0"] + paso, "y1": u["y1"] + paso})
    im = Image.open(B2000 / "herbario_2000" / f"{fol}.jpg").convert("RGB")
    k = im.width / im5.width
    d = _Draw.Draw(im)
    from PIL import ImageFont as _F
    fuente = _F.truetype("/System/Library/Fonts/Menlo.ttc", 54)
    for L_, r in zip(lin, filas):
        x0, y0, y1 = L_["x0"] * k, L_["y0"] * k, L_["y1"] * k
        d.rectangle([x0 - 10, y0 + 2, x0 + 62, y1 - 2], outline=(77, 163, 255), width=6)
        d.text((x0 - 120, (y0 + y1) / 2), r["texto_eva"][0], fill=(30, 90, 200), font=fuente, anchor="mm")
    caja = (lin[0]["x0"] * k - 190, lin[0]["y0"] * k - 70, lin[0]["x0"] * k + 760, lin[-1]["y1"] * k + 60)
    return im.crop(tuple(int(c) for c in caja)), "".join(r["texto_eva"][0] for r in filas)


IMG = {}


def preparar_imagenes():
    IMG["f1r"] = (libro("f1r", (0.05, 0.03, 0.95, 0.55)), "f1r")
    IMG["f88r"] = (libro("f88r"), "f88r")
    IMG["herbario"] = (juntas([libro(f, carpeta="herbario_2000") for f in ("f2r", "f15v", "f44v")]), "f2r · f15v · f44v")
    IMG["lineas"] = (Image.open(RES / "prueba_tinta_palabras_f10r.jpg").convert("RGB").crop((200, 220, 1680, 1060)), "f10r")
    IMG["zodiaco"] = (libro("f71r"), "f71r")
    IMG["balneo"] = (libro("f75r"), "f75r")
    IMG["escribas"] = (juntas([libro("f44v", carpeta="herbario_2000"), libro("f75r"), libro("f103r")]), "f44v · f75r · f103r")
    ini, seq = iniciales_f44v()
    IMG["iniciales"] = (ini, "f44v")
    IMG["estrellas"] = (libro("f103r"), "f103r")
    IMG["tinta"] = (Image.open(RES / "prueba_tinta_palabras_recorte.jpg").convert("RGB"), "f10r")
    return seq


# ----------------------------------------------------------------------------------------- datos de las pruebas nuevas
def _c(nombre):
    return list(_csv.DictReader((RES / nombre).open(encoding="utf-8")))


P47 = [r for r in _c("prueba_iniciales_secciones.csv") if r["tipo"] == "Voynich"]
P48 = _c("prueba_escriba_rasgos_nuevos.csv")
P49 = {r["grupo"]: r for r in _c("prueba_tinta_palabras.csv")}
SEQ = preparar_imagenes()
z47 = [float(r["z"]) for r in P47 if float(r["z"]) > 3]
assert (f"{min(z47):.1f}", f"{max(z47):.1f}") == ("3.3", "10.4"), z47
asim = P49["escritura · asimetria_exceso"]
assert f"{float(asim['valor']):.1f}" == "3.5", asim
assert SEQ.startswith("tytyotot"), SEQ


def _x(L_es, L_en):
    return L_es if L == "es" else L_en


# ----------------------------------------------------------------------------------------- diapositivas nuevas
INTRO_ES = [
    ["El manuscrito Voynich es un códice del siglo quince escrito en un alfabeto que no aparece en ningún otro lugar.",
     "El radiocarbono fecha su pergamino entre 1404 y 1438, lo que descarta una falsificación moderna.",
     "Conserva unas doscientas cuarenta páginas, escritas por cinco manos distintas, y su texto tiene dos dialectos estadísticos, llamados Currier A y Currier B.",
     "A finales de 2026, ningún desciframiento ha sido aceptado por la comunidad académica."],
    ["Su historia es casi tan discutida como su contenido.",
     "Pasó por la corte de Praga, donde según una carta posterior lo compró el emperador Rodolfo segundo, y por alquimistas como Georg Baresch, que pidió ayuda a Athanasius Kircher en Roma.",
     "En 1912 el librero Wilfrid Voynich lo compró a los jesuitas cerca de Roma y le dio su nombre.",
     "Los criptógrafos que habían roto códigos en la guerra, como Friedman y Tiltman, lo estudiaron sin éxito, y desde 1969 se conserva en la Biblioteca Beinecke de Yale."],
    ["El texto, transcrito con el alfabeto convencional EVA, parece un idioma: sus palabras siguen la ley de Zipf y cambian según la sección.",
     "Pero tiene rarezas que ningún idioma europeo presenta: cada letra es muy predecible a partir de la anterior, las palabras se repiten dos y tres veces seguidas y casi todas siguen el mismo molde, con prefijo, núcleo y sufijo.",
     "Más de la mitad del libro es un herbario, con plantas que nadie ha identificado de forma concluyente."],
    ["Tres explicaciones compiten, y ninguna ha ganado.",
     "Una lengua natural escrita con un alfabeto propio, que explica la ley de Zipf pero no la entropía tan baja.",
     "Un cifrado del siglo quince, como el cifrado Naibbe propuesto en 2025, que explica el molde de las palabras pero no ha dado ningún texto legible.",
     "O un texto sin significado generado con un método, como la autocopia, que reproduce muchas estadísticas pero no explica por qué el vocabulario cambia de una sección a otra."],
    ["Cada pocos años, una propuesta salta a la prensa como la solución definitiva.",
     "Stephen Bax, el hebreo de Hauer y Kondrak, el latín abreviado de Gibbs, el protorromance de Cheshire o el dialecto de Carnia de Matarrese.",
     "Los especialistas las rechazan por el mismo motivo: no permiten leer pasajes largos con sentido, y el método no da lo mismo cuando lo aplica otra persona."],
    ["La investigación reciente no busca una traducción de golpe.",
     "Examina el objeto físico, como las imágenes multiespectrales de 2024 que revelaron un intento de descifrado del siglo diecisiete en el primer folio, o el estudio de 2026 que propone que las hojas se encuadernaron en desorden.",
     "Y pone a prueba qué métodos del siglo quince podrían haber producido el texto."],
    ["La inteligencia artificial tampoco lo ha leído.",
     "Desde 2016 se han aplicado detectores de idioma, redes neuronales y grandes modelos de lenguaje, y ninguno ha producido una traducción verificable.",
     "Un modelo de lenguaje no puede traducir un idioma del que no existe ningún texto paralelo."],
    ["Lo que sí hace bien es medir patrones, simular cómo se habría escrito el texto y comprobar si una hipótesis encaja con los datos.",
     "Así lo han usado los trabajos más serios de 2025 y 2026, y así lo usamos en las pruebas que siguen."],
]
INTRO_EN = [
    ["The Voynich manuscript is a fifteenth-century codex written in an alphabet found nowhere else.",
     "Radiocarbon dates its parchment to between fourteen oh four and fourteen thirty-eight, which rules out a modern forgery.",
     "About two hundred and forty pages survive, written by five different hands, and its text has two statistical dialects, called Currier A and Currier B.",
     "At the end of twenty twenty-six, no decipherment has been accepted by the academic community."],
    ["Its history is almost as debated as its content.",
     "It passed through the court of Prague, where according to a later letter the emperor Rudolf the second bought it, and through alchemists such as Georg Baresch, who asked Athanasius Kircher in Rome for help.",
     "In nineteen twelve the bookseller Wilfrid Voynich bought it from the Jesuits near Rome and gave it his name.",
     "The cryptographers who had broken codes in the war, such as Friedman and Tiltman, studied it without success, and since nineteen sixty-nine it has been kept at Yale's Beinecke Library."],
    ["The text, transcribed with the conventional EVA alphabet, looks like a language: its words follow Zipf's law and change from section to section.",
     "But it has oddities that no European language shows: each letter is highly predictable from the one before, words repeat two and three times in a row, and almost all follow the same template, with a prefix, a core and a suffix.",
     "More than half the book is a herbal, with plants that no one has conclusively identified."],
    ["Three explanations compete, and none has won.",
     "A natural language written in its own alphabet, which explains Zipf's law but not the very low entropy.",
     "A fifteenth-century cipher, such as the Naibbe cipher proposed in twenty twenty-five, which explains the word template but has not yielded any readable text.",
     "Or a meaningless text generated with a method, such as self-citation, which reproduces many statistics but does not explain why the vocabulary changes from one section to another."],
    ["Every few years a proposal reaches the press as the final solution.",
     "Stephen Bax, the Hebrew of Hauer and Kondrak, the abbreviated Latin of Gibbs, the proto-Romance of Cheshire or the Carnia dialect of Matarrese.",
     "Specialists reject them for the same reason: they do not allow long passages to be read with meaning, and the method does not give the same result when someone else applies it."],
    ["Recent research does not look for a translation in one go.",
     "It examines the physical object, like the multispectral images of twenty twenty-four that revealed a seventeenth-century decoding attempt on the first folio, or the twenty twenty-six study proposing that the leaves were bound out of order.",
     "And it tests which fifteenth-century methods could have produced the text."],
    ["Artificial intelligence has not read it either.",
     "Since twenty sixteen, language detectors, neural networks and large language models have been applied, and none has produced a verifiable translation.",
     "A language model cannot translate a language with no parallel text at all."],
    ["What it does do well is measure patterns, simulate how the text might have been written and check whether a hypothesis fits the data.",
     "That is how the most serious work of twenty twenty-five and twenty twenty-six has used it, and how we use it in the tests that follow."],
]
CAPTURAS = capturas_intro()
INTRO = [dict(etiqueta="", titulo="", captura=im, voz=v) for im, v in zip(CAPTURAS, INTRO_ES if L == "es" else INTRO_EN)]

NUEVAS_ES = [
    dict(etiqueta="PRUEBAS 16 – 22", titulo="El orden de las palabras: débil, no nulo", veredicto=("Corrige la prueba 3", DATO),
         puntos=["Barajar el Voynich no cambia los aciertos del descifrado (16, 20)",
                 "Medido bien, el orden aporta 0,06–0,14 bits: lenguas 0,09–0,54, autocopia 0,01 (17)",
                 "Casi todo está en las letras que se tocan entre palabras",
                 "Igual con otras transliteraciones (21); persa y chagatai, sin indicios (22)"],
         voz=["Las pruebas dieciséis a veintidós revisaron el orden de las palabras.",
              "Barajar el Voynich no cambia lo que acierta el descifrado, así que ese orden no ayuda a ninguna lengua probada.",
              "Pero medido sin la última palabra de cada línea, el orden no es nulo, como decía la prueba tres: aporta entre cero coma cero seis y cero coma catorce bits, en el extremo bajo de las lenguas y muy por encima de un texto copiado sin sentido.",
              "Casi toda esa dependencia está en las letras que se tocan entre una palabra y la siguiente.",
              "El persa y el chagatai, las lenguas que quedaban de la época, tampoco encajan."]),
    dict(etiqueta="PRUEBA 23", titulo="Los dibujos del herbario", img="herbario", veredicto=("Sin relación", NO),
         puntos=["120 páginas del herbario, imágenes de la Beinecke",
                 "Plantas parecidas no comparten más palabras",
                 "Una vez descontados el cuadernillo y la lengua A o B"],
         voz=["La prueba veintitrés usó por primera vez las imágenes del manuscrito, de la Biblioteca Beinecke.",
              "Si el texto describiera las plantas, las páginas con plantas parecidas compartirían vocabulario.",
              "No lo hacen, una vez descontados el cuadernillo y la lengua A o B de cada página."]),
    dict(etiqueta="PRUEBAS 24 – 28", titulo="Generadores, y la línea como unidad", img="lineas", veredicto=("Ninguno lo reproduce", NO),
         puntos=["Dentro de la línea, la dependencia entre palabras más fuerte de todos los textos",
                 "Entre una línea y la siguiente, ninguna (27)",
                 "Generadores al estilo de Bouchard, espacios falsos y el cifrado Naibbe: cada uno imita una parte"],
         voz=["La prueba veintisiete encontró que la línea es una unidad.",
              "Dentro de cada línea, las palabras vecinas dependen unas de otras más que en ningún otro texto medido, y entre una línea y la siguiente esa dependencia desaparece.",
              "En las lenguas, en cambio, el texto cruza de una línea a otra.",
              "Los generadores probados, como uno al estilo de Bouchard, los espacios falsos o el cifrado Naibbe de Greshko, imitan cada uno una parte, pero ninguno todo a la vez."]),
    dict(etiqueta="PRUEBAS 29 – 30", titulo="Latín abreviado y el zodiaco", img="zodiaco", veredicto=("Sin indicios", NO),
         puntos=["Abreviar latín como un escriba no lo acerca al Voynich (29)",
                 "Zodiaco: 27–30 figuras por signo, como los días de un mes (30)",
                 "Pero sus etiquetas no forman un calendario numerado"],
         voz=["Abreviar el latín como lo hacían los escribas medievales, con dieciocho manuscritos reales, no lo acerca al Voynich.",
              "En el zodiaco, cada signo tiene entre veintisiete y treinta figuras, como los días de un mes.",
              "Pero las etiquetas de esas figuras no forman ninguna secuencia numerada, como haría un calendario."]),
    dict(etiqueta="PRUEBAS 31 – 36", titulo="Un escriba que cifra y rellena", img="balneo", veredicto=("El mejor candidato", PARC),
         puntos=["Clave que se reinicia en cada línea (31)", "40 % de relleno copiado (32)",
                 "Ajustado: 9 de 12 rasgos; latín sin cifrar, 2,5 (36)", "Ocho parámetros libres"],
         voz=["El mejor candidato que encontramos es un escriba que cifra con una clave que vuelve a empezar en cada línea.",
              "Eso da a la vez la forma de las palabras y el corte de la dependencia en el salto de línea.",
              "Si además intercala un cuarenta por ciento de palabras de relleno copiadas de lo ya escrito, la entropía, las repeticiones y el orden quedan cerca de los del Voynich.",
              "Con sus parámetros ajustados, deja nueve de doce rasgos dentro de lo que se mide en el manuscrito, en textos que el ajuste no había visto.",
              "Pero son ocho parámetros libres: es un resultado prometedor, no una prueba."]),
    dict(etiqueta="PRUEBAS 37 Y 47", titulo="Cinco manos, un mismo sistema", img="escribas", veredicto=("Dato", DATO),
         puntos=["A y B difieren por dentro 3–5 veces más que con otra clave (37)",
                 "Escribas 1, 2 y 3: herbario A, balneológica B, estrellas B",
                 "Comparten la regla del inicio de línea (47)"],
         voz=["Las dos lenguas de Currier, A y B, difieren en cómo se escriben las palabras por dentro de tres a cinco veces más de lo que cambiaría este cifrado con otra clave.",
              "Pero los escribas comparten reglas.",
              "Aquí se ven tres manos: el escriba uno en el herbario, en lengua A, el escriba dos en la sección balneológica y el escriba tres en la de las estrellas, ambos en lengua B.",
              "Las tres siguen la misma regla al empezar cada línea, como se ve en la diapositiva siguiente."]),
    dict(etiqueta="PRUEBAS 39 Y 47", titulo="Las iniciales de línea se enlazan", img="iniciales", veredicto=("Descrito por tavie en 2024", DATO),
         puntos=[f"f44v: {' '.join(SEQ[:12])}…", "La inicial depende de la de la línea anterior",
                 "No pasa en 25 lenguas ni a dos líneas", "Repetirla se evita: 5,7 % frente a 14,1 %"],
         voz=["Este efecto lo describió antes tavie, en 2024; aquí lo medimos por separado, con el mismo resultado.",
              "La primera letra de cada línea depende de la primera letra de la línea anterior.",
              "En la página cuarenta y cuatro verso, las iniciales van t, y, t, y, o, t, o, t: casi nunca se repite la de la línea de arriba.",
              "Ninguna de las veinticinco lenguas medidas lo hace, el efecto no llega a dos líneas de distancia, y aparece en tres escribas y cuatro secciones.",
              "Parece una regla de alternancia del sistema de escritura, no un mensaje oculto."]),
    dict(etiqueta="PRUEBA 48", titulo="El mejor escriba, a examen", veredicto=("Aprueba a medias", PARC),
         puntos=["Frente a cada sección suelta: tanto como las secciones entre sí",
                 "Rasgo no usado en el ajuste: las iniciales de línea",
                 "El escriba repite la inicial de la línea anterior",
                 "El Voynich la evita: de −9 a −3 puntos (prueba 59)"],
         voz=["Pusimos al mejor escriba a examen con datos que no había visto.",
              "Frente a cada sección suelta del manuscrito, se parece casi tanto como las secciones reales se parecen entre sí.",
              "Pero también enlaza las iniciales de línea, y lo hace al revés: repitiendo la inicial de la línea anterior, mientras que el Voynich la evita.",
              "Al escriba le falta, por tanto, una regla de alternancia al empezar cada línea."]),
    dict(etiqueta="PRUEBAS 50 Y 51", titulo="Una regla común a todos los escribas", img="escribas", veredicto=("Dato", DATO),
         puntos=["Solo evitar repetir no basta: hay parejas preferidas (50)",
                 "Las cinco manos prefieren las mismas: o-q, d-q, q-c (51)",
                 "Correlación media 0,44 (z 6,6), también entre A y B",
                 "Una tabla del escriba 1 predice a los escribas 2 y 3"],
         voz=["Añadimos al escriba una regla para no repetir la inicial de la línea anterior.",
              "Da el signo correcto, pero no basta: en el Voynich, además de evitar la repetición, hay parejas de iniciales preferidas, como o seguida de q, o d seguida de q.",
              "Esas preferencias son las mismas en las cinco manos, y también entre los dos dialectos, A y B: la correlación media es de cero coma cuarenta y cuatro.",
              "Una tabla sacada solo del primer escriba predijo las preferencias de los escribas dos y tres, en una comprobación registrada de antemano.",
              "Pero cambiar la letra solo cuando se repetiría no alcanza toda su fuerza: la preferencia afecta a todas las líneas."]),
    dict(etiqueta="PRUEBAS 52 – 54", titulo="El enlace, a prueba de todo", img="iniciales", veredicto=("Se mantiene", DATO),
         puntos=["Igual con Takahashi y con Claston (52)",
                 "Resiste el lugar en la página, la longitud y la maqueta (53)",
                 "Está en el primer signo, no en la palabra (54)",
                 "Sin rima al final de la línea"],
         voz=["Después pusimos ese enlace de las iniciales a prueba.",
              "Aparece igual con las transliteraciones de Takahashi y de Glen Claston, así que no es un error de transcripción.",
              "Resiste los controles de lugar en el párrafo y en la página, de longitud de línea y de maqueta junto a los dibujos.",
              "Y está solo en el primer signo de la línea: la palabra entera no añade nada, y la última letra de una línea no dice nada de la siguiente. No hay rima."]),
    dict(etiqueta="PRUEBAS 56 – 58 Y 61", titulo="Ni rejilla, ni columnas, ni contador", img="estrellas", veredicto=("Descartados", NO),
         puntos=["Solo se enlaza la primera palabra: no hay rejilla (56)",
                 "La columna de iniciales no tiene más que sus parejas (57)",
                 "Ni número de línea, ni paridad, ni folio (58)",
                 "La tabla del margen no es la de dentro de la línea (61)"],
         voz=["¿Esconde el margen izquierdo algo más?",
              "Si el texto estuviera escrito en una rejilla, se enlazarían también la segunda, la tercera o la última palabra de líneas seguidas. Solo lo hace la primera.",
              "La columna de iniciales no tiene secuencias más largas que sus parejas, ni lleva un contador de líneas, de paridad o de folio.",
              "Y su tabla de preferencias no es la gramática de dentro de las líneas: es una regla aparte, la misma en los dos dialectos del manuscrito."]),
    dict(etiqueta="PRUEBAS 55, 59 Y 60", titulo="Buscando la regla exacta", img="escribas", veredicto=("Muy cerca", PARC),
         puntos=["Medida corregida: la evitación es solo del Voynich (59)",
                 "Tabla en todas las líneas: fuerza, pero sin evitación (55)",
                 "Las dos reglas juntas: enlace y evitación en rango (60)",
                 "Predicción registrada: no se cumple entera"],
         voz=["Al revisar el método encontramos un sesgo: el barajado de control podía emparejar una línea consigo misma.",
              "Corregido, las lenguas dejan de evitar la repetición: esa evitación es solo del Voynich.",
              "Luego buscamos la regla exacta. Usar la tabla común en todas las líneas da la fuerza de las preferencias, pero pierde la evitación.",
              "Juntando las dos reglas, un escriba que cambia la inicial con la tabla común en una de cada diez líneas, y además evita repetirla, deja a la vez el enlace y la evitación dentro del rango del Voynich, en textos nuevos.",
              "Pero la predicción registrada de antemano no se cumple entera: está muy cerca, no es una prueba."]),
    dict(etiqueta="PRUEBAS 62 – 66 Y 69", titulo="Dónde vive la regla", img="balneo", veredicto=("Dato", DATO),
         puntos=["Ni copistas latinos ni poetas lo hacen (62, 63)",
                 "La cadena se corta en cada párrafo (64)",
                 "Ni en etiquetas ni en radios; sin pasada aparte de tinta (65, 66)",
                 "La columna de iniciales no esconde un mensaje (69)"],
         voz=["¿Hacían esto otros escribas de la época? Medimos manuscritos latinos con sus líneas reales y poemas con sus versos: ninguno enlaza las iniciales así, aunque la misma medida detecta la rima donde la hay.",
              "En el Voynich, la cadena se corta al cambiar de párrafo, y no aparece entre las etiquetas ni en los radios de los diagramas.",
              "La tinta tampoco indica que la columna de iniciales se escribiera en una pasada aparte: la primera palabra va con su línea.",
              "Y leída de arriba abajo, la columna no esconde ningún mensaje cifrado en ninguna de las veintiséis lenguas."]),
    dict(etiqueta="PRUEBAS 67, 68, 70 Y 71", titulo="Una sola tabla de parejas", img="escribas", veredicto=("Muy cerca", PARC),
         puntos=["Mejor calibrada, cumple 4 de 5 predicciones (67)",
                 "El fallo del herbario B es falta de muestra (70)",
                 "La tabla no sale de la forma ni de un alfabeto (68)",
                 "q, o y d no son una clase; pesa sobre todo la q (71)"],
         voz=["Calibrando la regla combinada con más textos, el escriba cumple en textos nuevos cuatro de las cinco predicciones registradas de antemano. Falla por poco la quinta: reproducir las preferencias de los escribas dos y tres.",
              "Ese fallo se concentra en el herbario del escriba dos, el grupo con menos líneas. Con tan pocas, el propio escriba dos en otra sección lo pasaría solo seis de cada diez veces: no es otra regla, es falta de muestra. Hay una sola tabla.",
              "Esa tabla no sale de la forma de los signos ni de un orden de alfabeto.",
              "Y aunque muchas iniciales llevan a q, o o d, esos signos no forman una clase: son simplemente los más frecuentes. La pieza mayor de la regla es si la línea siguiente empieza por q."]),
    dict(etiqueta="PRUEBAS 43 Y 49", titulo="La tinta, palabra a palabra", img="tinta", veredicto=("Indicio débil", PARC),
         puntos=["5.122 palabras, imágenes a 2000 px", "La tinta cambia cada pocas palabras",
                 "Al cambiar de línea, más subidas bruscas: 5,9 % frente a 1,4 %", "Neto: +3,5 puntos [−0,3; 6,0]"],
         voz=["Si el escriba mojaba la pluma al empezar cada línea, la línea sería también una unidad física.",
              "Con las imágenes a dos mil píxeles medimos la tinta de cinco mil ciento veintidós palabras, una a una.",
              "La tinta de una palabra se parece a la de la siguiente, y nada a la de tres palabras después: la pluma cambia cada pocas palabras.",
              "Al cambiar de línea hay unas cuatro veces más subidas bruscas de tinta, pero también más bajadas, porque las dos palabras están lejos.",
              "Descontado eso, queda un exceso pequeño, sobre todo en los rectos, que no llega a ser significativo."]),
    dict(etiqueta="OTRAS PRUEBAS", titulo="Más hipótesis descartadas", veredicto=("Descartadas", NO),
         puntos=["Galimatías escrito por personas: sin efecto de línea (35)",
                 "Una palabra por línea, registros de tabla, nomenclátor, números (38, 40–42)",
                 "Voces mágicas del Ars notoria y Lingua ignota de Hildegarda (44, 45)",
                 "Chino clásico con tonos: vocabulario 4–5 veces menor (46)"],
         voz=["Otras ideas quedaron descartadas.",
              "El galimatías que escriben las personas no tiene efecto de línea y tiene la entropía de una lengua.",
              "Tampoco encajan una palabra del texto por línea, las tablas con campos fijos, un diccionario de códigos o las tablas de números.",
              "Las voces mágicas del Ars notoria y la lengua inventada de Hildegarda de Bingen se comportan como lenguas.",
              "Y el chino clásico, una sílaba por palabra, iguala la entropía y las repeticiones, pero tiene un vocabulario de cuatro a cinco veces menor y demasiado orden."]),
]
FINAL_ES = [
    dict(etiqueta="LO QUE QUEDA", titulo="Entonces, ¿qué es el Voynich?",
         puntos=["Ninguna lengua debajo, en 71 pruebas",
                 "Palabras por piezas fijas, orden débil, la línea como unidad, muchas repeticiones",
                 "Lo que más se acerca: un escriba sistemático que cifra y rellena",
                 "Las iniciales siguen una tabla propia del margen, común a todos"],
         voz=["Entonces, ¿qué es el Voynich?",
              "En setenta y una pruebas no apareció ninguna lengua debajo.",
              "Lo que hay que explicar es un procedimiento que haga a la vez cuatro cosas: palabras construidas con piezas en posiciones fijas, un orden débil entre palabras, la línea como unidad y muchas repeticiones de palabras parecidas.",
              "Ni las lenguas reales, ni las inventadas, ni el galimatías espontáneo, ni los códigos lo consiguen.",
              "Lo que más se acerca es un escriba sistemático que cifra con una clave por línea y rellena copiando, y que al empezar cada línea elige la inicial con una tabla propia del margen, común a todos los escribas. Con esa regla se acerca mucho, pero todavía no del todo."]),
    dict(etiqueta="LÍMITES", titulo="Lo que estas pruebas no dicen",
         puntos=["Solo cubren las lenguas, los cifrados y los generadores descritos",
                 "Las reglas de los cifrados son nuestras; otras darían otras cifras",
                 "Cada texto e imagen se guarda con su fuente y su suma de control",
                 "Semillas fijas: cada prueba se puede repetir"],
         voz=["Estos resultados solo cubren las lenguas, los cifrados y los generadores que hemos descrito, y las reglas de los cifrados son nuestras: otras reglas darían otras cifras.",
              "Cada texto e imagen se guarda con su fuente y su suma de control, y cada prueba usa semillas aleatorias fijas, así que se puede volver a ejecutar.",
              "Las imágenes del manuscrito son de la Biblioteca Beinecke de la Universidad de Yale.",
              "El manuscrito sigue sin leerse."]),
]
NUEVAS_EN = [
    dict(etiqueta="TESTS 16 – 22", titulo="Word order: weak, not zero", veredicto=("Corrects test 3", DATO),
         puntos=["Shuffling the Voynich does not change decipherment hits (16, 20)",
                 "Measured properly, order carries 0.06–0.14 bits: languages 0.09–0.54, self-citation 0.01 (17)",
                 "Almost all of it is in the letters that touch between words",
                 "Same with other transliterations (21); Persian and Chagatai, no sign (22)"],
         voz=["Tests sixteen to twenty-two revisited word order.",
              "Shuffling the Voynich does not change what the decipherment finds, so that order helps no language we tried.",
              "But measured without the last word of each line, order is not zero, as test three said: it carries between zero point zero six and zero point one four bits, at the low end of the languages and far above a meaningless copied text.",
              "Almost all of that dependence lies in the letters that touch between one word and the next.",
              "Persian and Chagatai, the remaining languages of the period, do not fit either."]),
    dict(etiqueta="TEST 23", titulo="The herbal drawings", img="herbario", veredicto=("No relation", NO),
         puntos=["120 herbal pages, Beinecke images", "Similar plants do not share more words",
                 "After allowing for the quire and language A or B"],
         voz=["Test twenty-three used the manuscript's images for the first time, from the Beinecke Library.",
              "If the text described the plants, pages with similar plants would share vocabulary.",
              "They do not, once the quire and the language A or B of each page are allowed for."]),
    dict(etiqueta="TESTS 24 – 28", titulo="Generators, and the line as a unit", img="lineas", veredicto=("None reproduces it", NO),
         puntos=["Within the line, the strongest dependence between words of any text",
                 "Between one line and the next, none (27)",
                 "Bouchard-style generators, fake spaces and the Naibbe cipher: each mimics a part"],
         voz=["Test twenty-seven found that the line is a unit.",
              "Within each line, neighbouring words depend on each other more than in any other text we measured, and between one line and the next that dependence vanishes.",
              "In languages, by contrast, the text runs on from one line to the next.",
              "The generators we tried, such as a Bouchard-style one, fake spaces or Greshko's Naibbe cipher, each mimic a part, but none all of it at once."]),
    dict(etiqueta="TESTS 29 – 30", titulo="Abbreviated Latin and the zodiac", img="zodiaco", veredicto=("No sign", NO),
         puntos=["Abbreviating Latin like a scribe does not bring it closer (29)",
                 "Zodiac: 27–30 figures per sign, like the days of a month (30)",
                 "But their labels do not form a numbered calendar"],
         voz=["Abbreviating Latin the way medieval scribes did, with eighteen real manuscripts, does not bring it closer to the Voynich.",
              "In the zodiac, each sign has between twenty-seven and thirty figures, like the days of a month.",
              "But the labels of those figures do not form any numbered sequence, as a calendar would."]),
    dict(etiqueta="TESTS 31 – 36", titulo="A scribe who enciphers and pads", img="balneo", veredicto=("The best candidate", PARC),
         puntos=["A key that restarts on every line (31)", "40% copied padding (32)",
                 "Tuned: 9 of 12 features; plain Latin, 2.5 (36)", "Eight free parameters"],
         voz=["The best candidate we found is a scribe who enciphers with a key that restarts on every line.",
              "That gives both the shape of the words and the break in dependence at the line break.",
              "If the scribe also inserts forty percent padding words copied from what is already written, entropy, repeats and order come close to the Voynich.",
              "With its parameters tuned, it puts nine of twelve features inside what is measured in the manuscript, on texts the tuning had not seen.",
              "But there are eight free parameters: it is a promising result, not a proof."]),
    dict(etiqueta="TESTS 37 AND 47", titulo="Five hands, one system", img="escribas", veredicto=("Data", DATO),
         puntos=["A and B differ inside words 3–5× more than with another key (37)",
                 "Scribes 1, 2 and 3: herbal A, balneological B, stars B",
                 "They share the line-start rule (47)"],
         voz=["Currier's two languages, A and B, differ in how words are spelled inside three to five times more than this cipher would change with another key.",
              "But the scribes share rules.",
              "Here are three hands: scribe one in the herbal, in language A, scribe two in the balneological section and scribe three in the stars section, both in language B.",
              "All three follow the same rule when starting each line, as the next slide shows."]),
    dict(etiqueta="TESTS 39 AND 47", titulo="Line initials are linked", img="iniciales", veredicto=("Described by tavie, 2024", DATO),
         puntos=[f"f44v: {' '.join(SEQ[:12])}…", "The initial depends on the previous line's",
                 "Not in 25 languages, nor two lines apart", "Repeats avoided: 5.7% vs 14.1%"],
         voz=["This effect was described earlier by tavie, in 2024; here we measured it independently, with the same result.",
              "The first letter of each line depends on the first letter of the line before.",
              "On folio forty-four verso, the initials run t, y, t, y, o, t, o, t: the one from the line above is almost never repeated.",
              "None of the twenty-five languages measured does this, the effect does not reach two lines, and it appears in three scribes and four sections.",
              "It looks like an alternation rule of the writing system, not a hidden message."]),
    dict(etiqueta="TEST 48", titulo="The best scribe, examined", veredicto=("Half a pass", PARC),
         puntos=["Against each single section: as close as the sections to each other",
                 "A feature not used in tuning: line initials", "The scribe repeats the previous line's initial",
                 "The Voynich avoids it: −9 to −3 points (test 59)"],
         voz=["We examined the best scribe with data it had not seen.",
              "Against each single section of the manuscript, it is almost as close as the real sections are to each other.",
              "But it also links line initials, and does so the wrong way round: by repeating the initial of the line before, whereas the Voynich avoids it.",
              "So the scribe is missing an alternation rule at the start of each line."]),
    dict(etiqueta="TESTS 50 AND 51", titulo="A rule shared by every scribe", img="escribas", veredicto=("Data", DATO),
         puntos=["Avoiding repeats is not enough: some pairs are preferred (50)",
                 "All five hands prefer the same ones: o-q, d-q, q-c (51)",
                 "Mean correlation 0.44 (z 6.6), also between A and B",
                 "A table from scribe 1 predicts scribes 2 and 3"],
         voz=["We gave the scribe a rule to avoid repeating the initial of the line before.",
              "It gets the sign right, but it is not enough: besides avoiding repeats, the Voynich prefers certain pairs of initials, such as o followed by q, or d followed by q.",
              "Those preferences are the same in all five hands, and also across the two dialects, A and B: the mean correlation is zero point four four.",
              "A table taken only from the first scribe predicted the preferences of scribes two and three, in a check registered beforehand.",
              "But swapping the letter only when it would repeat does not reach their full strength: the preference affects every line."]),
    dict(etiqueta="TESTS 52 – 54", titulo="The link, put to every test", img="iniciales", veredicto=("It holds", DATO),
         puntos=["Same with Takahashi and with Claston (52)",
                 "It survives place on the page, length and layout (53)",
                 "It lies in the first glyph, not the word (54)",
                 "No rhyme: line ends play no part"],
         voz=["Then we put that link between initials to the test.",
              "It appears just the same with Takahashi's and Glen Claston's transliterations, so it is not a transcription error.",
              "It survives controls for the place in the paragraph and on the page, line length, and the layout around the drawings.",
              "And it lies only in the first glyph of the line: the whole word adds nothing, and the last letter of a line says nothing about the next. There is no rhyme."]),
    dict(etiqueta="TESTS 56 – 58 AND 61", titulo="No grid, no columns, no counter", img="estrellas", veredicto=("Ruled out", NO),
         puntos=["Only the first word is linked: no grid (56)",
                 "The column of initials holds nothing beyond its pairs (57)",
                 "No line number, parity or folio (58)",
                 "The margin table is not the one inside the line (61)"],
         voz=["Does the left margin hide anything else?",
              "If the text were written on a grid, the second, third or last words of consecutive lines would be linked too. Only the first is.",
              "The column of initials has no sequences longer than its pairs, and carries no counter of lines, parity or folios.",
              "And its table of preferences is not the grammar inside the lines: it is a separate rule, the same in both dialects of the manuscript."]),
    dict(etiqueta="TESTS 55, 59 AND 60", titulo="Looking for the exact rule", img="escribas", veredicto=("Very close", PARC),
         puntos=["Corrected measure: the avoidance is the Voynich's alone (59)",
                 "Table on every line: strength, but no avoidance (55)",
                 "Both rules together: link and avoidance in range (60)",
                 "Registered prediction: not fully met"],
         voz=["Reviewing the method, we found a bias: the control shuffle could pair a line with itself.",
              "Once corrected, the languages no longer avoid repetition: that avoidance belongs to the Voynich alone.",
              "Then we looked for the exact rule. Using the common table on every line gives the strength of the preferences, but loses the avoidance.",
              "Combining both rules, a scribe who swaps the initial with the common table on one line in ten, and also avoids repeating it, puts both the link and the avoidance within the Voynich range, on new texts.",
              "But the prediction registered beforehand is not fully met: it is very close, not a proof."]),
    dict(etiqueta="TESTS 62 – 66 AND 69", titulo="Where the rule lives", img="balneo", veredicto=("Finding", DATO),
         puntos=["Neither Latin copyists nor poets do it (62, 63)",
                 "The chain breaks at every paragraph (64)",
                 "Not in labels or radii; no separate ink pass (65, 66)",
                 "The column of initials hides no message (69)"],
         voz=["Did other scribes of the time do this? We measured Latin manuscripts with their real lines and poems with their verses: none links initials like this, although the same measure detects rhyme where there is any.",
              "In the Voynich, the chain breaks when the paragraph changes, and it does not appear between labels or along the radii of the diagrams.",
              "Nor does the ink suggest that the column of initials was written in a separate pass: the first word goes with its line.",
              "And read from top to bottom, the column hides no enciphered message in any of the twenty-six languages."]),
    dict(etiqueta="TESTS 67, 68, 70 AND 71", titulo="A single table of pairs", img="escribas", veredicto=("Very close", PARC),
         puntos=["Better calibrated, it meets 4 of 5 predictions (67)",
                 "The herbal B failure is lack of sample (70)",
                 "The table comes from neither shape nor an alphabet (68)",
                 "q, o and d are not a class; q weighs most (71)"],
         voz=["Calibrating the combined rule with more texts, the scribe meets four of the five predictions registered beforehand, on new texts. It narrowly misses the fifth: reproducing the preferences of scribes two and three.",
              "That miss is concentrated in scribe two's herbal pages, the group with the fewest lines. With so few, scribe two's own lines from another section would pass only six times in ten: it is not another rule, it is lack of sample. There is a single table.",
              "That table comes neither from the shape of the glyphs nor from an alphabet order.",
              "And although many initials lead to q, o or d, those glyphs are not a class: they are simply the most frequent. The largest piece of the rule is whether the next line starts with q."]),
    dict(etiqueta="TESTS 43 AND 49", titulo="The ink, word by word", img="tinta", veredicto=("Weak hint", PARC),
         puntos=["5,122 words, images at 2000 px", "The ink changes every few words",
                 "At a line change, more sudden rises: 5.9% vs 1.4%", "Net: +3.5 points [−0.3; 6.0]"],
         voz=["If the scribe dipped the pen at the start of each line, the line would also be a physical unit.",
              "With the images at two thousand pixels we measured the ink of five thousand one hundred and twenty-two words, one by one.",
              "A word's ink resembles that of the next word, and not at all that of the word three places on: the pen changes every few words.",
              "At a line change there are about four times more sudden rises in ink, but also more drops, because the two words are far apart.",
              "Allowing for that, a small excess remains, mostly on rectos, which does not reach significance."]),
    dict(etiqueta="OTHER TESTS", titulo="More hypotheses ruled out", veredicto=("Ruled out", NO),
         puntos=["Gibberish written by people: no line effect (35)", "One word per line, table records, nomenclator, numbers (38, 40–42)",
                 "Magic words of the Ars notoria and Hildegard's Lingua ignota (44, 45)",
                 "Classical Chinese with tones: vocabulary 4–5× smaller (46)"],
         voz=["Other ideas were ruled out.",
              "The gibberish people write has no line effect and has the entropy of a language.",
              "Neither one word of text per line, tables with fixed fields, a codebook nor tables of numbers fit.",
              "The magic words of the Ars notoria and Hildegard of Bingen's invented language behave like languages.",
              "And classical Chinese, one syllable per word, matches entropy and repeats, but has a vocabulary four to five times smaller and too much order."]),
]
FINAL_EN = [
    dict(etiqueta="WHAT REMAINS", titulo="So what is the Voynich?",
         puntos=["No language found underneath, in 71 tests", "Words from fixed parts, weak order, the line as a unit, many repeats",
                 "Closest: a systematic scribe who enciphers and pads", "Line initials follow a margin table of their own, shared by all"],
         voz=["So what is the Voynich?",
              "In seventy-one tests, no language appeared underneath.",
              "What needs explaining is a procedure that does four things at once: words built from parts in fixed positions, weak order between words, the line as a unit, and many repeats of similar words.",
              "Neither real languages, nor invented ones, nor spontaneous gibberish, nor codes manage it.",
              "The closest is a systematic scribe who enciphers with a key per line and pads by copying, and who picks each line's initial with a margin table of its own, shared by every scribe. With that rule it comes very close, but not all the way yet."]),
    dict(etiqueta="LIMITS", titulo="What these tests do not say",
         puntos=["They cover only the languages, ciphers and generators described", "The cipher rules are ours; others would give other figures",
                 "Every text and image is kept with its source and checksum", "Fixed seeds: every test can be rerun"],
         voz=["These results only cover the languages, ciphers and generators we described, and the cipher rules are ours: other rules would give other figures.",
              "Every text and image is kept with its source and checksum, and every test uses fixed random seeds, so it can be run again.",
              "The manuscript images are from Yale University's Beinecke Library.",
              "The manuscript is still unread."]),
]


# ----------------------------------------------------------------------------------------- resumen ejecutivo
# Primera diapositiva del vídeo. Se actualiza a mano cuando una prueba nueva cambia lo esencial (con su fecha).
RESUMEN_FECHA = {"es": "20 de diciembre de 2026", "en": "20 December 2026"}
RESUMEN_ES = dict(etiqueta="RESUMEN EJECUTIVO · " + RESUMEN_FECHA["es"].upper(), titulo="Lo esencial, hasta hoy",
    puntos=["Ninguna lengua debajo: 25 lenguas de la época, sin señal",
            "Palabras hechas de piezas fijas; la línea es la unidad",
            "Hallazgo: la inicial de cada línea depende de la anterior",
            "Regla propia del margen, común a los cinco escribas",
            "Mejor modelo: un escriba sistemático; cumple 4 de 5 predicciones"],
    voz=["Antes de empezar, lo esencial de lo que llevamos descubierto, a " + RESUMEN_FECHA["es"] + ".",
         "En setenta y una pruebas no ha aparecido ninguna lengua debajo del texto: veinticinco lenguas de la época, sin señal.",
         "Las palabras se construyen con piezas en posiciones fijas, y cada línea funciona como una unidad.",
         "El hallazgo más concreto es que la primera letra de cada línea depende de la de la línea anterior. Es una regla propia del margen izquierdo, distinta de la gramática de dentro de las líneas, y la comparten los cinco escribas en los dos dialectos del manuscrito.",
         "Lo que más se acerca es un escriba sistemático que cifra con una clave por línea, rellena copiando palabras y elige la inicial de cada línea con esa tabla común: en textos nuevos cumple cuatro de las cinco predicciones registradas de antemano, pero todavía no todas."])
RESUMEN_EN = dict(etiqueta="EXECUTIVE SUMMARY · " + RESUMEN_FECHA["en"].upper(), titulo="The key points so far",
    puntos=["No language underneath: 25 period languages, no sign",
            "Words built from fixed parts; the line is the unit",
            "Finding: each line's initial depends on the previous one",
            "A margin rule of its own, shared by all five scribes",
            "Best model: a systematic scribe; meets 4 of 5 predictions"],
    voz=["Before we begin, here are the key points of what we have found so far, as of " + RESUMEN_FECHA["en"] + ".",
         "In seventy-one tests, no language has appeared underneath the text: twenty-five languages of the period, with no sign.",
         "Words are built from parts in fixed positions, and each line works as a unit.",
         "The most concrete finding is that the first letter of each line depends on that of the line before. It is a rule of the left margin, separate from the grammar inside the lines, and all five scribes share it, in both dialects of the manuscript.",
         "The closest model is a systematic scribe who enciphers with a key per line, pads by copying words and picks each line's initial with that common table: on new texts it meets four of the five predictions registered beforehand, but not all of them yet."])


# ----------------------------------------------------------------------------------------- montaje de la lista
def ampliar(base):
    base = [dict(s) for s in base]
    for s in base:
        s["etiqueta"] = s.get("etiqueta", "").replace(" DE 15", " DE 71").replace(" OF 15", " OF 71")
    portada, datos, mirada, pruebas = base[0], base[1], base[2], base[3:14]
    portada["portada"] = True
    if L == "es":
        portada.update(sub="Setenta y una pruebas. Ninguna traducción.",
                       voz=["Con todo esto en mente, nos hicimos una pregunta sencilla: ¿qué clase de texto es?",
                            "A lo largo de setenta y una pruebas comparamos el manuscrito con lenguas de su época, con cifrados y con generadores de texto sin sentido.",
                            "Cada prueba llevaba sus controles, para saber qué podían detectar nuestros métodos y qué no."])
        datos["puntos"] = datos["puntos"][:3] + ["Imágenes: Beinecke MS 408 (Yale), desde la prueba 23"]
    else:
        portada.update(sub="Seventy-one tests. No translation.",
                       voz=["With all this in mind, we asked a simple question: what kind of text is it?",
                            "Over seventy-one tests we compared the manuscript with languages of its time, with ciphers and with generators of meaningless text.",
                            "Every test came with controls, so that we knew what our methods could detect, and what they could not."])
        datos["puntos"] = datos["puntos"][:3] + ["Images: Beinecke MS 408 (Yale), from test 23 on"]
    datos.pop("eva", None)
    datos["img"] = "f1r"
    # prueba 3: la prueba 17 corrigió la medida del orden
    p3 = pruebas[2]
    p3["puntos"] = list(p3["puntos"])
    if L == "es":
        p3["puntos"][1] = "Voynich: casi nada; la prueba 17 lo corrige a 0,06–0,14 bits, orden débil"
        p3["voz"] = [v if not v.startswith("En el Voynich no aporta nada") else
                     "En el Voynich casi no aporta nada, como en los generadores de galimatías; más adelante veremos que, medido mejor, el orden es débil pero no nulo." for v in p3["voz"]]
    else:
        p3["puntos"][1] = "Voynich: almost nothing; test 17 corrects it to 0.06–0.14 bits, weak order"
        p3["voz"] = [v if not v.startswith("In the Voynich it carries nothing") else
                     "In the Voynich it carries almost nothing, as in gibberish generators; later we will see that, measured better, the order is weak but not zero." for v in p3["voz"]]
    pruebas[5]["img"] = "f88r"                     # prueba 6: etiquetas de tarros y raíces
    pruebas[5].pop("fig", None)
    nuevas, final = (NUEVAS_ES, FINAL_ES) if L == "es" else (NUEVAS_EN, FINAL_EN)
    resumen = dict(RESUMEN_ES if L == "es" else RESUMEN_EN)
    return [resumen] + INTRO + [portada, datos, mirada] + pruebas + nuevas + final
