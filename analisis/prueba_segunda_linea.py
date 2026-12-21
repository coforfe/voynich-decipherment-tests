"""Prueba 75: ¿POR QUÉ PREFIEREN CIERTAS INICIALES LA SEGUNDA LÍNEA DEL PÁRRAFO Y LAS LÍNEAS DE OTRA LONGITUD?

Quedaban dos efectos pequeños sin explicar: la inicial depende algo del lugar en el párrafo más allá de lo que da la
cadena de parejas (prueba 58: 0,016 bits en A, z 2,6) y de la longitud de la propia línea más allá de la de arriba y de
si cierra el párrafo (prueba 54: 0,017 bits en B, z 3,3). Líneas de párrafo de Currier A y B; información en bits menos
la media de 2000 repartos al azar de la variable entre las líneas de cada estrato.

  A. SEGUNDA LÍNEA. Inicial de la 2.ª línea del párrafo frente a la de las líneas interiores (3.ª o más, sin la última):
       A1  sin más (reparto dentro de la página);
       A2  descontando la inicial de la línea de arriba (reparto dentro de página × inicial de arriba). Si A2 ≈ 0, la
           preferencia de la 2.ª línea es solo la tabla de parejas aplicada a la primera línea, que suele empezar por un
           signo de patas;
       A3  descontando además la longitud (tramos de palabras: ≤ 6, 7-9, ≥ 10).
  B. LONGITUD. Inicial frente al tramo de longitud de la línea (líneas que no abren ni cierran párrafo; reparto dentro de
     página × tramo de longitud de la línea de arriba):
       B1  longitud en signos de toda la línea (terciles de cada grupo);
       B2  longitud en signos SIN la primera palabra. Si B2 ≈ 0, la longitud «depende» de la inicial solo porque la
           primera palabra de cada inicial tiene otra longitud (las palabras con q son largas);
       B3  longitud de la primera palabra (para ver cuánto pesa).

Uso:  python3 -I analisis/prueba_segunda_linea.py <carpeta_proyecto>
"""
import collections
import csv
import math
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_iniciales_secciones as pis  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261275
PERMUTACIONES = 2000
MIN_INICIAL = 0.02


def parrafos(lengua):
    its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas if m.get("L") == lengua]
    out, actual = [], []
    for k, L in its:
        if k[1] or not actual or actual[-1][0][0] != k[0]:
            actual = []
        actual.append((k, L))
        if k[2]:
            if all(L_ for _, L_ in actual):
                out.append(actual)
            actual = []
    return out


def tramo_palabras(n):
    return 0 if n <= 6 else 1 if n <= 9 else 2


def info_estratos(x, y, estratos_de):
    """I(X; Y | estrato) en bits."""
    n = len(x)
    grupos = collections.defaultdict(list)
    for xi, yi, e in zip(x, y, estratos_de):
        grupos[e].append((xi, yi))
    total = 0.0
    for v in grupos.values():
        m = len(v)
        c, cx, cy = collections.Counter(v), collections.Counter(a for a, _ in v), collections.Counter(b for _, b in v)
        total += m / n * sum(k / m * math.log2(k * m / (cx[a] * cy[b])) for (a, b), k in c.items())
    return total


def exceso(nombre, x, y, estratos, rs, etiqueta):
    """Información entre x (variable a repartir) e y (inicial), dentro de los estratos; nulo: x repartida en cada estrato."""
    real = info_estratos(x, y, estratos)
    idx = collections.defaultdict(list)
    for i, e in enumerate(estratos):
        idx[e].append(i)
    nul = []
    for _ in range(PERMUTACIONES):
        x2 = list(x)
        for ii in idx.values():
            vals = rs.sample([x[i] for i in ii], len(ii))
            for i, v in zip(ii, vals):
                x2[i] = v
        nul.append(info_estratos(x2, y, estratos))
    mu, sd = statistics.mean(nul), statistics.stdev(nul)
    z = (real - mu) / sd if sd else float("nan")
    p = (1 + sum(v >= real for v in nul)) / (1 + PERMUTACIONES)
    print(f"75 {nombre:10} {etiqueta:72} exceso {real - mu:+.4f} bits (z {z:+5.1f}, p {p:.4f})  n {len(x)}", flush=True)
    return {"grupo": nombre, "medida": etiqueta, "lineas": len(x), "bits_real": real, "bits_exceso": real - mu, "z": z, "p": p}


def agrupar_iniciales(ini):
    c = collections.Counter(ini)
    n = len(ini)
    return [i if c[i] / n >= MIN_INICIAL else "·rara" for i in ini]


def terciles(v):
    s = sorted(v)
    c1, c2 = s[len(s) // 3], s[2 * len(s) // 3]
    return [0 if x < c1 else 1 if x < c2 else 2 for x in v]


def diferencias_segunda(nombre, ini, es2):
    c2 = collections.Counter(i for i, s in zip(ini, es2) if s)
    ci = collections.Counter(i for i, s in zip(ini, es2) if not s)
    n2, ni = sum(c2.values()), sum(ci.values())
    difs = sorted(((100 * (c2[i] / n2 - ci[i] / ni), i) for i in sorted(set(ini))), key=lambda t: -abs(t[0]))[:4]
    return "; ".join(f"«{i}» {d:+.1f} puntos" for d, i in difs)


def main():
    rs = random.Random(SEED)
    filas = []
    for x in "AB":
        nombre = f"Currier {x}"
        ps = parrafos(x)
        # A: 2.ª línea frente a interiores
        ini, es2, pg, arriba, largo = [], [], [], [], []
        for p in ps:
            for j in range(1, len(p) - 1):
                (k, L), (_, La) = p[j], p[j - 1]
                ini.append(L[0][0])
                es2.append(j == 1)
                pg.append(k[0])
                arriba.append(La[0][0])
                largo.append(tramo_palabras(len(L)))
        ini = agrupar_iniciales(ini)
        arriba_g = agrupar_iniciales(arriba)
        nota = diferencias_segunda(nombre, ini, es2)
        for etiqueta, estr in (("A1 2.ª línea / interiores (dentro de la página)", pg),
                               ("A2 … descontando la inicial de arriba", list(zip(pg, arriba_g))),
                               ("A3 … descontando la inicial de arriba y la longitud", list(zip(pg, arriba_g, largo)))):
            f = exceso(nombre, es2, ini, estr, rs, etiqueta)
            f["nota"] = nota if etiqueta.startswith("A1") else ""
            f["lineas_segunda"] = sum(es2)
            filas.append(f)
        # B: longitud
        ini_b, pg_b, arr_b, sig, sig_resto, prim = [], [], [], [], [], []
        for p in ps:
            for j in range(1, len(p) - 1):
                (k, L), (_, La) = p[j], p[j - 1]
                ini_b.append(L[0][0])
                pg_b.append(k[0])
                arr_b.append(tramo_palabras(len(La)))
                sig.append(sum(map(len, L)))
                sig_resto.append(sum(map(len, L[1:])))
                prim.append(len(L[0]))
        ini_b = agrupar_iniciales(ini_b)
        estr = list(zip(pg_b, arr_b))
        for etiqueta, v in (("B1 inicial / longitud de la línea en signos (terciles)", sig),
                            ("B2 inicial / longitud sin la primera palabra (terciles)", sig_resto),
                            ("B3 inicial / longitud de la primera palabra (terciles)", prim)):
            f = exceso(nombre, terciles(v), ini_b, estr, rs, etiqueta)
            filas.append(f)
        medias = collections.defaultdict(list)
        for i, s, r in zip(ini_b, sig, sig_resto):
            medias[i].append((s, r))
        nota = "; ".join(f"«{i}» {statistics.mean(a for a, _ in v):.1f}/{statistics.mean(b for _, b in v):.1f}"
                         for i, v in sorted(medias.items(), key=lambda kv: -len(kv[1]))[:6])
        filas[-3]["nota"] = "signos por línea, toda / sin la 1.ª palabra: " + nota
        print(f"75 {nombre:10} {filas[-3]['nota']}", flush=True)
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / "prueba_segunda_linea.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
