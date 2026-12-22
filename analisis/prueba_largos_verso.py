"""Prueba 112: ¿JUNTA EL VERSO PALABRAS DE LARGO PARECIDO TANTO COMO EL VOYNICH? (PREDICCIÓN SELLADA)

En el Voynich una palabra larga atrae a otra larga justo al lado (103), y en 26 textos reales no, pero todos se habían cortado en líneas artificiales.
El verso tiene un número fijo de sílabas y a veces mitades con ritmo, y los manuscritos tienen líneas de verdad: ahí podría salir.
Textos: siete en verso con sus versos reales, el latín de los manuscritos de CREMMA con sus líneas y abreviaturas, y, como referencia, doce en prosa cortados
como el Voynich. Cada texto en verso se mide también con los mismos versos seguidos y cortados como el Voynich.
Medida: la de la 103 (niveles de página, línea, y línea y letras). En los versos se admiten líneas de cuatro palabras o más; el Voynich B se mide igual.
Regla: un texto ALCANZA al Voynich B si en el nivel de línea llega a la mitad de su valor con p < 0,01. Cada texto se compara además con trozos del Voynich B del mismo
número de parejas de palabras: su valor queda por debajo si no llega al 2,5 % más bajo de 200 trozos.
Control: en cada texto se cambian de sitio palabras hasta que la relación sube 0,08 (como en la 103); hay que verlo.

Uso:  python3 -I analisis/prueba_largos_verso.py <carpeta_proyecto> calibrar|comprobar
"""
import datetime
import json
import random
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_lineas_reales as plr  # noqa: E402
import prueba_longitudes_vecinas as plv  # noqa: E402

pog = plv.pog
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261312
PRED = RES / "prueba_largos_verso_prediccion.json"
COPIA = RES / "prueba_largos_verso_al_registrar.py.txt"
PROSA = ["Latín (César)", "Italiano antiguo (Boccaccio)", "Alemán temprano (Ackermann)", "Catalán (Muntaner)", "Catalán (Curial e Güelfa)", "Hebreo (Albo)",
         "Hebreo (Nissim de Gerona)", "Árabe (Ibn Battuta)", "Árabe (Ibn al-Baytar)", "Alemánico (Justinger)", "Turco anatolio (Dede Korkut)", "Veneciano antiguo"]
MIN, MAX_PAL, VECES, TROZOS = 4, 25000, 500, 200
NIV = ["página", "línea", "línea y letras"]


class Texto4(plv.Texto):
    """Como el de la 103, con líneas de cuatro palabras o más."""
    def __init__(self, items, largo=len, casi=None):
        r = [((pg[0], pg[1], pg[2]), L if len(L) >= 5 else L + [""] * 0) for pg, L in items if len(L) >= MIN]
        # la clase de la 103 pide cinco palabras: a las de cuatro se les pone delante una marca, que no se mide
        super().__init__([(pg, L) if len(L) >= 5 else (pg, [L[0]] + L) for pg, L in r], largo, casi)
        # en las de cuatro, la primera palabra repetida ocupa el primer sitio interior: se quita
        self.quita = None
        cuatro = []
        i = 0
        for pg, L in r:
            k = max(len(L), 5) - 2
            cuatro += [len(L) == 4] + [False] * (k - 1)
            i += k
        ok = ~np.array(cuatro)
        for a in ("w", "bloque", "pagina", "linea", "largo", "res1", "res2"):
            setattr(self, a, getattr(self, a)[ok])
        self.n = int(ok.sum())


def recortar(items, n=MAX_PAL):
    out, t = [], 0
    for it in items:
        if t >= n:
            break
        out.append(it)
        t += len(it[1])
    return out


def textos(clave):
    tipo, nom = clave
    if tipo == "verso":
        return recortar(plr.verso(dict(plr.VERSO)[nom]))
    if tipo == "verso, cortado como el Voynich":
        pal = [w for _, L in textos(("verso", nom)) for w in L]
        pog.h3.rs = random.Random(SEED + len(nom))
        return pog.pqr.con_paginas(pog.h3.en_lineas(pal))
    if tipo == "manuscritos":
        return recortar(plr.pla.corpus())
    if tipo == "prosa":
        return plv.lengua(nom)
    return [((m["folio"], m["ini"], m["fin"]), L) for m, L in plv.pcl.todas if m.get("L") == nom[-1] and L]


CLAVES = ([("verso", n) for n, _ in plr.VERSO] + [("verso, cortado como el Voynich", n) for n, _ in plr.VERSO] + [("manuscritos", "Latín de CREMMA")]
          + [("prosa", n) for n in PROSA])


def parejas(t):
    return int((t.linea[1:] == t.linea[:-1]).sum())


def control(a):
    k, clave, rep = a
    its = [(pg, list(L)) for pg, L in textos(clave)]
    rs = random.Random(SEED + 100 * k + rep)
    por = {}
    for pg, L in its:
        por.setdefault(pg[0], []).append(L)
    for ls in por.values():                                # sin relación: se barajan las palabras interiores de cada página
        s = [(L, j) for L in ls for j in range(1, len(L) - 1)]
        v = [L[j] for L, j in s]
        rs.shuffle(v)
        for (L, j), w in zip(s, v):
            L[j] = w
    out = []
    for nom in ("nada", "vecinas"):
        t = Texto4(its)
        if nom == "vecinas":
            r0, vueltas = t.corr(t.w, t.largo), 0
            filas = [L for _, L in its if len(L) >= 5]
            while t.corr(t.w, t.largo) - r0 < .08 and vueltas < 400:
                for _ in range(max(1, t.n // 60)):
                    L = rs.choice(filas)
                    M = rs.choice(filas)
                    i, j = rs.randrange(1, len(L) - 1), rs.randrange(1, len(M) - 1)
                    if L is M and abs(i - j) < 2:
                        continue
                    lado = lambda F, x: sum(len(F[y]) - 5 for y in (x - 1, x + 1) if 1 <= y < len(F) - 1)   # noqa: E731
                    if (len(M[j]) - len(L[i])) * (lado(L, i) - lado(M, j)) > 0:
                        L[i], M[j] = M[j], L[i]
                t, vueltas = Texto4(its), vueltas + 1
        e, p, z = t.nivel("línea", np.random.default_rng([SEED, k, rep]), 200)
        out.append({"tipo": clave[0], "texto": clave[1], "plantado": nom, "parejas": parejas(t), "línea": float(e), "p": p, "ve": p < .01})
    return out


def medir(a):
    k, clave = a
    t = Texto4(textos(clave))
    rng = np.random.default_rng([SEED, 7, k])
    f = {"tipo": clave[0], "texto": clave[1], "palabras_por_linea": float(np.mean([len(L) for _, L in textos(clave)])), "parejas": parejas(t)}
    for n in NIV:
        f[n], f[f"p {n}"], _ = t.nivel(n, rng, VECES)
    return f


def trozos(a):
    """Valor de línea de trozos seguidos del Voynich B con unas parejas dadas."""
    k, n = a
    its = textos(("Voynich", "Voynich B"))
    rng, out = np.random.default_rng([SEED, 8, k]), []
    for _ in range(20):
        i, sel, m = int(rng.integers(len(its))), [], 0
        while m < n and len(sel) < 2 * len(its):
            it = its[(i + len(sel)) % len(its)]
            sel.append(it)
            m += max(0, len(it[1]) - 3)
        out.append(float(Texto4(sel).nivel("línea", rng, 40)[0]))
    return out


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    with ProcessPoolExecutor(10) as ex:
        filas = [f for ff in ex.map(control, [(k, c, r) for k, c in enumerate(CLAVES) if c[0] != "verso, cortado como el Voynich" for r in range(4)]) for f in ff]
    res = []
    for nom in ("nada", "vecinas"):
        q = [f for f in filas if f["plantado"] == nom]
        res.append({"plantado": nom, "textos": len(q), "lo ve": sum(f["ve"] for f in q)})
    for f in filas[::4] + filas[1::4]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})
    print(res)
    if "--piloto" in sys.argv:
        return
    pog.escribir("prueba_largos_verso_calibracion.csv", filas)
    doc = {"prueba": 112, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": pog.sha(__file__), "control": res,
           "lo_ya_visto": "Prueba 103: Voynich B, 0,110 en el nivel de línea con líneas de cinco palabras o más; los 26 textos reales, cortados en líneas artificiales, como mucho 0,034. "
                          "No se ha medido ningún texto con sus líneas de verdad.",
           "regla": "Un texto alcanza al Voynich B si en el nivel de línea llega a la mitad del valor del B, medido igual, con p < 0,01.",
           "prediccion": ["Ningún texto en verso, con sus versos reales, alcanza al Voynich B.", "Tampoco el latín de los manuscritos con sus líneas y abreviaturas.",
                          "En al menos cinco de los siete, el verso con sus líneas no da más que los mismos versos cortados como el Voynich, con una diferencia de 0,03 o más."]}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert pog.sha(__file__) == doc["script_sha256"] == pog.sha(COPIA), "el script cambió tras registrar"
    C = [("Voynich", "Voynich B"), ("Voynich", "Voynich A")] + CLAVES
    with ProcessPoolExecutor(10) as ex:
        filas = list(ex.map(medir, enumerate(C)))
        T = [ex.submit(trozos, (100 * k + j, f["parejas"])) for k, f in enumerate(filas[2:]) for j in range(TROZOS // 20)]
        T = [t.result() for t in T]
    B = filas[0]["línea"]
    n = TROZOS // 20
    for k, f in enumerate(filas[2:]):
        v = np.array([x for t in T[k * n:(k + 1) * n] for x in t])
        f.update(alcanza=f["línea"] >= B / 2 and f["p línea"] < .01, trozos_B_2_5=float(np.quantile(v, .025)), trozos_B_mediana=float(np.median(v)),
                 por_debajo=bool(f["línea"] < np.quantile(v, .025)))
    V = {(f["tipo"], f["texto"]): f for f in filas}
    ver = [f for f in filas if f["tipo"] == "verso"]
    dif = [f["línea"] - V["verso, cortado como el Voynich", f["texto"]]["línea"] for f in ver]
    for k, x in enumerate((not any(f["alcanza"] for f in ver), not V["manuscritos", "Latín de CREMMA"]["alcanza"], sum(d < .03 for d in dif) >= 5)):
        filas[k].update(prediccion=k + 1, se_cumple=x)
    pog.escribir("prueba_largos_verso.csv", filas)
    for f in filas:
        print({k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in f.items()})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
