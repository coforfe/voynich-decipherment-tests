"""Motor común de las pruebas 33-41: un escriba que cifra con el Naibbe de autoclave por línea (prueba 31, N3) e
intercala nulas copiadas (prueba 32), con opciones nuevas:

  * p_copia, ventana, p_local, p_ini, p_retoque, p_mut: las nulas, con las reglas de la autocopia G4 (prueba 5);
  * encaje: número de copias que el escriba prueba hasta dar con una nula que empiece por un signo que la tabla
    vigente de la autoclave podría producir (1 = no mira; prueba 34);
  * p_abrev: probabilidad de abreviar la última palabra de la línea (pierde su último signo y lleva una marca de
    abreviatura, un signo fijo de la clave; prueba 34);
  * p_unigrama: probabilidad de cifrar una letra suelta en lugar de una pareja (Naibbe: 17/36);
  * autoclave: si es False, la tabla sale de un naipe (Naibbe original);
  * pesos: pesos de la baraja por tabla (la «clave» de la prueba 37).

Cómo se cortan las líneas (cifrar(unidades, modo)):
  libre      todas las letras seguidas; la línea se cierra al llegar a su longitud (Voynich B);
  palabra    la línea solo se cierra entre palabras del texto llano;
  unidad     cada unidad (frase, entrada) empieza en línea nueva; si no cabe, sigue en la siguiente;
  una_linea  cada unidad ocupa exactamente una línea.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_clave_por_linea as pcp  # noqa: E402

pn, pcl = pcp.pn, pcp.pcl
pe, h3 = pcl.pe, pcl.h3
INICIALES = {t: {g[0] for (e, tt, _), g in pn.TABLAS.items() if tt == t and e in ("unigram", "prefix")}
             for t in pcp.ORDEN_T}
SIGNOS = sorted({c for g in pn.TABLAS.values() for c in g})


class Baraja(pn.Baraja):
    def __init__(self, rs, pesos):
        super().__init__(rs)
        self.pesos = pesos

    def robar(self):
        if not self.cartas:
            self.cartas = [t for t, k in self.pesos.items() for _ in range(k)]
            self.rs.shuffle(self.cartas)
        return self.cartas.pop()


class Escriba:
    def __init__(self, rs, p_copia=0.40, ventana=300, p_local=0.3, p_ini=0.5, p_retoque=0.15, p_mut=0.3,
                 encaje=1, p_abrev=0.0, p_unigrama=pn.P_UNIGRAMA, autoclave=True, pesos=None):
        self.rs = rs
        self.p_copia, self.ventana, self.p_local, self.p_ini = p_copia, ventana, p_local, p_ini
        self.p_retoque, self.p_mut, self.encaje, self.p_abrev = p_retoque, p_mut, encaje, p_abrev
        self.p_unigrama, self.autoclave = p_unigrama, autoclave
        self.baraja = Baraja(rs, pesos or pn.PESOS)
        self.m_pre = pcp.asignar(rs)
        self.marca = rs.choice(SIGNOS)
        self.lineas, self.todas, self.L = [], [], []
        self.largo = h3.rs.choice(h3.LARGOS_B)

    # ------------------------------------------------------------------ piezas
    def tabla(self):
        if not self.autoclave:
            return self.baraja.robar()
        if not self.L:
            return "alpha"
        g = self.L[-1][-1]
        if g not in self.m_pre:          # signo nuevo creado por un retoque: se le asigna una tabla la primera vez
            self.m_pre[g] = self.rs.choices(pcp.NOMBRES_T, [pn.PESOS[t] for t in pcp.NOMBRES_T])[0]
        return self.m_pre[g]

    def _copia(self):
        rs, pos = self.rs, len(self.L)
        previa = self.lineas[-1] if self.lineas else None
        if previa and pos == 0 and rs.random() < self.p_ini:
            w = previa[0]
        elif previa and rs.random() < self.p_local:
            w = previa[min(len(previa) - 1, max(0, pos + rs.choice([-1, 0, 0, 1])))]
        else:
            w = rs.choice(self.todas[-self.ventana:])
        if rs.random() < self.p_retoque:
            w = h3.mutar(w, rs)
            while rs.random() < self.p_mut:
                w = h3.mutar(w, rs)
        return w

    def nula(self):
        w = self._copia()
        if self.encaje > 1:
            validas = INICIALES[self.tabla()] if self.autoclave else None
            for _ in range(self.encaje - 1):
                if validas is None or w[0] in validas:
                    break
                w = self._copia()
        return w

    def poner(self, w):
        self.L.append(w)
        self.todas.append(w)

    def cerrar(self):
        if self.L:
            if self.p_abrev and len(self.L[-1]) > 2 and self.rs.random() < self.p_abrev:
                w = self.L[-1][:-1] + self.marca
                self.L[-1] = w
                self.todas[-1] = w
            self.lineas.append(self.L)
            self.L = []
        self.largo = h3.rs.choice(h3.LARGOS_B)

    def cifrar_letras(self, letras, cortar=True):
        i, rs = 0, self.rs
        while i < len(letras):
            if cortar and len(self.L) >= self.largo:
                self.cerrar()
            if self.todas and rs.random() < self.p_copia:
                self.poner(self.nula())
                continue
            t = self.tabla()
            if i == len(letras) - 1 or rs.random() < self.p_unigrama:
                w = pn.TABLAS[("unigram", t, letras[i])]
                i += 1
            else:
                pre = pn.TABLAS[("prefix", t, letras[i])]
                for _ in range(6):
                    w = pre + pn.TABLAS[("suffix", self.baraja.robar(), letras[i + 1])]
                    if w not in pn.UNIGRAMAS:
                        break
                i += 2
            self.poner(w)

    # ------------------------------------------------------------------ texto completo
    def cifrar(self, unidades, modo="libre"):
        """unidades: lista de listas de palabras limpias (a-z)."""
        if modo == "libre":
            self.cifrar_letras("".join(w for u in unidades for w in u))
        elif modo == "palabra":
            for u in unidades:
                for w in u:
                    if len(self.L) >= self.largo:
                        self.cerrar()
                    self.cifrar_letras(w, cortar=False)
        elif modo in ("unidad", "una_linea"):
            for u in unidades:
                self.cifrar_letras("".join(u), cortar=(modo == "unidad"))
                self.cerrar()
        else:
            raise ValueError(modo)
        self.cerrar()
        return self.lineas


def items_de(lineas, n=10000):
    sel = pe.ventanas(pe.con_paginas(lineas), n, 1)[0]
    return list(zip(sel[2], sel[1]))


def voynich(x, n=10000):
    its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas if m.get("L") == x]
    return [list(zip(pgs, lin)) for _, lin, pgs in pe.ventanas(its, n)]
