"""Prueba 140: LA CAPA DE ESCRITURA DEL VOYNICH, AJUSTADA POR LOS DATOS (PREDICCIÓN SELLADA)

Segundo paso del replanteo. En vez de proponer gestos de escriba y ver si imitan un rasgo, se deja que el texto diga cómo está hecho: el modelo de capas (capas.py) reparte cada palabra
entre sus componentes y los pesos los pone el propio Voynich, con pliegos que el modelo no ha visto. Aquí solo entra la capa de ESCRITURA (sitio en la línea, páginas vecinas, copia,
retoque y forma de la palabra anterior): la de identidad, que es la que diría algo de un mensaje, no se calcula hasta la prueba 141.

Tres bloques de una sola mano: estrellas (mano 3), herbario A (mano 1) y balneológica (mano 2). De cada uno se saca
  la ESCALERA   bits por palabra al ir añadiendo componentes, y lo que ahorra cada escalón (con el intervalo del 95 %, remuestreando páginas);
  el REPARTO    qué parte de las palabras explica cada componente (de dónde se copia);
  los RETOQUES  qué signos se cambian por cuáles, cuáles se quitan y cuáles se añaden al copiar: la tabla que aprende el modelo.
Al lado, los mismos escalones en los textos de control de la prueba 139, en el mismo formato.

Regla: el ahorro de un escalón es mayor que el de un grupo de textos de control si supera al mayor de ese grupo en el mismo formato. Un cambio de signos «está entre los cinco primeros»
si lo está el par, sumando los dos sentidos.

Uso:  python3 -I analisis/prueba_capa_escritura.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas  # noqa: E402
import tanda_diez as td  # noqa: E402

SEED, NOMBRE = 20261340, "prueba_capa_escritura"
ESC = [n for n, _ in capas.ESCALERA[:6]]
AHORROS = ["sitio en la línea", "páginas vecinas", "copia", "retoque", "forma de la anterior"]
P139 = td.RES / "prueba_vara_controles.csv"


def controles():
    """Por formato: lo que ahorra cada escalón en cada texto de control de la prueba 139."""
    o = {}
    for f in csv.DictReader(P139.open(encoding="utf-8")):
        b = [float(f[f"bits, {e}"]) for e in ESC]
        o.setdefault(f["formato"], []).append({"familia": f["familia"], "texto": f["texto"], "cifrado": f["cifrado"], "mensaje": f["mensaje_pedido"], "queda": b[5], "total": b[0] - b[5], **{a: b[i] - b[i + 1] for i, a in enumerate(AHORROS)}})
    return o


def referencias():
    C = controles()
    return {blo: {"retoque, mayor de lengua llana": max(x["retoque"] for x in g if x["familia"] in ("llano", "manuscritos")), "sitio, manuscritos": next(x["sitio en la línea"] for x in g if x["familia"] == "manuscritos"),
                  **{f"{a}, escribas": [min(x[a] for x in g if x["familia"] == "escriba"), max(x[a] for x in g if x["familia"] == "escriba")] for a in AHORROS + ["total", "queda"]},
                  **{f"{a}, lengua llana": [min(x[a] for x in g if x["familia"] == "llano"), max(x[a] for x in g if x["familia"] == "llano")] for a in AHORROS + ["total", "queda"]}} for blo, g in C.items()}


def calibrar():
    R = referencias()
    for blo, r in R.items():
        print(blo, {k: (round(v, 3) if isinstance(v, float) else [round(x, 3) for x in v]) for k, v in r.items()})
    td.registrar(140, NOMBRE, __file__, capas_sha256=td.pog.sha(capas.__file__), controles_139_sha256=td.pog.sha(P139), referencias=R, lo_ya_visto=VISTO, regla=__doc__.split("Regla: ")[1].split("\n\nUso")[0], prediccion=PREDICCION)


VISTO = ("Los textos de control de la prueba 139 con todos sus escalones. Del Voynich, con este modelo, nada: ni una nota ni una tabla de retoques. De pruebas anteriores se sabe que ch y sh se reparten por costumbre de la hoja (94) "
         "y que sh es un ch con adorno en las primeras líneas (134), que k y t alternan, y que el principio y el final de la línea tienen sus palabras.")
PREDICCION = ["En los tres bloques, el retoque ahorra más bits por palabra que en cualquier texto de lengua llana del mismo formato.", "En los tres bloques, el sitio en la línea ahorra más que en los manuscritos latinos con sus líneas reales.",
              "En los tres bloques, cambiar ch por sh (o al revés) y cambiar k por t (o al revés) están entre los cinco cambios de signo más frecuentes."]


def medir(blo):
    its, pl = capas.bloque(blo, td.pcl.todas)
    T = capas.Texto(its, pl, capas.PLIEGUES[blo], td.signos, identidad=False)
    o, rs = T.ajustar(), np.random.default_rng(SEED)
    b = o["bits"]
    f = {"bloque": blo, "palabras": T.n, "distintas": T.V, "paginas": T.np_, "pliegos": len(set(pl.values())), **{f"bits, {e}": float(x) for e, x in zip(ESC, b.mean(1))}}
    for i, a in enumerate(AHORROS):
        m, lo, hi = capas.intervalo(b[i] - b[i + 1], T.pg, rs)
        f.update({f"ahorro, {a}": m, f"ahorro, {a}, inf": lo, f"ahorro, {a}, sup": hi})
    m, lo, hi = capas.intervalo(b[0] - b[5], T.pg, rs)
    f.update({"ahorro, total": m, "ahorro, total, inf": lo, "ahorro, total, sup": hi})
    P = o["parte"]["escritura"].mean(0)
    comp = [{"bloque": blo, "componente": c, "escalon": next(n for n, g in capas.ESCALERA if c in g), "parte_de_las_palabras": float(P[capas.IX[c]])} for c in capas.ESCRITURA]
    S, tot = o["cambios"], float(o["clases"].sum())
    ret, s = [], T.signos
    pares = sorted(((S[i, j] + S[j, i], td.eva(s[i]), td.eva(s[j]), S[i, j], S[j, i]) for i in range(T.A) for j in range(i + 1, T.A)), reverse=True)
    for k, (n, a, c, ab, ba) in enumerate(pares[:25]):
        ret.append({"bloque": blo, "clase": "cambia", "signos": f"{a} ↔ {c}", "puesto": k + 1, "veces_esperadas": float(n), "parte_de_los_retoques": float(n) / tot, "de_primero_a_segundo": float(ab), "de_segundo_a_primero": float(ba)})
    veces = np.bincount(T.r_cl, minlength=3)                       # para quitar y añadir no hay tabla por pares: se cuenta el signo
    for cl, nom in ((1, "quita"), (2, "añade")):
        ret.append({"bloque": blo, "clase": nom, "signos": "(todos)", "puesto": "", "veces_esperadas": float(o["clases"][cl]), "parte_de_los_retoques": float(o["clases"][cl]) / tot})
    for k, i in enumerate(np.argsort(-o["pone"])[:10]):
        ret.append({"bloque": blo, "clase": "añade", "signos": td.eva(s[i]), "puesto": k + 1, "veces_esperadas": float(o["pone"][i]), "parte_de_los_retoques": float(o["pone"][i]) / tot})
    ret.append({"bloque": blo, "clase": "cambia", "signos": "(todos)", "puesto": "", "veces_esperadas": float(o["clases"][0]), "parte_de_los_retoques": float(o["clases"][0]) / tot})
    return f, comp, ret, [f"{a} ↔ {c}" for _, a, c, _, _ in pares[:5]]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(capas.__file__) == d["capas_sha256"] and td.pog.sha(P139) == d["controles_139_sha256"], "cambió el modelo o los controles"
    F, C, R, cinco = [], [], [], {}
    for blo in capas.BLOQUES:
        f, comp, ret, cinco[blo] = medir(blo)
        r = d["referencias"][blo]
        f.update({"retoque, mayor de lengua llana": r["retoque, mayor de lengua llana"], "sitio, manuscritos": r["sitio, manuscritos"], "cinco_cambios": "; ".join(cinco[blo]),
                  **{f"{a}, escribas, {x}": r[f"{a}, escribas"][i] for a in AHORROS + ["total", "queda"] for i, x in enumerate(("min", "max"))},
                  **{f"{a}, lengua llana, {x}": r[f"{a}, lengua llana"][i] for a in AHORROS + ["total", "queda"] for i, x in enumerate(("min", "max"))}})
        F.append(f), C.extend(comp), R.extend(ret)
    cumple = [all(f["ahorro, retoque"] > f["retoque, mayor de lengua llana"] for f in F), all(f["ahorro, sitio en la línea"] > f["sitio, manuscritos"] for f in F),
              all({"ch ↔ sh", "k ↔ t"} <= {" ↔ ".join(sorted(p.split(" ↔ "))) for p in c} for c in cinco.values())]
    res = [{"prediccion": i + 1, "texto": p, "se_cumple": bool(c)} for i, (p, c) in enumerate(zip(d["prediccion"], cumple))]
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_componentes.csv", C)
    td.pog.escribir(f"{NOMBRE}_retoques.csv", R)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", res)
    td.mostrar(F)
    for blo in capas.BLOQUES:
        print(blo, {c["componente"]: round(c["parte_de_las_palabras"], 3) for c in C if c["bloque"] == blo})
        print("   ", [(r["clase"], r["signos"], round(r["veces_esperadas"], 1)) for r in R if r["bloque"] == blo][:12])
    td.mostrar(res)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
