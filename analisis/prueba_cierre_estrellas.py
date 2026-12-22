"""Prueba 108: LOS FINALES DE LAS ESTRELLAS, ¿FÓRMULA DE ENTRADA O FALTA DE MARGEN? (PREDICCIÓN SELLADA)

La 81 vio que en las estrellas (escriba 3) la última línea de cada párrafo acaba más en «y» y menos en «m» que las que siguen, y dejó abierto si
es una forma de cerrar entradas cortas. Hay una explicación más simple: casi todas esas últimas líneas no llegan al margen. Si unos signos se usan
sobre todo al borde de la línea, una palabra final que no está en el borde debe parecerse a una palabra cualquiera de en medio.

Se compara la última palabra de cada párrafo con dos grupos de su misma página, siempre de líneas que continúan:
  en medio   las palabras que ocupan el MISMO SITIO contando desde el principio, y no son la última;
  borde      las últimas palabras de línea.
Preguntas:
  1. FÓRMULA   ¿la última palabra de las líneas de cierre cortas (menos del 85 % del ancho normal de la página) se distingue de las de en medio?
               Medida: divergencia del último signo, del primero y del largo de la palabra. Nulo: sortear, para cada cierre, una palabra de su
               mismo sitio y página. Hay fórmula si alguna de las tres da p < 0,05/3.
  2. MARGEN    ¿va la «m» final con el ancho? Parte de cierres en «m» en las líneas que llegan al margen (85 % o más) menos en las cortas (menos del
               60 %). Permutación de los anchos dentro de los cierres; una cola, p < 0,05.
  3. ETIQUETA  ¿se parecen los cierres a las etiquetas del libro más que las palabras de en medio? Nota de cada palabra: cuánto más probable es en
               un modelo de parejas de letras de las etiquetas que en uno del texto. p < 0,05, dos colas.
Las mismas cuentas, solo para describir, en los cierres de otras secciones, que son párrafos más largos.
Potencia: se cambia una parte de los cierres por palabras con una fórmula (que acaben en «y») o por etiquetas de verdad.

Uso:  python3 -I analisis/prueba_cierre_estrellas.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import math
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

h3, pcl = pog.h3, pog.pcl
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261308
PRED = RES / "prueba_cierre_estrellas_prediccion.json"
COPIA = RES / "prueba_cierre_estrellas_al_registrar.py.txt"
VECES, VECES_POT, SIMS = 10000, 400, 200
CORTA, LLENA = 0.60, 0.85
PARTES = [0.0, 0.1, 0.15, 0.2, 0.3]
GRUPOS = {"estrellas": lambda m: m.get("I") == "S" and m.get("H") == "3" and m.get("L") == "B",
          "Currier B, otras secciones": lambda m: m.get("L") == "B" and m.get("I") != "S", "Currier A": lambda m: m.get("L") == "A"}


def ancho(L):
    return sum(map(len, L)) + len(L) - 1


def etiquetas():
    """Etiquetas del libro (lugares de tipo L), sin repetir."""
    out = set()
    for raw in (ROOT / "datos/raw/ZL3b-n.txt").read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<f\w+\.\d+,.L\w*>\s+(.*)$", raw)
        if m:
            out.update(w for w in h3.limpiar_eva(m[1]) if len(w) >= 3)
    return sorted(out)


def cierres(filtro):
    """Cada cierre: palabra, ancho relativo, palabras de en medio en su sitio y página, y palabras de borde de su página."""
    pag = collections.OrderedDict()
    for m, L in pcl.todas:
        if L and filtro(m):
            pag.setdefault(m["folio"], []).append((m, L))
    out = []
    for p, ls in pag.items():
        sigue = [L for m, L in ls if not m["fin"] and not m["ini"] and len(L) >= 3]
        if len(sigue) < 4:
            continue
        med = statistics.median(map(ancho, sigue))
        for m, L in ls:
            if m["fin"] and not m["ini"]:
                k = len(L) - 1
                medio = [x[k] for x in sigue if k < len(x) - 1]
                if len(medio) >= 3:
                    out.append({"w": L[-1], "r": ancho(L) / med, "medio": medio, "borde": [x[-1] for x in sigue], "pagina": p})
                elif ancho(L) / med >= LLENA:
                    out.append({"w": L[-1], "r": ancho(L) / med, "medio": None, "borde": [x[-1] for x in sigue], "pagina": p})
    return out


RASGO = {"último signo": lambda w: w[-1], "primer signo": lambda w: w[0], "largo": lambda w: str(min(len(w), 8))}


def modelo(ws):
    c, t = collections.Counter(), collections.Counter()
    for w in ws:
        x = "^" + w + "$"
        for a, b in zip(x, x[1:]):
            c[a, b] += 1
            t[a] += 1
    return lambda w: sum(math.log((c[a, b] + .5) / (t[a] + 12)) for a, b in zip("^" + w, w + "$"))


class Medidor:
    def __init__(self, cc, rng):
        self.cc, self.rng = cc, rng
        self.cortas = [c for c in cc if c["r"] < LLENA and c["medio"]]
        self.esp = {k: self.esperado(f) for k, f in RASGO.items()}
        et = etiquetas()
        texto = sorted({w for _, L in pcl.todas for w in L if len(w) >= 3} - set(et))
        a, b = modelo(et), modelo(texto)
        self.nota = lambda w: (a(w) - b(w)) / (len(w) + 1)

    def esperado(self, f):
        """Reparto medio del rasgo entre las palabras de en medio, y categorías."""
        e = collections.Counter()
        for c in self.cortas:
            for w in c["medio"]:
                e[f(w)] += 1 / len(c["medio"])
        return e

    def divergencia(self, ws, k):
        n, f, e = collections.Counter(), RASGO[k], self.esp[k]
        for w in ws:
            n[f(w)] += 1
        return sum(v * math.log(v / max(e[x], .5)) for x, v in n.items())

    def nulo(self, veces):
        """Palabras de en medio sorteadas: matriz veces x cierres."""
        return np.array([[c["medio"][i] for i in self.rng.integers(len(c["medio"]), size=veces)] for c in self.cortas], dtype=object).T

    def preparar(self, veces):
        N = self.nulo(veces)
        self.nul = {k: np.sort([self.divergencia(s, k) for s in N]) for k in RASGO}
        self.nul["etiqueta"] = np.sort([statistics.mean(map(self.nota, s)) for s in N])
        return self

    def p(self, k, v):
        n = self.nul[k]
        sup = (1 + (n >= v - 1e-12).sum()) / (1 + len(n))
        if k != "etiqueta":
            return float(sup)
        return float(min(1, 2 * min(sup, (1 + (n <= v + 1e-12).sum()) / (1 + len(n)))))

    def medir(self, ws):
        v = {k: self.divergencia(ws, k) for k in RASGO}
        v["etiqueta"] = statistics.mean(map(self.nota, ws))
        return v, {k: self.p(k, x) for k, x in v.items()}


def margen(cc, rng, veces, signo="m"):
    a = np.array([c["w"][-1] == signo for c in cc], float)
    r = np.array([c["r"] for c in cc])
    ll, co = r >= LLENA, r < CORTA
    d = lambda x: x[ll].mean() - x[co].mean()   # noqa: E731
    v = d(a)
    n = np.array([d(rng.permutation(a)) for _ in range(veces)])
    return float(a[ll].mean()), float(a[(~ll) & (~co)].mean()), float(a[co].mean()), int(ll.sum()), int(co.sum()), float((1 + (n >= v - 1e-12).sum()) / (1 + veces))


def potencia(a):
    """Cierres falsos: palabras de en medio, y una parte con fórmula o sacada de las etiquetas."""
    tipo, parte = a
    rng = np.random.default_rng([SEED, len(tipo), int(100 * parte)])
    M = Medidor(cierres(GRUPOS["estrellas"]), rng).preparar(VECES_POT)
    et, si = etiquetas(), collections.Counter()
    for _ in range(SIMS):
        ws = []
        for c in M.cortas:
            w = c["medio"][rng.integers(len(c["medio"]))]
            if rng.random() < parte:
                op = [x for x in c["medio"] if x[-1] == "y"] or ["y"]
                w = et[rng.integers(len(et))] if tipo == "etiqueta" else op[rng.integers(len(op))]
            ws.append(w)
        _, p = M.medir(ws)
        si["formula"] += min(p[k] for k in RASGO) < .05 / 3
        si["etiqueta"] += p["etiqueta"] < .05
    return {"plantado": tipo, "parte": parte, "detecta_formula": si["formula"] / SIMS, "detecta_etiqueta": si["etiqueta"] / SIMS}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t0 = time.time()
    with ProcessPoolExecutor(8) as ex:
        pot = list(ex.map(potencia, [(t, x) for t in ("fórmula en y", "etiqueta") for x in PARTES]))
    pog.escribir("prueba_cierre_estrellas_calibracion.csv", pot)
    cc = cierres(GRUPOS["estrellas"])
    n = {"cierres": len(cc), "cortas para comparar": sum(c["r"] < LLENA and bool(c["medio"]) for c in cc), "llegan al margen": sum(c["r"] >= LLENA for c in cc),
         "menos del 60 %": sum(c["r"] < CORTA for c in cc), "etiquetas": len(etiquetas())}
    doc = {"prueba": 108, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__), "recuento": n,
           "potencia": pot, "lo_ya_visto": "Prueba 81: en las estrellas acaban en «y» el 45,6 % de los cierres y el 30,3 % de las líneas que siguen; en «m», el "
                                           "9,2 % y el 29,5 %. No se ha mirado cómo acaban las palabras de en medio, ni los cierres según su ancho, ni las etiquetas.",
           "regla": "Fórmula de entrada: sí si alguna de las tres medidas da p < 0,05/3 en los cierres cortos. Margen: sí si la «m» final es más frecuente en los "
                    "cierres que llegan al margen que en los cortos, p < 0,05. Etiqueta: sí si la nota se aparta con p < 0,05. Si no hay fórmula y sí margen, el "
                    "efecto de la 81 se da por explicado por el margen.",
           "prediccion": ["No hay fórmula: los cierres cortos no se distinguen de las palabras de en medio.", "La «m» final va con el ancho de la línea.",
                          "Los cierres no se parecen más a las etiquetas."], "segundos": round(time.time() - t0)}
    if "--piloto" not in sys.argv:
        PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        shutil.copy2(__file__, COPIA)
    print(n, doc["segundos"])
    for f in pot:
        print(f)


def grupo(a):
    k, nom = a
    rng = np.random.default_rng([SEED, 99, k])
    cc = cierres(GRUPOS[nom])
    M = Medidor(cc, rng).preparar(VECES)
    v, p = M.medir([c["w"] for c in M.cortas])
    out = [{"grupo": nom, "medida": f"cierres cortos frente a palabras de en medio: {x}", "cierres": len(M.cortas), "valor": v[x], "azar": float(M.nul[x].mean()), "p": p[x]} for x in v]
    ll, me, co, n1, n2, pm = margen(cc, rng, VECES)
    out.append({"grupo": nom, "medida": "m final: llegan al margen menos cortas", "cierres": n1 + n2, "valor": ll - co, "azar": 0.0, "p": pm})
    for s in "ymnrl":
        w = lambda ws: 100 * sum(x[-1] == s for x in ws) / max(len(ws), 1)   # noqa: E731
        out.append({"grupo": nom, "medida": f"acaban en {s} (%)", "cierres": len(cc), "cierres cortos": w([c["w"] for c in cc if c["r"] < CORTA]),
                    "cierres medianos": w([c["w"] for c in cc if CORTA <= c["r"] < LLENA]), "cierres hasta el margen": w([c["w"] for c in cc if c["r"] >= LLENA]),
                    "palabras de en medio": 100 * M.esp["último signo"][s] / len(M.cortas),
                    "borde de las líneas que siguen": statistics.mean(w(c["borde"]) for c in cc)})
    return out


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    with ProcessPoolExecutor(3) as ex:
        filas = [f for ff in ex.map(grupo, enumerate(GRUPOS)) for f in ff]
    pog.escribir("prueba_cierre_estrellas.csv", filas)
    P = [f for f in filas if f["grupo"] == "estrellas" and "p" in f]
    form, eti, mar = min(f["p"] for f in P[:3]), P[3]["p"], P[4]["p"]
    res = [{"prediccion": 1, "dato": "fórmula de entrada (p menor de tres, umbral 0,0167)", "p": form, "hay": form < .05 / 3, "se_cumple": form >= .05 / 3},
           {"prediccion": 2, "dato": "la m final va con el ancho", "p": mar, "hay": mar < .05, "se_cumple": mar < .05},
           {"prediccion": 3, "dato": "parecido a las etiquetas", "p": eti, "hay": eti < .05, "se_cumple": eti >= .05}]
    pog.escribir("prueba_cierre_estrellas_resumen.csv", res)
    for f in filas + res:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
