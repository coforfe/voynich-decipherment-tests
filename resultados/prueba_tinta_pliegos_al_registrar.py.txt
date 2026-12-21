"""Prueba 91: ¿CAMBIA LA TINTA DE UN PLIEGO A OTRO, Y VA CON EL TEXTO? (PREDICCIÓN SELLADA)

La forma de las palabras va por pliegos (prueba 88) y no cambia poco a poco (90). Si cada pliego es una sesión, su tinta debería ser más
parecida dentro del pliego; y si lo que cambia el texto es la sesión, los pliegos con texto parecido tendrían tintas parecidas.
Medida: en las 109 páginas del herbario de las pruebas 82 y 87, solo la escritura: trazos sueltos que forman renglones, sin el dibujo,
sus contornos ni los calcos. En trozos de una o dos palabras, el centro del trazo RESPECTO al pergamino de al lado: claridad, a y b.
Se le quita lo que predicen, dentro de cada grupo, el pergamino (rasgos de la 87) y, en la primera
pregunta, también los signos que tiene la página (tres ejes), porque unos signos dejan más tinta que otros.
Dos preguntas, cada una con p < 0,025:
  PLIEGOS   ¿se parece más la tinta de las dos hojas de un pliego que la de otras hojas del cuadernillo? Nulo exacto de la 82 y la 87.
            Condiciones: sin los centrales y descontando la distancia, p < 0,05; quitando cada cuadernillo, p <= 0,10.
  TEXTO     ¿los pliegos con signos parecidos tienen tintas parecidas? Mantel de la 89, con las parejas de signos.
            Condición: quitando cada cuadernillo, p <= 0,10.
La potencia se calcula con la regla entera.
Elección hecha en la calibración, sin mirar pliegos: el primer intento añadía la dispersión de la claridad entre trozos, que no reconoce
que recto y verso son de la misma hoja (z -0,3); sin ella, el tono sí (z 3,3). Los rasgos del trazo no lo reconocen y son secundarios.

Uso:  python3 -I analisis/prueba_tinta_pliegos.py <carpeta_proyecto> calibrar|comprobar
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
import prueba_texto_color as p89  # noqa: E402

p84, p87, pp, RES = p89.p84, p89.p87, p89.pp, p89.RES
FINA = pp.ROOT / "datos" / "raw" / "beinecke" / "herbario_2000"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261291
PRED = RES / "prueba_tinta_pliegos_prediccion.json"
COPIA = RES / "prueba_tinta_pliegos_al_registrar.py.txt"
RASGOS = RES / "prueba_tinta_pliegos_rasgos.csv"
PROCESOS, NULO, NULO_POT, REPLICAS, ALFA = 6, 200000, 1999, 100, .025
TINTA = ["tinta_L", "tinta_a", "tinta_b"]
TRAZO = ["dispersion", "grosor", "alto_letra", "renglon"]


def texto_de(folio):
    """Máscara de la escritura a 1000 px: trazos sueltos, fuera del dibujo, que forman renglones."""
    pint, tinta, _, _ = pp.aislar(pp.IMG / f"f{folio}.jpg")
    d, _ = pp.dibujo(pint, tinta)
    t = tinta & ~nd.binary_dilation(d | pint, iterations=4)
    e, n = nd.label(t, np.ones((3, 3)))
    ob = nd.find_objects(e)
    ok = np.zeros(n + 1, bool)
    for i, o in enumerate(ob, 1):
        al, an = o[0].stop - o[0].start, o[1].stop - o[1].start
        ok[i] = 4 <= al <= 45 and 3 <= an <= 110
    t = ok[e]
    r = nd.binary_closing(np.pad(t, 30), np.ones((1, 27)))[30:-30, 30:-30]     # une las letras de un renglón
    r = nd.binary_opening(r, np.ones((1, 60)))
    e2, n2 = nd.label(nd.binary_dilation(r, np.ones((5, 1))), np.ones((3, 3)))
    ren = []
    for i, o in enumerate(nd.find_objects(e2), 1):
        m = t[o] & (e2[o] == i)
        if o[1].stop - o[1].start >= 80 and m.any(1).sum() <= 60 and (np.diff(m.any(0).astype(int)) == 1).sum() >= 6:
            ren.append(o)
    return t, e2, ren, d


def pagina(folio):
    t, e2, ren, d = texto_de(folio)
    im = Image.open(FINA / f"f{folio}.jpg").convert("RGB")
    lab = np.asarray(im.convert("LAB"))
    can = [lab[..., 0].astype(np.float32)] + [lab[..., k].view(np.int8).astype(np.float32) for k in (1, 2)]
    H1 = int(pp.ANCHO * im.height / im.width)
    m0, m1 = int(.05 * H1), int(.07 * pp.ANCHO)
    f = im.width / pp.ANCHO
    val, alto, gro = [], [], []
    for o in ren:
        y0, y1, x0, x1 = (int(round(v * f)) for v in (o[0].start + m0 - 4, o[0].stop + m0 + 4, o[1].start + m1, o[1].stop + m1))
        z = np.stack([c[y0:y1, x0:x1] for c in can], -1)
        ma = np.zeros((o[0].stop - o[0].start + 8, o[1].stop - o[1].start), bool)
        ma[4:-4] = t[o]
        ma = np.asarray(Image.fromarray(ma).resize((z.shape[1], z.shape[0]))) > 0
        cerca = nd.binary_dilation(ma, iterations=3)
        lejos = ~nd.binary_dilation(ma, iterations=6)
        for k in range(0, z.shape[1] - 59, 120):                              # trozos de unos 120 px: una o dos palabras
            s = slice(k, k + 120)
            if lejos[:, s].sum() < 200 or cerca[:, s].sum() < 150:
                continue
            fo = z[:, s][lejos[:, s]]
            fo = fo[fo[:, 0] >= np.percentile(fo[:, 0], 25)].mean(0)          # pergamino limpio
            q = z[:, s] - fo
            ti = cerca[:, s] & (q[..., 0] < -22)
            if ti.sum() < 80:
                continue
            nu = ti & (q[..., 0] <= np.percentile(q[..., 0][ti], 40))         # el centro del trazo, sin el borde difuminado
            val.append(q[nu].mean(0))
            gro.append(2 * ti.sum() / max((ti & ~nd.binary_erosion(ti)).sum(), 1))
        e, _ = nd.label(ma, np.ones((3, 3)))
        alto += [b[0].stop - b[0].start for b in nd.find_objects(e)]
    if len(val) < 8:
        return folio, [np.nan] * 7 + [len(val)]
    v = np.array(val)
    cy = np.sort([(o[0].start + o[0].stop) / 2 * f for o in ren])
    g = np.diff(cy)
    g = g[(g > 30) & (g < 90)]
    med = np.sort(v, 0)[len(v) // 5:len(v) - len(v) // 5].mean(0)               # media recortada
    return folio, [*med, float(np.median(np.abs(v[:, 0] - np.median(v[:, 0])))), float(np.median(gro)), float(np.median(alto)),
                   float(np.median(g)) if len(g) > 2 else np.nan, len(val)]


def extraer(fs):
    with ProcessPoolExecutor(PROCESOS) as ex:
        R = list(ex.map(pagina, fs, chunksize=4))
    out = io.StringIO()
    wr = csv.writer(out, lineterminator="\n")
    wr.writerow(["folio"] + TINTA + TRAZO + ["trozos"])
    for f, v in R:
        wr.writerow([f] + ["" if x != x else f"{x:.5f}" for x in v])
    return out.getvalue()


def signos_pagina(folios):
    """Tres ejes de la frecuencia de signos de cada página."""
    T = {h["n"]: h for h in p84.cargar()}
    tx = ["".join(T[int(f[:-1])]["caras"][f[-1]]) for f in folios]
    al = sorted(set("".join(tx)))
    F = np.sqrt(np.array([[t.count(c) for c in al] for t in tx], float) / np.array([[len(t)] for t in tx]))
    F -= F.mean(0)
    u, d, _ = np.linalg.svd(F, full_matrices=False)
    return u[:, :3] * d[:3]


def cargar():
    H = pp.hojas()
    G, verdad = pp.grupos_de(H)
    with RASGOS.open(encoding="utf-8") as fh:
        R = list(csv.DictReader(fh))
    folios = [f["folio"] for f in R]
    num = lambda ks: np.array([[float(f[k]) if f[k] else np.nan for k in ks] for f in R])   # noqa: E731
    f87, B = p87.leer(p87.RASGOS.read_text(encoding="utf-8"))
    assert f87 == folios
    g = [H[int(f[:-1])][0] + H[int(f[:-1])][2] for f in folios]
    perg, sig = p87.centrar(B["pergamino"], g), p87.centrar(signos_pagina(folios), g)
    J = {}
    for n, ks in (("tinta", TINTA), ("claridad", TINTA[:1]), ("trazo", TRAZO)):
        X = p87.centrar(num(ks), g)
        for m, F in (("tal cual", None), ("sin pergamino", perg), ("sin pergamino ni signos", np.hstack([perg, sig]))):
            Y = X if F is None else X - F @ np.linalg.lstsq(F, X, rcond=None)[0]
            J[f"{n} {m}"] = Y / math.sqrt(X.shape[1])
    return H, G, verdad, folios, g, J


class Pliegos1:
    """La regla entera de la primera pregunta."""

    def __init__(self, folios, G, verdad):
        self.verdad = verdad
        centro = {p for p in verdad if p[1] == p[0] + 1}
        G2 = {k: [h for h in hs if not any(h in c for c in centro)] for k, hs in G.items()}
        self.P = pp.Pliegos(folios, G, verdad)
        self.P2 = pp.Pliegos(folios, {k: v for k, v in G2.items() if len(v) > 2}, verdad)

    def sin_distancia(self, V, ciertos):
        pares = [(k, p) for k in self.P.nombres for p in V[k] if p not in ciertos]
        x = np.log([p[1] - p[0] for _, p in pares])
        y = np.array([V[k][p] - np.mean(list(V[k].values())) for k, p in pares])
        a = np.polyfit(x, y, 1)[0]
        return {k: {p: v - a * math.log(p[1] - p[0]) for p, v in V[k].items()} for k in V}

    def filas(self, X, modo, rs, n):
        P, P2, S = self.P, self.P2, p87.parecido(X)
        V = P.valores(S, modo)
        out = {"todos los pliegos": (P, V, None), "sin los pliegos centrales": (P2, P2.valores(S, modo), None),
               "descontando la distancia": (P, self.sin_distancia(V, self.verdad), None)}
        for q in "ABCDEFG":
            out[f"sin el cuadernillo {q}"] = (P, V, [k for k in P.nombres if k[0] != q])
        return {m: (*Q.p(Q.sumas(v), Q.real, rs, n, g), sum(len(Q.G[k]) // 2 for k in (g or Q.nombres))) for m, (Q, v, g) in out.items()}


def cumple(p, alfa=ALFA):
    c = [v for k, v in p.items() if k.startswith("sin el cuadernillo")]
    resto = [p[k] for k in ("sin los pliegos centrales", "descontando la distancia") if k in p]
    return p["todos los pliegos"] < alfa and all(x < .05 for x in resto) and max(c) <= .10


def _pot1(a):
    """Se barajan las hojas de cada grupo (se pierde lo verdadero) y las segundas hojas toman parte de la tinta de su pareja."""
    folios, G, verdad, X, modo, parte, sem = a
    R, rs = Pliegos1(folios, G, verdad), np.random.default_rng([SEED, 7, sem])
    pos = {f: i for i, f in enumerate(folios)}
    pag = lambda h: [pos[f"{h}{c}"] for c in "rv" if f"{h}{c}" in pos]   # noqa: E731
    pares = [p for g in R.P.nombres for p in R.P.E[g][R.P.real[g]]]
    n1 = n2 = 0
    for _ in range(REPLICAS):
        Z = X.copy()
        for hs in G.values():
            for h, k in zip(hs, rs.permutation(hs)):
                o = pag(k)
                for i, j in enumerate(pag(h)):
                    Z[j] = X[o[i % len(o)]]
        Y = Z.copy()
        for a_, b_ in pares:
            pa = pag(a_)
            for j in pag(b_):
                Y[j] = parte * Z[pa[rs.integers(len(pa))]] + (1 - parte) * Z[j]
        p = {k: v[2] for k, v in R.filas(Y, modo, rs, NULO_POT).items()}
        n1 += p["todos los pliegos"] < ALFA
        n2 += cumple(p)
    return {"pregunta": "pliegos", "caso": f"{modo}, comparten el {parte:.0%} de la tinta", "p < 0,025": n1 / REPLICAS, "regla entera": n2 / REPLICAS}


def datos_texto(H, folios, J, nombre):
    """Pliegos de la prueba 89 (lengua A, mano 1) y su tinta media."""
    U, q, E, txt, _ = p89.cargar()
    h = np.array([int(f[:-1]) for f in folios])
    return U, q, E, txt, np.array([J[nombre][np.isin(h, u)].mean(0) for u in U])


def regla2(St, Sv, q, rs, n):
    out = {"todos los pliegos": (*p89.mantel(St, Sv, q, "todas", rs, n), len(q))}
    for x in np.unique(q):
        s = q != x
        out[f"sin el cuadernillo {x}"] = (*p89.mantel(St[np.ix_(s, s)], Sv[np.ix_(s, s)], q[s], "todas", rs, n), int(s.sum()))
    return out


def _pot2(a):
    """Tandas falsas de la prueba 89: los pliegos de una tanda comparten parte de las palabras y de la tinta."""
    q, E, txt, X, ft, fv, k, sem = a
    rs = np.random.default_rng([SEED, 8, sem])
    n1 = n2 = 0
    for _ in range(REPLICAS):
        V = p89.centrar(X, q)[rs.permutation(len(q))]
        tanda, fuente, t = rs.integers(k, size=len(q)), rs.permutation(len(q)), []
        for i, ws in enumerate(txt):
            ws = np.array(ws)
            s = rs.random(len(ws)) < ft
            ws[s] = rs.choice(txt[fuente[tanda[i]]], int(s.sum()))
            t.append(ws.tolist())
        V = (1 - fv) * V + fv * V[fuente[tanda]]
        p = {m: v[2] for m, v in regla2(p89.s_texto(E, t, q, "signos"), p89.s_verde(V, q), q, rs, 999).items()}
        n1 += p["todos los pliegos"] < ALFA
        n2 += cumple(p)
    return {"pregunta": "texto", "caso": f"{k} tandas comparten el {ft:.0%} de las palabras y el {fv:.0%} de la tinta", "p < 0,025": n1 / REPLICAS, "regla entera": n2 / REPLICAS}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    H = pp.hojas()
    if not RASGOS.exists() or "rehacer" in sys.argv:
        RASGOS.write_text(extraer([f"{h}{c}" for h in sorted(H) for c in "rv" if c in H[h][3]]), encoding="utf-8")
    H, G, verdad, folios, g, J = cargar()
    rs, filas = np.random.default_rng([SEED, 1]), []
    for n in J:
        o, m, z, p, k = p87.recto_verso(folios, J[n], g, rs)
        filas.append({"pregunta": "control: recto y verso de la misma hoja", "caso": n, "n": k, "z": z, "p": p})
        print(filas[-1])
    X = J["tinta sin pergamino ni signos"]
    _, q, E, txt, Xt = datos_texto(H, folios, J, "tinta sin pergamino")
    casos1 = [(m, x) for m in ("media", "max") for x in (0, .3, .4, .5)]
    casos2 = [(0, 0, 4), (.2, .5, 4), (.3, .5, 4), (.4, .7, 4), (.4, .7, 7)]
    a = [(folios, G, verdad, X, *c, 10 * i + v) for i, c in enumerate(casos1) for v in range(6)]          # 600 réplicas por caso
    b = [(q, E, txt, Xt, *c, 100 + 10 * i + v) for i, c in enumerate(casos2) for v in range(4)]           # 400
    with ProcessPoolExecutor(PROCESOS) as ex:
        pb, pa = [ex.submit(_pot2, x) for x in b], [ex.submit(_pot1, x) for x in a]
        crudo = [f.result() for f in pa + pb]
    pot = {}
    for f in crudo:
        pot.setdefault((f["pregunta"], f["caso"]), []).append(f)
    pot = [{"pregunta": k[0], "caso": k[1], "n": REPLICAS * len(v), **{c: float(np.mean([x[c] for x in v])) for c in ("p < 0,025", "regla entera")}} for k, v in pot.items()]
    for f in pot:
        print(f)
    p84.escribir("prueba_tinta_pliegos_calibracion.csv", filas + pot)
    m = max(("media", "max"), key=lambda m: next(f["regla entera"] for f in pot if f["caso"].startswith(m) and "40%" in f["caso"]))
    doc = {"prueba": 91, "seed": SEED, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": p84.sha(__file__),
           "rasgos_sha256": p84.sha(RASGOS), "parecido_entre_hojas": m, "calibracion": filas + pot,
           "lo_ya_visto": "Texto y verde van por pliegos (84, 85, 87 y 88), sin vínculo visible entre ellos (89). La tinta se ha medido en las pruebas 43, 49 "
                          "y 65, siempre dentro de la página. No se ha mirado nunca por pliegos. En la calibración, solo recto frente a verso.",
           "regla": "PLIEGOS: sí si p < 0,025 en la medida principal, p < 0,05 sin los centrales y descontando la distancia, y p <= 0,10 quitando cada "
                    "cuadernillo; si solo lo primero, indicio sin confirmar. TEXTO: sí si p < 0,025 y p <= 0,10 quitando cada cuadernillo; un "
                    "resultado negativo NO es informativo, porque aun un vínculo fuerte se vería solo el 35-55 % de las veces. Lo secundario no cambia el veredicto.",
           "prediccion": ["P1: la tinta va por pliegos (regla entera).", "P2: sin vínculo entre texto y tinta (p >= 0,025), como con el verde."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print("hojas:", m)


def comprobar(real=True):
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    H = pp.hojas()
    txt = extraer([f"{h}{c}" for h in sorted(H) for c in "rv" if c in H[h][3]])
    assert p84.sha(RASGOS) == doc["rasgos_sha256"] and txt == RASGOS.read_text(encoding="utf-8"), "los rasgos no se repiten"
    analizar(*cargar(), doc["parecido_entre_hojas"], "prueba_tinta_pliegos.csv")


def analizar(H, G, verdad, folios, g, J, modo, salida):
    rs, filas = np.random.default_rng([SEED, 2]), []

    def anota(pregunta, papel, medida, res):
        for m, (obs, nul, p, n) in res.items():
            k = n if pregunta == "pliegos" else 1
            filas.append({"pregunta": pregunta, "papel": papel if m == "todos los pliegos" or papel == "secundaria" else "condición", "medida": medida, "caso": m, "pliegos": n,
                          "valor": float(obs / k), "nulo_medio": float(nul.mean() / k), "z": float((obs - nul.mean()) / nul.std()), "p_una_cola": p})
            f = filas[-1]
            print(f"{pregunta:8} {f['papel']:11} {medida:32} {m:26} n {n:2} {f['valor']:+.3f} ({f['nulo_medio']:+.3f}) z {f['z']:+.2f} p {p:.4f}", flush=True)
        return {m: v[2] for m, v in res.items()}
    R = Pliegos1(folios, G, verdad)
    p1 = anota("pliegos", "principal", "tinta sin pergamino ni signos", R.filas(J["tinta sin pergamino ni signos"], modo, rs, NULO))
    for n in J:
        if n != "tinta sin pergamino ni signos":
            anota("pliegos", "secundaria", n, {"todos los pliegos": R.filas(J[n], modo, rs, NULO)["todos los pliegos"]})
    U, q, E, txt, Xt = datos_texto(H, folios, J, "tinta sin pergamino")
    St, Sv = p89.s_texto(E, txt, q, "signos"), p89.s_verde(Xt, q)
    p2 = anota("texto", "principal", "signos y tinta", regla2(St, Sv, q, rs, 50000))
    uno = lambda a, b: {"todos los pliegos": (*p89.mantel(a, b, q, "todas", rs, 50000), len(q))}   # noqa: E731
    anota("texto", "secundaria", "palabras y signos, y tinta", uno(p89.s_texto(E, txt, q), Sv))
    anota("texto", "secundaria", "signos y claridad", uno(St, p89.s_verde(datos_texto(H, folios, J, "claridad sin pergamino")[4], q)))
    anota("texto", "secundaria", "signos y trazo", uno(St, p89.s_verde(datos_texto(H, folios, J, "trazo sin pergamino")[4], q)))
    anota("texto", "secundaria", "verde (87) y tinta", uno(p89.s_verde(p89.cargar()[4]["verde"], q), Sv))
    v1 = "sí" if cumple(p1) else "indicio sin confirmar" if p1["todos los pliegos"] < ALFA else "sin señal"
    v2 = "sí" if cumple(p2) else "indicio sin confirmar" if p2["todos los pliegos"] < ALFA else "sin señal"
    filas[0]["veredicto"] = f"tinta por pliegos: {v1}; vínculo con el texto: {v2}"
    if salida:
        p84.escribir(salida, filas)
    print("VEREDICTO:", filas[0]["veredicto"])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
