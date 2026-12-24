"""Página de introducción para GitHub: docs/intro.es.md y docs/intro.md.

GitHub enseña el código de los HTML, no la página. Este script pasa a Markdown la infografía de video/index.html (español) y video/intro_en.html
(inglés), sin cambiar sus textos, y le añade todas las pruebas del repositorio, tomadas de los README. Así no hay que mantener nada dos veces:
si cambian la infografía o los README, se vuelve a ejecutar.

Uso: python3 -I analisis/generar_intro.py .
"""
import ast
import html
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
IMG = "img/pruebas/"
YALE = "Beinecke MS 408, Yale University Library"


def md(x):
    """HTML en línea → Markdown."""
    x = re.sub(r'<span class="eva">(.*?)</span>', r"`\1`", x)
    x = re.sub(r"</?i>", "*", re.sub(r"</?b>", "**", x))
    x = re.sub(r'<a href="([^"]+)">(.*?)</a>', r"[\2](\1)", x)
    return html.unescape(re.sub(r"<[^>]+>", "", x)).replace("|", "\\|").strip()


def tabla(cab, filas, centradas=()):
    sep = [":--:" if k in centradas else ":--" for k in range(len(cab))]
    return "\n".join("| " + " | ".join(f) + " |" for f in [cab, sep, *filas])


def intro(L):
    es = L == "es"
    t = (lambda a, b: a if es else b)
    s = (ROOT / "video" / t("index.html", "intro_en.html")).read_text(encoding="utf-8")
    r = (ROOT / t("README.es.md", "README.md")).read_text(encoding="utf-8")
    datos = {k: ast.literal_eval(re.search(rf"const {k}=(\[.*?\]);\n", s, re.S).group(1)) for k in ("events", "secs", "hyps", "fails", "news", "ai")}
    sec = {k: re.search(rf'<section[^>]*id="{k}".*?</section>', s, re.S).group(0) for k in ("historia", "texto", "hipotesis", "fallidas", "frontera", "ia", "fuentes")}
    h2 = lambda k: md(re.search(r"<h2>(.*?)</h2>", sec[k], re.S).group(1))     # noqa: E731
    ps = lambda k: [md(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", sec[k], re.S)]     # noqa: E731
    ths = lambda k: [md(x) for x in re.findall(r"<th>(.*?)</th>", sec[k])]     # noqa: E731

    # --- las pruebas, por grupos, desde el README
    todas = r[r.index(t("## Todas las pruebas, en orden\n", "## All the tests, in order\n")):r.index(t("## Hallazgos principales\n", "## Key findings\n"))]
    grupos = []
    for g in re.split(r"^### ", todas, flags=re.M)[1:]:
        tit, cuerpo = g.split("\n", 1)
        a, b = (int(x) for x in re.match(r"(\d+) (?:a|to) (\d+)", tit).groups())
        objetivo = re.sub(r" \[[^\]]+\]\(#[^)]+\)\.", "", cuerpo.strip().split("\n\n")[0])
        fig = re.search(rf"!\[([^\]]*)\]\(docs/img/pruebas/({a:03d}_{b:03d}_[^)]+)\)\n\n(\*[^\n]+\*)\n", r)
        filas = "\n".join(re.findall(r"^\|.*$", cuerpo, re.M))
        grupos.append((a, b, tit.split(" · ")[1].strip(), objetivo, fig.groups(), filas))
    total = grupos[-1][1]
    hay = [n for g in grupos for a, b in re.findall(r"^\| (\d+)(?:[–-](\d+))? \|", g[5], re.M) for n in range(int(a), int(b or a) + 1)]
    assert hay == list(range(1, total + 1)), "faltan pruebas en las tablas del README"
    reciente = re.search(r"\*\*(?:En una frase|In one sentence):\*\* (.*?)\n\n", r, re.S).group(1)

    parrafo = lambda k, n=0: ps(k)[n]     # noqa: E731
    T = ps("texto")
    ST = {k: v for k, v in re.findall(r"(\w+):\['([^']+)','", re.search(r"const ST=.*", s).group(0))}
    anc = lambda x: re.sub(r"[^\w\- ]", "", x.lower()).replace(" ", "-")     # noqa: E731
    h_pruebas = t(f"Lo que hemos probado aquí: {total} pruebas", f"What we have tested here: {total} tests")
    nav = [md(x) for x in re.findall(r"<a href=\"#\w+\">(.*?)</a>", re.search(r"<nav.*?</nav>", s, re.S).group(0))]
    enl = [f"[{n}](#{anc(h2(k))})" for n, k in zip(nav, sec)]
    enl.insert(3, f"[{t('Nuestras pruebas', 'Our tests')}](#{anc(h_pruebas)})")

    o = [f"# {md(re.search(r'<h1>(.*?)</h1>', s).group(1))}",
         t("[English](intro.md) · **Español**", "**English** · [Español](intro.es.md)"),
         t("[← Volver a las pruebas](../README.es.md)", "[← Back to the tests](../README.md)"),
         md(re.search(r'<p class="dek">(.*?)</p>', s, re.S).group(1)),
         f"![{t('Cinco páginas del manuscrito, una por sección', 'Five pages of the manuscript, one per section')}](img/intro_secciones.jpg)",
         "*" + t("De izquierda a derecha: herbario (folio 2r), zodíaco (71r), sección balneológica (78r), farmacéutica (88r) y recetas (103r).",
                 "Left to right: herbal (folio 2r), zodiac (71r), balneological section (78r), pharmaceutical (88r) and recipes (103r).") + f" {YALE}.*",
         f"**{t('Ir a', 'Jump to')}:** " + " · ".join(enl),
         "---", f"## {t('El libro en cinco datos', 'The book in five facts')}",
         tabla([t("Dato", "Fact"), t("Qué es", "What it is")], [[f"**{md(a)}**", md(b)] for a, b in re.findall(r'<div class="fact"><b>(.*?)</b><span>(.*?)</span></div>', s, re.S)], (0,)),
         md(re.search(r'<p class="cap">(.*?)</p>', s, re.S).group(1)),
         "---", f"## {h2('historia')}", parrafo("historia"),
         tabla([t("Año", "Year"), t("Hito", "Milestone"), t("Qué pasó", "What happened")],
               [[{1404: "1404–38", 1600: t("h. 1600", "c. 1600"), 1608: t("antes de 1622", "before 1622")}.get(y, str(y)), f"**{md(a)}**", md(b)] for y, a, b in datos["events"]], (0,)),
         "---", f"## {h2('texto')}", T[0], T[1],
         f"![{grupos[0][4][0]}]({IMG}{grupos[0][4][1]})", grupos[0][4][2],
         tabla([t("Prefijo", "Prefix"), t("Núcleo", "Core"), t("Sufijo", "Suffix"), t("Palabra", "Word")], [["`qo`", "`ked`", "`y`", "`qokedy`"]], (0, 1, 2, 3)),
         T[2], f"### {md(re.search(r'<h3>(.*?)</h3>', sec['texto']).group(1))}", T[3],
         tabla([t("Sección", "Section"), t("Páginas", "Pages")], [[a, str(b)] for a, b in datos["secs"]], (1,)), T[4],
         "---", f"## {h2('hipotesis')}", parrafo("hipotesis")]
    favor, contra, nombres = t(("A favor", "En contra", "Nombres clave"), ("For", "Against", "Key names"))
    nuestras = t(
        ["25 textos en lenguas de la época no dan ninguna señal, y un diccionario estricto tampoco (pruebas 1 a 22 y 77). Con un método que sí lee sus controles, tampoco encajan el hebreo ni el italiano por sílabas (prueba 128), ni el latín por sílabas en el Voynich B (prueba 132). A favor queda un indicio: los párrafos acaban como en una lengua (prueba 109), aunque un texto sin mensaje puede imitarlo con un gesto (prueba 114). Y saber qué palabras van delante no ayuda a acertar la siguiente: 0,000 bits por palabra, cuando en doce textos de lengua sin cifrar ayuda entre 0,02 y 0,68 (prueba 141).",
         "No encajan ni la sustitución simple ni casi ninguno de los cifrados de la época que se han probado (pruebas 1, 2 y 7). El Naibbe da la forma de las palabras, pero no su secuencia (prueba 28), atacar el texto como si lo fuera no da nada legible (prueba 96) y, al partir las palabras, pierde los finales de párrafo, que un cifrado que las respete sí conserva (prueba 115). Pero cambiar letras por piezas, palabra por palabra, tampoco basta: el mejor cifrado acierta 11,8 de 32 rasgos, y un escriba sin mensaje, 25,1 (prueba 125). Con relleno copiado llega a 20,4 (prueba 136). Y un latín o italiano cifrado letra a letra se habría leído sin la clave hasta con un 80 % de relleno (prueba 135). Un mensaje que ocupara todas las palabras, con un cifrado que las respete, habría dejado orden entre ellas, y no lo hay; con la mitad o menos, la medida ya no lo vería (pruebas 139 y 141). Leer como el mismo signo los que más se intercambian tampoco descubre nada (prueba 142).",
         "Un escriba sin mensaje imita cada vez más rasgos, pero ninguno los da todos: el mejor acierta 4,2 de 8 que no se le enseñaron, y el propio Voynich, 7,8 (prueba 110). Copiar de lo que se tiene a la vista ya da «palabras de tema» (prueba 120), y unas voces mágicas sin sentido juntan palabras largas con largas como el Voynich (prueba 117). Dos gestos más le dan también lo que pasa en los extremos de la línea (prueba 124). Y se parece tanto al Voynich A como al B, sin imitar a ninguno (prueba 137). Pero nuestros escribas copian demasiado: en el Voynich, copiar o retocar lo ya escrito en la página explica entre 4 y 24 veces menos que en ellos, y lo que más explica es el sitio en la línea (prueba 140). Un predictor sin teoría no ve nada más (prueba 143)."],
        ["25 texts in languages of the period give no signal, nor does a strict dictionary (tests 1 to 22 and 77). With a method that does read its controls, neither Hebrew nor Italian by syllables fits (test 128), nor does Latin by syllables in Voynich B (test 132). One hint remains in favour: paragraphs end as they do in a language (test 109), although a text without a message can imitate it with one gesture (test 114). And knowing which words come before does not help to guess the next one: 0.000 bits per word, where in twelve plain-language texts it helps by 0.02 to 0.68 (test 141).",
         "Neither simple substitution nor almost any of the period ciphers tried fits (tests 1, 2 and 7). The Naibbe gives the shape of the words, but not their sequence (test 28), attacking the text as if it were one yields nothing readable (test 96) and, by splitting the words, it loses the paragraph endings, which a cipher that respects them does keep (test 115). But replacing letters with pieces, word by word, is not enough either: the best cipher gets 11.8 of 32 features, and a scribe without a message, 25.1 (test 125). With copied filler it reaches 20.4 (test 136). And Latin or Italian enciphered letter by letter would have been read without the key even with 80% filler (test 135). A message filling every word, with a cipher that respects words, would have left order among them, and there is none; with half the words or fewer, the measure would no longer see it (tests 139 and 141). Reading as the same glyph those that swap most often reveals nothing either (test 142).",
         "A scribe without a message imitates more and more features, but none gives them all: the best gets 4.2 of 8 it was not shown, and the Voynich itself, 7.8 (test 110). Copying from what is in sight already gives “topic words” (test 120), and some meaningless magic words put long words with long words as the Voynich does (test 117). Two more gestures also give it what happens at the edges of the line (test 124). And it resembles Voynich A as much as B, without imitating either (test 137). But our scribes copy too much: in the Voynich, copying or altering what is already written on the page explains 4 to 24 times less than in them, and what explains most is the place in the line (test 140). A theory-free predictor sees nothing more (test 143)."])
    for (_, tag, tit, que, a, c, n), nu in zip(datos["hyps"], nuestras):
        o += [f"### {md(tag)}. {md(tit)}", md(que),
              f"- **{favor}.** {md(a)}\n- **{contra}.** {md(c)}\n- **{nombres}.** {md(n)}\n- **{t('Lo que añaden nuestras pruebas', 'What our tests add')}.** {nu}"]
    o += ["---", f"## {h_pruebas}",
          t("Este repositorio pone a prueba esas hipótesis una a una. Cada prueba lleva controles que muestran qué puede detectar el método y, en las más recientes, una predicción sellada antes de mirar.",
            "This repository tests those hypotheses one by one. Each test has controls that show what the method can detect and, in the most recent ones, a prediction sealed before looking."),
          f"**{t('Dónde estamos', 'Where we stand')}.** {' '.join(reciente.split())[0].upper()}{' '.join(reciente.split())[1:]} "
          + t("Las conclusiones de cada tanda están en [Cambios recientes](../README.es.md#cambios-recientes-y-conclusiones).", "The conclusions of each batch are in [Recent changes](../README.md#recent-changes-and-conclusions).")]
    if aviso := re.search(r"^> \[!IMPORTANT\]\n((?:>.*\n)+)", r, re.M):     # el punto de parada del README, mientras lo lleve
        o.append("> [!IMPORTANT]\n" + aviso.group(1).rstrip().replace("](#", f"](../{t('README.es.md', 'README.md')}#"))
    for k, (a, b, tit, obj, (alt, f, pie), filas) in enumerate(grupos):
        o += [f"### {t('Pruebas', 'Tests')} {a} {t('a', 'to')} {b} · {tit}", obj]
        if k:     # la del primer grupo ya ilustra el apartado del texto
            o += [f"![{alt}]({IMG}{f})", pie]
        o += [f"<details>\n<summary>{t(f'Ver las {b - a + 1} pruebas', f'See the {b - a + 1} tests')}</summary>\n\n{filas}\n\n</details>"]
    o += ["---", f"## {h2('fallidas')}", parrafo("fallidas"), tabla(ths("fallidas"), [[f[0], f"**{md(f[1])}**", md(f[2]), md(f[3])] for f in datos["fails"]], (0,)),
          "---", f"## {h2('frontera')}", parrafo("frontera")]
    for f, tit, txt, est in datos["news"]:
        o += [f"### {md(tit)}", f"**{md(f)}** · *{md(est)}*", md(txt)]
    ia = ps("ia")
    claves = [f"- **{a}**: {md(b)}." for a, b in re.findall(r'<span class="chip"[^>]*>(.*?)</span>(.*?)</span>', re.search(r'<div class="keys">.*?</div>', sec["ia"], re.S).group(0))]
    o += ["---", f"## {h2('ia')}", ia[0], "> " + ia[1],
          tabla(ths("ia"), [[md(f[0]), f"**{md(f[1])}**. {md(f[2])}", md(f[3]), md(f[4]), ST[f[5]]] for f in datos["ai"]], (0, 4)),
          "\n".join(claves), ia[2],
          "---", f"## {h2('fuentes')}", "\n".join(f"{k}. {md(x)}" for k, x in enumerate(re.findall(r"<li>(.*?)</li>", sec["fuentes"], re.S), 1)),
          t("*Texto de la infografía [`video/index.html`](../video/index.html), de diciembre de 2026, con las pruebas de este repositorio añadidas. Página creada con [`analisis/generar_intro.py`](../analisis/generar_intro.py).*",
            "*Text of the infographic [`video/intro_en.html`](../video/intro_en.html), December 2026, with this repository's tests added. Page built with [`analisis/generar_intro.py`](../analisis/generar_intro.py).*")]
    out = ROOT / "docs" / t("intro.es.md", "intro.md")
    out.write_text("\n\n".join(o) + "\n", encoding="utf-8")
    print("escrito", out.relative_to(ROOT), f"{total} pruebas en {len(grupos)} grupos")


for L in ("es", "en"):
    intro(L)
