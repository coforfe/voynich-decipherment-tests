"""Prueba 6: ETIQUETAS Y DIBUJOS. ¿Está el texto ligado a sus dibujos?

Sin usar imágenes, la transliteración permite tres comprobaciones:

  A. Etiquetas y texto de su página. En un libro con significado, la etiqueta de un dibujo
     (el nombre de una planta o de un frasco) suele aparecer en el texto de esa misma página.
     Se mide qué % de etiquetas aparece en el texto de su página, exacta o con un glifo de
     diferencia, frente a lo que ocurre con el texto de otra página de la misma sección
     (prueba de permutación).
  B. Etiquetas del zodíaco. Cada página del zodíaco tiene unas 30 figuras con etiqueta. Si
     fueran nombres (de días o de estrellas) deberían ser variadas; si se copian unas de
     otras, se parecerán entre sí dentro de la página. Se mide la distancia de edición de
     cada etiqueta a la más parecida de su página frente a la de otra página del zodíaco.
  C. Primera palabra de cada página del herbario. Un herbario real empieza cada entrada con
     el nombre de la planta, una palabra rara en el resto del libro. Se mide si las primeras
     palabras son únicas y si siguen siéndolo al quitarles el primer glifo (la «gallow»
     decorativa con que suelen empezar los párrafos).

Uso:  python3 -I analisis/prueba_etiquetas.py <carpeta_proyecto>
"""
import collections
import csv
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
RAW = ROOT / "datos" / "raw" / "ZL3b-n.txt"
RES = ROOT / "resultados"
SEED = 20261214
PERM = 2000
rs = random.Random(SEED)
SECCION = {"T": "texto", "H": "herbario", "A": "astronómico", "Z": "zodiaco", "B": "balneológico",
           "C": "cosmológico", "P": "farmacéutico", "S": "recetas"}


def limpiar(texto):
    t = re.sub(r"<![^>]*>", "", texto)
    t = re.sub(r"<->", ".", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"@\d+;", "?", t)
    return [w for w in re.split(r"[.,\s]+", t) if re.fullmatch(r"[a-z]+", w)]


meta, lineas = {}, []
for raw in RAW.read_text(encoding="ascii", errors="replace").splitlines():
    m = re.match(r"^<(f\w+)>\s+<!(.*)>", raw)
    if m:
        meta[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
        continue
    m = re.match(r"^<(f\w+)\.(\d+),(.)(\w)(\w*)>\s+(.*)$", raw)
    if m:
        f, n, marca, tipo, sub, txt = m.groups()
        lineas.append({"folio": f, "n": int(n), "marca": marca, "tipo": tipo,
                       "seccion": SECCION.get(meta[f].get("I"), "?"), "palabras": limpiar(txt)})

texto_pag = collections.defaultdict(list)
for L in lineas:
    if L["tipo"] == "P":
        texto_pag[L["folio"]].extend(L["palabras"])
todo_texto = [w for v in texto_pag.values() for w in v]
FREC = collections.Counter(todo_texto)


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def dist1(a, b):
    """True si a y b difieren en exactamente una inserción, borrado o cambio."""
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or a == b:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


_cache = {}


def en_pagina(w, f, maxd):
    """¿Aparece w en el texto de la página f (exacta, o con un glifo de diferencia)?"""
    clave = (w, f, maxd)
    if clave not in _cache:
        voc = vocab_pag[f]
        _cache[clave] = w in voc or (maxd == 1 and any(dist1(w, v) for v in voc))
    return _cache[clave]


# ---------------------------------------------------------------------------
# A. Etiquetas y texto de su página
# ---------------------------------------------------------------------------
etiquetas = collections.defaultdict(list)      # folio -> etiquetas de una sola palabra
for L in lineas:
    if L["tipo"] == "L" and len(L["palabras"]) == 1 and len(L["palabras"][0]) >= 3:
        etiquetas[L["folio"]].append(L["palabras"][0])
paginas = [f for f in etiquetas if len(texto_pag.get(f, [])) >= 20]
por_seccion = collections.defaultdict(list)
for f in paginas:
    por_seccion[meta[f].get("I")].append(f)
vocab_pag = {f: set(texto_pag[f]) for f in texto_pag}


def tasa(asignacion, maxd):
    """% de etiquetas que aparecen (a distancia <= maxd) en el texto de la página asignada."""
    tot = ok = 0
    for f_et, f_txt in asignacion:
        for w in etiquetas[f_et]:
            tot += 1
            ok += en_pagina(w, f_txt, maxd)
    return 100 * ok / tot


resA = []
grupos = {"Todas las secciones": paginas,
          **{SECCION[s]: v for s, v in por_seccion.items() if len(v) >= 4}}
for nombre, pags in grupos.items():
    propia = [(f, f) for f in pags]
    for maxd in (0, 1):
        real = tasa(propia, maxd)
        nulos = []
        for _ in range(PERM):
            asig = []
            for f in pags:     # otra página de la misma sección (si hay), si no de cualquiera
                misma = [g for g in por_seccion[meta[f].get("I")] if g != f] or [g for g in pags if g != f]
                asig.append((f, rs.choice(misma)))
            nulos.append(tasa(asig, maxd))
        p = (1 + sum(x >= real for x in nulos)) / (1 + len(nulos))
        fila = {"grupo": nombre, "paginas": len(pags), "etiquetas": sum(len(etiquetas[f]) for f in pags),
                "distancia_max": maxd, "pct_en_su_pagina": real,
                "pct_en_otra_pagina_media": sum(nulos) / len(nulos),
                "pct_en_otra_pagina_p95": sorted(nulos)[int(0.95 * len(nulos))], "p_valor": p}
        resA.append(fila)
        print("A", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in fila.items()}, flush=True)

# también: ¿las etiquetas son palabras del texto en general?
todas_et = [w for f in etiquetas for w in etiquetas[f]]
pct_et_en_libro = 100 * sum(w in FREC for w in todas_et) / len(todas_et)

# ---------------------------------------------------------------------------
# B. Etiquetas del zodíaco: parecido dentro de la página
# ---------------------------------------------------------------------------
zod = collections.defaultdict(list)
for L in lineas:
    if L["tipo"] == "L" and L["seccion"] == "zodiaco":
        for w in L["palabras"]:
            if len(w) >= 2:
                zod[L["folio"]].append(w)
zod = {f: v for f, v in zod.items() if len(v) >= 10}


def dist_min_media(grupo_a, grupo_b, misma):
    ds = []
    for i, w in enumerate(grupo_a):
        otros = [v for j, v in enumerate(grupo_b) if not (misma and j == i)]
        ds.append(min(lev(w, v) / max(len(w), len(v)) for v in otros))
    return sum(ds) / len(ds)


real_B = sum(dist_min_media(v, v, True) for v in zod.values()) / len(zod)
nulos_B = []
folios_z = list(zod)
for _ in range(200):
    acc = []
    for f, v in zod.items():
        g = rs.choice([x for x in folios_z if x != f])
        otra = rs.sample(zod[g], min(len(zod[g]), len(v) - 1))
        acc.append(dist_min_media(v, otra, False))
    nulos_B.append(sum(acc) / len(acc))
p_B = (1 + sum(x <= real_B for x in nulos_B)) / (1 + len(nulos_B))
# referencia: grupos de palabras del texto corrido tomadas de una misma página (mismo tamaño)
ref_txt = []
pags_txt = [f for f, v in texto_pag.items() if len(v) >= 60]
for _ in range(200):
    f = rs.choice(pags_txt)
    muestra = rs.sample(texto_pag[f], 25)
    ref_txt.append(dist_min_media(muestra, muestra, True))
# referencia de «lista de nombres»: palabras distintas de un texto latino real, en grupos
# del mismo tamaño que una página del zodíaco
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hipotesis_sin_significado as h3  # noqa: E402
latin = list(dict.fromkeys(w for w in h3.leer_texto("pg218_latin_caesar.txt", ["gallia"]) if len(w) >= 3))
ref_lat = []
for _ in range(200):
    i = rs.randrange(len(latin) - 30)
    grupo = latin[i:i + 28]
    ref_lat.append(dist_min_media(grupo, grupo, True))
repetidas_otra = 100 * sum(any(w in zod[g] for g in zod if g != f) for f, v in zod.items() for w in v) / sum(map(len, zod.values()))
ini_o = 100 * sum(w.startswith(("ot", "ok", "op", "of")) for v in zod.values() for w in v) / sum(map(len, zod.values()))
ini_o_txt = 100 * sum(w.startswith(("ot", "ok", "op", "of")) for w in todo_texto) / len(todo_texto)
resB = {"paginas": len(zod), "etiquetas": sum(map(len, zod.values())),
        "dist_misma_pagina": real_B, "dist_otra_pagina_media": sum(nulos_B) / len(nulos_B),
        "dist_otra_pagina_p5": sorted(nulos_B)[int(0.05 * len(nulos_B))], "p_valor": p_B,
        "dist_texto_misma_pagina_media": sum(ref_txt) / len(ref_txt),
        "dist_latin_palabras_distintas_media": sum(ref_lat) / len(ref_lat),
        "pct_repetidas_en_otra_pagina": repetidas_otra, "pct_empiezan_o_gallow": ini_o,
        "pct_empiezan_o_gallow_texto": ini_o_txt}
print("B", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in resB.items()}, flush=True)

# ---------------------------------------------------------------------------
# C. Primera palabra de cada página del herbario
# ---------------------------------------------------------------------------
GALLOWS = ("cth", "ckh", "cph", "cfh", "p", "t", "k", "f")


def quitar_gallow(w):
    for g in GALLOWS:
        if w.startswith(g) and len(w) > len(g):
            return w[len(g):]
    return None


primeras, primeras_parr, resto = [], [], []
vistas = set()
for L in lineas:
    if L["tipo"] != "P" or L["seccion"] != "herbario" or not L["palabras"]:
        continue
    if L["folio"] not in vistas:
        vistas.add(L["folio"])
        primeras.append(L["palabras"][0])
        resto.extend(L["palabras"][1:])
    elif L["marca"] == "*":
        primeras_parr.append(L["palabras"][0])
        resto.extend(L["palabras"][1:])
    else:
        resto.extend(L["palabras"][1:])        # las primeras de línea normal se excluyen


def pct_unica(ws):
    return 100 * sum(FREC[w] == 1 for w in ws) / len(ws)


def pct_sin_gallow_existe(ws):
    q = [quitar_gallow(w) for w in ws]
    q = [x for x in q if x]
    return 100 * sum(x in FREC for x in q) / len(q), len(q)


con_gallow = [w for w in resto if quitar_gallow(w)]
muestra_ctrl = rs.sample(con_gallow, min(len(con_gallow), 2000))
resC = {
    "paginas_herbario": len(primeras),
    "pct_unica_primera_de_pagina": pct_unica(primeras),
    "pct_unica_primera_de_parrafo": pct_unica(primeras_parr) if primeras_parr else None,
    "pct_unica_resto_palabras": pct_unica(resto),
    "pct_primera_empieza_gallow": 100 * sum(bool(quitar_gallow(w)) for w in primeras) / len(primeras),
    "pct_resto_empieza_gallow": 100 * len(con_gallow) / len(resto),
    "pct_sin_gallow_existe_primera": pct_sin_gallow_existe(primeras)[0],
    "pct_sin_gallow_existe_control": pct_sin_gallow_existe(muestra_ctrl)[0],
    "pct_unica_control_con_gallow": pct_unica(muestra_ctrl),
}
print("C", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in resC.items()}, flush=True)

ejemplos = {
    "etiquetas_farmaceutico": {f: etiquetas[f][:8] for f in por_seccion.get("P", [])[:3]},
    "zodiaco": {f: v[:12] for f, v in list(zod.items())[:3]},
    "primeras_herbario": primeras[:20],
    "primeras_sin_gallow": [quitar_gallow(w) for w in primeras[:20]],
}
with (RES / "prueba_etiquetas_A.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=resA[0].keys())
    w.writeheader()
    w.writerows(resA)
(RES / "prueba_etiquetas.json").write_text(json.dumps(
    {"semilla": SEED, "permutaciones": PERM, "pct_etiquetas_en_el_libro": pct_et_en_libro,
     "B_zodiaco": resB, "C_herbario": resC, "ejemplos": ejemplos}, ensure_ascii=False, indent=1))
print("etiquetas que existen en el texto del libro: %.1f %%" % pct_et_en_libro)
