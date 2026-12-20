"""Hipótesis 2: el Voynich es un cifrado VERBOSO con HOMÓFONOS.

Idea: cada letra del texto original se escribe con un grupo de 1-3 glifos (p. ej. 'qo',
'aiin', 'dy'), y las letras frecuentes tienen varios grupos posibles. Eso explicaría la
entropía baja y la estructura rígida de las palabras.

Procedimiento, idéntico para todos los textos:
  1. Segmentar cada palabra en unidades con BPE (unión de pares frecuentes), sin saber
     dónde están los grupos reales. Se prueban varios tamaños de inventario.
  2. Asignar a cada unidad una letra (varias unidades pueden dar la misma letra) para que
     el texto resultante maximice la verosimilitud de un modelo de trigramas de la lengua.
  3. Medir qué % de las palabras descifradas (3+ letras) existe en un diccionario de la
     lengua sacado de otro texto.

Controles:
  * positivo: un texto real de la lengua cifrado con un código verboso homófono aleatorio.
    Si el método no lo descifra, el experimento no sirve para nada.
  * nulo: un «Voynich falso» sin significado, generado por una cadena de Markov entrenada
    con las palabras del Voynich. Indica cuántos aciertos se obtienen por puro azar.

Uso:  python3 -I analisis/hipotesis_verbosa.py <carpeta_proyecto>
"""
import collections
import csv
import json
import math
import random
import re
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
RAW = ROOT / "datos" / "raw" / "ZL3b-n.txt"
REF = ROOT / "datos" / "referencia"
RES = ROOT / "resultados"
RES.mkdir(exist_ok=True)
SEED = 20261210
ALFA = " abcdefghijklmnopqrstuvwxyz"
MERGES = [0, 20, 40, 60, 80]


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


def leer_voynich():
    lengua, por_lengua = {}, collections.defaultdict(list)
    for raw in RAW.read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<(f\w+)>\s+<!(.*)>", raw)
        if m:
            lengua[m.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", m.group(2))).get("L", "?")
            continue
        m = re.match(r"^<(f\w+)\.\d+,.P\w*>\s+(.*)$", raw)   # solo párrafos
        if m:
            por_lengua[lengua.get(m.group(1), "?")].extend(limpiar_eva(m.group(2)))
    return por_lengua


def leer_texto(nombre, desde):
    t = (REF / nombre).read_text(encoding="utf-8", errors="replace")
    t = t[t.find("\n", t.find("*** START")) + 1:t.find("*** END")]
    t = unicodedata.normalize("NFD", t.lower().replace("ß", "ss"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    w = re.findall(r"[a-z]+", t)
    n = len(desde)
    i = next(i for i in range(len(w)) if w[i:i + n] == desde)
    # fuera números romanos de capítulos y párrafos (xii, iv, lxx...): distorsionan el modelo
    return [x for x in w[i:] if not (ROMANO.fullmatch(x) and ("ii" in x or "x" in x or x in ("iv", "vi"))
                                     and x not in ("vix", "mix", "dix"))]


ROMANO = re.compile(r"m{0,3}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})")


cesar = leer_texto("pg218_latin_caesar.txt", ["gallia"])
descartes = leer_texto("pg23306_latin_descartes.txt", ["sapientissimis"])
quijote = leer_texto("pg2000_es_quijote.txt", ["en", "un", "lugar", "de", "la", "mancha"])
promessi = leer_texto("pg45334_it_promessi_sposi.txt", ["quel", "ramo", "del"])
effi = leer_texto("pg5323_de_effi_briest.txt", ["in", "front", "des"])
LENGUAS = {   # (texto de entrenamiento para modelo y diccionario, texto de prueba)
    "latín": (cesar, descartes),
    "español": (quijote[:150000], quijote[200000:]),
    "italiano": (promessi[:110000], promessi[130000:]),
    "alemán": (effi[:60000], effi[70000:]),
}
# Alemán medieval (añadido el 2026-12-10). Se ejecuta aparte para no alterar lo anterior:
#   python3 -I analisis/hipotesis_verbosa.py . alemán_medieval
# Entrenamiento: Nibelungos (h. 1200) más la primera mitad del Ackermann (h. 1400); prueba: el
# resto de los Nibelungos. Así el diccionario incluye ortografía de ambas épocas.
if len(sys.argv) > 2 and "alemán_medieval" in sys.argv[2]:
    nibel = leer_texto("../derivados/nibelunge_texto.txt", ["uns", "ist", "in", "alten"])
    acker = leer_texto("../derivados/ackermann_texto.txt", ["in", "dem", "buchlein"])
    LENGUAS["alemán_medieval"] = (nibel[:60000] + acker[:5000], nibel[65000:])
# Lenguas romances medievales (añadidas el 2026-12-10), también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . occitano_medieval     (o italiano_medieval)
# Occitano: entrenamiento con la antología de Lommatzsch (trovadores, h. 1100-1290) y las
# poesías de Peire Raimon; prueba: las últimas 12.000 palabras de la antología.
# Italiano del siglo XIV: entrenamiento con Dante y la primera parte de Boccaccio; prueba: las
# últimas 12.000 palabras de Boccaccio (prosa).
if len(sys.argv) > 2 and "occitano_medieval" in sys.argv[2]:
    lomm = leer_texto("../derivados/lommatzsch_texto.txt", ["guilhem", "comte", "de", "peitieu"])
    peire = leer_texto("../derivados/peire_raimon_texto.txt", ["ab", "son", "gai", "plan"])
    LENGUAS["occitano_medieval"] = (lomm[:-12000] + peire, lomm[-12000:])
if len(sys.argv) > 2 and "italiano_medieval" in sys.argv[2]:
    dant = leer_texto("../derivados/dante_texto.txt", ["nel", "mezzo", "del", "cammin"])
    bocc = leer_texto("../derivados/boccaccio_texto.txt", ["solone", "il", "cui", "petto"])
    LENGUAS["italiano_medieval"] = (dant + bocc[:-12000], bocc[-12000:])
# Hebreo medieval (añadido el 2026-12-10), transliterado letra a letra; también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . hebreo_medieval
# Entrenamiento: Albo (1425) y las Derashot ha-Ran salvo sus últimas 12.000 palabras; prueba: esas.
if len(sys.argv) > 2 and "hebreo_medieval" in sys.argv[2]:
    albo = leer_texto("../derivados/albo_ikkarim_texto.txt", ["lmh", "vhyth", "hhcljh"])
    ran = leer_texto("../derivados/ran_derashot_texto.txt", ["bravyt", "bra", "alqym"])
    LENGUAS["hebreo_medieval"] = (albo + ran[:-12000], ran[-12000:])
# Árabe medieval (añadido el 2026-12-10), transliterado letra a letra; también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . arabe_medieval
# Entrenamiento: Ibn al-Baytar (h. 1240) y la Rihla de Ibn Battuta salvo sus últimas 12.000 palabras;
# prueba: esas 12.000 palabras.
if len(sys.argv) > 2 and "arabe_medieval" in sys.argv[2]:
    baytar = leer_texto("../derivados/ibnbaytar_jami_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "alhmd"])
    battuta = leer_texto("../derivados/ibnbattuta_rihla_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "uyla"])
    LENGUAS["arabe_medieval"] = (baytar + battuta[:-12000], battuta[-12000:])
# Catalán medieval (añadido el 2026-12-10); también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . catalan_medieval
# Entrenamiento: la Crònica de Muntaner (1325-1328) y Curial e Güelfa (h. 1435-1462) salvo sus últimas
# 12.000 palabras; prueba: esas 12.000 palabras.
if len(sys.argv) > 2 and "catalan_medieval" in sys.argv[2]:
    munt = leer_texto("../derivados/muntaner_texto.txt", ["en", "nom", "de", "nostre", "senyor", "ver"])
    curi = leer_texto("../derivados/curial_texto.txt", ["quant", "es", "gran", "lo", "perill"])
    LENGUAS["catalan_medieval"] = (munt + curi[:-12000], curi[-12000:])
# Dialectos medievales del norte de Italia (añadido el 2026-12-10); también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . norte_italia_medieval
# Entrenamiento: Bonvesin da la Riva (milanés, h. 1270-1300) y los Trattati en veneciano antiguo (h. 1300) salvo
# sus últimas 12.000 palabras; prueba: esas 12.000 palabras. Textos de OCR.
if len(sys.argv) > 2 and "norte_italia_medieval" in sys.argv[2]:
    bonv = leer_texto("../derivados/bonvesin_milanes_texto.txt", ["in", "nome", "de", "vesu", "cristo"])
    ulri = leer_texto("../derivados/ulrich_veneciano_texto.txt", ["fradeli", "karissimi", "lo", "nostro"])
    LENGUAS["norte_italia_medieval"] = (bonv + ulri[:-12000], ulri[-12000:])
# Arco alpino (añadido el 2026-12-10), dos modelos por separado; también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . aleman_alpino      (Justinger, Berna, h. 1420)
#   python3 -I analisis/hipotesis_verbosa.py . romanche_alpino    (Chiampel, Engadina, 1562)
# Entrenamiento: el texto salvo sus últimas 12.000 palabras; prueba: esas 12.000 palabras. Textos de OCR.
if len(sys.argv) > 2 and "aleman_alpino" in sys.argv[2]:
    just = leer_texto("../derivados/justinger_bernes_texto.txt", ["der", "anefang", "dis", "buches"])
    LENGUAS["aleman_alpino"] = (just[:-12000], just[-12000:])
if len(sys.argv) > 2 and "romanche_alpino" in sys.argv[2]:
    chia = leer_texto("../derivados/chiampel_romanche_texto.txt", ["vn", "cudesch", "da", "psalms"])
    LENGUAS["romanche_alpino"] = (chia[:-12000], chia[-12000:])
# Turco anatolio antiguo (añadido el 2026-12-18); también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . turco_anatolio
# Entrenamiento: el verso de Ahmedî (h. 1390) y Süleyman Çelebi (1409) y el Dede Korkut (s. XV) salvo sus últimas
# 12.000 palabras; prueba: esas 12.000 palabras. La «ı» sin punto se escribe «q».
if len(sys.argv) > 2 and "turco_anatolio" in sys.argv[2]:
    vers = leer_texto("../derivados/turco_verso_texto.txt", ["zikr", "i", "bismillahi", "rahmani"])
    dede = leer_texto("../derivados/dede_korkut_texto.txt", ["hanqm", "hey", "bir", "gun"])
    LENGUAS["turco_anatolio"] = (vers + dede[:-12000], dede[-12000:])
# Persa y chagatai (añadidos el 2026-12-20, prueba 22); también aparte:
#   python3 -I analisis/hipotesis_verbosa.py . persa_medieval     (Hafez, h. 1340-1390, y Saadi, 1258)
#   python3 -I analisis/hipotesis_verbosa.py . chagatai           (Sayf Sarayi, 1391)
# Persa: entrenamiento con el Diván de Hafez y el Golestán de Saadi salvo sus últimas 12.000 palabras; prueba: esas.
# Chagatai: entrenamiento con el Gulistan bit-Turki salvo sus últimas 12.000 palabras; prueba: esas (edición en
# ortografía uzbeka, transliterada al alfabeto latino uzbeko).
if len(sys.argv) > 2 and "persa_medieval" in sys.argv[2]:
    hafez = leer_texto("../derivados/hafez_divan_texto.txt", ["cd", "orye", "zmin"])
    saadi = leer_texto("../derivados/golestan_saadi_texto.txt", ["bsm", "alle", "alrhmn", "alrhim"])
    LENGUAS["persa_medieval"] = (hafez + saadi[:-12000], saadi[-12000:])
if len(sys.argv) > 2 and "chagatai" in sys.argv[2]:
    sayfi = leer_texto("../derivados/sayfi_gulistan_texto.txt", ["iliq", "yoz", "kunlarinda"])
    LENGUAS["chagatai"] = (sayfi[:-12000], sayfi[-12000:])
N_PRUEBA = 12000
# Opcional, para pruebas rápidas: argv[2] = lenguas separadas por comas; argv[3] = uniones BPE
if len(sys.argv) > 2:
    LENGUAS = {k: LENGUAS[k] for k in sys.argv[2].split(",")}
if len(sys.argv) > 3:
    MERGES = [int(x) for x in sys.argv[3].split(",")]


# ---------------------------------------------------------------------------
# Herramientas
# ---------------------------------------------------------------------------
def modelo_trigramas(palabras, alfa=0.1):
    s = [0] + [x for w in palabras for x in [ALFA.index(c) for c in w] + [0]]
    C = np.zeros((27, 27, 27))
    np.add.at(C, (s[:-2], s[1:-1], s[2:]), 1)
    return np.log((C + alfa) / (C.sum(2, keepdims=True) + 27 * alfa))


def codigo_verboso(palabras, rs, simbolos="abcdefghijklmnopqrst"):
    """Código homófono sin prefijos: letras frecuentes con más variantes."""
    frec = collections.Counter(c for w in palabras for c in w)
    orden = [c for c, _ in frec.most_common()] + [c for c in ALFA[1:] if c not in frec]
    codigos, usados = {}, []
    for r, letra in enumerate(orden):
        n = 3 if r < 6 else 2 if r < 14 else 1
        codigos[letra] = []
        while len(codigos[letra]) < n:
            L = rs.choices([1, 2, 3], [0.1, 0.5, 0.4])[0]
            c = "".join(rs.choice(simbolos) for _ in range(L))
            if all(not u.startswith(c) and not c.startswith(u) for u in usados):
                usados.append(c)
                codigos[letra].append(c)
    return codigos


def cifrar(palabras, codigos, rs):
    return ["".join(rs.choice(codigos[c]) for c in w) for w in palabras]


def markov_nulo(palabras, n, rs, orden=2):
    """Palabras falsas con la misma estadística de letras que el Voynich."""
    tr = collections.defaultdict(collections.Counter)
    for w in palabras:
        s = "^" * orden + w + "$"
        for i in range(len(s) - orden):
            tr[s[i:i + orden]][s[i + orden]] += 1
    tr = {k: (list(v), list(v.values())) for k, v in tr.items()}
    # las palabras del texto falso se eligen también con la frecuencia de longitudes real
    out = []
    while len(out) < n:
        ctx, w = "^" * orden, ""
        while True:
            letras, pesos = tr[ctx]
            c = rs.choices(letras, pesos)[0]
            if c == "$" or len(w) > 15:
                break
            w += c
            ctx = (ctx + c)[-orden:]
        if w:
            out.append(w)
    return out


def bpe(palabras, n_merges):
    vocab = collections.Counter(tuple(w) for w in palabras)
    for _ in range(n_merges):
        pares = collections.Counter()
        for w, c in vocab.items():
            for a, b in zip(w, w[1:]):
                pares[(a, b)] += c
        if not pares:
            break
        a, b = max(pares, key=pares.get)
        nuevo = collections.Counter()
        for w, c in vocab.items():
            out, i = [], 0
            while i < len(w):
                if i + 1 < len(w) and w[i] == a and w[i + 1] == b:
                    out.append(a + b)
                    i += 2
                else:
                    out.append(w[i])
                    i += 1
            nuevo[tuple(out)] += c
        vocab = nuevo
    # tabla palabra -> segmentación
    tabla = {"".join(w): w for w in vocab}
    return [tabla[w] for w in palabras]


def entropia_condicional(seqs):
    s = [x for w in seqs for x in list(w) + [" "]]
    uni = collections.Counter(s)
    bi = collections.Counter(zip(s, s[1:]))
    n1, n2 = sum(uni.values()), sum(bi.values())
    h1 = -sum(c / n1 * math.log2(c / n1) for c in uni.values())
    h12 = -sum(c / n2 * math.log2(c / n2) for c in bi.values())
    return h12 - h1


def resolver_homofono(segs, LP3, P1, rs, reinicios=4, perturbaciones=15, lam=1.0):
    """Ascenso por coordenadas con búsqueda local iterada. Devuelve unidad -> letra.

    Puntuación = log-verosimilitud de trigramas - lam * N * KL(q || p), donde q es la
    frecuencia de letras del texto descifrado y p la de la lengua. Sin ese término, la
    asignación muchos-a-uno degenera (todo se convierte en la secuencia más probable).
    """
    unidades = sorted({u for w in segs for u in w})
    idx = {u: i + 1 for i, u in enumerate(unidades)}
    k = len(unidades) + 1
    s = [0] + [x for w in segs for x in [idx[u] for u in w] + [0]]
    tri = collections.Counter(zip(s, s[1:], s[2:]))
    T = np.array(list(tri.keys()))
    W = np.array(list(tri.values()), float)
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    afecta = [np.where((A == u) | (B == u) | (C == u))[0] for u in range(k)]
    letras = np.arange(1, 27)
    n_u = np.bincount(np.array(s[1:]), minlength=k).astype(float)   # apariciones de cada unidad
    n_u[0] = 0
    N = n_u.sum()
    logp = np.log(P1[1:])

    def kl(cuentas):            # cuentas: (..., 26) letras descifradas
        q = cuentas / N
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(q > 0, q * (np.log(q) - logp), 0).sum(-1)

    def cuentas_de(m):
        return np.bincount(m[1:] - 1, weights=n_u[1:], minlength=26)

    def puntuar(m):
        return float((W * LP3[m[A], m[B], m[C]]).sum()) - lam * N * kl(cuentas_de(m))

    def ascender(m):
        cnt = cuentas_de(m)
        mejora = True
        while mejora:
            mejora = False
            for u in rs.sample(range(1, k), k - 1):
                ii = afecta[u]
                if len(ii) == 0:
                    continue
                a = np.broadcast_to(m[A[ii]], (26, len(ii))).copy()
                b = np.broadcast_to(m[B[ii]], (26, len(ii))).copy()
                c = np.broadcast_to(m[C[ii]], (26, len(ii))).copy()
                a[:, A[ii] == u] = letras[:, None]
                b[:, B[ii] == u] = letras[:, None]
                c[:, C[ii] == u] = letras[:, None]
                cand = np.broadcast_to(cnt, (26, 26)).copy()
                cand[:, m[u] - 1] -= n_u[u]
                cand[np.arange(26), np.arange(26)] += n_u[u]
                v = (W[ii] * LP3[a, b, c]).sum(1) - lam * N * kl(cand)
                mejor = int(letras[np.argmax(v)])
                if mejor != m[u] and v.max() > v[m[u] - 1] + 1e-9:
                    cnt = cand[mejor - 1].copy()
                    m[u] = mejor
                    mejora = True
        return m

    mejor_m, mejor_g = None, -np.inf
    for _ in range(reinicios):
        m = np.array([0] + [rs.randrange(1, 27) for _ in range(k - 1)])
        m = ascender(m)
        g = puntuar(m)
        for _ in range(perturbaciones):
            m2 = m.copy()
            for u in rs.sample(range(1, k), max(1, (k - 1) // 6)):
                m2[u] = rs.randrange(1, 27)
            m2 = ascender(m2)
            g2 = puntuar(m2)
            if g2 > g:
                m, g = m2, g2
        if g > mejor_g:
            mejor_m, mejor_g = m, g
    clave = {u: ALFA[mejor_m[idx[u]]] for u in unidades}
    return clave, mejor_g / W.sum()


def aciertos(palabras, vocab, minlen=3):
    largas = [w for w in palabras if len(w) >= minlen]
    return 100 * sum(w in vocab for w in largas) / max(1, len(largas)), len(largas)


# ---------------------------------------------------------------------------
# Experimento
# ---------------------------------------------------------------------------
rs = random.Random(SEED)
vms = leer_voynich()
textos_v = {"Voynich A": vms["A"], "Voynich B": vms["B"][:N_PRUEBA]}
# varias réplicas del texto falso para medir cuánto varía el resultado por azar
NULOS = [markov_nulo(vms["B"], N_PRUEBA, rs) for _ in range(4)]
filas, ejemplos = [], {}
t0 = time.time()
for lengua, (entreno, prueba) in LENGUAS.items():
    LP3 = modelo_trigramas(entreno)
    f1 = collections.Counter(c for w in entreno for c in w)
    P1 = np.array([0] + [f1[c] + 1 for c in ALFA[1:]], float)
    P1 = P1 / P1[1:].sum()
    vocab = set(entreno)
    plano = prueba[:N_PRUEBA]
    codigos = codigo_verboso(entreno, rs)
    textos = {"Control: texto real cifrado": cifrar(plano, codigos, rs),
              **{f"Control nulo: Voynich falso {i + 1}": t for i, t in enumerate(NULOS)},
              **textos_v}
    techo, _ = aciertos(plano, vocab)
    for nombre, txt in textos.items():
        for nm in MERGES:
            segs = bpe(txt, nm)
            clave, ll = resolver_homofono(segs, LP3, P1, rs)
            dec = ["".join(clave[u] for u in w) for w in segs]
            pct, n_largas = aciertos(dec, vocab)
            fila = {
                "lengua": lengua, "texto": nombre, "uniones_bpe": nm,
                "unidades": len({u for w in segs for u in w}),
                "unidades_por_palabra": sum(map(len, segs)) / len(segs),
                "letras_por_palabra_lengua": sum(map(len, plano)) / len(plano),
                "h2_unidades": entropia_condicional(segs),
                "logverosimilitud_media": ll,
                "pct_palabras_en_diccionario": pct,
                "palabras_3mas": n_largas,
                # por tipos (palabras distintas): no se infla si una sola palabra frecuente acierta
                "pct_tipos_en_diccionario": 100 * len({w for w in dec if len(w) >= 3 and w in vocab})
                / max(1, len({w for w in dec if len(w) >= 3})),
                "techo_texto_sin_cifrar": techo,
                "pct_palabras_exactas": (100 * sum(a == b for a, b in zip(dec, plano)) / len(plano)
                                         if nombre.startswith("Control: texto") else None),
            }
            filas.append(fila)
            ejemplos[f"{lengua} | {nombre} | {nm}"] = {
                "descifrado": " ".join(dec[:30]),
                "segmentado": " ".join("·".join(w) for w in segs[:12]),
                "aciertos_frecuentes": collections.Counter(
                    w for w in dec if len(w) >= 3 and w in vocab).most_common(10),
            }
            print(f"[{time.time() - t0:6.0f}s] {lengua:8} {nombre:30} bpe={nm:2} "
                  f"unid={fila['unidades']:3} u/pal={fila['unidades_por_palabra']:.2f} "
                  f"dicc={pct:5.1f}%  exactas={fila['pct_palabras_exactas']}", flush=True)

SUFIJO = "" if len(sys.argv) <= 2 else "_" + "_".join(sys.argv[2:]).replace(",", "-")
with (RES / f"hipotesis_verbosa{SUFIJO}.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
(RES / f"hipotesis_verbosa_ejemplos{SUFIJO}.json").write_text(
    json.dumps({"semilla": SEED, "n_palabras": N_PRUEBA, "ejemplos": ejemplos},
               ensure_ascii=False, indent=1))
