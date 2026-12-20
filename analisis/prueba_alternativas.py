"""Prueba 7: CIFRADOS Y DISFRACES DE LA ÉPOCA.

El pergamino se ha datado por radiocarbono en 1404-1438. ¿Puede una lengua real, disfrazada
con algún procedimiento conocido entonces, dar la huella del Voynich? Las pruebas 1, 2 y 4 ya
cubren la sustitución simple, los homófonos con grupos de glifos y los códigos de sílabas y
de palabras. Aquí se aplican siete procedimientos más a cinco textos reales y se mide la
misma huella que en las pruebas 3 y 5:

  T1  Sin vocales (abyad): se quitan las vocales salvo la primera letra de la palabra,
      como en las escrituras semíticas.
  T2  Abreviaturas: las palabras de más de 4 letras se reducen a sus 3 primeras letras y
      la última, como en las abreviaturas medievales.
  T3  Espacios falsos: se quitan los espacios y se vuelven a poner al azar con la
      distribución de longitudes de palabra del Voynich B. Los «espacios» ya no separan
      palabras de la lengua.
  T4  Orden revuelto: las palabras se barajan dentro de cada línea (un cifrado por
      transposición). Esto anula el orden en la línea por construcción.
  T5  Palabras nulas: cada palabra se cifra con una palabra del Voynich B (código uno a uno
      por frecuencia) y entre ellas se intercalan palabras nulas, copiadas (a veces con un
      cambio) de las 10 anteriores. La proporción de nulas se calibra solo con las
      repeticiones seguidas del Voynich B; el resto de rasgos queda fuera de la calibración.
      Es un nomenclátor (código de palabras de las cancillerías italianas) con nulas.
  T6  Una palabra por letra con homófonos: cada letra del texto, sin espacios, se escribe con
      una palabra del Voynich B elegida entre varias (más para las letras frecuentes, como los
      homófonos de las vocales en la cifra de Mantua de 1401). El número de homófonos se
      calibra solo con el vocabulario del Voynich B.
  T7  Polialfabético tipo Alberti (1467, algo posterior): sustitución de letras cuyo alfabeto
      cambia cada 3 palabras, con 4 alfabetos.

Uso:  python3 -I analisis/prueba_alternativas.py <carpeta_proyecto>
"""
import collections
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hipotesis_sin_significado as h3  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261215
N = h3.N
rs = random.Random(SEED)
h3.rs = random.Random(SEED + 1)

lin_B, lin_A = h3.lineas_voynich("B"), h3.lineas_voynich("A")
vB = [w for L in lin_B for w in L]
vA = [w for L in lin_A for w in L]
h3.LARGOS_B = [len(L) for L in lin_B if len(L) >= 3]
LONG_B = [len(w) for w in vB]

LENGUAS = {
    "Latín (César)": ("pg218_latin_caesar.txt", ["gallia"]),
    "Español (Quijote)": ("pg2000_es_quijote.txt", ["en", "un", "lugar", "de", "la", "mancha"]),
    "Italiano (Manzoni)": ("pg45334_it_promessi_sposi.txt", ["quel", "ramo", "del"]),
    "Alemán (Fontane)": ("pg5323_de_effi_briest.txt", ["in", "front", "des"]),
    "Inglés (Austen)": ("pg1342_en_austen.txt", ["it", "is", "a", "truth"]),
    # alemán medieval, añadido el 2026-12-10 al final para no alterar las filas anteriores
    "Alemán temprano (Ackermann, h. 1400)": ("../derivados/ackermann_texto.txt", ["in", "dem", "buchlein"]),
    "Alemán medio (Nibelungos, h. 1200)": ("../derivados/nibelunge_texto.txt", ["uns", "ist", "in", "alten"]),
    # lenguas romances medievales, añadidas el 2026-12-10 al final
    "Occitano (trovadores, h. 1100-1290)": ("../derivados/lommatzsch_texto.txt", ["guilhem", "comte", "de", "peitieu"]),
    "Italiano antiguo (Dante, h. 1310)": ("../derivados/dante_texto.txt", ["nel", "mezzo", "del", "cammin"]),
    "Italiano antiguo (Boccaccio, h. 1360)": ("../derivados/boccaccio_texto.txt", ["solone", "il", "cui", "petto"]),
    # hebreo medieval transliterado, añadido el 2026-12-10 al final
    "Hebreo (Albo, 1425)": ("../derivados/albo_ikkarim_texto.txt", ["lmh", "vhyth", "hhcljh"]),
    "Hebreo (Nissim de Gerona, s. XIV)": ("../derivados/ran_derashot_texto.txt", ["bravyt", "bra", "alqym"]),
    # árabe medieval transliterado, añadido el 2026-12-10 al final
    "Árabe (Ibn Battuta, 1355)": ("../derivados/ibnbattuta_rihla_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "uyla"]),
    "Árabe (Ibn al-Baytar, h. 1240)": ("../derivados/ibnbaytar_jami_texto.txt", ["bsm", "alle", "alrhmn", "alrhim", "alhmd"]),
    # catalán medieval, añadido el 2026-12-10 al final
    "Catalán (Muntaner, h. 1325)": ("../derivados/muntaner_texto.txt", ["en", "nom", "de", "nostre", "senyor", "ver"]),
    "Catalán (Curial e Güelfa, h. 1440)": ("../derivados/curial_texto.txt", ["quant", "es", "gran", "lo", "perill"]),
    # dialectos medievales del norte de Italia (OCR), añadidos el 2026-12-10 al final
    "Veneciano antiguo (Trattati, h. 1300)": ("../derivados/ulrich_veneciano_texto.txt", ["fradeli", "karissimi", "lo", "nostro"]),
    "Milanés antiguo (Bonvesin, h. 1280)": ("../derivados/bonvesin_milanes_texto.txt", ["in", "nome", "de", "vesu", "cristo"]),
    # arco alpino (OCR), añadidos el 2026-12-10 al final
    "Piamontés antiguo (Sermoni subalpini, h. 1200)": ("../derivados/sermoni_piemontes_texto.txt", ["les", "defmes", "e", "les"]),
    "Alemánico (Justinger, h. 1420)": ("../derivados/justinger_bernes_texto.txt", ["der", "anefang", "dis", "buches"]),
    "Romanche (Chiampel, 1562)": ("../derivados/chiampel_romanche_texto.txt", ["vn", "cudesch", "da", "psalms"]),
    # turco anatolio antiguo (la «ı» sin punto se escribe «q»), añadido el 2026-12-18 al final
    "Turco anatolio (Dede Korkut, s. XV)": ("../derivados/dede_korkut_texto.txt", ["hanqm", "hey", "bir", "gun"]),
    "Turco anatolio en verso (Ahmedî y S. Çelebi, 1390-1409)": ("../derivados/turco_verso_texto.txt", ["zikr", "i", "bismillahi", "rahmani"]),
}
VOCALES = set("aeiou")


def efecto_linea(lineas):
    """Igual que en la prueba 5: diferencia (0-1) entre la 1.ª letra de las palabras que abren
    línea y la del resto."""
    ini = collections.Counter(L[0][0] for L in lineas if L)
    resto = collections.Counter(w[0] for L in lineas for w in L[1:])
    ti, tr = sum(ini.values()), sum(resto.values())
    return 0.5 * sum(abs(ini[c] / ti - resto[c] / tr) for c in sorted(set(ini) | set(resto)))


# ---------------------------------------------------------------------------
# Transformaciones
# ---------------------------------------------------------------------------
def sin_vocales(pal):
    return [w[0] + "".join(c for c in w[1:] if c not in VOCALES) for w in pal]


def abreviar(pal):
    return [w[:3] + w[-1] if len(w) > 4 else w for w in pal]


def espacios_falsos(pal, rs):
    letras = "".join(pal)
    out, i = [], 0
    while i < len(letras):
        k = rs.choice(LONG_B)
        out.append(letras[i:i + k])
        i += k
    return out


def revolver_lineas(lineas, rs):
    out = []
    for L in lineas:
        L = L[:]
        rs.shuffle(L)
        out.append(L)
    return out


def reserva(n, r):
    """Palabras del Voynich B por frecuencia; si faltan, variantes inventadas."""
    tipos_v = [w for w, _ in collections.Counter(vB).most_common()]
    usadas = set(tipos_v)
    while len(tipos_v) < n:
        nueva = h3.mutar(r.choice(tipos_v), r)
        if nueva not in usadas:
            usadas.add(nueva)
            tipos_v.append(nueva)
    return tipos_v


def codigo_voynich(pal):
    """Código uno a uno: la palabra k-ésima más frecuente de la lengua pasa a ser la k-ésima
    más frecuente del Voynich B. Si faltan palabras del Voynich, se inventan variantes."""
    tipos_l = [w for w, _ in collections.Counter(pal).most_common()]
    tipos_v = reserva(len(tipos_l), random.Random(SEED + 2))
    tabla = dict(zip(tipos_l, tipos_v))
    return [tabla[w] for w in pal]


def con_nulas(cod, q, rs, p_exacta=0.5):
    """Antes de cada palabra real, con probabilidad q, se intercala una nula copiada de las 10
    palabras anteriores (exacta con probabilidad p_exacta, si no con un cambio)."""
    out = []
    for w in cod:
        while out and rs.random() < q:
            v = rs.choice(out[-10:])
            out.append(v if rs.random() < p_exacta else h3.mutar(v, rs))
        out.append(w)
        if len(out) >= N:
            break
    return out[:N]


def una_palabra_por_letra(pal, rs, objetivo_vocab):
    """T6. Devuelve (texto, k) con k = homófonos por cada 1 % de frecuencia de la letra."""
    letras = "".join(pal)[:N]
    frec = collections.Counter(letras)
    tipos_v = reserva(20000, random.Random(SEED + 5))

    def generar(k, r):
        cods, i = {}, 0
        for c, f in frec.most_common():
            n = max(1, round(k * 100 * f / len(letras)))
            cods[c] = tipos_v[i:i + n]
            i += n
        return [r.choice(cods[c]) for c in letras]

    lo, hi = 0.05, 100.0
    for _ in range(14):
        k = (lo + hi) / 2
        v = len(set(generar(k, random.Random(SEED + 3))))
        lo, hi = (k, hi) if v < objetivo_vocab else (lo, k)
    k = (lo + hi) / 2
    return generar(k, rs), k


def alberti(pal, alfabetos=4, cada=3):
    """T7. Alfabeto desplazado que cambia cada `cada` palabras."""
    abc = "abcdefghijklmnopqrstuvwxyz"
    r = random.Random(SEED + 4)
    claves = []
    for _ in range(alfabetos):
        x = list(abc)
        r.shuffle(x)
        claves.append(dict(zip(abc, x)))
    return ["".join(claves[(i // cada) % alfabetos][c] for c in w) for i, w in enumerate(pal)]


def repes(t):
    return 1000 * sum(a == b for a, b in zip(t, t[1:])) / len(t)


# ---------------------------------------------------------------------------
# Experimento
# ---------------------------------------------------------------------------
filas, muestras, calib = [], {}, {}


def registrar(texto, tipo, lengua, pal, lineas=None):
    pal = pal[:N]
    if lineas is None:
        lineas = h3.en_lineas(pal)
    m = h3.medir(pal, lineas)
    sel, k = [], 0                 # las mismas líneas que usa medir
    for L in lineas:
        if k >= N:
            break
        sel.append(L)
        k += len(L)
    m["efecto_linea"] = efecto_linea(sel)
    fila = {"texto": texto, "tipo": tipo, "lengua": lengua, **m}
    filas.append(fila)
    muestras[f"{texto} · {lengua}"] = " ".join(pal[:40])
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in fila.items()}, flush=True)


registrar("Voynich B (líneas reales)", "Voynich", "—", vB, lin_B)
registrar("Voynich A (líneas reales)", "Voynich", "—", vA, lin_A)
registrar("Voynich B (pseudolíneas)", "Voynich", "—", vB)
registrar("Voynich A (pseudolíneas)", "Voynich", "—", vA)

def hapax(t):
    c = collections.Counter(t[:N])
    return 100 * sum(v == 1 for v in c.values()) / len(c)


objetivo = repes(vB[:N])
obj_hapax = hapax(vB)
for lengua, (fich, desde) in LENGUAS.items():
    pal = h3.leer_texto(fich, desde)[:3 * N]
    registrar("Texto original", "Lengua real", lengua, pal)
    registrar("T1 Sin vocales", "Transformación", lengua, sin_vocales(pal))
    registrar("T2 Abreviaturas", "Transformación", lengua, abreviar(pal))
    registrar("T3 Espacios falsos", "Transformación", lengua, espacios_falsos(pal, rs))
    lin = revolver_lineas(h3.en_lineas(pal[:N]), rs)
    registrar("T4 Orden revuelto en la línea", "Transformación", lengua, [w for L in lin for w in L], lin)
    cod = codigo_voynich(pal)
    # calibración de q y p_exacta sólo con rasgos de forma: repeticiones seguidas y % de
    # palabras únicas (media de 2 réplicas). El resto de rasgos queda fuera.
    mejor = None
    for q in [i / 20 for i in range(1, 17)]:
        for pe in (0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7):
            ts = [con_nulas(cod, q, random.Random(SEED + 100 + j), pe) for j in range(2)]
            r = sum(map(repes, ts)) / 2
            hp = sum(hapax(t) for t in ts) / 2
            err = ((r - objetivo) / objetivo) ** 2 + ((hp - obj_hapax) / obj_hapax) ** 2
            if mejor is None or err < mejor[0]:
                mejor = (err, q, pe, r, hp)
    calib[lengua] = {"q": mejor[1], "p_exacta": mejor[2], "repes_calibracion": mejor[3], "hapax_calibracion": mejor[4]}
    print("calibración", lengua, calib[lengua], flush=True)
    registrar("T5 Nomenclátor con nulas", "Transformación", lengua, con_nulas(cod, mejor[1], rs, mejor[2]))
    # ¿y si solo se calibra con las repeticiones, como en la primera versión? (q y p_exacta = 0,5)
    calib[lengua]["frontera"] = []
    for q in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        t = con_nulas(cod, q, random.Random(SEED + 200), 0.3)
        lin = h3.en_lineas(t)
        calib[lengua]["frontera"].append({"q": q, "repes": repes(t), "hapax": hapax(t),
                                          "vecinos": h3.medir(t, lin)["vecinos_razon"],
                                          "orden_en_linea": h3.orden_en_linea(lin)})
    t6, k6 = una_palabra_por_letra(pal, rs, len(set(vB[:N])))
    calib[lengua]["homofonos_por_1pct"] = k6
    print("T6 k =", round(k6, 3), flush=True)
    registrar("T6 Una palabra por letra con homófonos", "Transformación", lengua, t6)
    registrar("T7 Polialfabético tipo Alberti", "Transformación", lengua, alberti(pal))

with (RES / "prueba_alternativas.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
(RES / "prueba_alternativas_muestras.json").write_text(json.dumps(
    {"semilla": SEED, "objetivo_repes": objetivo, "calibracion_nulas": calib, "muestras": muestras},
    ensure_ascii=False, indent=1))
print("FIN")
