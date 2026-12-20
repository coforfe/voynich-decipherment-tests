"""Prueba 36: TABLERO CONJUNTO Y BÚSQUEDA DE PARÁMETROS.

Hasta aquí cada sistema se comparaba rasgo a rasgo con tres ventanas del Voynich. Aquí:

1. Bandas. Para doce rasgos, la banda va del mínimo al máximo de las tres ventanas reales de 10.000 palabras (A, B #1,
   B #2), ampliada en dos desviaciones típicas del ruido de muestreo, que se estima con 40 muestras de unas 10.000
   palabras de Voynich B (páginas elegidas al azar). Las muestras al azar se solapan mucho entre sí y mezclan
   secciones, así que por sí solas dan bandas demasiado estrechas (las ventanas seguidas de B caen fuera). Rasgos:
   vocabulario, longitud media, h2, repeticiones por mil, palabras
   parecidas cerca, efecto de inicio y de final de línea, orden controlado, letras de contacto, parejas repetidas en
   la página y cruce de línea en letras y en palabras.
2. Tablero. Para cada sistema ya medido (pruebas 26, 28, 31, 32 y 34), cuántos rasgos caen dentro de la banda.
3. Búsqueda. Sorteo de 300 combinaciones de parámetros del escriba de las pruebas 32-34 (nulas, ventana de copia,
   retoque, encaje, abreviatura final, letras sueltas, cortes de línea), cifrando César; distancia a las bandas (cuánto
   se sale cada rasgo, en anchos de banda). Después, 100 variaciones de las 10 mejores. Comprobación: las 5 mejores se
   vuelven a generar con Dante y con otras semillas (texto y azar que la búsqueda no vio).

Uso:  python3 -I analisis/prueba_tablero_busqueda.py <carpeta_proyecto>
"""
import csv
import json
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402

pcp, pn, pcl, pe, h3 = ec.pcp, ec.pn, ec.pcl, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261236
N = 10000
RASGOS = ["vocab", "long_media", "h2", "repes_por_mil", "vecinos_razon", "efecto_linea", "efecto_final",
          "orden_controlado_bits", "contacto_bits", "pares_repetidos_pagina_pct", "cruce_letras_bits", "cruce_palabras_bits"]
SORTEOS, AFINAR, MEJORES = 300, 100, 5


def bandas(rs):
    paginas = {}
    for m, L in pcl.todas:
        if m.get("L") == "B" and L:
            paginas.setdefault(m["folio"], []).append(((m["folio"], m["ini"], m["fin"]), L))
    orden = list(paginas)
    medidas = []
    for _ in range(40):
        sel, n = set(), 0
        for p in rs.sample(orden, len(orden)):
            sel.add(p)
            n += sum(len(L) for _, L in paginas[p])
            if n >= N:
                break
        items = [it for p in orden if p in sel for it in paginas[p]]
        medidas.append(pcp.medir(items, rs))
    reales = [pcp.medir(its, rs) for x in "AB" for its in ec.voynich(x)]
    out = {}
    for r in RASGOS:
        sd = statistics.stdev(m[r] for m in medidas)
        v = [m[r] for m in reales]
        out[r] = (min(v) - 2 * sd, statistics.median(v), max(v) + 2 * sd)
    return out


def dentro(m, B):
    return {r: B[r][0] <= float(m[r]) <= B[r][2] for r in RASGOS if m.get(r) not in (None, "")}


def distancia(m, B):
    d = 0.0
    for r in RASGOS:
        lo, med, hi = B[r]
        hw = max((hi - lo) / 2, 0.05 * abs(med), 1e-3)
        d += max(0.0, abs(float(m[r]) - (lo + hi) / 2) - (hi - lo) / 2) / hw
    return d


def sortear(rs):
    return {"p_copia": rs.uniform(0, 0.6), "ventana": rs.choice([8, 20, 50, 300]), "p_local": rs.uniform(0, 0.5),
            "p_ini": rs.uniform(0, 0.8), "p_retoque": rs.uniform(0, 0.7), "encaje": rs.choice([1, 2, 4, 8]),
            "p_abrev": rs.uniform(0, 0.6), "p_unigrama": rs.uniform(0.2, 0.8), "modo": rs.choice(["libre", "palabra"])}


def variar(p, rs):
    q = dict(p)
    for k in rs.sample(list(q), 3):
        if k == "ventana":
            q[k] = rs.choice([8, 20, 50, 300])
        elif k == "encaje":
            q[k] = rs.choice([1, 2, 4, 8])
        elif k == "modo":
            q[k] = rs.choice(["libre", "palabra"])
        else:
            lim = {"p_copia": 0.6, "p_local": 0.5, "p_ini": 0.8, "p_retoque": 0.7, "p_abrev": 0.6, "p_unigrama": 0.8}[k]
            q[k] = min(lim, max(0.0 if k != "p_unigrama" else 0.2, q[k] + rs.gauss(0, 0.08)))
    return q


def generar(p, pal, rs):
    kw = {k: v for k, v in p.items() if k != "modo"}
    return ec.items_de(ec.Escriba(rs, **kw).cifrar([pal], p["modo"]))


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs_m = random.Random(SEED + 1)
    B = bandas(random.Random(SEED + 2))
    print("bandas (mínimo - 2 sd, mediana, máximo + 2 sd) de las ventanas de A y B:")
    for r in RASGOS:
        print(f"  {r:28} {B[r][0]:9.3f} {B[r][1]:9.3f} {B[r][2]:9.3f}")
    filas_b = [{"rasgo": r, "inferior": B[r][0], "mediana": B[r][1], "superior": B[r][2]} for r in RASGOS]

    # --- tablero de los sistemas ya medidos
    tablero = []
    FUENTES = [("26", "prueba_generador_combinado.csv", "texto"), ("28", "prueba_naibbe.csv", "texto"),
               ("31", "prueba_clave_por_linea.csv", "variante"), ("32", "prueba_autoclave_autocopia.csv", "variante"),
               ("34", "prueba_mecanismos_escriba.csv", "variante")]
    for prueba, f, col in FUENTES:
        grupos = {}
        for r in csv.DictReader((RES / f).open(encoding="utf-8")):
            if r["tipo"] == "Voynich" or r.get("variante") == "Voynich":
                continue
            g = r[col].split(" #")[0].split(" · ")[0] if col == "texto" else r[col]
            grupos.setdefault(g, []).append(r)
        for g, rr in grupos.items():
            ds = [dentro(r, B) for r in rr]
            nmed = max(len(d) for d in ds)
            cuenta = [sum(d.values()) for d in ds]
            siempre_fuera = [k for k in ds[0] if not any(d.get(k) for d in ds)]
            tablero.append({"prueba": prueba, "sistema": g, "replicas": len(rr), "rasgos_medidos": nmed,
                            "dentro_medio": sum(cuenta) / len(cuenta), "dentro_max": max(cuenta),
                            "fuera": ",".join(siempre_fuera)})
    tablero.sort(key=lambda t: -t["dentro_medio"])
    for t in tablero[:12]:
        print(f"  {t['prueba']:>3} {t['sistema'][:44]:44} {t['dentro_medio']:.1f}/{t['rasgos_medidos']} "
              f"(máx {t['dentro_max']}) fuera siempre: {t['fuera']}")

    # --- búsqueda
    reales = {n: (f, d) for n, f, d in pe.REALES}
    cesar = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales["Latín (César)"])[:9000]) if w]
    dante = [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales["Italiano antiguo (Dante)"])[:9000]) if w]
    rs_s = random.Random(SEED + 3)
    sorteos = []

    def probar(p, fase):
        m = pcp.medir(generar(p, cesar, random.Random(rs_s.randrange(10 ** 9))), rs_m)
        d = dentro(m, B)
        sorteos.append({"fase": fase, **p, "distancia": distancia(m, B), "dentro": sum(d.values()),
                        **{r: m[r] for r in RASGOS}})
        return sorteos[-1]

    for k in range(SORTEOS):
        s = probar(sortear(rs_s), "sorteo")
        if k % 50 == 49:
            mejor = min(sorteos, key=lambda x: x["distancia"])
            print(f"  {k + 1} sorteos; mejor distancia {mejor['distancia']:.2f}, dentro {mejor['dentro']}/12", flush=True)
    for k in range(AFINAR):
        top = sorted(sorteos, key=lambda x: x["distancia"])[:10]
        base = {c: top[k % 10][c] for c in ("p_copia", "ventana", "p_local", "p_ini", "p_retoque", "encaje", "p_abrev",
                                           "p_unigrama", "modo")}
        probar(variar(base, rs_s), "afinado")
    top = sorted(sorteos, key=lambda x: x["distancia"])[:MEJORES]
    print("mejores:")
    comprob = []
    for j, t in enumerate(top):
        p = {c: t[c] for c in ("p_copia", "ventana", "p_local", "p_ini", "p_retoque", "encaje", "p_abrev", "p_unigrama", "modo")}
        print(f"  #{j + 1} dist {t['distancia']:.2f} dentro {t['dentro']}/12 {json.dumps({k: round(v, 2) if isinstance(v, float) else v for k, v in p.items()})}")
        for texto, pal in (("César", cesar), ("Dante", dante)):
            for i in range(3):
                m = pcp.medir(generar(p, pal, random.Random(SEED + 900 + 10 * j + i + (5 if texto == "Dante" else 0))), rs_m)
                d = dentro(m, B)
                comprob.append({"candidato": j + 1, "texto": texto, "replica": i + 1, **p, "distancia": distancia(m, B),
                                "dentro": sum(d.values()), "fuera": ",".join(r for r, ok in d.items() if not ok),
                                **{r: m[r] for r in RASGOS}})
                print(f"     {texto} #{i + 1}: dist {comprob[-1]['distancia']:.2f} dentro {comprob[-1]['dentro']}/12 "
                      f"fuera: {comprob[-1]['fuera']}", flush=True)

    for nombre, filas in (("prueba_tablero_bandas.csv", filas_b), ("prueba_tablero_sistemas.csv", tablero),
                          ("prueba_busqueda_sorteos.csv", sorteos), ("prueba_busqueda_comprobacion.csv", comprob)):
        with (RES / nombre).open("w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
            wr.writeheader()
            wr.writerows(filas)
    print("FIN")
