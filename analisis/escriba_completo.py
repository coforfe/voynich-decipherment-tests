"""Motor común de las pruebas 104 y 105: el escriba sin mensaje de la prueba 78 con todos los gestos probados hasta ahora, cada uno
con su mando. Con los mandos a cero es el escriba de la 78 (con la regla del margen) y letras al azar como texto llano.

  contacto   g: antes de poner una palabra, el escriba piensa seis del mismo tipo (copiadas o cifradas) y elige una según lo bien que su
             primera letra sigue a la última de la anterior: peso (veces lo esperado)^g, con la tabla de letras vecinas del Voynich B;
  espacios   q: con probabilidad q parte en dos una palabra de cuatro letras o más, por donde los dos trozos empiezan y acaban como
             las palabras que ya ha escrito (así no se parten «ch» ni «sh»);
  seguir     p: gesto de la prueba 102 (dos últimas letras, en todo lo escrito);
  elegir, anadir   s y e: gesto EA de la prueba 86 al empezar la línea;
  inercia    l: entre las seis palabras pensadas prefiere las de largo parecido a la anterior: peso exp(-l * diferencia de letras). Es un
             gesto puesto a propósito para el rasgo de la prueba 103;
  alfa       peso de la tabla principal en la baraja (20 en el Naibbe): cuanto más, menos variedad de letras;
  y los del escriba de la prueba 36: p_copia, ventana, p_local, p_retoque, p_mut, encaje, p_abrev, p_unigrama.
"""
import collections
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_ajuste_orden as pao  # noqa: E402
import prueba_longitudes_vecinas as plv  # noqa: E402

pog, pgi, pgc, psc = pao.pog, pao.pgi, pao.pgc, pao.psc
CANDIDATAS = 6
EXTRA = ["orden_bits", "cerca", "lejos", "largas_pagina", "largas_linea"]
_E = {}


def tabla_contacto():
    """Veces lo esperado que cada primera letra sigue a cada última letra en el Voynich B (parejas de la misma línea)."""
    n, a, b = collections.Counter(), collections.Counter(), collections.Counter()
    for m, L in pog.pcl.todas:
        if m.get("L") == "B":
            for x, y in zip(L, L[1:]):
                n[x[-1], y[0]] += 1
                a[x[-1]] += 1
                b[y[0]] += 1
    t = sum(n.values())
    return {(x, y): (n[x, y] + 2) / (a[x] * b[y] / t + 2) for x in a for y in b}


def entorno():
    if _E:
        return _E
    E = pgi.entorno()
    pai = E["pai"]
    base = json.loads((pao.RES / "prueba_ajuste_reglas_prediccion.json").read_text(encoding="utf-8"))["variantes"]["T3"]
    signos, val = list(E["pesos"]), list(E["pesos"].values())
    tablas, prob = pai.pn.TABLAS, pai.pn.UNIGRAMAS

    class EscribaCompleto(pai.EscribaAlterna):
        def __init__(self, rs, letras, contacto=0.0, espacios=0.0, seguir=0.0, elegir=0.0, anadir=0.0, inercia=0.0, alfa=20, **kw):
            pesos = {**pai.pn.PESOS, "alpha": int(alfa)}
            super().__init__(rs, pesos=pesos, p_ini=0.0, **kw)
            self.letras, self.g, self.q, self.p_seguir = letras, contacto, espacios, seguir
            self.s, self.e, self.inercia = elegir, anadir, inercia
            self.sig, self.pri, self.ult = collections.defaultdict(list), collections.Counter(), collections.Counter()

        # ---------------------------------------------------------------- palabras
        def cifrada(self):
            rs, t = self.rs, self.tabla()
            if rs.random() < self.p_unigrama:
                return tablas[("unigram", t, rs.choice(self.letras))]
            pre = tablas[("prefix", t, rs.choice(self.letras))]
            x = rs.choice(self.letras)
            for _ in range(6):
                w = pre + tablas[("suffix", self.baraja.robar(), x)]
                if w not in prob:
                    break
            return w

        def nula(self):
            if self.L and self.p_seguir and self.rs.random() < self.p_seguir:
                c = self.sig.get(self.L[-1][-2:])
                if c:
                    return self.rs.choice(c)
            return super().nula()

        def otra(self):
            hacer = self.nula if self.todas and self.rs.random() < self.p_copia else self.cifrada
            if not (self.g or self.inercia) or not self.L:
                return hacer()
            op = [hacer() for _ in range(CANDIDATAS)]
            u, n = self.L[-1][-1], len(self.L[-1])
            return self.rs.choices(op, [_E["contacto"].get((u, w[0]), 0.5) ** self.g * math.exp(-self.inercia * abs(len(w) - n)) for w in op])[0]

        # ---------------------------------------------------------------- escribir
        def cambiar(self, g, w):
            op = base["tabla"].get(g)
            return (self.rs.choices(list(op), list(op.values()))[0] + w[1:]) if op else w

        def apuntar(self, w):
            if self.L:
                self.sig[self.L[-1][-2:]].append(w)
            self.pri[w[0]] += 1
            self.ult[w[-1]] += 1
            pai.ec.Escriba.poner(self, w)

        def poner(self, w):
            if not self.L:
                if self.e and self.rs.random() < self.e:
                    x = self.rs.choices(signos, val)[0]
                    w = w if w[0] == x else x + w
                if self.lineas:
                    g = self.lineas[-1][0][0]
                    if self.rs.random() < base["q"]:
                        w = self.cambiar(g, w)
                    if w[0] == g and self.rs.random() < base["p"]:
                        w = self.cambiar(g, w)
            if self.q and len(w) >= 4 and self.rs.random() < self.q:
                pesos = [self.ult[w[k - 1]] * self.pri[w[k]] for k in range(1, len(w))]
                if any(pesos):
                    k = self.rs.choices(range(1, len(w)), pesos)[0]
                    self.apuntar(w[:k])
                    w = w[k:]
            self.apuntar(w)

        def cerrar(self):
            super().cerrar()
            if self.lineas and self.s and self.rs.random() < self.s:
                g, x = self.lineas[-1][0][0], self.rs.choices(signos, val)[0]
                for p in (base["q"], base["p"] if x == g else None):
                    if p is not None and self.rs.random() < p and g in base["tabla"]:
                        x = self.rs.choices(list(base["tabla"][g]), list(base["tabla"][g].values()))[0]
                op = [w for w in self.todas[-self.ventana:] if w[0] == x]
                if op:
                    self.apuntar(self.rs.choice(op))

        def escribir(self, n):
            while len(self.todas) < n:
                if len(self.L) >= self.largo:
                    self.cerrar()
                self.poner(self.otra())
            self.cerrar()
            return self.lineas
    par = {k: v for k, v in psc.candidatos(E["pes"])["1"].items() if k not in ("modo", "p_ini")}
    _E.update(E, clase=EscribaCompleto, base36=par, contacto=tabla_contacto(), letras={})
    return _E


def generar(texto, mandos, sem, n=10000):
    """n palabras, con páginas y párrafos. texto: (corto, largo), solo da la frecuencia de las letras."""
    E = entorno()
    E["pai"].h3.rs = random.Random(sem + 3)
    if texto[0] not in E["letras"]:
        E["letras"][texto[0]] = "".join(psc.textos(E["pai"], [texto])[texto[0]])
    x = E["clase"](random.Random(sem + 1), E["letras"][texto[0]], **{**E["base36"], **mandos})
    return pgc.con_parrafos(E["ec"].items_de(x.escribir(n + 300), n), E["largos"], random.Random(sem + 2))


def extra(its, sem, veces=30):
    """Los cinco rasgos de las pruebas 97, 102 y 103."""
    import numpy as np
    m, t, rs = pao.medir(its, sem), plv.Texto(its), np.random.default_rng(sem)
    return {**m, "largas_pagina": float(t.nivel("página", rs, veces)[0]), "largas_linea": float(t.nivel("línea", rs, veces)[0])}


def medir_24(its, sem):
    E = entorno()
    return {**pgc.medir_todo(E["pai"], E["pes"], E["tb"], its, random.Random(sem + 13)), **extra(its, sem)}


def bandas_extra(sem, mapa=map, muestras=40):
    """Bandas de los cinco rasgos nuevos, hechas como las de la 78: tres ventanas del Voynich ± 2 sd de 40 muestras de páginas de B."""
    E = entorno()
    pag = collections.OrderedDict()
    for m, L in pog.pcl.todas:
        if m.get("L") == "B" and L:
            pag.setdefault(m["folio"], []).append(((m["folio"], m["ini"], m["fin"]), L))
    rs, casos = random.Random(sem), []
    for _ in range(muestras):
        sel, n = set(), 0
        for p in rs.sample(list(pag), len(pag)):
            sel.add(p)
            n += sum(len(L) for _, L in pag[p])
            if n >= 10000:
                break
        casos.append([it for p in pag if p in sel for it in pag[p]])
    reales = [its for x in "AB" for its in E["ec"].voynich(x)]
    return reales, casos
