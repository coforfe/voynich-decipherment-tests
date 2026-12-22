"""Prueba 96: ¿SE ROMPE EL VOYNICH COMO UN NAIBBE SIN CONOCER SUS TABLAS? (PREDICCIÓN SELLADA)

El cifrado Naibbe (Greshko, 2025; prueba 28) corta el texto llano en letras sueltas y parejas de letras, y escribe cada trozo
como una palabra: la letra suelta con una forma propia, la pareja con un principio (primera letra) y un final (segunda). Cada
letra tiene seis formas posibles (seis tablas). Reproduce la forma de las palabras del Voynich, no su secuencia. Hasta ahora
solo se había usado para cifrar. Aquí se intenta lo contrario: romper un texto de ese tipo SIN las tablas, como lo haría
quien solo conoce el procedimiento, y aplicar el mismo ataque al Voynich.

Ataque (no usa ninguna tabla de Greshko ni ninguna letra conocida):
  1. Segmentación, aprendida del propio texto cifrado: las palabras que salen 12 veces o más son una letra (unidad entera);
     las demás se parten en principio + final, eligiendo el corte que hace más compacto el repertorio de principios y
     finales (diez vueltas de reparto). El umbral se fijó en el piloto con textos cifrados, no con el Voynich.
  2. Clave: cada unidad (palabra entera, principio o final) es una letra del alfabeto del Naibbe (23 letras, sin j, k ni w).
     Se busca con recocido simulado (1,5 millones de pasos, doce arranques) la clave que maximiza la verosimilitud del texto
     descifrado con un modelo de cuatro letras de la lengua (Witten-Bell), con una penalización por alejarse de las
     frecuencias de letra de esa lengua (evita soluciones del tipo «itititi»). Se queda el mejor arranque.
  3. La misma búsqueda, con las mismas palabras barajadas en otro orden. En un cifrado de una lengua, el orden real da una
     verosimilitud claramente mayor (las letras del texto llano siguen de una palabra a la siguiente); sin lengua detrás, no.
     Medida principal: la DIFERENCIA, en bits por letra, entre el mejor arranque con el orden real y con el barajado.

Modelos de lengua: latín de César y Plinio (libro 16); italiano antiguo de Dante. Controles positivos: Descartes (latín) y
Boccaccio (italiano antiguo), cifrados con el Naibbe de Greshko (tablas y baraja originales), 10.000 palabras, textos que el
modelo no ha visto. Controles negativos: la autocopia G4 (prueba 5; sin significado, con repeticiones y orden local), con los
dos modelos. Voynich: primera ventana de 10.000 palabras de la lengua B y de la A, en EVA, con los dos modelos.

Fases: calibrar (controles, potencia y predicción) y comprobar (Voynich).
Uso:  python3 -I analisis/prueba_naibbe_inverso.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import hashlib
import json
import random
import re
import shutil
import sys
import time
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_naibbe as pn  # noqa: E402

pcl, pe, h3 = pn.pcl, pn.pe, pn.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261296
PRED = RES / "prueba_naibbe_inverso_prediccion.json"
COPIA = RES / "prueba_naibbe_inverso_al_registrar.py.txt"
ALF = "abcdefghilmnopqrstuvxyz"
IDX = {c: i for i, c in enumerate(ALF)}
A = len(ALF)
ORDEN = 4
N = 10000
UMBRAL_UNIDAD = 12
PASOS, T0, T1, LAMBDA = 1_500_000, 60.0, 1.0, 1.0
ARRANQUES = 12
PROCESOS = 12
_G = {}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# --------------------------------------------------------------------------------------------------------- lengua
def modelo(letras):
    """Witten-Bell interpolado de ORDEN letras, en una tabla densa: log2 P(c | ORDEN-1 letras anteriores)."""
    s = np.array([IDX[c] for c in letras], dtype=np.int64)
    P = None
    for n in range(1, ORDEN + 1):
        code = np.zeros(len(s) - n + 1, dtype=np.int64)
        for k in range(n):
            code = code * A + s[k:len(s) - n + 1 + k]
        C = np.bincount(code, minlength=A ** n).reshape(-1, A).astype(float)
        if P is None:
            P = ((C + 0.5) / (C + 0.5).sum()).reshape(1, A)
            continue
        T = (C > 0).sum(1, keepdims=True)
        Nc = C.sum(1, keepdims=True)
        baja = np.tile(P, (A, 1))
        P = (C + T * baja) / np.maximum(Nc + T, 1e-12)
        vacio = (Nc + T)[:, 0] == 0
        P[vacio] = baja[vacio]
    frec = np.bincount(s, minlength=A) / len(s)
    return np.log2(P).astype(np.float32).ravel(), frec


def letras(pal):
    return pn.limpiar("".join(pal))


def lenguas():
    ces = h3.leer_texto("pg218_latin_caesar.txt", ["gallia"])
    plin = re.findall(r"[a-z]+", unicodedata.normalize("NFD", (pn.NB / "input" / "examples" / "nathist_book16.txt")
                                                     .read_text(encoding="utf-8").lower()))
    dante = (h3.REF / ".." / "derivados" / "dante_texto.txt").read_text(encoding="utf-8").split()
    return {"latín": modelo(letras(ces + plin)), "italiano": modelo(letras(dante))}


# --------------------------------------------------------------------------------------------------------- cifrado
def naibbe(llano, rs):
    """Naibbe de Greshko con sus tablas; devuelve las palabras cifradas y el trozo de texto llano de cada una."""
    baraja, out, ver, i = pn.Baraja(rs), [], [], 0
    while i < len(llano):
        if i == len(llano) - 1 or rs.random() < pn.P_UNIGRAMA:
            out.append(pn.TABLAS[("unigram", baraja.robar(), llano[i])])
            ver.append(llano[i])
            i += 1
        else:
            while True:
                w = pn.TABLAS[("prefix", baraja.robar(), llano[i])] + pn.TABLAS[("suffix", baraja.robar(), llano[i + 1])]
                if w not in pn.UNIGRAMAS:
                    break
            out.append(w)
            ver.append(llano[i:i + 2])
            i += 2
    return out[:N], ver[:N]


# --------------------------------------------------------------------------------------------------------- ataque
def segmentar(pal, umbral=UMBRAL_UNIDAD, vueltas=10, base=0.1):
    """Corte de cada tipo de palabra: None = unidad entera; k = principio pal[:k] + final pal[k:]."""
    cnt = collections.Counter(pal)
    tipos = sorted(cnt)
    ini, fin = collections.Counter(), collections.Counter()
    for w in tipos:
        for k in range(1, len(w)):
            ini[w[:k]] += 1
            fin[w[k:]] += 1
    corte = {w: (None if cnt[w] >= umbral or len(w) < 2 else
                 max(range(1, len(w)), key=lambda k: (np.log(ini[w[:k]]) + np.log(fin[w[k:]]), -k))) for w in tipos}
    for _ in range(vueltas):
        nP, nS = collections.Counter(), collections.Counter()
        for w in tipos:
            if corte[w] is not None:
                nP[w[:corte[w]]] += 1
                nS[w[corte[w]:]] += 1
        cambios = 0
        for w in tipos:
            k0 = corte[w]
            if k0 is None:
                continue
            nP[w[:k0]] -= 1
            nS[w[k0:]] -= 1
            k = max(range(1, len(w)), key=lambda k: (np.log(nP[w[:k]] + base) + np.log(nS[w[k:]] + base), -k))
            nP[w[:k]] += 1
            nS[w[k:]] += 1
            cambios += k != k0
            corte[w] = k
        if not cambios:
            break
    return corte


def unidades(pal, corte):
    ids, tok = {}, []
    for w in pal:
        k = corte[w]
        partes = [("W", w)] if k is None else [("I", w[:k]), ("F", w[k:])]
        tok.append([ids.setdefault(p, len(ids)) for p in partes])
    return len(ids), tok


def recocer(flujo, nu, lengua, semilla):
    """Recocido simulado sobre la clave unidad -> letra. Devuelve (clave, bits por letra del modelo)."""
    LP, frec_l = _G["lenguas"][lengua]
    rng = np.random.default_rng(semilla)
    pos = [np.nonzero(flujo == u)[0] for u in range(nu)]
    frec = np.array([len(p) for p in pos], float)
    L = len(flujo)
    logq = np.log2(frec_l)
    clave, resto = np.zeros(nu, int), frec_l * L
    for u in np.argsort(-frec * rng.uniform(0.5, 1.5, nu), kind="stable"):
        c = int(np.argmax(resto + rng.uniform(0, 1e-6, A)))
        clave[u] = c
        resto[c] -= frec[u]
    pot = A ** np.arange(ORDEN - 1, -1, -1)
    offs = np.arange(-(ORDEN - 1), 1)
    vent = []
    for p in pos:
        e = np.unique((p[:, None] + np.arange(ORDEN)[None, :]).ravel())
        vent.append(e[(e >= ORDEN - 1) & (e < L)])
    let = clave[flujo]
    cnt = np.bincount(let, minlength=A).astype(float)

    def kl(cnt):
        m = cnt > 0
        p = cnt[m] / L
        return float((p * (np.log2(p) - logq[m])).sum())

    def punt(e):
        return LP[(let[e[:, None] + offs[None, :]] * pot).sum(1)].sum()
    lm = float(LP[(np.lib.stride_tricks.sliding_window_view(let, ORDEN) * pot).sum(1)].sum())
    k0 = kl(cnt)
    us = rng.choice(nu, size=PASOS, p=frec / frec.sum())
    nuevas = rng.integers(0, A, PASOS)
    azar = rng.random(PASOS)
    for i in range(PASOS):
        u, c = us[i], nuevas[i]
        a = clave[u]
        if c == a:
            continue
        T = T0 * (T1 / T0) ** (i / PASOS)
        e = vent[u]
        viejo = punt(e)
        let[pos[u]] = c
        cnt[a] -= frec[u]
        cnt[c] += frec[u]
        k1 = kl(cnt)
        dlm = float(punt(e) - viejo)
        d = dlm - LAMBDA * L * (k1 - k0)
        if d >= 0 or azar[i] < 2 ** (d / T):
            clave[u] = c
            lm += dlm
            k0 = k1
        else:
            let[pos[u]] = a
            cnt[a] += frec[u]
            cnt[c] -= frec[u]
    lm = float(LP[(np.lib.stride_tricks.sliding_window_view(clave[flujo], ORDEN) * pot).sum(1)].sum())
    return clave, lm / (L - ORDEN + 1)


def _tarea(a):
    caso, orden_nombre, lengua, k, flujo, nu = a
    t = time.time()
    clave, bits = recocer(flujo, nu, lengua, SEED + 1000 * k + 7 * len(caso) + (orden_nombre == "barajado"))
    return caso, orden_nombre, lengua, k, clave, bits, time.time() - t


def _init(lg):
    _G["lenguas"] = lg


def atacar(casos, lg):
    """casos: {nombre: (palabras, verdad o None, [lenguas])}. Devuelve filas por caso, orden y lengua."""
    rs = random.Random(SEED)
    prep, tareas = {}, []
    for caso, (pal, ver, lens) in casos.items():
        corte = segmentar(pal)
        perm = list(range(len(pal)))
        rs.shuffle(perm)
        for orden_nombre, idx in (("real", list(range(len(pal)))), ("barajado", perm)):
            p2 = [pal[i] for i in idx]
            nu, tok = unidades(p2, corte)
            flujo = np.array([u for t in tok for u in t], dtype=np.int64)
            prep[(caso, orden_nombre)] = (p2, [ver[i] for i in idx] if ver else None, tok, nu, corte)
            for lengua in lens:
                tareas += [(caso, orden_nombre, lengua, k, flujo, nu) for k in range(ARRANQUES)]
    with ProcessPoolExecutor(PROCESOS, initializer=_init, initargs=(lg,)) as ex:
        res = list(ex.map(_tarea, tareas))
    por = collections.defaultdict(list)
    for caso, orden_nombre, lengua, k, clave, bits, seg in res:
        por[(caso, orden_nombre, lengua)].append((bits, k, clave, seg))
    filas, textos = [], {}
    for (caso, orden_nombre, lengua), rr in por.items():
        p2, ver, tok, nu, corte = prep[(caso, orden_nombre)]
        rr.sort(key=lambda r: (-r[0], r[1]))
        dec = [["".join(ALF[cl[u]] for u in t) for t in tok] for _, _, cl, _ in rr[:2]]
        acuerdo = float(np.mean([a == b for a, b in zip("".join(dec[0]), "".join(dec[1]))]))
        fila = {"caso": caso, "orden": orden_nombre, "lengua": lengua, "palabras": len(p2), "unidades": nu,
                "letras": sum(len(t) for t in tok), "tipos_enteros": sum(c is None for c in corte.values()),
                "tipos": len(corte), "mejor_bits_letra": rr[0][0], "segundo_bits_letra": rr[1][0],
                "peor_bits_letra": rr[-1][0], "acuerdo_dos_mejores": acuerdo,
                "segundos_por_arranque": float(np.mean([r[3] for r in rr]))}
        if ver:
            fila["acierto_palabras"] = float(np.mean([d == v for d, v in zip(dec[0], ver)]))
            fila["acierto_letras_cortes_buenos"] = float(np.mean([a == b for d, v in zip(dec[0], ver) if len(d) == len(v)
                                                                  for a, b in zip(d, v)]))
            fila["segmentacion_correcta"] = float(np.mean([len(d) == len(v) for d, v in zip(dec[0], ver)]))
        filas.append(fila)
        textos[(caso, orden_nombre, lengua)] = "".join(dec[0])[:300]
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in fila.items()}, flush=True)
    return filas, textos


def diferencias(filas):
    """Mejor real menos mejor barajado, por caso y lengua."""
    d = {}
    for f in filas:
        d.setdefault((f["caso"], f["lengua"]), {})[f["orden"]] = f
    out = []
    for (caso, lengua), x in d.items():
        r, b = x["real"], x["barajado"]
        out.append({"caso": caso, "lengua": lengua, "diferencia_bits_letra": r["mejor_bits_letra"] - b["mejor_bits_letra"],
                    "real_bits_letra": r["mejor_bits_letra"], "barajado_bits_letra": b["mejor_bits_letra"],
                    "acuerdo_real": r["acuerdo_dos_mejores"], "acierto_palabras_real": r.get("acierto_palabras", "")})
    return out


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


def controles():
    rs = random.Random(SEED)
    desc = h3.leer_texto("pg23306_latin_descartes.txt", ["sapientissimis"])
    bocc = (h3.REF / ".." / "derivados" / "boccaccio_texto.txt").read_text(encoding="utf-8").split()
    c1, v1 = naibbe(letras(desc[:14000]), random.Random(SEED + 1))
    c2, v2 = naibbe(letras(bocc[:14000]), random.Random(SEED + 2))
    AC = pe.cargar_autocopia()
    _, Lg = AC["autocopia"](12000, random.Random(SEED + 3), 0.45, 0.85, 0.3, 0.0, 300, 0.5)
    g4 = [w for L in Lg[2:] for w in L][:N]
    del rs
    return {"Naibbe de Descartes (latín)": (c1, v1, ["latín"]),
            "Naibbe de Boccaccio (italiano antiguo)": (c2, v2, ["italiano"]),
            "Autocopia G4 (sin significado)": (g4, None, ["latín", "italiano"])}


def voynich():
    out = {}
    for x in "BA":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
        pal = pe.ventanas(its, N)[0][0][:N]
        out[f"Voynich {x}"] = (pal, None, ["latín", "italiano"])
    return out


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    lg = lenguas()
    filas, textos = atacar(controles(), lg)
    dif = diferencias(filas)
    for f in dif:
        f["tipo"] = "diferencia"
        print(f, flush=True)
    for (caso, orden_nombre, lengua), tx in textos.items():
        filas.append({"caso": caso, "orden": orden_nombre, "lengua": lengua, "descifrado_inicio": tx})
    escribir("prueba_naibbe_inverso_calibracion.csv", filas + dif)
    pos = [f for f in dif if f["caso"].startswith("Naibbe")]
    neg = [f for f in dif if f["caso"].startswith("Autocopia")]
    dmin = min(f["diferencia_bits_letra"] for f in pos)
    umbral = max(0.5 * dmin, max(f["diferencia_bits_letra"] for f in neg) + 0.05)
    doc = {"prueba": 96, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": sha(__file__),
           "parametros": {"orden_modelo": ORDEN, "umbral_unidad": UMBRAL_UNIDAD, "pasos": PASOS, "t0": T0, "t1": T1,
                          "lambda": LAMBDA, "arranques": ARRANQUES, "palabras": N},
           "controles": dif, "umbral_diferencia_bits_letra": umbral,
           "informativa": all(f["acierto_palabras_real"] != "" and f["acierto_palabras_real"] >= 0.8 for f in pos),
           "lo_ya_visto": "Prueba 28: el Naibbe reproduce la forma de las palabras del Voynich, pero no su secuencia (pocas "
                          "repeticiones, sin efecto de línea ni letras de contacto). Pruebas 1, 2 y 7: ni la sustitución simple ni el "
                          "cifrado verboso de las lenguas probadas descifran el Voynich. En el piloto (con textos cifrados, no con el "
                          "Voynich) se fijaron el umbral de unidad entera (12), el modelo de cuatro letras, la penalización de "
                          "frecuencias y la temperatura. No se ha pasado el ataque por el Voynich.",
           "regla": "La prueba es informativa si el mejor arranque descifra al menos el 80 % de las palabras de los dos controles "
                    "positivos. El Voynich se rompe con una lengua si su diferencia (mejor real menos mejor barajado) llega al umbral "
                    "(la mayor de: la mitad de la menor diferencia de los controles positivos, y la mayor de los negativos más "
                    "0,05 bits). Si no, no se rompe. La coincidencia entre los dos mejores arranques solo se describe: en la "
                    "primera calibración, con seis arranques, el control latino se rompió en uno solo y la coincidencia fue baja.",
           "prediccion": ["Los dos controles positivos se rompen (al menos el 80 % de palabras exactas).",
                          "El Voynich B no se rompe ni con latín ni con italiano antiguo: diferencia por debajo del umbral.",
                          "El Voynich A tampoco.",
                          "La diferencia del Voynich, sea cual sea su signo, queda dentro de lo que da la autocopia sin significado "
                          "(menos de 0,05 bits por encima de su valor con la misma lengua)."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print("umbral", umbral, "informativa", doc["informativa"], "segundos", doc["segundos"])


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert sha(__file__) == doc["script_sha256"] == sha(COPIA), "el script cambió tras registrar"
    lg = lenguas()
    filas, textos = atacar(voynich(), lg)
    dif = diferencias(filas)
    neg = {f["lengua"]: f["diferencia_bits_letra"] for f in doc["controles"] if f["caso"].startswith("Autocopia")}
    for f in dif:
        f["umbral"] = doc["umbral_diferencia_bits_letra"]
        f["se_rompe"] = f["diferencia_bits_letra"] >= f["umbral"]
        f["autocopia_misma_lengua"] = neg[f["lengua"]]
        f["dentro_de_autocopia"] = f["diferencia_bits_letra"] < neg[f["lengua"]] + 0.05
        print(f, flush=True)
    for (caso, orden_nombre, lengua), tx in textos.items():
        filas.append({"caso": caso, "orden": orden_nombre, "lengua": lengua, "descifrado_inicio": tx})
    escribir("prueba_naibbe_inverso.csv", filas)
    escribir("prueba_naibbe_inverso_resumen.csv", dif)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
