"""Prueba 103: ¿POR QUÉ EN EL VOYNICH LAS PALABRAS LARGAS VAN CON LARGAS? (PREDICCIÓN SELLADA)

La 102 vio, después de mirar los datos, que en el Voynich B las longitudes de dos palabras vecinas se parecen (+0,08), al revés que
en casi todas las lenguas medidas. El signo ya estaba publicado: Gaskell y Bowern (2022), que citan a Matlach y otros (2022), con el
índice de Moran sobre el texto seguido; lo ven como un rasgo común en el galimatías y raro en las lenguas. Esa cuenta no separa tres causas:
  PÁGINA   unas páginas tienen palabras más largas que otras;
  LÍNEA    dentro de la página, unas líneas tienen palabras más largas que otras;
  VECINAS  dentro de la línea, una palabra larga atrae a otra larga a su lado.

Medida: correlación entre las longitudes de dos palabras seguidas de la misma línea, sin la primera ni la última y sin parejas casi
iguales (a una letra o menos), MENOS la media de barajar las palabras:
  bloque         dentro de unas 1.000 palabras: queda página + línea + vecinas;
  página         dentro de la página: queda línea + vecinas;
  línea          dentro de la línea, con la longitud descontada de su sitio en la línea, del número de palabras de la línea y de si
                 abre párrafo: quedan las vecinas;
  línea y letras lo mismo, descontando además la primera y la última letra de cada palabra (las letras de contacto).
Cada valor lleva su p de permutación (parte de los barajados que llega al real; una cola, positiva).

Clasificación (alfa 0,01): VECINAS si pasa el nivel de línea; si no, LÍNEA si pasa el de página; si no, PÁGINA si pasa el de bloque;
si no, NADA. Controles: textos del escriba sin mensaje (pruebas 78 y 97) donde se planta una sola causa, cambiando palabras de sitio
hasta que la correlación sube unas 0,08; y sin plantar nada. Referencias: 26 textos reales, seis de ellos también sin vocales y con las palabras de una a
tres letras pegadas a la siguiente (como hacen el hebreo y el árabe con sus partículas), los generadores y el galimatías humano.

Un piloto sin sellar, con los mismos textos, clasificó bien 156 de los 160 controles; los umbrales no se cambiaron después.

Fases: calibrar (controles, referencias y predicción; no lee el orden de las palabras del Voynich) y comprobar.
Uso:  python3 -I analisis/prueba_longitudes_vecinas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import random
import re
import shutil
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_orden_generador as pog  # noqa: E402

pqr, pe, h3, pcl = pog.pqr, pog.pe, pog.h3, pog.pcl
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261303
PRED = RES / "prueba_longitudes_vecinas_prediccion.json"
COPIA = RES / "prueba_longitudes_vecinas_al_registrar.py.txt"
GB = ROOT / "datos/raw/naibbe/repo/figure_utils/gaskell_bowern_2022/data/gibberish_transcriptions"
NIVELES = ["bloque", "página", "línea", "línea y letras"]
VECES = 1000                           # Voynich
VECES_CAL = 300                        # calibración
ALFA = 0.01
PLANTADOS = 20
SUBIDA = 0.08
GRANDE, CHICO = 3, 1                   # ventanas de 7.000 palabras: como el Voynich B y como el A
PROCESOS = 10
SEMITICAS = ["Hebreo (Albo)", "Hebreo (Nissim de Gerona)", "Árabe (Ibn Battuta)", "Árabe (Ibn al-Baytar)"]
TRANSFORMAR = ["Italiano antiguo (Dante)", "Italiano antiguo (Boccaccio)", "Occitano (trovadores)", "Catalán (Muntaner)",
               "Catalán (Curial e Güelfa)", "Alemán medio (Nibelungos)"]


# ------------------------------------------------------------------------------------------------ medida
def casi_iguales(voc):
    """Códigos i*V+j de las parejas de palabras iguales o a una letra (cambio, falta o sobra)."""
    V, idx, com = len(voc), {w: i for i, w in enumerate(voc)}, collections.defaultdict(list)
    cod = [i * V + i for i in range(V)]
    for w, i in idx.items():
        for k in range(len(w)):
            com[(k, w[:k], w[k + 1:])].append(i)
            j = idx.get(w[:k] + w[k + 1:])
            if j is not None:
                cod += [i * V + j, j * V + i]
    for g in com.values():
        cod += [a * V + b for a in g for b in g if a != b]
    return np.unique(np.array(cod, dtype=np.int64))


class Texto:
    """Líneas de cinco palabras o más, sin la primera ni la última."""
    def __init__(self, items, largo=len, casi=None):
        it = [(b, pg, L) for b, (pg, L) in zip(pog.bloques(items), items) if len(L) >= 5]
        voc = sorted({w for *_, L in it for w in L[1:-1]})
        idx = {w: i for i, w in enumerate(voc)}
        pag = {}
        fil = [(idx[w], b, pag.setdefault(pg[0], len(pag)), i, min(4, 5 * j // (len(L) - 2)), min(len(L), 14), int(bool(pg[1])))
               for i, (b, pg, L) in enumerate(it) for j, w in enumerate(L[1:-1])]
        a = np.array(fil, dtype=np.int64)
        self.w, self.bloque, self.pagina, self.linea, sitio, nl, abre = a.T
        self.n, self.V, self.casi = len(a), len(voc), casi_iguales(voc) if casi is None else casi
        self.largo = np.array([largo(w) for w in voc], float)[self.w]
        ini = np.array([ord(w[0]) for w in voc])[self.w]
        fin = np.array([ord(w[-1]) for w in voc])[self.w]
        self.res1 = self.descontar(sitio + 5 * abre, nl)
        self.res2 = self.descontar(sitio + 5 * abre, nl, ini, fin)

    def descontar(self, *factores):
        cols = [np.ones(self.n)]
        for f in factores:
            cols += [(f == v).astype(float) for v in np.unique(f)[1:]]
        X = np.column_stack(cols)
        return self.largo - X @ np.linalg.lstsq(X, self.largo, rcond=None)[0]

    def corr(self, w, x, salto=1):
        ok = self.linea[salto:] == self.linea[:-salto]
        c = w[:-salto] * self.V + w[salto:]
        p = np.minimum(np.searchsorted(self.casi, c), len(self.casi) - 1)
        ok &= self.casi[p] != c
        a, b = x[:-salto][ok], x[salto:][ok]
        a, b = a - a.mean(), b - b.mean()
        return float(a @ b / np.sqrt((a @ a) * (b @ b)))

    def nivel(self, nombre, rs, veces, salto=1):
        """(exceso, p, z) de un nivel."""
        g = {"bloque": self.bloque, "página": self.pagina}.get(nombre, self.linea)
        x = {"línea": self.res1, "línea y letras": self.res2}.get(nombre, self.largo)
        base = np.argsort(g, kind="stable")
        real, nul = self.corr(self.w, x, salto), []
        for _ in range(veces):
            o = np.empty(self.n, dtype=np.int64)
            o[base] = np.argsort(g + rs.random(self.n))
            nul.append(self.corr(self.w[o], x[o], salto))
        nul = np.array(nul)
        return real - nul.mean(), (1 + int((nul >= real).sum())) / (veces + 1), (real - nul.mean()) / nul.std()

    def por_linea(self, rs, veces=30):
        """La cuenta del foro: media de las correlaciones de cada línea por separado, y lo mismo con cada línea barajada."""
        cortes = np.flatnonzero(np.diff(self.linea)) + 1

        def media(x):
            v = []
            for s in np.split(x, cortes):
                if len(s) >= 4 and s[:-1].std() > 0 and s[1:].std() > 0:
                    v.append(np.corrcoef(s[:-1], s[1:])[0, 1])
            return float(np.mean(v))
        return media(self.largo), float(np.mean([media(self.largo[np.lexsort((rs.random(self.n), self.linea))]) for _ in range(veces)]))


def medir(items, sem, veces=VECES, largo=len):
    t, rs = Texto(items, largo), np.random.default_rng(sem)
    f = {"palabras": sum(len(L) for _, L in items), "bruta": t.corr(t.w, t.largo)}
    for k in NIVELES:
        f[k], f[f"p {k}"], f[f"z {k}"] = t.nivel(k, rs, veces)
    f["causa"] = clase(f)
    return f


def clase(f):
    return next((c for c, k in (("vecinas", "línea"), ("línea", "página"), ("página", "bloque")) if f[f"p {k}"] < ALFA), "nada")


# ------------------------------------------------------------------------------------------------ textos
def sin_mensaje(k, ventanas):
    """Texto del escriba sin mensaje, de tantas ventanas de 7.000 palabras; cada una es una ejecución con páginas propias."""
    return [(((v, pg[0]),) + tuple(pg[1:]), list(L)) for v in range(ventanas)
            for pg, L in pog.generar("escriba barajado", 5000 + 10 * k + v)[1]]


def plantar(items, causa, sem):
    """Cambia de sitio palabras interiores hasta que la correlación sube SUBIDA. Solo mueve lo que toca a la causa."""
    rs = random.Random(sem)
    sitios = [(b, pg[0], i, j) for i, (b, (pg, L)) in enumerate(zip(pog.bloques(items), items)) if len(L) >= 5 for j in range(1, len(L) - 1)]
    caja = collections.defaultdict(list)
    for b, p, i, j in sitios:
        caja[{"página": b, "línea": (p,), "vecinas": (p, i)}[causa]].append((p, i, j))
    cajas = [c for c in caja.values() if len(c) >= 3]
    pesos = [len(c) for c in cajas]
    grupo = (lambda s: s[0]) if causa == "página" else (lambda s: s[1])
    tira = {}                          # cada página o línea, al azar, de palabras largas (+1) o cortas (-1)

    def L(s):
        return len(items[s[1]][1][s[2]])

    def lado(s):
        fila = items[s[1]][1]
        return sum(len(fila[j]) - 5 for j in (s[2] - 1, s[2] + 1) if 1 <= j < len(fila) - 1)
    ini = Texto(items)
    r0, n = ini.corr(ini.w, ini.largo), 0
    while n < 400:
        for _ in range(len(sitios) // 100):
            x, y = rs.sample(rs.choices(cajas, pesos)[0], 2)
            if causa == "vecinas":
                if abs(x[2] - y[2]) < 2:
                    continue
                gana = (L(y) - L(x)) * (lado(x) - lado(y))
            else:
                gx, gy = (tira.setdefault(grupo(s), rs.choice((-1, 1))) for s in (x, y))
                gana = (L(y) - L(x)) * (gx - gy)
            if gana > 0:
                a, b = items[x[1]][1], items[y[1]][1]
                a[x[2]], b[y[2]] = b[y[2]], a[x[2]]
        t, n = Texto(items, casi=ini.casi), n + 1      # las mismas palabras: el vocabulario no cambia
        if t.corr(t.w, t.largo) - r0 >= SUBIDA:
            break
    return items


def lengua(nombre, forma=""):
    reales = {n: (f, d) for n, f, d in pe.REALES}
    h3.rs = random.Random(SEED + [n for n, *_ in pe.REALES].index(nombre))
    pal = h3.leer_texto(*reales[nombre])
    if forma == "sin vocales":
        pal = [x for x in ("".join(c for c in w if c not in "aeiouyàèéíòóúáìùâêîôûäöüïë") for w in pal) if x]
    if forma == "partículas pegadas":
        out, pre = [], ""
        for w in pal:
            if len(w) <= 3 and len(pre) < 4:
                pre += w
            else:
                out.append(pre + w)
                pre = ""
        pal = out
    return pqr.recortar(pqr.con_paginas(h3.en_lineas(pal[:GRANDE * pog.W + 500])), GRANDE * pog.W)


def galimatias():
    argv, sys.argv = sys.argv, [sys.argv[0], str(ROOT)]
    import prueba_galimatias_humano as pgh
    sys.argv = argv
    return [(((f.stem, pg[0]),) + tuple(pg[1:]), L) for f in sorted(GB.iterdir()) if f.is_file() for pg, L in pgh.leer(f)]


def tarea(a):
    tipo, x, k = a
    if tipo == "control":
        causa, v = x
        its = sin_mensaje(k + 100 * v, v)
        if causa != "nada":
            its = plantar(its, causa, SEED + 7 * k + v)
        return {"tipo": f"plantado: {causa}", "texto": f"{v * pog.W} palabras #{k + 1}", **medir(its, SEED + 13 * k + v, VECES_CAL)}
    if tipo == "lengua":
        its, nom = lengua(*x), x[0] + (f", {x[1]}" if x[1] else "")
        tt = Texto(its)
        r, b = tt.por_linea(np.random.default_rng(SEED + k))
        return {"tipo": "transformada" if x[1] else "lengua", "texto": nom, **medir(its, SEED + 100 + k, VECES_CAL), "foro": r, "foro barajado": b}
    if tipo == "galimatías":
        return {"tipo": tipo, "texto": "38 textos juntos (mismo bloque, varias manos)", **medir(galimatias(), SEED + 300, VECES_CAL)}
    its = [(((v, pg[0]),) + tuple(pg[1:]), L) for v in range(GRANDE) for pg, L in pog.generar(x, 3000 + 10 * k + v)[1]]
    return {"tipo": "generador", "texto": x, **medir(its, SEED + 400 + k, VECES_CAL)}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t0 = time.time()
    T = [("control", (c, v), k) for v in (GRANDE, CHICO) for c in ("nada", "página", "línea", "vecinas") for k in range(PLANTADOS)]
    T += [("lengua", (n, ""), k) for k, (n, *_) in enumerate(pe.REALES)]
    T += [("lengua", (n, f), 50 + 10 * j + k) for j, f in enumerate(("sin vocales", "partículas pegadas")) for k, n in enumerate(TRANSFORMAR)]
    T += [("generador", g, k) for k, g in enumerate(pog.GENERADORES)] + [("galimatías", "", 0)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, T))
    pog.escribir("prueba_longitudes_vecinas_calibracion.csv", filas)
    acierto = {}
    for f in filas:
        if f["tipo"].startswith("plantado"):
            d = acierto.setdefault(f"{f['texto'].split(' #')[0]} · {f['tipo'][10:]}", collections.Counter())
            d[f["causa"]] += 1
    L = {f["texto"]: f for f in filas if f["tipo"] == "lengua"}
    otras = {k: max((f[k], n) for n, f in L.items() if n not in SEMITICAS) for k in NIVELES}
    sem = {k: [min(L[n][k] for n in SEMITICAS), max(L[n][k] for n in SEMITICAS)] for k in NIVELES}
    for f in filas:
        if not f["tipo"].startswith("plantado"):
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items() if not k.startswith("z")})
    doc = {"prueba": 103, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__),
           "parametros": {"barajados": VECES, "barajados_calibracion": VECES_CAL, "alfa": ALFA, "textos_por_control": PLANTADOS, "subida_plantada": SUBIDA},
           "controles": {k: dict(v) for k, v in acierto.items()},
           "maximo_de_las_22_lenguas_no_semiticas": otras, "hebreo_y_arabe": sem,
           "particulas_pegadas": {k: [f(x[k] for x in filas if x["texto"].endswith("pegadas")) for f in (min, max)] for k in NIVELES}, **TEXTO_PREDICCION, "segundos": round(time.time() - t0)}
    if "--piloto" not in sys.argv:
        PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        shutil.copy2(__file__, COPIA)
    print(json.dumps({k: doc[k] for k in ("controles", "maximo_de_las_22_lenguas_no_semiticas", "hebreo_y_arabe", "particulas_pegadas", "segundos")},
                     ensure_ascii=False, indent=1))


TEXTO_PREDICCION = {
    "lo_ya_visto": "Voynich B, nivel de bloque: +0,082 (prueba 102, con la primera y última letra iguales al barajar). En todo el B la "
                   "información entre longitudes pasa el barajado de página y sitio (prueba 97). El signo positivo del Voynich entero, publicado "
                   "por Gaskell y Bowern (2022). No se ha mirado: el A, las secciones, el nivel de línea, los espacios dudosos ni otros alfabetos.",
    "regla": "Voynich B entero y Voynich A entero se clasifican como los controles (alfa 0,01). Secciones del B (estrellas, balneológica, "
             "herbario y resto): la relación es general si las cuatro dan positivo en el nivel de página con p < 0,0125. Lengua: el B se sale "
             "de las 22 no semíticas si en el nivel de línea supera el máximo de todas ellas. Se describe además si queda dentro de lo que dan el hebreo, el "
             "árabe y las lenguas con partículas pegadas.",
    "prediccion": ["Voynich B: vecinas (pasa el nivel de línea).",
                   "Voynich A: pasa al menos el nivel de página.",
                   "Las cuatro secciones del B dan positivo en el nivel de página.",
                   "En el nivel de línea, el B supera a las 22 lenguas no semíticas."],
    "refutaria": "Si el B no pasa el nivel de línea, el rasgo es de líneas o páginas enteras y no de palabras vecinas."}


# ------------------------------------------------------------------------------------------------ comprobar
def voynich(fichero="ZL3b-n.txt", dudosos="separan"):
    """[(meta, palabras)] de los párrafos. Con «unen», el espacio dudoso (la coma) no separa palabras."""
    import prueba_transliteraciones as ptr

    def limpiar(t):
        return ptr.limpiar_general(re.sub(r",", "", t) if dudosos == "unen" else t)
    return ptr.lineas_con_meta(ROOT / "datos" / "raw" / fichero, limpiar)


GLIFOS = re.compile(r"c[ktpf]h|[cs]h|i+[nrlm]?|e+|.")


def glifos(w):
    """Longitud en signos trazados: «cth», «ch», «sh», «iin», «ee» cuentan uno."""
    return len(GLIFOS.findall(w))


def tarea_voynich(a):
    nombre, k = a
    base = [(m, L) for m, L in pcl.todas if L]
    fich = {"espacios dudosos unidos": ("ZL3b-n.txt", "unen"), "Takahashi": ("alternativas/IT2a-n.txt", "separan"),
            "Claston v101": ("alternativas/GC2a-n.txt", "separan")}
    lengua_, _, det = nombre.partition(" · ")
    if det in fich:
        base = voynich(*fich[det])
    sec = {"estrellas": "S", "balneológica": "B", "herbario": "H", "farmacia": "P"}
    x = lengua_[-1]
    its = [((m["folio"], m.get("ini"), m.get("fin")), L) for m, L in base if m.get("L") == x and L
           and (det not in sec or m.get("I") == sec[det]) and (det != "resto" or m.get("I") not in ("S", "B", "H"))]
    f = {"texto": nombre, **medir(its, SEED + 500 + k, largo=glifos if det == "en signos trazados" else len)}
    if not det:
        t, rs = Texto(its), np.random.default_rng(SEED + 600 + k)
        f["foro"], f["foro barajado"] = t.por_linea(rs)
        for s in (2, 3):
            f[f"página, a {s} palabras"], f[f"p página, a {s} palabras"], _ = t.nivel("página", rs, VECES, s)
    return f


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    secs = ["estrellas", "balneológica", "herbario", "resto"]
    T = ["Voynich B", "Voynich A"] + [f"Voynich B · {s}" for s in secs] + ["Voynich A · herbario", "Voynich A · farmacia"]
    T += [f"Voynich {x} · {v}" for x in "BA" for v in ("espacios dudosos unidos", "en signos trazados", "Takahashi", "Claston v101")]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea_voynich, [(n, k) for k, n in enumerate(T)]))
    pog.escribir("prueba_longitudes_vecinas.csv", filas)
    F = {f["texto"]: f for f in filas}
    B, A = F["Voynich B"], F["Voynich A"]
    tope = doc["maximo_de_las_22_lenguas_no_semiticas"]["línea"]
    res = [{"prediccion": 1, "dato": "causa en el Voynich B", "valor": B["causa"], "se_cumple": B["causa"] == "vecinas"},
           {"prediccion": 2, "dato": "causa en el Voynich A", "valor": A["causa"], "se_cumple": A["causa"] in ("vecinas", "línea")},
           {"prediccion": 3, "dato": "secciones del B con p < 0,0125 en el nivel de página",
            "valor": sum(F[f"Voynich B · {s}"]["p página"] < 0.0125 for s in secs),
            "se_cumple": all(F[f"Voynich B · {s}"]["p página"] < 0.0125 for s in secs)},
           {"prediccion": 4, "dato": f"B en el nivel de línea frente al máximo de 22 lenguas ({tope[1]})",
            "valor": f"{B['línea']:.3f} frente a {tope[0]:.3f}", "se_cumple": B["línea"] > tope[0]}]
    pog.escribir("prueba_longitudes_vecinas_resumen.csv", res)
    for f in filas + res:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
