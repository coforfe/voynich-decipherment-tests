"""Prueba 111: ¿DÓNDE ESTÁN LAS PALABRAS DE UN SOLO USO Y A CUÁLES SE PARECEN? (PREDICCIÓN SELLADA)

Dos de cada tres palabras distintas del Voynich salen una sola vez. Pueden ser vocabulario propio, retoques de palabras comunes o dos palabras pegadas.
Muestras de 23.000 palabras (el Voynich B entero), cada una con sus propias cuentas. Una palabra única es:
  RETOQUE   si está a un cambio (poner, quitar o cambiar una letra) de una palabra común (10 usos o más);
  PEGADA    si no, y son dos palabras comunes seguidas (de dos letras o más cada una);
  PROPIA    si no es ninguna de las dos.
Medidas:
  1. EXCESO: parte de únicas que son retoque o pegada, menos lo mismo en palabras falsas del mismo largo (cinco por cada única), hechas con los tríos de letras de ese
     vocabulario. Así se descuenta que con pocas letras y palabras regulares todo se parece;
  2. CERCANÍA: parte de las únicas que tienen en su misma página una palabra repetida a un cambio, entre lo que sale al cambiar de sitio las únicas del mismo largo (999
     veces). Quien copia retocando deja el modelo cerca;
  3. SITIO: únicas por cada cien palabras al final de línea y en medio, para cada clase.
Comparación: 26 textos reales y tres escribas sin mensaje (78, 105 y 110), que copian retocando y sirven de control positivo de la cercanía.
Control negativo: los mismos textos con todas las palabras barajadas de sitio.

Uso:  python3 -I analisis/prueba_palabras_unicas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import random
import shutil
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_habito as eh  # noqa: E402

esc = eh.esc
pog = esc.pog
pe, h3, pcl = pog.pe, pog.h3, pog.pcl
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261311
PRED = RES / "prueba_palabras_unicas_prediccion.json"
COPIA = RES / "prueba_palabras_unicas_al_registrar.py.txt"
N, COMUN, VECES = 23000, 10, 999
ESCRIBAS = {"escriba de la 78": None, "escriba de la 105": "prueba_generador_afinado", "escriba de la 110": "prueba_vocabulario_inventado"}


def cargar(nom):
    if nom.startswith("Voynich"):
        return [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == nom[-1] and L]
    if nom in ESCRIBAS:
        p = ESCRIBAS[nom]
        m = json.loads((RES / f"{p}_prediccion.json").read_text(encoding="utf-8"))["elegido"] if p else {}
        return eh.generar(esc.pgi.NUEVOS[1], m, SEED, N)
    f, d = next((f, d) for x, f, d in pe.REALES if x == nom)
    h3.rs = random.Random(f"{SEED} {nom}")
    return pog.pqr.con_paginas(h3.en_lineas(h3.leer_texto(f, d)[:N]))


def a_un_cambio(w, letras):
    out = set()
    for i in range(len(w) + 1):
        out.update(w[:i] + x + w[i:] for x in letras)
        if i < len(w):
            out.add(w[:i] + w[i + 1:])
            out.update(w[:i] + x + w[i + 1:] for x in letras)
    out.discard(w)
    return out


def clase(w, com, letras):
    if any(x in com for x in a_un_cambio(w, letras)):
        return "retoque"
    return "pegada" if any(w[:i] in com and w[i:] in com for i in range(2, len(w) - 1)) else "propia"


def falsas(voc, largos, rs):
    """Palabras nuevas con los tríos de letras del vocabulario y los largos pedidos."""
    tr, vo = collections.defaultdict(list), set(voc)
    for w in voc:
        x = "^^" + w + "$"
        for i in range(2, len(x)):
            tr[x[i - 2:i]].append(x[i])
    falta, out = collections.Counter(largos), []
    for _ in range(400 * len(largos)):
        if not falta:
            break
        w = "^^"
        while w[-1] != "$" and len(w) < 25:
            w += rs.choice(tr[w[-2:]])
        w = w[2:].rstrip("$")
        if falta.get(len(w)) and w not in vo:
            out.append(w)
            falta[len(w)] -= 1
            falta += collections.Counter()
    return out


def medir(nom, its, sem):
    rs, rng = random.Random(sem), np.random.default_rng(sem)
    pal = [w for _, L in its for w in L]
    c, letras = collections.Counter(pal), sorted(set("".join(pal)))
    com, uni = {w for w, n in c.items() if n >= COMUN}, [w for w, n in c.items() if n == 1]
    cl = {w: clase(w, com, letras) for w in uni}
    fal = [clase(w, com, letras) for _ in range(5) for w in falsas(sorted(c), [len(w) for w in uni], rs)]
    f = {"texto": nom, "palabras": len(pal), "distintas": len(c), "unicas": len(uni), "unicas_pct": 100 * len(uni) / len(c), "comunes": len(com)}
    for k in ("retoque", "pegada", "propia"):
        f[k] = 100 * sum(x == k for x in cl.values()) / len(uni)
        f[f"{k}, falsas"] = 100 * sum(x == k for x in fal) / len(fal)
    f["explicadas"], f["explicadas, falsas"] = 100 - f["propia"], 100 - f["propia, falsas"]
    f["exceso"] = f["explicadas"] - f["explicadas, falsas"]
    # cercanía: páginas de cada palabra repetida
    en, donde = collections.defaultdict(set), {}
    for pg, L in its:
        for w in L:
            if c[w] == 1:
                donde[w] = pg[0]
            else:
                en[w].add(pg[0])
    pags = {p: i for i, p in enumerate(dict.fromkeys(pg[0] for pg, _ in its))}
    M = np.zeros((len(uni), len(pags)), bool)
    for i, w in enumerate(uni):
        for x in a_un_cambio(w, letras):
            for p in en.get(x, ()):
                M[i, pags[p]] = True
    sit = np.array([pags[donde[w]] for w in uni])
    v, idx = float(M[np.arange(len(uni)), sit].mean()), np.arange(len(uni))
    grupos = [np.nonzero([len(w) == k for w in uni])[0] for k in sorted({len(w) for w in uni})]
    nul = []
    for _ in range(VECES):
        s = sit.copy()
        for g in grupos:
            s[g] = s[rng.permutation(g)]
        nul.append(float(M[idx, s].mean()))
    f.update(cerca=v, cerca_azar=statistics.mean(nul), cerca_veces=v / max(statistics.mean(nul), 1e-9), p_cerca=(1 + sum(x >= v - 1e-12 for x in nul)) / (1 + VECES))
    lin = [L for _, L in its if len(L) >= 3]
    fin, med, ini = [L[-1] for L in lin], [w for L in lin for w in L[1:-1]], [L[0] for L in lin]
    for k in ("todas", "retoque", "pegada", "propia"):
        u = lambda ws: 100 * sum(w in cl and k in ("todas", cl[w]) for w in ws) / len(ws)   # noqa: E731
        f[f"{k}: principio de línea"], f[f"{k}: en medio"], f[f"{k}: final de línea"] = u(ini), u(med), u(fin)
    return f, cl


def uno(a):
    k, nom, barajar = a
    its = cargar(nom)
    if barajar:
        pal = [w for _, L in its for w in L]
        random.Random(SEED + k).shuffle(pal)
        it = iter(pal)
        its = [(pg, [next(it) for _ in L]) for pg, L in its]
    tipo = "Voynich" if nom.startswith("Voynich") else "escriba sin mensaje" if nom in ESCRIBAS else "texto real"
    return {"tipo": tipo + (", barajado" if barajar else ""), **medir(nom, its, SEED + 10 * k + barajar)[0]}


REF = [n for n, _, _ in pe.REALES] + list(ESCRIBAS)


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    with ProcessPoolExecutor(9) as ex:
        filas = list(ex.map(uno, [(k, n, b) for b in (0, 1) for k, n in enumerate(REF)]))
    for f in filas:
        print(f"{f['tipo'][:14]:14} {'baraj' if 'baraj' in f['tipo'] else '     '} {f['texto'][:30]:30} {f['palabras']:6} únicas {f['unicas_pct']:.1f}  explic {f['explicadas']:.1f} (falsas {f['explicadas, falsas']:.1f}, exceso {f['exceso']:.1f}) ret {f['retoque']:.1f} peg {f['pegada']:.1f}"
              f"  cerca {f['cerca']:.3f} x{f['cerca_veces']:.2f} p{f['p_cerca']:.3f}")
    if "--piloto" in sys.argv:
        return
    pog.escribir("prueba_palabras_unicas_referencia.csv", filas)
    R = [f for f in filas if f["tipo"] == "texto real"]
    doc = {"prueba": 111, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__), "motor_sha256": pog.sha(eh.__file__),
           "maximos_textos_reales": {k: max(f[k] for f in R) for k in ("explicadas", "exceso", "cerca_veces")},
           "minimo_escribas": min(f["exceso"] for f in filas if f["tipo"] == "escriba sin mensaje"),
           "lo_ya_visto": "Prueba 108: únicas en los bordes de línea, 26 % en las estrellas frente a 9 % en medio. Prueba 110: en muestras de 10.000 palabras del Voynich, del 36 al 48 % de las únicas están a un "
                          "cambio de una palabra con cinco usos o más, y las del final de línea son de 1,5 a 2,1 veces las de en medio. Prueba 3: palabras parecidas cerca, de 1,33 a 1,40 veces lo esperado. "
                          "Los textos reales y los escribas se han medido al calibrar (en los textos reales la cercanía también pasa de lo esperado: se repite el tema); el Voynich, no.",
           "regla": "Más que las lenguas: valor del Voynich B por encima del mayor de los 26 textos reales. Cercanía: p < 0,01.",
           "prediccion": ["En el Voynich B, el exceso de únicas que son retoque o pegada pasa del de todos los textos reales.",
                          "Las únicas del B tienen cerca una palabra parecida más de lo esperado (p < 0,01), pero no más veces que el mayor de los textos reales.",
                          "También las palabras propias del B son más frecuentes al final de línea que en medio (1,3 veces o más)."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    with ProcessPoolExecutor(4) as ex:
        filas = list(ex.map(uno, [(k + 90, n, b) for b in (0, 1) for k, n in enumerate(("Voynich B", "Voynich A"))]))
    B, m = filas[0], doc["maximos_textos_reales"]
    r = B["propia: final de línea"] / B["propia: en medio"]
    for i, v in enumerate((B["exceso"] > m["exceso"], B["p_cerca"] < .01 and B["cerca_veces"] <= m["cerca_veces"], r >= 1.3)):
        filas[i].update(prediccion=i + 1, se_cumple=v)
    pog.escribir("prueba_palabras_unicas.csv", filas)
    _, cl = medir("Voynich B", cargar("Voynich B"), SEED)
    pog.escribir("prueba_palabras_unicas_lista.csv", [{"palabra": w, "clase": k} for w, k in sorted(cl.items())])
    for f in filas:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})
    print("máximos de los textos reales", m, "propias, final entre en medio", round(r, 2))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
