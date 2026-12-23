"""Piezas comunes de las pruebas 114 a 123: textos, signos y sellado. No mide nada."""
import datetime
import json
import random
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_habito as eh  # noqa: E402
import prueba_lineas_reales as plr  # noqa: E402

esc = eh.esc
pog, plv = esc.pog, esc.plv
pe, h3, pcl = pog.pe, pog.h3, pog.pcl
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
PILOTO = "--piloto" in sys.argv
ESCRIBAS = {"escriba de la 78": None, "escriba de la 105": "prueba_generador_afinado", "escriba de la 110": "prueba_vocabulario_inventado"}
SECCIONES = {"B, estrellas": ("B", "S"), "B, balneológica": ("B", "B"), "B, herbario": ("B", "H"), "A, herbario": ("A", "H"), "A, farmacia": ("A", "P")}
REALES = [n for n, _, _ in pe.REALES]
VERSOS = [n for n, _ in plr.VERSO]
UNIDADES = [("cth", "T"), ("ckh", "K"), ("cph", "P"), ("cfh", "F"), ("ch", "C"), ("sh", "S")]


def signos(w):
    """EVA con los signos compuestos en una letra: cth T, ckh K, cph P, cfh F, ch C, sh S."""
    for a, b in UNIDADES:
        w = w.replace(a, b)
    return w


def eva(w):
    for a, b in UNIDADES:
        w = w.replace(b, a)
    return w


def voynich(lengua=None, seccion=None):
    """[((folio, abre párrafo, cierra párrafo), palabras)]"""
    return [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if L and (lengua is None or m.get("L") == lengua) and (seccion is None or m.get("I") == seccion)]


def mandos(nom):
    p = ESCRIBAS[nom]
    return json.loads((RES / f"{p}_prediccion.json").read_text(encoding="utf-8"))["elegido"] if p else {}


def escriba(nom, sem, n, cambios=None, texto=1):
    return eh.generar(esc.pgi.NUEVOS[texto % len(esc.pgi.NUEVOS)], {**mandos(nom), **(cambios or {})}, sem, n)


def real(nom, sem, n):
    f, d = next((f, d) for x, f, d in pe.REALES if x == nom)
    h3.rs = random.Random(f"{sem} {nom}")
    return pog.pqr.con_paginas(h3.en_lineas(h3.leer_texto(f, d)[:n]))


def recortar(its, n):
    out, t = [], 0
    for it in its:
        if t >= n:
            break
        out.append(it)
        t += len(it[1])
    return out


def verso(nom, n):
    return recortar(plr.verso(dict(plr.VERSO)[nom]), n)


def manuscritos(n):
    return recortar(plr.pla.corpus(), n)


def con_separadores():
    """Párrafos de ZL con el separador que va delante de cada palabra: '.' seguro, ',' dudoso, '-' hueco por un dibujo o palabra ilegible, '' principio de línea."""
    import prueba_transliteraciones as ptr

    def limpiar(t):
        t = re.sub(r"<![^>]*>", "", t)
        t = re.sub(r"<[-~]>", "-", t)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("{", "").replace("}", "")
        t = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), t)
        out, sep = [], ""
        for x in re.split(r"([.,\-\s]+)", t):
            if not x:
                continue
            if re.fullmatch(r"[.,\-\s]+", x):
                sep = "" if not out and sep == "" else "-" if "-" in x or sep == "-" else "." if "." in x else ","
            elif "?" in x or not re.fullmatch(r"[a-z]+", x):
                sep = "-"
            else:
                out.append((x, sep if out else ""))
                sep = "."
        return out
    return ptr.lineas_con_meta(ROOT / "datos/raw/ZL3b-n.txt", limpiar)


def ahora():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def rutas(nombre):
    return RES / f"{nombre}_prediccion.json", RES / f"{nombre}_al_registrar.py.txt"


def registrar(n, nombre, script, **doc):
    pred, copia = rutas(nombre)
    if pred.exists():
        raise SystemExit(f"{pred} ya existe: la predicción no se sobrescribe")
    d = {"prueba": n, "fecha": ahora(), "script_sha256": pog.sha(script), "comun_sha256": pog.sha(__file__), "generador_sha256": pog.sha(eh.__file__), **doc}
    pred.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(script, copia)


def abrir(nombre, script):
    pred, copia = rutas(nombre)
    d = json.loads(pred.read_text(encoding="utf-8"))
    assert pog.sha(script) == d["script_sha256"] == pog.sha(copia), "el script cambió tras registrar"
    assert pog.sha(__file__) == d["comun_sha256"] and pog.sha(eh.__file__) == d["generador_sha256"], "cambió un módulo común"
    return d


def mostrar(filas):
    for f in filas:
        print({k: (round(float(v), 4) if isinstance(v, float) or type(v).__module__ == "numpy" else v) for k, v in f.items()}, flush=True)
