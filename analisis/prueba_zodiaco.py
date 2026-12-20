"""Prueba 30: ¿son las etiquetas del zodíaco un CALENDARIO de días?

Las páginas del zodíaco (f70v-f73v) tienen un signo en el centro rodeado de figuras femeninas, cada una con una etiqueta.
Si las figuras fueran los días del mes y sus etiquetas los números o los nombres de esos días (un calendario de santos,
de días favorables...), habría unas 30 por signo y la misma etiqueta (o una muy parecida) aparecería en cada mes en la
misma posición. La prueba 6 vio que las etiquetas de una página se parecen entre sí; aquí se mira entre meses:

  A. Número de figuras con etiqueta por signo (Aries y Tauro están repartidos en dos páginas; se suman).
  B. Repetición entre meses: % de etiquetas que aparecen, iguales o con un signo de diferencia, entre las etiquetas de
     otro mes; frente a etiquetas falsas sacadas al azar, con la misma longitud, de las palabras del texto de los
     anillos de las mismas páginas.
  C. Posición: para cada pareja de etiquetas iguales o casi iguales en meses distintos, diferencia entre sus posiciones
     relativas en el mes (orden de la transliteración, de 0 a 1). En un calendario sería cercana a 0; se compara con el
     mismo cálculo tras barajar el orden de las etiquetas dentro de cada mes.
  En el CSV, «nulo_extremo» es el percentil 95 del nulo en B (cola alta) y el percentil 5 en C (cola baja).
  Control positivo: un calendario simulado con las etiquetas reales, en el que el día k de cada mes lleva la misma
  palabra base (retocada la mitad de las veces) en el 100 %, 50 % o 25 % de los días.

El orden de la transliteración sigue los anillos (de fuera adentro) y el sentido de las agujas del reloj desde las 9;
si el autor numeró los días de otro modo, la prueba C puede no verlo (límite declarado).

Uso:  python3 -I analisis/prueba_zodiaco.py <carpeta_proyecto>
"""
import collections
import csv
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hipotesis_sin_significado as h3  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261230
SIMS = 2000
SIGNO = {"f70v2": "Piscis", "f70v1": "Aries", "f71r": "Aries", "f71v": "Tauro", "f72r1": "Tauro", "f72r2": "Géminis",
         "f72r3": "Cáncer", "f72v3": "Leo", "f72v2": "Virgo", "f72v1": "Libra", "f73r": "Escorpio", "f73v": "Sagitario"}


def leer():
    etiquetas, anillos = collections.defaultdict(list), []
    for raw in h3.RAW.read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<(f\w+)\.(\d+),.(\w+)>\s+(.*)$", raw)
        if not m or m.group(1) not in SIGNO:
            continue
        ws = h3.limpiar_eva(m.group(4))
        if m.group(3) == "Lz" and ws:
            etiquetas[SIGNO[m.group(1)]].append("".join(ws))
        elif m.group(3).startswith("C"):
            anillos.extend(ws)
    return etiquetas, anillos


def cerca(a, b):
    return a == b or h3.dist1(a, b)


def repeticion(meses):
    """% de etiquetas con una igual o casi igual en otro mes."""
    nombres = list(meses)
    tot = hit = 0
    for i, a in enumerate(nombres):
        otras = [w for j, b in enumerate(nombres) if j != i for w in meses[b]]
        for w in meses[a]:
            tot += 1
            hit += any(cerca(w, v) for v in otras)
    return 100 * hit / tot


def desfase(meses):
    """Diferencia media de posición relativa entre parejas iguales o casi iguales de meses distintos."""
    nombres, difs = list(meses), []
    for i, a in enumerate(nombres):
        for b in nombres[i + 1:]:
            la, lb = meses[a], meses[b]
            for p, w in enumerate(la):
                for q, v in enumerate(lb):
                    if cerca(w, v):
                        difs.append(abs(p / (len(la) - 1) - q / (len(lb) - 1)))
    return (sum(difs) / len(difs) if difs else float("nan")), len(difs)


def prueba_posicion(meses, rs):
    real, n = desfase(meses)
    nulo = []
    for _ in range(SIMS // 4):
        b = {k: rs.sample(v, len(v)) for k, v in meses.items()}
        nulo.append(desfase(b)[0])
    nulo.sort()
    p = (1 + sum(x <= real for x in nulo)) / (1 + len(nulo))
    return real, n, sum(nulo) / len(nulo), nulo[int(0.05 * len(nulo))], p


def calendario(meses, frac, rs):
    """Calendario simulado: el día k lleva la palabra base k (retocada la mitad de las veces) en una fracción de días."""
    pool = [w for v in meses.values() for w in v]
    base = [rs.choice(pool) for _ in range(30)]
    dias = set(rs.sample(range(30), round(30 * frac)))
    out = {}
    for k, v in meses.items():
        nuevo = list(v)
        for d in range(len(nuevo)):
            if d in dias:
                w = base[d]
                nuevo[d] = h3.mutar(w, rs) if rs.random() < 0.5 else w
        out[k] = nuevo
    return out


if __name__ == "__main__":
    rs = random.Random(SEED)
    h3.rs = random.Random(SEED + 1)
    meses, anillos = leer()
    filas = []
    cuenta = {k: len(v) for k, v in meses.items()}
    print("A. figuras con etiqueta por signo:", cuenta)

    # B. repetición entre meses frente a etiquetas falsas sacadas del texto de los anillos
    real_b = repeticion(meses)
    por_largo = collections.defaultdict(list)
    for w in anillos:
        por_largo[len(w)].append(w)

    def falsa(w):
        for d in (0, 1, -1, 2, -2):
            if por_largo.get(len(w) + d):
                return rs.choice(por_largo[len(w) + d])
        return rs.choice(anillos)
    nulo_b = sorted(repeticion({k: [falsa(w) for w in v] for k, v in meses.items()}) for _ in range(200))
    p_b = (1 + sum(x >= real_b for x in nulo_b)) / (1 + len(nulo_b))
    filas.append({"medida": "B. Etiquetas con una igual o casi igual en otro mes (%)", "real": real_b,
                  "nulo_medio": sum(nulo_b) / len(nulo_b), "nulo_extremo": nulo_b[int(0.95 * len(nulo_b))],
                  "p": p_b, "parejas": ""})
    print(filas[-1], flush=True)

    # C. posición
    r, n, nm, n5, p = prueba_posicion(meses, rs)
    filas.append({"medida": "C. Desfase de posición entre parejas parecidas (real)", "real": r, "nulo_medio": nm,
                  "nulo_extremo": n5, "p": p, "parejas": n})
    print(filas[-1], flush=True)
    for frac in (1.0, 0.5, 0.25):
        rs_c = random.Random(SEED + int(100 * frac))
        res = [prueba_posicion(calendario(meses, frac, rs_c), rs_c) for _ in range(5)]
        filas.append({"medida": f"Control positivo: calendario en el {int(100 * frac)} % de los días",
                      "real": sum(x[0] for x in res) / 5, "nulo_medio": sum(x[2] for x in res) / 5,
                      "nulo_extremo": sum(x[3] for x in res) / 5, "p": max(x[4] for x in res),
                      "parejas": sum(x[1] for x in res) / 5, "detectado_p05": sum(x[4] < 0.05 for x in res)})
        print(filas[-1], flush=True)

    with (RES / "prueba_zodiaco.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=["medida", "real", "nulo_medio", "nulo_extremo", "p", "parejas", "detectado_p05"])
        wr.writeheader()
        wr.writerows(filas)
    (RES / "prueba_zodiaco_etiquetas.json").write_text(json.dumps({"semilla": SEED, "figuras_por_signo": cuenta,
                                                                    "etiquetas": meses}, ensure_ascii=False, indent=1))
    print("FIN")
