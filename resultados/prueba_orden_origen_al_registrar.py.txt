"""Prueba 98: ¿DE DÓNDE SALE EL ORDEN DE PALABRAS DEL VOYNICH B? (PREDICCIÓN SELLADA)

Sigue a la 97. Un exceso de información entre palabras vecinas no significa por fuerza que una palabra lleve a la siguiente:
  - si cada página usa sus propias palabras (pruebas 84, 88 y 94), dos vecinas se parecen por ser de la misma página;
  - si hay palabras propias del principio o del final de la línea, o de la primera línea del párrafo, también;
  - si lo que se toca son dos letras por lado y no una, es un contacto más ancho y no orden de palabras.
Se repite la medida de la 97 con barajados cada vez más estrictos, que solo cambian de sitio palabras con la misma primera y
última letra:
  bloque      dentro de unas 1.000 palabras (el de las pruebas 95 y 97);
  página      dentro de la misma página;
  posición    dentro de la página, del mismo tipo de línea (abre párrafo o no) y del mismo sitio (segunda, penúltima u otra);
  dos letras  en el bloque, con las DOS primeras y las DOS últimas letras iguales (solo descriptivo: en la calibración, ni las
              lenguas pasan su techo, porque cuatro letras casi determinan la palabra).
Y se compara por secciones: estrellas (dos ventanas), balneológica y el resto del B, 5.000 palabras cada una.

Controles, con cuatro ventanas de 5.000 palabras cada uno:
  - orden de verdad: ocho lenguas;
  - solo página: seis mezclas en que las páginas alternan dos textos distintos y las palabras se barajan dentro de cada
    página; no queda orden, solo vocabulario de página;
  - sin significado: 40 textos del escriba de la prueba 78 con las palabras del mensaje barajadas, el generador que más orden
    da sin mensaje (prueba 97).

Fases: calibrar (controles y predicción) y comprobar (Voynich).
Uso:  python3 -I analisis/prueba_orden_origen.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import random
import shutil
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_orden_generador as pog  # noqa: E402

pqr, pe, h3, pgi = pog.pqr, pog.pe, pog.h3, pog.pgi
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261298
PRED = RES / "prueba_orden_origen_prediccion.json"
COPIA = RES / "prueba_orden_origen_al_registrar.py.txt"
W = 5000
VENT = 4
SIN_MENSAJE = 40
PROCESOS = 10
MEZCLAS = [("Latín (César)", "Italiano antiguo (Dante)"), ("Italiano antiguo (Dante)", "Occitano (trovadores)"),
           ("Catalán (Muntaner)", "Catalán (Curial e Güelfa)"), ("Italiano antiguo (Dante)", "Italiano antiguo (Boccaccio)"),
           ("Catalán (Muntaner)", "Occitano (trovadores)"), ("Latín (César)", "Alemán medio (Nibelungos)")]
SECCION = {"S": "estrellas", "B": "balneológica"}


def mezcla(a, b, sem):
    """Páginas alternas de dos textos, con las palabras barajadas dentro de cada página."""
    rs = random.Random(sem)
    va, vb = ([it for v in pog.lengua(x, W, 3) for it in v] for x in (a, b))
    pa, pb = (collections.OrderedDict() for _ in range(2))
    for d, v in ((pa, va), (pb, vb)):
        for pg, L in v:
            d.setdefault(pg[0], []).append(L)
    out, k = [], 0
    for x, y in zip(pa.values(), pb.values()):
        for ls in (x, y):
            pal = [w for L in ls for w in L]
            rs.shuffle(pal)
            for L in ls:
                out.append(((k, False, False), [pal.pop() for _ in L]))
            k += 1
    return pog.ventanas(out, W)[:VENT]


def sin_mensaje(k):
    """Escriba de la prueba 78 con el mensaje barajado; cada ventana, una ejecución propia."""
    E = pgi.entorno()
    out = []
    for i in range(VENT):
        sem = SEED + 5000 + 10 * k + i
        rs = random.Random(sem)
        corto, largo = pog.TEXTOS[(k + i) % len(pog.TEXTOS)]
        E["pai"].h3.rs = random.Random(sem + 100000)
        pal = list(pgi.psc.textos(E["pai"], [(corto, largo)])[corto])
        rs.shuffle(pal)
        its = pgi.pgc.con_parrafos(E["correr"](pal, random.Random(sem + 200000), "D", 0.0), E["largos"], random.Random(sem + 300000))
        out.append(pqr.recortar(its, W))
    return out


def tarea(a):
    tipo, nombre, k = a
    if tipo == "lengua":
        vs = pog.lengua(nombre, W, VENT)
    elif tipo == "solo página":
        vs = mezcla(*MEZCLAS[k], SEED + k)
    else:
        vs = sin_mensaje(k)
    return [medir(tipo, nombre, i, its, SEED + 31 * k + i + 1000 * len(tipo)) for i, its in enumerate(vs)]


def medir(tipo, nombre, i, its, sem):
    f = {"tipo": tipo, "texto": nombre, "ventana": i, "palabras": sum(len(L) for _, L in its)}
    for j, (c, caja) in enumerate(pog.CAJAS.items()):
        f[c], f[f"z {c}"] = pog.exceso(its, caja, random.Random(sem + 100000 * j))
    return f


def resumir(filas):
    """Media de las ventanas de cada texto."""
    d = collections.OrderedDict()
    for f in filas:
        d.setdefault((f["tipo"], f["texto"]), []).append(f)
    return [{"tipo": t, "texto": x, **{c: statistics.mean(f[c] for f in ff) for c in pog.CAJAS}} for (t, x), ff in d.items()]


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    tareas = [("lengua", n, k) for k, n in enumerate(pqr.LENGUAS)]
    tareas += [("solo página", f"{a} + {b}", k) for k, (a, b) in enumerate(MEZCLAS)]
    tareas += [("sin mensaje", f"escriba #{k + 1}", k) for k in range(SIN_MENSAJE)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = [f for ff in ex.map(tarea, tareas) for f in ff]
    pog.escribir("prueba_orden_origen_calibracion.csv", filas)
    R = resumir(filas)
    for r in R:
        if r["tipo"] != "sin mensaje":
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    sm = {c: sorted(r[c] for r in R if r["tipo"] == "sin mensaje") for c in pog.CAJAS}
    techo = {c: pog.cuantil(v, 0.95) for c, v in sm.items()}
    leng = [r for r in R if r["tipo"] == "lengua"]
    pag = [r for r in R if r["tipo"] == "solo página"]
    potencia = {c: sum(r[c] > techo[c] for r in leng) for c in pog.CAJAS}
    queda = {tt: {c: [r[c] / r["bloque"] for r in rr] for c in ("página", "posición")} for tt, rr in (("lengua", leng), ("solo página", pag))}
    sds = [statistics.stdev(f["bloque"] for f in filas if f["texto"] == n) for n in pqr.LENGUAS]
    sd = statistics.mean(s * s for s in sds) ** 0.5
    doc = {"prueba": 98, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__),
           "script_prueba_97_sha256": pog.sha(pog.__file__),
           "parametros": {"palabras": W, "ventanas": VENT, "barajados": pog.VECES, "textos_sin_mensaje": SIN_MENSAJE},
           "techo_sin_mensaje_bits": techo, "lenguas_sobre_techo_de_8": potencia,
           "mezclas_sobre_techo_de_6": {c: sum(r[c] > techo[c] for r in pag) for c in pog.CAJAS},
           "parte_que_queda": queda, "sd_entre_ventanas_de_una_lengua": sd,
           "informativa": {c: potencia[c] >= 6 for c in pog.CAJAS},
           "lo_ya_visto": "La ventana 1 del Voynich B (0,078 con el barajado de bloque, prueba 95). La prueba 17 ya dio, con otro "
                          "barajado que respeta página y posición pero no las letras de contacto, 0,10-0,14 bits. La 97 se sella a la vez "
                          "que esta y tampoco se ha comprobado.",
           "regla": "Voynich B: media de cuatro ventanas (dos de estrellas, balneológica, resto). El orden se da por propio de la "
                    "secuencia si pasa el techo sin mensaje (percentil 95) con los barajados de página y de posición; si pasa con el de "
                    "bloque y no con el de página, es vocabulario de página; si pasa con página y no con posición, es de sitio en la "
                    "línea. Cada barajado solo cuenta si lo "
                    "pasan al menos 6 de 8 lenguas; el de dos letras no lo cumple (0 de 8) y solo se describe. Secciones: una se separa si su valor difiere de la media de las otras en más de 2,4 "
                    "errores (con la desviación entre ventanas de una misma lengua; tres comparaciones).",
           "prediccion": ["Con el barajado de bloque, el Voynich B pasa el techo.",
                          "Con el de página baja más que las lenguas: queda una parte menor que en cualquiera de las ocho.",
                          "Ninguna sección se separa de las otras."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print(json.dumps({k: doc[k] for k in ("techo_sin_mensaje_bits", "lenguas_sobre_techo_de_8", "mezclas_sobre_techo_de_6",
                                          "sd_entre_ventanas_de_una_lengua", "informativa", "segundos")}, ensure_ascii=False, indent=1))


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    assert pog.sha(pog.__file__) == doc["script_prueba_97_sha256"], "el módulo de la prueba 97 cambió"
    grupos = collections.OrderedDict((s, []) for s in ("estrellas", "balneológica", "resto"))
    for m, L in pog.pcl.todas:
        if m.get("L") == "B" and L:
            grupos[SECCION.get(m.get("I"), "resto")].append(((m["folio"], m["ini"], m["fin"]), L))
    filas = []
    for s, its in grupos.items():
        for i, v in enumerate(pog.ventanas(its, W)[:2 if s == "estrellas" else 1]):
            filas.append(medir("Voynich B", s, i, v, SEED + 900 + 10 * len(s) + i))
    pog.escribir("prueba_orden_origen.csv", filas)
    res = []
    for c in pog.CAJAS:
        v = statistics.mean(f[c] for f in filas)
        res.append({"medida": c, "voynich_b_bits": v, "techo_sin_mensaje_bits": doc["techo_sin_mensaje_bits"][c],
                    "pasa": v > doc["techo_sin_mensaje_bits"][c], "informativa": doc["informativa"][c],
                    "parte_que_queda": v / statistics.mean(f["bloque"] for f in filas),
                    "lenguas_parte_minima": min(doc["parte_que_queda"]["lengua"][c]) if c in doc["parte_que_queda"]["lengua"] else ""})
    sec = {s: [f["bloque"] for f in filas if f["texto"] == s] for s in grupos}
    sd = doc["sd_entre_ventanas_de_una_lengua"]
    for s, v in sec.items():
        otras = [x for o, y in sec.items() if o != s for x in y]
        z = (statistics.mean(v) - statistics.mean(otras)) / (sd * (1 / len(v) + 1 / len(otras)) ** 0.5)
        res.append({"medida": f"sección {s}", "voynich_b_bits": statistics.mean(v), "z_frente_a_las_otras": z, "se_separa": abs(z) > 2.4})
    pog.escribir("prueba_orden_origen_resumen.csv", res)
    for f in filas + res:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
