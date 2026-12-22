"""Prueba 110: ¿HAY UN ESCRIBA SIN MENSAJE QUE DÉ TANTAS PALABRAS DE UN SOLO USO COMO EL VOYNICH? (PREDICCIÓN SELLADA)

En 10.000 palabras del Voynich, dos de cada tres palabras distintas salen una sola vez; el escriba afinado de la 105 se queda en el 48 %. La prueba 5 ya vio el
problema: si se inventa más, suben las únicas pero las palabras cercanas dejan de parecerse. Aquí se añaden dos gestos (escriba_habito.py): preferir al copiar las palabras que ya son
familiares, y juntar mitades de dos palabras. Se afinan todos los mandos para los 24 rasgos de la 105 más los ocho que entonces se reservaron.
Como esos ocho ya se han visto, el examen de verdad son OCHO RASGOS RESERVADOS NUEVOS, que la búsqueda no mira y que no se han medido en ningún escriba:
  dos_veces (parte de las palabras distintas que salen justo dos veces), crecimiento (palabras distintas en 10.000 entre las de las primeras 5.000), unicas_cerca (parte de
  las únicas a un cambio de una palabra con cinco usos o más), unicas_borde (parte de únicas al final de línea entre la de en medio), concentracion (páginas en que
  salen las palabras de 5 a 20 usos, entre las esperadas al azar), compresion (bits por signo tras comprimir), largo_unicas (letras de más de las únicas frente a las de
  cinco usos o más) y repite_a_dos (palabras iguales a dos sitios, por mil).
Bandas: mínimo y máximo de las tres ventanas del Voynich, ± 2 desviaciones de 40 muestras de páginas del B, como en la 105.
Búsqueda con los cuatro textos de calibrar: criba de 500 ajustes con cinco cuentas rápidas, vecinos de los mejores y medida completa, donde únicas y parecido
entre cercanas pesan el triple; comprobación con seis nuevos y 24 ejecuciones, y quitando cada gesto nuevo.

Uso:  python3 -I analisis/prueba_vocabulario_inventado.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import lzma
import random
import shutil
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_habito as eh  # noqa: E402
import prueba_generador_afinado as p105  # noqa: E402

esc, pog, RES = eh.esc, p105.pog, p105.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261310
PRED = RES / "prueba_vocabulario_inventado_prediccion.json"
COPIA = RES / "prueba_vocabulario_inventado_al_registrar.py.txt"
NUEVOS8 = ["dos_veces", "crecimiento", "unicas_cerca", "unicas_borde", "concentracion", "compresion", "largo_unicas", "repite_a_dos"]
RANGOS = {**p105.RANGOS, "p_retoque": (.1, .9), "p_mut": (0, .7), "p_copia": (.3, .9), "habito": (0, 5), "tope": (2, 30), "mitades": (0, .6)}
ENTEROS = p105.ENTEROS | {"tope"}
CLAVE = ["hapax_pct", "vecinos_razon"]
RAPIDOS = ["vocab", "hapax_pct", "top10_pct", "vecinos_razon", "h2"]
VOCABULARIO = ["p_copia", "ventana", "p_local", "p_retoque", "p_mut", "p_unigrama", "habito", "tope", "mitades"]
CRIBA, MEJORES, VECINAS, FINAL, REPES = 500, 8, 9, 6, 12
NUEVAS, QUITANDO, PROCESOS = 24, 12, 10


def a_un_cambio(w, letras):
    """Todas las formas a un cambio de w (quitar, cambiar o poner una letra)."""
    for i in range(len(w) + 1):
        for x in letras:
            yield w[:i] + x + w[i:]
        if i < len(w):
            yield w[:i] + w[i + 1:]
            for x in letras:
                if x != w[i]:
                    yield w[:i] + x + w[i + 1:]


def nuevos(its, sem):
    pal = [w for _, L in its for w in L]
    c, letras = collections.Counter(pal), sorted(set("".join(pal)))
    uni, com = [w for w, n in c.items() if n == 1], {w for w, n in c.items() if n >= 5}
    borde, medio = [L[-1] for _, L in its if len(L) >= 3], [w for _, L in its for w in L[1:-1]]
    pag = collections.defaultdict(list)
    for pg, L in its:
        pag[pg[0]] += L
    en, tam = collections.Counter(w for ws in pag.values() for w in set(ws)), [len(ws) / len(pal) for ws in pag.values()]
    esp = {n: sum(1 - (1 - t) ** n for t in tam) for n in range(5, 21)}
    r = [en[w] / esp[n] for w, n in c.items() if 5 <= n <= 20]
    t = "\n".join(" ".join(L) for _, L in its)
    cod = {x: chr(33 + i) for i, x in enumerate(letras)}
    b = "".join(cod.get(x, x) for x in t).encode("latin-1")
    pares = [(a, d) for _, L in its for a, d in zip(L, L[2:])]
    u = lambda ws: sum(c[w] == 1 for w in ws) / len(ws)   # noqa: E731
    return {"dos_veces": 100 * sum(n == 2 for n in c.values()) / len(c), "crecimiento": len(c) / len(set(pal[:len(pal) // 2])),
            "unicas_cerca": 100 * sum(any(x in com for x in a_un_cambio(w, letras)) for w in uni) / len(uni), "unicas_borde": u(borde) / max(u(medio), 1e-9),
            "concentracion": statistics.mean(r), "compresion": 8 * len(lzma.compress(b, preset=9)) / len(b),
            "largo_unicas": statistics.mean(map(len, uni)) - statistics.mean(map(len, com)), "repite_a_dos": 1000 * sum(a == d for a, d in pares) / len(pares)}


def tarea(a):
    fase, nombre, mandos, i, textos, con_res = a
    sem = SEED + 100000 * fase + 20 * i
    its = eh.generar(textos[i % len(textos)], mandos, sem)
    f = {"nombre": nombre, "ejecucion": i, "texto": textos[i % len(textos)][0], **esc.medir_24(its, sem), **p105.reservados(its, sem)}
    return {**f, **nuevos(its, sem)} if con_res else f


def rapida(a):
    fase, j, mandos, i, textos = a
    its = eh.generar(textos[i % len(textos)], mandos, SEED + 100000 * fase + 20 * i)
    pal = [w for _, L in its for w in L]
    c, m = collections.Counter(pal), pog.pe.medir(pal, [L for _, L in its])
    return {"j": j, "vocab": len(c), "hapax_pct": 100 * sum(v == 1 for v in c.values()) / len(c), "top10_pct": 100 * sum(v for _, v in c.most_common(10)) / len(pal),
            "vecinos_razon": m["vecinos_razon"], "h2": m["h2"]}


def medir_muestra(a):
    i, its = a
    return nuevos(its, SEED + i)


def sorteo(rs):
    return {k: round(rs.uniform(*v), 0 if k in ENTEROS else 3) for k, v in RANGOS.items()}


def vecina(c, rs, cuantos=5):
    n = dict(c)
    for k in rs.sample(list(RANGOS), cuantos):
        lo, hi = RANGOS[k]
        n[k] = round(min(hi, max(lo, c[k] + rs.gauss(0, .15) * (hi - lo))), 0 if k in ENTEROS else 3)
    return n


def limpio(c):
    return {k: int(v) if k in ENTEROS else v for k, v in c.items()}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t0, rs = time.time(), random.Random(SEED)
    d105 = json.loads(p105.PRED.read_text(encoding="utf-8"))
    B, CAL = {k: tuple(v) for k, v in d105["bandas"].items()}, esc.pgi.CAL
    R32 = list(B)
    with ProcessPoolExecutor(PROCESOS) as ex:
        reales, casos = esc.bandas_extra(p105.SEED)
        M = list(ex.map(medir_muestra, list(enumerate(reales + casos))))
        for r in NUEVOS8:
            s, v = statistics.stdev(m[r] for m in M[3:]), [m[r] for m in M[:3]]
            B[r] = (min(v) - 2 * s, max(v) + 2 * s)
        ref = {"nuevos": sorted(p105.cuenta(m, B, NUEVOS8) for m in M[3:])}
        M32 = list(ex.map(p105.medir_muestra, [(i + 3, c) for i, c in enumerate(casos)]))
        ref["32"] = sorted(p105.cuenta(m, B, R32) for m in M32)
        corte = {k: v[2] for k, v in ref.items()}
        print("Voynich", corte, {k: statistics.mean(v) for k, v in ref.items()}, {r: [round(x, 3) for x in B[r]] for r in NUEVOS8}, round(time.time() - t0), flush=True)

        def cribar(cc, fase, repes):
            """Solo cinco cuentas rápidas: vocabulario, únicas, diez más usadas, parecido entre cercanas y h2."""
            ff = list(ex.map(rapida, [(fase, j, c, i + j % 4 if repes == 1 else i, CAL) for j, c in enumerate(cc) for i in range(repes)], chunksize=3))
            d = collections.defaultdict(list)
            for f in ff:
                d[f["j"]].append(sum(max(0.0, abs(f[r] - (B[r][0] + B[r][1]) / 2) / ((B[r][1] - B[r][0]) / 2) - .8) for r in RAPIDOS))
            o = sorted((statistics.mean(v), j) for j, v in d.items())
            print("criba", fase, [round(x, 2) for x, _ in o[:5]], round(time.time() - t0), flush=True)
            return [cc[j] for _, j in o]

        def evaluar(cc, fase, repes):
            ff = list(ex.map(tarea, [(fase, str(j), c, i, CAL, False) for j, c in enumerate(cc) for i in range(repes)], chunksize=2))
            out = []
            for j, c in enumerate(cc):
                x = [f for f in ff if f["nombre"] == str(j)]
                out.append((statistics.mean(p105.distancia(f, B, R32) + 2 * p105.distancia(f, B, CLAVE) for f in x), statistics.mean(p105.cuenta(f, B, R32) for f in x), c, x))
            out.sort(key=lambda o: o[0])
            print(fase, [(round(d, 2), round(n, 1), round(statistics.mean(f["hapax_pct"] for f in x), 1), round(statistics.mean(f["vecinos_razon"] for f in x), 2)) for d, n, _, x in out[:5]], round(time.time() - t0), flush=True)
            return out
        base = {**d105["elegido"], "habito": 0.0, "tope": 3, "mitades": 0.0}
        mezcla = lambda: limpio({**vecina(base, rs, 4), **{k: v for k, v in sorteo(rs).items() if k in VOCABULARIO}})   # noqa: E731
        q1 = cribar([mezcla() for _ in range(CRIBA)], 1, 1)
        q2 = cribar(q1[:15] + [limpio(vecina(c, rs)) for c in q1[:15] for _ in range(9)], 2, 2)
        r1 = evaluar([base] + q2[:30], 3, 2)
        r2 = evaluar([o[2] for o in r1[:MEJORES]] + [limpio(vecina(o[2], rs)) for o in r1[:MEJORES] for _ in range(VECINAS)], 4, 2)
        r3 = evaluar([o[2] for o in r2[:6]] + [limpio(vecina(o[2], rs, 4)) for o in r2[:6] for _ in range(VECINAS)], 5, 3)
        r4 = evaluar([o[2] for o in r3[:FINAL]], 6, REPES)
    d, n, mejor, x = r4[0]
    fallos = {r: sum(not B[r][0] <= f[r] <= B[r][1] for f in x) for r in R32}
    med = {r: statistics.mean(f[r] for f in x) for r in ("hapax_pct", "vecinos_razon", "vocab")}
    print("elegido", round(d, 2), round(n, 2), mejor, med)
    print("fallos en 12:", {k: v for k, v in fallos.items() if v})
    if "--piloto" in sys.argv:
        return
    pog.escribir("prueba_vocabulario_inventado_calibracion.csv", [{"fase": k, "puesto": j + 1, "distancia": o[0], "dentro_de_32": o[1], "hapax_pct": statistics.mean(f["hapax_pct"] for f in o[3]),
                                                                  "vecinos_razon": statistics.mean(f["vecinos_razon"] for f in o[3]), **o[2]} for k, r in enumerate((r1, r2, r3, r4), 1) for j, o in enumerate(r)])
    doc = {"prueba": 110, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__), "motor_sha256": pog.sha(eh.__file__),
           "motor_base_sha256": pog.sha(esc.__file__), "bandas": B, "referencia_voynich": ref, "corte": corte, "elegido": mejor,
           "calibracion": {"distancia": d, "dentro_de_32": n, "fallos_en_12_ejecuciones": fallos, "medias": med},
           "lo_ya_visto": "Los 32 rasgos de la 105, en el Voynich y en el escriba de entonces (únicas, 47,9 %; banda, 66,4 a 70,6). Prueba 5: con el 90 % de palabras inventadas, 62 % de únicas y sin parecido "
                          "entre cercanas. Antes de esta búsqueda se hicieron dos pruebas de ajuste con los textos de calibrar: en la primera, sin peso especial, la búsqueda dejaba los gestos nuevos a cero y las únicas en el 53 %; en la segunda se vio que hay ajustes con las dos cosas cerca de su banda. Los ocho rasgos nuevos se han medido en el Voynich para hacer las bandas, y en ningún escriba.",
           "regla": "Da el vocabulario si, en 24 ejecuciones con textos nuevos, las medias de hapax_pct y de vecinos_razon caen en sus bandas a la vez. Imita al Voynich si la media de rasgos dentro llega al corte "
                    "(el 5 % más bajo de 40 muestras del propio Voynich) en los 32 rasgos y también en los ocho nuevos.",
           **PREDICCION, "segundos": round(time.time() - t0)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


PREDICCION = {"prediccion": ["El escriba nuevo da a la vez las palabras de un solo uso y el parecido entre cercanas.", "No llega al corte en los 32 rasgos.", "No llega al corte en los ocho reservados nuevos."]}


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    assert pog.sha(eh.__file__) == doc["motor_sha256"] and pog.sha(esc.__file__) == doc["motor_base_sha256"], "cambió el generador"
    B, c, k = doc["bandas"], doc["elegido"], doc["corte"]
    R32 = [r for r in B if r not in NUEVOS8]
    S = {"escriba nuevo": (c, NUEVAS), "escriba de la 105": (json.loads(p105.PRED.read_text(encoding="utf-8"))["elegido"], NUEVAS), "nuevo sin hábito": ({**c, "habito": 0}, QUITANDO), "nuevo sin mitades": ({**c, "mitades": 0}, QUITANDO)}
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(tarea, [(9, s, m, i, esc.pgi.NUEVOS, True) for s, (m, n) in S.items() for i in range(n)], chunksize=2))
    for f in filas:
        f.update(dentro_de_32=p105.cuenta(f, B, R32), dentro_nuevos=p105.cuenta(f, B, NUEVOS8), fuera=",".join(r for r in B if not B[r][0] <= f[r] <= B[r][1]))
    pog.escribir("prueba_vocabulario_inventado.csv", filas)
    G = {s: [f for f in filas if f["nombre"] == s] for s in S}
    pog.escribir("prueba_vocabulario_inventado_rasgos.csv", [
        {"sistema": s, "rasgo": r, "reservado": r in NUEVOS8, "banda_inferior": B[r][0], "banda_superior": B[r][1], "media": statistics.mean(f[r] for f in ff),
         "dentro": sum(B[r][0] <= f[r] <= B[r][1] for f in ff), "ejecuciones": len(ff)} for s, ff in G.items() for r in B])
    res = [{"sistema": s, "dentro_de_32": statistics.mean(f["dentro_de_32"] for f in ff), "maximo_de_32": max(f["dentro_de_32"] for f in ff), "dentro_nuevos": statistics.mean(f["dentro_nuevos"] for f in ff),
            "maximo_nuevos": max(f["dentro_nuevos"] for f in ff), "hapax_pct": statistics.mean(f["hapax_pct"] for f in ff), "vecinos_razon": statistics.mean(f["vecinos_razon"] for f in ff), "ejecuciones": len(ff)} for s, ff in G.items()]
    R = doc["referencia_voynich"]
    res.append({"sistema": "40 muestras del Voynich B", "dentro_de_32": statistics.mean(R["32"]), "maximo_de_32": max(R["32"]), "dentro_nuevos": statistics.mean(R["nuevos"]), "maximo_nuevos": max(R["nuevos"]), "ejecuciones": 40})
    a, en = res[0], lambda r, v: B[r][0] <= v <= B[r][1]   # noqa: E731
    for i, v in enumerate((en("hapax_pct", a["hapax_pct"]) and en("vecinos_razon", a["vecinos_razon"]), a["dentro_de_32"] < k["32"], a["dentro_nuevos"] < k["nuevos"])):
        res[i].update(prediccion=i + 1, se_cumple=v)
    pog.escribir("prueba_vocabulario_inventado_resumen.csv", res)
    for f in res:
        print({x: (round(y, 2) if isinstance(y, float) else y) for x, y in f.items()})
    print("cortes", k)
    for r in B:
        print(f"{r:28} [{B[r][0]:.3f}, {B[r][1]:.3f}]", *(f"{s}: {statistics.mean(f[r] for f in ff):.3f} ({sum(en(r, f[r]) for f in ff)}/{len(ff)})" for s, ff in G.items()))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
