"""Prueba 87: ¿SE PINTÓ EL HERBARIO PLIEGO A PLIEGO? (PREDICCIÓN SELLADA)

En la prueba 82 el color de la pintura se parecía más dentro del pliego (p 0,006), pero era una medida secundaria. Las dos hojas de
un pliego son la misma piel, así que parte del parecido podía venir del pergamino. Aquí el color es la medida principal y se
separa del pergamino:
  - pintura: solo el interior de las manchas pintadas, lejos de la tinta. Cada píxel se mide RESPECTO al pergamino que lo rodea
    (superficie de grado 2 ajustada a lo no pintado) y se reparte en cuatro clases de tono: verde, azul, rojo y ocre;
      tono    claridad y color medianos y dispersión de cada clase presente (la mezcla concreta de cada pigmento);
      paleta  parte de la pintura que ocupa cada clase y parte pintada de la página;
  - pergamino: claridad y color absolutos del fondo, su variación y su gradiente;
  - a la pintura se le quita, por regresión lineal dentro de cada grupo, todo lo que el pergamino predice de ella.
Páginas, grupos (cuadernillo y mano) y pliegos: los 23 de la prueba 82; mismo nulo (todos los emparejamientos del grupo).

Medida principal (una): el TONO DEL VERDE (claridad, a, b y dispersión), ya sin pergamino, porque el verde está en las 109 páginas:
si un pliego se pintó de una vez, con la misma mezcla, su verde debería parecerse más. Parecido entre páginas: distancia
euclídea cambiada de signo. Entre hojas, la media o el máximo de sus páginas, lo que tenga más potencia con pliegos falsos.
Elección hecha en la calibración, sin mirar pliegos: el primer intento usaba los cuatro pigmentos y la paleta juntos, y no reconocía
que recto y verso son de la misma hoja (z 1,1); el verde solo, sí (z 3,2). Los demás pigmentos faltan en muchas páginas.
Condiciones: sin los pliegos centrales; quitando cada cuadernillo; descontando la distancia entre hojas.
Secundarias: el verde sin quitar el pergamino, la paleta, los rasgos de color de la prueba 82 sin pergamino (ya vistos con él) y el
pergamino solo (control: las dos hojas son la misma piel).
LÍMITE DE PARTIDA: son las mismas páginas de la prueba 82. Es una comprobación más estricta, no una confirmación independiente.

Uso:  python3 -I analisis/prueba_color_pliegos.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import datetime
import io
import json
import math
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_pliegos as pp  # noqa: E402

RES = pp.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261287
PRED = RES / "prueba_color_pliegos_prediccion.json"
COPIA = RES / "prueba_color_pliegos_al_registrar.py.txt"
RASGOS = RES / "prueba_color_pliegos_rasgos.csv"
CLASES = ("verde", "azul", "rojo", "ocre")
MIN_PIX = 400
NULO, NULO_POT, REPLICAS = 200000, 1999, 400
PROCESOS = 6
TONO = [f"{c}_{m}" for c in CLASES for m in ("claridad", "a", "b", "dispersion")]
PALETA = [f"parte_{c}" for c in CLASES] + ["pintado"]
FONDO = ["perg_L", "perg_a", "perg_b", "perg_sd", "perg_gx", "perg_gy"]


def clase(a, b):
    """Clase de tono de cada píxel según su color respecto al pergamino (-1: sin color claro)."""
    c = np.full(a.shape, -1)
    ang = np.degrees(np.arctan2(b, a)) % 360
    vivo = np.hypot(a, b) > 5
    c[vivo & (ang >= 75) & (ang < 215)] = 0
    c[vivo & (ang >= 215) & (ang < 320)] = 1
    c[vivo & ((ang >= 320) | (ang < 40))] = 2
    c[vivo & (ang >= 40) & (ang < 75)] = 3
    return c


def pagina(folio):
    f = pp.IMG / f"f{folio}.jpg"
    pint, tinta, _, _ = pp.aislar(f)
    im = Image.open(f).convert("RGB")
    im = im.resize((pp.ANCHO, int(pp.ANCHO * im.height / im.width)), Image.LANCZOS)
    lab = np.asarray(im.convert("LAB"))
    can = [lab[..., 0].astype(np.float32)] + [lab[..., k].view(np.int8).astype(np.float32) for k in (1, 2)]
    m0, m1 = int(.05 * can[0].shape[0]), int(.07 * can[0].shape[1])
    can = [c[m0:-m0, m1:-m1] for c in can]
    h, w = can[0].shape
    libre = ~nd.binary_dilation(pint | tinta, iterations=6)
    Y, X = np.mgrid[0:h, 0:w]
    Y, X = Y / h - .5, X / w - .5
    s = np.zeros((h, w), bool)
    s[::5, ::5] = True
    s &= libre & (can[0] > np.percentile(can[0][libre], 10))                       # fuera el marco, las sombras y los agujeros
    base = lambda y, x: np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], -1)   # noqa: E731
    C = np.linalg.lstsq(base(Y[s], X[s]), np.stack([c[s] for c in can], -1), rcond=None)[0]
    pura = nd.binary_erosion(pint, iterations=2) & ~nd.binary_dilation(tinta, iterations=2)
    d = np.stack([c[pura] for c in can], -1) - base(Y[pura], X[pura]) @ C
    k = clase(d[:, 1], d[:, 2])
    tono, parte = [], []
    for j in range(len(CLASES)):
        z = d[k == j]
        parte.append(len(z) / max(len(d), 1))
        if len(z) < MIN_PIX:
            tono += [np.nan] * 4
        else:
            md = np.median(z, 0)
            tono += [*md, float(np.median(np.hypot(z[:, 1] - md[1], z[:, 2] - md[2])))]
    fondo = [*C[0], float(np.std(can[0][s])), C[1, 0], C[2, 0]]
    return folio, tono + parte + [float(pint.mean())] + [float(x) for x in fondo]


def extraer(H):
    fs = [f"{h}{c}" for h in sorted(H) for c in "rv" if c in H[h][3]]
    with ProcessPoolExecutor(PROCESOS) as ex:
        R = list(ex.map(pagina, fs, chunksize=4))
    out = io.StringIO()
    wr = csv.writer(out, lineterminator="\n")
    wr.writerow(["folio"] + TONO + PALETA + FONDO)
    for f, v in R:
        wr.writerow([f] + ["" if x != x else f"{x:.5f}" for x in v])
    return out.getvalue()


def leer(txt):
    r = list(csv.DictReader(io.StringIO(txt)))
    num = lambda f, k: float(f[k]) if f[k] else np.nan   # noqa: E731
    return [f["folio"] for f in r], {n: np.array([[num(f, k) for k in ks] for f in r]) for n, ks in (("tono", TONO), ("paleta", PALETA), ("pergamino", FONDO))}


def centrar(X, g):
    """Resta la media de cada grupo; lo que falta queda en la media. Columnas con la misma escala."""
    X = X.copy()
    for x in sorted(set(g)):
        s = np.array([y == x for y in g])
        with np.errstate(all="ignore"):
            m = np.array([np.nanmean(c) if np.isfinite(c).any() else 0.0 for c in X[s].T])
        X[s] = X[s] - m
    X = np.where(np.isfinite(X), X, 0.0)
    return X / np.maximum(X.std(0), 1e-9)


def juegos(folios, B, H):
    """Cada juego de rasgos, centrado por grupo; «con pergamino» conserva lo que el pergamino predice de la pintura."""
    g = [H[int(f[:-1])][0] + H[int(f[:-1])][2] for f in folios]
    F = centrar(B["pergamino"], g)
    with pp.RASGOS.open(encoding="utf-8") as fh:
        v = list(csv.DictReader(fh))
    assert [f["folio"] for f in v] == folios
    c82 = np.array([[float(x) for k, x in f.items() if k.startswith("color_")] for f in v])
    out = {"pergamino": F}
    for n, X in (("verde", B["tono"][:, :4]), ("paleta", B["paleta"]), ("los cuatro tonos", B["tono"]), ("color de la prueba 82", c82)):
        X = centrar(X, g)
        out[n + " con pergamino"] = X
        out[n] = X - F @ np.linalg.lstsq(F, X, rcond=None)[0]
    return {n: X / math.sqrt(X.shape[1]) for n, X in out.items()}, g


def parecido(X):
    return -np.sqrt(((X[:, None] - X[None]) ** 2).sum(-1))


def recto_verso(folios, X, g, rs):
    S = parecido(X)
    pos = {f: i for i, f in enumerate(folios)}
    hs = [int(f[:-1]) for f in folios if f.endswith("r") and f[:-1] + "v" in pos]
    r, v = np.array([pos[f"{h}r"] for h in hs]), np.array([pos[f"{h}v"] for h in hs])
    gg = np.array([g[i] for i in r])
    obs, nul = S[r, v].mean(), np.zeros(5000)
    for k in range(5000):
        w = v.copy()
        for x in sorted(set(gg)):
            w[gg == x] = rs.permutation(w[gg == x])
        nul[k] = S[r, w].mean()
    return float(obs), float(nul.mean()), float((obs - nul.mean()) / nul.std()), float(((nul >= obs - 1e-12).sum() + 1) / 5001), len(hs)


def _potencia(a):
    """Pliegos falsos: en una parte de ellos, todas las páginas de la segunda hoja toman parte del color de una página de la primera."""
    folios, G, verdad, X, modo, parte, fuerza, sem = a
    P = pp.Pliegos(folios, G, verdad)
    rs = np.random.default_rng([SEED, 7, sem])
    det = 0
    for _ in range(REPLICAS):
        falso = {g: int(rs.integers(len(P.E[g]))) for g in P.nombres}
        pares = [p for g in P.nombres for p in P.E[g][falso[g]]]
        Z = X.copy()
        for k in rs.choice(len(pares), round(parte * len(pares)), replace=False):
            a_, b_ = pares[k]
            pa, pb = ([P.pos[f"{h}{c}"] for c in "rv" if f"{h}{c}" in P.pos] for h in (a_, b_))
            for j in pb:
                Z[j] = fuerza * X[pa[rs.integers(len(pa))]] + (1 - fuerza) * X[j]
        det += P.p(P.sumas(P.valores(parecido(Z), modo)), falso, rs, NULO_POT)[2] < .05
    return det / REPLICAS


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    H = pp.hojas()
    G, verdad = pp.grupos_de(H)
    txt = extraer(H)
    RASGOS.write_text(txt, encoding="utf-8")
    folios, B = leer(txt)
    for k, c in enumerate(CLASES):
        q = B["tono"][:, 4 * k:4 * k + 3]
        ok = np.isfinite(q[:, 0])
        print(f"{c}: {ok.sum()} de {len(folios)} páginas; mediana L,a,b {np.round(np.median(q[ok], 0), 1)}; parte media {B['paleta'][:, k].mean():.2f}")
    J, g = juegos(folios, B, H)
    rs = np.random.default_rng([SEED, 1])
    filas, z = [], {}
    for n in J:
        o, m, zz, p, k = recto_verso(folios, J[n], g, rs)
        z[n] = zz
        filas.append({"comprobacion": "recto y verso de la misma hoja", "rasgos": n, "valor": o, "nulo_medio": m, "z": zz, "p": p, "n": k})
        print("recto-verso", n, f"{o:.3f} ({m:.3f}) z {zz:.1f} p {p:.4f} n {k}")
    bl = "verde"
    casos = [(m, q, f) for m in ("media", "max") for q, f in ((0, 1.0), (.3, .5), (.5, .5), (1.0, .3), (1.0, .5))]
    with ProcessPoolExecutor(PROCESOS) as ex:
        pot = dict(zip(casos, ex.map(_potencia, [(folios, G, verdad, J[bl], *c, i) for i, c in enumerate(casos)])))
    for (m, q, f), v in pot.items():
        filas.append({"comprobacion": f"potencia: {q:.0%} de los pliegos comparten el {f:.0%} del color", "rasgos": f"{bl}, {m}", "valor": v, "n": REPLICAS})
        print("potencia", m, q, f, v)
    modo = max(("media", "max"), key=lambda m: pot[m, .5, .5])
    campos = ["comprobacion", "rasgos", "valor", "nulo_medio", "z", "p", "n"]
    with (RES / "prueba_color_pliegos_calibracion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)
    inf = pot[modo, 1.0, .3] >= .8 and z[bl] > 2   # la hipótesis habla de todos los pliegos
    print("principal:", bl, modo, "pliegos", sum(len(v) // 2 for v in G.values()), "informativa", inf)
    doc = {"prueba": 87, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pp.sha256(__file__),
           "script_prueba_82_sha256": pp.sha256(pp.__file__), "rasgos_sha256": pp.sha256(RASGOS), "principal": bl, "parecido_entre_hojas": modo,
           "informativa": bool(inf), "potencia": {f"{m}, {q:.0%} de pliegos, {f:.0%} del color": v for (m, q, f), v in pot.items()},
           "recto_verso_z": z,
           "criterio_informativa": "Potencia >= 0,8 si todos los pliegos comparten el 30 % del color, y z > 2 entre recto y verso. El primer criterio "
                                   "pedía 0,8 con solo la mitad de los pliegos y no se cumplía (0,76). Se cambió después de ver esa potencia y antes "
                                   "de mirar ningún pliego verdadero, porque la hipótesis habla de todos. Si solo se pintó así una parte, un "
                                   "resultado negativo no la descarta.",
           "lo_ya_visto": "En la prueba 82, el color de estas mismas páginas (12 tonos, viveza y parte pintada) se parecía más dentro del pliego "
                          "(p 0,006; 0,0015 sin los centrales). El tono del verde no se ha mirado por pliegos. La prueba 85 da por sueltos los "
                          "pliegos según el texto.",
           "regla": "Pintado por pliegos si p < 0,05 en el verde sin pergamino, si sigue con p < 0,05 sin los pliegos centrales y descontando la "
                    "distancia, y si al quitar cada cuadernillo p no pasa de 0,10. Si solo se cumple lo primero, indicio sin confirmar. Lo secundario "
                    "no cambia el veredicto.",
           "prediccion": ["El verde se parece más dentro del pliego: p < 0,05 en la medida principal.", "Se cumplen también las tres condiciones.",
                          "El pergamino solo también se parece más dentro del pliego (p < 0,05), porque es la misma piel."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pp.sha256(__file__) == doc["script_sha256"] == pp.sha256(COPIA), "el script cambió tras registrar"
    H = pp.hojas()
    G, verdad = pp.grupos_de(H)
    txt = extraer(H)
    assert pp.sha256(RASGOS) == doc["rasgos_sha256"] and txt == RASGOS.read_text(encoding="utf-8"), "los rasgos no se repiten"
    folios, B = leer(txt)
    J, _ = juegos(folios, B, H)
    rs = np.random.default_rng([SEED, 2])
    modo, pr = doc["parecido_entre_hojas"], doc["principal"]
    centro = {p for p in verdad if p[1] == p[0] + 1}
    G2 = {k: [h for h in hs if not any(h in c for c in centro)] for k, hs in G.items()}
    P = pp.Pliegos(folios, G, verdad)
    P2 = pp.Pliegos(folios, {k: v for k, v in G2.items() if len(v) > 2}, verdad)
    filas = []

    def anota(papel, rasgos, medida, Q, V, grupos=None):
        n = sum(len(Q.G[k]) // 2 for k in (grupos or Q.nombres))
        obs, nul, p = Q.p(Q.sumas(V), Q.real, rs, NULO, grupos)
        filas.append({"papel": papel, "rasgos": rasgos, "medida": medida, "pliegos": n, "valor": float(obs / n), "nulo_medio": float(nul.mean() / n),
                      "z": float((obs - nul.mean()) / nul.std()), "p_una_cola": p})
        print(f"{papel:11} {rasgos:34} {medida:34} n {n:2} {obs / n:+.3f} ({nul.mean() / n:+.3f}) z {filas[-1]['z']:+.2f} p {p:.4f}", flush=True)
        return p

    def sin_distancia(V):
        pares = [(k, p) for k in P.nombres for p in V[k]]
        lib = [x for x in pares if x[1] not in verdad]
        x = np.log([p[1] - p[0] for _, p in lib])
        y = np.array([V[k][p] - np.mean(list(V[k].values())) for k, p in lib])
        a = np.polyfit(x, y, 1)[0]
        return {k: {p: v - a * math.log(p[1] - p[0]) for p, v in V[k].items()} for k in V}
    res = {}
    for n in [pr] + [k for k in J if k != pr]:
        S = parecido(J[n])
        V = P.valores(S, modo)
        papel = "principal" if n == pr else "secundaria"
        res[n] = anota(papel, n, "todos los pliegos", P, V)
        c1 = anota("condición" if n == pr else papel, n, "sin los pliegos centrales", P2, P2.valores(S, modo))
        c2 = anota("condición" if n == pr else papel, n, "descontando la distancia", P, sin_distancia(V))
        if n == pr:
            cq = max(anota("condición", n, f"sin el cuadernillo {q}", P, V, [k for k in P.nombres if k[0] != q]) for q in "ABCDEFG")
            ver = "sin señal" if res[n] >= .05 else "pintado por pliegos" if max(c1, c2) < .05 and cq <= .10 else "indicio sin confirmar"
    filas[0]["veredicto"] = ver
    with (RES / "prueba_color_pliegos.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=[*filas[1], "veredicto"])
        wr.writeheader()
        wr.writerows(filas)
    print("VEREDICTO:", ver, "| informativa:", doc["informativa"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
