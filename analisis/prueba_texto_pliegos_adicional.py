"""Prueba 84, ANÁLISIS AÑADIDO TRAS VER LOS DATOS: ¿qué podría falsear la señal de pliego, y cómo es de grande?

La señal de pliego de la prueba 84 salió muy clara. Aquí se comprueba, con el mismo código y la misma representación:
  1. longitud: además de la distancia se descuentan la suma y la diferencia de los logaritmos de palabras de las dos hojas;
  2. sección: los grupos se separan también por el tipo de dibujo ($I);
  3. transliteración: la misma prueba con Takahashi (IT2a) y Claston (GC2a), con las atribuciones de página de ZL3b;
  4. submuestra: 120 palabras al azar por hoja (media de 20 sorteos), para que todas midan lo mismo;
  5. tamaño: parecido medio entre páginas tipificadas por grupo: misma hoja, mismo pliego (otra hoja), hojas seguidas de
     distinto pliego y resto; intervalos del 95 % remuestreando pliegos;
  6. orden (medida B) con las comprobaciones 1 a 3.

Uso:  python3 -I analisis/prueba_texto_pliegos_adicional.py <carpeta_proyecto>
"""
import collections
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_texto_pliegos as p84  # noqa: E402
import prueba_transliteraciones as ptr  # noqa: E402

SEED = 20261284 + 500
ZL = p84.pis.pcl.todas
VECES = p84.VECES


def probar(H, etiqueta, rng, largo=False, textos=None):
    D, E = p84.Diseno(H), p84.Espacio(H)
    txt = [h["caras"]["r"] + h["caras"]["v"] for h in H]
    conj = D.reales()
    muestras = [txt] if not textos else [[list(rng.choice(t, min(len(t), textos), replace=False)) for t in txt] for _ in range(20)]
    M = [E.mat(t, "ambas") for t in muestras]
    R = np.mean([D.tipificar(m, set(conj))[1] for m in M], axis=0)
    Z = np.mean([D.tipificar(m, set())[0] for m in M], axis=0)
    if largo:
        n = np.log([len(t) for t in txt])
        cj = set(conj)
        ii = [(p, k) for k, pp in D.pares.items() for p in pp]
        X = lambda a, b: np.stack([n[a] + n[b], np.abs(n[a] - n[b])], -1)   # noqa: E731
        for T, libres in ((R, [x for x in ii if x[0] not in cj]), (Z, ii)):
            xs, ys = [], []
            for k in D.pares:
                pp = [p for p, kk in libres if kk == k]
                if len(pp) < 3:
                    continue
                a, b = np.array(pp).T
                x, y = X(a, b), T[a, b]
                xs.append(x - x.mean(0))
                ys.append(y - y.mean())
            c = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)[0]
            a, b = np.meshgrid(np.arange(len(n)), np.arange(len(n)), indexing="ij")
            T -= X(a, b) @ c
    a, b = np.array(conj).T
    Na, Nb = D.emparejamientos(VECES, rng)
    nul, v = R[Na, Nb].mean(1), float(R[a, b].mean())
    out = [("A: pliego", v, nul, len(conj))]
    seg, O = np.array(D.seguidas()), D.ordenes(VECES, rng)
    out.append(("B: hojas seguidas no conjugadas", float(Z[seg[:, 0], seg[:, 1]].mean()), Z[O[:, seg[:, 0]], O[:, seg[:, 1]]].mean(1), len(seg)))
    filas = []
    for med, v, nul, n in out:
        filas.append({"comprobacion": etiqueta, "medida": med, "parejas": n, "valor": v, "nulo_medio": float(nul.mean()),
                      "z": (v - float(nul.mean())) / float(nul.std()), "p_una_cola": p84.p_sup(nul, v)})
        f = filas[-1]
        print(f"{etiqueta:34} {med:32} n={n:3} {v:+.3f} (azar {f['nulo_medio']:+.3f}) z={f['z']:+.2f} p={f['p_una_cola']:.5f}", flush=True)
    return filas


def con_seccion(H):
    """La misma lista, con el tipo de dibujo dominante añadido al código de escriba (separa los grupos)."""
    tipo = collections.defaultdict(collections.Counter)
    for m, L in ZL:
        r = re.match(r"f(\d+)[rv]", m["folio"])
        if r:
            tipo[int(r.group(1))][m.get("I", "?")] += len(L)
    return [{**h, "h": h["h"] + "-" + tipo[h["n"]].most_common(1)[0][0]} for h in H]


def niveles(H, rng):
    D, E = p84.Diseno(H), p84.Espacio(H)
    pag = [(i, c, h["caras"][c]) for i, h in enumerate(H) for c in "rv" if len(h["caras"][c]) >= p84.MIN_PAL]
    M = E.mat([t for *_, t in pag], "ambas")
    S = M @ M.T
    conj = {p for pl in D.pliegos.values() for p in pl}
    seg = set(D.seguidas())
    datos = collections.defaultdict(list)            # nivel -> [(unidad para remuestrear, valor)]
    for k, ii in D.grupos.items():
        idx = [x for x, (i, *_) in enumerate(pag) if i in set(ii)]
        pp = [(x, y) for a, x in enumerate(idx) for y in idx[a + 1:]]
        v = np.array([S[x, y] for x, y in pp])
        v = (v - v.mean()) / v.std()
        for (x, y), z in zip(pp, v):
            i, j = pag[x][0], pag[y][0]
            par = (min(i, j), max(i, j))
            nivel = "misma hoja" if i == j else "mismo pliego, otra hoja" if par in conj else \
                "hojas seguidas, otro pliego" if par in seg else "resto del grupo"
            datos[nivel].append(((k[0], H[i]["b"]), float(z)))
    filas = []
    for nivel in ("misma hoja", "mismo pliego, otra hoja", "hojas seguidas, otro pliego", "resto del grupo"):
        g = collections.defaultdict(list)
        for u, z in datos[nivel]:
            g[u].append(z)
        us = sorted(g)
        su, n = np.array([sum(g[u]) for u in us]), np.array([len(g[u]) for u in us])
        q = rng.integers(0, len(us), size=(5000, len(us)))
        bo = np.sort(su[q].sum(1) / n[q].sum(1))
        filas.append({"comprobacion": "parecido entre páginas", "medida": nivel, "parejas": int(n.sum()), "valor": float(su.sum() / n.sum()),
                      "ic95_inf": float(bo[125]), "ic95_sup": float(bo[4874])})
        print(f"{nivel:30} {filas[-1]['valor']:+.3f} [{bo[125]:+.3f}, {bo[4874]:+.3f}] n={n.sum()}")
    return filas


if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    H = p84.cargar()
    filas = probar(H, "original", rng) + probar(H, "longitud de las hojas", rng, largo=True)
    filas += probar(con_seccion(H), "separando por sección", rng) + probar(H, "120 palabras por hoja", rng, textos=120)
    metas = {m["folio"]: m for m, _ in ZL}
    for nombre in ("Takahashi IT2a (EVA)", "Claston GC2a (v101)"):
        limpiar = ptr.h3.limpiar_eva if "EVA" in nombre else ptr.limpiar_general
        p84.pis.pcl.todas = [({**metas[m["folio"]]}, L) for m, L in ptr.lineas_con_meta(ptr.FICHEROS[nombre], limpiar) if m["folio"] in metas]
        filas += probar(p84.cargar(), nombre, rng)
    p84.pis.pcl.todas = ZL
    filas += niveles(H, rng)
    p84.escribir("prueba_texto_pliegos_adicional.csv", filas)
    print("FIN")
