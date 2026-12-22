"""Prueba 91, análisis AÑADIDO TRAS VER EL RESULTADO: ¿sesiones o piel?

Las dos hojas de un pliego son la misma piel. Si la tinta se igualara por la piel, el parecido estaría sobre todo entre páginas de la misma
cara (pelo o carne). Relaciones entre páginas de un mismo grupo (cuadernillo y mano):
  misma hoja           recto y verso (caras opuestas de la misma piel, misma hoja);
  pliego, misma cara   recto de una hoja y verso de su pareja (se escriben con el pliego extendido por un lado);
  pliego, otra cara    recto con recto y verso con verso;
  enfrentadas          verso de una hoja y recto de la siguiente (seguidas en el libro cosido, casi siempre de pliegos distintos).
Valor: parecido medio menos el medio del grupo. Nulo: se barajan las hojas de cada grupo entre los sitios (20.000); en «misma hoja», los
versos. También, la diferencia entre misma y otra cara, y cada rasgo de la escritura por separado con el nulo de la prueba.
Uso:  python3 -I analisis/prueba_tinta_pliegos_adicional.py <carpeta_proyecto>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else ".", "adicional"]
import csv  # noqa: E402

import prueba_tinta_pliegos as m  # noqa: E402

VECES = 20000


def main():
    H, G, verdad, folios, g, J = m.cargar()
    pos, rs, out = {f: i for i, f in enumerate(folios)}, np.random.default_rng([m.SEED, 20]), []
    hojas = [h for hs in G.values() for h in hs]
    k = {h: i for i, h in enumerate(hojas)}
    grupo = np.concatenate([[i] * len(hs) for i, hs in enumerate(G.values())])
    P = np.tile(np.arange(len(hojas)), (VECES + 1, 1))
    for i in range(len(G)):
        s = np.nonzero(grupo == i)[0]
        P[1:, s] = rs.permuted(np.tile(s, (VECES, 1)), axis=1)
    pares = [p for p in sorted(verdad) if p[0] in k and p[1] in k]
    seg = [(h, h + 1) for h in hojas if h + 1 in k and grupo[k[h]] == grupo[k[h + 1]]]
    rel = {"pliego, misma cara": [(a, "r", b, "v") for a, b in pares] + [(a, "v", b, "r") for a, b in pares],
           "pliego, otra cara": [(a, c, b, c) for a, b in pares for c in "rv"],
           "enfrentadas en el libro": [(a, "v", b, "r") for a, b in seg if (a, b) not in verdad]}
    for n in ("tinta sin pergamino ni signos", "tinta sin pergamino", "claridad sin pergamino"):
        S = m.p87.parecido(J[n])
        T = np.full((len(hojas), 2, len(hojas), 2), np.nan)
        for a in hojas:
            for b in hojas:
                if a != b and grupo[k[a]] == grupo[k[b]]:
                    for i, c in enumerate("rv"):
                        for j, d in enumerate("rv"):
                            if f"{a}{c}" in pos and f"{b}{d}" in pos:
                                T[k[a], i, k[b], j] = S[pos[f"{a}{c}"], pos[f"{b}{d}"]]
        for i in range(len(G)):
            s = np.nonzero(grupo == i)[0]
            T[np.ix_(s, [0, 1], s, [0, 1])] -= np.nanmean(T[np.ix_(s, [0, 1], s, [0, 1])])
        val = {}
        for r, L in rel.items():
            a, c, b, d = (np.array(x) for x in zip(*[(k[a], "rv".index(c), k[b], "rv".index(d)) for a, c, b, d in L]))
            val[r] = np.nanmean(T[P[:, a], c, P[:, b], d], axis=1)
        val["misma cara menos otra cara"] = val["pliego, misma cara"] - val["pliego, otra cara"]
        o, med, z, p, nn = m.p87.recto_verso(folios, J[n], g, rs)
        out.append({"rasgos": n, "relacion": "misma hoja, recto y verso", "parejas": nn, "valor": o - med, "z": z, "p": p})
        for r, v in val.items():
            out.append({"rasgos": n, "relacion": r, "parejas": len(rel.get(r, rel["pliego, misma cara"])), "valor": float(v[0] - v[1:].mean()),
                        "z": float((v[0] - v[1:].mean()) / v[1:].std()), "p": m.p84.p_sup(v[1:], v[0])})
    with m.RASGOS.open(encoding="utf-8") as fh:
        R = list(csv.DictReader(fh))
    perg = m.p87.centrar(m.p87.leer(m.p87.RASGOS.read_text(encoding="utf-8"))[1]["pergamino"], g)
    sig = m.p87.centrar(m.signos_pagina(folios), g)
    F = np.hstack([perg, sig])
    PL = m.pp.Pliegos(folios, G, verdad)
    for c in m.TINTA + m.TRAZO:
        X = m.p87.centrar(np.array([[float(f[c]) if f[c] else np.nan] for f in R]), g)
        X = X - F @ np.linalg.lstsq(F, X, rcond=None)[0]
        obs, nul, p = PL.p(PL.sumas(PL.valores(m.p87.parecido(X), "media")), PL.real, rs, VECES)
        out.append({"rasgos": c, "relacion": "un solo rasgo, por pliegos", "parejas": 23, "valor": float((obs - nul.mean()) / 23), "z": float((obs - nul.mean()) / nul.std()), "p": p})
    for f in out:
        print({a: (round(b, 4) if isinstance(b, float) else b) for a, b in f.items()})
    m.p84.escribir("prueba_tinta_pliegos_adicional.csv", out)


if __name__ == "__main__":
    main()
