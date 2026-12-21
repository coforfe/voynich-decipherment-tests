"""Prueba 81: EL ÚLTIMO SIGNO DE LA LÍNEA QUE CIERRA PÁRRAFO, POR ESCRIBA Y SECCIÓN.

La prueba 73 (parte B) vio que en Currier B la línea que cierra párrafo acaba en otro signo que la que sigue (más «y»,
menos «m»; z 5,0), y en Currier A apenas (z 1,9). Aquí se separa por grupo de escriba, sección y lengua (los grupos con
al menos 30 líneas que cierran párrafo) para ver si es un hábito común, como la tabla de iniciales, o cosa de un grupo:
  1. en cada grupo, divergencia entre el último signo de las líneas que cierran párrafo y el de las que siguen, con nulo
     que baraja la marca de cierre dentro de la página y del tramo de longitud (2000 veces; Bonferroni por grupos);
  2. Currier B con y sin las estrellas del escriba 3 (que aportan la mayoría de los cierres de B);
  3. si los grupos comparten el perfil del cambio: correlación media, entre parejas de grupos, del exceso cierra − sigue
     de cada signo sobre su nulo (lo que no explican la página ni la longitud), frente a los mismos barajados.
Como en la prueba 73, quedan fuera las líneas que abren párrafo (las de un párrafo de una sola línea abren y cierran).

Uso:  python3 -I analisis/prueba_cierre_grupos.py <carpeta_proyecto>
"""
import collections
import csv
import math
import random
import statistics
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_final_anterior as pfa  # noqa: E402
import prueba_iniciales_secciones as pis  # noqa: E402

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(".").resolve()
RES = ROOT / "resultados"
SEED = 20261281
PERMUTACIONES = 2000
MIN_CIERRES = 30
MIN_SIGNO = 0.02


def nombre_grupo(g):
    h, i, l = g
    sec = {"H": "herbario", "S": "estrellas", "B": "balneológica", "P": "farmacéutica", "T": "texto", "C": "cosmológica",
           "A": "astronómica", "Z": "zodiaco"}.get(i, i)
    return f"escriba {h or '?'}, {sec}, Currier {l or '?'}"


def lineas_de(filtro):
    """(página, tramo de longitud, último signo, cierra) de las líneas que no abren párrafo."""
    return [(m["folio"], pfa.tramo(len(L)), L[-1][-1], bool(m["fin"])) for m, L in pis.pcl.todas
            if L and not m["ini"] and filtro(m)]


def grupo_de(m):
    return (m.get("H"), m.get("I"), m.get("L"))


def reparto(lineas, marcas, signos):
    c = {True: collections.Counter(), False: collections.Counter()}
    for (_, _, s, _), mk in zip(lineas, marcas):
        c[mk][s if s in signos else "·raro"] += 1
    return c


def divergencia(c):
    nt, nf = sum(c[True].values()), sum(c[False].values())
    tot = c[True] + c[False]
    N = nt + nf
    return sum(v / N * math.log2(v * N / (tot[s] * (nt if mk else nf))) for mk in (True, False) for s, v in c[mk].items() if v)


def difs(c, signos):
    nt, nf = max(sum(c[True].values()), 1), max(sum(c[False].values()), 1)
    return np.array([100 * (c[True][s] / nt - c[False][s] / nf) for s in signos])


def estratos_de(lineas):
    e = collections.defaultdict(list)
    for i, (pg, t, _, _) in enumerate(lineas):
        e[(pg, t)].append(i)
    return [e[k] for k in sorted(e)]


def barajar(real, estratos, rs):
    marcas = list(real)
    for idx in estratos:
        vals = rs.sample([real[i] for i in idx], len(idx))
        for i, v in zip(idx, vals):
            marcas[i] = v
    return marcas


def medir(nombre, lineas, signos, rs, ngrupos):
    real = [mk for *_, mk in lineas]
    est = estratos_de(lineas)
    c = reparto(lineas, real, signos)
    d_real, dif_real = divergencia(c), difs(c, signos)
    nul_d, nul_dif = [], []
    for _ in range(PERMUTACIONES):
        cc = reparto(lineas, barajar(real, est, rs), signos)
        nul_d.append(divergencia(cc))
        nul_dif.append(difs(cc, signos))
    mu, sd = statistics.mean(nul_d), statistics.stdev(nul_d)
    p = (1 + sum(x >= d_real for x in nul_d)) / (1 + PERMUTACIONES)
    nul_dif = np.array(nul_dif)
    mu_dif, sd_dif = nul_dif.mean(0), nul_dif.std(0, ddof=1)
    z_dif = (dif_real - mu_dif) / np.where(sd_dif > 0, sd_dif, np.nan)
    iy, im = signos.index("y"), signos.index("m")
    fila = {"grupo": nombre, "lineas": len(lineas), "cierran": sum(real), "divergencia_bits": d_real,
            "exceso_bits": d_real - mu, "z": (d_real - mu) / sd, "p": p,
            "p_bonferroni": min(1.0, ngrupos * p) if ngrupos else "",
            "y_cierra_pct": 100 * c[True]["y"] / max(sum(c[True].values()), 1),
            "y_sigue_pct": 100 * c[False]["y"] / max(sum(c[False].values()), 1), "z_y": z_dif[iy],
            "m_cierra_pct": 100 * c[True]["m"] / max(sum(c[True].values()), 1),
            "m_sigue_pct": 100 * c[False]["m"] / max(sum(c[False].values()), 1), "z_m": z_dif[im]}
    print(f"81 {nombre:42} {len(lineas):5} líneas, {sum(real):4} cierran; exceso {d_real - mu:+.4f} bits "
          f"(z {fila['z']:+5.1f}, p {p:.4f}); y {fila['y_cierra_pct']:5.1f}/{fila['y_sigue_pct']:5.1f} "
          f"m {fila['m_cierra_pct']:5.1f}/{fila['m_sigue_pct']:5.1f}", flush=True)
    return fila, dif_real - mu_dif, nul_dif - mu_dif


def main():
    rs = random.Random(SEED)
    todas = lineas_de(lambda m: True)
    frec = collections.Counter(s for _, _, s, _ in todas)
    signos = sorted(s for s, v in frec.items() if v / len(todas) >= MIN_SIGNO)
    print("signos:", " ".join(signos), flush=True)
    cuenta = collections.Counter(grupo_de(m) for m, L in pis.pcl.todas if L and not m["ini"] and m["fin"])
    grupos = sorted((g for g, v in cuenta.items() if v >= MIN_CIERRES), key=lambda g: (-cuenta[g], str(g)))
    filas, obs_perf, nul_perf = [], {}, {}
    for g in grupos:
        f, exc, nul = medir(nombre_grupo(g), lineas_de(lambda m, g=g: grupo_de(m) == g), signos, rs, len(grupos))
        f["parte"] = "1. por grupo"
        filas.append(f)
        obs_perf[g], nul_perf[g] = exc, nul
    for etiqueta, filtro in (
            ("Currier A, todo", lambda m: m.get("L") == "A"),
            ("Currier B, todo", lambda m: m.get("L") == "B"),
            ("Currier B sin las estrellas", lambda m: m.get("L") == "B" and m.get("I") != "S"),
            ("Currier B, solo las estrellas", lambda m: m.get("L") == "B" and m.get("I") == "S"),
            ("Grupos pequeños juntos", lambda m: grupo_de(m) not in set(grupos))):
        f, _, _ = medir(etiqueta, lineas_de(filtro), signos, rs, 0)
        f["parte"] = "2. conjuntos"
        filas.append(f)
    # 3. perfil común: correlación media entre grupos del exceso cierra − sigue de cada signo sobre su nulo (lo que
    #    queda tras quitar lo que explican la página y la longitud), frente a los mismos barajados de cada grupo
    def corr_media(P):
        return float(np.mean([np.corrcoef(P[a], P[b])[0, 1] for a, b in combinations(grupos, 2)]))

    obs = corr_media(obs_perf)
    nulos = [corr_media({g: nul_perf[g][k] for g in grupos}) for k in range(PERMUTACIONES)]
    p = (1 + sum(x >= obs for x in nulos)) / (1 + PERMUTACIONES)
    filas.append({"parte": "3. perfil común", "grupo": f"correlación media del perfil entre {len(grupos)} grupos",
                  "cierran": sum(f["cierran"] for f in filas if f["parte"] == "1. por grupo"),
                  "correlacion": obs, "correlacion_azar": statistics.mean(nulos),
                  "z": (obs - statistics.mean(nulos)) / statistics.stdev(nulos), "p": p})
    print(f"81 perfil común: correlación media {obs:+.3f} (azar {statistics.mean(nulos):+.3f}), p {p:.4f}", flush=True)
    for a, b in combinations(grupos, 2):
        r = float(np.corrcoef(obs_perf[a], obs_perf[b])[0, 1])
        filas.append({"parte": "3. perfil común (parejas)", "grupo": f"{nombre_grupo(a)} ~ {nombre_grupo(b)}",
                      "correlacion": r})
        print(f"81   {nombre_grupo(a):34} ~ {nombre_grupo(b):34} r {r:+.2f}", flush=True)
    campos = ["parte"] + [k for k in dict.fromkeys(k for f in filas for k in f) if k != "parte"]
    with (RES / "prueba_cierre_grupos.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)
    with (RES / "prueba_cierre_grupos_perfiles.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["grupo"] + [f"«{s}» cierra − sigue, exceso sobre el azar (puntos)" for s in signos])
        for g in grupos:
            wr.writerow([nombre_grupo(g)] + [f"{v:.4f}" for v in obs_perf[g]])


if __name__ == "__main__":
    main()
    print("FIN")
