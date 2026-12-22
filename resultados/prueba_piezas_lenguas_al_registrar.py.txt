"""Prueba 99: EL MODELO DE PIEZAS DE LA 96 CON CUATRO LENGUAS MÁS Y CON PIEZAS QUE VALEN UNA SÍLABA (PREDICCIÓN SELLADA)

La 96 ajustó al Voynich una sustitución por piezas de palabra (entera, principio o final) en la que cada pieza es una letra, con
latín e italiano antiguo. Aquí:
  LETRAS   el mismo modelo con occitano, catalán, alemán medio y hebreo;
  SÍLABAS  cada pieza es una sílaba (las 300 más frecuentes de la lengua y «otra»), con latín e italiano antiguo.
La segmentación es la de la 96. La búsqueda es la misma (recocido simulado), escrita con numba: unas 50 veces más rápida.

Nota de una clave, por letra o sílaba: log2 de la probabilidad del texto según el modelo de la lengua (cuatro letras, o parejas de
sílabas) menos una penalización por el reparto. En letras, la divergencia con las frecuencias de la lengua, como en la 96. En
sílabas, la verosimilitud de un cifrado con homófonos (con la de la 96, claves falsas ganaban a la verdadera en el piloto).
Medida: nota de la mejor clave con el orden real menos la de la mejor clave con las palabras barajadas.

Controles positivos (el modelo no ha visto el texto cifrado):
  letras: últimas 9.577 palabras de los trovadores; Curial e Güelfa (modelo de Muntaner); último tramo de los Nibelungos;
    Nissim de Gerona (modelo de Albo). Cifrados con las tablas del Naibbe; las 23 letras más frecuentes de cada lengua.
  sílabas: Descartes (modelo de César y Plinio) y Boccaccio (modelo de Dante y el resto de Boccaccio), con un principio, un final
    y una palabra entera propios de cada sílaba, sacados de trozos de palabras del Voynich B y sin homófonos.
Controles negativos: autocopia G4 y dos textos del escriba de la prueba 78 con el mensaje barajado, el generador sin mensaje que
más orden de palabras da (prueba 97).

Fases: calibrar (controles y predicción) y comprobar (Voynich A y B, 10.000 palabras).
Uso:  python3 -I analisis/prueba_piezas_lenguas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import random
import re
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_naibbe_inverso as pni  # noqa: E402
import prueba_orden_generador as pog  # noqa: E402
import prueba_espacios_falsos as pef  # noqa: E402

pn, pe, h3 = pni.pn, pni.pe, pni.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261299
PRED = RES / "prueba_piezas_lenguas_prediccion.json"
COPIA = RES / "prueba_piezas_lenguas_al_registrar.py.txt"
N = 10000
LENG_LETRAS = ["occitano", "catalán", "alemán medio", "hebreo"]
LENG_SILABAS = ["latín", "italiano"]
MODOS = [("letras", x) for x in LENG_LETRAS] + [("sílabas", x) for x in LENG_SILABAS]
AJUSTE = {"letras": dict(orden=4, pasos=2_000_000, t0=60.0, mu=1.0, arranques=10),
          "sílabas": dict(orden=2, pasos=8_000_000, t0=25.0, mu=0.0, arranques=4)}
T1 = 1.0
S = 300
PROCESOS = 10
NEGATIVOS = ["Autocopia G4", "Escriba sin mensaje #1", "Escriba sin mensaje #2"]
REAL = {n: (f, d) for n, f, d in pe.REALES}
_C = {}


def leer(n):
    return h3.leer_texto(*REAL[n])


# ------------------------------------------------------------------------------------------------ lengua
def witten_bell(s, A, orden):
    """log2 P(símbolo | orden-1 anteriores), tabla densa, y frecuencias."""
    P = None
    for n in range(1, orden + 1):
        code = np.zeros(len(s) - n + 1, dtype=np.int64)
        for k in range(n):
            code = code * A + s[k:len(s) - n + 1 + k]
        C = np.bincount(code, minlength=A ** n).reshape(-1, A).astype(float)
        if P is None:
            P = ((C + 0.5) / (C + 0.5).sum()).reshape(1, A)
            continue
        T, Nc = (C > 0).sum(1, keepdims=True), C.sum(1, keepdims=True)
        baja = np.tile(P, (A, 1))
        P = (C + T * baja) / np.maximum(Nc + T, 1e-12)
        vacio = (Nc + T)[:, 0] == 0
        P[vacio] = baja[vacio]
    f = np.bincount(s, minlength=A) + 0.5
    return np.log2(P).astype(np.float32).ravel(), f / f.sum()


def corpus(modo, lengua):
    """(palabras de entrenamiento, palabras que se cifran en el control)."""
    if modo == "letras":
        if lengua == "occitano":
            t = leer("Occitano (trovadores)")
            return t[:30000], t[30000:]
        if lengua == "catalán":
            return leer("Catalán (Muntaner)"), leer("Catalán (Curial e Güelfa)")
        if lengua == "alemán medio":
            t = leer("Alemán medio (Nibelungos)")
            return t[:70000], t[70000:]
        return leer("Hebreo (Albo)"), leer("Hebreo (Nissim de Gerona)")
    if lengua == "latín":
        plin = [pn.limpiar(w) for w in re.findall(r"\w+", (pn.NB / "input" / "examples" / "nathist_book16.txt")
                                                  .read_text(encoding="utf-8"))]
        return leer("Latín (César)") + plin, h3.leer_texto("pg23306_latin_descartes.txt", ["sapientissimis"])
    b = leer("Italiano antiguo (Boccaccio)")
    return leer("Italiano antiguo (Dante)") + b[30000:], b[:20000]


def modelo(modo, lengua):
    """(tabla, frecuencias, tamaño del alfabeto, símbolos del texto que se cifra)."""
    if (modo, lengua) in _C:
        return _C[(modo, lengua)]
    tr, te = corpus(modo, lengua)
    if modo == "letras":
        tr, te = "".join(tr), "".join(te)
        alf = sorted(c for c, _ in collections.Counter(tr).most_common(23))
        ix = {c: i for i, c in enumerate(alf)}
        a, b, A = [ix[c] for c in tr if c in ix], [ix[c] for c in te if c in ix], len(alf)
    else:
        sa, sb = ([s for w in x for s in pef.silabas(pn.limpiar(w))] for x in (tr, te))
        ix = {s: i for i, (s, _) in enumerate(collections.Counter(sa).most_common(S))}
        a, b, A = [ix.get(s, S) for s in sa], [ix.get(s, S) for s in sb], S + 1
    LP, q = witten_bell(np.array(a), A, AJUSTE[modo]["orden"])
    _C[(modo, lengua)] = LP, q, A, b
    return _C[(modo, lengua)]


# ------------------------------------------------------------------------------------------------ cifrado de los controles
def cifrar_letras(ids, sem):
    c, v = pni.naibbe("".join(pni.ALF[i] for i in ids[:20000]), random.Random(sem))
    return c[:N], [[pni.IDX[x] for x in t] for t in v[:N]]


def cifrar_silabas(ids, A, sem):
    """Cada sílaba tiene una palabra entera, un principio y un final propios, hechos con trozos de palabras del Voynich B."""
    rs = random.Random(sem)
    tipos = sorted({w for m, L in pni.pcl.todas if m.get("L") == "B" for w in L if len(w) >= 4})
    ini, fin = set(), set()
    while len(ini) < A or len(fin) < A:
        w, w2 = rs.choice(tipos), rs.choice(tipos)
        k = rs.randrange(1, len(w))
        ini |= {w[:k], w[:k] + w2[0]}
        fin |= {w[k:], w2[-1] + w[k:]}
    ini, fin = sorted(ini), sorted(fin)
    rs.shuffle(ini)
    rs.shuffle(fin)
    ent = rs.sample(tipos, A)
    out, ver, i = [], [], 0
    while i < len(ids) - 1 and len(out) < N:
        if rs.random() < pn.P_UNIGRAMA:
            out.append(ent[ids[i]])
            ver.append([ids[i]])
            i += 1
        else:
            out.append(ini[ids[i]] + fin[ids[i + 1]])
            ver.append([ids[i], ids[i + 1]])
            i += 2
    return out, ver


def texto(caso, modo, lengua):
    """(palabras, verdad o None)."""
    if caso == "Control":
        _, _, A, ids = modelo(modo, lengua)
        return cifrar_letras(ids, SEED + 1) if modo == "letras" else cifrar_silabas(ids, A, SEED + 2)
    if caso == "Autocopia G4":
        _, L = pe.cargar_autocopia()["autocopia"](N + 2000, random.Random(SEED + 3), 0.45, 0.85, 0.3, 0.0, 300, 0.5)
        return [w for x in L[2:] for w in x][:N], None
    if caso.startswith("Escriba"):
        out = []
        for k in (0, 1):            # dos ventanas de textos distintos hasta juntar 10.000 palabras
            _, its = pog.generar("escriba barajado", 700 + 2 * int(caso[-1]) + k)
            out += [w for _, L in its for w in L]
        return out[:N], None
    x = caso[-1]
    return [w for m, L in pni.pcl.todas if m.get("L") == x for w in L][:N], None


# ------------------------------------------------------------------------------------------------ búsqueda
@njit(cache=False)
def _recocido(let, clave, ini, pos, vini, vent, us, nuevas, azar, LP, A, orden, cnt, logq, t0, t1, frec, mu):
    L, n = len(let), len(us)

    def h(x):
        return x * np.log2(x / L) if x > 0 else 0.0
    for i in range(n):
        u, c = us[i], nuevas[i]
        a = clave[u]
        if a == c:
            continue
        d = 0.0
        for j in range(vini[u], vini[u + 1]):
            x = 0
            for k in range(vent[j] - orden + 1, vent[j] + 1):
                x = x * A + let[k]
            d -= LP[x]
        for j in range(ini[u], ini[u + 1]):
            let[pos[j]] = c
        for j in range(vini[u], vini[u + 1]):
            x = 0
            for k in range(vent[j] - orden + 1, vent[j] + 1):
                x = x * A + let[k]
            d += LP[x]
        f = frec[u]
        d -= h(cnt[a] - f) - h(cnt[a]) + h(cnt[c] + f) - h(cnt[c]) + mu * f * (logq[a] - logq[c])
        if d >= 0 or azar[i] < 2 ** (d / (t0 * (t1 / t0) ** (i / n))):
            clave[u] = c
            cnt[a] -= f
            cnt[c] += f
        else:
            for j in range(ini[u], ini[u + 1]):
                let[pos[j]] = a


def nota(let, LP, q, A, orden, mu):
    pot = A ** np.arange(orden - 1, -1, -1)
    lm = float(LP[(np.lib.stride_tricks.sliding_window_view(let, orden) * pot).sum(1)].mean())
    n = np.bincount(let, minlength=A)
    m = n > 0
    p = n[m] / len(let)
    return lm - float((p * (np.log2(p) - mu * np.log2(q[m]))).sum())


def buscar(flujo, nu, LP, q, A, orden, pasos, t0, mu, sem):
    rng = np.random.default_rng(sem)
    L = len(flujo)
    pp = [np.nonzero(flujo == u)[0] for u in range(nu)]
    vv = []
    for p in pp:
        e = np.unique((p[:, None] + np.arange(orden)[None]).ravel())
        vv.append(e[(e >= orden - 1) & (e < L)])
    ini, vini = (np.concatenate([[0], np.cumsum([len(p) for p in x])]) for x in (pp, vv))
    frec = np.array([len(p) for p in pp], float)
    clave, resto = np.zeros(nu, np.int64), q * L
    for u in np.argsort(-frec * rng.uniform(0.5, 1.5, nu), kind="stable"):
        c = int(np.argmax(resto + rng.uniform(0, 1e-6, A)))
        clave[u] = c
        resto[c] -= frec[u]
    let = clave[flujo]
    us = rng.choice(nu, size=pasos, p=frec / frec.sum())
    nuevas = rng.integers(0, A, pasos) if A < 30 else rng.choice(A, size=pasos, p=0.5 * q + 0.5 / A)
    _recocido(let, clave, ini, np.concatenate(pp), vini, np.concatenate(vv), us, nuevas, rng.random(pasos), LP, A, orden,
              np.bincount(let, minlength=A).astype(float), np.log2(q), t0, T1, frec, mu)
    return clave, nota(clave[flujo], LP, q, A, orden, mu)


def tarea(a):
    caso, modo, lengua, barajar, k = a
    LP, q, A, _ = modelo(modo, lengua)
    pal, ver = texto(caso, modo, lengua)
    corte = pni.segmentar(pal)
    idx = list(range(len(pal)))
    if barajar:
        random.Random(SEED + 9).shuffle(idx)
    nu, tok = pni.unidades([pal[i] for i in idx], corte)
    flujo = np.array([u for t in tok for u in t], dtype=np.int64)
    P = AJUSTE[modo]
    sem = SEED + 1000 * MODOS.index((modo, lengua)) + 100 * barajar + k
    clave, v = buscar(flujo, nu, LP, q, A, P["orden"], P["pasos"], P["t0"], P["mu"], sem)
    f = {"caso": caso, "modo": modo, "lengua": lengua, "orden": "barajado" if barajar else "real", "arranque": k, "unidades": nu, "nota": v}
    if ver and not barajar:
        f["acierto_palabras"] = float(np.mean([[int(clave[u]) for u in t] == y for t, y in zip(tok, ver)]))
        f["nota_clave_verdadera"] = nota(np.array([z for y in ver for z in y]), LP, q, A, P["orden"], P["mu"])
    return f


def correr(casos):
    T = [(c, m, l, b, k) for c in casos for m, l in MODOS for b in (False, True) for k in range(AJUSTE[m]["arranques"])]
    T.sort(key=lambda a: a[1] == "letras")          # las largas primero
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, T))
    d = collections.defaultdict(list)
    for f in filas:
        d[(f["caso"], f["modo"], f["lengua"], f["orden"])].append(f)
    res = []
    for c in casos:
        for m, l in MODOS:
            r, b = (max(d[(c, m, l, o)], key=lambda f: f["nota"]) for o in ("real", "barajado"))
            res.append({"caso": c, "modo": m, "lengua": l, "nota_real": r["nota"], "nota_barajada": b["nota"],
                        "diferencia_bits": r["nota"] - b["nota"], "acierto_palabras": r.get("acierto_palabras", ""),
                        "nota_clave_verdadera": r.get("nota_clave_verdadera", "")})
    return filas, res


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    filas, res = correr(["Control"] + NEGATIVOS)
    pog.escribir("prueba_piezas_lenguas_calibracion.csv", filas)
    pog.escribir("prueba_piezas_lenguas_calibracion_resumen.csv", res)
    reglas = {}
    for m, l in MODOS:
        c = next(f for f in res if f["caso"] == "Control" and (f["modo"], f["lengua"]) == (m, l))
        neg = max(f["diferencia_bits"] for f in res if f["caso"] != "Control" and (f["modo"], f["lengua"]) == (m, l))
        reglas[f"{m} · {l}"] = {"control": c["diferencia_bits"], "acierto_control": c["acierto_palabras"], "mayor_negativo": neg,
                                "umbral": max(0.5 * c["diferencia_bits"], neg + 0.05),
                                "informativa": c["diferencia_bits"] >= neg + 0.1,
                                "se_lee_el_control": c["acierto_palabras"] >= 0.8}
    doc = {"prueba": 99, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__),
           "script_prueba_96_sha256": pog.sha(pni.__file__), "script_prueba_97_sha256": pog.sha(pog.__file__),
           "parametros": {"ajuste": AJUSTE, "t1": T1, "silabas": S, "palabras": N}, "reglas": reglas,
           "lo_ya_visto": "Prueba 96: con latín e italiano, letra a letra, el Voynich B da 0,05-0,06 bits de diferencia y el A 0,00; no "
                          "llega al umbral. Prueba 97: el B tiene algo más de orden de palabras que los generadores. En el piloto, solo "
                          "con textos cifrados, se vio que en hebreo y en sílabas la búsqueda no llega a la clave verdadera, ni con diez "
                          "veces más pasos.",
           "regla": "Para cada modelo (modo y lengua), el Voynich encaja si su diferencia llega al umbral: la mayor de la mitad de la del "
                    "control y la mayor de los tres negativos más 0,05 bits. Un modelo es informativo si su control supera al mayor "
                    "negativo en 0,1 bits o más; los demás se dan pero no cuentan.",
           "prediccion": ["El Voynich B no encaja con ningún modelo informativo.", "El Voynich A tampoco.",
                          "La diferencia del Voynich B es mayor que la del A en la mayoría de los modelos de letras."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    for f in res:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})
    print(json.dumps(reglas, ensure_ascii=False, indent=1), doc["segundos"], "s")


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    assert pog.sha(pni.__file__) == doc["script_prueba_96_sha256"] and pog.sha(pog.__file__) == doc["script_prueba_97_sha256"]
    filas, res = correr(["Voynich B", "Voynich A"])
    for f in res:
        r = doc["reglas"][f'{f["modo"]} · {f["lengua"]}']
        f.update({k: r[k] for k in ("control", "mayor_negativo", "umbral", "informativa")}, encaja=f["diferencia_bits"] >= r["umbral"])
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items() if v != ""})
    pog.escribir("prueba_piezas_lenguas.csv", filas)
    pog.escribir("prueba_piezas_lenguas_resumen.csv", res)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
