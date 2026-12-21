"""Prueba 84: ¿CAMBIA EL TEXTO POR PLIEGOS O POR PÁGINAS SEGUIDAS? (PREDICCIÓN SELLADA)

Si el libro se escribió pliego a pliego, las dos hojas de un pliego deberían parecerse más en el texto que dos hojas
cualesquiera del mismo cuadernillo. Si el orden actual es el de escritura, deberían parecerse más las hojas seguidas.
Layfield y Davis (2026, Digital Medievalist 19, doi 10.4000/16k0a) comparan medias de parecido y concluyen que el libro
eran pliegos sueltos; en lo leído de su artículo no constan controles de escriba, lengua ni cuadernillo. Aquí todo se
compara SOLO dentro del mismo cuadernillo, escriba de Davis y lengua de Currier (atribuciones $Q, $H, $L, $B y $F de ZL3b).

Texto: párrafos de cada hoja (recto y verso juntos; en los desplegables, todos sus paños). Parecido: coseno entre hojas.
Tres representaciones: palabras (raíz de la frecuencia × idf entre hojas), parejas de signos dentro de la palabra con
sus bordes, y las dos a la vez. La principal se elige en la calibración, sin mirar pliegos ni hojas seguidas: la que
mejor reconoce que el recto y el verso son de la misma hoja. Los parecidos se tipifican dentro de cada grupo.

Medidas principales (dos; umbral 0,025 en cada una, una cola):
  A. PLIEGO: parecido medio de las parejas conjugadas, descontada la distancia en hojas (pendiente común en el logaritmo de
     la distancia, ajustada en las parejas no conjugadas), frente a 20.000 emparejamientos al azar dentro del grupo.
  B. ORDEN: parecido medio de las hojas seguidas que no son conjugadas, frente a 20.000 reordenaciones que barajan los
     pliegos entre los sitios de su grupo y les dan la vuelta, sin romper ningún pliego.
Comprobaciones: A sin los pliegos centrales, A quitando cada cuadernillo, A sin descontar la distancia, A y B con las
otras representaciones, y caras interiores (1v-2r) frente a exteriores (1r-2v) del pliego.
Control positivo y potencia: en emparejamientos (u órdenes) FALSOS se sustituye una fracción de las palabras de una hoja por
palabras de su compañera falsa (o de la hoja anterior falsa) y se cuenta cuántas veces se detecta.

Fases: calibrar (elige la representación, mide la potencia y escribe la predicción) y comprobar.
Uso:  python3 -I analisis/prueba_texto_pliegos.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import hashlib
import json
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_iniciales_secciones as pis  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261284
PRED = RES / "prueba_texto_pliegos_prediccion.json"
COPIA = RES / "prueba_texto_pliegos_al_registrar.py.txt"
VECES, VECES_POT, SIMS = 20000, 1000, 200
FRACCIONES = [0.05, 0.1, 0.15, 0.2, 0.3]
REPR = ("palabras", "signos", "ambas")
MIN_PAL = 20
PROCESOS = 6


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cargar():
    """Hojas con texto: lista de dicts (n, q, b, h, l, caras {'r': [...], 'v': [...]})."""
    H = {}
    for m, L in pis.pcl.todas:
        r = re.match(r"f(\d+)([rv])", m["folio"])
        if not r or not m.get("Q") or not m.get("B"):
            continue
        d = H.setdefault(int(r.group(1)), {"q": m["Q"], "b": m["B"], "h": collections.Counter(), "l": collections.Counter(),
                                           "caras": {"r": [], "v": []}})
        d["h"][m.get("H", "?")] += len(L)
        d["l"][m.get("L", "?")] += len(L)
        d["caras"][r.group(2)] += L
    out = []
    for n in sorted(H):
        d = H[n]
        d.update(n=n, h=d["h"].most_common(1)[0][0], l=d["l"].most_common(1)[0][0])
        if len(d["caras"]["r"]) + len(d["caras"]["v"]) >= MIN_PAL:
            out.append(d)
    return out


def bolsas(ws):
    s = collections.Counter()
    for w in ws:
        x = "^" + w + "$"
        s.update(x[i:i + 2] for i in range(len(x) - 1))
    return collections.Counter(ws), s


class Espacio:
    """Vocabularios e idf fijos (hojas reales); convierte listas de palabras en vectores unidad."""
    def __init__(self, hojas):
        docs = [bolsas(h["caras"]["r"] + h["caras"]["v"]) for h in hojas]
        self.v, self.idf = [], []
        for k in (0, 1):
            df = collections.Counter(t for d in docs for t in d[k])
            self.v.append({t: i for i, t in enumerate(sorted(df))})
            self.idf.append(np.log(len(docs) / np.array([df[t] for t in sorted(df)])) + (0.0 if k == 0 else 1.0))

    def mat(self, listas, rep):
        out = []
        for k in ((0,), (1,), (0, 1))[REPR.index(rep)]:
            M = np.zeros((len(listas), len(self.v[k])))
            for i, ws in enumerate(listas):
                for t, c in bolsas(ws)[k].items():
                    j = self.v[k].get(t)
                    if j is not None:
                        M[i, j] = np.sqrt(c) * self.idf[k][j]
            if k == 1:
                M = M - M.mean(axis=0)          # los signos comunes a todo el libro no cuentan
            M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-12)
            out.append(M)
        return np.hstack(out) / np.sqrt(len(out))


class Diseno:
    def __init__(self, hojas):
        self.H = hojas
        self.N = np.array([h["n"] for h in hojas])
        g = collections.defaultdict(list)
        for i, h in enumerate(hojas):
            g[(h["q"], h["h"], h["l"])].append(i)
        self.grupos = {k: v for k, v in sorted(g.items()) if len(v) >= 3}
        self.pliegos = {}
        for k, ii in self.grupos.items():
            b = collections.defaultdict(list)
            for i in ii:
                b[hojas[i]["b"]].append(i)
            self.pliegos[k] = [tuple(v) for _, v in sorted(b.items()) if len(v) == 2]
        self.pares = {k: [(a, b) for x, a in enumerate(ii) for b in ii[x + 1:]] for k, ii in self.grupos.items()}

    def tipificar(self, M, conj):
        """Parecidos tipificados por grupo y su versión sin el efecto de la distancia (ajustado fuera de conj)."""
        S = M @ M.T
        Z = np.full(S.shape, np.nan)
        xs, ys = [], []
        for k, pp in self.pares.items():
            a, b = np.array(pp).T
            v = S[a, b]
            z = (v - v.mean()) / (v.std() or 1.0)
            Z[a, b] = Z[b, a] = z
            lx = np.log(np.abs(self.N[a] - self.N[b]))
            lib = np.array([p not in conj for p in pp])
            if lib.sum() >= 3:
                xs.append(lx[lib] - lx[lib].mean())
                ys.append(z[lib] - z[lib].mean())
        x, y = np.concatenate(xs), np.concatenate(ys)
        m = float((x @ y) / (x @ x))
        D = np.abs(self.N[:, None] - self.N[None, :])
        return Z, Z - m * np.log(np.maximum(D, 1)), m

    def emparejamientos(self, veces, rng, quitar=()):
        """Matriz veces x P de índices (a, b): las hojas de los pliegos completos de cada grupo, emparejadas al azar."""
        A, B = [], []
        for k, pl in self.pliegos.items():
            if k[0] in quitar or len(pl) < 2:
                continue
            h = np.array([i for p in pl for i in p])
            perm = rng.permuted(np.tile(h, (veces, 1)), axis=1)
            A.append(perm[:, ::2])
            B.append(perm[:, 1::2])
        return np.hstack(A), np.hstack(B)

    def reales(self, quitar=()):
        return [p for k, pl in self.pliegos.items() if k[0] not in quitar and len(pl) >= 2 for p in pl]

    def ordenes(self, veces, rng):
        """Reordenaciones: para cada sitio (hoja real), qué hoja lo ocupa. Los pliegos van enteros, con vuelta al azar."""
        O = np.tile(np.arange(len(self.H)), (veces, 1))
        for k, pl in self.pliegos.items():
            if len(pl) < 1:
                continue
            P = np.array(pl)
            idx = rng.permuted(np.tile(np.arange(len(P)), (veces, 1)), axis=1)
            vuelta = rng.integers(0, 2, size=(veces, len(P)))
            for s in range(len(P)):
                O[:, P[s, 0]] = P[idx[:, s], vuelta[:, s]]
                O[:, P[s, 1]] = P[idx[:, s], 1 - vuelta[:, s]]
        return O

    def seguidas(self):
        """Parejas de sitios seguidos del mismo grupo que no son conjugados."""
        conj = {p for pl in self.pliegos.values() for p in pl}
        return [p for pp in self.pares.values() for p in pp if abs(self.N[p[0]] - self.N[p[1]]) == 1 and p not in conj]


def p_sup(nul, v):
    return (float((nul >= v - 1e-12).sum()) + 1) / (len(nul) + 1)


def prueba_A(D, M, conj, veces, rng, quitar=(), fuera=(), distancia=True):
    """fuera: parejas reales que no se cuentan (pliegos centrales); sus hojas salen también del sorteo."""
    Z, R, m = D.tipificar(M, set(conj))
    T = R if distancia else Z
    sel = [p for p in conj if p not in fuera and D.H[p[0]]["q"] not in quitar]
    a, b = np.array(sel).T
    if not fuera:
        Na, Nb = D.emparejamientos(veces, rng, quitar)
    else:
        Na, Nb = [], []
        for k in D.pliegos:
            h = np.array([i for p in sel for i in p if i in set(D.grupos[k])], dtype=int)
            if len(h) >= 4:
                perm = rng.permuted(np.tile(h, (veces, 1)), axis=1)
                Na.append(perm[:, ::2])
                Nb.append(perm[:, 1::2])
        Na, Nb = np.hstack(Na), np.hstack(Nb)
        vivos = set(Na[0]) | set(Nb[0])
        sel = [p for p in sel if p[0] in vivos]
        a, b = np.array(sel).T
    nul = T[Na, Nb].mean(axis=1)
    v = float(T[a, b].mean())
    return v, nul, p_sup(nul, v), len(sel), m


def prueba_B(D, M, orden, veces, rng):
    Z, _, _ = D.tipificar(M, set())
    seg = np.array(D.seguidas())
    O = D.ordenes(veces, rng)
    nul = Z[O[:, seg[:, 0]], O[:, seg[:, 1]]].mean(axis=1)
    v = float(Z[orden[seg[:, 0]], orden[seg[:, 1]]].mean())
    return v, nul, p_sup(nul, v), len(seg)


def recto_verso(D, E, rep, rng):
    """¿Se reconoce que recto y verso son de la misma hoja? Nulo: versos barajados dentro del grupo."""
    R, V = E.mat([h["caras"]["r"] for h in D.H], rep), E.mat([h["caras"]["v"] for h in D.H], rep)
    S = R @ V.T
    obs, nul, n = 0.0, np.zeros(VECES), 0
    for ii in D.grupos.values():
        ii = np.array([i for i in ii if min(len(D.H[i]["caras"][c]) for c in "rv") >= MIN_PAL])
        if len(ii) < 3:
            continue
        X = S[np.ix_(ii, ii)]
        X = (X - X.mean()) / X.std()
        obs += np.trace(X)
        perm = rng.permuted(np.tile(np.arange(len(ii)), (VECES, 1)), axis=1)
        nul += X[np.arange(len(ii)), perm].sum(axis=1)
        n += len(ii)
    return obs / n, nul / n, p_sup(nul, obs), n


def mezclar(receptora, donante, f, rng):
    ws = list(receptora)
    k = rng.binomial(len(ws), f)
    for i, w in zip(rng.choice(len(ws), k, replace=False), rng.choice(donante, k)):
        ws[i] = str(w)
    return ws


def potencia(a):
    """Una celda de potencia: (medida, representación, fracción, semilla)."""
    med, rep, f, sem = a
    H = cargar()
    D, E = Diseno(H), Espacio(H)
    rng = np.random.default_rng(sem)
    txt = [h["caras"]["r"] + h["caras"]["v"] for h in H]
    n = 0
    seg = D.seguidas()
    for _ in range(SIMS):
        t = list(txt)
        if med == "A":
            Na, Nb = D.emparejamientos(1, rng)
            falsos = [tuple(sorted(p)) for p in zip(Na[0].tolist(), Nb[0].tolist())]
            for x, y in falsos:
                t[y] = mezclar(txt[y], txt[x], f, rng)
            p = prueba_A(D, E.mat(t, rep), falsos, VECES_POT, rng)[2]
        else:
            orden = D.ordenes(1, rng)[0]
            for x, y in sorted(seg):          # cada hoja toma palabras de la que la precede en el orden falso
                t[orden[y]] = mezclar(txt[orden[y]], txt[orden[x]], f, rng)
            p = prueba_B(D, E.mat(t, rep), orden, VECES_POT, rng)[2]
        n += p < 0.025
    return {"medida": med, "representacion": rep, "fraccion": f, "potencia": n / SIMS}


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    H = cargar()
    D, E = Diseno(H), Espacio(H)
    rng = np.random.default_rng(SEED)
    for k, ii in D.grupos.items():
        print(k, "hojas", len(ii), "pliegos completos", len(D.pliegos[k]))
    filas, z = [], {}
    for rep in REPR:
        v, nul, p, n = recto_verso(D, E, rep, rng)
        z[rep] = (v - nul.mean()) / nul.std()
        filas.append({"comprobacion": "recto y verso de la misma hoja", "representacion": rep, "valor": v, "z": z[rep], "p": p, "n": n})
        print("recto-verso", rep, round(v, 3), "z", round(z[rep], 1), "p", p, "hojas", n, flush=True)
    rep = max(REPR, key=lambda r: z[r])
    tareas = [(m, rep, f, SEED + 100 + 10 * i + (m == "B")) for m in "AB" for i, f in enumerate([0.0] + FRACCIONES)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        pot = list(ex.map(potencia, tareas))
    for r in pot:
        print("potencia", r, flush=True)
        filas.append({"comprobacion": f"potencia {r['medida']}, fracción de palabras {r['fraccion']}", "representacion": rep, "valor": r["potencia"], "n": SIMS})
    escribir("prueba_texto_pliegos_calibracion.csv", filas)
    A = {r["fraccion"]: r["potencia"] for r in pot if r["medida"] == "A"}
    B = {r["fraccion"]: r["potencia"] for r in pot if r["medida"] == "B"}
    doc = {"prueba": 84, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": sha(__file__),
           "representacion_principal": rep, "pliegos": len(D.reales()), "parejas_seguidas": len(D.seguidas()),
           "potencia_A": A, "potencia_B": B,
           "lo_ya_visto": "Layfield y Davis (2026) dan un parecido medio mayor entre las hojas conjugadas que entre páginas "
                          "enfrentadas (0,433 frente a 0,298; en el cuadernillo 13, 0,603 frente a 0,460; en el 20, 0,600 "
                          "frente a 0,438). Un resumen de otro análisis, que no se ha podido leer, dice que las conjugadas no "
                          "se parecen más (p 0,60). La prueba 76 vio deriva lenta de la tabla de iniciales en el herbario A. "
                          "En la calibración no se ha mirado ninguna medida de pliego ni de hojas seguidas reales.",
           "regla": "A: señal de pliego si p < 0,025, si sin los pliegos centrales p < 0,05 y si al quitar cada cuadernillo p no pasa "
                    "de 0,10; si solo se cumple lo primero, indicio sin confirmar. B: señal de orden si p < 0,025. El resto es "
                    "secundario y no cambia el veredicto.",
           "prediccion": ["A: hay señal de pliego (p < 0,025), como dicen Layfield y Davis, también con los controles.",
                          "B: no hay señal de orden (p >= 0,025) una vez apartadas las conjugadas.",
                          "Se declara no informativa la medida cuya potencia no llegue al 80 % con un 20 % de palabras compartidas."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert sha(__file__) == doc["script_sha256"] == sha(COPIA), "el script cambió tras registrar"
    H = cargar()
    D, E = Diseno(H), Espacio(H)
    rng = np.random.default_rng(SEED + 1)
    txt = [h["caras"]["r"] + h["caras"]["v"] for h in H]
    conj = D.reales()
    orden = np.arange(len(H))
    centrales = [p for p in conj if abs(D.N[p[0]] - D.N[p[1]]) == 1]
    filas = []

    def anota(papel, medida, rep, v, nul, p, n):
        filas.append({"papel": papel, "medida": medida, "representacion": rep, "parejas": n, "valor": v, "nulo_medio": float(nul.mean()),
                      "nulo_sd": float(nul.std()), "z": (v - float(nul.mean())) / float(nul.std()), "p_una_cola": p})
        print(f"{papel:12} {medida:44} {rep:9} n={n:3} {v:+.3f} (azar {nul.mean():+.3f}) z={filas[-1]['z']:+.2f} p={p:.4f}", flush=True)
    pr = doc["representacion_principal"]
    for rep in [pr] + [r for r in REPR if r != pr]:
        M = E.mat(txt, rep)
        papel = "principal" if rep == pr else "secundaria"
        v, nul, p, n, m = prueba_A(D, M, conj, VECES, rng)
        anota(papel, "A: pliego", rep, v, nul, p, n)
        v, nul, p, n = prueba_B(D, M, orden, VECES, rng)
        anota(papel, "B: hojas seguidas no conjugadas", rep, v, nul, p, n)
        if rep != pr:
            continue
        print("pendiente con log(distancia):", round(m, 3))
        filas.append({"papel": "descriptiva", "medida": "pendiente del parecido con log(distancia)", "representacion": rep, "valor": m})
        v, nul, p, n, _ = prueba_A(D, M, conj, VECES, rng, fuera=set(centrales))
        anota("comprobación", "A sin los pliegos centrales", rep, v, nul, p, n)
        v, nul, p, n, _ = prueba_A(D, M, conj, VECES, rng, distancia=False)
        anota("comprobación", "A sin descontar la distancia", rep, v, nul, p, n)
        for q in sorted({D.H[a]["q"] for a, _ in conj}):
            v, nul, p, n, _ = prueba_A(D, M, conj, VECES, rng, quitar=(q,))
            anota("comprobación", f"A sin el cuadernillo {q}", rep, v, nul, p, n)
        Z, R, _ = D.tipificar(M, set(conj))
        escribir("prueba_texto_pliegos_detalle.csv", [
            {"cuadernillo": D.H[a]["q"], "escriba": D.H[a]["h"], "lengua": D.H[a]["l"], "hoja_1": int(D.N[a]), "hoja_2": int(D.N[b]),
             "central": (a, b) in centrales, "parecido_tipificado": float(Z[a, b]), "sin_distancia": float(R[a, b])} for a, b in conj])
        # caras interiores frente a exteriores del pliego (nulo: signo al azar de cada diferencia)
        cr, cv = E.mat([h["caras"]["r"] for h in H], rep), E.mat([h["caras"]["v"] for h in H], rep)
        dif = np.array([cv[a] @ cr[b] - cr[a] @ cv[b] for a, b in conj
                        if min(len(H[x]["caras"][c]) for x in (a, b) for c in "rv") >= MIN_PAL])
        nul = (rng.choice([-1, 1], size=(VECES, len(dif))) * dif).mean(axis=1)
        anota("secundaria", "caras interiores menos exteriores", rep, float(dif.mean()), nul, p_sup(nul, float(dif.mean())), len(dif))
    escribir("prueba_texto_pliegos.csv", filas)
    f = {(r["papel"], r["medida"]): r for r in filas}
    a, b = f[("principal", "A: pliego")]["p_una_cola"], f[("principal", "B: hojas seguidas no conjugadas")]["p_una_cola"]
    sc = f[("comprobación", "A sin los pliegos centrales")]["p_una_cola"]
    mx = max(r["p_una_cola"] for r in filas if "sin el cuadernillo" in r["medida"])
    ver = "señal de pliego" if a < 0.025 and sc < 0.05 and mx <= 0.10 else "indicio sin confirmar" if a < 0.025 else "sin señal de pliego"
    print("A:", ver, f"(p {a:.4f}; sin centrales {sc:.4f}; peor cuadernillo {mx:.4f})")
    print("B:", "señal de orden" if b < 0.025 else "sin señal de orden", f"(p {b:.4f})")


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
