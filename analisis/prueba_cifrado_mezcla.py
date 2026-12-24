"""Prueba 136: ¿HASTA DÓNDE LLEGA LA MEJOR MEZCLA DE CIFRADO Y RELLENO COPIADO? (PREDICCIÓN SELLADA)

En la 130 el relleno copiaba con los mandos del escriba de la 110, fijos, y la mezcla llegaba a 18,5 de 32 rasgos. Aquí se ajustan a la vez el cifrado, el relleno y cuánto hay de cada uno:
  cifrado   una pieza por letra según su sitio en la palabra (principio, medio, final), como en la 130. Mandos: quitar o no las vocales de dentro, largo máximo en letras, signo nulo delante;
  relleno   el escriba corregido de la 131, con todos sus gestos (también el oído y los bordes de la línea), pero solo copia: no inventa palabras;
  parte     de turnos en que copia, entre 0,3 y 0,9: al menos una de cada diez palabras lleva mensaje.
Las palabras con mensaje nunca se tocan. Búsqueda con cuatro textos sobre los 37 rasgos de la 131 (busqueda_rasgos.py). Reservados: ocho de la 110 y seis de la línea.
Comprobación con cinco textos nuevos, cinco veces cada uno, al lado de: la misma mezcla solo con el relleno, sin él, y el escriba sin mensaje de la 131. Lectura con la clave, como en la 130.

Uso:  python3 -I analisis/prueba_cifrado_mezcla.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import busqueda_rasgos as br  # noqa: E402
import prueba_cifrado_relleno as p130  # noqa: E402

p131, p125, td, er = br.p131, p130.p125, br.td, br.er
SEED, NOMBRE, N, PROCESOS = 20261336, "prueba_cifrado_mezcla", 10000, 8
FIJOS = {"p_unigrama": .7, "alfa": 51, "raras": 8}
RANGOS = {**{k: v for k, v in p131.RANGOS.items() if k not in ("p_copia", "p_unigrama", "alfa")}, "relleno": (.3, .9), "corta": (3, 12), "nula": (0, .5), "vocales": (0, 1)}
ENTEROS = set(p131.ENTEROS) | {"corta", "vocales"}
CIFRADO = ("relleno", "corta", "nula", "vocales")
_K = {}


def limpio(c):
    return {**{k: (int(round(c[k])) if k in ENTEROS else round(c[k], 3)) for k in RANGOS}, **FIJOS}


def azar(rs):
    base = {**er.D110["elegido"], "oido": .3, "deriva": .3, "q1": .15, "q2": .2, "e1": .5, "e2": 0, "relleno": .75, "corta": 6, "nula": .1, "vocales": 0}
    v = {k: rs.uniform(*r) for k, r in RANGOS.items()}
    return limpio({**{k: min(RANGOS[k][1], max(RANGOS[k][0], base[k])) for k in RANGOS}, **{k: v[k] for k in p131.SUYOS + CIFRADO + ("p_retoque", "p_mut", "habito", "ventana", "tope", "mitades")}})


def vecina(c, cuantos, rs):
    n = dict(c)
    for k in rs.sample(list(RANGOS), cuantos):
        lo, hi = RANGOS[k]
        n[k] = 1 - c[k] if k == "vocales" else min(hi, max(lo, c[k] + rs.gauss(0, .15) * (hi - lo)))
    return limpio(n)


def clase():
    if "c" in _K:
        return _K["c"]
    base = p131.clase()

    class Mezcla(base):
        def __init__(self, rs, letras, cola=(), relleno=0.0, **kw):
            super().__init__(rs, letras, **{**kw, "p_copia": 1.0})
            self.cola, self.marcas, self.toca, self.abrev, self.relleno = iter(cola), [], None, self.p_abrev, relleno

        def otra(self):
            self.toca = None
            if self.todas and self.rs.random() < self.relleno:
                return super().otra()
            self.toca = next(self.cola)
            return self.toca[1]

        def poner(self, w):
            if self.toca is None:
                super().poner(w)
            else:
                k, self.toca = self.toca[0], None
                self.apuntar(w)
                self.marcas[-1] = k

        def apuntar(self, w):
            self.marcas.append(None)
            super().apuntar(w)

        def cerrar(self):
            self.p_abrev = 0.0 if self.marcas and self.marcas[-1] is not None else self.abrev
            super().cerrar()
    _K["c"] = Mezcla
    return Mezcla


def bordes(its, marcas, m, sem):
    """Los bordes de la 131, solo en palabras de relleno."""
    i, out = 0, []
    falso = [(pg, list(L)) for pg, L in its]
    nuevo = p131.bordes(falso, m, sem)
    for (pg, L), (_, M) in zip(its, nuevo):
        k = marcas[i:i + len(L)]
        i += len(L)
        out.append((pg, [y if z is None else x for x, y, z in zip(L, M, k)]))
    return out


def generar(m, nom, sem):
    E, c = td.esc.entorno(), clase()
    f, rs, ws = p130.cifra(nom, m), random.Random(sem), p130.llano(nom)
    nulas = [td.eva(x) for x in random.Random(f"{SEED} {nom}").sample(p125.fondo()["piezas"][0][:20], 3)]
    ini = rs.randrange(max(1, len(ws) - N - 400))
    cola = ((i, (rs.choice(nulas) if rs.random() < m["nula"] else "") + f(ws[i % len(ws)])) for i in range(ini, ini + 10 ** 6))
    E["pai"].h3.rs = random.Random(sem + 3)
    x = c(random.Random(sem + 1), "e", cola=cola, **{**E["base36"], **{k: v for k, v in m.items() if k not in ("q1", "q2", "e1", "e2", "raras", "corta", "nula", "vocales")}})
    its = td.esc.pgc.con_parrafos(E["ec"].items_de(x.escribir(N + 300), N), E["largos"], random.Random(sem + 2))
    n = sum(len(L) for _, L in its)
    assert [w for _, L in its for w in L] == x.todas[:n], "las marcas no van con las palabras"
    return bordes(its, x.marcas[:n], m, sem + 4), x.marcas[:n], f, nulas


def criba(a):
    j, m, i, fase = a
    return j, br.rapida(generar(m, p125.CAL[i % 4], SEED + 100000 * fase + 20 * i)[0])


def medir(a):
    j, m, i, fase = a
    sem = SEED + 100000 * fase + 20 * i
    return j, br.completa(generar(m, p125.CAL[i % 4], sem)[0], sem, False)


def leer(m, nom, its, marcas, f, nulas):
    p130.CIFRADOS["mezcla"] = m
    return p130.lectura(nom, "mezcla", its, marcas, f, nulas)


def calibrar():
    rs, d131 = random.Random(SEED), td.json.loads(td.rutas(p131.NOMBRE)[0].read_text(encoding="utf-8"))
    B = d131["bandas"]
    with ProcessPoolExecutor(PROCESOS) as ex:
        R = br.buscar(ex, criba, medir, lambda: azar(rs), lambda c, k: vecina(c, k, rs), B, td.PILOTO)
    d, n32, n37, mejor, x = R[-1][0]
    fa = br.fallos(x, B)
    L = [leer(mejor, n, *generar(mejor, n, SEED + 7 * i)) for i, n in enumerate(p125.CAL)]
    L = {k: statistics.mean(l[k] for l in L) for k in L[0]}
    print("elegido", round(d, 2), n32, n37, mejor, "\nfallos", fa, "\nlectura", L)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", br.filas(R))
    td.registrar(136, NOMBRE, __file__, bandas=B, corte=d131["corte"], elegido=mejor, calibracion={"distancia": d, "dentro_de_32": n32, "dentro_de_37": n37, "fallos": fa, "lectura": L}, busqueda_sha256=td.pog.sha(br.__file__), script_130_sha256=td.pog.sha(p130.__file__),
                 script_131_sha256=td.pog.sha(p131.__file__), lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = "Prueba 130: 18,5 de 32 el cifrado abreviado con un 80 % de relleno y 16,9 el completo. Prueba 131: 25,8 el escriba sin mensaje. De esta mezcla solo se han visto, con los textos de calibrar, los 37 rasgos que se ajustan y la lectura."
REGLA = "Imita al Voynich si la media de rasgos dentro llega al corte en los 32 (30), en los ocho de la 110 (7) y en los seis de la línea (6). Se puede leer con la clave si recupera y acierta llegan a 0,5."
PREDICCION = ["Ajustar todo a la vez mejora la mezcla de la 130: más de 18,5 de los 32 rasgos.", "Se queda por debajo del escriba sin mensaje de la 131 (25,8), medido aquí con los mismos textos nuevos que allí.", "No llega a la vez a los dos cortes de los reservados."]


def tarea(a):
    s, m, i = a
    if s == "escriba de la 131":
        sem = p131.SEED + 100000 * 9 + 20 * i
        x = br.completa(p131.generar(m, p131.NUEVOS[i % len(p131.NUEVOS)], sem), sem, True)
        return {"sistema": s, "texto": p131.NUEVOS[i % len(p131.NUEVOS)][0], "semilla": sem, "parte_con_mensaje": 0.0, "recupera": "", "acierta": "", **x}
    sem, nom = SEED + 900000 + 20 * i, p125.NUEVOS[i % 5]
    its, ma, f, nu = generar(m, nom, sem)
    return {"sistema": s, "texto": nom, "semilla": sem, **leer(m, nom, its, ma, f, nu), **br.completa(its, sem, True)}


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    for k, mod in (("busqueda", br), ("script_130", p130), ("script_131", p131)):
        assert td.pog.sha(mod.__file__) == d[f"{k}_sha256"], "cambió un módulo"
    B, m, k = d["bandas"], d["elegido"], d["corte"]
    e131 = td.json.loads(td.rutas(p131.NOMBRE)[0].read_text(encoding="utf-8"))["elegido"]
    S = {"mezcla": (m, 25), "la mezcla sin relleno": ({**m, "relleno": 0.0}, 10), "solo el relleno": ({**m, "relleno": .98}, 10), "escriba de la 131": (e131, 24)}
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(tarea, [(s, x, i) for s, (x, n) in S.items() for i in range(n)], chunksize=2))
    for f in F:
        f.update({f"dentro, {n}": br.p105.cuenta(f, B, r) for n, r in br.GRUPOS.items()})
    R, T = [], []
    for s in S:
        g = [f for f in F if f["sistema"] == s]
        R.append({"sistema": s, "ejecuciones": len(g), **{f"dentro, {n}": statistics.mean(f[f"dentro, {n}"] for f in g) for n in br.GRUPOS}, "máximo de 32": max(f["dentro, 32"] for f in g),
                  **{q: statistics.mean(f[q] for f in g) if g[0][q] != "" else "" for q in ("parte_con_mensaje", "recupera", "acierta")}})
        T += [{"sistema": s, "rasgo": r, "grupo": next((n for n in ("32", "8", "6") if r in br.GRUPOS[n]), "ajustados"), "banda_inferior": B[r][0], "banda_superior": B[r][1], "media": statistics.mean(f[r] for f in g), "dentro": sum(B[r][0] <= f[r] <= B[r][1] for f in g), "ejecuciones": len(g)} for r in B]
    a, v = R[0], R[3]
    for i, x in enumerate((a["dentro, 32"] > 18.5, a["dentro, 32"] < v["dentro, 32"], a["dentro, 8"] < k["8"] or a["dentro, 6"] < k["6"])):
        R[i].update(prediccion=i + 1, se_cumple=bool(x))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.pog.escribir(f"{NOMBRE}_rasgos.csv", T)
    td.mostrar(R)
    print("cortes", k, "fuera de la mezcla:", {t["rasgo"]: (round(t["media"], 3), [round(t["banda_inferior"], 3), round(t["banda_superior"], 3)]) for t in T if t["sistema"] == "mezcla" and not t["banda_inferior"] <= t["media"] <= t["banda_superior"]})


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
