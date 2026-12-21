"""Prueba 74: ¿QUÉ TIENEN EN COMÚN LAS LÍNEAS QUE EMPIEZAN POR q?

En la prueba 71, la pieza mayor de la regla del margen es «¿empieza la línea siguiente por q?» (34-45 % del enlace).
Aquí se mira si esas líneas son un tipo de línea aparte, con otros rasgos, o solo una inicial distinta. Se usan las
líneas que no abren párrafo (la primera línea de cada párrafo empieza casi siempre por un signo de patas), en Currier A
y B por separado.

  A. RASGOS DE LA LÍNEA q FRENTE A LAS DEMÁS. Para cada rasgo, diferencia entre las líneas que empiezan por q y las demás
     de la misma página; nulo: se reparte la marca «empieza por q» al azar entre las líneas de cada página (2000 veces).
     Numéricos: longitud en palabras y en signos, posición en el párrafo (0 = 2.ª línea, 1 = última), longitud de la
     línea de arriba y palabras con q dentro de la línea (sin la primera, por palabra). Categóricos (divergencia en
     bits entre los dos repartos): ¿cierra el párrafo?, último signo de la línea, inicial de la 2.ª palabra y último signo
     de la línea de arriba. 9 rasgos × 2 grupos: se marca significativo con p < 0,05 / 18 (Bonferroni).
  B. LA PRIMERA PALABRA. Las palabras con q que abren línea frente a las palabras con q dentro de las líneas: divergencia
     entre los dos repartos (las 30 más frecuentes y «otra»), con la marca «abre línea» repartida al azar entre las
     palabras con q de la misma página. Si las líneas q fueran solo una inicial, abrirían con las mismas palabras con q que
     hay en el resto del texto.
  C. q TRAS o, d, s. Entre las líneas q, las que siguen a una línea que empieza por o, d o s frente a las que siguen a
     otra inicial: los mismos rasgos numéricos, con el mismo tipo de nulo.

Uso:  python3 -I analisis/prueba_lineas_q.py <carpeta_proyecto>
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
SEED = 20261274
PERMUTACIONES = 2000
PALABRAS = 30
MIN_CAT = 0.02
RASGOS = 9 * 2
PREVIAS = frozenset("ods")


def lineas(lengua):
    """Líneas que no abren párrafo, con sus rasgos y los de la línea de arriba del mismo párrafo."""
    its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas if m.get("L") == lengua]
    out = []
    parrafo = []
    for k, L in its:
        if k[1] or not parrafo or parrafo[-1][0][0] != k[0]:
            parrafo = []
        parrafo.append((k, L))
        if k[2]:
            n = len(parrafo)
            for j in range(1, n):
                (kj, Lj), (_, La) = parrafo[j], parrafo[j - 1]
                if not Lj or not La:
                    continue
                out.append({"pg": kj[0], "q": Lj[0][0] == "q", "palabras": len(Lj), "signos": sum(map(len, Lj)),
                            "posicion": (j - 1) / (n - 2) if n > 2 else 1.0, "arriba_palabras": len(La),
                            "q_dentro": sum(w[0] == "q" for w in Lj[1:]) / max(1, len(Lj) - 1),
                            "cierra": j == n - 1, "ultimo": Lj[-1][-1], "segunda": Lj[1][0] if len(Lj) > 1 else "·sin",
                            "arriba_ultimo": La[-1][-1], "arriba_inicial": La[0][0], "primera": Lj[0],
                            "palabras_q_dentro": [w for w in Lj[1:] if w[0] == "q"]})
            parrafo = []
    return out


NUMERICOS = ["palabras", "signos", "posicion", "arriba_palabras", "q_dentro"]
CATEGORICOS = ["cierra", "ultimo", "segunda", "arriba_ultimo"]


def divergencia(valores, marcas, cats):
    c = {True: collections.Counter(), False: collections.Counter()}
    for v, m in zip(valores, marcas):
        c[m][v if v in cats else "·raro"] += 1
    nt, nf = sum(c[True].values()), sum(c[False].values())
    if not nt or not nf:
        return float("nan")
    tot = c[True] + c[False]
    N = nt + nf
    return sum(v / N * math.log2(v * N / (tot[s] * (nt if m else nf))) for m in (True, False) for s, v in c[m].items() if v)


def permutar(marcas, estratos, rs):
    nuevas = list(marcas)
    for idx in estratos.values():
        vals = rs.sample([marcas[i] for i in idx], len(idx))
        for i, v in zip(idx, vals):
            nuevas[i] = v
    return nuevas


def comparar(grupo, parte, ls, marcas, etiqueta_si, rs, rasgos_num, rasgos_cat):
    estratos = collections.defaultdict(list)
    for i, l in enumerate(ls):
        estratos[l["pg"]].append(i)
    cats = {r: {v for v, c in collections.Counter(l[r] for l in ls).items() if c / len(ls) >= MIN_CAT} for r in rasgos_cat}

    def estad(m):
        out = {}
        for r in rasgos_num:
            si = [l[r] for l, x in zip(ls, m) if x]
            no = [l[r] for l, x in zip(ls, m) if not x]
            out[r] = statistics.mean(si) - statistics.mean(no)
        for r in rasgos_cat:
            out[r] = divergencia([l[r] for l in ls], m, cats[r])
        return out

    real = estad(marcas)
    nul = collections.defaultdict(list)
    for _ in range(PERMUTACIONES):
        for r, v in estad(permutar(marcas, estratos, rs)).items():
            nul[r].append(v)
    filas = []
    for r, v in real.items():
        mu, sd = statistics.mean(nul[r]), statistics.stdev(nul[r])
        if r in rasgos_num:
            p = (1 + sum(abs(x - mu) >= abs(v - mu) for x in nul[r])) / (1 + PERMUTACIONES)
            si = statistics.mean(l[r] for l, x in zip(ls, marcas) if x)
            no = statistics.mean(l[r] for l, x in zip(ls, marcas) if not x)
            nota = f"{etiqueta_si} {si:.3f}; resto {no:.3f}"
        else:
            p = (1 + sum(x >= v for x in nul[r])) / (1 + PERMUTACIONES)
            nota = detalle_cat(ls, marcas, r, cats[r])
        z = (v - mu) / sd if sd else float("nan")
        filas.append({"grupo": grupo, "parte": parte, "rasgo": r, "lineas_si": sum(marcas), "lineas_no": len(marcas) - sum(marcas),
                      "valor": v, "azar": mu, "z": z, "p": p, "significativo_bonferroni": p < 0.05 / RASGOS, "nota": nota})
        print(f"74{parte.lower()} {grupo:10} {r:16} valor {v:+.4f} (azar {mu:+.4f}, z {z:+5.1f}, p {p:.4f})"
              f"{' *' if p < 0.05 / RASGOS else ''}  {nota}", flush=True)
    return filas


def detalle_cat(ls, marcas, r, cats):
    si = collections.Counter(l[r] for l, x in zip(ls, marcas) if x)
    no = collections.Counter(l[r] for l, x in zip(ls, marcas) if not x)
    ns, nn = sum(si.values()), sum(no.values())
    difs = sorted(((100 * (si[c] / ns - no[c] / nn), c) for c in sorted(cats)), key=lambda t: -abs(t[0]))[:3]
    return "; ".join(f"«{c}» {d:+.1f} puntos" for d, c in difs)


def parte_b(grupo, ls, rs):
    """Palabras con q que abren línea (líneas q) frente a palabras con q dentro de las líneas."""
    regs = []
    for l in ls:
        if l["q"]:
            regs.append((l["pg"], l["primera"], True))
        for w in l["palabras_q_dentro"]:
            regs.append((l["pg"], w, False))
    frec = {w for w, _ in collections.Counter(w for _, w, _ in regs).most_common(PALABRAS)}
    valores, marcas = [w for _, w, _ in regs], [m for *_, m in regs]
    estratos = collections.defaultdict(list)
    for i, (pg, _, _) in enumerate(regs):
        estratos[pg].append(i)
    real = divergencia(valores, marcas, frec)
    nul = [divergencia(valores, permutar(marcas, estratos, rs), frec) for _ in range(PERMUTACIONES)]
    mu, sd = statistics.mean(nul), statistics.stdev(nul)
    p = (1 + sum(x >= real for x in nul)) / (1 + PERMUTACIONES)
    si = collections.Counter(w for _, w, m in regs if m)
    no = collections.Counter(w for _, w, m in regs if not m)
    ns, nn = sum(si.values()), sum(no.values())
    difs = sorted(((100 * (si[w] / ns - no[w] / nn), w) for w in sorted(frec)), key=lambda t: -abs(t[0]))[:4]
    nota = "; ".join(f"{w} {d:+.1f} puntos" for d, w in difs)
    print(f"74b {grupo:10} primera palabra con q: divergencia {real:.4f} (azar {mu:.4f}, z {(real - mu) / sd:+.1f}, p {p:.4f})  {nota}",
          flush=True)
    return [{"grupo": grupo, "parte": "B", "rasgo": "palabra con q: abre línea / dentro", "lineas_si": ns, "lineas_no": nn,
             "valor": real, "azar": mu, "z": (real - mu) / sd, "p": p, "significativo_bonferroni": p < 0.05 / RASGOS,
             "nota": nota}]


def main():
    rs = random.Random(SEED)
    filas = []
    for x in "AB":
        grupo = f"Currier {x}"
        ls = lineas(x)
        print(f"74 {grupo}: {len(ls)} líneas que no abren párrafo, {sum(l['q'] for l in ls)} empiezan por q", flush=True)
        filas += comparar(grupo, "A", ls, [l["q"] for l in ls], "líneas q", rs, NUMERICOS, CATEGORICOS)
        filas += parte_b(grupo, ls, rs)
        lq = [l for l in ls if l["q"]]
        filas += comparar(grupo, "C", lq, [l["arriba_inicial"] in PREVIAS for l in lq], "q tras o/d/s", rs,
                          ["palabras", "signos", "posicion", "q_dentro"], [])
    with (RES / "prueba_lineas_q.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
