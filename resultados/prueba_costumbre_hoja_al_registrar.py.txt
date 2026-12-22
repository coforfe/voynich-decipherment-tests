"""Prueba 100: ¿ES UNA SOLA COSA LA COSTUMBRE DE CADA HOJA, Y VA CON LA TINTA? (PREDICCIÓN SELLADA)

La 94 encontró que cada hoja prefiere unos signos a otros en muchas parejas a la vez. Si esas preferencias se mueven juntas (la
hoja que prefiere ch a d prefiere también k a t, y así), hay una sola costumbre de fondo, como un estado, una mano o una fuente;
si van por libre, son muchas costumbres distintas.

Parejas: las equivalentes o casi de la primera ronda de la 94 con z >= 3 y 1.000 elecciones, por orden de z y sin repetir signo:
ch/d, k/t, r/s, a/o y cth/e. Se eligieron por la coherencia de cada una consigo misma, no por la relación entre ellas.

Medida: la preferencia de cada hoja por el primer signo, descontando el marco (palabra con hueco) dentro de su grupo (cuadernillo,
escriba, lengua), por separado en el RECTO y en el VERSO, que son textos distintos. C_ij es la covarianza entre hojas del mismo
grupo de la pareja i en el recto con la j en el verso.
  Q = suma de C_ij * C_ji / suma de C_ii * C_jj (i < j).
Q vale 1 si todas las parejas siguen una sola costumbre y 0 si son independientes; el ruido de una cara no la infla.
p: cambiando de sitio pliegos enteros dentro de su grupo (y hojas sin pareja entre sí), por separado para cada pareja de signos,
2.000 veces. En la primera calibración se barajaban hojas sueltas y salían falsos positivos (del 25 al 58 % con cinco costumbres
independientes), porque las dos hojas de un pliego comparten costumbre.

Controles, en las mismas hojas y pliegos, con cinco textos reales y cinco letras con gemelo:
  una costumbre       los cinco gemelos dependen de un solo número por pliego;
  cinco costumbres    cada gemelo, de un número propio;
  sin costumbre       el texto tal cual, con sus cinco parejas de letras naturales con más elecciones.

Segunda parte (tinta): en los pliegos completos del herbario con tinta medida (prueba 91), suma de las correlaciones al cuadrado
entre las cinco preferencias y las tres medidas de tinta, frente a pliegos enteros cambiados de sitio dentro de su grupo.
Potencia: tinta simulada que sigue la primera componente de las preferencias con correlación 0,3, 0,5 o 0,7.

Fases: calibrar (controles, potencia y predicción) y comprobar (Voynich).
Uso:  python3 -I analisis/prueba_costumbre_hoja.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import json
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_signos_equivalentes as pse  # noqa: E402

p84, h3 = pse.p84, pse.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261300
PRED = RES / "prueba_costumbre_hoja_prediccion.json"
COPIA = RES / "prueba_costumbre_hoja_al_registrar.py.txt"
PERM = 2000
REPET = 60
FUERZA = [0.6, 1.0]
PROCESOS = 10
TINTA = ["tinta_L", "tinta_a", "tinta_b"]


def parejas_94(n=5):
    with (RES / "prueba_signos_equivalentes.csv").open(encoding="utf-8") as fh:
        r = [f for f in csv.DictReader(fh) if f["ronda"] == "1" and f.get("z") and float(f["z"]) >= 3 and int(f["elecciones"]) >= 1000]
    out, usados = [], set()
    for f in sorted(r, key=lambda f: -float(f["z"])):
        if not {f["x"], f["y"]} & usados:
            out.append((f["x"], f["y"]))
            usados |= {f["x"], f["y"]}
    return out[:n]


# ------------------------------------------------------------------------------------------------ medida
class Hojas:
    """H: hojas con q, b, h, l, n y caras {'r', 'v'} (palabras con los signos fusionados)."""
    def __init__(self, H):
        self.H = H
        self.D = p84.Diseno(H)
        self.grupo = np.full(len(H), -1)
        for g, ii in enumerate(self.D.grupos.values()):
            self.grupo[ii] = g
        self.vocab = collections.Counter(w for h in H for c in "rv" for w in h["caras"][c])

    def barajar(self, rng):
        """Cambia de sitio, dentro de cada grupo, pliegos completos (con la vuelta al azar) y hojas sin pareja por su lado: las dos
        hojas de un pliego comparten costumbre y no se pueden separar."""
        o = np.arange(len(self.H))
        for k, ii in self.D.grupos.items():
            pl = np.array(self.D.pliegos[k], int).reshape(-1, 2)
            sueltas = np.array(sorted(set(ii) - set(pl.ravel().tolist())), int)
            nuevo = pl[rng.permutation(len(pl))]
            giro = rng.random(len(pl)) < 0.5
            nuevo[giro] = nuevo[giro][:, ::-1]
            o[pl.ravel()] = nuevo.ravel()
            o[sueltas] = rng.permutation(sueltas)
        return o

    def elecciones(self, x, y):
        marcos = {}
        for w in self.vocab:
            for i, ch in enumerate(w):
                if ch in (x, y) and w[:i] + (y if ch == x else x) + w[i + 1:] in self.vocab:
                    marcos.setdefault(w, []).append((w[:i] + "_" + w[i + 1:], ch == x))
        hoja, cara, marco, esx, ids = [], [], [], [], {}
        for k, h in enumerate(self.H):
            if self.grupo[k] >= 0:
                for c in (0, 1):
                    for w in h["caras"]["rv"[c]]:
                        for m, e in marcos.get(w, ()):
                            hoja.append(k)
                            cara.append(c)
                            marco.append(ids.setdefault(m, len(ids)))
                            esx.append(e)
        return (np.array(a) for a in (hoja, cara, marco, np.array(esx, float)))

    def preferencias(self, parejas):
        """Matriz caras x hojas x parejas: preferencia centrada en el grupo; 0 donde faltan datos (menos de 3 elecciones)."""
        X = np.zeros((2, len(self.H), len(parejas)))
        for j, (x, y) in enumerate(parejas):
            hoja, cara, marco, esx = self.elecciones(x, y)
            _, inv = np.unique(marco * 1000 + self.grupo[hoja], return_inverse=True)
            r = esx - (np.bincount(inv, esx) / np.bincount(inv))[inv]
            for c in (0, 1):
                m = cara == c
                n = np.bincount(hoja[m], minlength=len(self.H))
                v = np.where(n >= 3, np.bincount(hoja[m], r[m], minlength=len(self.H)) / np.maximum(n, 1), np.nan)
                for g in range(self.grupo.max() + 1):
                    k = (self.grupo == g) & ~np.isnan(v)
                    if k.sum() >= 2:
                        X[c, k, j] = v[k] - v[k].mean()
        return X


def partes(X):
    """Numerador y denominador de Q a partir de C (parejas del recto x parejas del verso)."""
    C = np.einsum("...li,...lj->...ij", X[0], X[1])
    i, j = np.triu_indices(C.shape[-1], 1)
    d = np.einsum("...ii->...i", C)
    return (C[..., i, j] * C[..., j, i]).sum(-1), (d[..., i] * d[..., j]).sum(-1), C


def medir(H, parejas, rng, veces=PERM):
    X = H.preferencias(parejas)
    num, den, C = partes(X)
    nul = np.empty(veces)
    for v in range(veces):
        Y = X.copy()
        for j in range(1, len(parejas)):
            Y[:, :, j] = X[:, H.barajar(rng), j]
        nul[v] = partes(Y)[0]
    d = np.diag(C)
    return {"Q": float(num / den) if den > 0 else float("nan"), "p": (float((nul >= num).sum()) + 1) / (veces + 1),
            "parejas_con_costumbre": int((d > 0).sum())}, X, C


# ------------------------------------------------------------------------------------------------ controles
def texto_en_hojas(base, k, modo, fuerza, rng):
    """Texto real en las hojas del Voynich, con o sin gemelos. Devuelve (hojas, parejas)."""
    pal = (h3.REF / ".." / "derivados" / pse.TEXTOS[k][1]).read_text(encoding="utf-8").split()
    pal = [w for w in pal if w.isalpha() and w.isascii()]
    tot = sum(len(h["caras"][c]) for h in base for c in "rv")
    i = int(rng.integers(0, len(pal) - tot - 1))
    c = collections.Counter(ch for w in pal[i:i + tot] for ch in w)
    letras = [x for x, _ in c.most_common()]
    gem = sorted(rng.choice(letras[2:14], 5, replace=False).tolist()) if modo != "sin costumbre" else []
    signo = {g: rng.choice([-1.0, 1.0]) for g in gem}
    est, H = {}, []
    for h in base:
        clave = (h["q"], h["b"])
        if clave not in est:
            z = rng.normal(size=len(gem)) if modo == "cinco costumbres" else np.repeat(rng.normal(), len(gem))
            est[clave] = {g: 1 / (1 + np.exp(-2 * fuerza * signo[g] * z[j])) for j, g in enumerate(gem)}
        p, caras = est[clave], {}
        for cc in "rv":
            n = len(h["caras"][cc])
            ws = pal[i:i + n]
            i += n
            caras[cc] = ["".join(x.upper() if x in p and rng.random() < p[x] else x for x in w) for w in ws]
        H.append({**{q: h[q] for q in ("n", "q", "b", "h", "l")}, "caras": caras})
    H = Hojas(H)
    if gem:
        return H, [(g.upper(), g) for g in gem]
    cand = []
    for a in range(12):
        for b in range(a + 1, 12):
            cand.append((len(list(H.elecciones(letras[a], letras[b]))[0]), letras[a], letras[b]))
    par, usados = [], set()
    for _, a, b in sorted(cand, reverse=True):
        if not {a, b} & usados and len(par) < 5:
            par.append((a, b))
            usados |= {a, b}
    return H, par


def control(a):
    modo, fuerza, k = a
    rng = np.random.default_rng([SEED, k, int(fuerza * 10), len(modo)])
    H, par = texto_en_hojas(hojas_voynich(), k % len(pse.TEXTOS), modo, fuerza, rng)
    m, _, _ = medir(H, par, rng, 400)
    return {"control": modo, "fuerza": fuerza if modo != "sin costumbre" else "", "texto": pse.TEXTOS[k % len(pse.TEXTOS)][0],
            "repeticion": k, "parejas": " ".join("/".join(p) for p in par), **m}


def hojas_voynich():
    H = p84.cargar()
    for h in H:
        h["caras"] = {c: [pse.fusionar(w) for w in h["caras"][c]] for c in "rv"}
    return H


# ------------------------------------------------------------------------------------------------ tinta
def datos_tinta(H, X):
    """Pliegos completos con tinta en sus dos hojas: preferencias (media de las caras) y tinta, centradas en el grupo."""
    with (RES / "prueba_tinta_pliegos_rasgos.csv").open(encoding="utf-8") as fh:
        T = {r["folio"]: [float(r[t]) for t in TINTA] for r in csv.DictReader(fh)}
    con = {}
    for i, h in enumerate(H.H):
        v = [T[f'{h["n"]}{c}'] for c in "rv" if f'{h["n"]}{c}' in T]
        if v:
            con[i] = np.mean(v, axis=0)
    gr = [[p for p in pl if p[0] in con and p[1] in con] for pl in H.D.pliegos.values()]
    gr = [np.array(g) for g in gr if len(g) >= 2]
    P, I = X.mean(axis=0), np.zeros((len(H.H), len(TINTA)))
    for g in gr:
        ii = g.ravel()
        I[ii] = np.array([con[i] for i in ii]) - np.mean([con[i] for i in ii], axis=0)
    hojas = np.concatenate([g.ravel() for g in gr])
    P, I = P[hojas], I[hojas]
    cortes = np.cumsum([0] + [len(g) for g in gr])
    for a, b in zip(cortes, cortes[1:]):
        P[2 * a:2 * b] -= P[2 * a:2 * b].mean(axis=0)
    return P, I, cortes


def suma_r2(P, I):
    A, B = P / (np.linalg.norm(P, axis=0) + 1e-12), I / (np.linalg.norm(I, axis=0) + 1e-12)
    return float(((A.T @ B) ** 2).sum())


def mover(I, cortes, rng):
    """Cambia de sitio pliegos enteros dentro de cada grupo, con la vuelta al azar."""
    o = []
    for a, b in zip(cortes, cortes[1:]):
        for p in rng.permutation(np.arange(a, b)):
            o += [2 * p, 2 * p + 1] if rng.random() < 0.5 else [2 * p + 1, 2 * p]
    return I[o]


def p_tinta(P, I, cortes, rng, veces=PERM):
    v = suma_r2(P, I)
    nul = np.array([suma_r2(P, mover(I, cortes, rng)) for _ in range(veces)])
    return v, (float((nul >= v).sum()) + 1) / (veces + 1)


def potencia_tinta(r):
    rng = np.random.default_rng([SEED, 77, int(100 * r)])
    H = Hojas(hojas_voynich())
    P, I, cortes = datos_tinta(H, H.preferencias(parejas_94()))
    U = np.linalg.svd(P / P.std(axis=0), full_matrices=False)[0][:, 0]
    n = 0
    for _ in range(200):
        J = mover(I, cortes, rng)
        J[:, 0] = r * U / U.std() + (1 - r * r) ** 0.5 * J[:, 0] / J[:, 0].std()
        n += p_tinta(P, J, cortes, rng, 200)[1] < 0.05
    return {"control": "tinta", "fuerza": r, "potencia": n / 200, "pliegos": int(cortes[-1])}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    T = [(m, f, k) for m in ("una costumbre", "cinco costumbres") for f in FUERZA for k in range(REPET)]
    T += [("sin costumbre", 0.0, k) for k in range(REPET)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        ft = [ex.submit(potencia_tinta, r) for r in (0.0, 0.3, 0.5, 0.7)]
        filas = list(ex.map(control, T))
        pot = [f.result() for f in ft]
    escribir("prueba_costumbre_hoja_calibracion.csv", filas + pot)
    G = collections.defaultdict(list)
    for f in filas:
        G[(f["control"], f["fuerza"])].append(f)
    res = {f"{m} · {x}" if x else m: {"Q": [round(float(q), 3) for q in np.nanquantile([f["Q"] for f in ff], [0.1, 0.5, 0.9])],
                                     "p<0,05": float(np.mean([f["p"] < 0.05 for f in ff]))} for (m, x), ff in G.items()}
    una = [f["Q"] for f in filas if f["control"] == "una costumbre"]
    cinco = [f["Q"] for f in filas if f["control"] == "cinco costumbres"]
    corte = [float(np.quantile(cinco, 0.95)), float(np.quantile(una, 0.05))]
    doc = {"prueba": 100, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pse.sha(__file__),
           "script_prueba_94_sha256": pse.sha(pse.__file__), "parejas": parejas_94(), "controles": res,
           "cortes_Q": {"p95_cinco_costumbres": corte[0], "p5_una_costumbre": corte[1]}, "potencia_tinta": pot,
           "informativa": {"costumbre": corte[1] > corte[0], "tinta": {str(f["fuerza"]): f["potencia"] >= 0.8 for f in pot if f["fuerza"]}},
           "lo_ya_visto": "Prueba 94: la coherencia de cada pareja consigo misma y si la comparten las hojas del pliego (ch/d, a/o). No "
                          "se ha mirado cómo se relacionan unas parejas con otras. Prueba 91: la tinta va por pliegos y su relación con "
                          "el texto quedó sin resolver (p 0,0535).",
           "regla": "Una sola costumbre: Q igual o mayor que el percentil 5 del control de una costumbre y p < 0,05. Independientes: Q "
                    "igual o menor que el percentil 95 del control de cinco y p >= 0,05. En otro caso, costumbres relacionadas pero más de "
                    "una. Tinta: hay relación si p < 0,05; si no, solo se descarta una relación con potencia de al menos el 80 %.",
           "prediccion": ["Las preferencias están relacionadas (p < 0,05).", "Pero son más de una: Q queda por debajo del corte de una costumbre.",
                          "La tinta no muestra relación con ellas (p >= 0,05)."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print(json.dumps({k: doc[k] for k in ("parejas", "controles", "cortes_Q", "potencia_tinta", "informativa", "segundos")},
                     ensure_ascii=False, indent=1))


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pse.sha(__file__) == doc["script_sha256"] == pse.sha(COPIA), "el script cambió tras registrar"
    rng = np.random.default_rng([SEED, 1])
    H, par = Hojas(hojas_voynich()), parejas_94()
    m, X, C = medir(H, par, rng)
    c1, c5 = doc["cortes_Q"]["p5_una_costumbre"], doc["cortes_Q"]["p95_cinco_costumbres"]
    ver = "una sola" if m["Q"] >= c1 and m["p"] < 0.05 else "independientes" if m["Q"] <= c5 and m["p"] >= 0.05 else "relacionadas, más de una"
    P, I, cortes = datos_tinta(H, X)
    v, p = p_tinta(P, I, cortes, rng)
    filas = [{"analisis": "costumbre", **m, "veredicto": ver}, {"analisis": "tinta", "suma_r2": v, "p": p, "pliegos": int(cortes[-1])}]
    d = np.diag(C)
    for i in range(len(par)):
        filas.append({"analisis": "covarianza recto-verso", "pareja": "/".join(par[i]), "valor": float(d[i])})
        for j in range(i + 1, len(par)):
            filas.append({"analisis": "relación entre parejas", "pareja": "/".join(par[i]) + " con " + "/".join(par[j]),
                          "valor": float((C[i, j] + C[j, i]) / 2 / (d[i] * d[j]) ** 0.5) if d[i] > 0 and d[j] > 0 else ""})
    escribir("prueba_costumbre_hoja.csv", filas)
    for f in filas:
        print({k: (round(x, 4) if isinstance(x, float) else x) for k, x in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
