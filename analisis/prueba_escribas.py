"""Prueba 17: la huella del Voynich por ESCRIBA, sección y cuadernillo.

Hasta ahora la huella (prueba 3) se midió en el manuscrito entero o separado en lenguas A y B. La transliteración
ZL3b marca cada página con su escriba (las cinco manos de Lisa Fagin Davis, 2020: $H), su cuadernillo ($Q), su
sección por el tipo de dibujo ($I) y su lengua de Currier ($L). Si algún escriba, sección o cuadernillo conservara
el orden de las palabras como una lengua real, sería una grieta en la conclusión de que el texto no tiene sintaxis.

Como las medidas dependen del tamaño de la muestra, todo se mide en VENTANAS del mismo tamaño (líneas completas
consecutivas, recortadas a W palabras): W = 2500 para los escribas 1-3 y sus secciones, y W = 500 para poder incluir
los escribas 4 y 5 y todos los cuadernillos. Las mismas ventanas se toman de los 23 textos reales de la prueba 3
(cortados en líneas con las longitudes de Voynich B) y de la autocopia mejorada sin significado (G4, prueba 5).

Medidas por ventana: entropía condicional de letras (h2), repeticiones seguidas por mil, agrupación de palabras
parecidas (razón frente al barajado), información del orden dentro de la línea (bits por encima del barajado dentro de
cada línea) y efecto de inicio de línea (distancia entre la 1.ª letra de las palabras que abren línea y la del resto).

Al hacerlo apareció un problema de la medida de la prueba 3: la ÚLTIMA palabra de cada línea del Voynich es especial
y, al barajar, contamina el resultado. Por eso se añaden tres medidas (en ventanas de 2.500 y 10.000 palabras):
  orden_interior     la de la prueba 3 sin la primera ni la última palabra de cada línea;
  orden_controlado   frente a un barajado que sólo intercambia palabras entre líneas de la misma página, en la misma
                     posición y con el mismo papel en el párrafo (primera, última u otra línea);
  contacto           lo mismo, pero sólo con la última letra de cada palabra y la primera de la siguiente.
Los textos reales y la autocopia se agrupan en «páginas» artificiales de 25 líneas.

Uso:  python3 -I analisis/prueba_escribas.py <carpeta_proyecto>
Escribe resultados/prueba_escribas.csv (una fila por ventana) y resultados/prueba_escribas_resumen.csv.
"""
import collections
import csv
import math
import random
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hipotesis_sin_significado as h3  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261220
h3.rs = random.Random(SEED)
TAMANOS = (2500, 500)
MAX_VENTANAS_REAL = 6          # ventanas por texto real y tamaño

ESCRIBA = {"1": "Escriba 1", "2": "Escriba 2", "3": "Escriba 3", "4": "Escriba 4", "5": "Escriba 5"}
SECCION = {"H": "herbario", "P": "farmacia", "S": "estrellas", "B": "balneológica", "T": "texto", "C": "cosmológica",
           "A": "astronómica", "Z": "zodiaco"}


def lineas_con_meta():
    """Líneas de párrafo con su página y atributos: [(meta, palabras)] en el orden del manuscrito.

    meta lleva además la página («folio») y si la línea abre párrafo («ini», marca <%> o locus @/*) o lo cierra
    («fin», marca <$> o locus =)."""
    out, meta, folio = [], None, None
    for raw in h3.RAW.read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<(f\w+)>\s+<!(.*)>", raw)
        if m:
            folio, meta = m.group(1), dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
            continue
        m = re.match(r"^<f\w+\.\d+,(.)P\w*>\s+(.*)$", raw)
        if m and meta is not None:
            ws = h3.limpiar_eva(m.group(2))
            if ws:
                out.append(({**meta, "folio": folio, "ini": m.group(1) in "@*" or "<%>" in m.group(2),
                             "fin": m.group(1) == "=" or "<$>" in m.group(2)}, ws))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Orden de las palabras sin los extremos de la línea y descontando la posición y la página
# ---------------------------------------------------------------------------------------------------------------
def info_mutua(pares):
    pares = collections.Counter(pares)
    izq, der = collections.Counter(), collections.Counter()
    for (a, b), c in pares.items():
        izq[a] += c
        der[b] += c
    n = sum(pares.values())
    return sum(c / n * math.log2(c * n / (izq[a] * der[b])) for (a, b), c in pares.items())


def todas_las_parejas(a, b):
    return True


def sin_parecidas(a, b):
    """Quita las repeticiones seguidas y las parejas que difieren en una sola letra."""
    return a != b and not h3.dist1(a, b)


def _parejas(lineas, filtro):
    return [p for L in lineas for p in zip(L, L[1:]) if filtro(*p)]


def orden_interior(lineas, filtro=todas_las_parejas, veces=10, rs=None):
    """Como el orden en la línea de la prueba 3, pero sin la primera ni la última palabra de cada línea."""
    rs = rs or h3.rs
    inter = [L[1:-1] for L in lineas if len(L) >= 4]
    base = [info_mutua(_parejas([rs.sample(L, len(L)) for L in inter], filtro)) for _ in range(veces)]
    return info_mutua(_parejas(inter, filtro)) - sum(base) / veces


def orden_controlado(lineas, paginas, filtro=todas_las_parejas, veces=10, rs=None, rasgo=None):
    """Orden interior frente a un barajado que conserva la página, el papel de la línea en el párrafo (primera,
    última, otra) y la posición de cada palabra en la línea: las palabras sólo se intercambian entre líneas de la
    misma página, en la misma posición. Lo que queda es información de qué palabra sigue a cuál."""
    rs = rs or h3.rs
    inter = [(pg, L[1:-1]) for pg, L in zip(paginas, lineas) if len(L) >= 4]
    if rasgo:     # se mide la dependencia entre un rasgo de cada palabra y el de la siguiente (p. ej. letras de contacto)
        filtro_original = filtro

        def _par(ls):
            return [rasgo(a, b) for L in ls for a, b in zip(L, L[1:]) if filtro_original(a, b)]
    else:
        def _par(ls):
            return _parejas(ls, filtro)

    def clave(pg, L, k):
        return (pg, min(k, 7), k == len(L) - 1)
    base = []
    for _ in range(veces):
        cajas = collections.defaultdict(list)
        for pg, L in inter:
            for k, w in enumerate(L):
                cajas[clave(pg, L, k)].append(w)
        for c in cajas.values():
            rs.shuffle(c)
        nuevo = [[cajas[clave(pg, L, k)].pop() for k in range(len(L))] for pg, L in inter]
        base.append(info_mutua(_par(nuevo)))
    return info_mutua(_par([L for _, L in inter])) - sum(base) / veces


def letras_de_contacto(a, b):
    """Última letra de una palabra y primera de la siguiente."""
    return (a[-1], b[0])


def paginas_artificiales(lineas, por_pagina=25):
    """Para textos sin páginas reales: bloques de 25 líneas (unas 9 palabras por línea, como el Voynich)."""
    return [(i // por_pagina, False, False) for i in range(len(lineas))]


def ventanas(items, w, maximo=None):
    """Bloques consecutivos de líneas completas con al menos w palabras. items: [(página, línea)].
    Devuelve [(palabras, líneas, páginas)]."""
    out, act, n = [], [], 0
    for it in items:
        act.append(it)
        n += len(it[1])
        if n >= w:
            out.append(([x for _, L in act for x in L], [L for _, L in act], [pg for pg, _ in act]))
            act, n = [], 0
            if maximo and len(out) >= maximo:
                break
    return out


def efecto_linea(lineas):
    lineas = [L for L in lineas if len(L) >= 2]
    ini = collections.Counter(L[0][0] for L in lineas)
    resto = collections.Counter(w[0] for L in lineas for w in L[1:])
    ti, tr = sum(ini.values()), sum(resto.values())
    return 0.5 * sum(abs(ini[c] / ti - resto[c] / tr) for c in set(ini) | set(resto))


def medir(pal, lineas):
    m = h3.medir(pal, lineas)
    return {"h2": m["h2"], "long_media": m["long_media"], "repes_por_mil": m["repes_por_mil"],
            "vecinos_razon": m["vecinos_razon"], "orden_en_linea_bits": m["orden_en_linea_bits"],
            "efecto_linea": efecto_linea(lineas)}


REALES = [  # los 23 textos reales de la prueba 3, con su inicio
    ("Latín (César)", "pg218_latin_caesar.txt", ["gallia"]),
    ("Español (Quijote)", "pg2000_es_quijote.txt", ["en", "un", "lugar", "de", "la", "mancha"]),
    ("Italiano (Manzoni)", "pg45334_it_promessi_sposi.txt", ["quel", "ramo", "del"]),
    ("Alemán (Fontane)", "pg5323_de_effi_briest.txt", ["in", "front", "des"]),
    ("Inglés (Austen)", "pg1342_en_austen.txt", ["it", "is", "a", "truth"]),
    ("Alemán temprano (Ackermann)", "../derivados/ackermann_texto.txt", ["in", "dem", "buchlein"]),
    ("Alemán medio (Nibelungos)", "../derivados/nibelunge_texto.txt", ["uns", "ist", "in", "alten"]),
    ("Occitano (trovadores)", "../derivados/lommatzsch_texto.txt", ["guilhem", "comte", "de", "peitieu"]),
    ("Italiano antiguo (Dante)", "../derivados/dante_texto.txt", ["nel", "mezzo", "del", "cammin"]),
    ("Italiano antiguo (Boccaccio)", "../derivados/boccaccio_texto.txt", ["solone", "il", "cui", "petto"]),
    ("Hebreo (Albo)", "../derivados/albo_ikkarim_texto.txt", ["lmh", "vhyth", "hhcljh"]),
    ("Hebreo (Nissim de Gerona)", "../derivados/ran_derashot_texto.txt", ["bravyt", "bra", "alqym"]),
    ("Árabe (Ibn Battuta)", "../derivados/ibnbattuta_rihla_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "uyla"]),
    ("Árabe (Ibn al-Baytar)", "../derivados/ibnbaytar_jami_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "alhmd"]),
    ("Catalán (Muntaner)", "../derivados/muntaner_texto.txt", ["en", "nom", "de", "nostre", "senyor", "ver"]),
    ("Catalán (Curial e Güelfa)", "../derivados/curial_texto.txt", ["quant", "es", "gran", "lo", "perill"]),
    ("Veneciano antiguo", "../derivados/ulrich_veneciano_texto.txt", ["fradeli", "karissimi", "lo", "nostro"]),
    ("Milanés antiguo", "../derivados/bonvesin_milanes_texto.txt", ["in", "nome", "de", "vesu", "cristo"]),
    ("Piamontés antiguo", "../derivados/sermoni_piemontes_texto.txt", ["les", "defmes", "e", "les"]),
    ("Alemánico (Justinger)", "../derivados/justinger_bernes_texto.txt", ["der", "anefang", "dis", "buches"]),
    ("Romanche (Chiampel)", "../derivados/chiampel_romanche_texto.txt", ["vn", "cudesch", "da", "psalms"]),
    ("Turco anatolio (Dede Korkut)", "../derivados/dede_korkut_texto.txt", ["hanqm", "hey", "bir", "gun"]),
    ("Turco anatolio en verso", "../derivados/turco_verso_texto.txt", ["zikr", "i", "bismillahi", "rahmani"]),
    ("Persa (Saadi)", "../derivados/golestan_saadi_texto.txt", ["bsm", "alle", "alrhmn", "alrhim"]),
    ("Persa (Hafez)", "../derivados/hafez_divan_texto.txt", ["cd", "orye", "zmin"]),
    ("Chagatai (Sayf Sarayi)", "../derivados/sayfi_gulistan_texto.txt", ["iliq", "yoz", "kunlarinda"]),
]


def medir_orden(lineas, paginas):
    return {"orden_interior_bits": orden_interior(lineas),
            "orden_controlado_bits": orden_controlado(lineas, paginas),
            "orden_controlado_sin_parecidas_bits": orden_controlado(lineas, paginas, sin_parecidas),
            "contacto_bits": orden_controlado(lineas, paginas, rasgo=letras_de_contacto)}


def cargar_autocopia():
    """Funciones de la prueba 5 (sin ejecutar su calibración)."""
    f = Path(__file__).resolve().parent / "hipotesis_autocopia.py"
    src = f.read_text(encoding="utf-8")
    g = {"__name__": "autocopia", "__file__": str(f)}
    argv, rs = sys.argv, h3.rs
    sys.argv = ["x", str(ROOT)]
    exec(compile(src[:src.index("# ---------------------------------------------------------------------------\n# Calibración")],
                 "hipotesis_autocopia.py", "exec"), g)
    sys.argv, h3.rs = argv, rs
    return g


def con_paginas(lineas):
    return list(zip(paginas_artificiales(lineas), lineas))


if __name__ == "__main__":
    todas = lineas_con_meta()
    h3.LARGOS_B = [len(L) for m, L in todas if m.get("L") == "B" and len(L) >= 3]
    AC = cargar_autocopia()
    reales = {nombre: h3.leer_texto(f, d) for nombre, f, d in REALES}
    autocopias = []
    for i in range(3):
        _, L = AC["autocopia"](12000, random.Random(SEED + 100 + i), 0.45, 0.85, 0.3, 0.0, 300, 0.5)
        autocopias.append(L[2:])

    def item(m, L):
        return ((m["folio"], m["ini"], m["fin"]), L)

    grupos = collections.OrderedDict()   # (tipo, nombre) -> [(página, línea)] en orden
    for m, L in todas:
        e = ESCRIBA.get(m.get("H"))
        if not e:
            continue
        grupos.setdefault(("Escriba", e), []).append(item(m, L))
        grupos.setdefault(("Escriba y sección", f"{e}, {SECCION.get(m.get('I'), m.get('I'))} ({m.get('L', '?')})"), []).append(item(m, L))
        grupos.setdefault(("Cuadernillo", f"Cuadernillo {m.get('Q')} ({e[-1]})"), []).append(item(m, L))

    filas = []

    def anotar(tipo, nombre, w, pal, lineas, paginas, k):
        m = medir(pal, lineas)
        if w >= 2500:
            m.update(medir_orden(lineas, paginas))
        filas.append({"tipo": tipo, "grupo": nombre, "W": w, "ventana": k + 1, **m})

    # 1) ventanas de 10.000, 2.500 y 500 palabras
    for w in (10000,) + TAMANOS:
        h3.rs = random.Random(SEED + w)
        if w == 10000:
            vgrupos = {("Lengua de Currier", f"Voynich {x}"): [item(m, L) for m, L in todas if m.get("L") == x] for x in "AB"}
        else:
            vgrupos = {k: v for k, v in grupos.items() if not (w == 2500 and k[0] == "Cuadernillo")}
        for (tipo, nombre), items in vgrupos.items():
            for k, (pal, lin, pgs) in enumerate(ventanas(items, w)):
                anotar(tipo, nombre, w, pal, lin, pgs, k)
        maxv = 1 if w == 10000 else MAX_VENTANAS_REAL
        for nombre, pal in reales.items():
            lin = h3.en_lineas(pal[:w * maxv + 50])
            for k, (p, L, pgs) in enumerate(ventanas(con_paginas(lin), w, maxv)):
                anotar("Lengua real", nombre, w, p, L, pgs, k)
        for i, L in enumerate(autocopias):
            for k, (p, LL, pgs) in enumerate(ventanas(con_paginas(L), w, 1 if w == 10000 else 2)):
                anotar("Sin significado", f"Autocopia G4 #{i + 1}", w, p, LL, pgs, k)
        print(f"W={w}: {sum(f['W'] == w for f in filas)} ventanas", flush=True)

    with (RES / "prueba_escribas.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(dict.fromkeys(c for f in filas for c in f)))
        wr.writeheader()
        wr.writerows(filas)

    # resumen por grupo
    medidas = ["h2", "repes_por_mil", "vecinos_razon", "efecto_linea", "orden_en_linea_bits", "orden_interior_bits",
               "orden_controlado_bits", "orden_controlado_sin_parecidas_bits", "contacto_bits"]
    resumen = []
    for w in (10000,) + TAMANOS:
        for (tipo, nombre) in dict.fromkeys((f["tipo"], f["grupo"]) for f in filas if f["W"] == w):
            vs = [f for f in filas if f["W"] == w and f["grupo"] == nombre]
            fila = {"W": w, "tipo": tipo, "grupo": nombre, "ventanas": len(vs)}
            for c in medidas:
                if c in vs[0]:
                    fila[c] = statistics.mean(f[c] for f in vs)
                    fila[c + "_min"] = min(f[c] for f in vs)
                    fila[c + "_max"] = max(f[c] for f in vs)
            resumen.append(fila)
            print(f"W={w:5} {tipo:18} {nombre:36} n={len(vs):2} " + " ".join(
                f"{c.replace('orden_', 'o_').replace('_bits', '')[:14]}={fila[c]:+.3f}" for c in medidas if c in fila), flush=True)
    with (RES / "prueba_escribas_resumen.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(dict.fromkeys(c for f in resumen for c in f)))
        wr.writeheader()
        wr.writerows(resumen)
