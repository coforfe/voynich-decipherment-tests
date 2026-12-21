"""Prueba 83, ANÁLISIS AÑADIDO TRAS VER LOS DATOS: ¿la primera palabra se retoca o se elige?

El gesto de la prueba 83 (poner un signo delante de la primera palabra) arregla el principio de línea pero crea palabras
nuevas. Aquí se mira si las primeras palabras de línea del Voynich son palabras corrientes del resto del texto:
  - conocida: % de primeras palabras (líneas que no abren párrafo) que aparecen también en otra posición de la ventana;
    referencia: el mismo % para la palabra del centro de la línea, que aparezca en otra línea y fuera del principio;
  - con signo sobrante: lo mismo solo en las que empiezan por un signo de la lista del gesto (escriba 1);
  - sin el primer signo: % de esas que, quitado el primer signo, son una palabra del texto (lo que dejaría el gesto);
  - las dos últimas, también en las palabras del centro de la línea que empiezan por esos signos (referencia).
Ventanas de 10.000 palabras del Voynich y las 12 ejecuciones de la fase «comprobar» de cada variante.

Uso:  python3 -I analisis/prueba_gesto_inicio_adicional.py <carpeta_proyecto>
"""
import collections
import json
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_gesto_inicio as g83  # noqa: E402


def medir(its, signos):
    otras = collections.Counter(w for _, L in its for w in L[1:])
    todas = collections.Counter(w for _, L in its for w in L)
    ls = [L for k, L in its if len(L) >= 3 and not k[1]]
    prim, cen = [L[0] for L in ls], [L[len(L) // 2] for L in ls]
    sob = [w for w in prim if w[0] in signos and len(w) > 1]
    csob = [w for w in cen if w[0] in signos and len(w) > 1]
    pct = lambda v: 100 * sum(v) / len(v)   # noqa: E731
    return {"primeras": len(prim), "conocida_primera_pct": pct([otras[w] > 0 for w in prim]),
            "conocida_centro_pct": pct([otras[w] > 1 for w in cen]), "con_signo_sobrante": len(sob),
            "conocida_sobrante_pct": pct([otras[w] > 0 for w in sob]),
            "sin_primer_signo_pct": pct([todas[w[1:]] > 0 for w in sob]),
            "centro_sobrante": len(csob), "centro_sobrante_conocida_pct": pct([otras[w] > 1 for w in csob]),
            "centro_sobrante_sin_primer_signo_pct": pct([todas[w[1:]] > 0 for w in csob])}


def tarea(a):
    corto, largo, modo, e, sem = a
    E = g83.entorno()
    E["pai"].h3.rs = random.Random(sem + 3)
    if corto not in E["textos"]:
        E["textos"].update(g83.psc.textos(E["pai"], [(corto, largo)]))
    its = g83.pgc.con_parrafos(E["correr"](E["textos"][corto], random.Random(sem), modo, e), E["largos"], random.Random(sem + 1))
    return {"sistema": modo if e else "sin gesto", "texto": corto, **medir(its, set(E["pesos"]))}


if __name__ == "__main__":
    doc = json.loads(g83.PRED.read_text(encoding="utf-8"))
    E = g83.entorno()
    filas = [{"sistema": "Voynich", "texto": f"{x} #{i + 1}", **medir(its, set(E["pesos"]))}
             for x in "AB" for i, its in enumerate(E["ec"].voynich(x))]
    tareas = [(c, l, m, e, g83.semilla(2, c, s, i)) for m, e in (("D", doc["e"]["D"]), ("C", doc["e"]["C"]), ("D", 0.0))
              for i, (c, l) in enumerate(g83.NUEVOS) for s in range(2)]
    with ProcessPoolExecutor(g83.PROCESOS) as ex:
        filas += list(ex.map(tarea, tareas))
    g83.escribir("prueba_gesto_inicio_adicional.csv", filas)
    for s in ("Voynich", "D", "C", "sin gesto"):
        ff = [f for f in filas if f["sistema"] == s]
        print(s, {k: f"{statistics.mean(f[k] for f in ff):.1f} ({min(f[k] for f in ff):.0f}-{max(f[k] for f in ff):.0f})" for k in list(ff[0])[2:]})
    print("FIN")
