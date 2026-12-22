"""Prueba 89: ¿VAN JUNTOS EL TEXTO Y LA PINTURA DE LOS PLIEGOS? (PREDICCIÓN SELLADA)

El texto va por pliegos (pruebas 84 y 85) y el tono del verde también (prueba 87). Si cada pliego se escribió y se pintó en la
misma tanda, o por las mismas manos y con los mismos materiales, los pliegos con textos parecidos deberían tener verdes parecidos.
Unidad: el pliego entero. Se usan los pliegos del herbario de la prueba 87 en lengua A (mano 1); los dos de la mano 2 no se
pueden comparar entre sí. Texto: palabras y parejas de signos (representación de la 84), con las dos hojas juntas. Verde: el tono de
la 87, sin lo que predice el pergamino, medio de las páginas del pliego. A los dos se les quita la media de su cuadernillo, así que un
cambio lento a lo largo del libro no cuenta. Al parecido del texto se le quita lo que predice la longitud.
Medida: correlación entre el parecido del texto y el del verde en las parejas de pliegos. Nulo: se barajan los pliegos dentro de su
cuadernillo. Dos versiones, y en la calibración se elige la de más potencia sin mirar el emparejamiento verdadero:
  todas    todas las parejas de pliegos;
  dentro   solo las del mismo cuadernillo.
Control positivo: pliegos falsos repartidos en tandas que comparten una parte de las palabras y otra del verde.

Uso:  python3 -I analisis/prueba_texto_color.py <carpeta_proyecto> calibrar|comprobar
"""
import datetime
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_color_pliegos as p87  # noqa: E402
import prueba_texto_pliegos as p84  # noqa: E402

pp, RES = p87.pp, p87.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261289
PRED = RES / "prueba_texto_color_prediccion.json"
COPIA = RES / "prueba_texto_color_al_registrar.py.txt"
NULO, NULO_POT, SIMS, PROCESOS = 50000, 999, 400, 6
VERSIONES = ("todas", "dentro")
CASOS = [(0, 0, 4), (.1, .3, 4), (.2, .3, 4), (.2, .5, 4), (.3, .5, 4), (.4, .7, 4), (.2, .5, 7), (.4, .7, 7)]


def cargar():
    H = pp.hojas()
    _, verdad = pp.grupos_de(H)
    folios, B = p87.leer(p87.RASGOS.read_text(encoding="utf-8"))
    J, _ = p87.juegos(folios, B, H)
    T = p84.cargar()
    E = p84.Espacio(T)
    T = {h["n"]: h for h in T}
    U = [p for p in sorted(verdad) if all(x in T and T[x]["l"] == "A" and T[x]["h"] == "1" for x in p)]
    q = [T[a]["q"] for a, _ in U]
    U, q = zip(*[(u, x) for u, x in zip(U, q) if q.count(x) > 1])
    q = np.array(q)
    txt = [[w for x in u for c in "rv" for w in T[x]["caras"][c]] for u in U]
    verde = {n: np.array([J[n][[i for i, f in enumerate(folios) if int(f[:-1]) in u]].mean(0) for u in U])
             for n in ("verde", "verde con pergamino", "pergamino", "color de la prueba 82")}
    return U, q, E, txt, verde


def centrar(X, q):
    X = X.copy()
    for x in np.unique(q):
        X[q == x] -= X[q == x].mean(0)
    return X


def coseno(X):
    X = X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
    return X @ X.T


def parejas(q, version):
    a, b = np.triu_indices(len(q), 1)
    s = np.ones(len(a), bool) if version == "todas" else q[a] == q[b]
    return a[s], b[s]


def s_texto(E, txt, q, rep="ambas", largo=True):
    """Parecido del texto entre pliegos, sin media de cuadernillo y sin lo que predice la longitud."""
    S = coseno(centrar(E.mat(txt, rep), q))
    if largo:
        n = np.log([len(t) for t in txt])
        a, b = np.triu_indices(len(q), 1)
        X = np.stack([np.ones(len(a)), n[a] + n[b], np.abs(n[a] - n[b]), q[a] == q[b]], -1).astype(float)
        y = S[a, b] - X @ np.linalg.lstsq(X, S[a, b], rcond=None)[0]
        S = np.zeros_like(S)
        S[a, b] = S[b, a] = y
    return S


def s_verde(X, q):
    X = centrar(X, q)
    return -np.sqrt(((X[:, None] - X[None]) ** 2).sum(-1))


def barajas(q, n, rs):
    P = np.tile(np.arange(len(q)), (n, 1))
    for x in np.unique(q):
        i = np.nonzero(q == x)[0]
        P[:, i] = rs.permuted(np.tile(i, (n, 1)), axis=1)
    return P


def mantel(St, Sv, q, version, rs, n):
    a, b = parejas(q, version)
    z = lambda v: (v - v.mean(-1, keepdims=True)) / v.std(-1, keepdims=True)   # noqa: E731
    P = barajas(q, n, rs)
    x = z(St[a, b])
    nul = (z(Sv[P[:, a], P[:, b]]) * x).mean(1)
    obs = float((z(Sv[a, b]) * x).mean())
    return obs, nul, p84.p_sup(nul, obs)


def _pot(c):
    """Tandas falsas: el verde se baraja (se pierde la relación verdadera) y los pliegos de una tanda comparten texto y color."""
    ft, fv, k, sem = c
    _, q, E, txt, verde = cargar()
    rs = np.random.default_rng([SEED, 5, sem])
    det = dict.fromkeys(VERSIONES, 0)
    for _ in range(SIMS):
        V = centrar(verde["verde"], q)[rs.permutation(len(q))]
        tanda = rs.integers(k, size=len(q))
        t, fuente = [], rs.permutation(len(q))
        for i, ws in enumerate(txt):
            ws = np.array(ws)
            s = rs.random(len(ws)) < ft
            ws[s] = rs.choice(txt[fuente[tanda[i]]], int(s.sum()))
            t.append(ws.tolist())
        V = (1 - fv) * V + fv * V[fuente[tanda]]
        St, Sv = s_texto(E, t, q), s_verde(V, q)
        for v in VERSIONES:
            det[v] += mantel(St, Sv, q, v, rs, NULO_POT)[2] < .05
    return {"parte_del_texto": ft, "parte_del_verde": fv, "tandas": k, **{v: det[v] / SIMS for v in VERSIONES}}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    U, q, *_ = cargar()
    print(len(U), "pliegos", {x: int((q == x).sum()) for x in np.unique(q)}, "parejas", {v: len(parejas(q, v)[0]) for v in VERSIONES})
    with ProcessPoolExecutor(PROCESOS) as ex:
        filas = list(ex.map(_pot, [(*c, i) for i, c in enumerate(CASOS)]))
    for f in filas:
        print(f)
    p84.escribir("prueba_texto_color_calibracion.csv", filas)
    f = {(x["parte_del_texto"], x["parte_del_verde"], x["tandas"]): x for x in filas}
    v = max(VERSIONES, key=lambda x: sum(f[c][x] for c in CASOS[1:]))
    doc = {"prueba": 89, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": p84.sha(__file__),
           "script_prueba_87_sha256": p84.sha(p87.__file__), "script_prueba_84_sha256": p84.sha(p84.__file__), "rasgos_sha256": p84.sha(p87.RASGOS),
           "pliegos": len(U), "version": v, "potencia": filas,
           "informativa_para_vinculo_fuerte": min(f[.4, .7, k][v] for k in (4, 7)) >= .8, "informativa_para_vinculo_moderado": min(f[.2, .5, k][v] for k in (4, 7)) >= .8,
           "lo_ya_visto": "Que el texto y el verde van cada uno por pliegos (84, 85 y 87) y que lo que une el texto es la forma (88). No se ha mirado "
                          "ninguna relación entre texto y verde por pliegos.",
           "regla": "Van juntos si p < 0,05 en la versión elegida y p no pasa de 0,10 al quitar cada cuadernillo; si solo se cumple lo primero, indicio "
                    "sin confirmar. Un resultado negativo solo descarta un vínculo fuerte (40 % de las palabras y 70 % del verde en común por "
                    "tanda); para uno moderado (20 % y 50 %) la prueba no es informativa. Lo secundario no cambia el veredicto.",
           "prediccion": ["Sin señal: p >= 0,05 en la medida principal, porque la potencia para un vínculo moderado es baja."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print("versión", v, {k: doc[k] for k in doc if k.startswith("informativa")})


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    assert p84.sha(p87.RASGOS) == doc["rasgos_sha256"], "cambiaron los rasgos de color"
    U, q, E, txt, verde = cargar()
    rs = np.random.default_rng([SEED, 1])
    pr, filas = doc["version"], []

    def anota(papel, medida, St, Sv, v=pr, s=None):
        s = np.ones(len(q), bool) if s is None else s
        obs, nul, p = mantel(St[np.ix_(s, s)], Sv[np.ix_(s, s)], q[s], v, rs, NULO)
        filas.append({"papel": papel, "medida": medida, "pliegos": int(s.sum()), "parejas": len(parejas(q[s], v)[0]), "correlacion": obs,
                      "nulo_medio": float(nul.mean()), "z": float((obs - nul.mean()) / nul.std()), "p_una_cola": p})
        print(f"{papel:11} {medida:44} n {int(s.sum()):2} r {obs:+.3f} ({nul.mean():+.3f}) z {filas[-1]['z']:+.2f} p {p:.4f}", flush=True)
        return p
    St, Sv = s_texto(E, txt, q), s_verde(verde["verde"], q)
    p0 = anota("principal", "texto y verde", St, Sv)
    pq = max(anota("condición", f"sin el cuadernillo {x}", St, Sv, s=q != x) for x in np.unique(q))
    otra = next(v for v in VERSIONES if v != pr)
    anota("secundaria", f"versión «{otra}»", St, Sv, otra)
    anota("secundaria", "sin descontar la longitud", s_texto(E, txt, q, largo=False), Sv)
    for rep in ("palabras", "signos"):
        anota("secundaria", f"solo {rep}", s_texto(E, txt, q, rep), Sv)
    for n in ("verde con pergamino", "pergamino", "color de la prueba 82"):
        anota("secundaria", f"texto y {n}", St, s_verde(verde[n], q))
    ver = "sin señal" if p0 >= .05 else "van juntos" if pq <= .10 else "indicio sin confirmar"
    filas[0]["veredicto"] = ver
    p84.escribir("prueba_texto_color.csv", filas)
    print("VEREDICTO:", ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
    print("FIN")
