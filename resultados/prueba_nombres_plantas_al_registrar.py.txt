"""Prueba 101: ¿SON NOMBRES DE PLANTAS LAS ETIQUETAS DE LA FARMACIA? (PREDICCIÓN SELLADA)

La prueba 6 vio que las etiquetas de la farmacia no salen en el texto de su página más que en el de otra, y que la primera palabra
de cada página del herbario es casi siempre única, como lo sería el nombre de la planta. Si las dos cosas fueran nombres, deberían
coincidir. Tres preguntas:
  1. MISMA PLANTA. Correspondencias publicadas entre un fragmento de la farmacia y una planta del herbario (recuento de la
     farmacia; R. Zandbergen, Th. Petersen y J. Stolfi). ¿Se parece alguna etiqueta de la fila del fragmento a la primera palabra de la
     página del herbario que dibuja esa planta? Medida: parecido (1 - distancia de edición / longitud) de la mejor etiqueta, media de
     todas. Azar: cambiar las páginas del herbario entre correspondencias de la misma lengua de Currier.
     Secundaria: con cualquier palabra de esa página en vez de la primera.
  2. HERBARIO. ¿Coinciden las primeras palabras de las páginas del herbario (sin la «gallow» inicial) con alguna etiqueta de la
     farmacia, igual o a un signo? Azar a: otra palabra de la misma página con la misma longitud. Azar b: en vez de las etiquetas,
     palabras del texto de la farmacia con las mismas longitudes. Cuenta la mayor de las dos p.
  3. SU PÁGINA. ¿Coinciden las primeras palabras de los párrafos de la farmacia con una etiqueta de la misma página más que con
     las de otra?
Las etiquetas de cada fila se toman de ZL3b; si en una página el número de filas con etiquetas no es el de filas de fragmentos, se
usan todas las de la página. Las correspondencias sin etiqueta no entran.

Control positivo: en una parte de los casos (del 10 al 50 %) se escribe la etiqueta, con un signo cambiado la mitad de las veces,
en el lugar del nombre; se mide cuántas veces lo detecta cada pregunta.

Fases: calibrar (potencia y predicción; no enseña ningún resultado) y comprobar.
Uso:  python3 -I analisis/prueba_nombres_plantas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import json
import random
import re
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_orden_generador as pog  # noqa: E402
import recuento_farmacia as rf  # noqa: E402

h3 = pog.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261301
PRED = RES / "prueba_nombres_plantas_prediccion.json"
COPIA = RES / "prueba_nombres_plantas_al_registrar.py.txt"
PERM = 5000
PERM_POT, SIMS = 400, 200
PARTES = [0.0, 0.1, 0.2, 0.3, 0.5]
ALFA = 0.05 / 3
GALLOWS = "ktpf"
PROCESOS = 6


def cargar():
    """Texto por página y etiquetas por página y fila (bloques de etiquetas seguidas, sin párrafo en medio)."""
    meta, texto, inicio, etiq, previo = {}, collections.defaultdict(list), collections.defaultdict(list), {}, {}
    for raw in (ROOT / "datos/raw/ZL3b-n.txt").read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<f(\w+)>\s+<!(.*)>", raw)
        if m:
            meta[m[1]] = dict(re.findall(r"\$(\w)=(\w+)", m[2]))
            continue
        m = re.match(r"^<f(\w+)\.(\d+),(.)(\w)(\w)>\s+(.*)$", raw)
        if not m:
            continue
        p, tipo, txt = m[1], m[4] + m[5], m[6]
        pal = h3.limpiar_eva(txt)
        if tipo in ("Lf", "Lc"):
            if previo.get(p) != "L":
                etiq.setdefault(p, []).append([])
            if tipo == "Lf" and pal:
                etiq[p][-1].append("".join(pal))
            previo[p] = "L"
        elif tipo[0] == "P":
            previo[p] = "P"
            if "<%>" in txt and pal:
                inicio[p].append(pal[0])
            texto[p] += pal
    return meta, texto, inicio, {p: [f for f in ff if f] for p, ff in etiq.items()}


META, TEXTO, INICIO, ETIQ = cargar()


def sin_gallow(w):
    return w[1:] if len(w) > 3 and w[0] in GALLOWS else w


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


_P = {}


def parecido(a, b):
    k = (a, b)
    if k not in _P:
        _P[k] = 1 - lev(a, b) / max(len(a), len(b))
    return _P[k]


def coincide(w, conj):
    """Igual o a un signo de alguna palabra del conjunto (palabras de tres signos o más)."""
    return len(w) >= 3 and any(w == v or h3.dist1(w, v) for v in conj)


def retocar(w, rs):
    if rs.random() < 0.5:
        i = rs.randrange(len(w))
        w = w[:i] + rs.choice("oadyelrsnch") + w[i + 1:]
    return w


# ------------------------------------------------------------------------------------------------ pregunta 1
def correspondencias():
    out = []
    with (RES / "recuento_farmacia_correspondencias.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            p, h = r["farmacia"], r["herbario"]
            filas = ETIQ.get(p, [])
            por_fila = len(filas) == len(rf.FILAS[p])
            cand = filas[int(r["fila"]) - 1] if por_fila else [w for f in filas for w in f]
            if cand and TEXTO.get(h) and "2.ª" not in r["grado"]:
                out.append({"item": r["item"], "farmacia": p, "herbario": h, "grado": r["grado"], "lengua": META[h].get("L"),
                            "por_fila": por_fila, "etiquetas": cand})
    return out


def valor1(cs, dest, primera, todas):
    s = 0.0
    for c, h in zip(cs, dest):
        palabras = {sin_gallow(w) for w in TEXTO[h]} if todas else {primera[h]}
        s += max(parecido(e, w) for e in c["etiquetas"] for w in palabras)
    return s / len(cs)


def pregunta1(cs, primera, rs, veces, todas=False):
    dest = [c["herbario"] for c in cs]
    v = valor1(cs, dest, primera, todas)
    gr = collections.defaultdict(list)
    for i, c in enumerate(cs):
        gr[c["lengua"]].append(i)
    n = s = 0
    for _ in range(veces):
        d = list(dest)
        for ii in gr.values():
            for i, j in zip(ii, rs.sample(ii, len(ii))):
                d[i] = dest[j]
        x = valor1(cs, d, primera, todas)
        n += x >= v - 1e-12
        s += x
    return v, s / veces, (n + 1) / (veces + 1)


# ------------------------------------------------------------------------------------------------ pregunta 2
def herbario():
    return [p for p, m in META.items() if m.get("I") == "H" and len(TEXTO.get(p, [])) >= 20]


def pregunta2(pags, primera, etiquetas, rs, veces):
    conj = sorted(set(etiquetas))
    memo = {}

    def en_etq(w):
        if w not in memo:
            memo[w] = coincide(w, conj)
        return memo[w]
    v = sum(en_etq(primera[p]) for p in pags)
    otras = {}
    for p in pags:
        c = [w for w in TEXTO[p][1:] if len(w) == len(primera[p])] or [w for w in TEXTO[p][1:] if abs(len(w) - len(primera[p])) <= 1]
        otras[p] = c or TEXTO[p][1:]
    na = [sum(en_etq(rs.choice(otras[p])) for p in pags) for _ in range(veces)]
    largo = collections.defaultdict(list)
    for w in sorted({w for p, m in META.items() if m.get("I") == "P" for w in TEXTO.get(p, [])} - set(conj)):
        largo[min(len(w), 9)].append(w)
    toca = {w: [p for p in pags if coincide(primera[p], [w])] for ws in largo.values() for w in ws}
    nb = []
    for _ in range(veces):
        tocadas = set()
        for e in conj:
            if largo[min(len(e), 9)]:
                tocadas.update(toca[rs.choice(largo[min(len(e), 9)])])
        nb.append(len(tocadas))
    pa, pb = ((sum(x >= v for x in n) + 1) / (veces + 1) for n in (na, nb))
    return v / len(pags), sum(na) / veces / len(pags), sum(nb) / veces / len(pags), pa, pb


# ------------------------------------------------------------------------------------------------ pregunta 3
def farmacia():
    return [p for p in ETIQ if INICIO.get(p) and any(ETIQ[p])]


def pregunta3(pags, ini, rs, veces):
    M = {(p, q): sum(coincide(sin_gallow(w), [e for f in ETIQ[q] for e in f]) for w in ini[p]) for p in pags for q in pags}
    tot = sum(len(ini[p]) for p in pags)
    v = sum(M[(p, p)] for p in pags)
    nul = []
    for _ in range(veces):
        q = rs.sample(pags, len(pags))
        nul.append(sum(M[x] for x in zip(pags, q)))
    return v / tot, sum(nul) / veces / tot, (sum(x >= v for x in nul) + 1) / (veces + 1), tot


# ------------------------------------------------------------------------------------------------ potencia
def potencia(a):
    f, bloque = a
    rs = random.Random(SEED + int(1000 * f) + 7 * bloque)
    cs, hb, fa = correspondencias(), herbario(), farmacia()
    todas = [e for ff in ETIQ.values() for x in ff for e in x]
    n = [0, 0, 0]
    base = {p: sin_gallow(TEXTO[p][0]) for p in TEXTO if TEXTO[p]}
    pool = [sin_gallow(rs.choice(TEXTO[p][1:])) for p in hb for _ in range(3)]
    for _ in range(SIMS // 5):
        # punto de partida sin relación: primeras palabras repartidas al azar entre páginas; nunca se mira el dato real
        ll = sorted(base)
        pr = dict(zip(ll, rs.sample([base[p] for p in ll], len(ll))))
        for c in cs:
            if rs.random() < f:
                pr[c["herbario"]] = retocar(rs.choice(c["etiquetas"]), rs)
        n[0] += pregunta1(cs, pr, rs, PERM_POT)[2] < ALFA
        p2 = {p: retocar(rs.choice(todas), rs) if rs.random() < f else rs.choice(pool) for p in hb}
        n[1] += max(pregunta2(hb, p2, todas, rs, PERM_POT)[3:]) < ALFA
        ini = {p: [retocar(rs.choice([e for x in ETIQ[p] for e in x]), rs) if rs.random() < f else rs.choice(TEXTO[p])
                   for _ in INICIO[p]] for p in fa}
        n[2] += pregunta3(fa, ini, rs, PERM_POT)[2] < ALFA
    return f, n, SIMS // 5


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    with ProcessPoolExecutor(PROCESOS) as ex:
        r = list(ex.map(potencia, [(f, b) for f in PARTES for b in range(5)]))
    pot = []
    for f in PARTES:
        nn = [x for x in r if x[0] == f]
        tot = sum(x[2] for x in nn)
        pot.append({"parte_con_nombre": f, "simulaciones": tot, "misma planta": sum(x[1][0] for x in nn) / tot,
                    "herbario": sum(x[1][1] for x in nn) / tot, "su página": sum(x[1][2] for x in nn) / tot})
    pog.escribir("prueba_nombres_plantas_potencia.csv", pot)
    cs = correspondencias()
    minimo = {q: next((x["parte_con_nombre"] for x in pot if x["parte_con_nombre"] and x[q] >= 0.8), None)
              for q in ("misma planta", "herbario", "su página")}
    doc = {"prueba": 101, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__),
           "correspondencias": len(cs), "con_etiquetas_de_su_fila": sum(c["por_fila"] for c in cs), "paginas_herbario": len(herbario()),
           "paginas_farmacia": len(farmacia()), "potencia": pot, "parte_minima_detectable_80": minimo,
           "lo_ya_visto": "Prueba 6: las etiquetas de la farmacia salen en el texto de su página tanto como en el de otra (5,7 % frente a "
                          "4,7 %); la primera palabra de cada página del herbario es única el 55 % de las veces. Recuento de la farmacia: "
                          "las correspondencias, sin mirar sus etiquetas. Al preparar esta prueba se han visto en pantalla unas 20 "
                          "etiquetas, no comparadas con nada.",
           "regla": "Hay relación en una pregunta si p < 0,0167 (tres preguntas). Sin ella, se descarta solo la parte de nombres que se "
                    "detecta el 80 % de las veces.",
           "prediccion": ["1. Misma planta: sin relación.", "2. Herbario: sin relación.", "3. Su página: sin relación."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print(json.dumps({k: doc[k] for k in ("correspondencias", "con_etiquetas_de_su_fila", "paginas_herbario", "paginas_farmacia", "potencia",
                                          "parte_minima_detectable_80", "segundos")}, ensure_ascii=False, indent=1))


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    rs = random.Random(SEED)
    cs = correspondencias()
    primera = {p: sin_gallow(w[0]) for p, w in TEXTO.items() if w}
    filas = []
    for nombre, sel, todas in (("1. misma planta", cs, False),
                               ("1 (secundaria). cualquier palabra de la página", cs, True),
                               ("1 (secundaria). solo «misma planta»", [c for c in cs if c["grado"] == "misma planta"], False)):
        v, m, p = pregunta1(sel, primera, rs, PERM, todas)
        filas.append({"pregunta": nombre, "casos": len(sel), "valor": v, "azar": m, "p": p})
    v, a, b, pa, pb = pregunta2(herbario(), primera, [e for f in ETIQ.values() for x in f for e in x], rs, PERM)
    filas.append({"pregunta": "2. herbario", "casos": len(herbario()), "valor": v, "azar": a, "azar_b": b, "p": max(pa, pb), "p_a": pa, "p_b": pb})
    v, m, p, tot = pregunta3(farmacia(), INICIO, rs, PERM)
    filas.append({"pregunta": "3. su página", "casos": tot, "valor": v, "azar": m, "p": p})
    for f in filas:
        f["hay_relacion"] = f["p"] < ALFA if "secundaria" not in f["pregunta"] else ""
        print({k: (round(x, 4) if isinstance(x, float) else x) for k, x in f.items()})
    pog.escribir("prueba_nombres_plantas.csv", filas)
    det = []
    for c in cs:
        e = max(c["etiquetas"], key=lambda e: (parecido(e, primera[c["herbario"]]), e))
        det.append({"item": c["item"], "farmacia": c["farmacia"], "herbario": c["herbario"], "grado": c["grado"], "etiquetas_de_su_fila": c["por_fila"],
                    "mejor_etiqueta": e, "primera_palabra": TEXTO[c["herbario"]][0], "parecido": parecido(e, primera[c["herbario"]])})
    pog.escribir("prueba_nombres_plantas_correspondencias.csv", det)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
