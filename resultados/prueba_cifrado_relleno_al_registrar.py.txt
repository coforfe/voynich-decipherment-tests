"""Prueba 130: ¿CUÁNTO RELLENO COPIADO NECESITA UN CIFRADO PARA PARECERSE AL VOYNICH, Y SE PODRÍA LEER AÚN? (PREDICCIÓN SELLADA)

En la 125 el mejor cifrado que respeta las palabras acierta 11,8 de 32 rasgos y un escriba sin mensaje 25,1. Aquí se mezclan: quien escribe pone, una tras otra, las palabras de un texto real cifradas, y
entre ellas RELLENO, palabras que copia y retoca de lo que tiene a la vista, como el escriba de la 110 y con sus mismos mandos. Las palabras con mensaje nunca se tocan: los gestos del margen, partir
palabras y abreviar solo se aplican al relleno.
  relleno   parte de los turnos en que copia: 0, 25, 50, 65, 80, 90 y 100 %. Se anota qué palabras escritas llevan mensaje;
  cifrado   abreviado (el elegido en la 125: tres letras como mucho, sin vocales de dentro, a veces con un signo nulo delante) o completo (el mismo, con todas las letras y sin nulos).
Parecido: rasgos dentro de las bandas del Voynich, de los 32 de la 105, los ocho de la 110 y los ocho de la línea (examen_rasgos.py).
Lectura: un lector que tiene la clave y un diccionario con todas las palabras del texto, pero al que nadie ha dicho cuáles son relleno, da por buena toda palabra que sea la cifra de alguna del diccionario.
  RECUPERA  parte de las palabras del mensaje que lee bien;      ACIERTA   parte de lo que lee que es mensaje bien leído.
  Se puede leer si las dos llegan a la mitad.
Con cuatro textos se elige, para cada cifrado, el relleno que más rasgos de los 32 acierta. Se comprueba con otros cinco textos.

Uso:  python3 -I analisis/prueba_cifrado_relleno.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import json
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_cifrado_palabras as p125  # noqa: E402

er, td, eh = p125.er, p125.td, p125.td.eh
SEED, NOMBRE, N, PROCESOS = 20261330, "prueba_cifrado_relleno", 10000, 8
RELLENO = [0.0, 0.25, 0.5, 0.65, 0.8, 0.9, 1.0]
D125 = json.loads((td.RES / "prueba_cifrado_palabras_prediccion.json").read_text(encoding="utf-8"))
CIFRADOS = {"abreviado": D125["elegido"], "completo": {**D125["elegido"], "vocales": 0, "corta": 40, "nula": 0.0}}
B, CORTE = D125["bandas"], D125["corte"]
G = {"32": er.R32, "8": er.R8, "línea": er.RESERVADOS}
_K = {}


def llano(nom):
    """Todas las palabras del texto, seguidas (hasta 25.000)."""
    if nom not in _K:
        _K[nom] = [w for p in p125.p115.parrafos(nom) for w in p]
    return _K[nom]


def cifra(nom, m):
    """Función que cifra una palabra: tres tablas (principio, medio, final), la letra más usada con la pieza más usada, como en la 125."""
    C = p125.fondo()
    orden = [x for x, _ in collections.Counter(x for w in llano(nom) for x in w).most_common()]
    T = []
    for j in (0, 1, 2):
        P = list(C["piezas"][j][:len(orden)])
        assert len(P) == len(orden)
        T.append(dict(zip(orden, P)))

    def f(w):
        if m["vocales"] and len(w) > 2:
            w = w[0] + "".join(x for x in w[1:-1] if x not in "aeiou") + w[-1]
        w = w[:m["corta"]]
        return "".join(T[0 if k == 0 else 2 if k == len(w) - 1 else 1][x] for k, x in enumerate(w))
    return f


def clase():
    if "c" in _K:
        return _K["c"]
    base = eh.clase()

    class Mezcla(base):
        """El escriba de la 110, pero lo que no copia son las palabras cifradas de un texto, en su orden."""
        def __init__(self, rs, letras, cola=(), **kw):
            super().__init__(rs, letras, **kw)
            self.cola, self.marcas, self.toca, self.abrev = iter(cola), [], None, self.p_abrev

        def otra(self):
            self.toca = None
            if self.todas and self.rs.random() < self.p_copia:
                op = [self.nula() for _ in range(td.esc.CANDIDATAS)]
                if not self.L:
                    return op[0]
                u, n, c = self.L[-1][-1], len(self.L[-1]), td.esc._E["contacto"]
                return self.rs.choices(op, [c.get((u, w[0]), .5) ** self.g * 2.718281828 ** (-self.inercia * abs(len(w) - n)) for w in op])[0]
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


def generar(nom, cif, r, sem):
    """(líneas con su página, marca de cada palabra: su número en el texto o None)."""
    m, E, c = CIFRADOS[cif], td.esc.entorno(), clase()
    f, rs = cifra(nom, m), random.Random(sem)
    nulas = [td.eva(x) for x in random.Random(f"{SEED} {nom}").sample(p125.fondo()["piezas"][0][:20], 3)]
    ws = llano(nom)
    ini = rs.randrange(max(1, len(ws) - N - 400))
    cola = ((i, (rs.choice(nulas) if rs.random() < m["nula"] else "") + f(ws[i % len(ws)])) for i in range(ini, ini + 10 ** 6))
    E["pai"].h3.rs = random.Random(sem + 3)
    x = c(random.Random(sem + 1), "e", cola=cola, **{**E["base36"], **er.D110["elegido"], "p_copia": r})
    its = td.esc.pgc.con_parrafos(E["ec"].items_de(x.escribir(N + 300), N), E["largos"], random.Random(sem + 2))
    n = sum(len(L) for _, L in its)
    assert [w for _, L in its for w in L] == x.todas[:n], "las marcas no van con las palabras"
    return its, x.marcas[:n], f, nulas


def lectura(nom, cif, its, marcas, f, nulas):
    ws, dic = llano(nom), {}
    for w, _ in collections.Counter(ws).most_common():
        dic.setdefault(f(w), w)              # si dos palabras tienen la misma cifra, gana la más usada
    leidas = bien = 0
    for w, k in zip((w for _, L in its for w in L), marcas):
        y = dic.get(w)
        if y is None and CIFRADOS[cif]["nula"]:
            y = next((dic[w[len(n):]] for n in nulas if w.startswith(n) and w[len(n):] in dic), None)
        leidas += y is not None
        bien += y is not None and k is not None and y == ws[k % len(ws)]
    men = sum(k is not None for k in marcas)
    return {"parte_con_mensaje": men / len(marcas), "recupera": bien / men if men else 0.0, "acierta": bien / leidas if leidas else 0.0}


def tarea(a):
    nom, cif, r, sem, todo = a
    its, marcas, f, nulas = generar(nom, cif, r, sem)
    m = er.completo(its, sem) if todo else er.p105.medir_muestra((sem, its))
    o = {"cifrado": cif, "relleno": r, "texto": nom, "semilla": sem, **lectura(nom, cif, its, marcas, f, nulas)}
    return {**o, **{f"dentro, {n}": er.p105.cuenta(m, B, g) for n, g in G.items() if todo or n == "32"}, **m}


def resumir(F, claves):
    R = []
    for c, r in dict.fromkeys((f["cifrado"], f["relleno"]) for f in F):
        g = [f for f in F if (f["cifrado"], f["relleno"]) == (c, r)]
        R.append({"cifrado": c, "relleno": r, "ejecuciones": len(g), **{k: statistics.mean(f[k] for f in g) for k in claves}})
    return R


def calibrar():
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(tarea, [(n, c, r, SEED + 1000 * i + 20 * j, False) for c in CIFRADOS for r in RELLENO for i, n in enumerate(p125.CAL) for j in range(1 if td.PILOTO else 2)]))
    R = resumir(F, ["dentro, 32", "parte_con_mensaje", "recupera", "acierta"])
    el = {c: max((x for x in R if x["cifrado"] == c and x["relleno"] < 1), key=lambda x: x["dentro, 32"])["relleno"] for c in CIFRADOS}
    td.mostrar(R)
    print(el)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", R)
    td.registrar(130, NOMBRE, __file__, elegido=el, bandas=B, corte=CORTE, examen_sha256=td.pog.sha(er.__file__), script_125_sha256=td.pog.sha(p125.__file__), lo_ya_visto=VISTO, regla=REGLA, prediccion=PREDICCION)


VISTO = "Prueba 125: sin relleno, 11,8 de 32 con el cifrado abreviado; escriba sin mensaje de la 110, 25,1. En la calibración, con otros cuatro textos, se han visto los 32 rasgos y la lectura con cada relleno; los ocho de la 110 y los ocho de la línea, no."
REGLA = "Imita al Voynich si la media de rasgos dentro llega al corte (30 de 32, 7 de 8 y 8 de 8). Se puede leer si recupera y acierta llegan a 0,5."
PREDICCION = ["Con el relleno elegido, ninguno de los dos cifrados llega al corte en los 32 rasgos.", "Con ese relleno, los dos aciertan al menos cinco rasgos más que sin relleno.",
              "Con ese relleno, el cifrado completo se puede leer con la clave y el abreviado no.", "Con ese relleno, los dos se quedan por debajo de los 25,1 rasgos del escriba sin mensaje de la 110 (prueba 125)."]


def comprobar():
    d = td.abrir(NOMBRE, __file__)
    assert td.pog.sha(er.__file__) == d["examen_sha256"] and td.pog.sha(p125.__file__) == d["script_125_sha256"], "cambió un módulo"
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = list(ex.map(tarea, [(n, c, r, SEED + 90000 + 1000 * i + 20 * j, True) for c in CIFRADOS for r in RELLENO for i, n in enumerate(p125.NUEVOS) for j in range(3)]))
    R = resumir(F, ["dentro, 32", "dentro, 8", "dentro, línea", "parte_con_mensaje", "recupera", "acierta"])
    x = lambda c, r: next(f for f in R if (f["cifrado"], f["relleno"]) == (c, r))   # noqa: E731
    e = [(x(c, r), x(c, 0.0)) for c, r in d["elegido"].items()]
    for i, v in enumerate((all(a["dentro, 32"] < CORTE["32"] for a, _ in e), all(a["dentro, 32"] >= b["dentro, 32"] + 5 for a, b in e), [min(a["recupera"], a["acierta"]) >= .5 for a, _ in e] == [False, True], all(a["dentro, 32"] < 25.1 for a, _ in e))):
        R[i].update(prediccion=i + 1, se_cumple=bool(v))
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    T = [{"cifrado": c, "relleno": r, "rasgo": k, "banda_inferior": B[k][0], "banda_superior": B[k][1], "media": statistics.mean(f[k] for f in g), "dentro": sum(B[k][0] <= f[k] <= B[k][1] for f in g), "ejecuciones": len(g)}
         for c in CIFRADOS for r in RELLENO for g in [[f for f in F if (f["cifrado"], f["relleno"]) == (c, r)]] for k in er.R32 + er.R8 + er.RESERVADOS]
    td.pog.escribir(f"{NOMBRE}_rasgos.csv", T)
    td.mostrar(R)
    print("elegido", d["elegido"], "cortes", CORTE)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
