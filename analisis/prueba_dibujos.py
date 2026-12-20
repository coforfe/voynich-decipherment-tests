"""Prueba 23: ¿el texto de cada página del herbario tiene que ver con su dibujo?

Si el texto describe la planta dibujada, las páginas con plantas parecidas deberían compartir más vocabulario que
las de plantas distintas (aunque no sepamos leerlo). Si el texto no tiene relación con el dibujo, no.

Imágenes: las 120 páginas del herbario ($I=H) que tienen imagen propia en la digitalización de la Beinecke (MS 408,
IIIF de Yale, 500 px de ancho; faltan los paneles desplegables del f90 y del f95 y el f94v).
Rasgos del dibujo (sin leer el texto, que es tinta parda):
  - color: histograma de tono (12 tramos) de los píxeles pintados (lejos del tono del pergamino de esa página o mucho
    más saturados que él, sin la tinta oscura; comprobado a ojo en varias páginas), más la fracción de página pintada;
  - forma: en qué zonas de la página está el verde (rejilla de 6 × 6) y el resto de colores (otra de 6 × 6).
  Cada bloque se tipifica y el parecido entre dos páginas es la correlación de sus vectores.
Texto: todas las palabras de la página en ZL (párrafos y rótulos), vector tf-idf; el parecido es el coseno.

Contraste (tipo Mantel): correlación de Spearman entre el parecido de los dibujos y el del texto en todas las
parejas de páginas. Las páginas cercanas comparten cuadernillo, escriba, lengua de Currier y, probablemente, tanda
de pintura, y eso podría crear una correlación sin que el texto hable de la planta. Por eso se calcula también:
  - solo con parejas de la misma lengua de Currier y de distinto cuadernillo;
  - con un nulo que baraja las imágenes solo entre páginas de la misma lengua (y del mismo escriba).
Comprobación de que los rasgos captan algo: parecido medio de los dibujos dentro del mismo cuadernillo frente a
cuadernillos distintos (las tandas de pintura deberían notarse). Control positivo (sensibilidad): se agrupan los
dibujos en 12 grupos por k-medias y se sustituye una parte r (2, 5 y 10 %) de las palabras de cada página por cinco
«palabras de planta» propias de su grupo; se mide cuántas de 5 réplicas detecta el contraste controlado.

Uso:  python3 -I analisis/prueba_dibujos.py <carpeta_proyecto>
Escribe resultados/prueba_dibujos.csv y prueba_dibujos_rasgos.csv.
"""
import collections
import csv
import math
import random
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.stats import spearmanr

ROOT = Path(sys.argv[1]).resolve()
IMG = ROOT / "datos" / "raw" / "beinecke" / "herbario_500"
RES = ROOT / "resultados"
SEED = 20261223
PERMUTACIONES = 2000

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], str(ROOT)]
import hipotesis_sin_significado as h3   # noqa: E402


def paginas():
    """Folio -> (meta, palabras) de las páginas del herbario en ZL."""
    out, folio = {}, None
    for raw in h3.RAW.read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<f(\w+)>\s+<!(.*)>", raw)
        if m:
            meta = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
            folio = m.group(1) if meta.get("I") == "H" else None
            if folio:
                out[folio] = (meta, [])
            continue
        m = re.match(r"^<f(\w+)\.\d+,.\w+>\s+(.*)$", raw)
        if m and folio and m.group(1) == folio:
            out[folio][1].extend(h3.limpiar_eva(m.group(2)))
    return out


def rasgos(f):
    im = Image.open(f).convert("RGB")
    im = im.resize((240, int(240 * im.height / im.width)))
    hsv = np.asarray(im.convert("HSV"), dtype=float) / 255.0
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # sin el borde de la foto (fondo, cantos y otras hojas): 6 % arriba y abajo, 8 % a los lados
    m0, m1 = int(0.06 * h.shape[0]), int(0.08 * h.shape[1])
    h, s, v = h[m0:-m0, m1:-m1], s[m0:-m0, m1:-m1], v[m0:-m0, m1:-m1]
    # pintura: lejos del tono del pergamino (mediana de la página) o mucho más saturada que él; sin la tinta oscura
    hm, sm = np.median(h), np.median(s)
    dh = np.minimum(abs(h - hm), 1 - abs(h - hm))
    pintado = (v >= 0.25) & (((dh > 0.06) & (s >= 0.15)) | (s >= sm + 0.17))
    verde = pintado & (h >= 0.17) & (h <= 0.45)
    otros = pintado & ~verde
    hist = np.histogram(h[pintado], bins=12, range=(0, 1))[0].astype(float)
    hist = hist / max(hist.sum(), 1)

    def rejilla(mask):
        gy = np.array_split(np.arange(mask.shape[0]), 6)
        gx = np.array_split(np.arange(mask.shape[1]), 6)
        return np.array([mask[np.ix_(a, b)].mean() for a in gy for b in gx])
    return {"color": np.append(hist, pintado.mean()), "verde": rejilla(verde), "otros": rejilla(otros)}


def tipificar(bloques):
    """Tipifica cada rasgo en el conjunto de páginas y junta los bloques (cada bloque pesa lo mismo)."""
    out = []
    for b in bloques:
        b = np.array(b)
        b = (b - b.mean(0)) / (b.std(0) + 1e-9)
        out.append(b / math.sqrt(b.shape[1]))
    return np.hstack(out)


def tfidf(docs):
    df = collections.Counter(w for d in docs for w in set(d))
    n = len(docs)
    vs = []
    for d in docs:
        c = collections.Counter(d)
        v = {w: (1 + math.log(k)) * math.log(n / df[w]) for w, k in c.items()}
        norma = math.sqrt(sum(x * x for x in v.values())) or 1
        vs.append({w: x / norma for w, x in v.items()})
    return vs


def coseno(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(w, 0.0) for w, x in a.items())


if __name__ == "__main__":
    pags = paginas()
    folios = [f for f in pags if (IMG / f"f{f}.jpg").exists() and len(pags[f][1]) >= 20]
    meta = {f: pags[f][0] for f in folios}
    print(len(folios), "páginas con imagen y al menos 20 palabras")
    R = [rasgos(IMG / f"f{f}.jpg") for f in folios]
    X = tipificar([[r[k] for r in R] for k in ("color", "verde", "otros")])
    S_img = np.corrcoef(X)
    T = tfidf([pags[f][1] for f in folios])
    n = len(folios)
    S_txt = np.array([[coseno(T[i], T[j]) for j in range(n)] for i in range(n)])
    iu = np.triu_indices(n, 1)
    Q = np.array([meta[f].get("Q") for f in folios])
    L = np.array([meta[f].get("L") for f in folios])
    H = np.array([meta[f].get("H") for f in folios])
    mismo_q = (Q[:, None] == Q[None, :])[iu]
    misma_l = (L[:, None] == L[None, :])[iu]

    def rho(perm, mascara, St=None):
        si = S_img[np.ix_(perm, perm)][iu]
        return spearmanr(si[mascara], (S_txt if St is None else St)[iu][mascara]).statistic

    rs = random.Random(SEED)
    ident = np.arange(n)

    def permutar(estratos):
        p = ident.copy()
        for e in set(estratos):
            idx = [i for i in range(n) if estratos[i] == e]
            sh = idx[:]
            rs.shuffle(sh)
            p[idx] = sh
        return p

    casos = [("Todas las parejas", np.ones(len(iu[0]), bool), [0] * n),
             ("Todas; nulo dentro de la lengua", np.ones(len(iu[0]), bool), list(L)),
             ("Misma lengua, distinto cuadernillo; nulo dentro de la lengua", misma_l & ~mismo_q, list(L)),
             ("Misma lengua, distinto cuadernillo; nulo dentro de lengua y escriba", misma_l & ~mismo_q,
              [f"{a}{b}" for a, b in zip(L, H)])]
    filas = []
    for nombre, mascara, estratos in casos:
        obs = rho(ident, mascara)
        nulos = [rho(permutar(estratos), mascara) for _ in range(PERMUTACIONES)]
        p = (1 + sum(x >= obs for x in nulos)) / (1 + PERMUTACIONES)
        filas.append({"contraste": nombre, "parejas": int(mascara.sum()), "rho_spearman": obs,
                      "nulo_medio": float(np.mean(nulos)), "nulo_p95": float(np.percentile(nulos, 95)), "p_unilateral": p})
        print(f"{nombre:70} parejas={int(mascara.sum()):5} rho={obs:+.4f} nulo={np.mean(nulos):+.4f} "
              f"p95={np.percentile(nulos, 95):+.4f} p={p:.4f}", flush=True)
    # comprobación de los rasgos: ¿se parecen más los dibujos del mismo cuadernillo?
    for nombre, S in (("dibujo", S_img), ("texto", S_txt)):
        dentro, fuera = S[iu][mismo_q].mean(), S[iu][~mismo_q].mean()
        nulos = []
        for _ in range(PERMUTACIONES):
            p = permutar([0] * n)
            Sp = S[np.ix_(p, p)][iu]
            nulos.append(Sp[mismo_q].mean() - Sp[~mismo_q].mean())
        pv = (1 + sum(x >= dentro - fuera for x in nulos)) / (1 + PERMUTACIONES)
        filas.append({"contraste": f"Comprobación: parecido del {nombre} dentro del cuadernillo menos fuera",
                      "parejas": int(mismo_q.sum()), "rho_spearman": dentro - fuera, "nulo_medio": float(np.mean(nulos)),
                      "nulo_p95": float(np.percentile(nulos, 95)), "p_unilateral": pv})
        print(f"Comprobación {nombre}: dentro {dentro:.4f} fuera {fuera:.4f} diferencia {dentro - fuera:+.4f} p={pv:.4f}")
    # sensibilidad (control positivo): si una parte r de las palabras de cada página dependiera de su dibujo (12 grupos
    # de dibujos parecidos, k-medias; 5 «palabras de planta» por grupo), ¿lo vería el contraste controlado?
    from scipy.cluster.vq import kmeans2
    _, grupo = kmeans2(X, 12, seed=SEED, minit="++")
    mascara, estratos = misma_l & ~mismo_q, list(L)
    for r in (0.02, 0.05, 0.10):
        rhos, detect = [], 0
        for rep in range(5):
            rr = random.Random(SEED + int(r * 1000) + rep)
            docs = [[f"zq{grupo[i]}x{rr.randrange(5)}" if rr.random() < r else w for w in pags[f][1]]
                    for i, f in enumerate(folios)]
            T2 = tfidf(docs)
            St = np.array([[coseno(T2[i], T2[j]) for j in range(n)] for i in range(n)])
            obs = rho(ident, mascara, St)
            nulos = [rho(permutar(estratos), mascara, St) for _ in range(500)]
            pv = (1 + sum(x >= obs for x in nulos)) / 501
            rhos.append(obs)
            detect += pv < 0.05
        filas.append({"contraste": f"Control positivo: {round(r * 100)} % de palabras ligadas al dibujo (5 réplicas; "
                                   "misma lengua, distinto cuadernillo)", "parejas": int(mascara.sum()),
                      "rho_spearman": float(np.mean(rhos)), "nulo_medio": float("nan"), "nulo_p95": float("nan"),
                      "p_unilateral": float("nan"), "replicas_detectadas_p05": detect})
        print(f"Control positivo r={r:.2f}: rho medio {np.mean(rhos):+.4f}, detectado (p<0,05) en {detect}/5", flush=True)
    with (RES / "prueba_dibujos.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dict.fromkeys(c for f in filas for c in f)))
        w.writeheader()
        w.writerows(filas)
    with (RES / "prueba_dibujos_rasgos.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["folio", "cuadernillo", "lengua", "escriba", "palabras", "fraccion_pintada", "fraccion_verde"]
                   + [f"tono_{k}" for k in range(12)])
        for f, r in zip(folios, R):
            w.writerow([f, meta[f].get("Q"), meta[f].get("L"), meta[f].get("H"), len(pags[f][1]), round(r["color"][-1], 4),
                        round(float(r["verde"].mean()), 4)] + [round(x, 4) for x in r["color"][:12]])
