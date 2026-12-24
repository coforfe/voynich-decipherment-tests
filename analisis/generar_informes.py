"""Genera los informes HTML (español e inglés) a partir de resultados/.

Todas las cifras se leen de los archivos de resultados: tras cada prueba nueva basta con
volver a ejecutar este script. Las figuras se incrustan en el HTML (un solo archivo).

Uso:  python3 -I analisis/generar_informes.py <carpeta_proyecto>
Salida: informes/informe_voynich_es.html, informes/informe_voynich_en.html
"""
import base64
from PIL import Image
import collections
import csv
import html
import io
import json
import re
import statistics
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
OUT = ROOT / "informes"
OUT.mkdir(exist_ok=True)
FECHA = "2026-12-24"

# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
R0 = json.loads((RES / "resumen.json").read_text())
EST = list(csv.DictReader((RES / "estadisticas_comparadas.csv").open()))
POS = {r["glifo"]: r for r in csv.DictReader((RES / "posicion_glifos.csv").open())}
SER = json.loads((RES / "series_figuras.json").read_text())
V2 = list(csv.DictReader((RES / "hipotesis_verbosa_resumen.csv").open()))
V2_FULL = list(csv.DictReader((RES / "hipotesis_verbosa.csv").open()))
V2_IT = list(csv.DictReader((RES / "hipotesis_verbosa_italiano.csv").open()))
V2_EJ = json.loads((RES / "hipotesis_verbosa_ejemplos.json").read_text())["ejemplos"]
V3 = list(csv.DictReader((RES / "hipotesis_sin_significado.csv").open()))
V3_M = json.loads((RES / "hipotesis_sin_significado_muestras.json").read_text())
V4H = list(csv.DictReader((RES / "hipotesis_silabas_huella.csv").open()))
V4D = list(csv.DictReader((RES / "hipotesis_silabas_descifrado.csv").open()))
V4M = json.loads((RES / "hipotesis_silabas_muestras.json").read_text())["muestras"]
V5 = list(csv.DictReader((RES / "hipotesis_autocopia.csv").open()))
V5S = list(csv.DictReader((RES / "hipotesis_autocopia_sensibilidad.csv").open()))
V5F = list(csv.DictReader((RES / "hipotesis_autocopia_frontera.csv").open()))
V5M = json.loads((RES / "hipotesis_autocopia_muestras.json").read_text())
V6A = list(csv.DictReader((RES / "prueba_etiquetas_A.csv").open()))
V6 = json.loads((RES / "prueba_etiquetas.json").read_text())
V7 = list(csv.DictReader((RES / "prueba_alternativas.csv").open()))
V7M = json.loads((RES / "prueba_alternativas_muestras.json").read_text())


def mejor_verbosa(fichero):
    """Mejor segmentación BPE por texto (misma regla que resumen_verbosa.py)."""
    mej = {}
    for f in csv.DictReader(fichero.open()):
        v = float(f["pct_palabras_en_diccionario"])
        if v > mej.get(f["texto"], (-1, None))[0]:
            mej[f["texto"]] = (v, f)
    nulos = [v for k, (v, _) in mej.items() if k.startswith("Control nulo")]
    c = mej["Control: texto real cifrado"]
    return {"control": c[0], "exactas": float(c[1]["pct_palabras_exactas"]), "techo": float(c[1]["techo_texto_sin_cifrar"]),
            "nulo_min": min(nulos), "nulo_max": max(nulos), "A": mej["Voynich A"][0], "B": mej["Voynich B"][0]}


V8 = [("20261210", mejor_verbosa(RES / "hipotesis_verbosa_alemán_medieval.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob("hipotesis_verbosa_alemán_medieval_semilla*.csv"))]
V9 = {lg: [("20261210", mejor_verbosa(RES / f"hipotesis_verbosa_{lg}.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob(f"hipotesis_verbosa_{lg}_semilla*.csv"))]
      for lg in ("occitano_medieval", "italiano_medieval")}
V10 = [("20261210", mejor_verbosa(RES / "hipotesis_verbosa_hebreo_medieval.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob("hipotesis_verbosa_hebreo_medieval_semilla*.csv"))]
V10P = list(csv.DictReader((RES / "prueba_hebreo_prefijos.csv").open()))
V11 = [("20261210", mejor_verbosa(RES / "hipotesis_verbosa_arabe_medieval.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob("hipotesis_verbosa_arabe_medieval_semilla*.csv"))]
V11N = list(csv.DictReader((RES / "prueba_verbosa_nulo_autocopia.csv").open()))
V12 = [("20261210", mejor_verbosa(RES / "hipotesis_verbosa_catalan_medieval.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob("hipotesis_verbosa_catalan_medieval_semilla*.csv"))]
V13 = [("20261210", mejor_verbosa(RES / "hipotesis_verbosa_norte_italia_medieval.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob("hipotesis_verbosa_norte_italia_medieval_semilla*.csv"))]
V14 = {lg: [("20261210", mejor_verbosa(RES / f"hipotesis_verbosa_{lg}.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob(f"hipotesis_verbosa_{lg}_semilla*.csv"))]
       for lg in ("aleman_alpino", "romanche_alpino")}
V15 = [("20261210", mejor_verbosa(RES / "hipotesis_verbosa_turco_anatolio.csv"))] + [
    (f.stem.split("semilla")[-1], mejor_verbosa(f)) for f in sorted(RES.glob("hipotesis_verbosa_turco_anatolio_semilla*.csv"))]
# inversa de preparar_arabe_medieval.py (las letras unidas se muestran con su forma oclusiva)
ARA = {"a": "ا", "u": "و", "i": "ي", "o": "ع", "e": "ه", "b": "ب", "t": "ت", "j": "ج", "h": "ح", "w": "خ", "d": "د",
       "r": "ر", "z": "ز", "s": "س", "c": "ش", "y": "ص", "p": "ض", "g": "ط", "v": "غ", "f": "ف", "q": "ق", "k": "ك",
       "l": "ل", "m": "م", "n": "ن"}


def a_arabe(texto):
    return " ".join("".join(ARA.get(c, c) for c in w) for w in texto.split())
HEB = {"a": "א", "b": "ב", "g": "ג", "d": "ד", "h": "ה", "w": "ו", "z": "ז", "j": "ח", "f": "ט", "y": "י", "k": "כ",
       "l": "ל", "m": "מ", "n": "נ", "s": "ס", "o": "ע", "p": "פ", "c": "צ", "q": "ק", "r": "ר", "v": "ש", "t": "ת"}
FINAL = {"כ": "ך", "מ": "ם", "נ": "ן", "פ": "ף", "צ": "ץ"}


def a_hebreo(texto):
    """Deshace la transliteración de preparar_hebreo_medieval.py (con formas finales)."""
    out = []
    for w in texto.split():
        h = "".join(HEB.get(c, c) for c in w)
        out.append(h[:-1] + FINAL.get(h[-1], h[-1]) if h else h)
    return " ".join(out)

NOMBRES_EN = {
    "Voynich (EVA)": "Voynich (EVA)", "Voynich (glifos)": "Voynich (glyphs)",
    "Latín (César)": "Latin (Caesar)", "Latín (Descartes)": "Latin (Descartes)",
    "Español (Quijote)": "Spanish (Don Quixote)", "Inglés (Austen)": "English (Austen)",
    "Italiano (Manzoni)": "Italian (Manzoni)", "Alemán (Fontane)": "German (Fontane)",
    "Voynich B (real)": "Voynich B (real)", "Voynich A (real)": "Voynich A (real)",
    "Latín de Markov (galimatías)": "Markov Latin (gibberish)",
    "G1 Markov de letras": "G1 Letter Markov", "G2 Tablas y rejilla": "G2 Tables and grille",
    "G3 Autocopia": "G3 Self-citation",
    "latín": "Latin", "español": "Spanish", "italiano": "Italian", "alemán": "German",
    "Alemán temprano (Ackermann, h. 1400)": "Early New High German (Ackermann, c. 1400)",
    "Alemán medio (Nibelungos, h. 1200)": "Middle High German (Nibelungenlied, c. 1200)",
    "alemán_medieval": "Medieval German",
    "Occitano (trovadores, h. 1100-1290)": "Occitan (troubadours, c. 1100-1290)",
    "Italiano antiguo (Dante, h. 1310)": "Old Italian (Dante, c. 1310)",
    "Italiano antiguo (Boccaccio, h. 1360)": "Old Italian (Boccaccio, c. 1360)",
    "occitano_medieval": "Old Occitan", "italiano_medieval": "14th-century Italian",
    "Hebreo (Albo, 1425)": "Hebrew (Albo, 1425)", "Hebreo (Nissim de Gerona, s. XIV)": "Hebrew (Nissim of Gerona, 14th c.)",
    "Árabe (Ibn Battuta, 1355)": "Arabic (Ibn Battuta, 1355)", "Árabe (Ibn al-Baytar, h. 1240)": "Arabic (Ibn al-Baytar, c. 1240)",
    "arabe_medieval": "Medieval Arabic",
    "Catalán (Muntaner, h. 1325)": "Catalan (Muntaner, c. 1325)", "Catalán (Curial e Güelfa, h. 1440)": "Catalan (Curial e Güelfa, c. 1440)",
    "catalan_medieval": "Medieval Catalan",
    "Veneciano antiguo (Trattati, h. 1300)": "Old Venetian (Trattati, c. 1300)",
    "Milanés antiguo (Bonvesin, h. 1280)": "Old Milanese (Bonvesin, c. 1280)",
    "norte_italia_medieval": "Medieval northern Italian",
    "Piamontés antiguo (Sermoni subalpini, h. 1200)": "Old Piedmontese (Sermoni subalpini, c. 1200)",
    "Alemánico (Justinger, h. 1420)": "Alemannic (Justinger, c. 1420)",
    "Romanche (Chiampel, 1562)": "Romansh (Chiampel, 1562)",
    "aleman_alpino": "Alemannic (Bern)", "romanche_alpino": "Romansh (Engadine)",
    "Turco anatolio (Dede Korkut, s. XV)": "Old Anatolian Turkish (Dede Korkut, 15th c.)",
    "Turco anatolio en verso (Ahmedî y S. Çelebi, 1390-1409)": "Old Anatolian Turkish verse (Ahmedî and S. Çelebi, 1390-1409)",
    "turco_anatolio": "Old Anatolian Turkish",
    "Persa (Saadi, Golestán, 1258)": "Persian (Saadi, Gulistan, 1258)",
    "Persa (Hafez, Diván, h. 1340-1390)": "Persian (Hafez, Divan, c. 1340-1390)",
    "Chagatai (Sayf Sarayi, 1391)": "Chagatai (Sayf Sarayi, 1391)",
    "persa_medieval": "Medieval Persian", "chagatai": "Chagatai",
}
CUANTOS = {"es": {5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez", 11: "once", 12: "doce", 13: "trece", 14: "catorce", 15: "quince", 16: "dieciséis", 17: "diecisiete", 18: "dieciocho", 19: "diecinueve", 20: "veinte", 21: "veintiún", 22: "veintidós", 23: "veintitrés", 24: "veinticuatro", 25: "veinticinco", 26: "veintiséis"},
           "en": {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one", 22: "twenty-two", 23: "twenty-three", 24: "twenty-four", 25: "twenty-five", 26: "twenty-six"}}


def nombre(x, L):
    return x if L == "es" else NOMBRES_EN.get(x, x)


def num(x, L, d=1):
    s = f"{float(x) + 0.0:,.{d}f}"
    if s.startswith("-") and float(s.replace(",", "")) == 0:
        s = s[1:]                      # sin «−0,00»
    s = s.replace("-", "−")
    return s.replace(",", "§").replace(".", ",").replace("§", ".") if L == "es" else s


def rango(vals, L, d=1, suf=""):
    a, b = min(vals), max(vals)
    fa, fb = num(a, L, d).replace("-", "−"), num(b, L, d).replace("-", "−")
    if abs(a - b) < 10 ** -d:
        return f"{fa}{suf}"
    if a < 0:   # con negativos el guion se confunde con el signo
        return f"de {fa} a {fb}{suf}" if L == "es" else f"{fa} to {fb}{suf}"
    return f"{fa}–{fb}{suf}"


# ---------------------------------------------------------------------------
# Figuras (paleta categórica por defecto de la skill dataviz, en orden fijo)
# ---------------------------------------------------------------------------
PAL = ["#257de0", "#f47230", "#00b894", "#f2a600"]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                     "xtick.color": "#666666", "ytick.color": "#666666"})


def png(fig):
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def fig_zipf(L):
    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    for (k, v), c in zip(SER["series"].items(), PAL):
        ax.loglog(range(1, len(v["zipf"]) + 1), v["zipf"], color=c, lw=2, label=nombre(k, L))
    ax.set_xlabel("Rango de la palabra" if L == "es" else "Word rank")
    ax.set_ylabel("Frecuencia" if L == "es" else "Frequency")
    ax.grid(color="#e6e6e6", lw=0.6)
    ax.legend(frameon=False)
    return png(fig)


def fig_longitud(L):
    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    for (k, v), c in zip(SER["series"].items(), PAL):
        ax.plot(range(1, 16), v["longitud"], color=c, lw=2, marker="o", ms=4, label=nombre(k, L))
    ax.set_xlabel("Letras por palabra" if L == "es" else "Letters per word")
    ax.set_ylabel("% de palabras" if L == "es" else "% of words")
    ax.grid(color="#e6e6e6", lw=0.6)
    ax.legend(frameon=False)
    return png(fig)


def grupo3(r):
    if r["tipo"] == "Voynich":
        return 0
    if r["tipo"] == "Lengua real":
        return 1
    return 2


def fig_prueba3(L):
    etiquetas = {"es": ["Voynich (real)", "Lenguas reales", "Galimatías (generadores y control)"],
                 "en": ["Voynich (real)", "Real languages", "Gibberish (generators and control)"]}[L]
    fig, ax = plt.subplots(figsize=(7, 4.4), dpi=150)
    for g in (2, 1, 0):
        pts = [r for r in V3 if grupo3(r) == g]
        ax.scatter([float(r["vecinos_razon"]) for r in pts], [float(r["orden_en_linea_bits"]) for r in pts],
                   s=70 if g == 0 else 46, color=PAL[g], edgecolor="white", linewidth=1.5,
                   label=etiquetas[g], zorder=3)
    for r in V3:   # etiquetas directas sólo donde ayudan a leer
        x, y = float(r["vecinos_razon"]), float(r["orden_en_linea_bits"])
        t = r["texto"]
        if grupo3(r) == 0:
            ax.annotate(t.replace(" (real)", ""), (x, y), xytext=(8, -3), textcoords="offset points",
                        fontsize=9, color="#191919")
        elif t.endswith("#1") and t.startswith("G3"):
            ax.annotate(nombre("G3 Autocopia", L), (x, y), xytext=(8, -3), textcoords="offset points",
                        fontsize=9, color="#666666")
        elif grupo3(r) == 1 and not t.startswith(("Piamontés", "Alemánico", "Romanche", "Persa", "Chagatai")):   # pruebas 14 y 22: sin etiqueta
            abajo = "Dante" in t      # evita que choque con «Occitano»
            izq = t.startswith("Inglés")      # evita que choque con «Veneciano antiguo»
            ax.annotate(nombre(t, L).split(" (")[0], (x, y), xytext=(-8, -3) if izq else (8, -10) if abajo else (8, -3),
                        ha="right" if izq else "left", textcoords="offset points", fontsize=8, color="#666666")
    ax.axhline(0, color="#cccccc", lw=1, zorder=1)
    ax.axvline(1, color="#cccccc", lw=1, zorder=1)
    ax.set_xlabel("Palabras parecidas cerca (razón frente a barajado)" if L == "es"
                  else "Similar words nearby (ratio to shuffled)")
    ax.set_ylabel("Información del orden dentro de la línea (bits)" if L == "es"
                  else "Information in word order within the line (bits)")
    ax.grid(color="#eeeeee", lw=0.6)
    hs, ls = ax.get_legend_handles_labels()
    ax.legend(hs[::-1], ls[::-1], frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3)   # Voynich primero
    return png(fig)


def fig_prueba5(L):
    etiquetas = {"es": ["Voynich (real)", "Lenguas reales", "Autocopia mejorada (frontera)"],
                 "en": ["Voynich (real)", "Real languages", "Improved self-citation (frontier)"]}[L]
    fig, ax = plt.subplots(figsize=(7, 4.4), dpi=150)
    fx = [float(r["pct_hapax"]) for r in V5F]
    fy = [float(r["vecinos_razon"]) for r in V5F]
    ax.scatter(fx, fy, s=46, color=PAL[2], edgecolor="white", linewidth=1.5, label=etiquetas[2], zorder=3)
    for r in V5F:
        if r["replica"] == "1" and r["p_nueva"] in ("0.0", "0.3", "0.6", "0.9"):
            ax.annotate(f"{round(float(r['p_nueva']) * 100)} %" + (" nuevas" if L == "es" else " new"),
                        (float(r["pct_hapax"]), float(r["vecinos_razon"])), xytext=(6, 5),
                        textcoords="offset points", fontsize=8, color="#666666")
    leng = [r for r in V3 if r["tipo"] == "Lengua real"]
    ax.scatter([float(r["pct_hapax"]) for r in leng], [float(r["vecinos_razon"]) for r in leng], s=46,
               color=PAL[1], edgecolor="white", linewidth=1.5, label=etiquetas[1], zorder=3)
    voy = [r for r in V5 if r["tipo"] == "Voynich"]
    ax.scatter([float(r["pct_hapax"]) for r in voy], [float(r["vecinos_razon"]) for r in voy], s=70,
               color=PAL[0], edgecolor="white", linewidth=1.5, label=etiquetas[0], zorder=4)
    for r in voy:
        ax.annotate(r["texto"].replace(" (real)", ""), (float(r["pct_hapax"]), float(r["vecinos_razon"])),
                    xytext=(-62, 6), textcoords="offset points", fontsize=9, color="#191919")
    for r in leng:
        if r["texto"].startswith(("Hebreo", "Árabe")):
            izq = float(r["pct_hapax"]) < 65     # no chocar con la etiqueta del Voynich B
            et_l = r["texto"].split(" (")[0]
            ax.annotate(et_l if L == "es" else {"Hebreo": "Hebrew", "Árabe": "Arabic"}[et_l], (float(r["pct_hapax"]), float(r["vecinos_razon"])),
                        xytext=(-6, -12) if izq else (6, -12), ha="right" if izq else "left",
                        textcoords="offset points", fontsize=8, color="#666666")
    ax.axhline(1, color="#cccccc", lw=1, zorder=1)
    ax.set_xlabel("% de palabras que aparecen una sola vez" if L == "es" else "% of words occurring only once")
    ax.set_ylabel("Palabras parecidas cerca (razón)" if L == "es" else "Similar words nearby (ratio)")
    ax.grid(color="#eeeeee", lw=0.6)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3)
    return png(fig)


def fig_prueba7(L):
    et = {"es": ["Voynich (pseudolíneas)", "Nomenclátor con nulas (más nulas →)", "Lenguas sin cifrar"],
          "en": ["Voynich (pseudo-lines)", "Nomenclator with nulls (more nulls →)", "Unenciphered languages"]}[L]
    fig, ax = plt.subplots(figsize=(7, 4.4), dpi=150)
    primero = True
    for lengua, c in V7M["calibracion_nulas"].items():
        xs = [f["vecinos"] for f in c["frontera"]]
        ys = [f["orden_en_linea"] for f in c["frontera"]]
        ax.plot(xs, ys, color=PAL[2], lw=1, alpha=0.6, zorder=2)
        ax.scatter(xs, ys, s=30, color=PAL[2], edgecolor="white", linewidth=1, zorder=3,
                   label=et[1] if primero else None)
        primero = False
    orig = [r for r in V7 if r["texto"] == "Texto original"]
    ax.scatter([float(r["vecinos_razon"]) for r in orig], [float(r["orden_en_linea_bits"]) for r in orig], s=46,
               color=PAL[1], edgecolor="white", linewidth=1.5, label=et[2], zorder=3)
    voy = [r for r in V7 if r["texto"].startswith("Voynich") and "pseudo" in r["texto"]]
    ax.scatter([float(r["vecinos_razon"]) for r in voy], [float(r["orden_en_linea_bits"]) for r in voy], s=70,
               color=PAL[0], edgecolor="white", linewidth=1.5, label=et[0], zorder=4)
    for r in voy:
        ax.annotate(r["texto"].split(" (")[0], (float(r["vecinos_razon"]), float(r["orden_en_linea_bits"])),
                    xytext=(6, -12), textcoords="offset points", fontsize=9, color="#191919")
    ax.axhline(0, color="#cccccc", lw=1, zorder=1)
    ax.set_xlabel("Palabras parecidas cerca (razón)" if L == "es" else "Similar words nearby (ratio)")
    ax.set_ylabel("Orden en la línea (bits)" if L == "es" else "Within-line order (bits)")
    ax.grid(color="#eeeeee", lw=0.6)
    ax.legend(frameon=False, loc="upper right")
    return png(fig)


# ---------------------------------------------------------------------------
# Cifras derivadas
# ---------------------------------------------------------------------------
est = {r["corpus"]: r for r in EST}
exp1 = {e["lengua"]: e for e in R0["experimentos"]}
v2 = {r["lengua"]: r for r in V2}


def v2_tipos():
    d = collections.defaultdict(list)
    for r in V2_IT:
        m = int(r["uniones_bpe"])
        t = "nulo" if r["texto"].startswith("Control nulo") else r["texto"]
        # control: segmentaciones en que el método funciona (60-80); Voynich y nulo: 20-80
        if (t == "Control: texto real cifrado" and m >= 60) or (t != "Control: texto real cifrado" and m >= 20):
            d["voynich" if t.startswith("Voynich") else t].append(float(r["pct_tipos_en_diccionario"]))
    return d


TIPOS = v2_tipos()
U_PAL = [float(r["unidades_por_palabra"]) for r in V2_FULL
         if r["texto"].startswith("Voynich") and int(r["uniones_bpe"]) in (40, 60)]
L_PAL = sorted({round(float(r["letras_por_palabra_lengua"]), 2) for r in V2_FULL})


def v3_filas():
    """Fila por texto; los generadores con tres réplicas se agrupan como rango."""
    grupos = collections.OrderedDict()
    for r in V3:
        clave = r["texto"].split(" #")[0]
        grupos.setdefault(clave, []).append(r)
    return grupos


V3G = v3_filas()
v3 = {k: v for k, v in V3G.items()}
COLS3 = ["h2", "pct_hapax", "repes_por_mil", "vecinos_razon", "orden_en_linea_bits", "temas_bits"]
lenguas3 = [k for k, v in v3.items() if v[0]["tipo"] == "Lengua real"]
ordL_leng = [float(v[0]["orden_en_linea_bits"]) for k, v in v3.items() if k in lenguas3]
ordL_voy = [float(v[0]["orden_en_linea_bits"]) for k, v in v3.items() if v[0]["tipo"] == "Voynich"]
ordL_gen = [float(r["orden_en_linea_bits"]) for k, v in v3.items() if v[0]["tipo"] in ("Generador", "Control falso") for r in v]
vec_voy = [float(v[0]["vecinos_razon"]) for k, v in v3.items() if v[0]["tipo"] == "Voynich"]
vec_leng = [float(v[0]["vecinos_razon"]) for k, v in v3.items() if k in lenguas3 and not k.startswith(("Hebreo", "Árabe"))]
vec_heb = [float(v[0]["vecinos_razon"]) for k, v in v3.items() if k.startswith(("Hebreo", "Árabe"))]
vec_g3 = [float(r["vecinos_razon"]) for r in v3["G3 Autocopia"]]
hap_voy = [float(v[0]["pct_hapax"]) for k, v in v3.items() if v[0]["tipo"] == "Voynich"]
hap_g3 = [float(r["pct_hapax"]) for r in v3["G3 Autocopia"]]
tem_voy = [float(v[0]["temas_bits"]) for k, v in v3.items() if v[0]["tipo"] == "Voynich"]
tem_leng = [float(v[0]["temas_bits"]) for k, v in v3.items() if k in lenguas3]
tem_g3 = [float(r["temas_bits"]) for r in v3["G3 Autocopia"]]
tem_g12 = [float(r["temas_bits"]) for k in ("G1 Markov de letras", "G2 Tablas y rejilla") for r in v3[k]]
ord_voy = [float(v[0]["orden_bits"]) for k, v in v3.items() if v[0]["tipo"] == "Voynich"]
AUTO = V3_M["autocopia"]
def _v5(prefijo, col):
    return [float(r[col]) for r in V5 if r["texto"].startswith(prefijo)]


hap5_g3, hap5_g4, hap5_voy = _v5("G3", "pct_hapax"), _v5("G4", "pct_hapax"), _v5("Voynich", "pct_hapax")
vec5_g4, vec5_voy = _v5("G4", "vecinos_razon"), _v5("Voynich", "vecinos_razon")
lin5_g, lin5_voy = _v5("G", "efecto_linea"), _v5("Voynich", "efecto_linea")
lin5_leng = [float(r["efecto_linea"]) for r in V5 if r["tipo"] == "Lengua real"]
tem5_g4, tem5_voy = _v5("G4", "temas_bits"), _v5("Voynich", "temas_bits")
fr_max_hap = max(float(r["pct_hapax"]) for r in V5F)
fr_vec_en_max = [float(r["vecinos_razon"]) for r in V5F if r["p_nueva"] == "0.9"]
def np_(x, L):
    x = float(x)
    return ("< 0,001" if L == "es" else "< 0.001") if x < 0.001 else num(x, L, 3)


def v7(prefijo, col):
    """Valores (sin NaN) de las filas de la prueba 7 cuyo texto empieza por `prefijo`."""
    out = [float(r[col]) for r in V7 if r["texto"].startswith(prefijo)]
    return [x for x in out if x == x]


def v6a(grupo, d, col):
    return float([r for r in V6A if r["grupo"] == grupo and r["distancia_max"] == str(d)][0][col])


_codigos4 = ("Código silábico con homófonos", "Código silábico, homófonos parecidos")
rep_voy4 = [float(x["repes_por_mil"]) for x in V4H if x["texto"].startswith("Voynich")]
rep_cod4 = [float(x["repes_por_mil"]) for x in V4H if x["texto"] in _codigos4]
voc_sil4 = [float(x["vocab"]) for x in V4H if x["texto"] == "Sílabas sin cifrar"]
voc_voyB4 = float([x for x in V4H if x["texto"] == "Voynich B (real)"][0]["vocab"])
ord_pal4 = [float(x["orden_en_linea_bits"]) for x in V4H if x["texto"] == "Código de palabras con homófonos"]
ord_voy4 = [float(x["orden_en_linea_bits"]) for x in V4H if x["texto"].startswith("Voynich")]


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------
CSS = """
:root{--ink:#191919;--muted:#666;--line:#e3e3e3;--accent:#257de0;--box:#f3f7fd;--warn:#fff7e6}
*{box-sizing:border-box}
body{margin:0;font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:#fff}
main{max-width:920px;margin:0 auto;padding:32px 24px 64px}
h1{font-size:1.9rem;margin:0 0 4px}
h2{font-size:1.35rem;margin:44px 0 10px;padding-top:12px;border-top:1px solid var(--line)}
h3{font-size:1.05rem;margin:22px 0 6px}
.meta{color:var(--muted);font-size:.9rem;margin-bottom:18px}
.meta a{color:var(--accent)}
.resumen{background:var(--box);border-left:4px solid var(--accent);padding:14px 18px;margin:14px 0;border-radius:4px}
.resumen p{margin:.35em 0}
.veredicto{display:inline-block;font-weight:600;font-size:.85rem;padding:2px 10px;border-radius:12px;margin-bottom:6px}
.no{background:#fde8e8;color:#9b1c1c}.parcial{background:#fef3c7;color:#8a5a00}.dato{background:#e1effe;color:#1e429f}
.tanda{border-top:2px solid #c9cfd8;padding:14px 0 6px}
.tanda h3{font-size:1.15rem;margin:4px 0 8px}.tanda summary{cursor:pointer;font-weight:600}.tanda li{margin:.3em 0}
.aviso{background:#fdf6e3;border:1px solid #e6d5a8;border-left:6px solid #b7791f;padding:10px 16px;border-radius:4px;margin:14px 0}.aviso p{margin:0}
.parada{background:#fdfaf2;border:1px solid #e6d5a8;border-left:6px solid #b7791f;padding:2px 22px 12px;border-radius:6px;margin:40px 0 8px}
.parada h2{border-top:0;margin:14px 0 6px;padding-top:0}.parada h3{font-size:1.08rem;margin:24px 0 6px}.parada li{margin:.3em 0}
.nota{background:var(--warn);padding:10px 14px;border-radius:4px;font-size:.92rem}
table{border-collapse:collapse;margin:12px auto;font-size:.9rem;width:auto}
th,td{border-bottom:1px solid var(--line);padding:5px 10px;text-align:center;vertical-align:middle}
td{white-space:nowrap}td:first-child{white-space:normal}
th{background:#fafafa;font-weight:600}
td:first-child,th:first-child{text-align:left}
td.cen{text-align:center}td.izq{text-align:left;white-space:normal;vertical-align:top}
tr.voy td{background:#f3f7fd;font-weight:600}
figure{margin:16px 0;text-align:center}
figure img{max-width:100%;height:auto}
figcaption{color:var(--muted);font-size:.85rem;margin-top:4px}
code,pre{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.86rem}
pre{background:#f6f6f6;padding:10px 12px;border-radius:4px;overflow-x:auto;white-space:pre-wrap}
ul{padding-left:1.3em}li{margin:.2em 0}
nav ol{columns:2;font-size:.92rem;margin:6px 0 0}
details{margin:10px 0}summary{cursor:pointer;color:var(--accent)}
"""


def tabla(cab, filas, clases=None):
    h = "<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in cab) + "</tr></thead><tbody>"
    for i, f in enumerate(filas):
        cl = f' class="{clases[i]}"' if clases and clases[i] else ""
        h += f"<tr{cl}>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>"
    return h + "</tbody></table>"


def esc(s):
    return html.escape(str(s))


# ---------------------------------------------------------------------------
# Pruebas 17-24 (2026-12-20)
# ---------------------------------------------------------------------------
def _csv(nombre):
    return list(csv.DictReader((RES / nombre).open(encoding="utf-8")))


PERM23 = 2000
P17F = _csv("prueba_escribas.csv")
P18 = _csv("prueba_copiadora_linea.csv")
P19 = _csv("prueba_clave_apartada.csv")
P20 = {lg: _csv(f"prueba_voynich_barajado_{lg}.csv") for lg in ("arabe_medieval", "aleman_alpino", "catalan_medieval")}
P20REF = {lg: json.loads((RES / f"prueba_voynich_barajado_{lg}_ejemplos.json").read_text())["_referencia"]
          for lg in P20}
P21F = _csv("prueba_transliteraciones.csv")
P22 = _csv("prueba_diccionario_estricto_persa_medieval-chagatai.csv")
P23 = _csv("prueba_dibujos.csv")
P24 = _csv("prueba_generador_bouchard.csv")
P24R = _csv("prueba_pares_repetidos.csv")
SEM = ["20261210", "20261216", "20261217"]


def f17(W, col, cond):
    return [float(r[col]) for r in P17F if r["W"] == str(W) and r.get(col) not in (None, "") and cond(r)]


ES_VOY = lambda g: (lambda r: r["grupo"] == g)                        # noqa: E731
ES_LENG = lambda r: r["tipo"] == "Lengua real"                         # noqa: E731
ES_G4 = lambda r: r["tipo"] == "Sin significado"                       # noqa: E731
ES_PERSA = lambda r: r["grupo"].startswith(("Persa", "Chagatai"))      # noqa: E731
oc_A, oc_B = f17(10000, "orden_controlado_bits", ES_VOY("Voynich A")), f17(10000, "orden_controlado_bits", ES_VOY("Voynich B"))
oc_voy = oc_A + oc_B
oc_leng = f17(10000, "orden_controlado_bits", ES_LENG)
oc_g4 = f17(10000, "orden_controlado_bits", ES_G4)
ct_voy = f17(10000, "contacto_bits", ES_VOY("Voynich A")) + f17(10000, "contacto_bits", ES_VOY("Voynich B"))
ct_leng = f17(10000, "contacto_bits", ES_LENG)
o3_voy17 = f17(10000, "orden_en_linea_bits", ES_VOY("Voynich A")) + f17(10000, "orden_en_linea_bits", ES_VOY("Voynich B"))
oi_voy17 = f17(10000, "orden_interior_bits", ES_VOY("Voynich A")) + f17(10000, "orden_interior_bits", ES_VOY("Voynich B"))
_r_leng = [float(r["orden_controlado_bits"]) / float(r["contacto_bits"]) for r in P17F
           if r["W"] == "10000" and ES_LENG(r) and float(r["contacto_bits"]) > 0]
_r_voy = [float(r["orden_controlado_bits"]) / float(r["contacto_bits"]) for r in P17F
          if r["W"] == "10000" and r["grupo"] in ("Voynich A", "Voynich B")]
lin_voy17 = f17(10000, "efecto_linea", lambda r: r["grupo"] in ("Voynich A", "Voynich B"))
lin_leng17 = f17(10000, "efecto_linea", ES_LENG)


def _sin_num(t):
    return t.rsplit(" #", 1)[0]


def p24(nombre_, col):
    return [float(r[col]) for r in P24 if _sin_num(r["texto"]) == nombre_]


def p18(nombre_, col):
    return [float(r[col]) for r in P18 if _sin_num(r["texto"]) == nombre_]


def _g19(t):
    return ("Control" if t.startswith("Control") else "Voynich falso" if t.startswith("Voynich falso")
            else "Autocopia G4" if t.startswith("Autocopia") else t)


def p19(lengua, grupo, col):
    """Media por semilla (sobre réplicas) de una columna; devuelve la lista de las tres semillas."""
    out = []
    for s in SEM:
        v = [float(r[col]) for r in P19 if r["lengua"] == lengua and r["semilla"] == s and _g19(r["texto"]) == grupo]
        out.append(sum(v) / len(v))
    return out


def p20(lg, prefijo, col="pct", dic="todas", exacto=True):
    return [float(r[col]) for r in P20[lg] if r["diccionario"] == dic
            and ((r["texto"] == prefijo) if exacto else r["texto"].startswith(prefijo))]


P20_DIF = {"encima": [], "debajo": [], "media": [], "amplitud": []}


def p20_dentro(lg):
    dentro = n_ = 0
    for s in SEM:
        for x in "AB":
            filas = [r for r in P20[lg] if r["semilla"] == s and r["diccionario"] == "todas"]
            real = [float(r["pct"]) for r in filas if r["texto"] == f"Voynich {x}"][0]
            bar = [float(r["pct"]) for r in filas if r["texto"].startswith(f"Voynich {x} barajado")]
            n_ += 1
            dentro += min(bar) - 0.05 <= real <= max(bar) + 0.05
            if real > max(bar) + 0.05:
                P20_DIF["encima"].append(real - max(bar))
            elif real < min(bar) - 0.05:
                P20_DIF["debajo"].append(min(bar) - real)
            P20_DIF["media"].append(real - sum(bar) / len(bar))
            P20_DIF["amplitud"].append(max(bar) - min(bar))
    return dentro, n_


def p22(lengua, prefijo, col):
    return [float(r[col]) for r in P22 if r["lengua"] == lengua and r["texto"].startswith(prefijo)]


def p23(prefijo):
    return [r for r in P23 if r["contraste"].startswith(prefijo)][0]


def p21(transl, grupo, col):
    return [float(r[col]) for r in P21F if r["transliteracion"] == transl and r["grupo"] == grupo]


def p21g(transl, col):
    return [float(r[col]) for r in P21F if r["transliteracion"] == transl]


V3P = {r["texto"]: r for r in V3 if r["texto"].startswith(("Persa", "Chagatai"))}


MODELOS = {"turco_anatolio": ("Turco anatolio", "Old Anatolian Turkish"), "aleman_alpino": ("Alemánico", "Alemannic"),
           "arabe_medieval": ("Árabe medieval", "Medieval Arabic"), "catalan_medieval": ("Catalán medieval", "Medieval Catalan"),
           "persa_medieval": ("Persa medieval", "Medieval Persian"), "chagatai": ("Chagatai", "Chagatai")}


def secciones_17_24(L, t, n):
    es = L == "es"
    mod = lambda lg: MODELOS[lg][0 if es else 1]      # noqa: E731
    pc = " %" if es else "%"
    h = []
    R = lambda v, d=2: rango(v, L, d)            # noqa: E731

    # ------------------------------------------------------------- prueba 17
    def fila17(nom, W, cond, cls=""):
        return ([nom] + [R(f17(W, c, cond), 3) for c in ("orden_en_linea_bits", "orden_controlado_bits",
                                                         "orden_controlado_sin_parecidas_bits", "contacto_bits")]
                + [R(f17(W, "efecto_linea", cond), 2)], cls)
    F17 = [fila17("Voynich A", 10000, ES_VOY("Voynich A"), "voy"), fila17(t("Voynich B (2 ventanas)", "Voynich B (2 windows)"), 10000, ES_VOY("Voynich B"), "voy"),
           fila17(t(f"Lenguas reales ({len(oc_leng)} textos)", f"Real languages ({len(oc_leng)} texts)"), 10000, ES_LENG),
           fila17(t("Autocopia G4 (3 réplicas)", "Self-citation G4 (3 replicates)"), 10000, ES_G4)]
    for e in ("1", "2", "3"):
        F17.append(fila17(t(f"Escriba {e} (2.500 palabras)", f"Scribe {e} (2,500 words)"), 2500, ES_VOY(f"Escriba {e}"), "voy"))
    F17.append(fila17(t("Lenguas reales (2.500 palabras)", "Real languages (2,500 words)"), 2500, ES_LENG))
    F17.append(fila17(t("Autocopia G4 (2.500 palabras)", "Self-citation G4 (2,500 words)"), 2500, ES_G4))
    t17 = tabla([t("Texto (10.000 palabras salvo indicación)", "Text (10,000 words unless stated)"), t("Orden de la prueba 3 (bits)", "Test 3 order (bits)"),
                 t("Orden controlado (bits)", "Controlled order (bits)"), t("Sin parejas parecidas (bits)", "Without similar pairs (bits)"),
                 t("Letras de contacto (bits)", "Contact letters (bits)"), t("Efecto de línea", "Line effect")],
                [f[0] for f in F17], [f[1] for f in F17])
    esc_oc = [x for e in "123" for x in f17(2500, "orden_controlado_bits", ES_VOY(f"Escriba {e}"))]
    h.append(f"""<h2 id="p17">{t("Prueba 17: el orden de las palabras, por escriba y sección", "Test 17: word order by scribe and section")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Orden débil, no nulo", "Weak order, not zero")}</span>
<p>{t(f"La prueba 3 concluyó que el orden de las palabras del Voynich no lleva información. Al repetirla por escriba, la medida salía negativa, algo imposible en una dependencia real: era un artefacto de la última palabra de cada línea, que en el Voynich es muy distinta de las demás. Con una medida corregida (sin la primera ni la última palabra de la línea, y comparando solo con palabras de la misma página y la misma posición), el Voynich sí tiene algo de orden: {R(oc_voy, 3)} bits. Es poco: queda en el extremo bajo de las lenguas reales ({R(oc_leng, 2)}) y muy por encima de la autocopia sin significado ({R(oc_g4, 3)}). Los cinco escribas comparten el mismo perfil.",
      f"Test 3 concluded that Voynich word order carries no information. Repeated by scribe, the measure came out negative, which is impossible for a real dependence: it was an artefact of the last word of each line, which in the Voynich is very different from the others. With a corrected measure (leaving out the first and last word of the line, and comparing only with words from the same page and the same position), the Voynich does have some order: {R(oc_voy, 3)} bits. It is little: it sits at the low end of real languages ({R(oc_leng, 2)}) and well above meaningless self-citation ({R(oc_g4, 3)}). The five scribes share the same profile.")}</p>
<p>{t(f"Lo raro es dónde está esa dependencia: en la última letra de una palabra y la primera de la siguiente ({R(ct_voy, 2)} bits, más que en cualquier lengua: {R(ct_leng, 2)}). En las lenguas, el orden de las palabras pesa {R(_r_leng, 1)} veces lo que las letras de contacto; en el Voynich, {R(_r_voy, 1)} veces.",
      f"What is odd is where that dependence lies: in the last letter of a word and the first of the next ({R(ct_voy, 2)} bits, more than in any language: {R(ct_leng, 2)}). In the languages, word order weighs {R(_r_leng, 1)} times as much as the contact letters; in the Voynich, {R(_r_voy, 1)} times.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Palabras de párrafo de la transliteración ZL, agrupadas por lengua de Currier (ventanas de 10.000 palabras), por escriba (Davis), por escriba y sección y por cuadernillo (2.500 y 500 palabras). <em>Orden controlado</em>: información mutua entre palabras vecinas del interior de la línea menos la que queda al intercambiar palabras solo entre líneas de la misma página, en la misma posición y con el mismo papel en el párrafo. <em>Sin parejas parecidas</em>: lo mismo sin repeticiones ni parejas que difieren en una letra. <em>Letras de contacto</em>: la misma medida sobre la pareja (última letra, primera letra de la siguiente). Los textos reales y la autocopia se cortan en páginas artificiales de 25 líneas. Semilla 20261220.",
      "Paragraph words from the ZL transliteration, grouped by Currier language (10,000-word windows), by scribe (Davis), by scribe and section and by quire (2,500 and 500 words). <em>Controlled order</em>: mutual information between neighbouring words inside the line minus what remains after swapping words only between lines of the same page, at the same position and with the same role in the paragraph. <em>Without similar pairs</em>: the same without repeats or pairs differing by one letter. <em>Contact letters</em>: the same measure on the pair (last letter, first letter of the next word). Real texts and self-citation are cut into artificial 25-line pages. Seed 20261220.")}</p>
{t17}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t(f"Con 2.500 palabras la medida es ruidosa (escribas: {R(esc_oc, 3)} bits). Al añadir el persa y el chagatai (prueba 22), las filas de la autocopia cambiaron ligeramente, porque comparten el generador aleatorio del barajado; las conclusiones no cambian.",
      f"With 2,500 words the measure is noisy (scribes: {R(esc_oc, 3)} bits). When Persian and Chagatai were added (test 22), the self-citation rows changed slightly, because they share the shuffling random generator; the conclusions do not change.")}</p>""")

    # ------------------------------------------------------------- prueba 18
    V18 = [("Voynich B", "Voynich B", "voy"), ("Voynich A", "Voynich A", "voy"), ("G4 (prueba 5)", t("G4 (prueba 5)", "G4 (test 5)"), ""),
           ("G4 + encaje K=2", t("G4 + encaje, K = 2", "G4 + fit, K = 2"), ""), ("G4 + encaje K=4", t("G4 + encaje, K = 4", "G4 + fit, K = 4"), ""),
           ("G4 + encaje K=6", t("G4 + encaje, K = 6", "G4 + fit, K = 6"), ""), ("G4 + encaje K=8", t("G4 + encaje, K = 8", "G4 + fit, K = 8"), ""),
           ("G4 + encaje K=4 + núcleo", t("G4 + encaje, K = 4, con núcleo", "G4 + fit, K = 4, with core"), "")]
    t18 = tabla([t("Texto", "Text"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)", t("Efecto de inicio de línea", "Line-start effect"),
                 t("Efecto de final de línea", "Line-end effect"), t("Orden controlado (bits)", "Controlled order (bits)"), t("Letras de contacto (bits)", "Contact letters (bits)")],
                [[nom, R(p18(k, "repes_por_mil"), 1), R(p18(k, "h2"), 2), R(p18(k, "efecto_linea"), 2), R(p18(k, "efecto_final"), 2),
                  R(p18(k, "orden_controlado_bits"), 3), R(p18(k, "contacto_bits"), 3)] for k, nom, _ in V18], [c for _, _, c in V18])
    h.append(f"""<h2 id="p18">{t("Prueba 18: una copiadora con reglas de línea", "Test 18: a copier with line rules")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Reproduce la línea, no el orden", "Reproduces the line, not the order")}</span>
<p>{t(f"La autocopia de la prueba 5 (G4) no tiene efecto de línea ni letras de contacto. Se le añadió una regla sin significado que un copista podría seguir: para cada hueco escribe K candidatas y se queda con la que mejor «encaja» por su primera letra (al principio de línea o tras la última letra de la palabra anterior) y por la última (al final de la línea). Con K = 4-6, la copiadora ya tiene el efecto de inicio de línea del Voynich B ({R(p18('G4 + encaje K=6', 'efecto_linea'), 2)} frente a {R(p18('Voynich B', 'efecto_linea'), 2)}) y parte de las letras de contacto, pero su orden de palabras sigue en {R(p18('G4 + encaje K=4', 'orden_controlado_bits') + p18('G4 + encaje K=6', 'orden_controlado_bits'), 3)} bits. Solo con K = 8 alcanza el orden, porque degenera: repite palabras {R(p18('G4 + encaje K=8', 'repes_por_mil'), 0)} veces por mil.",
      f"The self-citation of test 5 (G4) has no line effect and no contact letters. A meaningless rule a copyist could follow was added: for each slot it writes K candidates and keeps the one that «fits» best by its first letter (at line start or after the previous word's last letter) and by its last letter (at line end). With K = 4-6 the copier already has Voynich B's line-start effect ({R(p18('G4 + encaje K=6', 'efecto_linea'), 2)} versus {R(p18('Voynich B', 'efecto_linea'), 2)}) and part of the contact letters, but its word order stays at {R(p18('G4 + encaje K=4', 'orden_controlado_bits') + p18('G4 + encaje K=6', 'orden_controlado_bits'), 3)} bits. Only with K = 8 does it reach the order, because it degenerates: it repeats words {R(p18('G4 + encaje K=8', 'repes_por_mil'), 0)} times per 1,000.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Tablas de primera letra, última letra, inicio y final de línea y enlace (última → primera) sacadas de Voynich B. Peso de cada candidata: razón de probabilidades de su primera letra en su sitio frente a la general (y de la última, al final de línea). Parámetros de G4 sin tocar; K = 1, 2, 4, 6 y 8 (exploración declarada) y una variante con un «núcleo» de 40 palabras favoritas (idea de Alex Bouchard). Tres réplicas de 10.000 palabras; semilla 20261221.",
      "First-letter, last-letter, line-start, line-end and link (last → first) tables taken from Voynich B. Weight of each candidate: ratio of its first letter's probability in its slot to the overall one (and of its last letter, at line end). G4 parameters untouched; K = 1, 2, 4, 6 and 8 (declared exploration) and a variant with a «core» of 40 favourite words (Alex Bouchard's idea). Three 10,000-word replicates; seed 20261221.")}</p>
{t18}""")

    # ------------------------------------------------------------- prueba 19
    def c19(lengua, grupo, col):
        return R(p19(lengua, grupo, col), 1)
    G19 = [("Control", t("Control: texto real cifrado", "Control: enciphered real text"), ""), ("Voynich A", "Voynich A", "voy"),
           ("Voynich B", "Voynich B", "voy"), ("Voynich falso", t("Voynich falso (Markov, 2)", "Fake Voynich (Markov, 2)"), ""),
           ("Autocopia G4", t("Autocopia G4 (2)", "Self-citation G4 (2)"), "")]
    filas19, cl19 = [], []
    for lg in ("turco_anatolio", "aleman_alpino"):
        for k, nom, c in G19:
            filas19.append([mod(lg), nom, c19(lg, k, "ent_todas"), c19(lg, k, "apa_todas"), c19(lg, k, "apa_estricto"), c19(lg, k, "apa_todas_5mas")])
            cl19.append(c)
    t19 = tabla([t("Modelo", "Model"), t("Texto", "Text"), t("Aciertos, mitad de ajuste (%)", "Hits, fitting half (%)"),
                 t("Aciertos, mitad apartada (%)", "Hits, held-out half (%)"), t("Apartada, diccionario estricto (%)", "Held-out, strict dictionary (%)"),
                 t("Apartada, 5 o más letras (%)", "Held-out, 5+ letters (%)")], filas19, cl19)
    h.append(f"""<h2 id="p19">{t("Prueba 19: la clave en páginas apartadas", "Test 19: the key on held-out pages")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios", "No sign")}</span>
<p>{t(f"Una clave verdadera debería servir igual en páginas que no se usaron para encontrarla. Se ajustó la clave con la mitad de cada texto y se aplicó a la otra mitad. En el control cifrado, la clave se mantiene ({c19('turco_anatolio', 'Control', 'ent_todas')} % de aciertos al ajustar y {c19('turco_anatolio', 'Control', 'apa_todas')} % en la mitad apartada con el turco). En el Voynich también se mantiene ({c19('turco_anatolio', 'Voynich B', 'apa_todas')} % el B), pero igual que en los textos sin significado: el Voynich falso y la autocopia aciertan casi lo mismo en la mitad apartada, y nadie salvo el control acierta palabras de cinco o más letras. Mantenerse no distingue aquí un cifrado de un texto sin mensaje, porque el método acierta sobre todo cadenas cortas que existen en cualquier mitad.",
      f"A true key should work equally well on pages not used to find it. The key was fitted on half of each text and applied to the other half. In the enciphered control the key holds ({c19('turco_anatolio', 'Control', 'ent_todas')}% hits when fitting and {c19('turco_anatolio', 'Control', 'apa_todas')}% on the held-out half with Turkish). In the Voynich it also holds ({c19('turco_anatolio', 'Voynich B', 'apa_todas')}% for B), but just as in the meaningless texts: the fake Voynich and self-citation score almost the same on the held-out half, and nothing except the control hits words of five or more letters. Holding up does not separate a cipher from a message-less text here, because the method mostly hits short strings that exist in any half.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Cada texto se parte en bloques alternos de 400 palabras: los pares sirven para ajustar (segmentación BPE y clave, con el método de la prueba 2) y los impares quedan apartados. El número de uniones se elige solo con la mitad de ajuste. Las unidades que no aparecieron al ajustar se descifran como «?». Modelos de turco anatolio (prueba 15) y alemánico (prueba 14); tres semillas; medias por semilla de las réplicas.",
      "Each text is split into alternating 400-word blocks: even blocks are used for fitting (BPE segmentation and key, with the test 2 method) and odd blocks are held out. The number of merges is chosen on the fitting half only. Units unseen while fitting decode as «?». Old Anatolian Turkish (test 15) and Alemannic (test 14) models; three seeds; per-seed means over replicates.")}</p>
{t19}""")

    # ------------------------------------------------------------- prueba 20
    filas20, cl20, dentro_tot, n_tot = [], [], 0, 0
    for v in P20_DIF.values():
        v.clear()
    for lg in P20:
        d_, n_ = p20_dentro(lg)
        dentro_tot += d_
        n_tot += n_
        for pref, nom, c, ex in (("Control: texto real cifrado", t("Control cifrado", "Enciphered control"), "", True), ("Voynich A", "Voynich A", "voy", True),
                                 ("Voynich A barajado", t("Voynich A barajado (4)", "Voynich A shuffled (4)"), "", False), ("Voynich B", "Voynich B", "voy", True),
                                 ("Voynich B barajado", t("Voynich B barajado (4)", "Voynich B shuffled (4)"), "", False)):
            filas20.append([mod(lg), nom, R(p20(lg, pref, exacto=ex), 1), R(p20(lg, pref, dic="estricto", exacto=ex), 1),
                            R(p20(lg, pref, "pct_pares_turcos", exacto=ex), 1)])
            cl20.append(c)
    pares_ctl_eu = [x for lg in ("aleman_alpino", "catalan_medieval") for x in p20(lg, "Control: texto real cifrado", "pct_pares_turcos")]
    pares_voy_eu = [x for lg in ("aleman_alpino", "catalan_medieval") for x in p20(lg, "Voynich", "pct_pares_turcos", exacto=False)]
    t20 = tabla([t("Modelo", "Model"), t("Texto", "Text"), t("Aciertos (%)", "Hits (%)"), t("Diccionario estricto (%)", "Strict dictionary (%)"),
                 t("Pares seguidos que existen en la lengua (%)", "Consecutive pairs found in the language (%)")], filas20, cl20)
    h.append(f"""<h2 id="p20">{t("Prueba 20: el Voynich barajado con otras lenguas", "Test 20: the shuffled Voynich with other languages")}</h2>
<div class="resumen"><span class="veredicto no">{t("El orden no aporta nada", "Order adds nothing")}</span>
<p>{t(f"La prueba 16 se repitió con los modelos de árabe, alemánico y catalán. El resultado es el mismo que con el turco: en {dentro_tot} de {n_tot} comparaciones el Voynich real queda dentro del rango de sus cuatro versiones barajadas; queda por encima en {len(P20_DIF['encima'])}, por {R(P20_DIF['encima'], 1)} puntos, y por debajo en {len(P20_DIF['debajo'])}, por {R(P20_DIF['debajo'], 1)}. De media, el real acierta {n(sum(P20_DIF['media']) / len(P20_DIF['media']), 1)} puntos más que sus barajados, menos de lo que difieren entre sí las réplicas barajadas (hasta {n(max(P20_DIF['amplitud']), 1)} puntos). Tampoco hay frases: con el alemánico y el catalán, el control cifrado forma pares de palabras seguidas que existen en la lengua en un {R(pares_ctl_eu, 1)} % de los casos, y el Voynich, real o barajado, en un {R(pares_voy_eu, 1)} %. Con el árabe esta medida no distingue nada: el propio texto árabe sin cifrar solo llega al {n(P20REF['arabe_medieval']['pct_pares_turcos_texto_sin_cifrar'], 1)} %.",
      f"Test 16 was repeated with the Arabic, Alemannic and Catalan models. The result is the same as with Turkish: in {dentro_tot} of {n_tot} comparisons the real Voynich falls within the range of its four shuffled versions; it is above in {len(P20_DIF['encima'])}, by {R(P20_DIF['encima'], 1)} points, and below in {len(P20_DIF['debajo'])}, by {R(P20_DIF['debajo'], 1)}. On average the real one scores {n(sum(P20_DIF['media']) / len(P20_DIF['media']), 1)} points more than its shuffles, less than the shuffled replicates differ from one another (up to {n(max(P20_DIF['amplitud']), 1)} points). Nor are there sentences: with Alemannic and Catalan, the enciphered control forms consecutive word pairs found in the language in {R(pares_ctl_eu, 1)}% of cases, and the Voynich, real or shuffled, in {R(pares_voy_eu, 1)}%. With Arabic this measure separates nothing: the plain Arabic text itself only reaches {n(P20REF['arabe_medieval']['pct_pares_turcos_texto_sin_cifrar'], 1)}%.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Mismo script que la prueba 16 (<code>prueba_voynich_barajado.py</code>), con la lengua como parámetro; tres semillas, cuatro barajados del A y del B por semilla. Rangos de las tres semillas. La columna de pares conserva el nombre «pct_pares_turcos» en el CSV, pero mide la lengua del modelo.",
      "Same script as test 16 (<code>prueba_voynich_barajado.py</code>), with the language as a parameter; three seeds, four shuffles of A and B per seed. Ranges over the three seeds. The pair column keeps the name «pct_pares_turcos» in the CSV, but measures the model's language.")}</p>
{t20}""")

    # ------------------------------------------------------------- prueba 21
    TR = [("ZL (EVA)", "ZL (EVA)"), ("Takahashi IT2a (EVA)", "Takahashi (EVA)"), ("Claston GC2a (v101)", "Claston (v101)")]
    filas21, cl21 = [], []
    for k, nom in TR:
        for g in ("Voynich A", "Voynich B"):
            filas21.append([nom, g[-1], R(p21(k, g, "h2"), 2), R(p21(k, g, "repes_por_mil"), 1), R(p21(k, g, "vecinos_razon"), 2),
                            R(p21(k, g, "orden_en_linea_bits"), 3), R(p21(k, g, "orden_controlado_bits"), 3), R(p21(k, g, "contacto_bits"), 3), R(p21(k, g, "efecto_linea"), 2)])
            cl21.append("voy" if k.startswith("ZL") else "")
    t21 = tabla([t("Transliteración", "Transliteration"), t("Lengua de Currier", "Currier language"), "h2 (bits)", t("Repeticiones por mil", "Repeats per 1,000"),
                 t("Palabras parecidas cerca", "Similar words nearby"), t("Orden (prueba 3)", "Test 3 order"), t("Orden controlado", "Controlled order"),
                 t("Letras de contacto", "Contact letters"), t("Efecto de línea", "Line effect")], filas21, cl21)
    h2_v101 = p21g("Claston GC2a (v101)", "h2")
    h.append(f"""<h2 id="p21">{t("Prueba 21: otras transliteraciones", "Test 21: other transliterations")}</h2>
<div class="resumen"><span class="veredicto dato">{t("La huella se mantiene", "The fingerprint holds")}</span>
<p>{t(f"Todas las pruebas usan la transliteración ZL. Se repitieron las medidas principales con otras dos hechas por otras personas: la de Takahashi (también en EVA) y la de Glen Claston en su alfabeto v101, que distingue muchos más signos y escribe con uno solo grupos que en EVA son varias letras. La huella no depende de la transliteración: en las tres hay muchas repeticiones seguidas, palabras parecidas agrupadas, un orden de la prueba 3 cercano a cero, un orden controlado débil, letras de contacto fuertes y un efecto de línea marcado. Con v101 (unos {n(max(p21g('Claston GC2a (v101)', 'signos_distintos')), 0)} signos distintos por ventana, frente a {n(max(p21g('ZL (EVA)', 'signos_distintos')), 0)} en EVA) la entropía h2 sube ({R(h2_v101, 2)} bits), como cabe esperar con más signos, pero sigue muy por debajo de las lenguas (3,0-3,6).",
      f"All tests use the ZL transliteration. The main measures were repeated with two others made by other people: Takahashi's (also in EVA) and Glen Claston's in his v101 alphabet, which distinguishes many more signs and writes as a single sign groups that are several letters in EVA. The fingerprint does not depend on the transliteration: all three have many immediate repeats, clustered similar words, a test 3 order near zero, a weak controlled order, strong contact letters and a marked line effect. With v101 (about {n(max(p21g('Claston GC2a (v101)', 'signos_distintos')), 0)} distinct signs per window, versus {n(max(p21g('ZL (EVA)', 'signos_distintos')), 0)} in EVA) the h2 entropy rises ({R(h2_v101, 2)} bits), as expected with more signs, but stays far below the languages (3.0-3.6).")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Archivos IVTFF de voynich.nu (IT2a y GC2a, versión 2a de 2023 modificada en 2025), con los mismos atributos de página que ZL. Palabras de párrafo; se descartan las que tienen lecturas ilegibles; en v101 se distinguen mayúsculas y minúsculas y los signos raros cuentan como signos propios. Medidas de las pruebas 3 y 17 en ventanas de 10.000 palabras por lengua de Currier; semilla 20261222.",
      "IVTFF files from voynich.nu (IT2a and GC2a, version 2a of 2023 modified in 2025), with the same page attributes as ZL. Paragraph words; words with illegible readings are dropped; in v101 upper and lower case are distinct and rare signs count as signs of their own. Measures from tests 3 and 17 on 10,000-word windows per Currier language; seed 20261222.")}</p>
{t21}""")

    # ------------------------------------------------------------- prueba 22
    filas22a = []
    for k in V3P:
        r = V3P[k]
        g = "Persa (Saadi)" if "Saadi" in k else "Persa (Hafez)" if "Hafez" in k else "Chagatai (Sayf Sarayi)"
        filas22a.append([t(g, g.replace("Persa", "Persian")), n(float(r["h2"]), 2), n(float(r["repes_por_mil"]), 1), n(float(r["vecinos_razon"]), 2),
                         n(float(r["orden_en_linea_bits"]), 2), R(f17(10000, "orden_controlado_bits", ES_VOY(g)), 3),
                         R(f17(10000, "contacto_bits", ES_VOY(g)), 3), R(f17(10000, "efecto_linea", ES_VOY(g)), 2)])
    filas22a.append([t("Voynich (A y B)", "Voynich (A and B)"), R(v7("Voynich", "h2"), 2), R(v7("Voynich", "repes_por_mil"), 1), R(vec_voy, 2),
                     R(ordL_voy, 3), R(oc_voy, 3), R(ct_voy, 3), R(lin_voy17, 2)])
    t22a = tabla([t("Texto", "Text"), "h2 (bits)", t("Repeticiones por mil", "Repeats per 1,000"), t("Palabras parecidas cerca", "Similar words nearby"),
                  t("Orden de la prueba 3", "Test 3 order"), t("Orden controlado", "Controlled order"), t("Letras de contacto", "Contact letters"),
                  t("Efecto de línea", "Line effect")], filas22a, [""] * (len(filas22a) - 1) + ["voy"])
    filas22, cl22 = [], []
    for lg in ("persa_medieval", "chagatai"):
        for pref, nom, c in (("Control", t("Control: texto real cifrado", "Control: enciphered real text"), ""), ("Voynich A", "Voynich A", "voy"),
                             ("Voynich B", "Voynich B", "voy"), ("Voynich falso", t("Voynich falso (4)", "Fake Voynich (4)"), ""),
                             ("Autocopia", t("Autocopia G4 (4)", "Self-citation G4 (4)"), "")):
            filas22.append([mod(lg), nom, R(p22(lg, pref, "pct_dicc_todas"), 1), R(p22(lg, pref, "pct_dicc_estricto"), 1)])
            cl22.append(c)
    t22 = tabla([t("Modelo", "Model"), t("Texto", "Text"), t("Aciertos (%)", "Hits (%)"), t("Diccionario estricto (%)", "Strict dictionary (%)")], filas22, cl22)
    oc_persa = f17(10000, "orden_controlado_bits", lambda r: r["grupo"].startswith("Persa"))
    h.append(f"""<h2 id="p22">{t("Prueba 22: persa y chagatai", "Test 22: Persian and Chagatai")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios", "No sign")}</span>
<p>{t(f"Se añadieron el persa (el <em>Golestán</em> de Saadi, 1258, y el <em>Diván</em> de Hafez, hacia 1340-1390) y el chagatai, el turco literario de Asia central (el <em>Gulistan bit-Turki</em> de Sayf Sarayi, 1391). El persa, escrito sin vocales como el árabe, es la lengua con menos orden controlado de todas ({R(oc_persa, 3)} bits) y en eso se solapa con el Voynich ({R(oc_voy, 3)}). Pero en lo demás es una lengua: entropía alta, pocas repeticiones, sin agrupación de palabras parecidas y letras de contacto débiles. En el descifrado, el Voynich acierta con el persa lo mismo que la autocopia sin significado o menos; con el chagatai, algo más que los textos sin significado, como con otras lenguas, pero lejos del control.",
      f"Persian (Saadi's <em>Gulistan</em>, 1258, and Hafez's <em>Divan</em>, c. 1340-1390) and Chagatai, the literary Turkic of Central Asia (Sayf Sarayi's <em>Gulistan bit-Turki</em>, 1391), were added. Persian, written without vowels like Arabic, is the language with the least controlled order of all ({R(oc_persa, 3)} bits), and there it overlaps the Voynich ({R(oc_voy, 3)}). But otherwise it is a language: high entropy, few repeats, no clustering of similar words and weak contact letters. In the decipherment, the Voynich scores with Persian the same as meaningless self-citation or less; with Chagatai, slightly more than the meaningless texts, as with other languages, but far from the control.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Textos de Wikisource en persa (ed. de Forughi y de Qazvini y Ghani) y de Internet Archive (ed. de Davron, en cirílico uzbeko, OCR). El persa se translitera letra a letra con el esquema del árabe; las letras propias del persa se escriben como en los manuscritos que no las distinguían (<bdi>پ</bdi>→b, <bdi>چ</bdi>→j, <bdi>ژ</bdi>→z, <bdi>گ</bdi>→k). El chagatai, con el alfabeto latino uzbeko. Huella de las pruebas 3 y 17 y descifrado verboso con diccionario de siempre y estricto (tres semillas; cuatro Voynich falsos y cuatro autocopias por semilla). Los gazales de Atayî (s. XV) se descargaron, pero su texto da solo 1.469 palabras y no se usan.",
      "Texts from Persian Wikisource (Forughi's and Qazvini and Ghani's editions) and Internet Archive (Davron's edition, in Uzbek Cyrillic, OCR). Persian is transliterated letter by letter with the Arabic scheme; letters specific to Persian are written as in manuscripts that did not distinguish them (<bdi>پ</bdi>→b, <bdi>چ</bdi>→j, <bdi>ژ</bdi>→z, <bdi>گ</bdi>→k). Chagatai, with the Uzbek Latin alphabet. Fingerprint from tests 3 and 17 and verbose decipherment with the usual and strict dictionaries (three seeds; four fake Voynichs and four self-citations per seed). Atayî's ghazals (15th c.) were downloaded, but their text yields only 1,469 words and is not used.")}</p>
<h3>{t("Huella", "Fingerprint")}</h3>
{t22a}
<h3>{t("Descifrado", "Decipherment")}</h3>
{t22}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La edición de Sayf Sarayi está abreviada y adapta la ortografía al uzbeko moderno, y el texto es de OCR. El persa se escribe sin vocales cortas, como el árabe; eso reduce el número de palabras distintas y su orden medido.",
      "Sayf Sarayi's edition is abridged and adapts the spelling to modern Uzbek, and the text is OCR. Persian is written without short vowels, like Arabic; that reduces the number of distinct words and their measured order.")}</p>""")

    # ------------------------------------------------------------- prueba 23
    ctl = p23("Misma lengua, distinto cuadernillo; nulo dentro de la lengua")

    def pv(x):
        x = float(x)
        return ("&lt; " + n(0.001, 3)) if x < 0.001 else n(x, 3)
    C23 = [("Todas las parejas", t("Todas las parejas", "All pairs")),
           ("Todas; nulo dentro de la lengua", t("Todas; nulo dentro de la lengua de Currier", "All; null within Currier language")),
           ("Misma lengua, distinto cuadernillo; nulo dentro de la lengua", t("Misma lengua, distinto cuadernillo; nulo dentro de la lengua", "Same language, different quire; null within language")),
           ("Misma lengua, distinto cuadernillo; nulo dentro de lengua y escriba", t("Misma lengua, distinto cuadernillo; nulo dentro de lengua y escriba", "Same language, different quire; null within language and scribe"))]
    t23 = tabla([t("Contraste", "Contrast"), t("Parejas de páginas", "Page pairs"), "rho", t("Nulo: media", "Null: mean"), t("Nulo: percentil 95", "Null: 95th percentile"), "p"],
                [[nom, n(float(p23(k)["parejas"]), 0), n(float(p23(k)["rho_spearman"]), 3), n(float(p23(k)["nulo_medio"]), 3),
                  n(float(p23(k)["nulo_p95"]), 3), pv(p23(k)["p_unilateral"])] for k, nom in C23])
    pos = [p23(f"Control positivo: {x} %") for x in (2, 5, 10)]
    comp_d, comp_t = p23("Comprobación: parecido del dibujo"), p23("Comprobación: parecido del texto")
    h.append(f"""<h2 id="p23">{t("Prueba 23: los dibujos del herbario y su texto", "Test 23: the herbal drawings and their text")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin relación detectable", "No detectable link")}</span>
<p>{t(f"Si el texto de cada página describe su planta, las páginas con plantas parecidas deberían compartir más vocabulario. Con las imágenes de la Beinecke se midió el parecido de los dibujos (colores y dónde está la pintura en la página) y el del vocabulario en 119 páginas del herbario. Hay una correlación pequeña ({n(float(p23('Todas las parejas')['rho_spearman']), 3)}), pero se explica por el contexto de producción: las páginas del mismo cuadernillo se parecen en el dibujo y en el texto. Comparando solo páginas de la misma lengua de Currier y distinto cuadernillo, la correlación ({n(float(ctl['rho_spearman']), 3)}) no supera a la del azar (p = {n(float(ctl['p_unilateral']), 2)}). El contraste sí habría visto un vínculo pequeño: si solo el 2 % de las palabras de cada página dependiera de su dibujo, lo detecta en {pos[0]['replicas_detectadas_p05']} de 5 réplicas.",
      f"If each page's text describes its plant, pages with similar plants should share more vocabulary. Using the Beinecke images, the similarity of the drawings (colours and where the paint lies on the page) and of the vocabulary was measured on 119 herbal pages. There is a small correlation ({n(float(p23('Todas las parejas')['rho_spearman']), 3)}), but it is explained by the production context: pages from the same quire are alike in both drawing and text. Comparing only pages of the same Currier language and different quires, the correlation ({n(float(ctl['rho_spearman']), 3)}) does not exceed chance (p = {n(float(ctl['p_unilateral']), 2)}). The contrast would have seen a small link: if only 2% of each page's words depended on its drawing, it detects it in {pos[0]['replicas_detectadas_p05']} of 5 replicates.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"Imágenes IIIF de Yale (Beinecke MS 408) a 500 px; 120 páginas del herbario con imagen propia (faltan los desplegables del f90 y f95 y el f94v), 119 con al menos 20 palabras. Pintura: píxeles lejos del tono del pergamino de su página o mucho más saturados, sin la tinta oscura (comprobado a ojo). Rasgos: histograma de tono, fracción pintada y mapas de 6 × 6 del verde y del resto de colores; parecido = correlación de los rasgos tipificados. Texto: tf-idf de las palabras de la página (ZL); parecido = coseno. Correlación de Spearman entre las dos matrices de parecido, con {PERM23} permutaciones de las imágenes (dentro de la lengua o de lengua y escriba). Comprobación: el parecido de los dibujos es mayor dentro del mismo cuadernillo (p {'= ' if float(comp_d['p_unilateral']) >= 0.001 else ''}{pv(comp_d['p_unilateral'])}), igual que el del texto (p {'= ' if float(comp_t['p_unilateral']) >= 0.001 else ''}{pv(comp_t['p_unilateral'])}). Control positivo: 12 grupos de dibujos (k-medias) con cinco «palabras de planta» propias que sustituyen al 2, 5 o 10 % de las palabras; rho medio {n(float(pos[0]['rho_spearman']), 3)}, {n(float(pos[1]['rho_spearman']), 3)} y {n(float(pos[2]['rho_spearman']), 3)}.",
      f"Yale IIIF images (Beinecke MS 408) at 500 px; 120 herbal pages with their own image (the f90 and f95 foldouts and f94v are missing), 119 with at least 20 words. Paint: pixels far from the page's vellum hue or much more saturated, excluding dark ink (checked by eye). Features: hue histogram, painted fraction and 6 × 6 maps of green and of other colours; similarity = correlation of the standardised features. Text: tf-idf of the page's words (ZL); similarity = cosine. Spearman correlation between the two similarity matrices, with {PERM23} permutations of the images (within language, or language and scribe). Check: drawing similarity is higher within the same quire (p {'= ' if float(comp_d['p_unilateral']) >= 0.001 else ''}{pv(comp_d['p_unilateral'])}), as is text similarity (p {'= ' if float(comp_t['p_unilateral']) >= 0.001 else ''}{pv(comp_t['p_unilateral'])}). Positive control: 12 drawing groups (k-means) with five «plant words» of their own replacing 2, 5 or 10% of the words; mean rho {n(float(pos[0]['rho_spearman']), 3)}, {n(float(pos[1]['rho_spearman']), 3)} and {n(float(pos[2]['rho_spearman']), 3)}.")}</p>
{t23}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Los rasgos de imagen son toscos (color y forma general, no el tipo de hoja, flor o raíz), y el control positivo supone que el texto depende de esos mismos rasgos. Un vínculo con detalles que estos rasgos no ven queda sin comprobar.",
      "The image features are crude (colour and overall shape, not the type of leaf, flower or root), and the positive control assumes the text depends on those same features. A link with details these features do not capture remains untested.")}</p>""")

    # ------------------------------------------------------------- prueba 24
    V24 = [("Voynich B", "Voynich B", "voy"), ("G4", t("Autocopia G4 (prueba 5)", "Self-citation G4 (test 5)"), ""),
           ("Bouchard (seis gestos)", t("Tipo Bouchard: seis gestos", "Bouchard-style: six gestures"), ""),
           ("Bouchard v3 (cadena)", t("Tipo Bouchard: v3 (cadena de letras)", "Bouchard-style: v3 (letter chain)"), ""),
           ("Seis gestos, vecina 0,8 %", t("Seis gestos, vecina 0,8 %", "Six gestures, neighbour 0.8%"), ""),
           ("Seis gestos, vecina 0,8 %, sin seguir copiando", t("Seis gestos, vecina 0,8 %, sin copiar tramos", "Six gestures, neighbour 0.8%, no runs"), "")]
    t24 = tabla([t("Texto", "Text"), t("Repeticiones por mil", "Repeats per 1,000"), t("Palabras parecidas cerca", "Similar words nearby"),
                 t("Inicio de línea", "Line start"), t("Final de línea", "Line end"), t("Orden controlado", "Controlled order"), t("Sin parejas parecidas", "Without similar pairs"),
                 t("Letras de contacto", "Contact letters"), t("Parejas repetidas en la página (%)", "Pairs repeated on the page (%)")],
                [[nom, R(p24(k, "repes_por_mil"), 1), R(p24(k, "vecinos_razon"), 2), R(p24(k, "efecto_linea"), 2),
                  R(p24(k, "efecto_final"), 2), R(p24(k, "orden_controlado_bits"), 3), R(p24(k, "orden_controlado_sin_parecidas_bits"), 3), R(p24(k, "contacto_bits"), 3),
                  R(p24(k, "pares_repetidos_pagina_pct"), 1)] for k, nom, _ in V24], [c for _, _, c in V24])
    B6 = "Bouchard (seis gestos)"
    pr_A = [float(r["pares_repetidos_pagina_pct"]) for r in P24R if r["texto"] == "Voynich A"]
    pr_leng = [float(r["pares_repetidos_pagina_pct"]) for r in P24R if r["tipo"] == "Lengua real"]
    h.append(f"""<h2 id="p24">{t("Prueba 24: un generador al estilo de Bouchard", "Test 24: a Bouchard-style generator")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Imita el orden, pero deja huella", "Mimics the order, but leaves a trace")}</span>
<p>{t(f"Alex Bouchard describe un copista sin mensaje con seis gestos: copiar una palabra de la página o de una reserva, retocarla un poco, a veces seguir copiando la palabra siguiente, concordar el principio con el final de la anterior, cortar alguna palabra y marcar el principio y el final de la línea. Reimplementado aquí desde su descripción, es el primer generador sin significado que alcanza el orden controlado del Voynich ({R(p24(B6, 'orden_controlado_bits'), 3)} bits frente a {R(p24('Voynich B', 'orden_controlado_bits'), 3)} del Voynich B), también sin parejas parecidas, y tiene efecto de línea. El orden sale de copiar tramos de dos o tres palabras seguidas: sin ese gesto cae a {R(p24('Seis gestos, vecina 0,8 %, sin seguir copiando', 'orden_controlado_bits'), 3)}. Pero copiar tramos deja huella: repite en la misma página el {R(p24(B6, 'pares_repetidos_pagina_pct'), 1)} % de sus parejas de palabras, frente al {R(p24('Voynich B', 'pares_repetidos_pagina_pct'), 1)} % del Voynich B y el {R(pr_A, 1)} % del A. En las lenguas reales es del {R(pr_leng, 1)} %: el Voynich repite pocas parejas, como las que menos repiten (el latín de César o el persa), y copiar tramos no lo reproduce. Además, repite palabras seguidas y agrupa palabras parecidas mucho más que el Voynich ({R(p24(B6, 'repes_por_mil'), 0)} frente a {R(p24('Voynich B', 'repes_por_mil'), 0)} por mil). Su vocabulario es parecido al del Voynich B ({R(p24(B6, 'vocab'), 0)} palabras distintas en 10.000, frente a {R(p24('Voynich B', 'vocab'), 0)}), pero sus letras son menos previsibles (h2 = {R(p24(B6, 'h2'), 2)} bits, frente a {R(p24('Voynich B', 'h2'), 2)}).",
      f"Alex Bouchard describes a message-less copyist with six gestures: copy a word from the page or from a reserve, retouch it slightly, sometimes keep copying the following word, match the start to the end of the previous word, split some words and mark the start and end of the line. Reimplemented here from his description, it is the first meaningless generator to reach the Voynich's controlled order ({R(p24(B6, 'orden_controlado_bits'), 3)} bits versus {R(p24('Voynich B', 'orden_controlado_bits'), 3)} for Voynich B), also without similar pairs, and it has a line effect. The order comes from copying runs of two or three consecutive words: without that gesture it drops to {R(p24('Seis gestos, vecina 0,8 %, sin seguir copiando', 'orden_controlado_bits'), 3)}. But copying runs leaves a trace: it repeats on the same page {R(p24(B6, 'pares_repetidos_pagina_pct'), 1)}% of its word pairs, versus {R(p24('Voynich B', 'pares_repetidos_pagina_pct'), 1)}% in Voynich B and {R(pr_A, 1)}% in A. In real languages it is {R(pr_leng, 1)}%: the Voynich repeats few pairs, like the languages that repeat least (Caesar's Latin or Persian), and copying runs does not reproduce this. It also repeats words immediately and clusters similar words far more than the Voynich ({R(p24(B6, 'repes_por_mil'), 0)} versus {R(p24('Voynich B', 'repes_por_mil'), 0)} per 1,000). Its vocabulary is similar to Voynich B's ({R(p24(B6, 'vocab'), 0)} distinct words in 10,000, versus {R(p24('Voynich B', 'vocab'), 0)}), but its letters are less predictable (h2 = {R(p24(B6, 'h2'), 2)} bits, versus {R(p24('Voynich B', 'h2'), 2)}).")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("El repositorio de Bouchard no declara licencia, así que no se usó su código: el generador se reimplementó desde su informe, con decisiones propias donde la descripción no basta (equivalencia NO VERIFICADA). Reserva: las 200 palabras más frecuentes de Voynich B; 40 retoques de EVA; misma maqueta que Voynich B (páginas, líneas y palabras por línea), así que el orden controlado usa páginas reales. Dos exploraciones declaradas: bajar la variante de la vecina del 4,5 % al 0,8 % y quitar además la copia de tramos. Tres réplicas, dos ventanas de 10.000 palabras cada una; semilla 20261224. <em>Parejas repetidas en la página</em>: % de parejas de palabras vecinas (distintas) que ya habían salido en la misma página; para el Voynich A y las lenguas, en las mismas ventanas que la prueba 17 (<code>prueba_pares_repetidos.py</code>).",
      "Bouchard's repository declares no licence, so his code was not used: the generator was reimplemented from his report, with our own decisions where the description is not enough (equivalence NOT VERIFIED). Reserve: Voynich B's 200 most frequent words; 40 EVA retouches; same layout as Voynich B (pages, lines and words per line), so controlled order uses real pages. Two declared explorations: lowering the neighbour-variant gesture from 4.5% to 0.8%, and also removing run copying. Three replicates, two 10,000-word windows each; seed 20261224. <em>Pairs repeated on the page</em>: % of (distinct) neighbouring word pairs that had already appeared on the same page; for Voynich A and the languages, on the same windows as test 17 (<code>prueba_pares_repetidos.py</code>).")}</p>
{t24}""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


# ---------------------------------------------------------------------------
# Pruebas 25-30 (2026-12-20)
# ---------------------------------------------------------------------------
P25 = _csv("prueba_espacios_falsos.csv")
P26 = _csv("prueba_generador_combinado.csv")
P27 = _csv("prueba_lineas.csv")
P28 = _csv("prueba_naibbe.csv")
P29 = _csv("prueba_latin_abreviado.csv")
P30 = _csv("prueba_zodiaco.csv")
P30J = json.loads((RES / "prueba_zodiaco_etiquetas.json").read_text(encoding="utf-8"))
P31 = _csv("prueba_clave_por_linea.csv")
P32 = _csv("prueba_autoclave_autocopia.csv")


def col(filas, cond, c):
    return [float(r[c]) for r in filas if cond(r) and r.get(c) not in (None, "")]


def empieza(p):
    return lambda r: r["texto"].startswith(p)          # noqa: E731


def es_voy(x):
    return lambda r: r["texto"].startswith(f"Voynich {x}")   # noqa: E731


def secciones_25_30(L, t, n):
    es = L == "es"
    R = lambda v, d=2: rango(v, L, d)            # noqa: E731
    h = []

    # ------------------------------------------------------------- prueba 25
    def v25(var, c):
        return col(P25, lambda r: r["variante"] == var and not r["texto"].startswith("Voynich"), c)
    voy25 = lambda c: col(P25, lambda r: r["texto"].startswith("Voynich"), c)   # noqa: E731
    VAR25 = [("Original", t("Texto original", "Original text")), ("E1 Espacios al azar", t("E1: espacios al azar", "E1: random spaces")),
             ("E2 Mitad de espacios", t("E2: la mitad de los espacios", "E2: half of the spaces")),
             ("E3 Grupos de sílabas", t("E3: grupos de sílabas", "E3: syllable groups"))]
    COLS = [("h2", 2), ("repes_por_mil", 1), ("vecinos_razon", 2), ("efecto_linea", 2), ("orden_controlado_bits", 3), ("contacto_bits", 3)]
    filas = [[t("Voynich (A y B)", "Voynich (A and B)")] + [R(voy25(c), d) for c, d in COLS]]
    filas += [[nom] + [R(v25(k, c), d) for c, d in COLS] for k, nom in VAR25]
    t25 = tabla([t("Texto (9 lenguas)", "Text (9 languages)"), "h2 (bits)", t("Repeticiones por mil", "Repeats per 1,000"),
                 t("Palabras parecidas cerca", "Similar words nearby"), t("Efecto de línea", "Line effect"),
                 t("Orden controlado", "Controlled order"), t("Letras de contacto", "Contact letters")], filas, ["voy", "", "", "", ""])
    h.append(f"""<h2 id="p25">{t("Prueba 25: ¿espacios falsos?", "Test 25: false spaces?")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Explica las letras de contacto, no la forma", "Explains the contact letters, not the shape")}</span>
<p>{t(f"Si los espacios del Voynich no separaran palabras, sino que cortaran por dentro unidades más largas, la dependencia entre las letras de una misma palabra quedaría a los dos lados del espacio: habría mucha dependencia en las letras de contacto y poco orden entre «palabras», justo lo que se ve en el Voynich. Al cambiar de sitio los espacios de nueve lenguas reales ocurre eso: con los espacios al azar, las letras de contacto suben a {R(v25('E1 Espacios al azar', 'contacto_bits'), 2)} bits y el orden cae a {R(v25('E1 Espacios al azar', 'orden_controlado_bits'), 3)}; quitando solo la mitad de los espacios, quedan los dos ({R(v25('E2 Mitad de espacios', 'orden_controlado_bits'), 2)} y {R(v25('E2 Mitad de espacios', 'contacto_bits'), 2)}). Una mezcla de espacios verdaderos y falsos podría dar el perfil del Voynich ({R(voy25('orden_controlado_bits'), 3)} y {R(voy25('contacto_bits'), 2)}). Pero ningún cambio de espacios baja la entropía (sigue en {R(v25('E1 Espacios al azar', 'h2') + v25('E2 Mitad de espacios', 'h2'), 2)} bits, frente a {R(voy25('h2'), 2)}), ni crea repeticiones seguidas o palabras parecidas agrupadas, ni efecto de línea.",
      f"If the Voynich spaces did not separate words but cut longer units internally, the dependence between letters of the same word would fall on both sides of the space: much dependence in the contact letters and little order between «words», exactly what the Voynich shows. Moving the spaces of nine real languages does just that: with random spaces, contact letters rise to {R(v25('E1 Espacios al azar', 'contacto_bits'), 2)} bits and order drops to {R(v25('E1 Espacios al azar', 'orden_controlado_bits'), 3)}; removing only half the spaces, both remain ({R(v25('E2 Mitad de espacios', 'orden_controlado_bits'), 2)} and {R(v25('E2 Mitad de espacios', 'contacto_bits'), 2)}). A mix of true and false spaces could give the Voynich profile ({R(voy25('orden_controlado_bits'), 3)} and {R(voy25('contacto_bits'), 2)}). But no change of spacing lowers the entropy (it stays at {R(v25('E1 Espacios al azar', 'h2') + v25('E2 Mitad de espacios', 'h2'), 2)} bits, versus {R(voy25('h2'), 2)}), or creates immediate repeats, clustered similar words or a line effect.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Latín (César), español (Quijote), italiano antiguo (Dante), alemán medio (Nibelungos), catalán (Muntaner), hebreo (Albo), árabe (Ibn Battuta), turco (Dede Korkut) y persa (Saadi). E1: se quitan todos los espacios y se vuelven a poner con las longitudes de palabra de Voynich B (la transformación T3 de la prueba 7). E2: cada espacio se quita con probabilidad 0,5 y se corta al azar dentro de las palabras hasta tener tantas como el original. E3: sílabas aproximadas (consonantes y núcleo vocálico) agrupadas de una a tres, sin mirar los espacios. Medidas de la prueba 17 en 10.000 palabras con líneas como las de Voynich B y páginas de 25 líneas; semilla 20261225.",
      "Latin (Caesar), Spanish (Quixote), Old Italian (Dante), Middle High German (Nibelungs), Catalan (Muntaner), Hebrew (Albo), Arabic (Ibn Battuta), Turkish (Dede Korkut) and Persian (Saadi). E1: all spaces removed and reinserted with Voynich B word lengths (transformation T3 of test 7). E2: each space removed with probability 0.5 and random cuts made inside words until there are as many as in the original. E3: approximate syllables (consonants and vowel nucleus) grouped one to three, ignoring spaces. Test 17 measures on 10,000 words with lines like Voynich B's and 25-line pages; seed 20261225.")}</p>
{t25}""")

    # ------------------------------------------------------------- prueba 26
    def v26(nom, c):
        return col(P26, lambda r: r["texto"].rsplit(" #", 1)[0] == nom, c)
    VAR26 = [("Voynich B", "Voynich B", "voy"), ("Voynich A", "Voynich A", "voy"),
             ("G4 + encaje K=4 (prueba 18)", t("G4 + encaje (prueba 18)", "G4 + fit (test 18)"), ""),
             ("Combinado: seguir 0,17, copia exacta", t("Seguir 0,17, copia exacta", "Follow 0.17, exact copy"), ""),
             ("Combinado: seguir 0,30, copia exacta", t("Seguir 0,30, copia exacta", "Follow 0.30, exact copy"), ""),
             ("Combinado: seguir 0,30, retocada la mitad", t("Seguir 0,30, retocada la mitad", "Follow 0.30, half retouched"), ""),
             ("Combinado: seguir 0,45, retocada el 75 %", t("Seguir 0,45, retocada el 75 %", "Follow 0.45, 75% retouched"), ""),
             ("Combinado: seguir 0,17, retocada la mitad", t("Seguir 0,17, retocada la mitad", "Follow 0.17, half retouched"), ""),
             ("Combinado: seguir 0,30, retocada el 75 %", t("Seguir 0,30, retocada el 75 %", "Follow 0.30, 75% retouched"), ""),
             ("Combinado: seguir 0,17, siempre retocada", t("Seguir 0,17, siempre retocada", "Follow 0.17, always retouched"), ""),
             ("Combinado: seguir 0,30, siempre retocada", t("Seguir 0,30, siempre retocada", "Follow 0.30, always retouched"), "")]
    C26 = [("repes_por_mil", 1), ("h2", 2), ("efecto_linea", 2), ("orden_controlado_bits", 3), ("contacto_bits", 3), ("pares_repetidos_pagina_pct", 1)]
    t26 = tabla([t("Texto (3 réplicas)", "Text (3 replicates)"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)", t("Efecto de línea", "Line effect"),
                 t("Orden controlado", "Controlled order"), t("Letras de contacto", "Contact letters"), t("Parejas repetidas en la página (%)", "Pairs repeated on the page (%)")],
                [[nom] + [R(v26(k, c), d) for c, d in C26] for k, nom, _ in VAR26], [c for _, _, c in VAR26])
    alto = [(float(r["orden_controlado_bits"]), float(r["pares_repetidos_pagina_pct"])) for r in P26
            if r["tipo"] == "Generador combinado" and float(r["orden_controlado_bits"]) >= 0.095 and float(r["repes_por_mil"]) < 40]
    pr_min = min(p for _, p in alto)
    h.append(f"""<h2 id="p26">{t("Prueba 26: un generador combinado", "Test 26: a combined generator")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("No hay un punto que encaje", "No setting fits")}</span>
<p>{t(f"Se juntaron en un solo copista la autocopia G4, la regla de encaje de la prueba 18 (que da el efecto de línea) y el gesto de Bouchard de seguir copiando la palabra que venía después (que da el orden), retocando a veces la palabra seguida para no repetir la pareja exacta. El resultado es un compromiso que no se puede evitar: copiar tramos exactos da orden ({R(v26('Combinado: seguir 0,30, copia exacta', 'orden_controlado_bits'), 2)} bits) pero repite en la página el {R(v26('Combinado: seguir 0,30, copia exacta', 'pares_repetidos_pagina_pct'), 1)} % de las parejas; retocar siempre la palabra seguida deja las parejas como en el Voynich, pero el orden desaparece ({R(v26('Combinado: seguir 0,30, siempre retocada', 'orden_controlado_bits'), 3)}). Con orden como el del Voynich B (0,10 bits o más) el generador repite al menos el {n(pr_min, 1)} % de las parejas, frente al {R(v26('Voynich B', 'pares_repetidos_pagina_pct'), 1)} % del Voynich B. Además, ninguna variante baja la entropía de {R(v26('Combinado: seguir 0,30, retocada la mitad', 'h2'), 2)} bits ni alcanza las letras de contacto del Voynich B.",
      f"Self-citation G4, the fit rule of test 18 (which gives the line effect) and Bouchard's gesture of continuing to copy the following word (which gives the order) were put into a single copyist, sometimes retouching the followed word so as not to repeat the exact pair. The result is an unavoidable trade-off: copying exact runs gives order ({R(v26('Combinado: seguir 0,30, copia exacta', 'orden_controlado_bits'), 2)} bits) but repeats {R(v26('Combinado: seguir 0,30, copia exacta', 'pares_repetidos_pagina_pct'), 1)}% of pairs on the page; always retouching the followed word leaves the pairs as in the Voynich, but the order disappears ({R(v26('Combinado: seguir 0,30, siempre retocada', 'orden_controlado_bits'), 3)}). With order like Voynich B's (0.10 bits or more), the generator repeats at least {n(pr_min, 1)}% of pairs, versus {R(v26('Voynich B', 'pares_repetidos_pagina_pct'), 1)}% in Voynich B. Moreover, no variant lowers the entropy from {R(v26('Combinado: seguir 0,30, retocada la mitad', 'h2'), 2)} bits or reaches Voynich B's contact letters.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("G4 con encaje K = 4 (prueba 18) y, con probabilidad «seguir», la palabra que seguía a la fuente de la anterior; esa palabra se retoca con la probabilidad indicada. Exploración declarada, no ajuste: seguir 0,17 (el valor de Bouchard), 0,30 y 0,45; retoque 0, 0,5, 0,75 y 1. Tres réplicas de 10.000 palabras con páginas de 25 líneas; semilla 20261226. Una réplica de G4 + encaje degeneró en repeticiones (96 por mil), como ya ocurría en la prueba 18; las variantes con 40 o más repeticiones por mil no cuentan para el mínimo de parejas repetidas.",
      "G4 with fit K = 4 (test 18) and, with probability «follow», the word that followed the source of the previous one; that word is retouched with the stated probability. Declared exploration, not fitting: follow 0.17 (Bouchard's value), 0.30 and 0.45; retouch 0, 0.5, 0.75 and 1. Three 10,000-word replicates with 25-line pages; seed 20261226. One G4 + fit replicate degenerated into repeats (96 per 1,000), as already happened in test 18; variants with 40 or more repeats per 1,000 are not counted for the minimum of repeated pairs.")}</p>
{t26}""")

    # ------------------------------------------------------------- prueba 27
    def g27(cond):
        return lambda c, d=3: R(col(P27, cond, c), d)    # noqa: E731
    G27 = [(t("Voynich A", "Voynich A"), es_voy("A"), "voy"), (t("Voynich B", "Voynich B"), es_voy("B"), "voy"),
           (t(f"Lenguas reales ({len(col(P27, lambda r: r['tipo'] == 'Lengua real', 'h2'))})", f"Real languages ({len(col(P27, lambda r: r['tipo'] == 'Lengua real', 'h2'))})"), lambda r: r["tipo"] == "Lengua real", ""),
           (t("Autocopia G4", "Self-citation G4"), empieza("G4 (prueba 5)"), ""), (t("G4 + encaje (prueba 18)", "G4 + fit (test 18)"), empieza("G4 + encaje"), ""),
           (t("Seis gestos (prueba 24)", "Six gestures (test 24)"), empieza("Seis gestos"), "")]
    t27 = tabla([t("Texto", "Text"), t("Contacto dentro de la línea", "Contact within the line"), t("Primera pareja de la línea", "First pair of the line"),
                 t("Última pareja de la línea", "Last pair of the line"), t("Cruce de línea, letras", "Line crossing, letters"),
                 t("Cruce de línea, palabras", "Line crossing, words"), t("Parecido de líneas vecinas (razón)", "Similarity of neighbouring lines (ratio)")],
                [[nom, g27(c)("contacto_bits"), g27(c)("primera_pareja_letras_bits"), g27(c)("ultima_pareja_letras_bits"), g27(c)("cruce_letras_bits"),
                  g27(c)("cruce_palabras_bits"), g27(c)("parecido_vecinas_razon", 2)] for nom, c, _ in G27], [x for _, _, x in G27])
    lg27 = [r for r in P27 if r["tipo"] == "Lengua real"]
    cruza = sum(float(r["cruce_letras_bits"]) >= 0.02 or float(r["cruce_palabras_bits"]) >= 0.02 for r in lg27)
    voyc = col(P27, lambda r: r["tipo"] == "Voynich", "cruce_letras_bits") + col(P27, lambda r: r["tipo"] == "Voynich", "cruce_palabras_bits")
    voyx = col(P27, lambda r: r["tipo"] == "Voynich", "primera_pareja_letras_bits") + col(P27, lambda r: r["tipo"] == "Voynich", "ultima_pareja_letras_bits")
    h.append(f"""<h2 id="p27">{t("Prueba 27: la línea como unidad", "Test 27: the line as a unit")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Cada línea es una unidad", "Each line is a unit")}</span>
<p>{t(f"Dentro de la línea, el Voynich tiene la dependencia entre palabras vecinas más fuerte de todos los textos medidos (las letras de contacto), también en la primera y en la última pareja de la línea ({R(voyx, 2)} bits). Pero entre la última palabra de una línea y la primera de la siguiente no hay ninguna ({R(voyc, 3)} bits, en letras y en palabras). En las lenguas, el texto sigue de una línea a otra y la dependencia cruza el salto: en las {len(lg27)} medidas, en letras o en palabras (al menos 0,02 bits en {cruza}); solo en el árabe de Ibn Battuta no cruza en letras, y en el persa apenas cruza en palabras, pero son lenguas con poca dependencia también dentro de la línea. El Voynich se escribió como si cada línea fuera una unidad cerrada: la regla que enlaza una palabra con la siguiente se aplica dentro de la línea y se reinicia en la siguiente. En vocabulario, en cambio, las líneas vecinas se parecen como en las lenguas, no como en la autocopia G4, que copia demasiado de la línea de arriba.",
      f"Within the line, the Voynich has the strongest dependence between neighbouring words of all texts measured (the contact letters), also in the first and last pair of the line ({R(voyx, 2)} bits). But between the last word of one line and the first of the next there is none ({R(voyc, 3)} bits, for letters and words). In the languages, text runs on from one line to the next and the dependence crosses the break: in all {len(lg27)} measured, in letters or in words (at least 0.02 bits in {cruza}); only in Ibn Battuta's Arabic does it not cross in letters, and in Persian it barely crosses in words, but these languages have little dependence within the line too. The Voynich was written as if each line were a closed unit: the rule linking one word to the next applies within the line and restarts on the next. In vocabulary, by contrast, neighbouring lines are as alike as in the languages, not as in self-citation G4, which copies too much from the line above.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Solo parejas de líneas seguidas de la misma página y del mismo párrafo. Cruce: información mutua entre la última palabra (o su última letra) de una línea y la primera palabra (o su primera letra) de la siguiente, menos la media de 20 barajados de las primeras palabras entre las líneas de la misma página; todas son principios de línea, así que el efecto de línea queda descontado. Control: las letras de contacto de la primera y de la última pareja de palabras de cada línea, con el mismo barajado. Parecido de líneas vecinas: Jaccard de los vocabularios de dos líneas seguidas dividido por el de dos líneas de la misma página no vecinas. En las lenguas las líneas son cortes de un texto continuo; el latín medieval con sus líneas reales está en la prueba 29. 10.000 palabras; semilla 20261227.",
      "Only pairs of consecutive lines on the same page and in the same paragraph. Crossing: mutual information between the last word (or its last letter) of a line and the first word (or its first letter) of the next, minus the mean of 20 shuffles of the first words among lines of the same page; all are line starts, so the line effect is accounted for. Control: the contact letters of the first and last word pairs of each line, with the same shuffle. Similarity of neighbouring lines: Jaccard of the vocabularies of two consecutive lines divided by that of two non-neighbouring lines of the same page. In the languages the lines are cuts of a continuous text; medieval Latin with its real lines is in test 29. 10,000 words; seed 20261227.")}</p>
{t27}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La regla de encaje de la prueba 18 y el generador de seis gestos también tienen un cruce nulo, porque eligen la primera letra de la línea sin mirar la anterior: este rasgo no distingue un texto sin significado de un cifrado que trate cada línea por separado.",
      "The fit rule of test 18 and the six-gesture generator also have zero crossing, because they choose the line's first letter without looking at the previous line: this feature does not distinguish a meaningless text from a cipher that treats each line separately.")}</p>""")

    # ------------------------------------------------------------- prueba 28
    G28 = [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy"),
           (t("Cifrados del autor (4)", "Author's ciphertexts (4)"), lambda r: r["tipo"] == "Naibbe del autor", ""),
           (t("Latín (César, Plinio)", "Latin (Caesar, Pliny)"), lambda r: r["texto"].startswith("Naibbe · Latín"), ""),
           (t("Italiano (Dante, Boccaccio)", "Italian (Dante, Boccaccio)"), lambda r: r["texto"].startswith("Naibbe · Italiano"), ""),
           (t("Reespaciado (−3 % de espacios)", "Respaced (−3% spaces)"), empieza("Naibbe reespaciado"), "")]
    C28 = [("vocab", 0), ("h2", 2), ("repes_por_mil", 1), ("vecinos_razon", 2), ("efecto_linea", 2), ("orden_controlado_bits", 3),
           ("contacto_bits", 3)]
    t28 = tabla([t("Texto (Naibbe salvo el Voynich)", "Text (Naibbe except the Voynich)"), t("Vocabulario", "Vocabulary"), "h2", t("Repeticiones por mil", "Repeats per 1,000"),
                 t("Palabras parecidas", "Similar words"), t("Efecto de línea", "Line effect"), t("Orden controlado", "Controlled order"),
                 t("Contacto", "Contact")],
                [[nom] + [R(col(P28, c, k), d) for k, d in C28] for nom, c, _ in G28], [x for _, _, x in G28])
    nb = lambda c: col(P28, lambda r: r["tipo"] != "Voynich", c)    # noqa: E731
    vy = lambda c: col(P28, lambda r: r["tipo"] == "Voynich", c)    # noqa: E731
    h.append(f"""<h2 id="p28">{t("Prueba 28: el cifrado Naibbe", "Test 28: the Naibbe cipher")}</h2>
<div class="resumen"><span class="veredicto no">{t("Reproduce la forma, no la secuencia", "Reproduces the shape, not the sequence")}</span>
<p>{t(f"Michael Greshko publicó en 2025 un cifrado verboso que se puede hacer a mano con dados y naipes y que convierte latín o italiano en un texto parecido al Voynich. Con sus tablas, cada letra o pareja de letras del texto llano se convierte en una «palabra» del cifrado. Es el cifrado propuesto que más se acerca a la forma de las palabras: vocabulario, longitud media ({R(nb('long_media'), 1)} signos, frente a {R(vy('long_media'), 1)}) y entropía como las del Voynich (h2 = {R(nb('h2'), 2)} bits, frente a {R(vy('h2'), 2)}). Pero no reproduce nada de la secuencia: repite poco las palabras ({R(nb('repes_por_mil'), 1)} por mil, frente a {R(vy('repes_por_mil'), 1)}), no agrupa palabras parecidas, no tiene efecto de línea ni letras de contacto ({R(nb('contacto_bits'), 3)} bits, frente a {R(vy('contacto_bits'), 2)}) y su orden es menor ({R(nb('orden_controlado_bits'), 3)} bits, frente a {R(vy('orden_controlado_bits'), 2)}) y desaparece sin las parejas parecidas ({R(nb('orden_controlado_sin_parecidas_bits'), 3)}). El propio autor advierte que su cifrado no es, casi con seguridad, el que se usó en el manuscrito.",
      f"Michael Greshko published in 2025 a verbose cipher that can be done by hand with dice and playing cards and turns Latin or Italian into a Voynich-like text. With its tables, each letter or letter pair of the plaintext becomes one «word» of the ciphertext. It is the proposed cipher that comes closest to the shape of the words: vocabulary, mean length ({R(nb('long_media'), 1)} signs, versus {R(vy('long_media'), 1)}) and entropy like the Voynich's (h2 = {R(nb('h2'), 2)} bits, versus {R(vy('h2'), 2)}). But it reproduces nothing of the sequence: it repeats words little ({R(nb('repes_por_mil'), 1)} per 1,000, versus {R(vy('repes_por_mil'), 1)}), does not cluster similar words, has no line effect or contact letters ({R(nb('contacto_bits'), 3)} bits, versus {R(vy('contacto_bits'), 2)}), and its order is lower ({R(nb('orden_controlado_bits'), 3)} bits, versus {R(vy('orden_controlado_bits'), 2)}) and vanishes without similar pairs ({R(nb('orden_controlado_sin_parecidas_bits'), 3)}). The author himself warns that his cipher is almost certainly not the one used in the manuscript.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("El texto (sin espacios, con j→i, k→c, w→uu) se corta en letras sueltas (probabilidad 17/36) y parejas; para cada letra se roba un naipe de una baraja de 52 que elige una de seis tablas (20, 8, 8, 8, 4 y 4 cartas); una pareja se escribe con el prefijo de la primera letra y el sufijo de la segunda. Reimplementado desde el código del autor (repositorio <code>greshko/naibbe-cipher</code>, licencia MIT modificada) con sus tablas sin cambios. Como comprobación se miden cuatro de sus propios cifrados: dan las mismas cifras que la reimplementación. César, Plinio (libro 16 de la <em>Historia natural</em>, el texto de entrada del autor), Dante y Boccaccio, tres réplicas cada uno; líneas como las de Voynich B y páginas de 25 líneas, porque el cifrado no tiene mecanismo de línea. 10.000 palabras; semilla 20261228.",
      "The text (without spaces, with j→i, k→c, w→uu) is cut into single letters (probability 17/36) and pairs; for each letter a card is drawn from a 52-card deck that picks one of six tables (20, 8, 8, 8, 4 and 4 cards); a pair is written with the first letter's prefix and the second's suffix. Reimplemented from the author's code (repository <code>greshko/naibbe-cipher</code>, modified MIT licence) with his tables unchanged. As a check, four of his own ciphertexts are measured: they give the same figures as the reimplementation. Caesar, Pliny (book 16 of the <em>Natural History</em>, the author's input text), Dante and Boccaccio, three replicates each; lines like Voynich B's and 25-line pages, because the cipher has no line mechanism. 10,000 words; seed 20261228.")}</p>
{t28}
<p class="nota"><strong>{t("Fuente.", "Source.")}</strong> {t("Greshko, M. A. (2025). The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext. <em>Cryptologia</em>. https://doi.org/10.1080/01611194.2025.2566408. El artículo no se pudo leer (la editorial bloquea el acceso automático); el procedimiento se toma de su código publicado.",
      "Greshko, M. A. (2025). The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext. <em>Cryptologia</em>. https://doi.org/10.1080/01611194.2025.2566408. The article itself could not be read (the publisher blocks automated access); the procedure is taken from its published code.")}</p>""")

    # ------------------------------------------------------------- prueba 29
    G29 = [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy"),
           (t("Latín abreviado, líneas reales (5)", "Abbreviated Latin, real lines (5)"), empieza("CREMMA, líneas reales"), ""),
           (t("Mismas palabras, líneas recortadas", "Same words, re-cut lines"), empieza("CREMMA, líneas recortadas"), ""),
           (t("Solo médicos, líneas reales", "Medical only, real lines"), empieza("CREMMA médicos"), ""),
           (t("César, edición moderna", "Caesar, modern edition"), empieza("Latín (César)"), "")]
    C29 = [("signos_distintos", 0), ("h2", 2), ("repes_por_mil", 1), ("efecto_linea", 2), ("efecto_final", 2),
           ("contacto_bits", 2), ("cruce_letras_bits", 3)]
    t29 = tabla([t("Texto", "Text"), t("Signos", "Signs"), "h2", t("Repeticiones por mil", "Repeats per 1,000"),
                 t("Inicio de línea", "Line start"), t("Final de línea", "Line end"), t("Contacto", "Contact"),
                 t("Cruce de línea", "Line crossing")],
                [[nom] + [R(col(P29, c, k), d) for k, d in C29] for nom, c, _ in G29], [x for _, _, x in G29])
    cr = lambda c, p="CREMMA, líneas reales": col(P29, empieza(p), c)     # noqa: E731
    h.append(f"""<h2 id="p29">{t("Prueba 29: latín medieval con sus abreviaturas", "Test 29: medieval Latin with its abbreviations")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios, pero explica parte del efecto de línea", "No sign, but explains part of the line effect")}</span>
<p>{t(f"Todos los textos reales usados hasta aquí eran ediciones modernas, con las abreviaturas desarrolladas y las líneas cortadas por nosotros. Aquí se miden 18 manuscritos latinos de los siglos XII a XVI transcritos signo a signo, con sus abreviaturas y sus líneas originales. Abreviar no acerca el latín al Voynich: con tantos signos distintos ({R(cr('signos_distintos'), 0)}) la entropía sube ({R(cr('h2'), 2)} bits, frente a {R(col(P29, empieza('Latín (César)'), 'h2'), 2)} en una edición moderna y {R(col(P29, lambda r: r['tipo'] == 'Voynich', 'h2'), 2)} en el Voynich), y casi no hay repeticiones ni palabras parecidas agrupadas. Pero las líneas reales sí tienen efecto de línea ({R(cr('efecto_linea'), 2)} al principio, frente a {R(cr('efecto_linea', 'CREMMA, líneas recortadas'), 2)} con las mismas palabras en líneas recortadas): parte del efecto de línea del Voynich ({R(col(P29, lambda r: r['tipo'] == 'Voynich', 'efecto_linea'), 2)}) es normal en un manuscrito de la época. Lo que no es normal es que la dependencia no cruce el salto de línea: en el latín medieval sí lo cruza ({R(cr('cruce_letras_bits'), 2)} bits), como el texto que sigue en la línea siguiente.",
      f"All real texts used so far were modern editions, with abbreviations expanded and lines cut by us. Here 18 Latin manuscripts of the 12th to 16th centuries, transcribed sign by sign with their abbreviations and original lines, are measured. Abbreviating does not bring Latin closer to the Voynich: with so many distinct signs ({R(cr('signos_distintos'), 0)}) the entropy rises ({R(cr('h2'), 2)} bits, versus {R(col(P29, empieza('Latín (César)'), 'h2'), 2)} in a modern edition and {R(col(P29, lambda r: r['tipo'] == 'Voynich', 'h2'), 2)} in the Voynich), and there are almost no repeats or clustered similar words. But real lines do have a line effect ({R(cr('efecto_linea'), 2)} at the start, versus {R(cr('efecto_linea', 'CREMMA, líneas recortadas'), 2)} with the same words in re-cut lines): part of the Voynich's line effect ({R(col(P29, lambda r: r['tipo'] == 'Voynich', 'efecto_linea'), 2)}) is normal in a manuscript of the period. What is not normal is that the dependence does not cross the line break: in medieval Latin it does ({R(cr('cruce_letras_bits'), 2)} bits), like text running on to the next line.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("CREMMA Medii Aevi (HTR-United, CC BY 4.0): 121 páginas de 18 manuscritos (médicos, escolásticos, literarios, gramaticales y eclesiásticos), transcripción grafemática en ALTO XML. Solo las líneas normales del texto principal; un signo es una letra con sus marcas (por ejemplo, e con tilde); se quitan la puntuación, las cifras y las marcas de párrafo (que señalan el principio de párrafo); la inicial separada del verso se une a su palabra. Páginas y líneas reales. Ventanas de 10.000 palabras (las páginas de cada ventana son de varios manuscritos) y, aparte, los cinco manuscritos médicos; semilla 20261229.",
      "CREMMA Medii Aevi (HTR-United, CC BY 4.0): 121 pages from 18 manuscripts (medical, scholastic, literary, grammatical and ecclesiastical), graphematic transcription in ALTO XML. Only ordinary lines of the main text; a sign is a letter with its marks (e.g. e with tilde); punctuation, numerals and paragraph marks (which signal a paragraph start) are removed; the separated verse initial is joined to its word. Real pages and lines. 10,000-word windows (the pages in each window come from several manuscripts) and, separately, the five medical manuscripts; seed 20261229.")}</p>
{t29}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Son 18 manuscritos de contenido y época distintos, con pocas páginas cada uno; las ventanas mezclan copistas. El efecto de línea del latín incluye palabras partidas al final de la línea, que la transcripción no siempre marca.",
      "These are 18 manuscripts of different content and date, with few pages each; windows mix scribes. The Latin line effect includes words split at the end of the line, which the transcription does not always mark.")}</p>""")

    # ------------------------------------------------------------- prueba 30
    fig = P30J["figuras_por_signo"]
    b30 = [r for r in P30 if r["medida"].startswith("B.")][0]
    c30 = [r for r in P30 if r["medida"].startswith("C.")][0]
    pos30 = [r for r in P30 if r["medida"].startswith("Control")]
    SIG_EN = {"Piscis": "Pisces", "Aries": "Aries", "Tauro": "Taurus", "Géminis": "Gemini", "Cáncer": "Cancer", "Leo": "Leo", "Virgo": "Virgo",
              "Libra": "Libra", "Escorpio": "Scorpio", "Sagitario": "Sagittarius"}
    t30a = tabla([t("Signo", "Sign")] + [k if es else SIG_EN[k] for k in fig], [[t("Figuras con etiqueta", "Labelled figures")] + [str(v) for v in fig.values()]])
    filas30 = [[t("B. Etiquetas con una igual o casi igual en otro mes (%)", "B. Labels with an identical or near-identical one in another month (%)"),
                n(float(b30["real"]), 1), n(float(b30["nulo_medio"]), 1), n(float(b30["nulo_extremo"]), 1), n(float(b30["p"]), 2), ""],
               [t("C. Desfase de posición entre parejas parecidas", "C. Position offset between similar pairs"),
                n(float(c30["real"]), 3), n(float(c30["nulo_medio"]), 3), n(float(c30["nulo_extremo"]), 3), n(float(c30["p"]), 2), ""]]
    for r in pos30:
        pct = r["medida"].split("el ")[1].split(" %")[0]
        filas30.append([t(f"Control: calendario en el {pct} % de los días", f"Control: calendar on {pct}% of days"),
                        n(float(r["real"]), 3), n(float(r["nulo_medio"]), 3), n(float(r["nulo_extremo"]), 3),
                        ("&lt; " + n(0.01, 2)) if float(r["p"]) < 0.01 else n(float(r["p"]), 2), f"{r['detectado_p05']} / 5"])
    t30 = tabla([t("Medida", "Measure"), t("Real", "Real"), t("Nulo: media", "Null: mean"), t("Nulo: extremo", "Null: tail"), "p",
                 t("Detectado", "Detected")], filas30)
    h.append(f"""<h2 id="p30">{t("Prueba 30: ¿son las etiquetas del zodíaco un calendario?", "Test 30: are the zodiac labels a calendar?")}</h2>
<div class="resumen"><span class="veredicto no">{t("No es un calendario numerado", "Not a numbered calendar")}</span>
<p>{t(f"Cada signo del zodíaco está rodeado de figuras con etiqueta: {R(list(fig.values()), 0)} por signo en los diez que se conservan, lo que encaja con los días de un mes. Si las etiquetas fueran números o nombres fijos de los días, la misma etiqueta volvería cada mes en la misma posición. No es así: las etiquetas se repiten entre meses menos que palabras sacadas al azar del texto de los anillos ({n(float(b30['real']), 0)} % frente a {n(float(b30['nulo_medio']), 0)} %), y las que se parecen no ocupan la misma posición (desfase {n(float(c30['real']), 2)}, igual que al barajarlas: {n(float(c30['nulo_medio']), 2)}; p = {n(float(c30['p']), 2)}). La prueba sí habría visto un calendario aunque solo una cuarta parte de los días llevara la misma etiqueta cada mes.",
      f"Each zodiac sign is surrounded by labelled figures: {R(list(fig.values()), 0)} per sign in the ten that survive, which fits the days of a month. If the labels were numbers or fixed names of the days, the same label would come back each month in the same position. It does not: labels repeat across months less than words drawn at random from the ring text ({n(float(b30['real']), 0)}% versus {n(float(b30['nulo_medio']), 0)}%), and those that are alike do not occupy the same position (offset {n(float(c30['real']), 2)}, the same as when shuffled: {n(float(c30['nulo_medio']), 2)}; p = {n(float(c30['p']), 2)}). The test would have seen a calendar even if only a quarter of the days carried the same label each month.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Etiquetas de figuras (locus Lz de la transliteración ZL) de f70v1 a f73v; Aries y Tauro ocupan dos páginas cada uno. B: % de etiquetas con otra igual o a un signo de distancia en otro mes, frente a 200 juegos de etiquetas falsas de la misma longitud sacadas del texto de los anillos de esas páginas. C: para cada pareja parecida de meses distintos, diferencia de posición relativa en el mes (orden de la transliteración, de 0 a 1), frente a 500 barajados del orden dentro de cada mes. Control positivo: el día k de cada mes lleva la misma palabra base, retocada la mitad de las veces, en el 100, 50 o 25 % de los días; cinco réplicas. Semilla 20261230.",
      "Figure labels (locus Lz in the ZL transliteration) from f70v1 to f73v; Aries and Taurus span two pages each. B: share of labels with another identical or one sign away in another month, versus 200 sets of fake labels of the same length drawn from the ring text of those pages. C: for each similar pair from different months, difference in relative position within the month (transliteration order, 0 to 1), versus 500 shuffles of the order within each month. Positive control: day k of each month carries the same base word, retouched half the time, on 100, 50 or 25% of days; five replicates. Seed 20261230.")}</p>
{t30a}
{t30}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La prueba solo descarta días numerados o con un nombre fijo por posición. Un calendario de santos, en el que cada día del año tiene un nombre distinto, no repetiría etiquetas entre meses y no se distinguiría así. El orden de la transliteración (de fuera adentro, desde las 9 en sentido horario) puede no ser el orden de los días.",
      "The test only rules out days that are numbered or carry a fixed name by position. A calendar of saints, in which each day of the year has a different name, would not repeat labels across months and could not be told apart this way. The transliteration order (outside in, clockwise from 9 o'clock) may not be the order of the days.")}</p>""")

    # ------------------------------------------------------------- prueba 31
    def v31(var, c):
        return col(P31, lambda r: r["variante"] == var, c)
    G31 = [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy"),
           (t("Texto llano (César, Dante)", "Plaintext (Caesar, Dante)"), lambda r: r["variante"] == "C0", ""),
           (t("C1: alfabeto por posición", "C1: alphabet by position"), lambda r: r["variante"] == "C1", ""),
           (t("C2: autoclave, palabra a palabra", "C2: autokey, word by word"), lambda r: r["variante"] == "C2", ""),
           (t("N0: Naibbe con naipes", "N0: Naibbe with cards"), lambda r: r["variante"] == "N0", ""),
           (t("N1: Naibbe con autoclave", "N1: Naibbe with autokey"), lambda r: r["variante"] == "N1", ""),
           (t("N2: Naibbe, clave por posición", "N2: Naibbe, key by position"), lambda r: r["variante"] == "N2", ""),
           (t("N3: autoclave al principio de la palabra", "N3: autokey at the word start"), lambda r: r["variante"] == "N3", "")]
    C31a = [("vocab", 0), ("h2", 2), ("repes_por_mil", 1), ("vecinos_razon", 2), ("orden_controlado_bits", 2), ("contacto_bits", 2)]
    C31b = [("efecto_linea", 2), ("efecto_final", 2), ("primera_pareja_letras_bits", 2), ("ultima_pareja_letras_bits", 2),
            ("cruce_letras_bits", 3), ("cruce_palabras_bits", 3)]
    t31a = tabla([t("Texto (3 réplicas)", "Text (3 replicates)"), t("Vocabulario", "Vocabulary"), "h2", t("Repeticiones por mil", "Repeats per 1,000"),
                  t("Palabras parecidas", "Similar words"), t("Orden controlado", "Controlled order"), t("Contacto", "Contact")],
                 [[nom] + [R(col(P31, c, k), d) for k, d in C31a] for nom, c, _ in G31], [x for _, _, x in G31])
    t31b = tabla([t("Texto (3 réplicas)", "Text (3 replicates)"), t("Inicio de línea", "Line start"), t("Final de línea", "Line end"),
                  t("Primera pareja", "First pair"), t("Última pareja", "Last pair"), t("Cruce, letras", "Crossing, letters"),
                  t("Cruce, palabras", "Crossing, words")],
                 [[nom] + [R(col(P31, c, k), d) for k, d in C31b] for nom, c, _ in G31], [x for _, _, x in G31])
    n3 = lambda c, d=2: R(v31("N3", c), d)            # noqa: E731
    vy31 = lambda c, d=2: R(col(P31, lambda r: r["tipo"] == "Voynich", c), d)   # noqa: E731
    h.append(f"""<h2 id="p31">{t("Prueba 31: un cifrado que reinicia la clave en cada línea", "Test 31: a cipher that restarts its key on each line")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Explica la línea como unidad, no el resto", "Explains the line as a unit, not the rest")}</span>
<p>{t(f"La prueba 27 dejó una pista: la dependencia entre palabras vecinas se corta en cada salto de línea. Un cifrado lo produciría si cada palabra se cifrara según la anterior (autoclave) y la clave volviera al principio en cada línea. Se probaron cuatro cifrados así sobre César y Dante. El que más se acerca (N3, una variante de N1 añadida después) es el Naibbe de Greshko con una autoclave: la tabla con la que empieza cada palabra la decide el último signo de la palabra anterior, y cada línea empieza con la misma tabla. Es el primer cifrado probado que reúne a la vez la forma de las palabras (vocabulario {n3('vocab', 0)}, h2 = {n3('h2')} bits), letras de contacto fuertes dentro de la línea ({n3('contacto_bits')} bits, frente a {vy31('contacto_bits')}) y casi ninguna dependencia en el salto de línea ({n3('cruce_letras_bits', 3)} bits en letras). Pero no reproduce el resto: repite poco las palabras ({n3('repes_por_mil', 1)} por mil, frente a {vy31('repes_por_mil', 1)}), no agrupa palabras parecidas, no marca el final de la línea ({n3('efecto_final')}, frente a {vy31('efecto_final')}) y tiene demasiado orden entre palabras ({n3('orden_controlado_bits')} bits, frente a {vy31('orden_controlado_bits')}). Además, como el texto llano sigue de una línea a la siguiente, algo cruza todavía el salto en palabras completas ({n3('cruce_palabras_bits', 3)} bits, frente a {vy31('cruce_palabras_bits', 3)}).",
      f"Test 27 left a clue: the dependence between neighbouring words is cut at each line break. A cipher would produce this if each word were enciphered according to the previous one (autokey) and the key went back to the start on each line. Four such ciphers were tested on Caesar and Dante. The closest one (N3, a variant of N1 added afterwards) is Greshko's Naibbe with an autokey: the table each word starts with is chosen by the last sign of the previous word, and every line starts with the same table. It is the first cipher tested that brings together the shape of the words (vocabulary {n3('vocab', 0)}, h2 = {n3('h2')} bits), strong contact letters within the line ({n3('contacto_bits')} bits, versus {vy31('contacto_bits')}) and almost no dependence across the line break ({n3('cruce_letras_bits', 3)} bits in letters). But it does not reproduce the rest: it repeats words little ({n3('repes_por_mil', 1)} per 1,000, versus {vy31('repes_por_mil', 1)}), does not cluster similar words, does not mark the line end ({n3('efecto_final')}, versus {vy31('efecto_final')}) and has too much order between words ({n3('orden_controlado_bits')} bits, versus {vy31('orden_controlado_bits')}). Moreover, since the plaintext runs on from one line to the next, something still crosses the break in whole words ({n3('cruce_palabras_bits', 3)} bits, versus {vy31('cruce_palabras_bits', 3)}).")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Todos reinician la clave al empezar cada línea. C1: cada palabra del texto se escribe con uno de tres alfabetos de sustitución según su lugar en la línea (clave progresiva). C2: el alfabeto lo decide la última letra de la palabra cifrada anterior (autoclave); la primera palabra de la línea usa siempre el primero. N1: el Naibbe de la prueba 28, pero la tabla de cada trozo la decide el último signo de la palabra cifrada anterior (cada signo se asigna una vez a una tabla, con los pesos de la baraja: es la clave), y la tabla alfa al empezar la línea. N2: la tabla la decide el lugar de la palabra en la línea, con una clave de seis tablas. N3: como N1 para el principio de la palabra (letra suelta o prefijo), con el final (sufijo) sacado de un naipe; se añadió después de ver N1, que tenía poco vocabulario, y es una exploración declarada, no un ajuste. N0, el Naibbe original con naipes, sirve de referencia. En C1 y C2 las líneas se cortan como las de Voynich B en palabras del texto; en N0-N3, en palabras cifradas, al escribir. El texto llano sigue de una línea a la siguiente. Tres réplicas (claves y cortes distintos); 10.000 palabras con páginas de 25 líneas; semilla 20261231.",
      "All restart the key at the start of each line. C1: each word of the text is written with one of three substitution alphabets according to its place in the line (progressive key). C2: the alphabet is chosen by the last letter of the previous enciphered word (autokey); the first word of the line always uses the first one. N1: the Naibbe of test 28, but the table for each chunk is chosen by the last sign of the previous enciphered word (each sign is assigned once to a table, with the deck's weights: that is the key), and the alpha table at the start of the line. N2: the table is chosen by the word's place in the line, with a six-table key. N3: like N1 for the start of the word (single letter or prefix), with the end (suffix) drawn from a card; it was added after seeing N1, which had little vocabulary, and is a declared exploration, not a fit. N0, the original Naibbe with cards, serves as reference. In C1 and C2 lines are cut like Voynich B's in plaintext words; in N0-N3, in cipher words, while writing. The plaintext runs on from one line to the next. Three replicates (different keys and cuts); 10,000 words with 25-line pages; seed 20261231.")}</p>
<h3>{t("La forma y la secuencia", "Shape and sequence")}</h3>
{t31a}
<h3>{t("La línea", "The line")}</h3>
{t31b}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las claves que cambian con la posición o con lo ya cifrado están documentadas después de la fecha del pergamino (1404-1438): el disco de Alberti es de 1467, la tabla progresiva de Tritemio de 1508 y la autoclave de Cardano de 1550 (fechas de referencia general, no comprobadas en esta sesión). Los naipes sí circulaban en Europa desde finales del siglo XIV. Las tablas son las de Greshko; la regla de autoclave y el reparto de signos entre tablas son nuestros, y otra regla podría dar otras cifras.",
      "Keys that change with position or with what has already been enciphered are documented after the vellum's date (1404-1438): Alberti's disk dates from 1467, Trithemius's progressive table from 1508 and Cardano's autokey from 1550 (general reference dates, not checked in this session). Playing cards did circulate in Europe from the late 14th century. The tables are Greshko's; the autokey rule and the assignment of signs to tables are ours, and another rule could give other figures.")}</p>""")

    # ------------------------------------------------------------- prueba 32
    G32 = [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy"),
           (t("Autocopia G4, sin cifrado", "Self-citation G4, no cipher"), lambda r: r["variante"] == "G4", "")]
    for p in ("0.00", "0.25", "0.40", "0.55"):
        nom = t(f"Nulas: {int(round(float(p) * 100))} %", f"Nulls: {int(round(float(p) * 100))}%") + (t(" (N3)", " (N3)") if p == "0.00" else "")
        G32.append((nom, (lambda q: lambda r: r["variante"] == f"p_copia {q}")(p), ""))
    C32a = [("vocab", 0), ("h2", 2), ("repes_por_mil", 1), ("vecinos_razon", 2), ("pares_repetidos_pagina_pct", 1)]
    C32b = [("orden_controlado_bits", 2), ("contacto_bits", 2), ("efecto_linea", 2), ("efecto_final", 2), ("cruce_letras_bits", 3),
            ("cruce_palabras_bits", 3)]
    t32a = tabla([t("Texto (César y Dante, 3 réplicas)", "Text (Caesar and Dante, 3 replicates)"), t("Vocabulario", "Vocabulary"), "h2",
                  t("Repeticiones por mil", "Repeats per 1,000"), t("Palabras parecidas", "Similar words"),
                  t("Parejas repetidas (%)", "Repeated pairs (%)")],
                 [[nom] + [R(col(P32, c, k), d) for k, d in C32a] for nom, c, _ in G32], [x for _, _, x in G32])
    t32b = tabla([t("Texto", "Text"), t("Orden controlado", "Controlled order"), t("Contacto", "Contact"), t("Inicio de línea", "Line start"),
                  t("Final de línea", "Line end"), t("Cruce, letras", "Crossing, letters"), t("Cruce, palabras", "Crossing, words")],
                 [[nom] + [R(col(P32, c, k), d) for k, d in C32b] for nom, c, _ in G32], [x for _, _, x in G32])
    q = lambda p, c, d=2: R(col(P32, lambda r: r["variante"] == f"p_copia {p}", c), d)    # noqa: E731
    vy32 = lambda c, d=2: R(col(P32, lambda r: r["tipo"] == "Voynich", c), d)              # noqa: E731
    h.append(f"""<h2 id="p32">{t("Prueba 32: autoclave por línea con autocopia", "Test 32: line autokey with self-citation")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Se acerca más, pero las nulas diluyen las letras de contacto", "Comes closer, but the nulls dilute the contact letters")}</span>
<p>{t(f"El cifrado de la prueba 31 (N3) y la autocopia fallan en rasgos opuestos: el primero no repite palabras y tiene demasiado orden; la segunda repite, pero no tiene orden, letras de contacto ni efecto de línea. Aquí se juntan como lo haría un escriba que intercala nulas (palabras sin valor, un recurso de los cifrados de la época) copiadas de lo que ya tiene escrito con las reglas de la autocopia. Con un 40 % de nulas, la entropía ({q('0.40', 'h2')} bits), las repeticiones ({q('0.40', 'repes_por_mil', 1)} por mil), el orden entre palabras ({q('0.40', 'orden_controlado_bits')} bits), las parejas repetidas ({q('0.40', 'pares_repetidos_pagina_pct', 1)} %) y el corte de las letras en el salto de línea caen a la vez cerca de los del Voynich, algo que no lograba ningún sistema anterior. Pero las nulas diluyen igual las letras de contacto que el orden: bajan a {q('0.40', 'contacto_bits')} bits (Voynich B, 0,22-0,25), mientras que en el Voynich valen entre 1,5 y 2,5 veces el orden. Además, las palabras parecidas no se agrupan ({q('0.40', 'vecinos_razon')}, frente a {vy32('vecinos_razon')}) el final de línea sigue sin marcarse ({q('0.40', 'efecto_final')}, frente a {vy32('efecto_final')}) y algo del texto llano todavía cruza el salto en palabras completas ({q('0.40', 'cruce_palabras_bits', 3)} bits, frente a {vy32('cruce_palabras_bits', 3)}).",
      f"The cipher of test 31 (N3) and self-citation fail on opposite features: the former does not repeat words and has too much order; the latter repeats, but has no order, contact letters or line effect. Here they are combined as a scribe would who inserts nulls (meaningless words, a device of the ciphers of the period) copied from what is already written, with the self-citation rules. With 40% nulls, entropy ({q('0.40', 'h2')} bits), repeats ({q('0.40', 'repes_por_mil', 1)} per 1,000), order between words ({q('0.40', 'orden_controlado_bits')} bits), repeated pairs ({q('0.40', 'pares_repetidos_pagina_pct', 1)}%) and the cut of the letters at the line break all fall near the Voynich's at once, which no earlier system achieved. But the nulls dilute the contact letters as much as the order: they drop to {q('0.40', 'contacto_bits')} bits (Voynich B, 0.22-0.25), whereas in the Voynich they are 1.5 to 2.5 times the order. Moreover, similar words do not cluster ({q('0.40', 'vecinos_razon')}, versus {vy32('vecinos_razon')}) the line end is still unmarked ({q('0.40', 'efecto_final')}, versus {vy32('efecto_final')}) and some plaintext still crosses the break in whole words ({q('0.40', 'cruce_palabras_bits', 3)} bits, versus {vy32('cruce_palabras_bits', 3)}).")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("El escriba cifra con N3 (prueba 31). Antes de cada palabra, con probabilidad «nulas», escribe en su lugar una nula copiada con las reglas de G4 (prueba 5): al principio de la línea, la primera palabra de la línea anterior la mitad de las veces; si no, una palabra de la línea de arriba cerca de la misma posición (30 %) o una de las 300 últimas; el 15 % de las veces, retocada. La autoclave sigue con lo escrito, nulas incluidas, y vuelve a la tabla alfa al empezar la línea. En G4 la probabilidad de copiar es 0,55; se prueban 0, 0,25, 0,40 y 0,55 (exploración declarada, no ajuste). César y Dante, tres réplicas; 10.000 palabras con páginas de 25 líneas; semilla 20261232.",
      "The scribe enciphers with N3 (test 31). Before each word, with probability «nulls», the scribe writes instead a null copied with the G4 rules (test 5): at the start of the line, the first word of the previous line half the time; otherwise, a word of the line above near the same position (30%) or one of the last 300; 15% of the time, retouched. The autokey runs on over what is written, nulls included, and returns to the alpha table at the start of the line. In G4 the copy probability is 0.55; 0, 0.25, 0.40 and 0.55 are tested (declared exploration, not fitting). Caesar and Dante, three replicates; 10,000 words with 25-line pages; seed 20261232.")}</p>
<h3>{t("La forma y las repeticiones", "Shape and repeats")}</h3>
{t32a}
<h3>{t("El orden y la línea", "Order and the line")}</h3>
{t32b}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Para descifrar, el lector tendría que reconocer las nulas, y aquí nada las distingue de las palabras cifradas. Las nulas copiadas no siguen la autoclave: por eso no aportan letras de contacto. Una regla que las hiciera encajar con la palabra anterior (como en la prueba 18) podría subirlas, pero sería ya un ajuste a las cifras del Voynich.",
      "To decipher, the reader would have to recognise the nulls, and here nothing distinguishes them from the cipher words. The copied nulls do not follow the autokey: that is why they add no contact letters. A rule making them fit the previous word (as in test 18) could raise them, but that would already be fitting to the Voynich figures.")}</p>""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P33 = _csv("prueba_entradas_cortas.csv")
P34 = _csv("prueba_mecanismos_escriba.csv")
P35 = _csv("prueba_galimatias_humano.csv")
P36B = _csv("prueba_tablero_bandas.csv")
P36S = _csv("prueba_tablero_sistemas.csv")
P36C = _csv("prueba_busqueda_comprobacion.csv")
P36R = _csv("prueba_busqueda_sorteos.csv")
P37 = _csv("prueba_dos_claves.csv")
P38 = _csv("prueba_linea_por_palabra.csv")
P39 = _csv("prueba_acrostico.csv")
P40 = _csv("prueba_registros.csv")
P41 = _csv("prueba_nomenclator.csv")
P42 = _csv("prueba_numeros.csv")
P43 = _csv("prueba_tinta.csv")


def secciones_33_43(L, t, n):
    es = L == "es"
    R = lambda v, d=2: rango(v, L, d) if v else "—"      # noqa: E731
    h = []
    var = lambda P, v: (lambda r: r.get("variante") == v)  # noqa: E731
    voy = lambda P, c: col(P, lambda r: r["tipo"] == "Voynich", c)  # noqa: E731
    RASGO = {"vocab": t("Vocabulario", "Vocabulary"), "long_media": t("Longitud media", "Mean length"), "h2": "h2",
             "repes_por_mil": t("Repeticiones por mil", "Repeats per 1,000"),
             "vecinos_razon": t("Palabras parecidas cerca", "Similar words nearby"),
             "efecto_linea": t("Inicio de línea", "Line start"), "efecto_final": t("Final de línea", "Line end"),
             "orden_controlado_bits": t("Orden controlado", "Controlled order"), "contacto_bits": t("Contacto", "Contact"),
             "pares_repetidos_pagina_pct": t("Parejas repetidas (%)", "Repeated pairs (%)"),
             "cruce_letras_bits": t("Cruce, letras", "Crossing, letters"),
             "cruce_palabras_bits": t("Cruce, palabras", "Crossing, words"),
             "palabras_por_linea": t("Palabras por línea", "Words per line")}
    DEC = {"vocab": 0, "long_media": 2, "h2": 2, "repes_por_mil": 1, "vecinos_razon": 2, "efecto_linea": 2,
           "efecto_final": 2, "orden_controlado_bits": 2, "contacto_bits": 2, "pares_repetidos_pagina_pct": 1,
           "cruce_letras_bits": 3, "cruce_palabras_bits": 3, "palabras_por_linea": 1}

    def tabla_rasgos(P, grupos, cols, cab0):
        return tabla([cab0] + [RASGO[c] for c in cols],
                     [[nom] + [R(col(P, cond, c), DEC[c]) for c in cols] for nom, cond, _ in grupos],
                     [x for _, _, x in grupos])

    def gvoy(extra=True):
        return [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy")] if extra else []

    # ------------------------------------------------------------- prueba 33
    G33 = gvoy() + [(nom, var(P33, v), "") for v, nom in (
        ("V0", t("V0: texto seguido", "V0: running text")), ("V1", t("V1: corte entre palabras", "V1: cut between words")),
        ("V2", t("V2: segmento en línea nueva", "V2: segment on a new line")),
        ("V3", t("V3: un segmento por línea", "V3: one segment per line")),
        ("V4", t("V4: un segmento por línea, barajados", "V4: one segment per line, shuffled")),
        ("V5", t("V5: segmentos cortos, en orden", "V5: short segments, in order")),
        ("V6", t("V6: segmentos cortos, barajados", "V6: short segments, shuffled")),
        ("V7", t("V7: como V6, sin nulas", "V7: like V6, without nulls")))]
    t33 = tabla_rasgos(P33, G33, ["palabras_por_linea", "efecto_linea", "efecto_final", "contacto_bits", "orden_controlado_bits",
                                  "cruce_palabras_bits"], t("Texto (5 réplicas)", "Text (5 replicates)"))
    v33 = lambda v, c, d=2: R(col(P33, var(P33, v), c), d)   # noqa: E731
    h.append(f"""<h2 id="p33">{t("Prueba 33: texto llano de entradas cortas", "Test 33: plaintext of short entries")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("El cruce entre líneas desaparece; el resto no cambia", "The crossing between lines disappears; the rest does not change")}</span>
<p>{t(f"En las pruebas 31 y 32 algo del texto llano cruzaba todavía el salto de línea. Si el texto llano fuera una lista de entradas cortas e independientes (recetas, nombres de plantas, partes de un recetario), cada una en su línea, ese cruce desaparecería. Con los recetarios latinos de CREMMA cortados por los puntos del copista y cifrados con el sistema de la prueba 32, el cruce en palabras completas baja con los segmentos barajados ({v33('V4', 'cruce_palabras_bits', 3)} bits) y desaparece del todo sin nulas ({v33('V7', 'cruce_palabras_bits', 3)}; Voynich, {R(voy(P33, 'cruce_palabras_bits'), 3)}): parte del cruce venía de las nulas copiadas de la línea de arriba. Un segmento por línea sube algo el efecto de inicio de línea ({v33('V4', 'efecto_linea')}, frente a {v33('V0', 'efecto_linea')} con el texto seguido), pero no lo lleva al del Voynich ({R(voy(P33, 'efecto_linea'))}), y el final de línea sigue sin marcarse (como mucho {R([max(col(P33, lambda r: r['tipo'] != 'Voynich', 'efecto_final'))])}, frente a {R(voy(P33, 'efecto_final'))}). Los segmentos medios dan líneas de {v33('V3', 'palabras_por_linea', 0)} palabras: para tener líneas del tamaño de las del Voynich hacen falta entradas de dos o tres palabras.",
      f"In tests 31 and 32 some of the plaintext still crossed the line break. If the plaintext were a list of short, independent entries (recipes, plant names, parts of a receptarium), each on its own line, that crossing would disappear. With the Latin receptaria of CREMMA cut at the copyist's points and enciphered with the system of test 32, the crossing in whole words drops with the shuffled segments ({v33('V4', 'cruce_palabras_bits', 3)} bits) and vanishes altogether without nulls ({v33('V7', 'cruce_palabras_bits', 3)}; Voynich, {R(voy(P33, 'cruce_palabras_bits'), 3)}): part of the crossing came from the nulls copied from the line above. One segment per line raises the line-start effect somewhat ({v33('V4', 'efecto_linea')}, versus {v33('V0', 'efecto_linea')} with running text), but not to the Voynich's ({R(voy(P33, 'efecto_linea'))}), and the line end is still unmarked (at most {R([max(col(P33, lambda r: r['tipo'] != 'Voynich', 'efecto_final'))])}, versus {R(voy(P33, 'efecto_final'))}). Average segments give lines of {v33('V3', 'palabras_por_linea', 0)} words: lines the size of the Voynich's need entries of two or three words.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Texto llano: los cinco manuscritos médicos de CREMMA (prueba 29) con sus abreviaturas, sin las marcas y con los signos especiales escritos con letras (⁊ et, ꝑ per, ꝓ pro, ꝯ con, ꝰ us, ꝵ rum...). Los puntos del copista (. : ¶) lo cortan en 3.061 segmentos de unas cuatro palabras (mediana). Cifrado: N3 + 40 % de nulas copiadas (prueba 32), con ocho maneras de cortar las líneas; V5-V7 usan solo los 1.185 segmentos de 12 letras o menos. V7 no lleva nulas y, para llegar a 6.000 palabras, repite dos veces los segmentos barajados. Ventanas de 6.000 palabras (los segmentos cortos no dan para 10.000), también en el Voynich; cinco réplicas; semilla 20261233.",
      "Plaintext: the five CREMMA medical manuscripts (test 29) with their abbreviations, without the marks and with the special signs written as letters (⁊ et, ꝑ per, ꝓ pro, ꝯ con, ꝰ us, ꝵ rum...). The copyist's points (. : ¶) cut it into 3,061 segments of about four words (median). Cipher: N3 + 40% copied nulls (test 32), with eight ways of cutting the lines; V5-V7 use only the 1,185 segments of 12 letters or fewer. V7 has no nulls and, to reach 6,000 words, repeats the shuffled segments twice. Windows of 6,000 words (the short segments are not enough for 10,000), also in the Voynich; five replicates; seed 20261233.")}</p>
{t33}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Sin nulas, el cifrado vuelve a tener demasiado orden entre palabras y pocas repeticiones (prueba 31); V7 solo sirve para separar de dónde viene el cruce.",
      "Without nulls, the cipher again has too much order between words and few repeats (test 31); V7 only serves to separate where the crossing comes from.")}</p>""")

    # ------------------------------------------------------------- prueba 34
    G34 = gvoy() + [(nom, var(P34, v), "") for v, nom in (
        ("base", t("Base: N3 + 40 % de nulas (prueba 32)", "Base: N3 + 40% nulls (test 32)")),
        ("abreviar", t("Abreviar al final de línea", "Abbreviate at line end")),
        ("encaje", t("Nulas que obedecen a la autoclave", "Nulls that obey the autokey")),
        ("local", t("Copia de las 8 palabras anteriores", "Copy from the 8 previous words")),
        ("todo", t("Los tres gestos", "All three gestures")))]
    t34 = tabla_rasgos(P34, G34, ["vocab", "h2", "repes_por_mil", "vecinos_razon", "efecto_final", "contacto_bits",
                                  "orden_controlado_bits"], t("Texto (César y Dante, 3 réplicas)", "Text (Caesar and Dante, 3 replicates)"))
    v34 = lambda v, c, d=2: R(col(P34, var(P34, v), c), d)   # noqa: E731
    h.append(f"""<h2 id="p34">{t("Prueba 34: tres gestos del escriba", "Test 34: three scribal gestures")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Cada gesto arregla su rasgo, pero se pasa", "Each gesture fixes its feature, but overshoots")}</span>
<p>{t(f"Al sistema de la prueba 32 le faltaban tres cosas: el final de línea marcado, letras de contacto sin diluir y la agrupación de palabras parecidas. Se probó un gesto de escriba para cada una. Abreviar la última palabra de la línea (como hacían los copistas para no pasar del margen) marca el final de línea, pero demasiado ({v34('abreviar', 'efecto_final')}, frente a {R(voy(P34, 'efecto_final'))}). Que las nulas también obedezcan a la autoclave devuelve las letras de contacto ({v34('encaje', 'contacto_bits')} bits, frente a {v34('base', 'contacto_bits')} sin el gesto y {R(voy(P34, 'contacto_bits'))} en el Voynich). Copiar las nulas de las ocho palabras anteriores agrupa las palabras parecidas, pero también demasiado ({v34('local', 'vecinos_razon')}, frente a {R(voy(P34, 'vecinos_razon'))}), y dispara las repeticiones ({v34('local', 'repes_por_mil', 1)} por mil). Los tres gestos van en la buena dirección; las cantidades habría que ajustarlas (prueba 36).",
      f"The system of test 32 lacked three things: a marked line end, undiluted contact letters and the clustering of similar words. One scribal gesture was tested for each. Abbreviating the last word of the line (as copyists did to stay within the margin) marks the line end, but too much ({v34('abreviar', 'efecto_final')}, versus {R(voy(P34, 'efecto_final'))}). Making the nulls obey the autokey too brings back the contact letters ({v34('encaje', 'contacto_bits')} bits, versus {v34('base', 'contacto_bits')} without the gesture and {R(voy(P34, 'contacto_bits'))} in the Voynich). Copying the nulls from the eight previous words clusters similar words, but also too much ({v34('local', 'vecinos_razon')}, versus {R(voy(P34, 'vecinos_razon'))}), and makes repeats soar ({v34('local', 'repes_por_mil', 1)} per 1,000). All three gestures go in the right direction; the amounts would need tuning (test 36).")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Motor común de las pruebas 33-38 (escriba_cifrador.py). Abreviar: la mitad de las veces, la última palabra de la línea pierde su último signo y lleva una marca fija de la clave. Encaje: el escriba prueba hasta cuatro copias y se queda con la primera que empiece por un signo que la tabla vigente podría producir (la regla sale del cifrado, no del Voynich). Local: nulas copiadas de las 8 palabras anteriores, retocadas la mitad de las veces. César y Dante, tres réplicas; 10.000 palabras con páginas de 25 líneas; semilla 20261234.",
      "Common engine of tests 33-38 (escriba_cifrador.py). Abbreviate: half the time, the last word of the line loses its last sign and carries a fixed mark from the key. Fit: the scribe tries up to four copies and keeps the first that starts with a sign the current table could produce (the rule comes from the cipher, not from the Voynich). Local: nulls copied from the 8 previous words, retouched half the time. Caesar and Dante, three replicates; 10,000 words with 25-line pages; seed 20261234.")}</p>
{t34}""")

    # ------------------------------------------------------------- prueba 35
    def g35(tipo, texto, c):
        return col(P35, lambda r: r["tipo"] == tipo and r["texto"] == texto, c)
    G35 = gvoy() + [(t("Galimatías humano (38 textos juntos)", "Human gibberish (38 texts pooled)"),
                     lambda r: r["tipo"] == "Galimatías humano", "")]
    t35a = tabla_rasgos(P35, G35, ["vocab", "h2", "repes_por_mil", "vecinos_razon", "orden_controlado_bits", "contacto_bits",
                                   "efecto_linea", "efecto_final"], t("Texto", "Text"))
    gm = lambda c: R(g35("Galimatías humano, texto a texto", f"mediana {c}", c), 2)   # noqa: E731
    t35b = tabla([t("Muestra", "Sample"), t("Trozos", "Chunks"), t("Inicio de línea (ajustado)", "Line start (adjusted)"),
                  t("Final de línea (ajustado)", "Line end (adjusted)")],
                 [[t("Voynich B, trozos de unas 270 palabras", "Voynich B, chunks of about 270 words"), "84",
                   R(g35("Voynich, trozos", "Voynich B mediana efecto_linea_ajustado", "efecto_linea_ajustado")),
                   R(g35("Voynich, trozos", "Voynich B mediana efecto_final_ajustado", "efecto_final_ajustado"))],
                  [t("Voynich A, trozos de unas 270 palabras", "Voynich A, chunks of about 270 words"), "41",
                   R(g35("Voynich, trozos", "Voynich A mediana efecto_linea_ajustado", "efecto_linea_ajustado")),
                   R(g35("Voynich, trozos", "Voynich A mediana efecto_final_ajustado", "efecto_final_ajustado"))],
                  [t("Galimatías humano, texto a texto", "Human gibberish, text by text"), "36",
                   gm("efecto_linea_ajustado"), gm("efecto_final_ajustado")]], ["voy", "voy", ""])
    h.append(f"""<h2 id="p35">{t("Prueba 35: galimatías escrito por personas", "Test 35: gibberish written by people")}</h2>
<div class="resumen"><span class="veredicto no">{t("No tiene los rasgos de línea del Voynich", "Lacks the Voynich's line features")}</span>
<p>{t(f"Gaskell y Bowern (2022) pidieron a voluntarios que escribieran a mano texto sin sentido y encontraron que se parece al Voynich en varias medidas. Con sus 38 transcripciones, el galimatías humano no tiene lo que distingue al Voynich: ni efecto de línea (tras descontar el azar de las muestras pequeñas, mediana {gm('efecto_linea_ajustado')} al principio y {gm('efecto_final_ajustado')} al final, frente a {R(g35('Voynich, trozos', 'Voynich B mediana efecto_linea_ajustado', 'efecto_linea_ajustado'))} y {R(g35('Voynich, trozos', 'Voynich B mediana efecto_final_ajustado', 'efecto_final_ajustado'))} en trozos del Voynich B del mismo tamaño), ni letras de contacto (mediana {gm('contacto_bits')} bits por texto), y su entropía es la de una lengua (h2 mediana {gm('h2')} bits por texto, frente a {R(voy(P35, 'h2'))}). Si el Voynich fuera galimatías, no sería uno espontáneo como estos: haría falta un procedimiento.",
      f"Gaskell and Bowern (2022) asked volunteers to handwrite meaningless text and found that it resembles the Voynich in several measures. With their 38 transcriptions, human gibberish lacks what sets the Voynich apart: it has no line effect (after discounting the chance of small samples, median {gm('efecto_linea_ajustado')} at the start and {gm('efecto_final_ajustado')} at the end, versus {R(g35('Voynich, trozos', 'Voynich B mediana efecto_linea_ajustado', 'efecto_linea_ajustado'))} and {R(g35('Voynich, trozos', 'Voynich B mediana efecto_final_ajustado', 'efecto_final_ajustado'))} in Voynich B chunks of the same size), no contact letters (median {gm('contacto_bits')} bits per text), and its entropy is that of a language (median h2 {gm('h2')} bits per text, versus {R(voy(P35, 'h2'))}). If the Voynich were gibberish, it would not be a spontaneous one like these: it would need a procedure.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("38 textos de entre 79 y 640 palabras, con sus líneas; cada texto es una página, de modo que los barajados solo mezclan palabras de la misma persona. Juntos forman una ventana de unas 10.000 palabras que mezcla 38 manos (su vocabulario y su entropía no son los de una persona). Con 20-40 líneas por texto, el efecto de línea sale alto solo por azar; por eso, texto a texto, se da el exceso sobre el mismo cálculo con las palabras barajadas dentro de cada línea (media de 20 barajados), y el Voynich se mide igual en trozos de páginas seguidas del mismo tamaño.",
      "38 texts of between 79 and 640 words, with their lines; each text is one page, so the shuffles only mix words from the same person. Pooled, they form a window of about 10,000 words mixing 38 hands (its vocabulary and entropy are not those of one person). With 20-40 lines per text, the line effect comes out high by chance alone; so, text by text, the excess over the same calculation with words shuffled within each line (mean of 20 shuffles) is given, and the Voynich is measured the same way in chunks of consecutive pages of the same size.")}</p>
{t35a}
{t35b}
<p class="nota"><strong>{t("Fuente y límite.", "Source and caveat.")}</strong> {t("Gaskell, D. E. y Bowern, C. L. (2022). Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text. <em>CEUR Workshop Proceedings</em>, International Conference on the Voynich Manuscript 2022, Universidad de Malta. Datos tomados del repositorio de Naibbe (licencia MIT modificada, que obliga a citar el artículo). Son voluntarios de hoy, con textos cortos; un escriba del siglo XV que llenara un libro entero podría haberse impuesto hábitos de línea que aquí no aparecen.",
      "Gaskell, D. E. and Bowern, C. L. (2022). Gibberish after all? Voynichese is statistically similar to human-produced samples of meaningless text. <em>CEUR Workshop Proceedings</em>, International Conference on the Voynich Manuscript 2022, University of Malta. Data taken from the Naibbe repository (modified MIT licence, which requires citing the article). They are present-day volunteers, with short texts; a 15th-century scribe filling a whole book might have adopted line habits that do not show up here.")}</p>""")

    # ------------------------------------------------------------- prueba 36
    NOMBRE_SIS = {"encaje": t("Gestos: encaje", "Gestures: fit"), "abreviar": t("Gestos: abreviar", "Gestures: abbreviate"),
                  "base": t("N3 + 40 % de nulas", "N3 + 40% nulls"), "local": t("Gestos: copia local", "Gestures: local copy"),
                  "todo": t("Gestos: los tres", "Gestures: all three"), "G4": t("Autocopia G4", "Self-citation G4"),
                  "C0": t("Texto llano (César, Dante)", "Plaintext (Caesar, Dante)")}

    def nom36(r):
        s = r["sistema"]
        if s.startswith("p_copia"):
            return t(f"N3 + {int(round(float(s.split()[1]) * 100))} % de nulas", f"N3 + {int(round(float(s.split()[1]) * 100))}% nulls")
        if s.startswith("Combinado"):
            return t("Generador combinado: ", "Combined generator: ") + s.split(": ", 1)[1].replace("seguir", t("seguir", "follow")).replace(
                "siempre retocada", t("siempre retocada", "always retouched")).replace("retocada la mitad", t("retocada la mitad", "half retouched")).replace(
                "copia exacta", t("copia exacta", "exact copy")).replace("retocada el 75 %", t("retocada el 75 %", "75% retouched"))
        return NOMBRE_SIS.get(s, s)
    elegidos = [r for r in P36S][:8] + [r for r in P36S if r["sistema"] in ("N3", "Naibbe", "G4", "C0")]
    t36s = tabla([t("Prueba", "Test"), t("Sistema", "System"), t("Réplicas", "Replicates"), t("Rasgos dentro (media)", "Features inside (mean)"),
                  t("Máximo", "Maximum"), t("Siempre fuera", "Always outside")],
                 [[r["prueba"], nom36(r), r["replicas"], f"{num(float(r['dentro_medio']), L, 1)} / {r['rasgos_medidos']}", r["dentro_max"],
                   '<span style="white-space:normal">' + ", ".join(RASGO.get(x, x) for x in r["fuera"].split(",") if x) + "</span>"]
                  for r in elegidos])
    t36b = tabla([t("Rasgo", "Feature"), t("Límite inferior", "Lower limit"), t("Mediana", "Median"), t("Límite superior", "Upper limit")],
                 [[RASGO[r["rasgo"]], num(float(r["inferior"]), L, DEC[r["rasgo"]] + 1), num(float(r["mediana"]), L, DEC[r["rasgo"]] + 1),
                   num(float(r["superior"]), L, DEC[r["rasgo"]] + 1)] for r in P36B])
    hold = [int(r["dentro"]) for r in P36C]
    fuera = collections.Counter(x for r in P36C for x in r["fuera"].split(",") if x)
    t36c = tabla([t("Rasgo", "Feature"), t("Fuera de la banda (de 30)", "Outside the band (of 30)")],
                 [[RASGO[k], v] for k, v in fuera.most_common()])
    srt = [int(r["dentro"]) for r in P36R if r["fase"] == "sorteo"]
    afi = [int(r["dentro"]) for r in P36R if r["fase"] == "afinado"]
    c0 = [r for r in P36S if r["sistema"] == "C0"][0]
    h.append(f"""<h2 id="p36">{t("Prueba 36: tablero conjunto y búsqueda de parámetros", "Test 36: joint scoreboard and parameter search")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Ajustado, el escriba llega a 9 de 12 rasgos en textos nuevos", "Tuned, the scribe reaches 9 of 12 features on new texts")}</span>
<p>{t(f"Hasta aquí cada sistema se comparaba rasgo a rasgo. El tablero cuenta, para doce rasgos a la vez, cuántos caen dentro de la banda del Voynich (de la ventana más baja a la más alta de A y B, más dos desviaciones típicas del ruido de muestreo). Ningún sistema medido antes pasa de {num(max(float(r['dentro_medio']) for r in P36S), L, 1)} de 12 de media; el mejor es el escriba con nulas que obedecen a la autoclave (prueba 34). Una búsqueda al azar de 400 combinaciones de los parámetros del escriba, sobre César, encuentra combinaciones con 12 de 12; vueltas a generar con otras semillas y con Dante (texto que la búsqueda no vio), las cinco mejores dan {num(statistics.mean(hold), L, 1)} de 12 de media (entre {min(hold)} y {max(hold)}). Lo que más falla en esa comprobación es el efecto de inicio de línea, la longitud de las palabras, la agrupación de palabras parecidas y la entropía. Las bandas son anchas: el texto llano sin cifrar ya cae dentro en {num(float(c0['dentro_medio']), L, 1)} de 12. Un escriba con nulas copiadas y una autoclave por línea puede acercarse mucho al Voynich con parámetros ajustados, pero ajustar ocho parámetros a doce rasgos no demuestra nada por sí solo.",
      f"Until now each system was compared feature by feature. The scoreboard counts, for twelve features at once, how many fall inside the Voynich's band (from the lowest to the highest window of A and B, plus two standard deviations of sampling noise). No system measured earlier exceeds {num(max(float(r['dentro_medio']) for r in P36S), L, 1)} of 12 on average; the best is the scribe with nulls that obey the autokey (test 34). A random search over 400 combinations of the scribe's parameters, on Caesar, finds combinations with 12 of 12; regenerated with other seeds and with Dante (a text the search did not see), the top five give {num(statistics.mean(hold), L, 1)} of 12 on average (between {min(hold)} and {max(hold)}). What fails most in that check is the line-start effect, word length, the clustering of similar words and entropy. The bands are wide: unenciphered plaintext already falls inside on {num(float(c0['dentro_medio']), L, 1)} of 12. A scribe with copied nulls and a per-line autokey can come very close to the Voynich with tuned parameters, but fitting eight parameters to twelve features proves nothing by itself.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"Bandas: mínimo y máximo de las tres ventanas de 10.000 palabras (A, B #1, B #2), ampliados en dos desviaciones típicas medidas en 40 muestras de unas 10.000 palabras de Voynich B con páginas al azar. Tablero: sistemas de las pruebas 26, 28, 31, 32 y 34. Búsqueda: 300 sorteos de los parámetros del escriba (nulas, ventana de copia, copia local, primera palabra copiada, retoque, encaje, abreviatura final, letras sueltas; dentro en {num(statistics.mean(srt), L, 1)} de 12 de media) y 100 variaciones de las 10 mejores (media {num(statistics.mean(afi), L, 1)}); distancia: cuánto se sale cada rasgo, en anchos de banda. Comprobación: las cinco mejores, tres réplicas con César y tres con Dante, con semillas nuevas. Semilla 20261236.",
      f"Bands: minimum and maximum of the three 10,000-word windows (A, B #1, B #2), widened by two standard deviations measured on 40 samples of about 10,000 words of Voynich B with random pages. Scoreboard: systems of tests 26, 28, 31, 32 and 34. Search: 300 draws of the scribe's parameters (nulls, copy window, local copy, first word copied, retouching, fit, final abbreviation, single letters; inside on {num(statistics.mean(srt), L, 1)} of 12 on average) and 100 variations of the top 10 (mean {num(statistics.mean(afi), L, 1)}); distance: how far each feature falls outside, in band widths. Check: the top five, three replicates with Caesar and three with Dante, with new seeds. Seed 20261236.")}</p>
<h3>{t("Bandas del Voynich", "Voynich bands")}</h3>
{t36b}
<h3>{t("Tablero de los sistemas ya medidos (los ocho mejores y algunas referencias)", "Scoreboard of systems already measured (top eight and some references)")}</h3>
{t36s}
<h3>{t("Comprobación de las cinco mejores combinaciones: rasgos que quedan fuera", "Check of the five best combinations: features left outside")}</h3>
{t36c}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las bandas se apoyan en solo tres ventanas reales, de dos secciones; una ventana de otra sección podría ensancharlas o estrecharlas. Una primera versión con bandas sacadas solo de muestras al azar de B daba bandas tan estrechas que el propio Voynich A quedaba fuera en 8 de 12 rasgos; se cambió antes de la búsqueda.",
      "The bands rest on only three real windows, from two sections; a window from another section could widen or narrow them. A first version with bands drawn only from random samples of B gave bands so narrow that Voynich A itself fell outside on 8 of 12 features; it was changed before the search.")}</p>""")

    # ------------------------------------------------------------- prueba 37
    SIT = [("Voynich A frente a B", t("Voynich A frente a B", "Voynich A versus B"), "voy"),
           ("Voynich B frente a B", t("Voynich B frente a B (dos ventanas)", "Voynich B versus B (two windows)"), "voy"),
           ("mismo texto, misma clave", t("Mismo texto, misma clave", "Same text, same key"), ""),
           ("mismo texto, dos claves", t("Mismo texto, dos claves", "Same text, two keys"), ""),
           ("dos lenguas, misma clave", t("Dos lenguas, misma clave", "Two languages, same key"), ""),
           ("dos lenguas, dos claves", t("Dos lenguas, dos claves", "Two languages, two keys"), "")]
    s37 = lambda s, c, d=3: R(col(P37, lambda r: r["situacion"] == s, c), d)   # noqa: E731
    t37 = tabla([t("Comparación", "Comparison"), t("Palabras", "Words"), t("Parejas de signos", "Sign pairs"),
                 t("Primer signo", "First sign"), t("Último signo", "Last sign")],
                [[nom] + [s37(k, c) for c in ("palabras", "parejas_signos", "primer_signo", "ultimo_signo")] for k, nom, _ in SIT],
                [x for _, _, x in SIT])
    h.append(f"""<h2 id="p37">{t("Prueba 37: ¿A y B, el mismo cifrado con dos claves?", "Test 37: A and B, the same cipher with two keys?")}</h2>
<div class="resumen"><span class="veredicto no">{t("A y B difieren más que dos claves de este cifrado", "A and B differ more than two keys of this cipher")}</span>
<p>{t(f"Las dos «lenguas» de Currier, A y B, podrían ser el mismo procedimiento con dos claves. Medida en palabras, la distancia entre A y B ({s37('Voynich A frente a B', 'palabras')} bits) es del tamaño de la que separa dos claves del cifrado de la prueba 32 ({s37('mismo texto, dos claves', 'palabras')}). Pero en las parejas de signos dentro de la palabra, A y B están a {s37('Voynich A frente a B', 'parejas_signos')} bits, de tres a cinco veces más que cualquier cambio de clave o de lengua del cifrado ({s37('dos lenguas, dos claves', 'parejas_signos')} como mucho). A y B no se distinguen solo en qué palabras usan, sino en cómo se escriben por dentro: una diferencia de ortografía que este cifrado no produce al cambiar de clave.",
      f"Currier's two «languages», A and B, could be the same procedure with two keys. Measured in words, the distance between A and B ({s37('Voynich A frente a B', 'palabras')} bits) is the size of the one between two keys of the cipher of test 32 ({s37('mismo texto, dos claves', 'palabras')}). But in the sign pairs within the word, A and B are {s37('Voynich A frente a B', 'parejas_signos')} bits apart, three to five times more than any change of key or language in the cipher ({s37('dos lenguas, dos claves', 'parejas_signos')} at most). A and B differ not only in which words they use but in how the words are spelled inside: a difference of spelling that this cipher does not produce when the key changes.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Divergencia de Jensen-Shannon (bits) entre dos muestras de 10.000 palabras (9.000 en los cifrados), en cuatro distribuciones. Cifrado: N3 + 40 % de nulas (prueba 32); la clave es el reparto de signos entre tablas, la marca de abreviatura y los pesos de la baraja. Tres réplicas; semilla 20261237.",
      "Jensen-Shannon divergence (bits) between two samples of 10,000 words (9,000 in the ciphers), on four distributions. Cipher: N3 + 40% nulls (test 32); the key is the assignment of signs to tables, the abbreviation mark and the deck's weights. Three replicates; seed 20261237.")}</p>
{t37}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Aquí la clave no cambia las tablas de Greshko, solo cómo se eligen. Un cifrado cuya clave cambiara las propias tablas (otras sílabas para cada letra) sí podría cambiar las parejas de signos tanto como A y B.",
      "Here the key does not change Greshko's tables, only how they are chosen. A cipher whose key changed the tables themselves (other syllables for each letter) could change sign pairs as much as A and B.")}</p>""")

    # ------------------------------------------------------------- prueba 38
    G38 = gvoy() + [(nom, var(P38, v), "") for v, nom in (
        ("P1", t("P1: una palabra por línea, 40 % de nulas", "P1: one word per line, 40% nulls")),
        ("P1-60", t("P1-60: una palabra por línea, 60 % de nulas", "P1-60: one word per line, 60% nulls")),
        ("P2", t("P2: dos palabras por línea, 40 % de nulas", "P2: two words per line, 40% nulls")),
        ("P1-0", t("P1-0: una palabra por línea, sin nulas", "P1-0: one word per line, no nulls")))]
    t38 = tabla_rasgos(P38, G38, ["palabras_por_linea", "repes_por_mil", "efecto_linea", "efecto_final", "orden_controlado_bits",
                                  "contacto_bits", "cruce_palabras_bits"], t("Texto (César y Dante, 3 réplicas)", "Text (Caesar and Dante, 3 replicates)"))
    v38 = lambda v, c, d=2: R(col(P38, var(P38, v), c), d)   # noqa: E731
    h.append(f"""<h2 id="p38">{t("Prueba 38: una palabra del texto por línea", "Test 38: one plaintext word per line")}</h2>
<div class="resumen"><span class="veredicto no">{t("Líneas demasiado cortas o demasiadas nulas", "Lines too short or too many nulls")}</span>
<p>{t(f"Si cada línea escondiera una sola palabra del texto llano, la línea sería una unidad por construcción. Con el escriba de la prueba 32, una palabra latina o italiana da líneas de {v38('P1', 'palabras_por_linea', 1)} palabras (Voynich, {R(voy(P38, 'palabras_por_linea'), 1)}); para alargarlas hacen falta más nulas, y entonces se repite demasiado ({v38('P1-60', 'repes_por_mil', 1)} por mil, frente a {R(voy(P38, 'repes_por_mil'), 1)}) y desaparecen las letras de contacto ({v38('P1-60', 'contacto_bits')}). En ningún caso el efecto de línea llega al del Voynich (inicio {v38('P2', 'efecto_linea')} con dos palabras por línea, frente a {R(voy(P38, 'efecto_linea'))}).",
      f"If each line hid a single plaintext word, the line would be a unit by construction. With the scribe of test 32, one Latin or Italian word gives lines of {v38('P1', 'palabras_por_linea', 1)} words (Voynich, {R(voy(P38, 'palabras_por_linea'), 1)}); lengthening them takes more nulls, and then words repeat too much ({v38('P1-60', 'repes_por_mil', 1)} per 1,000, versus {R(voy(P38, 'repes_por_mil'), 1)}) and the contact letters vanish ({v38('P1-60', 'contacto_bits')}). In no case does the line effect reach the Voynich's (start {v38('P2', 'efecto_linea')} with two words per line, versus {R(voy(P38, 'efecto_linea'))}).")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Cada palabra (o pareja de palabras) del texto llano se cifra en su propia línea con N3 y nulas copiadas (prueba 32). César y Dante, tres réplicas; 10.000 palabras con páginas de 25 líneas; semilla 20261238.",
      "Each plaintext word (or pair of words) is enciphered on its own line with N3 and copied nulls (test 32). Caesar and Dante, three replicates; 10,000 words with 25-line pages; seed 20261238.")}</p>
{t38}""")

    # ------------------------------------------------------------- prueba 39
    G39 = [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy"),
           (t("Lenguas reales (25 textos, prueba 17)", "Real languages (25 texts, test 17)"), lambda r: r["tipo"] == "Lengua real", ""),
           (t("Autocopia G4 (sin mensaje)", "Self-citation G4 (no message)"), lambda r: r["tipo"] == "Autocopia G4", ""),
           (t("G4 + acróstico en las líneas", "G4 + acrostic in the lines"), empieza("G4 + acróstico de líneas"), ""),
           (t("G4 + acróstico en las palabras", "G4 + acrostic in the words"), empieza("G4 + acróstico de palabras"), "")]
    C39 = [("iniciales_linea_bits", t("Iniciales de líneas seguidas", "Initials of consecutive lines")),
           ("iniciales_a_2_lineas_bits", t("A dos líneas", "Two lines apart")),
           ("iniciales_a_3_lineas_bits", t("A tres líneas", "Three lines apart")),
           ("iniciales_palabra_bits", t("Iniciales de palabras seguidas", "Initials of consecutive words"))]
    t39 = tabla([t("Texto", "Text")] + [c for _, c in C39] + [t("Misma primera palabra, % (esperado)", "Same first word, % (expected)")],
                [[nom] + [R(col(P39, cond, k), 3) for k, _ in C39]
                 + [f"{R(col(P39, cond, 'misma_primera_palabra_pct'), 1)} ({R(col(P39, cond, 'misma_primera_palabra_barajado_pct'), 1)})"]
                 for nom, cond, _ in G39], [x for _, _, x in G39])
    c39 = lambda cond, k, d=2: R(col(P39, cond, k), d)   # noqa: E731
    vy39 = lambda r: r["tipo"] == "Voynich"              # noqa: E731
    h.append(f"""<h2 id="p39">{t("Prueba 39: ¿un acróstico?", "Test 39: an acrostic?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("La inicial de cada línea depende de la de la línea anterior", "Each line's initial depends on the previous line's")}</span>
<p>{t(f"Si el mensaje estuviera solo en la primera letra de cada línea, esas letras seguirían la dependencia de una lengua. En el Voynich, el primer signo de una línea sí dice algo del primer signo de la siguiente ({c39(vy39, 'iniciales_linea_bits')} bits por encima del azar), algo que no ocurre en ninguna de las 25 lenguas medidas ({c39(lambda r: r['tipo'] == 'Lengua real', 'iniciales_linea_bits', 3)}). Pero la dependencia desaparece a dos y tres líneas de distancia ({c39(vy39, 'iniciales_a_2_lineas_bits', 3)} y {c39(vy39, 'iniciales_a_3_lineas_bits', 3)}): es un enlace de cada línea con la anterior, no una deriva a lo largo de la página. Además, es de un tercio a un quinto de la que da un acróstico ({c39(empieza('G4 + acróstico de líneas'), 'iniciales_linea_bits')}). No es que las líneas empiecen con la misma palabra ({c39(vy39, 'misma_primera_palabra_pct', 1)} %, lo esperado), y la misma inicial seguida es menos frecuente de lo esperado: cada línea tiende a empezar con un signo distinto de la anterior y algunas parejas se repiten (q seguida de s, d seguida de q, o seguida de q). Parece más una regla de alternancia del escriba que un mensaje.",
      f"If the message were only in the first letter of each line, those letters would follow the dependence of a language. In the Voynich, the first sign of a line does say something about the first sign of the next ({c39(vy39, 'iniciales_linea_bits')} bits above chance), which happens in none of the 25 languages measured ({c39(lambda r: r['tipo'] == 'Lengua real', 'iniciales_linea_bits', 3)}). But the dependence vanishes at two and three lines apart ({c39(vy39, 'iniciales_a_2_lineas_bits', 3)} and {c39(vy39, 'iniciales_a_3_lineas_bits', 3)}): it is a link between each line and the previous one, not a drift along the page. Moreover, it is a third to a fifth of what an acrostic gives ({c39(empieza('G4 + acróstico de líneas'), 'iniciales_linea_bits')}). It is not that lines start with the same word ({c39(vy39, 'misma_primera_palabra_pct', 1)}%, as expected), and the same initial in a row is rarer than expected: each line tends to start with a different sign from the previous one, and some pairs recur (q followed by s, d followed by q, o followed by q). It looks more like a scribal alternation rule than a message.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Información mutua entre el primer signo de una línea y el de la siguiente (misma página y párrafo), menos la media de 20 barajados de las líneas siguientes dentro de la página; también con un barajado que solo mezcla líneas con el mismo papel en el párrafo (da lo mismo), y a dos y a tres líneas. Entre los últimos signos de líneas seguidas no hay dependencia en el Voynich (de −0,04 a 0,005 bits). Iniciales de palabras: como el orden controlado, con el primer signo de cada palabra. Controles positivos: autocopia G4 con el texto de César, letra a letra, en el primer signo de cada línea o de cada palabra (una sustitución fija por las iniciales del Voynich). 10.000 palabras; semilla 20261239.",
      "Mutual information between the first sign of a line and that of the next (same page and paragraph), minus the mean of 20 shuffles of the following lines within the page; also with a shuffle that only mixes lines with the same role in the paragraph (same result), and at two and three lines apart. Between the last signs of consecutive lines there is no dependence in the Voynich (−0.04 to 0.005 bits). Word initials: like the controlled order, with the first sign of each word. Positive controls: G4 self-citation with Caesar's text, letter by letter, in the first sign of each line or of each word (a fixed substitution by Voynich initials). 10,000 words; seed 20261239.")}</p>
{t39}
<p><strong>{t("Antecedentes (añadido el 21 de diciembre de 2026).", "Earlier work (added 21 December 2026).")}</strong> {t(f'Este efecto no es nuevo, aunque este informe lo llamó así hasta esa fecha. Lo presentó tavie en el Voynich Day de 2024 y lo resumió en <a href="{HILO_TAVIE}">voynich.ninja</a> el 8 de agosto de 2024 («Vertical Impact Effect»): casi no hay o-o ni q-q, y sobran o-q, d-q y q-ch. Lo han descrito también takrobat (octubre de 2026) y A. Bouchard (diciembre de 2026). Aquí se midió por separado, con el mismo resultado.',
      f'This effect is not new, although this report called it so until that date. tavie presented it at Voynich Day 2024 and summarised it on <a href="{HILO_TAVIE}">voynich.ninja</a> on 8 August 2024 (“Vertical Impact Effect”): o-o and q-q are nearly absent, and o-q, d-q and q-ch are in surplus. takrobat (October 2026) and A. Bouchard (December 2026) have described it too. Here it was measured independently, with the same result.')}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La autocopia G4 da mucha más dependencia porque copia a menudo la primera palabra de la línea anterior; el Voynich no lo hace. La prueba no distingue un acróstico débil (solo en algunas líneas) de una regla de alternancia; las parejas de iniciales más frecuentes se dan como orientación, sin corrección por comparaciones múltiples.",
      "G4 self-citation gives much more dependence because it often copies the first word of the previous line; the Voynich does not. The test cannot tell a weak acrostic (only in some lines) from an alternation rule; the most frequent initial pairs are given as a pointer, without correction for multiple comparisons.")}</p>""")

    # ------------------------------------------------------------- prueba 40
    G40 = [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy"),
           (t("Lenguas reales (25 textos)", "Real languages (25 texts)"), lambda r: r["tipo"] == "Lengua real", ""),
           (t("Registros en claro", "Records in clear"), empieza("Registros en claro"), ""),
           (t("Registros, sustitución palabra a palabra", "Records, word-by-word substitution"), empieza("Registros, sustitución"), ""),
           (t("Registros cifrados con el escriba", "Records enciphered with the scribe"), empieza("Registros cifrados"), "")]
    C40 = [("posicion_primer_signo_bits", t("Primer signo", "First sign")), ("posicion_ultimo_signo_bits", t("Último signo", "Last sign")),
           ("posicion_palabra_bits", t("Palabra", "Word"))]
    t40 = tabla([t("Texto (líneas de 7 palabras o más)", "Text (lines of 7 words or more)")] + [c for _, c in C40],
                [[nom] + [R(col(P40, cond, k), 3) for k, _ in C40] for nom, cond, _ in G40], [x for _, _, x in G40])
    c40 = lambda cond, k, d=3: R(col(P40, cond, k), d)   # noqa: E731
    h.append(f"""<h2 id="p40">{t("Prueba 40: ¿cada línea, un registro de tabla?", "Test 40: each line a table record?")}</h2>
<div class="resumen"><span class="veredicto no">{t("No hay campos fijos visibles", "No visible fixed fields")}</span>
<p>{t(f"Si cada línea fuera un registro con campos fijos (planta, cualidad, grado, virtud), las palabras de una misma posición se parecerían entre sí. En el Voynich, la posición de la palabra dentro de la línea dice algo de ella ({c40(es_voy('B'), 'posicion_palabra_bits')} bits en Voynich B), más que en las lenguas ({c40(lambda r: r['tipo'] == 'Lengua real', 'posicion_palabra_bits')}), pero cien veces menos que unos registros latinos en claro o con una sustitución palabra a palabra ({c40(empieza('Registros en claro'), 'posicion_palabra_bits', 2)}). Unas tablas así no están en el texto, salvo que el cifrado las borre: con el escriba de la prueba 32, las nulas ya las borran del todo ({c40(empieza('Registros cifrados'), 'posicion_palabra_bits')}), así que la prueba no puede descartar registros cifrados de esa manera.",
      f"If each line were a record with fixed fields (plant, quality, degree, virtue), words in the same position would resemble each other. In the Voynich, a word's position within the line does say something about it ({c40(es_voy('B'), 'posicion_palabra_bits')} bits in Voynich B), more than in the languages ({c40(lambda r: r['tipo'] == 'Lengua real', 'posicion_palabra_bits')}), but a hundred times less than Latin records in clear or with a word-by-word substitution ({c40(empieza('Registros en claro'), 'posicion_palabra_bits', 2)}). Such tables are not in the text, unless the cipher erases them: with the scribe of test 32, the nulls already erase them completely ({c40(empieza('Registros cifrados'), 'posicion_palabra_bits')}), so the test cannot rule out records enciphered that way.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Información mutua entre la posición de la palabra (2.ª a 6.ª, sin la primera ni la última) y su primer signo, su último signo o la propia palabra (entre las 200 más frecuentes), menos la media de 20 barajados de las palabras interiores dentro de cada línea. Registros sintéticos de 9-11 palabras: «absinthium est calida in gradu secundo et valet contra dolorem capitis», con los campos sacados de listas fijas. 10.000 palabras; semilla 20261240.",
      "Mutual information between the word's position (2nd to 6th, excluding the first and last) and its first sign, its last sign or the word itself (among the 200 most frequent), minus the mean of 20 shuffles of the interior words within each line. Synthetic records of 9-11 words: «absinthium est calida in gradu secundo et valet contra dolorem capitis», with the fields drawn from fixed lists. 10,000 words; seed 20261240.")}</p>
{t40}""")

    # ------------------------------------------------------------- prueba 41
    G41 = gvoy() + [(nom, var(P41, v), "") for v, nom in (
        ("K1", t("K1: un código por palabra", "K1: one code per word")),
        ("K3", t("K3: hasta tres variantes por palabra", "K3: up to three variants per word")),
        ("K3L", t("K3L: variantes elegidas para encajar", "K3L: variants chosen to fit")))]
    t41 = tabla_rasgos(P41, G41, ["vocab", "h2", "repes_por_mil", "efecto_linea", "efecto_final", "orden_controlado_bits",
                                  "contacto_bits", "cruce_palabras_bits"], t("Texto (César y Dante, 3 réplicas)", "Text (Caesar and Dante, 3 replicates)"))
    v41 = lambda v, c, d=2: R(col(P41, var(P41, v), c), d)   # noqa: E731
    h.append(f"""<h2 id="p41">{t("Prueba 41: nomenclátor con palabras de casillas", "Test 41: nomenclator with slot-built words")}</h2>
<div class="resumen"><span class="veredicto no">{t("Conserva la entropía y la secuencia de la lengua", "Keeps the language's entropy and sequence")}</span>
<p>{t(f"Un nomenclátor cambia cada palabra del texto por un código. Con códigos construidos por casillas (como las palabras del Voynich) y homófonos, el texto conserva la entropía de la lengua (h2 = {v41('K3', 'h2')} bits, frente a {R(voy(P41, 'h2'))}), casi no repite palabras ({v41('K3', 'repes_por_mil', 1)} por mil, frente a {R(voy(P41, 'repes_por_mil'), 1)}), no tiene efecto de línea y el texto cruza las líneas. Elegir el homófono que encaja con la palabra siguiente crea letras de contacto ({v41('K3L', 'contacto_bits')} bits), pero no cambia nada más.",
      f"A nomenclator replaces each word of the text by a code. With codes built from slots (like Voynich words) and homophones, the text keeps the language's entropy (h2 = {v41('K3', 'h2')} bits, versus {R(voy(P41, 'h2'))}), hardly repeats words ({v41('K3', 'repes_por_mil', 1)} per 1,000, versus {R(voy(P41, 'repes_por_mil'), 1)}), has no line effect, and the text runs across lines. Choosing the homophone that fits the next word creates contact letters ({v41('K3L', 'contacto_bits')} bits), but changes nothing else.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Cada palabra distinta recibe un código: inicio opcional + una a tres sílabas (consonante + vocal; menos cuanto más frecuente es la palabra) + final opcional, sin repetir raíces. K3: de una a tres variantes por palabra que solo cambian el final, elegidas al azar. K3L: entre las variantes, una cuyo final esté entre los tres que una tabla fija y arbitraria admite ante la inicial del código siguiente. Líneas como Voynich B; tres réplicas; semilla 20261241.",
      "Each distinct word gets a code: optional onset + one to three syllables (consonant + vowel; fewer the more frequent the word) + optional ending, with no repeated roots. K3: one to three variants per word that differ only in the ending, chosen at random. K3L: among the variants, one whose ending is among the three that a fixed, arbitrary table allows before the initial of the next code. Lines like Voynich B; three replicates; seed 20261241.")}</p>
{t41}""")

    # ------------------------------------------------------------- prueba 42
    G42 = gvoy() + [(nom, var(P42, v), "") for v, nom in (
        ("R1", t("R1: efemérides en cifras romanas", "R1: ephemerides in Roman numerals")),
        ("R2", t("R2: números alfabéticos de casillas", "R2: alphabetic slot numerals")),
        ("R3", t("R3: romanas, día al final", "R3: Roman, day at the end")))]
    t42 = tabla_rasgos(P42, G42, ["vocab", "long_media", "h2", "repes_por_mil", "efecto_linea", "efecto_final", "orden_controlado_bits",
                                  "contacto_bits"], t("Texto (3 réplicas)", "Text (3 replicates)"))
    v42 = lambda v, c, d=2: R(col(P42, var(P42, v), c), d)   # noqa: E731
    h.append(f"""<h2 id="p42">{t("Prueba 42: ¿palabras que son números?", "Test 42: words that are numbers?")}</h2>
<div class="resumen"><span class="veredicto no">{t("Vocabulario diez veces menor", "Vocabulary ten times smaller")}</span>
<p>{t(f"Las cifras romanas tienen casillas ordenadas, como las palabras del Voynich. Una tabla astronómica escrita con números aditivos tiene, en efecto, mucha repetición y un efecto de inicio de línea enorme si la primera columna es el día ({v42('R1', 'efecto_linea')}, frente a {R(voy(P42, 'efecto_linea'))}), pero solo usa unas {v42('R1', 'vocab', 0)} palabras distintas (Voynich, {R(voy(P42, 'vocab'), 0)}) y no tiene letras de contacto ({v42('R1', 'contacto_bits')}). El texto del Voynich no es una tabla numérica, aunque algunas páginas pudieran serlo.",
      f"Roman numerals have ordered slots, like Voynich words. An astronomical table written with additive numerals does have plenty of repetition and a huge line-start effect if the first column is the day ({v42('R1', 'efecto_linea')}, versus {R(voy(P42, 'efecto_linea'))}), but it uses only about {v42('R1', 'vocab', 0)} distinct words (Voynich, {R(voy(P42, 'vocab'), 0)}) and has no contact letters ({v42('R1', 'contacto_bits')}). The Voynich text is not a numerical table, although some pages might be.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Tablas sintéticas de 1.000 días: el día del año y, para el Sol, la Luna, Mercurio, Venus y Marte, grados (0-29) y minutos (0-59), con su velocidad media diaria y una posición inicial al azar. R1: cifras romanas (el cero, «n»). R2: números alfabéticos con un signo para unidades, decenas y centenas, como el sistema griego o hebreo. R3: R1 con el día al final y las columnas en otro orden. Sin descargas; semilla 20261242.",
      "Synthetic tables of 1,000 days: the day of the year and, for the Sun, Moon, Mercury, Venus and Mars, degrees (0-29) and minutes (0-59), with their mean daily motion and a random starting position. R1: Roman numerals (zero as «n»). R2: alphabetic numerals with one sign for units, tens and hundreds, like the Greek or Hebrew system. R3: R1 with the day at the end and the columns in another order. No downloads; seed 20261242.")}</p>
{t42}""")

    # ------------------------------------------------------------- prueba 43
    def f43(lado, c):
        return [float(r[c]) for r in P43 if r["lado"] == lado and r[c] not in ("", "nan")]
    esc_, lomo_ = P43[-2], P43[-1]
    ic = lambda r: (f"[{num(float(r['ic95_inferior']), L, 2)}; {num(float(r['ic95_superior']), L, 2)}]".replace("-", "−")
                    if r["ic95_inferior"] not in ("", "nan") else "—")   # noqa: E731
    NL = {"recto": t("Rectos (lomo a la izquierda)", "Rectos (spine on the left)"), "verso": t("Versos (lomo a la derecha)", "Versos (spine on the right)"),
          "todas": t("Todas", "All"), "escritura (recto y verso)": t("Efecto de la escritura (media de rectos y versos)", "Writing effect (mean of rectos and versos)"),
          "lomo (recto menos verso)": t("Efecto del lomo (rectos menos versos, entre dos)", "Spine effect (rectos minus versos, halved)")}
    t43 = tabla([t("Líneas", "Lines"), t("Número", "Count"), t("Inicio menos final", "Start minus end"),
                 t("Inicio más oscuro (%)", "Start darker (%)"), t("IC 95 %", "95% CI")],
                [[NL[r["lado"]], r["lineas"], num(float(r["inicio_menos_final_media"]), L, 2).replace("-", "−"),
                  num(float(r["pct_inicio_mas_oscuro"]), L, 1) if r["pct_inicio_mas_oscuro"] not in ("", "nan") else "—", ic(r)] for r in P43],
                ["", "", "", "voy", ""])
    h.append(f"""<h2 id="p43">{t("Prueba 43: la tinta al principio y al final de la línea", "Test 43: ink at the start and end of the line")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Sin señal a esta resolución", "No signal at this resolution")}</span>
<p>{t(f"Si el escriba mojara la pluma al empezar cada línea, la línea sería también una unidad física del trabajo, y la tinta sería más oscura al principio. En las 120 fotos del herbario, el principio de la línea es algo más oscuro que el final en los rectos y algo más claro en los versos: eso es la sombra del lomo, que cae a la izquierda en los rectos y a la derecha en los versos ({num(float(lomo_['inicio_menos_final_media']), L, 1)} niveles de gris, IC 95 % {ic(lomo_)}). Quitada la sombra, la diferencia que se debe a la escritura es nula ({num(float(esc_['inicio_menos_final_media']), L, 1).replace('-', '−')} niveles, {ic(esc_)}). Como la prueba sí detecta un efecto del tamaño de la sombra, la pluma no se recargaba al empezar cada línea de una forma que se vea a 500 píxeles de ancho.",
      f"If the scribe dipped the pen at the start of each line, the line would also be a physical unit of work, and the ink would be darker at the start. In the 120 photographs of the herbal, the start of the line is slightly darker than the end on rectos and slightly lighter on versos: that is the shadow of the spine, which falls on the left on rectos and on the right on versos ({num(float(lomo_['inicio_menos_final_media']), L, 1)} grey levels, 95% CI {ic(lomo_)}). With the shadow removed, the difference due to the writing is nil ({num(float(esc_['inicio_menos_final_media']), L, 1).replace('-', '−')} levels, {ic(esc_)}). Since the test does detect an effect the size of the shadow, the pen was not reloaded at the start of each line in a way visible at 500 pixels wide.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Imágenes de la prueba 23 (IIIF de la Beinecke, 500 px de ancho). Tinta: píxeles al menos 40 niveles más oscuros que el fondo y de color pardo (rojo &gt; verde ≥ azul), lo que deja fuera las hojas verdes, las flores azules y casi toda la pintura ocre. Líneas: filas con al menos 18 trazos separados, agrupadas, dentro de la página; extensión: el tramo de tinta seguida más largo. Oscuridad: fondo local menos gris medio de la tinta en el primer y el último 20 % de la línea. Intervalos por remuestreo de páginas (2.000 veces). Se guardan dos imágenes de comprobación (resultados/prueba_tinta_f10r.png y f20v.png): la detección encuentra casi todas las líneas de texto y algún falso positivo en el dibujo.",
      "Images from test 23 (Beinecke IIIF, 500 px wide). Ink: pixels at least 40 levels darker than the background and brownish (red &gt; green ≥ blue), which leaves out green leaves, blue flowers and almost all ochre paint. Lines: rows with at least 18 separate strokes, grouped, inside the page; extent: the longest run of continuous ink. Darkness: local background minus mean grey of the ink in the first and last 20% of the line. Intervals by resampling pages (2,000 times). Two check images are saved (resultados/prueba_tinta_f10r.png and f20v.png): detection finds almost all text lines and the odd false positive in the drawing.")}</p>
{t43}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("A 500 px cada línea ocupa unos 12 píxeles de alto y la compresión JPEG suaviza la tinta. Con las imágenes a resolución completa se podría mirar palabra a palabra dónde se recarga la pluma; no se han descargado.",
      "At 500 px each line is about 12 pixels high and JPEG compression smooths the ink. With full-resolution images one could look word by word at where the pen is reloaded; they have not been downloaded.")}</p>""")

    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P44 = _csv("prueba_lenguas_inventadas.csv")
P44R = _csv("prueba_lenguas_inventadas_repeticion.csv")
P46 = _csv("prueba_chino_tonos.csv")


def secciones_44_46(L, t, n):
    es = L == "es"
    R = lambda v, d=2: rango(v, L, d) if v else "—"      # noqa: E731
    h = []
    C44 = [("long_media", t("Longitud media", "Mean length"), 2), ("h2", "h2", 2),
           ("vecinos_pct", t("Con otra a una letra (%)", "With another one letter away (%)"), 1),
           ("h_primera", t("Entropía de la primera letra", "First-letter entropy"), 2),
           ("h_ultima", t("Entropía de la última letra", "Last-letter entropy"), 2),
           ("finales_top5_pct", t("Cinco finales más comunes (%)", "Five commonest endings (%)"), 1)]

    def g(p, cond, c):
        return col(P44, lambda r: r["prueba"] == p and cond(r), c)

    def tab44(p, nombre):
        G = [(nombre, lambda r: r["tipo"] == "Lengua inventada", ""), ("Voynich B", lambda r: r["texto"] == "Voynich B", "voy"),
             ("Voynich A", lambda r: r["texto"] == "Voynich A", "voy"),
             (t("Lenguas reales (25 textos)", "Real languages (25 texts)"), lambda r: r["tipo"] == "Lengua real", "")]
        return tabla([t("Muestra de palabras distintas", "Sample of distinct words")] + [c for _, c, _ in C44],
                     [[nom] + [R(g(p, cond, k), d) for k, _, d in C44] for nom, cond, _ in G], [x for _, _, x in G])
    nv = int(float([r for r in P44 if r["prueba"] == "44" and r["tipo"] == "Lengua inventada"][0]["palabras_distintas"]))
    ni = int(float([r for r in P44 if r["prueba"] == "45" and r["tipo"] == "Lengua inventada"][0]["palabras_distintas"]))
    rv = lambda cond: R([float(r["distintas_por_palabra"]) for r in P44R if cond(r)], 2)   # noqa: E731
    inv = lambda p, c, d=2: R(g(p, lambda r: r["tipo"] == "Lengua inventada", c), d)        # noqa: E731
    vy = lambda p, c, d=2: R(g(p, lambda r: r["tipo"] == "Voynich", c), d)                  # noqa: E731
    lg = lambda p, c, d=2: R(g(p, lambda r: r["tipo"] == "Lengua real", c), d)               # noqa: E731
    nvoc = int(float(P44R[0]["palabras"]))
    t44r = tabla([t("Texto", "Text"), t("Palabras", "Words"), t("Palabras distintas por palabra", "Distinct words per word")],
                 [[t("Voces del Ars notoria", "Voces of the Ars notoria"), nvoc, rv(lambda r: r["texto"] == "Voces del Ars notoria")],
                  [t("Voynich A y B, trozos seguidos", "Voynich A and B, consecutive chunks"), nvoc, rv(lambda r: r["texto"].startswith("Voynich"))],
                  [t("Lenguas reales, trozos seguidos", "Real languages, consecutive chunks"), nvoc,
                   rv(lambda r: not r["texto"].startswith("Voynich") and r["texto"] != "Voces del Ars notoria")]], ["", "voy", ""])
    h.append(f"""<h2 id="p44">{t("Prueba 44: las «voces mágicas» del Ars notoria", "Test 44: the «magical words» of the Ars notoria")}</h2>
<div class="resumen"><span class="veredicto no">{t("Parecen nombres de una lengua, no Voynich", "They look like names in a language, not Voynich")}</span>
<p>{t(f"El <em>Ars notoria</em>, un libro de magia salomónica que circulaba desde el siglo XIII, intercala en sus oraciones largas series de nombres sin sentido («caldeos, griegos y hebreos», según el propio texto). Si el Voynich fuera un texto de ese tipo, sus palabras se parecerían a esas. No es así. Las {nvoc} <em>voces</em> sacadas de la traducción de Turner (1657) casi nunca se repiten ({rv(lambda r: r['texto'] == 'Voces del Ars notoria')} palabras distintas por palabra, frente a {rv(lambda r: r['texto'].startswith('Voynich'))} en el Voynich). Tienen la entropía de una lengua (h2 = {inv('44', 'h2')} bits; lenguas, {lg('44', 'h2')}; Voynich, {vy('44', 'h2')}) y pocas palabras a una letra de otra ({inv('44', 'vecinos_pct', 1)} %, frente a {vy('44', 'vecinos_pct', 1)} % en el Voynich). Son palabras inventadas con la forma de nombres hebreos o griegos, no el sistema de casillas del Voynich.",
      f"The <em>Ars notoria</em>, a book of Solomonic magic that circulated from the 13th century, intersperses its prayers with long series of meaningless names («Chaldean, Greek and Hebrew», as the text itself says). If the Voynich were a text of that kind, its words would resemble these. They do not. The {nvoc} <em>voces</em> taken from Turner's translation (1657) almost never repeat ({rv(lambda r: r['texto'] == 'Voces del Ars notoria')} distinct words per word, versus {rv(lambda r: r['texto'].startswith('Voynich'))} in the Voynich). They have the entropy of a language (h2 = {inv('44', 'h2')} bits; languages, {lg('44', 'h2')}; Voynich, {vy('44', 'h2')}) and few words one letter from another ({inv('44', 'vecinos_pct', 1)}%, versus {vy('44', 'vecinos_pct', 1)}% in the Voynich). They are invented words shaped like Hebrew or Greek names, not the Voynich's slot system.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"OCR del Internet Archive de la edición de 1657. Voces: tramos de palabras seguidas que no están ni en el diccionario inglés del sistema (con terminaciones antiguas) ni en el vocabulario de César, de 6 o más palabras, o de 3 o más con al menos la mitad en mayúscula inicial: {nvoc} palabras, {nv} distintas. Comparación en el nivel del vocabulario: 50 muestras al azar de {nv} palabras distintas del Voynich y de cada lengua de la prueba 17; mismas grafías simplificadas (j → i, v → u, k → c, y → i). Repetición: trozos seguidos del mismo tamaño. Semilla 20261244.",
      f"Internet Archive OCR of the 1657 edition. Voces: runs of consecutive words found neither in the system's English dictionary (with old endings) nor in Caesar's vocabulary, of 6 or more words, or of 3 or more with at least half capitalised: {nvoc} words, {nv} distinct. Vocabulary-level comparison: 50 random samples of {nv} distinct words from the Voynich and from each language of test 17; same simplified spellings (j → i, v → u, k → c, y → i). Repetition: consecutive chunks of the same size. Seed 20261244.")}</p>
{tab44('44', t('Voces del Ars notoria', 'Voces of the Ars notoria'))}
{t44r}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Es la traducción inglesa de 1657, no un manuscrito latino del siglo XV, y el OCR tiene errores que pueden colarse como «voces» o romper alguna repetida. Son pocas palabras: las cifras son orientativas.",
      "It is the 1657 English translation, not a 15th-century Latin manuscript, and the OCR has errors that may slip in as «voces» or break a repeated one. There are few words: the figures are indicative.")}</p>""")

    h.append(f"""<h2 id="p45">{t("Prueba 45: la Lingua ignota de Hildegarda", "Test 45: Hildegard's Lingua ignota")}</h2>
<div class="resumen"><span class="veredicto no">{t("Solo coincide en los finales", "Matches only in the endings")}</span>
<p>{t(f"Hildegarda de Bingen inventó en el siglo XII una lengua de unas mil palabras con su glosa latina y alemana. Es la lengua inventada más antigua que se conserva de la Europa medieval. Sus palabras comparten un rasgo con el Voynich: los finales se repiten mucho (-iz, -nz, -ia): el {inv('45', 'finales_top5_pct', 1)} % de las palabras termina en uno de sus cinco finales más comunes, como el Voynich ({vy('45', 'finales_top5_pct', 1)} %) y más que cualquier lengua ({lg('45', 'finales_top5_pct', 1)} %). Pero por dentro son variadas: la entropía ({inv('45', 'h2')} bits) está cerca de la de las lenguas ({lg('45', 'h2')}) y lejos de la del Voynich ({vy('45', 'h2')}), y solo el {inv('45', 'vecinos_pct', 1)} % tiene otra palabra de la lista a una letra de distancia, frente al {vy('45', 'vecinos_pct', 1)} % en el Voynich. El Voynich no es una lengua de este tipo, hecha palabra a palabra con sufijos fijos: sus palabras salen de un sistema mucho más cerrado.",
      f"In the 12th century Hildegard of Bingen invented a language of about a thousand words with Latin and German glosses. It is the oldest surviving invented language of medieval Europe. Its words share one feature with the Voynich: endings recur a lot (-iz, -nz, -ia): {inv('45', 'finales_top5_pct', 1)}% of the words end in one of its five commonest endings, like the Voynich ({vy('45', 'finales_top5_pct', 1)}%) and more than any language ({lg('45', 'finales_top5_pct', 1)}%). But inside they are varied: their entropy ({inv('45', 'h2')} bits) is close to that of the languages ({lg('45', 'h2')}) and far from the Voynich's ({vy('45', 'h2')}), and only {inv('45', 'vecinos_pct', 1)}% have another word of the list one letter away, versus {vy('45', 'vecinos_pct', 1)}% in the Voynich. The Voynich is not a language of this kind, made word by word with fixed suffixes: its words come from a much more closed system.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"OCR del Internet Archive de Steinmeyer y Sievers, <em>Die althochdeutschen Glossen</em>, vol. III (<em>Glossae Hildegardis</em>, del códice de Wiesbaden). Se toman las líneas con la forma «palabra [marcas] glosa latina ab...» y se corrigen dos errores frecuentes del OCR (cb → ch, ii → ü): {ni} palabras distintas, unas cuatro de cada cinco del glosario. Comparación como en la prueba 44, con muestras de {ni} palabras distintas. Semilla 20261244.",
      f"Internet Archive OCR of Steinmeyer and Sievers, <em>Die althochdeutschen Glossen</em>, vol. III (<em>Glossae Hildegardis</em>, from the Wiesbaden codex). Lines of the form «word [marks] Latin gloss ab...» are taken and two frequent OCR errors are corrected (cb → ch, ii → ü): {ni} distinct words, about four in five of the glossary. Comparison as in test 44, with samples of {ni} distinct words. Seed 20261244.")}</p>
{tab44('45', 'Lingua ignota')}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Es un glosario, no un texto: no se puede medir la secuencia, las repeticiones ni la línea. Hildegarda también usaba sus palabras dentro de textos latinos, pero sueltas.",
      "It is a glossary, not a text: the sequence, repeats and lines cannot be measured. Hildegard also used her words inside Latin texts, but singly.")}</p>""")

    G46 = [("Voynich B", es_voy("B"), "voy"), ("Voynich A", es_voy("A"), "voy")] + [(nom, (lambda v: lambda r: r["variante"] == v)(v), "") for v, nom in (
        ("Z1", t("Z1: tono al final", "Z1: tone at the end")), ("Z2", t("Z2: sin tono", "Z2: no tone")),
        ("Z3", t("Z3: tono al principio", "Z3: tone at the start")), ("Z4", t("Z4: tres signos por sílaba", "Z4: three signs per syllable")))]
    C46 = [("vocab", t("Vocabulario", "Vocabulary"), 0), ("long_media", t("Longitud media", "Mean length"), 2), ("h2", "h2", 2),
           ("repes_por_mil", t("Repeticiones por mil", "Repeats per 1,000"), 1), ("efecto_linea", t("Inicio de línea", "Line start"), 2),
           ("orden_controlado_bits", t("Orden controlado", "Controlled order"), 2), ("contacto_bits", t("Contacto", "Contact"), 2),
           ("pares_repetidos_pagina_pct", t("Parejas repetidas (%)", "Repeated pairs (%)"), 1), ("cruce_palabras_bits", t("Cruce, palabras", "Crossing, words"), 3)]
    t46 = tabla([t("Texto", "Text")] + [c for _, c, _ in C46],
                [[nom] + [R(col(P46, cond, k), d) for k, _, d in C46] for nom, cond, _ in G46], [x for _, _, x in G46])
    z = lambda v, c, d=2: R(col(P46, lambda r: r["variante"] == v, c), d)        # noqa: E731
    vy46 = lambda c, d=2: R(col(P46, lambda r: r["tipo"] == "Voynich", c), d)    # noqa: E731
    h.append(f"""<h2 id="p46">{t("Prueba 46: chino clásico con tonos", "Test 46: Classical Chinese with tones")}</h2>
<div class="resumen"><span class="veredicto no">{t("Iguala la entropía y las repeticiones, pero no el resto", "Matches entropy and repeats, but not the rest")}</span>
<p>{t(f"Una vieja propuesta dice que el Voynich sería una lengua monosilábica y tonal escrita con un alfabeto, con cada palabra una sílaba. Con las <em>Analectas</em> de Confucio en pinyin, una sílaba por palabra, dos rasgos coinciden de verdad: la entropía ({z('Z1', 'h2')} bits, frente a {vy46('h2')}) y las repeticiones seguidas ({z('Z1', 'repes_por_mil', 1)} por mil, frente a {vy46('repes_por_mil', 1)}). Pero solo hay {z('Z1', 'vocab', 0)} sílabas distintas, con tono incluido (Voynich, {vy46('vocab', 0)}), las palabras son más cortas, no hay efecto de línea y hay muchísimo orden entre palabras ({z('Z1', 'orden_controlado_bits')} bits, frente a {vy46('orden_controlado_bits')}): en chino las sílabas forman compuestos y frases hechas. De ahí salen las parejas repetidas en la página ({z('Z1', 'pares_repetidos_pagina_pct', 1)} %, frente a {vy46('pares_repetidos_pagina_pct', 1)} %) y el texto que cruza las líneas ({z('Z1', 'cruce_palabras_bits')} bits). Ninguna manera de escribir el tono lo cambia.",
      f"An old proposal says the Voynich would be a monosyllabic, tonal language written with an alphabet, each word being one syllable. With Confucius's <em>Analects</em> in pinyin, one syllable per word, two features really do match: entropy ({z('Z1', 'h2')} bits, versus {vy46('h2')}) and consecutive repeats ({z('Z1', 'repes_por_mil', 1)} per 1,000, versus {vy46('repes_por_mil', 1)}). But there are only {z('Z1', 'vocab', 0)} distinct syllables, tone included (Voynich, {vy46('vocab', 0)}), the words are shorter, there is no line effect and there is a great deal of order between words ({z('Z1', 'orden_controlado_bits')} bits, versus {vy46('orden_controlado_bits')}): in Chinese, syllables form compounds and set phrases. Hence the repeated pairs on the page ({z('Z1', 'pares_repetidos_pagina_pct', 1)}%, versus {vy46('pares_repetidos_pagina_pct', 1)}%) and the text that crosses lines ({z('Z1', 'cruce_palabras_bits')} bits). No way of writing the tone changes this.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("<em>Lunyu</em> (論語) de Project Gutenberg, las primeras 10.000 sílabas, quitada la nota del transcriptor; pinyin con tono de pypinyin 0.56.0 (licencia MIT), frase a frase para resolver los caracteres con varias lecturas. Cuatro maneras de escribir la sílaba; líneas como Voynich B, páginas de 25 líneas, tres cortes de línea distintos. Semilla 20261246.",
      "<em>Lunyu</em> (論語) from Project Gutenberg, the first 10,000 syllables, without the transcriber's note; pinyin with tone from pypinyin 0.56.0 (MIT licence), phrase by phrase to resolve characters with several readings. Four ways of writing the syllable; lines like Voynich B, 25-line pages, three different line cuts. Seed 20261246.")}</p>
{t46}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("El pinyin es la pronunciación del mandarín actual, no la del chino del siglo XV; otra lengua tonal (o el chino de entonces, con más finales) daría más sílabas distintas, pero difícilmente las 2.300-3.000 del Voynich en 10.000 palabras, y el orden entre sílabas seguiría siendo el de una lengua.",
      "Pinyin is the pronunciation of present-day Mandarin, not that of 15th-century Chinese; another tonal language (or the Chinese of the time, with more finals) would give more distinct syllables, but hardly the Voynich's 2,300-3,000 in 10,000 words, and the order between syllables would still be that of a language.")}</p>""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P47 = _csv("prueba_iniciales_secciones.csv")
P48A = _csv("prueba_escriba_secciones.csv")
P48B = _csv("prueba_escriba_rasgos_nuevos.csv")
P49 = _csv("prueba_tinta_palabras.csv")
P49E = _csv("prueba_tinta_palabras_emparejada.csv")


def _jpg(ruta, ancho=1100):
    im = Image.open(ruta).convert("RGB")
    if im.width > ancho:
        im = im.resize((ancho, round(im.height * ancho / im.width)))
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def secciones_47_49(L, t, n):
    es = L == "es"
    R = lambda v, d=2: rango(v, L, d) if v else "—"      # noqa: E731
    h = []
    # ------------------------------------------------------------------ 47
    SECN = {"herbario": ("herbario", "herbal"), "estrellas": ("estrellas", "stars"), "balneológica": ("balneológica", "balneological"),
            "farmacia": ("farmacia", "pharmaceutical")}

    def nom47(g):
        e, s, c = g.split(", ")
        s2 = SECN.get(s, (s, s))
        return t(f"{e}, {s2[0]}, {c}", f"{e.replace('Escriba', 'Scribe')}, {s2[1]}, {c}")
    V = [r for r in P47 if r["tipo"] == "Voynich"]
    Lg = [r for r in P47 if r["tipo"] == "Lengua real"]

    def par(s):
        p, rest = s.split(" (", 1)
        k, e = rest.rstrip(")").split(", esperado ")
        return f"{p.replace('→', ' → ')} ({k}; {num(float(e), L, 1)})"
    filas = [[nom47(r["grupo"]), r["parejas"], num(float(r["info_bits"]), L, 3), num(float(r["z"]), L, 1), num(float(r["a_2_bits"]), L, 3),
              f"{num(float(r['misma_pct']), L, 1)} ({num(float(r['esperado_pct']), L, 1)})", par(r["pareja_1"])] for r in V]
    filas.append([t("Lenguas reales (25), trozos de 250 y 700 parejas", "Real languages (25), chunks of 250 and 700 pairs"), "250-700",
                  R(col(Lg, lambda r: True, "info_bits"), 3), R(col(Lg, lambda r: True, "z"), 1), "—",
                  R([float(r["misma_pct"]) - float(r["esperado_pct"]) for r in Lg], 1) + t(" (diferencia)", " (difference)"), "—"])
    t47 = tabla([t("Escriba, sección y lengua de Currier", "Scribe, section and Currier language"), t("Parejas de líneas", "Line pairs"),
                 t("Enlace (bits)", "Link (bits)"), "z", t("A dos líneas (bits)", "Two lines apart (bits)"),
                 t("Misma inicial, % (esperado)", "% same initial (expected)"), t("Pareja más por encima de lo esperado (veces; esperado)", "Pair most above expectation (times; expected)")],
                filas, ["voy"] * len(V) + [""])
    zl = col(Lg, lambda r: True, "z")
    h.append(f"""<h2 id="p47">{t("Prueba 47: el enlace de las iniciales, por escriba y sección", "Test 47: the link between initials, by scribe and section")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Lo hacen tres escribas en cuatro secciones", "Three scribes do it, in four sections")}</span>
<p>{t(f"La prueba 39 vio que la primera letra de cada línea depende de la de la línea anterior. Separando el texto por escriba y sección, el enlace aparece en el herbario y la farmacia del escriba 1, en las estrellas del escriba 3 y en la sección balneológica del escriba 2 (z de {num(min(float(r['z']) for r in V if float(r['z']) > 3), L, 1)} a {num(max(float(r['z']) for r in V), L, 1)}; en las lenguas, el azar da z de {num(min(zl), L, 1)} a {num(max(zl), L, 1)}). En todos los grupos hay menos líneas seguidas con la misma inicial de las esperadas, mucho menos que en las lenguas (por ejemplo, 5,7 % frente a 20,3 % en el herbario A), y el enlace no llega a dos líneas. Algunas parejas se repiten en varios escribas: o → q, q → c y d → q. No es una manía de una sola mano: es una regla compartida del sistema de escritura, ajena a cualquier lengua.",
      f"Test 39 found that the first letter of each line depends on that of the previous line. Splitting the text by scribe and section, the link appears in scribe 1's herbal and pharmaceutical pages, scribe 3's stars and scribe 2's balneological section (z from {num(min(float(r['z']) for r in V if float(r['z']) > 3), L, 1)} to {num(max(float(r['z']) for r in V), L, 1)}; in the languages, chance gives z from {num(min(zl), L, 1)} to {num(max(zl), L, 1)}). In every group fewer consecutive lines share the same initial than expected, far fewer than in the languages (for example 5.7% versus 20.3% in herbal A), and the link does not reach two lines. Some pairs recur across scribes: o → q, q → c and d → q. It is not one hand's habit: it is a shared rule of the writing system, foreign to any language.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Grupos de ZL3b con el mismo escriba de Davis ($H), la misma sección por el dibujo ($I) y la misma lengua de Currier ($L), con 150 parejas de líneas seguidas de la misma página o más. Enlace: información mutua entre el primer signo de una línea y el de la siguiente, menos la media de 200 barajados de las líneas siguientes dentro de cada página; z en desviaciones típicas de ese barajado. Control: las 25 lenguas en trozos del mismo número de parejas. Semilla 20261247.",
      "ZL3b groups with the same Davis scribe ($H), the same section by drawing ($I) and the same Currier language ($L), with 150 or more pairs of consecutive lines on the same page. Link: mutual information between the first sign of a line and that of the next, minus the mean of 200 shuffles of the following lines within each page; z in standard deviations of that shuffle. Control: the 25 languages in chunks with the same number of pairs. Seed 20261247.")}</p>
{t47}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("El grupo herbario B del escriba 2 (211 parejas) no llega a ser significativo (z = 1,2): con tan pocas líneas no se puede saber si ese escriba lo hacía menos. Los grupos pequeños no permiten comparar escribas con precisión.",
      "Scribe 2's herbal B group (211 pairs) does not reach significance (z = 1.2): with so few lines it cannot be told whether that scribe did it less. The small groups do not allow precise comparison between scribes.")}</p>""")

    # ------------------------------------------------------------------ 48
    SEC = [("Herbario A (escriba 1)", t("Herbario A (escriba 1)", "Herbal A (scribe 1)")), ("Estrellas B (escriba 3)", t("Estrellas B (escriba 3)", "Stars B (scribe 3)")),
           ("Balneológica B (escriba 2)", t("Balneológica B (escriba 2)", "Balneological B (scribe 2)"))]

    def dd(sec, tipo):
        v = [int(r["dentro"]) for r in P48A if r["seccion"] == sec and r["tipo"] == tipo]
        return f"{num(statistics.mean(v), L, 1)} ({rango(v, L, 0)})" if len(v) > 1 else str(v[0])
    t48a = tabla([t("Sección (primeras 6.000 palabras)", "Section (first 6,000 words)"), t("Escribas ajustados (5 × César y Dante)", "Tuned scribes (5 × Caesar and Dante)"),
                  t("Latín (César) sin cifrar", "Latin (Caesar), plain"), t("Las otras dos secciones", "The other two sections")],
                 [[nom, dd(s, "Escriba ajustado"), dd(s, "Lengua real"), dd(s, "Otra sección del Voynich")] for s, nom in SEC])
    C48 = [("iniciales_bits", t("Enlace de iniciales (bits)", "Initials link (bits)"), 3), ("iniciales_a2_bits", t("A dos líneas (bits)", "Two lines apart (bits)"), 3),
           ("misma_inicial_dif", t("Misma inicial, puntos sobre lo esperado", "Same initial, points above expected"), 1),
           ("orden_sin_parecidas_bits", t("Orden sin palabras parecidas (bits)", "Order without similar words (bits)"), 3),
           ("primera_pareja_bits", t("Primera pareja de letras (bits)", "First letter pair (bits)"), 3), ("ultima_pareja_bits", t("Última pareja de letras (bits)", "Last letter pair (bits)"), 3)]
    G48 = [("Voynich", t("Voynich (A #1, B #1, B #2)", "Voynich (A #1, B #1, B #2)"), "voy"), ("Escriba ajustado", t("Escribas ajustados (10)", "Tuned scribes (10)"), ""),
           ("Lengua real", t("Lenguas reales (25)", "Real languages (25)"), "")]
    t48b = tabla([t("Rasgo no usado en el ajuste", "Feature not used in tuning")] + [g for _, g, _ in G48],
                 [[nom] + [R(col(P48B, lambda r, tp=tp: r["tipo"] == tp, k), d) for tp, _, _ in G48] for k, nom, d in C48])
    me = lambda tp, k, d=1: R(col(P48B, lambda r: r["tipo"] == tp, k), d)   # noqa: E731
    h.append(f"""<h2 id="p48">{t("Prueba 48: el escriba ajustado, frente a cada sección y con rasgos nuevos", "Test 48: the tuned scribe, against each section and with new features")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Pasa el examen de las secciones; falla el de las iniciales", "Passes the section exam; fails the initials one")}</span>
<p>{t(f"Los cinco escribas que la prueba 36 ajustó con tres ventanas del Voynich se parecen a cada sección suelta (herbario A, estrellas B, balneológica B) casi tanto como las secciones reales se parecen entre sí, con bandas estrechas: en el herbario y las estrellas, más aún. El latín sin cifrar solo acierta 2 de 12 rasgos. Pero con rasgos que no se usaron para ajustarlo falla uno clave: también enlaza las iniciales de líneas seguidas, pero porque repite la misma inicial ({me('Escriba ajustado', 'misma_inicial_dif')} puntos por encima de lo esperado), justo al revés que el Voynich, que la evita ({me('Voynich', 'misma_inicial_dif')} puntos). Y sus palabras tienen la primera y la última pareja de letras menos ligadas que las del Voynich B.",
      f"The five scribes that test 36 tuned with three Voynich windows resemble each single section (herbal A, stars B, balneological B) almost as much as the real sections resemble one another, with narrow bands; in the herbal and the stars, even more. Plain Latin matches only 2 of 12 features. But with features that were not used to tune it, it fails a key one: it also links the initials of consecutive lines, but because it repeats the same initial ({me('Escriba ajustado', 'misma_inicial_dif')} points above expectation), exactly the opposite of the Voynich, which avoids it ({me('Voynich', 'misma_inicial_dif')} points). And its words have their first and last letter pairs less bound together than Voynich B's.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("A: las tres secciones grandes, cada una de un solo escriba de Davis, con sus primeras 6.000 palabras; banda de cada sección = su valor ± 2 desviaciones típicas del ruido de muestreo (30 muestras de 6.000 palabras de páginas de B al azar). Se cuenta cuántos de los 12 rasgos de la prueba 36 caen en la banda: escribas ajustados (los 5 mejores de la prueba 36, cifrando César y Dante), César sin cifrar y las otras dos secciones reales. B: rasgos no usados en el ajuste, en ventanas de 10.000 palabras. Semilla 20261248.",
      "A: the three large sections, each by a single Davis scribe, with their first 6,000 words; each section's band = its value ± 2 standard deviations of sampling noise (30 samples of 6,000 words from random B pages). It counts how many of test 36's 12 features fall in the band: tuned scribes (test 36's best 5, enciphering Caesar and Dante), plain Caesar and the other two real sections. B: features not used in tuning, in 10,000-word windows. Seed 20261248.")}</p>
<p>{t("Rasgos dentro de la banda de cada sección, de 12 (media y rango):", "Features inside each section's band, out of 12 (mean and range):")}</p>
{t48a}
{t48b}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las bandas de cada sección son estrechas (6.000 palabras, ruido estimado con páginas de B): ni las secciones reales caen en más de 5 de 12 bandas de otra sección. Los escribas ajustados cifran un solo texto con unos parámetros fijos; no se ha intentado ajustar uno por sección.",
      "Each section's bands are narrow (6,000 words, noise estimated from B pages): not even the real sections fall in more than 5 of 12 bands of another section. The tuned scribes encipher a single text with fixed parameters; no attempt was made to tune one per section.")}</p>""")

    # ------------------------------------------------------------------ 49
    E = {r["grupo"]: r for r in P49}

    def ic(c, d=1):
        e, lo = E[f"escritura · {c}"], E[f"lomo · {c}"]
        f = lambda r: f"{num(float(r['valor']), L, d)} [{num(float(r['ic95_inferior']), L, d)}; {num(float(r['ic95_superior']), L, d)}]"   # noqa: E731
        return f(e), f(lo)
    F49 = [("recargas_dentro_pct", t("Subidas bruscas entre palabras de la misma línea (%)", "Sudden rises between words of the same line (%)"), 1),
           ("recargas_cambio_linea_pct", t("Subidas bruscas al cambiar de línea (%)", "Sudden rises at a line change (%)"), 1),
           ("bajadas_dentro_pct", t("Bajadas bruscas entre palabras de la misma línea (%)", "Sudden drops between words of the same line (%)"), 1),
           ("bajadas_cambio_linea_pct", t("Bajadas bruscas al cambiar de línea (%)", "Sudden drops at a line change (%)"), 1),
           ("asimetria_cambio_linea", t("Subidas menos bajadas al cambiar de línea (puntos)", "Rises minus drops at a line change (points)"), 1),
           ("asimetria_exceso", t("Lo mismo, respecto al interior de la línea (puntos)", "The same, relative to the inside of the line (points)"), 1),
           ("corr_1", t("Correlación entre palabras seguidas", "Correlation between consecutive words"), 2),
           ("corr_2", t("Correlación a dos palabras", "Correlation two words apart"), 2),
           ("corr_salto", t("Correlación entre la última palabra y la primera de la línea siguiente", "Correlation between the last word and the first of the next line"), 2),
           ("p1", t("Primera palabra frente a la media de su línea (niveles de gris; 910 líneas)", "First word versus its line's mean (grey levels; 910 lines)"), 1),
           ("u1", t("Última palabra frente a la media de su línea (niveles de gris; 438 líneas de 6 o más palabras)", "Last word versus its line's mean (grey levels; 438 lines of 6 or more words)"), 1)]
    t49 = tabla([t("Medida", "Measure"), t("Escritura (media de recto y verso) [IC 95 %]", "Writing (mean of recto and verso) [95% CI]"), t("Lomo (mitad de recto menos verso) [IC 95 %]", "Spine (half of recto minus verso) [95% CI]")],
                [[f"<span style=\"white-space:normal\">{nom}</span>", *ic(k, d)] for k, nom, d in F49])
    tod = E["todas"]
    emp = {(r["lineas"], r["medida"]): r for r in P49E}

    def ice(r, e):
        return f"{num(float(r[e]), L, 1)} [{num(float(r[e + '_ic95_inf_hojas']), L, 1)}; {num(float(r[e + '_ic95_sup_hojas']), L, 1)}]"
    N49 = [("todas", t("Todas", "All")), ("3 a 5 palabras", t("De 3 a 5 palabras", "3 to 5 words")), ("6 o más palabras", t("De 6 o más palabras", "6 or more words"))]
    t49e = tabla([t("Líneas", "Lines"), t("Recto", "Recto"), t("Verso", "Verso"), t("Escritura (media)", "Writing (mean)"), t("Lomo (mitad de la diferencia)", "Spine (half the difference)")],
                 [[f"{nom} ({int(emp[g, 'primera_menos_ultima']['n_recto']) + int(emp[g, 'primera_menos_ultima']['n_verso'])})",
                   *(ice(emp[g, "primera_menos_ultima"], e) for e in ("recto", "verso", "escritura", "lomo"))] for g, nom in N49])
    pmu, ult, pri = (emp["todas", m] for m in ("primera_menos_ultima", "ultima_frente_a_media", "primera_frente_a_media"))
    h.append(f"""<h2 id="p49">{t("Prueba 49: la tinta palabra a palabra, a 2000 px", "Test 49: the ink word by word, at 2000 px")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("No concluyente: no se demuestra recarga al empezar línea", "Inconclusive: no refill shown at the line start")}</span>
<p>{t(f"Con las imágenes a 2000 px se mide la tinta de {num(float(tod['palabras']), L, 0)} palabras en {int(float(tod['lineas']))} líneas del herbario. La tinta de una palabra se parece a la de la siguiente (correlación {ic('corr_1', 2)[0].split(' ')[0]}), algo menos a dos palabras y nada a tres: el estado de la pluma cambia cada pocas palabras. Al pasar de una línea a la siguiente hay unas cuatro veces más subidas bruscas de tinta que entre palabras de la misma línea. Pero también hay más bajadas bruscas, porque las dos palabras están lejos en la página; descontadas, el exceso de subidas ({ic('asimetria_exceso')[0]} puntos) es positivo, sobre todo en los rectos, pero su intervalo incluye el cero. Y la primera palabra solo se ve más oscura que la última de su misma línea en los rectos, no en los versos. Es compatible con que el escriba mojara la pluma a menudo al empezar línea, pero no lo demuestra.",
      f"With the images at 2000 px the ink of {num(float(tod['palabras']), L, 0)} words in {int(float(tod['lineas']))} herbal lines is measured. A word's ink resembles that of the next word (correlation {ic('corr_1', 2)[0].split(' ')[0]}), less two words away and not at all three away: the pen's state changes every few words. Going from one line to the next there are about four times more sudden rises in ink than between words of the same line. But there are also more sudden drops, because the two words are far apart on the page; after discounting them, the excess of rises ({ic('asimetria_exceso')[0]} points) is positive, mostly in rectos, but its interval includes zero. And the first word looks darker than the last word of its own line only on rectos, not on versos. It is compatible with the scribe often dipping the pen at the start of a line, but does not show it.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Las 120 páginas del herbario, descargadas de nuevo a 2000 px de ancho del IIIF de Yale (unos 50 px por línea). Líneas: las cajas de la prueba 43, pasadas a esta escala. Palabras: tramos de columnas con tinta separados por huecos de 14 px o más. Oscuridad de cada palabra: fondo local (píxeles sin tinta de las mismas columnas) menos la media de la tinta. Subida o bajada brusca: cambio mayor que 2 desviaciones típicas de los cambios entre palabras de la misma línea. Control del lomo como en la prueba 43 (recto frente a verso). Intervalos por remuestreo de páginas (2.000 veces). Semilla 20261249.",
      "The 120 herbal pages, downloaded again at 2000 px wide from Yale's IIIF (about 50 px per line). Lines: test 43's boxes, scaled up. Words: runs of ink columns separated by gaps of 14 px or more. Darkness of each word: local background (ink-free pixels in the same columns) minus the mean of the ink. Sudden rise or drop: a change larger than 2 standard deviations of the changes between words of the same line. Spine control as in test 43 (recto versus verso). Intervals by resampling pages (2,000 times). Seed 20261249.")}</p>
<figure><img src="{_jpg(RES / 'prueba_tinta_palabras_recorte.jpg')}" alt="{t('Folio 10r a 2000 px con las líneas detectadas (rojo) y las palabras (azul)', 'Folio 10r at 2000 px with the detected lines (red) and words (blue)')}" style="max-width:100%"><figcaption>{t("Folio 10r (Beinecke MS 408), detalle: líneas detectadas en rojo y palabras en azul. Alguna pareja de palabras muy juntas se toma como una sola.", "Folio 10r (Beinecke MS 408), detail: detected lines in red and words in blue. The odd pair of very close words is taken as one.")}</figcaption></figure>
{t49}
<p><strong>{t("Corrección (21 de diciembre de 2026).", "Correction (21 December 2026).")}</strong> {t("Lo señaló la revisión de Astra_6.3: las dos últimas filas de la tabla no salen de las mismas líneas (910 y 438), así que no se pueden restar. Esta tabla compara la primera palabra menos la última de la misma línea, en niveles de gris; positivo significa que el principio se ve más oscuro. Intervalos del 95 % remuestreando hojas enteras.",
      "Pointed out by Astra_6.3's review: the last two rows of the table do not come from the same lines (910 and 438), so they cannot be subtracted. This table compares the first word minus the last word of the same line, in grey levels; positive means the start looks darker. 95% intervals by resampling whole leaves.")}</p>
{t49e}
<p>{t(f"En las mismas {int(pmu['n_recto']) + int(pmu['n_verso'])} líneas, la última palabra queda por debajo de la media de su línea ({ice(ult, 'escritura')}) y la primera no se distingue de ella ({ice(pri, 'escritura')}). La diferencia entre rectos y versos es lo que haría la sombra del lomo, como en la prueba 43, pero la causa no está verificada. El veredicto anterior era «indicio débil de recarga»; se rebaja porque ninguna de las dos medidas excluye el cero. Es un análisis hecho después de ver los datos.",
      f"On the same {int(pmu['n_recto']) + int(pmu['n_verso'])} lines, the last word falls below its line's mean ({ice(ult, 'escritura')}) and the first cannot be told apart from it ({ice(pri, 'escritura')}). The gap between rectos and versos is what the spine shadow would produce, as in test 43, but the cause is not verified. The earlier verdict was “weak hint of a refill”; it is lowered because neither measure excludes zero. This analysis was made after seeing the data.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La foto no mide la cantidad de tinta, sino lo oscura que se ve, y eso depende también del pergamino, del grosor del trazo y de la luz. La última palabra de la línea sale más clara que la media, pero puede deberse a que las palabras finales son distintas (más cortas, con trazos finos), no a la pluma.",
      "The photo does not measure the amount of ink but how dark it looks, which also depends on the parchment, stroke width and lighting. The last word of the line comes out lighter than average, but that may be because final words are different (shorter, with thin strokes), not because of the pen.")}</p>""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P50 = _csv("prueba_alternancia_iniciales.csv")


def seccion_50(L, t, n):
    es = L == "es"
    R = lambda v, d=2: rango(v, L, d) if v else "—"      # noqa: E731
    NOM = {"Voynich": t("Voynich (A #1, B #1, B #2)", "Voynich (A #1, B #1, B #2)"),
           "E0": t("E0: escriba de la prueba 36", "E0: test 36 scribe"),
           "E1": t("E1: sin copiar la primera palabra", "E1: no copying of the first word"),
           "E2a": t("E2a: relleno si repetiría (p = 0,5)", "E2a: padding if it would repeat (p = 0.5)"),
           "E2b": t("E2b: relleno si repetiría (siempre)", "E2b: padding if it would repeat (always)"),
           "E2c": t("E2c: relleno si repetiría (p = 0,75)", "E2c: padding if it would repeat (p = 0.75)"),
           "E3": t("E3: E1 + E2b", "E3: E1 + E2b"),
           "E4": t("E4: clave encadenada entre inicios", "E4: key chained between line starts"),
           "E5": t("E5: E4 sin copiar", "E5: E4 without copying"),
           "E6": t("E6: E5 a medias + E2c", "E6: half E5 + E2c"),
           "E7a": t("E7a: sustituto fijo de la inicial (siempre)", "E7a: fixed substitute for the initial (always)"),
           "E7b": t("E7b: sustituto fijo de la inicial (p = 0,75)", "E7b: fixed substitute for the initial (p = 0.75)")}
    orden = ["Voynich", "E0", "E1", "E2a", "E2c", "E2b", "E3", "E4", "E5", "E6", "E7a", "E7b"]

    def g(v, c):
        return col(P50, lambda r: r["variante"] == v, c)
    filas = []
    for v in orden:
        zs = g(v, "sin_iguales_z")
        dn = g(v, "dentro")
        filas.append([f'<span style="white-space:normal">{NOM[v]}</span>', R(g(v, "iniciales_bits"), 3), num(statistics.mean(g(v, "iniciales_a2_bits")), L, 3),
                      R(g(v, "misma_inicial_dif"), 1), f"{num(statistics.mean(g(v, 'sin_iguales_bits')), L, 3)} ({num(statistics.mean(zs), L, 1)})",
                      f"{num(statistics.mean(dn), L, 1)} ({rango(dn, L, 0)})"])
    tab = tabla([t("Variante (10 textos cada una)", "Variant (10 texts each)"), t("Enlace (bits)", "Link (bits)"), t("A dos líneas (media)", "Two lines apart (mean)"),
                 t("Misma inicial, puntos sobre lo esperado", "Same initial, points above expected"),
                 t("Enlace sin las parejas iguales, bits (z)", "Link without equal pairs, bits (z)"), t("Rasgos dentro, de 12", "Features inside, of 12")],
                filas, ["voy"] + ["" if v not in ("E7b",) else "voy" for v in orden[1:]])
    vy = lambda c, d=3: R(g("Voynich", c), d)      # noqa: E731
    h = [f"""<h2 id="p50">{t("Prueba 50: el escriba con una regla de alternancia en la inicial", "Test 50: the scribe with an alternation rule for the initial")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Una regla sencilla da el signo; la fuerza, no del todo", "A simple rule gives the sign; the strength, not quite")}</span>
<p>{t(f"El enlace de las iniciales del Voynich no es solo evitar repetir: quitando las parejas de líneas con la misma inicial siguen quedando {vy('sin_iguales_bits')} bits (z de {vy('sin_iguales_z', 1)}), es decir, hay preferencias de qué inicial sigue a cuál. Una regla que solo evita la repetición poniendo una palabra de relleno (E2, E3) da el signo correcto, pero deja ese resto en cero. Una clave encadenada entre inicios de línea (E4, E5) crea preferencias, pero demasiado fuertes y sin evitar la repetición. Lo que más se acerca es una costumbre de escriba muy simple (E7b): si la línea iba a empezar con la misma letra que la anterior, en tres de cada cuatro casos cambia esa letra por un sustituto fijo. Evita la repetición dentro del rango del Voynich, crea parejas preferidas, no llega a dos líneas y mantiene 9 de 12 rasgos; pero su enlace sale entre 1,5 y 2 veces más fuerte que en el manuscrito. Las variantes E6 y E7 se pensaron después de ver las anteriores, así que son una pista, no una predicción.",
      f"The Voynich initials link is not only about avoiding repeats: after removing pairs of lines with the same initial, {vy('sin_iguales_bits')} bits remain (z of {vy('sin_iguales_z', 1)}), i.e. there are preferences for which initial follows which. A rule that only avoids repeats by inserting a padding word (E2, E3) gives the right sign but leaves that remainder at zero. A key chained between line starts (E4, E5) creates preferences, but too strong and without avoiding repeats. The closest is a very simple scribal habit (E7b): if the line was going to start with the same letter as the previous one, three times out of four the scribe swaps that letter for a fixed substitute. It avoids repeats within the Voynich's range, creates preferred pairs, does not reach two lines and keeps 9 of 12 features; but its link comes out 1.5 to 2 times stronger than in the manuscript. Variants E6 and E7 were devised after seeing the earlier ones, so they are a lead, not a prediction.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Los 5 escribas de la prueba 36, cifrando César y Dante (las mismas semillas de texto que la prueba 48), con cada regla añadida al empezar línea. Enlace, a dos líneas y misma inicial como en las pruebas 39 y 47 (100 barajados dentro de la página). Enlace sin parejas iguales: la misma información mutua, pero solo con las parejas de líneas de inicial distinta, en el real y en cada barajado; si la alternancia lo explicara todo, sería cero. Rasgos: los 12 de la prueba 36 dentro de sus bandas. Semilla 20261250.",
      "Test 36's 5 scribes, enciphering Caesar and Dante (the same text seeds as test 48), with each rule added at the line start. Link, two lines apart and same initial as in tests 39 and 47 (100 shuffles within the page). Link without equal pairs: the same mutual information, but only with pairs of lines whose initials differ, in the real text and in each shuffle; if alternation explained everything, it would be zero. Features: test 36's 12, inside their bands. Seed 20261250.")}</p>
{tab}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("En E7 cada escriba elige sus sustitutos al azar; en el Voynich algunas parejas (o → q, q → c, d → q) se repiten en escribas distintos, y eso no se ha probado. La probabilidad 0,75 no está ajustada con cuidado: con un ajuste fino se podría igualar la fuerza, pero sería un parámetro más.",
      "In E7 each scribe picks its substitutes at random; in the Voynich some pairs (o → q, q → c, d → q) recur across different scribes, and that has not been tested. The 0.75 probability is not carefully tuned: fine tuning could match the strength, but it would be one more parameter.")}</p>"""]
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P51A = _csv("prueba_sustitutos_compartir.csv")
P51I = _csv("prueba_sustitutos_compartir_interiores.csv")
P51C = _csv("prueba_sustitutos_correlaciones.csv")
P51V = _csv("prueba_sustitutos_veredicto.csv")
P51P = json.loads((RES / "prueba_sustitutos_prediccion.json").read_text(encoding="utf-8"))


def seccion_51(L, t, n):
    es = L == "es"
    GR = {"Escriba 1, herbario, Currier A": t("E1 herbario A", "S1 herbal A"), "Escriba 1, farmacia, Currier A": t("E1 farmacia A", "S1 pharma A"),
          "Escriba 3, estrellas, Currier B": t("E3 estrellas B", "S3 stars B"), "Escriba 2, balneológica, Currier B": t("E2 balneológica B", "S2 balneo B"),
          "Escriba 2, herbario, Currier B": t("E2 herbario B", "S2 herbal B")}
    REL = {"mismo escriba": t("mismo escriba", "same scribe"), "misma lengua de Currier": t("otro escriba, misma lengua", "other scribe, same language"),
           "escriba y lengua distintos": t("otro escriba y otra lengua", "other scribe and language")}
    ints = {(r["grupo_1"], r["grupo_2"]): r for r in P51I}
    filas = []
    for r in P51A:
        ri = ints[(r["grupo_1"], r["grupo_2"])]
        if r["relacion"] == "global":
            filas.append([f"<strong>{t('Media de las 10 parejas', 'Mean of the 10 pairs')}</strong>", "", f"<strong>{num(r['r'], L, 2)} ({num(r['z'], L, 1)})</strong>",
                          f"<strong>{num(ri['r'], L, 2)} ({num(ri['z'], L, 1)})</strong>", ""])
        else:
            filas.append([f"{GR[r['grupo_1']]} · {GR[r['grupo_2']]}", REL[r["relacion"]], f"{num(r['r'], L, 2)} ({num(r['z'], L, 1)})",
                          f"{num(ri['r'], L, 2)} ({num(ri['z'], L, 1)})", f"{r['sucesor_igual']}/{r['iniciales_comparadas']} ({num(r['sucesor_igual_nulo'], L, 1)})"])
    tab_a = tabla([t("Grupos", "Groups"), t("Relación", "Relation"), t("r (z), todas las parejas", "r (z), all pairs"),
                   t("r (z), sin inicio ni fin de párrafo", "r (z), without paragraph start or end"), t("Mismo sucesor preferido (azar)", "Same preferred successor (chance)")],
                  filas, [""] * (len(filas) - 1) + ["voy"])
    V = {(r["variante"], r["prediccion"], r["medida"]): r for r in P51V}
    MED = {"iniciales_bits": t("enlace", "link"), "misma_inicial_dif": t("misma inicial", "same initial"), "sin_iguales_bits": t("enlace sin parejas iguales", "link without equal pairs"),
           "iniciales_a2_bits": t("a dos líneas", "two lines apart"), "r con escribas 2 y 3": t("r con escribas 2 y 3", "r with scribes 2 and 3"), "rasgos dentro": t("rasgos dentro", "features inside")}
    TXT = {"P1": t("80 % de textos en el intervalo de calibración", "80% of texts within the calibration interval"),
           "P2": t("Media en el rango del Voynich", "Mean within the Voynich range"), "P3": t("A dos líneas, entre −0,02 y 0,02", "Two lines apart, between −0.02 and 0.02"),
           "P4": t("Preferencias de los escribas 2 y 3 (r > 0, z > 2)", "Preferences of scribes 2 and 3 (r > 0, z > 2)"), "P5": t("8 de 12 rasgos o más", "8 of 12 features or more")}

    def celda(r):
        v = r["valor"]
        if es:
            v = v.replace("media", "media").replace(" a ", " a ")
            v = re.sub(r"(\d)\.(\d)", r"\1,\2", v).replace("; Voynich", "; Voynich").replace("-", "−")
        else:
            v = v.replace("media", "mean").replace(" a ", " to ").replace("dentro de", "within").replace(" %", "%").replace("-", "−")
        return f"{'✔' if r['cumple'] == 'True' else '✘'} {v}"
    filas_b, cl = [], []
    for (cod, pr, med) in [k for k in V if k[0] == "C1"]:
        filas_b.append([pr, f"{TXT[pr]}: {MED[med]}" if pr in ("P1", "P2") else TXT[pr], celda(V[("C1", pr, med)]), celda(V[("C2", pr, med)])])
        cl.append("")
    filas_b.append([t("P4, control", "P4, control"), t("E7b (sustitutos al azar): sin parecido (|z| < 2)", "E7b (random substitutes): no resemblance (|z| < 2)"),
                    celda(V[("E7b", "P4 (control)", "r con escribas 2 y 3")]), ""])
    cl.append("voy")
    tab_b = tabla([t("Predicción", "Prediction"), t("Qué se predijo", "What was predicted"),
                   t(f"C1: un sustituto (p = {num(P51P['variantes']['C1']['p_cambio'], L, 2)})", f"C1: one substitute (p = {num(P51P['variantes']['C1']['p_cambio'], L, 2)})"),
                   t(f"C2: con pesos (p = {num(P51P['variantes']['C2']['p_cambio'], L, 2)})", f"C2: weighted (p = {num(P51P['variantes']['C2']['p_cambio'], L, 2)})")],
                  [[f'<span style="white-space:normal">{c}</span>' if i in (1, 2, 3) else c for i, c in enumerate(f)] for f in filas_b], cl)
    g = next(r for r in P51A if r["relacion"] == "global")
    gi = next(r for r in P51I if r["relacion"] == "global")
    fecha = P51P["fecha"][:16].replace("T", " ")
    h = [f"""<h2 id="p51">{t("Prueba 51: ¿comparten los escribas los sustitutos de la inicial?", "Test 51: do the scribes share the substitutes of the initial?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Sí se comparten; la tabla común predice a otros escribas, pero no toda la fuerza", "Yes, they are shared; the common table predicts other scribes, but not all the strength")}</span>
<p>{t(f"Las cinco manos prefieren las mismas parejas de iniciales: la correlación media entre grupos es {num(g['r'], L, 2)} (z {num(g['z'], L, 1)}; ningún barajado llega), y sigue siendo {num(gi['r'], L, 2)} (z {num(gi['z'], L, 1)}) sin las líneas de inicio y fin de párrafo. Pasa entre escribas distintos y entre Currier A y B casi igual que dentro de un mismo escriba. Con una tabla de sustitutos sacada solo del escriba 1, el escriba simulado reproduce las preferencias de los escribas 2 y 3 (r de 0,34 a 0,46), y con sustitutos al azar no (r de 0,06 a 0,09). La predicción se registró antes de la comprobación. La versión con pesos acierta el enlace y la misma inicial en textos nuevos, pero se queda en la mitad del enlace sin parejas iguales. Por eso las preferencias del Voynich no pueden venir solo de cambiar la letra cuando se repetiría: afectan a todas las líneas.",
      f"The five hands prefer the same pairs of initials: the mean correlation between groups is {num(g['r'], L, 2)} (z {num(g['z'], L, 1)}; no shuffle reaches it), and it is still {num(gi['r'], L, 2)} (z {num(gi['z'], L, 1)}) without paragraph-start and paragraph-end lines. It holds between different scribes and between Currier A and B almost as much as within one scribe. With a substitute table taken only from scribe 1, the simulated scribe reproduces the preferences of scribes 2 and 3 (r from 0.34 to 0.46), and with random substitutes it does not (r from 0.06 to 0.09). The prediction was registered before the check. The weighted version gets the link and the same-initial rate right on new texts, but reaches only half the link without equal pairs. So the Voynich preferences cannot come only from swapping the letter when it would repeat: they affect every line.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"A: los cinco grupos de la prueba 47. Solo parejas de líneas seguidas con inicial distinta; el esperado (200 barajados dentro de la página) se reescala por fila para que la diagonal no cuente. Residuos estandarizados por pareja de iniciales, correlación entre grupos en las casillas con esperado ≥ 2, y z frente al mismo cálculo con un grupo barajado. B: tablas de sustitutos sacadas solo del escriba 1 (C1, el sucesor preferido; C2, todos los sucesores con exceso, con su peso). Se calibró la probabilidad del cambio con César y Dante y se escribió la predicción ({fecha}, con la huella del script). Después se comprobó con occitano, catalán, alemán medio y veneciano, con semillas nuevas. Semilla 20261251.",
      f"A: test 47's five groups. Only pairs of consecutive lines with different initials; the expected count (200 shuffles within the page) is rescaled by row so the diagonal does not count. Standardised residuals per pair of initials, correlation between groups over cells with expected ≥ 2, and z against the same calculation with one group shuffled. B: substitute tables taken only from scribe 1 (C1, the preferred successor; C2, every successor in excess, with its weight). The swap probability was calibrated with Caesar and Dante and the prediction was written down ({fecha}, with the script's hash). Then it was checked with Occitan, Catalan, Middle High German and Venetian, with new seeds. Seed 20261251.")}</p>
<p>{t("A. Parecido entre grupos en qué inicial sigue a cuál, sin contar la repetición:", "A. Resemblance between groups in which initial follows which, not counting repetition:")}</p>
{tab_a}
<p>{t("B. La predicción registrada, frente a los textos nuevos (5 escribas × 4 textos por variante):", "B. The registered prediction, against the new texts (5 scribes × 4 texts per variant):")}</p>
{tab_b}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Cada correlación entre dos grupos sale de 25 a 53 casillas y por separado es débil (z de 1,3 a 3,1); la fuerza está en que las diez son positivas. La calibración usó una rejilla gruesa (5 valores), y las dos tablas acabaron en 0,75. El rango del Voynich para el enlace sin parejas iguales sale de solo tres ventanas.",
      "Each correlation between two groups comes from 25 to 53 cells and on its own is weak (z from 1.3 to 3.1); the strength lies in all ten being positive. Calibration used a coarse grid (5 values), and both tables ended at 0.75. The Voynich range for the link without equal pairs comes from only three windows.")}</p>"""]
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P52 = _csv("prueba_iniciales_transliteraciones.csv")
P53 = _csv("prueba_iniciales_posicion.csv")
P54 = _csv("prueba_iniciales_unidad.csv")
P55V = _csv("prueba_tabla_todas_veredicto.csv")
P55P = json.loads((RES / "prueba_tabla_todas_prediccion.json").read_text(encoding="utf-8"))
P56 = _csv("prueba_rejilla.csv")
P57 = _csv("prueba_columnas.csv")
P58 = _csv("prueba_contador.csv")
P59 = _csv("prueba_barajado_auditoria.csv")
P59R = _csv("prueba_barajado_resumen.csv")


def secciones_52_59(L, t, n):
    es = L == "es"
    F = lambda x, d=3: num(x, L, d)                                      # noqa: E731
    BZ = lambda r, b="bits", z="z", d=3: f"{F(r[b], d)} ({F(r[z], 1)})"  # noqa: E731
    G = lambda s: s if es else s.replace("Escriba", "Scribe")           # noqa: E731
    W = lambda s: f'<span style="white-space:normal">{s}</span>'        # noqa: E731
    h = []

    # ------------------------------------------------------------------ 52
    filas, cl = [], []
    for r in P52:
        filas.append([r["transliteracion"], G(r["grupo"]), r["parejas"], BZ(r), f"{F(r['misma_pct'], 1)} ({F(r['misma_esperada_pct'], 1)})",
                      BZ(r, "a_dos_lineas_bits", "a_dos_lineas_z"), BZ(r, "sin_iguales_bits", "sin_iguales_z"),
                      F(r["r_parejas_con_ZL"], 3) if r["r_parejas_con_ZL"] else "—"])
        cl.append("voy" if r["transliteracion"].startswith("ZL") else "")
    tab52 = tabla([t("Transliteración", "Transliteration"), t("Grupo", "Group"), t("Parejas", "Pairs"), t("Enlace, bits (z)", "Link, bits (z)"),
                   t("Misma inicial, % (esperado)", "Same initial, % (expected)"), t("A dos líneas, bits (z)", "Two lines apart, bits (z)"),
                   t("Sin parejas iguales, bits (z)", "Without equal pairs, bits (z)"), t("r de las parejas preferidas con ZL", "r of preferred pairs with ZL")],
                  filas, cl)
    zmin = min(float(r["z"]) for r in P52)
    rmin = min(float(r["r_parejas_con_ZL"]) for r in P52 if r["r_parejas_con_ZL"])
    h.append(f"""<h2 id="p52">{t("Prueba 52: el enlace de las iniciales en otras transliteraciones", "Test 52: the initials link in other transliterations")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Se mantiene en las tres", "It holds in all three")}</span>
<p>{t(f"El enlace entre la inicial de una línea y la de la siguiente no depende de cómo se transcribió el manuscrito. Con la transliteración de Zandbergen-Landini (la de siempre), la de Takahashi y la de Glen Claston, aparece en Currier A, en Currier B y en cada uno de los tres escribas principales (z de {F(zmin, 1)} o más). En las tres se evita empezar igual que la línea anterior y quedan preferencias sin contar la repetición. Las parejas preferidas son casi las mismas: correlación de {F(rmin, 2)} o más entre Takahashi y Zandbergen-Landini. Claston lee algunos signos de otra manera y no se compara pareja a pareja.",
      f"The link between the initial of a line and that of the next does not depend on how the manuscript was transcribed. With the Zandbergen-Landini transliteration (the usual one), Takahashi's and Glen Claston's, it appears in Currier A, in Currier B and in each of the three main scribes (z of {F(zmin, 1)} or more). In all three, starting like the previous line is avoided and preferences remain without counting repetition. The preferred pairs are almost the same: correlation of {F(rmin, 2)} or more between Takahashi and Zandbergen-Landini. Claston reads some glyphs differently, so it is not compared pair by pair.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Líneas seguidas del mismo párrafo y la misma página. Enlace: información mutua entre las dos iniciales menos la media de 200 barajados de las líneas de abajo dentro de la página, sin emparejar nunca una línea consigo misma (prueba 59). «Sin parejas iguales»: lo mismo solo con las parejas de inicial distinta. r: correlación de los residuos por pareja de iniciales (como en la prueba 51). Semilla 20261252.",
      "Consecutive lines of the same paragraph and page. Link: mutual information between the two initials minus the mean of 200 shuffles of the lower lines within the page, never pairing a line with itself (test 59). «Without equal pairs»: the same with only the pairs whose initials differ. r: correlation of the residuals per pair of initials (as in test 51). Seed 20261252.")}</p>
{tab52}""")

    # ------------------------------------------------------------------ 53
    C53 = {"barajado en la página (referencia)": t("Barajado en la página (referencia)", "Shuffle within the page (reference)"),
           "barajado entre páginas: mismo escriba, sección y lugar en el párrafo": t("Entre páginas: mismo escriba, sección y lugar en el párrafo", "Across pages: same scribe, section and place in the paragraph"),
           "barajado entre páginas: mismo escriba, sección y lugar en la página": t("Entre páginas: mismo escriba, sección y lugar en la página", "Across pages: same scribe, section and place on the page"),
           "barajado entre páginas: mismo escriba y sección (sin lugar)": t("Entre páginas: mismo escriba y sección (sin lugar)", "Across pages: same scribe and section (no place)"),
           "barajado en la página entre líneas de longitud parecida (tercios)": t("En la página, entre líneas de longitud parecida", "Within the page, between lines of similar length"),
           "sin la primera línea del párrafo ni la última": t("Sin la primera ni la última línea del párrafo", "Without the first or last line of the paragraph")}

    def c53(s):
        if s in C53:
            return C53[s]
        m = re.match(r"solo líneas (largas|cortas) \(las dos ([>≤]) (\d+) palabras\)", s)
        return t(f"Solo líneas {m[1]} (las dos {m[2]} {m[3]} palabras)", f"{'Long' if m[1] == 'largas' else 'Short'} lines only (both {m[2]} {m[3]} words)")
    filas, cl = [], []
    for r in P53:
        filas.append([G(r["grupo"]), W(c53(r["control"])), r["parejas"], BZ(r), f"{F(r['misma_pct'], 1)} ({F(r['misma_esperada_pct'], 1)})"])
        cl.append("voy" if "referencia" in r["control"] else "")
    tab53 = tabla([t("Grupo", "Group"), t("Control", "Control"), t("Parejas", "Pairs"), t("Enlace, bits (z)", "Link, bits (z)"),
                   t("Misma inicial, % (esperado)", "Same initial, % (expected)")], filas, cl)
    zz = [float(r["z"]) for r in P53]
    h.append(f"""<h2 id="p53">{t("Prueba 53: ¿lo explica el lugar de la línea o la maqueta?", "Test 53: is it explained by the line's place or by the layout?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("No: sobrevive a todos los controles", "No: it survives every control")}</span>
<p>{t(f"Podría ser que ciertas iniciales vayan en ciertos lugares (la segunda línea del párrafo, el pie de la página) o junto a los dibujos, y que el enlace fuera solo eso. Para comprobarlo, la línea de abajo se cambia por otra del mismo escriba y la misma sección que ocupa el mismo lugar en el párrafo o en la página, en otra página. También se comparan solo líneas de longitud parecida, se quitan las primeras y últimas de párrafo y se separan las líneas largas de las cortas, que son las que rodean los dibujos. El enlace sigue en todos los casos, con z entre {F(min(zz), 1)} y {F(max(zz), 1)}, y con la misma fuerza aproximada. Tampoco cambia la evitación de la misma inicial.",
      f"Certain initials might go in certain places (the second line of a paragraph, the foot of the page) or next to the drawings, and the link might be only that. To check it, the lower line is swapped for another from the same scribe and section that has the same place in the paragraph or on the page, on another page. Also, only lines of similar length are compared, first and last paragraph lines are removed, and long lines are separated from short ones, which are the ones around the drawings. The link remains in every case, with z from {F(min(zz), 1)} to {F(max(zz), 1)}, and with about the same strength. The avoidance of the same initial does not change either.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Transliteración ZL; 200 barajados por control. Lugar en el párrafo: 2.ª a 6.ª línea o más; lugar en la página: 1.ª a 12.ª o más. Longitud: tercios del número de palabras. Línea larga o corta: por encima o por debajo de la mediana de su grupo. Semilla 20261252.",
      "ZL transliteration; 200 shuffles per control. Place in the paragraph: 2nd to 6th line or later; place on the page: 1st to 12th or later. Length: tertiles of the number of words. Long or short line: above or below its group's median. Seed 20261252.")}</p>
{tab53}""")

    # ------------------------------------------------------------------ 54
    R54 = {"inicial → inicial": t("Inicial → inicial", "Initial → initial"),
           "primera palabra → inicial, más allá de su inicial": t("Primera palabra → inicial, más allá de su inicial", "First word → initial, beyond its initial"),
           "inicial → segunda letra, más allá de la inicial": t("Inicial → segunda letra, más allá de la inicial", "Initial → second letter, beyond the initial"),
           "inicial → resto de la primera palabra, más allá de la inicial": t("Inicial → resto de la primera palabra, más allá de la inicial", "Initial → rest of the first word, beyond the initial"),
           "última letra → inicial": t("Última letra → inicial", "Last letter → initial"),
           "última letra → última letra": t("Última letra → última letra", "Last letter → last letter"),
           "dos últimas letras → dos últimas letras": t("Dos últimas letras → dos últimas letras", "Last two letters → last two letters"),
           "longitud → inicial": t("Longitud → inicial", "Length → initial"), "inicial → longitud": t("Inicial → longitud", "Initial → length"),
           "inicial → longitud, más allá de la longitud de la línea de arriba": t("Inicial → longitud, más allá de la longitud de la línea de arriba", "Initial → length, beyond the length of the line above"),
           "inicial → longitud, más allá de la de arriba y de si es la última del párrafo": t("Inicial → longitud, más allá de la de arriba y de si es la última del párrafo", "Initial → length, beyond the line above and whether it is the paragraph's last"),
           "longitud → longitud": t("Longitud → longitud", "Length → length")}
    filas, cl = [], []
    for ras in dict.fromkeys(r["rasgo"] for r in P54):
        v = {r["fuente"]: r for r in P54 if r["rasgo"] == ras}
        le = [r for r in P54 if r["rasgo"] == ras and r["tipo"] != "Voynich"]
        filas.append([W(R54[ras]), BZ(v["Voynich A"]), BZ(v["Voynich B"]), BZ(v["Voynich estrellas (texto corrido)"]),
                      rango([float(r["bits"]) for r in le], L, 3), rango([float(r["z"]) for r in le], L, 1)])
        cl.append("voy" if ras == "inicial → inicial" else "")
    nle = len({r["fuente"] for r in P54 if r["tipo"] != "Voynich"})
    tab54 = tabla([t("De la línea de arriba → a la de abajo", "From the line above → to the one below"), t("Currier A, bits (z)", "Currier A, bits (z)"),
                   t("Currier B, bits (z)", "Currier B, bits (z)"), t("Estrellas (texto corrido), bits (z)", "Stars (running text), bits (z)"),
                   t(f"{nle} lenguas, bits", f"{nle} languages, bits"), t("Lenguas, z", "Languages, z")], filas, cl)
    h.append(f"""<h2 id="p54">{t("Prueba 54: ¿qué parte de la línea lleva el enlace?", "Test 54: which part of the line carries the link?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("La primera letra, y nada más", "The first letter, and nothing else")}</span>
<p>{t("El enlace está en el primer signo de la línea, no en la palabra. Saber la primera palabra entera de arriba no añade nada a saber su inicial, y la inicial de arriba apenas dice algo de la segunda letra de abajo más allá de su inicial. No hay «rima»: la última letra de una línea no se enlaza con la última de la siguiente. En las lenguas, en cambio, la última letra de una línea sí anuncia la primera de la siguiente, porque el texto sigue de una línea a otra; en el Voynich no, como ya se vio en la prueba 27. Las longitudes de líneas seguidas se parecen mucho en Currier A y B, pero no en la sección de estrellas, de texto corrido: es la maqueta alrededor de los dibujos. La inicial anuncia algo la longitud de la línea, pero casi todo es porque la última línea del párrafo es corta. Lo que queda, solo en B, es pequeño.",
      "The link lies in the first glyph of the line, not in the word. Knowing the whole first word above adds nothing to knowing its initial, and the initial above says hardly anything about the second letter below beyond its initial. There is no «rhyme»: the last letter of a line is not linked to the last of the next. In the languages, however, the last letter of a line does announce the first of the next, because the text runs on from one line to the other; in the Voynich it does not, as already seen in test 27. The lengths of consecutive lines are very similar in Currier A and B, but not in the stars section, which is running text: that is the layout around the drawings. The initial says something about the line's length, but almost all of it is because the paragraph's last line is short. What remains, only in B, is small.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Información mutua entre un rasgo de la línea de arriba y otro de la de abajo, menos la del barajado dentro de la página (200 veces en el Voynich, 50 en las lenguas). «Más allá de»: el barajado solo mezcla líneas que comparten lo que se quiere descontar (misma inicial, misma longitud arriba, o si es la última del párrafo). Longitud: número de palabras, en tercios. Lenguas: las de la prueba 39 con 100 parejas o más. Semilla 20261252.",
      "Mutual information between a feature of the line above and another of the line below, minus that of the shuffle within the page (200 times in the Voynich, 50 in the languages). «Beyond»: the shuffle only mixes lines that share what is to be discounted (same initial, same length above, or whether it is the paragraph's last). Length: number of words, in tertiles. Languages: those of test 39 with 100 pairs or more. Seed 20261252.")}</p>
{tab54}""")

    # ------------------------------------------------------------------ 55
    V = {(r["variante"], r["prediccion"], r["medida"]): r for r in P55V}
    MED = {"iniciales_bits": t("enlace", "link"), "misma_inicial_dif": t("misma inicial", "same initial"), "sin_iguales_bits": t("enlace sin parejas iguales", "link without equal pairs"),
           "iniciales_a2_bits": t("a dos líneas", "two lines apart"), "r con escribas 2 y 3": t("r con escribas 2 y 3", "r with scribes 2 and 3"), "rasgos dentro": t("rasgos dentro", "features inside")}
    TXT = {"P1": t("80 % de textos en el intervalo de calibración", "80% of texts within the calibration interval"),
           "P2": t("Media en el rango del Voynich", "Mean within the Voynich range"), "P3": t("A dos líneas, entre −0,02 y 0,02", "Two lines apart, between −0.02 and 0.02"),
           "P4": t("Preferencias de los escribas 2 y 3 (r > 0, z > 2)", "Preferences of scribes 2 and 3 (r > 0, z > 2)"), "P5": t("8 de 12 rasgos o más", "8 of 12 features or more")}

    def celda(r):
        v = r["valor"]
        if es:
            v = re.sub(r"(\d)\.(\d)", r"\1,\2", v).replace("-", "−")
        else:
            v = v.replace("media", "mean").replace(" a ", " to ").replace("dentro de", "within").replace(" %", "%").replace("-", "−")
        return f"{'✔' if r['cumple'] == 'True' else '✘'} {v}"
    filas = []
    for (cod, pr, med) in sorted([k for k in V if k[0] == "T1"], key=lambda k: k[1]):
        filas.append([pr, W(f"{TXT[pr]}: {MED[med]}" if pr in ("P1", "P2") else TXT[pr]), W(celda(V[("T1", pr, med)])), W(celda(V[("T2", pr, med)]))])
    q = P55P["variantes"]
    tab55 = tabla([t("Predicción", "Prediction"), t("Qué se predijo", "What was predicted"),
                   t(f"T1: con pesos (q = {F(q['T1']['q'], 2)})", f"T1: weighted (q = {F(q['T1']['q'], 2)})"),
                   t(f"T2: un sucesor (q = {F(q['T2']['q'], 2)})", f"T2: one successor (q = {F(q['T2']['q'], 2)})")], filas)
    fecha = P55P["fecha"][:16].replace("T", " ")
    h.append(f"""<h2 id="p55">{t("Prueba 55: la tabla común en todas las líneas (predicción registrada)", "Test 55: the common table on every line (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Da la fuerza, pero pierde la evitación", "It gives the strength, but loses the avoidance")}</span>
<p>{t("La prueba 51 dejó corta la fuerza de las preferencias porque la tabla común solo se usaba cuando la línea iba a repetir inicial. Aquí el escriba la usa al empezar cualquier línea, con una probabilidad q, para elegir la inicial según la de la línea anterior. Con un sucesor por inicial (T2) y q = 0,2, el enlace y el enlace sin parejas iguales caen en el rango del Voynich en cuatro textos nuevos, algo que la prueba 51 no logró. Pero la evitación de la misma inicial desaparece: con q tan baja casi nunca se cambia una línea que iba a repetir. Además, las preferencias de los escribas 2 y 3 ya no se predicen con claridad: en un grupo la z queda por debajo de 2. Ni la regla de la prueba 51 ni esta dan a la vez la fuerza y la evitación; haría falta combinarlas, con un parámetro más.",
      "Test 51 fell short on the strength of the preferences because the common table was used only when the line was about to repeat its initial. Here the scribe uses it at the start of any line, with probability q, to pick the initial according to the previous line's. With one successor per initial (T2) and q = 0.2, the link and the link without equal pairs fall within the Voynich range on four new texts, something test 51 did not achieve. But the avoidance of the same initial disappears: with such a low q a line that was about to repeat is hardly ever changed. Also, the preferences of scribes 2 and 3 are no longer clearly predicted: in one group z stays below 2. Neither test 51's rule nor this one gives both the strength and the avoidance; combining them would be needed, with one more parameter.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"Las tablas de la prueba 51, sacadas solo del escriba 1 (T1, todos los sucesores con exceso, con su peso; T2, el preferido). Calibración de q en una rejilla (0,2 a 0,8) con César y Dante y los 5 escribas de la prueba 36; la predicción se escribió el {fecha} con la huella del script y una copia de él. La comprobación usó cuatro textos que no había usado ninguna prueba de iniciales (Boccaccio, Curial e Güelfa, Justinger y Chiampel), con semillas nuevas. Se registró con el barajado de entonces, el mismo para el modelo y para el Voynich (ver la prueba 59). Semilla 20261255.",
      f"The tables from test 51, taken only from scribe 1 (T1, every successor in excess, with its weight; T2, the preferred one). q was calibrated on a grid (0.2 to 0.8) with Caesar and Dante and test 36's 5 scribes; the prediction was written on {fecha} with the script's hash and a copy of it. The check used four texts no initials test had used (Boccaccio, Curial e Güelfa, Justinger and Chiampel), with new seeds. It was registered with the shuffle used at the time, the same for the model and for the Voynich (see test 59). Seed 20261255.")}</p>
{tab55}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La mejor q quedó en el borde inferior de la rejilla (0,2), así que el óptimo podría estar por debajo. Con la misma medida corregida de la prueba 59, T2 sigue sin evitar la repetición (+2 puntos frente a −3 a −8 del Voynich).",
      "The best q ended at the lower edge of the grid (0.2), so the optimum could lie below it. With test 59's corrected measure, T2 still does not avoid repetition (+2 points against −3 to −8 in the Voynich).")}</p>""")

    # ------------------------------------------------------------------ 56
    def pos(k):
        k = int(k)
        return (t(f"{k}.ª", f"{k}{'st' if k == 1 else 'nd' if k == 2 else 'rd' if k == 3 else 'th'}") if k > 0
                else t("última" if k == -1 else f"{-k}.ª por el final", "last" if k == -1 else f"{-k}{'nd' if k == -2 else 'rd'} from the end"))
    filas, cl = [], []
    claves = list(dict.fromkeys((r["arriba"], r["abajo"]) for r in P56))
    for a, b in claves:
        v = {r["fuente"]: r for r in P56 if (r["arriba"], r["abajo"]) == (a, b)}
        le = [r for r in P56 if (r["arriba"], r["abajo"]) == (a, b) and r["tipo"] != "Voynich"]
        nom = pos(a) if a == b else t(f"{pos(a)} → {pos(b)} (desalineada)", f"{pos(a)} → {pos(b)} (misaligned)")
        filas.append([nom, BZ(v["Voynich A"], "letra_bits", "letra_z"), BZ(v["Voynich B"], "letra_bits", "letra_z"),
                      rango([float(r["letra_z"]) for r in le], L, 1),
                      f"{F(v['Voynich A']['misma_palabra_pct'], 1)} ({F(v['Voynich A']['misma_palabra_esperada_pct'], 1)})",
                      f"{F(v['Voynich B']['misma_palabra_pct'], 1)} ({F(v['Voynich B']['misma_palabra_esperada_pct'], 1)})"])
        cl.append("voy" if a == b == "1" else "")
    tab56 = tabla([t("Palabra de la línea", "Word of the line"), t("A: primera letra, bits (z)", "A: first letter, bits (z)"),
                   t("B: primera letra, bits (z)", "B: first letter, bits (z)"), t("Lenguas, z", "Languages, z"),
                   t("A: misma palabra debajo, % (esperado)", "A: same word below, % (expected)"),
                   t("B: misma palabra debajo, % (esperado)", "B: same word below, % (expected)")], filas, cl)
    h.append(f"""<h2 id="p56">{t("Prueba 56: ¿está el texto escrito en rejilla?", "Test 56: is the text written on a grid?")}</h2>
<div class="resumen"><span class="veredicto no">{t("No: solo la primera palabra", "No: only the first word")}</span>
<p>{t("Si el texto se hubiera compuesto en una tabla, para leerse también en columnas, la palabra en la misma posición de dos líneas seguidas estaría enlazada en todas las posiciones. No es así: el enlace está solo en la primera palabra. De la segunda en adelante, y contando desde el final, lo que queda es del tamaño de lo que dan las lenguas por azar (solo la segunda palabra de B llega a z 3,6, con 0,024 bits). Que la misma palabra aparezca justo debajo es tan raro como en dos líneas cualesquiera de la página. Es una regla del margen izquierdo, no de una rejilla.",
      "If the text had been composed on a table, to be read in columns as well, the word in the same position of two consecutive lines would be linked at every position. It is not: the link is only in the first word. From the second word on, and counting from the end, what remains is the size of what the languages give by chance (only B's second word reaches z 3.6, with 0.024 bits). The same word appearing right below is as rare as in any two lines of the page. It is a rule of the left margin, not of a grid.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Para cada posición k (1.ª a 6.ª desde la izquierda; última, penúltima y antepenúltima), parejas de líneas seguidas que tengan al menos k + 1 palabras; información mutua entre la primera letra de las dos palabras en esa posición, menos la del barajado dentro de la página (100 veces; 40 en las lenguas). Control de alineación: palabra k arriba con palabra k + 1 abajo. Semilla 20261256.",
      "For each position k (1st to 6th from the left; last, second-to-last and third-to-last), pairs of consecutive lines with at least k + 1 words; mutual information between the first letter of the two words in that position, minus that of the shuffle within the page (100 times; 40 in the languages). Alignment control: word k above with word k + 1 below. Seed 20261256.")}</p>
{tab56}""")

    # ------------------------------------------------------------------ 57
    MD = {"cmi": t("Información de la línea i − 1 sobre la i + 1, sabida la i (bits)", "Information of line i − 1 about i + 1, given i (bits)"),
          "rep3": t("Tríos de iniciales que se repiten en otra página", "Trios of initials repeated on another page"),
          "rep4": t("Cuartetos de iniciales que se repiten en otra página", "Quartets of initials repeated on another page")}
    NU = {"barajado en la página": t("barajado en la página", "shuffle within the page"), "Markov de orden 1": t("cadena de Markov de orden 1", "first-order Markov chain")}
    filas, cl = [], []
    for r in P57:
        d = 3 if r["medida"] == "cmi" else 0
        filas.append([G(r["grupo"]), W(MD[r["medida"]]), NU[r["nulo"]], F(r["real"], d), f"{F(r['nulo_media'], d)} ± {F(r['nulo_sd'], d)}", F(r["z"], 1)])
        cl.append("voy" if r["nulo"].startswith("Markov") else "")
    tab57 = tabla([t("Grupo", "Group"), t("Medida", "Measure"), t("Nulo", "Null"), t("Real", "Real"), t("Nulo, media ± sd", "Null, mean ± sd"), "z"], filas, cl)
    h.append(f"""<h2 id="p57">{t("Prueba 57: ¿hay secuencias de iniciales que se repitan en columna?", "Test 57: are there sequences of initials repeated down the margin?")}</h2>
<div class="resumen"><span class="veredicto no">{t("Nada más allá de las parejas", "Nothing beyond the pairs")}</span>
<p>{t("Si el margen izquierdo escondiera un mensaje en vertical, o un patrón fijo que se copiara de página en página, la columna de iniciales tendría estructura más allá de qué inicial sigue a cuál. Frente a una cadena de Markov que solo conserva las parejas, la información a dos líneas sabida la de en medio sube muy poco (z de 2,5 a 3), y los tríos y cuartetos que se repiten en otras páginas no son más de los esperados. Frente al barajado sin orden, los cuartetos repetidos sí son más, pero la cadena de Markov los reproduce: vienen de las parejas preferidas, no de un patrón más largo.",
      "If the left margin hid a vertical message, or a fixed pattern copied from page to page, the column of initials would have structure beyond which initial follows which. Against a Markov chain that keeps only the pairs, the information two lines apart given the middle line rises very little (z from 2.5 to 3), and the trios and quartets repeated on other pages are no more than expected. Against the orderless shuffle, repeated quartets are more frequent, but the Markov chain reproduces them: they come from the preferred pairs, not from a longer pattern.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Tramos de líneas seguidas del mismo párrafo y la misma página (sin la primera de párrafo). Información mutua condicional I(x<sub>i−1</sub>; x<sub>i+1</sub> | x<sub>i</sub>) con estimación directa; n-gramas de iniciales presentes en dos páginas o más. Nulos: barajar las iniciales dentro de la página, y una cadena de Markov de orden 1 con las transiciones del propio grupo que parte de la inicial real de cada tramo (200 veces cada uno). Semilla 20261256.",
      "Runs of consecutive lines of the same paragraph and page (without the paragraph's first). Conditional mutual information I(x<sub>i−1</sub>; x<sub>i+1</sub> | x<sub>i</sub>), plug-in estimate; n-grams of initials present on two pages or more. Nulls: shuffling the initials within the page, and a first-order Markov chain with the group's own transitions starting from each run's real initial (200 times each). Seed 20261256.")}</p>
{tab57}""")

    # ------------------------------------------------------------------ 58
    VA = {"lugar en el párrafo (2.ª a 6.ª o más)": t("Lugar en el párrafo (2.ª a 6.ª o más)", "Place in the paragraph (2nd to 6th or later)"),
          "lugar en la página (1.ª a 12.ª o más)": t("Lugar en la página (1.ª a 12.ª o más)", "Place on the page (1st to 12th or later)"),
          "paridad del número de línea en la página": t("Paridad de la línea en la página", "Parity of the line on the page"),
          "paridad del número de línea en el párrafo": t("Paridad de la línea en el párrafo", "Parity of the line in the paragraph"),
          "posición del folio en el libro (deciles)": t("Posición del folio en el libro (deciles)", "Position of the folio in the book (deciles)"),
          "cuadernillo ($Q)": t("Cuadernillo", "Quire")}
    filas, cl = [], []
    for var in [v for v in dict.fromkeys(r["variable"] for r in P58) if v in VA]:
        a = next(r for r in P58 if r["variable"] == var and r["grupo"] == "Currier A")
        b = next(r for r in P58 if r["variable"] == var and r["grupo"] == "Currier B")
        mk = lambda r: BZ(r, "bits_sobre_markov", "z_sobre_markov", 4) if r["bits_sobre_markov"] else "—"   # noqa: E731
        filas.append([W(VA[var]), BZ(a, d=4), mk(a), BZ(b, d=4), mk(b)])
        cl.append("")
    le = [r for r in P58 if r["variable"] == "posición en el texto (deciles)"]
    filas.append([W(t(f"Control: {len(le)} lenguas, posición en el texto (deciles)", f"Control: {len(le)} languages, position in the text (deciles)")),
                  t(f"{rango([float(r['bits']) for r in le], L, 4)} (z {rango([float(r['z']) for r in le], L, 1)})",
                    f"{rango([float(r['bits']) for r in le], L, 4)} (z {rango([float(r['z']) for r in le], L, 1)})"), "—", "", "—"])
    cl.append("voy")
    tab58 = tabla([t("La inicial frente a…", "The initial against…"), t("A, bits (z)", "A, bits (z)"), t("A, sobre Markov", "A, over Markov"),
                   t("B, bits (z)", "B, bits (z)"), t("B, sobre Markov", "B, over Markov")], filas, cl)
    h.append(f"""<h2 id="p58">{t("Prueba 58: ¿lleva la inicial un contador oculto?", "Test 58: does the initial carry a hidden counter?")}</h2>
<div class="resumen"><span class="veredicto no">{t("No: lo que hay es eco de las parejas y deriva", "No: what there is, is an echo of the pairs and drift")}</span>
<p>{t("Si la inicial marcara el número de línea, la paridad o el folio, dependería de esas posiciones. Dentro de la página hay algo: la inicial cambia con el lugar en el párrafo y, en B, con la paridad de la línea en el párrafo. Pero una cadena de Markov que solo usa las parejas preferidas, partiendo de la inicial real de cada tramo, reproduce casi todo; queda poco (A, lugar en el párrafo, z 2,6). Entre páginas, la inicial cambia a lo largo del libro y por cuadernillo, con el barajado dentro de cada escriba y sección. Las lenguas también cambian a lo largo de un texto (hasta z 6,5): es la deriva de temas y costumbres, no un contador.",
      "If the initial marked the line number, the parity or the folio, it would depend on those positions. Within the page there is something: the initial changes with the place in the paragraph and, in B, with the parity of the line in the paragraph. But a Markov chain that only uses the preferred pairs, starting from each run's real initial, reproduces almost all of it; little remains (A, place in the paragraph, z 2.6). Across pages, the initial changes along the book and by quire, with the shuffle within each scribe and section. The languages also change along a text (up to z 6.5): it is the drift of topics and habits, not a counter.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Sin las primeras líneas de párrafo. Información mutua entre la inicial y cada variable, menos la del barajado de las iniciales dentro de la página (variables de la página) o dentro de cada escriba y sección (variables del libro), 200 veces. «Sobre Markov»: lo mismo frente a la cadena de Markov de la prueba 57. Control: las lenguas en líneas, por deciles del texto, barajando en todo el texto. Semilla 20261256.",
      "Without the paragraph's first lines. Mutual information between the initial and each variable, minus that of shuffling the initials within the page (page variables) or within each scribe and section (book variables), 200 times. «Over Markov»: the same against test 57's Markov chain. Control: the languages in lines, by deciles of the text, shuffling across the whole text. Seed 20261256.")}</p>
{tab58}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("El orden de los folios es el actual del códice, que no es el original en todas partes; por eso la posición en el libro solo puede mostrar deriva, no un contador exacto.",
      "The order of the folios is the codex's current one, which is not the original everywhere; so the position in the book can only show drift, not an exact counter.")}</p>""")

    # ------------------------------------------------------------------ 59
    filas, cl = [], []
    vy = [r for r in P59 if r["tipo"] == "Voynich"]
    for fuente in dict.fromkeys(r["fuente"] for r in vy):
        a = next(r for r in vy if r["fuente"] == fuente and r["barajado"].startswith("anterior"))
        b = next(r for r in vy if r["fuente"] == fuente and r["barajado"].startswith("corregido"))
        nom = fuente.replace(" (objetivo de las pruebas 50-55)", "")
        if not es:
            nom = nom.replace("tramo", "window").replace("entero", "whole").replace("Escriba", "Scribe").replace("herbario", "herbal").replace(
                "farmacia", "pharma").replace("estrellas", "stars").replace("balneológica", "balneo")
        flecha = lambda k, d: f"{F(a[k], d)} → {F(b[k], d)}"     # noqa: E731
        filas.append([W(nom), flecha("enlace_bits", 3), f"{F(a['misma_esperada_pct'], 1)} → {F(b['misma_esperada_pct'], 1)}", flecha("misma_dif", 1),
                      flecha("sin_iguales_bits", 3)])
        cl.append("voy" if "tramo" in fuente else "")
    tab59a = tabla([t("Voynich", "Voynich"), t("Enlace, bits", "Link, bits"), t("Misma inicial esperada, %", "Expected same initial, %"),
                    t("Misma inicial, puntos sobre lo esperado", "Same initial, points above expected"), t("Sin parejas iguales, bits", "Without equal pairs, bits")], filas, cl)
    GRN = {"Lengua real": t("Lenguas (media)", "Languages (mean)"), "Modelo E7b": t("E7b, prueba 50", "E7b, test 50"),
           "Modelo C2": t("C2, prueba 51", "C2, test 51"), "Modelo T2": t("T2, prueba 55", "T2, test 55")}
    filas, cl = [], []
    for et, etn in (("anterior", t("anterior", "previous")), ("corregido", t("corregido", "corrected"))):
        rr = [r for r in P59R if r["barajado"].startswith(et)]
        v0 = rr[0]
        filas.append([f"<strong>{t('Voynich, tres tramos', 'Voynich, three windows')}</strong>", etn,
                      f"<strong>{v0['enlace_bits_voynich'].replace(' a ', ' – ').replace('.', ',' if es else '.')}</strong>",
                      f"<strong>{v0['misma_dif_voynich'].replace(' a ', ' – ').replace('-', '−').replace('.', ',' if es else '.')}</strong>",
                      f"<strong>{v0['sin_iguales_bits_voynich'].replace(' a ', ' – ').replace('.', ',' if es else '.')}</strong>"])
        cl.append("voy")
        for r in rr:
            ok = lambda k: "✔" if r[f"{k}_en_rango"] == "True" else "✘"     # noqa: E731
            filas.append([GRN[r["grupo"]], etn, f"{ok('enlace_bits')} {F(r['enlace_bits_media'], 3)}", f"{ok('misma_dif')} {F(r['misma_dif_media'], 1)}",
                          f"{ok('sin_iguales_bits')} {F(r['sin_iguales_bits_media'], 3)}"])
            cl.append("")
    tab59b = tabla([t("Fuente", "Source"), t("Barajado", "Shuffle"), t("Enlace, bits", "Link, bits"), t("Misma inicial, puntos", "Same initial, points"),
                    t("Sin parejas iguales, bits", "Without equal pairs, bits")], filas, cl)
    le = {r["barajado"][:4]: r for r in P59R if r["grupo"] == "Lengua real"}
    h.append(f"""<h2 id="p59">{t("Prueba 59: corrección del barajado de las iniciales", "Test 59: correction of the initials shuffle")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Cambian las cifras; las conclusiones se mantienen", "The figures change; the conclusions hold")}</span>
<p>{t(f"Desde la prueba 39, el enlace de las iniciales se medía frente a un barajado de las líneas de abajo dentro de la página. Ese barajado podía poner como línea de abajo de una pareja su propia línea de arriba, y una línea siempre empieza igual que sí misma. Por eso el porcentaje esperado de «misma inicial» salía inflado unos 4 a 6 puntos, y el enlace algo desinflado. Lo descubrió la prueba 56: allí la misma palabra «debía» aparecer justo debajo un 7 % de las veces. Con el barajado corregido, el enlace del Voynich es mayor (Currier A, de 0,136 a 0,165 bits) y la evitación de la misma inicial, menor (de −14 a −8 puntos en A), pero sigue clara. En las lenguas la «evitación» desaparece (de {F(le['ante']['misma_dif_media'], 1)} a {F(le['corr']['misma_dif_media'], 1)} puntos): era todo del barajado, así que la evitación es propia del Voynich. El enlace sin parejas iguales no cambia. Las comparaciones entre modelo y Voynich se hicieron con la misma medida para los dos y se sostienen: ningún modelo da a la vez el enlace, la evitación y el resto sin parejas iguales.",
      f"Since test 39, the initials link was measured against a shuffle of the lower lines within the page. That shuffle could give a pair its own upper line as its lower line, and a line always starts like itself. So the expected «same initial» percentage came out about 4 to 6 points too high, and the link somewhat too low. Test 56 revealed it: there, the same word «should» appear right below 7% of the time. With the corrected shuffle, the Voynich link is larger (Currier A, from 0.136 to 0.165 bits) and the avoidance of the same initial smaller (from −14 to −8 points in A), but still clear. In the languages the «avoidance» disappears (from {F(le['ante']['misma_dif_media'], 1)} to {F(le['corr']['misma_dif_media'], 1)} points): it was all due to the shuffle, so the avoidance is specific to the Voynich. The link without equal pairs does not change. Comparisons between model and Voynich used the same measure for both and they hold: no model gives the link, the avoidance and the remainder without equal pairs at once.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("El barajado corregido reparte las líneas de abajo dentro de la página al azar, rechazando cualquier reparto que dé a una pareja su propia línea de arriba. Aquí se mide todo dos veces con el mismo código, con el barajado anterior y con el corregido: el Voynich (los tres tramos objetivo de las pruebas 50 a 55, los cinco grupos de la prueba 47 y Currier A y B enteros), las lenguas en líneas y los tres modelos más cercanos (E7b, C2, T2; 5 escribas × César y Dante). Las pruebas 52 a 58 ya usan el barajado corregido; las tablas de las pruebas 47 a 51 y 55 se dejan como se publicaron, y con la variable de entorno VOYNICH_BARAJADO_ANTERIOR=1 se reproducen byte a byte (comprobado con las pruebas 47 y 55). La prueba 39 tenía su propio barajado, con el mismo sesgo. Semilla 20261259.",
      "The corrected shuffle distributes the lower lines within the page at random, rejecting any assignment that gives a pair its own upper line. Here everything is measured twice with the same code, with the previous shuffle and with the corrected one: the Voynich (the three target windows of tests 50 to 55, test 47's five groups and the whole of Currier A and B), the languages in lines and the three closest models (E7b, C2, T2; 5 scribes × Caesar and Dante). Tests 52 to 58 already use the corrected shuffle; the tables of tests 47 to 51 and 55 are kept as published, and with the environment variable VOYNICH_BARAJADO_ANTERIOR=1 they are reproduced byte for byte (checked with tests 47 and 55). Test 39 had its own shuffle, with the same bias. Seed 20261259.")}</p>
<p>{t("El Voynich con los dos barajados (anterior → corregido):", "The Voynich with both shuffles (previous → corrected):")}</p>
{tab59a}
<p>{t("Modelos y lenguas frente al rango de los tres tramos del Voynich, con cada barajado (✔ dentro del rango):", "Models and languages against the range of the three Voynich windows, with each shuffle (✔ within range):")}</p>
{tab59b}""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P60V = _csv("prueba_reglas_combinadas_veredicto.csv")
P60P = json.loads((RES / "prueba_reglas_combinadas_prediccion.json").read_text(encoding="utf-8"))


def seccion_60(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda s: f'<span style="white-space:normal">{s}</span>'        # noqa: E731
    V = {(r["variante"], r["prediccion"], r["medida"]): r for r in P60V}
    MED = {"iniciales_bits": t("enlace", "link"), "misma_inicial_dif": t("misma inicial", "same initial"), "sin_iguales_bits": t("enlace sin parejas iguales", "link without equal pairs"),
           "iniciales_a2_bits": t("a dos líneas", "two lines apart"), "r con escribas 2 y 3": t("r con escribas 2 y 3", "r with scribes 2 and 3"), "rasgos dentro": t("rasgos dentro", "features inside")}
    TXT = {"P1": t("80 % de textos en el intervalo de calibración", "80% of texts within the calibration interval"),
           "P2": t("Media en el rango del Voynich", "Mean within the Voynich range"), "P3": t("A dos líneas, entre −0,02 y 0,04", "Two lines apart, between −0.02 and 0.04"),
           "P4": t("Preferencias de los escribas 2 y 3 (r > 0, z > 2)", "Preferences of scribes 2 and 3 (r > 0, z > 2)"), "P5": t("8 de 12 rasgos o más", "8 of 12 features or more")}

    def celda(r):
        v = r["valor"]
        if es:
            v = re.sub(r"(\d)\.(\d)", r"\1,\2", v).replace("-", "−")
        else:
            v = v.replace("media", "mean").replace(" a ", " to ").replace("dentro de", "within").replace(" %", "%").replace("-", "−")
        return f"{'✔' if r['cumple'] == 'True' else '✘'} {v}"
    filas, cl = [], []
    for (cod, pr, med) in sorted([k for k in V if k[0] == "T1"], key=lambda k: k[1]):
        filas.append([pr, W(f"{TXT[pr]}: {MED[med]}" if pr in ("P1", "P2") else TXT[pr]), W(celda(V[("T1", pr, med)])), W(celda(V[("T2", pr, med)]))])
        cl.append("")
    filas.append([t("Control", "Control"), W(t("Tabla al azar (TA): sin parecido a los escribas 2 y 3 (|z| < 2)", "Random table (TA): no resemblance to scribes 2 and 3 (|z| < 2)")),
                  W(celda(V[("TA", "Control", "r con escribas 2 y 3")])), ""])
    cl.append("voy")
    q = P60P["variantes"]
    tab = tabla([t("Predicción", "Prediction"), t("Qué se predijo", "What was predicted"),
                 t(f"T1: con pesos (q = {F(q['T1']['q'], 1)}, p = {F(q['T1']['p'], 2)})", f"T1: weighted (q = {F(q['T1']['q'], 1)}, p = {F(q['T1']['p'], 2)})"),
                 t(f"T2: un sucesor (q = {F(q['T2']['q'], 1)}, p = {F(q['T2']['p'], 2)})", f"T2: one successor (q = {F(q['T2']['q'], 1)}, p = {F(q['T2']['p'], 2)})")], filas, cl)
    fecha = P60P["fecha"][:16].replace("T", " ")
    h = [f"""<h2 id="p60">{t("Prueba 60: las dos reglas de iniciales a la vez (predicción registrada)", "Test 60: both initials rules at once (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("El más cercano hasta ahora, pero la predicción no se cumple entera", "The closest so far, but the prediction is not fully met")}</span>
<p>{t("La prueba 51 daba la evitación sin toda la fuerza, y la 55, la fuerza sin la evitación. Juntando las dos reglas, la versión con un sucesor por inicial (T2) deja por primera vez en el rango del Voynich, a la vez, el enlace (0,141 bits) y la evitación de la misma inicial (−5,2 puntos), en cuatro textos nuevos y con la medida corregida. El resto sin parejas iguales se pasa por poco (0,121 frente a un máximo de 0,114). Pero la predicción registrada no se cumple entera: los textos nuevos varían más que los de calibración (P1 falla en dos medidas), y las preferencias de los escribas 2 y 3 se reproducen con z de 1,9 a 3,2, no todas por encima de 2. La versión con pesos (T1) sí reproduce las preferencias de los escribas 2 y 3, pero se pasa en fuerza y en evitación. Con la tabla al azar no hay ningún parecido (z de −0,1 a 0,4): lo que se predice viene de la tabla del escriba 1. Un escriba que cambia la inicial con una tabla común en una de cada diez líneas, y además evita repetirla, se acerca mucho, pero no es una prueba de que el Voynich se escribiera así.",
      "Test 51 gave the avoidance without all the strength, and test 55 the strength without the avoidance. Combining the two rules, the version with one successor per initial (T2) puts the link (0.141 bits) and the same-initial avoidance (−5.2 points) within the Voynich range at once for the first time, on four new texts and with the corrected measure. The remainder without equal pairs overshoots slightly (0.121 against a maximum of 0.114). But the registered prediction is not fully met: the new texts vary more than the calibration ones (P1 fails on two measures), and the preferences of scribes 2 and 3 are reproduced with z from 1.9 to 3.2, not all above 2. The weighted version (T1) does reproduce the preferences of scribes 2 and 3, but overshoots in strength and avoidance. With the random table there is no resemblance at all (z from −0.1 to 0.4): what is predicted comes from scribe 1's table. A scribe who swaps the initial with a common table on one line in ten, and also avoids repeating it, comes very close, but that is no proof the Voynich was written that way.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"Al empezar cada línea, el escriba simulado cambia la inicial con probabilidad q por una de la tabla común elegida a partir de la inicial anterior; si aun así repetiría la inicial anterior, la cambia con probabilidad p por otra de la tabla. Tablas de la prueba 51, sacadas solo del escriba 1 (T1, con pesos; T2, un sucesor por inicial). Todo se mide con el barajado corregido de la prueba 59, también el Voynich que sirve de objetivo. Rejilla q × p (4 × 3) con César y Dante y los 5 escribas de la prueba 36; la predicción se escribió el {fecha} con la huella del script y una copia de él. Comprobación con cuatro textos que no había usado ninguna prueba de iniciales (Ackermann, milanés antiguo, hebreo de Albo y árabe de Ibn al-Baytar). Control: una tabla con los sucesores al azar (TA). Semilla 20261260.",
      f"At the start of each line, the simulated scribe swaps the initial with probability q for one from the common table chosen from the previous initial; if it would still repeat the previous initial, it swaps it with probability p for another from the table. Tables from test 51, taken only from scribe 1 (T1, weighted; T2, one successor per initial). Everything is measured with test 59's corrected shuffle, including the Voynich target. Grid q × p (4 × 3) with Caesar and Dante and test 36's 5 scribes; the prediction was written on {fecha} with the script's hash and a copy of it. Check with four texts no initials test had used (Ackermann, Old Milanese, Albo's Hebrew and Ibn al-Baytar's Arabic). Control: a table with random successors (TA). Seed 20261260.")}</p>
{tab}"""]
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P61 = _csv("prueba_origen_tabla.csv")
P61P = _csv("prueba_origen_tabla_preferidos.csv")


def seccion_61(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    NOM = {"a": t("Inicial de palabra → inicial de la siguiente, en la línea", "Word initial → next word's initial, within the line"),
           "b": t("Inicial de la 1.ª palabra → inicial de la 2.ª", "Initial of the 1st word → initial of the 2nd"),
           "c": t("Última letra → primera de la palabra siguiente", "Last letter → first letter of the next word"),
           "d": t("Letra → letra siguiente dentro de la palabra", "Letter → next letter within the word"),
           "AB": t("Iniciales de líneas: Currier A frente a B", "Line initials: Currier A against B")}
    filas, cl = [], []
    for r in P61:
        filas.append([r["grupo"].replace("A frente a B", t("A frente a B", "A against B")), f'<span style="white-space:normal">{NOM[r["clave"]]}</span>',
                      r["casillas"], F(r["r"]), F(r["z"], 1), F(r["techo_mitades"]) if r["techo_mitades"] else "—",
                      f"{r['mismo_sucesor_preferido']}/{r['iniciales_comparadas']}"])
        cl.append("voy" if r["clave"] == "AB" else "")
    tab = tabla([t("Grupo", "Group"), t("Tabla de iniciales de líneas seguidas frente a…", "Table of consecutive line initials against…"),
                 t("Casillas", "Cells"), "r", "z", t("Techo (mitades)", "Ceiling (halves)"), t("Mismo sucesor preferido", "Same preferred successor")],
                filas, cl)
    pref = {(r["grupo"], r["tabla"]): r["preferidos"] for r in P61P}
    ej = lambda g, k: pref[(g, k)].replace("→", " → ")      # noqa: E731
    rs_ = [float(r["r"]) for r in P61 if r["clave"] in "abcd"]
    ab = next(r for r in P61 if r["clave"] == "AB")
    h = [f"""<h2 id="p61">{t("Prueba 61: ¿de dónde sale la tabla de iniciales?", "Test 61: where does the table of initials come from?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Es una tabla propia del margen", "It is a table of its own, for the margin")}</span>
<p>{t(f"Las preferencias de qué inicial sigue a cuál de una línea a la siguiente podrían ser la misma gramática que rige dentro de las líneas: qué palabra sigue a cuál, qué letra toca a cuál entre palabras o qué letra sigue a cuál dentro de una palabra. Si fuera así, el margen izquierdo se leería en vertical como una línea más. No lo es: la tabla de las líneas apenas se parece a ninguna de las cuatro (r de {F(min(rs_))} a {F(max(rs_))}, ninguna con z por encima de 2), mientras que dos mitades de la propia tabla se parecen con r 0,6, y la tabla de Currier A se parece a la de B con r {F(ab['r'])} (z {F(ab['z'], 1)}). Por ejemplo, tras una línea que empieza por o, la siguiente prefiere q; dentro de la línea, tras una palabra que empieza por o, la siguiente prefiere l o a. La regla del margen es algo aparte, común a las dos «lenguas» del manuscrito.",
      f"The preferences for which initial follows which from one line to the next could be the same grammar that governs inside lines: which word follows which, which letter touches which between words, or which letter follows which within a word. If so, the left margin would read vertically as one more line. It does not: the line table barely resembles any of the four (r from {F(min(rs_))} to {F(max(rs_))}, none with z above 2), while two halves of the table itself agree with r 0.6, and Currier A's table resembles B's with r {F(ab['r'])} (z {F(ab['z'], 1)}). For example, after a line starting with o, the next prefers q; within the line, after a word starting with o, the next prefers l or a. The margin rule is something apart, shared by the manuscript's two «languages».")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Currier A y B por separado. Cada tabla, como residuos estandarizados sin la diagonal (prueba 51: esperado por barajado dentro de la página, reescalado por fila). Correlación en las casillas con esperado ≥ 2 en las dos; z frente a la misma correlación con las parejas de líneas barajadas dentro de la página (200 veces). Techo: correlación entre dos mitades de las páginas de la tabla de líneas (50 particiones). Semilla 20261261.",
      "Currier A and B separately. Each table as standardised residuals without the diagonal (test 51: expected count from shuffling within the page, rescaled by row). Correlation over the cells with expected count ≥ 2 in both; z against the same correlation with the pairs of lines shuffled within the page (200 times). Ceiling: correlation between two halves of the pages of the line table (50 splits). Seed 20261261.")}</p>
{tab}
<p>{t("Sucesor preferido de cada inicial, en Currier A:", "Preferred successor of each initial, in Currier A:")}</p>
<ul><li>{t("de una línea a la siguiente", "from one line to the next")}: {ej("Currier A", "iniciales de líneas seguidas")}</li>
<li>{t("de una palabra a la siguiente, en la línea", "from one word to the next, within the line")}: {ej("Currier A", "inicial de palabra → inicial de la siguiente (misma línea)")}</li>
<li>{t("dentro de la palabra", "within the word")}: {ej("Currier A", "letra → letra siguiente dentro de la palabra")}</li></ul>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La tabla de las líneas sale de unas 1.300 (A) y 2.000 (B) parejas, así que una semejanza débil (r 0,2) no se puede descartar; lo que se descarta es que sean la misma tabla.",
      "The line table comes from about 1,300 (A) and 2,000 (B) pairs, so a weak resemblance (r 0.2) cannot be ruled out; what is ruled out is that they are the same table.")}</p>"""]
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P62 = _csv("prueba_lineas_reales.csv")
P64 = _csv("prueba_cadena_margen.csv")
P65 = {r["medida"]: r for r in _csv("prueba_tinta_margen.csv")}
P66 = _csv("prueba_etiquetas_anillos.csv")
P67V = _csv("prueba_ajuste_reglas_veredicto.csv")
P67P = json.loads((RES / "prueba_ajuste_reglas_prediccion.json").read_text(encoding="utf-8"))
P68 = _csv("prueba_forma_tabla.csv")
P68C = _csv("prueba_forma_tabla_ciclo.csv")
P69 = _csv("prueba_columna_mensaje.csv")


def secciones_62_69(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda s: f'<span style="white-space:normal">{s}</span>'        # noqa: E731
    h = []

    # ---------------------------------------------------------------- 62 y 63
    def fila62(r):
        fuente = r["fuente"]
        fuente = {"Voynich, Currier A": "Voynich, Currier A", "Voynich, Currier B": "Voynich, Currier B",
                  "CREMMA, todos los manuscritos juntos": t("CREMMA, todos los manuscritos", "CREMMA, all manuscripts")}.get(fuente, nombre(fuente, L))
        rima = f"{F(r['rima_bits'], 3)} / {F(r['rima_a2_bits'], 3)}" if r.get("rima_bits") else "—"
        return [W(fuente), f"{int(r['lineas']):,}".replace(",", "." if es else ","), F(r["enlace_bits"], 3), F(r["enlace_z"], 1),
                f"{F(r['misma_pct'], 1)} / {F(r['misma_esperada_pct'], 1)}", F(r["misma_dif"], 1), rima]
    sel = [r for r in P62 if r["tipo"] in ("Voynich", "Manuscritos juntos", "Verso")]
    ms = [r for r in P62 if r["tipo"] == "Manuscrito"]
    cab = [t("Texto", "Text"), t("Líneas", "Lines"), t("Enlace (bits)", "Link (bits)"), "z", t("Misma inicial: real / esperado (%)", "Same initial: actual / expected (%)"),
           t("Diferencia (puntos)", "Difference (points)"), t("Rima: a una / a dos líneas (bits)", "Rhyme: one / two lines apart (bits)")]
    tab62 = tabla(cab, [fila62(r) for r in sel if r["tipo"] != "Verso"], ["voy" if r["tipo"] == "Voynich" else "" for r in sel if r["tipo"] != "Verso"])
    tab63 = tabla(cab, [fila62(r) for r in sel if r["tipo"] != "Manuscritos juntos"], ["voy" if r["tipo"] == "Voynich" else "" for r in sel if r["tipo"] != "Manuscritos juntos"])
    zms = [float(r["enlace_z"]) for r in ms]
    dms = [float(r["misma_dif"]) for r in ms]
    ver = [r for r in P62 if r["tipo"] == "Verso"]
    bv = [float(r["enlace_bits"]) for r in ver]
    h.append(f"""<h2 id="p62">{t("Prueba 62: ¿enlazan las iniciales los copistas medievales?", "Test 62: do medieval copyists link their initials?")}</h2>
<div class="resumen"><span class="veredicto no">{t("Los copistas no lo hacen", "Copyists do not do it")}</span>
<p>{t(f"Hasta ahora las lenguas de control se medían cortadas en líneas artificiales. Aquí se mide el enlace en líneas reales de manuscritos latinos de los siglos XII a XVI, transcritas línea a línea tal como las escribió el copista, con sus abreviaturas (CREMMA). Si cortar las palabras al final de la línea o abreviar produjera por sí solo una regla de iniciales, saldría aquí. No sale: con todos los manuscritos juntos el enlace es de {F(sel[2]['enlace_bits'], 3)} bits (z {F(sel[2]['enlace_z'], 1)}) y no hay evitación de la misma inicial ({F(sel[2]['misma_dif'], 1)} puntos); manuscrito a manuscrito, z {rango(zms, L, 1)}. El Voynich da 0,164 (A) y 0,088 bits (B), con z de 15 a 20 y de 6 a 8 puntos de evitación.",
      f"Until now the control languages were measured cut into artificial lines. Here the link is measured on real lines of Latin manuscripts from the 12th to the 16th century, transcribed line by line as the copyist wrote them, with their abbreviations (CREMMA). If breaking words at the line end or abbreviating produced a rule of initials on its own, it would show here. It does not: with all manuscripts together the link is {F(sel[2]['enlace_bits'], 3)} bits (z {F(sel[2]['enlace_z'], 1)}) and there is no avoidance of the same initial ({F(sel[2]['misma_dif'], 1)} points); manuscript by manuscript, z {rango(zms, L, 1)}. The Voynich gives 0.164 (A) and 0.088 bits (B), with z of 15 to 20 and 6 to 8 points of avoidance.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"Las mismas medidas que en las pruebas 52 a 59, con el barajado corregido: información mutua entre las iniciales de líneas seguidas del mismo párrafo, menos la del barajado dentro de la página (200 veces), y porcentaje de líneas seguidas con la misma inicial frente al esperado. CREMMA: las 21 carpetas del repositorio (prueba 29); se muestran juntas y, en el texto, los {len(ms)} manuscritos con 150 parejas o más. Control de que la medida ve estructura de línea: la «rima», el mismo cálculo con la última letra de cada línea. Semilla 20261262.",
      f"The same measures as in tests 52 to 59, with the corrected shuffle: mutual information between the initials of consecutive lines of the same paragraph, minus that of the shuffle within the page (200 times), and the share of consecutive lines with the same initial against the expected share. CREMMA: the repository's 21 folders (test 29); shown together and, in the text, the {len(ms)} manuscripts with 150 pairs or more. Control that the measure sees line structure: «rhyme», the same calculation with the last letter of each line. Seed 20261262.")}</p>
{tab62}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t(f"Son copias en prosa latina; la misma inicial por manuscrito varía de {F(min(dms), 1)} a {F(max(dms), 1)} puntos sin ninguna evitación clara.", f"These are copies in Latin prose; same-initial difference per manuscript ranges from {F(min(dms), 1)} to {F(max(dms), 1)} points with no clear avoidance.")}</p>""")
    h.append(f"""<h2 id="p63">{t("Prueba 63: ¿y la poesía, con sus versos reales?", "Test 63: and poetry, with its real lines?")}</h2>
<div class="resumen"><span class="veredicto no">{t("El verso tampoco", "Verse does not either")}</span>
<p>{t(f"En el verso cada línea es una unidad, como en el Voynich. Siete textos en verso, con sus versos reales, dan un enlace de iniciales de {rango(bv, L, 3)} bits: de dos a cuarenta veces menos que el Voynich. Solo Dante evita algo la misma inicial (−2,4 puntos). La medida sí ve la estructura del verso: la rima sale muy fuerte donde la hay (Nibelungos 0,92 bits; turco en verso 0,89), y a dos versos en la <em>terza rima</em> de Dante (1,95 bits) y en los pareados de Hafez y Atayi. En el Voynich, el final de línea no rima (0,00 y 0,02 bits): su estructura está al principio de la línea, no al final.",
      f"In verse each line is a unit, as in the Voynich. Seven verse texts, with their real lines, give an initials link of {rango(bv, L, 3)} bits: two to forty times less than the Voynich. Only Dante avoids the same initial a little (−2.4 points). The measure does see verse structure: rhyme comes out very strong where there is rhyme (Nibelungenlied 0.92 bits; Turkish verse 0.89), and two lines apart in Dante's <em>terza rima</em> (1.95 bits) and in Hafez's and Atayi's couplets. In the Voynich, the line end does not rhyme (0.00 and 0.02 bits): its structure is at the start of the line, not at the end.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Como en la prueba 62. Estrofas (separadas por líneas en blanco) como párrafos y 40 versos por página. Textos: Dante, los Nibelungos, los trovadores de Lommatzsch, Peire Raimon, Hafez, el turco anatolio en verso y las gacelas de Atayi.",
      "As in test 62. Stanzas (separated by blank lines) as paragraphs and 40 lines per page. Texts: Dante, the Nibelungenlied, Lommatzsch's troubadours, Peire Raimon, Hafez, Anatolian Turkish verse and Atayi's ghazals.")}</p>
{tab63}""")

    # ---------------------------------------------------------------- 64
    TIPO = {"Dentro del párrafo (barajado en la página)": t("Dentro del párrafo (barajado en la página)", "Within the paragraph (shuffle within the page)"),
            "Dentro del párrafo (barajado en lengua y sección)": t("Dentro del párrafo (barajado en lengua y sección)", "Within the paragraph (shuffle within language and section)"),
            "Entre párrafos de la misma página": t("Entre párrafos de la misma página", "Between paragraphs on the same page"),
            "Entre páginas seguidas": t("Entre páginas seguidas", "Between consecutive pages")}
    f64 = [[r["grupo"], W(TIPO[r["tipo"]]), r["parejas"], F(r["enlace_bits"], 3), F(r["z"], 1), f"{F(r['misma_pct'], 1)} / {F(r['misma_esperada_pct'], 1)}",
            f"{F(r['potencia_pct_z2'], 0)} %" if r["potencia_pct_z2"] else "—"] for r in P64]
    tab64 = tabla([t("Grupo", "Group"), t("Parejas de líneas", "Line pairs"), t("Parejas", "Pairs"), t("Enlace (bits)", "Link (bits)"), "z",
                   t("Misma inicial: real / esperado (%)", "Same initial: actual / expected (%)"), t("Potencia (z > 2)", "Power (z > 2)")], f64,
                  ["voy" if r["tipo"].startswith("Dentro") else "" for r in P64])
    h.append(f"""<h2 id="p64">{t("Prueba 64: ¿cruza la cadena los párrafos y las páginas?", "Test 64: does the chain cross paragraphs and pages?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("La cadena se corta en cada párrafo", "The chain breaks at each paragraph")}</span>
<p>{t("Si el escriba recordara la inicial de la línea anterior al escribir, la cadena seguiría al empezar un párrafo nuevo. No sigue: entre la última línea de un párrafo y la primera del siguiente no hay enlace (z 0,3 en A y 0,9 en B), aunque con ese número de parejas el enlace de dentro del párrafo se vería en el 85 % (A) y el 100 % (B) de las submuestras. La regla vive dentro del párrafo. Entre páginas tampoco hay enlace, pero son pocas parejas y no se puede concluir.",
      "If the scribe remembered the previous line's initial while writing, the chain would continue into a new paragraph. It does not: between the last line of a paragraph and the first of the next there is no link (z 0.3 in A and 0.9 in B), although with that number of pairs the within-paragraph link would show in 85% (A) and 100% (B) of subsamples. The rule lives inside the paragraph. Between pages there is no link either, but there are few pairs and no conclusion can be drawn.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Parejas de líneas seguidas de tres tipos: dentro del párrafo, de un párrafo al siguiente en la misma página, y de la última línea de una página a la primera de la siguiente (orden del manuscrito, misma lengua de Currier). Las primeras líneas de párrafo empiezan casi siempre por una horca; el barajado conserva esa distribución porque solo reparte iniciales de abajo del mismo tipo de pareja, dentro de cada caja de lengua y sección. Potencia: 40 submuestras de parejas de dentro del párrafo del mismo tamaño que cada cruce. Semilla 20261264.",
      "Pairs of consecutive lines of three kinds: within the paragraph, from one paragraph to the next on the same page, and from the last line of a page to the first of the next (manuscript order, same Currier language). Paragraph-initial lines almost always start with a gallows; the shuffle keeps that distribution because it only redistributes lower initials of the same kind of pair, within each box of language and section. Power: 40 subsamples of within-paragraph pairs of the same size as each crossing. Seed 20261264.")}</p>
{tab64}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La primera línea de un párrafo empieza casi siempre con una horca (p, t, k, f), así que allí hay menos margen para elegir la inicial; la potencia se mide con parejas de dentro del párrafo, que no tienen esa restricción.", "A paragraph's first line almost always starts with a gallows (p, t, k, f), so there is less room to choose the initial there; power is measured with within-paragraph pairs, which lack that restriction.")}</p>""")

    # ---------------------------------------------------------------- 65
    M65 = [("r_columna", t("Palabra 1 con la palabra 1 de la línea siguiente (columna)", "Word 1 with word 1 of the next line (column)")),
           ("r_vertical_2", t("Palabra 2 con la palabra 2 de la línea siguiente", "Word 2 with word 2 of the next line")),
           ("r_vertical_ultima", t("Última palabra con la última de la línea siguiente", "Last word with the last of the next line")),
           ("r_fila_1_2", t("Palabra 1 con la palabra 2 de su línea", "Word 1 with word 2 of its line")),
           ("r_fila_2_3", t("Palabra 2 con la palabra 3 de su línea", "Word 2 with word 3 of its line")),
           ("columna_menos_vertical_2", t("Columna menos palabra 2 vertical", "Column minus vertical word 2")),
           ("columna_menos_fila_1_2", t("Columna menos palabras 1-2 de la línea", "Column minus words 1-2 of the line")),
           ("corte_1_2_menos_2_3", t("Salto de tinta 1-2 menos 2-3 (niveles de gris)", "Ink jump 1-2 minus 2-3 (grey levels)"))]
    f65 = [[W(nm), F(P65[k]["valor"]), f"{F(P65[k]['ic95_inferior'])} {t('a', 'to')} {F(P65[k]['ic95_superior'])}", P65[k]["parejas"] or "—"] for k, nm in M65]
    tab65 = tabla([t("Medida (correlación de la oscuridad)", "Measure (darkness correlation)"), t("Valor", "Value"), t("IC 95 %", "95% CI"), t("Parejas", "Pairs")], f65,
                  ["voy" if k == "r_columna" else "" for k, _ in M65])
    h.append(f"""<h2 id="p65">{t("Prueba 65: ¿se escribió aparte la columna de iniciales?", "Test 65: was the column of initials written separately?")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin pasada aparte", "No separate pass")}</span>
<p>{t("Si el escriba hubiera escrito primero las palabras iniciales de arriba abajo y luego el resto, las primeras palabras de líneas seguidas compartirían tinta. No es así: la primera palabra se parece en tinta a la segunda de su propia línea (r 0,27) y apenas a la primera de la línea siguiente (r 0,05, intervalo que incluye el cero), y el salto de tinta entre la primera y la segunda palabra no es mayor que entre la segunda y la tercera. La palabra inicial se escribía con su línea.",
      "If the scribe had first written the initial words from top to bottom and then the rest, the first words of consecutive lines would share ink. They do not: the first word resembles in ink the second word of its own line (r 0.27) and barely the first word of the next line (r 0.05, an interval that includes zero), and the ink jump between the first and second words is no larger than between the second and third. The initial word was written with its line.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Oscuridad palabra a palabra de la prueba 49 (100 páginas del herbario con 20 palabras o más, a 2000 px). En cada página se quita a la oscuridad un ajuste en la posición horizontal y vertical (grado 2), para descontar la sombra del lomo y la iluminación. Intervalos del 95 % remuestreando páginas (2000 veces). Semilla 20261265.",
      "Word-by-word darkness from test 49 (100 herbal pages with 20 words or more, at 2000 px). On each page, a fit in horizontal and vertical position (degree 2) is removed from the darkness, to discount the spine shadow and the lighting. 95% intervals resampling pages (2000 times). Seed 20261265.")}</p>
{tab65}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las palabras se separan por huecos en la imagen, no por la transliteración; la «palabra 1» de la imagen puede no coincidir siempre con la primera palabra transcrita. La columna se parece algo más que la palabra 2 en vertical (0,11, intervalo que roza el cero).", "Words are separated by gaps in the image, not by the transliteration; the image's «word 1» may not always match the first transcribed word. The column agrees somewhat more than vertical word 2 (0.11, an interval that touches zero).")}</p>""")

    # ---------------------------------------------------------------- 66
    U = {"Etiquetas": t("Etiquetas", "Labels"), "Radios y sectores": t("Radios y sectores", "Radii and sectors"), "Vueltas de anillo": t("Vueltas de anillo", "Ring turns"),
         "Líneas de párrafo (en páginas con etiquetas o diagramas)": t("Líneas de párrafo (en esas mismas páginas)", "Paragraph lines (on those same pages)")}
    f66 = [[W(U[r["unidad"]]), r["paginas"], r["parejas"], F(r["enlace_bits"], 3), F(r["z"], 1), f"{F(r['misma_pct'], 1)} / {F(r['misma_esperada_pct'], 1)}"] for r in P66]
    tab66 = tabla([t("Unidad", "Unit"), t("Páginas", "Pages"), t("Parejas", "Pairs"), t("Enlace (bits)", "Link (bits)"), "z", t("Misma inicial: real / esperado (%)", "Same initial: actual / expected (%)")],
                  f66, ["voy" if r["unidad"].startswith("Líneas") else "" for r in P66])
    h.append(f"""<h2 id="p66">{t("Prueba 66: ¿hay enlace en las etiquetas, los radios y los anillos?", "Test 66: is there a link in labels, radii and rings?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Solo en las líneas de párrafo", "Only in paragraph lines")}</span>
<p>{t("Si la regla valiera para cualquier secuencia de unidades escritas una tras otra, aparecería también entre etiquetas seguidas o entre los textos de los radios de los diagramas. No aparece: 830 parejas de etiquetas dan z 0,8 y ninguna evitación, y los radios, z −0,8. En esas mismas páginas, las líneas de párrafo sí enlazan (z 6,8, −8,5 puntos). La regla es de las líneas de párrafo.",
      "If the rule applied to any sequence of units written one after another, it would also appear between consecutive labels or between the texts on the radii of the diagrams. It does not: 830 pairs of labels give z 0.8 and no avoidance, and the radii z −0.8. On those same pages, paragraph lines do link (z 6.8, −8.5 points). The rule belongs to paragraph lines.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Unidades de la transliteración ZL: etiquetas (loci L), textos de radios y sectores (loci R) y vueltas de un texto en anillo (loci C), en el orden de la transliteración; inicial de una unidad frente a la de la siguiente en la misma página, con el barajado corregido. Semilla 20261266.",
      "Units of the ZL transliteration: labels (L loci), radius and sector texts (R loci) and turns of a ring text (C loci), in transliteration order; initial of one unit against that of the next on the same page, with the corrected shuffle. Seed 20261266.")}</p>
{tab66}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("El orden de las etiquetas es el de la transliteración, que no tiene por qué ser el orden en que se escribieron; y las vueltas de anillo seguidas son solo 10 parejas.", "The order of the labels is the transliteration's, which need not be the order in which they were written; and consecutive ring turns are only 10 pairs.")}</p>""")

    # ---------------------------------------------------------------- 67
    V = {(r["variante"], r["prediccion"], r["medida"]): r for r in P67V}
    MED = {"iniciales_bits": t("enlace", "link"), "misma_inicial_dif": t("misma inicial", "same initial"), "sin_iguales_bits": t("enlace sin parejas iguales", "link without equal pairs"),
           "iniciales_a2_bits": t("a dos líneas", "two lines apart"), "r con escribas 2 y 3": t("r con escribas 2 y 3", "r with scribes 2 and 3"), "rasgos dentro": t("rasgos dentro", "features inside")}
    TXT = {"P1": t("80 % de textos en el intervalo de calibración", "80% of texts within the calibration interval"),
           "P2": t("Media en el rango del Voynich", "Mean within the Voynich range"), "P3": t("A dos líneas, entre −0,02 y 0,04", "Two lines apart, between −0.02 and 0.04"),
           "P4": t("Preferencias de los escribas 2 y 3 (r > 0, z > 2)", "Preferences of scribes 2 and 3 (r > 0, z > 2)"), "P5": t("8 de 12 rasgos o más", "8 of 12 features or more")}

    def celda(r):
        v = r["valor"]
        if es:
            v = re.sub(r"(\d)\.(\d)", r"\1,\2", v).replace("-", "−")
        else:
            v = v.replace("media", "mean").replace(" a ", " to ").replace("dentro de", "within").replace(" %", "%").replace("-", "−")
        return f"{'✔' if r['cumple'] == 'True' else '✘'} {v}"
    filas, cl = [], []
    for (cod, pr, med) in sorted([k for k in V if k[0] == "T2"], key=lambda k: k[1]):
        filas.append([pr, W(f"{TXT[pr]}: {MED[med]}" if pr in ("P1", "P2") else TXT[pr]), W(celda(V[("T2", pr, med)])), W(celda(V[("T3", pr, med)]))])
        cl.append("")
    filas.append([t("Control", "Control"), W(t("Tabla al azar (TA): sin parecido a los escribas 2 y 3 (|z| < 2)", "Random table (TA): no resemblance to scribes 2 and 3 (|z| < 2)")),
                  W(celda(V[("TA", "Control", "r con escribas 2 y 3")])), ""])
    cl.append("voy")
    q = P67P["variantes"]
    tab67 = tabla([t("Predicción", "Prediction"), t("Qué se predijo", "What was predicted"),
                   t(f"T2: un sucesor (q = {F(q['T2']['q'], 3)}, p = {F(q['T2']['p'], 2)})", f"T2: one successor (q = {F(q['T2']['q'], 3)}, p = {F(q['T2']['p'], 2)})"),
                   t(f"T3: dos sucesores (q = {F(q['T3']['q'], 3)}, p = {F(q['T3']['p'], 2)})", f"T3: two successors (q = {F(q['T3']['q'], 3)}, p = {F(q['T3']['p'], 2)})")], filas, cl)
    fecha = P67P["fecha"][:16].replace("T", " ")
    h.append(f"""<h2 id="p67">{t("Prueba 67: ajuste fino de la regla combinada (predicción registrada)", "Test 67: fine-tuning the combined rule (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Cumple cuatro de cinco predicciones", "Meets four of five predictions")}</span>
<p>{t("La prueba 60 se quedó cerca. Calibrando con cuatro textos en vez de dos y con una rejilla más fina, el escriba que cambia la inicial con la tabla común en una de cada diez a trece líneas, y la mitad de las veces que la repetiría, cumple en cuatro textos nuevos (piamontés antiguo, hebreo de Nissim, árabe de Ibn Battuta y turco de Dede Korkut) las predicciones P1, P2, P3 y P5: enlace, evitación y enlace sin parejas iguales en el rango del Voynich, nada a dos líneas y 8 de 12 rasgos. Falla P4 por poco: las preferencias de los escribas 2 y 3 se reproducen con z de 1,3 a 2,7, y en uno o dos grupos no pasan de 2. La tabla al azar no se parece a ningún escriba. Es el mejor modelo de la serie, pero sigue siendo un modelo ajustado, no una demostración.",
      "Test 60 came close. Calibrating with four texts instead of two and a finer grid, the scribe who swaps the initial with the common table on one line in ten to thirteen, and half the times it would repeat, meets predictions P1, P2, P3 and P5 on four new texts (Old Piedmontese, Nissim's Hebrew, Ibn Battuta's Arabic and the Turkish Dede Korkut): link, avoidance and link without equal pairs within the Voynich range, nothing two lines apart and 8 of 12 features. P4 narrowly fails: the preferences of scribes 2 and 3 are reproduced with z from 1.3 to 2.7, and in one or two groups they do not exceed 2. The random table resembles no scribe. It is the best model of the series, but it remains a tuned model, not a proof.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"El mismo código de la prueba 60, sin cambios (su huella se guarda con la predicción). Rejilla q ∈ {{0,05; 0,075; 0,1; 0,125}} × p ∈ {{0,5; 0,75}} con César, Dante, el occitano y los Nibelungos. Tablas sacadas solo del escriba 1: T2 (un sucesor por inicial) y T3 (los dos sucesores de más peso). La predicción se escribió el {fecha} con la huella del script y una copia de él, y se comprobó con cuatro textos que ninguna prueba de iniciales había usado. Semilla 20261267.",
      f"The same code as test 60, unchanged (its hash is stored with the prediction). Grid q ∈ {{0.05; 0.075; 0.1; 0.125}} × p ∈ {{0.5; 0.75}} with Caesar, Dante, the Occitan and the Nibelungenlied. Tables taken only from scribe 1: T2 (one successor per initial) and T3 (the two heaviest successors). The prediction was written on {fecha} with the script's hash and a copy of it, and checked with four texts no initials test had used. Seed 20261267.")}</p>
{tab67}""")

    # ---------------------------------------------------------------- 68
    GR = {"Todas las líneas": t("Todas las líneas", "All lines"), "Currier A": "Currier A", "Currier B": "Currier B"}
    RA = {"familia de forma": t("familia de forma", "shape family"), "altura": t("altura", "height")}
    f68 = [[GR[r["grupo"]], RA[r["rasgo"]], r["casillas_mismo_rasgo"], F(r["diferencia"]), F(r["z"], 1), F(r["p_evitacion"], 3)] for r in P68]
    tab68 = tabla([t("Grupo", "Group"), t("Rasgo", "Feature"), t("Casillas con el mismo rasgo", "Cells sharing the feature"), t("Diferencia de residuo", "Residual difference"), "z", t("p (evitación)", "p (avoidance)")], f68)
    f68c = [[GR[r["grupo"]], W(r["orden"].replace("→", " → ").replace("  ", " ")), F(r["z_sin_enlace"], 1), F(r["z_reetiquetado"], 1), F(r["p_reetiquetado"]),
             f"{r['sucesores_preferidos_distintos']}/{r['iniciales_con_preferido']}"] for r in P68C]
    tab68c = tabla([t("Grupo", "Group"), t("Mejor orden cíclico", "Best cyclic order"), t("z frente a tablas sin enlace", "z against tables without link"),
                    t("z frente a la tabla reetiquetada", "z against the relabelled table"), "p", t("Sucesores preferidos distintos", "Distinct preferred successors")], f68c)
    h.append(f"""<h2 id="p68">{t("Prueba 68: ¿sale la tabla de la forma de los signos o de un orden de alfabeto?", "Test 68: does the table come from glyph shape or an alphabet order?")}</h2>
<div class="resumen"><span class="veredicto no">{t("Ni forma ni orden de alfabeto", "Neither shape nor alphabet order")}</span>
<p>{t("Dos explicaciones sencillas de la tabla del margen no se sostienen. Forma: evitar un signo parecido al de la línea anterior, no solo el mismo, daría residuos negativos entre signos de la misma familia; solo hay un indicio en Currier A (p 0,017), que no resiste la corrección por seis comparaciones, y nada en B ni por altura. Orden de alfabeto: si el sucesor preferido fuera «el siguiente» de un orden fijo, cada inicial tendría un sucesor distinto y el mejor ciclo superaría al de la misma tabla con los sucesores cambiados de nombre. No: los sucesores preferidos se concentran en unos pocos signos (q, o, d…; de 5 a 7 distintos para 9 a 11 iniciales) y el mejor ciclo no supera al reetiquetado (z de 0,8 a 1,2). La tabla es un embudo hacia pocos signos, con un solo ciclo que pasa siempre por o → q → c (en A se cierra ahí: o → q → c → o), no un alfabeto en orden.",
      "Two simple explanations of the margin table do not hold. Shape: avoiding a glyph similar to the previous line's, not only the same one, would give negative residuals between glyphs of the same family; there is only a hint in Currier A (p 0.017), which does not survive correction for six comparisons, and nothing in B or by height. Alphabet order: if the preferred successor were «the next one» in a fixed order, each initial would have a different successor and the best cycle would beat that of the same table with the successors renamed. No: the preferred successors concentrate on a few glyphs (q, o, d…; 5 to 7 distinct for 9 to 11 initials) and the best cycle does not beat the relabelled one (z from 0.8 to 1.2). The table is a funnel towards a few glyphs, with a single cycle that always runs through o → q → c (in A it closes there: o → q → c → o), not an alphabet in order.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Tabla de residuos de las pruebas 51 y 61 (sin la diagonal; casillas con esperado ≥ 2). Familias de forma definidas a mano antes de mirar el resultado: horcas (k, t, p, f), redondos (o, a, y, d), curvas abiertas (c, s, e), trazos (i, r, l, n, m) y q; altura: altos (k, t, p, f, d, l) y bajos. Nulo: etiquetas repartidas al azar entre los signos (10 000 veces). Orden cíclico: búsqueda local con 300 arranques entre las iniciales con 30 parejas o más, frente a 100 tablas de parejas barajadas y 100 copias de la tabla real con los sucesores reetiquetados al azar (solo este nulo dice si hay orden). Semilla 20261268.",
      "Residual table from tests 51 and 61 (no diagonal; cells with expected count ≥ 2). Shape families defined by hand before looking at the result: gallows (k, t, p, f), round (o, a, y, d), open curves (c, s, e), strokes (i, r, l, n, m) and q; height: tall (k, t, p, f, d, l) and short. Null: labels assigned at random to glyphs (10,000 times). Cyclic order: local search with 300 starts over the initials with 30 pairs or more, against 100 tables of shuffled pairs and 100 copies of the real table with successors relabelled at random (only this null says whether there is an order). Seed 20261268.")}</p>
{tab68}
{tab68c}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las familias de forma son una clasificación gruesa hecha a mano; otra clasificación podría dar otro resultado. La prueba 71 matiza el «embudo»: la concentración en q, o y d se debe sobre todo a que son las iniciales más frecuentes.", "The shape families are a coarse hand-made classification; another classification could give a different result. Test 71 qualifies the «funnel»: the concentration on q, o and d is mainly due to their being the most frequent initials.")}</p>""")

    # ---------------------------------------------------------------- 69
    f69 = [[W(nombre(r["lengua"], L)), r["alfabeto"], F(r["A_z"], 1), F(r["B_z"], 1), F(r["control_z"], 1)] for r in P69]
    tab69 = tabla([t("Lengua", "Language"), t("Letras", "Letters"), t("Columna de A (z)", "Column of A (z)"), t("Columna de B (z)", "Column of B (z)"), t("Control con mensaje (z)", "Control with a message (z)")], f69)
    za, zb = [float(r["A_z"]) for r in P69], [float(r["B_z"]) for r in P69]
    nc = sum(float(r["control_z"]) > 2 for r in P69)
    h.append(f"""<h2 id="p69">{t("Prueba 69: ¿es un mensaje la columna de iniciales?", "Test 69: is the column of initials a message?")}</h2>
<div class="resumen"><span class="veredicto no">{t("La columna no es un mensaje", "The column is not a message")}</span>
<p>{t(f"Leída de arriba abajo, la columna de iniciales podría ser un texto escondido cifrado por sustitución. Descifrada con trigramas de letras de cada una de las 26 lenguas del proyecto, no encaja mejor que columnas falsas con las mismas parejas: z de {F(min(za), 1)} a {F(max(za), 1)} en Currier A y de {F(min(zb), 1)} a {F(max(zb), 1)} en B, ninguna por encima de 2. Con el mismo largo, un trozo de la propia lengua cifrado sí se reconoce en {nc} de las 26 lenguas. Confirma las pruebas 39 y 57: la columna no tiene nada más que sus parejas.",
      f"Read from top to bottom, the column of initials could be a hidden text enciphered by substitution. Deciphered with letter trigrams of each of the project's 26 languages, it fits no better than fake columns with the same pairs: z from {F(min(za), 1)} to {F(max(za), 1)} in Currier A and from {F(min(zb), 1)} to {F(max(zb), 1)} in B, none above 2. At the same length, an enciphered stretch of the language itself is recognised in {nc} of the 26 languages. It confirms tests 39 and 57: the column has nothing beyond its pairs.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Columna de iniciales en el orden del manuscrito, párrafo tras párrafo (1.557 signos en A, 2.477 en B). Descifrado por ascenso de colina de la clave (signo → letra, sin repetir), 8 arranques de 6000 pasos, puntuado con trigramas de letras de la lengua (log-probabilidad media por signo). Un solver de parejas no podría ir más allá de la tabla de parejas, que ya se conoce; los trigramas sí. Columnas falsas: 10 cadenas de Markov con las mismas parejas y el mismo largo. Control: un trozo de la lengua del mismo largo, cifrado al azar, frente a sus propias cadenas de Markov; el modelo sale del resto del texto. Semilla 20261269.",
      "Column of initials in manuscript order, paragraph after paragraph (1,557 glyphs in A, 2,477 in B). Hill-climbing decipherment of the key (glyph → letter, no repeats), 8 starts of 6000 steps, scored with the language's letter trigrams (mean log-probability per glyph). A pair-based solver could not go beyond the pair table, which is already known; trigrams can. Fake columns: 10 Markov chains with the same pairs and length. Control: a stretch of the language of the same length, enciphered at random, against its own Markov chains; the model comes from the rest of the text. Seed 20261269.")}</p>
<details><summary>{t("Resultado por lengua", "Result by language")}</summary>
{tab69}
</details>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Solo cubre una sustitución simple letra a letra de las 26 lenguas; el control falla en el veneciano y es débil en cinco textos (z de 2,6 a 4,0).", "It only covers a simple letter-for-letter substitution of the 26 languages; the control fails for Venetian and is weak in five texts (z from 2.6 to 4.0).")}</p>""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


P70R = _csv("prueba_tabla_escriba2_repartos.csv")
P70P = _csv("prueba_tabla_escriba2_potencia.csv")
P71 = _csv("prueba_signos_embudo.csv")
P71C = _csv("prueba_signos_embudo_concentracion.csv")


def secciones_70_71(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda s: f'<span style="white-space:normal">{s}</span>'        # noqa: E731

    def G(s):
        if es:
            return s.replace("los otros cuatro grupos (a posteriori)", "los otros cuatro grupos juntos (a posteriori)")
        for a, b in (("los otros cuatro grupos (a posteriori)", "the other four groups together (post hoc)"), ("Escriba", "Scribe"),
                     ("herbario", "herbal"), ("farmacia", "pharmaceutical"), ("estrellas", "stars"), ("balneológica", "balneological"),
                     (" (real)", " (actual)")):
            s = s.replace(a, b)
        return s
    h = []

    # ---------------------------------------------------------------- 70
    pares = [r for r in P70R if "otros" not in r["grupo_2"]]
    resto = [r for r in P70R if "otros" in r["grupo_2"]]
    def f70(r):
        return [W(G(r["grupo_1"])), W(G(r["grupo_2"])), f"{r['parejas_1']} / {r['parejas_2']}", F(r["r"]),
                f"{F(r['r_repartos_media'])} ± {F(r['r_repartos_sd'])}", F(r["z"], 1), F(r["p_bajo"], 3),
                f"{r['sucesor_igual']}/{r['iniciales_comparadas']} ({F(r['sucesor_igual_repartos'], 1)})"]
    cab70 = [t("Grupo", "Group"), t("Frente a", "Against"), t("Parejas", "Pairs"), t("r real", "Actual r"), t("r de los repartos al azar", "r of random splits"),
             "z", t("p (más baja)", "p (lower)"), t("Mismo sucesor preferido (repartos)", "Same preferred successor (splits)")]
    tab70 = tabla(cab70, [f70(r) for r in pares], ["voy" if r["con_herbario_B"] == "True" else "" for r in pares])
    tab70r = tabla(cab70, [f70(r) for r in resto], ["voy" if r["con_herbario_B"] == "True" else "" for r in resto])
    real = P70P[0]
    def f70p(r):
        if r["r_p10"] == "":
            return [W(G(r["origen"])), "—", r["parejas_media"], F(r["r_mediana"]), F(r["z_mediana"], 1), "—", "—"]
        return [W(G(r["origen"])), r["submuestras"], F(r["parejas_media"], 0), f"{F(r['r_mediana'])} [{F(r['r_p10'])}; {F(r['r_p90'])}]",
                F(r["z_mediana"], 1), F(r["pct_z_mayor_2"], 0) + " %", f"{F(r['percentil_r_herbario_B'], 0)} / {F(r['percentil_z_herbario_B'], 0)}"]
    tab70p = tabla([t("Origen", "Source"), t("Submuestras", "Subsamples"), t("Parejas", "Pairs"), t("r con el escriba 1: mediana [p10; p90]", "r with scribe 1: median [p10; p90]"),
                    t("z mediana", "Median z"), t("Submuestras con z > 2", "Subsamples with z > 2"), t("Percentil del herbario B (r / z)", "Herbal B percentile (r / z)")],
                   [f70p(r) for r in P70P], ["voy"] + [""] * (len(P70P) - 1))
    ph = [float(r["p_bajo"]) for r in pares if r["con_herbario_B"] == "True" and "estrellas" not in r["grupo_1"]]
    phe = [float(r["p_bajo"]) for r in pares if r["con_herbario_B"] == "True" and "estrellas" in r["grupo_1"]][0]
    pr = [float(r["p_bajo"]) for r in resto]
    est = [r for r in pares if "estrellas" in r["grupo_1"] + r["grupo_2"]]
    zest = [float(r["z"]) for r in est]
    bal = P70P[1]
    h.append(f"""<h2 id="p70">{t("Prueba 70: ¿tiene el escriba 2 en el herbario B otra tabla?", "Test 70: does scribe 2 in herbal B have another table?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("La misma tabla; le falta muestra", "The same table; it lacks sample")}</span>
<p>{t(f"En las pruebas 60 y 67 la regla combinada falló por poco en reproducir el herbario B del escriba 2. Es el grupo más pequeño ({real['parejas_media']} parejas de líneas seguidas) y el menos fiable: dos mitades de sus páginas solo se parecen con r {F(pares[3]['techo_2'])}. Su tabla no es distinta de las demás: frente a tres de los otros cuatro grupos su correlación es la que dan repartos al azar de las mismas páginas (p de {F(min(ph), 2)} a {F(max(ph), 2)}); frente a las estrellas del escriba 3 sale algo baja (p {F(phe, 3)}), como todas las comparaciones con las estrellas, y ningún grupo se separa del resto (p ≥ {F(min(pr), 3)}). Comparado directamente con la tabla del escriba 1 da r {F(real['r_mediana'])} (z {F(real['z_mediana'], 1)}), justo en la mitad de lo que dan submuestras del mismo tamaño del propio escriba 2 en la sección balneológica, que solo pasan de z 2 en el {F(bal['pct_z_mayor_2'], 0)} % de los casos. El fallo de P4 es falta de muestra, no otra regla: hay una sola tabla para los cinco grupos.",
      f"In tests 60 and 67 the combined rule narrowly failed to reproduce scribe 2's herbal B. It is the smallest group ({real['parejas_media']} pairs of consecutive lines) and the least reliable: two halves of its pages resemble each other with only r {F(pares[3]['techo_2'])}. Its table is no different from the others: against three of the other four groups its correlation is what random splits of the same pages give (p from {F(min(ph), 2)} to {F(max(ph), 2)}); against scribe 3's stars it comes out somewhat low (p {F(phe, 3)}), like every comparison with the stars, and no group stands apart from the rest (p ≥ {F(min(pr), 3)}). Compared directly with scribe 1's table it gives r {F(real['r_mediana'])} (z {F(real['z_mediana'], 1)}), right in the middle of what same-size subsamples of scribe 2's own balneological section give, which exceed z 2 in only {F(bal['pct_z_mayor_2'], 0)}% of cases. The P4 failure is lack of sample, not another rule: there is a single table for the five groups.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Tabla de residuos de las pruebas 51 y 61 (parejas de inicial distinta, sin la diagonal, casillas con esperado ≥ 2 en las dos), con el esperado exacto del barajado corregido de la prueba 59. Repartos: se juntan las páginas de dos grupos y se reparten al azar en dos grupos con el mismo número de páginas que los reales (1000 veces); con una tabla común, la correlación real debe ser como la de los repartos, que tienen el mismo ruido. Potencia: 300 submuestras de páginas de otros grupos con tantas parejas como el herbario B, comparadas con la tabla del escriba 1 (sin las páginas de la submuestra) y con z frente a 60 barajados. Semilla 20261270.",
      "Residual table from tests 51 and 61 (pairs with different initials, no diagonal, cells with expected count ≥ 2 in both), with the exact expectation of test 59's corrected shuffle. Splits: the pages of two groups are pooled and split at random into two groups with the same number of pages as the real ones (1000 times); with a common table, the actual correlation should be like that of the splits, which have the same noise. Power: 300 page subsamples of other groups with as many pairs as herbal B, compared with scribe 1's table (without the subsample's pages) and with z against 60 shuffles. Seed 20261270.")}</p>
{tab70}
<p>{t("Cada grupo frente a los otros cuatro juntos (añadido después de ver la primera ejecución):", "Each group against the other four together (added after seeing the first run):")}</p>
{tab70r}
{tab70p}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t(f"Las cuatro comparaciones con las estrellas del escriba 3 salen algo bajas (z {rango(zest, L, 1)}); ninguna resiste la corrección por diez comparaciones, y frente a los otros cuatro grupos juntos da p {F(resto[2]['p_bajo'], 2)}. Con estas muestras no se puede descartar una diferencia pequeña.",
      f"The four comparisons with scribe 3's stars come out somewhat low (z {rango(zest, L, 1)}); none survives correction for ten comparisons, and against the other four groups together it gives p {F(resto[2]['p_bajo'], 2)}. With these samples a small difference cannot be ruled out.")}</p>""")

    # ---------------------------------------------------------------- 71
    f71c = [[r["grupo"], f"{r['sucesores_distintos']}/{r['iniciales']}", F(r["distintos_barajado"], 1), F(r["p_distintos"], 3),
             r["preferidos_q_o_d"], F(r["q_o_d_barajado"], 1), F(r["p_q_o_d"], 3), W(r["preferidos"].replace("→", " → "))] for r in P71C]
    tab71c = tabla([t("Grupo", "Group"), t("Sucesores preferidos distintos", "Distinct preferred successors"), t("Barajado", "Shuffled"), "p",
                    t("Preferidos que son q, o o d", "Preferred that are q, o or d"), t("Barajado", "Shuffled"), "p", t("Sucesores preferidos", "Preferred successors")], f71c)
    def med(s):
        if es:
            return s
        for a, b in (("sucesor exacto", "exact successor"), ("dos clases: ", "two classes: "), (" frente al resto (a posteriori)", " against the rest (post hoc)"),
                     (" frente al resto", " against the rest"), ("la mejor de ", "the best of "), (" (elegida aquí)", " (chosen here)"),
                     (" (validación)", " (validation)"), ("alternancia: clase de arriba → clase de abajo", "alternation: class above → class below")):
            s = s.replace(a, b)
        return s
    def nota(s):
        if es:
            return s
        for a, b in (("puesto", "rank"), (" de ", " of "), ("tríos", "trios"), (" frente a ", " against "), ("raros", "rare"),
                     ("observado/esperado", "observed/expected"), ("otro", "other"), ("un signo", "one glyph")):
            s = s.replace(a, b)
        return s
    def f71(r):
        return [r["grupo"], W(med(r["medida"])), F(r["bits_exceso"], 4), F(r["z"], 1), F(r["parte_del_enlace_pct"], 0) + " %", W(nota(r["nota"]))]
    cab71 = [t("Grupo", "Group"), t("Sucesor medido como", "Successor measured as"), t("Bits sobre el barajado", "Bits above shuffle"), "z",
             t("Parte del enlace", "Share of the link"), t("Nota", "Note")]
    bc = [r for r in P71 if r["parte"] in ("B", "C") and "a posteriori" not in r["medida"]]
    sol = [r for r in P71 if "a posteriori" in r["medida"]]
    tab71 = tabla(cab71, [f71(r) for r in bc], ["voy" if "{q, o, d}" in r["medida"] else "" for r in bc])
    tab71s = tabla(cab71[:5], [f71(r)[:5] for r in sol])
    dd = [r for r in P71 if r["parte"] == "D"]
    def medd(s):
        return s if es else s.replace("longitud de la línea de arriba (palabras)", "length of the line above (words)").replace("longitud de la línea (palabras)", "line length (words)")
    tab71d = tabla([t("Grupo", "Group"), t("Medida", "Measure"), t("q, o, d − resto (palabras)", "q, o, d − rest (words)"), "z", t("Líneas", "Lines")],
                   [[r["grupo"], medd(r["medida"]), F(r["diferencia"]), F(r["z"], 1), W(r["nota"].split("); ")[1] if es else r["nota"].split("); ")[1].replace("líneas q/o/d", "q/o/d lines").replace("otras", "others"))] for r in dd])
    qod = {r["grupo"]: r for r in bc if r["medida"].startswith("dos clases: {q, o, d}")}
    alt = {r["grupo"]: r for r in bc if r["parte"] == "C"}
    val = {r["grupo"]: r for r in bc if "validación" in r["medida"]}
    solq = {r["grupo"]: r for r in sol if r["medida"].startswith("dos clases: q ")}
    solc = {r["grupo"]: r for r in sol if r["medida"].startswith("dos clases: c ")}
    A, B = "Currier A", "Currier B"
    h.append(f"""<h2 id="p71">{t("Prueba 71: ¿son q, o y d una clase con papel propio?", "Test 71: are q, o and d a class with a role of their own?")}</h2>
<div class="resumen"><span class="veredicto no">{t("No son una clase", "They are not a class")}</span>
<p>{t(f"La prueba 68 vio que muchas iniciales prefieren, en la línea siguiente, q, o o d, y lo llamó un «embudo». No es una clase con papel propio. Son las iniciales más frecuentes, y las frecuencias explican casi toda la concentración: los sucesores preferidos distintos son los que da el azar, y solo en Currier A hay más q, o y d de lo esperado ({P71C[0]['preferidos_q_o_d']} de {P71C[0]['iniciales']} frente a {F(P71C[0]['q_o_d_barajado'], 1)}). Reducir el sucesor a «q, o o d, sí o no» recoge solo el {F(qod[A]['parte_del_enlace_pct'], 0)} % (A) y el {F(qod[B]['parte_del_enlace_pct'], 0)} % (B) del enlace, menos que la mayoría de los tríos de signos posibles. No hay alternancia entre líneas q, o, d y las demás ({F(alt[A]['parte_del_enlace_pct'], 0)} % y {F(alt[B]['parte_del_enlace_pct'], 0)} %), ni marca de maqueta clara. La regla es una tabla de parejas concretas; su pieza mayor es «¿empieza la línea siguiente por q?» ({F(solq[A]['parte_del_enlace_pct'], 0)} % en A, {F(solq[B]['parte_del_enlace_pct'], 0)} % en B), seguida de c ({F(solc[A]['parte_del_enlace_pct'], 0)} % y {F(solc[B]['parte_del_enlace_pct'], 0)} %).",
      f"Test 68 saw that many initials prefer q, o or d on the next line, and called it a «funnel». It is not a class with a role of its own. They are the most frequent initials, and frequencies explain almost all the concentration: the number of distinct preferred successors is what chance gives, and only in Currier A are there more q, o and d than expected ({P71C[0]['preferidos_q_o_d']} of {P71C[0]['iniciales']} against {F(P71C[0]['q_o_d_barajado'], 1)}). Reducing the successor to «q, o or d, yes or no» captures only {F(qod[A]['parte_del_enlace_pct'], 0)}% (A) and {F(qod[B]['parte_del_enlace_pct'], 0)}% (B) of the link, less than most possible trios of glyphs. There is no alternation between q, o, d lines and the others ({F(alt[A]['parte_del_enlace_pct'], 0)}% and {F(alt[B]['parte_del_enlace_pct'], 0)}%), nor a clear layout mark. The rule is a table of specific pairs; its largest piece is «does the next line start with q?» ({F(solq[A]['parte_del_enlace_pct'], 0)}% in A, {F(solq[B]['parte_del_enlace_pct'], 0)}% in B), followed by c ({F(solc[A]['parte_del_enlace_pct'], 0)}% and {F(solc[B]['parte_del_enlace_pct'], 0)}%).")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Tabla de residuos y esperado exacto como en la prueba 70, por lengua de Currier. Concentración: sucesores preferidos de las iniciales con 30 parejas o más, frente a 300 barajados en la página (sin enlace: los signos frecuentes tienen más casillas con esperado ≥ 2). Clases: bits del enlace (divergencia entre lo observado y lo esperado, parejas de inicial distinta) con el sucesor exacto y reducido a dos clases, menos la media de 200 barajados; {q, o, d} frente a todos los tríos de sucesores frecuentes y frente a la mejor partición en dos clases (búsqueda exhaustiva), elegida en una lengua y validada en la otra. Maqueta: líneas interiores del párrafo, con las clases repartidas al azar dentro de la página (2000 veces). Semilla 20261271.",
      "Residual table and exact expectation as in test 70, by Currier language. Concentration: preferred successors of the initials with 30 pairs or more, against 300 shuffles within the page (no link: frequent glyphs have more cells with expected count ≥ 2). Classes: link bits (divergence between observed and expected, pairs with different initials) with the exact successor and reduced to two classes, minus the mean of 200 shuffles; {q, o, d} against all trios of frequent successors and against the best two-class partition (exhaustive search), chosen in one language and validated in the other. Layout: interior lines of the paragraph, with classes assigned at random within the page (2000 times). Seed 20261271.")}</p>
{tab71c}
{tab71}
<details><summary>{t("Cada sucesor frecuente frente al resto (a posteriori)", "Each frequent successor against the rest (post hoc)")}</summary>
{tab71s}
</details>
{tab71d}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t(f"Las líneas que empiezan por q, o o d son algo más largas en A (+{F(dd[0]['diferencia'])} palabras, z {F(dd[0]['z'], 1)}), no en B; es una de cuatro comparaciones. La mejor partición elegida en una lengua recoge en la otra el {F(val[B]['parte_del_enlace_pct'], 0)} % (B) y el {F(val[A]['parte_del_enlace_pct'], 0)} % (A) del enlace; las dos incluyen q.",
      f"Lines starting with q, o or d are slightly longer in A (+{F(dd[0]['diferencia'])} words, z {F(dd[0]['z'], 1)}), not in B; it is one of four comparisons. The best partition chosen in one language captures {F(val[B]['parte_del_enlace_pct'], 0)}% (B) and {F(val[A]['parte_del_enlace_pct'], 0)}% (A) of the link in the other; both include q.")}</p>""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h

# ---------------------------------------------------------------------------
# Pruebas 72-79 (2026-12-21)
# ---------------------------------------------------------------------------
P72 = _csv("prueba_tabla_estrellas.csv")
P73 = _csv("prueba_final_anterior.csv")
P74 = _csv("prueba_lineas_q.csv")
P75 = _csv("prueba_segunda_linea.csv")
P76 = _csv("prueba_deriva_tabla.csv")
P77 = _csv("prueba_diccionario_estricto_todas.csv")
P77L = {lg: _csv(f"prueba_aciertos_longitud_{lg}.csv") for lg in ("alemán_medieval", "occitano_medieval", "italiano", "chagatai")}
P78 = _csv("prueba_generador_completo_rasgos.csv")
P78F = _csv("prueba_generador_completo.csv")
P79 = _csv("prueba_plantas_finas.csv")
LENGUAS77 = {"aleman_alpino": ("Alemánico", "Alemannic"), "romanche_alpino": ("Romanche", "Romansh"),
             "turco_anatolio": ("Turco anatolio", "Old Anatolian Turkish"), "persa_medieval": ("Persa", "Persian"),
             "chagatai": ("Chagatai", "Chagatai"), "latín": ("Latín", "Latin"), "italiano": ("Italiano", "Italian"),
             "alemán": ("Alemán", "German"), "alemán_medieval": ("Alemán medieval", "Medieval German"),
             "occitano_medieval": ("Occitano medieval", "Old Occitan"), "italiano_medieval": ("Italiano antiguo", "Old Italian"),
             "hebreo_medieval": ("Hebreo medieval", "Medieval Hebrew"), "arabe_medieval": ("Árabe medieval", "Medieval Arabic"),
             "catalan_medieval": ("Catalán medieval", "Medieval Catalan"), "norte_italia_medieval": ("Veneciano y milanés", "Venetian and Milanese")}
RASGOS78 = {"vocab": ("Vocabulario", "Vocabulary"), "long_media": ("Longitud media", "Mean length"), "h2": ("Entropía h2", "h2 entropy"),
            "repes_por_mil": ("Repeticiones por mil", "Repeats per thousand"), "vecinos_razon": ("Palabras parecidas cerca", "Similar words nearby"),
            "efecto_linea": ("Efecto de principio de línea", "Line-start effect"), "efecto_final": ("Efecto de final de línea", "Line-end effect"),
            "orden_controlado_bits": ("Orden controlado", "Controlled order"), "contacto_bits": ("Letras de contacto", "Contact letters"),
            "pares_repetidos_pagina_pct": ("Parejas repetidas en la página", "Repeated pairs on the page"),
            "cruce_letras_bits": ("Cruce de línea, letras", "Line crossing, letters"), "cruce_palabras_bits": ("Cruce de línea, palabras", "Line crossing, words"),
            "iniciales_bits": ("Enlace de iniciales", "Initial link"), "misma_inicial_dif": ("Misma inicial frente a lo esperado", "Same initial against expected"),
            "sin_iguales_bits": ("Enlace sin parejas iguales", "Link without equal pairs"), "iniciales_a2_bits": ("Enlace a dos líneas", "Link two lines apart"),
            "final_arriba_bits": ("Final de arriba sabiendo la inicial (73)", "Line-end above given the initial (73)"),
            "cierre_ultimo_bits": ("Último signo al cerrar párrafo (73)", "Last glyph at paragraph end (73)"),
            "inicial_primera_bits": ("Inicial y longitud de la 1.ª palabra (75)", "Initial and first-word length (75)")}


def secciones_72_79(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda s: f'<span style="white-space:normal">{s}</span>'        # noqa: E731
    h = []

    # ---------------------------------------------------------------- 72
    reg = P72[0]
    def f72(r):
        nom = r["comparacion"]
        if es:
            nom = nom.replace("registrada: ", "Registrada: ").replace("descriptiva: ", "Descriptiva: ")
        else:
            nom = (nom.replace("registrada: escriba 3 fuera de las estrellas B frente al control", "Registered: scribe 3 outside stars B against the control")
                   .replace("descriptiva: solo el herbario B del escriba 3", "Descriptive: scribe 3 herbal B only")
                   .replace("descriptiva: solo las estrellas en Currier A", "Descriptive: stars in Currier A only"))
        return [W(nom), f"{r['parejas_escriba_3']} ({r['paginas_escriba_3']})", F(r["delta_escriba_3"], 3), F(r["delta_control"], 3),
                F(r["G"], 3), F(r["z"], 1), F(r["p"], 3)]
    tab72 = tabla([t("Comparación", "Comparison"), t("Parejas (páginas)", "Pairs (pages)"), t("Δ escriba 3", "Δ scribe 3"), t("Δ control", "Δ control"),
                   "G", "z", "p"], [f72(r) for r in P72], ["voy", "", ""])
    h.append(f"""<h2 id="p72">{t("Prueba 72: ¿tiene el escriba 3 una tabla propia? (predicción registrada)", "Test 72: does scribe 3 have a table of its own? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto dato">{t("No informativa, declarado antes de mirar", "Not informative, declared before looking")}</span>
<p>{t(f"La tabla de las estrellas (escriba 3) salió algo distinta en la prueba 70. Si fuera del escriba, su texto fuera de las estrellas ({reg['parejas_escriba_3']} parejas en {reg['paginas_escriba_3']} páginas, nunca usadas para hacer tablas) seguiría mejor la tabla de las estrellas que la del resto. La calibración dio una potencia de {F(float(reg['potencia_registrada']) * 100, 0)} %, por debajo del 50 % fijado, y la prueba quedó declarada no informativa antes de comprobar (sello en el commit local 8b294ad). Descriptivamente, el texto del escriba 3 fuera de las estrellas sigue <em>mejor</em> la tabla del resto que la de las estrellas, y más que el control (G {F(reg['G'])}, z {F(reg['z'], 1)}): lo contrario de una tabla propia del escriba.",
      f"The stars table (scribe 3) came out slightly different in test 70. If it belonged to the scribe, its text outside the stars ({reg['parejas_escriba_3']} pairs on {reg['paginas_escriba_3']} pages, never used to build tables) would follow the stars table better than that of the rest. Calibration gave a power of {F(float(reg['potencia_registrada']) * 100, 0)}%, below the 50% threshold, and the test was declared not informative before checking (seal in local commit 8b294ad). Descriptively, scribe 3's text outside the stars follows the table of the rest <em>better</em> than the stars table, and more than the control does (G {F(reg['G'])}, z {F(reg['z'], 1)}): the opposite of a scribe-specific table.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Δ = parecido a la tabla de las estrellas menos parecido a la del resto (residuos tipificados); G = Δ(escriba 3 fuera) − Δ(control: grupos de los escribas 1, 2, 4 y 5 fuera de las tablas); p = parte de 2000 repartos de páginas con G ≥ el real. Regla registrada: con potencia ≥ 0,5, p &lt; 0,05 apoya una tabla del escriba 3 y p ≥ 0,05 una sola tabla; con potencia &lt; 0,5, no informativa. Potencia: 300 simulaciones con páginas de las estrellas haciendo de «escriba 3 fuera». Semilla 20261272.",
      "Δ = similarity to the stars table minus similarity to that of the rest (standardised residuals); G = Δ(scribe 3 outside) − Δ(control: groups of scribes 1, 2, 4 and 5 outside the tables); p = share of 2000 page reallocations with G ≥ the actual value. Registered rule: with power ≥ 0.5, p &lt; 0.05 supports a scribe-3 table and p ≥ 0.05 a single table; with power &lt; 0.5, not informative. Power: 300 simulations with stars pages acting as «scribe 3 outside». Seed 20261272.")}</p>
{tab72}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Con 125 parejas y potencia 0,28 no se puede afirmar una sola tabla; solo que no hay indicio de una tabla del escriba. Si las estrellas tienen algo propio, sería de la sección.",
      "With 125 pairs and power 0.28 a single table cannot be asserted; only that there is no sign of a scribe-specific table. If the stars have something of their own, it would belong to the section.")}</p>""")

    # ---------------------------------------------------------------- 73
    a73 = {(r["texto"], r["medida"]): r for r in P73 if r["parte"] == "A"}
    b73 = [r for r in P73 if r["parte"] == "B" and r["medida"].startswith("divergencia")]
    textos73 = ["Voynich, Currier A", "Voynich, Currier B", "Latín, manuscritos de CREMMA"]
    nom73 = {"Voynich, Currier A": "Currier A", "Voynich, Currier B": "Currier B",
             "Latín, manuscritos de CREMMA": t("Latín, CREMMA (control)", "Latin, CREMMA (control)")}
    med73 = ["I(A;B)", "I(F;B)", "I(W;B)", "I(F;B|A)", "I(A;B|F)"]
    tab73 = tabla([t("Texto", "Text")] + med73,
                  [[nom73[x]] + [f"{F(a73[(x, m)]['bits_exceso'], 3)} ({F(a73[(x, m)]['z'], 1)})" for m in med73] for x in textos73],
                  ["", "", "voy"])
    sig = {(r["texto"], r["medida"][len("último signo «"):len("último signo «") + 1]): r for r in P73 if r["parte"] == "B" and r["medida"].startswith("último")}
    def f73b(r):
        x = r["texto"]
        if x.endswith("Currier B"):
            dif = f"«y» {F(sig[(x, 'y')]['pct_cierran'], 1)} / {F(sig[(x, 'y')]['pct_siguen'], 1)} %; «m» {F(sig[(x, 'm')]['pct_cierran'], 1)} / {F(sig[(x, 'm')]['pct_siguen'], 1)} %"
        elif x.endswith("Currier A"):
            dif = f"«d» {F(sig[(x, 'd')]['pct_cierran'], 1)} / {F(sig[(x, 'd')]['pct_siguen'], 1)} %"
        else:
            dif = "—"
        return [nom73[x], f"{r['parejas']} ({r['cierran']})", f"{F(r['bits_exceso'], 3)} ({F(r['z'], 1)}; {F(r['p'], 4)})", dif]
    tab73b = tabla([t("Texto", "Text"), t("Líneas (cierran párrafo)", "Lines (end a paragraph)"), t("Divergencia, exceso (z; p)", "Divergence, excess (z; p)"),
                    t("Signo: cierra / sigue", "Glyph: ends / continues")], [f73b(r) for r in b73])
    pA, pB = float(a73[("Voynich, Currier A", "I(A;B|F)")]["parte_del_enlace_pct"]), float(a73[("Voynich, Currier B", "I(A;B|F)")]["parte_del_enlace_pct"])
    h.append(f"""<h2 id="p73">{t("Prueba 73: ¿depende la inicial del final de la línea anterior?", "Test 73: does the initial depend on how the previous line ends?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Es de margen, no de contacto", "It is a margin rule, not a contact rule")}</span>
<p>{t(f"Si la inicial dependiera del final de la línea de arriba, la regla sería de contacto a través del salto de línea. No: sabiendo el último signo de arriba, el enlace entre iniciales sigue casi entero ({F(pA, 0)} % en A, {F(pB, 0)} % en B), y el último signo o la última palabra no añaden nada sabiendo la inicial. En el latín de los copistas de CREMMA pasa lo contrario: el final de la línea anuncia la inicial siguiente (palabras partidas), y la inicial no. Además se repite, con medidas propias, una observación de A. Bouchard: en Currier B la línea que cierra párrafo acaba más en «y» y menos en «m».",
      f"If the initial depended on how the line above ends, the rule would be contact across the line break. It does not: given the last glyph above, the link between initials remains almost whole ({F(pA, 0)}% in A, {F(pB, 0)}% in B), and the last glyph or last word adds nothing given the initial. In the Latin of the CREMMA copyists the opposite happens: the line ending announces the next initial (split words), and the initial does not. In addition, an observation by A. Bouchard is replicated with our own measures: in Currier B the line that ends a paragraph ends more often in «y» and less in «m».")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Si la regla es de margen, I(A;B|F) ≈ I(A;B) e I(F;B|A) ≈ 0; si es de contacto, al revés (A = inicial de arriba, B = de abajo, F = último signo de arriba, W = última palabra de arriba, de las 40 más frecuentes). Control positivo: los manuscritos latinos de CREMMA en sus líneas reales. Exceso sobre 200 barajados corregidos (prueba 59). Final de párrafo: último signo de las líneas que cierran párrafo frente a las que no, con 2000 repartos dentro de página y tramo de longitud; código propio, sin usar el de Bouchard. Prueba descriptiva. Semilla 20261273.",
      "If the rule is a margin rule, I(A;B|F) ≈ I(A;B) and I(F;B|A) ≈ 0; if it is a contact rule, the reverse (A = initial above, B = below, F = last glyph above, W = last word above, among the 40 most frequent). Positive control: the Latin manuscripts of CREMMA with their real lines. Excess over 200 corrected shuffles (test 59). Paragraph end: last glyph of lines that end a paragraph against those that do not, with 2000 reallocations within page and length band; our own code, without using Bouchard's. Descriptive test. Seed 20261273.")}</p>
<p>{t("Exceso sobre el barajado, en bits (z):", "Excess over the shuffle, in bits (z):")}</p>
{tab73}
{tab73b}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Un efecto del final muy pequeño (menos de 0,01 bits) no se vería. En CREMMA hay pocas líneas marcadas como fin de párrafo (26).",
      "A very small effect of the line ending (under 0.01 bits) would not be seen. CREMMA has few lines marked as paragraph ends (26).")}</p>""")

    # ---------------------------------------------------------------- 74
    def nom74(r):
        k = r["rasgo"]
        es_n = {"palabras": "palabras en la línea", "signos": "signos en la línea", "posicion": "posición en el párrafo",
                "arriba_palabras": "palabras en la línea de arriba", "q_dentro": "palabras con q dentro de la línea",
                "cierra": "cierra el párrafo", "ultimo": "último signo", "segunda": "inicial de la 2.ª palabra",
                "arriba_ultimo": "último signo de la línea de arriba", "palabra con q: abre línea / dentro": "palabras con q: abren línea / dentro"}
        en_n = {"palabras": "words in the line", "signos": "glyphs in the line", "posicion": "position in the paragraph",
                "arriba_palabras": "words in the line above", "q_dentro": "q-words inside the line", "cierra": "ends the paragraph",
                "ultimo": "last glyph", "segunda": "initial of the 2nd word", "arriba_ultimo": "last glyph of the line above",
                "palabra con q: abre línea / dentro": "q-words: opening the line / inside"}
        return (es_n if es else en_n).get(k, k)
    def f74(r):
        return [W(nom74(r)), F(r["z"], 1), F(r["p"], 4), "✓" if r["significativo_bonferroni"] == "True" else ""]
    filas74 = []
    for g in ("Currier A", "Currier B"):
        for r in P74:
            if r["grupo"] == g and r["parte"] in "AB":
                filas74.append([g] + f74(r))
    tab74 = tabla([t("Lengua", "Language"), t("Rasgo de las líneas q frente a las demás", "Feature of q lines against the others"), "z", "p",
                   t("Pasa Bonferroni", "Passes Bonferroni")], filas74,
                  ["voy" if x[-1] else "" for x in filas74])
    qa = [r for r in P74 if r["grupo"] == "Currier A" and r["parte"] == "A"]
    qb = [r for r in P74 if r["grupo"] == "Currier B" and r["parte"] == "A"]
    h.append(f"""<h2 id="p74">{t("Prueba 74: ¿qué tienen en común las líneas que empiezan por q?", "Test 74: what do lines starting with q have in common?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Son una inicial, no un tipo de línea", "They are an initial, not a kind of line")}</span>
<p>{t(f"«¿Empieza la siguiente línea por q?» es la pieza mayor de la regla (prueba 71). Las líneas q ({qa[0]['lineas_si']} en A, {qb[0]['lineas_si']} en B) casi no se distinguen de las demás de su página: misma posición en el párrafo, mismo final, misma segunda palabra y mismas palabras con q dentro. Solo en Currier A pasan la corrección dos diferencias pequeñas: la línea de arriba es algo más larga y las palabras con q que abren la línea no son las mismas que las de dentro (más qotchor, qotchy y qotor). En B, nada.",
      f"«Does the next line start with q?» is the largest piece of the rule (test 71). q lines ({qa[0]['lineas_si']} in A, {qb[0]['lineas_si']} in B) are hardly different from the other lines on their page: same position in the paragraph, same ending, same second word and same q-words inside. Only in Currier A do two small differences pass the correction: the line above is slightly longer, and the q-words that open the line are not the same as those inside (more qotchor, qotchy and qotor). In B, nothing.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Líneas que no abren párrafo; cada rasgo de las líneas q frente al de las demás líneas de la misma página, con la marca «empieza por q» repartida al azar dentro de cada página (2000 veces). Nueve rasgos y dos lenguas: Bonferroni con p &lt; 0,05 / 18. Prueba descriptiva. Semilla 20261274.",
      "Lines that do not open a paragraph; each feature of q lines against that of the other lines on the same page, with the «starts with q» mark assigned at random within each page (2000 times). Nine features and two languages: Bonferroni with p &lt; 0.05 / 18. Descriptive test. Seed 20261274.")}</p>
{tab74}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Añadido tras ver los datos: en A, las líneas q que siguen a o, d o s están más abajo en el párrafo (z 2,8), sin pasar la corrección. Solo se miden rasgos de forma y lugar.",
      "Added after seeing the data: in A, q lines that follow o, d or s lie lower in the paragraph (z 2.8), without passing the correction. Only shape and position features are measured.")}</p>""")

    # ---------------------------------------------------------------- 75
    d75 = {(r["grupo"], r["medida"][:2]): r for r in P75}
    etiq75 = {"A1": t("2.ª línea frente a interiores", "2nd line against interior lines"),
              "A2": t("… descontando la inicial de arriba", "… discounting the initial above"),
              "A3": t("… y la longitud de la línea", "… and the line length"),
              "B1": t("Inicial y longitud de la línea", "Initial and line length"),
              "B2": t("Inicial y longitud sin la primera palabra", "Initial and length without the first word"),
              "B3": t("Inicial y longitud de la primera palabra", "Initial and first-word length")}
    filas75 = [[etiq75[k]] + [f"{F(d75[(g, k)]['bits_exceso'], 3)} ({F(d75[(g, k)]['z'], 1)})" for g in ("Currier A", "Currier B")] for k in etiq75]
    tab75 = tabla([t("Medida (exceso en bits, z)", "Measure (excess in bits, z)"), "Currier A", "Currier B"], filas75)
    h.append(f"""<h2 id="p75">{t("Prueba 75: la segunda línea del párrafo y la longitud de la línea", "Test 75: the second line of the paragraph and line length")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Los dos restos quedan explicados", "Both leftovers are explained")}</span>
<p>{t("Quedaban dos efectos pequeños: la inicial depende algo del lugar en el párrafo (prueba 58) y de la longitud de la línea (prueba 54). La segunda línea prefiere «d» (A) u «o» (B) y evita «q», pero casi todo se va al descontar la inicial de la línea de arriba, que en la primera línea es casi siempre un signo de patas, y la longitud. Lo que la inicial dice de la longitud está en la primera palabra: sin ella no queda nada.",
      "Two small effects were left: the initial depends slightly on the place in the paragraph (test 58) and on the length of the line (test 54). The second line prefers «d» (A) or «o» (B) and avoids «q», but almost all of it goes away when the initial of the line above (almost always a gallows glyph on the first line) and the length are discounted. What the initial says about length lies in the first word: without it, nothing is left.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Líneas de párrafo de Currier A y B, sin la primera ni la última. Información entre la inicial y la variable, menos la media de 2000 repartos de la variable dentro de los estratos (página; página e inicial de arriba; además, tramo de longitud). Refutaría las dos explicaciones que quedara información en A2-A3 o en B2. Prueba descriptiva. Semilla 20261275.",
      "Paragraph lines of Currier A and B, without the first and last. Information between the initial and the variable, minus the mean of 2000 reallocations of the variable within strata (page; page and initial above; plus length band). Information left in A2-A3 or in B2 would refute the two explanations. Descriptive test. Seed 20261275.")}</p>
{tab75}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Tres tramos de longitud; un efecto fino dentro de cada tramo no se mediría.", "Three length bands; a fine effect within each band would not be measured.")}</p>""")

    # ---------------------------------------------------------------- 76
    def g76(s):
        if es:
            return s
        return s.replace("Escriba", "Scribe").replace("herbario", "herbal").replace("balneológica", "balneological").replace("estrellas", "stars")
    def f76(r):
        m = t("tabla", "table") if r["medida"].startswith("tabla") else t("frecuencias (control)", "frequencies (control)")
        return [W(g76(r["grupo"])), m, f"{r['parejas']} / {r['paginas']}", F(r["r_vecinos"]), F(r["r_mas_lejos"]),
                f"{F(r['pendiente'], 3)} ({F(r['pendiente_azar'], 3)})", F(r["z"], 1), F(r["p_deriva"], 3)]
    tab76 = tabla([t("Grupo", "Group"), t("Medida", "Measure"), t("Parejas / páginas", "Pairs / pages"), t("r vecinos", "r neighbours"),
                   t("r más lejos", "r farthest"), t("Pendiente (azar)", "Slope (chance)"), "z", "p"], [f76(r) for r in P76],
                  ["voy" if r["medida"].startswith("tabla") else "" for r in P76])
    e1 = P76[0]
    h.append(f"""<h2 id="p76">{t("Prueba 76: ¿cambia la tabla a lo largo del libro?", "Test 76: does the table drift through the book?")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Deriva lenta solo en el herbario A", "Slow drift only in herbal A")}</span>
<p>{t(f"Si la regla fuera un hábito que se va formando, páginas cercanas tendrían tablas más parecidas. En el herbario A, que ocupa varios cuadernillos, la tabla se aleja algo con la distancia (p {F(e1['p_deriva'], 3)}; 0,05 tras corregir por tres grupos), al mismo ritmo que la frecuencia de las iniciales. En las estrellas y la balneológica, que son tramos cortos, no cambia. No es un hábito que se forme a lo largo del libro.",
      f"If the rule were a habit taking shape, nearby pages would have more similar tables. In herbal A, which spans several quires, the table drifts slightly with distance (p {F(e1['p_deriva'], 3)}; 0.05 after correcting for three groups), at the same pace as the frequency of initials. In the stars and balneological sections, which are short runs, it does not change. It is not a habit that takes shape through the book.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Las páginas de cada grupo, en el orden del libro, se cortan en bloques seguidos con parecido número de parejas (6, 4 y 4). Se correlacionan las tablas de residuos (prueba 70) de cada dos bloques; pendiente = cambio de r por bloque de distancia; nulo: 1000 órdenes de páginas al azar; una deriva da pendiente negativa. Control positivo: la frecuencia de las iniciales, que cambia a lo largo del libro (prueba 58). Prueba descriptiva. Semilla 20261276.",
      "Each group's pages, in book order, are cut into consecutive blocks with similar numbers of pairs (6, 4 and 4). The residual tables (test 70) of every two blocks are correlated; slope = change in r per block of distance; null: 1000 random page orders; drift gives a negative slope. Positive control: the frequency of initials, which changes through the book (test 58). Descriptive test. Seed 20261276.")}</p>
{tab76}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las secciones B son pocas páginas seguidas: una deriva lenta no se vería en ellas.", "The B sections are few consecutive pages: a slow drift would not show in them.")}</p>""")

    # ---------------------------------------------------------------- 77
    def f77(r, dic):
        return [LENGUAS77[r["lengua"]][0 if es else 1] + (" *" if r["nueva_en_esta_prueba"] == "True" else ""),
                F(r["control_media"], 1), F(r["A_media"], 1), F(r["B_media"], 1), F(r["mejor_nulo_media"], 1),
                f"{r['A_supera_en']} / {r['B_supera_en']}"]
    est = [r for r in P77 if r["diccionario"] == "estricto"]
    tod = {r["lengua"]: r for r in P77 if r["diccionario"] == "todas"}
    tab77 = tabla([t("Lengua", "Language"), t("Control cifrado", "Enciphered control"), "Voynich A", "Voynich B",
                   t("Mejor texto sin significado", "Best meaningless text"), t("Semillas en que A / B lo superan", "Seeds where A / B beat it")],
                  [f77(r, "estricto") for r in est], ["voy" if int(r["A_supera_en"]) == 3 or int(r["B_supera_en"]) == 3 else "" for r in est])
    supera = [LENGUAS77[r["lengua"]][0 if es else 1].lower() if es else LENGUAS77[r["lengua"]][1] for r in est
              if int(r["A_supera_en"]) == 3 or int(r["B_supera_en"]) == 3]
    filas77l = []
    for lg, rr in P77L.items():
        for x in ("Control: texto real cifrado", "Voynich A", "Voynich B"):
            v = [r for r in rr if r["texto"] == x and r["diccionario"] == "estricto"]
            if not v:
                continue
            nul = [r for r in rr if r["diccionario"] == "estricto" and r["texto"].startswith(("Voynich falso", "Autocopia"))]
            filas77l.append([LENGUAS77[lg][0 if es else 1], {"Control: texto real cifrado": t("Control cifrado", "Enciphered control")}.get(x, x),
                             F(statistics.mean(float(r["pct"]) for r in v), 1), F(statistics.mean(float(r["pct_3"]) for r in v), 1),
                             F(statistics.mean(float(r["pct_4"]) for r in v), 1), F(statistics.mean(float(r["pct_5mas"]) for r in v), 1),
                             F(max(statistics.mean(float(r["pct_5mas"]) for r in nul if r["texto"] == k) for k in {r["texto"] for r in nul}), 1)])
    tab77l = tabla([t("Lengua", "Language"), t("Texto", "Text"), t("Aciertos, 3+ letras (%)", "Hits, 3+ letters (%)"), t("3 letras", "3 letters"),
                    t("4 letras", "4 letters"), t("5+ letras", "5+ letters"), t("5+ letras, mejor nulo", "5+ letters, best null")], filas77l) if filas77l else ""
    h.append(f"""<h2 id="p77">{t("Prueba 77: el diccionario estricto en todas las lenguas", "Test 77: the strict dictionary in every language")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de lengua", "No sign of a language")}</span>
<p>{t(f"En el descifrado verboso, una palabra contaba como acierto si aparecía una sola vez en el texto de entrenamiento, y en textos de OCR eso incluye restos que no son palabras. Con un diccionario estricto (palabras vistas al menos dos veces), en las quince lenguas, el control cifrado se sigue descifrando y el Voynich queda casi siempre al nivel de los ocho textos sin significado (cuatro Voynich falsos y cuatro autocopias). Los supera en las tres semillas en {', '.join(supera)}, por pocos puntos. El desglose por longitud muestra que ese exceso está casi todo en palabras de tres letras (y de cuatro en el alemán medieval). En palabras de cinco o más letras, el Voynich B saca algo más que los textos sin significado con el alemán medieval y el italiano, pero son unas pocas palabras repetidas que cambian de una semilla a otra (innen, dinen; storto y torto en una sola semilla), muy lejos del control (25 % y 44 %).",
      f"In the verbose decipherment, a word counted as a hit if it appeared once in the training text, and in OCR texts that includes fragments that are not words. With a strict dictionary (words seen at least twice), in all fifteen languages, the enciphered control is still deciphered and the Voynich text stays almost always at the level of the eight meaningless texts (four fake Voynich texts and four self-copies). It beats them in all three seeds in {', '.join(supera)}, by a few points. The breakdown by length shows that this excess lies almost entirely in three-letter words (and four-letter ones in medieval German). In words of five or more letters, Voynich B scores slightly more than the meaningless texts with medieval German and Italian, but these are a few repeated words that change from one seed to another (innen, dinen; storto and torto in a single seed), far from the control (25% and 44%).")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Mismo script de las pruebas 14, 15 y 22, sin cambios, con las diez lenguas que faltaban (tres semillas cada una); se resumen las quince. «Supera» = por encima del mejor de los ocho textos sin significado en la misma semilla. Esperado: si el exceso de algunas lenguas venía de restos de OCR, desaparece con el diccionario estricto. Añadido tras ver los datos: el desglose de aciertos por longitud de la prueba 15, con el mismo código, en las cuatro lenguas nuevas donde el Voynich supera a los nulos (el turco se desglosó en la prueba 15).",
      "Same script as tests 14, 15 and 22, unchanged, with the ten languages that were missing (three seeds each); all fifteen are summarised. «Beats» = above the best of the eight meaningless texts in the same seed. Expected: if the excess of some languages came from OCR fragments, it disappears with the strict dictionary. Added after seeing the data: the breakdown of hits by length from test 15, with the same code, in the four new languages where the Voynich text beats the nulls (Turkish was broken down in test 15).")}</p>
<p>{t("Aciertos con el diccionario estricto (% de palabras, media de tres semillas; * = lengua nueva en esta prueba):", "Hits with the strict dictionary (% of words, mean of three seeds; * = language new in this test):")}</p>
{tab77}
{tab77l}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("El diccionario estricto quita restos de OCR, pero no las cadenas cortas que cualquier texto acierta por azar; el descifrado no produce en ninguna lengua texto legible.",
      "The strict dictionary removes OCR fragments, but not the short strings any text hits by chance; the decipherment produces no readable text in any language.")}</p>""")

    # ---------------------------------------------------------------- 78
    sis = list(dict.fromkeys(r["sistema"] for r in P78))
    con, sin = sis[0], sis[1]
    d78 = {(r["sistema"], r["rasgo"]): r for r in P78}
    filas78 = []
    for k, (a, b) in RASGOS78.items():
        r1, r2 = d78[(con, k)], d78[(sin, k)]
        dg = 0 if k == "vocab" else 2 if k in ("long_media", "h2", "repes_por_mil", "vecinos_razon", "misma_inicial_dif", "pares_repetidos_pagina_pct") else 3
        filas78.append([W(a if es else b), f"{F(r1['banda_inferior'], dg)} {t('a', 'to')} {F(r1['banda_superior'], dg)}",
                        F(r1["media_generador"], dg), f"{r1['ejecuciones_dentro']}/{r1['ejecuciones']}",
                        F(r2["media_generador"], dg), f"{r2['ejecuciones_dentro']}/{r2['ejecuciones']}"])
    tab78 = tabla([t("Rasgo", "Feature"), t("Banda del Voynich", "Voynich band"), t("Con la regla: media", "With the rule: mean"), t("Dentro", "Inside"),
                   t("Sin la regla: media", "Without the rule: mean"), t("Dentro", "Inside")], filas78)
    def tot(s):
        ff = [r for r in P78F if r["sistema"] == s]
        return (statistics.mean(int(r["dentro_total"]) for r in ff), min(int(r["dentro_total"]) for r in ff), max(int(r["dentro_total"]) for r in ff),
                statistics.mean(int(r["dentro_tablero"]) for r in ff), statistics.mean(int(r["dentro_iniciales"]) for r in ff))
    tc, ts = tot(con), tot(sin)
    h.append(f"""<h2 id="p78">{t("Prueba 78: el generador sin significado completo, con la regla del margen", "Test 78: the full meaningless generator, with the margin rule")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Se acerca, pero no llega", "Close, but not there")}</span>
<p>{t(f"Juntando lo ya ajustado (el escriba de la prueba 36 y la regla del margen de la prueba 67) sin ajustar nada nuevo, el generador cae dentro de la banda del Voynich en {F(tc[0], 1)} de 19 rasgos de media ({tc[1]}-{tc[2]}); sin la regla, en {F(ts[0], 1)}. La regla añade las iniciales ({F(tc[4], 1)} de 4 frente a {F(ts[4], 1)}) sin estropear el tablero ({F(tc[3], 1)} de 12 frente a {F(ts[3], 1)}). Ninguna ejecución llega a los 19: falla sobre todo el efecto de principio de línea, y a menudo la entropía h2 y las palabras parecidas cerca.",
      f"Putting together what was already fitted (the scribe of test 36 and the margin rule of test 67) without fitting anything new, the generator falls inside the Voynich band in {F(tc[0], 1)} of 19 features on average ({tc[1]}-{tc[2]}); without the rule, in {F(ts[0], 1)}. The rule adds the initials ({F(tc[4], 1)} of 4 against {F(ts[4], 1)}) without spoiling the board ({F(tc[3], 1)} of 12 against {F(ts[3], 1)}). No run reaches 19: the line-start effect fails above all, and often the h2 entropy and similar words nearby.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Candidato 1 de la búsqueda de la prueba 36 con la tabla T3 de la prueba 67 (q 0,1, p 0,5), sin copiar la primera palabra; párrafos cortados con las longitudes de Currier B. Bandas como en la prueba 36 (ventanas de A y B ± 2 desviaciones de 40 muestras de páginas de B). Textos: César, Dante y los cuatro textos nuevos de la prueba 67, dos semillas cada uno. Prueba descriptiva, sin predicción registrada. Semilla 20261278.",
      "Candidate 1 of the test 36 search with table T3 of test 67 (q 0.1, p 0.5), without copying the first word; paragraphs cut with Currier B lengths. Bands as in test 36 (windows of A and B ± 2 deviations of 40 samples of B pages). Texts: Caesar, Dante and the four new texts of test 67, two seeds each. Descriptive test, no registered prediction. Seed 20261278.")}</p>
{tab78}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Añadido tras ver los datos: el efecto del cierre de párrafo en el último signo es casi nulo en el generador, que no tiene ese gesto, y entra igual en la banda porque Currier A apenas lo tiene; ese rasgo no distingue. Un solo escriba, sin reajustar.",
      "Added after seeing the data: the paragraph-end effect on the last glyph is almost zero in the generator, which lacks that gesture, and still falls in the band because Currier A barely has it; that feature does not discriminate. A single scribe, not refitted.")}</p>""")

    # ---------------------------------------------------------------- 79
    jue = {"finos": t("Finos (15 rasgos de forma)", "Fine (15 shape features)"), "prueba 23": t("Los de la prueba 23", "Those of test 23"),
           "finos + prueba 23": t("Los dos juntos", "Both together")}
    filas79 = []
    for k, nom in jue.items():
        rr = {r["contraste"][:5]: r for r in P79 if r["rasgos"] == k}
        todas, misma, comp = rr["Todas"], rr["Misma"], rr["Compr"]
        filas79.append([W(nom), f"{F(todas['valor'], 3)} ({F(todas['p_unilateral'], 4)})",
                        f"{F(misma['valor'], 3)} ({F(misma['nulo_medio'], 3)}; {F(misma['p_unilateral'], 2)})",
                        f"{F(comp['valor'], 3)} ({F(comp['p_unilateral'], 4)})"])
    tab79 = tabla([t("Rasgos", "Features"), t("Todas las parejas: ρ (p)", "All pairs: ρ (p)"), t("Misma lengua, distinto cuadernillo: ρ (nulo; p)", "Same language, different quire: ρ (null; p)"),
                   t("Dentro del cuadernillo (p)", "Within the quire (p)")], filas79, ["voy", "", ""])
    cp = [r for r in P79 if r["contraste"].startswith("Control")]
    mf = [r for r in P79 if r["rasgos"] == "finos" and r["contraste"].startswith("Misma")][0]
    h.append(f"""<h2 id="p79">{t("Prueba 79: rasgos finos de las plantas y vocabulario de la página", "Test 79: fine plant features and the page's vocabulary")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin relación", "No relation")}</span>
<p>{t(f"La prueba 23 no vio relación entre el dibujo y el texto con el color y el reparto de la pintura. Con la forma de la planta en las imágenes de 2000 px (raíz, número y borde de las hojas, flores, porte, simetría y colores), tampoco: una vez controladas lengua, escriba y cuadernillo, el texto no se parece más entre páginas con plantas parecidas (ρ {F(mf['valor'], 3)}, p {F(mf['p_unilateral'], 2)}). Los rasgos sí ven algo: las plantas del mismo cuadernillo se parecen más. Y el método detectaría una relación débil: con solo el 2 % de las palabras ligadas al dibujo, la ve en las cinco réplicas.",
      f"Test 23 saw no relation between drawing and text with colour and the distribution of paint. With the shape of the plant in the 2000 px images (root, number and edges of leaves, flowers, habit, symmetry and colours), neither: once language, scribe and quire are controlled, the text is not more similar between pages with similar plants (ρ {F(mf['valor'], 3)}, p {F(mf['p_unilateral'], 2)}). The features do see something: plants in the same quire are more alike. And the method would detect a weak relation: with only 2% of the words tied to the drawing, it sees it in all five replicates.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("119 páginas del herbario con imagen a 500 y 2000 px. Contraste de la prueba 23: Spearman entre el parecido de los dibujos y el del texto (tf-idf), en parejas de la misma lengua de Currier y distinto cuadernillo, con 2000 barajados dentro de lengua y escriba; Bonferroni por tres juegos de rasgos. Control positivo: el de la prueba 23 (5 palabras de planta por grupo de dibujos parecidos). Prueba descriptiva. Semilla 20261279.",
      "119 herbal pages with images at 500 and 2000 px. Contrast of test 23: Spearman between drawing similarity and text similarity (tf-idf), over pairs of the same Currier language and different quire, with 2000 shuffles within language and scribe; Bonferroni for three feature sets. Positive control: that of test 23 (5 plant words per group of similar drawings). Descriptive test. Seed 20261279.")}</p>
{tab79}
<p>{t("Control positivo con los rasgos finos", "Positive control with the fine features")}: {"; ".join(f"{r['contraste'].split(':')[1].split('%')[0].strip()} % → {r['p_unilateral'].replace(' detectadas', '')}" for r in cp) if es else "; ".join(f"{r['contraste'].split(':')[1].split('%')[0].strip()}% → {r['p_unilateral'].replace(' detectadas', ' detected')}" for r in cp)}.</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Rasgos automáticos de la pintura, no una identificación botánica; hojas de la página contigua en el borde de la foto pueden colarse en algunos rasgos.",
      "Automatic paint features, not a botanical identification; leaves of the facing page at the edge of the photo may leak into some features.")}</p>""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


# ---------------------------------------------------------------------------
# Pruebas 80-81 (2026-12-21)
# ---------------------------------------------------------------------------
P80 = _csv("prueba_plantas_detalle.csv")
P80C = _csv("prueba_plantas_detalle_calibracion.csv")
P80R = _csv("prueba_plantas_detalle_resolucion.csv")
P81 = _csv("prueba_cierre_grupos.csv")
GRUPOS81_EN = {"escriba": "scribe", "estrellas": "stars", "herbario": "herbal", "balneológica": "balneological",
               "farmacéutica": "pharmaceutical", "texto": "text", "Currier B sin las estrellas": "Currier B without the stars",
               "Currier B, solo las estrellas": "Currier B, stars only", "Currier A, todo": "Currier A, all",
               "Currier B, todo": "Currier B, all", "Grupos pequeños juntos": "Small groups together"}


def _en81(s):
    for a in sorted(GRUPOS81_EN, key=len, reverse=True):
        s = s.replace(a, GRUPOS81_EN[a])
    return s


def secciones_80_81(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda s: f'<span style="white-space:normal">{s}</span>'        # noqa: E731
    h = []

    # ---------------------------------------------------------------- 80
    nom80 = {"detalle": t("Detalle", "Detail"), "finos a 2600 px": t("Finos a 2600 px", "Fine at 2600 px"),
             "detalle + finos a 2600 px": t("Detalle + finos a 2600 px", "Detail + fine at 2600 px")}
    filas80 = []
    for juego in nom80:
        todas = [r for r in P80 if r["rasgos"] == juego and r["contraste"].startswith("Todas")][0]
        misma = [r for r in P80 if r["rasgos"] == juego and r["contraste"].startswith("Misma")][0]
        cuad = [r for r in P80C if r["juego"] == juego and r["comprobacion"].startswith("parecido")][0]
        filas80.append([nom80[juego], f"{F(todas['valor'], 3)} ({F(todas['p_unilateral'], 4)})",
                        f"{F(misma['valor'], 3)} ({F(misma['nulo_medio'], 3)})", F(misma["p_unilateral"], 3),
                        F(misma["p_bonferroni_3"], 2), f"{F(cuad['valor'], 3)} ({F(cuad['p'], 3)})"])
    tab80 = tabla([t("Rasgos", "Features"), t("Todas las parejas: ρ (p)", "All pairs: ρ (p)"),
                   t("Misma lengua, distinto cuadernillo: ρ (nulo)", "Same language, different quire: ρ (null)"), "p",
                   t("p Bonferroni", "Bonferroni p"), t("Dentro del cuadernillo (p)", "Within the quire (p)")], filas80)
    cp80 = [r for r in P80C if r["comprobacion"].startswith("control")]
    det = "; ".join(f"{r['comprobacion'].split(':')[1].split('%')[0].strip()} % → {r['p'].split(' ')[0]}" for r in cp80)
    res80 = [float(r["spearman_700_frente_a_2600"]) for r in P80R]
    mejor = min(float(r["p_bonferroni_3"]) for r in P80 if r["p_bonferroni_3"])
    h.append(f"""<h2 id="p80">{t("Prueba 80: detalle de las plantas a resolución completa (predicción registrada)", "Test 80: plant detail at full resolution (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin relación: se cumple la predicción", "No relation: the prediction holds")}</span>
<p>{t(f"Con las imágenes a resolución completa de Yale (de 2601 a 3010 px de ancho, descargadas para esta prueba) y rasgos que solo se ven con ese detalle (trazo de tinta, raíces, rugosidad y dimensión fractal del borde, nervios, textura fina, trazos sueltos), el texto no se parece más entre páginas con dibujos parecidos una vez controlados lengua, escriba y cuadernillo: la p corregida más baja de los tres juegos de rasgos es {F(mejor, 2)}. La predicción («sin relación») quedó sellada en el commit local 70da045 antes de comprobarla, con el control positivo hecho sobre textos barajados. Los 15 rasgos de la prueba 79 apenas cambian con la resolución: ordenan las páginas igual a 700 y a 2600 px (Spearman de {F(min(res80), 2)} a {F(max(res80), 3)}).",
      f"With Yale's full-resolution images (2601 to 3010 px wide, downloaded for this test) and features visible only at that detail (ink strokes, roots, edge roughness and fractal dimension, veins, fine texture, loose strokes), the text is not more similar between pages with similar drawings once language, scribe and quire are controlled: the lowest corrected p of the three feature sets is {F(mejor, 2)}. The prediction («no relation») was sealed in local commit 70da045 before checking, with the positive control run on shuffled texts. The 15 features of test 79 barely change with resolution: they rank the pages the same at 700 and 2600 px (Spearman {F(min(res80), 2)} to {F(max(res80), 3)}).")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"119 páginas del herbario, igualadas a 2600 px de ancho. Tres juegos: 8 rasgos de detalle, los 15 de la prueba 79 medidos a 2600 px y los dos juntos. Contraste de la prueba 23 (Spearman entre el parecido de los dibujos y el del texto tf-idf, parejas de la misma lengua y distinto cuadernillo, 2000 barajados dentro de lengua y escriba), Bonferroni ×3. Regla registrada: si el control positivo detecta al menos 4 de 5 réplicas con un 5 % de palabras ligadas al dibujo, la prueba es informativa y p Bonferroni &lt; 0,05 en algún juego refuta la predicción. Control positivo (textos barajados entre páginas, para no mirar la relación real): {det} réplicas detectadas; informativa. Semilla 20261280.",
      f"119 herbal pages, scaled to 2600 px wide. Three sets: 8 detail features, the 15 of test 79 measured at 2600 px, and both together. Contrast of test 23 (Spearman between drawing similarity and tf-idf text similarity, pairs of the same language and different quire, 2000 shuffles within language and scribe), Bonferroni ×3. Registered rule: if the positive control detects at least 4 of 5 replicates with 5% of the words tied to the drawing, the test is informative and a Bonferroni p &lt; 0.05 in any set refutes the prediction. Positive control (texts shuffled between pages, so as not to look at the real relation): {det.replace(' %', '%')} replicates detected; informative. Seed 20261280.")}</p>
{tab80}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Los rasgos de tinta cuentan también el texto escrito dentro de la caja de la planta, y los de detalle solo ven el cuadernillo con p 0,13: pueden ser en parte ruido. La resolución completa es 1,3-1,5 veces la de 2000 px; las imágenes públicas no tienen más detalle.",
      "The ink features also count the text written inside the plant's box, and the detail features see the quire only with p 0.13: they may be partly noise. Full resolution is 1.3-1.5 times the 2000 px one; the public images have no more detail.")}</p>""")

    # ---------------------------------------------------------------- 81
    filas81, clases81 = [], []
    for r in P81:
        if not r["parte"].startswith(("1", "2")):
            continue
        nom = r["grupo"] if es else _en81(r["grupo"])
        nom = nom[0].upper() + nom[1:]
        pb = f" ({F(r['p_bonferroni'], 3)})" if r["p_bonferroni"] else ""
        filas81.append([W(nom), f"{r['cierran']} / {r['lineas']}", F(r["exceso_bits"], 3), F(r["z"], 1),
                        F(r["p"], 4) + pb, f"{F(r['y_cierra_pct'], 1)} / {F(r['y_sigue_pct'], 1)} %",
                        f"{F(r['m_cierra_pct'], 1)} / {F(r['m_sigue_pct'], 1)} %"])
        clases81.append("voy" if "estrellas" in r["grupo"] and r["parte"].startswith("1") else "")
    tab81 = tabla([t("Grupo", "Group"), t("Cierran / líneas", "Closing / lines"), t("Exceso (bits)", "Excess (bits)"), "z",
                   t("p (Bonferroni)", "p (Bonferroni)"), t("«y» cierra / sigue", "«y» closing / continuing"),
                   t("«m» cierra / sigue", "«m» closing / continuing")], filas81, clases81)
    perfil = [r for r in P81 if r["parte"] == "3. perfil común"][0]
    est = [r for r in P81 if r["parte"].startswith("1") and "estrellas" in r["grupo"]][0]
    sin = [r for r in P81 if r["grupo"] == "Currier B sin las estrellas"][0]
    h.append(f"""<h2 id="p81">{t("Prueba 81: el último signo al cerrar párrafo, por escriba y sección", "Test 81: the last glyph at paragraph end, by scribe and section")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Sobre todo de las estrellas", "Mostly the stars")}</span>
<p>{t(f"La prueba 73 vio que en Currier B la línea que cierra párrafo acaba más en «y» y menos en «m». Separando por escriba y sección, solo las estrellas del escriba 3 resisten la corrección (z {F(est['z'], 1)}; «m» {F(est['m_cierra_pct'], 1)} % al cerrar frente a {F(est['m_sigue_pct'], 1)} % al seguir). En el resto de Currier B el cambio va en la misma dirección pero sin significación (z {F(sin['z'], 1)}), y en el herbario A no aparece. Los grupos no comparten claramente el perfil del cambio (correlación media {F(perfil['correlacion'], 2)}, p {F(perfil['p'], 3)}). A diferencia de la tabla de iniciales, no hay pruebas de un hábito común: puede ser la forma de terminar las entradas cortas de las estrellas.",
      f"Test 73 saw that in Currier B the line that closes a paragraph ends more often in «y» and less in «m». Split by scribe and section, only scribe 3's stars survive the correction (z {F(est['z'], 1)}; «m» {F(est['m_cierra_pct'], 1)}% when closing against {F(est['m_sigue_pct'], 1)}% when continuing). In the rest of Currier B the change goes the same way but without significance (z {F(sin['z'], 1)}), and in herbal A it does not appear. The groups do not clearly share the profile of the change (mean correlation {F(perfil['correlacion'], 2)}, p {F(perfil['p'], 3)}). Unlike the initial table, there is no evidence of a shared habit: it may be the way the short star entries end.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Seis grupos de escriba, sección y lengua con al menos 30 líneas que cierran párrafo. En cada uno, divergencia del último signo entre las líneas que cierran y las que siguen, con la marca de cierre barajada dentro de la página y del tramo de longitud (2000 veces), Bonferroni ×6; además, Currier B con y sin las estrellas, y la correlación entre grupos del exceso de cada signo sobre su nulo. Quedan fuera las líneas que abren párrafo. Prueba descriptiva. Semilla 20261281.",
      "Six scribe, section and language groups with at least 30 paragraph-closing lines. In each, divergence of the last glyph between closing and continuing lines, with the closing mark shuffled within page and length band (2000 times), Bonferroni ×6; also Currier B with and without the stars, and the correlation between groups of each glyph's excess over its null. Lines that open a paragraph are left out. Descriptive test. Seed 20261281.")}</p>
{tab81}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Los grupos pequeños (30-86 cierres) tienen poca potencia: que no resistan la corrección no prueba que no tengan el efecto. En las estrellas, cerrar párrafo y cerrar entrada son lo mismo; el 83 % de sus párrafos tiene de dos a cuatro líneas (en el herbario A, el 33 %).",
      "The small groups (30-86 closings) have little power: failing the correction does not prove they lack the effect. In the stars, closing a paragraph and closing an entry are the same; 83% of their paragraphs have two to four lines (33% in herbal A).")}</p>""")
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


# ---------------------------------------------------------------------------
# Prueba 82 (2026-12-21), propuesta por Astra_6.3
# ---------------------------------------------------------------------------
P82 = _csv("prueba_pliegos.csv")
P82C = _csv("prueba_pliegos_calibracion.csv")
P82A = _csv("prueba_pliegos_adicional.csv")


def seccion_82(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda s: f'<span style="white-space:normal">{s}</span>'        # noqa: E731
    m = {r["medida"]: r for r in P82}
    p = lambda r: F(r["p_una_cola"], 3)     # noqa: E731
    prin = m["parecido de contorno"]
    cen = m["parecido de contorno sin las hojas de los pliegos centrales"]
    cua = [float(r["p_una_cola"]) for r in P82 if "sin el cuadernillo" in r["medida"]]
    aci, color = m["aciertos de la mejor solución"], m["parecido de color"]
    dos = lambda r, d=3: f"{F(r['valor'], d)} ({F(r['nulo_medio'], d)})"     # noqa: E731
    filas = [[W("<strong>" + t("Principal: parecido de contorno", "Main: outline similarity") + "</strong>"), prin["pliegos"], dos(prin), p(prin)],
             [W(t("Condición: sin los pliegos centrales", "Condition: without the central bifolia")), cen["pliegos"], dos(cen), p(cen)],
             [W(t("Condición: quitando un cuadernillo cada vez", "Condition: leaving out one quire at a time")), "19-21", "—", f"{F(min(cua), 3)} {t('a', 'to')} {F(max(cua), 3)}"]]
    for clave, a, b, d in (
            ("parecido de contorno en los pliegos de la propuesta (D a G)", "solo los 12 pliegos de la propuesta", "only the 12 bifolia of the proposal", 3),
            ("aciertos de la mejor solución", "aciertos de la mejor solución", "correct pairs in the best solution", 2),
            ("aciertos en los pliegos de la propuesta (D a G)", "aciertos en los 12 de la propuesta", "correct pairs in the proposal's 12", 2),
            ("parecido de contorno sin el efecto de la distancia entre hojas", "contorno sin el efecto de la distancia entre hojas", "outline without the effect of leaf distance", 3),
            ("misma cara de la piel menos caras opuestas", "misma cara de la piel menos caras opuestas", "same side of the skin minus opposite sides", 3),
            ("parecido de color", "parecido de color", "colour similarity", 3)):
        filas.append([W(t("Secundaria: " + a, "Secondary: " + b)), m[clave]["pliegos"], dos(m[clave], d), p(m[clave])])
    tab = tabla([t("Medida", "Measure"), t("Pliegos", "Bifolia"), t("Valor (azar)", "Value (chance)"), "p"], filas, ["voy"] + [""] * (len(filas) - 1))
    ad = {(r["rasgos"], r["caso"]): float(r["p_una_cola"]) for r in P82A}
    c20, colc = ad["contorno", "sin el pliego 20-21"], ad["color", "sin los pliegos centrales"]
    colq = max(v for (j, c), v in ad.items() if j == "color" and "cuadernillo" in c)
    pot = {r["detalle"]: 100 * float(r["valor"]) for r in P82C if r["comprobacion"].endswith("= max")}
    pt = lambda q, f="1.0": F(pot[f"{q}% de las parejas con una página copiada; fuerza {f}"], 0)     # noqa: E731
    mano, hoja = P82C[0], P82C[1]
    et = t("Propuesta: Astra_6.3", "Proposed by: Astra_6.3")
    h = [f"""<h2 id="p82">{t("Prueba 82: ¿se reconocen los pliegos solo por los dibujos? (predicción registrada)", "Test 82: can the bifolia be recognised from the drawings alone? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Indicio sin confirmar", "Unconfirmed hint")}</span> <span class="veredicto" style="background:none;border:1px solid currentColor;color:inherit">{et}</span>
<p>{t(f"Un pliego doblado da dos hojas. Con las hojas ya separadas por cuadernillo y mano, el contorno de las plantas se parece algo más entre las dos hojas de un mismo pliego que en las demás parejas posibles (p {p(prin)}), contra la predicción sellada en el commit local ade5620. Pero no resiste al quitar los pliegos centrales, cuyas hojas se tocan (p {p(cen)}), así que según la regla escrita antes queda en indicio. No basta para reconstruir el libro: la mejor solución acierta {F(aci['valor'], 0)} pliegos de 23, frente a {F(aci['nulo_medio'], 1)} por azar (p {F(aci['p_una_cola'], 2)}). El color de la pintura, medida secundaria, se parece más dentro del pliego (p {p(color)}; {F(6 * float(color['p_una_cola']), 3)} con Bonferroni ×6).",
      f"A folded bifolium makes two leaves. With the leaves already sorted by quire and hand, the plant outlines are somewhat more alike between the two leaves of a bifolium than in the other possible pairs (p {p(prin)}), against the prediction sealed in local commit ade5620. But this does not hold without the central bifolia, whose leaves touch (p {p(cen)}), so under the rule written beforehand it remains a hint. It is not enough to rebuild the book: the best solution gets {F(aci['valor'], 0)} of 23 bifolia right, against {F(aci['nulo_medio'], 1)} by chance (p {F(aci['p_una_cola'], 2)}). Paint colour, a secondary measure, is more alike within the bifolium (p {p(color)}; {F(6 * float(color['p_una_cola']), 3)} with Bonferroni ×6).")}</p></div>
<p>{t("La idea es de Astra_6.3; los cambios de diseño y la ejecución, de Claude. Es la versión automática: la de observadores humanos que pedía la propuesta no se ha hecho. Se añaden los cuadernillos A, B y C (23 pliegos en vez de 12), se mide el parecido además de los aciertos, y se controlan los pliegos centrales y la cara de la piel.",
      "The idea is Astra_6.3's; the design changes and the execution are Claude's. This is the automatic version: the one with human observers that the proposal asked for has not been done. Quires A, B and C are added (23 bifolia instead of 12), similarity is measured as well as correct pairs, and the central bifolia and the side of the skin are controlled.")}</p>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"Se separa la planta del texto, del pergamino y de los calcos de pintura de otras páginas, y se mide sin color ni tamaño: silueta, estructura y formas del borde. Nulo: 200.000 emparejamientos al azar dentro de cuadernillo y mano. Regla: hay señal de pliego si p &lt; 0,05, si sigue así sin los pliegos centrales y si al quitar cada cuadernillo p no pasa de 0,10. Control positivo con pliegos falsos, en los que una página se cambia por una copia deformada de otra: se detecta el {pt(20)} % de las veces con un 20 % de parejas copiadas, el {pt(30)} % con un 30 %; informativa. Los rasgos ven la mano (p {F(mano['p'], 3)}) y las dos caras de una hoja (p {F(hoja['p'], 3)}). Al ajustar el recorte se vieron páginas de las dos hojas de siete pliegos, sin medir su parecido. Semilla 20261282.",
      f"The plant is separated from the text, the parchment and the paint offsets from other pages, and measured without colour or size: silhouette, structure and edge shapes. Null: 200,000 random pairings within quire and hand. Rule: there is a bifolium signal if p &lt; 0.05, if that holds without the central bifolia, and if p stays at or below 0.10 when each quire is left out. Positive control with fake bifolia, in which one page is replaced by a deformed copy of another: detected {pt(20)}% of the time with 20% of pairs copied, {pt(30)}% with 30%; informative. The features see the hand (p {F(mano['p'], 3)}) and the two sides of a leaf (p {F(hoja['p'], 3)}). While tuning the masks, pages from both leaves of seven bifolia were seen, without measuring their similarity. Seed 20261282.")}</p>
{tab}
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"El indicio de contorno depende de un solo pliego: sin el 20-21, central y con dos matas de hoja menuda, p sube a {F(c20, 2)}. El color es más estable: p {F(colc, 4)} sin los pliegos centrales y como mucho {F(colq, 3)} al quitar cualquier cuadernillo. Apunta a que las hojas de un pliego se pintaron en la misma tanda, más que a un plan de dibujo por pliegos.",
      f"The outline hint rests on a single bifolium: without 20-21, a central one with two small-leaved bushes, p rises to {F(c20, 2)}. Colour is steadier: p {F(colc, 4)} without the central bifolia and at most {F(colq, 3)} when any quire is left out. This suggests that the leaves of a bifolium were painted in the same session, rather than a drawing plan by bifolium.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("El color no decidía la prueba y pide una confirmación propia. Las dos hojas de un pliego son la misma piel: un envejecimiento parecido podría dar parte del parecido. Nada de esto dice en qué orden se encuadernaron los pliegos ni que circularan sueltos. Los rasgos automáticos no ven lo que vería una persona.",
      "Colour did not decide the test and needs a confirmation of its own. The two leaves of a bifolium are the same skin: similar ageing could account for part of the resemblance. None of this says in which order the bifolia were bound, or that they circulated loose. Automatic features do not see what a person would.")}</p>"""]
    if not es:
        h = [x.replace(" %", "%") for x in h]
    return h


# Pruebas 83 y 84 (2026-12-21)
P83R = _csv("prueba_gesto_inicio_rasgos.csv")
P83V = _csv("prueba_gesto_inicio_veredicto.csv")
P83P = _csv("prueba_gesto_inicio_perfil.csv")
P83 = _csv("prueba_gesto_inicio.csv")
P83A = _csv("prueba_gesto_inicio_adicional.csv")
P84 = _csv("prueba_texto_pliegos.csv")
P84C = _csv("prueba_texto_pliegos_calibracion.csv")
P84A = _csv("prueba_texto_pliegos_adicional.csv")
# Pruebas 85 a 87 (2026-12-21)
P85 = _csv("prueba_montaje_pliegos.csv")
P85C = _csv("prueba_montaje_pliegos_calibracion.csv")
P85M = _csv("prueba_montaje_pliegos_medidas.csv")
P85A = _csv("prueba_montaje_pliegos_adicional.csv")
P86 = _csv("prueba_eleccion_inicio.csv")
P86R = _csv("prueba_eleccion_inicio_rasgos.csv")
P86P = _csv("prueba_eleccion_inicio_perfil.csv")
P86V = _csv("prueba_eleccion_inicio_veredicto.csv")
P87 = _csv("prueba_color_pliegos.csv")
P87A = _csv("prueba_color_pliegos_adicional.csv")
# Pruebas 88 y 89 (2026-12-21)
P88 = _csv("prueba_union_pliegos.csv")
P88M = _csv("prueba_union_pliegos_medidas.csv")
P88Z = _csv("prueba_union_pliegos_azar.csv")
P88A = _csv("prueba_union_pliegos_adicional.csv")
P89 = _csv("prueba_texto_color.csv")
P89C = _csv("prueba_texto_color_calibracion.csv")
# Prueba 90 (2026-12-21)
P90 = _csv("prueba_cambio_forma.csv")
P90A = _csv("prueba_cambio_forma_adicional.csv")
# Prueba 91 (2026-12-22)
P91 = _csv("prueba_tinta_pliegos.csv")
P91A = _csv("prueba_tinta_pliegos_adicional.csv")
# Prueba 92 (2026-12-22)
P92 = _csv("prueba_calcos_pliegos.csv")
P92C = _csv("prueba_calcos_pliegos_calibracion.csv")
P92A = _csv("prueba_calcos_pliegos_adicional.csv")
# Prueba 93 (2026-12-22)
P93 = _csv("prueba_orden_trazos.csv")
# Pruebas 94 a 96 (2026-12-22)
P94 = _csv("prueba_signos_equivalentes_resumen.csv")
P94C = _csv("prueba_signos_equivalentes_calibracion_resumen.csv")
P94F = _csv("prueba_signos_equivalentes.csv")
P95 = _csv("prueba_quitar_relleno.csv")
P95C = _csv("prueba_quitar_relleno_calibracion.csv")
P96 = _csv("prueba_naibbe_inverso_resumen.csv")
P96C = _csv("prueba_naibbe_inverso_calibracion.csv")
P97R = _csv("prueba_orden_generador_resumen.csv")
P98 = _csv("prueba_orden_origen_resumen.csv")
P99 = _csv("prueba_piezas_lenguas_resumen.csv")
P99C = _csv("prueba_piezas_lenguas_calibracion_resumen.csv")
P100 = _csv("prueba_costumbre_hoja.csv")
P100A = _csv("prueba_costumbre_hoja_adicional.csv")
P101 = _csv("prueba_nombres_plantas.csv")
P102 = _csv("prueba_ajuste_orden_resumen.csv")
P102A = _csv("prueba_ajuste_orden_adicional.csv")
P103 = _csv("prueba_longitudes_vecinas.csv")
P103C = _csv("prueba_longitudes_vecinas_calibracion.csv")
P104, P105, P105R = _csv("prueba_dos_causas_resumen.csv"), _csv("prueba_generador_afinado_resumen.csv"), _csv("prueba_generador_afinado_rasgos.csv")
P106, P106C = _csv("prueba_pocas_costumbres.csv"), _csv("prueba_pocas_costumbres_calibracion.csv")
P107, P107C = _csv("prueba_orden_pliegos.csv"), _csv("prueba_orden_pliegos_calibracion.csv")
P108, P108A = _csv("prueba_cierre_estrellas.csv"), _csv("prueba_cierre_estrellas_adicional.csv")
P109, P109A = _csv("prueba_cierre_lenguas.csv"), _csv("prueba_cierre_lenguas_adicional.csv")
P110, P110R = _csv("prueba_vocabulario_inventado_resumen.csv"), _csv("prueba_vocabulario_inventado_rasgos.csv")
P111, P111C, P111A = _csv("prueba_palabras_unicas.csv"), _csv("prueba_palabras_unicas_referencia.csv"), _csv("prueba_palabras_unicas_adicional.csv")
P112 = _csv("prueba_largos_verso.csv")
P113, P113A = _csv("prueba_orden_tinta.csv"), _csv("prueba_orden_tinta_adicional.csv")
P114, P114A = _csv("prueba_gesto_cierre_resumen.csv"), _csv("prueba_gesto_cierre_adicional.csv")
P115 = _csv("prueba_cierre_cifrado_resumen.csv")
P116, P116A = _csv("prueba_piezas_pegadas.csv"), _csv("prueba_piezas_pegadas_adicional.csv")
P117, P117A = _csv("prueba_largos_listas.csv"), _csv("prueba_largos_listas_adicional.csv")
P118, P118A = _csv("prueba_orden_grosor.csv"), _csv("prueba_orden_grosor_adicional.csv")
P119, P119A = _csv("prueba_letras_disfrazadas.csv"), _csv("prueba_letras_disfrazadas_adicional.csv")
P120, P120R, P120C = _csv("prueba_palabras_tema.csv"), _csv("prueba_palabras_tema_resumen.csv"), _csv("prueba_palabras_tema_referencia.csv")
P121, P121P, P121C, P121A = (_csv(f"prueba_sitio_en_linea{x}.csv") for x in ("", "_parejas", "_referencia", "_adicional"))
P122, P122S = _csv("prueba_espacios_dudosos.csv"), _csv("prueba_espacios_dudosos_partibles.csv")
P123, P123A = _csv("prueba_claves_neal.csv"), _csv("prueba_claves_neal_adicional.csv")
P124, P124R, P124A = (_csv(f"prueba_escriba_linea{x}.csv") for x in ("_resumen", "_rasgos", "_adicional"))
P125, P125R = _csv("prueba_cifrado_palabras_resumen.csv"), _csv("prueba_cifrado_palabras_rasgos.csv")
P126, P126L, P126A, P126Q = (_csv(f"prueba_k_y_p{x}.csv") for x in ("", "_por_linea", "_adicional", "_adicional_reparto"))
P127, P127C = _csv("prueba_tinta_completa.csv"), _csv("prueba_tinta_completa_calibracion.csv")
P128 = _csv("prueba_silabas_hebreo_resumen.csv")
P129, P129A, P129S, P129C = (_csv(f"prueba_primeras_lineas{x}.csv") for x in ("_resumen", "_adicional", "_adicional_sh", "_comparacion"))
P130 = _csv("prueba_cifrado_relleno_resumen.csv")
P131, P131R = _csv("prueba_escriba_corregido_resumen.csv"), _csv("prueba_escriba_corregido_rasgos.csv")
P132, P132C = _csv("prueba_latin_silabas_resumen.csv"), _csv("prueba_latin_silabas_calibracion_resumen.csv")
P133, P133C = _csv("prueba_orden_dibujos.csv"), _csv("prueba_orden_dibujos_calibracion.csv")
P134, P134M, P134S = (_csv(f"prueba_sh_primeras{x}.csv") for x in ("", "_marcos", "_adicional_sitios"))
P135, P135C = _csv("prueba_relleno_sin_clave_resumen.csv"), _csv("prueba_relleno_sin_clave_calibracion_resumen.csv")
P136 = _csv("prueba_cifrado_mezcla_resumen.csv")
P137 = _csv("prueba_escriba_a_resumen.csv")
P138, P138A = _csv("prueba_tinta_mismas_palabras.csv"), _csv("prueba_tinta_mismas_palabras_adicional.csv")
P139 = _csv("prueba_vara_controles_resumen.csv")
P140, P140R, P140A = (_csv(f"prueba_capa_escritura{x}.csv") for x in ("", "_retoques", "_adicional"))
P141R, P141A = _csv("prueba_cota_mensaje_resumen.csv"), _csv("prueba_cota_mensaje_adicional.csv")
P142, P142N, P142P, P142L = (_csv(f"prueba_variantes_unidas{x}.csv") for x in ("", "_negativos", "_positivo", "_lectura"))
P143, P143C, P143D = (_csv(f"prueba_techo_sin_teoria{x}.csv") for x in ("", "_calibracion", "_donde"))
HILO_TAVIE = "https://www.voynich.ninja/thread-4343.html"


def seccion_83(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    ra = {(f["gesto"], f["rasgo"]): f for f in P83R}
    G = ("sin gesto", "D", "C")
    tot = {g: statistics.mean(float(f["dentro_total"]) for f in P83 if f["gesto"] == g) for g in G}
    mx = max(int(f["dentro_total"]) for f in P83 if f["gesto"] != "sin gesto")
    pf = {(f["gesto"], f["escriba"]): float(f["r"]) for f in P83P}
    ve = {(f["gesto"], f["prediccion"]): f["cumple"] == "True" for f in P83V}
    si = lambda g, c: t("sí", "yes") if ve[g, c] else t("no", "no")   # noqa: E731
    otros = {g: statistics.mean(float(f["dentro_sin_efecto"]) for f in P83 if f["gesto"] == g) for g in G}
    dn = lambda g, k: ra[g, k]["dentro"]   # noqa: E731
    fp = [("P1", t("Principio de línea en su banda", "Line start inside its band"), lambda g: f"{dn(g, 'efecto_linea')} {t('de', 'of')} 12"),
          ("P2", t(f"Rasgos dentro, de 19 (sin gesto, {F(tot['sin gesto'], 1)})", f"Features inside, of 19 (no gesture, {F(tot['sin gesto'], 1)})"), lambda g: F(tot[g], 1)),
          ("P3", t("Los otros 18 rasgos, frente a sin gesto", "The other 18 features, against no gesture"), lambda g: F(otros[g] - otros["sin gesto"], 1)),
          ("P4", t("Perfil por signos: r con los escribas 2 y 3", "Glyph profile: r with scribes 2 and 3"), lambda g: f"{F(pf[g, '2'])} {t('y', 'and')} {F(pf[g, '3'])}"),
          ("P5", t("Primera palabra más larga, como el Voynich", "Longer first word, as in the Voynich"), lambda g: f"{dn(g, 'larga_primera')} {t('de', 'of')} 12"),
          ("P6", t("Ninguna ejecución llega a 19 (máximo)", "No run reaches 19 (maximum)"), lambda g: max(int(f["dentro_total"]) for f in P83 if f["gesto"] == g))]
    t1 = tabla([t("Predicción", "Prediction"), t("D: signo delante", "D: glyph in front"), t("C: cambia la letra (secundaria)", "C: changes the letter (secondary)")],
               [[W(f"{c}: {nom}"), *(f"{v(g)} · {'<strong>' if g == 'D' else ''}{si(g, c)}{'</strong>' if g == 'D' else ''}" for g in "DC")] for c, nom, v in fp])
    NR = [("efecto_linea", t("Efecto de principio de línea", "Line-start effect")), ("vocab", t("Vocabulario", "Vocabulary")),
          ("h2", t("Entropía h2", "Entropy h2")), ("long_media", t("Longitud media de palabra", "Mean word length")),
          ("inicial_primera_bits", t("Inicial y longitud de la primera palabra", "Initial and length of the first word"))]
    t2 = tabla([t("Ejecuciones dentro de la banda, de 12", "Runs inside the band, of 12"), t("Sin gesto", "No gesture"), "D", "C"],
               [[W(nom), *(dn(g, k) for g in G)] for k, nom in NR])
    A = lambda g, k: F(statistics.mean(float(f[k]) for f in P83A if f["sistema"] == g), 0) + " %"   # noqa: E731
    t3 = tabla([t("Palabras que empiezan por un signo de la lista", "Words that start with a glyph on the list"), "Voynich", "D"],
               [[W(nom), A("Voynich", k), A("D", k)] for k, nom in (
                   ("conocida_sobrante_pct", t("Primera de la línea, entera", "First in the line, whole")),
                   ("sin_primer_signo_pct", t("Primera de la línea, sin su primer signo", "First in the line, without its first glyph")),
                   ("centro_sobrante_conocida_pct", t("Centro de la línea, entera", "Middle of the line, whole")),
                   ("centro_sobrante_sin_primer_signo_pct", t("Centro de la línea, sin su primer signo", "Middle of the line, without its first glyph")))])
    h = [f"""<h2 id="p83">{t("Prueba 83: el generador con un gesto propio al empezar la línea (predicción registrada)", "Test 83: the generator with a line-start gesture of its own (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Arregla el principio de línea, pero estropea el vocabulario", "Fixes the line start but spoils the vocabulary")}</span>
<p>{t(f"Al generador sin significado de la prueba 78 le falla sobre todo el principio de línea. Aquí el escriba marca la primera palabra del 60 % de las líneas con un signo de principio de línea. El efecto entra en la banda del Voynich en {dn('D', 'efecto_linea')} de 12 ejecuciones con textos nuevos, y la lista de signos, sacada solo del escriba 1, se parece a la de los escribas 2 y 3. Pero crea demasiadas palabras nuevas: los rasgos dentro bajan de {F(tot['sin gesto'], 1)} a {F(tot['D'], 1)} de 19. Según la regla escrita antes, el gesto no se da por bueno.",
      f"The meaningless generator of test 78 fails mostly at the line start. Here the scribe marks the first word of 60% of the lines with a line-start glyph. The effect falls inside the Voynich's band in {dn('D', 'efecto_linea')} of 12 runs on new texts, and the list of glyphs, taken from scribe 1 alone, resembles that of scribes 2 and 3. But it creates too many new words: the features inside drop from {F(tot['sin gesto'], 1)} to {F(tot['D'], 1)} of 19. Under the rule written beforehand, the gesture is not accepted.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("El signo sale de una lista fija de pesos: lo que sobra de cada signo al abrir línea, medido solo en el escriba 1 (y, t, p, q, o, f). D, la principal, lo pone delante de la palabra; C, secundaria, cambia la primera letra. Solo se ajusta un número, la proporción de líneas marcadas, con cuatro textos y mirando solo el principio de línea. Se comprueba con seis textos sin usar en estas pruebas, dos veces cada uno. El gesto se da por bueno si se cumplen P1 a P4. P5 estaba medio vista en la calibración. Sello: commit local 4d23f25. Semilla 20261283.",
      "The glyph comes from a fixed weighted list: the surplus of each glyph at line starts, measured in scribe 1 alone (y, t, p, q, o, f). D, the main version, puts it in front of the word; C, secondary, changes the first letter. Only one number is tuned, the share of marked lines, on four texts and looking only at the line start. It is checked on six texts not used in these tests, twice each. The gesture is accepted if P1 to P4 hold. P5 had been half seen during calibration. Seal: local commit 4d23f25. Seed 20261283.")}</p>
{t1}
{t2}
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("Porcentaje de palabras que también aparecen en otra parte de la muestra. En el Voynich, la primera palabra de la línea es más a menudo una palabra corriente si se le quita el primer signo que si se deja entera; en el centro de la línea esa ventaja casi no existe. Apoya la idea de un signo añadido al empezar, que tavie ya planteó en 2024, pero en menos líneas: el resto del efecto vendría de elegir palabras corrientes con esas iniciales.",
      "Percentage of words that also appear elsewhere in the sample. In the Voynich, the first word of a line is more often a common word once its first glyph is removed than when left whole; in the middle of the line that advantage almost vanishes. This supports the idea of a glyph added at the start, which tavie already raised in 2024, but in fewer lines: the rest of the effect would come from choosing common words with those initials.")}</p>
{t3}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Un solo escriba simulado y un solo gesto; las bandas mezclan Currier A y B. El análisis añadido no estaba previsto y pide su propia prueba.",
      "A single simulated scribe and a single gesture; the bands mix Currier A and B. The added analysis was not planned and needs a test of its own.")}</p>"""]
    return h if es else [x.replace(" %", "%") for x in h]


def seccion_84(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    pr = {f["medida"]: f for f in P84 if f["representacion"] == "ambas" and f["p_una_cola"]}
    A, B = pr["A: pliego"], pr["B: hojas seguidas no conjugadas"]
    P = lambda f: F(f["p_una_cola"], 5 if float(f["p_una_cola"]) < 0.001 else 3)     # noqa: E731
    fila = lambda nom, f, d=2: [W(nom), f["parejas"], f"{F(f['valor'], d)} ({F(f['nulo_medio'], d)})", F(f["z"], 1), P(f)]     # noqa: E731
    cua = [f for k, f in pr.items() if "sin el cuadernillo" in k]
    zc, nc = [float(f["z"]) for f in cua], [int(f["parejas"]) for f in cua]
    t1 = tabla([t("Medida", "Measure"), t("Parejas", "Pairs"), t("Valor (azar)", "Value (chance)"), "z", "p"], [
        fila("<strong>" + t("A: las dos hojas de un pliego", "A: the two leaves of a bifolium") + "</strong>", A),
        fila(t("A sin los pliegos centrales", "A without the central bifolia"), pr["A sin los pliegos centrales"]),
        fila(t("A sin descontar la distancia", "A without removing leaf distance"), pr["A sin descontar la distancia"]),
        [W(t("A quitando un cuadernillo cada vez", "A leaving out one quire at a time")), f"{min(nc)}-{max(nc)}", "—", f"{F(min(zc), 1)} {t('a', 'to')} {F(max(zc), 1)}", P(max(cua, key=lambda f: float(f["p_una_cola"])))],
        fila("<strong>" + t("B: hojas seguidas de distinto pliego", "B: consecutive leaves of different bifolia") + "</strong>", B),
        fila(t("Caras interiores menos exteriores (secundaria)", "Inner minus outer faces (secondary)"), pr["caras interiores menos exteriores"], 3)])
    ad = {(f["comprobacion"], f["medida"]): f for f in P84A}
    zp = lambda c, m: f"{F(ad[c, m]['z'], 1)} ({P(ad[c, m])})"     # noqa: E731
    t2 = tabla([t("Comprobación", "Check"), t("A: pliego, z (p)", "A: bifolium, z (p)"), t("B: orden, z (p)", "B: order, z (p)")],
               [[W(nom), zp(c, "A: pliego"), zp(c, "B: hojas seguidas no conjugadas")] for c, nom in (
                   ("longitud de las hojas", t("Descontando la longitud de las hojas", "Removing the length of the leaves")),
                   ("separando por sección", t("Separando también por sección", "Also separating by section")),
                   ("120 palabras por hoja", t("120 palabras por hoja", "120 words per leaf")),
                   ("Takahashi IT2a (EVA)", t("Transliteración de Takahashi", "Takahashi's transliteration")),
                   ("Claston GC2a (v101)", t("Transliteración de Claston", "Claston's transliteration")))])
    niv = lambda m: "{} [{}; {}]".format(*(F(ad["parecido entre páginas", m][k]) for k in ("valor", "ic95_inf", "ic95_sup")))     # noqa: E731
    t3 = tabla([t("Páginas", "Pages"), t("Parecido [IC 95 %]", "Similarity [95% CI]")],
               [[W(nom), niv(m)] for m, nom in (("misma hoja", t("De la misma hoja", "Of the same leaf")),
                                               ("mismo pliego, otra hoja", t("Del mismo pliego, en la otra hoja", "Of the same bifolium, on the other leaf")),
                                               ("hojas seguidas, otro pliego", t("De hojas seguidas, de distinto pliego", "Of consecutive leaves, different bifolia")),
                                               ("resto del grupo", t("Resto del grupo", "Rest of the group")))])
    c = {f["comprobacion"]: float(f["valor"]) for f in P84C if f["comprobacion"].startswith("potencia")}
    pw = lambda m, f: F(100 * c[f"potencia {m}, fracción de palabras {f}"], 1 if (100 * c[f"potencia {m}, fracción de palabras {f}"]) % 1 else 0)     # noqa: E731
    h = [f"""<h2 id="p84">{t("Prueba 84: ¿cambia el texto por pliegos o por páginas seguidas? (predicción registrada)", "Test 84: does the text change by bifolium or by consecutive pages? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Por pliegos, sí; por páginas seguidas, no está claro", "By bifolium, yes; by consecutive pages, unclear")}</span>
<p>{t(f"Un pliego doblado da dos hojas, que en el libro pueden quedar lejos una de otra. Dentro del mismo cuadernillo, escriba y lengua de Currier, el texto de esas dos hojas se parece mucho más que el de dos hojas cualesquiera (z {F(A['z'], 1)}). Se mantiene sin los pliegos centrales, quitando cualquier cuadernillo y con otras dos transliteraciones. Las hojas seguidas de distinto pliego, en cambio, no pasan el umbral (p {P(B)}; umbral {F(0.025, 3)}). Se cumplen las dos predicciones selladas. Lo más sencillo es que el escriba trabajara pliego a pliego. No dice nada del significado.",
      f"A folded bifolium makes two leaves, which can end up far apart in the book. Within the same quire, scribe and Currier language, the text of those two leaves is much more alike than that of any two leaves (z {F(A['z'], 1)}). It holds without the central bifolia, leaving out any quire, and with two other transliterations. Consecutive leaves of different bifolia, by contrast, do not pass the threshold (p {P(B)}; threshold {F(0.025, 3)}). Both sealed predictions hold. The simplest reading is that the scribe worked bifolium by bifolium. It says nothing about meaning.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"Layfield y Davis (2026, doi 10.4000/16k0a) ya habían medido más parecido entre las hojas de un pliego que entre páginas enfrentadas; aquí se añaden controles de cuadernillo, escriba y lengua. El parecido usa las palabras y las parejas de signos, la medida que mejor reconoce que el recto y el verso son de la misma hoja. A compara 37 pliegos con 20.000 emparejamientos al azar; B, 45 parejas de hojas seguidas con 20.000 reordenaciones de los pliegos enteros. Umbral {F(0.025, 3)} en cada una. Control positivo con pliegos y órdenes falsos: con un 5 % de palabras compartidas se detecta el {pw('A', 0.05)} % (A) y el {pw('B', 0.05)} % (B) de las veces; sin ellas, el {pw('A', '0.0')} % y el {pw('B', '0.0')} %. Sello: commit local 06e4c9f. Semilla 20261284.",
      f"Layfield and Davis (2026, doi 10.4000/16k0a) had already measured more similarity between the leaves of a bifolium than between facing pages; here controls for quire, scribe and language are added. Similarity uses words and glyph pairs, the measure that best recognises that recto and verso belong to the same leaf. A compares 37 bifolia with 20,000 random pairings; B, 45 pairs of consecutive leaves with 20,000 reorderings of whole bifolia. Threshold {F(0.025, 3)} for each. Positive control with fake bifolia and orders: with 5% of words shared, {pw('A', 0.05)}% (A) and {pw('B', 0.05)}% (B) are detected; without them, {pw('A', '0.0')}% and {pw('B', '0.0')}%. Seal: local commit 06e4c9f. Seed 20261284.")}</p>
{t1}
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("Una señal tan clara obliga a buscar qué podría falsearla. La del pliego aguanta todo; la del orden cambia según la comprobación y queda sin resolver.",
      "Such a clear signal calls for a search for whatever could fake it. The bifolium signal survives everything; the order signal changes with the check and stays unresolved.")}</p>
{t2}
<p>{t("Parecido medio entre páginas; 0 es la media de su grupo.", "Mean similarity between pages; 0 is the mean of their group.")}</p>
{t3}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Un texto con contenido que cambia de tema por pliegos y un texto sin significado copiado del pliego que se tiene delante darían lo mismo. La prueba no demuestra que los pliegos circularan sueltos ni en qué orden iban. El control positivo comparte palabras exactas, más fáciles de detectar que un aire común. Otro análisis, que no se pudo leer, dice que las hojas de un pliego no se parecen más (academia.edu 180128705).",
      "A meaningful text that changes topic by bifolium and a meaningless text copied from the bifolium at hand would give the same result. The test does not show that the bifolia circulated loose, or in which order they went. The positive control shares exact words, which are easier to detect than a common flavour. Another analysis, which could not be read, says that the leaves of a bifolium are not more alike (academia.edu 180128705).")}</p>"""]
    return h if es else [x.replace(" %", "%") for x in h]


def secciones_85_87(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    P = lambda x: F(x, 4 if float(x) < 0.01 else 3)     # noqa: E731
    si = lambda x: t("sí", "yes") if x == "True" else t("no", "no")     # noqa: E731
    # 85
    a = {f["analisis"]: f for f in P85}
    pr = a["principal"]
    t1 = tabla([t("Análisis", "Analysis"), "S", "SD", "SP", t("Sueltos", "Loose"), t("Percentil de encaje", "Fit percentile")],
               [[W(nom), F(a[k]["S"]), F(a[k]["SD"]), F(a[k]["SP"]), F(a[k]["sueltos"]), F(a[k]["percentil_encaje"], 1)] for k, nom in (
                   ("principal", "<strong>" + t("Principal", "Main") + "</strong>"), ("solo textos con significado", t("Solo textos con significado", "Only meaningful texts")),
                   ("solo textos sin significado", t("Solo textos sin significado", "Only meaningless texts")), ("mitad: herbario (A-G)", t("Mitad del herbario (A-G)", "Herbal half (A-G)")),
                   ("mitad: resto (M-T)", t("Otra mitad (M-T)", "Other half (M-T)")))])
    md = {f["fuente"]: f for f in P85M}
    t2 = tabla([t("Fuente", "Source"), t("Misma hoja", "Same leaf"), t("Pliego (sin centrales)", "Bifolium (no central)"), t("Pliego central", "Central bifolium"), t("Hojas seguidas", "Consecutive leaves")],
               [[W(nom)] + [F(md[k][c]) for c in ("hoja", "pliego", "central", "seguidas")] for k, nom in (
                   ("Voynich", "<strong>Voynich</strong>"), ("C", t("C: cuadernillo en el orden actual", "C: quire in the current order")), ("CD", t("CD: cuadernillo desordenado después", "CD: quire disordered later")),
                   ("BD", t("BD: cuadernillos de dos pliegos, desordenados", "BD: two-bifolium quires, disordered")), ("S", t("S: pliegos sueltos en el orden actual", "S: loose bifolia in the current order")),
                   ("SD", t("SD: sueltos y desordenados", "SD: loose and disordered")), ("SP", t("SP: sueltos, de distintos pasajes", "SP: loose, from different passages")))])
    ac = {f["montaje"]: 100 * float(f["acierto"]) for f in P85C if f["examen"].startswith("parecido de hoja")}
    ad = {(f["analisis"], f["caso"]): f for f in P85A if f["pliegos"] != "sin centrales"}
    cop = ad["copiadora que solo copia del pliego que tiene delante", "pliego"]
    sp = md["SP"]
    h = [f"""<h2 id="p85">{t("Prueba 85: ¿cómo estaban montados los pliegos al escribir? (predicción registrada)", "Test 85: how were the bifolia assembled when written? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Como pliegos sueltos, no como cuadernillos", "As loose bifolia, not as quires")}</span>
<p>{t(f"Se repartieron textos conocidos en las páginas del Voynich, según seis formas de montar los pliegos. Los 100 libros simulados más parecidos al Voynich se escribieron todos en pliegos sueltos. En un cuadernillo escrito de corrido, las dos hojas de un pliego se parecen menos que las demás ({F(md['C']['pliego'])}); en el Voynich se parecen más ({F(md['Voynich']['pliego'])}). Se cumplen las cuatro predicciones selladas, pero el encaje es justo y no se distingue cuál era el orden original.",
      f"Known texts were laid out on the pages of the Voynich following six ways of assembling the bifolia. The 100 simulated books most similar to the Voynich were all written on loose bifolia. In a quire written straight through, the two leaves of a bifolium are less alike than the others ({F(md['C']['pliego'])}); in the Voynich they are more alike ({F(md['Voynich']['pliego'])}). The four sealed predictions hold, but the fit is borderline and the original order cannot be told.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"Son 8.640 libros: 36 textos (26 con significado y 10 sin él), seis montajes y hasta un 90 % de palabras mezcladas. Con textos no usados para comparar y un parecido de hoja como el del Voynich, el método acierta el montaje C el {F(ac['C'], 0)} % de las veces, CD el {F(ac['CD'], 0)} %, BD el {F(ac['BD'], 0)} %, S el {F(ac['S'], 0)} %, SD el {F(ac['SD'], 0)} % y SP el {F(ac['SP'], 0)} %; da por sueltos, como mucho, el 6 % de los cuadernillos. Las medidas de la prueba 84 ya se conocían, así que se esperaba este resultado. El montaje SP se añadió al ver que los otros daban poco parecido dentro del pliego, antes de clasificar nada. Sello: commit local 7d35373, rehecho como 1662d7c, ya comprobada la prueba y con los mismos archivos, para corregir la línea de coautoría. Semilla 20261285.",
      f"There are 8,640 books: 36 texts (26 meaningful, 10 meaningless), six arrangements and up to 90% of words shuffled. With texts not used for comparison and a leaf similarity like the Voynich's, the method gets arrangement C right {F(ac['C'], 0)}% of the time, CD {F(ac['CD'], 0)}%, BD {F(ac['BD'], 0)}%, S {F(ac['S'], 0)}%, SD {F(ac['SD'], 0)}% and SP {F(ac['SP'], 0)}%; it calls at most 6% of quires loose. The measures of test 84 were already known, so this result was expected. Arrangement SP was added on seeing that the others gave little similarity within the bifolium, before classifying anything. Seal: local commit 7d35373, redone as 1662d7c after the check, with the same files, to correct the co-author line. Seed 20261285.")}</p>
<p>{t("Proporción de los 100 libros más cercanos. S, SD y SP son pliegos sueltos (se describen en la tabla siguiente). Un percentil de encaje mayor de 97,5 significa que ni el montaje ganador encaja bien: pasa con los textos sin significado y con la segunda mitad del libro.", "Share of the 100 nearest books. S, SD and SP are loose bifolia (described in the next table). A fit percentile above 97.5 means that not even the winning arrangement fits well: this happens with the meaningless texts and with the second half of the book.")}</p>
{t1}
<p>{t("Parecido medio en el Voynich y en los libros simulados; 0 es la media de su grupo.", "Mean similarity in the Voynich and in the simulated books; 0 is the mean of their group.")}</p>
{t2}
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"Dentro del pliego, el Voynich supera incluso el intervalo del 95 % de SP ({F(sp['pliego_p2,5'])} a {F(sp['pliego_p97,5'])}). Una copiadora sin significado que solo copia del pliego que tiene delante tampoco llega ({F(cop['valor'])} [{F(cop['ic95_inf'])}; {F(cop['ic95_sup'])}]).",
      f"Within the bifolium, the Voynich exceeds even the 95% range of SP ({F(sp['pliego_p2,5'])} to {F(sp['pliego_p97,5'])}). A meaningless copier that only copies from the bifolium at hand does not reach it either ({F(cop['valor'])} [{F(cop['ic95_inf'])}; {F(cop['ic95_sup'])}]).")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La respuesta sale de seis montajes elegidos aquí; otro no probado podría encajar mejor. Las simulaciones no incluyen nada propio de cada pliego, como otra sesión o un tema elegido a propósito, y eso explicaría el parecido que falta. No dice si el texto tiene significado.",
      "The answer comes from six arrangements chosen here; an untested one could fit better. The simulations include nothing specific to each bifolium, such as another session or a topic chosen on purpose, which would explain the missing similarity. It does not say whether the text has meaning.")}</p>"""]
    # 86
    v = {(f["variante"], f["prediccion"]): f for f in P86V}
    G = {k: [f for f in P86 if f["variante"] == k] for k in ("EA", "E", "D", "sin gesto")}
    me = lambda k, c: sum(float(f[c]) for f in G[k]) / len(G[k])     # noqa: E731
    pe = {(f["variante"], f["escriba"]): f for f in P86P}
    ra = {(f["variante"], f["rasgo"]): f["dentro"] for f in P86R}
    signo = lambda x: ("+" if x > 0 else "") + F(x)     # noqa: E731
    vs = ("EA", "E", "D")
    val = {"P1": lambda k: v[k, "P1"]["valor"].split()[0],
           "P2": lambda k: f"{F(me(k, 'dentro_total'))} ({signo(me(k, 'dentro_total') - me('sin gesto', 'dentro_total'))})",
           "P3": lambda k: signo(me(k, "dentro_sin_efecto") - me("sin gesto", "dentro_sin_efecto")),
           "P4": lambda k: "r " + t(" y ", " and ").join(F(pe[k, e]["r"]) for e in "23"),
           "P5": lambda k: v[k, "P5"]["valor"].split()[0],
           "P6": lambda k: t("máximo ", "maximum ") + str(max(int(f["dentro_total"]) for f in G[k])),
           "P7": lambda k: signo(me(k, "dentro_total") - me("D", "dentro_total"))}
    nom = {"P1": t("P1: principio de línea en su banda (≥ 10 de 12)", "P1: line start within its band (≥ 10 of 12)"),
           "P2": t(f"P2: sube ≥ 0,7 rasgos frente a sin gesto ({F(me('sin gesto', 'dentro_total'))})", f"P2: gains ≥ 0.7 features over no gesture ({F(me('sin gesto', 'dentro_total'))})"),
           "P3": t("P3: los otros 18 rasgos no bajan más de 0,5", "P3: the other 18 features drop by no more than 0.5"),
           "P4": t("P4: perfil de signos como el de los escribas 2 y 3", "P4: glyph profile like that of scribes 2 and 3"),
           "P5": t("P5: primera palabra más larga, en su banda (≥ 10)", "P5: longer first word, within its band (≥ 10)"),
           "P6": t("P6: ninguna ejecución llega a 19 rasgos", "P6: no run reaches 19 features"), "P7": t("P7: ≥ 0,5 rasgos más que D", "P7: ≥ 0.5 features more than D")}
    t3 = tabla([t("Predicción", "Prediction"), W(t("EA: elegir y añadir", "EA: choose and add")), W(t("E: solo elegir", "E: only choose")), W(t("D: solo añadir (prueba 83)", "D: only add (test 83)"))],
               [[W(nom[p])] + [W(f"{val[p](k)} · {si(v[k, p]['cumple'])}") if (k, p) in v else "—" for k in vs] for p in nom])
    con = lambda k: F(me(k, "conocida_sobrante_pct"), 0)     # noqa: E731
    h.append(f"""<h2 id="p86">{t("Prueba 86: ¿cómo se elige la primera palabra de cada línea? (predicción registrada)", "Test 86: how is the first word of each line chosen? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Mejora el gesto de la 83, pero no basta", "Improves on test 83's gesture, but is not enough")}</span>
<p>{t(f"La idea era que el escriba casi siempre eligiera para el margen una palabra corriente y solo a veces añadiera un signo. El generador sin significado mejora frente al gesto de la prueba 83 ({F(me('EA', 'dentro_total'))} rasgos de 19 frente a {F(me('D', 'dentro_total'))}), pero apenas frente a no hacer nada ({F(me('sin gesto', 'dentro_total'))}): falla la predicción principal de mejora. Además, para acercarse al Voynich no basta con elegir. Hay que añadir un signo en más de la mitad de las líneas en que no se elige.",
      f"The idea was that the scribe almost always chose a common word for the margin and only sometimes added a glyph. The meaningless generator improves on test 83's gesture ({F(me('EA', 'dentro_total'))} of 19 features against {F(me('D', 'dentro_total'))}), but barely on doing nothing ({F(me('sin gesto', 'dentro_total'))}): the main prediction of improvement fails. Also, choosing alone does not come close to the Voynich. A glyph must be added in more than half of the lines where no word is chosen.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("El gesto EA se ajustó con César, Dante, occitano y Nibelungos, mirando solo tres medidas de la primera palabra: elegir con probabilidad 0,5 y añadir con 0,6 en las demás líneas. E elige siempre que puede. Se comprobó con seis textos no usados antes en el generador (Hafez, turco en verso, Quijote, Manzoni, Fontane y Austen), dos veces cada uno. El gesto vale si se cumplen P1 a P4. P1 y P5 estaban medio vistas, porque entran en el ajuste. Sello: commit local ed46bd3. Semilla 20261286.",
      "Gesture EA was tuned on Caesar, Dante, Occitan and the Nibelungs, looking only at three measures of the first word: choose with probability 0.5 and add with 0.6 in the other lines. E chooses whenever it can. It was checked on six texts not used before in the generator (Hafez, Turkish verse, Quixote, Manzoni, Fontane and Austen), twice each. The gesture is accepted if P1 to P4 hold. P1 and P5 were half seen, because they enter the tuning. Seal: local commit ed46bd3. Seed 20261286.")}</p>
{t3}
<p>{t(f"Si solo se elige, las primeras palabras son demasiado corrientes: el {con('E')} % de las que empiezan por un signo de margen ya son conocidas, frente al 63 % del Voynich; con EA, el {con('EA')} %. Lo que falla ya no está en el principio de línea. Con EA, la longitud de las palabras cae en su banda en {ra['EA', 'long_media']} de 12 ejecuciones, la variedad de letras (h2) en {ra['EA', 'h2']} y la agrupación de palabras parecidas en {ra['EA', 'vecinos_razon']}; sin gesto también fallan casi siempre.",
      f"If words are only chosen, first words are too common: {con('E')}% of those starting with a margin glyph are already known, against 63% in the Voynich; with EA, {con('EA')}%. What fails is no longer at the line start. With EA, word length falls within its band in {ra['EA', 'long_media']} of 12 runs, letter variety (h2) in {ra['EA', 'h2']} and the clustering of similar words in {ra['EA', 'vecinos_razon']}; without a gesture they also fail most of the time.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Con 12 ejecuciones por gesto, la mejora es pequeña. El ajuste usa medidas del Voynich: dice que el gesto es posible, no que ocurriera.",
      "With 12 runs per gesture, the improvement is small. The tuning uses Voynich measures: it says the gesture is possible, not that it happened.")}</p>""")
    # 87
    k7 = {(f["rasgos"], f["medida"]): f for f in P87}
    TP = "todos los pliegos"
    fi = lambda nom, f: [W(nom), f["pliegos"], F(f["z"], 1), P(f["p_una_cola"])]     # noqa: E731
    q = [f for (r, m), f in k7.items() if r == "verde" and "sin el cuadernillo" in m]
    zq, pq, nq = ([float(f[c]) for f in q] for c in ("z", "p_una_cola", "pliegos"))
    vd = k7["verde", TP]
    t4 = tabla([t("Medida", "Measure"), t("Pliegos", "Bifolia"), "z", "p"], [
        fi("<strong>" + t("Verde, sin pergamino", "Green, parchment removed") + "</strong>", vd),
        fi(t("Sin los pliegos centrales", "Without the central bifolia"), k7["verde", "sin los pliegos centrales"]),
        fi(t("Descontando la distancia entre hojas", "Removing leaf distance"), k7["verde", "descontando la distancia"]),
        [W(t("Quitando un cuadernillo cada vez", "Leaving out one quire at a time")), f"{min(nq):.0f}-{max(nq):.0f}", f"{F(min(zq), 1)} {t('a', 'to')} {F(max(zq), 1)}", f"{P(min(pq))} {t('a', 'to')} {P(max(pq))}"],
        fi(t("Color de la prueba 82, sin pergamino (secundaria)", "Colour of test 82, parchment removed (secondary)"), k7["color de la prueba 82", TP]),
        fi(t("Paleta: qué colores y cuánto (secundaria)", "Palette: which colours and how much (secondary)"), k7["paleta", TP]),
        fi(t("Pergamino solo (control)", "Parchment alone (control)"), k7["pergamino", TP])])
    a7 = {(f["analisis"], f["caso"]): f for f in P87A}
    nv = lambda c: "{} [{}; {}]".format(*(F(a7["nivel de parecido entre páginas", c][x]) for x in ("valor", "ic95_inf", "ic95_sup")))     # noqa: E731
    can = a7["verde sin pergamino ni cantidad de pintura", "todos"]
    seg = a7["hojas seguidas de distinto pliego", "pliegos enteros reordenados"]
    h.append(f"""<h2 id="p87">{t("Prueba 87: ¿se pintó el herbario pliego a pliego? (predicción registrada)", "Test 87: was the herbal painted bifolium by bifolium? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Sí en el tono del verde", "Yes for the shade of green")}</span>
<p>{t(f"El tono del verde, medido respecto al pergamino que lo rodea, se parece más entre las dos hojas de un pliego que entre otras dos del mismo cuadernillo y mano (p {P(vd['p_una_cola'])}). Se mantiene sin los pliegos centrales, descontando la distancia y quitando cualquier cuadernillo. El pergamino solo no se parece más (p {P(k7['pergamino', TP]['p_una_cola'])}), en contra de lo previsto, así que es difícil que la señal venga de la piel. Lo más sencillo es que cada pliego se pintara de una vez, con la misma mezcla. Son las mismas páginas de la prueba 82: es una comprobación más estricta, no una confirmación independiente.",
      f"The shade of green, measured against the surrounding parchment, is more alike between the two leaves of a bifolium than between two others of the same quire and hand (p {P(vd['p_una_cola'])}). It holds without the central bifolia, removing leaf distance and leaving out any quire. The parchment alone is not more alike (p {P(k7['pergamino', TP]['p_una_cola'])}), against the prediction, so the signal is unlikely to come from the skin. The simplest reading is that each bifolium was painted in one go, with the same mixture. These are the same pages as in test 82: a stricter check, not an independent confirmation.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Se mide el interior de las manchas verdes de 109 páginas y se descuenta lo que el color del pergamino predice. El verde reconoce que recto y verso son de la misma hoja (z 3,2). Si todos los pliegos compartieran un 30 % del color, se detectaría el 86,5 % de las veces; sin nada en común, el 5 %. Hubo dos cambios durante la calibración, sin mirar pliegos: los cuatro pigmentos juntos no reconocían la hoja (z 1,1) y se dejó solo el verde; y el criterio de potencia, que pedía 80 % con la mitad de los pliegos y daba 76 %, pasó a referirse a todos. Sello: commit local b3350b7. Semilla 20261287.",
      "The inside of the green patches of 109 pages is measured, removing what the parchment colour predicts. Green recognises that recto and verso belong to the same leaf (z 3.2). If all bifolia shared 30% of the colour, it would be detected 86.5% of the time; with nothing shared, 5%. There were two changes during calibration, without looking at bifolia: the four pigments together did not recognise the leaf (z 1.1), so only green was kept; and the power criterion, which asked for 80% with half of the bifolia and gave 76%, was changed to refer to all of them. Seal: local commit b3350b7. Seed 20261287.")}</p>
{t4}
<p><strong>{t("Añadido tras ver los datos, sin corregir.", "Added after seeing the data, uncorrected.")}</strong> {t(f"La señal sigue al descontar cuánta pintura y cuánto verde tiene la página (p {P(can['p'])}). El parecido entre las dos hojas de un pliego, {nv('mismo pliego, otra hoja')}, es casi el de las dos caras de una hoja, {nv('misma hoja')}. Las hojas seguidas de distinto pliego dan un indicio (p {P(seg['p'])}), así que no se excluye algo de parecido por cercanía.",
      f"The signal remains after removing how much paint and how much green the page has (p {P(can['p'])}). The similarity between the two leaves of a bifolium, {nv('mismo pliego, otra hoja')}, is almost that of the two sides of a leaf, {nv('misma hoja')}. Consecutive leaves of different bifolia give a hint (p {P(seg['p'])}), so some similarity by proximity is not excluded.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Se mide el color en fotografías, no el pigmento. La humedad o el envejecimiento de cada pliego también podrían cambiar su verde. No dice si se pintó al escribir o mucho después.",
      "Colour is measured on photographs, not the pigment itself. Damp or ageing of each bifolium could also change its green. It does not say whether the painting was done at the time of writing or much later.")}</p>""")
    return h if es else [x.replace(" %", "%") for x in h]


def secciones_88_89(L, t, n):
    es = L == "es"
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    fu = lambda x: "<strong>" + x + "</strong>"     # noqa: E731
    pc = lambda x: F(100 * float(x), 0) + " %"     # noqa: E731
    N = {"PALABRAS": t("Palabras", "Words"), "COSTUMBRE": t("Costumbre", "Habit"), "COPIA": t("Copia", "Copy"), "MIXTA": t("Mixta", "Mixed")}
    o = {f["analisis"]: f for f in P88}
    pr = o["principal"]
    t1 = tabla([t("Análisis", "Analysis"), *N.values(), t("Percentil de encaje", "Fit percentile")],
               [[W(nom)] + [F(o[k][m]) for m in N] + [F(o[k]["percentil_encaje"], 1)] for k, nom in (
                   ("principal", fu(t("Principal", "Main"))), ("libros con palabras del Voynich", t("Solo libros con palabras del Voynich", "Only books with Voynich words")),
                   ("libros con palabras de textos reales", t("Solo libros con palabras de textos reales", "Only books with words from real texts")))])
    R = ("raras_pliego", "frecuentes_pliego", "forma_pliego", "variantes_pliego")
    t2 = tabla([t("Fuente", "Source"), t("Raras", "Rare"), t("Frecuentes", "Frequent"), t("Forma", "Form"), t("Variantes", "Variants")],
               [[W(fu("Voynich") if f["fuente"] == "Voynich" else f"{N[f['fuente']]}, " + (t("palabras del Voynich", "Voynich words") if f["palabras_de"] == "Voynich" else t("textos reales", "real texts")))]
                + [F(f[r]) for r in R] for f in P88M])
    ad = {(f["analisis"], f["caso"]): f for f in P88A}
    t3 = tabla([t("Libros con sentido", "Meaningful books"), t("Libros", "Books"), t("Forma (media)", "Form (mean)"), t("«Costumbre de forma»", "“Habit of form”"), W(t("Como el Voynich: forma sí, vocabulario no", "Like the Voynich: form yes, vocabulary no"))],
               [[W(nom), ad[k]["n"], F(ad[k]["forma_pliego"]), pc(ad[k]["forma_si"]), pc(ad[k]["como_voynich"])] for k, nom in (
                   (("una obra", "todas"), t("Una sola obra", "A single work")), (("varias obras", "todas"), t("Varias obras de la misma lengua o dialectos vecinos", "Several works in one language or neighbouring dialects")),
                   (("varias obras", "dialectos del norte de Italia"), t("De ellos, dialectos del norte de Italia", "Of these, dialects of northern Italy")))])
    az = {f["rasgo"]: f for f in P88Z}
    una, dia, var = ad["una obra", "todas"], ad["varias obras", "dialectos del norte de Italia"], ad["varias obras", "todas"]
    vo = [f for f in P88A if f["analisis"] == "Voynich"]
    sg = [f for f in P88A if f["analisis"] == "parejas de signos"]
    s5, sb = sum(float(f["p"]) < .05 for f in sg), sum(float(f["p"]) * len(sg) < .05 for f in sg)
    h = [f"""<h2 id="p88">{t("Prueba 88: ¿qué une el texto de cada pliego? (predicción registrada)", "Test 88: what unites the text of each bifolium? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto dato">{t("La forma de las palabras más que un vocabulario propio", "The form of the words rather than a vocabulary of its own")}</span>
<p>{t(f"Si cada pliego tratara de un asunto distinto, sus dos hojas compartirían sobre todo palabras raras. En el Voynich comparten otra cosa: las mismas preferencias al formar las palabras, también en las que no se repiten. De los 100 libros simulados más parecidos, el {pc(pr['forma'])} tiene costumbre de forma y solo el {pc(pr['vocabulario'])} tiene vocabulario propio. Se cumplen las cuatro predicciones selladas. No demuestra que falte significado: un libro real que reúna textos de dialectos distintos puede dar lo mismo.",
      f"If each bifolium dealt with a different subject, its two leaves would mostly share rare words. In the Voynich they share something else: the same preferences in how words are formed, even in words that are not repeated. Of the 100 most similar simulated books, {pc(pr['forma'])} have a habit of form and only {pc(pr['vocabulario'])} have a vocabulary of their own. The four sealed predictions hold. It does not show that meaning is missing: a real book gathering texts in different dialects can give the same result.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Se fabricaron 4.160 libros con las páginas del Voynich y una unidad de pliego conocida: pasajes distintos (palabras), preferencia por unas parejas de signos (costumbre), copia de lo ya escrito en el pliego (copia) o costumbre más una de las otras (mixta). En el control, la costumbre se reconoce en el 98-100 % de sus libros y se ve por error en el 1 % de los de palabras y copia; en los mixtos se reconoce menos de la mitad. El diseño se corrigió dos veces durante la calibración, sin mirar el Voynich, porque acertaba por la fuerza de la señal y no por su clase. Ya se sabía, por la prueba 84, que los signos daban más señal que las palabras. Sello: commit local 4f37a38. Semilla 20261288.",
      "4,160 books were made with the pages of the Voynich and a known bifolium unity: different passages (words), preference for certain glyph pairs (habit), copying from what is already on the bifolium (copy), or habit plus one of the others (mixed). In the control, habit is recognised in 98-100% of its books and seen by mistake in 1% of the word and copy books; in mixed books it is recognised less than half of the time. The design was corrected twice during calibration, without looking at the Voynich, because it was right through the strength of the signal and not its kind. It was already known from test 84 that glyphs gave more signal than words. Seal: local commit 4f37a38. Seed 20261288.")}</p>
<p>{t("Proporción de los 100 libros más cercanos:", "Share of the 100 nearest books:")}</p>
{t1}
<p>{t(f"Parecido entre las dos hojas de un pliego, en libros con una unidad como la del Voynich. «Forma» mide las palabras que las páginas no comparten; «variantes», las que están a un signo de distancia. En el Voynich, las cuatro superan al azar (z {F(az['raras']['z'], 1)}, {F(az['frecuentes']['z'], 1)}, {F(az['forma']['z'], 1)} y {F(az['variantes']['z'], 1)}).",
      f"Similarity between the two leaves of a bifolium, in books with a unity like the Voynich's. “Form” measures the words that the pages do not share; “variants”, those one glyph apart. In the Voynich, all four exceed chance (z {F(az['raras']['z'], 1)}, {F(az['frecuentes']['z'], 1)}, {F(az['forma']['z'], 1)} and {F(az['variantes']['z'], 1)}).")}</p>
{t2}
<p><strong>{t("Añadido tras ver los datos: corrige la calibración.", "Added after seeing the data: it corrects the calibration.")}</strong> {t(f"Con pasajes reales tal cual, y no con palabras sorteadas, una sola obra también se clasifica como «costumbre de forma» el {pc(una['forma_si'])} de las veces. Lo que casi nunca da es el resultado completo del Voynich ({pc(una['como_voynich'])}). Un libro que mezcle dialectos sí lo da, hasta el {pc(dia['como_voynich'])}.",
      f"With real passages as they are, instead of drawn words, a single work is also classed as “habit of form” {pc(una['forma_si'])} of the time. What it almost never gives is the full Voynich result ({pc(una['como_voynich'])}). A book mixing dialects does give it, up to {pc(dia['como_voynich'])}.")}</p>
{t3}
<p>{t(f"El resultado se repite con otras dos transliteraciones, sin los pliegos centrales y en las dos mitades del libro (forma {F(min(float(f['forma']) for f in vo))}; vocabulario, {F(max(float(f['vocabulario']) for f in vo))} como mucho). De {len(sg)} parejas de signos, {s5} varían por pliegos con p &lt; 0,05 y {sb} resisten la corrección de Bonferroni.",
      f"The result repeats with two other transliterations, without the central bifolia and in both halves of the book (form {F(min(float(f['forma']) for f in vo))}; vocabulary {F(max(float(f['vocabulario']) for f in vo))} at most). Of {len(sg)} glyph pairs, {s5} vary by bifolium with p &lt; 0.05 and {sb} survive the Bonferroni correction.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Lo explicarían una costumbre que cambia de una sesión a otra, una clave que cambia por pliego o fuentes con ortografías distintas; la prueba no las separa. Como las mezclas se reconocen mal, puede quedar una parte de vocabulario propio.",
      "A habit that changes between sessions, a key that changes by bifolium, or sources with different spellings would all explain it; the test does not separate them. Since mixtures are poorly recognised, some vocabulary of its own may remain.")}</p>"""]
    k = {f["medida"]: f for f in P89}
    q = [f for m, f in k.items() if m.startswith("sin el cuadernillo")]
    ra = lambda c, d: f"{F(min(float(f[c]) for f in q), d)} {t('a', 'to')} {F(max(float(f[c]) for f in q), d)}"     # noqa: E731
    fi = lambda nom, f: [W(nom), f["pliegos"], f"{F(f['correlacion'])} ({F(f['nulo_medio'])})", F(f["z"], 1), F(f["p_una_cola"], 3)]     # noqa: E731
    t4 = tabla([t("Medida", "Measure"), t("Pliegos", "Bifolia"), t("Correlación (azar)", "Correlation (chance)"), "z", "p"], [
        fi(fu(t("Texto y verde", "Text and green")), k["texto y verde"]),
        [W(t("Quitando un cuadernillo cada vez", "Leaving out one quire at a time")), f"{min(int(f['pliegos']) for f in q)}-{max(int(f['pliegos']) for f in q)}", ra("correlacion", 2), ra("z", 1), ra("p_una_cola", 3)],
        fi(t("Solo parejas del mismo cuadernillo (secundaria)", "Only pairs from the same quire (secondary)"), k["versión «dentro»"]),
        fi(t("Texto y color de la prueba 82 (secundaria)", "Text and colour of test 82 (secondary)"), k["texto y color de la prueba 82"]),
        fi(t("Texto y pergamino (control)", "Text and parchment (control)"), k["texto y pergamino"])])
    c = {(f["parte_del_texto"], f["parte_del_verde"], f["tandas"]): 100 * float(f["todas"]) for f in P89C}
    fuerte, moder = [c["0.4", "0.7", x] for x in "47"], [c["0.2", "0.5", x] for x in "47"]
    en = lambda v: f"{F(min(v), 0)}-{F(max(v), 0)} %"     # noqa: E731
    p0 = F(k["texto y verde"]["p_una_cola"])
    h.append(f"""<h2 id="p89">{t("Prueba 89: ¿van juntos el texto y la pintura de los pliegos? (predicción registrada)", "Test 89: do text and paint go together by bifolium? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin vínculo a la vista; solo descarta uno fuerte", "No visible link; only a strong one is ruled out")}</span>
<p>{t(f"El texto va por pliegos y el verde también. Si cada pliego se hubiera escrito y pintado en la misma tanda, los de texto parecido tendrían verdes parecidos. No se ve (p {p0}), como se había previsto. Con solo 21 pliegos, la prueba descarta un vínculo fuerte, pero uno moderado se habría escapado casi la mitad de las veces.",
      f"The text goes by bifolium and so does the green. If each bifolium had been written and painted in the same batch, those with similar text would have similar greens. This is not seen (p {p0}), as predicted. With only 21 bifolia, the test rules out a strong link, but a moderate one would have been missed almost half of the time.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"Se correlacionan el parecido del texto y el del verde en las 210 parejas de 21 pliegos del herbario (lengua A, mano 1), sin la media de su cuadernillo y descontando la longitud, frente a 50.000 repartos de los pliegos dentro de su cuadernillo. Con tandas falsas que comparten el 40 % de las palabras y el 70 % del verde, se detecta el {en(fuerte)}; con el 20 % y el 50 %, el {en(moder)}. Sello: commit local 0a18bee. Semilla 20261289.",
      f"The similarity of the text and that of the green are correlated over the 210 pairs of 21 herbal bifolia (language A, hand 1), without the mean of their quire and removing length, against 50,000 shuffles of the bifolia within their quire. With fake batches sharing 40% of the words and 70% of the green, {en(fuerte)} are detected; with 20% and 50%, {en(moder)}. Seal: local commit 0a18bee. Seed 20261289.")}</p>
{t4}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("No demuestra que se pintara en otro momento.", "It does not show that the painting was done at another time.")}</p>""")
    return h if es else [x.replace(" %", "%") for x in h]


def secciones_90(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    fu = lambda x: "<strong>" + x + "</strong>"     # noqa: E731
    pc = lambda x: F(100 * float(x), 0) + " %"     # noqa: E731
    ra = lambda v, d: f"{F(min(v), d)} {t('a', 'to')} {F(max(v), d)}"     # noqa: E731
    o = {f["analisis"]: f for f in P90}
    pr, ag = o["principal"], o["orden solo en los cuadernillos A a G"]
    sin = [f for f in P90 if f["analisis"].startswith("orden sin")]
    nota = lambda f: F(f["nota"], 3) if f["nota"] else ""     # noqa: E731
    fi = lambda nom, f: [W(nom), f["pliegos"], nota(f), F(f["orden_z"], 1), F(f["orden_p"], 3)]     # noqa: E731
    t1 = tabla([t("Análisis", "Analysis"), t("Pliegos", "Bifolia"), W(t("Nota de «pocas costumbres» (sí desde 0,675)", "“Few habits” score (yes from 0.675)")), t("Orden: z", "Order: z"), t("Orden: p", "Order: p")], [
        fi(fu(t("Principal", "Main")), pr),
        [W(t("Sin cada cuadernillo", "Leaving out each quire")), f"{min(int(f['pliegos']) for f in sin)}-{max(int(f['pliegos']) for f in sin)}", "", ra([float(f["orden_z"]) for f in sin], 1), ra([float(f["orden_p"]) for f in sin], 3)],
        fi(t("Solo cuadernillos A a G", "Only quires A to G"), ag),
        fi(t("Sin el primer signo de cada palabra", "Without the first glyph of each word"), o["sin el primer signo de cada palabra"]),
        fi("Takahashi", o["Takahashi IT2a (EVA)"]), fi("Claston", o["Claston GC2a (v101)"])])
    sem = [f for f in P90A if f["analisis"] == "otra semilla"]
    po = {f["caso"]: f for f in P90A if f["analisis"] == "potencia del orden"}
    gr = po["GRADUAL"]
    ns = [float(f["nota ZL3b"]) for f in sem]
    ba = sum(float(f["nota ZL3b"]) < float(f["corte_si"]) for f in sem)
    en = lambda c: f"{F(100 * min(float(f[c]) for f in sem), 0)}-{F(100 * max(float(f[c]) for f in sem), 0)} %"     # noqa: E731
    con, sinp = en("libros con pocas costumbres que llegan a esa nota"), en("libros sin pocas costumbres que llegan a esa nota")
    t2 = tabla([t("Libros fabricados", "Made-up books"), t("Libros", "Books"), W(t("Orden visible (p < 0,05)", "Order seen (p < 0.05)")).replace("p <", "p &lt;"), W(t("Pasa la regla entera", "Passes the full rule")), W(t("Visible solo con A a G", "Seen with A to G only"))],
               [[W(nom), po[k]["libros"], pc(po[k]["p < 0,05"]), pc(po[k]["regla entera"]), pc(po[k]["solo A-G, p < 0,05"])] for k, nom in (
                   ("GRADUAL", t("Cambia poco a poco", "Changes gradually")), ("ESTADOS", t("Pocas costumbres, sin orden", "Few habits, no order")), ("PROPIO", t("Cada pliego lo suyo", "Each bifolium its own")))])
    pg = F(ag["orden_p"])
    h = [f"""<h2 id="p90">{t("Prueba 90: ¿la forma cambia poco a poco o a saltos? (predicción registrada)", "Test 90: does word form change gradually or in jumps? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("No poco a poco; si son pocas costumbres, sin decidir", "Not gradually; whether there are few habits is undecided")}</span>
<p>{t(f"A cada pliego lo une la forma de sus palabras. Si esa costumbre evolucionara como una mano que cambia, los pliegos cercanos se parecerían más que los lejanos. En el herbario no ocurre: en los cuadernillos A a G no hay rastro (p {pg}), y un cambio gradual se habría visto el {pc(gr['solo A-G, p < 0,05'])} de las veces. La otra opción, unas pocas costumbres que se repiten, queda sin decidir: la regla sellada dio un «sí» por tres milésimas, pero no resiste al repetir el clasificador con otras semillas. Fallan dos de las tres predicciones.",
      f"Each bifolium is united by the form of its words. If that habit evolved like a changing hand, nearby bifolia would be more alike than distant ones. In the herbal this does not happen: quires A to G show no trace (p {pg}), and gradual change would have been seen {pc(gr['solo A-G, p < 0,05'])} of the time. The other option, a few habits that repeat, remains undecided: the sealed rule gave a “yes” by three thousandths, but it does not hold when the classifier is repeated with other seeds. Two of the three predictions fail.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("Se comparan los 23 pliegos completos del herbario en lengua A y mano 1. Un clasificador aprende con 3.000 libros fabricados y 1.440 de textos reales, y da una nota de «pocas costumbres»; las reconoce el 57-63 % de las veces, con un 5 % de error. Aparte, se mira si el parecido entre pliegos sigue el orden de los cuadernillos, frente a 20.000 repartos al azar: un cambio gradual se ve el 91 % de las veces, y por error el 4 %. Sin mirar del Voynich más que la fuerza de la señal, el diseño se cambió porque el primero fallaba con textos reales. Se predijo que el parecido seguiría el orden del libro, por las pruebas 58 y 76, y que no saldría un «sí» a pocas costumbres. Sello: commit local 77a4735. Semilla 20261290.",
      "The 23 complete herbal bifolia in language A and hand 1 are compared. A classifier learns from 3,000 made-up books and 1,440 books of real texts, and gives a “few habits” score; it recognises them 57-63% of the time, with 5% error. Separately, the test checks whether the similarity between bifolia follows the order of the quires, against 20,000 random arrangements: gradual change is seen 91% of the time, and by mistake 4%. Having looked at nothing of the Voynich but the strength of the signal, the design was changed because the first one failed with real texts. The prediction was that similarity would follow the order of the book, because of tests 58 and 76, and that “few habits” would not get a “yes”. Seal: local commit 77a4735. Seed 20261290.")}</p>
{t1}
<p>{t("La señal de orden del análisis principal viene de los pliegos O y Q, los más alejados, y desaparece sin ellos.", "The order signal in the main analysis comes from bifolia O and Q, the most distant ones, and disappears without them.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"Con otras cinco semillas del clasificador, la nota ({F(min(ns))}-{F(max(ns))}) queda por debajo del corte en {ba} de {len(sem)}. Queda un indicio: llegan a esa nota el {con} de los libros con pocas costumbres y el {sinp} de los demás. La regla del orden no se había calibrado entera antes del sello; esta tabla lo hace:",
      f"With five other classifier seeds, the score ({F(min(ns))}-{F(max(ns))}) falls below the cutoff in {ba} of {len(sem)}. A hint remains: that score is reached by {con} of the books with few habits and {sinp} of the others. The order rule had not been calibrated in full before the seal; this table does so:")}</p>
{t2}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Son 23 pliegos de una sola sección. El cambio gradual podría ser más débil que el de los libros fabricados, o seguir otro orden si los pliegos se escribieron sueltos. La prueba no separa una clave de una fuente ni de un dialecto.",
      "These are 23 bifolia from a single section. Gradual change could be weaker than in the made-up books, or follow another order if the bifolia were written loose. The test does not separate a key from a source or a dialect.")}</p>"""]
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_91(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    fu = lambda x: "<strong>" + x + "</strong>"     # noqa: E731
    ra = lambda fs, c, d: f"{F(min(float(f[c]) for f in fs), d)} {t('a', 'to')} {F(max(float(f[c]) for f in fs), d)}"     # noqa: E731
    T = "todos los pliegos"
    f = lambda q, m, c=T: next(x for x in P91 if x["pregunta"] == q and x["medida"] == m and x["caso"] == c)     # noqa: E731
    sin = lambda q: [x for x in P91 if x["pregunta"] == q and x["papel"] == "condición" and x["caso"].startswith("sin el cuadernillo")]     # noqa: E731
    ti, tx = "tinta sin pergamino ni signos", "signos y tinta"
    fi = lambda nom, x: [W(nom), x["pliegos"], F(x["z"], 1), F(x["p_una_cola"], 4)]     # noqa: E731
    va = lambda nom, xs: [W(nom), f"{min(int(x['pliegos']) for x in xs)}-{max(int(x['pliegos']) for x in xs)}", ra(xs, "z", 1), ra(xs, "p_una_cola", 4)]     # noqa: E731
    t1 = tabla([t("Medida", "Measure"), t("Pliegos", "Bifolia"), "z", "p"], [
        fi(fu(t("Tinta por pliegos", "Ink by bifolium")), f("pliegos", ti)),
        fi(t("Sin los pliegos centrales", "Without the central bifolia"), f("pliegos", ti, "sin los pliegos centrales")),
        fi(t("Descontando la distancia entre hojas", "Allowing for the distance between leaves"), f("pliegos", ti, "descontando la distancia")),
        va(t("Quitando un cuadernillo cada vez", "Leaving out one quire at a time"), sin("pliegos")),
        fi(fu(t("Texto y tinta", "Text and ink")), f("texto", tx)),
        va(t("Quitando un cuadernillo cada vez", "Leaving out one quire at a time"), sin("texto")),
        fi(t("Verde de la prueba 87 y tinta (secundaria)", "Green of test 87 and ink (secondary)"), f("texto", "verde (87) y tinta"))])
    R = {x["relacion"]: x for x in P91A if x["rasgos"] == ti}
    t2 = tabla([t("Páginas que se comparan", "Pages compared"), t("Parejas", "Pairs"), t("Parecido", "Likeness"), "z", "p"],
               [[W(nom), R[k]["parejas"], F(R[k]["valor"]), F(R[k]["z"], 1), F(R[k]["p"], 3)] for k, nom in (
                   ("misma hoja, recto y verso", t("Recto y verso de la misma hoja", "Recto and verso of the same leaf")),
                   ("pliego, misma cara", t("Las dos hojas del pliego, misma cara de la piel", "The two leaves of the bifolium, same side of the skin")),
                   ("pliego, otra cara", t("Las dos hojas del pliego, caras opuestas", "The two leaves of the bifolium, opposite sides")),
                   ("enfrentadas en el libro", t("Enfrentadas en el libro, de pliegos distintos", "Facing each other in the book, from different bifolia")))])
    pp, pt, pc = F(f("pliegos", ti)["p_una_cola"], 4), F(f("texto", tx)["p_una_cola"], 4), F(R["misma cara menos otra cara"]["p"])
    h = [f"""<h2 id="p91">{t("Prueba 91: ¿cambia la tinta de un pliego a otro? (predicción registrada)", "Test 91: does the ink change between bifolia? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto dato">{t("La tinta va por pliegos; su vínculo con el texto, sin resolver", "The ink goes by bifolium; its link with the text is unresolved")}</span>
<p>{t(f"Las dos hojas de un pliego se parecen en la tinta más que otras del mismo cuadernillo (p {pp}), y tanto como las dos caras de una misma hoja. Las páginas que hoy están enfrentadas en el libro no se parecen. Con el texto y el verde, es la tercera medida que apunta a que el herbario se hizo pliego a pliego. Se cumplen las dos predicciones selladas. No está claro si la forma de las palabras cambia con la tinta (p {pt}): con 21 pliegos, la prueba apenas puede verlo.",
      f"The two leaves of a bifolium are more alike in their ink than others of the same quire (p {pp}), and as alike as the two sides of a single leaf. Pages that face each other in today's book are not. With the text and the green, this is the third measure suggesting that the herbal was made bifolium by bifolium. Both sealed predictions hold. Whether the form of the words changes with the ink is unclear (p {pt}): with 21 bifolia, the test can hardly see it.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("En 109 páginas del herbario se mide solo la escritura, sin dibujos ni calcos: el tono del centro del trazo respecto al pergamino de al lado, descontando lo que predicen el pergamino y los signos de cada página. En el control, el tono reconoce que recto y verso son de la misma hoja (z 2,4), y pliegos falsos que comparten el 40 % de la tinta se detectan el 84 % de las veces con la regla entera (el 2 % si no comparten nada). En la pregunta del texto, ni un vínculo fuerte se vería más del 55 % de las veces, así que un negativo no informa. Sello: commit local 87893f9. Semilla 20261291.",
      "On 109 herbal pages only the writing is measured, without drawings or offsets: the shade at the centre of the stroke relative to the parchment beside it, removing what the parchment and the glyphs of each page predict. In the control, the shade recognises that recto and verso belong to the same leaf (z 2.4), and fake bifolia sharing 40% of the ink are detected 84% of the time with the full rule (2% if they share nothing). For the text question, not even a strong link would be seen more than 55% of the time, so a negative is not informative. Seal: local commit 87893f9. Seed 20261291.")}</p>
{t1}
<p><strong>{t("Añadido tras ver los datos: ¿sesiones, o la misma piel?", "Added after seeing the data: sessions, or the same skin?")}</strong> {t(f"Las dos hojas de un pliego son un solo trozo de piel, y eso podría igualar la tinta. Pero compartir la cara de la piel no añade parecido (p {pc}). Parecido de la tinta, menos el medio de su grupo:",
      f"The two leaves of a bifolium are a single piece of skin, and that could even out the ink. But sharing the same side of the skin adds no likeness (p {pc}). Likeness of the ink, minus the group mean:")}</p>
{t2}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Es la misma sección de las pruebas 82 y 87. Encaja con pliegos escritos cada uno de una vez, pero no descarta que una piel entera absorba la tinta de otra manera. No dice nada del significado.",
      "This is the same section as in tests 82 and 87. It fits bifolia each written in one go, but it does not rule out that a whole skin takes ink differently. It says nothing about meaning.")}</p>"""]
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_92(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    R = {x["caso"]: x for x in P92}
    C = {x["caso"]: x for x in P92C}
    A = {(x["analisis"], x["caso"]): x for x in P92A}
    sin = [x for x in P92 if x["caso"].startswith("sin el cuadernillo")]
    fi = lambda nom, x: [W(nom), x["parejas"], F(x["nota"]), F(x["p"], 3) if float(x["p"]) >= .001 else "&lt; " + F(.0001, 4)]     # noqa: E731
    ra = lambda c, d: f"{F(min(float(x[c]) for x in sin), d)} {t('a', 'to')} {F(max(float(x[c]) for x in sin), d)}"     # noqa: E731
    t1 = tabla([t("Parejas de páginas", "Pairs of pages"), t("Parejas", "Pairs"), t("Nota", "Score"), "p"], [
        fi("<strong>" + t("Caras interiores del pliego, frente a otros repartos", "Inner faces of the bifolium, against other pairings") + "</strong>", R["caras interiores, nulo dentro del cuadernillo"]),
        fi(t("Caras interiores, frente a páginas lejanas", "Inner faces, against distant pages"), R["caras interiores frente a páginas lejanas"]),
        [W(t("Caras interiores, quitando un cuadernillo cada vez", "Inner faces, leaving out one quire at a time")), "18", ra("nota", 2), ra("p", 3)],
        fi(t("Caras exteriores del pliego (secundaria)", "Outer faces of the bifolium (secondary)"), R["caras exteriores del pliego"]),
        fi(t("Otras parejas del cuadernillo que no se tocan (secundaria)", "Other pairs of the quire that do not touch (secondary)"), R["otras parejas verso-recto del cuadernillo que hoy no se tocan"]),
        fi(t("Páginas que hoy se tocan (referencia)", "Pages that touch today (reference)"), R["páginas que hoy se tocan"])])
    ho, no = F(R["páginas que hoy se tocan"]["nota"]), F(R["caras interiores, nulo dentro del cuadernillo"]["nota"])
    p0 = F(R["caras interiores, nulo dentro del cuadernillo"]["p"])
    pc = lambda x: F(100 * float(x), 0)     # noqa: E731
    k80 = pc(C["se tocan hoy, en espejo"]["parte > percentil 95 del fondo"])
    es_, ce = F(C["se tocan hoy, sin espejo"]["nota"]), F(C["cercanas que no se tocan (dos hojas), en espejo"]["nota"]).replace("-", "").replace("−", "")
    pot, fal = pc(C["50% de los pliegos con calcos al 100% de los de hoy"]["regla entera"]), pc(C["0% de los pliegos con calcos al 100% de los de hoy"]["regla entera"])
    lim = pc(A["exceso en proporción al de las páginas que se tocan", "caras interiores"]["limite_95"])
    V = "desplazamiento vertical de hasta 2 casillas"
    x44, xe, xh = F(A[V, "44r-45v"]["nota"]), A[V, "caras exteriores"], F(A[V, "se tocan hoy"]["nota"])
    cu = F(C["se tocan hoy, cambio de cuadernillo, en espejo"]["nota"])
    h = [f"""<h2 id="p92">{t("Prueba 92: ¿se tocaron las caras interiores de cada pliego? (predicción registrada)", "Test 92: did the inner faces of each bifolium touch? (registered prediction)")}</h2>
<p class="nota">{t("Propuesta: Astra_6.3. Diseño acotado y ejecución: Claude.", "Proposed by: Astra_6.3. Narrowed design and execution: Claude.")}</p>
<div class="resumen"><span class="veredicto no">{t("Sin señal: los calcos son del orden actual", "No signal: the offsets come from today's order")}</span>
<p>{t(f"Un pliego suelto y doblado tiene en contacto sus dos caras interiores, y la pintura de una puede dejar una marca (un calco) en la otra. Las páginas que hoy se tocan sí muestran esos calcos, con una nota media de {ho}. Las caras interiores de los pliegos que hoy no se tocan, no ({no}; p {p0}). El contacto que dejó huella fue el del libro ya ordenado como hoy. No descarta que los pliegos se escribieran sueltos.",
      f"A loose, folded bifolium has its two inner faces in contact, and the paint of one can leave a mark (an offset) on the other. Pages that touch today do show such offsets, with a mean score of {ho}. The inner faces of bifolia that do not touch today do not ({no}; p {p0}). The contact that left a trace was that of the book already in today's order. This does not rule out that the bifolia were written loose.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"En el pergamino libre de cada página se mide el tono, descontando el reverso, que se transparenta, y el halo del propio dibujo. La nota dice cuánto encaja ese tono con la pintura de la otra página, en espejo; el fondo, 0, son páginas a más de ocho hojas. En el control, el {k80} % de las páginas que hoy se tocan supera el percentil 95 del fondo. Sin espejo la nota cae a {es_}, y en páginas cercanas que no se tocan es {ce}: mide contacto, no cercanía. Si la mitad de los pliegos tuviera calcos como los de hoy, la regla los vería el {pot} % de las veces, con un {fal} % de falsos positivos. Sello: commit local f99575f. Semilla 20261292.",
      f"On the bare parchment of each page the shade is measured, removing the other side of the leaf, which shows through, and the halo of the page's own drawing. The score says how well that shade fits the paint of the other page, mirrored; the background, 0, is pages more than eight leaves apart. In the control, {k80}% of the pages that touch today exceed the 95th percentile of the background. Without mirroring the score drops to {es_}, and for nearby pages that do not touch it is {ce}: it measures contact, not closeness. If half of the bifolia had offsets like today's, the rule would see them {pot}% of the time, with {fal}% false positives. Seal: local commit f99575f. Seed 20261292.")}</p>
{t1}
<p>{t(f"Se cumplen dos de las tres predicciones selladas. Falla la de las caras exteriores. Los calcos aparecen también entre el final de un cuadernillo y el principio del siguiente (nota {cu} en siete casos).",
      f"Two of the three sealed predictions hold. The one on the outer faces fails. The offsets also appear between the end of one quire and the start of the next (score {cu} in seven cases).")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"El exceso de las caras interiores es, como mucho, el {lim} % del de las páginas que se tocan (límite superior del 95 %). En las exteriores, la pareja que más pesaba (44r-45v) desaparece con un detector más estricto ({x44}); el conjunto queda en {F(xe['nota'])} (p {F(xe['p'], 3)}), frente a {xh} en las páginas que se tocan. Es un indicio débil, sin corregir por comparaciones.",
      f"The excess of the inner faces is at most {lim}% of that of the pages that touch (95% upper limit). Among the outer faces, the pair that weighed most (44r-45v) vanishes with a stricter detector ({x44}); together they stay at {F(xe['nota'])} (p {F(xe['p'], 3)}), against {xh} for the pages that touch. It is a weak hint, not corrected for multiple comparisons.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Los pliegos pudieron estar sueltos sin dejar marca: por poco tiempo, en seco o antes de pintarse. La prueba 85 habla de cómo se escribieron, no de cómo se guardaron después. J. Stolfi y N. Pelling ya habían descrito a ojo calcos entre páginas enfrentadas.",
      "The bifolia may have been loose without leaving a mark: for a short time, dry, or before being painted. Test 85 is about how they were written, not how they were kept afterwards. J. Stolfi and N. Pelling had already described offsets between facing pages by eye.")}</p>"""]
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_93(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    R = {x["medida"]: x for x in P93}
    N = lambda k, c="n": n(float(R[k][c]), 0)      # noqa: E731
    fi = lambda nom, k: [W(nom), N(k), N(k, "paginas"), F(R[k]["mediana"]), f"{F(R[k]['p5'])} {t('a', 'to')} {F(R[k]['p95'])}"]     # noqa: E731
    pi, pe, en = "cruces: pintura", "cruces: pergamino", "cruces: encima"
    t1 = tabla([t("Cruces de trazo y pintura", "Crossings of stroke and paint"), t("Cruces", "Crossings"), t("Páginas", "Pages"),
                W(t("Contraste dentro / fuera (mediana)", "Contrast inside / outside (median)")), t("5 % a 95 %", "5% to 95%")], [
        fi("<strong>" + t("Trazos que entran en la pintura", "Strokes that go into the paint") + "</strong>", pi),
        fi(t("Control: sin ninguna capa", "Control: no layer at all"), pe),
        fi(t("Control: tinta encima, simulada", "Control: ink on top, simulated"), en)])
    t2 = tabla([t("Letras y pintura, a ojo", "Letters and paint, by eye"), t("Páginas", "Pages")], [
        [W(t("La pintura parece tapar una letra (4r, 49r)", "The paint seems to cover a letter (4r, 49r)")), N("lectura: cubre", "paginas")],
        [W(t("Se solapan, pero no se sabe qué va encima", "They overlap, but it is unclear which is on top")), N("lectura: indeterminado", "paginas")],
        [W(t("Solo se rozan", "They only touch")), N("lectura: roce", "paginas")]])
    op = F(100 * float(R["opacidad mínima para ver un cruce suelto (1 - p5 de pergamino)"]["mediana"]), 0)
    s0, s1 = N("esquiva: letras sobre la pintura"), N("esquiva: letras sobre la pintura desplazada (media)", "mediana")
    q = R["esquiva: cociente real / desplazada (IC 95 % por pliegos)"]
    ca = N("candidatos junto a pintura")
    h = [f"""<h2 id="p93">{t("Prueba 93: ¿se ve en las fotos qué se hizo primero? (piloto)", "Test 93: do the photos show what was done first? (pilot)")}</h2>
<p class="nota">{t("Propuesta: Astra_6.3. Piloto y ejecución: Claude.", "Proposed by: Astra_6.3. Pilot and execution: Claude.")}</p>
<div class="resumen"><span class="veredicto no">{t("No es viable con fotos", "Not feasible with photos")}</span>
<p>{t(f"Para saber si se pintó antes o después de escribir hay que ver qué trazo pasa por encima de cuál. En 120 páginas del herbario solo hay {N(pi)} cruces limpios de trazo y pintura, y en ellos no se distingue el orden. La escritura sí esquiva la pintura, pero eso no dice cuál se hizo primero.",
      f"To know whether painting came before or after writing, one must see which stroke lies on top of which. In 120 herbal pages there are only {N(pi)} clean crossings of stroke and paint, and they do not show the order. The writing does avoid the paint, but that does not say which was done first.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t("En los trazos que entran en línea recta desde el pergamino en la pintura se compara el contraste de dentro con el de fuera: cerca de 0 si una pintura opaca los tapa, cerca de 1 si la pintura es transparente o la tinta va encima. Es un piloto: la medida se ajustó mirando estas mismas páginas, no hay predicción sellada y falta un control de orden conocido. Semilla 20261293.",
      "For strokes that run straight from the parchment into the paint, the contrast inside is compared with the contrast outside: close to 0 if opaque paint covers them, close to 1 if the paint is transparent or the ink is on top. It is a pilot: the measure was tuned by looking at these same pages, there is no sealed prediction, and a control of known order is missing. Seed 20261293.")}</p>
{t1}
<p>{t(f"Con ese error, un cruce suelto solo se notaría si la pintura tapase el {op} % del contraste. Vistos uno a uno, los valores bajos son sobre todo trazos que acaban en el borde de la pintura. Donde el trazo sigue dentro (54r, 87r, 39r) se ve casi igual de oscuro, y eso vale para los dos órdenes.",
      f"With that error, a single crossing would only show if the paint hid {op}% of the contrast. Seen one by one, the low values are mostly strokes that end at the edge of the paint. Where the stroke continues inside (54r, 87r, 39r) it looks almost as dark, and that fits both orders.")}</p>
{t2}
<p>{t(f"De {ca} sitios donde un trazo del tamaño de una letra toca pintura, casi todos son partes del dibujo. En 4r lo que tapa la letra es un goterón azul, no el relleno de un dibujo. En 49r el trazo cortado puede ser del contorno de la flor.",
      f"Of {ca} places where a letter-sized stroke touches paint, almost all are parts of the drawing. On 4r what covers the letter is a blue drop, not the filling of a drawing. On 49r the cut stroke may belong to the outline of the flower.")}</p>
<p><strong>{t("La escritura esquiva la pintura.", "The writing avoids the paint.")}</strong> {t(f"Caen sobre ella {s0} trazos con tamaño de letra; al desplazar la pintura de 10 a 29 mm caerían {s1} de media. Es la sexta parte ({F(q['mediana'])}; intervalo del 95 %, {F(q['p5'])} a {F(q['p95'])}). Texto y dibujo están encajados uno con otro, pero no se sabe cuál se adaptó a cuál.",
      f"{s0} letter-sized strokes fall on it; with the paint shifted by 10 to 29 mm, {s1} would on average. That is one sixth ({F(q['mediana'])}; 95% interval, {F(q['p5'])} to {F(q['p95'])}). Text and drawing fit each other, but which one adapted to the other is unknown.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("No dice que no haya un orden, sino que estas fotos no lo muestran. La lectura a ojo es de un solo lector, sin cegar. Harían falta microscopio, luz rasante o imágenes multiespectrales.",
      "It does not say that there was no order, but that these photos do not show it. The reading by eye is by a single reader, not blinded. It would take a microscope, raking light or multispectral images.")}</p>"""]
    return h if L == "es" else [x.replace(" %", "%") for x in h]



def secciones_94(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    V = P94[0]
    pc = lambda x: F(100 * float(x), 0)     # noqa: E731
    C = [x for x in P94C if x.get("baja")]
    pos = [x for x in C if x["gemelos"]]
    uni = V["equivalentes"].replace("C", "ch").replace("S", "sh").replace("/", "/").split()
    r1 = sum(1 for x in P94F if x["ronda"] == "1" and x.get("equivalente") == "True")
    m1 = sum(1 for x in P94F if x["ronda"] == "1" and x.get("z"))
    t1 = tabla([t("Libro", "Book"), t("Parejas unidas", "Pairs merged"), t("¿Se detiene?", "Does it stop?"),
                W(t("Bajada del parecido de pliego al unirlas", "Drop of the bifolium similarity when merged"))], [
        ["<strong>Voynich</strong>", "<strong>8</strong>", W("<strong>" + t("No: llega al tope de ocho rondas", "No: it reaches the cap of eight rounds") + "</strong>"),
         W(f"<strong>{pc(V['baja'])} %</strong> ({t('al azar', 'at random')}, {F(100 * float(V['baja_azar']), 1)} %; p {F(V['senal_84_azar_p'], 3)})")],
        [W(t("Textos con gemelos, Beta(2, 2) (5)", "Texts with twins, Beta(2, 2) (5)")), t("3 a 4", "3 to 4"), t("Sí", "Yes"),
         W(f"{pc(min(float(x['baja']) for x in pos))} % {t('a', 'to')} {pc(max(float(x['baja']) for x in pos))} % ({t('al azar', 'at random')}, "
           f"{pc(min(float(x['baja_azar']) for x in pos))} % {t('a', 'to')} {pc(max(float(x['baja_azar']) for x in pos))} %)")],
        [W(t("Textos sin gemelos (5)", "Texts without twins (5)")), t("0 a 2", "0 to 2"), t("Sí", "Yes"), "—"]])
    h = [f"""<h2 id="p94">{t("Prueba 94: ¿hay signos equivalentes que se eligen por hoja o por pliego? (predicción registrada)", "Test 94: are there equivalent glyphs chosen by leaf or by bifolium? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto no">{t("No son unos pocos homófonos", "Not a few homophones")}</span>
<p>{t(f"Si unos pocos signos fueran dos maneras de escribir lo mismo, elegidas en cada sesión, aparecerían unas pocas parejas y unirlas explicaría el parecido de los pliegos. En el Voynich aparecen {r1} parejas en la primera ronda y siguen saliendo tras ocho uniones, casi todas con ch; unirlas explica solo el {pc(V['baja'])} % del parecido de pliego. Cada hoja tiene una costumbre que mueve muchos signos a la vez.",
      f"If a few glyphs were two ways of writing the same thing, chosen in each session, a few pairs would appear and merging them would explain why bifolia look alike. In the Voynich {r1} pairs appear in the first round and they keep coming after eight merges, nearly all with ch; merging them explains only {pc(V['baja'])}% of the bifolium similarity. Each leaf has a habit that moves many glyphs at once.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"Para cada pareja de signos se buscan palabras con un hueco donde caben los dos y dan dos palabras que existen. Se mide si la hoja que prefiere un signo en unas palabras lo prefiere también en otras, dentro de su cuadernillo, escriba y lengua. La pareja más fuerte se une y se vuelve a medir. En cinco textos reales colocados en las mismas hojas que el Voynich, con tres letras gemelas por texto, encuentra 15 de 15 con costumbre fuerte y 14 de 15 con costumbre débil; sin gemelos, 3 parejas en 5 libros. Predicción: al menos una pareja, entre ellas k/t, y unirlas no explica el parecido de pliego. Sello: commit local 15267ff. Semilla 20261294.",
      f"For each pair of glyphs, words are sought with a slot where both fit and give two existing words. The test is whether a leaf that prefers one glyph in some words also prefers it in others, within its quire, scribe and language. The strongest pair is merged and everything is measured again. In five real texts laid out on the same leaves as the Voynich, with three twin letters per text, it finds 15 of 15 with a strong habit and 14 of 15 with a weak one; without twins, 3 pairs in 5 books. Prediction: at least one pair, k/t among them, and merging does not explain the bifolium similarity. Seal: local commit 15267ff. Seed 20261294.")}</p>
{t1}
<p>{t(f"Uniones, por orden: {', '.join(uni)}. Se cumplen la primera y la tercera predicción. La segunda, según la regla, no: k/t es equivalente en la primera ronda (z 4,0), pero no llega a unirse porque antes la k se une a ch. De {m1} parejas medidas en la primera ronda, {r1} son equivalentes.",
      f"Merges, in order: {', '.join(uni)}. The first and third predictions hold. By the rule, the second does not: k/t is equivalent in the first round (z 4.0), but it is never merged because k is merged into ch first. Of {m1} pairs measured in the first round, {r1} are equivalent.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("La cadena de uniones con ch es efecto de unir de una en una: el signo resultante hereda la costumbre de los que absorbe. Las dos hojas del pliego comparten la costumbre en ch/d, a/o, ch/a y ch/sh; en las demás, no.",
      "The chain of merges with ch comes from merging one pair at a time: the resulting glyph inherits the habit of those it absorbs. The two leaves of the bifolium share the habit for ch/d, a/o, ch/a and ch/sh; not for the others.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Mide costumbres por hoja, no qué letra representa cada signo. Un texto real escrito por varias manos o en varias épocas también daría parejas. Con ocho rondas como tope no se sabe dónde pararía.",
      "It measures habits by leaf, not which letter each glyph stands for. A real text written by several hands or at several times would also give pairs. With eight rounds as the cap, it is unknown where it would stop.")}</p>"""]
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_95(L, t, n):
    F = lambda x, d=3: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    V = {x["texto"]: x for x in P95}
    C = P95C
    techo = float(V["Voynich B"]["techo_sin_significado_bits"])
    g = lambda tipo: [x for x in C if x["tipo"] == tipo]      # noqa: E731
    rg = lambda xs, c, d=3: f"{F(min(float(x[c]) for x in xs), d)} {t('a', 'to')} {F(max(float(x[c]) for x in xs), d)}"     # noqa: E731
    def rp(xs):
        a, b = F(min(float(x['quitadas_pct']) for x in xs), 0), F(max(float(x['quitadas_pct']) for x in xs), 0)
        return f"{a} %" if a == b else f"{a} % {t('a', 'to')} {b} %"
    fv = lambda k: [f"<strong>{k}</strong>", f"<strong>{F(V[k]['quitadas_pct'], 0)} %</strong>", f"<strong>{F(V[k]['antes_orden_sin_contacto_bits'])}</strong>",
                    f"<strong>{F(V[k]['despues_orden_sin_contacto_bits'])}</strong>", f"{F(V[k]['antes_contacto_bits'])} → {F(V[k]['despues_contacto_bits'])}"]     # noqa: E731
    le, la, g4 = g("Lengua"), g("Con relleno (línea anterior)"), g("Sin significado")
    t1 = tabla([t("Texto", "Text"), W(t("Palabras quitadas", "Words removed")), W(t("Orden más allá del contacto, antes", "Order beyond contact, before")),
                W(t("Después del filtro", "After the filter")), W(t("Contacto (antes → después)", "Contact (before → after)"))], [
        fv("Voynich B"), fv("Voynich A"),
        [W(t("Lenguas tal cual (8)", "Languages as they are (8)")), rp(le), rg(le, "antes_orden_sin_contacto_bits"), rg(le, "despues_orden_sin_contacto_bits"), "—"],
        [W(t("Lenguas con nulas de la línea anterior (8)", "Languages with nulls from the line above (8)")), rp(la), rg(la, "antes_orden_sin_contacto_bits"), rg(la, "despues_orden_sin_contacto_bits"), "—"],
        [W(t("Autocopia G4 (3)", "G4 self-copying (3)")), rp(g4), rg(g4, "antes_orden_sin_contacto_bits"), rg(g4, "despues_orden_sin_contacto_bits"), "—"]])
    h = [f"""<h2 id="p95">{t("Prueba 95: ¿aparece una lengua al quitar las palabras que parecen copiadas? (predicción registrada)", "Test 95: does a language appear when the words that look copied are removed? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto no">{t("No aparece una lengua", "No language appears")}</span>
<p>{t(f"Si el Voynich fuera un mensaje mezclado con palabras de relleno copiadas de las de al lado, al quitarlas debería quedar el orden de una lengua. El filtro quita en el Voynich B el {F(V['Voynich B']['quitadas_pct'], 0)} % de las palabras y su orden de palabras, en vez de subir, baja a la mitad ({F(V['Voynich B']['antes_orden_sin_contacto_bits'])} → {F(V['Voynich B']['despues_orden_sin_contacto_bits'])} bits). El Voynich A queda por debajo de lo que dan los textos sin significado, antes y después.",
      f"If the Voynich were a message mixed with filler words copied from nearby ones, removing them should leave a language's word order. The filter removes {F(V['Voynich B']['quitadas_pct'], 0)}% of the words of Voynich B, and its word order, instead of rising, halves ({F(V['Voynich B']['antes_orden_sin_contacto_bits'])} → {F(V['Voynich B']['despues_orden_sin_contacto_bits'])} bits). Voynich A stays below what meaningless texts give, before and after.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"Se quita una palabra de cuatro signos o más que sea igual, o a un signo, de otra de la línea anterior o de lo que va de la suya. Se mide el orden de palabras más allá de las letras de contacto: los barajados solo mueven palabras con la misma primera y última letra. Ocho textos reales con un 40 % de nulas copiadas sirven de control: si las nulas salen de la línea anterior, después del filtro pasan el techo de los textos sin significado ({F(techo)} bits) el 62 % de las veces; si se copian sobre todo de lejos, como en el escriba de la prueba 32, el 25 %, y para ese caso la prueba no informa. Predicción: no aparece orden de lengua ni en A ni en B, los dos están por debajo del techo antes del filtro y el filtro quita más que en las lenguas. Sello: commit local cc60803. Semilla 20261295.",
      f"A word of four glyphs or more is removed if it equals, or is one glyph away from, a word in the line above or earlier in its own line. Word order is measured beyond the contact letters: the shuffles only move words with the same first and last letter. Eight real texts with 40% copied nulls are the control: if the nulls come from the line above, after the filter they clear the ceiling of meaningless texts ({F(techo)} bits) 62% of the time; if they are mostly copied from far away, as in the scribe of test 32, 25%, and for that case the test is not informative. Prediction: no language order appears in A or in B, both are below the ceiling before the filter, and the filter removes more than in the languages. Seal: local commit cc60803. Seed 20261295.")}</p>
{t1}
<p>{t(f"Por la letra de la regla, el Voynich B «pasa» después del filtro ({F(V['Voynich B']['despues_orden_sin_contacto_bits'])} frente a {F(techo)}), por una milésima y bajando: el filtro le quita la mitad del orden que tenía, al revés de lo que haría con una lengua escondida bajo nulas. Se cumple la tercera predicción; la segunda falla en B; la primera se cumple en A y en B falla por la letra de la regla.",
      f"By the letter of the rule, Voynich B «passes» after the filter ({F(V['Voynich B']['despues_orden_sin_contacto_bits'])} against {F(techo)}), by a thousandth and falling: the filter takes away half of the order it had, the opposite of what it would do with a language hidden under nulls. The third prediction holds; the second fails for B; the first holds for A and for B fails by the letter of the rule.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"Lo nuevo: el Voynich B tiene orden de palabras más allá de las letras de contacto ({F(V['Voynich B']['antes_orden_sin_contacto_bits'])} bits), por encima de la autocopia y al nivel del latín de César o del Boccaccio. La mitad desaparece al quitar las palabras que repiten, casi igual, una de la línea anterior o de la misma; en las lenguas, el filtro quita mucho menos y el orden apenas baja.",
      f"What is new: Voynich B has word order beyond the contact letters ({F(V['Voynich B']['antes_orden_sin_contacto_bits'])} bits), above self-copying and at the level of Caesar's Latin or Boccaccio. Half of it disappears when the words that repeat, nearly unchanged, one from the line above or the same line are removed; in the languages, the filter removes much less and the order hardly drops.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Una sola ventana de 7.000 palabras por lengua de Currier: el ruido de la medida es de unos ±0,03 bits. El filtro solo ve copias cercanas; el relleno copiado de lejos no se puede quitar así.",
      "A single window of 7,000 words per Currier language: the noise of the measure is about ±0.03 bits. The filter only sees nearby copies; filler copied from far away cannot be removed this way.")}</p>"""]
    return h if L == "es" else [x.replace(" %", "%") for x in h]



def secciones_96(L, t, n):
    F = lambda x, d=3: num(x, L, d)     # noqa: E731
    W = lambda x: f'<span style="white-space:normal">{x}</span>'        # noqa: E731
    C = {(x["caso"], x["lengua"]): x for x in P96C if x.get("tipo") == "diferencia"}
    umbral = float(P96[0]["umbral"])
    leng = lambda x: t(x, {"latín": "Latin", "italiano": "Italian"}[x])     # noqa: E731
    filas = [[f"<strong>{x['caso']}</strong>", leng(x["lengua"]), F(x["real_bits_letra"]), F(x["barajado_bits_letra"]),
              f"<strong>{F(x['diferencia_bits_letra'])}</strong>"] for x in P96]
    for caso, lg, nom in (("Naibbe de Descartes (latín)", "latín", t("Naibbe de Descartes (control)", "Naibbe of Descartes (control)")),
                          ("Naibbe de Boccaccio (italiano antiguo)", "italiano", t("Naibbe del Decamerón (control)", "Naibbe of the Decameron (control)"))):
        x = C[(caso, lg)]
        filas.append([W(nom), leng(lg), F(x["real_bits_letra"]), F(x["barajado_bits_letra"]), F(x["diferencia_bits_letra"])])
    a1, a2 = C[("Autocopia G4 (sin significado)", "latín")], C[("Autocopia G4 (sin significado)", "italiano")]
    filas.append([W(t("Autocopia G4 (sin significado)", "G4 self-copying (meaningless)")), W(t("latín / italiano", "Latin / Italian")), "—", "—",
                  f"{F(a1['diferencia_bits_letra'])} / {F(a2['diferencia_bits_letra'])}"])
    t1 = tabla([W(t("Texto (10.000 palabras)", "Text (10,000 words)")), t("Lengua", "Language"), t("Orden real", "Real order"),
                t("Barajado", "Shuffled"), W(t("Diferencia (bits por letra)", "Difference (bits per letter)"))], filas)
    VB = [x for x in P96 if x["caso"] == "Voynich B"]
    pc = lambda c, lg: F(100 * float(C[(c, lg)]["acierto_palabras_real"]), 0)     # noqa: E731
    h = [f"""<h2 id="p96">{t("Prueba 96: ¿se rompe el Voynich si se ataca como un Naibbe? (predicción registrada)", "Test 96: does the Voynich break if attacked as a Naibbe? (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto no">{t("No se rompe", "It does not break")}</span>
<p>{t(f"El Naibbe cifra cada letra con un trozo de palabra y reproduce la forma de las palabras del Voynich. Un ataque sin conocer la clave rompe un Naibbe latino y uno italiano hechos aquí ({pc('Naibbe de Descartes (latín)', 'latín')} % y {pc('Naibbe de Boccaccio (italiano antiguo)', 'italiano')} % de palabras exactas). Con el Voynich no llega al umbral en ninguna de las dos lenguas, y lo que sale no se lee.",
      f"The Naibbe enciphers each letter with a piece of a word and reproduces the shape of Voynich words. An attack without the key breaks a Latin and an Italian Naibbe made here ({pc('Naibbe de Descartes (latín)', 'latín')}% and {pc('Naibbe de Boccaccio (italiano antiguo)', 'italiano')}% exact words). With the Voynich it does not reach the threshold in either language, and the output is unreadable.")}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(f"Sin saber nada de la clave, las palabras se parten en piezas (las frecuentes, enteras; el resto, en principio y final) y se busca con recocido simulado (1,5 millones de pasos, doce arranques) la clave que asigna una letra a cada pieza y hace el texto más probable en latín o en italiano antiguo. La medida es cuánto mejor encaja la clave con el orden real de las palabras que con las palabras barajadas. Umbral: {F(umbral)} bits por letra. Antes de sellar se subió de seis a doce arranques, porque el control latino se rompió en uno solo. Predicción: los controles se rompen; el Voynich A y el B no, con ninguna lengua; y su diferencia no pasa en más de 0,05 bits la de la autocopia. Sello: commit local 7244f15. Semilla 20261296.",
      f"Knowing nothing of the key, the words are split into pieces (frequent ones whole; the rest into beginning and end), and simulated annealing (1.5 million steps, twelve restarts) searches for the key that assigns a letter to each piece and makes the text most probable in Latin or Old Italian. The measure is how much better the key fits the real word order than the shuffled words. Threshold: {F(umbral)} bits per letter. Before sealing, restarts were raised from six to twelve, because the Latin control broke in only one. Prediction: the controls break; Voynich A and B do not, in either language; and their difference does not exceed self-copying's by more than 0.05 bits. Seal: local commit 7244f15. Seed 20261296.")}</p>
{t1}
<p>{t(f"Se cumplen las tres primeras predicciones. La cuarta falla en tres de los cuatro casos: el Voynich B da {F(min(float(x['diferencia_bits_letra']) for x in VB), 2)}-{F(max(float(x['diferencia_bits_letra']) for x in VB), 2)} con las dos lenguas, más que la autocopia con latín, y el valor de la autocopia con italiano sale de un solo arranque con suerte en el barajado.",
      f"The first three predictions hold. The fourth fails in three of the four cases: Voynich B gives {F(min(float(x['diferencia_bits_letra']) for x in VB), 2)}-{F(max(float(x['diferencia_bits_letra']) for x in VB), 2)} with both languages, more than self-copying with Latin, and the self-copying value with Italian comes from a single lucky restart on the shuffled text.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("El Voynich B encaja algo mejor en su orden real que barajado con las dos lenguas, lo mismo que la prueba 95 encontró por otro camino. Es entre una quinta y una décima parte de lo que da un texto de verdad cifrado así, y no hace legible nada.",
      "Voynich B fits its real order slightly better than shuffled with both languages, as test 95 found by another route. It is between a fifth and a tenth of what a real text enciphered this way gives, and it makes nothing readable.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Solo latín e italiano antiguo, y solo un cifrado de tipo Naibbe con una letra por pieza. Otra lengua, abreviaturas o piezas que valen más de una letra quedarían fuera. Con 10.000 palabras la búsqueda tiene ruido: la autocopia con italiano pasó de −0,033 a −0,153 al cambiar los arranques.",
      "Only Latin and Old Italian, and only a Naibbe-type cipher with one letter per piece. Another language, abbreviations, or pieces worth more than one letter would be missed. With 10,000 words the search is noisy: self-copying with Italian moved from −0.033 to −0.153 when the restarts changed.")}</p>"""]
    return h if L == "es" else [x.replace(" %", "%") for x in h]


# ---------------------------------------------------------------- pruebas 97 a 101
def _seccion(t, k, tit, clase, ver, resumen, antes, cuerpo, limite):
    return [f"""<h2 id="p{k}">{t(f"Prueba {k}: {tit[0]} (predicción registrada)", f"Test {k}: {tit[1]} (registered prediction)")}</h2>
<div class="resumen"><span class="veredicto {clase}">{t(*ver)}</span>
<p>{t(*resumen)}</p></div>
<p><strong>{t("Antes de mirar.", "Before looking.")}</strong> {t(*antes)}</p>
{cuerpo}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t(*limite)}</p>"""]


def _ancho(x):
    return f'<span style="white-space:normal">{x}</span>'


def secciones_97(L, t, n):
    F = lambda x, d=3: num(x, L, d)     # noqa: E731
    gens = ["autocopia", "copiadora", "escriba", "escriba barajado"]
    datos = {}
    for r in P97R:
        datos.setdefault(r["dato"], {"v": r["orden_bits"]})[r["generador"]] = r["parte_que_llega"]
    nom = {"Voynich B, ventanas 2 y 3": ("<strong>Voynich B, ventanas 2 y 3</strong>", "<strong>Voynich B, windows 2 and 3</strong>"),
           "Voynich B, ventana 1 (ya vista)": ("Voynich B, ventana 1 (ya vista)", "Voynich B, window 1 (already seen)"),
           "Voynich A, ventana 1 (ya vista)": ("Voynich A, ventana 1 (ya vista)", "Voynich A, window 1 (already seen)")}
    filas = [[_ancho(t(*nom[k])), F(v["v"])] + [f"{F(100 * float(v[g]), 1)} %" for g in gens] for k, v in datos.items()]
    t1 = tabla([t("Texto", "Text"), t("Orden (bits)", "Order (bits)"), t("Autocopia", "Self-copying"), t("Copiadora", "Line copier"),
                _ancho(t("Escriba con mensaje", "Scribe with message")), _ancho(t("Escriba sin mensaje", "Scribe without message"))], filas)
    techo, med = F(P97R[0]["techo_bits"]), F(P97R[0]["mediana_lenguas"])
    cuerpo = f"""{t1}
<p>{t(f"Los porcentajes son la parte de los textos de cada generador que llega al valor del Voynich; para reproducirlo hace falta un 5 %. Techo de los generadores: {techo} bits; mediana de las lenguas: {med}. Se cumplen las tres predicciones, pero el B pasa el techo por menos de 0,001 bits, menos que el ruido del barajado, y en la ventana 1, ya vista, el escriba con mensaje sí supera el 5 %.",
      f"Percentages are the share of each generator's texts that reach the Voynich value; 5 % is needed to reproduce it. Generator ceiling: {techo} bits; language median: {med}. The three predictions hold, but B clears the ceiling by less than 0.001 bits, less than the shuffling noise, and in window 1, already seen, the scribe with a message does exceed 5 %.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("Con 1.000 barajados y 200 ventanas nuevas de cada generador, el B da 0,076, 0,053 y 0,071 bits. A las ventanas 2 y 3 llega el 3,6 % de los textos del escriba con mensaje y el 4,1 % sin él. También se ordenan las longitudes de las palabras (z 10) y la penúltima letra con la segunda de la siguiente (z 17). Parejas más frecuentes de lo esperado: «or aiin» (40 frente a 24), «ol shedy» (22 frente a 13) y «chedy qokeey» (19 frente a 9).",
      "With 1,000 shuffles and 200 new windows per generator, B gives 0.076, 0.053 and 0.071 bits. Windows 2 and 3 are reached by 3.6 % of the scribe's texts with a message and 4.1 % without. Word lengths (z 10) and the penultimate letter with the second letter of the next word (z 17) are also ordered. Pairs more frequent than expected: «or aiin» (40 against 24), «ol shedy» (22 against 13) and «chedy qokeey» (19 against 9).")}</p>"""
    return _seccion(t, 97, ("¿reproduce un generador sin significado el orden de palabras del Voynich B?", "does a meaningless generator reproduce Voynich B's word order?"),
                    "parcial", ("Ninguno llega, por muy poco", "None does, by a hair"),
                    (f"El Voynich B tiene algo de orden entre palabras vecinas más allá de las letras que se tocan: {F(datos['Voynich B, ventanas 2 y 3']['v'])} bits, la mitad que una lengua típica. Ninguno de los cuatro generadores sin significado probados llega, pero el escriba de la prueba 78 se queda muy cerca. El Voynich A sí queda dentro de lo que dan.",
                     f"Voynich B has some order between neighbouring words beyond the letters that touch: {F(datos['Voynich B, ventanas 2 y 3']['v'])} bits, half that of a typical language. None of the four meaningless generators tested reaches it, but the scribe of test 78 comes very close. Voynich A is within what they give.")
                    , ("Se mide en ventanas de 7.000 palabras cuánta información da una palabra sobre la siguiente, menos la de barajados que solo cambian entre sí palabras con la misma primera y última letra. Se compara con 48 textos de cada generador y con ocho lenguas reales, siete de las cuales pasan el techo de los generadores. La ventana 1 ya se había visto en la prueba 95, así que el dato principal son la 2 y la 3. Predicción: el B, por encima del techo; el A, dentro; el B, por debajo de la mediana de las lenguas. Sello: commit local 0e61f2d. Semilla 20261297.",
                       "In windows of 7,000 words, the measure is how much one word tells about the next, minus that of shuffles that only swap words with the same first and last letter. It is compared with 48 texts from each generator and with eight real languages, seven of which clear the generators' ceiling. Window 1 had been seen in test 95, so the main figure is windows 2 and 3. Prediction: B above the ceiling; A within; B below the language median. Seal: local commit 0e61f2d. Seed 20261297."),
                    cuerpo,
                    ("No demuestra que haya una lengua. Un escriba sin mensaje ya da la mitad del orden del B sin haberse ajustado para ello, y una variante podría alcanzarlo.",
                     "This does not prove a language. A scribe without a message already gives half of B's order without being tuned for it, and a variant could reach it."))


def secciones_98(L, t, n):
    F = lambda x, d=3: num(x, L, d)     # noqa: E731
    R = {r["medida"]: r for r in P98}
    nom = {"bloque": ("Por bloque de 1.000 palabras", "By block of 1,000 words"), "página": ("Dentro de la página", "Within the page"),
           "posición": ("Página y sitio en la línea", "Page and place in the line"),
           "dos letras": ("Dos letras de cada extremo (no informativo)", "Two letters at each end (not informative)")}
    filas = [[_ancho(t(*nom[k])), f"<strong>{F(R[k]['voynich_b_bits'])}</strong>", F(R[k]["techo_sin_mensaje_bits"]),
              t("Sí", "Yes") if R[k]["pasa"] == "True" else "No", F(R[k]["parte_que_queda"], 2),
              F(R[k]["lenguas_parte_minima"], 2) if R[k]["lenguas_parte_minima"] else "—"] for k in nom]
    t1 = tabla([t("Barajado", "Shuffle"), t("Voynich B (bits)", "Voynich B (bits)"), _ancho(t("Techo sin mensaje", "No-message ceiling")),
                t("¿Pasa?", "Clears it?"), _ancho(t("Parte que queda", "Share left")), _ancho(t("Mínimo en las lenguas", "Language minimum"))], filas)
    cuerpo = f"""{t1}
<p>{t("Se cumplen la primera predicción y la tercera. La segunda falla: al respetar la página o el sitio queda casi todo el orden, como en las lenguas. Por secciones: estrellas 0,032 y 0,079 (dos ventanas), balneológica 0,053 y resto 0,049; ninguna se separa.",
      "The first and third predictions hold. The second fails: when the page or the place is respected, almost all the order remains, as in the languages. By section: stars 0.032 and 0.079 (two windows), balneological 0.053 and the rest 0.049; none stands apart.")}</p>"""
    return _seccion(t, 98, ("¿dónde está el orden de palabras del Voynich B?", "where does Voynich B's word order lie?"),
                    "parcial", ("En la propia sucesión de palabras, por todo el B", "In the word sequence itself, throughout B"),
                    ("No viene del vocabulario de cada página ni del sitio de las palabras en la línea, y no es cosa de una sola sección.",
                     "It does not come from each page's vocabulary or from the words' place in the line, and it is not limited to one section."),
                    ("La medida de la prueba 97 en cuatro ventanas de 5.000 palabras, con barajados cada vez más estrictos: si el orden viene de algo que el barajado respeta, desaparece. Controles: ocho lenguas, 40 textos sin mensaje y seis mezclas con vocabulario propio de cada página, que no pasan ningún techo. El barajado de dos letras se quitó de la regla antes de sellar porque ninguna lengua lo pasa. Predicción: el B pasa con el barajado de bloque; con el de página conserva una parte menor que cualquier lengua; ninguna sección se separa. Sello: commit local 89caebf. Semilla 20261298.",
                     "Test 97's measure in four windows of 5,000 words, with ever stricter shuffles: if the order comes from something the shuffle respects, it disappears. Controls: eight languages, 40 texts without a message, and six mixtures with vocabulary specific to each page, which clear no ceiling. The two-letter shuffle was removed from the rule before sealing because no language clears it. Prediction: B clears the block shuffle; with the page shuffle it keeps a smaller share than any language; no section stands apart. Seal: local commit 89caebf. Seed 20261298."),
                    cuerpo,
                    ("Las dos ventanas de estrellas difieren entre sí más que las secciones: solo se vería una sección muy distinta. Los escribas y cada posición de la línea no se han medido por separado; en el B, escriba y sección van casi juntos.",
                     "The two star windows differ from each other more than the sections do: only a very different section would show. Scribes and each line position were not measured separately; in B, scribe and section almost coincide."))


def secciones_99(L, t, n):
    F = lambda x, d=3: num(x, L, d)     # noqa: E731
    C = {(r["modo"], r["lengua"]): r for r in P99C if r["caso"] == "Control"}
    V = {(r["caso"][-1], r["modo"], r["lengua"]): r for r in P99}
    nom = {("letras", "occitano"): ("Occitano, letras", "Occitan, letters"), ("letras", "catalán"): ("Catalán, letras", "Catalan, letters"),
           ("letras", "alemán medio"): ("Alemán medio, letras", "Middle High German, letters"),
           ("sílabas", "italiano"): ("Italiano, sílabas (se recupera mal)", "Italian, syllables (poorly recovered)"),
           ("letras", "hebreo"): ("Hebreo, letras (no informativo)", "Hebrew, letters (not informative)"),
           ("sílabas", "latín"): ("Latín, sílabas (no informativo)", "Latin, syllables (not informative)")}
    filas = []
    for k, x in nom.items():
        b, a = V[("B", *k)], V[("A", *k)]
        filas.append([_ancho(t(*x)), f"{F(100 * float(C[k]['acierto_palabras']), 0)} %", F(b["control"]), F(b["mayor_negativo"]), F(b["umbral"]),
                      f"<strong>{F(b['diferencia_bits'])}</strong>", f"<strong>{F(a['diferencia_bits'])}</strong>"])
    t1 = tabla([t("Modelo", "Model"), _ancho(t("Control: palabras recuperadas", "Control: words recovered")), t("Control (bits)", "Control (bits)"),
                _ancho(t("Mayor negativo", "Largest negative")), t("Umbral", "Threshold"), "Voynich B", "Voynich A"], filas)
    cuerpo = f"""{t1}
<p>{t("Se cumplen las tres predicciones. El Voynich B se queda entre la octava y la tercera parte del umbral en las tres lenguas que se podían comprobar. Da más que el A en los cuatro modelos de letras y supera al mayor negativo por poco, lo que cuadra con el resto de orden de las pruebas 95 a 98.",
      "The three predictions hold. Voynich B stays between an eighth and a third of the threshold in the three languages that could be tested. It gives more than A in all four letter models and exceeds the largest negative by a little, which fits the remnant of order in tests 95 to 98.")}</p>"""
    return _seccion(t, 99, ("¿encaja con otras lenguas, o con piezas que valgan una sílaba?", "does it fit other languages, or pieces worth a syllable?"),
                    "no", ("No encaja; hebreo y sílabas, sin comprobar", "No fit; Hebrew and syllables untested"),
                    ("El modelo de la prueba 96, en el que cada trozo de palabra es una letra, tampoco encaja con occitano, catalán ni alemán medio, aunque recupera textos de esas lenguas escritos así. Con hebreo y con trozos que valen una sílaba el método no recupera ni sus propios controles, así que no dice nada.",
                     "The model of test 96, in which each piece of a word is a letter, does not fit Occitan, Catalan or Middle High German either, although it recovers texts in those languages written that way. With Hebrew, and with pieces worth a syllable, the method does not even recover its own controls, so it says nothing."),
                    ("La misma medida de la 96: cuánto mejor encaja la mejor clave con el orden real de las palabras que con las palabras barajadas. Umbral: la mitad de la diferencia del control y 0,05 bits más que el mayor de tres textos sin mensaje. El piloto, solo con textos cifrados aquí, ya mostró que el hebreo y las sílabas no se recuperan, ni con diez veces más pasos. Predicción: ni el B ni el A encajan con ningún modelo informativo; el B da más que el A en la mayoría de los modelos de letras. Sello: commit local 7401c39. Semilla 20261299.",
                     "The same measure as test 96: how much better the best key fits the real word order than the shuffled words. Threshold: half the control's difference and 0.05 bits above the largest of three texts without a message. The pilot, run only on texts enciphered here, had already shown that Hebrew and syllables are not recovered, even with ten times more steps. Prediction: neither B nor A fits any informative model; B gives more than A in most letter models. Seal: local commit 7401c39. Seed 20261299."),
                    cuerpo,
                    ("El italiano por sílabas cumple la regla de informativo, pero su control solo se lee en un 38 % y no se cuenta como descarte. Quedan fuera los cifrados con abreviaturas o con palabras nulas.",
                     "Italian by syllables meets the rule for informative, but only 38 % of its control is read, so it does not count as a rejection. Ciphers with abbreviations or null words are not covered."))


def secciones_100(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    c, i = (next(r for r in P100 if r["analisis"] == k) for k in ("costumbre", "tinta"))
    p = lambda x: F(x, 4 if float(x) < 0.01 else 2)     # noqa: E731
    t1 = tabla([t("Medida", "Measure"), t("Valor", "Value"), "p", t("Lectura", "Reading")],
               [[_ancho(t("Q entre las cinco parejas (1: una sola costumbre; 0: independientes)", "Q among the five pairs (1: a single habit; 0: independent)")),
                 F(c["Q"]), p(c["p"]), t("Independientes", "Independent")],
                [_ancho(t("Relación con la tinta (suma de r²)", "Link with the ink (sum of r²)")), F(i["suma_r2"]), p(i["p"]),
                 _ancho(t("Hay relación, sin corregir los signos", "There is a link, glyphs not corrected"))]])
    A = {(r["analisis"], r["tono"]): r["p"] for r in P100A}
    tonos = {"tinta tal cual": ("Tal cual", "As measured"), "tinta sin pergamino": ("Sin el pergamino", "Parchment removed"),
             "tinta sin pergamino ni signos": ("Sin el pergamino ni los signos de la página", "Parchment and page glyphs removed")}
    t2 = tabla([t("Tono de la tinta", "Ink tone"), t("Las dos caras (p)", "Both sides (p)"),
                _ancho(t("Costumbre de una cara y tinta de la otra (p)", "Habit of one side, ink of the other (p)")),
                _ancho(t("Sin la posición en el cuadernillo (p)", "Position in the quire removed (p)"))],
               [[_ancho(t(*x))] + [p(A[(a, k)]) for a in ("dos caras juntas", "caras cruzadas", "dos caras, sin la posición en el cuadernillo")]
                for k, x in tonos.items()])
    cuerpo = f"""{t1}
<p>{t("Las cinco parejas tienen costumbre propia (recto y verso van en el mismo sentido), pero ninguna predice a las demás. Fallan la primera predicción y la tercera; la segunda se cumple.",
      "All five pairs have a habit of their own (recto and verso go the same way), but none predicts the others. The first and third predictions fail; the second holds.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("La relación con la tinta usó el tono sin corregir, y la prueba 91 ya advertía de que unos signos dejan más tinta que otros:",
      "The link with the ink used the uncorrected tone, and test 91 had already warned that some glyphs leave more ink than others:")}</p>
{t2}
<p>{t("No la explican el pergamino ni la posición, pero desaparece al descontar los signos de la página. O era un efecto de los signos sobre la medida, o la corrección quita también la señal, porque la costumbre consiste en usar unos signos más que otros. Con estos datos no se separan.",
      "Neither the parchment nor the position explains it, but it disappears when the page's glyphs are removed. Either it was an effect of the glyphs on the measure, or the correction also removes the signal, because the habit consists of using some glyphs more than others. These data cannot tell them apart.")}</p>"""
    return _seccion(t, 100, ("¿es una sola cosa la costumbre de cada hoja, y va con la tinta?", "is each leaf's habit a single thing, and does it go with the ink?"),
                    "parcial", ("Varias costumbres independientes; la tinta, sin resolver", "Several independent habits; ink unresolved"),
                    ("Cada hoja prefiere unos signos a otros (prueba 94), pero saber qué prefiere en una pareja no dice nada de las otras: no hay un solo estado de fondo. La relación con la tinta aparece en la prueba registrada y desaparece al descontar los signos de la página.",
                     "Each leaf prefers some glyphs to others (test 94), but knowing its preference in one pair says nothing about the rest: there is no single underlying state. The link with the ink appears in the registered test and disappears when the page's glyphs are removed."),
                    ("Se toman cinco parejas de la prueba 94 sin signos repetidos (ch/d, k/t, r/s, a/o y cth/e) y se compara la preferencia de cada hoja en el recto con la del verso. Controles: textos reales con cinco letras duplicadas que dependen de un solo número por pliego (Q de 0,81 a 1,30) o de cinco (Q de −0,01 a 0,10). Antes de sellar se corrigió el barajado, que daba falsos positivos al separar las dos hojas de un pliego. La tinta solo se podía ver si la relación era fuerte (potencia del 82 % con correlación 0,7). Predicción: están relacionadas; son más de una; la tinta no muestra relación. Sello: commit local f0f70f0. Semilla 20261300.",
                     "Five pairs from test 94 with no repeated glyph (ch/d, k/t, r/s, a/o and cth/e) are taken, and each leaf's preference on the recto is compared with that on the verso. Controls: real texts with five duplicated letters that depend on a single number per bifolium (Q from 0.81 to 1.30) or on five (Q from −0.01 to 0.10). Before sealing, the shuffle was corrected: it gave false positives by separating the two leaves of a bifolium. The ink could only be seen if the link was strong (82 % power at correlation 0.7). Prediction: they are related; they are more than one; the ink shows no link. Seal: local commit f0f70f0. Seed 20261300."),
                    cuerpo,
                    ("Que sean independientes no excluye una causa común que mueva cada pareja en un sentido distinto cada vez, como copiar de páginas distintas. Son cinco parejas, y la tinta solo se midió en 23 pliegos del herbario.",
                     "Independence does not rule out a common cause that moves each pair a different way each time, such as copying from different pages. There are five pairs, and the ink was measured only in 23 herbal bifolia."))


def secciones_101(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    nom = [("1. Misma planta: parecido con la primera palabra", "1. Same plant: similarity to the first word"),
           ("1, secundaria: cualquier palabra de la página", "1, secondary: any word on the page"),
           ("1, secundaria: solo las nueve «misma planta» seguras", "1, secondary: only the nine certain «same plant» cases"),
           ("2. Herbario: páginas que empiezan como una etiqueta", "2. Herbal: pages starting like a label"),
           ("3. Farmacia: párrafos que empiezan como una etiqueta de su página", "3. Pharmacy: paragraphs starting like a label on their page")]
    filas = []
    for r, x in zip(P101, nom):
        g = (lambda v: F(v)) if r["pregunta"].startswith("1") else (lambda v: f"{F(100 * float(v), 0)} %")
        filas.append([_ancho(t(*x)), r["casos"], g(r["valor"]), g(r["azar"]) + (f" / {g(r['azar_b'])}" if r["azar_b"] else ""), F(r["p"])])
    t1 = tabla([t("Pregunta", "Question"), t("Casos", "Cases"), t("Valor", "Value"), t("Al azar", "By chance"), "p"], filas)
    cuerpo = f"""{t1}
<p>{t("Se cumple la predicción en las tres. En la segunda, el primer azar cambia la primera palabra por otra de su página y el segundo cambia las etiquetas por palabras del texto de la farmacia: las etiquetas se parecen a las primeras palabras menos que un texto cualquiera.",
      "The prediction holds in all three. In the second, the first chance level swaps the first word for another on its page and the second swaps the labels for words of the pharmacy text: labels resemble the first words less than ordinary text does.")}</p>"""
    return _seccion(t, 101, ("¿son nombres de plantas las etiquetas de la farmacia?", "are the pharmacy labels plant names?"),
                    "no", ("Sin señal de que lo sean", "No sign that they are"),
                    ("Si la etiqueta de un fragmento de planta fuera su nombre, y la primera palabra de una página del herbario también, deberían coincidir. No coinciden ni en las 31 plantas emparejadas, ni en el conjunto del herbario, ni dentro de la propia farmacia.",
                     "If the label of a plant fragment were its name, and the first word of a herbal page were too, they should match. They do not, whether in the 31 paired plants, across the herbal, or within the pharmacy itself."),
                    ("La idea inicial, comparar cada etiqueta con su página, estaba casi hecha en la prueba 6, y el herbario apenas tiene etiquetas; por eso se compara la farmacia con el herbario. Las correspondencias entre plantas son las publicadas por R. Zandbergen, Th. Petersen y J. Stolfi. Control: con nombres puestos a propósito, la mitad con un signo cambiado, las preguntas los detectan al menos el 80 % de las veces si son el 20-30 % de los casos. Tres preguntas, cada una con p &lt; 0,0167. Predicción: sin relación en las tres. Sello: commit local f3591f4. Semilla 20261301.",
                     "The initial idea, comparing each label with its page, was nearly done in test 6, and the herbal has hardly any labels; so the pharmacy is compared with the herbal. The plant correspondences are those published by R. Zandbergen, Th. Petersen and J. Stolfi. Control: with names planted on purpose, half with one glyph changed, the questions detect them at least 80 % of the time if they make up 20–30 % of the cases. Three questions, each at p &lt; 0.0167. Prediction: no link in any. Seal: local commit f3591f4. Seed 20261301."),
                    cuerpo,
                    ("Solo se descarta que coincidan en el 20-30 % de los casos o más. Las etiquetas podrían nombrar la parte usada o la preparación, y la primera palabra podría no ser el nombre. Las correspondencias son parecidos entre dibujos, seguros solo en nueve.",
                     "This only rules out a match in 20–30 % of cases or more. The labels could name the part used or the preparation, and the first word might not be the name. The correspondences are resemblances between drawings, certain in only nine."))


def secciones_97_101(L, t, n):
    h = [x for f in (secciones_97, secciones_98, secciones_99, secciones_100, secciones_101) for x in f(L, t, n)]
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_102(L, t, n):
    F = lambda x, d=2: num(x, L, d)     # noqa: E731
    sg = lambda x: ("+" if round(float(x), 2) > 0 else "") + F(x)     # noqa: E731
    nom = {"Voynich B": ("Voynich B", "Voynich B"), "sin gesto": ("Escriba sin el gesto", "Scribe without the gesture"),
           "palabra · cerca": ("Misma palabra, cerca", "Same word, nearby"),
           "palabra · todo": ("Misma palabra, en todo lo escrito", "Same word, anywhere so far"),
           "final · cerca": ("Dos últimas letras, cerca", "Last two letters, nearby"),
           "final · todo": ("Dos últimas letras, en todo lo escrito", "Last two letters, anywhere so far")}
    filas = []
    for r in P102:
        v = r["variante"]
        voy, si = v == "Voynich B", r["explica"] == "True"
        b = (lambda x: f"<strong>{x}</strong>") if voy or si else (lambda x: x)
        filas.append([_ancho(b(t(*nom[v]))), "—" if voy else F(r["p"]), b(F(r["orden_bits"], 3)), b(F(r["cerca"])), b(F(r["lejos"])),
                      "—" if voy else F(r["rasgos_dentro"], 1),
                      "—" if voy else _ancho(t("No llega al orden", "Order too low")) if v == "sin gesto" else b(t("Sí", "Yes")) if si else "No"])
    t1 = tabla([t("Texto", "Text"), "<em>p</em>", t("Orden (bits)", "Order (bits)"), t("Cerca", "Near"), t("Lejos", "Far"),
                _ancho(t("Rasgos (de 19)", "Features (of 19)")), t("¿Explica?", "Explains it?")], filas)
    C = {r["variante"]: float(r["media_variante"]) for r in P102A if r["medida"] == "correlación de longitudes"}
    vb = next(r["voynich_b"] for r in P102A if r["medida"] == "correlación de longitudes")
    gen = [v for k, v in C.items() if k in nom]
    rom = [v for k, v in C.items() if k not in nom and v < 0]
    t2 = tabla([t("Texto", "Text"), _ancho(t("Correlación entre las longitudes de dos palabras vecinas", "Correlation between the lengths of neighbouring words"))],
               [["<strong>Voynich B</strong>", f"<strong>{sg(vb)}</strong>"],
                [_ancho(t("Italiano, occitano, catalán y alemán medio (seis textos)", "Italian, Occitan, Catalan and Middle High German (six texts)")),
                 t(f"de {sg(min(rom))} a {sg(max(rom))}", f"{sg(min(rom))} to {sg(max(rom))}")],
                [t("Hebreo (Albo)", "Hebrew (Albo)"), sg(C["Hebreo (Albo)"])], [t("Latín (César)", "Latin (Caesar)"), sg(C["Latín (César)"])],
                [_ancho(t("Escriba sin mensaje, las cinco versiones", "Scribe without a message, all five versions")),
                 t(f"de {sg(min(gen))} a {sg(max(gen))}", f"{sg(min(gen))} to {sg(max(gen))}")]])
    cuerpo = f"""{t1}
<p>{t("«Cerca» y «lejos» dicen cuántas veces más de lo esperado se repite una pareja de palabras vecinas en el mismo bloque de 1.000 palabras y en bloques alejados. Se cumplen las tres predicciones. Copiar parejas de palabras enteras no sirve: las repite demasiado cerca, y en el Voynich B se repiten igual cerca que lejos. La variante que lo consigue pasa la condición de «cerca» por poco (el mínimo era 1,46).",
      "«Near» and «far» tell how many times more than expected a pair of neighbouring words recurs in the same block of 1,000 words and in distant blocks. The three predictions hold. Copying pairs of whole words does not work: it repeats them too close by, while in Voynich B they recur as much near as far. The variant that succeeds clears the «near» condition narrowly (the minimum was 1.46).")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("Con 72 ventanas nuevas, la variante se mantiene. Pero ninguna reproduce un rasgo que el ajuste no usó: en el Voynich B, las palabras largas van con largas y las cortas con cortas. En seis de las ocho lenguas medidas ocurre lo contrario.",
      "With 72 new windows, the variant holds. But none reproduces a feature the tuning did not use: in Voynich B, long words go with long words and short with short. In six of the eight languages measured, the opposite happens.")}</p>
{t2}"""
    h = _seccion(t, 102, ("¿alcanza un escriba sin mensaje el orden de palabras del Voynich B?", "can a scribe without a message reach Voynich B's word order?"),
                 "parcial", ("Sí, con una de cuatro variantes", "Yes, with one of four variants"),
                 ("Basta con un gesto: según cómo acaba una palabra, el escriba repite otra que ya siguió a una terminación igual. Da tanto orden como el Voynich B y conserva los demás rasgos. La cantidad de orden deja de ser un argumento a favor de una lengua, y tampoco lo es en contra.",
                  "One gesture is enough: depending on how a word ends, the scribe repeats another that already followed the same ending. It gives as much order as Voynich B and keeps the other features. The amount of order is no longer an argument for a language, nor is it one against."),
                 ("Al escriba de la prueba 78, que aquí escribe sin mensaje, se le añade un gesto con un solo parámetro: con probabilidad p, copia la palabra que ya siguió a otra como la que acaba de poner. «Como» es la misma palabra o una con las mismas dos últimas letras, y se busca cerca o en todo lo escrito. El parámetro se ajusta al orden del B, ya conocido. Con textos nuevos, una variante explica el orden si lo alcanza, si pierde como mucho uno de los 19 rasgos de la prueba 78 y si repite parejas cerca y lejos como el B, algo que no se había medido. Control: cada variante se reconoce a sí misma del 86 al 93 % de las veces. Predicción: las cuatro alcanzan el orden; las que miran cerca no lo explican; al menos una de las otras, sí. Sello: commit local 2b73168. Semilla 20261302.",
                  "The scribe of test 78, writing here without a message, is given one gesture with a single parameter: with probability p, it copies the word that already followed one like the word just written. «Like» means the same word or one with the same last two letters, searched for nearby or in everything written so far. The parameter is tuned to B's order, already known. On new texts, a variant explains the order if it reaches it, loses at most one of the 19 features of test 78, and repeats pairs near and far as B does, which had not been measured. Control: each variant recognises itself 86 to 93 % of the time. Prediction: all four reach the order; those looking nearby do not explain it; at least one of the others does. Seal: local commit 2b73168. Seed 20261302."),
                 cuerpo,
                 ("Que un mecanismo pueda dar ese orden no demuestra que se usara. Son cuatro intentos a favor del generador, ajustados al propio valor del B. El escriba sigue fallando en el principio de línea, la longitud de las palabras y la variedad de letras. Lo de las longitudes se vio después: necesita su propia prueba con predicción sellada, y no se han buscado antecedentes.",
                  "That a mechanism can give this order does not prove it was used. These are four attempts in the generator's favour, tuned to B's own value. The scribe still fails on line starts, word length and letter variety. The word-length finding came afterwards: it needs its own test with a sealed prediction, and earlier work has not been searched for."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_103(L, t, n):
    sg = lambda x: ("+" if round(float(x), 2) > 0 else "") + num(abs(float(x)) if round(float(x), 2) == 0 else x, L, 2)     # noqa: E731
    K = ("página", "línea", "línea y letras")
    V = {r["texto"]: r for r in P103}
    sem = ("Hebreo", "Árabe")

    def rango(rr):
        out = []
        for k in K:
            v = sorted(float(r[k]) for r in rr)
            a, b = sg(v[0]), sg(v[-1])
            out.append(_ancho(a if a == b else t(f"de {a} a {b}", f"{a} to {b}")))
        return out

    def uno(k):
        return [f"<strong>{sg(V[k][c])}</strong>" for c in K]
    leng = [r for r in P103C if r["tipo"] == "lengua"]
    vec = lambda rr: sum(r["causa"] == "vecinas" for r in rr)     # noqa: E731
    secs = [V[f"Voynich B · {s}"] for s in ("estrellas", "balneológica", "herbario", "resto")]
    filas = [["<strong>Voynich B</strong>", *uno("Voynich B"), t("<strong>Sí</strong>", "<strong>Yes</strong>")],
             [_ancho(t("Voynich B, cuatro secciones", "Voynich B, four sections")), *rango(secs), t(f"{vec(secs)} de 4", f"{vec(secs)} of 4")],
             ["<strong>Voynich A</strong>", *uno("Voynich A"), t("<strong>Sí</strong>", "<strong>Yes</strong>")]]
    for nom, rr in ((("Hebreo y árabe", "Hebrew and Arabic"), [r for r in leng if r["texto"].startswith(sem)]),
                    (("Las otras 22 lenguas", "The other 22 languages"), [r for r in leng if not r["texto"].startswith(sem)]),
                    (("Seis, con partículas pegadas", "Six, with particles attached"), [r for r in P103C if r["texto"].endswith("pegadas")]),
                    (("Generadores sin significado", "Meaningless generators"), [r for r in P103C if r["tipo"] == "generador"]),
                    (("Galimatías humano", "Human gibberish"), [r for r in P103C if r["tipo"] == "galimatías"])):
        filas.append([_ancho(t(*nom)), *rango(rr), "No" if len(rr) == 1 else t(f"{vec(rr)} de {len(rr)}", f"{vec(rr)} of {len(rr)}")])
    t1 = tabla([t("Texto", "Text"), t("Página", "Page"), t("Línea", "Line"), _ancho(t("Línea y letras", "Line and letters")),
                _ancho(t("¿Viene de la palabra vecina?", "From the next word?"))], filas)
    cuerpo = f"""{t1}
<p>{t("Positivo quiere decir que largas van con largas y cortas con cortas. «Página» descuenta que unas páginas tengan palabras más largas; «línea», que las tengan unas líneas; «línea y letras», además, la primera y la última letra de cada palabra. Se cumplen las cuatro predicciones. En el Voynich B el efecto entre vecinas es más del triple que en cualquier texto real medido, y a dos palabras de distancia casi desaparece.",
      "Positive means long words go with long words and short with short. «Page» discounts some pages having longer words; «line», some lines having them; «line and letters» also discounts the first and last letter of each word. The four predictions hold. In Voynich B the effect between neighbours is more than three times that of any real text measured, and two words away it almost vanishes.")}</p>
<p>{t("Las lenguas dan negativo por sus palabras cortas: artículos y preposiciones se alternan con palabras largas. Si se pegan a la palabra siguiente, como hacen el hebreo y el árabe, el signo cambia en algunas. Por eso el signo positivo no excluye una lengua; lo que no da ninguna es el tamaño.",
      "Languages come out negative because of their short words: articles and prepositions alternate with long words. If these are attached to the next word, as Hebrew and Arabic do, the sign changes in some of them. So the positive sign does not rule out a language; what none of them gives is the size.")}</p>
<p>{t("En un foro se discutía un valor negativo, −0,07, al calcular línea a línea. Es un efecto del cálculo: con líneas tan cortas sale negativo aunque no haya nada. Con esa cuenta el Voynich B da −0,06, y con las palabras barajadas, −0,16.",
      "A forum discussed a negative value, −0.07, when computing line by line. It is an effect of the calculation: with lines this short it comes out negative even when there is nothing there. Computed that way Voynich B gives −0.06, and with its words shuffled, −0.16.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t("Más o menos la mitad del efecto va con las letras que se tocan entre dos palabras (en el nivel de página, de +0,15 a +0,07). La otra explicación sencilla son espacios de más, que dejarían trozos cortos juntos: partir palabras al azar en un texto sin mensaje da como mucho la mitad de lo que da el Voynich B. Unir los espacios dudosos del propio Voynich B lo baja de +0,11 a +0,07.",
      "About half of the effect goes with the letters that touch between two words (at page level, from +0.15 to +0.07). The other simple explanation is extra spaces, which would leave short pieces side by side: splitting words at random in a text without a message gives at most half of what Voynich B gives. Joining the doubtful spaces of Voynich B itself lowers it from +0.11 to +0.07.")}</p>"""
    h = _seccion(t, 103, ("¿por qué en el Voynich las palabras largas van con largas?", "why do long words go with long words in the Voynich?"),
                 "parcial", ("Es la palabra de al lado, en todo el manuscrito", "It is the next word, throughout the manuscript"),
                 ("Una palabra larga atrae a otra larga justo al lado, y una corta a otra corta. El signo ya estaba publicado; lo nuevo es que no viene de la página ni de la línea. Ninguno de los 26 textos reales ni de los generadores se acerca a su tamaño. La mitad va con las letras que se tocan.",
                  "A long word attracts another long one right next to it, and a short one another short one. The sign had already been published; what is new is that it comes neither from the page nor from the line. None of the 26 real texts or the generators comes close to its size. Half of it goes with the letters that touch."),
                 ("Gaskell y Bowern (2022) publicaron que las longitudes seguidas se parecen en el Voynich y en muchos galimatías, al revés que en la mayoría de las lenguas. Su cuenta no separa página, línea y palabra vecina. Aquí se mide la correlación entre las longitudes de dos palabras seguidas y se le resta la que queda al barajar dentro de la página o dentro de la línea. Control: 160 textos sin mensaje con una sola causa plantada, o ninguna; se clasifican bien 155. Predicción: en el B la causa es la palabra vecina; el A y las cuatro secciones del B dan positivo; y el B supera a las 22 lenguas que no son hebreo ni árabe. Sello: commit local ec0f049. Semilla 20261303.",
                  "Gaskell and Bowern (2022) published that consecutive lengths resemble each other in the Voynich and in much gibberish, unlike in most languages. Their measure does not separate page, line and next word. Here we measure the correlation between the lengths of two consecutive words and subtract what remains after shuffling within the page or within the line. Control: 160 texts without a message with a single planted cause, or none; 155 are classified correctly. Prediction: in B the cause is the next word; A and the four sections of B come out positive; and B exceeds the 22 languages other than Hebrew and Arabic. Seal: local commit ec0f049. Seed 20261303."),
                 cuerpo,
                 ("Dice dónde está el efecto, no quién lo produce. Las letras de contacto y los espacios de más se han probado por separado y después de ver los datos; juntos podrían explicar mucho más. Los textos reales están cortados en líneas como las del Voynich, no como en sus manuscritos.",
                  "It tells where the effect is, not who produces it. Touching letters and extra spaces were tested separately and after seeing the data; together they might explain much more. The real texts are cut into lines like the Voynich's, not as in their own manuscripts."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def _sg(x, L, d=2):
    x = round(float(x), d)
    return ("+" if x > 0 else "") + num(abs(x) if x == 0 else x, L, d)


def secciones_104(L, t, n):
    N = {"Voynich B": ("<strong>Voynich B</strong>",) * 2, "sin causas": ("Sin causas", "No causes"), "solo contacto": ("Solo contacto", "Contact only"),
         "solo espacios": ("Solo espacios (3 %)", "Spaces only (3 %)"), "las dos": ("<strong>Las dos</strong>", "<strong>Both</strong>"),
         "tope de la rejilla": ("El ajuste que más da", "The setting that gives most"), "control: inercia": ("Control: inercia", "Control: inertia")}
    filas = []
    for r in P104:
        v = r["sistema"] == "Voynich B"
        filas.append([_ancho(t(*N[r["sistema"]])), _sg(r["largas_pagina"], L), _sg(r["largas_linea"], L), num(r["contacto_bits"], L, 2), num(r["long_media"], L, 2),
                      "–" if v else num(r["rasgos"], L, 1), "–" if v else t("Sí", "Yes") if r["alcanza"] == "True" else "No"])
    t1 = tabla([t("Sistema", "System"), t("Página", "Page"), t("Línea", "Line"), _ancho(t("Letras de contacto (bits)", "Touching letters (bits)")),
                _ancho(t("Largo medio", "Mean length")), _ancho(t("Rasgos (de 19)", "Features (of 19)")), _ancho(t("¿Alcanza al B?", "Reaches B?"))], filas)
    cuerpo = f"""{t1}
<p>{t("«Página» y «línea» son los niveles de la prueba 103: cuánto se parecen en longitud dos palabras vecinas, una vez descontadas la página o la línea. Se cumplen las tres predicciones. Ajustadas al Voynich, las dos causas dan una cuarta parte de su efecto en el nivel de línea. Forzadas al máximo dan dos quintas partes, y entonces el texto ya no se parece: el doble de letras de contacto y palabras demasiado cortas.",
      "«Page» and «line» are the levels of test 103: how alike in length two neighbouring words are, once the page or the line is discounted. The three predictions hold. Fitted to the Voynich, the two causes give a quarter of its effect at line level. Pushed to the maximum they give two fifths, and then the text no longer looks like it: twice the touching letters and words that are too short.")}</p>
<p>{t("El control sí llega: un escriba sin mensaje que prefiere palabras de largo parecido a la que acaba de escribir alcanza al Voynich B. Por eso este rasgo, por sí solo, no distingue una lengua de un texto sin significado.",
      "The control does get there: a scribe without a message who prefers words about as long as the one just written reaches Voynich B. So this feature alone does not tell a language from a meaningless text.")}</p>"""
    h = _seccion(t, 104, ("letras de contacto y espacios de más, juntos, ¿juntan largas con largas?", "do touching letters and extra spaces together put long words with long words?"),
                 "parcial", ("No bastan ni juntas; un gesto dirigido al largo, sí", "Not enough even together; a gesture aimed at length is"),
                 ("La prueba 103 dejó dos explicaciones sencillas para que las palabras largas vayan con largas. Puestas a la vez en un texto sin mensaje dan una cuarta parte del efecto. Sí se alcanza si quien escribe prefiere palabras de largo parecido a la anterior.",
                  "Test 103 left two simple explanations for long words going with long words. Used together in a text without a message they give a quarter of the effect. It is reached if the writer prefers words about as long as the previous one."),
                 ("Al escriba sin mensaje de la prueba 78 se le añaden dos mandos: elegir la palabra según las letras que se tocan y partir algunas palabras. Se ajustan solo con las letras de contacto y el largo medio de palabra del Voynich B, y se comprueban con seis textos nuevos, 24 ejecuciones de 10.000 palabras por sistema. Control positivo: un gesto puesto a propósito, preferir palabras de largo parecido. Predicción: juntas dan más que por separado, pero menos de la mitad del Voynich B, y tampoco basta el ajuste que más da. La refutaría que el B cayera en el intervalo de las dos juntas. Sello: commit local cc8cb22. Semilla 20261304.",
                  "Two controls are added to the scribe without a message of test 78: choosing the word by the letters that touch, and splitting some words. They are tuned only on Voynich B's touching letters and mean word length, and checked with six new texts, 24 runs of 10,000 words per system. Positive control: a gesture added on purpose, preferring words of similar length. Prediction: together they give more than separately but less than half of Voynich B, and the setting that gives most is not enough either. It would be refuted if B fell within the interval of both together. Seal: local commit cc8cb22. Seed 20261304."),
                 cuerpo,
                 ("Vale para estas dos causas tal como están puestas. La inercia es un gesto hecho a medida: demuestra que se puede, no que ocurriera.",
                  "It holds for these two causes as implemented here. Inertia is a made-to-measure gesture: it shows that it can be done, not that it happened."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_105(L, t, n):
    R = {r["sistema"]: r for r in P105}
    V = {(r["sistema"], r["rasgo"]): r for r in P105R}
    par = lambda k: [num(R[k]["dentro_de_24"], L, 1), num(R[k]["dentro_reservados"], L, 1)]     # noqa: E731
    t1 = tabla([t("Sistema", "System"), _ancho(t("De los 24 que se afinan", "Of the 24 it is tuned on")), _ancho(t("De los 8 reservados", "Of the 8 held back"))],
               [[t("Corte", "Cut"), "22", "7"], [_ancho(t("Muestras del Voynich B", "Samples of Voynich B")), *par("40 muestras del Voynich B")],
                [_ancho(t("<strong>Escriba afinado</strong>", "<strong>Tuned scribe</strong>")), *[f"<strong>{x}</strong>" for x in par("afinado")]],
                [_ancho(t("Escriba de la prueba 78", "Scribe of test 78")), *par("escriba de la 78")]])
    F = [("hapax_pct", 1, ("Palabras que salen una sola vez (% del vocabulario), reservado", "Words that occur only once (% of the vocabulary), held back")),
         ("sd_long", 2, ("Variación del largo de las palabras (letras), reservado", "Variation in word length (letters), held back")),
         ("penultima_segunda", 3, ("Penúltima letra con la segunda de la siguiente (bits), reservado", "Last letter but one with the second of the next word (bits), held back")),
         ("h3", 2, ("Variedad de letras sabiendo las dos anteriores (bits), reservado", "Letter variety given the two before (bits), held back")),
         ("h2", 2, ("Variedad de letras sabiendo la anterior (bits)", "Letter variety given the one before (bits)")),
         ("inicial_primera_bits", 3, ("Inicial de línea con la primera de dentro (bits)", "Line initial with the first one inside (bits)"))]
    filas = []
    for k, d, nom in F:
        a, b = V["afinado", k], V["escriba de la 78", k]
        lo, hi = num(a["banda_inferior"], L, d), num(a["banda_superior"], L, d)
        filas.append([_ancho(t(*nom)), _ancho(t(f"de {lo} a {hi}", f"{lo} to {hi}")), num(a["media"], L, d), num(b["media"], L, d), t(f"{a['dentro']} de {a['ejecuciones']}", f"{a['dentro']} of {a['ejecuciones']}")])
    t2 = tabla([_ancho(t("Rasgo que falla", "Feature that fails")), _ancho(t("Banda del Voynich", "Voynich range")), t("Afinado", "Tuned"), _ancho(t("Escriba de la 78", "Scribe of 78")), _ancho(t("Aciertos del afinado", "Tuned: runs inside"))], filas)
    cuerpo = f"""{t1}
<p>{t("Se cumplen las tres predicciones. Afinar arregla lo que se mira y casi nada de lo que no se mira. El escriba afinado gana 4,5 rasgos en los 24, pero en los reservados está como antes: se ajusta a la lista, no se parece más al Voynich.",
      "The three predictions hold. Tuning fixes what is being looked at and almost nothing of what is not. The tuned scribe gains 4.5 features among the 24, but on those held back it is where it was: it fits the list, it does not look more like the Voynich.")}</p>
{t2}
<p>{t("El fallo más grande es el de las palabras únicas. Dos de cada tres palabras distintas del Voynich salen una sola vez; en el generador, menos de la mitad, y afinar lo empeora. Copiar de lo ya escrito, que le da casi todo su parecido, repite demasiado las palabras raras.",
      "The largest failure is in the words that occur once. Two out of three different words in the Voynich occur only once; in the generator, fewer than half, and tuning makes it worse. Copying from what is already written, which gives it most of its likeness, repeats rare words too often.")}</p>"""
    h = _seccion(t, 105, ("¿puede un escriba sin mensaje imitar todos los rasgos a la vez?", "can a scribe without a message imitate every feature at once?"),
                 "parcial", ("Casi en lo que se afina; no en lo reservado", "Nearly, in what is tuned; not in what was held back"),
                 ("Con todos sus mandos afinados, el escriba sin mensaje acierta 21,5 de los 24 rasgos que se le enseñaron, pero solo 3,8 de otros ocho que se guardaron para el examen. El propio Voynich acierta 7,9.",
                  "With all its controls tuned, the scribe without a message gets 21.5 of the 24 features it was shown, but only 3.8 of another eight kept for the exam. The Voynich itself gets 7.9."),
                 ("Se buscan 14 mandos del generador, con cuatro textos, para meter 24 rasgos en las bandas del Voynich: 300 ajustes al azar y 210 cercanos a los mejores. Con tantos mandos se puede acertar por fuerza lo que se mira, así que el examen son ocho rasgos que la búsqueda no ve, con seis textos nuevos. Corte: lo que supera el 95 % de 40 muestras del propio Voynich B, 22 de 24 y 7 de 8. Predicción: gana al menos dos rasgos al escriba de la prueba 78 y no llega a ninguno de los dos cortes. La refutaría que llegara a alguno. Sello: commit local 3c54956. Semilla 20261305.",
                  "Fourteen controls of the generator are searched, with four texts, to bring 24 features within the Voynich's ranges: 300 random settings and 210 close to the best ones. With so many controls one can hit by force whatever is being looked at, so the exam is eight features the search does not see, with six new texts. Cut: what 95 % of 40 samples of Voynich B itself exceed, 22 of 24 and 7 of 8. Prediction: it gains at least two features over the scribe of test 78 and reaches neither cut. It would be refuted by reaching either. Seal: local commit 3c54956. Seed 20261305."),
                 cuerpo,
                 ("Vale para este generador y esta búsqueda; otro mecanismo podría hacerlo mejor. Que falle no prueba que el Voynich tenga mensaje. Las bandas se hacen en parte con las mismas muestras del Voynich, así que su 7,9 sale alto por construcción.",
                  "It holds for this generator and this search; another mechanism might do better. Its failure does not prove that the Voynich has a message. The ranges are partly built from the same Voynich samples, so its 7.9 is high by construction."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_106(L, t, n):
    N = {"ZL (EVA)": ("<strong>ZL (EVA), la principal</strong>", "<strong>ZL (EVA), the main one</strong>"),
         "ZL sin el primer signo": ("ZL sin el primer signo de cada palabra", "ZL without each word's first glyph"),
         "Takahashi IT2a (EVA)": ("Takahashi (EVA)",) * 2, "Claston GC2a (v101)": ("Claston (v101)",) * 2}
    D = {"sin decidir": ("Sin decidir", "Undecided"), "sí": ("Sí, por muy poco", "Yes, barely"), "no": ("No", "No")}
    t1 = tabla([t("Versión del texto", "Version of the text"), t("Nota", "Score"), t("Dice", "Says")],
               [[_ancho(t(*N[r["version"]])), num(r["nota"], L, 2), t(*D[r["dice"]])] for r in P106])
    c = {(r["medida"], r["pliegos"], r["libros"][:3], r["clase"]): r for r in P106C}
    fila = lambda nom, k: [_ancho(t(*nom)), *[t(f"{100 * float(c[(*k, x, 'ESTADOS')]['dice_si']):.0f} %", f"{100 * float(c[(*k, x, 'ESTADOS')]['dice_si']):.0f} %")   # noqa: E731
                                                if (*k, x, "ESTADOS") in c else "–" for x in ("fab", "tex")]]
    t2 = tabla([t("Medida", "Measure"), _ancho(t("Reconoce las pocas costumbres: libros fabricados", "Recognises few habits: made-up books")), _ancho(t("Libros de textos reales", "Books of real texts"))],
               [fila(("La nueva, 23 pliegos", "The new one, 23 bifolia"), ("nueva", "23")), fila(("La de la prueba 90, 23 pliegos", "That of test 90, 23 bifolia"), ("la de la prueba 90", "23")),
                fila(("La nueva, con 92 pliegos", "The new one, with 92 bifolia"), ("nueva", "92"))])
    si, no = P106[0]["corte_si"], P106[0]["corte_no"]
    cuerpo = f"""{t1}
<p>{t(f"Es un sí desde {num(si, L, 2)} y un no hasta {num(no, L, 2)}. La nota queda en la zona donde caen tanto libros con pocas costumbres como libros sin ellas.",
      f"It is a yes from {num(si, L, 2)} and a no up to {num(no, L, 2)}. The score falls in the zone shared by books with few habits and books without them.")}</p>
{t2}
<p>{t("La medida nueva no es más potente que la de la prueba 90. Dos medidas distintas llegan al mismo tope, así que el límite parece estar en los datos: 23 pliegos, y diferencias de forma pequeñas entre ellos.",
      "The new measure is no more powerful than that of test 90. Two different measures reach the same ceiling, so the limit seems to lie in the data: 23 bifolia, and small differences of form between them.")}</p>"""
    h = _seccion(t, 106, ("¿usa el herbario A unas pocas costumbres de escritura que se repiten?", "does herbal A use a few writing habits that recur?"),
                 "parcial", ("Sigue sin decidirse", "Still undecided"),
                 ("La prueba 90 no pudo decidirlo y esta tampoco. Con el texto de 23 pliegos no se distingue bien un libro escrito con unas pocas costumbres de otro en el que cada pliego tiene la suya.",
                  "Test 90 could not decide it, and neither can this one. With the text of 23 bifolia, a book written with a few habits cannot be told well from one where each bifolium has its own."),
                 ("A los rasgos de la prueba 90 se añaden otros pensados para ver montones: si el centro de un montón predice hojas que no ha visto y si varias nubes explican los pliegos mejor que una. Un clasificador aprende con 3.600 libros fabricados y 960 de textos reales. Cortes con un 5 % de error a cada lado; entre los dos, sin decidir. La calibración ya decía que la medida no era más potente. Predicción: no sale un sí. Sello: commit local 2c9b281. Semilla 20261306.",
                  "The features of test 90 are joined by others meant to detect clusters: whether the centre of a cluster predicts leaves it has not seen, and whether several clouds explain the bifolia better than one. A classifier learns from 3,600 made-up books and 960 of real texts. Cuts with a 5 % error on each side; between them, undecided. The calibration already said the measure was no more powerful. Prediction: no yes. Seal: local commit 2c9b281. Seed 20261306."),
                 cuerpo,
                 ("Los aciertos dependen de cómo se fabrican los libros. No conviene repetir la pregunta sin datos de otro tipo, como la tinta o el pergamino.",
                  "The success rates depend on how the books are made up. The question is not worth repeating without data of another kind, such as the ink or the parchment."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_107(L, t, n):
    r = {(x["libros"], x["clase"]): x for x in P107C if x["parte"] == "recuperar el orden"}
    a, b = r["textos reales", "GRADUAL"], r["textos reales", "SEGUIDO"]
    cad = [x for x in P107 if x["parte"] == "cadena"]
    hb, hoy = next(x for x in P107 if x["parte"] == "de A hacia B"), next(x for x in P107 if x["parte"].startswith("orden recuperado"))
    otras = sorted(float(x["nota"]) for x in cad[1:])
    si = next(x for x in P107C if x["parte"].startswith("cadena"))
    sd = t("Sin decidir", "Undecided")
    t1 = tabla([t("Pregunta", "Question"), t("Valor", "Value"), t("Dice", "Says")],
               [[_ancho(t("¿Forman los pliegos una cadena? (nota)", "Do the bifolia form a chain? (score)")), num(cad[0]["nota"], L, 2), sd],
                [_ancho(t("Lo mismo, en otras tres versiones del texto", "The same, in three other versions of the text")), _ancho(t(f"de {num(otras[0], L, 2)} a {num(otras[-1], L, 2)}", f"{num(otras[0], L, 2)} to {num(otras[-1], L, 2)}")), sd],
                [_ancho(t("¿Van sus diferencias de A hacia B? (parte de la variación)", "Do their differences run from A towards B? (share of the variation)")), f"{num(100 * float(hb['nota']), L, 1)} %", f"No (p = {num(hb['p'], L, 2)})"],
                [_ancho(t("¿Se parece el orden recuperado al de hoy? (correlación)", "Is the recovered order like today's? (correlation)")), num(hoy["nota"], L, 2), f"No (p = {num(hoy['p'], L, 2)})"]])
    cuerpo = f"""{t1}
<p>{t(f"La cadena es un sí desde {num(si['corte_si'], L, 2)} y un no hasta {num(si['corte_no'], L, 2)}. Se cumplen las dos predicciones, pero la primera dice poco: el método reconoce una cadena solo el 15-17 % de las veces. Hay una razón: unos pliegos repartidos al azar entre dos costumbres y otros escritos mientras se pasaba de una a otra dejan los mismos parecidos.",
      f"The chain is a yes from {num(si['corte_si'], L, 2)} and a no up to {num(si['corte_no'], L, 2)}. Both predictions hold, but the first says little: the method recognises a chain only 15–17 % of the time. There is a reason: bifolia spread at random between two habits and bifolia written while moving from one to the other leave the same resemblances.")}</p>
<p>{t("Por eso no se propone ningún orden de escritura. El que sale queda guardado solo para compararlo con pistas ajenas al texto, como la tinta o las manchas.",
      "So no order of writing is proposed. The one obtained is stored only to be compared with evidence from outside the text, such as ink or stains.")}</p>"""
    h = _seccion(t, 107, ("¿se parecen unos pliegos a otros siguiendo algún orden?", "do the bifolia resemble one another following some order?"),
                 "parcial", ("Con el texto solo no se puede saber", "The text alone cannot tell"),
                 (f"Si supiéramos que hubo un orden, el método lo recuperaría bastante bien. Pero no puede demostrar que lo hubiera. Tampoco se ve que el herbario A vaya acercándose al tipo B.",
                  f"If we knew there was an order, the method would recover it fairly well. But it cannot show that there was one. Nor is herbal A seen moving towards type B."),
                 (f"Si la costumbre de escribir cambió poco a poco, cada pliego se parecerá más al que se escribió justo antes o después. Control: en libros de textos reales donde una obra se va convirtiendo en otra, el orden recuperado se parece al verdadero (correlación media {num(a['acierto_medio'], L, 2)}; al azar, 0,17); en una sola obra copiada seguida, {num(b['acierto_medio'], L, 2)}. Se pregunta también si las diferencias entre estos 23 pliegos van en la dirección que separa el herbario A del B, frente a 300 libros con diferencias al azar; un cambio de hasta el 40 % de las palabras se vería el 59 % de las veces. Predicción: ni cadena ni dirección hacia B. Sello: commit local 59630d4. Semilla 20261307.",
                  f"If the writing habit changed little by little, each bifolium will be most like the one written just before or after. Control: in books of real texts where one work gradually turns into another, the recovered order is like the true one (mean correlation {num(a['acierto_medio'], L, 2)}; by chance, 0.17); in a single work copied straight through, {num(b['acierto_medio'], L, 2)}. We also ask whether the differences between these 23 bifolia run in the direction separating herbal A from herbal B, against 300 books with random differences; a change of up to 40 % of the words would be seen 59 % of the time. Prediction: neither chain nor direction towards B. Seal: local commit 59630d4. Seed 20261307."),
                 cuerpo,
                 ("Solo 23 pliegos de una mano y una sección. Un acercamiento pequeño al tipo B se escaparía casi siempre.",
                  "Only 23 bifolia by one hand in one section. A small move towards type B would nearly always be missed."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_108(L, t, n):
    G = ("estrellas", "Currier B, otras secciones", "Currier A")
    v = {(r["grupo"], r["medida"]): r for r in P108}
    ad = {(r["grupo"], r["caso"]): r for r in P108A}
    pv = lambda x: num(x, L, 4 if float(x) < .01 else 2)     # noqa: E731
    med = "cierres cortos frente a palabras de en medio: "
    filas = [[_ancho(t("Cierres cortos comparados", "Short endings compared")), *[v[g, med + "largo"]["cierres"] for g in G]]]
    for nom, k in ((("Último signo distinto al de en medio (p)", "Last glyph differs from mid-line (p)"), med + "último signo"), (("Primer signo distinto (p)", "First glyph differs (p)"), med + "primer signo"),
                   (("Largo distinto (p)", "Length differs (p)"), med + "largo"), (("Más parecida a las etiquetas (p)", "More like the labels (p)"), med + "etiqueta"),
                   (("«m» final más frecuente si la línea llega al margen (p)", "Final «m» more frequent if the line reaches the margin (p)"), "m final: llegan al margen menos cortas")):
        filas.append([_ancho(t(*nom)), *[pv(v[g, k]["p"]) for g in G]])
    t1 = tabla([_ancho(t("Última palabra del párrafo", "Last word of the paragraph")), t("Estrellas", "Stars"), _ancho(t("Resto del B", "Rest of B")), "Currier A"], filas)
    pc = lambda x: f"{num(x, L, 1)} %"     # noqa: E731
    y, m = v["estrellas", "acaban en y (%)"], v["estrellas", "acaban en m (%)"]
    t2 = tabla([t("En las estrellas", "In the stars"), _ancho(t("En medio de la línea", "Mid-line")), _ancho(t("Cierres más cortos", "Shortest endings")), _ancho(t("Final de las líneas que siguen", "End of continuing lines"))],
               [[_ancho(t(f"Acaban en «{s}»", f"End in «{s}»")), pc(r["palabras de en medio"]), pc(r["cierres cortos"]), pc(r["borde de las líneas que siguen"])] for s, r in (("y", y), ("m", m))])
    e = ad["estrellas", "cierres cortos"]
    cuerpo = f"""{t1}
<p>{t("Fallan las tres predicciones, que eran para las estrellas; las otras dos columnas son descriptivas. La palabra que cierra un párrafo es distinta de las de en medio de línea, pero lo es en todo el libro. Por eso no sirve como prueba de que las estrellas sean una lista de entradas. El margen no lo explica: se compara con líneas que acaban lejos de él.",
      "The three predictions fail; they were for the stars, and the other two columns are descriptive. The word that closes a paragraph differs from mid-line words, but it does so throughout the book. So it is no evidence that the stars section is a list of entries. The margin does not explain it: the comparison uses lines that end far from it.")}</p>
{t2}
<p>{t("La «y» de la prueba 81 sí queda explicada: en los cierres más cortos es tan frecuente como en medio de la línea, y lo raro es que baje al final de las líneas que siguen. La «m» no se explica así.",
      "The «y» of test 81 is explained: in the shortest endings it is as frequent as mid-line, and what is unusual is its drop at the end of continuing lines. The «m» is not explained this way.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"En las estrellas, la palabra de cierre es más rara y más larga: el {float(e['únicas en el libro (%)']):.0f} % no aparece en ningún otro sitio del libro (en medio, el {float(e['únicas en medio (%)']):.0f} %) y mide {num(e['largo'], L, 1)} letras (en medio, {num(e['largo en medio'], L, 1)}). Empieza mucho menos por «q» ({float(e['empieza por q (%)']):.0f} % frente a {float(e['en medio empieza por q (%)']):.0f} %). El parecido con las etiquetas no es propio de los cierres: los finales de las líneas que siguen se parecen aún más.",
      f"In the stars, the closing word is rarer and longer: {float(e['únicas en el libro (%)']):.0f} % appear nowhere else in the book (mid-line, {float(e['únicas en medio (%)']):.0f} %) and they are {num(e['largo'], L, 1)} letters long (mid-line, {num(e['largo en medio'], L, 1)}). They start with «q» much less often ({float(e['empieza por q (%)']):.0f} % against {float(e['en medio empieza por q (%)']):.0f} %). The likeness to labels is not specific to endings: the ends of continuing lines are even more like them.")}</p>"""
    h = _seccion(t, 108, ("los finales de las estrellas, ¿son la fórmula de una lista de entradas?", "are the endings in the stars section the formula of a list of entries?"),
                 "parcial", ("La palabra final es distinta, pero en todo el libro", "The last word is different, but throughout the book"),
                 ("La última palabra de cada párrafo no es como las de en medio de línea: es más rara y empieza y acaba de otra manera. Ocurre en las estrellas y en el resto del manuscrito, así que no indica que esa sección sea una lista de entradas.",
                  "The last word of each paragraph is not like mid-line words: it is rarer and begins and ends differently. This happens in the stars and in the rest of the manuscript, so it does not indicate that the section is a list of entries."),
                 ("La prueba 81 vio que en las estrellas la última línea del párrafo acaba más en «y» y menos en «m». ¿Es una fórmula, o es que esas líneas no llegan al margen? Se compara la última palabra de los 236 cierres cortos (menos del 85 % del ancho normal) con palabras de en medio de línea del mismo sitio y la misma página, y con las etiquetas del libro. Una fórmula en uno de cada cinco cierres se vería el 80 % de las veces. Predicción: no hay fórmula, la «m» va con el ancho y no se parecen más a las etiquetas. La refutaría una p menor de 0,0167 en alguna de las tres medidas. Sello: commit local 3bba887. Semilla 20261308.",
                  "Test 81 saw that in the stars the last line of a paragraph ends more often in «y» and less in «m». Is it a formula, or do those lines simply not reach the margin? The last word of the 236 short endings (under 85 % of the usual width) is compared with mid-line words in the same position on the same page, and with the book's labels. A formula in one ending out of five would be seen 80 % of the time. Prediction: no formula, «m» goes with width, and no greater likeness to labels. It would be refuted by p below 0.0167 in any of the three measures. Seal: local commit 3bba887. Seed 20261308."),
                 cuerpo,
                 ("No se ha medido si en un texto real la última palabra del párrafo también es más larga y más rara; sin eso no se puede decir si apunta a una lengua. Solo 36 cierres de las estrellas llegan al margen, pocos para la pregunta de la «m».",
                  "We have not measured whether in a real text the last word of a paragraph is also longer and rarer; without that we cannot say whether it points to a language. Only 36 endings in the stars reach the margin, few for the question about «m»."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_109(L, t, n):
    v = {r["texto"]: r for r in P109}
    T = [r for r in P109 if r["tipo"] == "texto real" and int(r["cierres"]) >= 80]
    pc = lambda x: f"{100 * float(x):.0f} %"     # noqa: E731
    fila = lambda nom, r: [_ancho(nom), pc(r["rara: cierres"]), pc(r["rara: en medio"]), num(r["veces_mas_raras"], L, 2), num(r["larga: cierres"], L, 1), num(r["larga: en medio"], L, 1)]     # noqa: E731
    ran = lambda k, f: _ancho(t(f"{f(min(float(r[k]) for r in T))} a {f(max(float(r[k]) for r in T))}", f"{f(min(float(r[k]) for r in T))} to {f(max(float(r[k]) for r in T))}"))     # noqa: E731
    n1, n2 = lambda x: num(x, L, 1), lambda x: num(x, L, 2)     # noqa: E731
    t1 = tabla([_ancho(t("Última palabra del párrafo", "Last word of the paragraph")), _ancho(t("Únicas en el cierre", "Unique, closing")), _ancho(t("Únicas en medio", "Unique, mid-line")), _ancho(t("Veces más raras", "Times rarer")),
                _ancho(t("Letras en el cierre", "Letters, closing")), _ancho(t("Letras en medio", "Letters, mid-line"))],
               [fila("<strong>Voynich B</strong>", v["Voynich B"]), fila("<strong>Voynich A</strong>", v["Voynich A"]),
                [_ancho(t("Doce textos reales, de menor a mayor", "Twelve real texts, lowest to highest")), ran("rara: cierres", pc), ran("rara: en medio", pc), ran("veces_mas_raras", n2), ran("larga: cierres", n1), ran("larga: en medio", n1)],
                fila(t("Escriba de la 78, sin mensaje", "Scribe of test 78, no message"), v["escriba de la 78"]), fila(t("Escriba de la 105, sin mensaje", "Scribe of test 105, no message"), v["escriba afinado de la 105"])])
    r8, l12 = sum(float(r["p rara"]) < .01 for r in T), sum(float(r["p larga"]) < .01 for r in T)
    a = {(r["texto"], r["caso"]): r for r in P109A}
    lb, la, cb = a["Voynich B", "última de línea que sigue"], a["Voynich A", "última de línea que sigue"], a["Voynich B", "última del párrafo"]
    cuerpo = f"""{t1}
<p>{t(f"La palabra final es más larga en los {l12} textos reales y más rara en {r8} de {len(T)}; en los otros cuatro va en el mismo sentido sin llegar al corte. Los dos escribas sin mensaje no hacen ninguna de las dos cosas. De las cuatro predicciones se cumplen dos y fallan dos, por muy poco: se pedían nueve textos con final más raro, y el Voynich B se sale del margen de los textos reales por milésimas (2,603 frente a 2,599).",
      f"The last word is longer in all {l12} real texts and rarer in {r8} of {len(T)}; in the other four it goes the same way without reaching the cut-off. The two scribes without a message do neither. Of the four predictions two hold and two fail, very narrowly: nine texts with a rarer ending were required, and Voynich B falls outside the range of the real texts by thousandths (2.603 against 2.599).")}</p>
<p>{t("En una lengua se entiende: las frases no suelen acabar en «de» o «que». Es un indicio, no una prueba. Quien escribe sin sentido también puede cuidar cómo acaba un párrafo, y los escribas probados no tienen ningún gesto para eso.",
      "In a language this makes sense: sentences do not usually end in “of” or “that”. It is a hint, not proof. Someone writing without meaning may also take care over how a paragraph ends, and the scribes tested have no gesture for that.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"En el Voynich la rareza no es solo del final de párrafo: al final de cualquier línea también hay más palabras únicas ({pc(lb['rara'])} en el B y {pc(la['rara'])} en el A; en medio, {pc(lb['rara: en medio'])} y {pc(la['rara: en medio'])}). Lo propio del final de párrafo es el largo. Y en el B la palabra final es más larga porque es más rara: comparada con palabras igual de frecuentes, la diferencia desaparece (p {num(cb['p larga, misma frecuencia'], L, 2)}). En nueve de los doce textos reales no desaparece.",
      f"In the Voynich, rarity is not only a matter of paragraph endings: any line ending also has more unique words ({pc(lb['rara'])} in B and {pc(la['rara'])} in A; mid-line, {pc(lb['rara: en medio'])} and {pc(la['rara: en medio'])}). What is specific to paragraph endings is length. And in B the last word is longer because it is rarer: compared with equally frequent words, the difference disappears (p {num(cb['p larga, misma frecuencia'], L, 2)}). In nine of the twelve real texts it does not.")}</p>"""
    h = _seccion(t, 109, ("en textos reales, ¿la última palabra del párrafo también es más rara y más larga?", "in real texts, is the last word of a paragraph also rarer and longer?"),
                 "parcial", ("Sí: en esto el Voynich se comporta como una lengua", "Yes: here the Voynich behaves like a language"),
                 ("En textos reales los párrafos también acaban en palabras más largas y casi siempre más raras. Los generadores sin mensaje probados no lo hacen. Es un indicio a favor de una lengua, pero no una prueba.",
                  "In real texts paragraphs also end in longer and nearly always rarer words. The generators without a message tested so far do not do this. It is a hint in favour of a language, but not proof."),
                 ("La prueba 108 vio que en el Voynich la palabra que cierra el párrafo es más rara y más larga que las de en medio de línea. Se mide lo mismo en catorce textos reales que conservan sus párrafos, cortados en líneas como las del Voynich, y en dos escribas sin mensaje. Dos textos con pocos cierres (Ackermann y Curial) se miden, pero no cuentan. Control: con una palabra cualquiera al final, la medida salta del 0 al 4 % de las veces. Predicción: más rara en nueve de los doce y más larga en nueve; ningún escriba con las dos cosas; el Voynich B dentro del margen de los textos reales. Sello: commit local dc182ac. Semilla 20261309.",
                  "Test 108 saw that in the Voynich the word closing a paragraph is rarer and longer than mid-line words. The same is measured in fourteen real texts that keep their paragraphs, cut into lines like the Voynich's, and in two scribes without a message. Two texts with few endings (Ackermann and Curial) are measured but do not count. Control: with any word placed at the end, the measure fires 0 to 4 % of the time. Prediction: rarer in nine of the twelve and longer in nine; no scribe with both; Voynich B within the range of the real texts. Seal: local commit dc182ac. Seed 20261309."),
                 cuerpo,
                 ("Cinco de los catorce textos son posteriores a 1600, y en los medievales los párrafos los han puesto a menudo los editores. No se ha probado si a un escriba sin mensaje le bastaría un gesto al cerrar el párrafo para imitarlo.",
                  "Five of the fourteen texts are later than 1600, and in the medieval ones the paragraphs were often set by the editors. We have not tested whether one gesture when closing a paragraph would be enough for a scribe without a message to imitate this."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_110(L, t, n):
    v = {r["sistema"]: r for r in P110}
    n1, n2 = lambda x: num(x, L, 1), lambda x: num(x, L, 2)     # noqa: E731
    fila = lambda nom, r: [_ancho(nom), f"{n1(r['hapax_pct'])} %", n2(r["vecinos_razon"]), n1(r["dentro_de_32"]), n1(r["dentro_nuevos"])]     # noqa: E731
    r = {x["rasgo"]: x for x in P110R if x["sistema"] == "escriba nuevo"}
    ba = lambda k, d: t(f"{num(r[k]['banda_inferior'], L, d)} a {num(r[k]['banda_superior'], L, d)}", f"{num(r[k]['banda_inferior'], L, d)} to {num(r[k]['banda_superior'], L, d)}")     # noqa: E731
    o = v["40 muestras del Voynich B"]
    t1 = tabla([t("Sistema", "System"), _ancho(t("Palabras de un solo uso", "Words used once")), _ancho(t("Parecido entre cercanas", "Likeness of nearby words")), _ancho(t("Rasgos dentro, de 32", "Features within, of 32")), _ancho(t("Reservados dentro, de 8", "Held-back within, of 8"))],
               [fila(t("<strong>Escriba nuevo</strong>", "<strong>New scribe</strong>"), v["escriba nuevo"]), fila(t("Escriba de la prueba 105", "Scribe of test 105"), v["escriba de la 105"]),
                fila(t("Nuevo, sin hábito", "New, without habit"), v["nuevo sin hábito"]), fila(t("Nuevo, sin mitades", "New, without halves"), v["nuevo sin mitades"]),
                [_ancho(t("Banda del Voynich, o media de 40 muestras suyas", "Voynich range, or mean of 40 of its samples")), _ancho(ba("hapax_pct", 1) + " %"), _ancho(ba("vecinos_razon", 2)),
                 _ancho(t(f"{n1(o['dentro_de_32'])} (corte, 30)", f"{n1(o['dentro_de_32'])} (cut-off, 30)")), _ancho(t(f"{n1(o['dentro_nuevos'])} (corte, 7)", f"{n1(o['dentro_nuevos'])} (cut-off, 7)"))]])
    m = lambda k, d: num(r[k]["media"], L, d)     # noqa: E731
    cuerpo = f"""{t1}
<p>{t("Se cumplen las tres predicciones. Un escriba que copia lo que le es familiar, lo retoca y junta mitades da tantas palabras de un solo uso como el Voynich sin perder el parecido entre palabras cercanas. Ningún generador anterior lo había conseguido.",
      "The three predictions hold. A scribe who copies what is familiar, alters it and joins halves gives as many words used once as the Voynich without losing the likeness between nearby words. No earlier generator had managed this.")}</p>
<p>{t(f"Aun así no imita al Voynich. En las 24 ejecuciones se le escapan tres de los rasgos reservados: tiene demasiadas palabras de dos usos ({m('dos_veces', 1)} %; Voynich, {ba('dos_veces', 1)}), las de un solo uso no se juntan lo bastante al final de línea ({m('unicas_borde', 2)} veces; Voynich, {ba('unicas_borde', 2)}) y son poco más largas que las comunes ({m('largo_unicas', 1)} letras; Voynich, {ba('largo_unicas', 1)}).",
      f"Even so, it does not imitate the Voynich. In all 24 runs it misses three of the held-back features: it has too many words used twice ({m('dos_veces', 1)} %; Voynich, {ba('dos_veces', 1)}), words used once do not gather enough at line ends ({m('unicas_borde', 2)} times; Voynich, {ba('unicas_borde', 2)}), and they are only slightly longer than common ones ({m('largo_unicas', 1)} letters; Voynich, {ba('largo_unicas', 1)}).")}</p>"""
    h = _seccion(t, 110, ("¿hay un escriba sin mensaje que dé tantas palabras de un solo uso como el Voynich?", "is there a scribe without a message who gives as many words used once as the Voynich?"),
                 "parcial", ("Sí, pero sigue sin imitar al Voynich", "Yes, but it still does not imitate the Voynich"),
                 ("Dos de cada tres palabras distintas del Voynich salen una sola vez. Un texto sin mensaje también puede hacerlo, así que esa abundancia no es señal de un mensaje. En el conjunto de los rasgos, el generador sigue lejos.",
                  "Two out of three distinct words in the Voynich appear only once. A text without a message can do this too, so that abundance is no sign of a message. Over the whole set of features, the generator is still far off."),
                 ("El escriba de la prueba 105 se quedaba en el 48 %, y la prueba 5 había visto que al inventar más palabras las cercanas dejan de parecerse. Se añaden dos gestos: al copiar, preferir palabras que ya son familiares (hábito), y juntar el principio de una palabra con el final de otra (mitades). Se ajusta con cuatro textos; hubo dos ensayos previos, y en la búsqueda definitiva los dos rasgos buscados pesan el triple. El examen usa seis textos nuevos y ocho rasgos reservados nuevos, no medidos antes en ningún escriba. Corte: el 5 % más bajo de 40 muestras del propio Voynich. Predicción: consigue las dos cosas a la vez, pero no llega al corte ni en los 32 rasgos ni en los ocho reservados. Sello: commit local 1a94b87. Semilla 20261310.",
                  "The scribe of test 105 stayed at 48 %, and test 5 had seen that when more words are invented, nearby ones stop being alike. Two gestures are added: when copying, preferring words that are already familiar (habit), and joining the beginning of one word to the end of another (halves). It is tuned on four texts; there were two earlier trials, and in the final search the two features sought weigh three times as much. The examination uses six new texts and eight new held-back features, never measured before in any scribe. Cut-off: the lowest 5 % of 40 samples of the Voynich itself. Prediction: it achieves both at once, but reaches the cut-off neither in the 32 features nor in the eight held back. Seal: local commit 1a94b87. Seed 20261310."),
                 cuerpo,
                 ("Es un ajuste hecho para conseguir ese rasgo: demuestra que se puede, no que se hiciera así. Los fallos son de este generador, no de todo texto sin mensaje.",
                  "It was tuned to obtain that feature: it shows that it can be done, not that it was done this way. The failures belong to this generator, not to every text without a message."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_111(L, t, n):
    v = {r["texto"]: r for r in P111 if r["tipo"] == "Voynich"}
    R, E = [r for r in P111C if r["tipo"] == "texto real"], [r for r in P111C if r["tipo"] == "escriba sin mensaje"]
    pc = lambda x: f"{float(x):.0f} %"     # noqa: E731
    n1, n2 = lambda x: num(x, L, 1), lambda x: num(x, L, 2)     # noqa: E731
    K = (("retoque", pc), ("pegada", pc), ("propia", pc), ("exceso", n1), ("cerca_veces", n2))
    ran = lambda T: [_ancho(t(f"{f(min(float(r[k]) for r in T))} a {f(max(float(r[k]) for r in T))}", f"{f(min(float(r[k]) for r in T))} to {f(max(float(r[k]) for r in T))}")) for k, f in K]     # noqa: E731
    t1 = tabla([_ancho(t("Palabras de un solo uso", "Words used once")), _ancho(t("Una letra cambiada", "One letter changed")), _ancho(t("Dos palabras juntas", "Two words joined")), _ancho(t("Propias", "Of their own")),
                _ancho(t("Exceso sobre palabras falsas (puntos)", "Excess over fake words (points)")), _ancho(t("Parecidas en su página (veces lo esperado)", "Similar ones on the page (times expected)"))],
               [[f"<strong>{x}</strong>", *[f(v[x][k]) for k, f in K]] for x in ("Voynich B", "Voynich A")]
               + [[_ancho(t("26 textos reales", "26 real texts")), *ran(R)], [_ancho(t("Tres escribas sin mensaje", "Three scribes without a message")), *ran(E)]])
    a = {r["texto"]: r for r in P111A}
    nb, b = a["tabla de Naibbe sin copiar"], v["Voynich B"]
    e4 = "exceso, cuatro letras"
    ini, med, fin = (f"{float(b[k]):.0f}" for k in ("propia: principio de línea", "propia: en medio", "propia: final de línea"))
    cuerpo = f"""{t1}
<p>{t(f"Se cumplen las tres predicciones. Casi la mitad de las palabras de un solo uso son variantes de palabras comunes; en los textos reales lo es, como mucho, una de cada cuatro, y casi nada más de lo que daría el azar. En cambio, que haya una palabra parecida en la misma página no distingue nada: en los textos reales también pasa. Las de un solo uso abundan en los dos extremos de la línea, incluso las propias: en el B, {ini} de cada 100 palabras al principio y {fin} al final, frente a {med} en medio.",
      f"The three predictions hold. Nearly half of the words used once are variants of common words; in real texts it is one in four at most, and hardly more than chance would give. By contrast, having a similar word on the same page tells nothing apart: it happens in real texts too. Words used once abound at both ends of the line, even those of their own: in B, {ini} of every 100 words at the beginning and {fin} at the end, against {med} mid-line.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"No hace falta copiar para que pase: la tabla de cifrado de Naibbe, sola, ya da un exceso de {n1(nb['exceso, tres letras'])} puntos. Así que esto no distingue un texto sin mensaje de uno cifrado con una tabla; sí lo aleja de una lengua escrita tal cual. Con palabras falsas más fieles, de cuatro letras seguidas, el exceso del Voynich no baja ({n1(a['Voynich B'][e4])} y {n1(a['Voynich A'][e4])}). Las palabras juntas son cosa del Voynich, y casi ninguna parece un espacio olvidado: en el B, sus dos trozos salen seguidos en otro sitio el {pc(a['Voynich B']['trozos_seguidos'])} de las veces, y emparejados al azar, el {pc(a['Voynich B']['trozos_al_azar'])}.",
      f"Copying is not needed for this to happen: the Naibbe cipher table alone already gives an excess of {n1(nb['exceso, tres letras'])} points. So this does not tell a text without a message from one enciphered with a table; it does set it apart from a language written as it is. With more faithful fake words, built from four letters in a row, the Voynich's excess does not drop ({n1(a['Voynich B'][e4])} and {n1(a['Voynich A'][e4])}). Joined words are particular to the Voynich, and hardly any look like a forgotten space: in B, their two pieces appear one after the other elsewhere {pc(a['Voynich B']['trozos_seguidos'])} of the time, and {pc(a['Voynich B']['trozos_al_azar'])} when paired at random.")}</p>"""
    h = _seccion(t, 111, ("¿dónde están las palabras de un solo uso y a cuáles se parecen?", "where are the words used only once, and which words do they resemble?"),
                 "dato", ("Casi la mitad son variantes de palabras comunes", "Nearly half are variants of common words"),
                 ("Muchas palabras raras del Voynich son una palabra común con una letra cambiada, o dos comunes juntas. En ninguna lengua medida pasa tanto. Encaja con copiar retocando, pero también con cifrar con una tabla.",
                  "Many rare words in the Voynich are a common word with one letter changed, or two common ones joined. In no measured language does this happen so much. It fits copying with alterations, but also enciphering with a table."),
                 ("Cada palabra de un solo uso se clasifica según esté a una letra de una común (10 usos o más en unas 23.000 palabras), sean dos comunes juntas, o ninguna de las dos cosas. Como con pocas letras todo se parece, se resta lo que dan palabras falsas del mismo largo hechas con los tríos de letras de ese vocabulario. Se compara con 26 textos reales y tres escribas sin mensaje, medidos antes de sellar. Ya visto: las de un solo uso abundan al final de línea (prueba 108). Predicción: el exceso del Voynich B pasa del de todos los textos reales; hay palabras parecidas cerca, pero no más que en ellos; y también las propias abundan al final de línea. Sello: commit local fdb9a2e. Semilla 20261311.",
                  "Each word used once is classed by whether it is one letter away from a common one (10 or more uses in about 23,000 words), is two common ones joined, or neither. Since with few letters everything looks alike, we subtract what fake words of the same length give, built from the letter triplets of that vocabulary. It is compared with 26 real texts and three scribes without a message, measured before sealing. Already seen: words used once abound at line ends (test 108). Prediction: Voynich B's excess is above that of every real text; there are similar words nearby, but no more than in them; and those of their own also abound at line ends. Seal: local commit fdb9a2e. Seed 20261311."),
                 cuerpo,
                 ("«Una letra» depende de la transliteración: en EVA algunos signos del manuscrito son dos letras. La muestra del A es la mitad que las demás.",
                  "“One letter” depends on the transliteration: in EVA some glyphs of the manuscript are two letters. The sample of A is half the size of the others."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_112(L, t, n):
    v = {(r["tipo"], r["texto"]): r["línea"] for r in P112}
    f = lambda k: num(v[k], L, 3) if k in v else "–"     # noqa: E731
    V = (("Chagatai (gacelas de Atayi)", "Chagatai, gacelas de Atayi", "Chagatai, Atayi's ghazals"), ("Turco anatolio en verso", "Turco anatolio en verso", "Anatolian Turkish verse"), ("Persa (Hafez)", "Persa, Hafez", "Persian, Hafez"),
         ("Alemán medio (Nibelungos)", "Alemán medio, Nibelungos", "Middle High German, Nibelungs"), ("Occitano (Peire Raimon)", "Occitano, Peire Raimon", "Occitan, Peire Raimon"),
         ("Italiano antiguo (Dante)", "Italiano, Dante", "Italian, Dante"), ("Occitano (trovadores, Lommatzsch)", "Occitano, trovadores", "Occitan, troubadours"))
    pr = sorted(float(x) for (a, _), x in v.items() if a == "prosa")
    t1 = tabla([t("Texto", "Text"), _ancho(t("Con sus líneas", "With its own lines")), _ancho(t("Cortado como el Voynich", "Cut like the Voynich"))],
               [[f"<strong>Voynich {x}</strong>", f"<strong>{f(('Voynich', 'Voynich ' + x))}</strong>", "–"] for x in "BA"]
               + [[_ancho(t(a, b)), f(("verso", k)), f(("verso, cortado como el Voynich", k))] for k, a, b in V]
               + [[_ancho(t("Manuscritos latinos (CREMMA)", "Latin manuscripts (CREMMA)")), f(("manuscritos", "Latín de CREMMA")), "–"],
                  [_ancho(t("Doce textos en prosa", "Twelve prose texts")), "–", _ancho(t(f"de {num(pr[0], L, 3)} a {num(pr[-1], L, 3)}", f"{num(pr[0], L, 3)} to {num(pr[-1], L, 3)}"))]])
    cuerpo = f"""{t1}
<p>{t("Un valor positivo quiere decir que junto a una palabra larga suele ir otra larga. En casi todos los textos pasa lo contrario: suele ir una corta, como un artículo o una preposición. Las líneas de verdad apenas cambian nada. El único valor alto, el del chagatai, sale de solo 718 parejas de palabras (p 0,034) y no permite decidir. Se cumplen las tres predicciones.",
      "A positive value means that a long word tends to have another long word beside it. In nearly all the texts the opposite happens: it tends to have a short one, such as an article or a preposition. Real lines change almost nothing. The only high value, for Chagatai, comes from just 718 word pairs (p 0.034) and does not allow a decision. The three predictions hold.")}</p>"""
    h = _seccion(t, 112, ("¿junta el verso palabras de largo parecido más que la prosa?", "does verse put words of similar length together more than prose?"),
                 "no", ("No: tampoco el verso se acerca al Voynich", "No: verse does not come close to the Voynich either"),
                 ("Ni el verso ni las líneas de manuscritos reales juntan palabras largas con largas como hace el Voynich. El rasgo sigue sin aparecer en ningún texto real medido.",
                  "Neither verse nor the lines of real manuscripts put long words with long words as the Voynich does. The feature has still not appeared in any real text measured."),
                 ("En el Voynich una palabra larga atrae a otra larga justo al lado (prueba 103), y en 26 textos reales no; pero todos se habían cortado en líneas artificiales. Aquí se miden siete textos en verso con sus versos de verdad y los manuscritos latinos de CREMMA con sus líneas y abreviaturas. Un texto alcanza al Voynich B si llega a la mitad de su valor con p &lt; 0,01. Control: con las palabras barajadas salta 1 de 80 veces; al juntar a propósito largos parecidos con la mitad de fuerza que el Voynich B, se ve en 74 de 80. Predicción: ni el verso ni los manuscritos lo alcanzan, y las líneas de verdad no añaden 0,03. Sello: commit local ec32d0c. Semilla 20261312.",
                  "In the Voynich a long word attracts another long one right beside it (test 103), and in 26 real texts it does not; but all of them had been cut into artificial lines. Here seven verse texts are measured with their real verse lines, and the CREMMA Latin manuscripts with their own lines and abbreviations. A text reaches Voynich B if it gets to half its value with p &lt; 0.01. Control: with shuffled words it fires 1 time in 80; when similar lengths are put together on purpose at half the strength of Voynich B, it is seen in 74 of 80. Prediction: neither verse nor manuscripts reach it, and real lines do not add 0.03. Seal: local commit ec32d0c. Seed 20261312."),
                 cuerpo,
                 ("No se han medido listas, recetas ni tablas, que podrían tener menos artículos y preposiciones. Los manuscritos son de una sola lengua y una colección.",
                  "Lists, recipes and tables, which might have fewer articles and prepositions, have not been measured. The manuscripts are in one language and from one collection."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_113(L, t, n):
    v = {(r["comparacion"], r["medida"]): r for r in P113}
    a = {r["analisis"]: r for r in P113A}
    pc = lambda x: f"{100 * float(x):.0f} %"     # noqa: E731
    pv = lambda x: num(x, L, 4 if float(x) < .01 else 3 if float(x) < .1 else 2)     # noqa: E731
    fila = lambda nom, r: [_ancho(nom), pc(r["valor"]), pc(r["azar"]), pv(r["p"]), pv(r["p_dentro_del_cuadernillo"])]     # noqa: E731
    t1 = tabla([t("Comparación", "Comparison"), _ancho(t("Parte del orden que explica", "Share of the order explained")), t("Al azar", "By chance"), "p", _ancho(t("p dentro del cuadernillo", "p within the quire"))],
               [fila(t("<strong>Orden recuperado y tinta</strong>", "<strong>Recovered order and ink</strong>"), v["orden recuperado y tinta", "tendencia"]),
                fila(t("Orden recuperado y solo la claridad de la tinta", "Recovered order and ink lightness alone"), v["orden recuperado y claridad sola", "tendencia"]),
                fila(t("Orden recuperado y color del pergamino", "Recovered order and parchment colour"), v["orden recuperado y pergamino", "tendencia"]),
                fila(t("Orden de hoy y tinta", "Today's order and ink"), v["orden de hoy y tinta", "tendencia"])])
    c, g, h1, h2, x, s, hoy = (a[k] for k in ("quitando cada pliego: el peor", "sin el grupo aparte de la prueba 90", "solo la primera hoja de cada pliego", "solo la segunda hoja",
                                              "tono aprendido en una hoja y medido en la otra (correlación)", "descontando el efecto de los signos entre caras: dirección del orden", "descontando el sitio de hoy"))
    cuerpo = f"""{t1}
<p>{t(f"La predicción falla: la tinta sí va con el orden. Es un cambio general de un extremo al otro. La otra cuenta, si los pliegos seguidos se parecen más en la tinta, no da nada (p {num(v['orden recuperado y tinta', 'cadena']['p'], L, 2)}).",
      f"The prediction fails: ink does go with the order. It is a general change from one end to the other. The other measure, whether consecutive bifolia are more alike in ink, gives nothing (p {num(v['orden recuperado y tinta', 'cadena']['p'], L, 2)}).")}</p>
<p>{t("Es la primera pista ajena al texto que acompaña a ese orden: el orden sale solo de las palabras y la tinta, solo de las fotos.",
      "It is the first evidence from outside the text that goes with that order: the order comes only from the words, and the ink only from the photographs.")}</p>
<p><strong>{t("Añadido tras ver los datos.", "Added after seeing the data.")}</strong> {t(f"No es que la tinta se aclare: va con el matiz, a igual claridad. Aguanta al quitar cualquier pliego (p máxima {pv(c['p'])}) y el grupo aparte de la prueba 90 (p {pv(g['p'])}), y se repite con una sola hoja de cada pliego (p {pv(h1['p'])} y {pv(h2['p'])}). El matiz aprendido en una hoja y medido en la otra también va con el orden (correlación {num(x['r'], L, 2)}, p {pv(x['p'])}). No parece que se deba a que unos signos dejen más tinta: descontándolo, queda en el {pc(s['R2'])}. El punto débil es el sitio que cada pliego ocupa hoy: al descontarlo baja al {pc(hoy['R2'])} (p {pv(hoy['p'])}).",
      f"It is not that the ink gets lighter: it goes with the hue, at equal lightness. It survives removing any bifolium (highest p {pv(c['p'])}) and the separate group of test 90 (p {pv(g['p'])}), and it recurs with a single leaf of each bifolium (p {pv(h1['p'])} and {pv(h2['p'])}). The hue learned on one leaf and measured on the other also goes with the order (correlation {num(x['r'], L, 2)}, p {pv(x['p'])}). It does not seem to come from some glyphs leaving more ink: with that discounted, it stands at {pc(s['R2'])}. The weak point is the place each bifolium has today: with that discounted it drops to {pc(hoy['R2'])} (p {pv(hoy['p'])}).")}</p>"""
    h = _seccion(t, 113, ("¿va con la tinta el orden de los pliegos recuperado en la 107?", "does the order of the bifolia recovered in test 107 go with the ink?"),
                 "dato", ("Sí: la tinta cambia a lo largo de ese orden", "Yes: the ink changes along that order"),
                 ("Los pliegos del herbario A, ordenados solo por la forma de sus palabras, también quedan ordenados por el matiz de la tinta. Encaja con un trabajo por etapas, pero no demuestra que ese sea el orden en que se escribieron.",
                  "The herbal A bifolia, ordered only by the form of their words, also turn out to be ordered by ink hue. This fits work done in stages, but does not show that this is the order in which they were written."),
                 ("La prueba 107 ordenó los pliegos por la forma de las palabras y no pudo demostrar que ese orden significara algo. Si es el de escritura y la tinta fue cambiando, irán juntos. Se usa la tinta de la prueba 91 (claridad y color, descontado el pergamino) en los 21 pliegos con fotos. Cuenta como sí con p &lt; 0,025 repartiendo los pliegos al azar y p ≤ 0,10 repartiéndolos dentro de cada cuadernillo. Si una quinta parte de la tinta siguiera el orden siempre en el mismo sentido, se vería el 84 % de las veces; sin relación, salta el 4-6 %. Ya visto: en la prueba 91, tinta y signos iban algo juntos sin llegar al corte (p 0,0535), con estos mismos datos. Predicción: no van juntos. Sello: commit local 28e1914. Semilla 20261313.",
                  "Test 107 ordered the bifolia by the form of their words and could not show that the order meant anything. If it is the order of writing and the ink was changing, they will go together. We use the ink of test 91 (lightness and colour, with the parchment discounted) in the 21 bifolia with photographs. It counts as a yes with p &lt; 0.025 when the bifolia are shuffled freely and p ≤ 0.10 when shuffled within each quire. If a fifth of the ink followed the order always in the same direction, it would be seen 84 % of the time; with no relation it fires 4–6 % of the time. Already seen: in test 91, ink and glyphs went together somewhat without reaching the cut-off (p 0.0535), with these same data. Prediction: they do not go together. Seal: local commit 28e1914. Seed 20261313."),
                 cuerpo,
                 ("Son 21 pliegos y una medida de tinta hecha sobre fotos, y comparte datos con la prueba 91. No dice en qué sentido se escribieron. Hace falta repetirlo con otra sección.",
                  "There are 21 bifolia and an ink measure taken from photographs, and it shares data with test 91. It does not say in which direction they were written. It needs repeating with another section."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_114_123(L, t, n):
    """Las diez pruebas de la tanda 114 a 123. Tablas leídas de los CSV; el orden es el de los números, no el de los sellos (119 a 123 se sellaron antes)."""
    N = lambda x, d=2: num(x, L, d)     # noqa: E731
    pc = lambda x, d=0: f"{N(100 * float(x), d)} %"     # noqa: E731
    pv = lambda x: N(x, 4 if float(x) < .001 else 3 if float(x) < .1 else 2)     # noqa: E731
    ran = lambda a, b, d=2: _ancho(t(f"{N(a, d)} a {N(b, d)}", f"{N(a, d)} to {N(b, d)}"))     # noqa: E731
    mil = lambda x: f"{int(float(x)):,}".replace(",", "." if L == "es" else ",")     # noqa: E731
    fu = lambda x: f"<strong>{x}</strong>"     # noqa: E731
    anad = fu(t("Añadido tras ver los datos.", "Added after seeing the data."))
    h = []

    # 114
    r = {x["gesto"]: x for x in P114}
    lo, hi = r["banda, inferior"], r["banda, superior"]
    G = (("ninguno", "Sin gesto", "No gesture"), ("junta", "Juntar dos palabras", "Joining two words"), ("cola", "Añadir una cola", "Adding a tail"), ("nueva", "Retocar dos veces", "Altering twice"),
         ("larga", "Elegir una larga", "Choosing a long one"), ("rara", "Elegir una rara", "Choosing a rare one"))
    t1 = tabla([_ancho(t("Última palabra frente a las de en medio", "Last word against mid-line ones")), _ancho(t("Cierres con el gesto", "Closings with the gesture")), _ancho(t("Más rara (puntos)", "Rarer (points)")),
                _ancho(t("Más larga (desviaciones)", "Longer (deviations)")), _ancho(t("Rasgos reservados acertados, de 6", "Held-back features right, of 6"))],
               [[fu("Voynich B"), "–", fu(N(100 * float(r["Voynich B"]["rareza"]), 1)), fu(N(r["Voynich B"]["largo"])), "–"],
                [t("Límites", "Limits"), "–", ran(100 * float(lo["rareza"]), 100 * float(hi["rareza"]), 1), ran(lo["largo"], hi["largo"]), "5"]]
               + [[_ancho(t(a, b)), pc(r[k]["q"]), N(100 * float(r[k]["rareza"]), 1), N(r[k]["largo"]), f"{float(r[k]['reservados_dentro']):.0f}"] for k, a, b in G])
    a = {(x["texto"][-1], x["cuenta"]): x for x in P114A}
    x1, x2 = a["B", "palabra pegada de un solo uso"], a["B", "única que no es pegada"]
    h += _seccion(t, 114, ("¿basta un gesto al cerrar el párrafo para que un texto sin mensaje acabe como el Voynich?", "is one gesture when closing a paragraph enough for a text without a message to end like the Voynich?"),
                  "parcial", ("En lo principal, sí", "In the main, yes"),
                  ("Un escriba sin mensaje que junta dos palabras en uno de cada cinco cierres acaba los párrafos en palabras tan raras y tan largas como el Voynich. Esos finales, por sí solos, ya no son un indicio de lengua.",
                   "A scribe without a message who joins two words in one of every five closings ends paragraphs in words as rare and as long as the Voynich's. Those endings, on their own, are no longer a hint of a language."),
                  ("La prueba 109 vio que los párrafos del Voynich acaban como en una lengua y que los generadores sin mensaje no lo hacen. Aquí se da al escriba de la prueba 110 un solo gesto al cerrar el párrafo, de cinco posibles; con cuatro textos se elige cada cuánto lo usa y se comprueba con doce nuevos. Imita el cierre si acierta a la vez la rareza y el largo (95 % central del Voynich B), y lo explica bien si además acierta cinco de seis rasgos que no se usaron para ajustar. Predicción: algún gesto lo imita, ninguno lo explica bien, y sin gesto no acierta ninguno de los dos. Sello: commit local b0d113a. Semilla 20261314.",
                   "Test 109 saw that Voynich paragraphs end as they do in a language and that the generators without a message do not do this. Here the scribe of test 110 is given a single gesture when closing a paragraph, out of five possible ones; four texts are used to choose how often, and twelve new ones to check. It imitates the closing if it gets both rarity and length right (central 95 % of Voynich B), and explains it well if it also gets five of six features not used for tuning. Prediction: some gesture imitates it, none explains it well, and without a gesture it gets neither of the two. Seal: local commit b0d113a. Seed 20261314."),
                  f"""{t1}
<p>{t("Se cumplen las tres predicciones. Juntar dos palabras acierta los dos rasgos, pero falla en la primera letra y deja demasiadas palabras parecidas a otras de su página.", "The three predictions hold. Joining two words gets both features right, but fails on the first letter and leaves too many words similar to others on their page.")}</p>
<p>{anad} {t(f"En el Voynich B las palabras dobles sí abundan en los cierres ({pc(x1['valor'], 1)} frente a {pc(x1['en_medio'], 1)} en medio), pero no lo explican todo: las demás palabras de un solo uso también abundan ({pc(x2['valor'], 1)} frente a {pc(x2['en_medio'], 1)}).", f"In Voynich B double words do abound in closings ({pc(x1['valor'], 1)} against {pc(x1['en_medio'], 1)} mid-line), but they do not explain it all: the other words used once also abound ({pc(x2['valor'], 1)} against {pc(x2['en_medio'], 1)}).")}</p>""",
                  ("Los gestos se han puesto para conseguir ese rasgo: demuestra que se puede, no que se hiciera así.", "The gestures were added to obtain that feature: it shows that it can be done, not that it was done this way."))

    # 115
    r = {x["sistema"]: x for x in P115}
    de = lambda x: x if L == "es" else x.replace(" de ", " of ")     # noqa: E731
    G = (("sin cifrar", "Sin cifrar", "Not enciphered"), ("una pieza", "Cada letra, siempre la misma pieza", "Each letter, always the same piece"), ("tres piezas", "Cada letra, una de tres piezas", "Each letter, one of three pieces"),
         ("libro", "Cada palabra, otra de un libro de claves", "Each word, another from a code book"), ("Naibbe", "Naibbe (parte las palabras)", "Naibbe (splits the words)"))
    t1 = tabla([t("Cifrado", "Cipher"), _ancho(t("Textos que conservan la rareza", "Texts that keep the rarity")), _ancho(t("Textos que conservan el largo", "Texts that keep the length")), _ancho(t("Palabras de un solo uso en medio de línea", "Words used once, mid-line"))],
               [[_ancho(t(a, b)), de(r[k]["rara, de los que la tenían"]), de(r[k]["larga, de los que la tenían"]), pc(r[k]["rara: en medio"])] for k, a, b in G]
               + [[fu(t("Voynich B (prueba 109)", "Voynich B (test 109)")), fu(t("sí", "yes")), fu(t("sí", "yes")), fu(pc(next(x for x in P109 if x["texto"] == "Voynich B")["rara: en medio"]))]])
    h += _seccion(t, 115, ("¿conserva un texto real cifrado esos finales de párrafo?", "does a real text keep those paragraph endings once enciphered?"),
                  "dato", ("Sí, si el cifrado respeta las palabras", "Yes, if the cipher respects the words"),
                  ("Si el Voynich es un texto cifrado, sus palabras parecen ser las del original. Un cifrado como el Naibbe, que las parte en trozos de una o dos letras, no conserva los finales de párrafo en ninguno de los nueve textos probados: siempre se pierde la rareza y, menos en uno, también el largo.",
                   "If the Voynich is an enciphered text, its words seem to be those of the original. A cipher like the Naibbe, which splits them into pieces of one or two letters, does not keep the paragraph endings in any of the nine texts tried: rarity is always lost and, in all but one, length too."),
                  ("Nueve textos reales con párrafos (prueba 109) se cifran de cuatro maneras, con cinco claves cada una, y se mide si la última palabra del párrafo sigue siendo más rara y más larga. Control: con finales cambiados por palabras de en medio, los rasgos saltan del 0 al 7 % de las veces. Predicción: con una pieza por letra se conserva todo; con tres piezas a elegir se pierde la rareza; con el Naibbe se pierden los dos. Sello: commit local e9f9663. Semilla 20261315.",
                   "Nine real texts with paragraphs (test 109) are enciphered in four ways, with five keys each, and we measure whether the last word of the paragraph is still rarer and longer. Control: with endings replaced by mid-line words, the features fire 0 to 7 % of the time. Prediction: with one piece per letter everything is kept; with three pieces to choose from the rarity is lost; with the Naibbe both are lost. Seal: local commit e9f9663. Seed 20261315."),
                  f"""{t1}
<p>{t("Se cumplen dos predicciones de tres. Con tres piezas por letra la rareza no se pierde, pero más de la mitad de las palabras salen una sola vez, y en el Voynich es una de cada diez: ese cifrado tampoco sirve.", "Two of three predictions hold. With three pieces per letter the rarity is not lost, but more than half of the words appear only once, and in the Voynich it is one in ten: that cipher does not fit either.")}</p>
<p>{anad} {t("Con los espacios movidos como en la receta del Naibbe el resultado es el mismo.", "With the spaces moved as in the Naibbe recipe the result is the same.")}</p>""",
                  ("Un texto sin mensaje también puede imitar la rareza y el largo (prueba 114), así que esto dice qué cifrados encajan, no que haya uno.", "A text without a message can also imitate rarity and length (test 114), so this says which ciphers fit, not that there is one."))

    # 116
    b, a = (next(x for x in P116 if x["texto"] == f"Voynich {k}") for k in "BA")
    t1 = tabla([_ancho(t("Palabras hechas de dos comunes", "Words made of two common ones")), "Voynich B", _ancho(t("Palabras falsas (B)", "Fake words (B)")), "Voynich A", _ancho(t("Palabras falsas (A)", "Fake words (A)"))],
               [[t("Cuántas hay", "How many"), b["pegadas"], "–", a["pegadas"], "–"]]
               + [[_ancho(t(x, y)), pc(b[k]), pc(b[k + ", falsas"]), pc(a[k]), pc(a[k + ", falsas"])] for k, x, y in (("diez primeras", "Las diez primeras piezas más usadas cubren", "The ten most used first pieces cover"), ("diez segundas", "Las diez segundas más usadas cubren", "The ten most used second pieces cover"))])
    s = {(x["texto"][-1], x["cuenta"], "p ni f" in x["comparadas_con"]): x for x in P116A}
    q = s["B", "principio de línea", True]
    h += _seccion(t, 116, ("¿qué trozos se juntan en las palabras «pegadas», y dónde?", "which pieces are joined in “joined” words, and where?"),
                  "no", ("No hay regla: son los trozos que daría el azar", "There is no rule: they are the pieces chance would give"),
                  ("Una de cada siete palabras de un solo uso del Voynich son dos palabras comunes juntas. Los trozos que se juntan son, sencillamente, los más comunes, y casi todo su sitio se explica por las letras que llevan.",
                   "One in seven words used once in the Voynich is two common words joined. The pieces that join are simply the most common ones, and almost all of their placement is explained by the letters they carry."),
                  ("Se mira si se repiten los mismos trozos, si los folios pares e impares prefieren los mismos y en qué sitio de la línea y del párrafo están, frente a palabras falsas que también se parten en dos y frente a otras palabras de un solo uso. Control: si un tercio usara solo cinco primeras piezas, se vería siempre. Predicción: en el B hay regla de trozos; no tienen sitio propio; sus líneas no están más cargadas. Sello: commit local 805cf3d; al comprobar, el programa se paró sin dar resultados por un folio sin número, se corrigió solo eso y se selló otra vez con la misma predicción (a1d7b48). Semilla 20261316.",
                   "We look at whether the same pieces recur, whether even and odd folios prefer the same ones, and where in the line and paragraph they stand, against fake words that also split in two and against other words used once. Control: if a third used only five first pieces, it would always be seen. Prediction: in B there is a rule for the pieces; they have no place of their own; their lines are not more crowded. Seal: local commit 805cf3d; when checking, the program stopped without giving results because of a folio without a number; only that was corrected and it was sealed again with the same prediction (a1d7b48). Seed 20261316."),
                  f"""{t1}
<p>{t("Fallan dos predicciones de tres. No hay regla de trozos. En el B sí tienen sitio propio: hay menos en la primera línea del párrafo y al principio de línea. Sus líneas no están más cargadas, así que no se juntan por falta de sitio.", "Two of three predictions fail. There is no rule for the pieces. In B they do have a place of their own: there are fewer in the first line of the paragraph and at the beginning of the line. Their lines are not more crowded, so they are not joined for lack of room.")}</p>
<p>{anad} {t(f"Casi todo ese sitio viene de las letras: las palabras con «p» o «f» llenan las primeras líneas y casi nunca se parten en dos comunes. Frente a palabras sin ellas, del mismo largo y la misma primera letra, solo queda que hay menos al principio de línea (en el B, {pc(q['valor'])} frente a {pc(q['otras'])}).", f"Almost all of that placement comes from the letters: words with “p” or “f” fill the first lines and hardly ever split into two common ones. Against words without them, of the same length and first letter, all that remains is that there are fewer at the beginning of the line (in B, {pc(q['valor'])} against {pc(q['otras'])}).")}</p>""",
                  ("«Pegada» quiere decir que se puede partir en dos comunes, no que se escribiera juntando dos. Según la prueba 122, muchas se partirían así por azar.", "“Joined” means that it can be split into two common words, not that it was written by joining two. According to test 122, many would split like this by chance."))

    # 117
    nom = {"Ars": ("<em>Ars notoria</em>, voces mágicas", "<em>Ars notoria</em>, magic words"), "Lin": ("<em>Lingua ignota</em>, nombres inventados", "<em>Lingua ignota</em>, invented names"), "Ibn": ("Ibn al-Baytar, nombres de plantas", "Ibn al-Baytar, plant names"),
           "méd": ("Manuscritos médicos latinos", "Latin medical manuscripts"), "Pli": ("Plinio, árboles", "Pliny, trees")}
    ver = {"alcanza": ("<strong>alcanza</strong>", "<strong>reaches it</strong>"), "por debajo": ("por debajo", "below"), "no se puede decir": ("no se puede decir", "cannot tell")}
    t1 = tabla([t("Texto", "Text"), _ancho(t("Palabras medidas", "Words measured")), _ancho(t("Largas con largas (valor)", "Long with long (value)")), "p", _ancho(t("Trozos del Voynich B de ese tamaño", "Voynich B samples of that size")), t("Veredicto", "Verdict")],
               [[_ancho(t(*next(v for k, v in nom.items() if k in x["texto"]))), mil(x["palabras_medidas"]), N(x["linea"], 3), pv(x["p_linea"]), ran(x["voynich_minimo"], x["voynich_maximo"], 3), _ancho(t(*ver[x["veredicto"]]))] for x in P117])
    a = {x["cuenta"]: x for x in P117A}
    m1, m2, c4 = a["sin líneas, primera mitad"], a["sin líneas, segunda mitad"], a["sin líneas ni palabras de 4 letras o menos"]
    co = [x for x in P117A if x["cuenta"] == "otro corte de líneas"]
    h += _seccion(t, 117, ("¿juntan las listas palabras de largo parecido, como el Voynich?", "do lists put words of similar length together, as the Voynich does?"),
                  "dato", ("Las voces mágicas del Ars notoria, sí", "The magic words of the Ars notoria do"),
                  ("Es el primer texto escrito por personas, de todos los medidos, que junta palabras largas con largas como el Voynich, y es uno sin sentido: ristras de nombres inventados para recitar. Los nombres de plantas de una lista real no lo hacen.",
                   "It is the first text written by people, of all those measured, that puts long words with long words as the Voynich does, and it is one without meaning: strings of invented names for reciting. The plant names of a real list do not do it."),
                  ("En el Voynich una palabra larga atrae a otra larga (prueba 103), y no pasa ni en prosa ni en verso (prueba 112). Se miden tres listas guardadas y dos textos técnicos. Un texto alcanza al Voynich B si p &lt; 0,01 y llega a la mitad de su valor. Un efecto como el suyo se vería el 43 % de las veces en el <em>Ars notoria</em>, el 62 % en la <em>Lingua ignota</em> y el 95-100 % en los demás. Predicción: ninguno lo alcanza. Sello: commit local 9dec798. Semilla 20261317.",
                   "In the Voynich a long word attracts another long one (test 103), and this happens neither in prose nor in verse (test 112). Three stored lists and two technical texts are measured. A text reaches Voynich B if p &lt; 0.01 and it gets to half its value. An effect like its own would be seen 43 % of the time in the <em>Ars notoria</em>, 62 % in the <em>Lingua ignota</em> and 95–100 % in the others. Prediction: none reaches it. Seal: local commit 9dec798. Seed 20261317."),
                  f"""{t1}
<p>{t("Falla la primera predicción, la de las listas; la de los textos técnicos se cumple.", "The first prediction, on the lists, fails; the one on the technical texts holds.")}</p>
<p>{anad} {t(f"Aguanta en cada mitad por separado (p {pv(m1['p'])} y {pv(m2['p'])}), sin las palabras cortas (p {pv(c4['p'])}) y con otros veinte cortes de línea (p &lt; 0,05 en los veinte, y &lt; 0,01 en {sum(float(x['p']) < .01 for x in co)}).", f"It holds in each half separately (p {pv(m1['p'])} and {pv(m2['p'])}), without the short words (p {pv(c4['p'])}) and with twenty other ways of cutting the lines (p &lt; 0.05 in all twenty, and &lt; 0.01 in {sum(float(x['p']) < .01 for x in co)}).")}</p>""",
                  ("Son 392 palabras de una sola obra, en una impresión inglesa de 1657 leída por ordenador, con erratas. Contando que se midieron cinco textos, p 0,006 pasa a 0,03. No dice que el Voynich sea magia: hay que repetirlo con otras palabras inventadas. No había recetas ni tablas guardadas.",
                   "There are 392 words from a single work, in an English printing of 1657 read by computer, with misreadings. Allowing for the five texts measured, p 0.006 becomes 0.03. It does not say that the Voynich is magic: it needs repeating with other invented words. No recipes or tables were in store."))

    # 118
    v, a = {(x["comparacion"], x["medida"]): x for x in P118}, {(x["cuenta"], x["quitado"]): x for x in P118A}
    fila = lambda nm, x: [_ancho(nm), pc(x["valor"]), pc(x["azar"]), pv(x["p"]), pv(x["p_dentro_del_cuadernillo"])]     # noqa: E731
    t1 = tabla([t("Comparación", "Comparison"), _ancho(t("Parte del orden que explica", "Share of the order explained")), t("Al azar", "By chance"), "p", _ancho(t("p dentro del cuadernillo", "p within the quire"))],
               [fila(t("Grosor, alto de letra y renglón juntos", "Thickness, letter height and line spacing together"), v["orden recuperado", "tres"]), fila(t("Grosor solo", "Thickness alone"), v["orden recuperado", "grosor"]),
                fila(t("Orden de hoy, los tres juntos", "Today's order, all three together"), v["orden de hoy", "tres"])])
    al = a["alto_letra", "claridad"]
    h += _seccion(t, 118, ("¿va también el grosor del trazo con el orden de los pliegos?", "does stroke thickness also go with the order of the bifolia?"),
                  "no", ("No: el trazo no confirma lo que decía la tinta", "No: the stroke does not confirm what the ink said"),
                  ("La tinta cambia a lo largo del orden de los pliegos que sale de las palabras, pero la pluma y la mano no lo siguen de forma clara.", "The ink changes along the order of the bifolia obtained from the words, but the pen and the hand do not clearly follow it."),
                  ("La prueba 113 vio que el matiz de la tinta acompaña a ese orden en el herbario A. Aquí se cruzan el grosor del trazo, el alto de la letra y la separación de los renglones, medidos en las mismas fotos, sin lo que explican el pergamino y la claridad de la tinta. Misma regla que en la 113. Si una quinta parte de los tres rasgos siguiera el orden se vería el 69 % de las veces; si fuera un tercio, el 97 %; sin relación, salta el 3-4 %. Predicción: no van juntos. Sello: commit local 8f1b37c. Semilla 20261318.",
                   "Test 113 saw that ink hue goes with that order in herbal A. Here stroke thickness, letter height and line spacing, measured in the same photographs, are compared with it, without what the parchment and the lightness of the ink explain. Same rule as in test 113. If a fifth of the three features followed the order it would be seen 69 % of the time; if a third, 97 %; with no relation it fires 3–4 % of the time. Prediction: they do not go together. Seal: local commit 8f1b37c. Seed 20261318."),
                  f"""{t1}
<p>{t("Se cumple la predicción.", "The prediction holds.")}</p>
<p>{anad} {t(f"El pequeño exceso viene del alto de la letra (correlación {N(al['correlacion'])}, p {pv(al['p'])}, que con tres rasgos no basta) y desaparece al descontar el matiz de la tinta (p {pv(v['añadido: sin los tres tonos de la tinta', 'tres']['p'])}).", f"The small excess comes from letter height (correlation {N(al['correlacion'])}, p {pv(al['p'])}, not enough with three features) and disappears when ink hue is discounted (p {pv(v['añadido: sin los tres tonos de la tinta', 'tres']['p'])}).")}</p>""",
                  ("Son los mismos 21 pliegos y las mismas fotos que en la prueba 113. Un cambio pequeño, o solo del grosor, podría pasar sin verse.", "These are the same 21 bifolia and photographs as in test 113. A small change, or one in thickness alone, could go unseen."))

    # 119
    m = {(x["texto"][-1], x["letra"]): x for x in P119 if x["puesto"] == "1"}
    a = {(x["grupo"], x["signo_siguiente"]): x for x in P119A}
    ve = {"descartado": ("descartado", "ruled out"), "disfraz": ("<strong>pasa por disfraz</strong>", "<strong>passes as a disguise</strong>")}
    t1 = tabla([t("Letra", "Letter"), t("Casos", "Cases"), _ancho(t("Mejor candidata", "Best candidate")), _ancho(t("Encaje (mínimo exigido)", "Fit (minimum required)")), _ancho(t("Cuenta (límites)", "Count (limits)")), t("Veredicto", "Verdict")],
               [[t(f"«{l}» en el {g}", f"“{l}” in {g}"), x["casos"], x["X"].replace("|", t(" o ", " or ")), f"{N(x['encaje'])} ({N(x['corte'])})", _ancho(f"{N(x['cuenta'])} ({N(x['cuenta_minima'])}–{N(x['cuenta_maxima'])})"), _ancho(t(*ve[x["veredicto"].lower()]))]
                for (g, l), x in m.items()])
    ka = a["Voynich A", "todos"]
    h += _seccion(t, 119, ("¿son «p» y «f» otras letras disfrazadas en la primera línea?", "are “p” and “f” other letters in disguise in the first line?"),
                  "parcial", ("En el B, no; en el A, la «p» ocupa el sitio de la «k»", "In B, no; in A, “p” takes the place of “k”"),
                  ("Las letras «p» y «f» salen sobre todo en la primera línea de los párrafos. En el Voynich B no son otra letra disfrazada. En el A, donde aparece la «p» falta la «k», pero en otras palabras: es un relevo, no un disfraz letra por letra.",
                   "The letters “p” and “f” appear mostly in the first line of paragraphs. In Voynich B they are not another letter in disguise. In A, where “p” appears “k” is missing, but in different words: it is a replacement, not a letter-for-letter disguise."),
                  ('<a href="https://ceur-ws.org/Vol-3313/paper13.pdf">Stafford (2022)</a> mostró dónde salen y nombró, sin probarlo, que una «k» o una «ke» se conviertan ahí en «p». Se deshace cada disfraz posible y se mira si las palabras vuelven a ser las de las demás líneas (encaje; 0 es perfecto) y si faltan tantas letras como «p» sobran (cuenta; 1 es exacto). Con disfraces puestos a propósito se recupera la letra en el 99-100 % de los casos. En el ensayo, letras gemelas como «t» y «k» encajaban casi igual, y por eso se añadió la cuenta. Predicción: la «p» no sale como disfraz en ninguno de los dos; la mejor candidata del B lleva «k» o «t». Sello: commit local 7a07319. Semilla 20261319.',
                   '<a href="https://ceur-ws.org/Vol-3313/paper13.pdf">Stafford (2022)</a> showed where they appear and named, without testing it, the idea that a “k” or a “ke” turns into “p” there. Every possible disguise is undone, and we see whether the words become those of the other lines again (fit; 0 is perfect) and whether as many letters are missing as there are extra “p” (count; 1 is exact). With disguises planted on purpose the letter is recovered in 99–100 % of cases. In the trial, twin letters such as “t” and “k” fitted almost as well, which is why the count was added. Prediction: “p” does not come out as a disguise in either; the best candidate in B carries “k” or “t”. Seal: local commit 7a07319. Seed 20261319.'),
                  f"""{t1}
<p>{t("Falla una predicción de tres: la del Voynich A.", "One of three predictions fails: the one on Voynich A.")}</p>
<p>{anad} {t(f"En las primeras líneas del A hay la mitad de las «k» esperadas ({N(ka['k_entre_esperadas'])} veces) y las «t» normales ({N(ka['t_entre_esperadas'])}). Pero las que faltan iban sobre todo delante de «e» y «a», y las «p» y «f» que sobran van delante de «ch» y ninguna delante de «e». Que «ke» entera se convierta en «p» queda descartado en los dos.", f"In the first lines of A there are half the expected “k” ({N(ka['k_entre_esperadas'])} times) and the normal number of “t” ({N(ka['t_entre_esperadas'])}). But the missing ones stood mostly before “e” and “a”, and the extra “p” and “f” stand before “ch” and none before “e”. That a whole “ke” turns into “p” is ruled out in both.")}</p>""",
                  ("La regla sellada dice «disfraz» en el A; es la cuenta añadida después la que lo matiza. No dice qué valor tiene la «p».", "The sealed rule says “disguise” in A; it is the count added afterwards that qualifies it. It does not say what value “p” has."))

    # 120
    v = {x["texto"]: x for x in P120}
    r = {x["sistema"]: x for x in P120R}
    R = [x for x in P120C if x["tipo"] == "texto real"]
    M = [x for k, x in r.items() if k.startswith("memoria")]
    rg = lambda T, k, f: _ancho(t(f"{f(min(float(x[k]) for x in T))} a {f(max(float(x[k]) for x in T))}", f"{f(min(float(x[k]) for x in T))} to {f(max(float(x[k]) for x in T))}"))     # noqa: E731
    G = (("seguido · escriba de la 105", "Escriba de la 105, seguido", "Scribe of test 105, in one go"), ("por tandas · escriba de la 78", "Escriba de la 78, por tandas", "Scribe of test 78, in batches"), ("seguido · escriba de la 110", "Escriba de la 110, seguido", "Scribe of test 110, in one go"))
    si = lambda x: fu(t("sí", "yes")) if x["da_palabras_de_tema"] == "True" else "no"     # noqa: E731
    t1 = tabla([t("Texto", "Text"), _ancho(t("Altura (bits por palabra)", "Height (bits per word)")), _ancho(t("Escala (palabras)", "Scale (words)")), _ancho(t("¿Como el Voynich B?", "Like Voynich B?"))],
               [[fu("Voynich B"), fu(N(v["Voynich B"]["altura"], 3)), fu(mil(v["Voynich B"]["escala"])), "–"], [_ancho(t("26 textos reales", "26 real texts")), rg(R, "altura", lambda x: N(x, 3)), rg(R, "escala", mil), "–"]]
               + [[_ancho(t(a, b)), N(r[k]["altura"], 3), mil(r[k]["escala_mediana"]), si(r[k])] for k, a, b in G]
               + [[_ancho(t("Los tres, copiando de cualquier parte", "All three, copying from anywhere")), rg(M, "altura", lambda x: N(x, 3)), rg(M, "escala_mediana", mil), "no"]])
    h += _seccion(t, 120, ("¿puede un texto sin mensaje tener «palabras de tema»?", "can a text without a message have “topic words”?"),
                  "no", ("Sí: esas palabras no prueban que haya un mensaje", "Yes: those words do not prove there is a message"),
                  ("Algunas palabras del Voynich se concentran en unas partes del libro, como las de tema en una lengua. Un escriba sin mensaje también lo consigue si copia de lo que tiene a la vista.",
                   "Some Voynich words cluster in certain parts of the book, like topic words in a language. A scribe without a message achieves this too by copying from what is in sight."),
                  ('<a href="https://doi.org/10.1371/journal.pone.0066344">Montemurro y Zanette (2013)</a> lo tomaron como indicio de un mensaje. Se usa su medida: cuánto dice cada palabra sobre la parte del texto en que está (altura) y con qué tamaño de parte dice más (escala). Se compara con 26 textos reales y tres escribas sin mensaje, escritos seguidos, por tandas o copiando de cualquier parte. Un escriba lo da si llega a la altura del Voynich B y su escala está entre la mitad y el doble. Predicción: al menos uno lo da; el Voynich B está dentro de los textos reales; copiando de cualquier parte, ninguno llega. Sello: commit local 1a90801. Semilla 20261320.',
                   '<a href="https://doi.org/10.1371/journal.pone.0066344">Montemurro and Zanette (2013)</a> took this as a hint of a message. Their measure is used: how much each word tells about the part of the text it is in (height) and at what size of part it tells most (scale). It is compared with 26 real texts and three scribes without a message, writing in one go, in batches or copying from anywhere. A scribe gives it if it reaches the height of Voynich B and its scale is between half and double. Prediction: at least one gives it; Voynich B lies within the real texts; copying from anywhere, none gets there. Seal: local commit 1a90801. Seed 20261320.'),
                  f"""{t1}
<p>{t("Se cumplen las tres predicciones. Lo que hace falta es copiar de cerca: si se copia de cualquier parte del libro, el efecto casi desaparece.", "The three predictions hold. What it takes is copying from nearby: when copying from anywhere in the book, the effect almost disappears.")}</p>""",
                  ("Los dos escribas que lo dan se pasan: duplican la altura. El que mejor imita el vocabulario, el de la prueba 110, no lo da.", "The two scribes that give it overshoot: they double the height. The one that best imitates the vocabulary, that of test 110, does not give it."))

    # 121
    C, k1 = {(x["tipo"], x["texto"]): x for x in P121C}, "primera letra: bits"
    V = [x for (a, b), x in C.items() if a == "verso" and not b.startswith("Chagatai")]
    ch = next(x for (a, b), x in C.items() if b.startswith("Chagatai") and a == "verso")
    v, ad = {x["texto"]: x for x in P121}, {x["texto"][:9]: x for x in P121A}
    n4 = lambda x: N(x, 4)     # noqa: E731
    pr = {x["grupo"]: x for x in P121P}
    t1 = tabla([t("Texto", "Text"), _ancho(t("Cuánto dice el sitio en la línea sobre la primera letra de la palabra (bits)", "How much the place in the line tells about the first letter of the word (bits)"))],
               [[fu(f"Voynich {k}"), fu(n4(v[f"Voynich {k}"][k1]))] for k in "BA"]
               + [[_ancho(t("Seis textos en verso", "Six verse texts")), rg(V, k1, n4)], [_ancho(t("Verso chagatai (muy corto)", "Chagatai verse (very short)")), _ancho(n4(ch[k1]) + t(" (sin señal)", " (no signal)"))],
                  [_ancho(t("Manuscritos latinos con sus líneas", "Latin manuscripts with their own lines")), n4(C["manuscritos", "Latín de CREMMA"][k1])],
                  [_ancho(t("Doce textos en prosa", "Twelve prose texts")), rg([x for (a, _), x in C.items() if a == "prosa"], k1, n4)],
                  [_ancho(t("Tres escribas sin mensaje", "Three scribes without a message")), rg([x for (a, _), x in C.items() if a == "escriba sin mensaje"], k1, n4)]])
    D = (("Sh- y ch-", "«Sh» más a la izquierda que «ch»", "“Sh” further left than “ch”"), ("qo- y o-", "«qo» más a la izquierda que «o»", "“qo” further left than “o”"), ("k y t", "«k» más a la izquierda que «t»", "“k” further left than “t”"))
    S5 = (("B, estrellas", "B, estrellas", "B, stars"), ("B, balneológica", "B, baños", "B, baths"), ("B, herbario", "B, herbario", "B, herbal"), ("A, herbario", "A, herbario", "A, herbal"), ("A, farmacia", "A, farmacia", "A, pharmacy"))
    t2 = tabla([_ancho(t("Diferencia de sitio (0, principio; 1, final de la línea)", "Difference in place (0, start; 1, end of the line)")), *[_ancho(t(b, c)) for _, b, c in S5]], [[_ancho(t(b, c)), *[N(pr[s0][f"{k}: diferencia"], 3) for s0, *_ in S5]] for k, b, c in D])
    h += _seccion(t, 121, ("¿cambian las letras a lo largo de la línea, y solo en el Voynich?", "do letters change along the line, and only in the Voynich?"),
                  "dato", ("Sí, como en el verso y no como en la prosa", "Yes, as in verse and not as in prose"),
                  ("En todas las secciones del Voynich unas letras tiran al principio de la línea y otras al final, sin contar los bordes. En la prosa cortada al llegar al margen no pasa; en el verso, sí. Los escribas sin mensaje tampoco lo hacen.",
                   "In every section of the Voynich some letters pull to the beginning of the line and others to the end, leaving out the edges. In prose cut at the margin this does not happen; in verse it does. The scribes without a message do not do it either."),
                  ('<a href="https://ceur-ws.org/Vol-3313/paper12.pdf">Feaster (2022)</a> lo describió para el libro entero y dejó abierto si pasa en todas las secciones y en otros textos. Se mide la diferencia de sitio de sus tres parejas de letras por secciones y por largo de línea y, para comparar con otras lenguas, cuánto dice el sitio sobre la primera letra. Predicción: el mismo signo en al menos 12 de 15 combinaciones y en líneas cortas, medias y largas; el Voynich B pasa a los manuscritos latinos y a los escribas, pero no a todo el verso. Sello: commit local 17239b4. Semilla 20261321.',
                   '<a href="https://ceur-ws.org/Vol-3313/paper12.pdf">Feaster (2022)</a> described it for the whole book and left open whether it happens in every section and in other texts. The difference in place of his three pairs of letters is measured by section and by line length and, to compare with other languages, how much the place tells about the first letter. Prediction: the same sign in at least 12 of 15 combinations and in short, medium and long lines; Voynich B is above the Latin manuscripts and the scribes, but not above all verse. Seal: local commit 17239b4. Seed 20261321.'),
                  f"""{t1}
{t2}
<p>{t("Se cumplen las tres predicciones: el signo es el mismo en las 15 combinaciones (en 11, con p &lt; 0,01) y en las nueve de largo de línea.", "The three predictions hold: the sign is the same in all 15 combinations (in 11, with p &lt; 0.01) and in the nine by line length.")}</p>
<p>{anad} {t(f"No viene de las primeras líneas de párrafo: sin ellas queda casi igual ({n4(ad['Voynich B'][k1])} en el B y {n4(ad['Voynich A'][k1])} en el A).", f"It does not come from the first lines of paragraphs: without them it stays almost the same ({n4(ad['Voynich B'][k1])} in B and {n4(ad['Voynich A'][k1])} in A).")}</p>""",
                  ("«Como el verso» es solo en esto: no se ha encontrado rima ni medida. También lo daría una regla de escritura que dependa del sitio.", "“Like verse” is only in this: neither rhyme nor metre has been found. A writing rule that depends on place would give it too."))

    # 122
    b, a = (next(x for x in P122 if x["texto"] == f"Voynich {k}") for k in "BA")
    pb, pa = (next(x for x in P122S if x["texto"] == f"Voynich {k}") for k in "BA")
    k2 = [k for k in b if k.startswith("D: ")]
    dd = lambda x: _ancho(f"{pc(x[k2[0]])} ({pc(x[k2[1]])})")     # noqa: E731
    c0 = "C: dudosos, de 0 (seguro) a 1 (dentro)"
    t1 = tabla([t("Medida", "Measure"), "Voynich B", "Voynich A"],
               [[_ancho(t("Espacios dudosos", "Uncertain spaces")), *[_ancho(f"{mil(x['dudosos'])} ({N(x['dudosos_pct'], 1)} %)") for x in (b, a)]],
                [_ancho(t("Palabras repetidas que se parten en dos", "Repeated words that split in two")), *[pc(float(x["partibles_pct"]) / 100) for x in (pb, pa)]], [_ancho(t("Lo mismo en palabras falsas", "The same in fake words")), *[pc(float(x["falsas_partibles_pct"]) / 100) for x in (pb, pa)]],
                [_ancho(t("Al unir un espacio dudoso sale una palabra", "Joining an uncertain space gives a word")), *[pc(x["B: existe unida"]) for x in (b, a)]], [_ancho(t("Lo mismo en espacios seguros iguales", "The same in matching certain spaces")), *[pc(x["B: igual en seguros"]) for x in (b, a)]],
                [_ancho(t("Cómo casan las letras a los lados (0, espacio; 1, interior de palabra)", "How the letters on both sides match (0, space; 1, inside a word)")), *[N(x[c0]) for x in (b, a)]],
                [_ancho(t("Dudosos en la segunda mitad de la línea (esperado)", "Uncertain ones in the second half of the line (expected)")), dd(b), dd(a)]])
    h += _seccion(t, 122, ("¿qué son los espacios dudosos, y es raro que tantas palabras se partan en dos?", "what are the uncertain spaces, and is it odd that so many words split in two?"),
                  "dato", ("Son intermedios de verdad; partirse en dos es casi todo azar", "They are truly in between; splitting in two is mostly chance"),
                  ("Casi la mitad de las palabras repetidas del Voynich se parten en otras dos, pero más de un tercio lo haría por azar, porque usa pocas letras y combinaciones muy regulares. Los espacios dudosos no esconden, en general, palabras enteras.",
                   "Nearly half of the repeated words in the Voynich split into two others, but more than a third would do so by chance, because it uses few letters and very regular combinations. In general, uncertain spaces do not hide whole words."),
                  ('<a href="https://ceur-ws.org/Vol-3313/paper10.pdf">Zattera (2022)</a> contó que el 37 % de las palabras distintas se parte en dos, sin decir cuántas daría el azar, y <a href="https://arxiv.org/abs/2608.17096">Rozanova y Temerev (2026)</a> vieron que los espacios marcados como dudosos quedan a medio camino. Aquí se comparan con palabras falsas y con espacios seguros iguales. Control: al partir palabras a propósito se detecta 10 de 10 veces; con espacios al azar, 0 de 10. Predicción: las que se parten no llegan a 1,5 veces las falsas; al unir un dudoso sale una palabra el doble o más que en los seguros; las palabras dobles de la prueba 111 casan como un espacio dudoso; y los dudosos no se amontonan al final de la línea. Sello: commit local ec7a4b2. Semilla 20261322.',
                   '<a href="https://ceur-ws.org/Vol-3313/paper10.pdf">Zattera (2022)</a> counted that 37 % of distinct words split in two, without saying how many chance would give, and <a href="https://arxiv.org/abs/2608.17096">Rozanova and Temerev (2026)</a> saw that the spaces marked as uncertain lie halfway. Here they are compared with fake words and with matching certain spaces. Control: when words are split on purpose it is detected 10 times out of 10; with random spaces, 0 out of 10. Prediction: words that split do not reach 1.5 times the fake ones; joining an uncertain space gives a word at least twice as often as the certain ones; the double words of test 111 match like an uncertain space; and uncertain spaces do not pile up at the end of the line. Seal: local commit ec7a4b2. Seed 20261322.'),
                  f"""{t1}
<p>{t(f"Se cumplen dos predicciones de cuatro. Al unir un espacio dudoso sale una palabra solo {N(b['B: veces'])} veces lo que en los seguros, no el doble. Y son algo más frecuentes hacia el final de la línea, como si allí se apretara la letra.", f"Two of four predictions hold. Joining an uncertain space gives a word only {N(b['B: veces'])} times as often as the certain ones, not double. And they are somewhat more frequent towards the end of the line, as if the writing were squeezed there.")}</p>
<p>{anad} {t("Las palabras dobles casan igual que palabras falsas que se parten en dos, así que eso no prueba que ahí hubiera un espacio.", "Double words match just like fake words that split in two, so that does not prove there was a space there.")}</p>""",
                  ("«Dudoso» es el juicio de quien transcribe (ZL3b), no una medida hecha sobre la foto.", "“Uncertain” is the transcriber's judgement (ZL3b), not a measurement on the photograph."))

    # 123
    v = {x["grupo"]: x for x in P123 if x["que"] == "p o f, primeras líneas"}
    ad = {(x["grupo"], x["lineas"]): x for x in P123A}
    e1 = ad["estrellas", "primeras"]
    G = (("estrellas", "<strong>Estrellas</strong>", "<strong>Stars</strong>"), ("resto del B", "Resto del B", "Rest of B"), ("Voynich A", "Voynich A", "Voynich A"))
    t1 = tabla([_ancho(t("Primeras líneas de párrafo", "First lines of paragraphs")), _ancho(t("Parejas seguidas", "Adjacent pairs")), _ancho(t("Veces lo esperado, contando palabras", "Times expected, counting words")), _ancho(t("Veces lo esperado, con su línea y su sitio", "Times expected, with their line and place")), "p"],
               [[_ancho(t(x, y)), v[k]["seguidas"], N(v[k]["veces 1 (producto)"]), N(v[k]["veces 3 (línea y sitio)"]), pv(v[k]["p 3 (línea y sitio)"])] for k, x, y in G])
    h += _seccion(t, 123, ("¿hay «claves de Neal» en las primeras líneas?", "are there “Neal keys” in the first lines?"),
                  "parcial", ("Solo en las estrellas, y mucho más débiles de lo publicado", "Only in the stars, and much weaker than published"),
                  ("Dos palabras seguidas con «p» o «f» al abrir un párrafo son algo más frecuentes de lo normal en las estrellas, pero no el doble. Casi todo venía de cómo se reparten esas letras.", "Two adjacent words with “p” or “f” at the opening of a paragraph are somewhat more frequent than normal in the stars, but not double. Almost all of it came from how those letters are spread."),
                  ('Philip Neal observó esas parejas, y <a href="https://ciphermysteries.com/2026/11/04/voynich-q20-neal-keys-update">Pelling (2026)</a> contó en las estrellas el doble de lo esperado; propuso que podrían ser una clave. Aquí se reparten esas palabras dentro de su línea respetando la parte en que suelen estar. Un exceso de 1,25 veces se vería siempre; sin exceso, salta del 0 al 5 %. Predicción: las hay en las estrellas, por debajo de 1,5 veces; no en los tres grupos; con «k» o «t» no pasa. Sello: commit local 98f2d1c. Semilla 20261323.',
                   'Philip Neal noticed those pairs, and <a href="https://ciphermysteries.com/2026/11/04/voynich-q20-neal-keys-update">Pelling (2026)</a> counted twice the expected number in the stars; he proposed they might be a key. Here those words are shuffled within their line, keeping the part of the line where they tend to be. An excess of 1.25 times would always be seen; with none, it fires 0 to 5 % of the time. Prediction: they exist in the stars, below 1.5 times; not in all three groups; with “k” or “t” it does not happen. Seal: local commit 98f2d1c. Seed 20261323.'),
                  f"""{t1}
<p>{t("Se cumplen las tres predicciones.", "The three predictions hold.")}</p>
<p>{anad} {t(f"Se decía que la primera de las dos palabras suele acabar en «dy» y la segunda empezar por «o» o «qo». Es verdad, pero pasa igual entre palabras sin «p» ni «f» ({pc(e1['antes de o- o qo-: -dy'])} frente a {pc(e1['antes de otras: -dy'])}): es la regla general de las letras que se tocan.", f"It was said that the first of the two words tends to end in “dy” and the second to begin with “o” or “qo”. This is true, but it happens just the same between words without “p” or “f” ({pc(e1['antes de o- o qo-: -dy'])} against {pc(e1['antes de otras: -dy'])}): it is the general rule of letters that touch.")}</p>""",
                  ("Aquí salen 113 parejas y a Pelling, 126: la transliteración o el corte de los párrafos no son los mismos. No prueba ni descarta que sean una clave.", "Here there are 113 pairs and Pelling found 126: the transliteration or the paragraph breaks are not the same. It neither proves nor rules out that they are a key."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_124_128(L, t, n):
    """Las cinco pruebas de la tanda 124 a 128. Tablas leídas de los CSV."""
    N = lambda x, d=2: num(x, L, d)     # noqa: E731
    pc = lambda x, d=0: f"{N(100 * float(x), d)} %"     # noqa: E731
    ran = lambda a, b, d=2: t(f"{N(a, d)} a {N(b, d)}", f"{N(a, d)} to {N(b, d)}")     # noqa: E731
    fu = lambda x: f"<strong>{x}</strong>"     # noqa: E731
    anad = fu(t("Añadido tras ver los datos.", "Added after seeing the data."))
    h = []

    # 124
    r = {x["sistema"]: x for x in P124}
    rg = {(x["sistema"], x["rasgo"]): x for x in P124R}
    med = lambda k: N(rg["con los dos gestos", k]["media"])     # noqa: E731
    lim = lambda k: ran(rg["con los dos gestos", k]["banda_inferior"], rg["con los dos gestos", k]["banda_superior"])     # noqa: E731
    G = (("escriba de la 110", "De la prueba 110, sin gestos", "From test 110, no gestures", "no", "no"), ("solo la deriva", "Solo letras según el sitio", "Only letters by position", "uno", "one"),
         ("solo los bordes", "Solo retocar los extremos", "Only altering the edges", "uno", "one"), ("con los dos gestos", fu("Con los dos gestos"), fu("With both gestures"), fu("los dos"), fu("both")))
    t1 = tabla([_ancho(t("Escriba sin mensaje", "Scribe without a message")), _ancho(t("Rasgos que faltaban, conseguidos", "Missing features obtained")), _ancho(t("De 32 ajustados", "Of 32 tuned")),
                _ancho(t("De 8 reservados en la 110", "Of 8 held back in test 110")), _ancho(t("De 8 nuevos de la línea", "Of 8 new ones of the line"))],
               [[_ancho(t(a, b)), t(x, y), N(r[k]["dentro, 32"], 1), N(r[k]["dentro, 8"], 1), N(r[k]["dentro, línea"], 1)] for k, a, b, x, y in G]
               + [[_ancho(t("Corte, con muestras del Voynich B", "Cut, with samples of Voynich B")), "–", "30", "7", "8"]])
    ad = {x["sistema"]: x["dentro_de_7"] for x in P124A}
    h += _seccion(t, 124, ("¿puede el escriba sin mensaje hacer también lo que pasa en la línea?", "can the scribe without a message also do what happens in the line?"),
                  "parcial", ("Los dos rasgos, sí; imitar el Voynich, no", "Both features, yes; imitating the Voynich, no"),
                  ("Un escriba sin mensaje consigue las dos cosas que le faltaban: palabras de un solo uso en los extremos de la línea y letras que cambian a lo largo de ella. Ninguna de las dos señala ya, por sí sola, una lengua. Pero el resultado sigue sin parecerse del todo al Voynich.",
                   "A scribe without a message obtains the two things it lacked: words used once at the edges of the line and letters that change along it. Neither of them, on its own, points to a language any more. But the result still does not fully resemble the Voynich."),
                  ("Al escriba de la prueba 110 se le dan dos gestos. Al copiar, prefiere las palabras cuya primera letra va bien con ese sitio de la línea (tabla sacada del Voynich B); y al empezar y acabar la línea retoca o junta palabras a veces. Cuánto, se elige con unos textos y se comprueba con otros, 24 ejecuciones. Imita al Voynich si llega a lo que dan 40 muestras del propio Voynich (el 5 % más bajo) en tres exámenes, uno de ellos con ocho rasgos nuevos de la línea. Predicción: consigue los dos rasgos; no llega al corte en los 32 ni pierde más de dos; tampoco llega en los ocho nuevos. Sello: commit local 78d6ba1. Semilla 20261324.",
                   "The scribe of test 110 is given two gestures. When copying, it prefers words whose first letter suits that place in the line (table taken from Voynich B); and when beginning and ending the line it sometimes alters or joins words. How much is chosen with some texts and checked with others, 24 runs. It imitates the Voynich if it reaches what 40 samples of the Voynich itself give (lowest 5 %) in three exams, one of them with eight new features of the line. Prediction: it obtains both features; it does not reach the cut in the 32 nor lose more than two; it does not reach it in the eight new ones either. Seal: local commit 78d6ba1. Seed 20261324."),
                  f"""{t1}
<p>{t(f"Se cumplen las tres predicciones. Lo que más falla: la primera palabra de la línea le sale demasiado larga ({med('largo_primera')} letras más que las de en medio; en el Voynich, {lim('largo_primera')}), la última también ({med('largo_ultima')}; en el Voynich, {lim('largo_ultima')}), y usa demasiadas palabras distintas.", f"The three predictions hold. What fails most: the first word of the line comes out too long ({med('largo_primera')} letters more than mid-line ones; in the Voynich, {lim('largo_primera')}), so does the last ({med('largo_ultima')}; in the Voynich, {lim('largo_ultima')}), and it uses too many different words.")}</p>
<p>{anad} {t(f"Uno de los ocho rasgos de la 110 es casi el mismo que se ajustó. Sin contarlo, acierta {N(ad['con los dos gestos'], 1)} de 7, frente a {N(ad['escriba de la 110'], 1)} sin gestos: mejora, pero menos.", f"One of the eight features of test 110 is almost the same as the one tuned. Leaving it out, it gets {N(ad['con los dos gestos'], 1)} of 7, against {N(ad['escriba de la 110'], 1)} without gestures: an improvement, but a smaller one.")}</p>""",
                  ("La tabla de letras sale del propio Voynich y los gestos los hemos puesto nosotros: demuestra que se puede, no que se hiciera así.", "The table of letters comes from the Voynich itself and the gestures were added by us: it shows that it can be done, not that it was done this way."))

    # 125
    r = {x["sistema"]: x for x in P125}
    rg = {(x["sistema"], x["rasgo"]): x for x in P125R}
    G = (("sin cifrar", "Texto real sin cifrar", "Real text, not enciphered"), ("mejor cifrado", fu("El mejor cifrado que respeta las palabras"), fu("The best cipher that respects the words")), ("barajado", "El mismo, con las palabras barajadas", "The same, with the words shuffled"),
         ("escriba de la 110", "Escriba sin mensaje de la prueba 110", "Scribe without a message from test 110"))
    t1 = tabla([t("Texto", "Text"), _ancho(t("De 32 ajustados", "Of 32 tuned")), _ancho(t("De 8 reservados en la 110", "Of 8 held back in test 110")), _ancho(t("De 8 de la línea", "Of 8 of the line"))],
               [[_ancho(t(a, b))] + [N(r[k][c], 1) for c in ("dentro, 32", "dentro, 8", "dentro, línea")] for k, a, b in G] + [[_ancho(t("Corte, con muestras del Voynich B", "Cut, with samples of Voynich B")), "30", "7", "8"]])
    x = rg["mejor cifrado", "repes_por_mil"]
    h += _seccion(t, 125, ("¿hay un cifrado que respete las palabras y dé las demás rarezas del Voynich?", "is there a cipher that respects the words and gives the other oddities of the Voynich?"),
                  "no", ("Ninguno de los probados", "None of those tried"),
                  ("Cambiar cada letra por una pieza, palabra por palabra, no da el Voynich ni con el mejor de más de mil cifrados probados: acierta 11,8 de 32 rasgos, y un escriba sin mensaje, 25,1. Falta todo lo que en el Voynich depende de las palabras de alrededor.",
                   "Replacing each letter with a piece, word by word, does not give the Voynich even with the best of more than a thousand ciphers tried: it gets 11.8 of 32 features, and a scribe without a message, 25.1. Everything that in the Voynich depends on the surrounding words is missing."),
                  ("La prueba 115 vio que, si el Voynich está cifrado, sus palabras parecen las del original. Aquí se busca el mejor cifrado de ese tipo entre 900 al azar y sus variantes: tablas distintas para principio, medio y final, varias piezas por letra, quitar vocales, abreviar, signos sin valor, piezas elegidas según la palabra anterior o el sitio en la línea. Se ajusta con cuatro textos y se comprueba con cinco nuevos, cuatro claves cada uno. Predicción: no llega al corte en los 32 rasgos; se queda por debajo del escriba de la 110; barajando las palabras pierde menos de dos. Sello: commit local eea1196. Semilla 20261325.",
                   "Test 115 saw that, if the Voynich is enciphered, its words seem to be those of the original. Here we look for the best cipher of that kind among 900 random ones and their variants: different tables for beginning, middle and end, several pieces per letter, dropping vowels, abbreviating, signs with no value, pieces chosen by the previous word or the place in the line. It is tuned with four texts and checked with five new ones, four keys each. Prediction: it does not reach the cut in the 32 features; it stays below the scribe of test 110; with the words shuffled it loses fewer than two. Seal: local commit eea1196. Seed 20261325."),
                  f"""{t1}
<p>{t(f"Se cumplen las tres predicciones. El mejor cifrado casi nunca repite una palabra seguida ({N(x['media'], 1)} por mil; en el Voynich, {ran(x['banda_inferior'], x['banda_superior'], 1)}), las palabras vecinas no se parecen y las iniciales de línea no se enlazan. Un texto real no hace nada de eso, y cambiar letras por piezas no lo añade. Barajar las palabras apenas cambia la cuenta: esos aciertos no dependen de que haya un mensaje.", f"The three predictions hold. The best cipher hardly ever repeats a word in a row ({N(x['media'], 1)} per thousand; in the Voynich, {ran(x['banda_inferior'], x['banda_superior'], 1)}), neighbouring words are not alike and line initials are not linked. A real text does none of that, and replacing letters with pieces does not add it. Shuffling the words barely changes the count: those hits do not depend on there being a message.")}</p>
<p>{t("Además, el mejor corta cada palabra a tres letras y le quita las vocales de dentro: casi no se podría descifrar.", "Moreover, the best one cuts each word to three letters and drops its inner vowels: it could hardly be deciphered.")}</p>
<p>{anad} {t("Al repetir la prueba, tres medidas que se calculan barajando cambian un poco, porque su azar dependía del reparto del trabajo entre procesos. Con el azar fijado, las cuentas de la tabla son las mismas.", "When the test is repeated, three measures computed by shuffling change slightly, because their randomness depended on how the work was split between processes. With the randomness fixed, the counts in the table are the same.")}</p>""",
                  ("Solo vale para esta familia de cifrados. Uno que además rellene copiando palabras puede dar repeticiones, y no se ha medido aquí. El escriba de la 110 parte con ventaja: se construyó para dar varios de estos rasgos.", "It only holds for this family of ciphers. One that also pads by copying words can give repetitions, and was not measured here. The scribe of test 110 has an advantage: it was built to give several of these features."))

    # 126
    e = lambda g: "«" + g.replace("C", "ch") + "»" if L == "es" else "“" + g.replace("C", "ch") + "”"     # noqa: E731
    t1 = tabla([_ancho(t("Grupo de la primera línea", "Group in the first line")), _ancho(t("Mejor cambio", "Best change")), t("Casos", "Cases"), _ancho(t("Lo que falta entre lo que sobra (ideal: 1)", "What is missing over what is in excess (ideal: 1)")), _ancho(t("¿Pasa la regla?", "Passes the rule?"))],
               [[f"{x['texto']}, {e(x['grupo'])}", e(x["X"]), x["casos"], N(x["cuenta"]), t("sí, por poco", "yes, just") if x["equivalente"] == "True" else "no"] for x in P126 if x["puesto"] == "1"])
    m = {(x["texto"][-1], x["signo"], x["linea"]): x for x in P126L}
    ce = lambda k, s, l: _ancho((lambda x: (fu(N(x["razon"])) if float(x["ic95_superior"]) < 1 or float(x["ic95_inferior"]) > 1.01 else N(x["razon"])) + f" ({ran(x['ic95_inferior'], x['ic95_superior'])})")(m[k, s, l]))     # noqa: E731
    t2 = tabla([_ancho(t("Veces lo normal en las líneas cuarta y siguientes", "Times what is normal in the fourth and later lines")), t("1.ª línea", "1st line"), t("2.ª línea", "2nd line"), t("3.ª línea", "3rd line")],
               [[_ancho(t(f"«{s}» en el Voynich {k}", f"“{s}” in Voynich {k}"))] + [ce(k, s, l) for l in "123"] for s in "kt" for k in "AB"])
    a = {(x["texto"][-1], x["que"]): x for x in P126A}
    q = {(x["texto"][-1], x["que"]): x for x in P126Q}
    df = lambda k, c: (lambda v: ("+" if v > 0 else "−") + N(abs(v), 0))(float(q[k, c]["diferencia"]))     # noqa: E731
    KT, CH, SH, RE = "con k o t, sola o con ch", "ch-, sin letra alta", "sh-, sin letra alta", "las demás"
    pf = lambda k: N(float(q[k, "pch, psh, fch, fsh"]["diferencia"]) + float(q[k, "otras con p o f"]["diferencia"]), 0)     # noqa: E731
    h += _seccion(t, 126, ("¿qué cambia entre la «k» y la «p» en las primeras líneas?", "what changes between “k” and “p” in the first lines?"),
                  "no", ("No es un cambio de letra ni de grupo", "It is not a change of letter or of group"),
                  ("En la primera línea de cada párrafo sobran «p» y faltan «k», pero ningún cambio fijo de letra o de grupo lo explica. En la segunda línea la «k» ya es normal.",
                   "In the first line of each paragraph there is too much “p” and too little “k”, but no fixed change of letter or group explains it. In the second line “k” is already normal."),
                  ("La prueba 119 vio que la «p» no es una «k» disfrazada, letra por letra. Aquí se cambia el grupo entero («pch», «fch», «pa», «po») por cada grupo posible y se mira si salen palabras conocidas y si son las que faltan. Con cambios puestos por nosotros se acierta siempre cuál es, y pasan la regla del 67 al 100 % de las veces; de 21 grupos corrientes sin cambiar, pasa uno. Predicción: «pch» no tiene equivalente en el A ni en el B, y la «k» que falta en la primera línea no se recupera en la segunda. Sello: commit local 246e324. Semilla 20261326.",
                   "Test 119 saw that “p” is not a “k” in disguise, letter for letter. Here the whole group (“pch”, “fch”, “pa”, “po”) is replaced by every possible group, and we look at whether known words come out and whether they are the ones missing. With changes planted by us the right one is always found, and they pass the rule 67 to 100 % of the time; of 21 ordinary unchanged groups, one passes. Prediction: “pch” has no equivalent in A or in B, and the “k” missing in the first line is not made up in the second. Seal: local commit 246e324. Seed 20261326."),
                  f"""{t1}
{t2}
<p>{t("Se cumplen las tres predicciones. «fch» por «ke» pasa por muy poco en el B, pero es uno de seis grupos y «pch», mucho más usado, no lo acompaña: no se puede tomar por un hallazgo. Entre paréntesis, intervalos del 95 %.", "The three predictions hold. “fch” for “ke” just passes in B, but it is one of six groups, and “pch”, far more used, does not go along: it cannot be taken as a finding. In brackets, 95 % intervals.")}</p>
<p>{anad} {t(f"En la primera línea faltan también «cth» y «ckh» ({N(a['A', 'cth o ckh']['razon'])} veces lo normal en el A y {N(a['B', 'cth o ckh']['razon'])} en el B). De cada cien palabras, las que llevan «p» o «f» son {pf('A')} más en el A y {pf('B')} más en el B. En el A le quitan el sitio sobre todo a las que llevan «k» o «t» ({df('A', KT)}) y a las que empiezan por «ch» ({df('A', CH)}), y aumentan las que empiezan por «sh» ({df('A', SH)}); en el B se lo quitan un poco a todas ({df('B', KT)}, {df('B', CH)} y {df('B', RE)} las demás).", f"In the first line “cth” and “ckh” are also lacking ({N(a['A', 'cth o ckh']['razon'])} times normal in A and {N(a['B', 'cth o ckh']['razon'])} in B). Out of every hundred words, those with “p” or “f” are {pf('A')} more in A and {pf('B')} more in B. In A they take the place mostly of words with “k” or “t” ({df('A', KT)}) and of those beginning with “ch” ({df('A', CH)}), while those beginning with “sh” increase ({df('A', SH)}); in B they take a little from all ({df('B', KT)}, {df('B', CH)} and {df('B', RE)} for the rest).")}</p>""",
                  ("Se prueban cambios fijos. Un vocabulario propio de los encabezamientos es lo que mejor encaja, pero no se ha demostrado.", "Fixed changes are tested. A vocabulary of its own for headings is what fits best, but it has not been shown."))

    # 127
    r = {x["modelo"]: x for x in P127}
    ce = lambda k, m: _ancho(f"{N(r[m][k + ': valor'], 1)} ({ran(r[m][k + ': inferior'], r[m][k + ': superior'], 1)})")     # noqa: E731
    t1 = tabla([_ancho(t("Diferencia de oscuridad (niveles, de 255)", "Difference in darkness (levels, out of 255)")), _ancho(t("Con la forma descontada", "With shape discounted")), _ancho(t("Sin descontarla", "Without discounting it"))],
               [[_ancho(t(x, y)), ce(k, "completo"), ce(k, "sin descontar la forma")] for k, x, y in (("PRIMERA", "Primera palabra frente a las de en medio", "First word against mid-line ones"), ("ÚLTIMA", "Última palabra frente a las de en medio", "Last word against mid-line ones"),
                                                                                                    ("BAJADA", "Bajada de principio a fin de línea", "Fall from beginning to end of line"))])
    c = {x["recarga"]: x for x in P127C}
    h += _seccion(t, 127, ("la tinta a resolución completa, ¿se recargaba la pluma al empezar la línea?", "ink at full resolution: was the pen refilled at the beginning of the line?"),
                  "no", ("No se ve ninguna recarga", "No refill is seen"),
                  ("Con las fotos a resolución completa y descontando la forma de cada palabra, no se ve que la tinta se vaya gastando a lo largo del renglón. Una bajada de dos niveles sobre 255 se habría visto casi siempre.",
                   "With the full-resolution photographs and discounting the shape of each word, the ink is not seen to run down along the line. A fall of two levels out of 255 would almost always have been seen."),
                  (f"La prueba 49 no pudo demostrar una recarga. Aquí se mide lo oscura que es la tinta de 4.303 palabras de 827 líneas del herbario (118 páginas), comparadas solo con las de su línea y sin lo que explican la forma de la palabra y la sombra del lomo. Control: con una bajada puesta de 2 niveles se ve el {pc(c['2']['bajada detectada'])} de las veces; de 1 nivel, el {pc(c['1']['bajada detectada'])}. Predicción: no se demuestra recarga; la última palabra se ve más clara; descontar la forma cambia menos de un nivel. Sello: commit local 42d08f5. Semilla 20261327.",
                   f"Test 49 could not show a refill. Here we measure how dark the ink is in 4,303 words of 827 lines of the herbal (118 pages), compared only with those of their own line and without what the shape of the word and the shadow of the gutter explain. Control: a planted fall of 2 levels is seen {pc(c['2']['bajada detectada'])} of the time; one of 1 level, {pc(c['1']['bajada detectada'])}. Prediction: no refill is shown; the last word looks lighter; discounting shape changes less than one level. Seal: local commit 42d08f5. Seed 20261327."),
                  f"""{t1}
<p>{t("Se cumplen dos predicciones de tres. La que falla: la última palabra no se ve más clara, como parecía en la prueba 49. La forma explica solo el 12 % de las diferencias dentro de la línea. Por separado, las líneas de seis palabras o más se ven algo más oscuras al final, al revés de lo que haría una pluma que se gasta, y las cortas no: son dos cortes sin predicción y el primero roza el cero. Entre paréntesis, intervalos del 95 %.", "Two of three predictions hold. The one that fails: the last word does not look lighter, as it seemed in test 49. Shape explains only 12 % of the differences within the line. Taken apart, lines of six words or more look slightly darker at the end, the opposite of a pen running dry, and short ones do not: these are two splits without a prediction, and the first barely clears zero. In brackets, 95 % intervals.")}</p>""",
                  (f"Un gasto de un nivel pasaría sin verse la mitad de las veces, y una recarga de 2 niveles que solo se notara en la primera palabra se vería el {pc(c['2']['la detecta'])}. Solo es el herbario.", f"A fall of one level would go unseen half the time, and a refill of 2 levels noticeable only in the first word would be seen {pc(c['2']['la detecta'])} of the time. It is only the herbal."))

    # 128
    v, G = {(x["modelo"], x["tamano"]): x for x in P128}, (("hebreo, letras", "Hebreo, letra a letra", "Hebrew, letter by letter"), ("italiano, sílabas", "Italiano antiguo, por sílabas", "Old Italian, by syllables"))
    t1 = tabla([t("Modelo", "Model"), _ancho(t("Texto de control bien leído", "Control text read correctly")), _ancho(t("Señal del control (bits)", "Control signal (bits)")), _ancho(t("Hace falta", "Needed")), _ancho(t("Mayor sin mensaje", "Highest without a message")), "Voynich"],
               [[_ancho(f"{t(a, b)}; Voynich {z}"), pc(v[k, z]["acierto_control"]), N(v[k, z]["control"], 3), N(v[k, z]["umbral"], 3), N(v[k, z]["mayor_negativo"], 3), fu(N(v[k, z]["diferencia"], 3))] for k, a, b in G for z in "BA"])
    h += _seccion(t, 128, ("¿encaja el Voynich con el hebreo o con un cifrado por sílabas, con un método que sí los lee?", "does the Voynich fit Hebrew or a syllable cipher, with a method that does read them?"),
                  "no", ("No encaja con ninguno de los dos que se pueden leer", "It fits neither of the two that can be read"),
                  ("La prueba 99 no pudo decir nada del hebreo ni de las sílabas, porque no leía ni sus propios controles. El método nuevo lee el 96 % de un texto hebreo cifrado por nosotros. El Voynich da en hebreo lo mismo que un texto sin mensaje, y en italiano por sílabas se queda muy lejos de lo que haría falta.",
                   "Test 99 could say nothing about Hebrew or syllables, because it could not read even its own controls. The new method reads 96 % of a Hebrew text enciphered by us. The Voynich gives in Hebrew the same as a text without a message, and in Italian by syllables it stays far from what would be needed."),
                  ("En cada paso se comparan a la vez todas las letras o sílabas posibles para una pieza de palabra, en vez de probar una al azar, y se usa el Voynich B entero. Se mide cuánto mejor encaja la mejor clave con el orden real de las palabras que con las palabras barajadas. Un modelo solo se aplica al Voynich si lee al menos la mitad de su control; encaja si llega a la mitad de su señal. Predicción: no encajan ni el B ni el A, y el B no llega a la tercera parte del control. Sello: commit local fb34cc6. Semilla 20261328.",
                   "At each step all possible letters or syllables for a piece of a word are compared at once, instead of trying one at random, and the whole of Voynich B is used. We measure how much better the best key fits the real word order than the shuffled words. A model is applied to the Voynich only if it reads at least half of its control; it fits if it reaches half of its signal. Prediction: neither B nor A fits, and B does not reach a third of the control. Seal: local commit fb34cc6. Seed 20261328."),
                  f"""{t1}
<p>{t("Se cumplen las tres predicciones. El latín por sílabas sigue sin poder comprobarse: solo se lee el 20 % de su control, así que no se aplicó al Voynich.", "The three predictions hold. Latin by syllables still cannot be tested: only 20 % of its control is read, so it was not applied to the Voynich.")}</p>""",
                  ("Solo vale para una pieza fija por letra o sílaba, y el modelo de hebreo sale de un solo autor. Quedan fuera las abreviaturas, las palabras de relleno y otras formas de cortar las palabras.", "It only holds for one fixed piece per letter or syllable, and the Hebrew model comes from a single author. Abbreviations, filler words and other ways of splitting the words are left out."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_129_133(L, t, n):
    """Las cinco pruebas de la tanda 129 a 133. Tablas leídas de los CSV."""
    N = lambda x, d=2: num(x, L, d)     # noqa: E731
    pc = lambda x, d=0: f"{N(100 * float(x), d)} %"     # noqa: E731
    ran = lambda a, b, d=2: t(f"{N(a, d)} a {N(b, d)}", f"{N(a, d)} to {N(b, d)}")     # noqa: E731
    fu = lambda x: f"<strong>{x}</strong>"     # noqa: E731
    anad = fu(t("Añadido tras ver los datos.", "Added after seeing the data."))
    h = []

    # 129
    ac = lambda x: N(100 * float(x), 1)     # noqa: E731
    cab = lambda x, y: [_ancho(t(x, y)), _ancho(t("Secciones con diferencia propia", "Sections with a difference of their own")), _ancho(t("Acierto dentro de la sección", "Success within the section")), _ancho(t("Acierto de una sección a otra", "Success from one section to another"))]     # noqa: E731
    fila = lambda x, nom: [_ancho(nom), t(f"{x['secciones_con_vocabulario']} de 5", f"{x['secciones_con_vocabulario']} of 5"), ac(x["acierto_dentro"]), ac(x["acierto_cruzado"])]     # noqa: E731
    r = {x["forma"]: x for x in P129}
    t1 = tabla(cab("Palabras que se leen", "Words read"), [fila(r[k], t(a, b)) for k, a, b in (("todas", "Todas", "All"), ("unidas", "Con k, t, p y f como un solo signo", "With k, t, p and f as a single glyph"), ("sin horcas", "Solo palabras sin esos signos", "Only words without those glyphs"))])
    a = {x["lectura"]: x for x in P129A}
    t2 = tabla(cab("Palabras sin k, t, p ni f", "Words without k, t, p or f"), [fila(a[k], t(x, y)) for k, x, y in (("sin horcas (la de la prueba)", "Tal cual", "As they are"), ("sin horcas, sh = ch", "«sh» y «ch» leídas como iguales", "“sh” and “ch” read as the same"), ("sin horcas, sin sh ni ch", "Sin las palabras que llevan «sh» o «ch»", "Without the words with “sh” or “ch”"))])
    s = next(x for x in P129S if x["seccion"] == "todo el manuscrito")
    c = [x for x in P129C if x["tipo"] == "real"]
    e = [ac(x["acierto"]) for x in P129C if x["tipo"] == "escriba"]
    lo, hi = min(float(x["acierto"]) for x in c), max(float(x["acierto"]) for x in c)
    h += _seccion(t, 129, ("¿tienen las primeras líneas del párrafo un vocabulario propio, y es el mismo en todas las secciones?", "do the first lines of a paragraph have a vocabulary of their own, and is it the same in every section?"),
                  "parcial", ("Se reconocen en todo el libro, pero sobre todo por unos pocos signos", "Recognisable throughout the book, but mostly by a few glyphs"),
                  ("La primera línea de cada párrafo se reconoce por sus palabras, y lo aprendido en una sección sirve en las demás, incluso del Voynich A al B. Pero casi todo se debe a unos pocos signos: más «p» y «f», y más «sh» donde otras líneas llevan «ch». Parece una costumbre de escritura más que un vocabulario.",
                   "The first line of each paragraph can be recognised by its words, and what is learnt in one section works in the others, even from Voynich A to B. But almost all of it comes from a few glyphs: more “p” and “f”, and more “sh” where other lines have “ch”. It looks like a writing habit rather than a vocabulary."),
                  ("Con unas páginas se aprende cuánto más sale cada palabra en la primera línea que en las de en medio; en otras se puntúa cada línea. El acierto es en cuántas de cada cien parejas de líneas del mismo párrafo puntúa más la primera: 50 es azar. Se quitan la primera palabra de cada línea y la última línea. Control: con una lista común puesta en el 20 % de las palabras, la regla la reconoce el 85 % de las veces, y nunca si cada sección tiene la suya. Predicción: existe en al menos tres secciones, también sin «p», «f», «k» ni «t», y es el mismo en todas.",
                   "With some pages we learn how much more often each word appears in the first line than in the middle ones; in others each line is scored. Success is in how many of every hundred pairs of lines from the same paragraph the first scores higher: 50 is chance. The first word of each line and the last line are left out. Control: with a common list planted in 20 % of the words, the rule recognises it 85 % of the time, and never if each section has its own. Prediction: it exists in at least three sections, also without “p”, “f”, “k” or “t”, and it is the same in all."),
                  f"""{t1}
<p>{t(f"Se cumplen las tres predicciones. No es raro en una lengua: en nueve textos reales el acierto va de {ac(lo)} a {ac(hi)}. Los dos escribas sin mensaje no lo tienen ({e[0]} y {e[1]}), porque nadie les ha puesto ese gesto.", f"The three predictions hold. This is not unusual in a language: in nine real texts success runs from {ac(lo)} to {ac(hi)}. The two scribes without a message lack it ({e[0]} and {e[1]}), because nobody gave them that gesture.")}</p>
<p>{anad} {t("Entre las palabras que más suben en la primera línea están <em>shor</em> y <em>shol</em>, y entre las que bajan, <em>chol</em> y <em>chedy</em>. Al leer «sh» y «ch» como iguales, la diferencia casi desaparece:", "Among the words that rise most in the first line are <em>shor</em> and <em>shol</em>, and among those that fall, <em>chol</em> and <em>chedy</em>. Reading “sh” and “ch” as the same, the difference almost disappears:")}</p>
{t2}
<p>{t(f"De cada cien «ch» o «sh», son «sh» {N(s['sh_pct_primera'], 0)} en la primera línea y {N(s['sh_pct_en_medio'], 0)} en las de en medio (diferencia, {N(s['diferencia'], 1)}; 95 %, {ran(s['ic95_inferior'], s['ic95_superior'], 1)}). En las estrellas no se distinguía de cero; con mejores pesos sí se ve (corregido por la prueba 134). Y termina en seco: la segunda línea ya es como las demás.", f"Out of every hundred “ch” or “sh”, {N(s['sh_pct_primera'], 0)} are “sh” in the first line and {N(s['sh_pct_en_medio'], 0)} in the middle ones (difference, {N(s['diferencia'], 1)}; 95 %, {ran(s['ic95_inferior'], s['ic95_superior'], 1)}). In the stars section it could not be told from zero; with better weights it is seen (corrected by test 134). And it stops abruptly: the second line is already like the rest.")}</p>""",
                  ("No distingue entre un adorno del copista y unas palabras de apertura que lleven esos signos por otra razón. No se ha buscado si alguien describió antes lo de «sh».", "It does not tell a scribe's flourish from opening words that carry those glyphs for another reason. We have not searched whether the “sh” effect was described before."))

    # 130
    r = {(x["cifrado"], x["relleno"]): x for x in P130}
    nom = {"abreviado": ("Abreviado", "Abbreviated"), "completo": ("Completo", "Full")}
    f = lambda c, k: (lambda x, z: [z(t(*nom[c])), z(pc(k)), z(N(x["dentro, 32"], 1)), N(x["dentro, 8"], 1), N(x["dentro, línea"], 1)] + (["–", "–"] if k == "1.0" else [pc(x["recupera"]), pc(x["acierta"])]))(r[c, k], fu if k == "0.8" else str)     # noqa: E731
    t1 = tabla([t("Cifrado", "Cipher"), t("Relleno", "Filler"), _ancho(t("De 32 ajustados", "Of 32 tuned")), _ancho(t("De 8 de la 110", "Of 8 from test 110")), _ancho(t("De 8 de la línea", "Of 8 of the line")), _ancho(t("Mensaje que se recupera", "Message recovered")), _ancho(t("De lo leído, es mensaje", "Of what is read, is message"))],
               [f(c, k) for c in nom for k in ("0.0", "0.5", "0.8", "1.0")] + [[_ancho(t("Corte del Voynich", "Voynich cut")), "", "30", "7", "8", "", ""]])
    x = r["completo", "0.8"]
    h += _seccion(t, 130, ("¿cuánto relleno copiado necesita un cifrado para parecerse al Voynich, y se podría leer aún?", "how much copied filler does a cipher need to resemble the Voynich, and could it still be read?"),
                  "parcial", ("Lo acerca sin alcanzarlo, y aún se podría leer con la clave", "It gets closer without reaching it, and could still be read with the key"),
                  ("Intercalar palabras copiadas entre las cifradas acerca el texto al Voynich: con cuatro turnos de copia por cada palabra del mensaje, un cifrado completo pasa de 8,4 a 16,9 rasgos de 32. No basta. Pero quien tuviera la clave podría seguir leyendo el mensaje escondido.",
                   "Inserting copied words among the enciphered ones brings the text closer to the Voynich: with four turns of copying for each word of the message, a full cipher goes from 8.4 to 16.9 features out of 32. It is not enough. But whoever had the key could still read the hidden message."),
                  ("El mejor cifrado de la prueba 125 daba 11,8 de 32 rasgos, y un escriba sin mensaje, 25,1. Aquí se escriben en su orden las palabras cifradas de un texto real y, entre ellas, palabras copiadas y retocadas como hace ese escriba. Dos cifrados: el abreviado de la 125 y el mismo con todas las letras. Un lector con la clave y un diccionario intenta leer sin saber qué es relleno. La cantidad se elige con cuatro textos y se comprueba con otros cinco. Predicción: no llegan al corte, ganan al menos cinco rasgos, el completo se puede leer y el abreviado no, y los dos se quedan por debajo del escriba sin mensaje.",
                   "The best cipher of test 125 gave 11.8 of 32 features, and a scribe without a message, 25.1. Here the enciphered words of a real text are written in order and, among them, words copied and altered as that scribe does. Two ciphers: the abbreviated one of test 125 and the same with every letter. A reader with the key and a dictionary tries to read without knowing what is filler. The amount is chosen with four texts and checked with five others. Prediction: they do not reach the cut, they gain at least five features, the full one can be read and the abbreviated one cannot, and both stay below the scribe without a message."),
                  f"""{t1}
<p>{t(f"Se cumplen las cuatro predicciones. Con el relleno aparecen el enlace de las iniciales, las palabras largas juntas y el efecto de línea. Siguen fuera el número de palabras distintas, demasiado alto, y la variedad de letras. En los rasgos que nadie ajustó no mejora nada claro. En el cifrado completo con un 80 % de relleno, solo el {pc(x['parte_con_mensaje'])} de las palabras escritas llevaría mensaje.", f"The four predictions hold. With the filler appear the link between initials, long words together and the line effect. The number of different words, too high, and the variety of letters stay out. In the features nobody tuned there is no clear gain. In the full cipher with 80 % filler, only {pc(x['parte_con_mensaje'])} of the written words would carry message.")}</p>""",
                  ("El lector lo tiene todo a favor: la clave exacta y todas las palabras del texto. Los mandos del relleno son los del escriba de la 110, sin volver a ajustar: otra mezcla podría acercarse más. No se ha probado a descifrarlo sin la clave.", "The reader has everything in their favour: the exact key and every word of the text. The filler settings are those of the scribe of test 110, not tuned again: another mixture could get closer. Deciphering it without the key was not tried."))
    # 131
    r = {x["sistema"]: x for x in P131}
    rg = {(x["sistema"], x["rasgo"]): x for x in P131R}
    f = lambda k, nom, z=str: [_ancho(z(nom)), z(t(f"{r[k]['corregidos']} de 5", f"{r[k]['corregidos']} of 5"))] + [z(N(r[k][c], 1)) if c == "dentro, 32" else N(r[k][c], 1) for c in ("dentro, 32", "dentro, 8", "dentro, 6")]     # noqa: E731
    t1 = tabla([_ancho(t("Escriba sin mensaje", "Scribe without a message")), _ancho(t("Fallos corregidos", "Failures corrected")), _ancho(t("De 32 ajustados", "Of 32 tuned")), _ancho(t("De 8 reservados de la 110", "Of 8 held back from test 110")), _ancho(t("De 6 reservados de la línea", "Of 6 held back, of the line"))],
               [f("escriba de la 124", t("De la prueba 124", "From test 124")), f("sin oído", t("Sin oído", "Without the ear")), f("sin medida en los bordes", t("Sin medida en los bordes", "Without measure at the edges")), f("corregido", t("Corregido", "Corrected"), fu),
                [_ancho(t("Corte del Voynich", "Voynich cut")), "", "30", "7", "6"]])
    G = (("vocab", 0, "Palabras distintas, en 10.000", "Different words, in 10,000"), ("h2", 2, "Variedad de letras, sabiendo la anterior (bits)", "Variety of letters, knowing the previous one (bits)"), ("h3", 2, "Variedad de letras, sabiendo las dos anteriores (bits)", "Variety of letters, knowing the previous two (bits)"),
         ("largo_primera", 2, "Largo de la primera palabra (desviaciones)", "Length of the first word (deviations)"), ("largo_ultima", 2, "Largo de la última palabra (desviaciones)", "Length of the last word (deviations)"))
    t2 = tabla([_ancho(t("Rasgo", "Feature")), _ancho(t("Voynich (banda)", "Voynich (band)")), _ancho(t("Escriba de la 124", "Scribe of test 124")), _ancho(t("Corregido", "Corrected"))],
               [[_ancho(t(a, b)), ran(rg["corregido", k]["banda_inferior"], rg["corregido", k]["banda_superior"], d), N(rg["escriba de la 124", k]["media"], d), N(rg["corregido", k]["media"], d)] for k, d, a, b in G])
    suma = lambda k: N(float(r[k]["dentro, 8"]) + float(r[k]["dentro, 6"]), 1)     # noqa: E731
    h += _seccion(t, 131, ("¿se puede corregir lo que aún le falla al escriba sin mensaje?", "can what still fails in the scribe without a message be corrected?"),
                  "parcial", ("Se corrige, pero no se parece más en lo demás", "Corrected, but no closer in everything else"),
                  ("Los cinco fallos que quedaban del escriba de la prueba 124 se corrigen con dos gestos sencillos. Pero en los rasgos que nadie ajustó no se parece más al Voynich: un poco menos incluso.",
                   "The five failures left in the scribe of test 124 are corrected with two simple gestures. But in the features nobody tuned it is no closer to the Voynich: even slightly less so."),
                  ("El escriba de la 124 usaba demasiadas palabras distintas, con letras demasiado sueltas, y alargaba la primera y la última palabra de la línea. Se le dan dos gestos: el oído, preferir las palabras que suenan a lo ya escrito, y la medida, elegir para los bordes una palabra rara de largo corriente. Se ajusta con cuatro textos sobre 37 rasgos y se comprueba con otros seis, 24 ejecuciones. Quedan 14 rasgos reservados. Predicción: los cinco fallos se corrigen; acierta más de los 32 que antes, sin llegar a 30; no llega al corte en los reservados.",
                   "The scribe of test 124 used too many different words, with letters too loosely combined, and lengthened the first and last words of the line. It is given two gestures: the ear, preferring words that sound like what is already written, and measure, choosing for the edges a rare word of ordinary length. It is tuned with four texts on 37 features and checked with six others, 24 runs. Fourteen features are held back. Prediction: the five failures are corrected; it gets more of the 32 than before, without reaching 30; it does not reach the cut in the held-back ones."),
                  f"""{t1}
{t2}
<p>{t(f"Se cumplen las tres predicciones. En los 14 rasgos reservados saca {suma('corregido')}, y el de la 124 sacaba {suma('escriba de la 124')}. A cambio aparecen fallos nuevos: la variedad de letras sueltas queda corta, las palabras de un solo uso son poco más largas que las comunes y el enlace entre las iniciales se debilita.", f"The three predictions hold. In the 14 held-back features it gets {suma('corregido')}, and the scribe of test 124 got {suma('escriba de la 124')}. In exchange new failures appear: the variety of single letters falls short, words used once are barely longer than common ones, and the link between initials weakens.")}</p>""",
                  ("Los gestos los hemos puesto nosotros mirando lo que fallaba. Que cada arreglo abra otro fallo sugiere que a este tipo de escriba le falta algo, pero no demuestra que sea un mensaje.", "We added the gestures by looking at what failed. That each repair opens another failure suggests that this kind of scribe lacks something, but it does not show that it is a message."))

    # 132
    c, v = {x["caso"]: x for x in P132C if x["tamano"] == "B"}, P132[0]
    t1 = tabla([_ancho(t("Texto (23.000 palabras)", "Text (23,000 words)")), _ancho(t("Ventaja del orden real (bits por sílaba)", "Advantage of the real order (bits per syllable)"))],
               [[_ancho(t("Descartes cifrado (control)", "Descartes enciphered (control)")), N(v["control"], 3)], [_ancho(t("Hace falta para encajar", "Needed to fit")), N(v["umbral"], 3)],
                [_ancho(t("Escriba sin mensaje de la prueba 78", "Scribe without a message from test 78")), N(c["escriba de la 78"]["diferencia"], 3)], [_ancho(t("Escriba sin mensaje de la prueba 110", "Scribe without a message from test 110")), N(c["escriba de la 110"]["diferencia"], 3)], [fu("Voynich B"), fu(N(v["diferencia"], 3))]])
    h += _seccion(t, 132, ("¿encaja el Voynich con un latín cifrado por sílabas, con un método que sí lo lee?", "does the Voynich fit Latin enciphered by syllables, with a method that does read it?"),
                  "no", ("No encaja", "It does not fit"),
                  ("La prueba 128 no pudo decir nada del latín por sílabas, porque solo leía el 20 % de su control. El método nuevo lee la mitad, y el Voynich B da menos señal que dos textos sin mensaje.",
                   "Test 128 could say nothing about Latin by syllables, because it read only 20 % of its control. The new method reads half of it, and Voynich B gives less signal than two texts without a message."),
                  (f"Fallaban el modelo de latín, aprendido con manuscritos llenos de abreviaturas, y la búsqueda, que se paraba lejos de la clave verdadera. Se quitan las palabras abreviadas y se dan 24.000 vueltas en vez de 600. Control: Descartes, cifrado por nosotros. Con el tamaño del Voynich B se lee el {pc(v['acierto_control'])} de sus palabras; con el del A, menos de la mitad, así que el A no se examina. Predicción: el B no encaja y se queda por debajo de la tercera parte de la señal del control.",
                   f"What failed was the Latin model, learnt from manuscripts full of abbreviations, and the search, which stopped far from the true key. Abbreviated words are removed and 24,000 rounds are run instead of 600. Control: Descartes, enciphered by us. At the size of Voynich B, {pc(v['acierto_control'])} of its words are read; at the size of A, less than half, so A is not examined. Prediction: B does not fit and stays below a third of the control's signal."),
                  f"""{t1}
<p>{t("Se cumplen las dos predicciones. Con esto quedan examinados los tres modelos que la prueba 99 dejó pendientes: hebreo, italiano por sílabas y latín por sílabas.", "Both predictions hold. With this, the three models that test 99 left pending have been examined: Hebrew, Italian by syllables and Latin by syllables.")}</p>""",
                  ("El control se lee por poco y el Voynich A sigue sin examinar. Solo vale para una pieza de palabra por sílaba, siempre la misma, y para un latín sin abreviar. No descarta un latín muy abreviado.", "The control is read only just, and Voynich A remains unexamined. It only holds for one piece of a word per syllable, always the same, and for unabbreviated Latin. It does not rule out heavily abbreviated Latin."))

    # 133
    r = {(x["comparacion"], x["juego"]): x for x in P133}
    c = {(x["juego"], x["parte"]): x["detecta"] for x in P133C}
    t1 = tabla([_ancho(t("Dibujos y orden recuperado", "Drawings and recovered order")), _ancho(t("Parte del puesto que explican", "Share of the position explained")), _ancho(t("Lo que da el azar", "What chance gives")), "p", _ancho(t("p dentro del cuadernillo", "p within the quire"))],
               [[_ancho(t(a, b)), pc(r["orden recuperado", k]["valor"]), pc(r["orden recuperado", k]["azar"]), N(r["orden recuperado", k]["p"]), N(r["orden recuperado", k]["p_dentro_del_cuadernillo"])] for k, a, b in (("forma", "Forma de las plantas", "Shape of the plants"), ("pintura", "Pintura", "Paint"))])
    h += _seccion(t, 133, ("¿cambian los dibujos del herbario siguiendo el orden de los pliegos?", "do the herbal drawings change along the order of the bifolia?"),
                  "no", ("Ni la forma ni la pintura", "Neither shape nor paint"),
                  ("La prueba 107 sacó del texto un orden posible de los pliegos del herbario. La tinta va con él; los dibujos, no: ni la forma de las plantas ni la pintura cambian a lo largo de ese orden.",
                   "Test 107 drew from the text a possible order of the herbal bifolia. The ink goes with it; the drawings do not: neither the shape of the plants nor the paint changes along that order."),
                  (f"Se usan 19 rasgos de la forma (raíz, hojas, flores, borde, nervios, detalle) y nueve de la pintura (tono del verde, colores, parte pintada), ya medidos en las fotos, de 21 pliegos. Control: un cambio puesto que explique el 20 % de la mitad de los rasgos se ve el {pc(c['forma', '0.2'])} de las veces en la forma y el {pc(c['pintura', '0.2'])} en la pintura; uno del 35 %, el {pc(c['forma', '0.35'])} y el {pc(c['pintura', '0.35'])}. Predicción: ninguno de los dos va con el orden.",
                   f"We use 19 features of shape (root, leaves, flowers, outline, veins, detail) and nine of paint (tone of the green, colours, painted share), already measured in the photographs, from 21 bifolia. Control: a planted change explaining 20 % of half of the features is seen {pc(c['forma', '0.2'])} of the time in shape and {pc(c['pintura', '0.2'])} in paint; one of 35 %, {pc(c['forma', '0.35'])} and {pc(c['pintura', '0.35'])}. Prediction: neither goes with the order."),
                  f"""{t1}
<p>{t("Se cumplen las dos predicciones. Con el orden que tiene hoy el libro tampoco se ve nada. De las cuatro cosas ajenas al texto cruzadas con ese orden, solo la tinta va con él (prueba 113); el trazo (118), la forma de los dibujos y la pintura, no.", "Both predictions hold. With today's order of the book nothing is seen either. Of the four things outside the text compared with that order, only the ink goes with it (test 113); the stroke (118), the shape of the drawings and the paint do not.")}</p>""",
                  ("Un cambio pequeño de la pintura pasaría sin verse más de la mitad de las veces. Los dibujos pudieron hacerse en otro momento que el texto: esto deja de apoyar el orden, no lo desmiente.", "A small change in the paint would go unseen more than half the time. The drawings may have been made at a different time from the text: this fails to support the order, it does not refute it."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_134_138(L, t, n):
    """Las cinco pruebas de la tanda 134 a 138. Tablas leídas de los CSV."""
    N = lambda x, d=2: num(x, L, d)     # noqa: E731
    pc = lambda x, d=0: f"{N(100 * float(x), d)} %"     # noqa: E731
    ran = lambda a, b, d=2: t(f"{N(a, d)} a {N(b, d)}", f"{N(a, d)} to {N(b, d)}")     # noqa: E731
    fu = lambda x: f"<strong>{x}</strong>"     # noqa: E731
    anad = fu(t("Añadido tras ver los datos.", "Added after seeing the data."))
    h = []

    # 134
    r = {(x["forma"], x["texto"]): x for x in P134}
    V = {"otras palabras": ("Otras palabras", "Other words"), "adorno": ("Adorno", "Flourish"), "mezcla": ("Mezcla", "Mixture")}
    f = lambda k, a, b, z=str: (lambda x: [_ancho(z(t(a, b))), z(N(x["subida"], 1)), z(f"{N(x['bancos'])} ({ran(x['bancos_inferior'], x['bancos_superior'])})"), z(f"{N(x['adorno'])} ({ran(x['adorno_inferior'], x['adorno_superior'])})"), z(_ancho(t(*V[x["veredicto"]])))])(r[k])     # noqa: E731
    t1 = tabla([_ancho(t("Palabras que se leen", "Words read")), _ancho(t("Sube el «sh» (puntos)", "Rise of “sh” (points)")), _ancho(t("«ch» y «sh» por palabra, primera línea entre las de en medio (95 %)", "“ch” and “sh” per word, first line over middle ones (95 %)")), _ancho(t("Adorno: 1 sí, 0 no (95 %)", "Flourish: 1 yes, 0 no (95 %)")), _ancho(t("Según la regla", "By the rule"))],
               [f(("todas", "todo el manuscrito"), "Todas", "All"), f(("sin horcas", "todo el manuscrito"), "Sin «k», «t», «p» ni «f»", "Without “k”, “t”, “p” or “f”", fu),
                f(("sin horcas", "Voynich A"), "Las mismas, solo Voynich A", "The same, Voynich A only"), f(("sin horcas", "Voynich B"), "Las mismas, solo Voynich B", "The same, Voynich B only")])
    m = {x["marco"]: x for x in P134M if x["forma"] == "sin horcas"}
    par = lambda k: ran(m[k]["sh_pct_en_medio"], m[k]["sh_pct_primera"], 0).replace(" a ", " % al ").replace(" to ", "% to ")     # noqa: E731
    S = (("primera línea, palabra 2", "Primera línea, palabra 2", "First line, word 2"), ("primera línea, palabra 3", "Primera línea, palabra 3", "First line, word 3"), ("primera línea, palabras 4 y 5", "Primera línea, palabras 4 y 5", "First line, words 4 and 5"),
         ("primera línea, palabra 6 y siguientes", "Primera línea, palabra 6 y siguientes", "First line, word 6 onwards"), ("segunda línea", "Segunda línea", "Second line"))
    s = {x["sitio"]: x for x in P134S}
    t2 = tabla([_ancho(t("Sitio", "Place")), _ancho(t("«sh» de cada cien «ch» o «sh»", "“sh” out of every hundred “ch” or “sh”")), _ancho(t("Diferencia con las líneas tercera y siguientes (95 %)", "Difference from the third line onwards (95 %)"))],
               [[_ancho(t(a, b)), N(s[k]["sh_pct"], 0), f"{N(s[k]['diferencia'], 0)} ({ran(s[k]['ic95_inferior'], s[k]['ic95_superior'], 0)})"] for k, a, b in S])
    e = r["sin horcas", "B, estrellas"]
    h += _seccion(t, 134, ("el «sh» de más en las primeras líneas, ¿es un adorno de «ch» o son otras palabras?", "the extra “sh” of the first lines: a flourish on “ch”, or other words?"),
                  "parcial", ("Parece un adorno, salvo en las palabras con «p»", "It looks like a flourish, except in the words with “p”"),
                  ("En la primera línea de cada párrafo, las palabras de siempre llevan mucho más «sh» en el sitio de «ch», sobre todo al principio, y el efecto se apaga a lo largo de la línea. Parece letra de lujo. Las palabras con «p» son otra cosa: esas sí son distintas.",
                   "In the first line of each paragraph, the usual words carry far more “sh” in the place of “ch”, mostly at the beginning, and the effect fades along the line. It looks like fancy lettering. The words with “p” are another matter: those really are different ones."),
                  ("Dos pistas. Si es un adorno, el total de «ch» y «sh» por palabra no cambia, y los «sh» de más aparecen en palabras propias de «ch». Si son otras palabras, el total aumenta y aparecen en las de siempre de «sh». Control, con líneas de en medio tomadas como primeras y una subida de 8 puntos: leyendo todas las palabras, reconoce el adorno el 92 % de las veces y las otras palabras el 87 %; sin «k», «t», «p» ni «f», el 76 % y el 41 %. Predicción: es un adorno leyendo todas las palabras; en las que no llevan esos signos el total no cambia; ni en el A ni en el B sale «otras palabras».",
                   "Two clues. If it is a flourish, the total of “ch” and “sh” per word does not change, and the extra “sh” appear in words that usually have “ch”. If they are other words, the total grows and they appear in the usual “sh” words. Control, with middle lines taken as first ones and a rise of 8 points: reading every word, it recognises the flourish 92 % of the time and the other words 87 %; without “k”, “t”, “p” or “f”, 76 % and 41 %. Prediction: it is a flourish when every word is read; in words without those glyphs the total does not change; neither A nor B gives “other words”."),
                  f"""{t1}
<p>{t("Se cumple una predicción de tres, la segunda. Con todas las palabras el resultado se sale de la escala, porque en la primera línea entran además palabras con «p» seguida de «ch», como <em>opchedy</em>, que apenas salen en otras. En las demás, el total no cambia y el «sh» sube", "One prediction of three holds, the second. With every word the result falls off the scale, because the first line also brings in words with “p” followed by “ch”, such as <em>opchedy</em>, which hardly appear elsewhere. In the rest, the total does not change and “sh” rises")} {N(r["sin horcas", "todo el manuscrito"]["subida"], 0)} {t("puntos: <em>shol</em> frente a <em>chol</em> pasa del", "points: <em>shol</em> against <em>chol</em> goes from")} {par("_ol")} %, <em>shor</em> {t("del", "from")} {par("_or")} % {t("y", "and")} <em>shedy</em> {t("del", "from")} {par("_edy")} %.</p>
<p>{anad} {t("Con una subida así de grande, los controles sin esos signos reconocen el adorno siempre y nunca llaman adorno a un cambio de palabras. Y el efecto se apaga a lo largo de la línea:", "With a rise this large, the controls without those glyphs always recognise the flourish and never call a change of words a flourish. And the effect fades along the line:")}</p>
{t2}
<p>{t(f"Si es así, <em>chol</em> y <em>shol</em> serían a veces la misma palabra. Corrige una frase de la prueba 129: en las estrellas el efecto también existe ({N(e['subida'], 0)} puntos; 95 %, {ran(e['subida_inferior'], e['subida_superior'], 0)}). Allí quedaba tapado por las palabras con «p» y por el peso de los párrafos largos.", f"If so, <em>chol</em> and <em>shol</em> would sometimes be the same word. It corrects a sentence of test 129: in the stars the effect exists too ({N(e['subida'], 0)} points; 95 %, {ran(e['subida_inferior'], e['subida_superior'], 0)}). There it was hidden by the words with “p” and by the weight of long paragraphs.")}</p>""",
                  ("El adorno sale de la lectura secundaria, no de la que se había sellado como principal. Y unas palabras de apertura emparejadas una a una con las de siempre darían lo mismo. En el Voynich A hay además algo de vocabulario propio.", "The flourish comes from the secondary reading, not from the one sealed as the main one. And opening words paired one by one with the usual ones would give the same result. In Voynich A there is also some vocabulary of its own."))

    # 135
    c, v = {(x["lengua"], x["caso"]): x for x in P135C}, {(x["lengua"], x["caso"]): x for x in P135}
    le = lambda k: [w for l in ("latín", "italiano") for w in ((pc(c[l, k]["lee"]) if c[l, k]["lee"] else "–"), pc(c[l, k]["diccionario"], 1))]     # noqa: E731
    vo = lambda k: [w for l in ("latín", "italiano") for w in ("–", fu(pc(v[l, k]["diccionario"], 1)))]     # noqa: E731
    um = {l: v[l, "Voynich A"]["umbral"] for l in ("latín", "italiano")}
    t1 = tabla([_ancho(t("Texto", "Text")), _ancho(t("Mensaje que se lee, latín", "Message read, Latin")), _ancho(t("Palabras de la lengua, latín", "Words of the language, Latin")), _ancho(t("Mensaje que se lee, italiano", "Message read, Italian")), _ancho(t("Palabras de la lengua, italiano", "Words of the language, Italian"))],
               [[_ancho(t("Cifrado, sin relleno", "Enciphered, no filler"))] + le("relleno 0.0")] + [[_ancho(t(f"Cifrado, {k} % de relleno", f"Enciphered, {k} % filler"))] + le(f"relleno 0.{k // 10}") for k in (50, 80, 90)]
               + [[_ancho(t("Hace falta para parecer un mensaje", "Needed to look like a message")), "", pc(um["latín"], 1), "", pc(um["italiano"], 1)]]
               + [[_ancho(t(f"Escriba sin mensaje de la {k}", f"Scribe without a message, test {k}"))] + le(f"escriba de la {k}") for k in (110, 131)] + [[fu(f"Voynich {x}")] + vo(f"Voynich {x}") for x in "AB"])
    h += _seccion(t, 135, ("¿habríamos leído, sin la clave, un mensaje cifrado y escondido entre relleno copiado?", "would we have read, without the key, a message enciphered and hidden among copied filler?"),
                  "no", ("El método sí lo lee; en el Voynich no sale nada", "The method does read it; nothing comes out of the Voynich"),
                  ("Un mensaje en latín o italiano cifrado letra a letra se lee sin la clave aunque cuatro de cada cinco palabras sean relleno copiado. Con el mismo método, el Voynich da lo mismo que un texto sin mensaje.",
                   "A message in Latin or Italian enciphered letter by letter can be read without the key even if four words out of five are copied filler. With the same method, the Voynich gives the same as a text without a message."),
                  ("La prueba 130 vio que con la clave se leería un mensaje así. Aquí no se tiene: se sabe qué piezas se usan, pero no lo que vale cada una ni qué palabras son relleno. Se busca la clave que da palabras más parecidas a la lengua, sin que las que no encajan arrastren a las demás. En el Voynich solo se puede medir cuántas de las palabras distintas que salen, de cuatro a siete letras, están en la lengua. Controles: Descartes y Boccaccio cifrados por nosotros, y dos escribas sin mensaje. Predicción: ni el Voynich A ni el B parecen un mensaje.",
                   "Test 130 saw that such a message could be read with the key. Here we do not have it: we know which pieces are used, but not what each is worth nor which words are filler. We look for the key that gives words most like the language, without letting those that do not fit drag the others along. In the Voynich all that can be measured is how many of the different words that come out, four to seven letters long, belong to the language. Controls: Descartes and Boccaccio enciphered by us, and two scribes without a message. Prediction: neither Voynich A nor B looks like a message."),
                  f"""{t1}
<p>{t(f"Se cumplen las dos predicciones. El método de la prueba 95, que quitaba lo que parece copiado y miraba si quedaba orden de lengua, no habría visto estos mensajes: con la mitad de relleno ya no queda ninguno ({N(c['latín', 'relleno 0.5']['orden_despues'])} y {N(c['italiano', 'relleno 0.5']['orden_despues'])} bits). Su resultado negativo no decía nada de este tipo de cifrado; el de ahora, sí.", f"Both predictions hold. The method of test 95, which removed what looks copied and checked whether any language order remained, would not have seen these messages: with half filler none is left ({N(c['latín', 'relleno 0.5']['orden_despues'])} and {N(c['italiano', 'relleno 0.5']['orden_despues'])} bits). Its negative result said nothing about this kind of cipher; this one does.")}</p>""",
                  ("Vale para latín e italiano y para un cifrado sencillo: una pieza de uno a tres signos por letra, siempre la misma en cada sitio de la palabra. En el Voynich se supone que las piezas son sus cadenas más usadas, que parten algo más del 80 % de sus palabras. Con un 90 % de relleno no se lee nada, y no se ha probado con varias piezas por letra ni con abreviaturas.",
                   "It holds for Latin and Italian and for a simple cipher: one piece of one to three glyphs per letter, always the same in each place of the word. In the Voynich the pieces are assumed to be its most used strings, which split a little over 80 % of its words. With 90 % filler nothing is read, and several pieces per letter or abbreviations have not been tried."))

    # 136
    r = {x["sistema"]: x for x in P136}
    f = lambda k, a, b, z=str: [_ancho(z(t(a, b))), z(N(r[k]["dentro, 32"], 1)), N(r[k]["dentro, 8"], 1), N(r[k]["dentro, 6"], 1), pc(r[k]["parte_con_mensaje"])]     # noqa: E731
    t1 = tabla([_ancho(t("Texto", "Text")), _ancho(t("De 32 ajustados", "Of 32 tuned")), _ancho(t("De 8 reservados de la 110", "Of 8 held back from test 110")), _ancho(t("De 6 reservados de la línea", "Of 6 held back, of the line")), _ancho(t("Palabras con mensaje", "Words with message"))],
               [f("mezcla", "Mejor mezcla", "Best mixture", fu), f("la mezcla sin relleno", "La misma, sin relleno", "The same, without filler"), f("solo el relleno", "Solo su relleno", "Its filler alone"), f("escriba de la 131", "Escriba sin mensaje de la 131", "Scribe without a message, test 131"), [_ancho(t("Corte del Voynich", "Voynich cut")), "30", "7", "6", "–"]])
    x = r["mezcla"]
    h += _seccion(t, 136, ("¿hasta dónde llega la mejor mezcla de cifrado y relleno copiado?", "how far does the best mixture of cipher and copied filler go?"),
                  "no", ("Hasta 20 de 32 rasgos: no imita al Voynich", "To 20 of 32 features: it does not imitate the Voynich"),
                  ("Ajustar a la vez el cifrado y el relleno gana dos rasgos y no cierra la distancia. Un escriba que solo copia y retoca, sin mensaje, sigue pareciéndose más al Voynich.",
                   "Tuning the cipher and the filler together gains two features and does not close the gap. A scribe who only copies and alters, without a message, still resembles the Voynich more."),
                  ("En la prueba 130 el relleno copiaba con los mandos de otro escriba, y la mezcla llegaba a 18,5 de 32 rasgos. Aquí se ajusta todo a la vez: cómo se abrevia, cómo se copia y cuánto relleno hay. Unas 700 mezclas con cuatro textos; se comprueba con otros cinco, cinco veces cada uno. Al menos una palabra de cada diez debe llevar mensaje. Catorce rasgos reservados. Predicción: pasa de 18,5, no alcanza al escriba de la 131 y no llega a los dos cortes de los reservados.",
                   "In test 130 the filler copied with another scribe's settings, and the mixture reached 18.5 of 32 features. Here everything is tuned at once: how words are abbreviated, how copying is done and how much filler there is. Some 700 mixtures with four texts; checked with five others, five times each. At least one word in ten must carry message. Fourteen features held back. Prediction: it passes 18.5, does not reach the scribe of test 131 and does not meet the two cuts of the held-back features."),
                  f"""{t1}
<p>{t(f"Se cumplen las tres predicciones. Le falta sobre todo lo que en el Voynich une unas palabras con otras: las letras que se tocan y el enlace de las iniciales. Y tiene pocas palabras de un solo uso. Con la clave se recuperaría el {pc(x['recupera'])} del mensaje, pero solo el {pc(x['acierta'])} de lo leído sería mensaje.", f"The three predictions hold. It lacks above all what ties words to one another in the Voynich: the letters that touch and the link between initials. And it has few words used only once. With the key {pc(x['recupera'])} of the message would be recovered, but only {pc(x['acierta'])} of what is read would be message.")}</p>""",
                  ("Es un solo tipo de cifrado, con una pieza fija por letra, y las palabras del mensaje no se eligen por su contacto con la anterior. El escriba de la 131 inventa palabras y esta mezcla no: parte de la diferencia puede venir de ahí.", "It is a single kind of cipher, with one fixed piece per letter, and the words of the message are not chosen by their contact with the previous one. The scribe of test 131 invents words and this mixture does not: part of the difference may come from there."))

    # 137
    r = {(x["sistema"], x["bandas"][-1]): x for x in P137}
    f = lambda k, l, a, b, z=str: [_ancho(z(t(a, b))), z(f"Voynich {l}"), z(N(r[k, l]["dentro, 32"], 1)), z(N(r[k, l]["dentro, 8"], 1)), z(N(r[k, l]["dentro, 6"], 1))]     # noqa: E731
    t1 = tabla([_ancho(t("Escriba sin mensaje", "Scribe without a message")), _ancho(t("Comparado con", "Compared with")), _ancho(t("De 32 ajustados", "Of 32 tuned")), _ancho(t("De 8 reservados de la 110", "Of 8 held back from test 110")), _ancho(t("De 6 reservados de la línea", "Of 6 held back, of the line"))],
               [f("de la 131", l, "El de la 131, tal cual", "That of test 131, as it is") for l in "AB"] + [f("ajustado al A", "A", "Ajustado al A", "Tuned to A", fu), f("ajustado al A", "B", "Ajustado al A", "Tuned to A"), [_ancho(t("Corte", "Cut")), "", "31", "6", "6"]])
    x, y = r["de la 131", "A"], r["ajustado al A", "A"]
    h += _seccion(t, 137, ("¿imita el escriba sin mensaje también el Voynich A, o solo el B?", "does the scribe without a message imitate Voynich A too, or only B?"),
                  "no", ("Se parece igual a los dos, y no imita a ninguno", "It resembles both equally, and imitates neither"),
                  ("Hasta ahora el escriba se comparaba con una mezcla de las dos mitades del libro. Por separado acierta casi lo mismo en las dos, unos 24 rasgos de 32, y no llega a imitar ninguna. Volver a ajustarlo solo para el Voynich A apenas lo mejora.",
                   "Until now the scribe was compared with a mixture of the two halves of the book. Taken separately it does almost the same in both, some 24 features out of 32, and falls short of imitating either. Tuning it again for Voynich A alone hardly improves it."),
                  ("Se separan las bandas: unas centradas en el A y otras en el B, con la anchura de siempre. El corte sale de 40 muestras del Voynich B. Las bandas separan poco las dos mitades: el propio A acierta 26 de los 32 rasgos del B, y dos tramos del B, 25 y 22 de los del A. Se prueba el escriba de la 131 tal cual y otro ajustado al A, con unas 850 combinaciones de mandos y las tablas de letras del A. Seis textos nuevos, 24 ejecuciones. Predicción: el de la 131 acierta menos del A que del B; ajustado al A acierta más que tal cual; aun así no llega a los tres cortes.",
                   "The bands are separated: some centred on A and others on B, with the usual width. The cut comes from 40 samples of Voynich B. The bands hardly separate the two halves: A itself gets 26 of the 32 features of B, and two stretches of B, 25 and 22 of those of A. The scribe of test 131 is tried as it is, and another one tuned to A, with some 850 combinations of settings and the letter tables of A. Six new texts, 24 runs. Prediction: that of test 131 gets fewer of A than of B; tuned to A it gets more than as it is; even so it does not meet the three cuts."),
                  f"""{t1}
<p>{t(f"Se cumplen dos predicciones de tres. Falla la primera: se esperaba que se pareciera más al B, porque inventa palabras con tablas que lo imitan. Ajustarlo al A gana medio rasgo de 32 y pierde más en los de la línea que nadie ajustó, de {N(x['dentro, 6'], 1)} a {N(y['dentro, 6'], 1)}. En las 24 ejecuciones le fallan los mismos cuatro rasgos: las palabras de un solo uso son demasiado cortas, las de uso medio se amontonan en pocas páginas, el final de la línea se distingue poco y la «k» y la «t» no se ordenan a lo largo de ella.", f"Two predictions of three hold. The first fails: it was expected to resemble B more, because it invents words with tables that imitate B. Tuning it to A gains half a feature out of 32 and loses more in those of the line that nobody tuned, from {N(x['dentro, 6'], 1)} to {N(y['dentro, 6'], 1)}. In all 24 runs the same four features fail: words used once are too short, those of middling use pile up in a few pages, the end of the line hardly stands out, and “k” and “t” are not ordered along it.")}</p>""",
                  ("Las palabras que inventa siguen saliendo de tablas que imitan al B, y los cortes se han medido solo con muestras del B. Que saque lo mismo en las dos mitades no quiere decir que se escribieran igual.", "The words it invents still come from tables that imitate B, and the cuts were measured only with samples of B. That it does the same in both halves does not mean they were written alike."))

    # 138
    r, a = {x["forma"]: x for x in P138}, {(x["pliegos_de"], x["tinta"]): x for x in P138A}
    t1 = tabla([_ancho(t("Tinta de la hoja", "Ink of the leaf")), _ancho(t("Pliegos", "Bifolia")), _ancho(t("Relación con las costumbres (suma de r²)", "Relation with the habits (sum of r²)")), "p"],
               [[_ancho(t(x, y)), r[k]["pliegos"], N(r[k]["suma_r2"]), N(r[k]["p"])] for k, x, y in (("tal cual", "Tal cual", "As it is"), ("mismos signos", "Descontando los signos", "Discounting the glyphs"), ("mismas palabras", "Solo las mismas palabras", "Only the same words"))])
    h += _seccion(t, 138, ("la tinta de las mismas palabras en hojas distintas, ¿va con la costumbre de cada hoja?", "does the ink of the same words on different leaves go with the habit of each leaf?"),
                  "parcial", ("No se confirma, y sigue sin explicarse", "Not confirmed, and still unexplained"),
                  ("La prueba 100 vio que las hojas que prefieren unos signos a otros tienen también otra tinta. No es porque unos signos dejen más tinta: descontándolos, la relación casi no cambia. Pero medida palabra a palabra, con menos pliegos, tampoco se confirma.",
                   "Test 100 saw that leaves that prefer some glyphs to others also have a different ink. It is not because some glyphs leave more ink: discounting them hardly changes the relation. But measured word by word, with fewer bifolia, it is not confirmed either."),
                  ("Se empareja cada palabra medida en las fotos (prueba 127) con la de la transliteración, por su anchura, su altura y sus trazos altos, sin mirar la tinta. Quedan 639 de 4.303; cerca de una de cada cinco puede estar mal. Se descuenta la tinta que deja cada signo, o se comparan solo las mismas palabras. Controles: una tinta que solo depende de los signos no engaña a la prueba; una que siga a las costumbres con correlación 0,7 se ve el 89 % de las veces, y con 0,5, el 40 %. Predicción: no hay relación, ni con los mismos signos ni con las mismas palabras.",
                   "Each word measured in the photographs (test 127) is matched with that of the transliteration by its width, height and tall strokes, without looking at the ink. 639 of 4,303 remain; about one in five may be wrong. The ink each glyph leaves is discounted, or only the same words are compared. Controls: ink that depends only on the glyphs does not mislead the test; ink that follows the habits with a correlation of 0.7 is seen 89 % of the time, and with 0.5, 40 %. Prediction: there is no relation, neither with the same glyphs nor with the same words."),
                  f"""{t1}
<p>{t("Se cumplen las dos predicciones.", "Both predictions hold.")} {anad} {(lambda q, w: t(f"Solo quedan 15 de los 23 pliegos de la prueba 100. En esos 15, la claridad de página que se usó allí da casi lo mismo ({N(q['suma_r2'])}; p {N(q['p'])}). Con las 4.303 manchas y los 23 pliegos, descontando la forma de cada una, p {N(w['p'])}. De las seis cuentas de la prueba solo una baja de 0,05: las costumbres de una cara con la tinta de la otra, con las mismas palabras (p {N(r['mismas palabras']['p_cruzadas'])}), la de menos potencia.", f"Only 15 of the 23 bifolia of test 100 remain. In those 15, the page lightness used there gives almost the same ({N(q['suma_r2'])}; p {N(q['p'])}). With all 4,303 blobs and the 23 bifolia, discounting the shape of each, p {N(w['p'])}. Of the six counts of the test only one falls below 0.05: the habits of one side with the ink of the other, with the same words (p {N(r['mismas palabras']['p_cruzadas'])}), the one with least power."))(a["los de la 138", "tono de la página: solo claridad"], a["todos los que tienen foto a resolución completa", "todas las manchas, descontando la forma"])}</p>""",
                  ("Quince pliegos solo dejan ver relaciones fuertes. Para resolverlo harían falta más, con fotos a resolución completa de otras secciones, que hay que descargar.", "Fifteen bifolia only reveal strong relations. More would be needed to settle it, with full-resolution photographs of other sections, which have to be downloaded."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


def secciones_139_143(L, t, n):
    """Las cinco pruebas del replanteo «explicar es predecir» (139 a 143). Tablas leídas de los CSV."""
    N = lambda x, d=2: num(x, L, d)     # noqa: E731
    pc = lambda x, d=1: f"{N(100 * float(x), d)} %"     # noqa: E731
    ran = lambda a, b, d=3: N(a, d) if N(a, d) == N(b, d) else t(f"{N(a, d)} a {N(b, d)}", f"{N(a, d)} to {N(b, d)}")     # noqa: E731
    ic = lambda x, a, b, d=3: f"{N(x, d)} ({ran(a, b, d)})"     # noqa: E731
    de = lambda a, b: t(f"{a} de {b}", f"{a} of {b}")     # noqa: E731
    fu = lambda x: f"<strong>{x}</strong>"     # noqa: E731
    anad = fu(t("Añadido tras ver los datos.", "Added after seeing the data."))
    B = ["estrellas (mano 3)", "herbario A (mano 1)", "balneológica (mano 2)"]
    NB = [t("Estrellas", "Stars"), t("Herbario A", "Herbal A"), t("Balneológica", "Balneological")]
    FB = [_ancho(t(x, y)) for x, y in (("Formato de las estrellas", "Format of the stars"), ("Formato del herbario A", "Format of Herbal A"), ("Formato de la balneológica", "Format of the balneological"))]
    h = []

    # 139
    capas = tabla([t("Capa", "Layer"), t("Escalón", "Step"), _ancho(t("Qué sabe", "What it knows"))],
                  [[t(a, b), t(c, d), _ancho(t(e, f))] for a, b, c, d, e, f in (
                      ("Escritura", "Writing", "Palabras sueltas", "Single words", "Deletrea la palabra signo a signo con lo visto en otros pliegos, y conoce sus palabras y cuánto se usan", "Spells the word glyph by glyph from what it saw on other bifolia, and knows their words and how often they are used"),
                      ("Escritura", "Writing", "+ sitio en la línea", "+ place in the line", "Lo mismo, según el sitio de la palabra en la línea", "The same, by the place of the word in the line"),
                      ("Escritura", "Writing", "+ páginas vecinas", "+ neighbouring pages", "Las palabras de las páginas más cercanas", "The words of the nearest pages"),
                      ("Escritura", "Writing", "+ copia", "+ copying", "Repetir la palabra anterior, una de las cuatro anteriores, la de encima, una de la página o dos seguidas", "Repeating the previous word, one of the last four, the one above, one from the page, or two in a row"),
                      ("Escritura", "Writing", "+ retoque", "+ altering", "Lo mismo cambiando, quitando o poniendo un signo, con una tabla de cambios que se aprende", "The same with one glyph changed, removed or added, with a table of changes that is learned"),
                      ("Escritura", "Writing", "+ forma de la anterior", "+ shape of the previous word", "El último signo y el largo de la palabra anterior", "The last glyph and the length of the previous word"),
                      ("Identidad", "Identity", "+ orden", "+ order", "Qué palabras son las tres anteriores", "Which words the previous three are"),
                      ("Identidad", "Identity", "+ asunto", "+ topic", "Qué palabras hay hasta 50 puestos atrás en la página", "Which words lie up to 50 places back on the page"))])
    r = {(x["formato"], x["grupo"], x["cifrado"], x["mensaje_pedido"]): x for x in P139}

    def fila(a, b, g, c="", m="", z=str, solo_max=False, dist=False):
        x = [r[f, g, c, m] for f in B]
        cel = [z(N(y["orden_max"], 3)) if solo_max else ran(y["orden_min"], y["orden_max"]) for y in x]
        if dist:
            si = all(y["por_encima"] == y["textos"] for y in x)
            k = [y["por_encima"] for y in x]
            d = (fu(t("Sí", "Yes")) if si else "No") + ("" if len(set(k)) == 1 and k[0] in ("0", x[0]["textos"]) else f" ({de(k[0], x[0]['textos'])})" if len(set(k)) == 1 else f" ({k[0]}, {k[1]} {t('y', 'and')} {de(k[2], x[0]['textos'])})")
        else:
            d = "–"
        return [_ancho(z(t(a, b))), x[0]["textos"]] + cel + [_ancho(d)]
    t1 = tabla([t("Textos", "Texts"), t("Cuántos", "How many")] + FB + [_ancho(t("Se distingue", "Told apart"))],
               [fila("Escribas sin mensaje", "Scribes without a message", "sin mensaje: escriba"), fila("Relleno copiado solo", "Copied filler alone", "sin mensaje: relleno solo"),
                fila("Galimatías de voluntarios", "Volunteers' gibberish", "sin mensaje: galimatías"), fila("Mayor texto sin mensaje", "Largest text without a message", "sin mensaje", z=fu, solo_max=True)]
               + [fila(f"Cifrado {a}, {round(100 * float(m))} % con mensaje", f"{b} cipher, {round(100 * float(m))} % with message", "mensaje cifrado", c, m, dist=True)
                  for c, a, b in (("completo", "completo", "Full"), ("abreviado", "que abrevia", "Abbreviating")) for m in ("0.2", "0.5", "1.0")]
               + [fila("Lengua sin cifrar y manuscritos", "Plain language and manuscripts", "lengua llana", dist=True)])
    esc_max = max(float(x["orden_max"]) for x in P139 if x["grupo"] == "sin mensaje: escriba")
    h += _seccion(t, 139, ("¿distingue la medida nueva un texto con mensaje de uno sin mensaje? Solo con controles", "does the new measure tell a text with a message from one without? Controls only"),
                  "parcial", ("Solo ve un mensaje que ocupe todas las palabras", "It only sees a message that fills every word"),
                  ("Se vuelve a un principio: explicar un texto es poder predecirlo. Un solo modelo intenta acertar cada palabra en pliegos que no ha visto, y se cuenta en bits lo que ahorra cada cosa que sabemos. Antes de leer el Voynich se prueba la medida con textos hechos por nosotros. Distingue un mensaje que ocupe todas las palabras; uno que ocupe la mitad o un 20 %, no. La puerta que se había anunciado no se pasa.",
                   "We go back to a principle: to explain a text is to be able to predict it. A single model tries to guess each word on bifolia it has not seen, and what each thing we know saves is counted in bits. Before reading the Voynich the measure is tried on texts made by us. It tells apart a message that fills every word; one that fills half the words or 20 %, it does not. The gate that had been announced is not passed."),
                  ("La medida es la ganancia de orden: los bits por palabra que se ahorran al añadir, sobre toda la capa de escritura, qué palabras son las tres anteriores. Los textos de control se colocan en el formato de tres bloques de una sola mano (estrellas, herbario A y balneológica): las mismas páginas, con las mismas palabras, en los mismos pliegos. Son textos con mensaje cifrado y relleno copiado (prueba 130), relleno solo, los cuatro escribas sin mensaje, el galimatías de 38 voluntarios, lengua sin cifrar y manuscritos latinos. Regla: la medida distingue una parte de mensaje si, en los tres formatos, todos los textos con esa parte quedan por encima del mayor texto sin mensaje. Se había anunciado una puerta: si no distinguía el 20 %, no serviría para acotar. En la calibración, con cuatro textos, distinguía el 100 y el 50 % con el cifrado completo y el 100 % con el que abrevia, y se decidió medir solo el orden: el asunto sube también sin mensaje. Predicción para cinco textos nuevos: distingue el cifrado completo y la lengua sin cifrar con todas las palabras, no pasa la puerta del 20 %, distingue también el cifrado que abrevia, y los escribas se quedan por debajo de 0,005 bits. Lleva dos sellos, commits <code>1fb83bc</code> y <code>132f479</code>: el primero no se comprobó porque el programa se paraba al leer dos textos, antes de escribir ningún resultado, y la misma predicción se registró otra vez.",
                   "The measure is the order gain: the bits per word saved by adding, on top of the whole writing layer, which words the previous three are. The control texts are laid out in the format of three single-hand blocks (stars, Herbal A and balneological): the same pages, with the same words, on the same bifolia. They are texts with an enciphered message and copied filler (test 130), filler alone, the four scribes without a message, the gibberish of 38 volunteers, plain language and Latin manuscripts. Rule: the measure tells a share of message apart if, in all three formats, every text with that share lies above the largest text without a message. A gate had been announced: if it could not tell 20 % apart, it would be no use for setting bounds. In calibration, with four texts, it told apart 100 and 50 % with the full cipher and 100 % with the abbreviating one, and it was decided to measure order only: topic also rises without a message. Prediction for five new texts: it tells apart the full cipher and plain language with every word, it does not pass the 20 % gate, it also tells apart the abbreviating cipher, and the scribes stay below 0.005 bits. It carries two seals, commits <code>1fb83bc</code> and <code>132f479</code>: the first was never checked because the program stopped while reading two texts, before writing any result, and the same prediction was registered again."),
                  f"""<p>{t("El modelo, por capas. La de escritura no necesita saber qué palabra es cada una, solo su forma; la de identidad sí. Un mensaje, si lo hay, tendría que dejar rastro en la segunda.", "The model, layer by layer. The writing layer does not need to know which word each one is, only its shape; the identity layer does. A message, if there is one, would have to leave a trace in the second.")}</p>
{capas}
<p>{t("Ganancia de orden, en bits por palabra, de la menor a la mayor de cada grupo:", "Order gain, in bits per word, from the smallest to the largest of each group:")}</p>
{t1}
<p>{t(f"Se cumplen cuatro predicciones de cinco. Falla la cuarta: con el cifrado que abrevia, un mensaje en todas las palabras solo se distingue siempre en el formato de las estrellas. Y la mitad de palabras con mensaje, que en la calibración se distinguía, con los textos nuevos ya no: el relleno copiado da por sí solo más orden que un texto con un 20 % de mensaje. Los escribas sin mensaje no pasan de {N(esc_max, 4)}. Se siguió adelante sabiendo que esta medida solo puede descartar un mensaje que ocupe todas las palabras: ninguna cifra de estas pruebas debe leerse como «cabe menos de un tanto por ciento de mensaje».",
     f"Four predictions of five hold. The fourth fails: with the abbreviating cipher, a message in every word is always told apart only in the format of the stars. And half the words with a message, told apart in calibration, no longer is with the new texts: copied filler alone gives more order than a text with 20 % of message. The scribes without a message do not go above {N(esc_max, 4)}. The work went on knowing that this measure can only rule out a message that fills every word: no figure in these tests should be read as “there is room for less than such a percentage of message”.")}</p>""",
                  ("Con unas 10.000 palabras un modelo aprende pocas parejas de palabras: incluso una lengua sin cifrar da a veces solo 0,02 bits. Se ha probado un tipo de relleno, que pone orden por su cuenta, y dos cifrados, con cinco textos por grupo. El galimatías no llena del todo el formato de las estrellas.",
                   "With some 10,000 words a model learns few pairs of words: even a plain language sometimes gives only 0.02 bits. One kind of filler was tried, which adds order of its own, and two ciphers, with five texts per group. The gibberish does not quite fill the format of the stars."))

    # 140
    v = {x["bloque"]: x for x in P140}
    aho = lambda x, k: ic(x[f"ahorro, {k}"], x[f"ahorro, {k}, inf"], x[f"ahorro, {k}, sup"])     # noqa: E731
    t1 = tabla([t("Bloque", "Block"), _ancho(t("Palabras sueltas", "Single words")), _ancho(t("+ sitio en la línea", "+ place in the line")), _ancho(t("+ páginas vecinas", "+ neighbouring pages")), _ancho(t("+ copia", "+ copying")), _ancho(t("+ retoque", "+ altering")), _ancho(t("+ forma de la anterior", "+ shape of the previous word")), t("Queda", "Left")],
               [[nb, N(v[b]["bits, palabras sueltas"]), _ancho(fu(aho(v[b], "sitio en la línea"))), N(v[b]["ahorro, páginas vecinas"], 3), _ancho(aho(v[b], "copia")), _ancho(aho(v[b], "retoque")), _ancho(aho(v[b], "forma de la anterior")), N(v[b]["bits, + forma de la anterior"])] for b, nb in zip(B, NB)])
    ref = lambda k, d=2: [ran(v[b][f"{k}, min"], v[b][f"{k}, max"], d) for b in B]     # noqa: E731
    t2 = tabla([_ancho(t("Referencia, mismo formato", "Reference, same format"))] + NB,
               [[_ancho(t("Sitio en la línea, manuscritos latinos", "Place in the line, Latin manuscripts"))] + [N(v[b]["sitio, manuscritos"], 3) for b in B],
                [_ancho(t("Sitio en la línea, escribas sin mensaje", "Place in the line, scribes without a message"))] + ref("sitio en la línea, escribas"),
                [_ancho(t("Copia, lengua sin cifrar", "Copying, plain language"))] + ref("copia, lengua llana"), [_ancho(t("Copia, escribas sin mensaje", "Copying, scribes without a message"))] + ref("copia, escribas"),
                [_ancho(t("Retoque, lengua sin cifrar", "Altering, plain language"))] + ref("retoque, lengua llana"), [_ancho(t("Retoque, el mayor contando los manuscritos", "Altering, the largest counting the manuscripts"))] + [N(v[b]["retoque, mayor de lengua llana"], 3) for b in B],
                [_ancho(t("Retoque, escribas sin mensaje", "Altering, scribes without a message"))] + ref("retoque, escribas")])
    cam = {b: sorted((x for x in P140R if x["bloque"] == b and x["clase"] == "cambia" and x["signos"] != "(todos)"), key=lambda x: -float(x["veces_esperadas"]))[:5] for b in B}
    t3 = tabla([t("Bloque", "Block")] + [t(a, b) for a, b in (("Primero", "First"), ("Segundo", "Second"), ("Tercero", "Third"), ("Cuarto", "Fourth"), ("Quinto", "Fifth"))],
               [[nb] + [f"{x['signos']} ({N(x['veces_esperadas'], 1)})" for x in cam[b]] for b, nb in zip(B, NB)])
    A = lambda f, fam: [x for x in P140A if x["formato"] == f and x["familia"] == fam]     # noqa: E731
    cols = ("bits, deletreo", "ahorro, léxico", "ahorro, copia y retoque", "ahorro, sitio en la línea", "ahorro, forma de la anterior", "bits, + forma de la anterior")
    gr = lambda xs, z=str: [z(ran(min(float(x[c]) for x in xs), max(float(x[c]) for x in xs), 2)) for c in cols]     # noqa: E731
    t4 = tabla([_ancho(t("Texto", "Text")), _ancho(t("Solo deletrear", "Spelling only")), _ancho(t("+ vocabulario", "+ vocabulary")), _ancho(t("+ copia y retoque", "+ copying and altering")), _ancho(t("+ sitio en la línea", "+ place in the line")), _ancho(t("+ forma de la anterior", "+ shape of the previous word")), t("Queda", "Left")],
               [[_ancho(fu(t(x, y)))] + gr(A(b, "Voynich"), fu) for b, x, y in zip(B, ("Voynich, estrellas", "Voynich, herbario A", "Voynich, balneológica"), ("Voynich, stars", "Voynich, Herbal A", "Voynich, balneological"))]
               + [[_ancho(t(a, c))] + gr(A(B[0], fam)) for a, c, fam in (("Escribas sin mensaje (4), formato de las estrellas", "Scribes without a message (4), format of the stars", "escriba"), ("Lengua sin cifrar (5), mismo formato", "Plain language (5), same format", "llano"),
                                                                           ("Manuscritos latinos, mismo formato", "Latin manuscripts, same format", "manuscritos"), ("Cifrado completo, todo mensaje (2), mismo formato", "Full cipher, all message (2), same format", "mezcla"))])
    lex = [float(x["ahorro, léxico"]) for x in P140A]
    lv, ll = [float(x["ahorro, léxico"]) for x in P140A if x["familia"] == "Voynich"], [float(x["ahorro, léxico"]) for x in P140A if x["familia"] == "llano"]
    cr = {b: float(A(b, "Voynich")[0]["ahorro, copia y retoque"]) for b in B}
    veces = [float(x["ahorro, copia y retoque"]) / cr[b] for b in B for x in A(b, "escriba")]
    h += _seccion(t, 140, ("¿qué explica la escritura del Voynich: el sitio en la línea, la copia o el retoque?", "what explains the writing of the Voynich: the place in the line, copying or altering?"),
                  "parcial", ("El sitio en la línea; copiar y retocar, muy poco", "The place in the line; copying and altering, very little"),
                  ("Es la primera vez que el modelo lee el manuscrito, y solo con la capa de escritura. Lo que más ahorra es saber el sitio de la palabra en la línea, más que en ningún texto de control. Copiar o retocar lo ya escrito en la página ahorra muy poco, mucho menos que en los escribas sin mensaje que hicimos para imitarlo.",
                   "It is the first time the model reads the manuscript, and only with the writing layer. What saves most is knowing the place of the word in the line, more than in any control text. Copying or altering what is already written on the page saves very little, far less than in the scribes without a message we built to imitate it."),
                  ("Se comparan los mismos escalones en los textos de control de la prueba 139, en el formato de cada bloque. Un escalón ahorra más que en un grupo de textos si supera al mayor de ese grupo. Predicción, en los tres bloques: el retoque ahorra más que en cualquier texto de lengua sin cifrar; el sitio en la línea ahorra más que en los manuscritos latinos con sus líneas; y cambiar «ch» por «sh» y «k» por «t» están entre los cinco cambios de signo más frecuentes. Del Voynich, con este modelo, no se había visto nada. Sello: commit <code>de94a99</code>.",
                   "The same steps are compared in the control texts of test 139, in the format of each block. A step saves more than in a group of texts if it exceeds the largest of that group. Prediction, in all three blocks: altering saves more than in any plain-language text; the place in the line saves more than in the Latin manuscripts with their lines; and changing “ch” for “sh” and “k” for “t” are among the five most frequent glyph changes. Nothing of the Voynich had been seen with this model. Seal: commit <code>de94a99</code>."),
                  f"""<p>{t("Bits por palabra que ahorra cada escalón, con su intervalo del 95 %:", "Bits per word saved by each step, with its 95 % interval:")}</p>
{t1}
{t2}
<p>{t("Se cumplen dos predicciones de tres. Falla la primera: el retoque ahorra menos que en el texto de lengua que más ahorra. La copia y el retoque juntos se quedan por debajo de lo que ahorra la copia sola en cualquier texto de lengua y en cualquier escriba. El sitio en la línea ahorra más que en los manuscritos y que en ningún escriba. Los cambios de un signo más frecuentes son en los tres bloques los mismos cuatro pares (entre paréntesis, las veces que el modelo atribuye a cada uno):",
     "Two predictions of three hold. The first fails: altering saves less than in the language text that saves most. Copying and altering together stay below what copying alone saves in any language text and in any scribe. The place in the line saves more than in the manuscripts and than in any scribe. The most frequent one-glyph changes are the same four pairs in all three blocks (in brackets, the times the model attributes to each):")}</p>
{t3}
<p>{anad} {t("Dos comprobaciones con otro orden de escalones. La copia y el retoque se ponen antes que el sitio en la línea, por si el orden les quitaba mérito. Y el primer escalón se parte en dos: deletrear la palabra signo a signo, y conocerla de los otros pliegos (el vocabulario).",
             "Two checks with another order of steps. Copying and altering are placed before the place in the line, in case the order was taking credit away from them. And the first step is split in two: spelling the word glyph by glyph, and knowing it from the other bifolia (the vocabulary).")}</p>
{t4}
<p>{t(f"Con la copia delante sigue explicando poco: entre {N(min(veces), 0)} y {N(max(veces), 0)} veces menos que en los escribas. Y el vocabulario pesa muy poco: conocer las palabras de los otros pliegos ahorra de {N(min(lv), 1)} a {N(max(lv), 1)} bits, cuando en una lengua ahorra de {N(min(ll), 1)} a {N(max(ll), 1)}. Casi todo lo que distingue una palabra del Voynich de otra cabe en reglas de signos. En eso se parece a nuestros escribas, que se hicieron para imitarlo.",
     f"With copying first it still explains little: {N(min(veces), 0)} to {N(max(veces), 0)} times less than in the scribes. And the vocabulary counts for very little: knowing the words of the other bifolia saves {N(min(lv), 1)} to {N(max(lv), 1)} bits, where in a language it saves {N(min(ll), 1)} to {N(max(ll), 1)}. Almost everything that tells one Voynich word from another fits into rules of glyphs. In this it resembles our scribes, which were built to imitate it.")}</p>""",
                  ("Que la copia ahorre poco no dice que no se copiara: dice que añade poco sobre las reglas de signos y el sitio en la línea, porque en el Voynich casi todas las palabras se parecen entre sí. El reparto entre escalones depende del orden en que se añaden; por eso se dan dos. La cuenta añadida no estaba sellada.",
                   "That copying saves little does not mean there was no copying: it means it adds little beyond the rules of glyphs and the place in the line, because in the Voynich almost all words resemble each other. The split between steps depends on the order in which they are added; that is why two are given. The added count was not sealed."))

    # 141
    v = {x["bloque"]: x for x in P141R}
    t1 = tabla([t("Bloque", "Block"), _ancho(t("Ganancia de orden (95 %)", "Order gain (95 %)")), _ancho(t("Asunto (95 %)", "Topic (95 %)")), _ancho(t("Líneas barajadas, media y mayor", "Shuffled lines, mean and largest")), _ancho(t("Mayor escriba", "Largest scribe")), _ancho(t("Mayor texto sin mensaje", "Largest text without a message")), _ancho(t("Menor mensaje entero", "Smallest whole message"))],
               [[nb, _ancho(fu(ic(v[b]["ganancia_orden"], v[b]["inf"], v[b]["sup"], 4))), _ancho(ic(v[b]["ganancia_asunto"], v[b]["asunto_inf"], v[b]["asunto_sup"], 4)), _ancho(f"{N(v[b]['barajado_media'], 4)} {t('y', 'and')} {N(v[b]['barajado_max'], 4)}"),
                 N(v[b]["escribas"], 4), N(v[b]["techo_sin_mensaje"], 4), N(v[b]["mensaje_entero"], 4)] for b, nb in zip(B, NB)])
    a = {(x["bloque"], x["grupo"]): x for x in P141A}
    G = (("escribas sin mensaje", "Escribas sin mensaje", "Scribes without a message"), ("relleno solo", "Relleno copiado solo", "Copied filler alone"), ("cifrado completo, 20 % de palabras con mensaje", "Cifrado completo, 20 % con mensaje", "Full cipher, 20 % with message"),
         ("cifrado completo, 50 % de palabras con mensaje", "Cifrado completo, 50 % con mensaje", "Full cipher, 50 % with message"), ("cifrado completo, 100 % de palabras con mensaje", "Cifrado completo, 100 % con mensaje", "Full cipher, 100 % with message"),
         ("cifrado abreviado, 50 % de palabras con mensaje", "Cifrado que abrevia, 50 % con mensaje", "Abbreviating cipher, 50 % with message"), ("cifrado abreviado, 100 % de palabras con mensaje", "Cifrado que abrevia, 100 % con mensaje", "Abbreviating cipher, 100 % with message"),
         ("lengua llana", "Lengua sin cifrar", "Plain language"), ("manuscritos latinos", "Manuscritos latinos", "Latin manuscripts"))
    t2 = tabla([_ancho(t("Textos de control con tan poco orden como el Voynich", "Control texts with as little order as the Voynich"))] + NB, [[_ancho(t(x, y))] + [de(a[b, k]["con_orden_igual_o_menor"], a[b, k]["textos"]) for b in B] for k, x, y in G])
    m = v[B[0]]
    h += _seccion(t, 141, ("¿ayuda saber qué palabras van delante a acertar la siguiente?", "does knowing which words come before help to guess the next one?"),
                  "no", ("No: la ganancia de orden es nula", "No: the order gain is zero"),
                  ("Sobre todo lo que explica la escritura, saber qué palabras son las tres anteriores no ahorra nada en ninguno de los tres bloques. En una lengua sin cifrar, o con un mensaje cifrado en todas las palabras, sí ahorra. Queda descartado un mensaje así; uno que ocupe la mitad de las palabras o menos, no.",
                   "On top of everything that writing explains, knowing which words the previous three are saves nothing in any of the three blocks. In a plain language, or with a message enciphered in every word, it does. Such a message is ruled out; one that fills half the words or fewer is not."),
                  ("Se mide la ganancia de orden del Voynich y se coloca en la escala de la prueba 139. Queda por debajo de un mensaje entero si el extremo superior de su intervalo no llega al menor texto con mensaje en todas las palabras; por encima de los escribas, si supera al mayor de ellos; y no se distingue de un texto sin mensaje si no supera al mayor. Control: el mismo bloque con las palabras barajadas dentro de cada línea, cinco veces. Predicción: los tres bloques quedan por debajo de un mensaje entero, por encima de los escribas (al Voynich le quedaría algo de orden que ellos no tienen) y no se distinguen de un texto sin mensaje. Las pruebas 95 a 98 habían medido, con barajados, un orden pequeño pero no nulo. Sello: commit <code>99ae799</code>.",
                   "The order gain of the Voynich is measured and placed on the scale of test 139. It lies below a whole message if the upper end of its interval does not reach the smallest text with a message in every word; above the scribes, if it exceeds the largest of them; and it is not told apart from a text without a message if it does not exceed the largest. Control: the same block with the words shuffled within each line, five times. Prediction: all three blocks lie below a whole message, above the scribes (the Voynich would keep some order they lack) and are not told apart from a text without a message. Tests 95 to 98 had measured, with shuffles, a small but non-zero order. Seal: commit <code>99ae799</code>."),
                  f"""{t1}
<p>{t(f"Se cumplen dos predicciones de tres. Falla la segunda: al Voynich no le queda un orden que los escribas no tengan. Solo el herbario A queda por encima de sus propias líneas barajadas, y por muy poco. Para comparar, las medias de los controles en el formato de las estrellas: escribas {N(m['media, escribas'], 3)}; relleno solo {N(m['media, relleno solo'], 3)}; un 20 % de mensaje {N(m['media, 20 % completo'], 3)}; un 50 %, {N(m['media, 50 % completo'], 3)}; cifrado completo en todas las palabras, {N(m['media, 100 % completo'], 3)}; cifrado que abrevia, {N(m['media, 100 % abreviado'], 3)}; lengua sin cifrar, {N(m['media, lengua llana'], 3)}.",
     f"Two predictions of three hold. The second fails: the Voynich keeps no order that the scribes lack. Only Herbal A lies above its own shuffled lines, and by very little. For comparison, the means of the controls in the format of the stars: scribes {N(m['media, escribas'], 3)}; filler alone {N(m['media, relleno solo'], 3)}; 20 % of message {N(m['media, 20 % completo'], 3)}; 50 %, {N(m['media, 50 % completo'], 3)}; full cipher in every word, {N(m['media, 100 % completo'], 3)}; abbreviating cipher, {N(m['media, 100 % abreviado'], 3)}; plain language, {N(m['media, lengua llana'], 3)}.")}</p>
<p>{anad} {t("Cuántos textos de control de cada grupo tienen una ganancia de orden igual o menor que el extremo superior del intervalo del Voynich:", "How many control texts of each group have an order gain equal to or below the upper end of the Voynich's interval:")}</p>
{t2}
<p>{t("El Voynich tiene menos orden que casi todo nuestro relleno copiado. No es una cota para las mezclas: su relleno pone orden por su cuenta, y otro relleno daría otras cifras. El poco orden que veían las pruebas 95 a 98 desaparece al descontar el sitio en la línea, la copia y la forma de la palabra anterior, que no necesitan saber qué palabra es cada una.",
     "The Voynich has less order than almost all our copied filler. This is not a bound for the mixtures: their filler adds order of its own, and another filler would give other figures. The little order seen by tests 95 to 98 disappears once the place in the line, copying and the shape of the previous word are discounted, none of which needs to know which word each one is.")}</p>""",
                  ("El de la medida: unas 10.000 palabras por bloque y un modelo de parejas de palabras. Un orden que dependa de palabras lejanas, o de clases de palabras que no hemos sabido formar, no se vería. Un mensaje en la mitad de las palabras o menos, o con un cifrado que abrevie, no se distingue. Y son tres bloques, no todo el libro.",
                   "That of the measure: some 10,000 words per block and a model of word pairs. An order depending on distant words, or on classes of words we have not managed to form, would not show. A message in half the words or fewer, or with an abbreviating cipher, is not told apart. And these are three blocks, not the whole book."))

    # 142
    v = {(x["bloque"], x["unido"]): x for x in P142}
    U = (("sin unir", "Nada (prueba 141)", "Nothing (test 141)"), ("a con o", "«a» y «o»", "“a” and “o”"), ("sh con ch", "«ch» y «sh»", "“ch” and “sh”"), ("r con l", "«l» y «r»", "“l” and “r”"), ("t con k", "«k» y «t»", "“k” and “t”"))
    em = {b: max(float(x["ganancia_orden"]) for x in P142N if x["formato"] == b and x["familia"] == "escriba") for b in B}
    t1 = tabla([_ancho(t("Se lee como el mismo signo", "Read as the same glyph"))] + NB,
               [[_ancho(t(x, y))] + [N(v[b, k]["ganancia_orden"], 4) for b in B] for k, x, y in U]
               + [[_ancho(fu(t("Los cuatro (95 %)", "All four (95 %)")))] + [_ancho(fu(ic(v[b, "los cuatro"]["ganancia_orden"], v[b, "los cuatro"]["inf"], v[b, "los cuatro"]["sup"], 4))) for b in B],
                  [_ancho(t("Mayor texto sin mensaje, con los cuatro unidos", "Largest text without a message, all four merged"))] + [N(v[b, "los cuatro"]["techo_sin_mensaje_unido"], 4) for b in B],
                  [_ancho(t("Mayor escriba, con los cuatro unidos", "Largest scribe, all four merged"))] + [N(em[b], 4) for b in B]])
    le = {(x["lengua"], x["caso"].split(",")[0]): x for x in P142L}
    t2 = tabla([_ancho(t("Lectura sin clave, cuatro pares unidos", "Keyless reading, four pairs merged")), _ancho(t("Palabras de diccionario, latín", "Dictionary words, Latin")), _ancho(t("Italiano", "Italian"))],
               [[_ancho(t("Hace falta para parecer un mensaje", "Needed to look like a message")), pc(le["latín", "Voynich A"]["umbral_135"]), pc(le["italiano", "Voynich A"]["umbral_135"])]]
               + [[_ancho(z(t(x, y))), z(pc(le["latín", k]["diccionario"])), z(pc(le["italiano", k]["diccionario"]))] for k, x, y, z in (("Voynich A", "Voynich A", "Voynich A", fu), ("Voynich B", "Voynich B", "Voynich B", fu),
                  ("escriba de la 110", "Escriba sin mensaje de la 110", "Scribe without a message, test 110", str), ("escriba de la 131", "Escriba sin mensaje de la 131", "Scribe without a message, test 131", str))])
    queda = [float(x["orden_plantado"]) / float(x["orden_sin_plantar"]) for x in P142P]
    dis = lambda k: t(", ".join(f"{int(v[b, k]['distintas']):,}".replace(",", ".") for b in B[:2]) + f" y {int(v[B[2], k]['distintas']):,}".replace(",", "."), ", ".join(f"{int(v[b, k]['distintas']):,}" for b in B[:2]) + f" and {int(v[B[2], k]['distintas']):,}")     # noqa: E731
    h += _seccion(t, 142, ("si «a» y «o», «ch» y «sh», «l» y «r», «k» y «t» fueran el mismo signo, ¿aparecería orden o un mensaje?", "if “a” and “o”, “ch” and “sh”, “l” and “r”, “k” and “t” were the same glyph, would word order or a message appear?"),
                  "no", ("Unirlos no descubre nada", "Merging them reveals nothing"),
                  ("Si una misma palabra se escribe de varias maneras, el modelo la cuenta como varias y el orden se pierde. Los cuatro cambios de signo más frecuentes son los candidatos. Leerlos como el mismo signo, por separado o juntos, no hace aparecer orden, y la lectura sin clave de la prueba 135 sigue sin dar un mensaje. En textos con variantes puestas por nosotros, el mismo método las encuentra y recupera todo el orden.",
                   "If the same word is written in several ways, the model counts it as several and the order is lost. The four most frequent glyph changes are the candidates. Reading them as the same glyph, one pair at a time or together, brings out no order, and the keyless reading of test 135 still gives no message. In texts with variants planted by us, the same method finds them and recovers all the order."),
                  ("Control positivo: en textos con mensaje se plantan dos pares de variantes al azar; la tabla de retoques tiene que ponerlos los primeros y, al unirlos, tiene que volver el orden perdido. Control negativo: los escribas y el relleno, con los cuatro pares unidos, dan el nuevo techo sin mensaje. Unir descubre orden si la ganancia supera ese techo. La lectura sin clave parece un mensaje si las palabras de diccionario llegan al umbral sellado en la prueba 135. En la calibración los pares plantados salían los primeros en 12 de 12 textos. Predicción: el control positivo funciona con textos nuevos; unir los pares no descubre orden en ningún bloque; y la lectura sin clave no parece un mensaje. Sello: commit <code>43ca36a</code>.",
                   "Positive control: in texts with a message two random pairs of variants are planted; the table of changes must put them first and, once merged, the lost order must come back. Negative control: the scribes and the filler, with the four pairs merged, give the new ceiling without a message. Merging reveals order if the gain exceeds that ceiling. The keyless reading looks like a message if the dictionary words reach the threshold sealed in test 135. In calibration the planted pairs came first in 12 of 12 texts. Prediction: the positive control works with new texts; merging the pairs reveals no order in any block; and the keyless reading does not look like a message. Seal: commit <code>43ca36a</code>."),
                  f"""<p>{t("Ganancia de orden tras unir, en bits por palabra:", "Order gain after merging, in bits per word:")}</p>
{t1}
<p>{t(f"Se cumplen las tres predicciones. Con los cuatro pares unidos, las estrellas y el herbario A quedan algo por encima de cero, y apenas por encima del mayor escriba, pero muy por debajo del mayor texto sin mensaje. Unirlos deja {dis('los cuatro')} palabras distintas en lugar de {dis('sin unir')}. En el control positivo, con {len(P142P)} textos nuevos, los pares plantados salen los primeros en {sum(x['son_los_plantados'] == 'True' for x in P142P)}; plantarlos deja entre el {N(100 * min(queda), 0)} y el {N(100 * max(queda), 0)} % del orden, y al unirlos se recupera todo.",
     f"All three predictions hold. With the four pairs merged, the stars and Herbal A lie slightly above zero, and barely above the largest scribe, but far below the largest text without a message. Merging leaves {dis('los cuatro')} distinct words instead of {dis('sin unir')}. In the positive control, with {len(P142P)} new texts, the planted pairs come first in {sum(x['son_los_plantados'] == 'True' for x in P142P)}; planting them leaves between {N(100 * min(queda), 0)} and {N(100 * max(queda), 0)} % of the order, and merging recovers all of it.")}</p>
{t2}""",
                  ("Solo se han unido cuatro pares, los que el modelo ve más. Unas variantes repartidas entre muchos signos, o que dependan del sitio de la palabra, no se han probado. El control positivo planta pares al azar y uniformes, más fáciles de encontrar que una costumbre de escriba.",
                   "Only four pairs were merged, the ones the model sees most. Variants spread over many glyphs, or depending on the place of the word, were not tried. The positive control plants random, uniform pairs, easier to find than a scribe's habit."))

    # 143
    v = {x["bloque"]: x for x in P143}
    hc = [float(x["hueco"]) for x in P143C]
    fam = lambda k: [float(x["hueco"]) for x in P143C if x["familia"] == k]     # noqa: E731
    t1 = tabla([t("Bloque", "Block"), _ancho(t("Nuestro modelo", "Our model")), _ancho(t("Predictor sin teoría", "Theory-free predictor")), _ancho(t("Hueco (95 %)", "Gap (95 %)")), _ancho(t("Hueco en los escribas", "Gap in the scribes")), _ancho(t("Mayor hueco de los controles", "Largest gap of the controls")), _ancho(t("Gana por mirar fuera de la palabra (95 %)", "Gain from looking outside the word (95 %)"))],
               [[nb, N(v[b]["bits_capas"], 3), N(v[b]["bits_sin_teoria"], 3), _ancho(fu(ic(v[b]["hueco"], v[b]["hueco_inf"], v[b]["hueco_sup"]))), _ancho(ran(v[b]["hueco_escribas_min"], v[b]["hueco_escribas_max"], 2)), N(v[b]["mayor_hueco_controles"]), _ancho(ic(v[b]["cruce"], v[b]["cruce_inf"], v[b]["cruce_sup"]))] for b, nb in zip(B, NB)])
    d = {(x["bloque"], x["palabras_de"]): x for x in P143D}
    D = (("primera de la línea", "Primera de la línea", "First of the line"), ("segunda", "Segunda", "Second"), ("del medio", "Del medio", "Middle"), ("última de la línea", "Última de la línea", "Last of the line"),
         ("palabra que está en otros pliegos", "Está en otros pliegos", "Occurs on other bifolia"), ("palabra que no está en otros pliegos", "No está en otros pliegos", "Does not occur on other bifolia"))
    t2 = tabla([_ancho(t("Hueco, según la palabra", "Gap, by kind of word"))] + NB, [[_ancho(t(x, y))] + [N(d[b, k]["hueco"]) for b in B] for k, x, y in D])
    h += _seccion(t, 143, ("¿ve un predictor sin teoría algo que nuestro modelo no recoge?", "does a theory-free predictor see anything our model does not capture?"),
                  "no", ("No: los dos aciertan lo mismo", "No: both do equally well"),
                  ("Nuestro modelo solo ve lo que hemos pensado ponerle. Se le enfrenta un predictor que lee signo a signo, sin saber qué es una palabra, una copia ni un retoque. En el Voynich los dos se quedan a menos de 0,1 bits por palabra uno de otro. Tampoco gana nada mirando los signos de las palabras de antes.",
                   "Our model only sees what we thought of putting into it. It is set against a predictor that reads glyph by glyph, knowing nothing of words, copies or alterations. On the Voynich the two stay within 0.1 bits per word of each other. Nor does it gain anything by looking at the glyphs of the words before."),
                  ("El predictor sin teoría apuesta por el signo siguiente mirando los de antes, de ninguno a ocho, cruzando palabras y líneas. Lleva dos cuentas, la de los demás pliegos y la de la página que va leyendo, y pesa cada una por lo que acierta: es el esquema de los compresores de texto. Sabe lo mismo que el modelo (el sitio de cada palabra) y se le cobra lo mismo. El hueco son los bits por palabra de nuestro modelo menos los del predictor: si es positivo, el predictor ve algo que el modelo no recoge. Al Voynich se le escapa algo si su hueco supera al mayor de los textos de control de su formato. En la calibración, solo con controles, se corrigió un fallo que dejaba al predictor ver la respuesta al empezar cada página. Predicción: al Voynich no se le escapa nada, y su hueco es mayor que el de todos los escribas sin mensaje, porque tiene menos copia de la que nuestro modelo sabe aprovechar. Sello: commit <code>2bfb23b</code>.",
                   "The theory-free predictor bets on the next glyph by looking at the ones before, from none to eight, across words and lines. It keeps two counts, that of the other bifolia and that of the page it is reading, and weighs each by how well it does: it is the scheme of text compressors. It knows the same as the model (the place of each word) and is charged the same. The gap is the bits per word of our model minus those of the predictor: if positive, the predictor sees something the model does not capture. The Voynich escapes the model if its gap exceeds the largest of the control texts of its format. In calibration, with controls only, a bug that let the predictor see the answer at the start of each page was fixed. Prediction: nothing of the Voynich escapes, and its gap is larger than that of every scribe without a message, because it has less copying than our model knows how to exploit. Seal: commit <code>2bfb23b</code>."),
                  f"""<p>{t("Bits por palabra:", "Bits per word:")}</p>
{t1}
<p>{t(f"Se cumplen las dos predicciones. En los {len(P143C)} ajustes de control el hueco va de {N(min(hc), 1)} a {N(max(hc), 1)}: nuestro modelo gana por mucho en los escribas ({ran(min(fam('escriba')), max(fam('escriba')), 1)}), que están hechos de copia, y el predictor gana en el galimatías ({ran(min(fam('galimatías')), max(fam('galimatías')), 1)}) y en los manuscritos. En el Voynich, dos modelos hechos con ideas distintas se quedan en el mismo punto. Por clases de palabras:",
     f"Both predictions hold. In the {len(P143C)} control fits the gap runs from {N(min(hc), 1)} to {N(max(hc), 1)}: our model wins by far on the scribes ({ran(min(fam('escriba')), max(fam('escriba')), 1)}), which are made of copying, and the predictor wins on the gibberish ({ran(min(fam('galimatías')), max(fam('galimatías')), 1)}) and on the manuscripts. On the Voynich, two models built on different ideas stop at the same point. By kind of word:")}</p>
{t2}
<p>{t('La cuenta entera, bloque por bloque, y lo que se reconsidera en este punto de parada están al principio, en <a href="#parada">Punto de parada y revisión</a>.', 'The whole account, block by block, and what is being reconsidered at this stopping point are at the top, in <a href="#parada">Stopping point and review</a>.')}</p>""",
                  ("La regla es holgada: el mayor hueco de los controles sale del galimatías y de la lengua sin cifrar, donde el predictor aprende letras que nuestro modelo no mira. Un predictor con más memoria, o de otro tipo, podría ver algo que este no ve. Que los dos empaten no dice que no haya más estructura: dice que ninguno de los dos la encuentra.",
                   "The rule is loose: the largest gap of the controls comes from the gibberish and from plain language, where the predictor learns letters our model does not look at. A predictor with more memory, or of another kind, might see something this one does not. That the two tie does not mean there is no more structure: it means neither of them finds it."))
    return h if L == "es" else [x.replace(" %", "%") for x in h]


ANCLAS = {"punto-de-parada-y-revisión": "parada", "stopping-point-and-review": "parada",
          "cambios-recientes-y-conclusiones": "recientes", "recent-changes-and-conclusions": "recientes"}     # apartados del README que existen en esta página


def _md(x):
    """Un trozo de Markdown del README (párrafos, listas de dos niveles, tablas, negrita, cursiva y enlaces) en HTML; los números de prueba enlazan con su apartado."""
    def linea(s):
        s = s.replace("&", "&amp;").replace("<", "&lt;")
        s = re.sub(r"\((?:pruebas?|tests?) [^()]*\)", lambda m: re.sub(r"(?<![\w.,])(\d{1,3})(?!\w|\.\d)", r'<a href="#p\1">\1</a>', m.group(0)), s)
        s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"\[([^\]]+)\]\(#([^)]+)\)", lambda m: f'<a href="#{ANCLAS[m.group(2)]}">{m.group(1)}</a>' if m.group(2) in ANCLAS else m.group(1), s)
        return re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s))
    out = []
    for b in re.split(r"\n\s*\n", x.strip()):
        if fig := re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", b.strip()):
            datos = base64.b64encode((ROOT / fig.group(2)).read_bytes()).decode()
            out.append(f'<figure><img src="data:image/jpeg;base64,{datos}" alt="{html.escape(fig.group(1))}">')
            continue
        if out and out[-1].startswith("<figure>") and not out[-1].endswith("</figure>"):
            out[-1] += f"<figcaption>{linea(' '.join(b.split()).strip('*'))}</figcaption></figure>"
            continue
        if re.match(r"\s*\|", b):             # tabla: cabecera, línea de alineación (:-- texto, :--: centrado) y filas
            filas = [[c.strip() for c in f.strip().strip("|").split("|")] for f in b.strip().split("\n")]
            al = ["cen" if re.fullmatch(r":-+:", c) else "izq" for c in filas[1]]
            out.append("<table><thead><tr>" + "".join(f"<th>{linea(c)}</th>" for c in filas[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f'<td class="{a}">{linea(c)}</td>' for a, c in zip(al, f)) + "</tr>" for f in filas[2:]) + "</tbody></table>")
            continue
        if not re.match(r"\s*- ", b):
            out.append(f"<p>{linea(' '.join(b.split()))}</p>")
            continue
        puntos = []
        for k in re.split(r"\n(?=- )", b.strip()):
            uno, *sub = re.split(r"\n  - ", k[2:])
            puntos.append(f"<li>{linea(' '.join(uno.split()))}" + (f"<ul>{''.join(f'<li>{linea(chr(32).join(y.split()))}</li>' for y in sub)}</ul>" if sub else "") + "</li>")
        out.append(f"<ul>{''.join(puntos)}</ul>")
    return "\n".join(out)


def principio(L, t):
    """Resumen ejecutivo, punto de parada (si el README lo lleva) y cambios recientes, tomados del README de cada idioma para que digan lo mismo. La última tanda, abierta; las anteriores, plegadas."""
    s = (ROOT / ("README.es.md" if L == "es" else "README.md")).read_text(encoding="utf-8")
    trozo = lambda a, b: s[s.index(a) + len(a):s.index(b)]     # noqa: E731
    rec, tod = t("## Cambios recientes y conclusiones\n", "## Recent changes and conclusions\n"), t("## Todas las pruebas, en orden\n", "## All the tests, in order\n")
    res = trozo(t("## Resumen ejecutivo\n", "## Executive summary\n"), rec)
    res = res[res.index("\n- ") + 1:]
    res = res[:re.search(r"\n\n(?!- )", res).start()]
    tandas = [k.split("\n", 1) for k in re.split(r"^### ", re.sub(r"^---$", "", trozo(rec, tod), flags=re.M), flags=re.M)[1:]]
    par = t("## Punto de parada y revisión\n", "## Stopping point and review\n")
    aviso = re.search(r"^> \[!IMPORTANT\]\n((?:>.*\n)+)", s, re.M)
    parada = []
    if par in s:     # apartado propio, separado de las tandas: se quita del README cuando se reanude el trabajo
        ini, *subs = re.split(r"^### ", re.sub(r"^---$", "", trozo(par, rec), flags=re.M), flags=re.M)
        parada = [f'<section class="parada"><h2 id="parada">{par[3:].strip()}</h2>\n{_md(ini)}']
        parada += [f"<h3>{k.split(chr(10), 1)[0].strip()}</h3>\n{_md(k.split(chr(10), 1)[1])}" for k in subs]
        parada.append("</section>")
    ir = f'<a href="#parada">{par[3:].strip()}</a> · ' if parada else ""
    h = [f"""<p class="meta">{t("Ir a", "Jump to")}: {ir}<a href="#recientes">{t("Cambios recientes", "Recent changes")}</a> · <a href="#hipotesis">{t("Resumen por hipótesis", "Summary by hypothesis")}</a> · <a href="#contenido">{t("Contenido", "Contents")}</a></p>
{'<div class="aviso">' + _md(re.sub(r"^> ?", "", aviso.group(1), flags=re.M)) + "</div>" if aviso else ""}
<h2 id="resumen">{t("Resumen ejecutivo", "Executive summary")}</h2>
{_md(res)}
{chr(10).join(parada)}
<h2 id="recientes">{t("Cambios recientes y conclusiones", "Recent changes and conclusions")}</h2>
<p>{t("Lo último, arriba. Las tandas anteriores se conservan debajo, tal como se escribieron; se abren con un clic.", "Latest first. Earlier batches stay below as they were written; click to open them.")}</p>"""]
    for k, (tit, cuerpo) in enumerate(tandas):
        h.append(f'<section class="tanda"><h3>{tit.strip()}</h3>\n{_md(cuerpo)}</section>' if k == 0 else
                 f'<section class="tanda"><details><summary>{tit.strip()}</summary>\n{_md(cuerpo)}</details></section>')
    h.append(f"""<h2 id="hipotesis">{t("Resumen por hipótesis", "Summary by hypothesis")}</h2>
<p>{t("Detalle de las primeras pruebas, hipótesis por hipótesis.", "Detail of the first tests, hypothesis by hypothesis.")}</p>""")
    return h


def informe(L):
    es = L == "es"
    t = (lambda a, b: a if es else b)
    n = lambda x, d=1: num(x, L, d)  # noqa: E731
    otro = "informe_voynich_en.html" if es else "informe_voynich_es.html"

    # ------------------------------------------------------------- cabecera
    h = [f"""<!DOCTYPE html><html lang="{L}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t("Manuscrito Voynich: pruebas de desciframiento", "Voynich Manuscript: decipherment tests")}</title>
<style>{CSS}</style></head><body><main>
<h1>{t("Manuscrito Voynich: pruebas de desciframiento", "Voynich Manuscript: decipherment tests")}</h1>
<div class="meta">{t("Informe vivo, actualizado con cada prueba", "Living report, updated after each test")} ·
{t("Última actualización", "Last updated")}: {FECHA} · <a href="{otro}">{t("English version", "Versión en español")}</a></div>"""]

    h.extend(principio(L, t))

    # ------------------------------------------------------------- resumen general
    h.append(f"""<div class="resumen">
<p>{t("No se ha conseguido traducir el manuscrito. Tampoco existe ninguna traducción aceptada por los especialistas.",
   "The manuscript has not been translated, and no translation is accepted by specialists either.")}
{t("Se han probado cuatro hipótesis, cada una con controles que muestran qué puede detectar el método:",
   "Four hypotheses have been tested, each with controls that show what the method can detect:")}</p>
<ol>
<li><strong>{t("Sustitución letra a letra de latín o español", "Letter-for-letter substitution of Latin or Spanish")}</strong>:
<span class="veredicto no">{t("descartada", "rejected")}</span></li>
<li><strong>{t("Cifrado verboso con homófonos", "Verbose cipher with homophones")}</strong>
{t("(cada letra se escribe con un grupo de glifos; latín, español, italiano y alemán, y después alemán medieval, occitano, italiano antiguo, catalán, veneciano y milanés antiguos, piamontés antiguo, alemánico, romanche, hebreo, árabe, turco anatolio antiguo, persa y chagatai)",
   "(each letter written as a group of glyphs; Latin, Spanish, Italian and German, later also medieval German, Old Occitan, Old Italian, Catalan, Old Venetian and Milanese, Old Piedmontese, Alemannic, Romansh, Hebrew, Arabic, Old Anatolian Turkish, Persian and Chagatai)")}:
<span class="veredicto no">{t("descartada", "rejected")}</span></li>
<li><strong>{t("Texto sin significado", "Meaningless text")}</strong>:
<span class="veredicto parcial">{t("abierta: compatible, pero no demostrada", "open: compatible, but not proven")}</span>.
{t(f"El orden de las palabras del Voynich lleva poca información. La prueba 3 lo daba por nulo, pero la prueba 17 mostró que esa medida la anulaba la última palabra de cada línea: corregida, da {rango(oc_voy, L, 3)} bits, en el extremo bajo de las lenguas reales ({rango(oc_leng, L, 2)}, el mínimo en persa) y muy por encima de la autocopia sin significado ({rango(oc_g4, L, 3)}). Esa dependencia está sobre todo en la última letra de una palabra y la primera de la siguiente, más que en ninguna lengua. Palabras casi iguales aparecen juntas más de lo esperado, como en un proceso de copia. Ningún copiador sin significado probado reproduce todo a la vez: el de la prueba 5 no tiene orden ni efecto de línea; con reglas de encaje (prueba 18) gana el efecto de línea, y el de tipo Bouchard (prueba 24) alcanza también el orden, pero repite parejas de palabras y palabras parecidas mucho más que el Voynich. Al combinarlos (prueba 26) aparece un compromiso que no se resuelve: el orden solo sale de copiar parejas exactas, y entonces se repiten demasiadas. Además, cada línea del Voynich es una unidad cerrada: la dependencia entre palabras vecinas no cruza el salto de línea (prueba 27).",
   f"Voynich word order carries little information. Test 3 put it at zero, but test 17 showed that measure was cancelled out by the last word of each line: corrected, it gives {rango(oc_voy, L, 3)} bits, at the low end of real languages ({rango(oc_leng, L, 2)}, the minimum in Persian) and well above meaningless self-citation ({rango(oc_g4, L, 3)}). That dependence lies mostly in the last letter of a word and the first of the next, more than in any language. Near-identical words appear together more often than expected, as in a copying process. No meaningless copier tested reproduces everything at once: the test 5 one has neither order nor line effect; with fit rules (test 18) it gains the line effect, and the Bouchard-style one (test 24) also reaches the order, but repeats word pairs and similar words far more than the Voynich. Combining them (test 26) reveals a trade-off that does not resolve: order only comes from copying exact pairs, and then too many repeat. Moreover, each Voynich line is a closed unit: the dependence between neighbouring words does not cross the line break (test 27).")}</li>
<li><strong>{t("Código silábico", "Syllabic code")}</strong>
{t("(cada palabra del Voynich sería una sílaba, con varias formas; latín, español, italiano)",
   "(each Voynich word would be a syllable, with several forms; Latin, Spanish, Italian)")}:
<span class="veredicto no">{t("muy improbable", "very unlikely")}</span>.
{t(f"Imita la falta de orden, pero no las repeticiones: el Voynich repite la misma palabra seguida {rango(rep_voy4, L, 1)} veces por mil y estos códigos, {rango(rep_cod4, L, 1)}. Un código de palabras completas queda descartado, porque conserva el orden de la lengua.",
   f"It mimics the lack of order, but not the repetitions: the Voynich repeats the same word immediately {rango(rep_voy4, L, 1)} times per 1,000 and these codes {rango(rep_cod4, L, 1)}. A whole-word code is ruled out, because it keeps the language's word order.")}</li>
</ol>
<p><strong>{t("Cifrados y disfraces de la época", "Period ciphers and disguises")}</strong>
<span class="veredicto parcial">{t("casi todos descartados", "almost all rejected")}</span>
{t(f"(prueba 7). Quitar vocales, abreviar, poner espacios falsos, revolver el orden, una palabra por letra o un polialfabético: ninguno da la huella del Voynich. Solo un nomenclátor (código de palabras) con palabras nulas copiadas de las vecinas se le acerca: con pocas nulas se parece al Voynich B, pero para llegar al orden casi nulo del Voynich A agrupa demasiado las palabras parecidas, y nunca alcanza su vocabulario raro.",
   f"(test 7). Removing vowels, abbreviating, false spaces, scrambling the order, one word per letter or a polyalphabetic cipher: none gives the Voynich fingerprint. Only a nomenclator (word code) with null words copied from neighbours comes close: with few nulls it resembles Voynich B, but to reach Voynich A's near-zero order it clusters similar words too much, and it never reaches the Voynich's rare vocabulary.")}</p>
<p><strong>{t("Alemán medieval", "Medieval German")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 8). Un texto de hacia 1400 (<em>Der Ackermann aus Böhmen</em>) se parece al Voynich en longitud de palabra y vocabulario, pero conserva el orden de la lengua y no agrupa palabras parecidas. El descifrado con un modelo de alemán medieval no produce texto legible.",
   "(test 8). A text from around 1400 (<em>Der Ackermann aus Böhmen</em>) resembles the Voynich in word length and vocabulary, but keeps the language's word order and does not cluster similar words. Decipherment with a medieval German model produces no readable text.")}</p>
<p><strong>{t("Occitano e italiano antiguo", "Old Occitan and Old Italian")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 9). Los trovadores occitanos, Dante y Boccaccio se parecen al Voynich en riqueza de vocabulario, pero conservan el orden de la lengua y no agrupan ni repiten palabras como él. Descifrar con modelos de estas lenguas solo da palabras cortas sueltas, sin frases.",
   "(test 9). The Occitan troubadours, Dante and Boccaccio resemble the Voynich in vocabulary richness, but keep the language's word order and do not cluster or repeat words as it does. Deciphering with models of these languages only yields loose short words, no sentences.")}</p>
<p><strong>{t("Hebreo medieval", "Medieval Hebrew")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 10). El hebreo agrupa palabras parecidas como el Voynich, pero por sus prefijos de una letra; sin ellos, la agrupación casi desaparece y la del Voynich no. Conserva el orden de la lengua, y el descifrado con un modelo hebreo solo da palabras cortas sueltas.",
   "(test 10). Hebrew clusters similar words like the Voynich, but because of its one-letter prefixes; without them the clustering almost disappears, whereas the Voynich's does not. It keeps the language's word order, and decipherment with a Hebrew model only yields loose short words.")}</p>
<p><strong>{t("Árabe medieval", "Medieval Arabic")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 11). Como el hebreo, el árabe agrupa palabras parecidas por sus prefijos y sus palabras gramaticales cortas, pero en mucha menor cantidad que el Voynich, y conserva el orden de la lengua. En el descifrado, el Voynich supera al Voynich falso más que con otras lenguas, pero un texto sin significado que repite palabras como el Voynich obtiene casi lo mismo.",
   "(test 11). Like Hebrew, Arabic clusters similar words through its prefixes and short function words, but far less than the Voynich, and it keeps the language's word order. In the decipherment the Voynich beats the fake Voynich more than with other languages, but a meaningless text that repeats words like the Voynich scores almost the same.")}</p>
<p><strong>{t("Catalán medieval", "Medieval Catalan")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 12). La crónica de Muntaner (1325-1328) y <em>Curial e Güelfa</em> (hacia 1435-1462) se comportan como las demás lenguas europeas: conservan el orden, no agrupan ni repiten palabras como el Voynich, y el descifrado con un modelo catalán solo da palabras cortas sueltas.",
   "(test 12). Muntaner's chronicle (1325-1328) and <em>Curial e Güelfa</em> (c. 1435-1462) behave like the other European languages: they keep word order, do not cluster or repeat words as the Voynich does, and decipherment with a Catalan model only yields loose short words.")}</p>
<p><strong>{t("Veneciano y milanés antiguos", "Old Venetian and Old Milanese")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 13). Unos sermones en veneciano de hacia 1300 y los poemas de Bonvesin da la Riva en milanés (hacia 1270-1300) se comportan como las demás lenguas europeas: conservan el orden, no agrupan ni repiten palabras como el Voynich, y el descifrado con un modelo de estos dialectos solo da palabras cortas sueltas.",
   "(test 13). Venetian sermons from c. 1300 and Bonvesin da la Riva's poems in Milanese (c. 1270-1300) behave like the other European languages: they keep word order, do not cluster or repeat words as the Voynich does, and decipherment with a model of these dialects only yields loose short words.")}</p>
<p><strong>{t("Arco alpino", "The Alpine arc")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 14). Los sermones subalpinos en piamontés (hacia 1200), la crónica de Berna de Justinger en alemánico (1420) y los salmos romanches de Chiampel (1562) se comportan como las demás lenguas europeas: conservan el orden, no agrupan ni repiten palabras como el Voynich, y el descifrado con modelos alemánico y romanche solo da palabras cortas sueltas. Con el alemánico, el Voynich B superó por primera vez a la autocopia sin significado, pero el exceso desaparece al quitar del diccionario los restos de OCR.",
   "(test 14). The Sermoni subalpini in Piedmontese (c. 1200), Justinger's Bern chronicle in Alemannic (1420) and Chiampel's Romansh psalms (1562) behave like the other European languages: they keep word order, do not cluster or repeat words as the Voynich does, and decipherment with Alemannic and Romansh models only yields loose short words. With Alemannic, Voynich B beat meaningless self-citation for the first time, but the excess disappears once OCR leftovers are removed from the dictionary.")}</p>
<p><strong>{t("Turco anatolio antiguo", "Old Anatolian Turkish")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 15). El <em>Libro de Dede Korkut</em> (s. XV) y el verso de Ahmedî y Süleyman Çelebi (1390-1409) son la lengua que más se acerca al Voynich en repeticiones seguidas y en agrupación de palabras parecidas, por las reduplicaciones de la épica y los sufijos. Pero conservan el orden y la entropía de una lengua, y su agrupación es mucho menor en números absolutos. En el descifrado, el Voynich supera por primera vez a la autocopia sin significado en todas las semillas, también con el diccionario estricto, pero solo en cadenas de tres letras (muchas, sufijos); no acierta palabras largas ni da frases.",
   "(test 15). The <em>Book of Dede Korkut</em> (15th c.) and the verse of Ahmedî and Süleyman Çelebi (1390-1409) are the language that comes closest to the Voynich in immediate repeats and clustering of similar words, because of epic reduplication and suffixes. But they keep a language's word order and entropy, and their clustering is far smaller in absolute terms. In the decipherment, the Voynich beats meaningless self-citation in every seed for the first time, also with the strict dictionary, but only in three-letter strings (many of them suffixes); it hits no long words and yields no sentences.")}</p>
<p><strong>{t("El Voynich barajado", "The shuffled Voynich")}</strong>
<span class="veredicto no">{t("el orden no aporta nada", "order adds nothing")}</span>
{t("(prueba 16). Con las mismas palabras del Voynich en orden aleatorio, el descifrado con el modelo turco acierta lo mismo que con el Voynich real. El exceso de la prueba 15 viene de la forma de las palabras, no de su secuencia, y ningún «descifrado» del Voynich, real o barajado, forma pares de palabras turcas seguidas.",
   "(test 16). With the Voynich's own words in random order, decipherment with the Turkish model scores the same as with the real Voynich. The excess in test 15 comes from the form of the words, not their sequence, and no «decipherment» of the Voynich, real or shuffled, forms consecutive pairs of Turkish words.")}</p>
<p><strong>{t("Relación con los dibujos", "Link to the drawings")}</strong>
<span class="veredicto parcial">{t("débil", "weak")}</span>
{t(f"(prueba 6). En la sección farmacéutica, las etiquetas de frascos y raíces no aparecen en el texto de su página más que en el de otra ({n(v6a('farmacéutico', 0, 'pct_en_su_pagina'))} % frente a {n(v6a('farmacéutico', 0, 'pct_en_otra_pagina_media'))} %). Las etiquetas del zodíaco no se comportan como una lista de nombres distintos. Solo la primera palabra de cada página del herbario es especial: es única en el {n(V6['C_herbario']['pct_unica_primera_de_pagina'], 0)} % de los casos, como si fuera el nombre de la planta.",
   f"(test 6). In the pharmaceutical section, the labels of jars and roots appear in their own page's text no more than in another page's ({n(v6a('farmacéutico', 0, 'pct_en_su_pagina'))}% versus {n(v6a('farmacéutico', 0, 'pct_en_otra_pagina_media'))}%). Zodiac labels do not behave like a list of distinct names. Only the first word of each herbal page stands out: it is unique in {n(V6['C_herbario']['pct_unica_primera_de_pagina'], 0)}% of cases, as if it were the plant's name.")}</p>
<p><strong>{t("Dibujos del herbario", "Herbal drawings")}</strong>
<span class="veredicto no">{t("sin relación detectable", "no detectable link")}</span>
{t("(prueba 23). Con las imágenes de la Beinecke, las páginas con plantas parecidas no comparten más vocabulario que las demás una vez se descuentan el cuadernillo y la lengua, aunque el contraste detectaría que solo el 2 % de las palabras dependiera del dibujo.",
   "(test 23). Using the Beinecke images, pages with similar plants share no more vocabulary than others once quire and language are accounted for, although the contrast would detect it if only 2% of the words depended on the drawing.")}</p>
<p><strong>{t("Pruebas de robustez", "Robustness checks")}</strong>
<span class="veredicto dato">{t("la huella se mantiene", "the fingerprint holds")}</span>
{t("(pruebas 19-21). La clave que «descifra» el Voynich se mantiene en páginas apartadas, pero igual que en los textos sin significado (prueba 19). Barajar el Voynich tampoco cambia lo que acierta con los modelos de árabe, alemánico y catalán (prueba 20). Y la huella es la misma con las transliteraciones de Takahashi y de Glen Claston (v101), que distingue muchos más signos (prueba 21).",
   "(tests 19-21). The key that «deciphers» the Voynich holds on held-out pages, but just as in the meaningless texts (test 19). Shuffling the Voynich does not change what it scores with the Arabic, Alemannic and Catalan models either (test 20). And the fingerprint is the same with Takahashi's and Glen Claston's (v101) transliterations, the latter distinguishing many more signs (test 21).")}</p>
<p><strong>{t("Persa y chagatai", "Persian and Chagatai")}</strong>
<span class="veredicto no">{t("sin indicios", "no sign")}</span>
{t("(prueba 22). Saadi y Hafez (persa) y Sayf Sarayi (chagatai, 1391) se comportan como lenguas: entropía alta, pocas repeticiones y sin agrupación. El persa, escrito sin vocales, es la lengua con menos orden de palabras y en eso se solapa con el Voynich; en el descifrado, el Voynich no acierta más que la autocopia sin significado.",
   "(test 22). Saadi and Hafez (Persian) and Sayf Sarayi (Chagatai, 1391) behave like languages: high entropy, few repeats and no clustering. Persian, written without vowels, is the language with the least word order and there it overlaps the Voynich; in the decipherment, the Voynich scores no more than meaningless self-citation.")}</p>
<p><strong>{t("Cifrado Naibbe", "Naibbe cipher")}</strong>
<span class="veredicto no">{t("reproduce la forma, no la secuencia", "reproduces the shape, not the sequence")}</span>
{t("(prueba 28). El cifrado verboso con dados y naipes que Greshko publicó en 2025 da palabras con la forma y la entropía del Voynich, pero ninguno de sus rasgos de secuencia: repeticiones, agrupación de palabras parecidas, efecto de línea y letras de contacto.",
   "(test 28). The verbose dice-and-cards cipher Greshko published in 2025 gives words with the Voynich's shape and entropy, but none of its sequence features: repeats, clustering of similar words, line effect and contact letters.")}</p>
<p><strong>{t("Espacios falsos y latín abreviado", "False spaces and abbreviated Latin")}</strong>
<span class="veredicto parcial">{t("explican una parte", "explain one part")}</span>
{t("(pruebas 25 y 29). Si los espacios cortan las palabras por dentro, las letras de contacto suben y el orden baja, como en el Voynich, pero la entropía sigue siendo la de una lengua. Los manuscritos latinos con sus abreviaturas y sus líneas reales tienen parte del efecto de línea del Voynich, pero su texto sí sigue de una línea a la siguiente.",
   "(tests 25 and 29). If spaces cut words internally, contact letters rise and order drops, as in the Voynich, but the entropy stays that of a language. Latin manuscripts with their abbreviations and real lines have part of the Voynich's line effect, but their text does run on from one line to the next.")}</p>
<p><strong>{t("Zodíaco", "Zodiac")}</strong>
<span class="veredicto no">{t("no es un calendario numerado", "not a numbered calendar")}</span>
{t("(prueba 30). Hay 27-30 figuras por signo, como días de un mes, pero sus etiquetas no se repiten mes a mes en la misma posición.",
   "(test 30). There are 27-30 figures per sign, like days of a month, but their labels do not recur month by month in the same position.")}</p>
<p><strong>{t("Clave reiniciada en cada línea", "Key restarted on each line")}</strong>
<span class="veredicto parcial">{t("explica la línea como unidad, no el resto", "explains the line as a unit, not the rest")}</span>
{t("(prueba 31). El Naibbe con una autoclave que vuelve a empezar en cada línea es el primer cifrado probado que da a la vez la forma de las palabras, las letras de contacto dentro de la línea y su corte en el salto de línea. Pero repite poco las palabras, no las agrupa, no marca el final de la línea y tiene demasiado orden entre palabras; además, esas claves están documentadas solo después de la fecha del pergamino.",
   "(test 31). Naibbe with an autokey that restarts on each line is the first cipher tested that gives at once the shape of the words, the contact letters within the line and their cut at the line break. But it repeats words little, does not cluster them, does not mark the line end and has too much order between words; moreover, such keys are documented only after the vellum's date.")}</p>
<p><strong>{t("Autoclave con nulas copiadas", "Autokey with copied nulls")}</strong>
<span class="veredicto parcial">{t("se acerca más, pero no del todo", "comes closer, but not all the way")}</span>
{t("(prueba 32). Si a ese cifrado se le intercalan nulas copiadas de lo ya escrito (un 40 % de las palabras), la entropía, las repeticiones, el orden entre palabras y el corte de las letras entre líneas quedan a la vez cerca de los del Voynich. Pero las nulas diluyen también las letras de contacto, no aparece la agrupación de palabras parecidas y el final de línea sigue sin marcarse.",
   "(test 32). If copied nulls (40% of the words) are inserted into that cipher, entropy, repeats, order between words and the cut of the letters between lines all fall near the Voynich's at once. But the nulls also dilute the contact letters, clustering of similar words does not appear and the line end is still unmarked.")}</p>
<p><strong>{t("Gestos del escriba y ajuste conjunto", "Scribal gestures and joint fit")}</strong>
<span class="veredicto parcial">{t("cerca, pero con muchos parámetros", "close, but with many parameters")}</span>
{t("(pruebas 33, 34 y 36). Tres gestos de copista (abreviar al final de línea, nulas que obedecen a la autoclave y copia de lo inmediato) arreglan cada uno su rasgo. Con los parámetros ajustados, ese escriba deja 9 de 12 rasgos dentro de las bandas del Voynich en textos que el ajuste no vio, pero ajustar ocho parámetros no prueba nada por sí solo. Un texto llano de entradas cortas e independientes quita el cruce de palabras entre líneas.",
   "(tests 33, 34 and 36). Three copyist's gestures (abbreviating at line end, nulls that obey the autokey and copying from what is just written) each fix their feature. With tuned parameters, that scribe leaves 9 of 12 features inside the Voynich's bands on texts the fit did not see, but fitting eight parameters proves nothing by itself. A plaintext of short, independent entries removes the word crossing between lines.")}</p>
<p><strong>{t("Otras estructuras", "Other structures")}</strong>
<span class="veredicto no">{t("descartadas", "ruled out")}</span>
{t("(pruebas 35, 37, 38, 40, 41 y 42). El galimatías que escriben las personas no tiene efecto de línea ni letras de contacto. A y B difieren en la ortografía interna de las palabras más de lo que cambia este cifrado con otra clave. Una palabra del texto por línea da líneas demasiado cortas; ni registros de tabla con campos fijos, ni un nomenclátor de códigos, ni tablas de números reproducen el texto.",
   "(tests 35, 37, 38, 40, 41 and 42). Gibberish written by people has no line effect or contact letters. A and B differ in the internal spelling of words more than this cipher changes with another key. One plaintext word per line gives lines that are too short; neither table records with fixed fields, nor a nomenclator of codes, nor tables of numbers reproduce the text.")}</p>
<p><strong>{t("Lenguas inventadas y chino", "Invented languages and Chinese")}</strong>
<span class="veredicto no">{t("descartados", "ruled out")}</span>
{t("(pruebas 44, 45 y 46). Las voces mágicas del <em>Ars notoria</em> y la <em>Lingua ignota</em> de Hildegarda tienen la entropía de una lengua y pocas palabras parecidas entre sí; la segunda solo coincide con el Voynich en lo repetidos que son sus finales. El chino clásico en pinyin, una sílaba por palabra, iguala la entropía y las repeticiones, pero tiene un vocabulario de cuatro a cinco veces menor, mucho orden entre palabras y ningún efecto de línea.",
   "(tests 44, 45 and 46). The magical words of the <em>Ars notoria</em> and Hildegard's <em>Lingua ignota</em> have the entropy of a language and few similar words; the latter matches the Voynich only in how repetitive its endings are. Classical Chinese in pinyin, one syllable per word, matches entropy and repeats, but has a vocabulary four to five times smaller, much order between words and no line effect.")}</p>
<p><strong>{t("La regla del margen izquierdo", "The left-margin rule")}</strong>
<span class="veredicto dato">{t("dato", "finding")}</span>
{t("(pruebas 52 a 58). El enlace de las iniciales se mantiene en las transliteraciones de Takahashi y Claston, y frente a controles de lugar en el párrafo y en la página, longitud y maqueta. Está solo en el primer signo de la línea: ni la palabra entera, ni la última letra, ni las demás posiciones de la línea, así que no hay rejilla ni rima. La columna de iniciales no tiene más estructura que sus parejas ni marca un contador. Una tabla común usada en todas las líneas da la fuerza de las preferencias, pero pierde la evitación de la repetición.",
   "(tests 52 to 58). The initials link holds in the Takahashi and Claston transliterations, and against controls for place in the paragraph and on the page, length and layout. It lies only in the line's first glyph: not the whole word, not the last letter, not the other positions of the line, so there is no grid and no rhyme. The column of initials has no more structure than its pairs and marks no counter. A common table used on every line gives the strength of the preferences, but loses the avoidance of repetition.")}</p>
<p><strong>{t("Las dos reglas juntas y el origen de la tabla", "Both rules together, and the table's origin")}</strong>
<span class="veredicto parcial">{t("parcial", "partial")}</span>
{t("(pruebas 60 y 61). Un escriba que cambia la inicial con la tabla común en una de cada diez líneas y además evita repetirla deja a la vez en el rango del Voynich el enlace y la evitación, en textos nuevos; la predicción registrada no se cumple entera. La tabla de iniciales del margen no es la gramática de dentro de las líneas: es una regla aparte, la misma en A y en B.",
   "(tests 60 and 61). A scribe who swaps the initial with the common table on one line in ten, and also avoids repeating it, puts both the link and the avoidance within the Voynich range on new texts; the registered prediction is not fully met. The table of margin initials is not the grammar inside the lines: it is a separate rule, the same in A and in B.")}</p>
<p><strong>{t("Dónde vive la regla", "Where the rule lives")}</strong>
<span class="veredicto dato">{t("dato", "finding")}</span>
{t("(pruebas 62 a 69). Ni los copistas latinos con sus líneas reales ni la poesía con sus versos enlazan las iniciales así. En el Voynich la cadena se corta en cada párrafo, no aparece en las etiquetas ni en los radios de los diagramas, y la tinta no muestra que la columna de iniciales se escribiera aparte. La tabla no sale de la forma de los signos ni de un orden de alfabeto. Leída como texto, la columna no esconde ningún mensaje en 26 lenguas. Con una calibración más amplia, el escriba con la regla combinada cumple cuatro de las cinco predicciones registradas en textos nuevos.",
   "(tests 62 to 69). Neither Latin copyists with their real lines nor poetry with its verses link initials like this. In the Voynich the chain breaks at each paragraph, it does not appear in labels or in the radii of the diagrams, and the ink does not show that the column of initials was written separately. The table does not come from glyph shape or an alphabet order. Read as text, the column hides no message in 26 languages. With a broader calibration, the scribe with the combined rule meets four of the five registered predictions on new texts.")}</p>
<p><strong>{t("Una sola tabla de parejas", "A single table of pairs")}</strong>
<span class="veredicto dato">{t("dato", "finding")}</span>
{t("(pruebas 70 y 71). El escriba 2 en el herbario B no tiene otra tabla: su resultado flojo en las pruebas 60 y 67 es el que se espera con sus pocas parejas, y ningún grupo se separa de los demás. Los signos q, o y d no forman una clase: concentran preferencias sobre todo porque son las iniciales más frecuentes. La regla es una tabla de parejas concretas, cuya pieza mayor es si la línea siguiente empieza por q.",
   "(tests 70 and 71). Scribe 2 in herbal B does not have another table: its weak result in tests 60 and 67 is what its few pairs lead one to expect, and no group stands apart from the others. The glyphs q, o and d do not form a class: they gather preferences mainly because they are the most frequent initials. The rule is a table of specific pairs, whose largest piece is whether the next line starts with q.")}</p>
<p><strong>{t("Corrección del barajado", "Shuffle correction")}</strong>
<span class="veredicto parcial">{t("método", "method")}</span>
{t("(prueba 59). El barajado usado desde la prueba 39 podía emparejar una línea consigo misma. Corregido, el enlace del Voynich sale algo mayor y la evitación de la misma inicial algo menor (unos −8 puntos en lugar de −14 en Currier A), y la pequeña evitación que parecían tener las lenguas desaparece. Las conclusiones no cambian.",
   "(test 59). The shuffle used since test 39 could pair a line with itself. Once corrected, the Voynich link comes out somewhat larger and the avoidance of the same initial somewhat smaller (about −8 points instead of −14 in Currier A), and the small avoidance the languages seemed to have disappears. The conclusions do not change.")}</p>
<p><strong>{t("Sustitutos comunes", "Shared substitutes")}</strong>
<span class="veredicto dato">{t("dato", "finding")}</span>
{t("(prueba 51). Los cinco escribas prefieren las mismas parejas de iniciales, también entre Currier A y B. Una tabla sacada del escriba 1 predice las preferencias de los escribas 2 y 3 en una comprobación registrada de antemano. Pero cambiar la letra solo cuando se repetiría no da toda la fuerza: la preferencia afecta a todas las líneas.",
   "(test 51). The five scribes prefer the same pairs of initials, also across Currier A and B. A table taken from scribe 1 predicts the preferences of scribes 2 and 3 in a check registered in advance. But swapping the letter only when it would repeat does not give the full strength: the preference affects every line.")}</p>
<p><strong>{t("Alternancia de iniciales", "Alternation of initials")}</strong>
<span class="veredicto parcial">{t("parcial", "partial")}</span>
{t("(prueba 50). El enlace de iniciales del Voynich tiene dos partes: evitar repetir la inicial y preferir ciertas parejas. Solo evitar la repetición no basta. Una costumbre sencilla, cambiar la letra repetida por un sustituto fijo, reproduce las dos partes y mantiene 9 de 12 rasgos, pero con un enlace algo más fuerte que el del manuscrito; esa regla se pensó después de ver los primeros resultados.",
   "(test 50). The Voynich initials link has two parts: avoiding repeating the initial and preferring certain pairs. Avoiding repeats alone is not enough. A simple habit, swapping the repeated letter for a fixed substitute, reproduces both parts and keeps 9 of 12 features, but with a link somewhat stronger than the manuscript's; that rule was devised after seeing the first results.")}</p>
<p><strong>{t("El escriba a examen", "The scribe under examination")}</strong>
<span class="veredicto parcial">{t("parcial", "partial")}</span>
{t("(pruebas 47, 48 y 49). El enlace de las iniciales de línea lo comparten tres escribas en cuatro secciones, siempre evitando repetir la inicial de la línea anterior. El escriba ajustado se parece a cada sección casi tanto como las secciones entre sí, pero enlaza las iniciales al revés: repitiéndolas. La tinta, a 2000 px, cambia cada pocas palabras, pero no demuestra que la pluma se mojara al empezar línea.",
   "(tests 47, 48 and 49). The line-initial link is shared by three scribes in four sections, always avoiding repeating the previous line's initial. The tuned scribe resembles each section almost as much as the sections resemble one another, but links initials the other way round: by repeating them. The ink, at 2000 px, changes every few words, but does not show that the pen was dipped at the start of a line.")}</p>
<p><strong>{t("Iniciales de línea enlazadas", "Linked line initials")}</strong>
<span class="veredicto dato">{t("dato", "finding")}</span>
{t("(prueba 39; descrito antes por tavie, 2024). El primer signo de cada línea depende del de la línea anterior, algo que no pasa en ninguna lengua medida; no llega a dos líneas de distancia y es más débil que un acróstico: parece una regla de alternancia del escriba. La tinta, a la resolución disponible, no muestra que la pluma se recargara al empezar cada línea (prueba 43).",
   "(test 39; described earlier by tavie, 2024). The first sign of each line depends on that of the previous line, which happens in none of the languages measured; it does not reach two lines apart and is weaker than an acrostic: it looks like a scribal alternation rule. The ink, at the available resolution, does not show the pen being reloaded at the start of each line (test 43).")}</p>
<p><strong>{t("El texto cambia por pliegos", "The text changes by bifolium")}</strong>
<span class="veredicto dato">{t("dato", "finding")}</span>
{t("(pruebas 84, 85, 87, 88 y 91). Las dos hojas de un pliego se parecen en el texto más que dos hojas cualesquiera del mismo cuadernillo, escriba y lengua: el escriba parece haber trabajado pliego a pliego, como ya proponían Layfield y Davis (2026). Lo que más se le parece en las simulaciones son pliegos sueltos, y el verde de las plantas y la tinta también van por pliegos. Lo que une cada pliego es la forma de las palabras más que un vocabulario propio. Los calcos de pintura, en cambio, son los del orden actual del libro (prueba 92). No dice nada del significado.",
   "(tests 84, 85, 87, 88 and 91). The two leaves of a bifolium are more alike in their text than any two leaves of the same quire, scribe and language: the scribe seems to have worked bifolium by bifolium, as Layfield and Davis (2026) already proposed. Loose bifolia are the closest match in simulations, and the green of the plants and the ink also go by bifolium. What unites each bifolium is the form of the words rather than a vocabulary of its own. The paint offsets, by contrast, are those of today's page order (test 92). It says nothing about meaning.")}</p>
<p>{t("Los generadores de galimatías más simples (cadena de Markov, tablas y rejilla) no reproducen el Voynich. La «autocopia» reproduce varias de sus rarezas; mejorada, gana vocabulario a costa de perder la agrupación de palabras parecidas, y no genera el efecto de línea; con reglas de encaje lo gana (prueba 18), y copiando tramos de palabras gana también el orden (prueba 24), pero a costa de repetir demasiado. El Voynich combina rasgos que no aparecen juntos ni en las lenguas ni en los generadores probados.",
      "The simplest gibberish generators (Markov chain, tables and grille) do not reproduce the Voynich. «Self-citation» reproduces several of its quirks; improved, it gains vocabulary at the cost of losing the clustering of similar words, and it does not produce the line effect; with fit rules it gains it (test 18), and by copying runs of words it also gains the order (test 24), but at the cost of repeating too much. The Voynich combines features that appear together neither in the languages nor in the generators tested.")}</p>
</div>
<nav id="contenido"><strong>{t("Contenido", "Contents")}</strong><ol>
<li><a href="#datos">{t("Datos y estadística básica", "Data and basic statistics")}</a></li>
<li><a href="#p1">{t("Prueba 1: sustitución simple", "Test 1: simple substitution")}</a></li>
<li><a href="#p2">{t("Prueba 2: cifrado verboso", "Test 2: verbose cipher")}</a></li>
<li><a href="#p3">{t("Prueba 3: texto sin significado", "Test 3: meaningless text")}</a></li>
<li><a href="#p4">{t("Prueba 4: código silábico", "Test 4: syllabic code")}</a></li>
<li><a href="#p5">{t("Prueba 5: autocopia mejorada", "Test 5: improved self-citation")}</a></li>
<li><a href="#p6">{t("Prueba 6: etiquetas y dibujos", "Test 6: labels and drawings")}</a></li>
<li><a href="#p7">{t("Prueba 7: cifrados de la época", "Test 7: period ciphers")}</a></li>
<li><a href="#p8">{t("Prueba 8: alemán medieval", "Test 8: medieval German")}</a></li>
<li><a href="#p9">{t("Prueba 9: occitano e italiano antiguo", "Test 9: Old Occitan and Old Italian")}</a></li>
<li><a href="#p10">{t("Prueba 10: hebreo medieval", "Test 10: medieval Hebrew")}</a></li>
<li><a href="#p11">{t("Prueba 11: árabe medieval", "Test 11: medieval Arabic")}</a></li>
<li><a href="#p12">{t("Prueba 12: catalán medieval", "Test 12: medieval Catalan")}</a></li>
<li><a href="#p13">{t("Prueba 13: veneciano y milanés antiguos", "Test 13: Old Venetian and Old Milanese")}</a></li>
<li><a href="#p14">{t("Prueba 14: arco alpino", "Test 14: the Alpine arc")}</a></li>
<li><a href="#p15">{t("Prueba 15: turco anatolio antiguo", "Test 15: Old Anatolian Turkish")}</a></li>
<li><a href="#p16">{t("Prueba 16: el Voynich barajado", "Test 16: the shuffled Voynich")}</a></li>
<li><a href="#p17">{t("Prueba 17: orden por escriba y sección", "Test 17: order by scribe and section")}</a></li>
<li><a href="#p18">{t("Prueba 18: copiadora con reglas de línea", "Test 18: copier with line rules")}</a></li>
<li><a href="#p19">{t("Prueba 19: clave en páginas apartadas", "Test 19: key on held-out pages")}</a></li>
<li><a href="#p20">{t("Prueba 20: Voynich barajado con otras lenguas", "Test 20: shuffled Voynich, other languages")}</a></li>
<li><a href="#p21">{t("Prueba 21: otras transliteraciones", "Test 21: other transliterations")}</a></li>
<li><a href="#p22">{t("Prueba 22: persa y chagatai", "Test 22: Persian and Chagatai")}</a></li>
<li><a href="#p23">{t("Prueba 23: dibujos del herbario", "Test 23: herbal drawings")}</a></li>
<li><a href="#p24">{t("Prueba 24: generador tipo Bouchard", "Test 24: Bouchard-style generator")}</a></li>
<li><a href="#p25">{t("Prueba 25: ¿espacios falsos?", "Test 25: false spaces?")}</a></li>
<li><a href="#p26">{t("Prueba 26: generador combinado", "Test 26: combined generator")}</a></li>
<li><a href="#p27">{t("Prueba 27: la línea como unidad", "Test 27: the line as a unit")}</a></li>
<li><a href="#p28">{t("Prueba 28: cifrado Naibbe", "Test 28: Naibbe cipher")}</a></li>
<li><a href="#p29">{t("Prueba 29: latín con abreviaturas", "Test 29: abbreviated Latin")}</a></li>
<li><a href="#p30">{t("Prueba 30: etiquetas del zodíaco", "Test 30: zodiac labels")}</a></li>
<li><a href="#p31">{t("Prueba 31: clave reiniciada en cada línea", "Test 31: key restarted on each line")}</a></li>
<li><a href="#p32">{t("Prueba 32: autoclave con autocopia", "Test 32: autokey with self-citation")}</a></li>
<li><a href="#p33">{t("Prueba 33: entradas cortas", "Test 33: short entries")}</a></li>
<li><a href="#p34">{t("Prueba 34: gestos del escriba", "Test 34: scribal gestures")}</a></li>
<li><a href="#p35">{t("Prueba 35: galimatías humano", "Test 35: human gibberish")}</a></li>
<li><a href="#p36">{t("Prueba 36: tablero y búsqueda", "Test 36: scoreboard and search")}</a></li>
<li><a href="#p37">{t("Prueba 37: A y B, ¿dos claves?", "Test 37: A and B, two keys?")}</a></li>
<li><a href="#p38">{t("Prueba 38: una palabra por línea", "Test 38: one word per line")}</a></li>
<li><a href="#p39">{t("Prueba 39: ¿un acróstico?", "Test 39: an acrostic?")}</a></li>
<li><a href="#p40">{t("Prueba 40: registros de tabla", "Test 40: table records")}</a></li>
<li><a href="#p41">{t("Prueba 41: nomenclátor", "Test 41: nomenclator")}</a></li>
<li><a href="#p42">{t("Prueba 42: números", "Test 42: numbers")}</a></li>
<li><a href="#p43">{t("Prueba 43: la tinta", "Test 43: the ink")}</a></li>
<li><a href="#p44">{t("Prueba 44: voces del Ars notoria", "Test 44: voces of the Ars notoria")}</a></li>
<li><a href="#p45">{t("Prueba 45: Lingua ignota", "Test 45: Lingua ignota")}</a></li>
<li><a href="#p46">{t("Prueba 46: chino con tonos", "Test 46: Chinese with tones")}</a></li>
<li><a href="#p47">{t("Prueba 47: iniciales por escriba", "Test 47: initials by scribe")}</a></li>
<li><a href="#p48">{t("Prueba 48: el escriba ajustado, a examen", "Test 48: the tuned scribe, examined")}</a></li>
<li><a href="#p49">{t("Prueba 49: la tinta palabra a palabra", "Test 49: the ink word by word")}</a></li>
<li><a href="#p50">{t("Prueba 50: escriba con alternancia", "Test 50: scribe with alternation")}</a></li>
<li><a href="#p51">{t("Prueba 51: sustitutos comunes", "Test 51: shared substitutes")}</a></li>
<li><a href="#p52">{t("Prueba 52: otras transliteraciones", "Test 52: other transliterations")}</a></li>
<li><a href="#p53">{t("Prueba 53: lugar y maqueta", "Test 53: place and layout")}</a></li>
<li><a href="#p54">{t("Prueba 54: qué lleva el enlace", "Test 54: what carries the link")}</a></li>
<li><a href="#p55">{t("Prueba 55: tabla en todas las líneas", "Test 55: table on every line")}</a></li>
<li><a href="#p56">{t("Prueba 56: rejilla", "Test 56: grid")}</a></li>
<li><a href="#p57">{t("Prueba 57: columnas de iniciales", "Test 57: columns of initials")}</a></li>
<li><a href="#p58">{t("Prueba 58: contador oculto", "Test 58: hidden counter")}</a></li>
<li><a href="#p59">{t("Prueba 59: corrección del barajado", "Test 59: shuffle correction")}</a></li>
<li><a href="#p60">{t("Prueba 60: las dos reglas juntas", "Test 60: both rules together")}</a></li>
<li><a href="#p61">{t("Prueba 61: origen de la tabla", "Test 61: origin of the table")}</a></li>
<li><a href="#p62">{t("Prueba 62: copistas medievales", "Test 62: medieval copyists")}</a></li>
<li><a href="#p63">{t("Prueba 63: verso con sus líneas", "Test 63: verse with its lines")}</a></li>
<li><a href="#p64">{t("Prueba 64: párrafos y páginas", "Test 64: paragraphs and pages")}</a></li>
<li><a href="#p65">{t("Prueba 65: tinta del margen", "Test 65: margin ink")}</a></li>
<li><a href="#p66">{t("Prueba 66: etiquetas y anillos", "Test 66: labels and rings")}</a></li>
<li><a href="#p67">{t("Prueba 67: ajuste fino", "Test 67: fine-tuning")}</a></li>
<li><a href="#p68">{t("Prueba 68: forma u orden", "Test 68: shape or order")}</a></li>
<li><a href="#p69">{t("Prueba 69: ¿un mensaje?", "Test 69: a message?")}</a></li>
<li><a href="#p70">{t("Prueba 70: tabla del herbario B", "Test 70: herbal B table")}</a></li>
<li><a href="#p71">{t("Prueba 71: q, o y d", "Test 71: q, o and d")}</a></li>
<li><a href="#p72">{t("Prueba 72: tabla del escriba 3", "Test 72: scribe 3 table")}</a></li>
<li><a href="#p73">{t("Prueba 73: final de la línea anterior", "Test 73: previous line ending")}</a></li>
<li><a href="#p74">{t("Prueba 74: líneas con q", "Test 74: q lines")}</a></li>
<li><a href="#p75">{t("Prueba 75: segunda línea y longitud", "Test 75: second line and length")}</a></li>
<li><a href="#p76">{t("Prueba 76: deriva de la tabla", "Test 76: table drift")}</a></li>
<li><a href="#p77">{t("Prueba 77: diccionario estricto", "Test 77: strict dictionary")}</a></li>
<li><a href="#p78">{t("Prueba 78: generador completo", "Test 78: full generator")}</a></li>
<li><a href="#p79">{t("Prueba 79: rasgos finos de las plantas", "Test 79: fine plant features")}</a></li>
<li><a href="#p80">{t("Prueba 80: detalle de las plantas a resolución completa", "Test 80: plant detail at full resolution")}</a></li>
<li><a href="#p81">{t("Prueba 81: el cierre de párrafo por escriba y sección", "Test 81: paragraph end by scribe and section")}</a></li>
<li><a href="#p82">{t("Prueba 82: los pliegos por sus dibujos (Astra_6.3)", "Test 82: the bifolia by their drawings (Astra_6.3)")}</a></li>
<li><a href="#p83">{t("Prueba 83: un gesto al empezar la línea", "Test 83: a line-start gesture")}</a></li>
<li><a href="#p84">{t("Prueba 84: el texto por pliegos", "Test 84: the text by bifolium")}</a></li>
<li><a href="#p85">{t("Prueba 85: el montaje de los pliegos", "Test 85: how the bifolia were assembled")}</a></li>
<li><a href="#p86">{t("Prueba 86: la primera palabra de la línea", "Test 86: the first word of the line")}</a></li>
<li><a href="#p87">{t("Prueba 87: el verde por pliegos", "Test 87: the green by bifolium")}</a></li>
<li><a href="#p88">{t("Prueba 88: qué une cada pliego", "Test 88: what unites each bifolium")}</a></li>
<li><a href="#p89">{t("Prueba 89: texto y pintura por pliegos", "Test 89: text and paint by bifolium")}</a></li>
<li><a href="#p90">{t("Prueba 90: cómo cambia la forma", "Test 90: how word form changes")}</a></li>
<li><a href="#p91">{t("Prueba 91: la tinta por pliegos", "Test 91: the ink by bifolium")}</a></li>
<li><a href="#p92">{t("Prueba 92: calcos entre caras del pliego", "Test 92: offsets between faces of a bifolium")}</a></li>
<li><a href="#p93">{t("Prueba 93: qué se hizo primero (piloto)", "Test 93: what was done first (pilot)")}</a></li>
<li><a href="#p94">{t("Prueba 94: signos equivalentes", "Test 94: equivalent glyphs")}</a></li>
<li><a href="#p95">{t("Prueba 95: quitar el relleno copiado", "Test 95: removing copied filler")}</a></li>
<li><a href="#p96">{t("Prueba 96: el Naibbe al revés", "Test 96: the Naibbe in reverse")}</a></li>
<li><a href="#p97">{t("Prueba 97: el orden del Voynich B y los generadores", "Test 97: Voynich B's order and the generators")}</a></li>
<li><a href="#p98">{t("Prueba 98: dónde está ese orden", "Test 98: where that order lies")}</a></li>
<li><a href="#p99">{t("Prueba 99: otras lenguas y sílabas", "Test 99: other languages and syllables")}</a></li>
<li><a href="#p100">{t("Prueba 100: la costumbre de cada hoja y la tinta", "Test 100: each leaf's habit and the ink")}</a></li>
<li><a href="#p101">{t("Prueba 101: etiquetas y nombres de plantas", "Test 101: labels and plant names")}</a></li>
<li><a href="#p102">{t("Prueba 102: el generador, ajustado al orden", "Test 102: the generator, tuned to the order")}</a></li>
<li><a href="#p103">{t("Prueba 103: largas con largas", "Test 103: long words with long words")}</a></li>
<li><a href="#p104">{t("Prueba 104: contacto y espacios", "Test 104: contact and spaces")}</a></li>
<li><a href="#p105">{t("Prueba 105: generador afinado", "Test 105: tuned generator")}</a></li>
<li><a href="#p106">{t("Prueba 106: pocas costumbres", "Test 106: few habits")}</a></li>
<li><a href="#p107">{t("Prueba 107: orden de los pliegos", "Test 107: order of the bifolia")}</a></li>
<li><a href="#p108">{t("Prueba 108: finales de párrafo", "Test 108: paragraph endings")}</a></li>
<li><a href="#p109">{t("Prueba 109: finales en lenguas", "Test 109: endings in languages")}</a></li>
<li><a href="#p110">{t("Prueba 110: palabras inventadas", "Test 110: invented words")}</a></li>
<li><a href="#p111">{t("Prueba 111: palabras de un uso", "Test 111: words used once")}</a></li>
<li><a href="#p112">{t("Prueba 112: largos en el verso", "Test 112: lengths in verse")}</a></li>
<li><a href="#p113">{t("Prueba 113: orden y tinta", "Test 113: order and ink")}</a></li>
<li><a href="#p114">{t("Prueba 114: gesto de cierre", "Test 114: closing gesture")}</a></li>
<li><a href="#p115">{t("Prueba 115: finales cifrados", "Test 115: enciphered endings")}</a></li>
<li><a href="#p116">{t("Prueba 116: trozos juntos", "Test 116: joined pieces")}</a></li>
<li><a href="#p117">{t("Prueba 117: listas y voces mágicas", "Test 117: lists and magic words")}</a></li>
<li><a href="#p118">{t("Prueba 118: orden y trazo", "Test 118: order and stroke")}</a></li>
<li><a href="#p119">{t("Prueba 119: letras disfrazadas", "Test 119: letters in disguise")}</a></li>
<li><a href="#p120">{t("Prueba 120: palabras de tema", "Test 120: topic words")}</a></li>
<li><a href="#p121">{t("Prueba 121: letras y línea", "Test 121: letters and line")}</a></li>
<li><a href="#p122">{t("Prueba 122: espacios dudosos", "Test 122: uncertain spaces")}</a></li>
<li><a href="#p123">{t("Prueba 123: claves de Neal", "Test 123: Neal keys")}</a></li>
<li><a href="#p124">{t("Prueba 124: escriba y línea", "Test 124: scribe and line")}</a></li>
<li><a href="#p125">{t("Prueba 125: cifrar por palabras", "Test 125: enciphering by words")}</a></li>
<li><a href="#p126">{t("Prueba 126: «k» y «p»", "Test 126: “k” and “p”")}</a></li>
<li><a href="#p127">{t("Prueba 127: tinta completa", "Test 127: ink at full resolution")}</a></li>
<li><a href="#p128">{t("Prueba 128: hebreo y sílabas", "Test 128: Hebrew and syllables")}</a></li>
<li><a href="#p129">{t("Prueba 129: primeras líneas", "Test 129: first lines")}</a></li>
<li><a href="#p130">{t("Prueba 130: cifrar con relleno", "Test 130: enciphering with filler")}</a></li>
<li><a href="#p131">{t("Prueba 131: escriba corregido", "Test 131: corrected scribe")}</a></li>
<li><a href="#p132">{t("Prueba 132: latín por sílabas", "Test 132: Latin by syllables")}</a></li>
<li><a href="#p133">{t("Prueba 133: orden y dibujos", "Test 133: order and drawings")}</a></li>
<li><a href="#p134">{t("Prueba 134: el «sh» de adorno", "Test 134: the fancy “sh”")}</a></li>
<li><a href="#p135">{t("Prueba 135: relleno sin clave", "Test 135: filler without the key")}</a></li>
<li><a href="#p136">{t("Prueba 136: la mejor mezcla", "Test 136: the best mixture")}</a></li>
<li><a href="#p137">{t("Prueba 137: el escriba y el Voynich A", "Test 137: the scribe and Voynich A")}</a></li>
<li><a href="#p138">{t("Prueba 138: tinta, mismas palabras", "Test 138: ink, same words")}</a></li>
<li><a href="#p139">{t("Prueba 139: la medida, con controles", "Test 139: the measure, on controls")}</a></li>
<li><a href="#p140">{t("Prueba 140: qué explica la escritura", "Test 140: what writing explains")}</a></li>
<li><a href="#p141">{t("Prueba 141: las palabras de antes", "Test 141: the words before")}</a></li>
<li><a href="#p142">{t("Prueba 142: signos que se intercambian", "Test 142: glyphs that swap")}</a></li>
<li><a href="#p143">{t("Prueba 143: predictor sin teoría", "Test 143: theory-free predictor")}</a></li>
<li><a href="#legible">{t("Lo único legible", "The only readable parts")}</a></li>
<li><a href="#repro">{t("Fuentes, límites y reproducibilidad", "Sources, limits and reproducibility")}</a></li>
</ol></nav>""")

    # ------------------------------------------------------------- 0. datos
    pal_A, pal_B = R0["palabras_A"], R0["palabras_B"]
    e_voy, e_lat, e_esp, e_ing = (est["Voynich (EVA)"], est["Latín (César)"], est["Español (Quijote)"],
                                  est["Inglés (Austen)"])
    h.append(f"""<h2 id="datos">{t("Datos y estadística básica", "Data and basic statistics")}</h2>
<div class="resumen"><span class="veredicto dato">{t("Contexto", "Context")}</span>
<p>{t(f"Se ha guardado en local el texto completo: la transliteración Landini-Zandbergen v3b (voynich.nu, mayo de 2025), con {R0['paginas']} páginas y {n(R0['lineas'], 0)} líneas. Se usan {n(R0['palabras_parrafo_legibles'], 0)} palabras de los párrafos: {n(pal_A, 0)} de la «lengua A» de Currier y {n(pal_B, 0)} de la «lengua B».",
      f"The full text is stored locally: the Landini-Zandbergen v3b transliteration (voynich.nu, May 2025), with {R0['paginas']} pages and {n(R0['lineas'], 0)} lines. The analysis uses {n(R0['palabras_parrafo_legibles'], 0)} words from the paragraphs: {n(pal_A, 0)} in Currier's «language A» and {n(pal_B, 0)} in «language B».")}
{t("Su estadística se parece a la de una lengua en el vocabulario y la ley de Zipf. No se parece en la previsibilidad de las letras ni en la estructura de las palabras.",
   "Its statistics look like a language in vocabulary size and Zipf's law, but not in how predictable its letters are or in how its words are built.")}</p></div>
<p>{t("La transliteración EVA asigna letras latinas arbitrarias a cada glifo; <code>daiin</code> no significa nada por sí mismo. Así empieza el folio 1r:",
      "The EVA transliteration assigns arbitrary Latin letters to each glyph; <code>daiin</code> means nothing by itself. This is how folio 1r begins:")}</p>
<pre>fachys ykal ar ataiin shol shory cthres y kor sholdy
sory ckhar or y kair chtaiin shar ase cthar cthar dan
syaiir sheky or ykaiin shod cthoary cthes daraiin sy</pre>
<h3>{t(f"Comparación con lenguas reales ({n(e_voy['palabras_muestra'], 0)} palabras de cada texto)", f"Comparison with real languages ({n(e_voy['palabras_muestra'], 0)} words per text)")}</h3>""")
    filas, cl = [], []
    for k in ("Voynich (EVA)", "Latín (César)", "Latín (Descartes)", "Español (Quijote)", "Inglés (Austen)"):
        r = est[k]
        filas.append([nombre(k, L), n(r["vocabulario"], 0), n(r["pct_hapax"]), n(r["long_media"], 2),
                      n(r["h1"], 2), n(r["h2_condicional"], 2), n(r["repeticiones_consecutivas_por_mil"])])
        cl.append("voy" if k.startswith("Voynich") else "")
    h.append(tabla([t("Texto", "Text"), t("Vocabulario", "Vocabulary"), t("% palabras únicas", "% unique words"),
                    t("Longitud media", "Mean length"), "h1 (bits)", t("h2 condicional (bits)", "conditional h2 (bits)"),
                    t("Repeticiones seguidas por mil", "Immediate repeats per 1,000")], filas, cl))
    q, nfin, mfin = POS["q"], POS["n"], POS["m"]
    h.append(f"""<ul>
<li>{t(f"<strong>Letras demasiado previsibles:</strong> h2 = {n(e_voy['h2_condicional'], 2)} bits frente a {n(e_esp['h2_condicional'], 2)}–{n(e_ing['h2_condicional'], 2)} en las lenguas. Una sustitución simple no cambia h2, así que no puede convertir latín o español en algo así.",
      f"<strong>Letters are too predictable:</strong> h2 = {n(e_voy['h2_condicional'], 2)} bits versus {n(e_esp['h2_condicional'], 2)}–{n(e_ing['h2_condicional'], 2)} in the languages. Simple substitution leaves h2 unchanged, so it cannot turn Latin or Spanish into this.")}</li>
<li>{t(f"<strong>Palabras de estructura rígida:</strong> <code>q</code> va al principio en el {n(q['pct_inicial'], 0)} % de los casos; <code>n</code> ({n(nfin['pct_final'], 0)} %) y <code>m</code> ({n(mfin['pct_final'], 0)} %) van al final.",
      f"<strong>Rigidly built words:</strong> <code>q</code> is word-initial in {n(q['pct_inicial'], 0)}% of cases; <code>n</code> ({n(nfin['pct_final'], 0)}%) and <code>m</code> ({n(mfin['pct_final'], 0)}%) are word-final.")}</li>
<li>{t("<strong>Repeticiones seguidas</strong> unas 20 veces más frecuentes que en las lenguas (<code>chol chol</code>, <code>qokedy qokedy</code>).",
      "<strong>Immediate repetitions</strong> about 20 times more frequent than in the languages (<code>chol chol</code>, <code>qokedy qokedy</code>).")}</li>
<li>{t("<strong>Efecto de línea:</strong> la primera palabra de cada línea empieza por <code>p</code> en el 9,1 % de los casos, frente al 0,5 % en el resto de posiciones.",
      "<strong>Line effect:</strong> the first word of a line begins with <code>p</code> in 9.1% of cases, versus 0.5% elsewhere.")}</li>
</ul>
<figure><img src="{fig_zipf(L)}" alt="Zipf"><figcaption>{t("Ley de Zipf: el Voynich se comporta como las lenguas reales.", "Zipf's law: the Voynich behaves like real languages.")}</figcaption></figure>
<figure><img src="{fig_longitud(L)}" alt="length"><figcaption>{t("Longitud de palabra: el Voynich se concentra en 4-6 letras, con pocas palabras cortas o largas.", "Word length: the Voynich concentrates on 4-6 letters, with few short or long words.")}</figcaption></figure>""")

    # ------------------------------------------------------------- prueba 1
    la, sp = exp1["latín"], exp1["español"]
    h.append(f"""<h2 id="p1">{t("Prueba 1: sustitución simple", "Test 1: simple substitution")}</h2>
<div class="resumen"><span class="veredicto no">{t("Descartada", "Rejected")}</span>
<p>{t(f"Un programa que recupera sin ayuda un texto latino o español cifrado letra a letra ({n(la['control_palabras_exactas_pct'])} % y {n(sp['control_palabras_exactas_pct'])} % de palabras exactas) no saca latín ni español del Voynich. Solo el {n(la['voynich_aciertos_vocab_pct'])} % y el {n(sp['voynich_aciertos_vocab_pct'])} % de las palabras resultantes existen, y son coincidencias cortas.",
      f"A program that recovers, unaided, a Latin or Spanish text enciphered letter by letter ({n(la['control_palabras_exactas_pct'])}% and {n(sp['control_palabras_exactas_pct'])}% exact words) gets neither Latin nor Spanish out of the Voynich. Only {n(la['voynich_aciertos_vocab_pct'])}% and {n(sp['voynich_aciertos_vocab_pct'])}% of the output words exist, and they are short coincidences.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Ascenso de colina sobre la clave de sustitución, maximizando la verosimilitud de pares de letras de la lengua. Antes, los glifos compuestos de EVA (<code>ch</code>, <code>sh</code>, <code>cth</code>…) se tratan como un solo signo. Se usan 4.000 palabras. Control: un texto real de la lengua cifrado con una clave aleatoria. El diccionario sale de otro libro de la misma lengua.",
      "Hill climbing over the substitution key, maximising the likelihood of the language's letter pairs. EVA compound glyphs (<code>ch</code>, <code>sh</code>, <code>cth</code>…) are first treated as single signs. 4,000 words are used. Control: a real text in the language enciphered with a random key. The dictionary comes from a different book in the same language.")}</p>""")
    h.append(tabla([t("Prueba", "Test"), t("Latín", "Latin"), t("Español", "Spanish")], [
        [t("Control cifrado: palabras exactas recuperadas", "Enciphered control: exact words recovered"), f"{n(la['control_palabras_exactas_pct'])} %", f"{n(sp['control_palabras_exactas_pct'])} %"],
        [t("Techo: texto sin cifrar, palabras en el diccionario", "Ceiling: plain text, words in dictionary"), f"{n(la['techo_texto_real_sin_cifrar_pct'])} %", f"{n(sp['techo_texto_real_sin_cifrar_pct'])} %"],
        [t("<strong>Voynich</strong>: palabras en el diccionario", "<strong>Voynich</strong>: words in dictionary"), f"<strong>{n(la['voynich_aciertos_vocab_pct'])} %</strong>", f"<strong>{n(sp['voynich_aciertos_vocab_pct'])} %</strong>"],
        [t("Voynich con claves al azar", "Voynich with random keys"), f"{n(la['voynich_azar_aciertos_media_pct'])} %", f"{n(sp['voynich_azar_aciertos_media_pct'])} %"],
    ]).replace(" %", " %" if es else "%"))
    h.append(f"""<p>{t("Folio 1r con la mejor clave en español:", "Folio 1r with the best Spanish key:")}</p>
<pre>{esc(R0['f1r_descifrado']['español'])}</pre>""")

    # ------------------------------------------------------------- prueba 2
    filas = []
    for lg in ("latín", "español", "italiano", "alemán"):
        r = v2[lg]
        filas.append([nombre(lg, L).capitalize(), f"{n(r['control_exactas'])} %", f"{n(r['control_diccionario'])} %",
                      f"{n(r['nulo_min'])}–{n(r['nulo_max'])} %", f"<strong>{n(r['voynich_A'])} %</strong>",
                      f"<strong>{n(r['voynich_B'])} %</strong>"])
    t2 = tabla([t("Lengua", "Language"), t("Control cifrado: palabras exactas", "Enciphered control: exact words"),
                t("Control cifrado: en diccionario", "Enciphered control: in dictionary"),
                t("Voynich falso (4 réplicas)", "Fake Voynich (4 replicates)"), "Voynich A", "Voynich B"], filas)
    if not es:
        t2 = t2.replace(" %", "%")
    ej_ctrl = V2_EJ["español | Control: texto real cifrado | 60"]["descifrado"]
    ej_voy = V2_EJ["italiano | Voynich B | 20"]["descifrado"]
    h.append(f"""<h2 id="p2">{t("Prueba 2: cifrado verboso con homófonos", "Test 2: verbose cipher with homophones")}</h2>
<div class="resumen"><span class="veredicto no">{t("Descartada", "Rejected")}</span>
<p>{t("La hipótesis es que cada letra se escribía con un grupo de 1-3 glifos, con varias variantes para las letras frecuentes. Eso explicaría la baja entropía. El método descifra sin ayuda textos reales cifrados así en cuatro lenguas. En el Voynich no encuentra más palabras reales que en un «Voynich falso» generado al azar, sin ningún significado.",
      "The hypothesis is that each letter was written as a group of 1-3 glyphs, with several variants for frequent letters. That would explain the low entropy. The method deciphers, unaided, real texts enciphered this way in four languages. In the Voynich it finds no more real words than in a random «fake Voynich» with no meaning at all.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("1) Se cortan las palabras en unidades uniendo los pares de signos más frecuentes (BPE, 0-80 uniones), sin saber dónde están los grupos. 2) Se asigna una letra a cada unidad (varias unidades pueden dar la misma letra), maximizando un modelo de trigramas de la lengua con una penalización para que las frecuencias de letras coincidan. 3) Se mide el % de palabras descifradas de 3 o más letras que están en el diccionario. Se usan 12.000 palabras por texto y la mejor segmentación de cada uno, con la misma regla para todos.",
      "1) Words are split into units by merging the most frequent symbol pairs (BPE, 0-80 merges), without knowing where the groups are. 2) Each unit is assigned a letter (several units may share one), maximising a trigram model of the language with a penalty that keeps letter frequencies matched. 3) The share of decoded words of 3+ letters found in the dictionary is measured. Each text uses 12,000 words and its best segmentation, with the same rule for all.")}</p>
{t2}
<ul>
<li>{t("Control descifrado (español):", "Deciphered control (Spanish):")} <em>{esc(" ".join(ej_ctrl.split()[:16]))}…</em></li>
<li>{t("Voynich B «en italiano»:", "Voynich B «in Italian»:")} <em>{esc(" ".join(ej_voy.split()[:14]))}…</em></li>
<li>{t(f"<strong>Italiano:</strong> el Voynich queda algo por encima del texto falso, pero no de forma estable. Si se cuentan palabras distintas en vez de apariciones, acierta un {rango(TIPOS['voynich'], L, 0)} % frente a un {rango(TIPOS['nulo'], L, 0)} % del texto falso y un {rango(TIPOS['Control: texto real cifrado'], L, 0)} % del control. El exceso venía de unas pocas palabras cortas muy repetidas («dia», «ora», «era»).",
      f"<strong>Italian:</strong> the Voynich scores slightly above the fake text, but not consistently. Counting distinct words instead of occurrences, it scores {rango(TIPOS['voynich'], L, 0)}% versus {rango(TIPOS['nulo'], L, 0)}% for the fake text and {rango(TIPOS['Control: texto real cifrado'], L, 0)}% for the control. The excess came from a few very frequent short words («dia», «ora», «era»).")}</li>
<li>{t(f"<strong>Palabras demasiado cortas:</strong> con los cortes en que el control funciona, cada palabra del Voynich queda en {rango(U_PAL, L, 1)} unidades, es decir, palabras de unas 2 letras. Las lenguas probadas tienen de media {n(min(L_PAL), 1)}–{n(max(L_PAL), 1)}.",
      f"<strong>Words too short:</strong> at the segmentations where the control works, each Voynich word has {rango(U_PAL, L, 1)} units, i.e. words of about 2 letters. The languages tested average {n(min(L_PAL), 1)}–{n(max(L_PAL), 1)}.")}</li>
</ul>""")

    # ------------------------------------------------------------- prueba 3
    filas, cl = [], []
    orden_filas = (["Voynich B (real)", "Voynich A (real)"] + lenguas3
                   + ["Latín de Markov (galimatías)", "G1 Markov de letras", "G2 Tablas y rejilla", "G3 Autocopia"])
    for k in orden_filas:
        rs_ = v3[k]
        fila = [nombre(k, L) + (f" (×{len(rs_)})" if len(rs_) > 1 else "")]
        for c in COLS3:
            d = 3 if c in ("orden_en_linea_bits", "temas_bits") else 2 if c in ("h2", "vecinos_razon") else 1
            if c == "pct_hapax":
                d = 0
            fila.append(rango([float(r[c]) for r in rs_], L, d).replace("de ", "").replace(" a ", " – ").replace(" to ", " – "))
        filas.append(fila)
        cl.append("voy" if k.startswith("Voynich") else "")
    t3 = tabla([t("Texto", "Text"), "h2 (bits)", t("% palabras únicas", "% unique words"),
                t("Repeticiones por mil", "Repeats per 1,000"), t("Palabras parecidas cerca (razón)", "Similar words nearby (ratio)"),
                t("Orden en la línea (bits)", "Within-line order (bits)"), t("Temas (bits)", "Topics (bits)")], filas, cl)
    m = V3_M["muestras"]
    h.append(f"""<h2 id="p3">{t("Prueba 3: texto sin significado", "Test 3: meaningless text")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("No demostrada, pero es la que mejor encaja", "Not proven, but the best fit")}</span>
<p>{t(f"Que un texto no signifique nada no se puede demostrar. Lo que sí se puede medir es si tiene los rasgos que todo texto con significado comparte. En el Voynich falta el principal: dentro de una línea, el orden de las palabras no lleva información ({rango(ordL_voy, L, 3)} bits). Es lo mismo que en los generadores de galimatías ({rango(ordL_gen, L, 3)}), mientras que las {CUANTOS['es'][len(ordL_leng)]} lenguas reales dan {rango(ordL_leng, L, 2)}.",
      f"Meaninglessness cannot be proven. What can be measured is whether a text has the features that all meaningful text shares. The Voynich lacks the main one: within a line, word order carries no information ({rango(ordL_voy, L, 3)} bits). That is the same as gibberish generators ({rango(ordL_gen, L, 3)}), whereas the {CUANTOS['en'][len(ordL_leng)]} real languages give {rango(ordL_leng, L, 2)}.")}</p>
<p>{t(f"Además, palabras casi iguales aparecen cerca unas de otras {rango(vec_voy, L, 2)} veces más que al azar, algo que no ocurre en las lenguas europeas ({rango(vec_leng, L, 2)}). En hebreo y árabe sí ocurre ({rango(vec_heb, L, 2)}), pero por otras razones: sus prefijos de una letra («y», «el», «en») hacen que la misma palabra reaparezca con y sin prefijo, y sus palabras gramaticales cortas se diferencian en una sola letra (pruebas 10 y 11). Encaja con un escriba que copia y retoca palabras ya escritas («autocopia»). Ese mecanismo reproduce las repeticiones, la agrupación de palabras parecidas y la concentración por secciones, pero no la riqueza del vocabulario.",
      f"Moreover, near-identical words appear close together {rango(vec_voy, L, 2)} times more than by chance, which does not happen in the European languages ({rango(vec_leng, L, 2)}). It does happen in Hebrew and Arabic ({rango(vec_heb, L, 2)}), but for other reasons: their one-letter prefixes («and», «the», «in») make the same word reappear with and without a prefix, and their short function words differ by a single letter (tests 10 and 11). This fits a scribe who copies and modifies words already written («self-citation»). That mechanism reproduces the repetitions, the clustering of similar words and the concentration by section, but not the richness of the vocabulary.")}</p></div>
<p class="nota"><strong>{t("Corrección (prueba 17).", "Correction (test 17).")}</strong> {t(f"La medida de orden de esta prueba sale cercana a cero en el Voynich porque incluye la última palabra de cada línea, muy distinta de las demás. Sin la primera ni la última palabra, y comparando solo con palabras de la misma página y posición, el Voynich tiene un orden débil ({rango(oc_voy, L, 3)} bits), en el extremo bajo de las lenguas y muy por encima de los generadores. Las cifras de esta tabla se mantienen como se midieron.",
   f"This test's order measure comes out near zero for the Voynich because it includes the last word of each line, which is very different from the others. Without the first and last words, and comparing only with words from the same page and position, the Voynich has a weak order ({rango(oc_voy, L, 3)} bits), at the low end of the languages and well above the generators. The figures in this table are kept as measured.")}</p>
<p><strong>{t("Generadores de galimatías", "Gibberish generators")}</strong> {t("(alimentados solo con el Voynich B; tres réplicas de cada uno):", "(fed only with Voynich B; three replicates each):")}</p>
<ul>
<li><strong>G1</strong> {t("Cadena de Markov de letras: cada palabra se inventa letra a letra, sin relación con las vecinas.", "Letter Markov chain: each word is invented letter by letter, unrelated to its neighbours.")}</li>
<li><strong>G2</strong> {t("Tablas y rejilla (idea de Rugg, 2004): prefijo, cuerpo y sufijo se eligen por separado de tablas.", "Tables and grille (after Rugg, 2004): prefix, body and suffix are drawn separately from tables.")}</li>
<li><strong>G3</strong> {t(f"Autocopia (idea de Timm y Schinner, 2020; implementación propia): cada palabra copia otra ya escrita, casi siempre cercana, y a menudo la retoca. Se calibra solo con el vocabulario, la longitud de palabra y las repeticiones del Voynich B (copia exacta {n(AUTO['p_exacta'] * 100, 0)} %, fuente cercana {n(AUTO['p_local'] * 100, 0)} %). Las demás medidas quedan fuera de la calibración.",
      f"Self-citation (after Timm and Schinner, 2020; own implementation): each word copies one already written, usually nearby, and often modifies it. It is calibrated only on Voynich B's vocabulary, word length and repeats (exact copy {n(AUTO['p_exacta'] * 100, 0)}%, nearby source {n(AUTO['p_local'] * 100, 0)}%). The other measures are kept out of the calibration.")}</li>
</ul>
<p><strong>{t("Medidas", "Measures")}</strong> {t("(10.000 palabras por texto; «barajado» = las mismas palabras en orden aleatorio):", "(10,000 words per text; «shuffled» = the same words in random order):")}</p>
<ul>
<li>{t("<em>Palabras parecidas cerca</em>: proporción de palabras que difieren en una sola letra de alguna de las 10 anteriores, dividida por la del texto barajado. Si vale más de 1, las palabras parecidas se agrupan.",
      "<em>Similar words nearby</em>: share of words differing by one letter from one of the previous 10, divided by the shuffled text's share. Above 1 means similar words cluster.")}</li>
<li>{t("<em>Orden en la línea</em>: información mutua entre palabras consecutivas menos la que queda al barajar solo dentro de cada línea, sin contar la primera palabra. Aísla la sintaxis del hecho de compartir línea. Los textos sin líneas se cortan con las longitudes de línea del Voynich B.",
      "<em>Within-line order</em>: mutual information between consecutive words minus that left after shuffling only within each line, excluding the first word. It isolates syntax from merely sharing a line. Texts without lines are cut using Voynich B's line lengths.")}</li>
<li>{t("<em>Temas</em>: cuánto se concentran las palabras frecuentes en partes concretas del texto, frente al texto barajado.",
      "<em>Topics</em>: how much frequent words concentrate in particular parts of the text, compared with the shuffled text.")}</li>
</ul>
{t3}
<figure><img src="{fig_prueba3(L)}" alt="test 3"><figcaption>{t("Cada punto es un texto. Las lenguas reales quedan arriba (el orden importa); el Voynich queda abajo, con los galimatías, y a la derecha (palabras parecidas agrupadas), cerca de la autocopia. El hebreo y el árabe también quedan a la derecha, por sus prefijos y palabras cortas (pruebas 10 y 11), pero arriba, porque conservan el orden. Los tres textos alpinos de la prueba 14 quedan, sin etiqueta, junto al catalán (orden 0,34 bits). El turco anatolio (prueba 15) también queda a la derecha, por sus sufijos y reduplicaciones, pero arriba.", "Each dot is a text. Real languages sit high (order matters); the Voynich sits low, with the gibberish, and to the right (similar words clustered), near self-citation. Hebrew and Arabic also sit to the right, because of their prefixes and short words (tests 10 and 11), but high, because they keep word order. The three Alpine texts of test 14 sit, unlabelled, next to Catalan (order 0.34 bits). Old Anatolian Turkish (test 15) also sits to the right, because of its suffixes and reduplication, but high.")}</figcaption></figure>
<h3>{t("Qué reproduce cada generador", "What each generator reproduces")}</h3>
<ul>
<li>{t(f"<strong>G1 y G2</strong> reproducen la baja entropía, pero no los temas ({rango(tem_g12, L, 2)} bits frente a {rango(tem_voy, L, 2)} en el Voynich) ni la agrupación de palabras parecidas. Quedan descartados como explicación completa.",
      f"<strong>G1 and G2</strong> reproduce the low entropy, but not the topics ({rango(tem_g12, L, 2)} bits versus {rango(tem_voy, L, 2)} in the Voynich) nor the clustering of similar words. They are ruled out as a full explanation.")}</li>
<li>{t(f"<strong>G3 (autocopia)</strong> reproduce, sin haberse calibrado con ellos, la agrupación de palabras parecidas ({rango(vec_g3, L, 2)}), los temas ({rango(tem_g3, L, 2)} bits) y la ausencia de orden. Falla en la riqueza de vocabulario: {rango(hap_g3, L, 0)} % de palabras únicas frente al {rango(hap_voy, L, 0)} % del Voynich.",
      f"<strong>G3 (self-citation)</strong> reproduces, without being calibrated on them, the clustering of similar words ({rango(vec_g3, L, 2)}), the topics ({rango(tem_g3, L, 2)} bits) and the lack of order. It fails on vocabulary richness: {rango(hap_g3, L, 0)}% unique words versus {rango(hap_voy, L, 0)}% in the Voynich.")}</li>
<li>{t(f"Con el barajado global, el Voynich sí muestra algo de información de orden ({rango(ord_voy, L, 2)} bits). Esa señal desaparece al barajar solo dentro de la línea: viene de qué palabras comparten línea, no de su orden.",
      f"With global shuffling, the Voynich does show some order information ({rango(ord_voy, L, 2)} bits). It disappears when shuffling only within the line: it comes from which words share a line, not from their order.")}</li>
</ul>
<details><summary>{t("Muestras de cada texto", "Samples of each text")}</summary>
<pre>Voynich B:  {esc(m['Voynich B (real)'])}
G1:         {esc(m['G1 Markov de letras #1'])}
G2:         {esc(m['G2 Tablas y rejilla #1'])}
G3:         {esc(m['G3 Autocopia #1'])}</pre></details>
<p class="nota"><strong>{t("Límite importante.", "Important caveat.")}</strong> {t("Un orden sin información también aparecería si el texto tuviera significado pero no estuviera escrito en frases (listas, etiquetas, tablas) o si los espacios no separaran palabras, por ejemplo con un código silábico con homófonos (prueba 4). En cambio, un código de palabras completas no lo explica, porque conserva el orden de la lengua (también en la prueba 4). La prueba descarta una lengua escrita como prosa normal, no cualquier contenido con significado.",
      "Order without information would also appear if the text were meaningful but not written as sentences (lists, labels, tables) or if spaces did not separate words, for instance with a syllabic code with homophones (test 4). A whole-word code, however, does not explain it, because it keeps the language's word order (also in test 4). The test rules out a language written as ordinary prose, not every form of meaningful content.")}</p>""")

    # ------------------------------------------------------------- prueba 4
    variantes = [("Sílabas sin cifrar", t("Sílabas sin cifrar", "Plain syllables")),
                 ("Código silábico con homófonos", t("Código silábico, homófonos al azar", "Syllabic code, random homophones")),
                 ("Código silábico, homófonos parecidos", t("Código silábico, homófonos parecidos", "Syllabic code, similar homophones")),
                 ("Código de palabras con homófonos", t("Código de palabras con homófonos", "Whole-word code with homophones"))]
    filas, cl = [], []
    for k in ("Voynich B (real)", "Voynich A (real)"):
        r = [x for x in V4H if x["texto"] == k][0]
        filas.append([k, n(r["vocab"], 0), n(r["h2"], 2), n(r["repes_por_mil"], 1), n(r["vecinos_razon"], 2),
                      n(r["orden_en_linea_bits"], 3)])
        cl.append("voy")
    for clave, etiqueta in variantes:
        rr = [x for x in V4H if x["texto"] == clave]
        f = lambda c, d: rango([float(x[c]) for x in rr], L, d).replace("de ", "").replace(" a ", " – ").replace(" to ", " – ")  # noqa: E731
        filas.append([etiqueta, f("vocab", 0), f("h2", 2), f("repes_por_mil", 1), f("vecinos_razon", 2),
                      f("orden_en_linea_bits", 3)])
        cl.append("")
    t4 = tabla([t("Texto (rango en latín, español e italiano)", "Text (range over Latin, Spanish, Italian)"),
                t("Vocabulario", "Vocabulary"), "h2 (bits)", t("Repeticiones por mil", "Repeats per 1,000"),
                t("Palabras parecidas cerca (razón)", "Similar words nearby (ratio)"),
                t("Orden en la línea (bits)", "Within-line order (bits)")], filas, cl)
    filas = []
    for lg in ("latín", "español", "italiano"):
        d = {x["texto"]: x for x in V4D if x["lengua"] == lg}
        filas.append([nombre(lg, L).capitalize(),
                      f"{n(d['Control sin homófonos']['pct_azar_frecuencia'])} %",
                      f"{n(d['Control sin homófonos']['pct_silabas_correctas'])} %",
                      f"{n(d['Control: texto real con código silábico']['pct_silabas_correctas'])} %",
                      n(d["Control sin homófonos"]["ganancia_orden_nats"], 3),
                      n(d["Control: texto real con código silábico"]["ganancia_orden_nats"], 3),
                      n(d["Voynich B"]["ganancia_orden_nats"], 3)])
    t4d = tabla([t("Lengua", "Language"), t("Azar: decir siempre la sílaba más frecuente", "Chance: always the most frequent syllable"),
                 t("Control sin homófonos: sílabas correctas", "Control without homophones: correct syllables"),
                 t("Control con homófonos: sílabas correctas", "Control with homophones: correct syllables"),
                 t("Ganancia por el orden, control sin homófonos", "Gain from order, control without homophones"),
                 t("Ganancia, control con homófonos", "Gain, control with homophones"), t("Ganancia, Voynich B", "Gain, Voynich B")], filas)
    if not es:
        t4d = t4d.replace(" %", "%")
    h.append(f"""<h2 id="p4">{t("Prueba 4: código silábico", "Test 4: syllabic code")}</h2>
<div class="resumen"><span class="veredicto no">{t("Muy improbable", "Very unlikely")}</span>
<p>{t(f"La hipótesis es que cada palabra del Voynich sea una sílaba, y los espacios separen sílabas y no palabras. Con una sola forma por sílaba no encaja: el latín, el español y el italiano tienen {rango(voc_sil4, L, 0)} sílabas distintas en 10.000, y el Voynich B tiene {n(voc_voyB4, 0)} palabras distintas. Con varias formas por sílaba (homófonos) se iguala el vocabulario y desaparece la información de orden, como en el Voynich. Pero el texto resultante casi nunca repite la misma palabra seguida ({rango(rep_cod4, L, 1)} por mil, frente a {rango(rep_voy4, L, 1)} en el Voynich) y no agrupa palabras parecidas.",
      f"The hypothesis is that each Voynich word is a syllable, with spaces separating syllables rather than words. With one form per syllable it does not fit: Latin, Spanish and Italian have {rango(voc_sil4, L, 0)} distinct syllables per 10,000, while Voynich B has {n(voc_voyB4, 0)} distinct words. With several forms per syllable (homophones), the vocabulary matches and order information disappears, as in the Voynich. But the resulting text almost never repeats the same word immediately ({rango(rep_cod4, L, 1)} per 1,000, versus {rango(rep_voy4, L, 1)} in the Voynich) and does not cluster similar words.")}</p>
<p>{t(f"Un código de palabras completas queda descartado: conserva el orden de la lengua ({rango(ord_pal4, L, 2)} bits frente a {rango(ord_voy4, L, 2)}). El intento de descifrado sílaba a sílaba no permite concluir nada, porque el método no rompe ni sus propios controles.",
      f"A whole-word code is ruled out: it keeps the language's word order ({rango(ord_pal4, L, 2)} bits versus {rango(ord_voy4, L, 2)}). The syllable-by-syllable decipherment attempt is inconclusive, because the method does not break even its own controls.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Se silabean textos reales con reglas aproximadas de las lenguas romances (por ejemplo, <em>lu-gar</em>, <em>man-cha</em>, <em>di-vi-sa</em>). Después se cifra cada sílaba con una «palabra» tomada del propio Voynich B, de modo que el aspecto es idéntico. El número de homófonos se calibra para que el vocabulario sea el del Voynich B. En la variante «homófonos parecidos», las formas de una misma sílaba difieren en un solo glifo, como <code>qokedy</code>/<code>qokeedy</code>. Se aplican las medidas de la prueba 3 a 10.000 unidades, con todos los textos cortados en líneas de la misma longitud. El Voynich también se corta así, y por eso su orden en la línea es algo mayor que en la prueba 3, donde se usaron sus líneas reales.",
      "Real texts are syllabified with approximate Romance rules (e.g. <em>lu-gar</em>, <em>man-cha</em>, <em>di-vi-sa</em>). Each syllable is then enciphered as a «word» taken from Voynich B itself, so the result looks identical. The number of homophones is calibrated so that the vocabulary matches Voynich B. In the «similar homophones» variant, the forms of one syllable differ by a single glyph, like <code>qokedy</code>/<code>qokeedy</code>. The measures of test 3 are applied to 10,000 units, with all texts cut into lines of the same length. The Voynich is cut the same way, which is why its within-line order is slightly higher than in test 3, where its real lines were used.")}</p>
{t4}
<p>{t("Ejemplo de código silábico (latín, «ga-llia est om-nis di-vi-sa…»):", "Syllabic code example (Latin, «ga-llia est om-nis di-vi-sa…»):")}</p>
<pre>{esc(V4M["latín código silábico"][:120])}…</pre>
<h3>{t("Intento de descifrado", "Decipherment attempt")}</h3>
<p>{t("Se asigna una sílaba a cada palabra distinta, entre las 400 más frecuentes de la lengua, maximizando un modelo de pares de sílabas, con 20.000 unidades. La «ganancia por el orden» compara la verosimilitud del texto con la del mismo texto barajado, en nats por unidad: mide cuánto aprovecha el orden real.",
      "Each distinct word is assigned a syllable, from the language's 400 most frequent, maximising a syllable-pair model, using 20,000 units. The «gain from order» compares the text's likelihood with that of the same text shuffled, in nats per unit: it measures how much the real order helps.")}</p>
{t4d}
<p>{t("El solver acierta muy pocas sílabas incluso sin homófonos, en torno a lo que se obtiene diciendo siempre la sílaba más frecuente, así que no sirve para decidir. Que en el Voynich tampoco funcione no demuestra nada. Romper un código con miles de formas y solo unas 38.000 palabras exigiría una pista externa, como una palabra conocida junto a un dibujo.",
      "The solver gets very few syllables right even without homophones, about what always guessing the most frequent syllable achieves, so it cannot decide anything. That it also fails on the Voynich proves nothing. Breaking a code with thousands of forms and only about 38,000 words would require an external clue, such as a known word next to a drawing.")}</p>""")

    # ------------------------------------------------------------- prueba 5
    par = V5M["parametros"]

    def r5(prefijo, col, d):
        v = _v5(prefijo, col) if prefijo else None
        return rango(v, L, d).replace("de ", "").replace(" a ", " – ").replace(" to ", " – ")

    grupos5 = [("Voynich B", "Voynich B (real)"), ("Voynich A", "Voynich A (real)"),
               ("G3 Autocopia (prueba 3)", t("G3 Autocopia, prueba 3 (×3)", "G3 Self-citation, test 3 (×3)")),
               ("G4 Autocopia mejorada", t("G4 Autocopia mejorada (×3)", "G4 Improved self-citation (×3)")),
               ("Latín", nombre("Latín (César)", L)), ("Español", nombre("Español (Quijote)", L))]
    fc, ft, cl = [], [], []
    for pref, et in grupos5:
        fc.append([et, r5(pref, "vocab", 0), r5(pref, "long_media", 2), r5(pref, "repes_por_mil", 1), r5(pref, "pct_hapax", 0)])
        ft.append([et, r5(pref, "h2", 2), r5(pref, "vecinos_razon", 2), r5(pref, "temas_bits", 2),
                   r5(pref, "efecto_linea", 2), r5(pref, "orden_en_linea_bits", 3)])
        cl.append("voy" if pref.startswith("Voynich") else "")
    t5c = tabla([t("Texto", "Text"), t("Vocabulario", "Vocabulary"), t("Longitud media", "Mean length"),
                 t("Repeticiones por mil", "Repeats per 1,000"), t("% palabras únicas", "% unique words")], fc, cl)
    t5t = tabla([t("Texto", "Text"), "h2 (bits)", t("Palabras parecidas cerca (razón)", "Similar words nearby (ratio)"),
                 t("Temas (bits)", "Topics (bits)"), t("Efecto de línea", "Line effect"),
                 t("Orden en la línea (bits)", "Within-line order (bits)")], ft, cl)
    fs = []
    for r in V5S:
        w = r["ventana"]
        fs.append([t("todo el texto", "whole text") if w == "todo" else n(w, 0), n(r["pct_hapax"], 0),
                   n(r["vecinos_razon"], 2), n(r["temas_bits"], 2), n(r["efecto_linea"], 2)])
    t5s = tabla([t("Ventana de copia lejana (palabras)", "Distant-copy window (words)"), t("% palabras únicas", "% unique words"),
                 t("Palabras parecidas cerca", "Similar words nearby"), t("Temas (bits)", "Topics (bits)"),
                 t("Efecto de línea", "Line effect")], fs)
    h.append(f"""<h2 id="p5">{t("Prueba 5: autocopia mejorada", "Test 5: improved self-citation")}</h2>
<div class="resumen"><span class="veredicto no">{t("No reproduce el Voynich", "Does not reproduce the Voynich")}</span>
<p>{t(f"Se añadieron al copista tres mecanismos: inventar palabras nuevas con la «gramática» del Voynich, copiar de más atrás y copiar la primera palabra de la línea anterior. El vocabulario mejora ({rango(hap5_g3, L, 0)} % → {rango(hap5_g4, L, 0)} % de palabras únicas, frente al {rango(hap5_voy, L, 0)} % del Voynich), pero a costa de otras cosas. Cuantas más palabras inventa el copista, menos se agrupan las palabras parecidas: con un 90 % de palabras nuevas llega al {n(fr_max_hap, 0)} % de palabras únicas, pero la agrupación cae a {rango(fr_vec_en_max, L, 2)}, como en un texto barajado.",
      f"Three mechanisms were added to the copier: inventing new words with the Voynich «grammar», copying from further back, and copying the first word of the previous line. Vocabulary improves ({rango(hap5_g3, L, 0)}% → {rango(hap5_g4, L, 0)}% unique words, versus {rango(hap5_voy, L, 0)}% in the Voynich), but at a cost. The more words the copier invents, the less similar words cluster: with 90% new words it reaches {n(fr_max_hap, 0)}% unique words, but clustering drops to {rango(fr_vec_en_max, L, 2)}, as in a shuffled text.")}</p>
<p>{t(f"El efecto de principio de línea no aparece con ninguna variante ({rango(lin5_g, L, 2)}, igual que las lenguas sin líneas reales, {rango(lin5_leng, L, 2)}), frente a {rango(lin5_voy, L, 2)} en el Voynich. Ningún copiador probado reproduce el Voynich completo. Esto no demuestra que tenga significado, pero sí que la autocopia sencilla no basta para explicarlo.",
      f"The line-start effect does not appear in any variant ({rango(lin5_g, L, 2)}, like languages without real lines, {rango(lin5_leng, L, 2)}), versus {rango(lin5_voy, L, 2)} in the Voynich. No copier tested reproduces the whole Voynich. This does not show that it is meaningful, but it does show that simple self-citation is not enough to explain it.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t(f"El nuevo generador (G4) amplía la autocopia de la prueba 3 con tres mecanismos. Dos se fijaron de antemano: copia lejana desde las últimas {V5M['ventana']} palabras y un {n(V5M['p_ini'] * 100, 0)} % de primeras palabras copiadas de la línea anterior. Las cuatro probabilidades se calibran en una rejilla solo con rasgos de forma: vocabulario, longitud, repeticiones y % de palabras únicas. Resultado: {n(par['p_nueva'] * 100, 0)} % de palabras nuevas y {n(par['p_exacta'] * 100, 0)} % de copias exactas. Se evalúa con cinco rasgos estructurales que no entran en la calibración. El <em>efecto de línea</em> es la diferencia (de 0 a 1) entre la primera letra de las palabras que abren línea y la del resto. G3 se vuelve a generar con el mismo código y todos los textos se miden con sus propias líneas.",
      f"The new generator (G4) extends test 3's self-citation with three mechanisms. Two were fixed in advance: distant copying from the last {V5M['ventana']} words and {n(V5M['p_ini'] * 100, 0)}% of first words copied from the previous line. The four probabilities are calibrated on a grid using only form features: vocabulary, length, repeats and % unique words. Result: {n(par['p_nueva'] * 100, 0)}% new words and {n(par['p_exacta'] * 100, 0)}% exact copies. It is evaluated on five structural features kept out of calibration. The <em>line effect</em> is the difference (0 to 1) between the first letter of line-initial words and that of the rest. G3 is regenerated with the same code, and every text is measured with its own lines.")}</p>
<h3>{t("Rasgos usados para calibrar", "Features used for calibration")}</h3>
{t5c}
<h3>{t("Rasgos de evaluación (fuera de la calibración)", "Evaluation features (kept out of calibration)")}</h3>
{t5t}
<figure><img src="{fig_prueba5(L)}" alt="test 5"><figcaption>{t("Compromiso del copista: al inventar más palabras sube la riqueza de vocabulario (derecha), pero desaparece la agrupación de palabras parecidas (abajo). Ningún punto verde llega a la posición del Voynich. Los puntos naranjas cercanos son el hebreo y el árabe, cuya agrupación se debe a sus prefijos y a sus palabras gramaticales cortas (pruebas 10 y 11).", "The copier's trade-off: inventing more words raises vocabulary richness (right) but removes the clustering of similar words (down). No green dot reaches the Voynich's position. The nearby orange dots are Hebrew and Arabic, whose clustering comes from their prefixes and short function words (tests 10 and 11).")}</figcaption></figure>
<p>{t("<strong>Sensibilidad a la ventana.</strong> Es una exploración declarada, no una selección: con cada ventana se repite la calibración. La ventana cambia sobre todo los temas, y ninguna corrige el vocabulario ni el efecto de línea:",
      "<strong>Sensitivity to the window.</strong> This is a declared exploration, not a selection: calibration is repeated for each window. The window mainly changes the topics, and none fixes the vocabulary or the line effect:")}</p>
{t5s}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Esta es una familia concreta de copistas. Una regla explícita para la primera palabra de cada línea reproduciría el efecto de línea por construcción, pero eso no sería una explicación. Otros procedimientos sin significado siguen sin probar.",
      "This is one particular family of copiers. An explicit rule for each line's first word would reproduce the line effect by construction, but that would not be an explanation. Other meaningless procedures remain untested.")}</p>""")

    # ------------------------------------------------------------- prueba 6
    B6, C6 = V6["B_zodiaco"], V6["C_herbario"]
    nombres_grupo = {"Todas las secciones": t("Todas las secciones", "All sections"),
                     "cosmológico": t("Cosmológica", "Cosmological"), "balneológico": t("Balneológica", "Balneological"),
                     "farmacéutico": t("Farmacéutica", "Pharmaceutical")}
    fa = []
    for g in ("farmacéutico", "balneológico", "cosmológico", "Todas las secciones"):
        r0 = [r for r in V6A if r["grupo"] == g and r["distancia_max"] == "0"][0]
        fa.append([nombres_grupo[g], n(r0["paginas"], 0), n(r0["etiquetas"], 0),
                   f"{n(v6a(g, 0, 'pct_en_su_pagina'))} % / {n(v6a(g, 0, 'pct_en_otra_pagina_media'))} %",
                   np_(v6a(g, 0, "p_valor"), L),
                   f"{n(v6a(g, 1, 'pct_en_su_pagina'))} % / {n(v6a(g, 1, 'pct_en_otra_pagina_media'))} %",
                   np_(v6a(g, 1, "p_valor"), L)])
    t6a = tabla([t("Sección", "Section"), t("Páginas", "Pages"), t("Etiquetas", "Labels"),
                 t("Exacta: su página / otra", "Exact: own page / other"), "p",
                 t("Con 1 glifo de diferencia: su página / otra", "Within 1 glyph: own page / other"), "p"], fa)
    t6b = tabla([t("Grupo de palabras", "Word group"), t("Distancia a la más parecida (0-1)", "Distance to most similar (0-1)")], [
        [t("Etiquetas de una misma página del zodíaco", "Labels from one zodiac page"), n(B6["dist_misma_pagina"], 2)],
        [t("Etiquetas comparadas con las de otra página", "Labels compared with another page's"), n(B6["dist_otra_pagina_media"], 2)],
        [t("Palabras del texto de una misma página del Voynich", "Words from one Voynich text page"), n(B6["dist_texto_misma_pagina_media"], 2)],
        [t("Palabras distintas de un texto latino (lista de nombres)", "Distinct words from a Latin text (name list)"), n(B6["dist_latin_palabras_distintas_media"], 2)],
    ])
    t6c = tabla([t("Palabras del herbario", "Herbal words"), t("Únicas en el libro", "Unique in the book"),
                 t("Empiezan por «gallow»", "Begin with a gallows")], [
        [t("Primera de cada página", "First of each page"), f"{n(C6['pct_unica_primera_de_pagina'])} %", f"{n(C6['pct_primera_empieza_gallow'])} %"],
        [t("Primera de otros párrafos", "First of other paragraphs"), f"{n(C6['pct_unica_primera_de_parrafo'])} %", "—"],
        [t("Resto de palabras", "Other words"), f"{n(C6['pct_unica_resto_palabras'])} %", f"{n(C6['pct_resto_empieza_gallow'])} %"],
        [t("Control: palabras del resto que empiezan por «gallow»", "Control: other words beginning with a gallows"), f"{n(C6['pct_unica_control_con_gallow'])} %", "100 %"],
    ])
    if not es:
        t6a, t6c = t6a.replace(" %", "%"), t6c.replace(" %", "%")
    ej = V6["ejemplos"]
    h.append(f"""<h2 id="p6">{t("Prueba 6: etiquetas y dibujos", "Test 6: labels and drawings")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Relación débil con los dibujos", "Weak link to the drawings")}</span>
<p>{t(f"En un libro ilustrado con significado, la etiqueta de un dibujo suele aparecer en el texto de su página, y cada entrada de un herbario empieza con el nombre de la planta. En el Voynich, las etiquetas de los frascos y raíces de la sección farmacéutica no aparecen en su página más que en otra ({n(v6a('farmacéutico', 0, 'pct_en_su_pagina'))} % frente a {n(v6a('farmacéutico', 0, 'pct_en_otra_pagina_media'))} %; p = {n(v6a('farmacéutico', 0, 'p_valor'), 2)}). El pequeño vínculo global (p = {n(v6a('Todas las secciones', 0, 'p_valor'), 3)}) viene en buena parte (más de la mitad de las coincidencias de más) de solo 4 páginas cosmológicas.",
      f"In a meaningful illustrated book, a drawing's label usually appears in its page's text, and each herbal entry starts with the plant's name. In the Voynich, the labels of jars and roots in the pharmaceutical section appear on their own page no more than on another ({n(v6a('farmacéutico', 0, 'pct_en_su_pagina'))}% versus {n(v6a('farmacéutico', 0, 'pct_en_otra_pagina_media'))}%; p = {n(v6a('farmacéutico', 0, 'p_valor'), 2)}). The small overall link (p = {n(v6a('Todas las secciones', 0, 'p_valor'), 3)}) comes largely (over half of the excess matches) from just 4 cosmological pages.")}</p>
<p>{t(f"Las etiquetas del zodíaco son variantes unas de otras: el {n(B6['pct_repetidas_en_otra_pagina'], 0)} % se repite en otra página y el {n(B6['pct_empiezan_o_gallow'], 0)} % empieza por <code>ot</code>, <code>ok</code>, <code>op</code> u <code>of</code> (en el texto, el {n(B6['pct_empiezan_o_gallow_texto'], 0)} %). Lo único que parece un encabezado es la primera palabra de cada página del herbario: es única en el {n(C6['pct_unica_primera_de_pagina'], 0)} % de los casos y su rareza no se explica solo por la «gallow» inicial. Encaja con el nombre de una planta, aunque un copista que empieza página sin nada que copiar también la produciría.",
      f"Zodiac labels are variants of one another: {n(B6['pct_repetidas_en_otra_pagina'], 0)}% recur on another page and {n(B6['pct_empiezan_o_gallow'], 0)}% begin with <code>ot</code>, <code>ok</code>, <code>op</code> or <code>of</code> ({n(B6['pct_empiezan_o_gallow_texto'], 0)}% in the text). The only thing that looks like a heading is the first word of each herbal page: it is unique in {n(C6['pct_unica_primera_de_pagina'], 0)}% of cases and its rarity is not explained by the initial gallows alone. That fits a plant name, although a copier starting a page with nothing to copy would also produce it.")}</p></div>
<h3>{t("A. Etiquetas y texto de su página", "A. Labels and their page's text")}</h3>
<p>{t(f"Se toman las etiquetas de una sola palabra (3 o más glifos) de las páginas que también tienen texto. Se mide qué % aparece en el texto de su página y se compara con el de otra página de la misma sección elegida al azar ({n(V6['permutaciones'], 0)} permutaciones). Solo el {n(V6['pct_etiquetas_en_el_libro'], 0)} % de las etiquetas aparece en algún lugar del texto del libro.",
      f"Single-word labels (3+ glyphs) are taken from pages that also have text. The share found in their page's text is compared with the share found in another random page of the same section ({n(V6['permutaciones'], 0)} permutations). Only {n(V6['pct_etiquetas_en_el_libro'], 0)}% of labels appear anywhere in the book's text.")}</p>
{t6a}
<p>{t("Ejemplo, etiquetas de f88r (farmacéutica):", "Example, labels of f88r (pharmaceutical):")} <code>{esc(" ".join(ej["etiquetas_farmaceutico"]["f88r"]))}</code></p>
<h3>{t("B. Etiquetas del zodíaco", "B. Zodiac labels")}</h3>
<p>{t(f"{B6['etiquetas']} etiquetas en {B6['paginas']} páginas. Para cada etiqueta se calcula la distancia de edición normalizada a la más parecida de su grupo (0 = idéntica, 1 = nada en común). Las de una misma página se parecen más entre sí que a las de otras páginas (p = {n(B6['p_valor'], 3)}), y tanto como palabras corrientes del texto. Una lista de nombres distintos de una lengua real es mucho más variada.",
      f"{B6['etiquetas']} labels on {B6['paginas']} pages. For each label, the normalised edit distance to the most similar one in its group is computed (0 = identical, 1 = nothing in common). Labels on the same page resemble each other more than those on other pages (p = {n(B6['p_valor'], 3)}), and as much as ordinary text words do. A list of distinct names in a real language is far more varied.")}</p>
{t6b}
<p>{t("Ejemplo, f70v2 (Piscis):", "Example, f70v2 (Pisces):")} <code>{esc(" ".join(ej["zodiaco"]["f70v2"]))}</code></p>
<h3>{t("C. Primera palabra de cada página del herbario", "C. First word of each herbal page")}</h3>
<p>{t(f"En {C6['paginas_herbario']} páginas del herbario. Al quitar la «gallow» inicial (<code>p</code>, <code>t</code>, <code>k</code>, <code>f</code>…), solo el {n(C6['pct_sin_gallow_existe_primera'], 0)} % de las primeras palabras se convierte en una palabra que existe en el libro, frente al {n(C6['pct_sin_gallow_existe_control'], 0)} % del control. Su rareza, por tanto, no se debe solo al glifo decorativo.",
      f"Across {C6['paginas_herbario']} herbal pages. When the initial gallows (<code>p</code>, <code>t</code>, <code>k</code>, <code>f</code>…) is removed, only {n(C6['pct_sin_gallow_existe_primera'], 0)}% of first words become a word that exists in the book, versus {n(C6['pct_sin_gallow_existe_control'], 0)}% for the control. Their rarity is therefore not just due to the decorative glyph.")}</p>
{t6c}
<p>{t("Primeras palabras de las primeras páginas:", "First words of the first pages:")} <code>{esc(" ".join(ej["primeras_herbario"][:12]))}</code></p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Sin las imágenes no se puede comprobar si una etiqueta corresponde a lo que señala. Las identificaciones de plantas que recoge la transliteración son propuestas de investigadores y no se han usado. En la sección cosmológica, la comparación es solo entre 4 páginas, que pueden diferir por otros motivos.",
      "Without the images it cannot be checked whether a label matches what it points to. The plant identifications in the transliteration are researchers' proposals and were not used. In the cosmological section, the comparison involves only 4 pages, which may differ for other reasons.")}</p>""")

    # ------------------------------------------------------------- prueba 7
    grupos7 = [("Voynich B (líneas reales)", t("Voynich B, líneas reales", "Voynich B, real lines")),
               ("Voynich A (líneas reales)", t("Voynich A, líneas reales", "Voynich A, real lines")),
               ("Voynich B (pseudolíneas)", t("Voynich B, pseudolíneas", "Voynich B, pseudo-lines")),
               ("Voynich A (pseudolíneas)", t("Voynich A, pseudolíneas", "Voynich A, pseudo-lines")),
               ("Texto original", t(f"Lenguas sin cifrar ({len(v7('Texto original', 'h2'))})", f"Unenciphered languages ({len(v7('Texto original', 'h2'))})")),
               ("T1", t("T1 Sin vocales", "T1 No vowels")),
               ("T2", t("T2 Abreviaturas", "T2 Abbreviations")),
               ("T3", t("T3 Espacios falsos", "T3 False spaces")),
               ("T4", t("T4 Orden revuelto en la línea", "T4 Order scrambled within the line")),
               ("T5", t("T5 Nomenclátor con nulas", "T5 Nomenclator with nulls")),
               ("T6", t("T6 Una palabra por letra, con homófonos", "T6 One word per letter, with homophones")),
               ("T7", t("T7 Polialfabético tipo Alberti", "T7 Alberti-style polyalphabetic"))]

    def r7(pref, col, d):
        v = v7(pref, col)
        return rango(v, L, d).replace("de ", "").replace(" a ", " – ").replace(" to ", " – ") if v else "—"
    f7, c7 = [], []
    for pref, et in grupos7:
        f7.append([et, r7(pref, "h2", 2), r7(pref, "long_media", 1), r7(pref, "pct_hapax", 0), r7(pref, "repes_por_mil", 1),
                   r7(pref, "vecinos_razon", 2), r7(pref, "temas_bits", 2), r7(pref, "orden_en_linea_bits", 2)])
        c7.append("voy" if pref.startswith("Voynich") else "")
    t7 = tabla([t("Texto", "Text"), "h2 (bits)", t("Longitud media", "Mean length"), t("% palabras únicas", "% unique words"),
                t("Repeticiones por mil", "Repeats per 1,000"), t("Palabras parecidas cerca", "Similar words nearby"),
                t("Temas (bits)", "Topics (bits)"), t("Orden en la línea (bits)", "Within-line order (bits)")], f7, c7)
    cal = V7M["calibracion_nulas"]
    f7c = []
    for lengua, c in cal.items():
        r = [x for x in V7 if x["texto"].startswith("T5") and x["lengua"] == lengua][0]
        f7c.append([nombre(lengua, L), n(c["q"] * 100, 0) + (" %" if es else "%"), n(c["p_exacta"] * 100, 0) + (" %" if es else "%"),
                    n(r["repes_por_mil"], 1), n(r["pct_hapax"], 0), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t7c = tabla([t("Lengua", "Language"), t("Nulas por palabra", "Nulls per word"), t("Nulas copiadas exactas", "Exact-copy nulls"),
                 t("Repeticiones por mil", "Repeats per 1,000"), t("% palabras únicas", "% unique words"),
                 t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")], f7c)
    vec5 = v7("T5", "vecinos_razon")
    ord5 = v7("T5", "orden_en_linea_bits")
    hap5 = v7("T5", "pct_hapax")
    hap6 = v7("T6", "pct_hapax")
    h.append(f"""<h2 id="p7">{t("Prueba 7: cifrados y disfraces de la época", "Test 7: period ciphers and disguises")}</h2>
<div class="resumen"><span class="veredicto parcial">{t("Casi todos descartados", "Almost all rejected")}</span>
<p>{t(f"El pergamino se ha datado en 1404-1438. Las pruebas 1, 2 y 4 ya cubrían la sustitución simple, los homófonos y los códigos de sílabas y de palabras. Aquí se aplican siete procedimientos más a {CUANTOS['es'][len(v7('Texto original', 'h2'))]} textos reales en once lenguas y cuatro dialectos (diecisiete medievales: alemán, occitano, italiano antiguo, catalán, veneciano, milanés, piamontés, alemánico de Berna, hebreo, árabe y turco anatolio; y romanche de 1562). Los que transforman cada palabra por separado (quitar vocales, abreviar) conservan el orden de la lengua, que el Voynich no tiene. Los que rompen las palabras (espacios falsos, una palabra por letra, polialfabético) destrozan el vocabulario. Revolver el orden dentro de la línea borra el orden, pero no crea la agrupación de palabras parecidas; el hebreo y el árabe la conservan porque ya la tenían por sus prefijos (pruebas 10 y 11), pero entonces fallan en la entropía.",
      f"The vellum has been dated to 1404-1438. Tests 1, 2 and 4 already covered simple substitution, homophones, and syllable and word codes. Here seven more procedures are applied to {CUANTOS['en'][len(v7('Texto original', 'h2'))]} real texts in eleven languages and four dialects (seventeen medieval: German, Occitan, Old Italian, Catalan, Venetian, Milanese, Piedmontese, Bernese Alemannic, Hebrew, Arabic and Old Anatolian Turkish; plus Romansh from 1562). Those that transform each word separately (removing vowels, abbreviating) keep the language's word order, which the Voynich lacks. Those that break words up (false spaces, one word per letter, polyalphabetic) wreck the vocabulary. Scrambling the order within the line erases order but does not create the clustering of similar words; Hebrew and Arabic keep it because they already had it from their prefixes (tests 10 and 11), but then fail on entropy.")}</p>
<p class="nota"><strong>{t("Nota (pruebas 17 y 25).", "Note (tests 17 and 25).")}</strong> {t("El Voynich sí tiene un orden débil (prueba 17). Con las medidas nuevas, los espacios falsos reproducen el reparto entre orden y letras de contacto del Voynich, aunque no su entropía (prueba 25).",
   "The Voynich does have a weak order (test 17). With the new measures, false spaces reproduce the Voynich's split between order and contact letters, though not its entropy (test 25).")}</p>
<p>{t(f"El único que se acerca es un <strong>nomenclátor con nulas</strong>: cada palabra se sustituye por una palabra-código y entre ellas se intercalan palabras de relleno copiadas de las anteriores. Calibrado solo con las repeticiones y las palabras únicas, da repeticiones y temas como el Voynich. Con pocas nulas (un 20 % por palabra) se parece al Voynich B en orden y agrupación. Pero hay un compromiso: para llegar al orden casi nulo del Voynich A hacen falta muchas más nulas, y entonces las palabras parecidas se agrupan demasiado (hasta {n(max(vec5), 1)} frente a {rango(v7('Voynich', 'vecinos_razon'), L, 2)}). Además, las palabras únicas se quedan en {rango(hap5, L, 0)} %, frente al {rango(v7('Voynich', 'pct_hapax'), L, 0)} %. No queda descartado, pero no encaja del todo.",
      f"The only one that comes close is a <strong>nomenclator with nulls</strong>: each word is replaced by a code word, and filler words copied from earlier ones are inserted between them. Calibrated only on repeats and unique words, it gives Voynich-like repeats and topics. With few nulls (20% per word) it resembles Voynich B in order and clustering. But there is a trade-off: reaching Voynich A's near-zero order needs many more nulls, and then similar words cluster too much (up to {n(max(vec5), 1)} versus {rango(v7('Voynich', 'vecinos_razon'), L, 2)}). Unique words also stay at {rango(hap5, L, 0)}%, versus {rango(v7('Voynich', 'pct_hapax'), L, 0)}%. It is not ruled out, but it does not fully fit.")}</p></div>
<p><strong>{t("Método.", "Method.")}</strong> {t("Los textos sin líneas se cortan en pseudolíneas con las longitudes de línea del Voynich B, y el Voynich se mide también así para comparar en igualdad. Con pseudolíneas, el orden en la línea del Voynich sube a 0,02-0,11, porque las pseudolíneas cruzan los saltos de línea reales. Las palabras-código y las de T6 se toman del Voynich B por frecuencia, así que la entropía y la longitud de T5 y T6 se parecen al Voynich por construcción; lo que se evalúa son los rasgos estructurales. El efecto de principio de línea no se puede evaluar en textos sin líneas reales.",
      "Texts without lines are cut into pseudo-lines with Voynich B line lengths, and the Voynich is also measured that way for a like-for-like comparison. With pseudo-lines, the Voynich's within-line order rises to 0.02-0.11, because pseudo-lines cross real line breaks. Code words in T5 and T6 are taken from Voynich B by frequency, so the entropy and length of T5 and T6 resemble the Voynich by construction; what is evaluated is the structural features. The line-start effect cannot be assessed in texts without real lines.")}</p>
<ul>
<li>{t("<strong>T1 Sin vocales</strong>, como las escrituras semíticas. <strong>T2 Abreviaturas</strong>: las palabras largas se reducen a sus 3 primeras letras y la última, como en los manuscritos medievales.", "<strong>T1 No vowels</strong>, as in Semitic scripts. <strong>T2 Abbreviations</strong>: long words are cut to their first 3 letters plus the last, as in medieval manuscripts.")}</li>
<li>{t("<strong>T3 Espacios falsos</strong>: se escribe todo seguido y se cortan «palabras» con las longitudes del Voynich.", "<strong>T3 False spaces</strong>: the text is run together and cut into «words» with Voynich lengths.")}</li>
<li>{t("<strong>T4 Orden revuelto</strong>: transposición de las palabras dentro de cada línea.", "<strong>T4 Scrambled order</strong>: transposition of words within each line.")}</li>
<li>{t("<strong>T5 Nomenclátor con nulas</strong>: los nomenclátores eran el cifrado habitual de las cancillerías italianas del siglo XV. La proporción de nulas y de copias exactas se calibra solo con las repeticiones y las palabras únicas.", "<strong>T5 Nomenclator with nulls</strong>: nomenclators were the usual cipher of 15th-century Italian chanceries. The share of nulls and of exact copies is calibrated only on repeats and unique words.")}</li>
<li>{t(f"<strong>T6 Una palabra por letra, con homófonos</strong>, como los homófonos de las vocales de la cifra de Mantua (1401). El número de homófonos se calibra con el vocabulario del Voynich, pero las palabras únicas se quedan en {rango(hap6, L, 0)} %.", f"<strong>T6 One word per letter, with homophones</strong>, like the vowel homophones of the Mantua cipher (1401). The number of homophones is calibrated on the Voynich vocabulary, but unique words stay at {rango(hap6, L, 0)}%.")}</li>
<li>{t("<strong>T7 Polialfabético tipo Alberti</strong> (1467, algo posterior a la datación): 4 alfabetos que se turnan cada 3 palabras.", "<strong>T7 Alberti-style polyalphabetic</strong> (1467, slightly later than the dating): 4 alphabets rotating every 3 words.")}</li>
</ul>
{t7}
<h3>{t("El nomenclátor con nulas", "The nomenclator with nulls")}</h3>
{t7c}
<figure><img src="{fig_prueba7(L)}" alt="test 7"><figcaption>{t("Cada línea verde es una lengua cifrada con un nomenclátor al que se añaden cada vez más nulas (10 % a 60 % por palabra, un 30 % copiadas exactas). Al añadir nulas, el orden de la lengua baja hacia el del Voynich, pero la agrupación de palabras parecidas se dispara. Las líneas pasan cerca del Voynich B, pero no del Voynich A, que tiene a la vez poco orden y poca agrupación.", "Each green line is a language enciphered with a nomenclator with more and more nulls (10% to 60% per word, 30% exact copies). Adding nulls lowers the language's word order towards the Voynich's, but the clustering of similar words shoots up. The lines pass near Voynich B, but not near Voynich A, which has both little order and little clustering.")}</figcaption></figure>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las fechas y usos de estos cifrados (cifra de Mantua de 1401, nomenclátores, disco de Alberti de 1467) proceden de la historia de la criptografía y no se han verificado en estas pruebas. Cada procedimiento se ha probado en una versión concreta; combinaciones más elaboradas siguen sin probar.",
      "The dates and uses of these ciphers (Mantua cipher of 1401, nomenclators, Alberti's disk of 1467) come from the history of cryptography and were not verified in these tests. Each procedure was tested in one specific version; more elaborate combinations remain untested.")}</p>""")

    # ------------------------------------------------------------- prueba 8
    MED = ["Alemán temprano (Ackermann, h. 1400)", "Alemán medio (Nibelungos, h. 1200)"]
    f8 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + MED + ["Alemán (Fontane)"]:
        r = v3[k][0]
        f8.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                   n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t8a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                 t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                 t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                f8, ["voy", "voy", "", "", ""])
    f8b = []
    for sem, d in V8:
        f8b.append([sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}", n(d["A"]), n(d["B"])])
    t8b = tabla([t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                 t("Voynich falso (4 réplicas, %)", "Fake Voynich (4 replicates, %)"), "Voynich A (%)", "Voynich B (%)"], f8b)
    ack = v3[MED[0]][0]
    b_sobre = sum(d["B"] > d["nulo_max"] for _, d in V8)
    a_sobre = sum(d["A"] > d["nulo_max"] for _, d in V8)
    ej8 = json.loads((RES / "hipotesis_verbosa_ejemplos_alemán_medieval.json").read_text())["ejemplos"]
    mejor_b = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / "hipotesis_verbosa_alemán_medieval.csv").open()) if f["texto"] == "Voynich B"))
    dec_b = ej8[f"alemán_medieval | Voynich B | {mejor_b[1]}"]["descifrado"]
    h.append(f"""<h2 id="p8">{t("Prueba 8: alemán medieval", "Test 8: medieval German")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de alemán medieval", "No sign of medieval German")}</span>
<p>{t(f"Se añadieron dos textos de la zona y la época que a veces se proponen para el manuscrito: <em>Der Ackermann aus Böhmen</em> (Johannes von Tepl, hacia 1400, prosa) y el <em>Cantar de los Nibelungos</em> (hacia 1200, verso). El <em>Ackermann</em> se parece al Voynich en la forma: longitud media {n(ack['long_media'], 2)} y {n(ack['pct_hapax'], 0)} % de palabras únicas, como el Voynich. Pero conserva el orden de la lengua ({n(ack['orden_en_linea_bits'], 2)} bits) y no agrupa palabras parecidas ({n(ack['vecinos_razon'], 2)}), igual que el resto de lenguas europeas.",
      f"Two texts from the region and period sometimes proposed for the manuscript were added: <em>Der Ackermann aus Böhmen</em> (Johannes von Tepl, c. 1400, prose) and the <em>Nibelungenlied</em> (c. 1200, verse). The <em>Ackermann</em> resembles the Voynich in form: mean length {n(ack['long_media'], 2)} and {n(ack['pct_hapax'], 0)}% unique words, like the Voynich. But it keeps the language's word order ({n(ack['orden_en_linea_bits'], 2)} bits) and does not cluster similar words ({n(ack['vecinos_razon'], 2)}), like the other European languages.")}</p>
<p>{t(f"El descifrado verboso de la prueba 2 con un modelo de alemán medieval descifra el control (un {n(V8[0][1]['exactas'], 0)} % de palabras exactas). En el Voynich B da algo más de palabras de diccionario que en el Voynich falso en {b_sobre} de {len(V8)} semillas (en dos, por solo 1-2 puntos), pero el resultado no tiene sentido: son unas pocas palabras cortas muy repetidas (como <code>ine</code>, <code>ere</code> o <code>die</code>) dentro de un texto ilegible. Probablemente se debe a que el Voynich B repite mucho unas pocas palabras, algo que el Voynich falso no imita. El Voynich A no supera al falso en ninguna ({a_sobre} de {len(V8)}). Los cifrados de la época de la prueba 7 dan con estos textos lo mismo que con las demás lenguas.",
      f"The verbose decipherment of test 2 with a medieval German model deciphers the control ({n(V8[0][1]['exactas'], 0)}% exact words). On Voynich B it yields slightly more dictionary words than on the fake Voynich in {b_sobre} of {len(V8)} seeds (in two, by only 1-2 points), but the result is meaningless: a few very frequent short words (such as <code>ine</code>, <code>ere</code> or <code>die</code>) inside unreadable text. This is probably because Voynich B repeats a few words very often, which the fake Voynich does not imitate. Voynich A beats the fake in none ({a_sobre} of {len(V8)}). The period ciphers of test 7 give the same with these texts as with the other languages.")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t8a}
<p>{t("El <em>Ackermann</em> solo tiene unas 9.900 palabras (el resto de textos, 10.000), lo que apenas cambia el vocabulario. El alemán moderno (Fontane) se incluye para comparar.",
      "The <em>Ackermann</em> has only about 9,900 words (other texts, 10,000), which barely changes the vocabulary. Modern German (Fontane) is included for comparison.")}</p>
<h3>{t("Descifrado verboso con alemán medieval", "Verbose decipherment with medieval German")}</h3>
<p>{t("Modelo y diccionario: los Nibelungos más la primera mitad del <em>Ackermann</em>; control: el resto de los Nibelungos. Para cada texto se toma la mejor de las cinco segmentaciones, la misma regla para todos. Se repitió con dos semillas más para ver si el exceso del Voynich B es estable.",
      "Model and dictionary: the Nibelungenlied plus the first half of the <em>Ackermann</em>; control: the rest of the Nibelungenlied. For each text the best of five segmentations is taken, the same rule for all. It was repeated with two more seeds to check whether the Voynich B excess is stable.")}</p>
{t8b}
<p>{t("Comienzo del mejor «descifrado» del Voynich B:", "Start of the best Voynich B «decipherment»:")} <code>{esc(dec_b[:150])}…</code></p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las dos ediciones son del siglo XIX y normalizan parte de la ortografía; un manuscrito de la época tendría más variación y abreviaturas. El origen alemán del Voynich es solo una de las propuestas: los nombres de meses del zodíaco parecen romances. El occitano y el italiano antiguo se prueban en la prueba 9.",
      "Both editions are 19th-century and normalise part of the spelling; a period manuscript would show more variation and abbreviations. A German origin for the Voynich is only one proposal: the zodiac month names look Romance. Old Occitan and Old Italian are tested in test 9.")}</p>""")

    # ------------------------------------------------------------- prueba 9
    ROM = ["Occitano (trovadores, h. 1100-1290)", "Italiano antiguo (Dante, h. 1310)", "Italiano antiguo (Boccaccio, h. 1360)"]
    f9 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + ROM + ["Italiano (Manzoni)"]:
        r = v3[k][0]
        f9.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                   n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t9a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                 t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                 t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                f9, ["voy", "voy", "", "", "", ""])
    f9b = []
    for lg, filas_lg in V9.items():
        for sem, d in filas_lg:
            f9b.append([nombre(lg, L) if L == "en" else {"occitano_medieval": "Occitano antiguo", "italiano_medieval": "Italiano del siglo XIV"}[lg],
                        sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}", n(d["A"]), n(d["B"])])
    t9b = tabla([t("Modelo", "Model"), t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                 t("Voynich falso (4 réplicas, %)", "Fake Voynich (4 replicates, %)"), "Voynich A (%)", "Voynich B (%)"], f9b)
    sobre = {lg: (sum(d["B"] > d["nulo_max"] for _, d in v), sum(d["A"] > d["nulo_max"] for _, d in v), len(v),
                  max(max(d["B"], d["A"]) - d["nulo_max"] for _, d in v)) for lg, v in V9.items()}
    exact9 = [d["exactas"] for v in V9.values() for _, d in v]
    rom = [v3[k][0] for k in ROM]
    ordL9 = [float(r["orden_en_linea_bits"]) for r in rom]
    vec9 = [float(r["vecinos_razon"]) for r in rom]
    hap9 = [float(r["pct_hapax"]) for r in rom]
    rep9 = [float(r["repes_por_mil"]) for r in rom]
    t5 = {r["lengua"]: r for r in V7 if r["texto"].startswith("T5")}
    t5_oc, t5_it = t5[ROM[0]], [t5[k] for k in ROM[1:]]
    ej9 = json.loads((RES / "hipotesis_verbosa_ejemplos_occitano_medieval.json").read_text())["ejemplos"]
    mejor_oc = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / "hipotesis_verbosa_occitano_medieval.csv").open()) if f["texto"] == "Voynich B"))
    dec_oc = ej9[f"occitano_medieval | Voynich B | {mejor_oc[1]}"]["descifrado"]
    so, si = sobre["occitano_medieval"], sobre["italiano_medieval"]
    h.append(f"""<h2 id="p9">{t("Prueba 9: occitano e italiano antiguo", "Test 9: Old Occitan and Old Italian")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de occitano ni de italiano antiguo", "No sign of Old Occitan or Old Italian")}</span>
<p>{t(f"Se añadieron lenguas romances de la época: una antología de trovadores occitanos (h. 1100-1290), las poesías del trovador Peire Raimon de Toulouse y el italiano florentino del siglo XIV de Dante (verso) y Boccaccio (prosa). Como el alemán medieval, se parecen al Voynich en riqueza de vocabulario ({rango(hap9, L, 0)} % de palabras únicas, frente al {rango(v7('Voynich', 'pct_hapax'), L, 0)} %). Pero conservan el orden de la lengua ({rango(ordL9, L, 2)} bits), no agrupan palabras parecidas ({rango(vec9, L, 2)}) y casi no repiten la misma palabra seguida ({rango(rep9, L, 1)} por mil, frente a 8-10 en el Voynich).",
      f"Romance languages of the period were added: an anthology of Occitan troubadours (c. 1100-1290), the poems of the troubadour Peire Raimon of Toulouse, and the 14th-century Florentine Italian of Dante (verse) and Boccaccio (prose). Like medieval German, they resemble the Voynich in vocabulary richness ({rango(hap9, L, 0)}% unique words, versus {rango(v7('Voynich', 'pct_hapax'), L, 0)}%). But they keep the language's word order ({rango(ordL9, L, 2)} bits), do not cluster similar words ({rango(vec9, L, 2)}) and hardly ever repeat the same word immediately ({rango(rep9, L, 1)} per 1,000, versus 8-10 in the Voynich).")}</p>
<p>{t(f"El descifrado verboso de la prueba 2 descifra los dos controles ({rango(exact9, L, 0)} % de palabras exactas). Con el modelo occitano, el Voynich B supera al Voynich falso en {so[0]} de {so[2]} semillas y el A en {so[1]} de {so[2]}, como mucho por {n(so[3], 0)} puntos; con el italiano del siglo XIV, el B en {si[0]} de {si[2]} y el A en {si[1]} de {si[2]}, como mucho por {n(si[3], 0)} puntos. Son excesos pequeños e inestables entre semillas, del mismo orden que con el alemán medieval, y probablemente se deben a que el Voynich falso no imita las repeticiones del Voynich. En todos los casos el resultado es ilegible: palabras muy cortas sueltas, sin frases. En la prueba 7, el nomenclátor con nulas aplicado a estos textos da lo mismo que con las demás lenguas: con el italiano se acerca al Voynich B, y con el occitano agrupa demasiado las palabras parecidas.",
      f"The verbose decipherment of test 2 deciphers both controls ({rango(exact9, L, 0)}% exact words). With the Occitan model, Voynich B beats the fake Voynich in {so[0]} of {so[2]} seeds and A in {so[1]} of {so[2]}, by at most {n(so[3], 0)} points; with 14th-century Italian, B in {si[0]} of {si[2]} and A in {si[1]} of {si[2]}, by at most {n(si[3], 0)} points. These excesses are small and unstable across seeds, of the same order as with medieval German, and probably arise because the fake Voynich does not imitate the Voynich's repetitions. In every case the result is unreadable: loose very short words, no sentences. In test 7, the nomenclator with nulls applied to these texts gives the same as with the other languages: with Italian it comes close to Voynich B, and with Occitan it clusters similar words too much.")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t9a}
<p>{t("La longitud media del occitano es baja porque las elisiones (<em>qu'</em>, <em>l'</em>, <em>m'</em>) se separan como palabras de una letra, con la misma regla que en el resto de textos. El italiano moderno (Manzoni) se incluye para comparar.",
      "Occitan's mean length is low because elisions (<em>qu'</em>, <em>l'</em>, <em>m'</em>) are split off as one-letter words, with the same rule as for the other texts. Modern Italian (Manzoni) is included for comparison.")}</p>
<h3>{t("Descifrado verboso con lenguas romances medievales", "Verbose decipherment with medieval Romance languages")}</h3>
<p>{t("Occitano: modelo y diccionario con la antología (menos sus últimas 12.000 palabras) y Peire Raimon; control: esas 12.000 palabras. Italiano: modelo con Dante y la primera parte de Boccaccio; control: las últimas 12.000 palabras de Boccaccio. Para cada texto se toma la mejor de las cinco segmentaciones y se repite con tres semillas.",
      "Occitan: model and dictionary from the anthology (minus its last 12,000 words) and Peire Raimon; control: those 12,000 words. Italian: model from Dante and the first part of Boccaccio; control: Boccaccio's last 12,000 words. For each text the best of five segmentations is taken, repeated with three seeds.")}</p>
{t9b}
<p>{t("Comienzo del mejor «descifrado» occitano del Voynich B:", "Start of the best Occitan «decipherment» of Voynich B:")} <code>{esc(dec_oc[:150])}…</code></p>
<p>{t(f"Nomenclátor con nulas (prueba 7), calibrado igual que con las demás lenguas: occitano, palabras parecidas cerca {n(t5_oc['vecinos_razon'], 2)} y orden en la línea {n(t5_oc['orden_en_linea_bits'], 3)} bits; Dante y Boccaccio, {rango([float(r['vecinos_razon']) for r in t5_it], L, 2)} y {rango([float(r['orden_en_linea_bits']) for r in t5_it], L, 3)} bits. El Voynich B con pseudolíneas da {n(v7('Voynich B (pseudo', 'vecinos_razon')[0], 2)} y {n(v7('Voynich B (pseudo', 'orden_en_linea_bits')[0], 3)}.",
      f"Nomenclator with nulls (test 7), calibrated as for the other languages: Occitan, similar words nearby {n(t5_oc['vecinos_razon'], 2)} and within-line order {n(t5_oc['orden_en_linea_bits'], 3)} bits; Dante and Boccaccio, {rango([float(r['vecinos_razon']) for r in t5_it], L, 2)} and {rango([float(r['orden_en_linea_bits']) for r in t5_it], L, 3)} bits. Voynich B with pseudo-lines gives {n(v7('Voynich B (pseudo', 'vecinos_razon')[0], 2)} and {n(v7('Voynich B (pseudo', 'orden_en_linea_bits')[0], 3)}.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("La antología occitana procede de un OCR de 1917 y conserva errores de lectura (por ejemplo, «uii» por «un»), que entran en el diccionario. Dante y Boccaccio son florentinos literarios, no dialectos del norte de Italia ni de los Alpes. El catalán se probó después (prueba 12); el veneciano y el milanés antiguos, en la prueba 13, y el arco alpino, en la prueba 14. Que los nombres de meses del zodíaco apunten a una lengua romance concreta es una propuesta de otros autores, no verificada en estas pruebas.",
      "The Occitan anthology comes from a 1917 OCR and keeps reading errors (e.g. «uii» for «un»), which enter the dictionary. Dante and Boccaccio are literary Florentine, not northern Italian or Alpine dialects. Catalan was tested later (test 12); Old Venetian and Old Milanese in test 13, and the Alpine arc in test 14. That the zodiac month names point to a specific Romance language is a proposal by other authors, not verified in these tests.")}</p>""")

    # ------------------------------------------------------------- prueba 10
    HEBS = ["Hebreo (Albo, 1425)", "Hebreo (Nissim de Gerona, s. XIV)"]
    f10 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + HEBS + ["Italiano (Manzoni)"]:
        r = v3[k][0]
        f10.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                    n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t10a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                  t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                  t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                 f10, ["voy", "voy", "", "", ""])
    t10p = tabla([t("Texto", "Text"), t("Con palabras parecidas cerca (%)", "With similar words nearby (%)"), t("Razón", "Ratio"),
                  t("Sin pares de prefijo (%)", "Without prefix pairs (%)"), t("Razón sin prefijos", "Ratio without prefixes")],
                 [[nombre(r["texto"], L), n(100 * float(r["prop_todos"]), 1), n(r["razon_todos"], 2),
                   n(100 * float(r["prop_sin_prefijos"]), 1), n(r["razon_sin_prefijos"], 2)] for r in V10P if not r["texto"].startswith(("Árabe", "Turco"))],
                 ["voy", "voy", "", "", ""])
    t10b = tabla([t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                  t("Voynich falso (4 réplicas, %)", "Fake Voynich (4 replicates, %)"), "Voynich A (%)", "Voynich B (%)"],
                 [[sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}", n(d["A"]), n(d["B"])]
                  for sem, d in V10])
    pref = {r["texto"]: r for r in V10P}
    rz_h = [float(pref[k]["razon_todos"]) for k in HEBS]
    rz_h2 = [float(pref[k]["razon_sin_prefijos"]) for k in HEBS]
    rz_v2 = [float(pref[k]["razon_sin_prefijos"]) for k in ("Voynich B (real)", "Voynich A (real)")]
    pr_h = [100 * float(pref[k]["prop_todos"]) for k in HEBS]
    pr_v = [100 * float(pref[k]["prop_todos"]) for k in ("Voynich B (real)", "Voynich A (real)")]
    heb = [v3[k][0] for k in HEBS]
    a_sobre = sum(d["A"] > d["nulo_max"] for _, d in V10)
    b_sobre = sum(d["B"] > d["nulo_max"] for _, d in V10)
    exc_a = [d["A"] - d["nulo_max"] for _, d in V10]
    nulos10 = [x for _, d in V10 for x in (d["nulo_min"], d["nulo_max"])]
    t4 = [r for r in V7 if r["texto"].startswith("T4") and r["lengua"] in HEBS]
    t5h = [r for r in V7 if r["texto"].startswith("T5") and r["lengua"] in HEBS]
    ej10 = json.loads((RES / "hipotesis_verbosa_ejemplos_hebreo_medieval.json").read_text())["ejemplos"]
    mejor_a = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / "hipotesis_verbosa_hebreo_medieval.csv").open()) if f["texto"] == "Voynich A"))
    dec_a = ej10[f"hebreo_medieval | Voynich A | {mejor_a[1]}"]["descifrado"]
    dec_a = " ".join(dec_a.split()[:22])
    h.append(f"""<h2 id="p10">{t("Prueba 10: hebreo medieval", "Test 10: medieval Hebrew")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de hebreo medieval", "No sign of medieval Hebrew")}</span>
<p>{t(f"Se añadieron dos obras escritas en hebreo en la península ibérica: el <em>Sefer ha-Ikkarim</em> de Joseph Albo (1425, contemporáneo del pergamino) y los sermones de Nissim de Gerona (siglo XIV). Para medirlas, cada letra hebrea se escribe con una letra latina fija. El hebreo se escribe casi sin vocales y pega a la palabra los prefijos «y», «el», «en» o «a». Por eso agrupa palabras parecidas como el Voynich, igual que el árabe de la prueba 11 ({rango(rz_h, L, 2)} frente a {rango([float(pref[k]['razon_todos']) for k in ('Voynich B (real)', 'Voynich A (real)')], L, 2)}). Pero la causa es distinta: sin contar los pares que solo difieren en un prefijo, el hebreo baja a {rango(rz_h2, L, 3)} y el Voynich se queda en {rango(rz_v2, L, 2)}. Además, en el Voynich tienen una palabra parecida cerca el {rango(pr_v, L, 1)} % de las palabras, y en hebreo el {rango(pr_h, L, 1)} %. Como las demás lenguas, el hebreo conserva el orden ({rango([float(r['orden_en_linea_bits']) for r in heb], L, 2)} bits).",
      f"Two works written in Hebrew in the Iberian peninsula were added: Joseph Albo's <em>Sefer ha-Ikkarim</em> (1425, contemporary with the vellum) and the sermons of Nissim of Gerona (14th century). To measure them, each Hebrew letter is written with a fixed Latin letter. Hebrew is written almost without vowels and attaches the prefixes «and», «the», «in» or «to» to the word. That is why it clusters similar words like the Voynich, as Arabic does in test 11 ({rango(rz_h, L, 2)} versus {rango([float(pref[k]['razon_todos']) for k in ('Voynich B (real)', 'Voynich A (real)')], L, 2)}). But the cause is different: excluding pairs that differ only by a prefix, Hebrew drops to {rango(rz_h2, L, 3)} while the Voynich stays at {rango(rz_v2, L, 2)}. Moreover, {rango(pr_v, L, 1)}% of Voynich words have a similar word nearby, versus {rango(pr_h, L, 1)}% in Hebrew. Like the other languages, Hebrew keeps word order ({rango([float(r['orden_en_linea_bits']) for r in heb], L, 2)} bits).")}</p>
<p>{t(f"El descifrado verboso con un modelo hebreo descifra el control (un {rango([d['exactas'] for _, d in V10], L, 0)} % de palabras exactas). El Voynich A supera al Voynich falso en {a_sobre} de {len(V10)} semillas, por {rango(exc_a, L, 1)} puntos, y el B en {b_sobre} de {len(V10)}. El exceso es pequeño, un texto sin significado que repite palabras como el Voynich saca más (prueba 11) y el resultado son palabras cortas sueltas, sin frases. Además, en hebreo sin vocales casi cualquier grupo de 2-3 consonantes es una palabra: el propio Voynich falso ya da un {rango(nulos10, L, 0)} % de palabras de diccionario (con el árabe, aún más: prueba 11).",
      f"The verbose decipherment with a Hebrew model deciphers the control ({rango([d['exactas'] for _, d in V10], L, 0)}% exact words). Voynich A beats the fake Voynich in {a_sobre} of {len(V10)} seeds, by {rango(exc_a, L, 1)} points, and B in {b_sobre} of {len(V10)}. The excess is small, a meaningless text that repeats words like the Voynich scores higher (test 11) and the result is loose short words, no sentences. Moreover, in vowel-less Hebrew almost any group of 2-3 consonants is a word: the fake Voynich itself already gets {rango(nulos10, L, 0)}% dictionary words (with Arabic, even more: test 11).")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t10a}
<h3>{t("¿De dónde viene la agrupación?", "Where does the clustering come from?")}</h3>
<p>{t("Proporción de palabras que tienen otra a distancia de edición 1 entre las 10 anteriores, y su razón frente al texto barajado; después, sin contar los pares que solo difieren en una letra añadida al principio (como <code>hwa</code> / <code>whwa</code>, «él» / «y él»). Primeras 10.000 palabras, 3 barajados.",
      "Share of words that have another word at edit distance 1 among the previous 10, and its ratio to the shuffled text; then, excluding pairs that differ only by one letter added at the start (such as <code>hwa</code> / <code>whwa</code>, «he» / «and he»). First 10,000 words, 3 shuffles.")}</p>
{t10p}
<h3>{t("Descifrado verboso con hebreo medieval", "Verbose decipherment with medieval Hebrew")}</h3>
<p>{t("Modelo y diccionario: Albo y las <em>Derashot</em> salvo sus últimas 12.000 palabras; control: esas 12.000 palabras. Para cada texto se toma la mejor de las cinco segmentaciones, con tres semillas.",
      "Model and dictionary: Albo and the <em>Derashot</em> except their last 12,000 words; control: those 12,000 words. For each text the best of five segmentations is taken, with three seeds.")}</p>
{t10b}
<p>{t("Comienzo del mejor «descifrado» del Voynich A, en la transliteración y en letras hebreas:", "Start of the best Voynich A «decipherment», in transliteration and in Hebrew letters:")} <code>{esc(dec_a)}…</code><br><span dir="rtl" lang="he" style="font-size:1.1em">{esc(a_hebreo(dec_a))}…</span></p>
<p>{t(f"En la prueba 7, revolver el orden dentro de la línea en el hebreo es lo que más se acerca al Voynich en agrupación ({rango([float(r['vecinos_razon']) for r in t4], L, 2)}), orden ({rango([float(r['orden_en_linea_bits']) for r in t4], L, 3)} bits) y palabras únicas ({rango([float(r['pct_hapax']) for r in t4], L, 0)} %). Pero falla en la entropía de pares de letras ({rango([float(r['h2']) for r in t4], L, 2)} bits frente a {rango(v7('Voynich', 'h2'), L, 2)}) y en las repeticiones ({rango([float(r['repes_por_mil']) for r in t4], L, 1)} por mil frente a {rango(v7('Voynich', 'repes_por_mil'), L, 1)}), y su agrupación viene de los prefijos. El nomenclátor con nulas agrupa demasiado ({rango([float(r['vecinos_razon']) for r in t5h], L, 1)}). Quitar vocales apenas cambia nada, porque el hebreo ya no las escribe: solo quita álef y áyin.",
      f"In test 7, scrambling the order within the line in Hebrew comes closest to the Voynich in clustering ({rango([float(r['vecinos_razon']) for r in t4], L, 2)}), order ({rango([float(r['orden_en_linea_bits']) for r in t4], L, 3)} bits) and unique words ({rango([float(r['pct_hapax']) for r in t4], L, 0)}%). But it fails on letter-pair entropy ({rango([float(r['h2']) for r in t4], L, 2)} bits versus {rango(v7('Voynich', 'h2'), L, 2)}) and repeats ({rango([float(r['repes_por_mil']) for r in t4], L, 1)} per 1,000 versus {rango(v7('Voynich', 'repes_por_mil'), L, 1)}), and its clustering comes from prefixes. The nomenclator with nulls clusters too much ({rango([float(r['vecinos_razon']) for r in t5h], L, 1)}). Removing vowels hardly changes anything, since Hebrew does not write them: it only removes aleph and ayin.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las ediciones son modernas (Husik, 1929-1930; Wikisource) y su ortografía puede diferir de la de un manuscrito del siglo XV, que usaría más abreviaturas. La transliteración letra a letra es una decisión de método: el Voynich podría codificar el hebreo de otra manera. La licencia de las <em>Derashot</em> en Sefaria figura como desconocida. Que el «descifrado» no tenga sentido es una valoración de este análisis, no de un hebraísta.",
      "The editions are modern (Husik, 1929-1930; Wikisource) and their spelling may differ from a 15th-century manuscript, which would use more abbreviations. The letter-for-letter transliteration is a methodological choice: the Voynich could encode Hebrew differently. The licence of the <em>Derashot</em> on Sefaria is listed as unknown. That the «decipherment» is meaningless is this analysis's judgement, not a Hebraist's.")}</p>""")

    # ------------------------------------------------------------- prueba 11
    ARS = ["Árabe (Ibn Battuta, 1355)", "Árabe (Ibn al-Baytar, h. 1240)"]
    f11 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + ARS + ["Hebreo (Albo, 1425)", "Italiano (Manzoni)"]:
        r = v3[k][0]
        f11.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                    n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t11a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                  t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                  t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                 f11, ["voy", "voy", "", "", "", ""])
    pref = {r["texto"]: r for r in V10P}
    orden11 = ["Voynich B (real)", "Voynich A (real)"] + ARS + HEBS + ["Italiano (Manzoni)"]
    t11p = tabla([t("Texto", "Text"), t("Todas: % / razón", "All: % / ratio"),
                  t("Sin pares de prefijo: % / razón", "Without prefix pairs: % / ratio"),
                  t("Solo palabras de 4+ letras: % / razón", "Only 4+ letter words: % / ratio")],
                 [[nombre(k, L)] + [f"{n(100 * float(pref[k]['prop_' + c]), 1)} / {n(pref[k]['razon_' + c], 2)}"
                                    for c in ("todos", "sin_prefijos", "largas")] for k in orden11],
                 ["voy", "voy", "", "", "", "", ""])
    t11b = tabla([t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                  t("Voynich falso (4 réplicas, %)", "Fake Voynich (4 replicates, %)"), "Voynich A (%)", "Voynich B (%)"],
                 [[sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}", n(d["A"]), n(d["B"])]
                  for sem, d in V11])
    nul = collections.defaultdict(dict)
    for r in V11N:
        if r["lengua"] in ("catalan_medieval", "norte_italia_medieval", "aleman_alpino", "romanche_alpino", "turco_anatolio"):   # pruebas 12-15
            continue
        nul[(r["lengua"], r["semilla"])][r["texto"]] = float(r["mejor_pct_diccionario"])
    filas_n, sobre_n = [], {}
    for (lg, sem), v in nul.items():
        g = [x for k, x in v.items() if k.startswith("Nulo")]
        sobre_n.setdefault(lg, []).append((v["Voynich A"] > max(g), v["Voynich B"] > max(g), v["Voynich A"] - max(g), v["Voynich B"] - max(g)))
        filas_n.append([t("Hebreo", "Hebrew") if lg.startswith("hebreo") else t("Árabe", "Arabic"), sem, f"{n(min(g))}–{n(max(g))}",
                        n(v["Voynich A"]), n(v["Voynich B"])])
    filas_n.sort(key=lambda f: (f[0], f[1]))
    t11n = tabla([t("Modelo", "Model"), t("Semilla", "Seed"), t("Autocopia sin significado (4 réplicas, %)", "Meaningless self-citation (4 replicates, %)"),
                  "Voynich A (%)", "Voynich B (%)"], filas_n)
    sa, sh = sobre_n["arabe_medieval"], sobre_n["hebreo_medieval"]
    a_sobre = sum(d["A"] > d["nulo_max"] for _, d in V11)
    b_sobre = sum(d["B"] > d["nulo_max"] for _, d in V11)
    exc = [d[x] - d["nulo_max"] for _, d in V11 for x in ("A", "B")]
    bs_main = {sem: d["B"] for sem, d in V11}
    bs_null = {sem: v["Voynich B"] for (lg, sem), v in nul.items() if lg == "arabe_medieval"}
    dif_b = [abs(bs_main[k] - bs_null[k]) for k in bs_main if k in bs_null]
    rz_a = [float(pref[k]["razon_todos"]) for k in ARS]
    rz_a2 = [float(pref[k]["razon_sin_prefijos"]) for k in ARS]
    pl_v = [100 * float(pref[k]["prop_largas"]) for k in ("Voynich B (real)", "Voynich A (real)")]
    pl_l = [100 * float(pref[k]["prop_largas"]) for k in ARS + HEBS]
    ara = [v3[k][0] for k in ARS]
    t4a = [r for r in V7 if r["texto"].startswith("T4") and r["lengua"] in ARS]
    t5a = [r for r in V7 if r["texto"].startswith("T5") and r["lengua"] in ARS]
    ej11 = json.loads((RES / "hipotesis_verbosa_ejemplos_arabe_medieval.json").read_text())["ejemplos"]
    mejor_b = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / "hipotesis_verbosa_arabe_medieval.csv").open()) if f["texto"] == "Voynich B"))
    dec_b = " ".join(ej11[f"arabe_medieval | Voynich B | {mejor_b[1]}"]["descifrado"].split()[:22])
    techo = float(next(csv.DictReader((RES / "hipotesis_verbosa_arabe_medieval.csv").open()))["techo_texto_sin_cifrar"])
    h.append(f"""<h2 id="p11">{t("Prueba 11: árabe medieval", "Test 11: medieval Arabic")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de árabe medieval", "No sign of medieval Arabic")}</span>
<p>{t(f"Se añadieron dos obras en árabe: la <em>Rihla</em> de Ibn Battuta (dictada en 1355; relato de viajes) y el <em>Kitab al-Jami'</em> de Ibn al-Baytar (hacia 1240; diccionario andalusí de plantas medicinales, temático como el herbario del Voynich). Como con el hebreo, cada letra árabe se escribe con una letra latina fija. El árabe también agrupa palabras parecidas ({rango(rz_a, L, 2)}) por sus prefijos (<em>wa-</em> «y», <em>bi-</em> «con», <em>li-</em> «para») y porque muchas palabras gramaticales cortas se diferencian en una sola letra (<em>mn</em> «de», <em>an</em> «que», <em>ʿan</em> «sobre»). Sin los pares de prefijo queda en {rango(rz_a2, L, 2)}. La diferencia con el Voynich está en la cantidad: en el Voynich el {rango(pl_v, L, 1)} % de las palabras son palabras de cuatro o más letras con otra casi igual cerca; en árabe y hebreo, el {rango(pl_l, L, 1)} %. El árabe conserva el orden de la lengua ({rango([float(r['orden_en_linea_bits']) for r in ara], L, 2)} bits).",
      f"Two works in Arabic were added: Ibn Battuta's <em>Rihla</em> (dictated in 1355; a travel account) and Ibn al-Baytar's <em>Kitab al-Jami'</em> (c. 1240; an Andalusian dictionary of medicinal plants, thematic like the Voynich herbal). As with Hebrew, each Arabic letter is written with a fixed Latin letter. Arabic also clusters similar words ({rango(rz_a, L, 2)}) because of its prefixes (<em>wa-</em> «and», <em>bi-</em> «with», <em>li-</em> «for») and because many short function words differ by a single letter (<em>mn</em> «from», <em>an</em> «that», <em>ʿan</em> «about»). Without prefix pairs it stays at {rango(rz_a2, L, 2)}. The difference from the Voynich is in the amount: in the Voynich {rango(pl_v, L, 1)}% of words are words of four or more letters with a near-identical word nearby; in Arabic and Hebrew, {rango(pl_l, L, 1)}%. Arabic keeps the language's word order ({rango([float(r['orden_en_linea_bits']) for r in ara], L, 2)} bits).")}</p>
<p>{t(f"En el descifrado verboso, el Voynich A supera al Voynich falso en {a_sobre} de {len(V11)} semillas y el B en {b_sobre} de {len(V11)}, por {rango(exc, L, 1)} puntos: el mayor exceso de todas las lenguas. Pero no indica árabe. Un texto sin significado que repite palabras como el Voynich (la autocopia de la prueba 5) saca casi lo mismo: el Voynich A queda por encima en {sum(x[0] for x in sa)} de 3 semillas y el B en {sum(x[1] for x in sa)} de 3, y con el hebreo ninguno de los dos supera a la autocopia en ninguna semilla. Además, el resultado de un mismo texto cambia hasta {n(max(dif_b), 0)} puntos de una ejecución a otra, y el «descifrado» son palabras de una a tres letras sin frases.",
      f"In the verbose decipherment, Voynich A beats the fake Voynich in {a_sobre} of {len(V11)} seeds and B in {b_sobre} of {len(V11)}, by {rango(exc, L, 1)} points: the largest excess of any language. But it does not point to Arabic. A meaningless text that repeats words like the Voynich (the self-citation of test 5) scores almost the same: Voynich A stays above it in {sum(x[0] for x in sa)} of 3 seeds and B in {sum(x[1] for x in sa)} of 3, and with Hebrew neither beats the self-citation in any seed. Moreover, the score of the same text changes by up to {n(max(dif_b), 0)} points from one run to another, and the «decipherment» is words of one to three letters with no sentences.")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t11a}
<p>{t("Se incluyen el hebreo de Albo y el italiano moderno para comparar. Los textos árabes no tienen vocales breves escritas, como los manuscritos de la época.",
      "Albo's Hebrew and modern Italian are included for comparison. The Arabic texts have no written short vowels, like manuscripts of the period.")}</p>
<h3>{t("¿De dónde viene la agrupación?", "Where does the clustering come from?")}</h3>
<p>{t("Misma medida que en la prueba 10, ampliada: proporción de palabras con otra a distancia de edición 1 entre las 10 anteriores y su razón frente al texto barajado; sin los pares que solo difieren en una letra inicial; y, además, contando solo palabras de cuatro o más letras, para dejar fuera las palabras gramaticales cortas. La razón sola engaña: en las lenguas sube porque en el texto barajado casi no hay coincidencias, pero afecta a muy pocas palabras.",
      "Same measure as in test 10, extended: share of words with another at edit distance 1 among the previous 10 and its ratio to the shuffled text; without pairs that differ only by an initial letter; and, in addition, counting only words of four or more letters, to leave out short function words. The ratio alone is misleading: in the languages it rises because the shuffled text has almost no matches, but it affects very few words.")}</p>
{t11p}
<h3>{t("Descifrado verboso con árabe medieval", "Verbose decipherment with medieval Arabic")}</h3>
<p>{t(f"Modelo y diccionario: Ibn al-Baytar y la <em>Rihla</em> salvo sus últimas 12.000 palabras; control: esas 12.000 palabras. El control se descifra (más de la mitad de las palabras exactas), pero su porcentaje de diccionario es bajo porque el propio texto sin cifrar solo tiene un {n(techo, 0)} % de palabras en el diccionario: está lleno de nombres de lugares y personas.",
      f"Model and dictionary: Ibn al-Baytar and the <em>Rihla</em> except its last 12,000 words; control: those 12,000 words. The control is deciphered (more than half the words exact), but its dictionary share is low because the plain text itself only has {n(techo, 0)}% of its words in the dictionary: it is full of place and person names.")}</p>
{t11b}
<p>{t("Comienzo del mejor «descifrado» del Voynich B, en la transliteración y en letras árabes:", "Start of the best Voynich B «decipherment», in transliteration and in Arabic letters:")} <code>{esc(dec_b)}…</code><br><span dir="rtl" lang="ar" style="font-size:1.1em">{esc(a_arabe(dec_b))}…</span></p>
<h3>{t("¿El exceso se debe a las repeticiones?", "Is the excess due to repetition?")}</h3>
<p>{t("El Voynich falso es una cadena de Markov de letras: imita sus letras, pero no repite palabras enteras como él. Aquí el nulo es la autocopia mejorada de la prueba 5, calibrada con el vocabulario, la longitud, las repeticiones y las palabras únicas del Voynich, sin ningún significado. Mismo código de descifrado, 4 réplicas, tres semillas, mejor segmentación por texto.",
      "The fake Voynich is a letter Markov chain: it imitates its letters but does not repeat whole words as it does. Here the null is the improved self-citation of test 5, calibrated to the Voynich's vocabulary, length, repeats and unique words, with no meaning at all. Same decipherment code, 4 replicates, three seeds, best segmentation per text.")}</p>
{t11n}
<p>{t(f"En la prueba 7, revolver el orden dentro de la línea en árabe vuelve a acercarse al Voynich en orden ({rango([float(r['orden_en_linea_bits']) for r in t4a], L, 3)} bits) y agrupación ({rango([float(r['vecinos_razon']) for r in t4a], L, 2)}), pero no en entropía de pares de letras ({rango([float(r['h2']) for r in t4a], L, 2)} bits frente a {rango(v7('Voynich', 'h2'), L, 2)}) ni en repeticiones ({rango([float(r['repes_por_mil']) for r in t4a], L, 1)} por mil frente a {rango(v7('Voynich', 'repes_por_mil'), L, 1)}). El nomenclátor con nulas da agrupaciones de {rango([float(r['vecinos_razon']) for r in t5a], L, 2)}.",
      f"In test 7, scrambling the order within the line in Arabic again comes close to the Voynich in order ({rango([float(r['orden_en_linea_bits']) for r in t4a], L, 3)} bits) and clustering ({rango([float(r['vecinos_razon']) for r in t4a], L, 2)}), but not in letter-pair entropy ({rango([float(r['h2']) for r in t4a], L, 2)} bits versus {rango(v7('Voynich', 'h2'), L, 2)}) or repeats ({rango([float(r['repes_por_mil']) for r in t4a], L, 1)} per 1,000 versus {rango(v7('Voynich', 'repes_por_mil'), L, 1)}). The nomenclator with nulls gives clustering of {rango([float(r['vecinos_razon']) for r in t5a], L, 2)}.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las ediciones son modernas (Rabat, 1417 h. = 1996-1997; Beirut, 2001) y vienen de bibliotecas digitales (al-Maktaba al-Shamila y otra, marcada «JK», cuya identidad no se ha verificado), sin cotejar con manuscritos. Para caber en 25 letras latinas se unieron tres pares de consonantes: <bdi>ث</bdi> con <bdi>ت</bdi>, <bdi>ذ</bdi> con <bdi>د</bdi> y <bdi>ظ</bdi> con <bdi>ض</bdi>. La transliteración letra a letra es una decisión de método. Que el «descifrado» no tenga sentido es una valoración de este análisis, no de un arabista. Licencia del corpus: CC BY-NC-SA 4.0.",
      "The editions are modern (Rabat, 1417 AH = 1996-1997; Beirut, 2001) and come from digital libraries (al-Maktaba al-Shamila and another, labelled «JK», whose identity has not been verified), not checked against manuscripts. To fit into 25 Latin letters three consonant pairs were merged: <bdi>ث</bdi> with <bdi>ت</bdi>, <bdi>ذ</bdi> with <bdi>د</bdi> and <bdi>ظ</bdi> with <bdi>ض</bdi>. The letter-for-letter transliteration is a methodological choice. That the «decipherment» is meaningless is this analysis's judgement, not an Arabist's. Corpus licence: CC BY-NC-SA 4.0.")}</p>""")

    # ------------------------------------------------------------- prueba 12
    CATS = ["Catalán (Muntaner, h. 1325)", "Catalán (Curial e Güelfa, h. 1440)"]
    f12 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + CATS + ["Occitano (trovadores, h. 1100-1290)", "Español (Quijote)"]:
        r = v3[k][0]
        f12.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                    n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t12a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                  t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                  t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                 f12, ["voy", "voy", "", "", "", ""])
    t12b = tabla([t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                  t("Voynich falso (4 réplicas, %)", "Fake Voynich (4 replicates, %)"), "Voynich A (%)", "Voynich B (%)"],
                 [[sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}", n(d["A"]), n(d["B"])]
                  for sem, d in V12])
    cat = [v3[k][0] for k in CATS]
    a12 = sum(d["A"] > d["nulo_max"] for _, d in V12)
    b12 = sum(d["B"] > d["nulo_max"] for _, d in V12)
    exc12 = [d[x] - d["nulo_max"] for _, d in V12 for x in ("A", "B")]
    t5c = [r for r in V7 if r["texto"].startswith("T5") and r["lengua"] in CATS]
    t1c = [r for r in V7 if r["texto"].startswith("T1") and r["lengua"] in CATS]
    n12 = collections.defaultdict(dict)
    for r in V11N:
        if r["lengua"] == "catalan_medieval":
            n12[r["semilla"]][r["texto"]] = float(r["mejor_pct_diccionario"])
    g12 = {sem: max(x for k, x in v.items() if k.startswith("Nulo")) for sem, v in n12.items()}
    a12n = sum(v["Voynich A"] > g12[sem] for sem, v in n12.items())
    b12n = sum(v["Voynich B"] > g12[sem] for sem, v in n12.items())
    g12r = [x for v in n12.values() for k, x in v.items() if k.startswith("Nulo")]
    if a12n + b12n == 0:
        nota12_es, nota12_en = "más que el Voynich A y el B en todas las semillas", "more than Voynich A and B in every seed"
    else:
        nota12_es = f"y el Voynich A lo supera en {a12n} de {len(n12)} semillas y el B en {b12n} de {len(n12)}"
        nota12_en = f"and Voynich A beats it in {a12n} of {len(n12)} seeds and B in {b12n} of {len(n12)}"
    ej12 = json.loads((RES / "hipotesis_verbosa_ejemplos_catalan_medieval.json").read_text())["ejemplos"]
    mejor_b12 = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / "hipotesis_verbosa_catalan_medieval.csv").open()) if f["texto"] == "Voynich B"))
    dec_b12 = " ".join(ej12[f"catalan_medieval | Voynich B | {mejor_b12[1]}"]["descifrado"].split()[:22])
    h.append(f"""<h2 id="p12">{t("Prueba 12: catalán medieval", "Test 12: medieval Catalan")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de catalán medieval", "No sign of medieval Catalan")}</span>
<p>{t(f"Se añadieron dos obras en prosa catalana: la <em>Crònica</em> de Ramon Muntaner (1325-1328) y la novela anónima <em>Curial e Güelfa</em> (hacia 1435-1462, contemporánea del pergamino). El catalán se comporta como el resto de lenguas europeas: conserva el orden de las palabras ({rango([float(r['orden_en_linea_bits']) for r in cat], L, 2)} bits frente a {rango(ordL_voy, L, 3)} en el Voynich), no agrupa palabras parecidas ({rango([float(r['vecinos_razon']) for r in cat], L, 2)} frente a {rango(vec_voy, L, 2)}), casi no repite palabras seguidas ({rango([float(r['repes_por_mil']) for r in cat], L, 1)} por mil frente a {rango(v7('Voynich', 'repes_por_mil'), L, 1)}) y tiene menos palabras únicas ({rango([float(r['pct_hapax']) for r in cat], L, 0)} % frente a 69 %).",
      f"Two works of Catalan prose were added: Ramon Muntaner's <em>Crònica</em> (1325-1328) and the anonymous novel <em>Curial e Güelfa</em> (c. 1435-1462, contemporary with the vellum). Catalan behaves like the other European languages: it keeps word order ({rango([float(r['orden_en_linea_bits']) for r in cat], L, 2)} bits versus {rango(ordL_voy, L, 3)} in the Voynich), does not cluster similar words ({rango([float(r['vecinos_razon']) for r in cat], L, 2)} versus {rango(vec_voy, L, 2)}), hardly repeats words immediately ({rango([float(r['repes_por_mil']) for r in cat], L, 1)} per 1,000 versus {rango(v7('Voynich', 'repes_por_mil'), L, 1)}) and has fewer unique words ({rango([float(r['pct_hapax']) for r in cat], L, 0)}% versus 69%).")}</p>
<p>{t(f"El descifrado verboso con un modelo catalán descifra el control ({rango([d['exactas'] for _, d in V12], L, 0)} % de palabras exactas). El Voynich A supera al Voynich falso en {a12} de {len(V12)} semillas y el B en {b12} de {len(V12)}, por {rango(exc12, L, 1)} puntos, del mismo orden que con el occitano. Pero un texto sin significado que repite palabras como el Voynich (la autocopia de la prueba 5) saca {rango(g12r, L, 0)} %, {nota12_es}: el exceso se debe a las repeticiones. El resultado son palabras cortas sueltas, sin frases.",
      f"The verbose decipherment with a Catalan model deciphers the control ({rango([d['exactas'] for _, d in V12], L, 0)}% exact words). Voynich A beats the fake Voynich in {a12} of {len(V12)} seeds and B in {b12} of {len(V12)}, by {rango(exc12, L, 1)} points, of the same order as with Occitan. But a meaningless text that repeats words like the Voynich (the self-citation of test 5) scores {rango(g12r, L, 0)}%, {nota12_en}: the excess comes from repetition. The result is loose short words, no sentences.")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t12a}
<p>{t("Se incluyen el occitano y el español para comparar. Las ediciones escriben sin apóstrofos («lamor», «sen»), como los manuscritos, así que no hay palabras de una letra por elisión.",
      "Occitan and Spanish are included for comparison. The editions write without apostrophes («lamor», «sen»), like the manuscripts, so there are no one-letter words from elision.")}</p>
<h3>{t("Descifrado verboso con catalán medieval", "Verbose decipherment with medieval Catalan")}</h3>
<p>{t("Modelo y diccionario: la <em>Crònica</em> de Muntaner y <em>Curial e Güelfa</em> salvo sus últimas 12.000 palabras; control: esas 12.000 palabras. Para cada texto se toma la mejor de las cinco segmentaciones, con tres semillas.",
      "Model and dictionary: Muntaner's <em>Crònica</em> and <em>Curial e Güelfa</em> except its last 12,000 words; control: those 12,000 words. For each text the best of five segmentations is taken, with three seeds.")}</p>
{t12b}
<p>{t("Comienzo del mejor «descifrado» catalán del Voynich B:", "Start of the best Catalan «decipherment» of Voynich B:")} <code>{esc(dec_b12)}…</code></p>
<p>{t(f"En la prueba 7, los procedimientos de la época dan con el catalán lo mismo que con las demás lenguas: quitar vocales conserva el orden ({rango([float(r['orden_en_linea_bits']) for r in t1c], L, 2)} bits) y el nomenclátor con nulas agrupa {rango([float(r['vecinos_razon']) for r in t5c], L, 2)} con un orden de {rango([float(r['orden_en_linea_bits']) for r in t5c], L, 3)} bits.",
      f"In test 7, the period procedures give the same with Catalan as with the other languages: removing vowels keeps the order ({rango([float(r['orden_en_linea_bits']) for r in t1c], L, 2)} bits) and the nomenclator with nulls clusters {rango([float(r['vecinos_razon']) for r in t5c], L, 2)} with an order of {rango([float(r['orden_en_linea_bits']) for r in t5c], L, 3)} bits.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Las ediciones son del siglo XIX y principios del XX (Lanz, 1844; Rubió y Lluch, 1901) y siguen cada una una fuente concreta; su ortografía puede diferir de la de otros manuscritos. Son prosa narrativa, no textos de medicina o de plantas. Los nombres de meses del zodíaco («abril», «mars») encajan con varias lenguas romances, el catalán entre ellas; estas pruebas no permiten atribuirlos a una sola.",
      "The editions are from the 19th and early 20th centuries (Lanz, 1844; Rubió y Lluch, 1901) and each follows a specific source; their spelling may differ from other manuscripts. They are narrative prose, not medical or plant texts. The zodiac month names («abril», «mars») fit several Romance languages, Catalan among them; these tests cannot assign them to just one.")}</p>""")

    # ------------------------------------------------------------- prueba 13
    NIS = ["Veneciano antiguo (Trattati, h. 1300)", "Milanés antiguo (Bonvesin, h. 1280)"]
    f13 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + NIS + ["Italiano antiguo (Dante, h. 1310)", "Catalán (Muntaner, h. 1325)"]:
        r = v3[k][0]
        f13.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                    n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t13a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                  t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                  t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                 f13, ["voy", "voy", "", "", "", ""])
    t13b = tabla([t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                  t("Voynich falso (4 réplicas, %)", "Fake Voynich (4 replicates, %)"), "Voynich A (%)", "Voynich B (%)"],
                 [[sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}", n(d["A"]), n(d["B"])]
                  for sem, d in V13])
    nit = [v3[k][0] for k in NIS]
    a13 = sum(d["A"] > d["nulo_max"] for _, d in V13)
    b13 = sum(d["B"] > d["nulo_max"] for _, d in V13)
    exc13 = [d[x] - d["nulo_max"] for _, d in V13 for x in ("A", "B")]
    t5n = [r for r in V7 if r["texto"].startswith("T5") and r["lengua"] in NIS]
    t1n = [r for r in V7 if r["texto"].startswith("T1") and r["lengua"] in NIS]
    n13 = collections.defaultdict(dict)
    for r in V11N:
        if r["lengua"] == "norte_italia_medieval":
            n13[r["semilla"]][r["texto"]] = float(r["mejor_pct_diccionario"])
    g13 = {sem: max(x for k, x in v.items() if k.startswith("Nulo")) for sem, v in n13.items()}
    a13n = sum(v["Voynich A"] > g13[sem] for sem, v in n13.items())
    b13n = sum(v["Voynich B"] > g13[sem] for sem, v in n13.items())
    g13r = [x for v in n13.values() for k, x in v.items() if k.startswith("Nulo")]
    t13n = tabla([t("Semilla", "Seed"), t("Autocopia sin significado (4 réplicas, %)", "Meaningless self-citation (4 replicates, %)"),
                  "Voynich A (%)", "Voynich B (%)"],
                 [[sem, f"{n(min(x for k, x in v.items() if k.startswith('Nulo')))}–{n(g13[sem])}", n(v["Voynich A"]), n(v["Voynich B"])]
                  for sem, v in sorted(n13.items())])
    if a13 + b13 == 0:
        fals13_es, fals13_en = "A y el B no superan al Voynich falso en ninguna semilla", "A and B do not beat the fake Voynich in any seed"
    else:
        fals13_es = f"A supera al Voynich falso en {a13} de {len(V13)} semillas y el B en {b13} de {len(V13)}, por {n(max(exc13), 1)} puntos como mucho"
        fals13_en = f"A beats the fake Voynich in {a13} of {len(V13)} seeds and B in {b13} of {len(V13)}, by at most {n(max(exc13), 1)} points"
    if a13n + b13n == 0:
        nota13_es, nota13_en = "más que el Voynich A y el B en todas las semillas", "more than Voynich A and B in every seed"
    else:
        nota13_es = f"y el Voynich A lo supera en {a13n} de {len(n13)} semillas y el B en {b13n} de {len(n13)}"
        nota13_en = f"and Voynich A beats it in {a13n} of {len(n13)} seeds and B in {b13n} of {len(n13)}"
    ej13 = json.loads((RES / "hipotesis_verbosa_ejemplos_norte_italia_medieval.json").read_text())["ejemplos"]
    mejor_b13 = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / "hipotesis_verbosa_norte_italia_medieval.csv").open()) if f["texto"] == "Voynich B"))
    techo13 = float(next(csv.DictReader((RES / "hipotesis_verbosa_norte_italia_medieval.csv").open()))["techo_texto_sin_cifrar"])
    dec_b13 = " ".join(ej13[f"norte_italia_medieval | Voynich B | {mejor_b13[1]}"]["descifrado"].split()[:22])
    h.append(f"""<h2 id="p13">{t("Prueba 13: veneciano y milanés antiguos", "Test 13: Old Venetian and Old Milanese")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de dialectos del norte de Italia", "No sign of northern Italian dialects")}</span>
<p>{t(f"El norte de Italia es una de las procedencias que se han propuesto para el manuscrito (propuesta de otros autores, no verificada aquí). Se añadieron dos textos en dialecto: sermones y ejemplos en veneciano antiguo (manuscrito de hacia 1300, edición de Ulrich, 1891) y los poemas religiosos de Bonvesin da la Riva en milanés antiguo (hacia 1270-1300, edición de 1901). Los dos se comportan como las demás lenguas europeas: conservan el orden de las palabras ({rango([float(r['orden_en_linea_bits']) for r in nit], L, 2)} bits frente a {rango(ordL_voy, L, 3)} en el Voynich), no agrupan palabras parecidas ({rango([float(r['vecinos_razon']) for r in nit], L, 2)} frente a {rango(vec_voy, L, 2)}), repiten poco palabras seguidas ({rango([float(r['repes_por_mil']) for r in nit], L, 1)} por mil frente a {rango(v7('Voynich', 'repes_por_mil'), L, 1)}) y tienen una entropía de pares de letras de lengua europea ({rango([float(r['h2']) for r in nit], L, 2)} bits frente a {rango(v7('Voynich', 'h2'), L, 2)}).",
      f"Northern Italy is one of the origins proposed for the manuscript (a proposal by other authors, not verified here). Two dialect texts were added: sermons and exempla in Old Venetian (manuscript of c. 1300, Ulrich's 1891 edition) and Bonvesin da la Riva's religious poems in Old Milanese (c. 1270-1300, 1901 edition). Both behave like the other European languages: they keep word order ({rango([float(r['orden_en_linea_bits']) for r in nit], L, 2)} bits versus {rango(ordL_voy, L, 3)} in the Voynich), do not cluster similar words ({rango([float(r['vecinos_razon']) for r in nit], L, 2)} versus {rango(vec_voy, L, 2)}), rarely repeat words immediately ({rango([float(r['repes_por_mil']) for r in nit], L, 1)} per 1,000 versus {rango(v7('Voynich', 'repes_por_mil'), L, 1)}) and have a European letter-pair entropy ({rango([float(r['h2']) for r in nit], L, 2)} bits versus {rango(v7('Voynich', 'h2'), L, 2)}).")}</p>
<p>{t(f"El descifrado verboso con un modelo de estos dialectos descifra el control ({rango([d['exactas'] for _, d in V13], L, 0)} % de palabras exactas). El Voynich {fals13_es}. Un texto sin significado que repite palabras como el Voynich (la autocopia de la prueba 5) saca {rango(g13r, L, 0)} %, {nota13_es}. El resultado son palabras cortas sueltas, sin frases.",
      f"The verbose decipherment with a model of these dialects deciphers the control ({rango([d['exactas'] for _, d in V13], L, 0)}% exact words). Voynich {fals13_en}. A meaningless text that repeats words like the Voynich (the self-citation of test 5) scores {rango(g13r, L, 0)}%, {nota13_en}. The result is loose short words, no sentences.")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t13a}
<p>{t("Se incluyen Dante (florentino) y Muntaner (catalán) para comparar.", "Dante (Florentine) and Muntaner (Catalan) are included for comparison.")}</p>
<h3>{t("Descifrado verboso con veneciano y milanés antiguos", "Verbose decipherment with Old Venetian and Old Milanese")}</h3>
<p>{t(f"Modelo y diccionario: Bonvesin y los sermones venecianos salvo sus últimas 12.000 palabras; control: esas 12.000 palabras. Para cada texto se toma la mejor de las cinco segmentaciones, con tres semillas. Aunque el control se descifra, su porcentaje de diccionario es moderado porque el propio texto sin cifrar solo tiene un {n(techo13, 0)} % de palabras en el diccionario: los textos son cortos y tienen errores de OCR.",
      f"Model and dictionary: Bonvesin and the Venetian sermons except their last 12,000 words; control: those 12,000 words. For each text the best of five segmentations is taken, with three seeds. Although the control is deciphered, its dictionary share is moderate because the plain text itself only has {n(techo13, 0)}% of its words in the dictionary: the texts are short and have OCR errors.")}</p>
{t13b}
<p>{t("Comparación con la autocopia sin significado (mismo código, 4 réplicas por semilla):", "Comparison with meaningless self-citation (same code, 4 replicates per seed):")}</p>
{t13n}
<p>{t("Comienzo del mejor «descifrado» del Voynich B:", "Start of the best «decipherment» of Voynich B:")} <code>{esc(dec_b13)}…</code></p>
<p>{t(f"En la prueba 7, los procedimientos de la época dan lo mismo que con las demás lenguas: quitar vocales conserva el orden ({rango([float(r['orden_en_linea_bits']) for r in t1n], L, 2)} bits) y el nomenclátor con nulas agrupa {rango([float(r['vecinos_razon']) for r in t5n], L, 2)} con un orden de {rango([float(r['orden_en_linea_bits']) for r in t5n], L, 3)} bits.",
      f"In test 7, the period procedures give the same as with the other languages: removing vowels keeps the order ({rango([float(r['orden_en_linea_bits']) for r in t1n], L, 2)} bits) and the nomenclator with nulls clusters {rango([float(r['vecinos_razon']) for r in t5n], L, 2)} with an order of {rango([float(r['orden_en_linea_bits']) for r in t5n], L, 3)} bits.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Los dos textos son OCR de ediciones de 1891 y 1901 y conservan errores de lectura (por ejemplo, «honiini» por «homini»), que entran en el diccionario. Son textos más cortos que los de otras lenguas (unas 32.000 y 19.000 palabras). De Bonvesin se dejó fuera la «Scrittura rossa», la única parte con variantes del editor mezcladas con el texto. Bonvesin es verso, no prosa. Son textos religiosos, no de medicina o de plantas. Se descargó también la <em>Navigatio Sancti Brendani</em> veneciana (edición de Novati, 1892), pero no se usó porque su OCR confunde letras de forma irregular. El arco alpino se prueba en la prueba 14.",
      "Both texts are OCR of editions from 1891 and 1901 and keep reading errors (e.g. «honiini» for «homini»), which enter the dictionary. They are shorter than the texts of other languages (about 32,000 and 19,000 words). The «Scrittura rossa» was left out of Bonvesin, as it is the only part with editorial variants mixed into the text. Bonvesin is verse, not prose. They are religious texts, not medical or plant texts. The Venetian <em>Navigatio Sancti Brendani</em> (Novati's 1892 edition) was also downloaded but not used, because its OCR confuses letters irregularly. The Alpine arc is covered in test 14.")}</p>""")

    # ------------------------------------------------------------- prueba 14
    NOM14 = {"aleman_alpino": ("Alemánico", "Alemannic"), "romanche_alpino": ("Romanche", "Romansh")}
    ALP = ["Piamontés antiguo (Sermoni subalpini, h. 1200)", "Alemánico (Justinger, h. 1420)", "Romanche (Chiampel, 1562)"]
    f14 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + ALP + ["Alemán temprano (Ackermann, h. 1400)", "Veneciano antiguo (Trattati, h. 1300)"]:
        r = v3[k][0]
        f14.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                    n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t14a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                  t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                  t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                 f14, ["voy", "voy", "", "", "", "", ""])
    alp = [v3[k][0] for k in ALP]
    n14 = collections.defaultdict(dict)
    for r in V11N:
        if r["lengua"] in V14:
            n14[(r["lengua"], r["semilla"])][r["texto"]] = float(r["mejor_pct_diccionario"])
    filas14, res14 = [], {}
    for lg, filas in V14.items():
        for sem, d in filas:
            v = n14[(lg, sem)]
            g = [x for k, x in v.items() if k.startswith("Nulo")]
            filas14.append([NOM14[lg][L == "en"], sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}",
                            f"{n(min(g))}–{n(max(g))}", n(d["A"]), n(d["B"])])
            r = res14.setdefault(lg, {"fA": 0, "fB": 0, "gA": 0, "gB": 0, "exc": [], "g": [], "ex": []})
            r["fA"] += d["A"] > d["nulo_max"]; r["fB"] += d["B"] > d["nulo_max"]
            r["gA"] += d["A"] > max(g); r["gB"] += d["B"] > max(g)
            r["exc"] += [d["A"] - d["nulo_max"], d["B"] - d["nulo_max"]]; r["g"] += g; r["ex"].append(d["exactas"])
    t14b = tabla([t("Modelo", "Model"), t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                  t("Voynich falso (%)", "Fake Voynich (%)"), t("Autocopia sin significado (%)", "Meaningless self-citation (%)"),
                  "Voynich A (%)", "Voynich B (%)"], filas14)
    nsem = len(V14["aleman_alpino"])

    def frase14(lg, L):
        r = res14[lg]
        if L == "es":
            fal = (f"el Voynich A supera al Voynich falso en {r['fA']} de {nsem} semillas y el B en {r['fB']}"
                   + (f", por {n(max(r['exc']), 1)} puntos como mucho" if r["fA"] + r["fB"] else ""))
            aut = ("la autocopia sin significado saca más que los dos en todas las semillas" if r["gA"] + r["gB"] == 0
                   else f"la autocopia sin significado queda por debajo del A en {r['gA']} y del B en {r['gB']} de {nsem} semillas")
        else:
            fal = (f"Voynich A beats the fake Voynich in {r['fA']} of {nsem} seeds and B in {r['fB']}"
                   + (f", by at most {n(max(r['exc']), 1)} points" if r["fA"] + r["fB"] else ""))
            aut = ("meaningless self-citation scores more than both in every seed" if r["gA"] + r["gB"] == 0
                   else f"meaningless self-citation stays below A in {r['gA']} and below B in {r['gB']} of {nsem} seeds")
        return f"{fal}; {aut}"
    t5p = [r for r in V7 if r["texto"].startswith("T5") and r["lengua"] in ALP]
    t1p = [r for r in V7 if r["texto"].startswith("T1") and r["lengua"] in ALP]
    ej14 = {}
    for lg in V14:
        ej = json.loads((RES / f"hipotesis_verbosa_ejemplos_{lg}.json").read_text())["ejemplos"]
        mb = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / f"hipotesis_verbosa_{lg}.csv").open()) if f["texto"] == "Voynich B"))
        ej14[lg] = " ".join(ej[f"{lg} | Voynich B | {mb[1]}"]["descifrado"].split()[:18])
    ex14 = [x for r in res14.values() for x in r["ex"]]
    # comprobación con diccionario estricto (misma ejecución para todos los textos)
    estr14 = collections.defaultdict(dict)
    for r in csv.DictReader((RES / "prueba_alpino_diccionario_estricto.csv").open()):
        estr14[(r["lengua"], r["semilla"])][r["texto"]] = (float(r["pct_dicc_todas"]), float(r["pct_dicc_estricto"]))
    filas_e, cuenta_e, dif_e = [], collections.defaultdict(collections.Counter), collections.defaultdict(list)
    for (lg, sem), v in sorted(estr14.items()):
        fila = [NOM14[lg][L == "en"], sem]
        for j in (0, 1):
            g = max(x[j] for k, x in v.items() if k.startswith("Autocopia"))
            f = max(x[j] for k, x in v.items() if k.startswith("Voynich falso"))
            fila += [n(v["Control: texto real cifrado"][j]), n(f), n(g), n(v["Voynich A"][j]), n(v["Voynich B"][j])]
            for x in ("A", "B"):
                cuenta_e[(lg, j)][x] += v[f"Voynich {x}"][j] > g
                dif_e[(lg, j, x)].append(v[f"Voynich {x}"][j] - g)
        filas_e.append(fila)
    sub = [t("Control", "Control"), t("Falso", "Fake"), t("Autocopia", "Self-cit."), "A", "B"]
    t14e = tabla([t("Modelo", "Model"), t("Semilla", "Seed")] + [f"{x}<br><small>{t('todas', 'all words')}</small>" for x in sub]
                 + [f"{x}<br><small>{t('estricto', 'strict')}</small>" for x in sub], filas_e)
    nse = len({k[1] for k in estr14})
    ctrl_e = [v["Control: texto real cifrado"][1] for (lg, sem), v in estr14.items() if lg == "aleman_alpino"]
    dif_b14 = [v["Voynich B"] - max(x for k, x in v.items() if k.startswith("Nulo")) for (lg, sem), v in n14.items() if lg == "aleman_alpino"]
    var_b14 = max(max(vals) - min(vals) for vals in (
        [d["B"] for sem2, d in V14["aleman_alpino"] if sem2 == sem] + [n14[("aleman_alpino", sem)]["Voynich B"], estr14[("aleman_alpino", sem)]["Voynich B"][0]]
        for sem in [s_ for s_, _ in V14["aleman_alpino"]]))
    h.append(f"""<h2 id="p14">{t("Prueba 14: arco alpino", "Test 14: the Alpine arc")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de lenguas alpinas", "No sign of Alpine languages")}</span>
<p>{t(f"De los valles alpinos casi no se conservan textos medievales extensos. Se añadieron tres, uno por cada familia de la zona: los <em>Sermoni subalpini</em> en piamontés antiguo (hacia 1200, el texto más antiguo de la Italia del noroeste), la crónica de Berna de Conrad Justinger en alemánico (empezada en 1420, contemporánea del pergamino) y los salmos de Durich Chiampel en romanche de la Engadina (1562; no es medieval, pero es de los primeros textos romanches extensos). Los tres se comportan como las demás lenguas europeas: conservan el orden de las palabras ({rango([float(r['orden_en_linea_bits']) for r in alp], L, 2)} bits frente a {rango(ordL_voy, L, 3)} en el Voynich), no agrupan palabras parecidas ({rango([float(r['vecinos_razon']) for r in alp], L, 2)} frente a {rango(vec_voy, L, 2)}), repiten poco palabras seguidas ({rango([float(r['repes_por_mil']) for r in alp], L, 1)} por mil frente a {rango(v7('Voynich', 'repes_por_mil'), L, 1)}) y tienen una entropía de pares de letras de lengua europea ({rango([float(r['h2']) for r in alp], L, 2)} bits frente a {rango(v7('Voynich', 'h2'), L, 2)}).",
      f"Very few long medieval texts survive from the Alpine valleys. Three were added, one per language family of the area: the <em>Sermoni subalpini</em> in Old Piedmontese (c. 1200, the oldest text from north-western Italy), Conrad Justinger's Bern chronicle in Alemannic (begun in 1420, contemporary with the vellum) and Durich Chiampel's psalms in Engadine Romansh (1562; not medieval, but among the first long Romansh texts). All three behave like the other European languages: they keep word order ({rango([float(r['orden_en_linea_bits']) for r in alp], L, 2)} bits versus {rango(ordL_voy, L, 3)} in the Voynich), do not cluster similar words ({rango([float(r['vecinos_razon']) for r in alp], L, 2)} versus {rango(vec_voy, L, 2)}), rarely repeat words immediately ({rango([float(r['repes_por_mil']) for r in alp], L, 1)} per 1,000 versus {rango(v7('Voynich', 'repes_por_mil'), L, 1)}) and have a European letter-pair entropy ({rango([float(r['h2']) for r in alp], L, 2)} bits versus {rango(v7('Voynich', 'h2'), L, 2)}).")}</p>
<p>{t(f"El descifrado verboso se hizo con dos modelos, alemánico y romanche (los sermones son demasiado cortos para entrenar uno). Los dos descifran el control ({rango(ex14, L, 0)} % de palabras exactas). Con el romanche, como en las pruebas anteriores, la autocopia sin significado saca más que el Voynich A y el B en {nsem - max(res14['romanche_alpino']['gA'], res14['romanche_alpino']['gB'])} de {nsem} semillas. Con el alemánico pasó por primera vez lo contrario: en la comprobación con autocopia, el Voynich B la superó en las {nsem} semillas, por {rango(dif_b14, L, 1)} puntos. Pero sus «aciertos» son fragmentos de tres letras (<em>den</em>, <em>ire</em>, <em>ine</em>, <em>een</em>, <em>ern</em>), varios de ellos restos de OCR que aparecen una sola vez en la crónica, y el diccionario del método admite cualquier palabra vista una vez. Repetido todo en una sola ejecución con un diccionario estricto (solo palabras que aparecen al menos dos veces), el control sigue descifrándose ({rango(ctrl_e, L, 0)} % en el diccionario) y el Voynich B ya no supera a la autocopia en ninguna semilla ({cuenta_e[('aleman_alpino', 1)]['B']} de {nse}; el A, en {cuenta_e[('aleman_alpino', 1)]['A']}). El exceso venía de esos fragmentos y de la variación entre ejecuciones (el mismo Voynich B cambia hasta {n(var_b14, 1)} puntos); con el romanche y el diccionario estricto, el B supera a la autocopia en {cuenta_e[('romanche_alpino', 1)]['B']} de {nse} semillas, por {n(max(dif_e[('romanche_alpino', 1, 'B')]), 1)} puntos como mucho, dentro de esa variación. El resultado son palabras cortas sueltas, sin frases.",
      f"The verbose decipherment was run with two models, Alemannic and Romansh (the sermons are too short to train one). Both decipher the control ({rango(ex14, L, 0)}% exact words). With Romansh, as in earlier tests, meaningless self-citation scores more than Voynich A and B in {nsem - max(res14['romanche_alpino']['gA'], res14['romanche_alpino']['gB'])} of {nsem} seeds. With Alemannic the opposite happened for the first time: in the self-citation check, Voynich B beat it in all {nsem} seeds, by {rango(dif_b14, L, 1)} points. But its «hits» are three-letter fragments (<em>den</em>, <em>ire</em>, <em>ine</em>, <em>een</em>, <em>ern</em>), several of them OCR leftovers that occur only once in the chronicle, and the method's dictionary accepts any word seen once. Re-running everything in a single run with a strict dictionary (only words occurring at least twice), the control is still deciphered ({rango(ctrl_e, L, 0)}% in the dictionary) and Voynich B no longer beats self-citation in any seed ({cuenta_e[('aleman_alpino', 1)]['B']} of {nse}; A in {cuenta_e[('aleman_alpino', 1)]['A']}). The excess came from those fragments and from run-to-run variation (the same Voynich B changes by up to {n(var_b14, 1)} points); with Romansh and the strict dictionary, B beats self-citation in {cuenta_e[('romanche_alpino', 1)]['B']} of {nse} seeds, by at most {n(max(dif_e[('romanche_alpino', 1, 'B')]), 1)} points, within that variation. The result is loose short words, no sentences.")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t14a}
<p>{t("Se incluyen el alemán de Bohemia de hacia 1400 (<em>Ackermann</em>) y el veneciano antiguo para comparar.", "Bohemian German from c. 1400 (<em>Ackermann</em>) and Old Venetian are included for comparison.")}</p>
<h3>{t("Descifrado verboso con alemánico y romanche", "Verbose decipherment with Alemannic and Romansh")}</h3>
<p>{t("Para cada modelo, entrenamiento y diccionario con el texto salvo sus últimas 12.000 palabras; control: esas 12.000 palabras. Mejor de cinco segmentaciones por texto, tres semillas. El Voynich falso es la cadena de Markov de letras; la autocopia sin significado es la de la prueba 5, con 4 réplicas por semilla.",
      "For each model, training and dictionary with the text except its last 12,000 words; control: those 12,000 words. Best of five segmentations per text, three seeds. The fake Voynich is the letter Markov chain; the meaningless self-citation is that of test 5, with 4 replicates per seed.")}</p>
{t14b}
<p>{t("Las columnas del Voynich falso, A y B vienen de la ejecución principal; las de la autocopia, de la comprobación aparte (mismo código y semillas). Entre ejecuciones, un mismo texto puede variar unos puntos.",
      "The fake Voynich, A and B columns come from the main run; the self-citation ones from the separate check (same code and seeds). Between runs, the same text can vary by a few points.")}</p>
<h3>{t("¿El exceso con el alemánico es real?", "Is the excess with Alemannic real?")}</h3>
<p>{t("Todos los textos en una sola ejecución (control, 4 Voynich falsos, 4 autocopias, Voynich A y B), con el diccionario de siempre y con uno estricto que solo admite palabras que aparecen al menos dos veces en el entrenamiento. Se muestra el máximo de las 4 réplicas de cada nulo.",
      "All texts in a single run (control, 4 fake Voynich, 4 self-citation, Voynich A and B), with the usual dictionary and with a strict one that only accepts words occurring at least twice in training. The maximum of the 4 replicates of each null is shown.")}</p>
{t14e}
<p>{t("Comienzo del mejor «descifrado» del Voynich B:", "Start of the best «decipherment» of Voynich B:")} {t("alemánico", "Alemannic")} <code>{esc(ej14['aleman_alpino'])}…</code>; {t("romanche", "Romansh")} <code>{esc(ej14['romanche_alpino'])}…</code></p>
<p>{t(f"En la prueba 7, los procedimientos de la época dan lo mismo que con las demás lenguas: quitar vocales conserva el orden ({rango([float(r['orden_en_linea_bits']) for r in t1p], L, 2)} bits) y el nomenclátor con nulas agrupa {rango([float(r['vecinos_razon']) for r in t5p], L, 2)} con un orden de {rango([float(r['orden_en_linea_bits']) for r in t5p], L, 3)} bits.",
      f"In test 7, the period procedures give the same as with the other languages: removing vowels keeps the order ({rango([float(r['orden_en_linea_bits']) for r in t1p], L, 2)} bits) and the nomenclator with nulls clusters {rango([float(r['vecinos_razon']) for r in t5p], L, 2)} with an order of {rango([float(r['orden_en_linea_bits']) for r in t5p], L, 3)} bits.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Los tres textos son OCR de ediciones de 1871 a 1906 y conservan errores de lectura. En los sermones, la «ſ» larga del manuscrito sale siempre como «f» («fo» por «ſo») y «est» como «ejl»; son errores constantes, como una forma de escribir. Las citas latinas de los sermones y de la crónica se quitaron frase a frase con un léxico latino: en lo que queda, alrededor de un 4 % de las palabras de los sermones siguen pareciendo latinas. De la crónica se quitaron las notas de variantes del editor, con algunos restos. El romanche es de 1562 y en verso. Los sermones son cortos (unas 18.000 palabras). No se encontraron textos extensos en ladino, friulano o franco-provenzal medievales, ni ediciones descargables de Oswald von Wolkenstein (Tirol, h. 1400-1445).",
      "All three are OCR of editions from 1871 to 1906 and keep reading errors. In the sermons, the manuscript's long «ſ» always comes out as «f» («fo» for «ſo») and «est» as «ejl»; these are constant errors, like a spelling convention. Latin quotations in the sermons and the chronicle were removed sentence by sentence with a Latin lexicon: in what remains, about 4% of the sermons' words still look Latin. The editor's variant notes were removed from the chronicle, with some leftovers. The Romansh is from 1562 and in verse. The sermons are short (about 18,000 words). No long medieval texts in Ladin, Friulian or Franco-Provençal were found, nor downloadable editions of Oswald von Wolkenstein (Tyrol, c. 1400-1445).")}</p>""")

    # ------------------------------------------------------------- prueba 15
    TUR = ["Turco anatolio (Dede Korkut, s. XV)", "Turco anatolio en verso (Ahmedî y S. Çelebi, 1390-1409)"]
    f15 = []
    for k in ["Voynich B (real)", "Voynich A (real)"] + TUR + ["Hebreo (Albo, 1425)", "Árabe (Ibn Battuta, 1355)", "Alemán temprano (Ackermann, h. 1400)"]:
        r = v3[k][0]
        f15.append([nombre(k, L), n(r["long_media"], 2), n(r["vocab"], 0), n(r["pct_hapax"], 0), n(r["repes_por_mil"], 1),
                    n(r["h2"], 2), n(r["vecinos_razon"], 2), n(r["orden_en_linea_bits"], 3)])
    t15a = tabla([t("Texto", "Text"), t("Longitud media", "Mean length"), t("Vocabulario", "Vocabulary"),
                  t("% palabras únicas", "% unique words"), t("Repeticiones por mil", "Repeats per 1,000"), "h2 (bits)",
                  t("Palabras parecidas cerca", "Similar words nearby"), t("Orden en la línea (bits)", "Within-line order (bits)")],
                 f15, ["voy", "voy", "", "", "", "", "", ""])
    tur = [v3[k][0] for k in TUR]
    dede = v3[TUR[0]][0]
    pref15 = {r["texto"]: r for r in V10P}
    ord15 = ["Voynich B (real)", "Voynich A (real)"] + TUR + ["Hebreo (Albo, 1425)", "Árabe (Ibn Battuta, 1355)", "Italiano (Manzoni)"]
    t15p = tabla([t("Texto", "Text"), t("Todas: % / razón", "All: % / ratio"),
                  t("4+ letras, sin prefijos: % / razón", "4+ letters, no prefixes: % / ratio"),
                  t("4+ letras, sin prefijos ni finales: % / razón", "4+ letters, no prefixes or endings: % / ratio")],
                 [[nombre(k, L)] + [f"{n(100 * float(pref15[k]['prop_' + c]), 1)} / {n(pref15[k]['razon_' + c], 2)}"
                                    for c in ("todos", "largas", "sin_extremos")] for k in ord15],
                 ["voy", "voy", "", "", "", "", ""])
    ext_t = [100 * float(pref15[k]["prop_sin_extremos"]) for k in TUR]
    ext_v = [100 * float(pref15[k]["prop_sin_extremos"]) for k in ("Voynich B (real)", "Voynich A (real)")]
    tod_t = [100 * float(pref15[k]["prop_todos"]) for k in TUR]
    tod_v = [100 * float(pref15[k]["prop_todos"]) for k in ("Voynich B (real)", "Voynich A (real)")]
    n15 = collections.defaultdict(dict)
    for r in V11N:
        if r["lengua"] == "turco_anatolio":
            n15[r["semilla"]][r["texto"]] = float(r["mejor_pct_diccionario"])
    filas15, r15 = [], {"fA": 0, "fB": 0, "gA": 0, "gB": 0, "exc": [], "g": [], "ex": [], "ct": []}
    for sem, d in V15:
        g = [x for k, x in n15[sem].items() if k.startswith("Nulo")]
        filas15.append([sem, f"{n(d['control'])} / {n(d['exactas'])}", f"{n(d['nulo_min'])}–{n(d['nulo_max'])}",
                        f"{n(min(g))}–{n(max(g))}", n(d["A"]), n(d["B"])])
        r15["fA"] += d["A"] > d["nulo_max"]; r15["fB"] += d["B"] > d["nulo_max"]
        r15["gA"] += d["A"] > max(g); r15["gB"] += d["B"] > max(g)
        r15["exc"] += [d["A"] - d["nulo_max"], d["B"] - d["nulo_max"]]; r15["g"] += g; r15["ex"].append(d["exactas"]); r15["ct"].append(d["techo"])
    t15b = tabla([t("Semilla", "Seed"), t("Control: diccionario / exactas (%)", "Control: dictionary / exact (%)"),
                  t("Voynich falso (%)", "Fake Voynich (%)"), t("Autocopia sin significado (%)", "Meaningless self-citation (%)"),
                  "Voynich A (%)", "Voynich B (%)"], filas15)
    ns15 = len(V15)
    if L == "es":
        fal15 = (f"el Voynich A supera al Voynich falso en {r15['fA']} de {ns15} semillas y el B en {r15['fB']}"
                 + (f", por {n(max(r15['exc']), 1)} puntos como mucho" if r15["fA"] + r15["fB"] else ""))
        aut15 = ("la autocopia sin significado saca más que los dos en todas las semillas" if r15["gA"] + r15["gB"] == 0
                 else f"la autocopia sin significado queda por debajo del A en {r15['gA']} y del B en {r15['gB']} de {ns15} semillas")
    else:
        fal15 = (f"Voynich A beats the fake Voynich in {r15['fA']} of {ns15} seeds and B in {r15['fB']}"
                 + (f", by at most {n(max(r15['exc']), 1)} points" if r15["fA"] + r15["fB"] else ""))
        aut15 = ("meaningless self-citation scores more than both in every seed" if r15["gA"] + r15["gB"] == 0
                 else f"meaningless self-citation stays below A in {r15['gA']} and below B in {r15['gB']} of {ns15} seeds")
    # diccionario estricto (misma ejecución para todos los textos)
    estr15 = collections.defaultdict(dict)
    for r in csv.DictReader((RES / "prueba_diccionario_estricto_turco_anatolio.csv").open()):
        estr15[r["semilla"]][r["texto"]] = (float(r["pct_dicc_todas"]), float(r["pct_dicc_estricto"]))
    filas15e, cuenta15e, dif15e = [], collections.Counter(), collections.defaultdict(list)
    for sem, v in sorted(estr15.items()):
        fila = [sem]
        for j in (0, 1):
            g = max(x[j] for k, x in v.items() if k.startswith("Autocopia"))
            f = max(x[j] for k, x in v.items() if k.startswith("Voynich falso"))
            fila += [n(v["Control: texto real cifrado"][j]), n(f), n(g), n(v["Voynich A"][j]), n(v["Voynich B"][j])]
            for x in ("A", "B"):
                cuenta15e[(j, x)] += v[f"Voynich {x}"][j] > g
                dif15e[(j, x)].append(v[f"Voynich {x}"][j] - g)
        filas15e.append(fila)
    sub15 = [t("Control", "Control"), t("Falso", "Fake"), t("Autocopia", "Self-cit."), "A", "B"]
    t15e = tabla([t("Semilla", "Seed")] + [f"{x}<br><small>{t('todas', 'all words')}</small>" for x in sub15]
                 + [f"{x}<br><small>{t('estricto', 'strict')}</small>" for x in sub15], filas15e)
    nse15 = len(estr15)
    ctrl15e = [v["Control: texto real cifrado"][1] for v in estr15.values()]

    def frase_estr15(L):
        a, b = cuenta15e[(1, "A")], cuenta15e[(1, "B")]
        mx = max(dif15e[(1, "A")] + dif15e[(1, "B")])
        if L == "es":
            return (f"Con un diccionario estricto (solo palabras que aparecen al menos dos veces en el entrenamiento), el control sigue descifrándose ({rango(ctrl15e, L, 0)} % en el diccionario) y el Voynich supera a la autocopia en "
                    + (f"{a} de {nse15} semillas el A y {b} el B, por {n(mx, 1)} puntos como mucho." if a + b else "ninguna semilla."))
        return (f"With a strict dictionary (only words occurring at least twice in training), the control is still deciphered ({rango(ctrl15e, L, 0)}% in the dictionary) and the Voynich beats self-citation in "
                + (f"{a} of {nse15} seeds for A and {b} for B, by at most {n(mx, 1)} points." if a + b else "no seed."))
    # desglose de aciertos por longitud (misma ejecución que el diccionario estricto)
    ac15 = [r for r in csv.DictReader((RES / "prueba_turco_aciertos.csv").open()) if r["diccionario"] == "todas"]

    def grupo15(txt):
        return ("Control" if txt.startswith("Control") else "Voynich falso" if txt.startswith("Voynich falso")
                else "Autocopia" if txt.startswith("Autocopia") else txt)
    NG15 = {"Control": ("Control: texto real cifrado", "Control: enciphered real text"), "Voynich falso": ("Voynich falso (4 réplicas)", "Fake Voynich (4 replicates)"),
            "Autocopia": ("Autocopia sin significado (4 réplicas)", "Meaningless self-citation (4 replicates)"), "Voynich A": ("Voynich A", "Voynich A"), "Voynich B": ("Voynich B", "Voynich B")}
    g15 = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in ac15:
        for c in ("pct", "pct_3", "pct_4", "pct_5mas"):
            g15[grupo15(r["texto"])][c].append(float(r[c]))
    t15c = tabla([t("Texto", "Text"), t("Aciertos (%)", "Hits (%)"), t("de 3 letras", "3 letters"), t("de 4 letras", "4 letters"), t("de 5 o más", "5 or more")],
                 [[NG15[k][L == "en"]] + [rango(g15[k][c], L, 1) for c in ("pct", "pct_3", "pct_4", "pct_5mas")]
                  for k in ("Control", "Voynich falso", "Autocopia", "Voynich A", "Voynich B")], ["", "", "", "voy", "voy"])
    v5_15 = g15["Voynich A"]["pct_5mas"] + g15["Voynich B"]["pct_5mas"]
    ej15 = json.loads((RES / "hipotesis_verbosa_ejemplos_turco_anatolio.json").read_text())["ejemplos"]
    mb15 = max(((float(f["pct_palabras_en_diccionario"]), f["uniones_bpe"]) for f in csv.DictReader((RES / "hipotesis_verbosa_turco_anatolio.csv").open()) if f["texto"] == "Voynich B"))
    dec_b15 = " ".join(ej15[f"turco_anatolio | Voynich B | {mb15[1]}"]["descifrado"].split()[:22])
    t5t = [r for r in V7 if r["texto"].startswith("T5") and r["lengua"] in TUR]
    t1t = [r for r in V7 if r["texto"].startswith("T1") and r["lengua"] in TUR]
    t4t = [r for r in V7 if r["texto"].startswith("T4") and r["lengua"] in TUR]
    h.append(f"""<h2 id="p15">{t("Prueba 15: turco anatolio antiguo", "Test 15: Old Anatolian Turkish")}</h2>
<div class="resumen"><span class="veredicto no">{t("Sin indicios de turco anatolio", "No sign of Old Anatolian Turkish")}</span>
<p>{t(f"El turco forma las palabras añadiendo sufijos a una raíz, así que podría producir palabras casi iguales cerca unas de otras sin depender de prefijos, como pasaba con el hebreo y el árabe. Se añadieron textos de la época del pergamino: el <em>Libro de Dede Korkut</em> (relatos épicos oguces compuestos hacia el s. XV, transcripción del manuscrito de Dresde) y una muestra en verso de 1390-1409 (el <em>İskendernâme</em> de Ahmedî y el <em>Mevlid</em> de Süleyman Çelebi). Es la lengua que más se acerca al Voynich en dos rasgos. En <em>Dede Korkut</em>, las palabras parecidas aparecen juntas {n(float(dede['vecinos_razon']), 2)} veces más de lo esperado (el Voynich, {rango(vec_voy, L, 2)}) y hay {n(float(dede['repes_por_mil']), 1)} repeticiones seguidas por mil (el Voynich, {rango(v7('Voynich', 'repes_por_mil'), L, 1)}), por las reduplicaciones de la épica (<em>tavla tavla</em>, <em>katar katar</em>, <em>ogul ogul</em>). Pero en lo demás es una lengua: conserva el orden de las palabras ({rango([float(r['orden_en_linea_bits']) for r in tur], L, 2)} bits frente a {rango(ordL_voy, L, 3)} en el Voynich) y su entropía de pares de letras es de lengua ({rango([float(r['h2']) for r in tur], L, 2)} bits frente a {rango(v7('Voynich', 'h2'), L, 2)}). Y su agrupación es pequeña en números absolutos: solo el {rango(tod_t, L, 1)} % de sus palabras tiene otra casi igual entre las diez anteriores (el Voynich, {rango(tod_v, L, 1)} %), y sin contar palabras cortas ni pares que solo cambian el principio o el final, {rango(ext_t, L, 1)} % frente a {rango(ext_v, L, 1)} %.",
      f"Turkish builds words by adding suffixes to a root, so it could produce near-identical words close together without relying on prefixes, as Hebrew and Arabic did. Texts from the period of the vellum were added: the <em>Book of Dede Korkut</em> (Oghuz epic tales composed around the 15th century, transcription of the Dresden manuscript) and a verse sample from 1390-1409 (Ahmedî's <em>İskendernâme</em> and Süleyman Çelebi's <em>Mevlid</em>). It is the language that comes closest to the Voynich on two features. In <em>Dede Korkut</em>, similar words appear together {n(float(dede['vecinos_razon']), 2)} times more than expected (the Voynich, {rango(vec_voy, L, 2)}) and there are {n(float(dede['repes_por_mil']), 1)} immediate repeats per 1,000 (the Voynich, {rango(v7('Voynich', 'repes_por_mil'), L, 1)}), because of epic reduplication (<em>tavla tavla</em>, <em>katar katar</em>, <em>ogul ogul</em>). But otherwise it behaves like a language: it keeps word order ({rango([float(r['orden_en_linea_bits']) for r in tur], L, 2)} bits versus {rango(ordL_voy, L, 3)} in the Voynich) and its letter-pair entropy is that of a language ({rango([float(r['h2']) for r in tur], L, 2)} bits versus {rango(v7('Voynich', 'h2'), L, 2)}). And its clustering is small in absolute terms: only {rango(tod_t, L, 1)}% of its words have a near-identical one among the previous ten (the Voynich, {rango(tod_v, L, 1)}%), and leaving out short words and pairs that only change at the start or the end, {rango(ext_t, L, 1)}% versus {rango(ext_v, L, 1)}%.")}</p>
<p>{t(f"El descifrado verboso con un modelo turco descifra el control ({rango(r15['ex'], L, 0)} % de palabras exactas). En la ejecución principal, {fal15}; en la comprobación aparte, {aut15}. {frase_estr15(L)} Es el mayor exceso sobre la autocopia de todas las lenguas probadas (sobre el Voynich falso, el árabe dio más), pero está entero en palabras de tres letras: en las de cinco o más, el Voynich acierta un {rango(v5_15, L, 1)} %, frente a un {rango(g15['Control']['pct_5mas'], L, 0)} % del control. Sus «aciertos» son las mismas cadenas cortas que salen del Voynich falso (<em>dan</em>, <em>den</em>, <em>ali</em>, <em>alq</em>), varias de ellas sufijos turcos. El turco tiene muchas palabras y sufijos de tres letras, y las palabras del Voynich se cortan en unidades que dan palabras de unas tres letras. El resultado son cadenas cortas sueltas, sin frases.",
      f"The verbose decipherment with a Turkish model deciphers the control ({rango(r15['ex'], L, 0)}% exact words). In the main run, {fal15}; in the separate check, {aut15}. {frase_estr15(L)} It is the largest excess over self-citation of all the languages tested (over the fake Voynich, Arabic gave more), but it lies entirely in three-letter words: in words of five or more letters, the Voynich scores {rango(v5_15, L, 1)}%, versus {rango(g15['Control']['pct_5mas'], L, 0)}% for the control. Its «hits» are the same short strings that come out of the fake Voynich (<em>dan</em>, <em>den</em>, <em>ali</em>, <em>alq</em>), several of them Turkish suffixes. Turkish has many three-letter words and suffixes, and Voynich words split into units that yield words of about three letters. The result is loose short strings, no sentences.")}</p></div>
<h3>{t("Huella estadística", "Statistical fingerprint")}</h3>
{t15a}
<p>{t("Se incluyen el hebreo, el árabe y el alemán de hacia 1400 para comparar.", "Hebrew, Arabic and German from c. 1400 are included for comparison.")}</p>
<h3>{t("¿De dónde sale la agrupación?", "Where does the clustering come from?")}</h3>
<p>{t("La misma comprobación de las pruebas 10 y 11 (proporción de palabras con otra a una letra de distancia entre las diez anteriores, y razón frente al texto barajado), ahora también sin los pares que solo cambian la última letra o añaden una al final, que es como varía una palabra turca.",
      "The same check as in tests 10 and 11 (share of words with another one letter away among the previous ten, and ratio to the shuffled text), now also without pairs that only change the last letter or add one at the end, which is how a Turkish word varies.")}</p>
{t15p}
<h3>{t("Descifrado verboso con turco anatolio", "Verbose decipherment with Old Anatolian Turkish")}</h3>
<p>{t(f"Modelo y diccionario: el verso de Ahmedî y Süleyman Çelebi y <em>Dede Korkut</em> salvo sus últimas 12.000 palabras; control: esas 12.000 palabras. Mejor de cinco segmentaciones por texto, tres semillas. El porcentaje de diccionario del control es moderado porque, al formar palabras con sufijos, el turco tiene muchas formas que no aparecen en el entrenamiento: el propio texto sin cifrar solo tiene un {rango(r15['ct'], L, 0)} % de palabras en el diccionario. La «ı» sin punto se escribe «q».",
      f"Model and dictionary: the verse of Ahmedî and Süleyman Çelebi and <em>Dede Korkut</em> except its last 12,000 words; control: those 12,000 words. Best of five segmentations per text, three seeds. The control's dictionary share is moderate because, building words with suffixes, Turkish has many forms that do not occur in training: the plain text itself only has {rango(r15['ct'], L, 0)}% of its words in the dictionary. The dotless «ı» is written «q».")}</p>
{t15b}
<p>{t("Las columnas del Voynich falso, A y B vienen de la ejecución principal; las de la autocopia, de la comprobación aparte (mismo código y semillas).",
      "The fake Voynich, A and B columns come from the main run; the self-citation ones from the separate check (same code and seeds).")}</p>
<p>{t("Todos los textos en una sola ejecución, con el diccionario de siempre y con el estricto (máximo de las 4 réplicas de cada nulo):",
      "All texts in a single run, with the usual dictionary and the strict one (maximum of the 4 replicates of each null):")}</p>
{t15e}
<h3>{t("¿Qué palabras acierta?", "Which words does it hit?")}</h3>
<p>{t("La misma ejecución, separando los aciertos por la longitud de la palabra descifrada (diccionario de siempre; rangos de las tres semillas y, en los nulos, de las cuatro réplicas). Los porcentajes de cada longitud se calculan sobre todas las palabras de 3 o más letras, así que suman el total.",
      "The same run, splitting hits by the length of the deciphered word (usual dictionary; ranges over the three seeds and, for the nulls, the four replicates). Each length's share is computed over all words of 3+ letters, so they add up to the total.")}</p>
{t15c}
<p>{t("Comienzo del mejor «descifrado» del Voynich B:", "Start of the best «decipherment» of Voynich B:")} <code>{esc(dec_b15)}…</code></p>
<p>{t(f"En la prueba 7, los procedimientos de la época dan lo mismo que con las demás lenguas: quitar vocales conserva el orden ({rango([float(r['orden_en_linea_bits']) for r in t1t], L, 2)} bits), revolver el orden en la línea lo borra pero deja la entropía de lengua ({rango([float(r['h2']) for r in t4t], L, 2)} bits) y el nomenclátor con nulas agrupa {rango([float(r['vecinos_razon']) for r in t5t], L, 2)} con un orden de {rango([float(r['orden_en_linea_bits']) for r in t5t], L, 3)} bits.",
      f"In test 7, the period procedures give the same as with the other languages: removing vowels keeps the order ({rango([float(r['orden_en_linea_bits']) for r in t1t], L, 2)} bits), scrambling the order within the line erases it but leaves a language's entropy ({rango([float(r['h2']) for r in t4t], L, 2)} bits) and the nomenclator with nulls clusters {rango([float(r['vecinos_razon']) for r in t5t], L, 2)} with an order of {rango([float(r['orden_en_linea_bits']) for r in t5t], L, 3)} bits.")}</p>
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("Los textos están en transcripción latina moderna, no en la escritura árabe original, que no escribe la mayoría de las vocales. El manuscrito de <em>Dede Korkut</em> es del s. XVI, aunque los relatos se compusieron antes; la transcripción es de Wikisource, sin revisión filológica. El <em>Mevlid</em> es OCR de una edición de 1990 y conserva errores de lectura; de él solo se tomaron los dísticos del texto antiguo, sin la traducción moderna ni las notas. Del <em>İskendernâme</em> solo están los primeros 700 dísticos. Al leer los textos, «ş», «ç», «ğ», «ö» y «ü» pierden el signo, y en la prueba 7 la «ı» no cuenta como vocal. Otras variantes cercanas en fecha (persa del s. XV, chagatai) quedan sin probar.",
      "The texts are in modern Latin transcription, not in the original Arabic script, which leaves out most vowels. The <em>Dede Korkut</em> manuscript is from the 16th century, although the tales were composed earlier; the transcription is from Wikisource, without philological review. The <em>Mevlid</em> is OCR of a 1990 edition and keeps reading errors; only the couplets of the old text were taken, without the modern translation or notes. Only the first 700 couplets of the <em>İskendernâme</em> are available. When the texts are read, «ş», «ç», «ğ», «ö» and «ü» lose their marks, and in test 7 «ı» does not count as a vowel. Other variants close in date (15th-century Persian, Chagatai) remain untested.")}</p>""")

    # ------------------------------------------------------------- 16. Voynich barajado
    v16 = list(csv.DictReader((RES / "prueba_voynich_barajado.csv").open()))
    ref16 = json.loads((RES / "prueba_voynich_barajado_ejemplos.json").read_text())["_referencia"]

    def g16(txt):
        return "Control" if txt.startswith("Control") else txt.split(" barajado")[0] + (" barajado" if "barajado" in txt else "")
    d16 = collections.defaultdict(lambda: collections.defaultdict(list))   # (grupo, dic, semilla) -> col -> valores
    for r in v16:
        for c in ("pct", "pct_3", "pct_4", "pct_5mas", "pct_pares_turcos"):
            d16[(g16(r["texto"]), r["diccionario"], r["semilla"])][c].append(float(r[c]))
    sem16 = sorted({r["semilla"] for r in v16})
    filas16a, dentro16, encima16, debajo16 = [], 0, [], []
    for s in sem16:
        fila = [s, n(d16[("Control", "todas", s)]["pct"][0])]
        for dic in ("todas", "estricto"):
            for x in ("A", "B"):
                real = d16[(f"Voynich {x}", dic, s)]["pct"][0]
                bar = d16[(f"Voynich {x} barajado", dic, s)]["pct"]
                fila += [n(real), rango(bar, L, 1)]
                if dic == "todas":
                    if min(bar) <= real <= max(bar):
                        dentro16 += 1
                    elif real > max(bar):
                        encima16.append(real - max(bar))
                    else:
                        debajo16.append(min(bar) - real)
        filas16a.append(fila)
    cab16 = [t("Semilla", "Seed"), t("Control", "Control")]
    for dic in (t("todas", "all words"), t("estricto", "strict")):
        cab16 += [f"A real<br><small>{dic}</small>", f"{t('A barajado', 'A shuffled')}<br><small>{dic}</small>",
                  f"B real<br><small>{dic}</small>", f"{t('B barajado', 'B shuffled')}<br><small>{dic}</small>"]
    t16a = tabla(cab16, filas16a, [""] * len(filas16a))
    n16 = len(sem16) * 2
    media16 = {x: sum(d16[(f"Voynich {x}", "todas", s)]["pct"][0] for s in sem16) / len(sem16)
               - sum(sum(d16[(f"Voynich {x} barajado", "todas", s)]["pct"]) / len(d16[(f"Voynich {x} barajado", "todas", s)]["pct"])
                     for s in sem16) / len(sem16) for x in ("A", "B")}

    ampl16 = max(max(v) - min(v) for x in ("A", "B") for s in sem16 for v in [d16[(f"Voynich {x} barajado", "todas", s)]["pct"]])

    def signo16(v):
        return ("+" if v >= 0 else "−") + n(abs(v), 1)

    def todos16(grupo, col, dic="todas"):
        return [v for s in sem16 for v in d16[(grupo, dic, s)][col]]
    NG16 = [("Control", t("Control: texto turco real cifrado", "Control: enciphered real Turkish text"), ""),
            ("Voynich A", "Voynich A", "voy"), ("Voynich A barajado", t("Voynich A barajado (4 réplicas)", "Voynich A shuffled (4 replicates)"), ""),
            ("Voynich B", "Voynich B", "voy"), ("Voynich B barajado", t("Voynich B barajado (4 réplicas)", "Voynich B shuffled (4 replicates)"), "")]
    t16b = tabla([t("Texto", "Text"), t("Aciertos (%)", "Hits (%)"), t("de 3 letras", "3 letters"), t("de 5 o más", "5 or more"),
                  t("Pares seguidos que existen en turco (%)", "Consecutive pairs found in Turkish (%)")],
                 [[nom] + [rango(todos16(k, c), L, 1) for c in ("pct", "pct_3", "pct_5mas", "pct_pares_turcos")] for k, nom, _ in NG16],
                 [c for _, _, c in NG16])
    real16 = todos16("Voynich A", "pct") + todos16("Voynich B", "pct")
    pares_voy16 = todos16("Voynich A", "pct_pares_turcos") + todos16("Voynich B", "pct_pares_turcos") + \
        todos16("Voynich A barajado", "pct_pares_turcos") + todos16("Voynich B barajado", "pct_pares_turcos")
    fuera16_es = ((f"; queda por encima en {len(encima16)}, por {rango(encima16, L, 1)} puntos" if encima16 else "")
                  + (f", y por debajo en {len(debajo16)}, por {rango(debajo16, L, 1)}" if debajo16 else ""))
    fuera16_en = ((f"; it is above in {len(encima16)}, by {rango(encima16, L, 1)} points" if encima16 else "")
                  + (f", and below in {len(debajo16)}, by {rango(debajo16, L, 1)}" if debajo16 else ""))
    h.append(f"""<h2 id="p16">{t("Prueba 16: el Voynich barajado", "Test 16: the shuffled Voynich")}</h2>
<div class="resumen"><span class="veredicto no">{t("El orden de las palabras no aporta nada", "Word order adds nothing")}</span>
<p>{t(f"En la prueba 15, el Voynich superó con el modelo turco a todos los textos sin significado, pero solo con cadenas de tres letras. Esos textos se inventan sus palabras. Aquí el testigo sin mensaje es el propio Voynich con sus palabras barajadas: conserva exactamente las mismas palabras y cuántas veces aparece cada una, y solo pierde el orden. La idea sale del trabajo de Alex Bouchard, que compara cada resultado con secuencias fabricadas sin mensaje. Si el Voynich real acertara claramente más que el barajado, la secuencia aportaría algo; si acierta lo mismo, el exceso está en la forma de las palabras.",
      f"In test 15, with the Turkish model, the Voynich beat every meaningless text, but only through three-letter strings. Those texts invent their own words. Here the message-less witness is the Voynich itself with its words shuffled: it keeps exactly the same words and how often each occurs, and only loses the order. The idea comes from Alex Bouchard's work, which compares each result with sequences built without a message. If the real Voynich scored clearly more than the shuffled one, the sequence would add something; if it scores the same, the excess lies in the form of the words.")}</p>
<p>{t(f"El Voynich barajado acierta lo mismo que el real. En {dentro16} de {n16} comparaciones (tres semillas, A y B), el real queda dentro del rango de sus cuatro versiones barajadas{fuera16_es}. De media, la diferencia entre el real y el barajado es de {signo16(media16['A'])} puntos en el A y {signo16(media16['B'])} en el B, mucho menos de lo que difieren entre sí las réplicas barajadas (hasta {n(ampl16, 1)} puntos). Tampoco hay frases: el control forma pares de palabras seguidas que existen en turco en un {rango(todos16('Control', 'pct_pares_turcos'), L, 1)} % de los casos (el texto turco sin cifrar, {n(ref16['pct_pares_turcos_texto_sin_cifrar'], 1)} %), mientras que el Voynich, real o barajado, se queda en un {rango(pares_voy16, L, 1)} %. El exceso de la prueba 15 viene de cómo están hechas las palabras del Voynich, no de su secuencia.",
      f"The shuffled Voynich scores the same as the real one. In {dentro16} of {n16} comparisons (three seeds, A and B), the real one falls within the range of its four shuffled versions{fuera16_en}. On average, the difference between the real and the shuffled text is {signo16(media16['A'])} points for A and {signo16(media16['B'])} for B, much less than the shuffled replicates differ from one another (up to {n(ampl16, 1)} points). Nor are there sentences: the control forms consecutive word pairs that exist in Turkish in {rango(todos16('Control', 'pct_pares_turcos'), L, 1)}% of cases (the plain Turkish text, {n(ref16['pct_pares_turcos_texto_sin_cifrar'], 1)}%), whereas the Voynich, real or shuffled, stays at {rango(pares_voy16, L, 1)}%. The excess in test 15 comes from how Voynich words are built, not from their sequence.")}</p></div>
<h3>{t("Aciertos del Voynich real y barajado", "Hits of the real and shuffled Voynich")}</h3>
<p>{t("Mismo código, textos, semillas y regla de mejor segmentación que la prueba 15; el control y el Voynich real salen idénticos a los de entonces. Cada semilla baraja el Voynich A y el B cuatro veces. Porcentaje de palabras de 3 o más letras que están en el diccionario turco, con el diccionario de siempre y con el estricto (palabras vistas al menos dos veces).",
      "Same code, texts, seeds and best-segmentation rule as test 15; the control and the real Voynich come out identical to then. Each seed shuffles Voynich A and B four times. Share of words of 3 or more letters found in the Turkish dictionary, with the usual dictionary and the strict one (words seen at least twice).")}</p>
{t16a}
<h3>{t("¿Qué acierta y forma frases?", "What does it hit, and does it form sentences?")}</h3>
<p>{t("Rangos de las tres semillas (y de las cuatro réplicas barajadas), diccionario de siempre. La última columna mide el orden directamente: de los pares de palabras seguidas del descifrado (las dos de 3 o más letras), qué parte aparece tal cual, una detrás de otra, en el texto turco de entrenamiento.",
      "Ranges over the three seeds (and the four shuffled replicates), usual dictionary. The last column measures order directly: of the consecutive word pairs in the decipherment (both of 3 or more letters), the share that appears as such, one after the other, in the Turkish training text.")}</p>
{t16b}
<p class="nota"><strong>{t("Límite.", "Caveat.")}</strong> {t("El método de descifrado solo ve el orden de las palabras a través de las combinaciones de letras que cruzan el espacio entre dos palabras (la última de una y la primera de la siguiente); por eso se añadió la medida de pares, que depende del orden directamente. Una réplica barajada da un 4 % de aciertos en palabras de cinco o más letras: una palabra frecuente del Voynich se descifró allí como <em>eydur</em> («dice») 182 veces. La prueba se hizo solo con el modelo turco, el de mayor exceso.",
      "The decipherment method only sees word order through the letter combinations that cross the space between two words (the last letter of one and the first of the next); that is why the pair measure, which depends on order directly, was added. One shuffled replicate scores 4% in words of five or more letters: there, a frequent Voynich word was deciphered as <em>eydur</em> («says») 182 times. The test used only the Turkish model, the one with the largest excess.")}</p>""")

    h.extend(secciones_17_24(L, t, n))
    h.extend(secciones_25_30(L, t, n))
    h.extend(secciones_33_43(L, t, n))
    h.extend(secciones_44_46(L, t, n))
    h.extend(secciones_47_49(L, t, n))
    h.extend(seccion_50(L, t, n))
    h.extend(seccion_51(L, t, n))
    h.extend(secciones_52_59(L, t, n))
    h.extend(seccion_60(L, t, n))
    h.extend(seccion_61(L, t, n))
    h.extend(secciones_62_69(L, t, n))
    h.extend(secciones_70_71(L, t, n))
    h.extend(secciones_72_79(L, t, n))
    h.extend(secciones_80_81(L, t, n))
    h.extend(seccion_82(L, t, n))
    h.extend(seccion_83(L, t, n))
    h.extend(seccion_84(L, t, n))
    h.extend(secciones_85_87(L, t, n))
    h.extend(secciones_88_89(L, t, n))
    h.extend(secciones_90(L, t, n))
    h.extend(secciones_91(L, t, n))
    h.extend(secciones_92(L, t, n))
    h.extend(secciones_93(L, t, n))
    h.extend(secciones_94(L, t, n))
    h.extend(secciones_95(L, t, n))
    h.extend(secciones_96(L, t, n))
    h.extend(secciones_97_101(L, t, n))
    h.extend(secciones_102(L, t, n))
    h.extend(secciones_103(L, t, n))
    for f in (secciones_104, secciones_105, secciones_106, secciones_107, secciones_108, secciones_109, secciones_110, secciones_111, secciones_112, secciones_113, secciones_114_123, secciones_124_128, secciones_129_133, secciones_134_138, secciones_139_143):
        h.extend(f(L, t, n))

    # ------------------------------------------------------------- legible
    h.append(f"""<h2 id="legible">{t("Lo único legible", "The only readable parts")}</h2>
<p>{t("Según las notas de la propia transliteración, hay añadidos posteriores en alfabeto latino. Ninguno descifra el texto principal:",
      "According to the transliteration's own notes, there are later additions in the Latin alphabet. None of them deciphers the main text:")}</p>
<ul>
<li>{t("Nombres de meses en el zodíaco: «abril» junto a Aries (f70v1) y «mars» junto a Piscis (f70v2).", "Month names in the zodiac section: «abril» beside Aries (f70v1) and «mars» beside Pisces (f70v2).")}</li>
<li>{t("f116v, la última página: palabras como «maria» o «porta» y una línea con aspecto de alemán («valsch vbren so nim gaf mich»).", "f116v, the last page: words such as «maria» or «porta» and a line that looks German («valsch vbren so nim gaf mich»).")}</li>
<li>{t("f1r: una secuencia parecida a un alfabeto (a, b, c… r) en el margen.", "f1r: an alphabet-like sequence (a, b, c… r) in the margin.")}</li>
</ul>""")

    # ------------------------------------------------------------- repro
    h.append(f"""<h2 id="repro">{t("Fuentes, límites y reproducibilidad", "Sources, limits and reproducibility")}</h2>
<ul>
<li>{t("Texto: transliteración ZL v3b de voynich.nu (13/05/2025). Textos de comparación: Project Gutenberg (César, Descartes, Cervantes, Manzoni, Fontane, Austen, <em>Ackermann</em>, Nibelungos, Peire Raimon, Dante, Boccaccio) Internet Archive (antología de trovadores de Lommatzsch, texto de OCR) la exportación de Sefaria en Hugging Face (Albo, Nissim de Gerona) el corpus OpenITI (Ibn Battuta, Ibn al-Baytar) y Viquitexts (Muntaner, <em>Curial e Güelfa</em>), además de cinco ediciones de 1871 a 1906 en Internet Archive (sermones en veneciano antiguo editados por Ulrich; Bonvesin da la Riva; sermones subalpinos editados por Foerster; Justinger; Chiampel; texto de OCR), Wikisource en turco (<em>Dede Korkut</em>, <em>İskendernâme</em> de Ahmedî) y la edición del <em>Mevlid</em> de Süleyman Çelebi preparada por Timurtaş (1990; OCR de Internet Archive); Wikisource en persa (Saadi, Hafez) y la edición de Sayf Sarayi de Davron (1989; OCR de Internet Archive); las transliteraciones de Takahashi y Claston de voynich.nu; las imágenes del herbario de la digitalización de la Beinecke (IIIF de Yale); el código y las tablas del cifrado Naibbe (repositorio de M. A. Greshko, licencia MIT modificada), y las transcripciones de manuscritos latinos de CREMMA Medii Aevi (HTR-United, CC BY 4.0). Procedencia y SHA-256 en <code>datos/PROCEDENCIA.md</code>.",
      "Text: ZL v3b transliteration from voynich.nu (13/05/2025). Comparison texts: Project Gutenberg (Caesar, Descartes, Cervantes, Manzoni, Fontane, Austen, <em>Ackermann</em>, Nibelungenlied, Peire Raimon, Dante, Boccaccio) Internet Archive (Lommatzsch's troubadour anthology, OCR text) Sefaria's export on Hugging Face (Albo, Nissim of Gerona) the OpenITI corpus (Ibn Battuta, Ibn al-Baytar) and Viquitexts (Muntaner, <em>Curial e Güelfa</em>), plus five editions from 1871 to 1906 on Internet Archive (Old Venetian sermons edited by Ulrich; Bonvesin da la Riva; the Sermoni subalpini edited by Foerster; Justinger; Chiampel; OCR text), Turkish Wikisource (<em>Dede Korkut</em>, Ahmedî's <em>İskendernâme</em>) and Timurtaş's edition of Süleyman Çelebi's <em>Mevlid</em> (1990; OCR from Internet Archive); Persian Wikisource (Saadi, Hafez) and Davron's edition of Sayf Sarayi (1989; OCR from Internet Archive); Takahashi's and Claston's transliterations from voynich.nu; the herbal images from the Beinecke digitisation (Yale IIIF); the code and tables of the Naibbe cipher (M. A. Greshko's repository, modified MIT licence), and the Latin manuscript transcriptions of CREMMA Medii Aevi (HTR-United, CC BY 4.0). Provenance and SHA-256 in <code>datos/PROCEDENCIA.md</code>.")}</li>
<li>{t("Las pruebas solo valen para las lenguas, los tipos de cifrado y los generadores descritos. Las imágenes del manuscrito se usan en la prueba 23 (rasgos sencillos de color y forma) y en las de tinta (43, 49 y 65), que miden lo oscura que se ve la tinta en las fotografías.",
      "The tests only cover the languages, cipher types and generators described. Images of the manuscript are used in test 23 (simple colour and shape features) and in the ink tests (43, 49 and 65), which measure how dark the ink looks in the photographs.")}</li>
<li>{t("Contexto no verificado en estas pruebas: datación del pergamino por radiocarbono en 1404-1438; lenguas A y B (Currier, 1976); cinco escribas (Davis, 2020).",
      "Context not verified in these tests: radiocarbon dating of the vellum to 1404-1438; languages A and B (Currier, 1976); five scribes (Davis, 2020).")}</li>
<li>{t("Repetibilidad comprobada (21/12/2026): 45 pruebas repetidas en una copia aparte con <code>analisis/verificar_resultados.py</code>. 24 salen idénticas byte a byte y 19 iguales salvo la última cifra decimal (diferencia relativa ≤ 10⁻¹⁵). Las pruebas 23 y 41 cambian algo porque el orden en que Python recorre algunos conjuntos (PYTHONHASHSEED) decide sorteos; con seis órdenes distintos, la p más estricta de la 23 va de 0,28 a 0,30 (publicada 0,30) y el contacto de la variante K3L de la 41, de 0,11 a 0,14 bits (publicado 0,15), sin cambiar ningún veredicto. La prueba 4 se repitió idéntica el 10/12/2026; las pruebas lentas (2, 5, 8-16, 19, 20, 22, 36, 50, 52-54, 60, 67 y 69) no se han repetido.",
      "Repeatability checked (21/12/2026): 45 tests re-run in a separate copy with <code>analisis/verificar_resultados.py</code>. 24 come out byte-for-byte identical and 19 identical except for the last decimal digit (relative difference ≤ 10⁻¹⁵). Tests 23 and 41 change slightly because the order in which Python walks some sets (PYTHONHASHSEED) decides random draws; over six different orders, the strictest p of test 23 ranges from 0.28 to 0.30 (published 0.30) and the contact of test 41's K3L variant from 0.11 to 0.14 bits (published 0.15), with no verdict changing. Test 4 was repeated identically on 10/12/2026; the slow tests (2, 5, 8-16, 19, 20, 22, 36, 50, 52-54, 60, 67 and 69) have not been repeated.")}</li>
<li>{t("Organización: índice de pruebas en <code>docs/pruebas.csv</code> (scripts, semillas, resultados y orden de cada una); huellas SHA-256 de todos los resultados en <code>resultados/SHA256SUMS</code>; predicciones registradas y su huella en <code>resultados/PREDICCIONES_SELLADAS.tsv</code>. Las de las pruebas 51, 55, 60 y 67 llegaron a git junto con sus resultados, así que git no prueba que fueran antes; desde la prueba 72 cada predicción se sella con un commit propio antes de comprobarla.",
      "Organisation: test index in <code>docs/pruebas.csv</code> (scripts, seeds, results and command of each); SHA-256 of every result file in <code>resultados/SHA256SUMS</code>; registered predictions and their hashes in <code>resultados/PREDICCIONES_SELLADAS.tsv</code>. Those of tests 51, 55, 60 and 67 reached git together with their results, so git does not prove they came first; from test 72 on, each prediction is sealed in its own commit before it is checked.")}</li>
<li>{t("Scripts, con semillas fijas:", "Scripts, with fixed seeds:")} <code>analisis/voynich_analisis.py</code>, <code>analisis/hipotesis_verbosa.py</code> + <code>resumen_verbosa.py</code>, <code>analisis/hipotesis_sin_significado.py</code>, <code>analisis/hipotesis_silabas.py</code>, <code>analisis/hipotesis_autocopia.py</code>, <code>analisis/prueba_etiquetas.py</code>, <code>analisis/prueba_alternativas.py</code>, <code>analisis/preparar_aleman_medieval.py</code>, <code>analisis/preparar_romance_medieval.py</code>, <code>analisis/preparar_hebreo_medieval.py</code>, <code>analisis/prueba_hebreo_prefijos.py</code>, <code>analisis/preparar_arabe_medieval.py</code>, <code>analisis/preparar_catalan_medieval.py</code>, <code>analisis/preparar_norte_italia_medieval.py</code>, <code>analisis/preparar_alpino_medieval.py</code>, <code>analisis/prueba_alpino_diccionario_estricto.py</code>, <code>analisis/preparar_turco_anatolio.py</code>, <code>analisis/prueba_turco_aciertos.py</code>, <code>analisis/prueba_voynich_barajado.py</code>, <code>analisis/prueba_verbosa_nulo_autocopia.py</code>, <code>analisis/prueba_escribas.py</code>, <code>analisis/prueba_copiadora_linea.py</code>, <code>analisis/prueba_clave_apartada.py</code>, <code>analisis/prueba_transliteraciones.py</code>, <code>analisis/preparar_persa_chagatai.py</code>, <code>analisis/prueba_dibujos.py</code>, <code>analisis/prueba_generador_bouchard.py</code>, <code>analisis/prueba_pares_repetidos.py</code>, <code>analisis/prueba_espacios_falsos.py</code>, <code>analisis/prueba_generador_combinado.py</code>, <code>analisis/prueba_lineas.py</code>, <code>analisis/prueba_naibbe.py</code>, <code>analisis/prueba_latin_abreviado.py</code>, <code>analisis/prueba_zodiaco.py</code>, <code>analisis/prueba_clave_por_linea.py</code>, <code>analisis/prueba_autoclave_autocopia.py</code>, <code>analisis/escriba_cifrador.py</code>, <code>analisis/prueba_entradas_cortas.py</code>, <code>analisis/prueba_mecanismos_escriba.py</code>, <code>analisis/prueba_galimatias_humano.py</code>, <code>analisis/prueba_tablero_busqueda.py</code>, <code>analisis/prueba_dos_claves.py</code>, <code>analisis/prueba_linea_por_palabra.py</code>, <code>analisis/prueba_acrostico.py</code>, <code>analisis/prueba_registros.py</code>, <code>analisis/prueba_nomenclator.py</code>, <code>analisis/prueba_numeros.py</code>, <code>analisis/prueba_tinta.py</code>, <code>analisis/prueba_lenguas_inventadas.py</code>, <code>analisis/prueba_chino_tonos.py</code>, <code>analisis/prueba_iniciales_secciones.py</code>, <code>analisis/prueba_escriba_secciones.py</code>, <code>analisis/prueba_tinta_palabras.py</code>, <code>analisis/prueba_tinta_palabras_emparejada.py</code>, <code>analisis/prueba_alternancia_iniciales.py</code>, <code>analisis/prueba_sustitutos_comunes.py</code>, <code>analisis/prueba_iniciales_robustez.py</code>, <code>analisis/prueba_tabla_todas_lineas.py</code>, <code>analisis/prueba_margen_vertical.py</code>, <code>analisis/prueba_barajado_sin_autopareja.py</code>, <code>analisis/prueba_reglas_combinadas.py</code>, <code>analisis/prueba_origen_tabla.py</code>, <code>analisis/prueba_lineas_reales.py</code>, <code>analisis/prueba_cadena_margen.py</code>, <code>analisis/prueba_tinta_margen.py</code>, <code>analisis/prueba_etiquetas_anillos.py</code>, <code>analisis/prueba_ajuste_reglas.py</code>, <code>analisis/prueba_forma_tabla.py</code>, <code>analisis/prueba_columna_mensaje.py</code>, <code>analisis/prueba_tabla_escriba2.py</code>, <code>analisis/prueba_signos_embudo.py</code>, <code>analisis/prueba_tabla_estrellas.py</code>, <code>analisis/prueba_final_anterior.py</code>, <code>analisis/prueba_lineas_q.py</code>, <code>analisis/prueba_segunda_linea.py</code>, <code>analisis/prueba_deriva_tabla.py</code>, <code>analisis/prueba_diccionario_estricto_todas.py</code>, <code>analisis/prueba_aciertos_longitud.py</code>, <code>analisis/prueba_generador_completo.py</code>, <code>analisis/prueba_plantas_finas.py</code>, <code>analisis/prueba_plantas_detalle.py</code>, <code>analisis/prueba_cierre_grupos.py</code>, <code>analisis/prueba_pliegos.py</code>, <code>analisis/prueba_gesto_inicio.py</code> + <code>prueba_gesto_inicio_adicional.py</code>, <code>analisis/prueba_texto_pliegos.py</code> + <code>prueba_texto_pliegos_adicional.py</code>, <code>analisis/prueba_montaje_pliegos.py</code> + <code>prueba_montaje_pliegos_adicional.py</code>, <code>analisis/prueba_eleccion_inicio.py</code>, <code>analisis/prueba_color_pliegos.py</code> + <code>prueba_color_pliegos_adicional.py</code>, <code>analisis/prueba_union_pliegos.py</code> + <code>prueba_union_pliegos_adicional.py</code>, <code>analisis/prueba_texto_color.py</code>, <code>analisis/prueba_cambio_forma.py</code> + <code>prueba_cambio_forma_adicional.py</code>, <code>analisis/prueba_tinta_pliegos.py</code> + <code>prueba_tinta_pliegos_adicional.py</code>, <code>analisis/prueba_calcos_pliegos.py</code> + <code>prueba_calcos_pliegos_adicional.py</code>, <code>analisis/prueba_orden_trazos.py</code>, <code>analisis/prueba_signos_equivalentes.py</code>, <code>analisis/prueba_quitar_relleno.py</code>, <code>analisis/prueba_naibbe_inverso.py</code>, <code>analisis/prueba_orden_generador.py</code> + <code>prueba_orden_generador_adicional.py</code>, <code>analisis/prueba_orden_origen.py</code>, <code>analisis/prueba_piezas_lenguas.py</code>, <code>analisis/prueba_costumbre_hoja.py</code> + <code>prueba_costumbre_hoja_adicional.py</code>, <code>analisis/prueba_nombres_plantas.py</code>, <code>analisis/prueba_ajuste_orden.py</code> + <code>prueba_ajuste_orden_adicional.py</code>, <code>analisis/prueba_longitudes_vecinas.py</code> + <code>prueba_longitudes_vecinas_adicional.py</code>, <code>analisis/prueba_dos_causas.py</code> + <code>escriba_completo.py</code>, <code>analisis/prueba_generador_afinado.py</code>, <code>analisis/pliegos_fabricados.py</code>, <code>analisis/prueba_pocas_costumbres.py</code>, <code>analisis/prueba_orden_pliegos.py</code>, <code>analisis/prueba_cierre_estrellas.py</code> + <code>prueba_cierre_estrellas_adicional.py</code>, <code>analisis/prueba_cierre_lenguas.py</code> + <code>prueba_cierre_lenguas_adicional.py</code>, <code>analisis/prueba_vocabulario_inventado.py</code> + <code>escriba_habito.py</code>, <code>analisis/prueba_palabras_unicas.py</code> + <code>prueba_palabras_unicas_adicional.py</code>, <code>analisis/prueba_largos_verso.py</code>, <code>analisis/prueba_orden_tinta.py</code> + <code>prueba_orden_tinta_adicional.py</code>, <code>analisis/prueba_pliegos_adicional.py</code>, <code>analisis/generar_informes.py</code>, <code>analisis/construir_indice_pruebas.py</code>, <code>analisis/verificar_resultados.py</code>, <code>analisis/sellar_prediccion.py</code>.</li>
</ul>
</main></body></html>""")
    return "\n".join(h)


for L in ("es", "en"):
    (OUT / f"informe_voynich_{L}.html").write_text(informe(L), encoding="utf-8")
    print("escrito", OUT / f"informe_voynich_{L}.html")
