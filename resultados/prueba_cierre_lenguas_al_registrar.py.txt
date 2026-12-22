"""Prueba 109: EN TEXTOS REALES, ¿LA ÚLTIMA PALABRA DEL PÁRRAFO TAMBIÉN ES MÁS RARA Y MÁS LARGA? (PREDICCIÓN SELLADA)

La 108 vio que en el Voynich la palabra que cierra el párrafo es más rara (22 % de únicas frente a 9 % en medio) y más larga (5,7 letras frente a 5,2) que las de en medio
de la línea. En una lengua eso es de esperar: las frases no suelen acabar en «de», «la» o «que». Aquí se mide si pasa, y cuánto, en catorce textos reales que conservan
sus párrafos, y si pasa en los dos escribas sin mensaje de las pruebas 78 y 105.
Cada texto: hasta 25.000 palabras en párrafos de quince o más, cortados en líneas como las del Voynich y en páginas de 30 líneas. Un trozo solo vale como párrafo si acaba
en signo de cierre (así se quitan los cortes de página de las ediciones); en los textos sin puntuación, cada línea del archivo es un párrafo.
Medida, como en la 108: última palabra de los cierres cortos (menos del 85 % del ancho de la página) frente a las que ocupan el mismo sitio en líneas de su página que siguen.
  RARA    parte de palabras que salen una sola vez en la muestra, cierres menos en medio;
  LARGA   largo medio, cierres menos en medio, en desviaciones de las de en medio.
Nulo: sortear, para cada cierre, una palabra de en medio de su sitio y página. Una cola, p < 0,01 en cada medida.
Controles: negativo, los mismos textos con el párrafo acabado en un punto cualquiera (la última palabra se cambia por una de en medio de su página);
positivo, lo mismo, cambiando una parte de los cierres por palabras únicas del texto. Los textos con menos de 80 cierres (Ackermann y Curial) no tienen
potencia bastante: se dan, pero no cuentan.

Uso:  python3 -I analisis/prueba_cierre_lenguas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import random
import re
import shutil
import statistics
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_completo as esc  # noqa: E402

pog = esc.pog
ROOT = Path(sys.argv[1]).resolve()
RES, DAT = ROOT / "resultados", ROOT / "datos"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261309
PRED = RES / "prueba_cierre_lenguas_prediccion.json"
COPIA = RES / "prueba_cierre_lenguas_al_registrar.py.txt"
VECES, CORTA, MIN, N, PAG, MIN_CIERRES = 5000, 0.85, 15, 25000, 30, 80
R, D = DAT / "referencia", DAT / "derivados"
TEXTOS = [("Latín (César)", R / "pg218_latin_caesar.txt", "GALLIA est", "bloques"), ("Latín (Descartes)", R / "pg23306_latin_descartes.txt", "SAPIENTISSIMIS", "bloques"),
          ("Latín (Plinio, árboles)", DAT / "raw/naibbe/repo/input/examples/nathist_book16.txt", "", "bloques"),
          ("Español (Quijote)", R / "pg2000_es_quijote.txt", "En un lugar de la Mancha", "bloques"), ("Italiano (Manzoni)", R / "pg45334_it_promessi_sposi.txt", "Quel ramo del", "bloques"),
          ("Alemán (Fontane)", R / "pg5323_de_effi_briest.txt", "In Front des", "bloques"), ("Inglés (Austen)", R / "pg1342_en_austen.txt", "It is a truth", "bloques"),
          ("Alemán temprano (Ackermann)", D / "ackermann_texto.txt", "", "bloques"), ("Italiano antiguo (Boccaccio)", D / "boccaccio_texto.txt", "", "bloques"),
          ("Catalán (Muntaner)", D / "muntaner_texto.txt", "", "líneas"), ("Catalán (Curial e Güelfa)", D / "curial_texto.txt", "", "líneas"),
          ("Hebreo (Albo)", D / "albo_ikkarim_texto.txt", "", "sin puntuación"), ("Hebreo (Nissim de Gerona)", D / "ran_derashot_texto.txt", "", "sin puntuación"),
          ("Árabe (Ibn al-Baytar, plantas)", R / "openiti_ar_ibnbaytar_jami.txt", "#META#Header#End#", "entradas")]
ESCRIBAS = {"escriba de la 78": {}, "escriba afinado de la 105": None}


def palabras(t):
    t = unicodedata.normalize("NFD", t.lower().replace("ß", "ss"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return [w for w in re.findall(r"[^\W\d_]+", t)]


def parrafos(f, desde, modo):
    t = f.read_text(encoding="utf-8", errors="replace").replace("\r", "")
    if "*** START" in t[:30000]:
        t = t[t.find("\n", t.find("*** START")) + 1:]
        t = t[:t.find("*** END")] if "*** END" in t else t
    if desde:
        t = t[t.index(desde):]
    if modo == "entradas":                  # diccionario de plantas: cada artículo empieza con «|»
        t = re.sub(r"PageV\d+P\d+|ms\d+|~~|#+", " ", t)
        trozos = t.split("|")
    else:
        trozos = re.split(r"\n\s*\n", t) if modo == "bloques" else t.split("\n")
    for x in trozos:
        x = x.strip()
        if modo in ("bloques", "líneas"):
            x = re.sub(r"\[[^\]]*\]", " ", x).rstrip(" »\"”’')]_—-")
            if x[-1:] not in tuple(".!?"):
                continue
        ws = palabras(x)
        if len(ws) >= MIN:
            yield ws


def en_lineas(ps, rs):
    """Párrafos cortados en líneas con los largos del Voynich B y páginas de PAG líneas."""
    out = []
    for ws in ps:
        i, ls = 0, []
        while i < len(ws):
            k = rs.choice(pog.h3.LARGOS_B)
            ls.append(ws[i:i + k])
            i += k
        out += [((len(out) + j) // PAG, j == 0, j == len(ls) - 1, L) for j, L in enumerate(ls)]
    return out


def cargar(nom):
    """Lista de (página, empieza párrafo, acaba párrafo, palabras)."""
    rs = random.Random(f"{SEED} {nom}")
    if nom.startswith("Voynich"):
        return [(m["folio"], m["ini"], m["fin"], L) for m, L in pog.pcl.todas if m.get("L") == nom[-1] and L]
    if nom in ESCRIBAS:
        m = ESCRIBAS[nom]
        if m is None:
            m = json.loads((RES / "prueba_generador_afinado_prediccion.json").read_text(encoding="utf-8"))["elegido"]
        its = esc.generar(esc.pgi.NUEVOS[0], m, SEED, 23000)
        return [(pg[0], pg[1], pg[2], L) for pg, L in its]
    f = next(t for t in TEXTOS if t[0] == nom)
    ps, n = [], 0
    for ws in parrafos(*f[1:]):
        ps.append(ws)
        n += len(ws)
        if n >= N:
            break
    return en_lineas(ps, rs)


def cierres(ls):
    pag, out = collections.OrderedDict(), []
    for p, i, f, L in ls:
        pag.setdefault(p, []).append((i, f, L))
    for x in pag.values():
        sigue = [L for i, f, L in x if not f and not i and len(L) >= 3]
        if len(sigue) < 4:
            continue
        med = statistics.median(sum(map(len, L)) + len(L) - 1 for L in sigue)
        for i, f, L in x:
            k = len(L) - 1
            if f and not i and sum(map(len, L)) + len(L) - 1 < CORTA * med:
                m = [y[k] for y in sigue if k < len(y) - 1]
                if len(m) >= 3:
                    out.append((L[-1], m))
    return out


def medir(cc, frec, rng, veces=VECES):
    ws = [c[0] for c in cc]
    u, la = lambda w: float(frec[w] == 1), len                               # noqa: E731
    todas = [len(w) for c in cc for w in c[1]]
    out = {"cierres": len(cc)}
    for nom, f in (("rara", u), ("larga", la)):
        e = [np.array([f(w) for w in c[1]], float) for c in cc]
        v = statistics.mean(map(f, ws))
        nul = np.mean([x[rng.integers(len(x), size=veces)] for x in e], 0)
        m = float(np.mean([x.mean() for x in e]))
        out.update({f"{nom}: cierres": v, f"{nom}: en medio": m, f"p {nom}": float((1 + (nul >= v - 1e-12).sum()) / (1 + veces))})
    out["veces_mas_raras"] = out["rara: cierres"] / max(out["rara: en medio"], 1e-9)
    out["diferencia_de_largo"] = (out["larga: cierres"] - out["larga: en medio"]) / statistics.pstdev(todas)
    for nom, f in (("primera letra", lambda w: w[0]), ("última letra", lambda w: w[-1])):    # solo para describir: información que separa cierres y en medio
        e = collections.Counter()
        for _, m in cc:
            for w in m:
                e[f(w)] += 1 / len(m)
        g = lambda s: sum(n * np.log2(n / max(e[x], .5)) for x, n in collections.Counter(map(f, s)).items()) / len(s)   # noqa: E731
        nul = [g([m[rng.integers(len(m))] for _, m in cc]) for _ in range(300)]
        out[f"bits {nom}"] = float(g(ws) - np.mean(nul))
        out[f"p {nom}"] = float((1 + sum(x >= g(ws) for x in nul)) / 301)
    return out


def control(a):
    nom, reps = a
    ls = cargar(nom)
    frec = collections.Counter(w for x in ls for w in x[3])
    unicas, cc = sorted(w for w, n in frec.items() if n == 1), cierres(ls)
    rng, out = np.random.default_rng([SEED, len(nom), len(cc)]), []
    for parte in (0.0, .1, .2, .3):
        si = collections.Counter()
        for _ in range(reps):
            c2 = [(unicas[rng.integers(len(unicas))] if rng.random() < parte else m[rng.integers(len(m))], m) for _, m in cc]
            ws = [w for w, _ in c2]
            for k, f in (("rara", lambda w: float(frec[w] == 1)), ("larga", len)):
                e = [np.array([f(w) for w in m], float) for _, m in cc]
                n = np.mean([x[rng.integers(len(x), size=300)] for x in e], 0)
                si[k] += (1 + (n >= statistics.mean(map(f, ws)) - 1e-12).sum()) / 301 < .01
        out.append({"texto": nom, "palabras": sum(frec.values()), "parrafos": sum(x[2] for x in ls), "cierres": len(cc), "plantadas": parte, "detecta_rara": si["rara"] / reps, "detecta_larga": si["larga"] / reps})
    return out


NOMBRES = [t[0] for t in TEXTOS] + list(ESCRIBAS)


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    with ProcessPoolExecutor(8) as ex:
        filas = [f for ff in ex.map(control, [(n, 100) for n in NOMBRES]) for f in ff]
    for f in filas:
        print(f)
    if "--piloto" in sys.argv:
        for t in TEXTOS:
            p = list(parrafos(*t[1:]))
            print(t[0], len(p), statistics.median(map(len, p)), " ".join(p[1][:8]))
        return
    pog.escribir("prueba_cierre_lenguas_calibracion.csv", filas)
    doc = {"prueba": 109, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__), "motor_sha256": pog.sha(esc.__file__),
           "potencia": filas,
           "lo_ya_visto": "Prueba 108: en el Voynich, únicas en todo el libro, 22,0 % de los cierres de las estrellas y 8,7 % en medio (22,4 y 7,6 en el resto del B; 30,1 y 12,2 en el A); "
                          "largo 5,7 y 5,2 en las estrellas. En los textos reales y en los escribas no se han mirado los finales de párrafo.",
           "regla": "Un texto tiene el rasgo si p < 0,01. El Voynich queda dentro de los textos reales si su valor cae entre el menor y el mayor de los que cuentan (doce, con 80 cierres o más).",
           "prediccion": ["En al menos nueve de los doce textos reales que cuentan la palabra final del párrafo es más rara que las de en medio.",
                          "En al menos nueve de los doce es más larga.",
                          "Ninguno de los dos escribas sin mensaje tiene los dos rasgos.",
                          "El Voynich B queda dentro de los textos reales en las dos cosas: veces más raras y diferencia de largo."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def final(a):
    k, nom = a
    ls = cargar(nom)
    frec = collections.Counter(w for x in ls for w in x[3])
    tipo = "Voynich" if nom.startswith("Voynich") else "escriba sin mensaje" if nom in ESCRIBAS else "texto real"
    return {"tipo": tipo, "texto": nom, "palabras": sum(frec.values()), "parrafos": sum(bool(x[2]) for x in ls), **medir(cierres(ls), frec, np.random.default_rng([SEED, 9, k]))}


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    assert pog.sha(esc.__file__) == doc["motor_sha256"], "cambió el generador"
    with ProcessPoolExecutor(8) as ex:
        filas = list(ex.map(final, enumerate(["Voynich B", "Voynich A"] + NOMBRES)))
    pog.escribir("prueba_cierre_lenguas.csv", filas)
    T, S, B = [f for f in filas if f["tipo"] == "texto real" and f["cierres"] >= MIN_CIERRES], [f for f in filas if f["tipo"] == "escriba sin mensaje"], filas[0]
    r, la = sum(f["p rara"] < .01 for f in T), sum(f["p larga"] < .01 for f in T)
    dentro = {k: (min(f[k] for f in T), B[k], max(f[k] for f in T)) for k in ("veces_mas_raras", "diferencia_de_largo")}
    res = [{"prediccion": 1, "dato": f"textos reales con final más raro, de {len(T)}", "valor": r, "se_cumple": r >= 9}, {"prediccion": 2, "dato": f"textos reales con final más largo, de {len(T)}", "valor": la, "se_cumple": la >= 9},
           {"prediccion": 3, "dato": "escribas con los dos rasgos, de 2", "valor": (x := sum(f["p rara"] < .01 and f["p larga"] < .01 for f in S)), "se_cumple": x == 0},
           {"prediccion": 4, "dato": "Voynich B dentro de los textos reales: " + "; ".join(f"{k} {a:.2f} a {c:.2f}, B {b:.2f}" for k, (a, b, c) in dentro.items()),
            "valor": sum(a <= b <= c for a, b, c in dentro.values()), "se_cumple": all(a <= b <= c for a, b, c in dentro.values())}]
    pog.escribir("prueba_cierre_lenguas_resumen.csv", res)
    for f in filas + res:
        print({k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
