"""Prueba 85: ¿CÓMO ESTABAN MONTADOS LOS PLIEGOS CUANDO SE ESCRIBIERON? (PREDICCIÓN SELLADA)

La prueba 84 vio que el texto de las dos hojas de un pliego se parece más que el de dos hojas cualesquiera, y que el de las hojas
seguidas de distinto pliego no se parece con claridad. En un libro cosido, el texto pasa de una hoja a la siguiente y debería
ocurrir lo contrario. Aquí se fabrican libros con el mismo tamaño y las mismas hojas que el Voynich (mismos cuadernillos,
escribas, lenguas y número de palabras por página), rellenos con textos de verdad y con textos sin significado que se
escribieron, a propósito, en seis montajes conocidos. Salvo en el último, el texto corre seguido
dentro de cada grupo (cuadernillo, escriba, lengua):
  C   cuadernillo en su orden actual: 1, 2, 3 ... 8;
  CD  cuadernillo anidado, escrito seguido, cuyos pliegos se desordenaron después;
  BD  cuadernillos pequeños de dos pliegos anidados, escritos seguidos y luego desordenados;
  S   pliegos sueltos, uno detrás de otro, en el orden en que hoy se anidan: 1-8, 2-7, 3-6 ...;
  SD  pliegos sueltos, uno detrás de otro, en un orden que se perdió;
  SP  pliegos sueltos, cada uno con un trozo de otro sitio del texto (otro asunto, u otro momento). Añadido al ver que en
      los demás el parecido dentro del pliego salía menor que el ya publicado del Voynich, antes de clasificar nada.
Un texto puede cambiar de tema más o menos deprisa: en cada libro se cambia una parte de las palabras, de 0 a 90 % al azar, por
palabras de cualquier sitio del grupo.

Medidas (parecido entre páginas, tipificado en cada grupo; misma representación que la 84, palabras y parejas de signos):
  hoja      recto y verso de la misma hoja;
  pliego    páginas de las dos hojas de un pliego que no es el central;
  central   lo mismo en los pliegos centrales, cuyas hojas se siguen en todos los montajes en su orden;
  seguidas  hojas seguidas de distinto pliego;
  cruzadas  hojas de pliegos vecinos en el anidamiento que no son seguidas (1-7, 2-8 ...). No se ha mirado en el Voynich.
Clasificador: los 100 libros fabricados más cercanos en esas cinco medidas; la probabilidad de cada montaje es su parte
entre ellos. Se examina con libros de textos que no ha visto (se aparta un texto cada vez).
La pregunta principal es de familia: pliegos sueltos (S, SD o SP) frente a cuadernillos (C, CD o BD).
Encaje: la distancia media a los 25 más cercanos del montaje ganador, comparada con la de los libros de ese montaje.

Fases: calibrar (fabrica los libros, mide el acierto y registra la predicción, sin medir el Voynich) y comprobar.
Uso:  python3 -I analisis/prueba_montaje_pliegos.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import datetime
import json
import random
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_texto_pliegos as p84  # noqa: E402

RES = p84.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261285
PRED = RES / "prueba_montaje_pliegos_prediccion.json"
COPIA = RES / "prueba_montaje_pliegos_al_registrar.py.txt"
LIBROS = RES / "prueba_montaje_pliegos_libros.csv"
MONTAJES = ("C", "CD", "BD", "S", "SD", "SP")
NOMBRE = {"C": "cuadernillo en su orden", "CD": "cuadernillo desordenado", "BD": "cuadernillos de dos pliegos, desordenados",
          "S": "pliegos sueltos, en el orden actual", "SD": "pliegos sueltos, desordenados",
          "SP": "pliegos sueltos, cada uno de otro sitio del texto"}
SUELTOS = ("S", "SD", "SP")
MEDIDAS = ("hoja", "pliego", "central", "seguidas", "cruzadas")
REPLICAS = 40
MITADES = {"todo": None, "herbario (A-G)": "ABCDEFG", "resto (M-T)": "MOST"}
SUF = {"todo": "", "herbario (A-G)": "_herbario", "resto (M-T)": "_otras"}
K, K_ENC = 100, 25
UMBRAL = 0.8
PROCESOS = 6
_E = {}


def maqueta():
    """Páginas y parejas de páginas del Voynich, sin su texto: lo único que usan los libros fabricados."""
    H = p84.cargar()
    D = p84.Diseno(H)
    ii = sorted(i for v in D.grupos.values() for i in v)
    pos = {i: k for k, i in enumerate(ii)}
    G, pares = [], collections.defaultdict(list)
    pag = [(pos[i], c) for i in ii for c in "rv" if len(H[i]["caras"][c]) >= p84.MIN_PAL]
    de = collections.defaultdict(list)
    for x, (i, _) in enumerate(pag):
        de[i].append(x)
    seg = set(D.seguidas())
    for g, (k, hs) in enumerate(D.grupos.items()):
        un = collections.defaultdict(list)
        for i in hs:
            un[H[i]["b"]].append(i)
        un = [tuple(un[b]) for b in sorted(un, key=lambda b: un[b][0])]            # del pliego de fuera al de dentro
        G.append({"nombre": k, "hojas": [pos[i] for i in hs], "n": [H[i]["n"] for i in hs], "unidades": [tuple(pos[i] for i in u) for u in un]})
        cual = {i: a for a, u in enumerate(un) for i in u}
        enteros = [u for u in un if len(u) == 2]
        mitad = max(enteros, key=lambda u: u[0]) if enteros else None
        for a, i in enumerate(hs):
            pares["hoja", g] += [tuple(de[pos[i]])] if len(de[pos[i]]) == 2 else []
            for j in hs[a + 1:]:
                pp = [(x, y) for x in de[pos[i]] for y in de[pos[j]]]
                if cual[i] == cual[j]:
                    es_c = (i, j) == mitad and H[j]["n"] - H[i]["n"] in (1, 3)       # 108-111: faltan la 109 y la 110
                    pares["central" if es_c else "pliego", g] += pp
                elif (i, j) in seg:
                    pares["seguidas", g] += pp
                elif abs(cual[i] - cual[j]) == 1:
                    pares["cruzadas", g] += pp
                else:
                    pares["resto", g] += pp
    largo = [(len(H[i]["caras"]["r"]), len(H[i]["caras"]["v"])) for i in ii]
    return {"G": G, "pag": pag, "largo": largo, "pares": {k: np.array(v) for k, v in pares.items() if v}, "H": H, "ii": ii}


def orden_escritura(g, montaje, rng):
    """Orden en que se escriben las hojas de un grupo; None es una hoja que hoy falta y se llevó su texto."""
    un = list(g["unidades"])
    if montaje == "C":
        por_n = dict(zip(g["n"], g["hojas"]))
        return [por_n.get(n) for n in range(min(por_n), max(por_n) + 1)]
    if montaje == "S":
        return [h for u in un for h in u]
    un = [un[i] for i in rng.permutation(len(un))]
    un = [u if rng.random() < 0.5 else u[::-1] for u in un]
    if montaje in ("SD", "SP"):
        return [h for u in un for h in u]
    out = []
    paso = len(un) if montaje == "CD" else 2
    for a in range(0, len(un), paso):
        t = un[a:a + paso]
        out += [u[0] for u in t] + [u[1] for u in t[::-1] if len(u) == 2]
    return out


class Fuente:
    """Un texto como números de palabra, con las parejas de signos de cada palabra."""
    def __init__(self, palabras):
        voc = sorted(set(palabras))
        num = {w: i for i, w in enumerate(voc)}
        self.t = np.array([num[w] for w in palabras])
        big = sorted({x for w in voc for x in p84.bolsas([w])[1]})
        nb = {b: i for i, b in enumerate(big)}
        f, c, v = [], [], []
        for i, w in enumerate(voc):
            for b, n in p84.bolsas([w])[1].items():
                f.append(i)
                c.append(nb[b])
                v.append(n)
        self.B = sparse.csr_matrix((np.array(v, float), (f, c)), shape=(len(voc), len(big)))
        self.n = len(voc)


def medir(F, hojas, M):
    """hojas: por cada hoja, (palabras del recto, palabras del verso) como números. Devuelve las cinco medidas."""
    def cuentas(listas):
        f = np.concatenate([np.full(len(x), i) for i, x in enumerate(listas)])
        return sparse.csr_matrix((np.ones(len(f)), (f, np.concatenate(listas))), shape=(len(listas), F.n))
    hh = cuentas([np.concatenate(h) for h in hojas])
    pp = cuentas([hojas[i]["rv".index(c)] for i, c in M["pag"]])
    S = 0.0
    for k in (0, 1):
        A, P = (hh, pp) if k == 0 else (hh @ F.B, pp @ F.B)
        df = np.asarray((A > 0).sum(axis=0)).ravel()
        idf = np.where(df > 0, np.log(len(hojas) / np.maximum(df, 1)) + k, 0.0)
        X = P.copy().tocsr()
        X.data = np.sqrt(X.data)
        X = X @ sparse.diags(idf)
        if k == 1:
            X = X.toarray()
            X -= X.mean(axis=0)
            X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
            S = S + X @ X.T / 2
        else:
            q = X @ X.T
            q = q.toarray()
            d = np.sqrt(np.maximum(np.diag(q), 1e-24))
            S = S + q / d[:, None] / d[None, :] / 2
    suma, n = {k: collections.Counter() for k in MITADES}, {k: collections.Counter() for k in MITADES}
    for g in range(len(M["G"])):
        cl = [(m, M["pares"][m, g]) for m in (*MEDIDAS, "resto") if (m, g) in M["pares"]]
        v = [S[p[:, 0], p[:, 1]] for _, p in cl]
        t = np.concatenate(v)
        for (m, _), x in zip(cl, v):
            for k, qs in MITADES.items():
                if qs is None or M["G"][g]["nombre"][0] in qs:
                    suma[k][m] += float(((x - t.mean()) / t.std()).sum())
                    n[k][m] += len(x)
    return {m + SUF[k]: suma[k][m] / n[k][m] for k in MITADES for m in (*MEDIDAS, "resto")}


def fabricar(F, M, montaje, rng):
    mezcla = rng.uniform(0, 0.9)
    hojas = [None] * len(M["largo"])
    medio = int(np.mean([sum(x) for x in M["largo"]]))
    for g in M["G"]:
        orden = orden_escritura(g, montaje, rng)
        tam = [sum(M["largo"][h]) if h is not None else medio for h in orden]
        paso = np.arange(sum(tam))
        if montaje == "SP":                                  # cada pliego empieza en un sitio cualquiera del texto
            de = {h: u for u, x in enumerate(g["unidades"]) for h in x}
            ini = rng.integers(len(F.t), size=len(g["unidades"]))
            paso = paso + np.repeat([ini[de[h]] for h in orden], tam)
        else:
            paso = paso + rng.integers(len(F.t))
        tira = F.t[paso % len(F.t)]
        cambia = rng.random(len(tira)) < mezcla
        tira = np.where(cambia, tira[rng.integers(len(tira), size=len(tira))], tira)
        a = 0
        for h, n in zip(orden, tam):
            if h is not None:
                r = M["largo"][h][0]
                hojas[h] = (tira[a:a + r], tira[a + r:a + n])
            a += n
    return hojas, mezcla


def fuentes():
    """Nombre -> palabras: 26 textos reales y 10 sin significado (copiadora G4 y escriba de la prueba 78)."""
    import prueba_gesto_inicio as g83
    E = g83.entorno()
    pai = E["pai"]
    out = {}
    for n, f, d in pai.pe.REALES:
        out[n] = ("con significado", [w for w in pai.h3.leer_texto(f, d)[:60000] if w])
    for i in range(5):
        lin = p84.pis.pcl.copiadora(20000, random.Random(SEED + 100 + i), 1)
        out[f"Copiadora G4 #{i + 1}"] = ("sin significado", [w for L in lin for w in L])
    for i, (c, l) in enumerate(g83.NUEVOS[:5]):
        pai.h3.rs = random.Random(SEED + 203 + i)
        pal = g83.psc.textos(pai, [(c, l)])[c]
        its = E["correr"](pal, random.Random(SEED + 200 + i), "D", 0.0)
        out[f"Escriba 78 ({c})"] = ("sin significado", [w for _, L in its for w in L])
    return out


def _fuente(a):
    """Todos los libros de un texto."""
    k, nombre, clase, palabras = a
    M = _E.setdefault("M", maqueta())
    F = Fuente(palabras)
    out = []
    for m, mo in enumerate(MONTAJES):
        for r in range(REPLICAS):
            rng = np.random.default_rng([SEED, k, m, r])
            hojas, mezcla = fabricar(F, M, mo, rng)
            out.append({"texto": nombre, "clase": clase, "montaje": mo, "replica": r, "mezcla": round(mezcla, 4), **medir(F, hojas, M)})
    return out


def matriz(filas, suf=""):
    return np.array([[float(f[m + suf]) for m in MEDIDAS] for f in filas])


def votos(X, y, x, escala, fuera=None):
    d = np.sqrt((((X - x) / escala) ** 2).sum(1))
    if fuera is not None:
        d = np.where(fuera, np.inf, d)
    c = np.bincount(y[np.argpartition(d, K)[:K]], minlength=len(MONTAJES)) / K
    enc = [float(np.sort(d[y == m])[:K_ENC].mean()) for m in range(len(MONTAJES))]
    return c, enc


def examinar(filas):
    """Cada libro, clasificado con los libros de los demás textos."""
    X, y = matriz(filas), np.array([MONTAJES.index(f["montaje"]) for f in filas])
    t = np.array([f["texto"] for f in filas])
    esc = X.std(0)
    P, enc = np.zeros((len(y), len(MONTAJES))), np.zeros(len(y))
    for i in range(len(y)):
        P[i], e = votos(X, y, X[i], esc, fuera=t == t[i])
        enc[i] = e[y[i]]
    return X, y, esc, P, enc


def resumen_examen(filas, y, P):
    sl = [MONTAJES.index(m) for m in SUELTOS]
    ps = P[:, sl].sum(1)
    es = np.isin(y, sl)
    out = []
    clase, hoja = np.array([f["clase"] for f in filas]), np.array([float(f["hoja"]) for f in filas])
    for nom, q in (("todos", np.ones(len(y), bool)), ("con significado", clase == "con significado"), ("sin significado", clase == "sin significado"),
                   ("parecido de hoja de 0,6 a 1,0", (hoja >= .6) & (hoja <= 1.0))):
        for m, mo in enumerate(MONTAJES):
            s = q & (y == m)
            out.append({"examen": nom, "montaje": mo, "libros": int(s.sum()), "acierto": float((P[s].argmax(1) == m).mean()),
                        "da_sueltos_80": float((ps[s] >= UMBRAL).mean()), "da_no_sueltos_80": float((ps[s] <= 1 - UMBRAL).mean()),
                        **{f"votado_{x}": float((P[s].argmax(1) == j).mean()) for j, x in enumerate(MONTAJES)}})
    return out, ps, es


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    fu = fuentes()
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = [f for r in ex.map(_fuente, [(k, n, c, p) for k, (n, (c, p)) in enumerate(fu.items())]) for f in r]
    p84.escribir(LIBROS.name, filas)
    X, y, esc, P, enc = examinar(filas)
    for mo in MONTAJES:
        s = [f for f in filas if f["montaje"] == mo]
        print(mo, {m: f"{np.mean([f[m] for f in s]):+.2f} ({np.std([f[m] for f in s]):.2f})" for m in (*MEDIDAS, "resto")})
    ex_, ps, es = resumen_examen(filas, y, P)
    for f in ex_:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in f.items()})
    p84.escribir("prueba_montaje_pliegos_calibracion.csv", ex_)
    fz = {f["montaje"]: f for f in ex_ if f["examen"].startswith("parecido")}
    falsos = max(fz[m]["da_sueltos_80"] for m in MONTAJES if m not in SUELTOS)
    pot = float(np.mean([fz[m]["da_sueltos_80"] for m in SUELTOS]))
    doc = {"prueba": 85, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": p84.sha(__file__),
           "script_prueba_84_sha256": p84.sha(p84.__file__), "libros_sha256": p84.sha(LIBROS), "libros": len(filas), "textos": len(fu),
           "umbral": UMBRAL, "acierto_con_parecido_de_hoja_como_el_del_voynich": {m: fz[m]["acierto"] for m in MONTAJES},
           "cuadernillos_dados_por_sueltos": falsos, "sueltos_reconocidos": pot,
           "lo_ya_visto": "De la prueba 84: hoja 0,78; mismo pliego 0,42 (0,80 con las centrales, entre hojas); seguidas de distinto pliego -0,08; "
                          "resto -0,18. Con eso ya se espera que ganen los pliegos sueltos: la prueba cuantifica esa lectura y la expone a "
                          "fallar. El montaje SP se añadió al ver que los otros daban poco parecido dentro del pliego. No se ha visto la "
                          "medida «cruzadas», ni las medidas por mitades del libro, ni ninguna clasificación del Voynich.",
           "regla": "Pliegos sueltos si S + SD + SP suman al menos 0,80; cuadernillo si suman 0,20 o menos; si no, sin decidir. Si la "
                    "distancia a los libros del montaje ganador supera la del 97,5 % de los libros de ese montaje, se dice que ninguno encaja bien. "
                    "Si una mitad del libro da la familia contraria (con 0,80), el resultado queda como indicio. El montaje concreto solo "
                    "se nombra si él solo llega a 0,80.",
           "prediccion": ["Pliegos sueltos: S + SD + SP suman al menos 0,80.", "El más votado no es S (el orden actual).",
                          "Ningún montaje concreto llega a 0,80 él solo.", "El montaje ganador encaja (percentil de 97,5 o menos)."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print("cuadernillos dados por sueltos", falsos, "sueltos reconocidos", round(pot, 2))


def comprobar():
    import csv
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    assert p84.sha(LIBROS) == doc["libros_sha256"], "cambiaron los libros"
    with LIBROS.open(encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
    M = maqueta()
    caras = [M["H"][i]["caras"] for i in M["ii"]]
    F = Fuente([w for c in caras for x in "rv" for w in c[x]])
    a, hojas = 0, []
    for c in caras:
        h = []
        for x in "rv":
            h.append(F.t[a:a + len(c[x])])
            a += len(c[x])
        hojas.append(tuple(h))
    v = medir(F, hojas, M)
    y = np.array([MONTAJES.index(f["montaje"]) for f in filas])
    clase = np.array([f["clase"] for f in filas])
    out = []
    for nom, suf, q in [("principal", "", None), ("solo textos con significado", "", clase == "con significado"),
                        ("solo textos sin significado", "", clase == "sin significado"),
                        *((f"mitad: {k}", SUF[k], None) for k in MITADES if SUF[k])]:
        X = matriz(filas, suf)
        x = matriz([v], suf)[0]
        esc = X.std(0)
        P, enc = votos(X, y, x, esc, fuera=None if q is None else ~q)
        g = int(P.argmax())
        ref = np.array([votos(X, y, X[i], esc, fuera=np.array([f["texto"] == filas[i]["texto"] for f in filas]))[1][g]
                        for i in np.nonzero(y == g)[0][::4]])
        out.append({"analisis": nom, **{m: float(P[j]) for j, m in enumerate(MONTAJES)}, "sueltos": float(P[[MONTAJES.index(m) for m in SUELTOS]].sum()),
                    "ganador": MONTAJES[g], "distancia": enc[g], "percentil_encaje": float((ref < enc[g]).mean() * 100),
                    **{m: float(z) for m, z in zip([f"v_{m}" for m in MEDIDAS], x)}})
        print({k: (round(z, 2) if isinstance(z, float) else z) for k, z in out[-1].items()}, flush=True)
    p84.escribir("prueba_montaje_pliegos.csv", out)
    hoja = np.array([float(f["hoja"]) for f in filas])
    cerca = np.abs(hoja - v["hoja"]) < 0.15
    med = [{"fuente": "Voynich", "libros": 1, **{m: v[m] for m in (*MEDIDAS, "resto")}}]
    for j, m in enumerate(MONTAJES):
        s = [f for f, a_, b in zip(filas, y, cerca) if a_ == j and b]
        med.append({"fuente": m, "libros": len(s), **{k: float(np.mean([float(f[k]) for f in s])) for k in (*MEDIDAS, "resto")},
                    **{f"{k}_p2,5": float(np.percentile([float(f[k]) for f in s], 2.5)) for k in MEDIDAS},
                    **{f"{k}_p97,5": float(np.percentile([float(f[k]) for f in s], 97.5)) for k in MEDIDAS}})
    p84.escribir("prueba_montaje_pliegos_medidas.csv", med)
    for f in med:
        print({k: (round(z, 2) if isinstance(z, float) else z) for k, z in f.items()})
    o = out[0]
    fam = "pliegos sueltos" if o["sueltos"] >= UMBRAL else "cuadernillo" if o["sueltos"] <= 1 - UMBRAL else "sin decidir"
    print("VEREDICTO:", fam, "| ganador", o["ganador"], "| encaje percentil", round(o["percentil_encaje"], 1))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
