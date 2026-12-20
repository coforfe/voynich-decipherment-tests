"""Hipótesis 4: CÓDIGO SILÁBICO. Cada palabra del Voynich sería una sílaba del original.

En ese caso, los espacios del Voynich separarían sílabas, no palabras, y una palabra del
original ocuparía 1-4 «palabras» del Voynich. Se prueba también la variante de un código de
palabras completas (nomenclátor). Las dos admiten homófonos: varias formas para la misma
sílaba o palabra, como hacían los nomencládores de los siglos XV y XVI.

Dos pruebas, con controles en latín, español e italiano:
  A. Huella estadística. Se cifran textos reales con un código silábico (o de palabras)
     cuyas formas son palabras del propio Voynich B. El número de homófonos se calibra para
     que el vocabulario sea igual que el del Voynich B. Se aplican las mismas medidas que en
     la prueba 3. Si el Voynich fuera un código así, debería parecerse a esos controles.
  B. Intento de descifrado. Se asigna una sílaba a cada palabra distinta (varias palabras
     pueden dar la misma sílaba) maximizando un modelo de pares de sílabas de la lengua.
     Control: el texto real cifrado. Para separar señal de sobreajuste, se repite con el
     mismo texto barajado: la ganancia real - barajado mide lo que aporta el orden.

El silabeo es aproximado (reglas generales de las lenguas romances), suficiente para la
estadística pero no para la gramática.

Uso:  python3 -I analisis/hipotesis_silabas.py <carpeta_proyecto>
"""
import collections
import csv
import json
import math
import random
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hipotesis_sin_significado as h3  # noqa: E402  medidas y lectura de datos de la prueba 3

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261212
rs = random.Random(SEED)
h3.rs = random.Random(SEED + 1)         # barajados dentro de las medidas
N = h3.N
N_SOLVER = 20000
S_MAX = 400                             # sílabas del modelo; el resto, «otra»

lin_B, lin_A = h3.lineas_voynich("B"), h3.lineas_voynich("A")
vB = [w for L in lin_B for w in L]
vA = [w for L in lin_A for w in L]
h3.LARGOS_B = [len(L) for L in lin_B if len(L) >= 3]
OBJ_VOCAB = len(set(vB[:N]))


# ---------------------------------------------------------------------------
# Silabeo aproximado
# ---------------------------------------------------------------------------
VOC = set("aeiou")
INSEP = {"bl", "br", "cl", "cr", "dr", "fl", "fr", "gl", "gr", "pl", "pr", "tr", "ch", "ll", "rr", "ph", "th"}


def silabear(w):
    letras = list(re.sub(r"(?<=q)u|(?<=g)u(?=[ei])", "U", w))   # u muda = consonante

    def vocal(i):
        c = letras[i]
        if c in VOC:
            return True
        return c == "y" and not (i + 1 < len(letras) and letras[i + 1] in VOC)

    v = [vocal(i) for i in range(len(letras))]
    nucleos, i = [], 0
    while i < len(letras):
        if v[i]:
            j = i
            while j + 1 < len(letras) and v[j + 1] and not (letras[j] in "aeo" and letras[j + 1] in "aeo"):
                j += 1
            nucleos.append((i, j))
            i = j + 1
        else:
            i += 1
    if len(nucleos) <= 1:
        return [w]
    inicios = [0]
    for (_, a1), (b0, _) in zip(nucleos, nucleos[1:]):
        cons = "".join(letras[a1 + 1:b0]).lower()
        k = len(cons)
        if k == 0:
            corte = b0
        elif k == 1:
            corte = b0 - 1
        elif k == 2:
            corte = b0 - 2 if cons in INSEP else b0 - 1
        elif k == 3:
            corte = b0 - 2 if cons[1:] in INSEP else b0 - 1
        else:
            corte = b0 - 2
        inicios.append(corte)
    return ["".join(letras[a:b]).replace("U", "u") for a, b in zip(inicios, inicios[1:] + [len(letras)])]


# ---------------------------------------------------------------------------
# Códigos de control
# ---------------------------------------------------------------------------
def codigo(unidades, beta, rs):
    """Libro de códigos homófono: n formas por unidad, n ~ beta·sqrt(frecuencia).

    Las formas son palabras reales del Voynich B (las frecuentes para las unidades
    frecuentes), completadas con palabras inventadas por Markov si no bastan.
    """
    f = collections.Counter(unidades)
    huecos = []
    for u, c in f.items():
        n = max(1, round(beta * math.sqrt(c)))
        huecos += [(c / n, u)] * n
    huecos.sort(key=lambda x: (-x[0], x[1]))
    formas = [w for w, _ in collections.Counter(vB).most_common()]
    vistas = set(formas)
    r2 = random.Random(SEED + 7)
    while len(formas) < len(huecos):
        for w in h3.g_markov(vB, 2000, r2):
            if w not in vistas:
                vistas.add(w)
                formas.append(w)
    libro = collections.defaultdict(list)
    for (_, u), w in zip(huecos, formas):
        libro[u].append(w)
    return libro


def codigo_parecido(unidades, beta, rs):
    """Como codigo(), pero los homófonos de cada unidad son variantes de UNA forma base
    (cambios de un glifo al estilo del Voynich: k/t, ch/sh, e/ee, o/a, final, prefijo)."""
    f = collections.Counter(unidades)
    bases = [w for w, _ in collections.Counter(vB).most_common()]
    usadas, libro, r2 = set(), collections.defaultdict(list), random.Random(SEED + 11)
    bi = 0
    for u, c in sorted(f.items(), key=lambda x: (-x[1], x[0])):
        while bases[bi % len(bases)] in usadas:
            bi += 1
        base = bases[bi % len(bases)] if bi < len(bases) else h3.g_markov(vB, 1, r2)[0] + str(bi)
        bi += 1
        usadas.add(base)
        libro[u].append(base)
        n = max(1, round(beta * math.sqrt(c)))
        intentos = 0
        while len(libro[u]) < n and intentos < 60 * n:
            intentos += 1
            w = h3.mutar(rs.choice(libro[u]), r2)
            if w not in usadas:
                usadas.add(w)
                libro[u].append(w)
    return libro


def cifrar(unidades, libro, rs):
    return [rs.choice(libro[u]) for u in unidades]


def calibrar(unidades, rs, fabricar=None):
    """beta tal que el vocabulario de N formas cifradas sea el del Voynich B."""
    fabricar = fabricar or codigo
    lo, hi = 0.0, 8.0
    for _ in range(14):
        mid = (lo + hi) / 2
        v = len(set(cifrar(unidades[:N], fabricar(unidades, mid, random.Random(SEED + 5)), random.Random(SEED + 3))))
        lo, hi = (mid, hi) if v < OBJ_VOCAB else (lo, mid)
    return (lo + hi) / 2


# ---------------------------------------------------------------------------
# Solver: palabra del código -> sílaba
# ---------------------------------------------------------------------------
def modelo_silabas(sil):
    top = [s for s, _ in collections.Counter(sil).most_common(S_MAX)]
    idx = {s: i + 1 for i, s in enumerate(top)}            # 0 = «otra»
    x = np.array([idx.get(s, 0) for s in sil])
    C = np.zeros((S_MAX + 1, S_MAX + 1))
    np.add.at(C, (x[:-1], x[1:]), 1)
    LP2 = np.log((C + 0.1) / (C.sum(1, keepdims=True) + 0.1 * (S_MAX + 1)))
    P1 = np.bincount(x, minlength=S_MAX + 1) + 1.0
    return ["·"] + top, idx, LP2, P1 / P1.sum()


def resolver(tokens, LP2, P1, rs, barridos=8, lam=1.0):
    tipos = sorted(set(tokens))
    ti = {t: i for i, t in enumerate(tipos)}
    x = np.array([ti[t] for t in tokens])
    k, S = len(tipos), LP2.shape[0]
    pares = collections.Counter(zip(x[:-1].tolist(), x[1:].tolist()))
    A = np.array([a for a, _ in pares])
    B = np.array([b for _, b in pares])
    W = np.array(list(pares.values()), float)
    afecta = collections.defaultdict(list)
    for j, (a, b) in enumerate(zip(A, B)):
        afecta[a].append(j)
        if b != a:
            afecta[b].append(j)
    afecta = {u: np.array(v) for u, v in afecta.items()}
    n_u = np.bincount(x, minlength=k).astype(float)
    Ntot = n_u.sum()
    logp = np.log(P1)
    # inicio: emparejar por frecuencia (tipo frecuente -> sílaba con más «hueco» libre)
    m = np.zeros(k, int)
    resto = P1 * Ntot
    for u in np.argsort(-n_u):
        s = int(np.argmax(resto))
        m[u] = s
        resto[s] -= n_u[u]
    cnt = np.bincount(m, weights=n_u, minlength=S)
    cand_ix = np.arange(S)

    def kl(c):
        q = c / Ntot
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(q > 0, q * (np.log(q) - logp), 0).sum(-1)

    for _ in range(barridos):
        cambios = 0
        for u in rs.sample(range(k), k):
            ii = afecta.get(u)
            if ii is None:
                continue
            a = np.broadcast_to(m[A[ii]], (S, len(ii))).copy()
            b = np.broadcast_to(m[B[ii]], (S, len(ii))).copy()
            a[:, A[ii] == u] = cand_ix[:, None]
            b[:, B[ii] == u] = cand_ix[:, None]
            cand = np.broadcast_to(cnt, (S, S)).copy()
            cand[:, m[u]] -= n_u[u]
            cand[cand_ix, cand_ix] += n_u[u]
            v = (W[ii] * LP2[a, b]).sum(1) - lam * Ntot * kl(cand)
            mejor = int(np.argmax(v))
            if mejor != m[u] and v[mejor] > v[m[u]] + 1e-9:
                cnt = cand[mejor].copy()
                m[u] = mejor
                cambios += 1
        if cambios == 0:
            break
    ll = float((W * LP2[m[A], m[B]]).sum()) / W.sum()
    return {t: int(m[ti[t]]) for t in tipos}, ll


# ---------------------------------------------------------------------------
# Experimento
# ---------------------------------------------------------------------------
LENGUAS = {
    "latín": h3.leer_texto("pg218_latin_caesar.txt", ["gallia"]),
    "español": h3.leer_texto("pg2000_es_quijote.txt", ["en", "un", "lugar", "de", "la", "mancha"]),
    "italiano": h3.leer_texto("pg45334_it_promessi_sposi.txt", ["quel", "ramo", "del"]),
}

huella, descifrado, muestras = [], [], {}


def anotar(lengua, nombre, tokens, extra=None):
    m = h3.medir(tokens)
    fila = {"lengua": lengua, "texto": nombre, **(extra or {}), **m}
    huella.append(fila)
    print(f"{lengua:8} {nombre:34} voc={m['vocab']:5} h2={m['h2']:.2f} ordL={m['orden_en_linea_bits']:.3f} "
          f"vec={m['vecinos_razon']:.2f} rep={m['repes_por_mil']:.1f} tem={m['temas_bits']:.3f}", flush=True)


anotar("—", "Voynich B (real)", vB)
anotar("—", "Voynich A (real)", vA)

for lengua, palabras in LENGUAS.items():
    sil = [s for w in palabras for s in silabear(w)]
    muestras[f"{lengua} silabeo"] = " ".join("-".join(silabear(w)) for w in palabras[:25])
    # A. huella estadística
    anotar(lengua, "Sílabas sin cifrar", sil, {"homofonos_beta": 0, "silabas_por_palabra": len(sil) / len(palabras)})
    beta = calibrar(sil, rs)
    libro = codigo(sil, beta, rs)
    cif = cifrar(sil, libro, rs)
    anotar(lengua, "Código silábico con homófonos", cif,
           {"homofonos_beta": beta, "formas_por_silaba_media": sum(map(len, libro.values())) / len(libro)})
    muestras[f"{lengua} código silábico"] = " ".join(cif[:25])
    beta_s = calibrar(sil, rs, codigo_parecido)
    libro_s = codigo_parecido(sil, beta_s, random.Random(SEED + 5))
    cif_s = cifrar(sil, libro_s, rs)
    anotar(lengua, "Código silábico, homófonos parecidos", cif_s,
           {"homofonos_beta": beta_s, "formas_por_silaba_media": sum(map(len, libro_s.values())) / len(libro_s)})
    muestras[f"{lengua} código silábico parecido"] = " ".join(cif_s[:25])
    beta_p = calibrar(palabras, rs)
    libro_p = codigo(palabras, beta_p, rs)
    anotar(lengua, "Código de palabras con homófonos", cifrar(palabras, libro_p, rs),
           {"homofonos_beta": beta_p, "formas_por_silaba_media": sum(map(len, libro_p.values())) / len(libro_p)})

    # B. intento de descifrado
    corte = int(len(sil) * 0.6)
    inv, idx, LP2, P1 = modelo_silabas(sil[:corte])
    prueba = sil[corte:corte + N_SOLVER]
    libro_c = codigo(sil, beta, rs)
    control = cifrar(prueba, libro_c, rs)
    control_0 = cifrar(prueba, codigo(sil, 0.0, rs), rs)     # una sola forma por sílaba
    textos = {"Control sin homófonos": control_0,
              "Control: texto real con código silábico": control, "Voynich B": vB[:N_SOLVER]}
    for nombre, tok in textos.items():
        barajado = tok[:]
        rs.shuffle(barajado)
        clave, ll = resolver(tok, LP2, P1, rs)
        _, ll_b = resolver(barajado, LP2, P1, rs)
        fila = {"lengua": lengua, "texto": nombre, "tokens": len(tok), "tipos": len(set(tok)),
                "logver_real": ll, "logver_barajado": ll_b, "ganancia_orden_nats": ll - ll_b}
        dec = [inv[clave[t]] for t in tok]
        if nombre.startswith("Control"):  # los dos controles se cifran desde «prueba»
            verdad = [s if s in idx else "·" for s in prueba]
            fila["pct_silabas_correctas"] = 100 * sum(a == b for a, b in zip(dec, verdad)) / len(verdad)
            fila["pct_azar_frecuencia"] = 100 * max(P1)
        descifrado.append(fila)
        muestras[f"{lengua} | {nombre} | descifrado"] = "".join(dec[:60])
        print(f"   {nombre:40} real={ll:.3f} barajado={ll_b:.3f} ganancia={ll - ll_b:.3f} "
              f"correctas={fila.get('pct_silabas_correctas')}", flush=True)

for nombre, filas in (("hipotesis_silabas_huella.csv", huella), ("hipotesis_silabas_descifrado.csv", descifrado)):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
(RES / "hipotesis_silabas_muestras.json").write_text(
    json.dumps({"semilla": SEED, "N": N, "N_solver": N_SOLVER, "muestras": muestras}, ensure_ascii=False, indent=1))
