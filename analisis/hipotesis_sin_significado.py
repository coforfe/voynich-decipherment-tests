"""Hipótesis 3: el Voynich es texto SIN SIGNIFICADO, producido por un procedimiento mecánico.

No se puede demostrar que un texto no significa nada. Lo que sí se puede comprobar es:
  (a) si los procedimientos conocidos para fabricar galimatías reproducen las rarezas del
      Voynich, y
  (b) si el Voynich muestra rasgos que sólo aparecen en textos con significado y que esos
      procedimientos no producen.

Generadores (todos se alimentan sólo del propio Voynich B):
  G1  Cadena de Markov de letras (orden 2): palabras sueltas, independientes entre sí.
  G2  «Tablas y rejilla» (idea de Rugg, 2004): cada palabra = prefijo + cuerpo + sufijo
      elegidos por separado de tablas sacadas del Voynich.
  G3  «Autocopia» (idea de Timm y Schinner, 2020): el escriba copia palabras ya escritas,
      sobre todo de la línea anterior, a veces sin cambios y a veces cambiando uno o dos
      glifos. Implementación propia, no es el código de los autores. Sus dos parámetros se
      calibran sólo con el vocabulario, la longitud media de palabra y las repeticiones
      seguidas; las demás pruebas quedan fuera de la calibración.

Pruebas (misma muestra de N palabras para todos los textos):
  h2           entropía condicional de letras (bits)
  vocab, hapax tamaño de vocabulario y % de palabras que aparecen una sola vez
  repes        palabras repetidas seguidas por mil
  vecinos      razón entre real y barajado de palabras que difieren en UNA letra de alguna de
               las 10 anteriores (>1: palabras parecidas se agrupan cerca)
  orden        información mutua entre palabras consecutivas menos la del texto barajado (bits):
               mide si el orden de las palabras importa (sintaxis)
  temas        cuánto se concentran las palabras frecuentes en partes del texto frente al texto
               barajado (bits): mide «temas» o secciones
  orden_linea  lo mismo que «orden», pero barajando sólo dentro de cada línea y sin la primera
               palabra: aísla la información del orden concreto (sintaxis) de la de compartir
               línea. Los textos sin líneas se cortan con las longitudes de línea de Voynich B.

Uso:  python3 -I analisis/hipotesis_sin_significado.py <carpeta_proyecto>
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

ROOT = Path(sys.argv[1]).resolve()
RAW = ROOT / "datos" / "raw" / "ZL3b-n.txt"
REF = ROOT / "datos" / "referencia"
RES = ROOT / "resultados"
SEED = 20261211
N = 10000          # palabras por texto
BARAJADOS = 5
rs = random.Random(SEED)


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
def limpiar_eva(texto):
    t = re.sub(r"<![^>]*>", "", texto)
    t = re.sub(r"<->", ".", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"@\d+;", "?", t)
    return [w for w in re.split(r"[.,\s]+", t) if re.fullmatch(r"[a-z]+", w)]


def lineas_voynich(lengua):
    actual, out = None, []
    for raw in RAW.read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<(f\w+)>\s+<!(.*)>", raw)
        if m:
            actual = dict(re.findall(r"\$(\w)=(\w+)", m.group(2))).get("L", "?")
            continue
        m = re.match(r"^<f\w+\.\d+,.P\w*>\s+(.*)$", raw)
        if m and actual == lengua:
            ws = limpiar_eva(m.group(1))
            if ws:
                out.append(ws)
    return out


ROMANO = re.compile(r"m{0,3}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})")


def leer_texto(nombre, desde):
    t = (REF / nombre).read_text(encoding="utf-8", errors="replace")
    t = t[t.find("\n", t.find("*** START")) + 1:t.find("*** END")]
    t = unicodedata.normalize("NFD", t.lower().replace("ß", "ss"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    w = re.findall(r"[a-z]+", t)
    i = next(i for i in range(len(w)) if w[i:i + len(desde)] == desde)
    return [x for x in w[i:] if not (ROMANO.fullmatch(x) and ("ii" in x or "x" in x or x in ("iv", "vi"))
                                     and x not in ("vix", "mix", "dix"))]


# ---------------------------------------------------------------------------
# Generadores
# ---------------------------------------------------------------------------
def g_markov(palabras, n, rs, orden=2):
    tr = collections.defaultdict(collections.Counter)
    for w in palabras:
        s = "^" * orden + w + "$"
        for i in range(len(s) - orden):
            tr[s[i:i + orden]][s[i + orden]] += 1
    tr = {k: (list(v), list(v.values())) for k, v in tr.items()}
    out = []
    while len(out) < n:
        ctx, w = "^" * orden, ""
        while True:
            c = rs.choices(*tr[ctx])[0]
            if c == "$" or len(w) > 15:
                break
            w += c
            ctx = (ctx + c)[-orden:]
        if w:
            out.append(w)
    return out


PRE = re.compile(r"^(qo|q|o|y|d|ch|sh|s)")
SUF = re.compile(r"(aiin|aiiin|ain|aiir|air|eedy|edy|eey|ey|dy|y|ol|or|al|ar|am|an|s|l|r|n|m)$")


def partir(w):
    m1 = PRE.match(w)
    p = m1.group(1) if m1 else ""
    resto = w[len(p):]
    m2 = SUF.search(resto)
    s = m2.group(1) if m2 and len(resto) > len(m2.group(1)) else ""
    return p, resto[:len(resto) - len(s)], s


def g_rejilla(palabras, n, rs):
    """Prefijo, cuerpo y sufijo se eligen por separado (columnas independientes)."""
    partes = [partir(w) for w in palabras]
    cols = [collections.Counter(p[i] for p in partes) for i in range(3)]
    cols = [(list(c), list(c.values())) for c in cols]
    out = []
    while len(out) < n:
        w = "".join(rs.choices(*cols[i])[0] for i in range(3))
        if w:
            out.append(w)
    return out


FINALES = ["aiin", "ain", "aiiin", "dy", "edy", "eedy", "y", "ey", "eey", "ol", "or", "al", "ar", "am", "s"]
PREFIJOS = ["qo", "o", "y", "ch", "sh", "d", "q"]


def mutar(w, rs):
    ops = []
    if re.search(r"[kt]", w):
        ops.append(lambda x: re.sub(r"[kt]", lambda m: "t" if m.group() == "k" else "k", x, count=1))
    if re.search(r"[pf]", w):
        ops.append(lambda x: re.sub(r"[pf]", lambda m: "f" if m.group() == "p" else "p", x, count=1))
    if re.search(r"[cs]h", w):
        ops.append(lambda x: re.sub(r"[cs]h", lambda m: "sh" if m.group() == "ch" else "ch", x, count=1))
    if "e" in w:
        ops.append(lambda x: x.replace("ee", "e", 1) if "ee" in x and rs.random() < 0.5 else x.replace("e", "ee", 1))
    if re.search(r"[oa]", w):
        ops.append(lambda x: re.sub(r"[oa]", lambda m: "a" if m.group() == "o" else "o", x, count=1))
    ops.append(lambda x: SUF.sub(rs.choice(FINALES), x, count=1) if SUF.search(x) else x + rs.choice(FINALES))
    # prefijo: si hay uno, se cambia por otro o se quita; si no, se añade (sin crecer sin fin)
    ops.append(lambda x: PRE.sub(rs.choice(PREFIJOS + [""]), x, count=1) if PRE.match(x)
               else rs.choice(PREFIJOS) + x)
    for _ in range(6):        # límite de longitud: sin él, las palabras crecen al copiarse
        nuevo = rs.choice(ops)(w)
        if len(nuevo) >= 1 and (len(nuevo) <= 7 or len(nuevo) < len(w)):   # nunca vacía
            return nuevo
    return w


def g_autocopia(lineas_modelo, n, rs, p_exacta, p_local, p_linea, p_mut=0.3):
    """Cada palabra copia otra ya escrita, casi siempre cercana, y a menudo la retoca.

    p_exacta: probabilidad de copiarla sin cambios. p_local: probabilidad de que la fuente
    esté cerca; dentro de eso, p_linea es la probabilidad de copiar la palabra anterior de
    la misma línea, y si no, una de la línea anterior en una posición parecida. Fuera de
    p_local se copia una palabra cualquiera de lo ya escrito.
    """
    largos = [len(L) for L in lineas_modelo]
    lineas = [list(lineas_modelo[0]), list(lineas_modelo[1])]
    todas = [w for L in lineas for w in L]
    while len(todas) < n:
        nueva = []
        for pos in range(rs.choice(largos)):
            if rs.random() < p_local:
                previa = lineas[-1]
                if nueva and rs.random() < p_linea:
                    fuente = nueva[-1]
                else:
                    j = min(len(previa) - 1, max(0, pos + rs.choice([-1, 0, 0, 1])))
                    fuente = previa[j]
            else:
                fuente = rs.choice(todas)
            w = fuente
            if rs.random() >= p_exacta:
                w = mutar(w, rs)
                while rs.random() < p_mut:
                    w = mutar(w, rs)
            nueva.append(w)
        lineas.append(nueva)
        todas.extend(nueva)
    return todas[:n]


# ---------------------------------------------------------------------------
# Pruebas
# ---------------------------------------------------------------------------
def h2(pal):
    s = " ".join(pal)
    uni = collections.Counter(s)
    bi = collections.Counter(zip(s, s[1:]))
    n1, n2 = sum(uni.values()), sum(bi.values())
    return (-sum(c / n2 * math.log2(c / n2) for c in bi.values())
            + sum(c / n1 * math.log2(c / n1) for c in uni.values()))


def dist1(a, b):
    """True si a y b difieren exactamente en una inserción, borrado o cambio de letra."""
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


def vecinos(pal, ventana=10):
    return sum(any(dist1(pal[i], pal[j]) for j in range(max(0, i - ventana), i))
               for i in range(len(pal))) / len(pal)


def info_mutua(pal):
    pares = collections.Counter(zip(pal, pal[1:]))
    izq = collections.Counter(pal[:-1])
    der = collections.Counter(pal[1:])
    n = len(pal) - 1
    return sum(c / n * math.log2(c * n / (izq[a] * der[b])) for (a, b), c in pares.items())


def concentracion(pal, partes=20, minfrec=20):
    """Entropía media (bits) del reparto de cada palabra frecuente entre las partes del texto."""
    tam = len(pal) // partes
    cnt = collections.Counter(pal)
    frecuentes = [w for w, c in cnt.items() if c >= minfrec]
    por_parte = [collections.Counter(pal[i * tam:(i + 1) * tam]) for i in range(partes)]
    hs = []
    for w in frecuentes:
        v = [p[w] for p in por_parte]
        t = sum(v)
        hs.append(-sum(x / t * math.log2(x / t) for x in v if x))
    return sum(hs) / len(hs) if hs else float("nan")


def info_mutua_lineas(lineas):
    """Información mutua entre palabras consecutivas de la misma línea, sin la 1.ª palabra."""
    pares = collections.Counter(p for L in lineas for p in zip(L[1:], L[2:]))
    izq, der = collections.Counter(), collections.Counter()
    for (a, b), c in pares.items():
        izq[a] += c
        der[b] += c
    n = sum(pares.values())
    return sum(c / n * math.log2(c * n / (izq[a] * der[b])) for (a, b), c in pares.items())


def orden_en_linea(lineas, veces=10):
    """Exceso de información de orden frente a barajar las palabras DENTRO de cada línea.

    Quita el efecto de que ciertas palabras compartan línea o vayan al principio de ella:
    sólo queda la información del orden concreto (sintaxis).
    """
    base = []
    for _ in range(veces):
        b = [L[:1] + rs.sample(L[1:], len(L) - 1) for L in lineas]
        base.append(info_mutua_lineas(b))
    return info_mutua_lineas(lineas) - sum(base) / veces


def en_lineas(pal):
    """Corta un texto sin líneas en líneas con las mismas longitudes que Voynich B."""
    out, i = [], 0
    while i < len(pal):
        k = rs.choice(LARGOS_B)
        out.append(pal[i:i + k])
        i += k
    return out


def medir(pal, lineas=None):
    pal = pal[:N]
    if lineas is None:
        lineas = en_lineas(pal)
    else:                      # líneas reales hasta completar N palabras
        sel, n = [], 0
        for L in lineas:
            if n >= N:
                break
            sel.append(L)
            n += len(L)
        lineas = sel
    cnt = collections.Counter(pal)
    barajados = []
    for _ in range(BARAJADOS):
        b = pal[:]
        rs.shuffle(b)
        barajados.append(b)
    vec_b = sum(vecinos(b) for b in barajados) / BARAJADOS
    return {
        "h2": h2(pal),
        "long_media": sum(map(len, pal)) / len(pal),
        "vocab": len(cnt),
        "pct_hapax": 100 * sum(c == 1 for c in cnt.values()) / len(cnt),
        "repes_por_mil": 1000 * sum(a == b for a, b in zip(pal, pal[1:])) / len(pal),
        "vecinos_razon": vecinos(pal) / vec_b if vec_b else float("nan"),
        "orden_bits": info_mutua(pal) - sum(info_mutua(b) for b in barajados) / BARAJADOS,
        "temas_bits": sum(concentracion(b) for b in barajados) / BARAJADOS - concentracion(pal),
        "orden_en_linea_bits": orden_en_linea(lineas),
    }


# ---------------------------------------------------------------------------
# Experimento
# ---------------------------------------------------------------------------
# Sólo al ejecutar el script: así otras pruebas pueden importar las medidas.
if __name__ == "__main__":
    lin_B = lineas_voynich("B")
    lin_A = lineas_voynich("A")
    vB = [w for L in lin_B for w in L]
    LARGOS_B = [len(L) for L in lin_B if len(L) >= 3]
    vA = [w for L in lin_A for w in L]
    cesar = leer_texto("pg218_latin_caesar.txt", ["gallia"])

    LINEAS_REALES = {"Voynich B (real)": lin_B, "Voynich A (real)": lin_A}
    textos = {
        "Voynich B (real)": ("Voynich", vB),
        "Voynich A (real)": ("Voynich", vA),
        "Latín (César)": ("Lengua real", cesar),
        "Español (Quijote)": ("Lengua real", leer_texto("pg2000_es_quijote.txt", ["en", "un", "lugar", "de", "la", "mancha"])),
        "Italiano (Manzoni)": ("Lengua real", leer_texto("pg45334_it_promessi_sposi.txt", ["quel", "ramo", "del"])),
        "Alemán (Fontane)": ("Lengua real", leer_texto("pg5323_de_effi_briest.txt", ["in", "front", "des"])),
        "Inglés (Austen)": ("Lengua real", leer_texto("pg1342_en_austen.txt", ["it", "is", "a", "truth"])),
        "Latín de Markov (galimatías)": ("Control falso", g_markov(cesar, N, rs)),
    }

    # Calibración de la autocopia: sólo con vocabulario, longitud media y repeticiones seguidas
    # de Voynich B. Entropía, hapax, vecinos, orden y temas quedan fuera de la calibración.
    def basicos(t):
        t = t[:N]
        return (len(set(t)), sum(map(len, t)) / len(t), 1000 * sum(a == b for a, b in zip(t, t[1:])) / len(t))
    obj = basicos(vB)
    calib = []
    for p_exacta in (0.1, 0.25, 0.4, 0.55, 0.7):
        for p_local in (0.3, 0.5, 0.7, 0.9):
            for p_linea in (0.0, 0.05, 0.15, 0.3):
                t = g_autocopia(lin_B, N, random.Random(SEED + 1), p_exacta, p_local, p_linea)
                b = basicos(t)
                err = sum(abs(x - y) / y for x, y in zip(b, obj))
                calib.append((round(err, 3), p_exacta, p_local, p_linea, b[0], round(b[1], 2), round(b[2], 1)))
    calib.sort()
    _, P_EXACTA, P_LOCAL, P_LINEA = calib[0][:4]
    print("objetivo (vocab, long, repes):", obj)
    print("calibración autocopia (error, p_exacta, p_local, p_linea, vocab, long, repes):", calib[:4])

    for i in range(3):   # tres réplicas de cada generador
        r = random.Random(SEED + 10 + i)
        textos[f"G1 Markov de letras #{i + 1}"] = ("Generador", g_markov(vB, N, r))
        textos[f"G2 Tablas y rejilla #{i + 1}"] = ("Generador", g_rejilla(vB, N, r))
        textos[f"G3 Autocopia #{i + 1}"] = ("Generador", g_autocopia(lin_B, N, r, P_EXACTA, P_LOCAL, P_LINEA))
    # alemán medieval, añadido el 2026-12-10 al final para no alterar las filas anteriores
    textos["Alemán temprano (Ackermann, h. 1400)"] = ("Lengua real", leer_texto("../derivados/ackermann_texto.txt", ["in", "dem", "buchlein"]))
    textos["Alemán medio (Nibelungos, h. 1200)"] = ("Lengua real", leer_texto("../derivados/nibelunge_texto.txt", ["uns", "ist", "in", "alten"]))
    # lenguas romances medievales, añadidas el 2026-12-10 al final
    textos["Occitano (trovadores, h. 1100-1290)"] = ("Lengua real", leer_texto("../derivados/lommatzsch_texto.txt", ["guilhem", "comte", "de", "peitieu"]))
    textos["Italiano antiguo (Dante, h. 1310)"] = ("Lengua real", leer_texto("../derivados/dante_texto.txt", ["nel", "mezzo", "del", "cammin"]))
    textos["Italiano antiguo (Boccaccio, h. 1360)"] = ("Lengua real", leer_texto("../derivados/boccaccio_texto.txt", ["solone", "il", "cui", "petto"]))
    # hebreo medieval transliterado, añadido el 2026-12-10 al final
    textos["Hebreo (Albo, 1425)"] = ("Lengua real", leer_texto("../derivados/albo_ikkarim_texto.txt", ["lmh", "vhyth", "hhcljh"]))
    textos["Hebreo (Nissim de Gerona, s. XIV)"] = ("Lengua real", leer_texto("../derivados/ran_derashot_texto.txt", ["bravyt", "bra", "alqym"]))
    # árabe medieval transliterado, añadido el 2026-12-10 al final
    textos["Árabe (Ibn Battuta, 1355)"] = ("Lengua real", leer_texto("../derivados/ibnbattuta_rihla_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "uyla"]))
    textos["Árabe (Ibn al-Baytar, h. 1240)"] = ("Lengua real", leer_texto("../derivados/ibnbaytar_jami_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "alhmd"]))
    # catalán medieval, añadido el 2026-12-10 al final
    textos["Catalán (Muntaner, h. 1325)"] = ("Lengua real", leer_texto("../derivados/muntaner_texto.txt", ["en", "nom", "de", "nostre", "senyor", "ver"]))
    textos["Catalán (Curial e Güelfa, h. 1440)"] = ("Lengua real", leer_texto("../derivados/curial_texto.txt", ["quant", "es", "gran", "lo", "perill"]))
    # dialectos medievales del norte de Italia (OCR), añadidos el 2026-12-10 al final
    textos["Veneciano antiguo (Trattati, h. 1300)"] = ("Lengua real", leer_texto("../derivados/ulrich_veneciano_texto.txt", ["fradeli", "karissimi", "lo", "nostro"]))
    textos["Milanés antiguo (Bonvesin, h. 1280)"] = ("Lengua real", leer_texto("../derivados/bonvesin_milanes_texto.txt", ["in", "nome", "de", "vesu", "cristo"]))
    # arco alpino (OCR), añadidos el 2026-12-10 al final
    textos["Piamontés antiguo (Sermoni subalpini, h. 1200)"] = ("Lengua real", leer_texto("../derivados/sermoni_piemontes_texto.txt", ["les", "defmes", "e", "les"]))
    textos["Alemánico (Justinger, h. 1420)"] = ("Lengua real", leer_texto("../derivados/justinger_bernes_texto.txt", ["der", "anefang", "dis", "buches"]))
    textos["Romanche (Chiampel, 1562)"] = ("Lengua real", leer_texto("../derivados/chiampel_romanche_texto.txt", ["vn", "cudesch", "da", "psalms"]))
    # turco anatolio antiguo (la «ı» sin punto se escribe «q»), añadido el 2026-12-18 al final
    textos["Turco anatolio (Dede Korkut, s. XV)"] = ("Lengua real", leer_texto("../derivados/dede_korkut_texto.txt", ["hanqm", "hey", "bir", "gun"]))
    textos["Turco anatolio en verso (Ahmedî y S. Çelebi, 1390-1409)"] = ("Lengua real", leer_texto("../derivados/turco_verso_texto.txt", ["zikr", "i", "bismillahi", "rahmani"]))
    # persa y chagatai, añadidos el 2026-12-20 (prueba 22) al final
    textos["Persa (Saadi, Golestán, 1258)"] = ("Lengua real", leer_texto("../derivados/golestan_saadi_texto.txt", ["bsm", "alle", "alrhmn", "alrhim"]))
    textos["Persa (Hafez, Diván, h. 1340-1390)"] = ("Lengua real", leer_texto("../derivados/hafez_divan_texto.txt", ["cd", "orye", "zmin"]))
    textos["Chagatai (Sayf Sarayi, 1391)"] = ("Lengua real", leer_texto("../derivados/sayfi_gulistan_texto.txt", ["iliq", "yoz", "kunlarinda"]))

    filas, muestras = [], {}
    for nombre, (tipo, pal) in textos.items():
        m = medir(pal, LINEAS_REALES.get(nombre))
        filas.append({"texto": nombre, "tipo": tipo, **m})
        muestras[nombre] = " ".join(pal[200:225])
        print(f"{nombre:30}", {k: round(v, 3) for k, v in m.items()}, flush=True)

    with (RES / "hipotesis_sin_significado.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=filas[0].keys())
        w.writeheader()
        w.writerows(filas)
    (RES / "hipotesis_sin_significado_muestras.json").write_text(json.dumps(
        {"semilla": SEED, "N": N, "autocopia": {"p_exacta": P_EXACTA, "p_local": P_LOCAL, "p_linea": P_LINEA, "p_mut": 0.3, "calibracion": calib[:10]},
         "muestras": muestras}, ensure_ascii=False, indent=1))
