"""Prueba 5: AUTOCOPIA MEJORADA.

La autocopia de la prueba 3 (G3) reproducía varias rarezas del Voynich, pero fallaba en la
riqueza del vocabulario (34-36 % de palabras únicas frente al 69 %) y daba palabras algo
largas. Aquí se le añaden tres mecanismos plausibles para un escriba:

  1. Palabras nuevas: con probabilidad p_nueva, en vez de copiar, inventa una palabra con la
     «gramática» del Voynich (prefijo + cuerpo + sufijo, de las tablas de la prueba 3).
  2. Copia lejana con ventana: cuando no copia de cerca, copia de las últimas VENTANA
     palabras, no de todo el texto (el escriba mira unas páginas atrás).
  3. Principio de línea: la primera palabra de cada línea copia, con probabilidad P_INI, la
     primera palabra de la línea anterior.

Regla para que la prueba sea honesta:
  * Calibración SOLO con rasgos de forma: vocabulario, longitud media, repeticiones
    seguidas y % de palabras únicas (G3 se calibró con los tres primeros; el cuarto se
    añade porque era justo su fallo), en una rejilla de p_nueva, p_exacta, p_local, p_linea.
  * VENTANA y P_INI se fijan a priori, sin mirar resultados.
  * Evaluación con medidas estructurales que no entran en la calibración: h2, palabras
    parecidas cerca, orden en la línea, temas y efecto de línea.

Para comparar en igualdad, G3 se vuelve a generar con este mismo código y sus parámetros de
la prueba 3 (sin palabras nuevas, sin ventana, sin principio de línea), y todos los textos
generados se miden con sus propias líneas.

Uso:  python3 -I analisis/hipotesis_autocopia.py <carpeta_proyecto>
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
SEED = 20261213
N = h3.N
VENTANA = 300          # fijado a priori
P_INI = 0.5            # fijado a priori
h3.rs = random.Random(SEED + 1)

lin_B, lin_A = h3.lineas_voynich("B"), h3.lineas_voynich("A")
vB = [w for L in lin_B for w in L]
vA = [w for L in lin_A for w in L]
h3.LARGOS_B = [len(L) for L in lin_B if len(L) >= 3]
LARGOS = [len(L) for L in lin_B]

# tablas de la «gramática» de palabras (las mismas columnas que G2)
_partes = [h3.partir(w) for w in vB]
COLS = [collections.Counter(p[i] for p in _partes) for i in range(3)]
COLS = [(list(c), list(c.values())) for c in COLS]


def inventar(rs):
    while True:
        w = "".join(rs.choices(*COLS[i])[0] for i in range(3))
        if w:
            return w


def autocopia(n, rs, p_nueva, p_exacta, p_local, p_linea, ventana=None, p_ini=0.0, p_mut=0.3):
    """Devuelve (palabras, líneas)."""
    lineas = [list(lin_B[0]), list(lin_B[1])]
    todas = [w for L in lineas for w in L]
    while len(todas) < n:
        nueva = []
        for pos in range(rs.choice(LARGOS)):
            previa = lineas[-1]
            if pos == 0 and rs.random() < p_ini:
                fuente = previa[0]
            elif rs.random() < p_nueva:
                nueva.append(inventar(rs))
                continue
            elif rs.random() < p_local:
                if nueva and rs.random() < p_linea:
                    fuente = nueva[-1]
                else:
                    j = min(len(previa) - 1, max(0, pos + rs.choice([-1, 0, 0, 1])))
                    fuente = previa[j]
            else:
                fuente = rs.choice(todas[-ventana:] if ventana else todas)
            w = fuente
            if rs.random() >= p_exacta:
                w = h3.mutar(w, rs)
                while rs.random() < p_mut:
                    w = h3.mutar(w, rs)
            nueva.append(w)
        lineas.append(nueva)
        todas.extend(nueva)
    return todas[:n], lineas


def efecto_linea(lineas):
    """Distancia de variación total entre la 1.ª letra de las palabras que abren línea y la
    del resto (0 = ninguna diferencia, 1 = totalmente distintas)."""
    ini = collections.Counter(L[0][0] for L in lineas if L)
    resto = collections.Counter(w[0] for L in lineas for w in L[1:])
    ti, tr = sum(ini.values()), sum(resto.values())
    return 0.5 * sum(abs(ini[c] / ti - resto[c] / tr) for c in set(ini) | set(resto))


def recortar(lineas):
    out, k = [], 0
    for L in lineas:
        if k >= N:
            break
        out.append(L)
        k += len(L)
    return out


def basicos(t):
    t = t[:N]
    c = collections.Counter(t)
    return (len(c), sum(map(len, t)) / len(t), 1000 * sum(a == b for a, b in zip(t, t[1:])) / len(t),
            100 * sum(v == 1 for v in c.values()) / len(c))


# ---------------------------------------------------------------------------
# Calibración (sólo vocabulario, longitud, repeticiones y % de palabras únicas)
# ---------------------------------------------------------------------------
obj = basicos(vB)
calib = []
for p_nueva in (0.0, 0.1, 0.2, 0.3, 0.45):
    for p_exacta in (0.25, 0.4, 0.55, 0.7, 0.85):
        for p_local in (0.3, 0.5, 0.7, 0.9):
            for p_linea in (0.0, 0.05, 0.15):
                t, _ = autocopia(N, random.Random(SEED + 2), p_nueva, p_exacta, p_local, p_linea, VENTANA, P_INI)
                b = basicos(t)
                err = sum(abs(x - y) / y for x, y in zip(b, obj))
                calib.append((round(err, 3), p_nueva, p_exacta, p_local, p_linea,
                              b[0], round(b[1], 2), round(b[2], 1), round(b[3], 1)))
calib.sort()
_, P_NUEVA, P_EXACTA, P_LOCAL, P_LINEA = calib[0][:5]
print("objetivo (vocab, long, repes, hapax):", obj)
print("mejores (error, p_nueva, p_exacta, p_local, p_linea, vocab, long, repes, hapax):")
for c in calib[:5]:
    print("  ", c)

# ---------------------------------------------------------------------------
# Evaluación con las medidas que no entran en la calibración
# ---------------------------------------------------------------------------
textos = {"Voynich B (real)": ("Voynich", vB, lin_B), "Voynich A (real)": ("Voynich", vA, lin_A)}
for i in range(3):
    r = random.Random(SEED + 20 + i)
    t, L = autocopia(N, r, 0.0, 0.4, 0.3, 0.0)            # parámetros de G3 en la prueba 3
    textos[f"G3 Autocopia (prueba 3) #{i + 1}"] = ("Generador", t, L)
    t, L = autocopia(N, r, P_NUEVA, P_EXACTA, P_LOCAL, P_LINEA, VENTANA, P_INI)
    textos[f"G4 Autocopia mejorada #{i + 1}"] = ("Generador", t, L)
# lenguas reales como referencia del efecto de línea (cortadas en líneas artificiales)
for nombre, fichero, desde in (("Latín (César)", "pg218_latin_caesar.txt", ["gallia"]),
                               ("Español (Quijote)", "pg2000_es_quijote.txt", ["en", "un", "lugar", "de", "la", "mancha"])):
    t = h3.leer_texto(fichero, desde)[:N]
    textos[nombre] = ("Lengua real", t, h3.en_lineas(t))

filas, muestras = [], {}
for nombre, (tipo, pal, lineas) in textos.items():
    lineas = recortar(lineas)
    m = h3.medir(pal, lineas)
    m["efecto_linea"] = efecto_linea(lineas)
    filas.append({"texto": nombre, "tipo": tipo, **m})
    muestras[nombre] = [" ".join(L) for L in lineas[40:44]]
    print(f"{nombre:32} voc={m['vocab']:5} L={m['long_media']:.2f} rep={m['repes_por_mil']:4.1f} "
          f"hap={m['pct_hapax']:4.1f} h2={m['h2']:.2f} vec={m['vecinos_razon']:.2f} "
          f"ordL={m['orden_en_linea_bits']:.3f} tem={m['temas_bits']:.3f} lin={m['efecto_linea']:.3f}", flush=True)

with (RES / "hipotesis_autocopia.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=filas[0].keys())
    w.writeheader()
    w.writerows(filas)
(RES / "hipotesis_autocopia_muestras.json").write_text(json.dumps(
    {"semilla": SEED, "N": N, "ventana": VENTANA, "p_ini": P_INI,
     "parametros": {"p_nueva": P_NUEVA, "p_exacta": P_EXACTA, "p_local": P_LOCAL, "p_linea": P_LINEA},
     "calibracion_mejores": calib[:10], "muestras": muestras}, ensure_ascii=False, indent=1))

# ---------------------------------------------------------------------------
# Sensibilidad a la ventana (declarada como exploración, no como selección): para cada
# ventana se repite la misma calibración y se mide una réplica.
# ---------------------------------------------------------------------------
sens = []
for ventana in (300, 1000, 3000, None):
    cal = []
    for p_nueva in (0.0, 0.1, 0.2, 0.3, 0.45):
        for p_exacta in (0.25, 0.4, 0.55, 0.7, 0.85):
            for p_local in (0.3, 0.5, 0.7, 0.9):
                for p_linea in (0.0, 0.05, 0.15):
                    t, _ = autocopia(N, random.Random(SEED + 2), p_nueva, p_exacta, p_local, p_linea, ventana, P_INI)
                    b = basicos(t)
                    cal.append((sum(abs(x - y) / y for x, y in zip(b, obj)), p_nueva, p_exacta, p_local, p_linea))
    cal.sort()
    _, a, b_, c, d = cal[0]
    t, L = autocopia(N, random.Random(SEED + 40), a, b_, c, d, ventana, P_INI)
    m = h3.medir(t, recortar(L))
    m["efecto_linea"] = efecto_linea(recortar(L))
    fila = {"ventana": ventana or "todo", "error_calibracion": cal[0][0], "p_nueva": a, "p_exacta": b_,
            "p_local": c, "p_linea": d, **m}
    sens.append(fila)
    print(f"ventana={str(ventana):5} err={cal[0][0]:.2f} p=({a},{b_},{c},{d}) voc={m['vocab']} "
          f"hap={m['pct_hapax']:.1f} vec={m['vecinos_razon']:.2f} tem={m['temas_bits']:.3f} "
          f"lin={m['efecto_linea']:.3f} ordL={m['orden_en_linea_bits']:.3f}", flush=True)
with (RES / "hipotesis_autocopia_sensibilidad.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=sens[0].keys())
    w.writeheader()
    w.writerows(sens)

# ---------------------------------------------------------------------------
# Frontera: para cada proporción de palabras nuevas se calibra el resto (vocabulario,
# longitud y repeticiones, sin el % de palabras únicas) y se miden a la vez riqueza de
# vocabulario y agrupación de palabras parecidas. Ventana: todo el texto.
# ---------------------------------------------------------------------------
frontera = []
obj3 = obj[:3]
for p_nueva in (0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
    cal = []
    for p_exacta in (0.4, 0.55, 0.7, 0.85, 0.95):
        for p_local in (0.3, 0.5, 0.7, 0.9):
            for p_linea in (0.0, 0.05):
                t, _ = autocopia(N, random.Random(SEED + 2), p_nueva, p_exacta, p_local, p_linea, None, P_INI)
                b = basicos(t)[:3]
                cal.append((sum(abs(x - y) / y for x, y in zip(b, obj3)), p_exacta, p_local, p_linea))
    cal.sort()
    _, b_, c, d = cal[0]
    for rep in range(2):
        t, L = autocopia(N, random.Random(SEED + 60 + rep), p_nueva, b_, c, d, None, P_INI)
        m = h3.medir(t, recortar(L))
        frontera.append({"p_nueva": p_nueva, "replica": rep + 1, "error_calibracion": cal[0][0],
                         "p_exacta": b_, "p_local": c, "p_linea": d, **m})
        print(f"p_nueva={p_nueva:.2f} err={cal[0][0]:.2f} voc={m['vocab']} L={m['long_media']:.2f} "
              f"rep={m['repes_por_mil']:.1f} hap={m['pct_hapax']:.1f} vec={m['vecinos_razon']:.2f} "
              f"tem={m['temas_bits']:.3f}", flush=True)
with (RES / "hipotesis_autocopia_frontera.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=frontera[0].keys())
    w.writeheader()
    w.writerows(frontera)
