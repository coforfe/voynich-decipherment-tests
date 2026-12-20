"""Análisis estadístico del manuscrito Voynich (transliteración EVA, ZL 3b).

Uso:  python3 -I analisis/voynich_analisis.py <carpeta_proyecto>

Lee datos/raw/ZL3b-n.txt y los textos de datos/referencia/, y escribe:
  datos/derivados/  corpus limpio y fragmentos legibles
  resultados/       tablas CSV/JSON
  figuras/          gráficos PNG
No modifica los archivos de datos/raw ni de datos/referencia.
"""
import collections
import csv
import json
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RAW = ROOT / "datos" / "raw" / "ZL3b-n.txt"
REF = ROOT / "datos" / "referencia"
DER = ROOT / "datos" / "derivados"
RES = ROOT / "resultados"
FIG = ROOT / "figuras"
for d in (DER, RES, FIG):
    d.mkdir(parents=True, exist_ok=True)

SEED = 20261209
rng = random.Random(SEED)

# ---------------------------------------------------------------------------
# 1. Lectura del formato IVTFF
# ---------------------------------------------------------------------------
PAGE_RE = re.compile(r"^<(f\w+)>\s+<!(.*)>")
LINE_RE = re.compile(r"^<(f\w+)\.(\d+),(.)(\w)(\w*)>\s+(.*)$")
SECCION = {"T": "texto", "H": "herbario", "A": "astronómico", "Z": "zodiaco",
           "B": "balneológico", "C": "cosmológico", "P": "farmacéutico",
           "S": "recetas (estrellas)"}


def limpiar_eva(texto):
    """Quita marcas IVTFF y devuelve la lista de palabras EVA."""
    t = re.sub(r"<![^>]*>", "", texto)          # comentarios en línea
    t = re.sub(r"<->", ".", t)                   # interrupción por dibujo = espacio
    t = re.sub(r"<[^>]*>", "", t)                # <%> <$> y otras marcas
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)  # lecturas alternativas: la 1.ª
    t = t.replace("{", "").replace("}", "")      # ligaduras
    t = re.sub(r"@\d+;", "?", t)                 # glifos raros
    return [w for w in re.split(r"[.,\s]+", t) if w]


paginas, lineas = {}, []
with RAW.open(encoding="ascii", errors="replace") as fh:
    for raw in fh:
        raw = raw.rstrip("\n")
        if raw.startswith("#") or not raw.strip():
            continue
        m = PAGE_RE.match(raw)
        if m:
            vars_ = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
            paginas[m.group(1)] = vars_
            continue
        m = LINE_RE.match(raw)
        if m:
            folio, n, _, tipo, sub, texto = m.groups()
            meta = paginas.get(folio, {})
            lineas.append({
                "folio": folio, "linea": int(n), "tipo": tipo, "subtipo": sub,
                "seccion": SECCION.get(meta.get("I", ""), meta.get("I", "?")),
                "lengua_currier": meta.get("L", "?"), "mano": meta.get("H", "?"),
                "original": texto, "palabras": limpiar_eva(texto),
            })

with (DER / "voynich_eva_limpio.tsv").open("w", newline="") as fh:
    w = csv.writer(fh, delimiter="\t")
    w.writerow(["folio", "linea", "tipo", "seccion", "lengua_currier", "mano", "texto_eva"])
    for L in lineas:
        w.writerow([L["folio"], L["linea"], L["tipo"] + L["subtipo"], L["seccion"],
                    L["lengua_currier"], L["mano"], " ".join(L["palabras"])])

# Fragmento legible: primeras páginas del libro
with (DER / "fragmento_f1r_f3v.txt").open("w") as fh:
    fh.write("Manuscrito Voynich, folios 1r-3v, transliteración EVA (ZL 3b, voynich.nu)\n")
    fh.write("Cada palabra EVA está separada por un espacio. '?' = glifo ilegible o raro.\n\n")
    actual = None
    for L in lineas:
        if L["folio"] not in ("f1r", "f1v", "f2r", "f2v", "f3r", "f3v"):
            continue
        if L["folio"] != actual:
            actual = L["folio"]
            fh.write(f"\n== {actual}  (sección: {L['seccion']}, lengua de Currier: "
                     f"{L['lengua_currier']}, mano: {L['mano']}) ==\n")
        fh.write(f"{L['linea']:>3}  {' '.join(L['palabras'])}\n")

# ---------------------------------------------------------------------------
# 2. Corpus de trabajo
# ---------------------------------------------------------------------------
def ok(wd):
    return "?" not in wd and "*" not in wd and re.fullmatch(r"[a-z]+", wd)


texto_corrido = [L for L in lineas if L["tipo"] == "P"]   # párrafos (sin etiquetas)
vms = [wd for L in texto_corrido for wd in L["palabras"] if ok(wd)]
vms_A = [wd for L in texto_corrido if L["lengua_currier"] == "A" for wd in L["palabras"] if ok(wd)]
vms_B = [wd for L in texto_corrido if L["lengua_currier"] == "B" for wd in L["palabras"] if ok(wd)]

GLIFOS = [("cth", "T"), ("ckh", "K"), ("cph", "P"), ("cfh", "F"), ("ch", "C"), ("sh", "S")]


def fusionar(wd):
    """EVA -> glifos: 'ch', 'sh' y las 'gallows' con pedestal son un solo signo."""
    for a, b in GLIFOS:
        wd = wd.replace(a, b)
    return wd


def leer_gutenberg(nombre, desde=None):
    t = (REF / nombre).read_text(encoding="utf-8", errors="replace")
    ini = t.find("*** START")
    fin = t.find("*** END")
    t = t[t.find("\n", ini) + 1:fin] if ini >= 0 and fin > 0 else t
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    palabras = re.findall(r"[a-z]+", t)
    # saltar prólogos editoriales (en inglés o alemán) hasta la primera palabra del texto
    return palabras[palabras.index(desde):] if desde else palabras


refs = {
    "Latín (César)": leer_gutenberg("pg218_latin_caesar.txt", "gallia"),
    "Latín (Descartes)": leer_gutenberg("pg23306_latin_descartes.txt", "sapientissimis"),
    "Español (Quijote)": leer_gutenberg("pg2000_es_quijote.txt"),
    "Inglés (Austen)": leer_gutenberg("pg1342_en_austen.txt"),
}

corpora = {"Voynich (EVA)": vms, "Voynich (glifos)": [fusionar(w) for w in vms]}
corpora.update(refs)
N = min(len(v) for v in corpora.values())   # muestra de igual tamaño


def entropias(palabras):
    s = " ".join(palabras)
    uni = collections.Counter(s)
    bi = collections.Counter(zip(s, s[1:]))
    n1, n2 = sum(uni.values()), sum(bi.values())
    h1 = -sum(c / n1 * math.log2(c / n1) for c in uni.values())
    h12 = -sum(c / n2 * math.log2(c / n2) for c in bi.values())
    return len(uni), math.log2(len(uni)), h1, h12 - h1


tabla = []
for nombre, pal in corpora.items():
    m = pal[:N]
    cnt = collections.Counter(m)
    k, h0, h1, h2 = entropias(m)
    repes = sum(1 for a, b in zip(m, m[1:]) if a == b)
    tabla.append({
        "corpus": nombre, "palabras_muestra": len(m), "palabras_total": len(pal),
        "vocabulario": len(cnt), "pct_hapax": 100 * sum(1 for c in cnt.values() if c == 1) / len(cnt),
        "long_media": sum(map(len, m)) / len(m), "simbolos": k,
        "h0": h0, "h1": h1, "h2_condicional": h2,
        "repeticiones_consecutivas_por_mil": 1000 * repes / len(m),
    })
with (RES / "estadisticas_comparadas.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=tabla[0].keys())
    w.writeheader()
    w.writerows(tabla)

# Palabras más frecuentes
top = {"todo": collections.Counter(vms).most_common(25),
       "lengua_A": collections.Counter(vms_A).most_common(15),
       "lengua_B": collections.Counter(vms_B).most_common(15)}
por_seccion = collections.defaultdict(list)
for L in texto_corrido:
    por_seccion[L["seccion"]].extend(wd for wd in L["palabras"] if ok(wd))
top["por_seccion"] = {s: collections.Counter(v).most_common(8) for s, v in por_seccion.items()}
top["tam_seccion"] = {s: len(v) for s, v in por_seccion.items()}

# Posición de los glifos dentro de la palabra
pos = collections.defaultdict(lambda: [0, 0, 0, 0])   # inicial, medial, final, sola
for wd in corpora["Voynich (glifos)"]:
    if len(wd) == 1:
        pos[wd][3] += 1
        continue
    pos[wd[0]][0] += 1
    pos[wd[-1]][2] += 1
    for c in wd[1:-1]:
        pos[c][1] += 1
posicion = []
for g, (i, me, f, so) in sorted(pos.items(), key=lambda x: -sum(x[1])):
    tot = i + me + f + so
    posicion.append({"glifo": g, "total": tot, "pct_inicial": 100 * i / tot,
                     "pct_medial": 100 * me / tot, "pct_final": 100 * f / tot})
with (RES / "posicion_glifos.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=posicion[0].keys())
    w.writeheader()
    w.writerows(posicion)

# Primeras letras de línea frente al resto (efecto de "línea" en el Voynich)
ini_linea, resto = collections.Counter(), collections.Counter()
for L in texto_corrido:
    ws = [fusionar(w) for w in L["palabras"] if ok(w)]
    if ws:
        ini_linea[ws[0][0]] += 1
        resto.update(w[0] for w in ws[1:])


def sukhotin(palabras):
    """Algoritmo de Sukhotin: separa símbolos en 'vocales' y 'consonantes'."""
    simb = sorted({c for w in palabras for c in w})
    idx = {c: i for i, c in enumerate(simb)}
    M = np.zeros((len(simb), len(simb)))
    for w in palabras:
        for a, b in zip(w, w[1:]):
            if a != b:
                M[idx[a], idx[b]] += 1
                M[idx[b], idx[a]] += 1
    suma = M.sum(1)
    vocal = np.zeros(len(simb), bool)
    while True:
        cand = np.where(~vocal, suma, -np.inf)
        j = int(np.argmax(cand))
        if cand[j] <= 0:
            break
        vocal[j] = True
        suma = suma - 2 * M[:, j]
    return [s for s, v in zip(simb, vocal) if v]


sukh = {n: sukhotin(corpora[n][:N]) for n in ("Voynich (glifos)", "Latín (César)", "Español (Quijote)")}

# ---------------------------------------------------------------------------
# 3. Experimento: ¿es una sustitución simple de latín o español?
#    Solver por ascenso de colina con bigramas. Control: el mismo solver sobre
#    un texto real cifrado con una sustitución aleatoria.
# ---------------------------------------------------------------------------
ALFA = " abcdefghijklmnopqrstuvwxyz"


def modelo_bigramas(palabras):
    s = " " + " ".join(palabras) + " "
    C = np.ones((27, 27))
    for a, b in zip(s, s[1:]):
        C[ALFA.index(a), ALFA.index(b)] += 1
    return np.log(C / C.sum(1, keepdims=True))


def resolver(cifr, LP, iters=12000, reinicios=6, rs=None):
    """cifr: lista de palabras en símbolos arbitrarios. Devuelve dict símbolo->letra."""
    simb = sorted({c for w in cifr for c in w}, key=lambda c: (-sum(w.count(c) for w in cifr), c))
    assert len(simb) <= 26, f"demasiados símbolos: {len(simb)}"
    k = len(simb) + 1                        # +1 = espacio
    idx = {c: i + 1 for i, c in enumerate(simb)}
    s = [0] + [x for w in cifr for x in [idx[c] for c in w] + [0]]
    C = np.zeros((k, k))
    for a, b in zip(s, s[1:]):
        C[a, b] += 1
    mejor_g, mejor_m = -np.inf, None
    for _ in range(reinicios):
        letras = list(range(1, 27))
        rs.shuffle(letras)
        m = np.array([0] + letras[: k - 1])    # el espacio se queda en el espacio
        libres = letras[k - 1:]
        g = (C * LP[np.ix_(m, m)]).sum()
        for _ in range(iters):
            m2 = m.copy()
            i = rs.randrange(1, k)
            if libres and rs.random() < 0.3:
                j = rs.randrange(len(libres))
                m2[i], libres2 = libres[j], libres[:j] + [m[i]] + libres[j + 1:]
            else:
                j = rs.randrange(1, k)
                m2[i], m2[j] = m[j], m[i]
                libres2 = libres
            g2 = (C * LP[np.ix_(m2, m2)]).sum()
            if g2 >= g:
                m, g, libres = m2, g2, libres2
        if g > mejor_g:
            mejor_g, mejor_m = g, m
    clave = {c: ALFA[mejor_m[idx[c]]] for c in simb}
    return clave, mejor_g / C.sum()


def descifrar(palabras, clave):
    return ["".join(clave[c] for c in w) for w in palabras]


def aciertos(palabras, vocab, minlen=3):
    largas = [w for w in palabras if len(w) >= minlen]
    return 100 * sum(w in vocab for w in largas) / max(1, len(largas))


experimentos = []
MUESTRA = 4000
idiomas = {
    "latín": (refs["Latín (César)"], refs["Latín (Descartes)"]),
    "español": (refs["Español (Quijote)"][:150000], refs["Español (Quijote)"][200000:]),
}
vms_g = [w for w in corpora["Voynich (glifos)"]]
# símbolos del Voynich con frecuencia muy baja: se quitan las palabras que los usan
frec = collections.Counter(c for w in vms_g for c in w)
comunes = {c for c, _ in frec.most_common(24)}
vms_g = [w for w in vms_g if set(w) <= comunes]
inicio_f1r = [fusionar(w) for L in lineas if L["folio"] == "f1r" and L["tipo"] == "P"
              for w in L["palabras"] if ok(w)]
inicio_f1r = [w for w in inicio_f1r if set(w) <= comunes]
descifrados = {}
for lengua, (entreno, prueba) in idiomas.items():
    LP = modelo_bigramas(entreno)
    vocab = set(entreno)
    techo = aciertos(prueba[:MUESTRA], vocab)
    # control: texto real cifrado con una sustitución aleatoria
    perm = list("abcdefghijklmnopqrstuvwxyz")
    rng.shuffle(perm)
    cif = dict(zip("abcdefghijklmnopqrstuvwxyz", perm))
    control = ["".join(cif[c] for c in w) for w in prueba[:MUESTRA]]
    clave_c, p_c = resolver(control, LP, rs=rng)
    dec_c = descifrar(control, clave_c)
    exactas = 100 * sum(a == b for a, b in zip(dec_c, prueba[:MUESTRA])) / MUESTRA
    # Voynich
    clave_v, p_v = resolver(vms_g[:MUESTRA], LP, rs=rng)
    dec_v = descifrar(vms_g[:MUESTRA], clave_v)
    # referencia de azar: claves aleatorias
    azar = []
    for _ in range(20):
        letras = list("abcdefghijklmnopqrstuvwxyz")
        rng.shuffle(letras)
        clave_r = dict(zip(sorted(comunes), letras))
        azar.append(aciertos(descifrar(vms_g[:MUESTRA], clave_r), vocab))
    experimentos.append({
        "lengua": lengua,
        "techo_texto_real_sin_cifrar_pct": techo,
        "control_cifrado_aciertos_vocab_pct": aciertos(dec_c, vocab),
        "control_palabras_exactas_pct": exactas,
        "control_logverosimilitud_media": p_c,
        "voynich_aciertos_vocab_pct": aciertos(dec_v, vocab),
        "voynich_logverosimilitud_media": p_v,
        "voynich_azar_aciertos_media_pct": sum(azar) / len(azar),
        "clave_voynich": clave_v,
        "ejemplo_control": " ".join(dec_c[:25]),
    })
    descifrados[lengua] = " ".join(descifrar(inicio_f1r[:40], clave_v))

resumen = {
    "fuente": "ZL3b-n.txt (voynich.nu, v3b 13/05/2025)",
    "paginas": len(paginas), "lineas": len(lineas),
    "lineas_parrafo": len(texto_corrido),
    "palabras_parrafo_legibles": len(vms), "palabras_A": len(vms_A), "palabras_B": len(vms_B),
    "muestra_comparacion": N, "semilla": SEED,
    "top": top, "sukhotin_vocales": sukh,
    "inicio_linea_top": ini_linea.most_common(8),
    "resto_top": resto.most_common(8),
    "inicio_linea_total": sum(ini_linea.values()), "resto_total": sum(resto.values()),
    "experimentos": experimentos,
    "f1r_glifos": " ".join(inicio_f1r[:40]),
    "f1r_descifrado": descifrados,
}
(RES / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=1))

# ---------------------------------------------------------------------------
# 4. Figuras
# ---------------------------------------------------------------------------
COLORES = {"Voynich (EVA)": "#257de0", "Latín (César)": "#f47230",
           "Español (Quijote)": "#00b894", "Inglés (Austen)": "#f2a600"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                     "xtick.color": "#666666", "ytick.color": "#666666"})

fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
for nombre, col in COLORES.items():
    f = sorted(collections.Counter(corpora[nombre][:N]).values(), reverse=True)
    ax.loglog(range(1, len(f) + 1), f, color=col, lw=2, label=nombre)
ax.set_xlabel("Rango de la palabra")
ax.set_ylabel("Frecuencia")
ax.set_title(f"Ley de Zipf con {N:,} palabras de cada texto".replace(",", "."), loc="left")
ax.grid(color="#e6e6e6", lw=0.6)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG / "zipf.png")

fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
for nombre, col in COLORES.items():
    lon = collections.Counter(len(w) for w in corpora[nombre][:N])
    xs = range(1, 16)
    ax.plot(xs, [100 * lon[x] / N for x in xs], color=col, lw=2, marker="o", ms=4, label=nombre)
ax.set_xlabel("Longitud de la palabra (letras EVA)")
ax.set_ylabel("% de palabras")
ax.set_title("Distribución de la longitud de palabra", loc="left")
ax.grid(color="#e6e6e6", lw=0.6)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG / "longitud_palabras.png")

# Series de las figuras, para que el generador de informes las dibuje en cada idioma
series = {nombre: {"zipf": sorted(collections.Counter(corpora[nombre][:N]).values(), reverse=True),
                   "longitud": [100 * collections.Counter(len(w) for w in corpora[nombre][:N])[x] / N
                                for x in range(1, 16)]}
          for nombre in COLORES}
(RES / "series_figuras.json").write_text(json.dumps({"N": N, "series": series}, ensure_ascii=False))

print(json.dumps({k: resumen[k] for k in ("paginas", "lineas", "lineas_parrafo",
                  "palabras_parrafo_legibles", "palabras_A", "palabras_B", "muestra_comparacion")},
                 ensure_ascii=False))
for t in tabla:
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items()})
for e in experimentos:
    print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in e.items()})
print("Sukhotin:", sukh)
print("f1r glifos:", resumen["f1r_glifos"])
print("f1r descifrado:", descifrados)
print("top:", top["todo"][:15])
print("A:", top["lengua_A"][:10])
print("B:", top["lengua_B"][:10])
print("secciones:", top["tam_seccion"])
print("inicio linea:", resumen["inicio_linea_top"], "resto:", resumen["resto_top"])
