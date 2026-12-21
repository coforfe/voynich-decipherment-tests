"""Prueba 73: ¿DEPENDE LA INICIAL DE LA LÍNEA DE CÓMO ACABA LA LÍNEA ANTERIOR?

Las pruebas 39-71 miden la regla del margen entre la inicial de una línea y la de la siguiente. Si la inicial dependiera
en realidad del FINAL de la línea de arriba (lo que se escribió justo antes de saltar de línea), la regla sería de
contacto a través del salto y no de margen. Con las parejas de líneas seguidas del mismo párrafo (Currier A y B):

  A. Información (bits, menos la media de 200 barajados de las líneas de abajo dentro de la página, barajado corregido
     de la prueba 59) entre la inicial de abajo (B) y:
       inicial de arriba (A) · último signo de arriba (F) · última palabra de arriba (W, las 40 más frecuentes; el resto
       como «otra»);
     y la información condicionada: lo que añade F sabiendo A, I(F; B | A), y lo que añade A sabiendo F, I(A; B | F).
     Si la regla es de margen, I(A; B | F) ≈ I(A; B) y I(F; B | A) ≈ 0.
     Control: los manuscritos latinos de CREMMA en sus líneas reales (prueba 62), donde un salto de línea corta a veces
     palabras.
  B. ¿Cambia el final de línea si el párrafo sigue? Último signo de las líneas que cierran párrafo frente a las que no
     (sin la primera línea de cada párrafo), con el reparto de esa marca al azar entre las líneas de la misma página y del
     mismo tramo de longitud (en palabras: ≤ 4, 5-7, 8-10, ≥ 11), 2000 veces. Medida: divergencia entre los dos
     repartos del último signo (bits) y, para cada signo frecuente, la diferencia en puntos porcentuales. Es una
     repetición independiente (código propio, sin usar el de su autor) de la observación de A. Bouchard (Round 7, 2026)
     de que en Currier B la frecuencia de dos signos finales depende de si el párrafo sigue.

Uso:  python3 -I analisis/prueba_final_anterior.py <carpeta_proyecto>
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
import prueba_latin_abreviado as pla  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261273
BARAJADOS = 200
PERMUTACIONES = 2000
PALABRAS = 40
MIN_SIGNO = 0.02


def info(pares):
    """Información mutua (bits) de una lista de parejas (x, y)."""
    n = len(pares)
    c, cx, cy = collections.Counter(pares), collections.Counter(x for x, _ in pares), collections.Counter(y for _, y in pares)
    return sum(v / n * math.log2(v * n / (cx[x] * cy[y])) for (x, y), v in c.items())


def info_cond(trios):
    """I(X; Y | Z) en bits, de una lista de (x, y, z)."""
    n = len(trios)
    por_z = collections.defaultdict(list)
    for x, y, z in trios:
        por_z[z].append((x, y))
    return sum(len(v) / n * info(v) for v in por_z.values() if len(v) > 1)


def registros(its):
    """Por pareja de líneas seguidas: página, índices, A, F, W, B."""
    par = pis.parejas(its)
    out = []
    for p in par:
        arriba = its[p.ia][1]
        out.append({"pg": p[0], "ia": p.ia, "ib": p.ib, "A": p[1], "F": arriba[-1][-1], "W": arriba[-1], "B": p[2]})
    return out


def medidas(regs, palabras):
    W = [r["W"] if r["W"] in palabras else "·otra" for r in regs]
    A, F, B = [r["A"] for r in regs], [r["F"] for r in regs], [r["B"] for r in regs]
    return {"I(A;B)": info(list(zip(A, B))), "I(F;B)": info(list(zip(F, B))), "I(W;B)": info(list(zip(W, B))),
            "I(F;B|A)": info_cond(list(zip(F, B, A))), "I(A;B|F)": info_cond(list(zip(A, B, F))),
            "I(W;B|A)": info_cond(list(zip(W, B, A)))}


def parte_a(nombre, its, rs):
    regs = registros(its)
    palabras = {w for w, _ in collections.Counter(r["W"] for r in regs).most_common(PALABRAS)}
    real = medidas(regs, palabras)
    claves, ids_a, ids_b, vals = [r["pg"] for r in regs], [r["ia"] for r in regs], [r["ib"] for r in regs], [r["B"] for r in regs]
    nul = collections.defaultdict(list)
    for _ in range(BARAJADOS):
        abajo = pis.barajar_abajo(claves, ids_a, ids_b, vals, rs)
        for k, v in medidas([{**r, "B": b} for r, b in zip(regs, abajo)], palabras).items():
            nul[k].append(v)
    filas = []
    for k, v in real.items():
        mu, sd = statistics.mean(nul[k]), statistics.stdev(nul[k])
        filas.append({"texto": nombre, "parte": "A", "medida": k, "parejas": len(regs), "bits_real": v,
                      "bits_exceso": v - mu, "z": (v - mu) / sd if sd else float("nan")})
    ab = next(f for f in filas if f["medida"] == "I(A;B)")["bits_exceso"]
    for f in filas:
        f["parte_del_enlace_pct"] = 100 * f["bits_exceso"] / ab if ab > 0 else ""
        print(f"73a {nombre:34} {f['medida']:9} exceso {f['bits_exceso']:+.4f} bits (z {f['z']:5.1f})"
              + (f"  {f['parte_del_enlace_pct']:6.1f} % del enlace A→B" if ab > 0 else ""), flush=True)
    return filas


def tramo(n):
    return 0 if n <= 4 else 1 if n <= 7 else 2 if n <= 10 else 3


def parte_b(nombre, its, rs):
    lineas = [(k[0], tramo(len(L)), L[-1][-1], bool(k[2])) for k, L in its if L and not k[1]]
    signos_c = collections.Counter(s for _, _, s, _ in lineas)
    n = len(lineas)
    signos = sorted(s for s, v in signos_c.items() if v / n >= MIN_SIGNO)

    def reparto(marcas):
        c = {True: collections.Counter(), False: collections.Counter()}
        for (_, _, s, _), m in zip(lineas, marcas):
            c[m][s if s in signos else "·raro"] += 1
        return c

    def divergencia(c):
        nt, nf = sum(c[True].values()), sum(c[False].values())
        tot = c[True] + c[False]
        N = nt + nf
        return sum(v / N * math.log2(v * N / (tot[s] * (nt if m else nf))) for m in (True, False) for s, v in c[m].items() if v)

    def difs(c):
        nt, nf = sum(c[True].values()), sum(c[False].values())
        return {s: 100 * (c[True][s] / nt - c[False][s] / nf) for s in signos}

    real_m = [m for *_, m in lineas]
    c_real = reparto(real_m)
    d_real, dif_real = divergencia(c_real), difs(c_real)
    estratos = collections.defaultdict(list)
    for i, (pg, t, _, _) in enumerate(lineas):
        estratos[(pg, t)].append(i)
    nul_d, nul_dif = [], collections.defaultdict(list)
    for _ in range(PERMUTACIONES):
        marcas = list(real_m)
        for idx in estratos.values():
            vals = rs.sample([real_m[i] for i in idx], len(idx))
            for i, v in zip(idx, vals):
                marcas[i] = v
        c = reparto(marcas)
        nul_d.append(divergencia(c))
        for s, v in difs(c).items():
            nul_dif[s].append(v)
    mu, sd = statistics.mean(nul_d), statistics.stdev(nul_d)
    filas = [{"texto": nombre, "parte": "B", "medida": "divergencia del último signo: cierra párrafo / sigue",
              "parejas": n, "bits_real": d_real, "bits_exceso": d_real - mu, "z": (d_real - mu) / sd,
              "p": (1 + sum(x >= d_real for x in nul_d)) / (1 + len(nul_d)), "cierran": sum(real_m)}]
    print(f"73b {nombre:34} divergencia {d_real:.4f} (azar {mu:.4f}±{sd:.4f}, z {(d_real - mu) / sd:.1f}); "
          f"{sum(real_m)} líneas que cierran párrafo de {n}", flush=True)
    for s in signos:
        m, d = statistics.mean(nul_dif[s]), statistics.stdev(nul_dif[s])
        z = (dif_real[s] - m) / d if d else float("nan")
        filas.append({"texto": nombre, "parte": "B", "medida": f"último signo «{s}»: cierra − sigue (puntos)",
                      "parejas": n, "bits_real": "", "bits_exceso": "", "z": z,
                      "p": (1 + sum(abs(x - m) >= abs(dif_real[s] - m) for x in nul_dif[s])) / (1 + len(nul_dif[s])),
                      "diferencia_puntos": dif_real[s], "diferencia_azar": m,
                      "pct_cierran": 100 * c_real[True][s] / max(1, sum(c_real[True].values())),
                      "pct_siguen": 100 * c_real[False][s] / max(1, sum(c_real[False].values()))})
        print(f"73b {nombre:34}   «{s}» cierra {filas[-1]['pct_cierran']:5.1f} % / sigue {filas[-1]['pct_siguen']:5.1f} %  "
              f"dif {dif_real[s]:+5.1f} (azar {m:+5.1f}, z {z:+5.1f})", flush=True)
    return filas


def main():
    rs = random.Random(SEED)
    filas = []
    textos = [(f"Voynich, Currier {x}", [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas
                                           if m.get("L") == x]) for x in "AB"]
    textos.append(("Latín, manuscritos de CREMMA", pla.corpus()))
    for nombre, its in textos:
        filas += parte_a(nombre, its, rs)
    for nombre, its in textos:
        filas += parte_b(nombre, its, rs)
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / "prueba_final_anterior.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
