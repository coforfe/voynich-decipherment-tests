"""Prueba 143: EL TECHO. ¿VE UN PREDICTOR SIN TEORÍA ALGO QUE NUESTRO MODELO NO RECOGE? (PREDICCIÓN SELLADA)

Quinto paso del replanteo. El modelo de capas (capas.py) solo puede ver lo que hemos pensado ponerle. Para saber si se nos escapa algo se le enfrenta un predictor que no sabe nada de
palabras, copias ni retoques: lee el texto signo a signo y apuesta por el siguiente mirando los signos de antes (de ninguno a ocho, cruzando palabras y líneas), con lo que ha contado en
los demás pliegos y lo que va contando en la página que lee. Cada largo de contexto pesa lo que ha ido acertando, y las dos cuentas (el libro y la página) se mezclan según cuál acierta
más: es el esquema de los compresores de texto. Sabe lo mismo que el modelo de capas
(el sitio de cada palabra en la línea y en el párrafo) y se le cobra lo mismo: los bits de cada palabra en pliegos que no ha visto.

  HUECO   bits por palabra del modelo de capas entero menos bits por palabra del predictor sin teoría. Si es positivo, el predictor ve algo que el modelo no recoge.
  CRUCE   lo que gana el predictor sin teoría por mirar más allá de la palabra que está escribiendo: sus bits cuando solo ve los signos de esa palabra, menos sus bits cuando ve también
          los de las palabras de antes. Se da al lado y no decide nada: en la calibración no separa los textos con mensaje de los que no lo tienen (un texto cifrado entero da entre
          −0,13 y 0,14; los escribas sin mensaje, entre −0,12 y 0,17), porque ocho signos no alcanzan para reconocer la palabra anterior.
Se mide en los controles de la prueba 139 (escribas, relleno solo, galimatías, lengua llana, manuscritos y cifrado completo con todas las palabras con mensaje) y en los tres bloques del
Voynich, donde además se reparte por el sitio de la palabra en la línea y por si la palabra está o no en los otros pliegos.

Regla: al Voynich SE LE ESCAPA ALGO si su hueco es mayor que el mayor hueco de los textos de control de su formato.

Uso:  python3 -I analisis/prueba_techo_sin_teoria.py <carpeta_proyecto> calibrar|comprobar
"""
import csv
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas  # noqa: E402
import capas_controles as cc  # noqa: E402
import prueba_vara_controles as pv  # noqa: E402

td = cc.td
SEED, NOMBRE, PROCESOS, ORDEN, CUOTA = 20261343, "prueba_techo_sin_teoria", 6, 8, 0.005
P139 = td.RES / "prueba_vara_controles.csv"
SITIOS = ["primera de la línea", "segunda", "del medio", "última de la línea"]


def _cubo(n, t):
    return (0 if n == 1 else 1 if n == 2 else 2 if n <= 4 else 3 if n <= 8 else 4 if n <= 16 else 5 if n <= 32 else 6) * 4 + (0 if t == 1 else 1 if t == 2 else 2 if t <= 4 else 3)


def _paso(G, W, h, s, p, dentro, apuntar=True):
    """Apuesta por el signo s con los contextos de 0 a ORDEN signos y luego lo apunta. Cada largo de contexto pesa lo que ha ido acertando: se lleva la cuenta por largo, por cuántas veces
    se ha visto el contexto y por si el contexto cabe en la palabra que se escribe (dentro: signos que lleva la palabra, con su marca) o se sale de ella."""
    for k in range(min(ORDEN, len(h)) + 1):                  # nunca más signos de los que hay: si no, el mismo contexto se usaría dos veces y vería la respuesta
        c = bytes(h[len(h) - k:]) if k else b""
        e = G.get(c)
        if e is None:
            if apuntar:
                G[c] = [1, 1, {s: 1}]
            continue
        n, d = e[0], e[2]
        x = d.get(s, 0)
        v = W[k][_cubo(n, e[1]) + (28 if k > dentro else 0)]
        lam = v[0] / v[1]
        f = x / n
        q = lam * f + (1 - lam) * p
        v[0] += lam * f / q
        v[1] += 1
        p = q
        if apuntar:
            e[0] = n + 1
            if x:
                d[s] = x + 1
            else:
                d[s] = 1
                e[1] += 1
    return p


def _pesos():
    return [[[1.0, 2.0] for _ in range(56)] for _ in range(ORDEN + 1)]


def sin_teoria(T, cruza=True):
    """Bits de cada palabra con el predictor sin teoría, cada pliegue leído sin haberlo contado. cruza=False: solo ve los signos de la palabra que escribe (y su sitio)."""
    s2 = {x: i for i, x in enumerate(T.signos)}
    FIN, MARCA, PAG = T.A, T.A + 1, T.A + 13
    assert PAG < 256
    sec = [[s2[x] for x in t] + [FIN] for t in T.tipos]
    marca = (MARCA + T.slot).tolist()
    w, pg, base = T.w.tolist(), T.pg.tolist(), 1.0 / (T.A + 1)
    bits = np.zeros(T.n)
    for k in range(T.K):
        G, WG, WL = {}, _pesos(), _pesos()
        for prueba in (False, True):
            h, L, peso, antes = bytearray(), {}, [.5, .5], -1
            for i in range(T.n):
                if (T.fold[i] == k) != prueba:
                    continue
                if pg[i] != antes:
                    h, L, antes = bytearray([PAG]), {}, pg[i]
                if not cruza:
                    del h[:]
                h.append(marca[i])
                b = 0.0
                for j, s in enumerate(sec[w[i]]):
                    p1, p2 = _paso(G, WG, h, s, base, j + 1), _paso(L, WL, h, s, base, j + 1)
                    p = peso[0] * p1 + peso[1] * p2
                    b -= math.log2(p)
                    peso[0] = CUOTA + (1 - 2 * CUOTA) * peso[0] * p1 / p
                    peso[1] = 1 - peso[0]
                    h.append(s)
                if prueba:
                    bits[i] = b
                del h[:-ORDEN]
    return bits


def control(a):
    caso, blo = a
    cc.p130.N = cc.p131.N = cc.N
    T, _ = cc.preparar(caso, blo, identidad=False)
    return {**cc.ficha(caso, blo), "palabras": T.n, "bits_sin_teoria": float(sin_teoria(T).mean()), "bits_sin_teoria_palabra": float(sin_teoria(T, False).mean())}


def casos():
    return [c for c in pv.casos("comprobar") if cc.familia(c) != "mezcla" or (c[2] == "completo" and c[3] == 1.0)]


def calibrar():
    capa = {(f["formato"], f["familia"], f["texto"], f["cifrado"], f["mensaje_pedido"], f["semilla"]): f for f in csv.DictReader(P139.open(encoding="utf-8"))}
    A = [(c, blo) for blo in capas.BLOQUES for c in casos()]
    if td.PILOTO:
        A = A[::12]
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(control, A))
    for f in F:
        g = capa[tuple(str(f[k]) for k in ("formato", "familia", "texto", "cifrado", "mensaje_pedido", "semilla"))]
        f.update(bits_capas=float(g["bits, + asunto"]), bits_escritura=float(g["bits, + forma de la anterior"]))
        f["hueco"], f["cruce"] = f["bits_capas"] - f["bits_sin_teoria"], f["bits_sin_teoria_palabra"] - f["bits_sin_teoria"]
    td.mostrar(F)
    mayor = {blo: max(f["hueco"] for f in F if f["formato"] == blo) for blo in capas.BLOQUES}
    rango = lambda x, blo: {k: [min(f[x] for f in F if f["formato"] == blo and f["familia"] == k), max(f[x] for f in F if f["formato"] == blo and f["familia"] == k)] for k in dict.fromkeys(f["familia"] for f in F)}   # noqa: E731
    fam, cru = {blo: rango("hueco", blo) for blo in capas.BLOQUES}, {blo: rango("cruce", blo) for blo in capas.BLOQUES}
    menor = {blo: min(f["cruce"] for f in F if f["formato"] == blo and f["familia"] in ("llano", "manuscritos", "mezcla")) for blo in capas.BLOQUES}
    print(mayor, fam, cru, menor)
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    if td.PILOTO or "--sin-sellar" in sys.argv:
        return
    td.registrar(143, NOMBRE, __file__, capas_sha256=td.pog.sha(capas.__file__), controles_sha256=td.pog.sha(cc.__file__), script_139_sha256=td.pog.sha(pv.__file__), controles_139_sha256=td.pog.sha(P139),
                 mayor_hueco=mayor, hueco_por_familia=fam, cruce_por_familia=cru, menor_cruce_con_mensaje=menor, lo_ya_visto=VISTO, regla=__doc__.split("Regla: ")[1].split("\n\nUso")[0], prediccion=PREDICCION)


VISTO = ("Los controles con el predictor sin teoría (en la calibración se corrigió un fallo que le dejaba ver la respuesta al principio de cada página y se le dejó pesar aparte los contextos que se salen de la palabra) y, del Voynich, "
         "lo que da el modelo de capas (pruebas 140 a 142). El predictor sin teoría no se ha pasado nunca por el Voynich.")
PREDICCION = ["Al Voynich no se le escapa nada: en ninguno de los tres bloques el hueco supera al mayor hueco de los textos de control de su formato.",
              "En los tres bloques el hueco del Voynich es mayor que el de todos los escribas sin mensaje de su formato: sus palabras tienen más regla por dentro de la que recoge nuestro modelo."]


def voynich(blo):
    its, pl = capas.bloque(blo, td.pcl.todas)
    T = capas.Texto(its, pl, capas.PLIEGUES[blo], td.signos)
    b, s, sp = T.ajustar()["bits"][7], sin_teoria(T), sin_teoria(T, False)
    m, lo, hi = capas.intervalo(b - s, T.pg, np.random.default_rng(SEED))
    c, clo, chi = capas.intervalo(sp - s, T.pg, np.random.default_rng(SEED))
    f = {"bloque": blo, "palabras": T.n, "bits_capas": float(b.mean()), "bits_sin_teoria": float(s.mean()), "bits_sin_teoria_palabra": float(sp.mean()), "hueco": m, "hueco_inf": lo, "hueco_sup": hi, "cruce": c, "cruce_inf": clo, "cruce_sup": chi}
    veces = np.zeros((T.K, T.V))
    np.add.at(veces, (T.fold, T.w), 1)
    fuera = (veces.sum(0)[T.w] - veces[T.fold, T.w]) > 0                # la palabra está en algún otro pliegue
    D = []
    for nom, m_ in [(n, T.pc == j) for j, n in enumerate(SITIOS)] + [("primera línea del párrafo", T.pl == 0), ("otras líneas", T.pl != 0), ("palabra que está en otros pliegos", fuera), ("palabra que no está en otros pliegos", ~fuera)]:
        D.append({"bloque": blo, "palabras_de": nom, "cuantas": int(m_.sum()), "bits_capas": float(b[m_].mean()), "bits_sin_teoria": float(s[m_].mean()), "hueco": float((b - s)[m_].mean()), "parte_del_hueco": float((b - s)[m_].sum() / (b - s).sum()),
                  "cruce": float((sp - s)[m_].mean())})
    return f, D


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(capas.__file__) == d["capas_sha256"] and td.pog.sha(cc.__file__) == d["controles_sha256"] and td.pog.sha(P139) == d["controles_139_sha256"], "cambió un módulo"
    with ProcessPoolExecutor(3) as ex:
        X = list(ex.map(voynich, list(capas.BLOQUES)))
    F, D = [f for f, _ in X], [x for _, g in X for x in g]
    for f in F:
        e, c = d["hueco_por_familia"][f["bloque"]]["escriba"], d["cruce_por_familia"][f["bloque"]]
        f.update(mayor_hueco_controles=d["mayor_hueco"][f["bloque"]], hueco_escribas_min=e[0], hueco_escribas_max=e[1], se_le_escapa_algo=bool(f["hueco"] > d["mayor_hueco"][f["bloque"]]), hueco_mayor_que_los_escribas=bool(f["hueco"] > e[1]),
                 cruce_escribas_min=c["escriba"][0], cruce_escribas_max=c["escriba"][1], cruce_mensaje_entero_min=c["mezcla"][0], cruce_mensaje_entero_max=c["mezcla"][1])
    cumple = [not any(f["se_le_escapa_algo"] for f in F), all(f["hueco_mayor_que_los_escribas"] for f in F)]
    res = [{"prediccion": i + 1, "texto": p, "se_cumple": bool(c)} for i, (p, c) in enumerate(zip(d["prediccion"], cumple))]
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_donde.csv", D)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", res)
    td.mostrar(F), td.mostrar(D), td.mostrar(res)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
