"""Prueba 90: LA COSTUMBRE DE FORMA DE LOS PLIEGOS, ¿CAMBIA POCO A POCO O A SALTOS? (PREDICCIÓN SELLADA)

La prueba 88 vio que a las dos hojas de un pliego las une la forma de sus palabras. Tres explicaciones dejan huellas distintas al
comparar unos pliegos con otros:
  ESTADOS   pocas costumbres que se repiten (de 2 a 5): claves, fuentes o dialectos. Los pliegos forman montones;
  GRADUAL   una costumbre que evoluciona, como una mano que cambia: los pliegos forman una cadena, cada uno cerca del siguiente;
  PROPIO    cada pliego tiene la suya, sin relación con la de los demás.
Conjunto: los 23 pliegos completos del herbario en lengua A y mano 1 (cuadernillos A a G, O y Q). Es el único con bastantes pliegos
de la misma mano, lengua y sección. LO QUE SALGA VALE SOLO PARA ÉL.

Medida: matriz de parecido entre pliegos con las parejas de signos (raíz de su parte, sin la media). Para que el ruido del muestreo no
cuente, solo se multiplican hojas distintas: entre dos pliegos, sus cuatro parejas de hojas; de un pliego consigo mismo, sus dos hojas.
De la matriz salen rasgos que no dependen del orden: valores propios, vecinos más parecidos, forma del reparto y montones.
Clasificador: bosque aleatorio entrenado con libros fabricados con las mismas páginas y palabras y con libros de TEXTOS REALES: pliegos
sacados de 2 o 3 obras (ESTADOS), una obra que se va convirtiendo en otra (GRADUAL) y mezclas al azar de varias obras en cada pliego
(PROPIO). Se examina con libros nuevos y con textos reales de una lengua que no ha visto.
Un primer diseño entrenaba solo con libros fabricados: acertaba con ellos (77-92 %) y fallaba con los textos reales (28 % en ESTADOS),
porque cada pasaje real tiene además algo propio. Se añadió esa parte propia a las tres clases, sin mirar el Voynich salvo su fuerza.
Con 23 pliegos, GRADUAL y PROPIO no se distinguen (aciertos del 23-62 % en textos reales), así que la pregunta se redujo a dos clases:
¿hay POCAS COSTUMBRES QUE SE REPITEN, sí o no? Los umbrales salen de la calibración: un 5 % de error a cada lado.
Segunda pregunta, ORDEN: ¿se parecen más los pliegos de cuadernillos cercanos? Correlación entre parecido y distancia en cuadernillos;
nulo: 20.000 repartos de los pliegos entre los sitios.

Uso:  python3 -I analisis/prueba_cambio_forma.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import datetime
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_union_pliegos as p88  # noqa: E402

p84, p85, RES = p88.p84, p88.p85, p88.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261290
PRED = RES / "prueba_cambio_forma_prediccion.json"
COPIA = RES / "prueba_cambio_forma_al_registrar.py.txt"
LIBROS = RES / "prueba_cambio_forma_libros.csv"
CLASES = ("ESTADOS", "GRADUAL", "PROPIO")
POR_CLASE, NUEVOS, REALES = 1000, 300, 60
ERROR, PROCESOS, VECES = 0.05, 6, 20000
CUADERNILLOS = "ABCDEFGOQ"
OBRAS = {"italiano": ("Italiano antiguo (Dante)", "Italiano antiguo (Boccaccio)"), "catalán": ("Catalán (Muntaner)", "Catalán (Curial e Güelfa)"),
         "hebreo": ("Hebreo (Albo)", "Hebreo (Nissim de Gerona)"), "árabe": ("Árabe (Ibn Battuta)", "Árabe (Ibn al-Baytar)"),
         "persa": ("Persa (Saadi)", "Persa (Hafez)"), "turco": ("Turco anatolio (Dede Korkut)", "Turco anatolio en verso"),
         "norte de Italia": ("Veneciano antiguo", "Milanés antiguo", "Piamontés antiguo"),
         "alemán": ("Alemán temprano (Ackermann)", "Alemán medio (Nibelungos)", "Alemánico (Justinger)")}
RASGOS = {"fuerza", "diag_cv", *(f"propio_{i}" for i in range(1, 7)), *(f"vecino_{i}" for i in (1, 2, 4, 8)), "reparto_sd", "reparto_asimetria",
          "reparto_curtosis", *(f"montones_{k}" for k in (2, 3, 4, 5)), *(f"cadena_{d}" for d in (1, 2, 4, 8, 14))}
_E = {}


def conjunto():
    """Pliegos del conjunto: cuadernillo y palabras de sus dos hojas (recto, verso)."""
    H = {}
    for h in p84.cargar():
        if h["h"] == "1" and h["l"] == "A" and h["q"] in CUADERNILLOS:
            H.setdefault((h["q"], h["b"]), []).append(h)
    seccion = {}
    for m, L in p84.pis.pcl.todas:
        n = "".join(c for c in m["folio"][1:].split("r")[0].split("v")[0])
        seccion.setdefault(n, []).append(m.get("I"))
    out = []
    for (q, _), v in sorted(H.items()):
        if len(v) == 2 and all("P" not in seccion[str(h["n"])] for h in v):
            out.append((q, v[0]["n"], v[1]["n"], [h["caras"] for h in v]))
    return out


def base():
    if not _E:
        P = conjunto()
        V = p88.Vocab([w for *_, hh in P for c in hh for x in "rv" for w in c[x]])
        num = {w: i for i, w in enumerate(V.voc)}
        real = [[np.array([num[w] for x in "rv" for w in c[x]]) for c in hh] for *_, hh in P]
        largo = [[(len(c["r"]), len(c["v"])) for c in hh] for *_, hh in P]
        t = np.concatenate([x for h in real for x in h])
        _E.update(P=P, V=V, real=real, largo=largo, tipos=np.unique(t, return_counts=True), q=np.array([CUADERNILLOS.index(p[0]) for p in P]))
    return _E


def matriz(V, hojas):
    """Parecido entre pliegos sin ruido de muestreo. hojas: por pliego, dos arrays de palabras."""
    F = np.array([[np.asarray(V.F.B[x].sum(0)).ravel() for x in h] for h in hojas])
    F = np.sqrt(F / F.sum(-1, keepdims=True))
    F -= F.mean((0, 1))
    a, b = F[:, 0], F[:, 1]
    K = (a @ a.T + b @ b.T + a @ b.T + b @ a.T) / 4
    np.fill_diagonal(K, (a * b).sum(1))
    # la media se ha restado con las propias hojas: el ruido compartido es pequeño (1/46) e igual en todos los libros
    return K


def montones(K, k):
    """Parte de la variación que explican k montones (k-medias en las primeras k coordenadas, con comienzos fijos)."""
    w, U = np.linalg.eigh(K)
    X = U[:, ::-1][:, :k] * np.sqrt(np.maximum(w[::-1][:k], 0))
    mejor = np.inf
    for s in range(len(X)):                       # comienzo: un pliego y, cada vez, el más lejano
        c = [s]
        while len(c) < k:
            c.append(int(np.argmax(np.min([((X - X[i]) ** 2).sum(1) for i in c], 0))))
        C = X[c]
        for _ in range(12):
            g = np.argmin(((X[:, None] - C[None]) ** 2).sum(-1), 1)
            C = np.array([X[g == j].mean(0) if (g == j).any() else C[j] for j in range(k)])
        mejor = min(mejor, float(((X - C[g]) ** 2).sum()))
    return 1 - mejor / max(float(((X - X.mean(0)) ** 2).sum()), 1e-12)


def cadena(K):
    """Orden según el primer vector propio y cuánto se parecen los seguidos frente a los alejados."""
    w, U = np.linalg.eigh(K)
    o = np.argsort(U[:, -1])
    K = K[np.ix_(o, o)]
    return [float(np.mean(np.diag(K, d))) for d in (1, 2, 4, 8, 14)]


def rasgos(K):
    n = len(K)
    tr = float(np.trace(K)) / n
    e = abs(tr) + 1e-9
    w = np.linalg.eigvalsh(K)[::-1]
    d = K[~np.eye(n, dtype=bool)].reshape(n, n - 1) / e
    v = np.sort(d, 1)[:, ::-1]
    t = d.ravel()
    z = (t - t.mean()) / t.std()
    f = {"fuerza": tr, "diag_cv": float(np.std(np.diag(K)) / e)}
    f.update({f"propio_{i + 1}": float(w[i] / e / n) for i in range(6)})
    f.update(vecino_1=float(v[:, 0].mean()), vecino_2=float(v[:, 1].mean()), vecino_4=float(v[:, 3].mean()), vecino_8=float(v[:, 7].mean()),
             reparto_sd=float(t.std()), reparto_asimetria=float((z ** 3).mean()), reparto_curtosis=float((z ** 4).mean()))
    f.update({f"montones_{k}": montones(K, k) for k in (2, 3, 4, 5)})
    f.update({f"cadena_{d_}": c / e for d_, c in zip((1, 2, 4, 8, 14), cadena(K))})
    return f


def costumbres(clase, n, d, rng):
    """Por cada sitio del orden de escritura, su costumbre en d ejes (variación media 1)."""
    if clase == "ESTADOS":
        k = int(rng.integers(2, 6))
        c = rng.normal(size=(k, d))
        g = np.concatenate([np.arange(k), rng.integers(k, size=n - k)])
        T, par = c[rng.permutation(g)], k
    elif clase == "PROPIO":
        T, par = rng.normal(size=(n, d)), 0
    else:
        par = float(np.exp(rng.uniform(np.log(.3), np.log(2)))) * n            # alcance de la memoria, en pliegos
        r = np.exp(-1 / par)
        T = np.zeros((n, d))
        T[0] = rng.normal(size=d)
        for i in range(1, n):
            T[i] = r * T[i - 1] + np.sqrt(1 - r * r) * rng.normal(size=d)
    T = T - T.mean(0)
    return T / np.sqrt(max((T ** 2).mean(), 1e-12)), par


def fabricar(clase, rng):
    E = base()
    tipos, cu = E["tipos"]
    X = E["V"].Bn[tipos]
    nb, n = X.shape[1], len(E["largo"])
    d = int(rng.choice([1, 2, 3, 6, 40]))
    T, par = costumbres(clase, n, d, rng)
    ejes = rng.normal(size=(d, nb)) / np.sqrt(d)
    fz = float(np.exp(rng.uniform(np.log(.2), np.log(1.2))))
    sh, sp = rng.uniform(0, .8, 2)
    lam = rng.uniform(0, .7)                                                    # parte propia de cada pliego, en las tres clases
    hojas = []
    for u in range(n):
        base_u = X @ (np.sqrt(1 - lam) * (T[u] @ ejes) + np.sqrt(lam) * rng.normal(size=nb))
        hh = []
        for h in range(2):
            th = base_u + sh * (X @ rng.normal(size=nb))
            t = []
            for m in E["largo"][u][h]:
                if m:
                    w = np.log(cu) + 3 * fz * (th + sp * (X @ rng.normal(size=nb)))
                    w = np.exp(w - w.max())
                    t.append(rng.choice(tipos, m, p=w / w.sum()))
            hh.append(np.concatenate(t))
        hojas.append(hh)
    return matriz(E["V"], hojas), {"ejes": d, "parametro": par, "parte_propia": lam, "fuerza_puesta": fz}


def _lote(a):
    fase, i, n = a
    out = []
    for r in range(n):
        rng = np.random.default_rng([SEED, fase, i, r])
        for clase in CLASES:
            K, par = fabricar(clase, rng)
            out.append({"clase": clase, "lote": i, **par, **rasgos(K)})
            if fase == 2:                             # en los fabricados, el orden de escritura es el del libro
                out[-1]["p_orden"] = orden_libro(K, base()["q"], np.random.default_rng([SEED, 3, i, r]), 2000)[2]
    return out


def _real(a):
    """Libros con pasajes reales. ESTADOS: cada pliego, de una obra. GRADUAL: una obra se va mezclando con otra. PROPIO: mezcla al azar."""
    k, nombre, textos = a
    E = base()
    V = p88.Vocab([w for t in textos for w in t])
    num = {w: i for i, w in enumerate(V.voc)}
    T = [np.array([num[w] for w in t]) for t in textos]
    n, out = len(E["largo"]), []
    for r in range(REALES):
        for c, clase in enumerate(CLASES):
            rng = np.random.default_rng([SEED, 9, k, c, r])
            orden, par = rng.permutation(n), rng.permutation(len(T))
            hojas = []
            for u in range(n):
                if clase == "ESTADOS":
                    p = np.eye(len(T))[int(rng.integers(len(T)))]
                elif clase == "GRADUAL":
                    p = np.zeros(len(T))
                    x = orden[u] / (n - 1)
                    p[par[0]], p[par[1]] = 1 - x, x
                else:
                    p = rng.dirichlet(np.ones(len(T)))
                m = [sum(x) for x in E["largo"][u]]
                tiras = np.array([t[np.arange(s := int(rng.integers(len(t))), s + sum(m)) % len(t)] for t in T])
                t = tiras[rng.choice(len(T), sum(m), p=p), np.arange(sum(m))]
                hojas.append([t[:m[0]], t[m[0]:]])
            out.append({"clase": clase, "obras": nombre, **rasgos(matriz(V, hojas))})
    return out


def tabla(filas):
    ks = [k for k in filas[0] if k in RASGOS]
    return np.array([[float(f[k]) for k in ks] for f in filas]), ks


def bosque(filas):
    """Probabilidad de ESTADOS frente a las otras dos clases juntas, con el mismo peso total para cada lado."""
    from sklearn.ensemble import RandomForestClassifier
    y = np.array([f["clase"] == "ESTADOS" for f in filas])
    return RandomForestClassifier(500, min_samples_leaf=5, class_weight="balanced", random_state=SEED, n_jobs=PROCESOS).fit(tabla(filas)[0], y)


def nota(cl, filas):
    return cl.predict_proba(tabla(filas)[0])[:, 1]


def orden_libro(K, q, rng, veces=VECES):
    a, b = np.triu_indices(len(q), 1)
    d = np.abs(q[a] - q[b]).astype(float)
    z = lambda v: (v - v.mean(-1, keepdims=True)) / v.std(-1, keepdims=True)   # noqa: E731
    x = -z(d)
    P = rng.permuted(np.tile(np.arange(len(q)), (veces, 1)), axis=1)
    nul = (z(K[P[:, a], P[:, b]]) * x).mean(1)
    obs = float((z(K[a, b]) * x).mean())
    return obs, nul, p84.p_sup(nul, obs)


def lejania(X, ref, k=50):
    """Distancia media a los k libros de referencia más cercanos, con los rasgos tipificados."""
    m, e = ref.mean(0), ref.std(0)
    D = np.sqrt(((((X - m) / e)[:, None] - ((ref - m) / e)[None]) ** 2).mean(-1))
    return np.sort(D, 1)[:, :k].mean(1)


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    E = base()
    fu = {n: p for n, (c, p) in p85.fuentes().items() if c == "con significado"}
    with ProcessPoolExecutor(PROCESOS) as ex:
        a = ex.map(_lote, [(1, i, 50) for i in range(POR_CLASE // 50)])
        b = ex.map(_lote, [(2, i, 50) for i in range(NUEVOS // 50)])
        c = ex.map(_real, [(k, n, [fu[x] for x in o]) for k, (n, o) in enumerate(OBRAS.items())])
        A, B, C = ([f for r in z for f in r] for z in (a, b, c))
    PB = nota(bosque(A + C), B)
    ob, PC = np.array([f["obras"] for f in C]), np.zeros(len(C))
    for o in OBRAS:                                      # cada lengua, con un bosque que no la ha visto
        q = ob == o
        PC[q] = nota(bosque(A + [f for f, k in zip(C, q) if not k]), [f for f, k in zip(C, q) if k])
    F, P = B + C, np.concatenate([PB, PC])
    y = np.array([f["clase"] == "ESTADOS" for f in F])
    fz = np.array([f["fuerza"] for f in F])
    v = rasgos(matriz(E["V"], E["real"]))["fuerza"]      # del Voynich solo se mira la fuerza, para calibrar en su rango
    cerca, fab = (fz > v / 2) & (fz < v * 2), np.arange(len(F)) < len(B)
    corte_si = max(float(np.quantile(P[cerca & ~y & g], 1 - ERROR)) for g in (fab, ~fab))
    corte_no = min(float(np.quantile(P[cerca & y & g], ERROR)) for g in (fab, ~fab))
    exa = []
    grupos = [("fabricados", fab & cerca), ("textos reales de una lengua no vista", ~fab & cerca)]
    grupos += [(f"textos reales: {o}", np.concatenate([np.zeros(len(B), bool), ob == o]) & cerca) for o in OBRAS]
    for nom, g in grupos:
        for c in CLASES:
            q = g & np.array([f["clase"] == c for f in F])
            if q.any():
                exa.append({"examen": nom, "clase": c, "libros": int(q.sum()), "dice_si": float((P[q] >= corte_si).mean()), "dice_no": float((P[q] <= corte_no).mean())})
    fb, cb = np.array([f["clase"] for f in B]), cerca[:len(B)]
    po, me = np.array([f["p_orden"] for f in B]), np.array([float(f["parametro"]) for f in B])
    pp = np.array([f["parte_propia"] for f in B])
    for nom, q in (("orden: ESTADOS o PROPIO, sin orden", fb != "GRADUAL"), ("orden: GRADUAL, todos", fb == "GRADUAL"),
                   ("orden: GRADUAL, memoria larga (23 pliegos o más)", (fb == "GRADUAL") & (me >= 23)), ("orden: GRADUAL, memoria corta", (fb == "GRADUAL") & (me < 23)),
                   ("orden: GRADUAL, menos de un tercio propio", (fb == "GRADUAL") & (pp < 1 / 3))):
        exa.append({"examen": nom, "clase": "", "libros": int((q & cb).sum()), "dice_si": float((po[q & cb] < .05).mean())})
    for f in exa:
        print({k: (round(x, 2) if isinstance(x, float) else x) for k, x in f.items()})
    print("cortes: sí si la nota llega a", round(corte_si, 3), "; no si baja de", round(corte_no, 3), "| fuerza del Voynich", round(v, 4))
    p84.escribir("prueba_cambio_forma_calibracion.csv", exa)
    p84.escribir(LIBROS.name, [{"obras": "", **f} for f in A] + C)
    return exa, corte_si, corte_no


def leer_libros():
    with LIBROS.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def medir(cl, X, ref, K, q):
    """Nota, encaje y orden de un libro completo de 23 pliegos."""
    f = rasgos(K)
    x = tabla([f])[0]
    le = float(lejania(x, X)[0])
    return {"pliegos": len(q), "nota": float(cl.predict_proba(x)[0, 1]), "fuerza": f["fuerza"], "percentil_encaje": float((ref < le).mean() * 100), **orden(K, q)}


def orden(K, q):
    obs, nul, p = orden_libro(K, q, np.random.default_rng([SEED, 7]))
    return {"orden_r": obs, "orden_azar": float(nul.mean()), "orden_z": float((obs - nul.mean()) / nul.std()), "orden_p": p}


def preparar(filas):
    X = tabla(filas)[0]
    s = np.random.default_rng([SEED, 8]).choice(len(X), 600, replace=False)
    m, e = X.mean(0), X.std(0)
    Z = (X - m) / e
    ref = np.array([np.sort(np.sqrt(((Z - Z[i]) ** 2).mean(1)))[1:51].mean() for i in s])
    return bosque(filas), X, ref


def veredicto(o, si, no, robusto=True):
    e = "sí" if o["nota"] >= si else "no" if o["nota"] <= no else "sin decidir"
    d = "sí" if o["orden_p"] < .05 and robusto else "no"
    fin = {("no", "sí"): "cambio GRADUAL a lo largo del libro", ("sí", "sí"): "pocas costumbres, por tramos del libro", ("sí", "no"): "pocas costumbres, repartidas sin orden",
           ("no", "no"): "cada pliego lo suyo, o un orden que no es el actual", ("sin decidir", "sí"): "va con el orden del libro; no se sabe si poco a poco o por tramos",
           ("sin decidir", "no"): "sin decidir"}[e, d]
    return e, d, fin


def hojas_de(P, V):
    num = {w: i for i, w in enumerate(V.voc)}
    return [[np.array([num[w] for x in "rv" for w in c[x]]) for c in hh] for *_, hh in P]


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    assert p84.sha(LIBROS) == doc["libros_sha256"], "cambiaron los libros"
    import prueba_transliteraciones as ptr
    cl, X, ref = preparar(leer_libros())
    E = base()
    K, q = matriz(E["V"], E["real"]), E["q"]
    out = [{"analisis": "principal", **medir(cl, X, ref, K, q)}]
    for c in CUADERNILLOS:
        u = np.nonzero(q != CUADERNILLOS.index(c))[0]
        out.append({"analisis": f"orden sin el cuadernillo {c}", "pliegos": len(u), **orden(matriz(E["V"], [E["real"][i] for i in u]), q[u])})
    u = np.nonzero(q < CUADERNILLOS.index("O"))[0]
    out.append({"analisis": "orden solo en los cuadernillos A a G", "pliegos": len(u), **orden(matriz(E["V"], [E["real"][i] for i in u]), q[u])})
    P = [(a, b, c, [{x: [w[1:] for w in h[x] if len(w) > 1] for x in "rv"} for h in hh]) for a, b, c, hh in E["P"]]
    V = p88.Vocab([w for *_, hh in P for c in hh for x in "rv" for w in c[x]])
    out.append({"analisis": "sin el primer signo de cada palabra", **medir(cl, X, ref, matriz(V, hojas_de(P, V)), q)})
    pcl = p84.pis.pcl
    antes = pcl.todas
    metas = {a["folio"]: a for a, _ in antes}
    for nom, limpiar in (("Takahashi IT2a (EVA)", ptr.h3.limpiar_eva), ("Claston GC2a (v101)", ptr.limpiar_general)):
        pcl.todas = [({**metas[a["folio"]]}, L) for a, L in ptr.lineas_con_meta(ptr.FICHEROS[nom], limpiar) if a["folio"] in metas]
        P = conjunto()
        pcl.todas = antes
        V = p88.Vocab([w for *_, hh in P for c in hh for x in "rv" for w in c[x]])
        out.append({"analisis": nom, **medir(cl, X, ref, matriz(V, hojas_de(P, V)), np.array([CUADERNILLOS.index(p[0]) for p in P]))})
    for f in out:
        print({k: (round(x, 3) if isinstance(x, float) else x) for k, x in f.items()})
    p84.escribir("prueba_cambio_forma.csv", out)
    p84.escribir("prueba_cambio_forma_parecidos.csv", [{"pliego": f"{E['P'][i][0]} f{E['P'][i][1]}-f{E['P'][i][2]}", **{f"{p[0]} f{p[1]}-f{p[2]}": float(K[i, j]) for j, p in enumerate(E["P"])}}
                                                       for i in range(len(K))])
    rob = max(f["orden_p"] for f in out if f["analisis"].startswith("orden sin")) <= .10
    print("VEREDICTO:", veredicto(out[0], doc["corte_si"], doc["corte_no"], rob), "| encaje", round(out[0]["percentil_encaje"], 1))


def registrar():
    exa, si, no = calibrar()
    doc = {"prueba": 90, "seed": SEED, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "script_sha256": p84.sha(__file__), "libros_sha256": p84.sha(LIBROS), "corte_si": si, "corte_no": no, "pliegos": [f"{p[0]} f{p[1]}-f{p[2]}" for p in base()["P"]],
           "calibracion": exa,
           "lo_ya_visto": "Pruebas 58 y 76: en el herbario A, las iniciales y su tabla se alejan algo con la distancia (p 0,041 y 0,017). Con eso ya se "
                          "espera que el parecido siga el orden del libro. Del Voynich, para esta prueba, solo se ha mirado la fuerza de la unidad de pliego.",
           "regla": "POCAS COSTUMBRES: sí si la nota llega a corte_si, no si no pasa de corte_no; entre medias, sin decidir. ORDEN: sí si p < 0,05 y p no "
                    "pasa de 0,10 al quitar cada cuadernillo. Si la lejanía supera el percentil 97,5, los libros no se parecen al Voynich y la nota no vale.",
           "prediccion": ["P1: el parecido sigue el orden del libro.", "P2: no sale un sí a pocas costumbres que se repiten.", "P3: el Voynich encaja (percentil de 97,5 o menos)."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


if __name__ == "__main__":
    {"calibrar": registrar, "comprobar": comprobar}[FASE]()
    print("FIN")
