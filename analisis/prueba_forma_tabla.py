"""Prueba 68: ¿SALE LA TABLA DE INICIALES DE LA FORMA DE LOS SIGNOS O DE UN ORDEN DE ALFABETO?

La prueba 61 mostró que la tabla de iniciales de líneas seguidas (o → q, q → c, c → o, d → q, y → o...) es propia del
margen. Dos explicaciones sencillas de su origen:
  a. FORMA. El escriba evita empezar una línea con un signo parecido al de la línea anterior (no solo el mismo). Se
     agrupan los signos por familias de forma, definidas a mano antes de mirar el resultado:
       horcas (k, t, p, f) · redondos (o, a, y, d) · curvas abiertas (c, s, e; ch y sh empiezan por ellas) ·
       trazos (i, r, l, n, m) · q («4»), sola;
     y por altura: altos (k, t, p, f, d, l) frente a bajos (el resto).
     Medida: residuo medio de las parejas distintas de la misma familia (o altura) menos el de las demás. Si se evitan
     los parecidos, sale negativo. Nulo: se reparten las etiquetas de familia al azar entre los signos, con los mismos
     tamaños (10 000 veces).
  b. ORDEN DE ALFABETO. El sucesor preferido sería «el siguiente» en un orden fijo de los signos, que se recorre en
     ciclo (o → q → c → o ya es un ciclo). Se busca el orden cíclico de las iniciales frecuentes que más suma de residuos
     da entre vecinos (búsqueda local con 300 arranques al azar) y se compara, con la búsqueda idéntica, con dos nulos:
     100 tablas de parejas barajadas dentro de la página (sin enlace) y 100 copias de la tabla real con los sucesores
     reetiquetados al azar (el mismo enlace, pero sin orden). Solo el segundo dice si hay un orden; el primero solo
     repite que hay enlace. Además: un orden de alfabeto da un sucesor preferido distinto a cada inicial (una
     permutación); se cuenta cuántos sucesores preferidos distintos hay.
Tabla de residuos como en las pruebas 51 y 61 (sin la diagonal; casillas con esperado ≥ 2), con todas las líneas
(Currier A y B) y con cada lengua por separado.

Uso:  python3 -I analisis/prueba_forma_tabla.py <carpeta_proyecto>
"""
import csv
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_sustitutos_comunes as psc  # noqa: E402

pis = psc.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261268
FAMILIA = {**dict.fromkeys("ktpf", "horcas"), **dict.fromkeys("oayd", "redondos"), **dict.fromkeys("cse", "curvas abiertas"),
           **dict.fromkeys("irlnm", "trazos"), "q": "q"}
ALTURA = {g: ("altos" if g in "ktpfdl" else "bajos") for g in FAMILIA}
PERMUTACIONES = 10000
NULOS = 100
ARRANQUES = 300
MIN_FILA = 30


def items(lenguas):
    return [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas if (m.get("L") or "-") in lenguas]


def casillas(R, Ee):
    return {k: v for k, v in R.items() if Ee[k] >= 2 and k[0] in FAMILIA and k[1] in FAMILIA}


def contraste(C, etiqueta):
    misma = [v for (a, b), v in C.items() if etiqueta[a] == etiqueta[b]]
    otra = [v for (a, b), v in C.items() if etiqueta[a] != etiqueta[b]]
    return (statistics.mean(misma) - statistics.mean(otra)) if misma and otra else float("nan"), len(misma)


def prueba_forma(C, etiqueta, rs):
    real, n = contraste(C, etiqueta)
    signos = sorted({x for k in C for x in k})
    valores = [etiqueta[s] for s in signos]
    nul = []
    for _ in range(PERMUTACIONES):
        mezcla = dict(zip(signos, rs.sample(valores, len(valores))))
        v, _ = contraste(C, mezcla)
        if v == v:
            nul.append(v)
    p_bajo = (1 + sum(v <= real for v in nul)) / (1 + len(nul))
    return real, n, statistics.mean(nul), statistics.stdev(nul), p_bajo


def mejor_ciclo(R, signos, rs):
    def valor(orden):
        return sum(R.get((orden[i], orden[(i + 1) % len(orden)]), 0.0) for i in range(len(orden)))
    mejor = (-1e9, None)
    for _ in range(ARRANQUES):
        o = rs.sample(signos, len(signos))
        v = valor(o)
        mejora = True
        while mejora:
            mejora = False
            for i in range(len(o)):
                for j in range(i + 1, len(o)):
                    for cand in (o[:i] + o[i:j + 1][::-1] + o[j + 1:],          # 2-opt
                                 o[:i] + o[i + 1:j + 1] + [o[i]] + o[j + 1:]):   # mover un signo
                        vc = valor(cand)
                        if vc > v + 1e-12:
                            o, v, mejora = cand, vc, True
        if v > mejor[0]:
            mejor = (v, o)
    return mejor


def main():
    rs = random.Random(SEED)
    filas, ciclos = [], []
    for nombre, lenguas in (("Todas las líneas", "AB"), ("Currier A", "A"), ("Currier B", "B")):
        par = pis.parejas(items(lenguas))
        E = psc.esperado(par, rs)
        R, Ee = psc.residuos(par, E)
        C = casillas(R, Ee)
        for rasgo, etiqueta in (("familia de forma", FAMILIA), ("altura", ALTURA)):
            real, n, mu, sd, p = prueba_forma(C, etiqueta, rs)
            filas.append({"grupo": nombre, "rasgo": rasgo, "casillas": len(C), "casillas_mismo_rasgo": n, "diferencia": real,
                          "nulo_media": mu, "nulo_sd": sd, "z": (real - mu) / sd, "p_evitacion": p})
            print(f"68a {nombre:16} {rasgo:16} dif {real:+.2f} (nulo {mu:+.2f}±{sd:.2f}, z {(real - mu) / sd:+.1f}, p {p:.3f}) "
                  f"casillas {len(C)} / mismo rasgo {n}", flush=True)
        # b: orden cíclico entre las iniciales con al menos MIN_FILA parejas como línea de arriba
        fila = {}
        for _, a, b in par:
            fila[a] = fila.get(a, 0) + 1
        signos = sorted(a for a, c in fila.items() if c >= MIN_FILA)
        Rc = {k: v for k, v in R.items() if Ee[k] >= 2}
        v, orden = mejor_ciclo(Rc, signos, rs)
        # nulo 1 (sin enlace): tablas de parejas barajadas dentro de la página
        nul_b = []
        for _ in range(NULOS):
            Rn, En = psc.residuos(psc.barajar(par, rs), E)
            nul_b.append(mejor_ciclo({k: x for k, x in Rn.items() if En[k] >= 2}, signos, rs)[0])
        # nulo 2 (mismo enlace, sin orden): la tabla real con los sucesores reetiquetados al azar entre esos signos;
        # conserva la fuerza de cada fila y cuántos sucesores preferidos distintos hay
        nul_r = []
        for _ in range(NULOS):
            mapa = dict(zip(signos, rs.sample(signos, len(signos))))
            nul_r.append(mejor_ciclo({(a, mapa.get(b, b)): x for (a, b), x in Rc.items()}, signos, rs)[0])
        pref = psc.preferido(R, Ee)
        pref = {a: b for a, b in pref.items() if a in signos}
        en_ciclo = sum(pref.get(orden[i]) == orden[(i + 1) % len(orden)] for i in range(len(orden)))
        fila_c = {"grupo": nombre, "signos": len(signos), "orden": " → ".join(orden + orden[:1]), "suma_residuos": v}
        for cod, nul in (("sin_enlace", nul_b), ("reetiquetado", nul_r)):
            mu, sd = statistics.mean(nul), statistics.stdev(nul)
            fila_c.update({f"nulo_{cod}_media": mu, f"nulo_{cod}_sd": sd, f"z_{cod}": (v - mu) / sd,
                           f"p_{cod}": (1 + sum(x >= v for x in nul)) / (1 + len(nul))})
        fila_c.update({"pasos_que_son_el_preferido": en_ciclo, "sucesores_preferidos_distintos": len(set(pref.values())),
                       "iniciales_con_preferido": len(pref),
                       "preferidos": ", ".join(f"{a}→{b}" for a, b in sorted(pref.items()))})
        ciclos.append(fila_c)
        print(f"68b {nombre:16} ciclo {fila_c['orden']}  suma {v:.1f}  z sin enlace {fila_c['z_sin_enlace']:.1f}  "
              f"z reetiquetado {fila_c['z_reetiquetado']:.1f} (p {fila_c['p_reetiquetado']:.2f})  preferidos en el ciclo {en_ciclo}/{len(orden)}  "
              f"sucesores distintos {fila_c['sucesores_preferidos_distintos']}/{len(pref)}  {fila_c['preferidos']}", flush=True)
    for nom, datos in (("prueba_forma_tabla.csv", filas), ("prueba_forma_tabla_ciclo.csv", ciclos)):
        with (RES / nom).open("w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(datos[0]))
            wr.writeheader()
            wr.writerows(datos)


if __name__ == "__main__":
    main()
    print("FIN")
