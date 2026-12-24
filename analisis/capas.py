"""Modelo de capas: piezas comunes de las pruebas 139 a 143. No mide nada por sí solo.

EXPLICAR ES COMPRIMIR. Cada palabra de un texto se predice con una mezcla de componentes, y la nota es lo que cuesta escribirla (bits por palabra) en pliegos que el modelo no ha visto.
Los pesos de la mezcla y la tabla de retoques no se eligen a mano: los pone el propio texto (EM) con los demás pliegos, y dentro de ellos cada trozo se predice sin haberlo contado.
Todo lo que mira hacia atrás se queda dentro de la página, de modo que nada de un pliego reservado entra en las cuentas con que se le predice.

Capa de ESCRITURA: lo que depende de la página y de la mano, no de lo que se dice.
  nuevo, nuevo_sitio   la palabra deletreada signo a signo (trigramas de signos; el segundo, con las palabras del mismo sitio de la línea)
  frecuencia           las palabras del resto del texto
  sitio                las palabras del mismo sitio: primera, segunda, del medio o última de la línea, en la primera línea del párrafo, en la última o en las demás
  vecinas              las palabras de las páginas más cercanas (las costumbres cambian a lo largo del libro)
  rep1, rep2_4, arriba, pagina   copia exacta de la palabra anterior, de las tres de antes, de la línea de arriba o de lo ya escrito en la página
  sigue                la palabra que, antes en la misma página, venía detrás de la anterior o de una casi igual (copiar dos palabras seguidas es copiar)
  ret_cerca, ret_pagina, ret_sigue   lo mismo con un retoque (un signo cambiado, quitado o añadido); la tabla de retoques se aprende
  contacto, inercia, forma       las palabras que siguen a una que acaba en el mismo signo, a una del mismo largo, o las dos cosas: dependen de la forma de la anterior, no de cuál es
Capa de IDENTIDAD: lo que depende de CUÁLES son las palabras de antes. Es lo que deja un mensaje (el orden de las palabras y el asunto) y no deja una copia.
  tras1, tras2, tras3            las palabras que siguen a esa misma palabra, a una, dos o tres de distancia
  asunto_cerca, asunto_lejos     las palabras que en los otros pliegos aparecen detrás de las que hay antes en la página (a 1-10 y a 11-50 palabras)

La GANANCIA DE IDENTIDAD de un texto es lo que baja la nota (bits por palabra) al añadir la capa de identidad a la de escritura.
"""
import collections

import numpy as np

ESCALERA = [("palabras sueltas", ["nuevo", "frecuencia"]), ("+ sitio en la línea", ["nuevo_sitio", "sitio"]), ("+ páginas vecinas", ["vecinas"]), ("+ copia", ["rep1", "rep2_4", "arriba", "pagina", "sigue"]),
            ("+ retoque", ["ret_cerca", "ret_pagina", "ret_sigue"]), ("+ forma de la anterior", ["contacto", "inercia", "forma"]), ("+ orden", ["tras1", "tras2", "tras3"]), ("+ asunto", ["asunto_cerca", "asunto_lejos"])]
COMP = [c for _, g in ESCALERA for c in g]
ESCRITURA, IDENTIDAD = COMP[:16], COMP[16:]
RET = ["ret_cerca", "ret_pagina", "ret_sigue"]
IX = {c: i for i, c in enumerate(COMP)}
KAPPA, CERCA, LEJOS, VECINAS, ITER, ESTADOS = 2.0, 10, 50, 1500, 60, 8
BLOQUES = {"estrellas (mano 3)": ("S", "B", "3"), "herbario A (mano 1)": ("H", "A", "1"), "balneológica (mano 2)": ("B", "B", "2")}
PLIEGUES = {"estrellas (mano 3)": 6, "herbario A (mano 1)": 6, "balneológica (mano 2)": 5}


# ---------------------------------------------------------------- bloques del Voynich y formato

def bloque(nombre, todas):
    """Líneas de párrafo de un bloque de una sola mano (ilustración, lengua, mano) y pliego de cada página."""
    i, l, h = BLOQUES[nombre]
    its, pl = [], {}
    for m, L in todas:
        if L and (m.get("I"), m.get("L"), m.get("H")) == (i, l, h):
            its.append(((m["folio"], m["ini"], m["fin"]), L))
            pl[m["folio"]] = (m["Q"], m["B"])
    return its, pl


def formato(nombre, todas):
    """[(palabras de la página, pliego)] en orden de lectura: solo el tamaño de las páginas y su pliego, sin las palabras."""
    its, pl = bloque(nombre, todas)
    n = collections.Counter()
    for (pg, _, _), L in its:
        n[pg] += len(L)
    return [(n[pg], pl[pg]) for pg in n]


def calzar(its, fmt, corto=False):
    """Reparte las líneas de un texto en páginas del tamaño de las del bloque, cada una con su pliego. corto: se admite que el texto se acabe antes que el formato."""
    out, k, n = [], 0, 0
    for (_, ini, fin), L in its:
        if n and n + len(L) / 2 > fmt[k][0]:
            k, n = k + 1, 0
            if k == len(fmt):
                break
        out.append(((k, ini, fin), L))
        n += len(L)
    assert corto or k == len(fmt), f"el texto es corto para el formato: llega a la página {k} de {len(fmt)}"
    return out, {i: p for i, (_, p) in enumerate(fmt)}


# ---------------------------------------------------------------- retoques entre palabras

def vecinos(tipos):
    """Por cada palabra destino, [(origen, clase, a, b, parte)]: el origen da el destino con un retoque.
    clase 0 cambia el signo a por b; 1 quita el signo a; 2 añade el signo b. parte: sitios del origen que dan ese destino, entre los sitios posibles."""
    ix = {t: i for i, t in enumerate(tipos)}
    cub, qui = collections.defaultdict(list), collections.Counter()
    for i, t in enumerate(tipos):
        for p in range(len(t)):
            k = t[:p] + t[p + 1:]
            cub[p, k].append(i)
            j = ix.get(k)
            if j is not None:
                qui[i, j, t[p]] += 1
    out = collections.defaultdict(list)
    for (p, _), g in cub.items():
        if len(g) > 1:
            for i in g:
                for j in g:
                    if i != j:
                        out[j].append((i, 0, tipos[i][p], tipos[j][p], 1.0 / len(tipos[i])))
    for (i, j, x), m in qui.items():
        out[j].append((i, 1, x, x, m / len(tipos[i])))          # de la larga a la corta: quitar
        out[i].append((j, 2, x, x, m / len(tipos[i])))          # de la corta a la larga: añadir (largo de la corta más uno)
    return out


# ---------------------------------------------------------------- el texto preparado

class Texto:
    def __init__(self, its, pliego, K, unidades=None, identidad=True):
        u = unidades or (lambda w: w)
        ix, pags, plg = {}, {}, {}
        W, PG, FO, PC, PL, LI = [], [], [], [], [], []
        for li, ((pg, ini, fin), L) in enumerate(its):
            p = pags.setdefault(pg, len(pags))
            f = plg.setdefault(pliego[pg], len(plg)) % K
            for k, w in enumerate(L):
                W.append(ix.setdefault(u(w), len(ix)))
                PG.append(p), FO.append(f), LI.append(li)
                PC.append(0 if k == 0 else 3 if k == len(L) - 1 else 1 if k == 1 else 2)
                PL.append(0 if ini else 2 if fin else 1)
        self.K, self.n, self.tipos, self.V = K, len(W), list(ix), len(ix)
        self.w, self.pg, self.fold, self.pc, self.pl, self.li = (np.array(x, np.int64) for x in (W, PG, FO, PC, PL, LI))
        assert (np.diff(self.pg) >= 0).all(), "las páginas no van seguidas"
        self.est, self.slot, self.con_identidad = self.pc + 4 * (self.pl == 0), self.pc * 3 + self.pl, identidad
        self.signos = sorted({x for t in self.tipos for x in t})
        self.A = len(self.signos)
        self._tablas()
        self._contexto()

    def ant(self, d):
        """Palabra que va d sitios antes en la misma página (−1 si no hay)."""
        o = np.full(self.n, -1, np.int64)
        m = self.pg[d:] == self.pg[:-d]
        o[d:][m] = self.w[:-d][m]
        return o

    # ---- cuentas por pliegue: num[k, i] = palabras del pliegue k con la misma clave que la palabra i
    def _cuenta(self, clave, pliegue=None, n=None):
        ok = clave >= 0
        u, inv = np.unique(clave[ok], return_inverse=True)
        T = np.zeros((self.K, len(u)), np.float32)
        np.add.at(T, ((self.fold if pliegue is None else pliegue)[ok], inv), 1)
        o = np.zeros((self.K, len(clave)), np.float32)
        o[:, ok] = T[:, inv]
        return o

    def _tablas(self):
        V, w, s2 = self.V, self.w, {x: i for i, x in enumerate(self.signos)}
        fin = np.array([s2[t[-1]] for t in self.tipos], np.int64)
        lar = np.array([min(len(t), 8) for t in self.tipos], np.int64)
        a1 = self.ant(1)
        self.ctx = {"sitio": self.slot, "contacto": np.where(a1 >= 0, fin[a1], -1), "inercia": np.where(a1 >= 0, lar[a1], -1), "forma": np.where(a1 >= 0, fin[a1] * 9 + lar[a1], -1)}
        if self.con_identidad:
            self.ctx.update(tras1=a1, tras2=self.ant(2), tras3=self.ant(3))
        self.num = {"frecuencia": self._cuenta(w)}
        self.den = {"frecuencia": np.repeat(np.bincount(self.fold, minlength=self.K)[:, None], self.n, 1).astype(np.float32)}
        for c, x in self.ctx.items():
            self.num[c], self.den[c] = self._cuenta(np.where(x >= 0, x * V + w, -1)), self._cuenta(x)
        # páginas vecinas
        self.np_ = int(self.pg.max()) + 1
        self.PT = np.zeros((self.np_, V), np.float32)
        np.add.at(self.PT, (self.pg, w), 1)
        self.pf = np.array([self.fold[self.pg == p][0] for p in range(self.np_)])
        # asunto: (palabra, la que va d sitios antes en la página)
        self.ins = {}
        if self.con_identidad:
            for c, (d0, d1) in (("asunto_cerca", (1, CERCA)), ("asunto_lejos", (CERCA + 1, LEJOS))):
                t = np.concatenate([np.where(self.pg[d:] == self.pg[:-d])[0] + d for d in range(d0, d1 + 1)])
                dd = np.concatenate([np.full(int((self.pg[d:] == self.pg[:-d]).sum()), d) for d in range(d0, d1 + 1)])
                uu = w[t - dd]
                self.ins[c] = (t, self._cuenta(uu * V + w[t], self.fold[t]), self._cuenta(uu, self.fold[t]))
        # deletreo: trigramas de signos de cada palabra, con dos marcas de principio y una de final
        A2 = self.A2 = self.A + 2
        ti, tt = [], []
        for i, t in enumerate(self.tipos):
            s = [self.A, self.A] + [s2[x] for x in t] + [self.A + 1]
            ti += [s[j] * A2 * A2 + s[j + 1] * A2 + s[j + 2] for j in range(len(s) - 2)]
            tt += [i] * (len(s) - 2)
        self.ti, self.tt = np.array(ti, np.int64), np.array(tt, np.int64)
        self.FT = np.zeros((self.K, 5, V), np.float32)                # veces de cada palabra por pliegue: en total (0, una por pliegue) y en cada sitio de la línea (1-4)
        np.add.at(self.FT, (self.fold, self.pc + 1, w), 1)
        self.FT[:, 0] = self.FT[:, 1:].sum(1) > 0

    def _deletreo(self, veces):
        A2 = self.A2
        C3 = np.bincount(self.ti, veces[self.tt], A2 ** 3).reshape(A2, A2, A2)
        C2 = C3.sum(0)
        C1 = C2.sum(0)
        P1 = (C1 + (C1 > 0).sum() / A2) / (C1.sum() + (C1 > 0).sum())
        n1, t1 = C2.sum(1, keepdims=True), (C2 > 0).sum(1, keepdims=True)
        P2 = np.where(n1 + t1 > 0, (C2 + t1 * P1) / np.maximum(n1 + t1, 1e-9), P1)
        n2, t2 = C3.sum(2, keepdims=True), (C3 > 0).sum(2, keepdims=True)
        P3 = np.where(n2 + t2 > 0, (C3 + t2 * P2[None]) / np.maximum(n2 + t2, 1e-9), P2[None])
        return np.exp(np.bincount(self.tt, np.log(P3).ravel()[self.ti], self.V))

    # ---- lo que solo depende de lo ya escrito en la página
    def _contexto(self):
        n, w = self.n, self.w
        C = np.zeros((n, 5))
        a = [self.ant(d) for d in (1, 2, 3, 4)]
        C[:, 0] = a[0] == w
        hay = sum((x >= 0).astype(float) for x in a[1:])
        C[:, 1] = sum((x == w).astype(float) for x in a[1:]) / np.maximum(hay, 1)
        V = vecinos(self.tipos)
        s2 = {x: i for i, x in enumerate(self.signos)}
        casi = {t: [t] + sorted({s for s, *_ in g}) for t, g in V.items()}
        R, pag, arriba, linea, cerca, detras = [], collections.Counter(), collections.Counter(), collections.Counter(), collections.deque(maxlen=4), {}
        for i in range(n):
            t = int(w[i])
            if i == 0 or self.pg[i] != self.pg[i - 1]:
                pag, arriba, linea, detras = collections.Counter(), collections.Counter(), collections.Counter(), {}
                cerca.clear()
            elif self.li[i] != self.li[i - 1]:
                arriba, linea = linea, collections.Counter()
            na, npg = sum(arriba.values()), sum(pag.values())
            if na:
                C[i, 2] = arriba[t] / na
            if npg:
                C[i, 3] = pag[t] / npg
            if npg:
                ce = arriba + collections.Counter(cerca)
                nc = sum(ce.values())
                for s, cl, x, y, parte in V.get(t, ()):
                    if ce[s]:
                        R.append((i, 0, ce[s] / nc * parte, cl, s2[x], s2[y]))
                    if pag[s]:
                        R.append((i, 1, pag[s] / npg * parte, cl, s2[x], s2[y]))
                p = int(w[i - 1])
                si = collections.Counter()
                for q in casi.get(p, (p,)):
                    if q in detras:
                        si.update(detras[q])
                ns = sum(si.values())
                if ns:
                    C[i, 4] = si[t] / ns
                    for s, cl, x, y, parte in V.get(t, ()):
                        if si[s]:
                            R.append((i, 2, si[s] / ns * parte, cl, s2[x], s2[y]))
                detras.setdefault(p, collections.Counter())[t] += 1
            pag[t] += 1
            linea[t] += 1
            cerca.append(t)
        self.C = C
        R = np.array(R, np.float64).reshape(-1, 6)
        self.r_tok, self.r_comp, self.r_cl, self.r_a, self.r_b = (R[:, j].astype(np.int64) for j in (0, 1, 3, 4, 5))
        self.r_peso = R[:, 2]

    def theta0(self):
        A = self.A
        return {"clase": np.array([.6, .2, .2]), "cambia": (np.ones((A, A)) - np.eye(A)) / max(A - 1, 1), "pone": np.full(A, 1 / A)}

    def _valor(self, th):
        return self.r_peso * th["clase"][self.r_cl] * np.where(self.r_cl == 0, th["cambia"][self.r_a, self.r_b], np.where(self.r_cl == 2, th["pone"][self.r_b], 1.0))

    def retoque(self, th):
        return np.bincount(self.r_tok * 3 + self.r_comp, self._valor(th), 3 * self.n).reshape(self.n, 3)

    # ---- probabilidad de cada componente para las palabras de `m`, sin contar con los pliegues de `E`
    def cuentas(self, E, m):
        E = list(E)
        o, quita = {}, lambda T: T.sum(0)[..., m] - T[E].sum(0)[..., m]   # noqa: E731
        nf, df = quita(self.num["frecuencia"]), quita(self.den["frecuencia"])
        pf = o["frecuencia"] = nf / df
        for c in self.ctx:
            nu, de, hay = quita(self.num[c]), quita(self.den[c]), self.ctx[c][m] >= 0
            o[c] = np.where(hay, (nu + KAPPA * pf) / (de + KAPPA), pf) if c.startswith("tras") else np.where(hay & (de > 0), nu / np.maximum(de, 1), pf)
        # vecinas: las páginas más cercanas que no están en E, hasta juntar VECINAS palabras
        v, idx = np.zeros(int(m.sum())), np.where(m)[0]
        libres = np.array([p for p in range(self.np_) if self.pf[p] not in E])
        tam = self.PT.sum(1)
        for p in np.unique(self.pg[idx]):
            cand = libres[np.argsort(np.abs(libres - p), kind="stable")]
            k = int(np.searchsorted(np.cumsum(tam[cand]), VECINAS)) + 1
            loc = self.PT[cand[:k]].sum(0)
            s = self.pg[idx] == p
            v[s] = loc[self.w[idx[s]]] / loc.sum()
        o["vecinas"] = v
        # deletreo
        veces = self.FT.sum(0) - self.FT[E].sum(0)
        o["nuevo"] = self._deletreo(veces[0])[self.w[m]]
        D = np.stack([self._deletreo(veces[j]) for j in (1, 2, 3, 4)])
        o["nuevo_sitio"] = D[self.pc[m], self.w[m]]
        # asunto
        pf_todas = np.zeros(self.n)
        pf_todas[m] = pf
        for c, (t, nu, de) in self.ins.items():
            s = m[t]
            val = (nu.sum(0)[s] - nu[E].sum(0)[s] + KAPPA * pf_todas[t[s]]) / (de.sum(0)[s] - de[E].sum(0)[s] + KAPPA)
            suma, cuantas = np.bincount(t[s], val, self.n)[m], np.bincount(t[s], minlength=self.n)[m]
            o[c] = np.where(cuantas > 0, suma / np.maximum(cuantas, 1), pf)
        return o

    def matriz(self, E, m):
        """Matriz (palabras de m) x COMP; las columnas de retoque quedan a cero y se rellenan aparte."""
        o, M = self.cuentas(E, m), np.zeros((int(m.sum()), len(COMP)))
        for c, x in o.items():
            M[:, IX[c]] = x
        for j, c in enumerate(("rep1", "rep2_4", "arriba", "pagina", "sigue")):
            M[:, IX[c]] = self.C[m, j]
        return M

    # ---- ajuste: pesos por estado (sitio en la línea x primera línea del párrafo) y tabla de retoques
    @staticmethod
    def _pesos(M, est, cols, lam=None, iters=ITER):
        lam = np.full((ESTADOS, len(cols)), 1.0 / len(cols)) if lam is None else lam
        X = M[:, cols]
        for _ in range(iters):
            R = lam[est] * X
            R /= R.sum(1, keepdims=True)
            for e in range(ESTADOS):
                s = est == e
                lam[e] = (R[s].sum(0) + 1e-3) / (s.sum() + 1e-3 * len(cols))
        return lam

    def ajustar(self, grupos=None, hasta=None):
        """Predice cada pliegue con lo aprendido en los demás. → bits[escalón][palabra], parte que explica cada componente (modelo de escritura y modelo entero) y retoques esperados."""
        esc = ESCALERA if self.con_identidad else ESCALERA[:6]
        esc = esc[:hasta] if hasta else esc
        bits = np.zeros((len(esc), self.n))
        parte = {"escritura": np.zeros((self.n, len(COMP))), "todo": np.zeros((self.n, len(COMP)))}
        A, iret = self.A, [IX[c] for c in RET]
        cambios, clases, pone = np.zeros((A, A)), np.zeros(3), np.zeros(A)
        cols_e = [IX[c] for c in ESCRITURA]
        for k in range(self.K):
            tr, te = self.fold != k, self.fold == k
            if not te.any():
                continue
            Mtr = np.zeros((int(tr.sum()), len(COMP)))
            pos = np.cumsum(tr) - 1
            for j in range(self.K):
                mj = self.fold == j
                if j != k and mj.any():
                    Mtr[pos[mj]] = self.matriz({j, k}, mj)
            Mte = self.matriz({k}, te)
            th, lam, et = self.theta0(), None, self.est[tr]
            entr = tr[self.r_tok]
            for it in range(ITER):
                P = self.retoque(th)
                Mtr[:, iret] = P[tr]
                lam = self._pesos(Mtr, et, cols_e, lam, 1)
                R = lam[et] * Mtr[:, cols_e]
                R /= R.sum(1, keepdims=True)
                Rr = np.zeros((self.n, 3))
                Rr[tr] = R[:, [cols_e.index(i) for i in iret]]
                g = np.where(entr, self._valor(th) / np.maximum(P[self.r_tok, self.r_comp], 1e-300) * Rr[self.r_tok, self.r_comp], 0.0)
                cl = np.bincount(self.r_cl, g, 3) + 1e-3
                S = np.bincount((self.r_a * A + self.r_b)[self.r_cl == 0], g[self.r_cl == 0], A * A).reshape(A, A) + 1e-3 * (1 - np.eye(A))
                I = np.bincount(self.r_b[self.r_cl == 2], g[self.r_cl == 2], A) + 1e-3
                th = {"clase": cl / cl.sum(), "cambia": S / S.sum(1, keepdims=True), "pone": I / I.sum()}
            P = self.retoque(th)
            Mtr[:, iret], Mte[:, iret] = P[tr], P[te]
            # retoques esperados en el pliegue reservado, con el modelo de escritura
            R = lam[self.est[te]] * Mte[:, cols_e]
            R /= R.sum(1, keepdims=True)
            Rr = np.zeros((self.n, 3))
            Rr[te] = R[:, [cols_e.index(i) for i in iret]]
            g = np.where(te[self.r_tok], self._valor(th) / np.maximum(P[self.r_tok, self.r_comp], 1e-300) * Rr[self.r_tok, self.r_comp], 0.0)
            clases += np.bincount(self.r_cl, g, 3)
            cambios += np.bincount((self.r_a * A + self.r_b)[self.r_cl == 0], g[self.r_cl == 0], A * A).reshape(A, A)
            pone += np.bincount(self.r_b[self.r_cl == 2], g[self.r_cl == 2], A)
            cols = []
            for e, (_, g_) in enumerate(esc):
                cols += [IX[c] for c in g_]
                l = self._pesos(Mtr, et, cols)
                R = l[self.est[te]] * Mte[:, cols]
                s = R.sum(1)
                bits[e, te] = -np.log2(s)
                if e == 5 or e == len(esc) - 1:
                    parte["escritura" if e == 5 else "todo"][np.ix_(te, cols)] = R / s[:, None]
        return {"bits": bits, "escalones": [n for n, _ in esc], "parte": parte, "cambios": cambios, "clases": clases, "pone": pone}


def intervalo(x, pag, rs, veces=2000):
    """Media e intervalo del 95 % remuestreando páginas enteras."""
    s, n = np.bincount(pag, x), np.bincount(pag)
    ok = n > 0
    s, n = s[ok], n[ok]
    k = rs.integers(0, len(s), (veces, len(s)))
    b = s[k].sum(1) / n[k].sum(1)
    return float(s.sum() / n.sum()), float(np.quantile(b, .025)), float(np.quantile(b, .975))
