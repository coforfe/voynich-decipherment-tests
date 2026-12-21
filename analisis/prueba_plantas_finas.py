"""Prueba 79: RASGOS FINOS DE LAS PLANTAS (IMÁGENES DE 2000 PX) Y VOCABULARIO DE LA PÁGINA.

La prueba 23 no encontró relación entre el dibujo y el texto de cada página del herbario con rasgos gruesos (color y
reparto de la pintura en una rejilla de 6 × 6, a 500 px). Puede que la relación esté en la forma de la planta y no en
su color. Aquí, con las imágenes de 2000 px ya descargadas (prueba 49), rasgos de forma de lo pintado:
  - raíz: parte de lo pintado en el tercio de abajo y anchura de lo pintado en la franja más baja frente a la máxima;
  - hojas: número de manchas verdes separadas (de cierto tamaño), tamaño medio, densidad de borde del verde
    (hojas recortadas frente a lisas) y relleno (área verde frente a su caja);
  - flores: número de manchas pintadas no verdes en la mitad de arriba y su parte del área;
  - porte: alto / ancho de la caja de lo pintado, simetría izquierda-derecha y centro de masas vertical;
  - colores: parte azul, roja-parda y amarilla de lo pintado.
Mismo contraste que la prueba 23 (tipo Mantel; Spearman entre el parecido de los dibujos y el del texto tf-idf) y mismos
controles: parejas de la misma lengua de Currier y distinto cuadernillo, nulo barajando dentro de la lengua y del
escriba (2000 veces). Comprobación de que los rasgos ven algo: parecido dentro del cuadernillo frente a fuera.
Control positivo: el de la prueba 23 (5 palabras de planta por grupo de dibujos, 2, 5 y 10 % de las palabras).
Se comparan tres juegos: rasgos finos, los de la prueba 23 y los dos juntos (tres contrastes principales: Bonferroni ×3).

Uso:  python3 -I analisis/prueba_plantas_finas.py <carpeta_proyecto>
"""
import csv
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.cluster.vq import kmeans2
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_dibujos as pd  # noqa: E402

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pd.ROOT
IMG500 = ROOT / "datos" / "raw" / "beinecke" / "herbario_500"
IMG2000 = ROOT / "datos" / "raw" / "beinecke" / "herbario_2000"
RES = ROOT / "resultados"
SEED = 20261279
PERMUTACIONES = 2000
ANCHO = 700
MIN_MANCHA = 0.0008      # parte del área útil para contar una mancha


def finos(f):
    im = Image.open(f).convert("RGB")
    im = im.resize((ANCHO, int(ANCHO * im.height / im.width)))
    hsv = np.asarray(im.convert("HSV"), dtype=float) / 255.0
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m0, m1 = int(0.06 * h.shape[0]), int(0.08 * h.shape[1])
    h, s, v = h[m0:-m0, m1:-m1], s[m0:-m0, m1:-m1], v[m0:-m0, m1:-m1]
    hm, sm = np.median(h), np.median(s)
    dh = np.minimum(abs(h - hm), 1 - abs(h - hm))
    pintado = (v >= 0.25) & (((dh > 0.06) & (s >= 0.15)) | (s >= sm + 0.17))
    pintado = ndimage.binary_opening(pintado, iterations=1)
    verde = pintado & (h >= 0.17) & (h <= 0.45)
    otros = pintado & ~verde
    area = pintado.shape[0] * pintado.shape[1]
    tot = max(int(pintado.sum()), 1)
    ys, xs = np.nonzero(pintado)
    if len(ys) == 0:
        ys, xs = np.array([0, 1]), np.array([0, 1])
    y0, y1, x0, x1 = np.percentile(ys, 2), np.percentile(ys, 98), np.percentile(xs, 2), np.percentile(xs, 98)
    alto, ancho = max(y1 - y0, 1), max(x1 - x0, 1)
    # raíz: lo pintado en el tercio de abajo de la caja y anchura de la franja más baja frente a la máxima
    filas = pintado[int(y0):int(y1) + 1].sum(1)
    tercio = filas[2 * len(filas) // 3:].sum() / max(filas.sum(), 1)
    franja = filas[-max(len(filas) // 10, 1):].mean() / max(filas.max(), 1)
    # hojas
    etiq, n = ndimage.label(verde)
    tam = np.bincount(etiq.ravel())[1:] if n else np.array([])
    grandes = tam[tam >= MIN_MANCHA * area]
    borde = (verde & ~ndimage.binary_erosion(verde)).sum() / max(verde.sum(), 1)
    vy, vx = np.nonzero(verde)
    relleno = verde.sum() / max((np.ptp(vy) + 1) * (np.ptp(vx) + 1), 1) if len(vy) else 0.0
    # flores: manchas no verdes en la mitad de arriba de la caja
    arriba = otros.copy()
    arriba[int(y0 + alto / 2):] = False
    e2, n2 = ndimage.label(arriba)
    t2 = np.bincount(e2.ravel())[1:] if n2 else np.array([])
    flores = t2[t2 >= MIN_MANCHA * area]
    # porte y simetría
    cx = int(round(np.mean(xs)))
    mitad = min(cx, pintado.shape[1] - cx)
    izq = pintado[:, cx - mitad:cx][:, ::-1]
    der = pintado[:, cx:cx + mitad]
    simetria = (izq & der).sum() / max((izq | der).sum(), 1) if mitad > 0 else 0.0
    hp = h[pintado]
    return np.array([tercio, franja, len(grandes), np.log1p(grandes.mean()) if len(grandes) else 0.0, borde, relleno,
                     len(flores), arriba.sum() / tot, math.log(alto / ancho), simetria, (np.mean(ys) - y0) / alto,
                     np.mean((hp > 0.5) & (hp < 0.75)), np.mean((hp < 0.06) | (hp > 0.92)), np.mean((hp >= 0.1) & (hp < 0.17)),
                     pintado.sum() / area])


NOMBRES = ["raiz_tercio_abajo", "raiz_franja_baja", "hojas_manchas", "hojas_tamano_log", "hojas_borde", "hojas_relleno",
           "flores_manchas", "flores_area", "porte_alto_ancho_log", "simetria", "centro_vertical", "azul", "rojo_pardo",
           "amarillo", "pintado"]


def main():
    pags = pd.paginas()
    folios = [f for f in pags if (IMG500 / f"f{f}.jpg").exists() and (IMG2000 / f"f{f}.jpg").exists()
              and len(pags[f][1]) >= 20]
    print(len(folios), "páginas con las dos imágenes y al menos 20 palabras", flush=True)
    F = np.array([finos(IMG2000 / f"f{f}.jpg") for f in folios])
    R = [pd.rasgos(IMG500 / f"f{f}.jpg") for f in folios]
    with (RES / "prueba_plantas_finas_rasgos.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["folio"] + NOMBRES)
        for f, x in zip(folios, F):
            wr.writerow([f] + [f"{v:.6g}" for v in x])
    juegos = {"finos": pd.tipificar([F]),
              "prueba 23": pd.tipificar([[r[k] for r in R] for k in ("color", "verde", "otros")]),
              "finos + prueba 23": pd.tipificar([F] + [[r[k] for r in R] for k in ("color", "verde", "otros")])}
    T = pd.tfidf([pags[f][1] for f in folios])
    n = len(folios)
    S_txt = np.array([[pd.coseno(T[i], T[j]) for j in range(n)] for i in range(n)])
    iu = np.triu_indices(n, 1)
    meta = {f: pags[f][0] for f in folios}
    Q = np.array([meta[f].get("Q") for f in folios])
    L = np.array([meta[f].get("L") for f in folios])
    H = np.array([meta[f].get("H") for f in folios])
    mismo_q = (Q[:, None] == Q[None, :])[iu]
    misma_l = (L[:, None] == L[None, :])[iu]
    rs = random.Random(SEED)
    ident = np.arange(n)

    def permutar(estratos):
        p = ident.copy()
        for e in sorted(set(estratos)):
            idx = [i for i in range(n) if estratos[i] == e]
            sh = idx[:]
            rs.shuffle(sh)
            p[idx] = sh
        return p

    def rho(S_img, perm, mascara, St=None):
        return spearmanr(S_img[np.ix_(perm, perm)][iu][mascara], (S_txt if St is None else St)[iu][mascara]).statistic

    filas = []
    principal = misma_l & ~mismo_q
    estr_le = [f"{a}{b}" for a, b in zip(L, H)]
    for nombre, X in juegos.items():
        S_img = np.corrcoef(X)
        for caso, mascara, estratos in (("Todas las parejas; nulo sin restricción", np.ones(len(iu[0]), bool), [0] * n),
                                        ("Misma lengua, distinto cuadernillo; nulo dentro de lengua y escriba", principal, estr_le)):
            obs = rho(S_img, ident, mascara)
            nulos = [rho(S_img, permutar(estratos), mascara) for _ in range(PERMUTACIONES)]
            p = (1 + sum(x >= obs for x in nulos)) / (1 + PERMUTACIONES)
            filas.append({"rasgos": nombre, "contraste": caso, "parejas": int(mascara.sum()), "valor": obs,
                          "nulo_medio": float(np.mean(nulos)), "nulo_p95": float(np.percentile(nulos, 95)), "p_unilateral": p,
                          "p_bonferroni_3": min(1.0, 3 * p) if caso.startswith("Misma") else ""})
            print(f"79 {nombre:18} {caso:68} rho {obs:+.4f} (nulo {np.mean(nulos):+.4f}, p95 {np.percentile(nulos, 95):+.4f}) p {p:.4f}", flush=True)
        dentro, fuera = S_img[iu][mismo_q].mean(), S_img[iu][~mismo_q].mean()
        nulos = []
        for _ in range(PERMUTACIONES):
            pp = permutar([0] * n)
            Sp = S_img[np.ix_(pp, pp)][iu]
            nulos.append(Sp[mismo_q].mean() - Sp[~mismo_q].mean())
        pv = (1 + sum(x >= dentro - fuera for x in nulos)) / (1 + PERMUTACIONES)
        filas.append({"rasgos": nombre, "contraste": "Comprobación: parecido del dibujo dentro del cuadernillo menos fuera",
                      "parejas": int(mismo_q.sum()), "valor": dentro - fuera, "nulo_medio": float(np.mean(nulos)),
                      "nulo_p95": float(np.percentile(nulos, 95)), "p_unilateral": pv, "p_bonferroni_3": ""})
        print(f"79 {nombre:18} comprobación cuadernillo: {dentro - fuera:+.4f} p {pv:.4f}", flush=True)
    # control positivo con los rasgos finos
    X = juegos["finos"]
    S_img = np.corrcoef(X)
    _, grupo = kmeans2(X, 12, seed=SEED, minit="++")
    for r in (0.02, 0.05, 0.10):
        rhos, detect = [], 0
        for rep in range(5):
            rr = random.Random(SEED + int(r * 1000) + rep)
            docs = [[f"zq{grupo[i]}x{rr.randrange(5)}" if rr.random() < r else w for w in pags[f][1]] for i, f in enumerate(folios)]
            T2 = pd.tfidf(docs)
            St = np.array([[pd.coseno(T2[i], T2[j]) for j in range(n)] for i in range(n)])
            obs = rho(S_img, ident, principal, St)
            nulos = [rho(S_img, permutar(estr_le), principal, St) for _ in range(500)]
            rhos.append(obs)
            detect += (1 + sum(x >= obs for x in nulos)) / 501 < 0.05
        filas.append({"rasgos": "finos", "contraste": f"Control positivo: {round(r * 100)} % de palabras ligadas al dibujo (5 réplicas)",
                      "parejas": int(principal.sum()), "valor": float(np.mean(rhos)), "nulo_medio": "", "nulo_p95": "",
                      "p_unilateral": f"{detect}/5 detectadas", "p_bonferroni_3": ""})
        print(f"79 control positivo {r:.0%}: rho medio {np.mean(rhos):+.4f}, detectadas {detect}/5", flush=True)
    with (RES / "prueba_plantas_finas.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
