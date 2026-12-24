"""Prueba 137: ¿IMITA EL ESCRIBA SIN MENSAJE TAMBIÉN EL VOYNICH A, O SOLO EL B? (PREDICCIÓN SELLADA)

Las bandas de la 105 a la 131 juntan una ventana del Voynich A y dos del B: un escriba que cae en ellas puede no parecerse a ninguno de los dos. Aquí se separan:
  bandas del A   centradas en lo que mide el A (sus primeras 10.000 palabras);
  bandas del B   centradas en la media de las dos ventanas del B.
Las dos con la misma anchura que las bandas de siempre. (Con solo ± 2 desviaciones de una ventana, ni la otra ventana del B entraba en las del B: se descartó en el piloto.)
Corte: el 5 % más bajo de las 40 muestras de páginas del B medidas con las bandas del B.
Escribas: el de la 131 tal cual, frente a las dos; y uno ajustado al A: sus tablas de letras vecinas y de sitio en la línea salen del A, y sus mandos se buscan otra vez con los 37 rasgos de la 131
(busqueda_rasgos.py). Las palabras que inventa siguen saliendo de las tablas del Naibbe, que imitan al B. Reservados: ocho de la 110 y seis de la línea.
Comprobación: 24 ejecuciones con seis textos nuevos.

Uso:  python3 -I analisis/prueba_escriba_a.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import busqueda_rasgos as br  # noqa: E402

p131, td, er = br.p131, br.td, br.er
SEED, NOMBRE, PROCESOS = 20261337, "prueba_escriba_a", 8
_V = {}


def tablas(lengua):
    """Deja en el generador las tablas de letras vecinas y de sitio en la línea de una lengua."""
    if _V.get("l") == lengua:
        return
    E = td.esc.entorno()
    n, a, b = collections.Counter(), collections.Counter(), collections.Counter()
    for _, L in td.voynich(lengua):
        for x, y in zip(L, L[1:]):
            n[x[-1], y[0]] += 1
            a[x[-1]] += 1
            b[y[0]] += 1
    t = sum(n.values())
    E["contacto"] = {(x, y): (n[x, y] + 2) / (a[x] * b[y] / t + 2) for x in a for y in b}
    p131.clase()                              # la primera vez carga lo que necesita con las tablas de siempre
    p131._C.clear()
    viejo = td.voynich
    td.voynich = lambda l=None, s=None: viejo(lengua if l == "B" else l, s)
    p131.clase()
    td.voynich = viejo
    _V["l"] = lengua


def generar(m, texto, sem, lengua):
    tablas(lengua)
    return p131.generar(m, texto, sem)


def criba(a):
    j, m, i, fase = a
    return j, br.rapida(generar(m, p131.CAL[i % 4], SEED + 100000 * fase + 20 * i, "A"))


def medir(a):
    j, m, i, fase = a
    sem = SEED + 100000 * fase + 20 * i
    return j, br.completa(generar(m, p131.CAL[i % 4], sem, "A"), sem, False)


def _muestra(a):
    i, its = a
    return br.completa(its, er.p110.SEED + i, True)


def calibrar():
    rs, d131 = random.Random(SEED), td.json.loads(td.rutas(p131.NOMBRE)[0].read_text(encoding="utf-8"))
    e131 = d131["elegido"]
    azar = lambda: p131.limpio({**p131.vecina(e131, rs, 5), **{k: v for k, v in p131.sorteo(rs).items() if k in p131.SUYOS + ("p_retoque", "p_mut", "p_copia", "habito", "ventana", "contacto", "tope", "mitades")}})   # noqa: E731
    with ProcessPoolExecutor(PROCESOS) as ex:
        reales, casos = er.esc.bandas_extra(br.p105.SEED)
        M = list(ex.map(_muestra, list(enumerate(reales + casos))))
        J = d131["bandas"]
        cen = {"A": M[0], "B": {r: (M[1][r] + M[2][r]) / 2 for r in J}}
        B = {l: {r: (c[r] - (J[r][1] - J[r][0]) / 2, c[r] + (J[r][1] - J[r][0]) / 2) for r in J} for l, c in cen.items()}
        ref = {n: sorted(br.p105.cuenta(m, B["B"], g) for m in M[3:]) for n, g in br.GRUPOS.items()}
        corte = {n: v[2] for n, v in ref.items()}
        cruce = {n: (br.p105.cuenta(M[0], B["B"], g), br.p105.cuenta(M[1], B["A"], g), br.p105.cuenta(M[2], B["A"], g), len(g)) for n, g in br.GRUPOS.items()}
        print("cortes", corte, "A en las del B, B1 y B2 en las del A, de:", cruce, flush=True)
        R = br.buscar(ex, criba, medir, azar, lambda c, k: p131.vecina(c, rs, k), B["A"], td.PILOTO)
    d, n32, n37, mejor, x = R[-1][0]
    fa = br.fallos(x, B["A"])
    print("elegido", round(d, 2), n32, n37, mejor, "\nfallos", fa)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", br.filas(R))
    td.registrar(137, NOMBRE, __file__, bandas=B, corte=corte, referencia=ref, ventanas_cruzadas=cruce, elegido=mejor, calibracion={"distancia": d, "dentro_de_32": n32, "dentro_de_37": n37, "fallos": fa}, busqueda_sha256=td.pog.sha(br.__file__),
                 script_131_sha256=td.pog.sha(p131.__file__), lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = "Prueba 131: 25,8 de 32 con las bandas que juntan A y B. De las bandas separadas se ha visto cuánto mide cada ventana del Voynich en las de la otra, y los 37 rasgos ajustados del escriba nuevo con los textos de calibrar; los reservados, no."
REGLA = "Imita al A si la media de rasgos dentro de las bandas del A llega al corte en los 32, en los ocho de la 110 y en los seis de la línea."
PREDICCION = ["El escriba de la 131, tal cual, acierta menos rasgos del A que del B, de los 32.", "Ajustado al A, acierta más de los 32 del A que tal cual.", "Ajustado al A no llega a los tres cortes: no lo imita."]


def tarea(a):
    s, m, i, l = a
    sem = SEED + 900000 + 20 * i
    return {"sistema": s, "texto": p131.NUEVOS[i % len(p131.NUEVOS)][0], "semilla": sem, **br.completa(generar(m, p131.NUEVOS[i % len(p131.NUEVOS)], sem, l), sem, True)}


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(br.__file__) == d["busqueda_sha256"] and td.pog.sha(p131.__file__) == d["script_131_sha256"], "cambió un módulo"
    B, k = d["bandas"], d["corte"]
    e131 = td.json.loads(td.rutas(p131.NOMBRE)[0].read_text(encoding="utf-8"))["elegido"]
    F = []
    for s, m, l in (("de la 131", e131, "B"), ("de la 131, con las tablas del A", e131, "A"), ("ajustado al A", d["elegido"], "A")):
        with ProcessPoolExecutor(PROCESOS) as ex:
            F += list(ex.map(tarea, [(s, m, i, l) for i in range(24)], chunksize=3))
    R, T = [], []
    for s in dict.fromkeys(f["sistema"] for f in F):
        g = [f for f in F if f["sistema"] == s]
        for l in "AB":
            R.append({"sistema": s, "bandas": f"Voynich {l}", "ejecuciones": len(g), **{f"dentro, {n}": statistics.mean(br.p105.cuenta(f, B[l], r) for f in g) for n, r in br.GRUPOS.items()}})
            T += [{"sistema": s, "bandas": f"Voynich {l}", "rasgo": r, "grupo": next((n for n in ("32", "8", "6") if r in br.GRUPOS[n]), "ajustados"), "banda_inferior": B[l][r][0], "banda_superior": B[l][r][1], "media": statistics.mean(f[r] for f in g),
                   "dentro": sum(B[l][r][0] <= f[r] <= B[l][r][1] for f in g), "ejecuciones": len(g)} for r in B[l]]
    x = {(r["sistema"], r["bandas"][-1]): r for r in R}
    a, b, c = x["de la 131", "A"], x["de la 131", "B"], x["ajustado al A", "A"]
    for i, v in enumerate((a["dentro, 32"] < b["dentro, 32"], c["dentro, 32"] > a["dentro, 32"], any(c[f"dentro, {n}"] < k[n] for n in ("32", "8", "6")))):
        R[i].update(prediccion=i + 1, se_cumple=bool(v))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.pog.escribir(f"{NOMBRE}_rasgos.csv", T)
    td.mostrar(R)
    print("cortes", k, "fuera, ajustado al A:", {t["rasgo"]: (round(t["media"], 3), [round(t["banda_inferior"], 3), round(t["banda_superior"], 3)]) for t in T if (t["sistema"], t["bandas"]) == ("ajustado al A", "Voynich A") and not t["banda_inferior"] <= t["media"] <= t["banda_superior"]})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
