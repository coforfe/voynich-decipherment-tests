"""Añadido a la prueba 87, DESPUÉS de ver su resultado: ¿qué podría falsear la señal del verde?

  1. se quita además, por regresión dentro del grupo, lo que predicen la parte pintada y la parte de verde de la página;
  2. cada componente del verde por separado (claridad, a, b, dispersión);
  3. solo unas caras: misma cara de la piel y caras opuestas;
  4. hojas seguidas de distinto pliego (si el tono dependiera de la posición en el libro o de la sesión de fotos, también se
     parecerían), frente a hojas al azar del grupo que no son del mismo pliego;
  5. niveles: parecido medio entre páginas, en desviaciones típicas del parecido de su grupo.
Mismo verde sin pergamino, mismos pliegos y mismo nulo que la prueba 87. Son comprobaciones posteriores, sin corrección.

Uso:  python3 -I analisis/prueba_color_pliegos_adicional.py <carpeta_proyecto>
"""
import csv
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_color_pliegos as m  # noqa: E402

pp, SEED, NULO = m.pp, 20261287, 50000


def main():
    H = pp.hojas()
    G, verdad = pp.grupos_de(H)
    folios, B = m.leer(m.RASGOS.read_text(encoding="utf-8"))
    J, g = m.juegos(folios, B, H)
    P = pp.Pliegos(folios, G, verdad)
    rs = np.random.default_rng([SEED, 11])
    F, filas = m.centrar(B["pergamino"], g), []

    def anota(an, caso, n, valor, nulo="", z="", p=""):
        filas.append({"analisis": an, "caso": caso, "n": n, "valor": valor, "nulo_medio": nulo, "z": z, "p": p})
        print(filas[-1], flush=True)

    def pliego(an, caso, S, modo="media"):
        obs, nul, p = P.p(P.sumas(P.valores(S, modo)), P.real, rs, NULO)
        anota(an, caso, P.parejas, float(obs / P.parejas), float(nul.mean() / P.parejas), float((obs - nul.mean()) / nul.std()), p)

    quitar = lambda X, Z: X - Z @ np.linalg.lstsq(Z, X, rcond=None)[0]   # noqa: E731
    V = m.centrar(B["tono"][:, :4], g)
    extra = m.centrar(B["paleta"][:, [0, 4]], g)
    pliego("verde sin pergamino ni cantidad de pintura", "todos", m.parecido(quitar(V, np.hstack([F, extra]))))
    for k, n in enumerate(("claridad", "a (verde-rojo)", "b (azul-amarillo)", "dispersión")):
        pliego("un solo componente", n, m.parecido(J["verde"][:, [k]]))
    S = m.parecido(J["verde"])
    pos = {f: i for i, f in enumerate(folios)}
    pag = lambda h, cs="rv": [pos[f"{h}{c}"] for c in cs if f"{h}{c}" in pos]   # noqa: E731
    Z = np.full(S.shape, np.nan)                                                  # parecido tipificado dentro del grupo
    for x in sorted(set(g)):
        ii = np.array([i for i, y in enumerate(g) if y == x])
        pares = np.array(list(itertools.combinations(ii, 2)))
        if len(pares) > 2:
            v = S[pares[:, 0], pares[:, 1]]
            Z[np.ix_(ii, ii)] = (S[np.ix_(ii, ii)] - v.mean()) / v.std()
    niv = {"misma hoja": [], "mismo pliego, otra hoja": [], "hojas seguidas, otro pliego": [], "resto del grupo": []}
    cara = {"misma cara": [], "caras opuestas": []}
    por = {}
    for k in P.nombres:
        hs = G[k]
        for h in hs:
            a = pag(h)
            if len(a) == 2:
                niv["misma hoja"].append(Z[a[0], a[1]])
        for a, b in itertools.combinations(sorted(hs), 2):
            v = float(np.mean(Z[np.ix_(pag(a), pag(b))]))
            por.setdefault(k, {})[a, b] = v
            t = "mismo pliego, otra hoja" if (a, b) in verdad else "hojas seguidas, otro pliego" if b - a == 1 else "resto del grupo"
            niv[t].append(v)
            if (a, b) in verdad:
                for n, cc in (("misma cara", ("rv", "vr")), ("caras opuestas", ("rr", "vv"))):
                    w = [Z[pos[f"{a}{x}"], pos[f"{b}{y}"]] for x, y in cc if f"{a}{x}" in pos and f"{b}{y}" in pos]
                    if w:
                        cara[n].append(float(np.mean(w)))
    for an, D in (("nivel de parecido entre páginas", niv), ("caras dentro del pliego", cara)):
        for n, v in D.items():
            v = np.array(v)
            bo = np.array([rs.choice(v, len(v)).mean() for _ in range(4000)])
            filas.append({"analisis": an, "caso": n, "n": len(v), "valor": float(v.mean()), "ic95_inf": float(np.percentile(bo, 2.5)),
                          "ic95_sup": float(np.percentile(bo, 97.5))})
            print(filas[-1])
    # hojas seguidas de otro pliego frente a parejas no conjugadas al azar: se permutan las etiquetas de hoja respetando los pliegos
    obs = np.mean(niv["hojas seguidas, otro pliego"])
    nul = np.zeros(10000)
    for i in range(10000):
        s = []
        for k in P.nombres:
            hs = sorted(G[k])
            pl = [p for p in verdad if p[0] in hs and p[1] in hs]
            otro = [pl[j] for j in rs.permutation(len(pl))]
            mp = {}
            for (a, b), (c, d) in zip(pl, otro):
                mp[a], mp[b] = (c, d) if rs.random() < .5 else (d, c)
            s += [por[k][tuple(sorted((mp[a], mp[b])))] for a, b in por[k] if b - a == 1 and (a, b) not in verdad]
        nul[i] = np.mean(s)
    anota("hojas seguidas de distinto pliego", "pliegos enteros reordenados", len(niv["hojas seguidas, otro pliego"]), float(obs), float(nul.mean()),
          float((obs - nul.mean()) / nul.std()), float(((nul >= obs - 1e-12).sum() + 1) / 10001))
    with (m.RES / "prueba_color_pliegos_adicional.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["analisis", "caso", "n", "valor", "nulo_medio", "z", "p", "ic95_inf", "ic95_sup"])
        w.writeheader()
        w.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
