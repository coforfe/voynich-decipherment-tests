"""Prueba 78: EL GENERADOR SIN SIGNIFICADO COMPLETO, CON LA REGLA DEL MARGEN, FRENTE A TODOS LOS RASGOS.

Reúne lo ajustado hasta ahora, sin ajustar nada nuevo: el mejor escriba de la búsqueda de la prueba 36 (candidato 1:
copia, retoque, encaje, abreviatura; cifrado César) y la regla del margen de la prueba 67 con la tabla T3 (dos
sucesores con pesos, sacada solo del escriba 1; q = 0,1, p = 0,5), sin copiar la primera palabra de la línea.
Como el texto generado no tiene párrafos, cada página artificial de 25 líneas se corta en párrafos con longitudes (en
líneas) sacadas al azar del reparto de los párrafos de Currier B.

Rasgos (19), con bandas como en la prueba 36 (mínimo y máximo de las tres ventanas de 10.000 palabras de A y B, más
y menos dos desviaciones típicas de 40 muestras de páginas de B al azar):
  - los 12 del tablero de la prueba 36;
  - 4 de las iniciales (pruebas 60 y 67): enlace, misma inicial frente a lo esperado, enlace sin parejas iguales y a dos líneas;
  - 3 nuevos de las pruebas 73-75: lo que añade el último signo de arriba a la inicial sabiendo la inicial de arriba
    (I(F;B|A), exceso), la divergencia del último signo entre líneas que cierran párrafo y las que no (exceso), y la
    información de la inicial con la longitud de la primera palabra (exceso). Nulos: 50 barajados o repartos.
Textos: César y Dante (los de la búsqueda) y los cuatro textos nuevos de la prueba 67, dos semillas cada uno.
Comparación: el mismo escriba sin la regla del margen. Prueba descriptiva, sin predicción registrada.

Uso:  python3 -I analisis/prueba_generador_completo.py <carpeta_proyecto>
"""
import collections
import csv
import json
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_reglas_combinadas as prc  # noqa: E402
import prueba_final_anterior as pfa  # noqa: E402

psc, pis = prc.psc, prc.psc.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261278
NULOS = 50
MUESTRAS = 40
TEXTOS = [("César", "Latín (César)"), ("Dante", "Italiano antiguo (Dante)"), ("Piamontés", "Piamontés antiguo"),
          ("Nissim", "Hebreo (Nissim de Gerona)"), ("Battuta", "Árabe (Ibn Battuta)"), ("Korkut", "Turco anatolio (Dede Korkut)")]
INICIALES = ["iniciales_bits", "misma_inicial_dif", "sin_iguales_bits", "iniciales_a2_bits"]
NUEVOS = ["final_arriba_bits", "cierre_ultimo_bits", "inicial_primera_bits"]


def nuevos(its, rs):
    """Los tres rasgos de las pruebas 73-75 (exceso sobre el nulo, bits)."""
    regs = pfa.registros(its)
    trios = lambda rr: [(r["F"], r["B"], r["A"]) for r in rr]
    real = pfa.info_cond(trios(regs))
    claves, ia, ib, vals = [r["pg"] for r in regs], [r["ia"] for r in regs], [r["ib"] for r in regs], [r["B"] for r in regs]
    nul = [pfa.info_cond(trios([{**r, "B": b} for r, b in zip(regs, pis.barajar_abajo(claves, ia, ib, vals, rs))]))
           for _ in range(NULOS)]
    out = {"final_arriba_bits": real - statistics.mean(nul)}
    # cierre de párrafo y último signo (líneas que no abren párrafo; reparto dentro de página × tramo de longitud)
    ls = [(k[0], pfa.tramo(len(L)), L[-1][-1], bool(k[2])) for k, L in its if L and not k[1]]
    out["cierre_ultimo_bits"] = exceso_reparto([s for _, _, s, _ in ls], [m for *_, m in ls], [(a, b) for a, b, _, _ in ls], rs)
    # inicial y longitud de la primera palabra (líneas interiores; reparto dentro de la página)
    li = [(k[0], L[0][0], len(L[0])) for k, L in its if L and not k[1] and not k[2]]
    t = terciles([n for *_, n in li])
    out["inicial_primera_bits"] = exceso_reparto([i for _, i, _ in li], t, [pg for pg, _, _ in li], rs)
    return out


def terciles(v):
    s = sorted(v)
    c1, c2 = s[len(s) // 3], s[2 * len(s) // 3]
    return [0 if x < c1 else 1 if x < c2 else 2 for x in v]


def info(x, y):
    return pfa.info(list(zip(x, y)))


def exceso_reparto(y, x, estratos, rs):
    """I(x; y) real menos la media con x repartida al azar dentro de cada estrato."""
    idx = collections.defaultdict(list)
    for i, e in enumerate(estratos):
        idx[e].append(i)
    real = info(x, y)
    nul = []
    for _ in range(NULOS):
        x2 = list(x)
        for ii in idx.values():
            for i, v in zip(ii, rs.sample([x[i] for i in ii], len(ii))):
                x2[i] = v
        nul.append(info(x2, y))
    return real - statistics.mean(nul)


def largos_parrafo():
    out, n, pg = [], 0, None
    for m, L in pis.pcl.todas:
        if m.get("L") != "B":
            continue
        if m["ini"] or m["folio"] != pg:
            if n:
                out.append(n)
            n = 0
        pg = m["folio"]
        n += 1
        if m["fin"]:
            out.append(n)
            n = 0
    return out


def con_parrafos(its, largos, rs):
    """Corta las páginas artificiales en párrafos con longitudes sacadas del reparto de Currier B."""
    out, i = [], 0
    while i < len(its):
        pg = its[i][0][0]
        j = i
        while j < len(its) and its[j][0][0] == pg:
            j += 1
        a = i
        while a < j:
            n = min(rs.choice(largos), j - a)
            for t in range(n):
                out.append(((pg, t == 0, t == n - 1), its[a + t][1]))
            a += n
        i = j
    return out


def medir_todo(pai, pes, tb, its, rs):
    m = tb.pcp.medir(its, rs)
    f = {r: float(m[r]) for r in tb.RASGOS}
    f.update({k: v for k, v in psc.medidas_iniciales(pai, pes, its, rs).items() if k in INICIALES})
    f.update(nuevos(its, rs))
    return f


def main():
    pai, ec, pes, tb, correr = prc.preparar()
    pai.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    rasgos = tb.RASGOS + INICIALES + NUEVOS
    # bandas
    paginas = collections.defaultdict(list)
    for m, L in pis.pcl.todas:
        if m.get("L") == "B" and L:
            paginas[m["folio"]].append(((m["folio"], m["ini"], m["fin"]), L))
    orden = list(paginas)
    rs_b = random.Random(SEED + 2)
    muestras = []
    for k in range(MUESTRAS):
        sel, n = set(), 0
        for p in rs_b.sample(orden, len(orden)):
            sel.add(p)
            n += sum(len(L) for _, L in paginas[p])
            if n >= 10000:
                break
        muestras.append(medir_todo(pai, pes, tb, [it for p in orden if p in sel for it in paginas[p]], rs))
        print(f"  muestra {k + 1}/{MUESTRAS}", flush=True) if k % 10 == 9 else None
    reales = [medir_todo(pai, pes, tb, its, rs) for x in "AB" for its in ec.voynich(x)]
    B = {}
    for r in rasgos:
        sd = statistics.stdev(m[r] for m in muestras)
        v = [m[r] for m in reales]
        B[r] = (min(v) - 2 * sd, statistics.median(v), max(v) + 2 * sd)
        print(f"banda {r:28} {B[r][0]:+9.4f} {B[r][1]:+9.4f} {B[r][2]:+9.4f}", flush=True)
    filas = [{"sistema": "banda", "texto": "", "semilla": "", **{r: f"{B[r][0]:.6g} a {B[r][2]:.6g}" for r in rasgos}}]
    filas += [{"sistema": "Voynich", "texto": n, "semilla": "", **m}
              for n, m in zip(["A", "B #1", "B #2"], reales)]
    # generador
    cand = psc.candidatos(pes)["1"]
    tabla = json.loads((RES / "prueba_ajuste_reglas_prediccion.json").read_text(encoding="utf-8"))["variantes"]["T3"]
    largos = largos_parrafo()
    tx = psc.textos(pai, TEXTOS)
    for sistema, q, p in (("Escriba de la prueba 36 + regla del margen (T3)", tabla["q"], tabla["p"]),
                          ("Escriba de la prueba 36 sin regla del margen", 0.0, 0.0)):
        for t, pal in tx.items():
            for s in range(2):
                semilla = SEED + 100 + 10 * len(t) + s
                its = con_parrafos(correr(cand, pal, random.Random(semilla), tabla["tabla"], q, p), largos, random.Random(semilla + 1))
                m = medir_todo(pai, pes, tb, its, rs)
                dentro = {r: B[r][0] <= m[r] <= B[r][2] for r in rasgos}
                fila = {"sistema": sistema, "texto": t, "semilla": semilla, **m,
                        "dentro_tablero": sum(dentro[r] for r in tb.RASGOS), "dentro_iniciales": sum(dentro[r] for r in INICIALES),
                        "dentro_nuevos": sum(dentro[r] for r in NUEVOS), "dentro_total": sum(dentro.values()),
                        "fuera": ",".join(r for r in rasgos if not dentro[r])}
                filas.append(fila)
                print(f"78 {sistema[:46]:46} {t:10} tablero {fila['dentro_tablero']}/12 iniciales {fila['dentro_iniciales']}/4 "
                      f"nuevos {fila['dentro_nuevos']}/3 total {fila['dentro_total']}/19  fuera: {fila['fuera']}", flush=True)
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / "prueba_generador_completo.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)
    # resumen por sistema y rasgo
    res = []
    for sistema in dict.fromkeys(f["sistema"] for f in filas[4:]):
        ff = [f for f in filas[4:] if f["sistema"] == sistema]
        for r in rasgos:
            res.append({"sistema": sistema, "rasgo": r, "banda_inferior": B[r][0], "banda_superior": B[r][2],
                        "mediana_voynich": B[r][1], "media_generador": statistics.mean(f[r] for f in ff),
                        "ejecuciones_dentro": sum(B[r][0] <= f[r] <= B[r][2] for f in ff), "ejecuciones": len(ff)})
        print(f"78 {sistema}: dentro de media {statistics.mean(f['dentro_total'] for f in ff):.1f}/19 "
              f"(tablero {statistics.mean(f['dentro_tablero'] for f in ff):.1f}, iniciales {statistics.mean(f['dentro_iniciales'] for f in ff):.1f}, "
              f"nuevos {statistics.mean(f['dentro_nuevos'] for f in ff):.1f})", flush=True)
    with (RES / "prueba_generador_completo_rasgos.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(res[0]))
        wr.writeheader()
        wr.writerows(res)


if __name__ == "__main__":
    main()
    print("FIN")
