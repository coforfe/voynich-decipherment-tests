"""Prueba 80: DETALLE DE LAS PLANTAS A RESOLUCIÓN COMPLETA Y VOCABULARIO DE LA PÁGINA (PREDICCIÓN REGISTRADA).

Las pruebas 23 (color a 500 px) y 79 (forma a 700 px, sacada de las imágenes de 2000 px) no encontraron relación entre el
dibujo de cada página del herbario y su texto. Aquí se usan las imágenes a resolución completa de Yale (unos 2800 px de
ancho, descargadas el 2026-12-21), igualadas a 2600 px de ancho, con rasgos que solo se ven con ese detalle:
  - tinta: parte de trazo oscuro fino en la caja de la planta y parte de esa tinta en el tercio de abajo (raíces);
  - borde de las hojas: rugosidad (perímetro del verde frente al del verde suavizado) y dimensión fractal del contorno;
  - nervios: parte del verde cruzada por trazos más oscuros que su entorno;
  - textura fina y detalle relativo (energía a escala de 1,5 px frente a la de 6 px, lo que se pierde al reducir);
  - trazos finos sueltos en la mitad de abajo (pelos de raíz, zarcillos).
Se comparan tres juegos: «detalle» (estos 8), «finos a 2600 px» (los 15 de la prueba 79, mismo código, sin reducir a 700)
y los dos juntos. Contraste principal de la prueba 23: Spearman entre el parecido de los dibujos y el del texto tf-idf en
parejas de la misma lengua de Currier y distinto cuadernillo, nulo barajando dentro de lengua y escriba (2000 veces),
Bonferroni ×3.

Fases:
  calibrar   Calcula los rasgos, comprueba que ven el cuadernillo y mide la potencia con el control positivo de la
             prueba 23 sobre textos barajados entre páginas (así no se mira la relación real). Registra la predicción.
  comprobar  Recalcula los rasgos (deben coincidir con los registrados), mide los tres contrastes y aplica la regla.

Uso:  python3 -I analisis/prueba_plantas_detalle.py <carpeta_proyecto> {calibrar|comprobar}
"""
import csv
import datetime
import hashlib
import io
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.cluster.vq import kmeans2
from scipy.stats import spearmanr

ARGS = list(sys.argv)          # prueba_dibujos recorta sys.argv al importarse
sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_dibujos as pd  # noqa: E402
import prueba_plantas_finas as pfin  # noqa: E402

ROOT = Path(ARGS[1]).resolve()
FASE = ARGS[2] if len(ARGS) > 2 else "comprobar"
IMG500 = ROOT / "datos" / "raw" / "beinecke" / "herbario_500"
IMGFULL = ROOT / "datos" / "raw" / "beinecke" / "herbario_full"
RES = ROOT / "resultados"
SEED = 20261280
PERMUTACIONES = 2000
ANCHO = 2600
ALFA = 0.05
UMBRAL_DETECCION = 4          # de 5 réplicas, al 5 % de palabras ligadas al dibujo
PRED = RES / "prueba_plantas_detalle_prediccion.json"
COPIA = RES / "prueba_plantas_detalle_al_registrar.py.txt"
RASGOS = RES / "prueba_plantas_detalle_rasgos.csv"
NOMBRES = ["tinta_densidad", "tinta_raiz", "borde_rugosidad_log", "dimension_fractal", "nervios", "textura_fina",
           "detalle_relativo", "trazos_finos_log"]


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def fractal(contorno):
    """Dimensión por conteo de cajas del contorno, con cajas de 4 a 128 px."""
    lados, cuentas = [], []
    for k in (4, 8, 16, 32, 64, 128):
        h, w = contorno.shape[0] // k * k, contorno.shape[1] // k * k
        c = contorno[:h, :w].reshape(h // k, k, w // k, k).any(axis=(1, 3)).sum()
        lados.append(math.log(1 / k))
        cuentas.append(math.log(max(int(c), 1)))
    return float(np.polyfit(lados, cuentas, 1)[0])


def detalle(f):
    im = Image.open(f).convert("RGB")
    im = im.resize((ANCHO, int(ANCHO * im.height / im.width)), Image.LANCZOS)
    hsv = np.asarray(im.convert("HSV"), dtype=np.float32) / 255.0
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m0, m1 = int(0.06 * h.shape[0]), int(0.08 * h.shape[1])
    h, s, v = h[m0:-m0, m1:-m1], s[m0:-m0, m1:-m1], v[m0:-m0, m1:-m1]
    hm, sm, vm = np.median(h), np.median(s), np.median(v)
    dh = np.minimum(abs(h - hm), 1 - abs(h - hm))
    pintado = (v >= 0.25) & (((dh > 0.06) & (s >= 0.15)) | (s >= sm + 0.17))
    pintado = ndimage.binary_opening(pintado, iterations=4)
    verde = pintado & (h >= 0.17) & (h <= 0.45)
    g15, g6, g8 = (ndimage.gaussian_filter(v, x) for x in (1.5, 6, 8))
    tinta = ((v - g8) < -0.10) & (v < vm - 0.15)
    planta = pintado | tinta
    ys, xs = np.nonzero(pintado)
    if len(ys) == 0:
        ys, xs = np.array([0, 1]), np.array([0, 1])
    y0, y1 = int(np.percentile(ys, 2)), int(np.percentile(ys, 98))
    x0, x1 = int(np.percentile(xs, 2)), int(np.percentile(xs, 98))
    caja = (slice(y0, y1 + 1), slice(x0, x1 + 1))
    tc, pc, vc = tinta[caja], planta[caja], verde[caja]
    area = max(tc.size, 1)
    t_tot = max(int(tc.sum()), 1)
    tercio = tc[2 * tc.shape[0] // 3:].sum() / t_tot
    perim = (verde & ~ndimage.binary_erosion(verde)).sum()
    liso = ndimage.binary_closing(ndimage.binary_opening(verde, iterations=6), iterations=6)
    perim_liso = (liso & ~ndimage.binary_erosion(liso)).sum()
    contorno = pc & ~ndimage.binary_erosion(pc)
    nervios = float(((v - g6)[verde] < -0.06).mean()) if verde.any() else 0.0
    fino = (v - g15)[pintado]
    medio = (g15 - g6)[pintado]
    textura = float(fino.std()) if fino.size else 0.0
    relativo = textura / max(float(medio.std()), 1e-6) if medio.size else 0.0
    abajo = tc[tc.shape[0] // 2:]
    et, n = ndimage.label(abajo)
    tam = np.bincount(et.ravel())[1:] if n else np.array([])
    finos = int(((tam >= 50) & (tam <= 2000)).sum())
    return np.array([tc.sum() / area, tercio, math.log(max(perim, 1) / max(perim_liso, 1)), fractal(contorno), nervios,
                     textura, relativo, math.log1p(finos * 1e6 / area)])


def folios_y_textos():
    pags = pd.paginas()
    folios = [f for f in pags if (IMG500 / f"f{f}.jpg").exists() and (IMGFULL / f"f{f}.jpg").exists()
              and len(pags[f][1]) >= 20]
    return pags, folios


def calcular_rasgos(folios):
    pfin.ANCHO = ANCHO
    D, F = [], []
    for i, f in enumerate(folios):
        D.append(detalle(IMGFULL / f"f{f}.jpg"))
        F.append(pfin.finos(IMGFULL / f"f{f}.jpg"))
        if (i + 1) % 20 == 0:
            print(f"80 rasgos {i + 1}/{len(folios)}", flush=True)
    return np.array(D), np.array(F)


def texto_rasgos(folios, D, F):
    out = io.StringIO()
    wr = csv.writer(out, lineterminator="\n")
    wr.writerow(["folio"] + NOMBRES + [f"finos2600_{x}" for x in pfin.NOMBRES])
    for f, d, x in zip(folios, D, F):
        wr.writerow([f] + [f"{v:.6g}" for v in d] + [f"{v:.6g}" for v in x])
    return out.getvalue()


class Contraste:
    def __init__(self, pags, folios, seed):
        self.pags, self.folios, self.n = pags, folios, len(folios)
        self.iu = np.triu_indices(self.n, 1)
        meta = {f: pags[f][0] for f in folios}
        Q = np.array([meta[f].get("Q") for f in folios])
        L = np.array([meta[f].get("L") for f in folios])
        H = np.array([meta[f].get("H") for f in folios])
        self.mismo_q = (Q[:, None] == Q[None, :])[self.iu]
        misma_l = (L[:, None] == L[None, :])[self.iu]
        self.principal = misma_l & ~self.mismo_q
        self.estr = [f"{a}{b}" for a, b in zip(L, H)]
        self.rs = random.Random(seed)

    def permutar(self, estratos, rs=None):
        rs = rs or self.rs
        p = np.arange(self.n)
        for e in sorted(set(estratos)):
            idx = [i for i in range(self.n) if estratos[i] == e]
            sh = idx[:]
            rs.shuffle(sh)
            p[idx] = sh
        return p

    def sim_texto(self, docs):
        T = pd.tfidf(docs)
        return np.array([[pd.coseno(T[i], T[j]) for j in range(self.n)] for i in range(self.n)])

    def rho(self, S_img, perm, St, mascara):
        return spearmanr(S_img[np.ix_(perm, perm)][self.iu][mascara], St[self.iu][mascara]).statistic

    def cuadernillo(self, S_img):
        iu, mq = self.iu, self.mismo_q
        obs = S_img[iu][mq].mean() - S_img[iu][~mq].mean()
        nulos = []
        for _ in range(PERMUTACIONES):
            pp = self.permutar([0] * self.n)
            Sp = S_img[np.ix_(pp, pp)][iu]
            nulos.append(Sp[mq].mean() - Sp[~mq].mean())
        return obs, float(np.mean(nulos)), (1 + sum(x >= obs for x in nulos)) / (1 + PERMUTACIONES)


def juegos_de(D, F):
    return {"detalle": pd.tipificar([D]), "finos a 2600 px": pd.tipificar([F]),
            "detalle + finos a 2600 px": pd.tipificar([D, F])}


def fase_calibrar():
    if PRED.exists():
        sys.exit(f"Ya existe {PRED.name}: la predicción no se sobrescribe.")
    pags, folios = folios_y_textos()
    print(len(folios), "páginas con imagen completa y al menos 20 palabras", flush=True)
    D, F = calcular_rasgos(folios)
    RASGOS.write_text(texto_rasgos(folios, D, F), encoding="utf-8")
    C = Contraste(pags, folios, SEED)
    filas = []
    for nombre, X in juegos_de(D, F).items():
        obs, mu, p = C.cuadernillo(np.corrcoef(X))
        filas.append({"juego": nombre, "comprobacion": "parecido del dibujo dentro del cuadernillo menos fuera",
                      "valor": obs, "nulo_medio": mu, "p": p})
        print(f"80 calibrar {nombre:26} cuadernillo {obs:+.4f} (nulo {mu:+.4f}) p {p:.4f}", flush=True)
    # potencia: control positivo de la prueba 23 sobre textos barajados entre páginas de la misma lengua y escriba
    X = juegos_de(D, F)["detalle"]
    S_img = np.corrcoef(X)
    _, grupo = kmeans2(X, 12, seed=SEED, minit="++")
    deteccion = {}
    for r in (0.02, 0.05, 0.10):
        rhos, detect = [], 0
        for rep in range(5):
            rr = random.Random(SEED + int(r * 1000) + rep)
            base = C.permutar(C.estr, rr)
            docs = [[f"zq{grupo[i]}x{rr.randrange(5)}" if rr.random() < r else w for w in pags[folios[base[i]]][1]]
                    for i in range(C.n)]
            St = C.sim_texto(docs)
            obs = C.rho(S_img, np.arange(C.n), St, C.principal)
            nulos = [C.rho(S_img, C.permutar(C.estr), St, C.principal) for _ in range(500)]
            rhos.append(obs)
            detect += int((1 + sum(x >= obs for x in nulos)) / 501 < ALFA)
        deteccion[f"{round(r * 100)}%"] = detect
        filas.append({"juego": "detalle", "comprobacion": f"control positivo: {round(r * 100)} % de palabras ligadas al dibujo "
                      "(textos barajados, 5 réplicas)", "valor": float(np.mean(rhos)), "nulo_medio": "",
                      "p": f"{detect}/5 detectadas"})
        print(f"80 calibrar control positivo {r:.0%}: rho medio {np.mean(rhos):+.4f}, detectadas {detect}/5", flush=True)
    with (RES / "prueba_plantas_detalle_calibracion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    informativa = deteccion["5%"] >= UMBRAL_DETECCION
    pred = {
        "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "script_sha256": sha256(Path(__file__)),
        "rasgos_sha256": sha256(RASGOS),
        "paginas": len(folios),
        "lo_ya_visto": ("Pruebas 23 y 79 en las mismas páginas: sin relación (prueba 79, rasgos finos a 700 px: rho 0,016, "
                        "p 0,30; comprobación de cuadernillo p 0,021). En esta fase no se ha medido la relación real "
                        "dibujo-texto: el control positivo usa textos barajados entre páginas."),
        "deteccion_control_positivo": deteccion,
        "regla": (f"Si el control positivo detecta al menos {UMBRAL_DETECCION} de 5 réplicas con un 5 % de palabras "
                  f"ligadas al dibujo, la prueba es informativa: p Bonferroni < {ALFA} en alguno de los tres juegos "
                  "(misma lengua, distinto cuadernillo) refuta la predicción; si no, se cumple. Si no llega, la prueba "
                  "se declara no informativa, dé lo que dé."),
        "informativa": informativa,
        "prediccion": ("sin relación: p Bonferroni ≥ 0,05 en los tres juegos (como en las pruebas 23 y 79)" if informativa
                       else "no informativa por falta de potencia"),
    }
    PRED.write_text(json.dumps(pred, ensure_ascii=False, indent=1), encoding="utf-8")
    COPIA.write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
    print(f"80 calibrar: detección al 5 % {deteccion['5%']}/5 ({'informativa' if informativa else 'NO informativa'}); "
          "predicción guardada")


def fase_comprobar():
    pred = json.loads(PRED.read_text(encoding="utf-8"))
    if pred["script_sha256"] != sha256(COPIA):
        sys.exit("La copia del script no coincide con la huella registrada.")
    if sha256(RASGOS) != pred["rasgos_sha256"]:
        sys.exit("El archivo de rasgos no coincide con la huella registrada.")
    pags, folios = folios_y_textos()
    D, F = calcular_rasgos(folios)
    if texto_rasgos(folios, D, F) != RASGOS.read_text(encoding="utf-8"):
        sys.exit("Los rasgos recalculados no coinciden con los registrados.")
    C = Contraste(pags, folios, SEED + 1)
    St = C.sim_texto([pags[f][1] for f in folios])
    filas = []
    for nombre, X in juegos_de(D, F).items():
        S_img = np.corrcoef(X)
        for caso, mascara, estratos in (("Todas las parejas; nulo sin restricción", np.ones(len(C.iu[0]), bool), [0] * C.n),
                                        ("Misma lengua, distinto cuadernillo; nulo dentro de lengua y escriba",
                                         C.principal, C.estr)):
            obs = C.rho(S_img, np.arange(C.n), St, mascara)
            nulos = [C.rho(S_img, C.permutar(estratos), St, mascara) for _ in range(PERMUTACIONES)]
            p = (1 + sum(x >= obs for x in nulos)) / (1 + PERMUTACIONES)
            filas.append({"rasgos": nombre, "contraste": caso, "parejas": int(mascara.sum()), "valor": obs,
                          "nulo_medio": float(np.mean(nulos)), "nulo_p95": float(np.percentile(nulos, 95)),
                          "p_unilateral": p, "p_bonferroni_3": min(1.0, 3 * p) if caso.startswith("Misma") else ""})
            print(f"80 {nombre:26} {caso:68} rho {obs:+.4f} (nulo {np.mean(nulos):+.4f}) p {p:.4f}", flush=True)
    principales = [f for f in filas if f["p_bonferroni_3"] != ""]
    if not pred["informativa"]:
        veredicto = "no informativa (potencia insuficiente, registrado antes de mirar)"
    elif min(f["p_bonferroni_3"] for f in principales) < ALFA:
        veredicto = "hay relación entre el detalle del dibujo y el texto (contra la predicción)"
    else:
        veredicto = "sin relación: se cumple la predicción"
    for f in filas:
        f["veredicto"] = veredicto if f is principales[0] else ""
    with (RES / "prueba_plantas_detalle.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    # descriptivo: cuánto cambian los 15 rasgos de la prueba 79 al pasar de 700 a 2600 px
    p79 = {r["folio"]: r for r in csv.DictReader(open(RES / "prueba_plantas_finas_rasgos.csv", encoding="utf-8"))}
    comunes = [i for i, f in enumerate(folios) if f in p79]
    res = []
    for k, nom in enumerate(pfin.NOMBRES):
        a = [float(p79[folios[i]][nom]) for i in comunes]
        b = [F[i, k] for i in comunes]
        res.append({"rasgo": nom, "paginas": len(comunes), "spearman_700_frente_a_2600": spearmanr(a, b).statistic,
                    "mediana_700": float(np.median(a)), "mediana_2600": float(np.median(b))})
    with (RES / "prueba_plantas_detalle_resolucion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(res[0]))
        wr.writeheader()
        wr.writerows(res)
    print(f"80 veredicto: {veredicto}")


if __name__ == "__main__":
    {"calibrar": fase_calibrar, "comprobar": fase_comprobar}[FASE]()
