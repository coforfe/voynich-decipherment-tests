"""Prueba 50: EL ESCRIBA CON UNA REGLA DE ALTERNANCIA EN LA INICIAL DE LÍNEA.

La prueba 47 mostró que en el Voynich la primera letra de una línea depende de la de la línea anterior (0,09-0,15 bits)
y que la repetición se evita: hay de 6 a 14 puntos menos de líneas seguidas con la misma inicial que en un barajado.
La prueba 48 vio que el mejor escriba de la prueba 36 también enlaza las iniciales, pero al revés, repitiéndolas (de
+4 a +17 puntos), sobre todo porque a menudo empieza la línea copiando la primera palabra de la anterior (p_ini) y
porque la clave vuelve a «alpha» en cada línea.

Variantes, aplicadas a los 5 escribas de la prueba 36 cifrando César y Dante (texto y semillas nuevas):
  E0  el escriba tal cual (referencia);
  E1  sin copiar la primera palabra de la línea anterior (p_ini = 0);
  E2  regla de alternancia: si la primera palabra de la línea empezaría con la misma letra que la de la línea anterior,
      el escriba pone delante una palabra de relleno (copiada, como sus otras nulas) que empiece por otra letra; se
      aplica con probabilidad 0,5 (E2a) o siempre (E2b);
  E2c la misma regla con probabilidad 0,75 (a medio camino; no es un ajuste fino);
  E3  E1 + E2b;
  E4  clave encadenada: la tabla de la primera palabra de cada línea no es «alpha», sino la que la autoclave asigna a la
      primera letra de la línea anterior (el enlace sale del propio cifrado, sin regla añadida);
  E5  E4 + E1;
  E6  combinación: clave encadenada en la mitad de las líneas + alternancia con probabilidad 0,75, sin copiar la primera
      palabra. Elegida a ojo DESPUÉS de ver E0-E5 (no es una predicción independiente);
  E7  otra regla, también pensada después de ver E0-E6: si la línea empezaría con la misma letra que la anterior, el
      escriba cambia ese signo por un sustituto fijo (el mismo siempre para cada letra, elegido al azar la primera vez):
      evita la repetición y a la vez crea parejas preferidas; siempre (E7a) o con probabilidad 0,75 (E7b), sin copiar
      la primera palabra.
Medidas: enlace de iniciales (y a dos líneas), puntos de diferencia en la misma inicial (pruebas 39 y 47), el enlace que
queda al quitar las parejas con la misma inicial (si la alternancia lo explica todo, ≈ 0), parejas de iniciales más
frecuentes, y los 12 rasgos de la prueba 36 dentro de sus bandas.

Uso:  python3 -I analisis/prueba_alternancia_iniciales.py <carpeta_proyecto>
"""
import collections
import csv
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402
import prueba_escriba_secciones as pes  # noqa: E402
import prueba_iniciales_secciones as pis  # noqa: E402
import prueba_tablero_busqueda as tb  # noqa: E402

pcp, pn, pcl, pe, h3 = ec.pcp, ec.pn, ec.pcl, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261250
pis.VECES = 100


class EscribaAlterna(ec.Escriba):
    def __init__(self, rs, p_alt=0.0, encadenada=False, p_enc=1.0, p_cambio=0.0, **kw):
        super().__init__(rs, **kw)
        self.p_alt, self.encadenada, self.p_enc, self.p_cambio = p_alt, encadenada, p_enc, p_cambio
        self._enc_linea = None
        self.cambio = {}                     # E7: sustituto fijo de cada inicial, elegido la primera vez que hace falta

    def tabla(self):
        if self.encadenada and not self.L:   # se decide una vez por línea si su inicio va encadenado
            if self._enc_linea is None:
                self._enc_linea = self.rs.random() < self.p_enc
        else:
            self._enc_linea = None
        if self.encadenada and self._enc_linea and self.autoclave and not self.L and self.lineas:
            g = self.lineas[-1][0][0]
            if g not in self.m_pre:
                self.m_pre[g] = self.rs.choices(pcp.NOMBRES_T, [pn.PESOS[t] for t in pcp.NOMBRES_T])[0]
            return self.m_pre[g]
        return super().tabla()

    def poner(self, w):
        if not self.L and self.lineas and self.p_cambio and w[0] == self.lineas[-1][0][0] and self.rs.random() < self.p_cambio:
            g = w[0]
            if g not in self.cambio:
                otras = sorted({x[0] for x in self.todas if x[0] != g})
                self.cambio[g] = self.rs.choice(otras)
            w = self.cambio[g] + w[1:]
        if not self.L and self.lineas and self.p_alt and w[0] == self.lineas[-1][0][0] and self.rs.random() < self.p_alt:
            for _ in range(20):
                n = self._copia()
                if n[0] != w[0]:
                    super().poner(n)
                    break
        super().poner(w)


VARIANTES = [("E0", "Escriba de la prueba 36", {}), ("E1", "Sin copiar la primera palabra", {"p_ini": 0.0}),
             ("E2a", "Alternancia con relleno (p = 0,5)", {"p_alt": 0.5}), ("E2b", "Alternancia con relleno (siempre)", {"p_alt": 1.0}),
             ("E2c", "Alternancia con relleno (p = 0,75)", {"p_alt": 0.75}),
             ("E3", "Sin copiar + alternancia (siempre)", {"p_ini": 0.0, "p_alt": 1.0}),
             ("E4", "Clave encadenada entre inicios de línea", {"encadenada": True}),
             ("E5", "Clave encadenada, sin copiar", {"encadenada": True, "p_ini": 0.0}),
             ("E6", "Encadenada (p = 0,5) + alternancia (0,75), sin copiar",
              {"encadenada": True, "p_enc": 0.5, "p_alt": 0.75, "p_ini": 0.0}),
             ("E7a", "Cambio fijo de la inicial repetida (siempre), sin copiar", {"p_cambio": 1.0, "p_ini": 0.0}),
             ("E7b", "Cambio fijo de la inicial repetida (p = 0,75), sin copiar", {"p_cambio": 0.75, "p_ini": 0.0})]


def generar(p, extra, pal, rs):
    kw = {k: v for k, v in p.items() if k != "modo"}
    kw.update(extra)
    return ec.items_de(EscribaAlterna(rs, **kw).cifrar([pal], p["modo"]))


def enlace_sin_iguales(items, rs, veces=100):
    """Enlace de iniciales solo con las parejas de inicial distinta (en el real y en cada barajado dentro de la página).
    Si la alternancia lo explicara todo, sería ≈ 0."""
    par = pis.parejas(items)
    real = pe.info_mutua([(a, b) for _, a, b in par if a != b])
    cajas = collections.defaultdict(list)
    for pg, _, b in par:
        cajas[pg].append(b)
    bases = []
    for _ in range(veces):
        copia = {k: rs.sample(v, len(v)) for k, v in cajas.items()}
        bar = [(a, copia[pg].pop()) for pg, a, _ in par]
        bases.append(pe.info_mutua([(a, b) for a, b in bar if a != b]))
    return real - statistics.mean(bases), (real - statistics.mean(bases)) / statistics.stdev(bases)


def parejas_top(items, k=3):
    par = pis.parejas(items)
    c = collections.Counter((a, b) for _, a, b in par)
    return ", ".join(f"{a}→{b}" for (a, b), _ in c.most_common(k))


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    B = tb.bandas(random.Random(SEED + 2))
    cand = {}
    for r in csv.DictReader((RES / "prueba_busqueda_comprobacion.csv").open(encoding="utf-8")):
        cand.setdefault(r["candidato"], {k: (r[k] if k == "modo" else int(r[k]) if k in ("ventana", "encaje") else float(r[k]))
                                         for k in pes.PARAMS})
    reales = {n: (f, d) for n, f, d in pe.REALES}
    textos = {t: [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales[n])[:9000]) if w]
              for t, n in (("César", "Latín (César)"), ("Dante", "Italiano antiguo (Dante)"))}
    filas = []
    for x in "AB":
        for i, its in enumerate(ec.voynich(x)):
            m = pcp.medir(its, rs)
            filas.append({"variante": "Voynich", "nombre": f"Voynich {x} #{i + 1}", "candidato": "", "texto": "",
                          **pes.nuevos(its, rs), **dict(zip(("sin_iguales_bits", "sin_iguales_z"), enlace_sin_iguales(its, rs))),
                          "dentro": sum(tb.dentro(m, B).values()),
                          "fuera": ",".join(k for k, v in tb.dentro(m, B).items() if not v), "parejas_top": parejas_top(its)})
    for cod, nombre, extra in VARIANTES:
        for c, p in cand.items():
            for t, pal in textos.items():
                its = generar(p, extra, pal, random.Random(SEED + 100 + 10 * int(c) + len(t)))
                m = pcp.medir(its, rs)
                d = tb.dentro(m, B)
                filas.append({"variante": cod, "nombre": nombre, "candidato": c, "texto": t, **pes.nuevos(its, rs),
                              **dict(zip(("sin_iguales_bits", "sin_iguales_z"), enlace_sin_iguales(its, rs))),
                              "dentro": sum(d.values()), "fuera": ",".join(k for k, v in d.items() if not v),
                              "parejas_top": parejas_top(its)})
        sub = [f for f in filas if f["variante"] == cod]
        print(f"{cod:4} {nombre:42} enlace {min(f['iniciales_bits'] for f in sub):+.3f}..{max(f['iniciales_bits'] for f in sub):+.3f}"
              f"  a2 {statistics.mean(f['iniciales_a2_bits'] for f in sub):+.3f}"
              f"  misma {min(f['misma_inicial_dif'] for f in sub):+.1f}..{max(f['misma_inicial_dif'] for f in sub):+.1f}"
              f"  sin iguales {statistics.mean(f['sin_iguales_bits'] for f in sub):+.3f} (z {statistics.mean(f['sin_iguales_z'] for f in sub):+.1f})"
              f"  dentro {statistics.mean(f['dentro'] for f in sub):.1f}/12 ({min(f['dentro'] for f in sub)}-{max(f['dentro'] for f in sub)})",
              flush=True)
    v = [f for f in filas if f["variante"] == "Voynich"]
    print("Voynich", [(f["nombre"], round(f["iniciales_bits"], 3), round(f["misma_inicial_dif"], 1), round(f["sin_iguales_bits"], 3),
                       round(f["sin_iguales_z"], 1), f["dentro"], f["parejas_top"]) for f in v])
    with (RES / "prueba_alternancia_iniciales.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print("FIN")
