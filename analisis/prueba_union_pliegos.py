"""Prueba 88: ¿QUÉ UNE EL TEXTO DE CADA PLIEGO: PALABRAS PROPIAS, COSTUMBRE O COPIA? (PREDICCIÓN SELLADA)

El texto de las dos hojas de un pliego se parece (prueba 84), y más de lo que explica escribirlo en pliegos sueltos (prueba 85).
Aquí se pregunta de qué está hecho ese parecido. Se fabrican libros con las páginas, los grupos (cuadernillo, escriba, lengua) y
LAS MISMAS PALABRAS del Voynich, a los que se da una unidad de pliego conocida:
  PALABRAS   cada pliego lleva un pasaje de un texto real de otro sitio. Las palabras del pasaje se cambian por palabras del
             Voynich de su grupo, de la más a la menos frecuente. El pliego tiene vocabulario propio, como cuando cambia el asunto;
  COSTUMBRE  palabras del grupo al azar, pero cada pliego prefiere unas parejas de signos: cambia la forma, no el asunto;
  COPIA      palabras del grupo al azar, y una parte se copia de lo ya escrito en el mismo pliego, a veces con un signo cambiado;
  MIXTA      del 30 al 70 % de las palabras, de COSTUMBRE; las demás, de PALABRAS o de COPIA.
La fuerza es al azar en cada libro, en márgenes que se solapan entre los modos. En PALABRAS, el pasaje es más o menos corto y sus
palabras se vuelven a sortear, así que el asunto puede ser muy estrecho; una parte sale de otro pasaje propio de cada hoja y de
cada página. En COSTUMBRE hay también preferencias de hoja y de página;
en COPIA, ventanas distintas. La mitad de los libros usa las palabras de los textos reales, sin pasar por el Voynich: en una
lengua, al cambiar el asunto cambian también las formas, y eso se pierde al traducir por frecuencia. El clasificador usa las dos.
Un primer diseño tenía fuerzas muy distintas en cada modo y acertaba por la fuerza, no por la clase; en el
segundo, los libros de PALABRAS no tenían variación de hoja. Los dos se corrigieron sin mirar el Voynich.

Medidas: parecido entre páginas, tipificado en cada grupo, en las dos hojas de un pliego y en las dos caras de una hoja:
  raras       palabras que salen de 2 a 15 veces en el libro (coseno);
  frecuentes  las 50 palabras más usadas (coseno);
  forma       parejas de signos de las palabras que las dos páginas NO comparten;
  variantes   palabras de una página que están a un signo de distancia de otra palabra de la otra página.
Clasificador: los 100 libros más cercanos en las cuatro medidas de pliego; las de hoja solo se describen. Se examina apartando todos los libros del mismo texto, y solo
con los que tienen una unidad de pliego parecida.
Dos preguntas: ¿hay costumbre de forma? (COSTUMBRE + MIXTA) y ¿hay vocabulario propio? (PALABRAS + COPIA + MIXTA). Asunto y copia se
distinguen peor en la calibración: el modo concreto solo se nombra si él solo llega a 0,80.
LÍMITE DE PARTIDA: un galimatías que tuviera palabras favoritas en cada pliego contaría como PALABRAS.

Uso:  python3 -I analisis/prueba_union_pliegos.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_montaje_pliegos as p85  # noqa: E402

p84, RES = p85.p84, p85.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261288
PRED = RES / "prueba_union_pliegos_prediccion.json"
COPIA = RES / "prueba_union_pliegos_al_registrar.py.txt"
LIBROS = RES / "prueba_union_pliegos_libros.csv"
MODOS = ("PALABRAS", "COSTUMBRE", "COPIA", "MIXTA")
FORMA, VOCAB = [1, 3], [0, 2, 3]
RASGOS = ("raras", "frecuentes", "forma", "variantes")
MEDIDAS = tuple(f"{r}_{p}" for p in ("pliego", "hoja") for r in RASGOS)
POR_TEXTO = 20
K, K_ENC, UMBRAL, PROCESOS = 100, 25, 0.8, 6
_E = {}


class Vocab:
    """Palabras numeradas, sus parejas de signos y sus vecinas a un signo de distancia."""
    def __init__(self, palabras):
        self.F = p85.Fuente(palabras)
        self.voc = sorted(set(palabras))
        cub = collections.defaultdict(set)
        for i, w in enumerate(self.voc):
            for k in range(len(w)):
                cub[w[:k] + "\0" + w[k + 1:]].add(i)       # cambiar un signo
            for k in range(len(w) + 1):
                cub[w[:k] + "\0" + w[k:]].add(i)           # poner o quitar un signo
        pares = {(a, b) for s in cub.values() if len(s) > 1 for a in s for b in s if a != b}
        ar = np.array(sorted(pares)).reshape(-1, 2)
        n = len(self.voc)
        self.N = sparse.csr_matrix((np.ones(len(ar)), (ar[:, 0], ar[:, 1])), shape=(n, n))
        b = self.F.B
        self.Bn = sparse.diags(1 / np.asarray(b.sum(1)).ravel()) @ b


def medir(V, hojas, M, detalle=None):
    """hojas: por cada hoja, (recto, verso) como números de palabra. detalle: lista donde dejar el parecido de cada pareja."""
    pag = [hojas[i]["rv".index(c)] for i, c in M["pag"]]
    f = np.concatenate([np.full(len(x), i) for i, x in enumerate(pag)])
    C = sparse.csr_matrix((np.ones(len(f)), (f, np.concatenate(pag))), shape=(len(pag), V.F.n))
    C.sum_duplicates()
    tot = np.asarray(C.sum(0)).ravel()
    P = C.copy()
    P.data[:] = 1
    df = np.asarray(P.sum(0)).ravel()
    idf = np.where(df > 0, np.log(len(pag) / np.maximum(df, 1)) + .1, 0)

    def coseno(q):
        X = C[:, q].tocsr(copy=True)
        X.data = np.sqrt(X.data)
        X = (X @ sparse.diags(idf[q])).toarray()
        X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
        return X @ X.T
    S = {"raras": coseno(np.nonzero((tot >= 2) & (tot <= 15))[0]), "frecuentes": coseno(np.sort(np.argsort(-tot, kind="stable")[:50]))}
    B = V.F.B
    CB = (C @ B).toarray()
    media = CB.sum(0) / CB.sum()
    ntipos = np.asarray(P.sum(1)).ravel()
    vec = (P @ V.N @ P.T).toarray() / np.outer(ntipos, ntipos)
    suma, n = collections.Counter(), collections.Counter()
    for g in range(len(M["G"])):
        cl = [(m, M["pares"][m, g]) for m in ("hoja", "pliego", "central", "seguidas", "cruzadas", "resto") if (m, g) in M["pares"]]
        q = np.concatenate([p for _, p in cl])
        x, y = q[:, 0], q[:, 1]
        a = CB[x] - (C[x].multiply(P[y]) @ B).toarray()          # sin las palabras que están en las dos páginas
        b = CB[y] - (C[y].multiply(P[x]) @ B).toarray()
        a, b = (np.sqrt(z / np.maximum(z.sum(1, keepdims=True), 1)) - np.sqrt(media) for z in (a, b))
        val = {"raras": S["raras"][x, y], "frecuentes": S["frecuentes"][x, y], "variantes": vec[x, y],
               "forma": (a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12)}
        eti = np.concatenate([np.full(len(p), "pliego" if m == "central" else m) for m, p in cl])
        for r, v in val.items():
            z = (v - v.mean()) / (v.std() or 1)
            if detalle is not None:
                detalle += [(g, r, int(M["pag"][i][0]), int(M["pag"][j][0]), float(k)) for i, j, k in zip(x, y, z)]
            for t in ("pliego", "hoja"):
                suma[f"{r}_{t}"] += float(z[eti == t].sum())
                n[f"{r}_{t}"] += int((eti == t).sum())
    return {m: suma[m] / n[m] for m in MEDIDAS}


def rangos(t):
    """Cada palabra de t, por su puesto en frecuencia (los empates, por orden de número)."""
    u, inv, c = np.unique(t, return_inverse=True, return_counts=True)
    r = np.empty(len(u), int)
    r[np.argsort(-c, kind="stable")] = np.arange(len(u))
    return r[inv]


def fabricar(modo, V, bolsas, M, rng, texto=None, propio=False):
    """bolsas: palabras de cada grupo. texto: números de un texto real (PALABRAS). propio: el texto ya va en V."""
    if modo == "MIXTA":
        f, otro = rng.uniform(.3, .7), ("PALABRAS", "COPIA")[int(rng.integers(2))]
        a, pa = fabricar("COSTUMBRE", V, bolsas, M, rng)
        b, pb = fabricar(otro, V, bolsas, M, rng, texto, propio)
        return ([tuple(np.where(rng.random(len(x)) < f, x, y) for x, y in zip(h, k)) for h, k in zip(a, b)],
                {**pb, "fuerza": pa["fuerza"], "parte_costumbre": f, "con": otro})
    hojas = [None] * len(M["largo"])
    mezcla, fuerza = rng.uniform(0, .8), float(np.exp(rng.uniform(np.log(.1), np.log(.8))))
    corto = float(np.exp(rng.uniform(np.log(.04), np.log(3))))
    s_hoja, s_pag = rng.uniform(0, 1, 2)
    p_copia, p_muta, ventana = rng.uniform(.03, .6), rng.uniform(0, .6), int(rng.choice([60, 150, 400, 5000]))
    for g, bolsa in zip(M["G"], bolsas):
        largo = {h: sum(M["largo"][h]) for h in g["hojas"]}
        if modo == "PALABRAS":
            def pasaje(n):
                """n palabras sorteadas de un pasaje corto que empieza en un sitio cualquiera del texto."""
                m = max(int(corto * n), 30)
                return rng.choice(texto[np.arange(a := int(rng.integers(len(texto))), a + m) % len(texto)], n)
            todo = []
            for u in g["unidades"]:
                t = pasaje(sum(largo[h] for h in u))
                de_h = np.concatenate([pasaje(largo[h]) for h in u])
                de_p = np.concatenate([pasaje(n) for h in u for n in M["largo"][h] if n])
                z = rng.random(len(t))
                todo.append(np.where(z < .6 * s_hoja, de_h, np.where(z < .6 * s_hoja + .3 * s_pag, de_p, t)))
            todo = np.concatenate(todo)
            if not propio:
                tipos = np.unique(bolsa, return_counts=True)
                orden = tipos[0][np.lexsort((rng.random(len(tipos[0])), -tipos[1]))]
                r = rangos(todo)
                todo = orden[np.where(r < len(orden), r, len(orden) // 2 + r % (len(orden) - len(orden) // 2))]
            cam = rng.random(len(todo)) < mezcla
            todo = np.where(cam, todo[rng.integers(len(todo), size=len(todo))], todo)
            k = 0
            for u in g["unidades"]:
                for h in u:
                    hojas[h] = (todo[k:k + M["largo"][h][0]], todo[k + M["largo"][h][0]:k + largo[h]])
                    k += largo[h]
            continue
        tipos, cu = np.unique(bolsa, return_counts=True)
        if modo == "COSTUMBRE":
            X = V.Bn[tipos]
            nb = X.shape[1]
            for u in g["unidades"]:
                tu = rng.normal(size=nb)
                for h in u:
                    th = s_hoja * rng.normal(size=nb)
                    out = []
                    for n in M["largo"][h]:
                        w = np.log(cu) + 3 * fuerza * (X @ (tu + th + s_pag * rng.normal(size=nb)))
                        w = np.exp(w - w.max())
                        out.append(rng.choice(tipos, n, p=w / w.sum()))
                    hojas[h] = tuple(out)
        else:
            pos = {int(t): i for i, t in enumerate(tipos)}
            sub = V.N[tipos][:, tipos].tocsr()
            cum = {}
            for u in g["unidades"]:
                n = sum(largo[h] for h in u)
                base = rng.choice(bolsa, n).tolist()
                c, m, az, az2 = rng.random(n) < p_copia, rng.random(n) < p_muta, rng.random(n), rng.random(n)
                for i in np.nonzero(c)[0].tolist():
                    if not i:
                        continue
                    v = min(i, ventana)
                    w = base[i - v + int(az[i] * v)]
                    if m[i]:
                        j = pos[w]
                        if j not in cum:
                            vv = sub.indices[sub.indptr[j]:sub.indptr[j + 1]]
                            cum[j] = (vv, np.cumsum(cu[vv]) / max(cu[vv].sum(), 1))
                        vv, q = cum[j]
                        if len(vv):
                            w = int(tipos[vv[min(int(np.searchsorted(q, az2[i])), len(vv) - 1)]])
                    base[i] = w
                t, k = np.array(base), 0
                for h in u:
                    hojas[h] = (t[k:k + M["largo"][h][0]], t[k + M["largo"][h][0]:k + largo[h]])
                    k += largo[h]
    return hojas, {"mezcla": mezcla, "fuerza": fuerza, "corto": corto, "p_copia": p_copia, "p_muta": p_muta, "ventana": ventana}


def voynich():
    """Vocabulario, palabras por grupo (sin orden) y hojas del Voynich."""
    if "V" not in _E:
        M = p85.maqueta()
        caras = [M["H"][i]["caras"] for i in M["ii"]]
        V = Vocab([w for c in caras for x in "rv" for w in c[x]])
        a, hojas = 0, []
        for c in caras:
            h = []
            for x in "rv":
                h.append(V.F.t[a:a + len(c[x])])
                a += len(c[x])
            hojas.append(tuple(h))
        bol = [np.sort(np.concatenate([x for h in g["hojas"] for x in hojas[h]])) for g in M["G"]]
        _E.update(M=M, V=V, hojas=hojas, bolsas=bol)
    return _E


def _texto(a):
    """Todos los libros que salen de un texto: con palabras del Voynich y con las suyas."""
    k, nombre, palabras = a
    E = voynich()
    M, V = E["M"], E["V"]
    Vt = Vocab(palabras)
    out = []
    for r in range(POR_TEXTO):
        for i, mo in enumerate(MODOS):
            rng = np.random.default_rng([SEED, k, i, r])
            h, par = fabricar(mo, V, E["bolsas"], M, rng, Vt.F.t)
            out.append({"palabras_de": "Voynich", "texto": nombre, "modo": mo, "replica": r, **par, **medir(V, h, M)})
            if True:
                n = [sum(sum(M["largo"][x]) for x in g["hojas"]) for g in M["G"]]
                bol = [Vt.F.t[np.arange(s, s + m) % len(Vt.F.t)] for s, m in zip(rng.integers(len(Vt.F.t), size=len(n)), n)]
                h, par = fabricar(mo, Vt, bol, M, rng, Vt.F.t, propio=True)
                out.append({"palabras_de": "texto real", "texto": nombre, "modo": mo, "replica": r, **par, **medir(Vt, h, M)})
    return out


def matriz(filas):
    return np.array([[float(f[m]) for m in MEDIDAS[:4]] for f in filas])


def votos(X, y, x, esc, fuera):
    d = np.where(fuera, np.inf, np.sqrt((((X - x) / esc) ** 2).sum(1)))
    c = np.bincount(y[np.argpartition(d, K)[:K]], minlength=len(MODOS)) / K
    return c, [float(np.sort(d[y == m])[:K_ENC].mean()) for m in range(len(MODOS))]


def examinar(filas):
    X, y = matriz(filas), np.array([MODOS.index(f["modo"]) for f in filas])
    t = np.array([f["texto"] for f in filas])
    esc = X.std(0)
    P = np.array([votos(X, y, X[i], esc, t == t[i])[0] for i in range(len(y))])
    return X, y, P


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    fu = {n: p for n, (c, p) in p85.fuentes().items() if c == "con significado"}
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = [f for r in ex.map(_texto, [(k, n, p) for k, (n, p) in enumerate(fu.items())]) for f in r]
    p84.escribir(LIBROS.name, filas)
    exa = []
    X, y, P = examinar(filas)
    de = np.array([f["palabras_de"] for f in filas])
    tot = X.mean(1)
    T = np.array([[f[m] for m in MEDIDAS] for f in filas])
    for d in ("Voynich", "texto real"):
        for i, mo in enumerate(MODOS):
            q = (y == i) & (de == d)
            print(d, mo, {m: f"{T[q][:, j].mean():+.2f} ({T[q][:, j].std():.2f})" for j, m in enumerate(MEDIDAS)}, "unidad", np.round(np.percentile(tot[q], [5, 25, 50, 75, 95]), 2))
    for d, qd in (("las dos", de != ""), ("Voynich", de == "Voynich"), ("texto real", de == "texto real")):
        for nom, qt in (("todos", tot > -99), ("unidad 0,1 a 0,3", (tot > .1) & (tot <= .3)), ("unidad 0,3 a 0,6", (tot > .3) & (tot <= .6))):
            for i, mo in enumerate(MODOS):
                q = qd & qt & (y == i)
                fo, vo = P[q][:, FORMA].sum(1), P[q][:, VOCAB].sum(1)
                exa.append({"palabras_de": d, "examen": nom, "modo": mo, "libros": int(q.sum()), "acierto": float((P[q].argmax(1) == i).mean()),
                            "forma_si": float((fo >= UMBRAL).mean()), "forma_no": float((fo <= 1 - UMBRAL).mean()),
                            "vocabulario_si": float((vo >= UMBRAL).mean()), "vocabulario_no": float((vo <= 1 - UMBRAL).mean()),
                            "nombrado_bien": float((P[q][:, i] >= UMBRAL).mean()),
                            "nombrado_mal": float((np.delete(P[q], i, 1).max(1) >= UMBRAL).mean())})
                print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in exa[-1].items()})
    p84.escribir("prueba_union_pliegos_calibracion.csv", exa)
    f = {(e["palabras_de"], e["examen"], e["modo"]): e for e in exa}
    u = ("unidad 0,1 a 0,3", "unidad 0,3 a 0,6")
    doc = {"prueba": 88, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": p84.sha(__file__),
           "script_prueba_85_sha256": p84.sha(p85.__file__), "libros_sha256": p84.sha(LIBROS), "libros": len(filas), "textos": len(fu), "umbral": UMBRAL,
           "forma_falsa": max(f["las dos", x, m]["forma_si"] for x in u for m in ("PALABRAS", "COPIA")),
           "vocabulario_falso": max(f["las dos", x, "COSTUMBRE"]["vocabulario_si"] for x in u),
           "forma_reconocida": {m: [f["las dos", x, m]["forma_si"] for x in u] for m in ("COSTUMBRE", "MIXTA")},
           "vocabulario_reconocido": {m: [f["las dos", x, m]["vocabulario_si"] for x in u] for m in ("PALABRAS", "COPIA", "MIXTA")},
           "lo_ya_visto": "De la prueba 84: el parecido dentro del pliego sale con las palabras solas (z 3,5) y más con las parejas de signos solas "
                          "(z 7,0). Con eso ya se espera costumbre de forma. No se han visto en el Voynich las palabras raras, las frecuentes, la "
                          "forma sin las palabras compartidas ni las variantes.",
           "regla": "Hay costumbre de forma si COSTUMBRE + MIXTA suman al menos 0,80 y no la hay si suman 0,20 o menos. Hay vocabulario propio si "
                    "PALABRAS + COPIA + MIXTA suman al menos 0,80 y no lo hay si suman 0,20 o menos. Si no, sin decidir. Un modo solo se nombra si "
                    "llega él solo a 0,80. Si con los libros de una sola clase de palabras (del Voynich o de textos reales) sale lo contrario, "
                    "queda como indicio. Si la distancia supera la del 97,5 % de los libros del modo ganador, ninguno encaja bien.",
           "prediccion": ["P1: hay costumbre de forma (al menos 0,80).", "P2: el vocabulario propio no llega a 0,80.",
                          "P3: el modo más votado es COSTUMBRE.", "P4: el modo ganador encaja (percentil de 97,5 o menos)."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print({k: doc[k] for k in ("forma_falsa", "vocabulario_falso", "forma_reconocida", "vocabulario_reconocido")})


def pliegos_al_azar(det, M, rng, veces=20000):
    """Por rasgo: parecido medio de los pliegos verdaderos frente a emparejar al azar las hojas del grupo."""
    R = collections.defaultdict(list)
    for g, r, a, b, z in det:
        if a != b:
            R[r, g, min(a, b), max(a, b)].append(z)
    R = {k: float(np.mean(v)) for k, v in R.items()}
    n = len(M["largo"])
    out = []
    grupos = [(g, [u for u in x["unidades"] if len(u) == 2 and (RASGOS[0], g, min(u), max(u)) in R]) for g, x in enumerate(M["G"])]
    grupos = [(g, u) for g, u in grupos if len(u) >= 2]
    sorteo = [(g, rng.permuted(np.tile(np.array(u).ravel(), (veces, 1)), axis=1)) for g, u in grupos]
    for r in RASGOS:
        T = np.full((n, n), np.nan)
        for (r2, _, a, b), v in R.items():
            if r2 == r:
                T[a, b] = T[b, a] = v
        obs = np.nanmean([T[a, b] for _, u in grupos for a, b in u])
        nul = np.nanmean(np.hstack([T[p[:, ::2], p[:, 1::2]] for _, p in sorteo]), axis=1)
        out.append({"rasgo": r, "pliegos": sum(len(u) for _, u in grupos), "valor": float(obs), "azar": float(nul.mean()),
                    "z": float((obs - nul.mean()) / nul.std()), "p": p84.p_sup(nul, obs)})
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[-1].items()})
    return out


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    assert p84.sha(LIBROS) == doc["libros_sha256"], "cambiaron los libros"
    with LIBROS.open(encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    E, det = voynich(), []
    v = medir(E["V"], E["hojas"], E["M"], det)
    X, y = matriz(filas), np.array([MODOS.index(f["modo"]) for f in filas])
    t, de = np.array([f["texto"] for f in filas]), np.array([f["palabras_de"] for f in filas])
    x, esc, out = matriz([v])[0], X.std(0), []
    for nom, fuera in (("principal", np.zeros(len(y), bool)), ("libros con palabras del Voynich", de != "Voynich"), ("libros con palabras de textos reales", de != "texto real")):
        P, enc = votos(X, y, x, esc, fuera)
        g = int(P.argmax())
        ref = np.array([votos(X, y, X[i], esc, fuera | (t == t[i]))[1][g] for i in np.nonzero((y == g) & ~fuera)[0][::3]])
        out.append({"analisis": nom, **{m: float(P[j]) for j, m in enumerate(MODOS)}, "forma": float(P[FORMA].sum()), "vocabulario": float(P[VOCAB].sum()),
                    "ganador": MODOS[g], "percentil_encaje": float((ref < enc[g]).mean() * 100)})
        print({k: (round(z, 2) if isinstance(z, float) else z) for k, z in out[-1].items()})
    p84.escribir("prueba_union_pliegos.csv", out)
    T = np.array([[float(f[m]) for m in MEDIDAS] for f in filas])
    un, vu = X.mean(1), x.mean()
    med = [{"fuente": "Voynich", "libros": 1, **v}]
    for i, m in enumerate(MODOS):
        for d in ("Voynich", "texto real"):
            q = (y == i) & (de == d) & (np.abs(un - vu) < .1)
            med.append({"fuente": m, "palabras_de": d, "libros": int(q.sum()), **{k: float(T[q][:, j].mean()) for j, k in enumerate(MEDIDAS)},
                        **{f"{k}_p2,5": float(np.percentile(T[q][:, j], 2.5)) for j, k in enumerate(MEDIDAS)},
                        **{f"{k}_p97,5": float(np.percentile(T[q][:, j], 97.5)) for j, k in enumerate(MEDIDAS)}})
    p84.escribir("prueba_union_pliegos_medidas.csv", med)
    for f in med:
        print({k: (round(z, 2) if isinstance(z, float) else z) for k, z in f.items() if "_p" not in k or k in MEDIDAS})
    p84.escribir("prueba_union_pliegos_azar.csv", pliegos_al_azar(det, E["M"], np.random.default_rng([SEED, 999])))
    di = lambda z: "sí" if z >= UMBRAL else "no" if z <= 1 - UMBRAL else "sin decidir"   # noqa: E731
    o = out[0]
    print("VEREDICTO: costumbre de forma:", di(o["forma"]), "| vocabulario propio:", di(o["vocabulario"]), "| ganador", o["ganador"], "| encaje", round(o["percentil_encaje"], 1))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
