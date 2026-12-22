"""Construye docs/pruebas.csv: una fila por prueba, legible por programa.

Lee el registro (informe_voynich.md), las tablas de pruebas de README.es.md y README.md y los títulos de los
informes HTML. No ejecuta ninguna prueba. Volver a ejecutarlo tras cada prueba nueva (después de generar_informes.py).

Uso:  python3 -I analisis/construir_indice_pruebas.py <carpeta_proyecto>
Salida: docs/pruebas.csv (UTF-8, separador coma)
"""
import csv
import html
import itertools
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
MD = (ROOT / "informe_voynich.md").read_text(encoding="utf-8")
LINEAS = MD.splitlines()

UNIDADES = ["", "primera", "segunda", "tercera", "cuarta", "quinta", "sexta", "séptima", "octava", "novena"]
DECENAS = ["", "décima", "vigésima", "trigésima", "cuadragésima", "quincuagésima", "sexagésima",
           "septuagésima", "octogésima", "nonagésima"]
ESPECIALES = {11: "undécima", 12: "duodécima"}


def ordinal(n):
    """Ordinal femenino tal como lo escribe el registro (p. ej. «Vigesimoctava», «Trigésima primera»)."""
    if n in ESPECIALES:
        return ESPECIALES[n]
    if 100 <= n < 200:                       # centésima, centésima primera…
        return ("centésima " + ordinal(n - 100)).strip() if n > 100 else "centésima"
    d, u = divmod(n, 10)
    if d == 0:
        return UNIDADES[u]
    if u == 0:
        return DECENAS[d]
    if d in (1, 2):
        pref = "decimo" if d == 1 else "vigesimo"
        uni = UNIDADES[u]
        if uni.startswith("o"):  # decimoctava, vigesimoctava
            pref = pref[:-1]
        return pref + uni
    return f"{DECENAS[d]} {UNIDADES[u]}"


# Encabezados que no siguen el patrón «<Ordinal> prueba».
ENCABEZADO_FIJO = {
    1: "## El intento de descifrado",
    2: "## Segunda hipótesis",
    3: "## Tercera hipótesis",
    4: "## Cuarta hipótesis",
    62: "### Sexagésima segunda y tercera pruebas",
    63: "### Sexagésima segunda y tercera pruebas",
}
# Datos que el registro da en la introducción de un grupo de pruebas y no en su apartado.
SCRIPT_FIJO = {
    1: (["analisis/voynich_analisis.py"], ["20261209"]),
    52: (["analisis/prueba_iniciales_robustez.py"], ["20261252"]),
    53: (["analisis/prueba_iniciales_robustez.py"], ["20261252"]),
    54: (["analisis/prueba_iniciales_robustez.py"], ["20261252"]),
    55: (["analisis/prueba_tabla_todas_lineas.py"], ["20261255"]),
    56: (["analisis/prueba_margen_vertical.py"], ["20261256"]),
    57: (["analisis/prueba_margen_vertical.py"], ["20261256"]),
    58: (["analisis/prueba_margen_vertical.py"], ["20261256"]),
    45: (["analisis/prueba_lenguas_inventadas.py"], ["20261244"]),
}
# Lenguas de las pruebas que reutilizan scripts comunes con un argumento de lengua.
LENGUAS = {
    8: ["alemán_medieval"], 9: ["occitano_medieval", "italiano_medieval"], 10: ["hebreo_medieval"],
    11: ["arabe_medieval"], 12: ["catalan_medieval"], 13: ["norte_italia_medieval"],
    14: ["aleman_alpino", "romanche_alpino"], 15: ["turco_anatolio"],
    20: ["arabe_medieval", "aleman_alpino", "catalan_medieval"], 22: ["persa_medieval", "chagatai"],
}
TODAS_LENGUAS = sorted({x for v in LENGUAS.values() for x in v}, key=len, reverse=True)
# Scripts cuyos archivos de resultados llevan la lengua en el nombre: (prefijos, ¿archivos sin lengua comunes a todas?)
CON_LENGUA = {"hipotesis_verbosa": (["hipotesis_verbosa"], False),
              "prueba_voynich_barajado": (["prueba_voynich_barajado"], False),
              "prueba_alpino_diccionario_estricto": (["prueba_alpino_diccionario_estricto",
                                                      "prueba_diccionario_estricto"], True)}
# Las pruebas de lenguas pasan el descifrado verboso de la prueba 2 con su lengua.
SCRIPTS_EXTRA = {n: ["analisis/hipotesis_verbosa.py"] for n in range(8, 16)}
SCRIPTS_EXTRA[15] = SCRIPTS_EXTRA[15] + ["analisis/prueba_alpino_diccionario_estricto.py"]
SCRIPTS_EXTRA[22] = ["analisis/prueba_alpino_diccionario_estricto.py"]
# Scripts que escriben archivos con un prefijo distinto de su nombre.
PREFIJOS_EXTRA = {"prueba_tablero_busqueda": ["prueba_busqueda", "prueba_tablero"],
                  "prueba_sustitutos_comunes": ["prueba_sustitutos"],
                  "prueba_tabla_todas_lineas": ["prueba_tabla_todas"],
                  "prueba_escriba_secciones": ["prueba_escriba_rasgos_nuevos"]}
RESULTADOS_FIJOS = {1: ["resultados/estadisticas_comparadas.csv", "resultados/posicion_glifos.csv",
                        "resultados/resumen.json", "resultados/series_figuras.json"]}
FECHA_FIJA = {1: "2026-12-09"}
# Publicadas con el barajado anterior a la corrección de la prueba 59: se repiten exactas con esta variable.
ENTORNO_ANTERIOR = {47, 48, 49, 50, 51, 55}
# Pruebas propuestas por otros (el resto salen de la conversación con el usuario).
PROPUESTAS = {82: "Astra_6.3", 92: "Astra_6.3", 93: "Astra_6.3"}
ARCHIVOS_RES = sorted(p.name for p in (ROOT / "resultados").iterdir() if p.is_file())
TALLOS = sorted((p.stem for p in (ROOT / "analisis").glob("*.py")), key=len, reverse=True)


def lengua_de(nombre):
    for l in TODAS_LENGUAS:
        if l in nombre:
            return l
    return None


def empieza(a, pref):
    return a.startswith(pref + "_") or a.startswith(pref + ".")


def resultados_por_script(n, script):
    """Archivos de resultados/ cuyo nombre empieza por el del script (filtrados por lengua si procede)."""
    tallo = Path(script).stem
    prefijos, comunes = CON_LENGUA.get(tallo, ([tallo], False))
    prefijos = prefijos + PREFIJOS_EXTRA.get(tallo, [])
    out = []
    for pref in prefijos:
        for a in ARCHIVOS_RES:
            if not empieza(a, pref):
                continue
            # Un archivo de otro script con nombre más largo (prueba_tinta_margen frente a prueba_tinta) no cuenta.
            if any(len(t) > len(pref) and t.startswith(pref) and empieza(a, t) for t in TALLOS):
                continue
            if tallo in CON_LENGUA:
                lg = lengua_de(a)
                if lg is None:
                    if n in LENGUAS and not comunes:
                        continue
                elif n not in LENGUAS or lg not in LENGUAS[n]:
                    continue
            out.append("resultados/" + a)
    return out


def semillas_de_script(script):
    t = (ROOT / script).read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"^(?:SEED|SEMILLAS?)\s*=\s*\[?([0-9, ]+)\]?", t, re.M):
        out += [x.strip() for x in m.group(1).split(",") if x.strip()]
    out += re.findall(r"random\.Random\((\d{8})\)", t)
    return out


def buscar_encabezado(n):
    if n in ENCABEZADO_FIJO:
        pref = ENCABEZADO_FIJO[n]
        for i, l in enumerate(LINEAS):
            if l.startswith(pref):
                return i
        raise SystemExit(f"Sin encabezado para la prueba {n}")
    pat = re.compile(r"^#{2,3} " + re.escape(ordinal(n)) + r" prueba\b", re.I)
    for i, l in enumerate(LINEAS):
        if pat.match(l):
            return i
    return None


def nivel(l):
    return len(l) - len(l.lstrip("#"))


def seccion(i):
    """Texto desde el encabezado i hasta el siguiente encabezado de igual o mayor nivel."""
    niv = nivel(LINEAS[i])
    fin = len(LINEAS)
    for j in range(i + 1, len(LINEAS)):
        if LINEAS[j].startswith("#") and nivel(LINEAS[j]) <= niv and LINEAS[j][niv:niv + 1] == " ":
            fin = j
            break
        if LINEAS[j].startswith("## ") and niv == 3:
            fin = j
            break
    return "\n".join(LINEAS[i:fin])


def fecha_de(i):
    for j in range(i, -1, -1):
        m = re.search(r"\((\d{4}-\d{2}-\d{2})\)\s*$", LINEAS[j])
        if m and LINEAS[j].startswith("## "):
            return m.group(1)
    return ""


def expandir(ruta):
    m = re.search(r"\{([^}]*)\}", ruta)
    if not m:
        return [ruta]
    return list(itertools.chain.from_iterable(
        expandir(ruta[:m.start()] + alt + ruta[m.end():]) for alt in m.group(1).split(",")))


def tabla_readme(nombre):
    filas = {}
    for l in (ROOT / nombre).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(\d+)(?:[–-](\d+))?\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$", l)
        if m:
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            for n in range(a, b + 1):
                filas[n] = (m.group(3), m.group(4))
    return filas


def titulos_html(nombre):
    h = (ROOT / "informes" / nombre).read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r'<h2 id="p(\d+)"[^>]*>(.*?)</h2>', h, re.S):
        texto = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        out[int(m.group(1))] = re.sub(r"^(Prueba|Test) \d+: ", "", texto)
    return out


def mayuscula(t):
    """Primera letra en mayúscula, también tras «¿» o «¡»."""
    for i, c in enumerate(t):
        if c.isalpha():
            return t[:i] + c.upper() + t[i + 1:]
    return t


def limpiar(t):
    return re.sub(r"\*\*", "", t).strip()


ES, EN = tabla_readme("README.es.md"), tabla_readme("README.md")
HES, HEN = titulos_html("informe_voynich_es.html"), titulos_html("informe_voynich_en.html")
REPRO = MD[MD.index("## Reproducir"):]
total = max(HES)

filas = []
for n in range(1, total + 1):
    i = buscar_encabezado(n)
    if i is None:
        raise SystemExit(f"Sin apartado en el registro para la prueba {n}")
    sec = seccion(i)
    scripts = list(dict.fromkeys(re.findall(r"\]\((analisis/[\w./-]+\.py)\)", sec)))
    semillas = list(dict.fromkeys(re.findall(r"[Ss]emilla (\d{8})", sec)))
    if n in SCRIPT_FIJO:
        scripts, semillas = SCRIPT_FIJO[n]
    scripts = list(dict.fromkeys(scripts + SCRIPTS_EXTRA.get(n, [])))
    res = list(RESULTADOS_FIJOS.get(n, []))
    for r in re.findall(r"`(resultados/[^`\s]+)`|\]\((resultados/[^)\s]+)\)", sec):
        res.extend(expandir(r[0] or r[1]))
    for s_ in scripts:
        res.extend(resultados_por_script(n, s_))
        semillas = semillas + semillas_de_script(s_)
    semillas += re.findall(r"semilla(\d{8})", " ".join(res))
    semillas = list(dict.fromkeys(semillas))
    res = [r for r in dict.fromkeys(res) if not r.endswith("*.csv")]
    faltan = [r for r in res if not (ROOT / r).exists()]
    prediccion = [r for r in res if r.endswith("_prediccion.json")]
    ordenes = []
    for s in scripts:
        nombre = Path(s).name
        for l in REPRO.splitlines():
            if not (l.startswith(("python3", "VOYNICH")) and nombre in l):
                continue
            arg = l.split(nombre, 1)[1].split("#")[0].split()
            arg = arg[1] if len(arg) > 1 else None
            tallo = Path(s).stem
            if tallo in CON_LENGUA and n in LENGUAS:
                comunes = CON_LENGUA[tallo][1]
                if (arg is None and not comunes) or (arg is not None and not set(arg.split(",")) & set(LENGUAS[n])):
                    continue
            if Path(s).stem in CON_LENGUA and n not in LENGUAS and arg is not None:
                continue
            orden = re.sub(r"\s+#.*$", "", l).strip()
            if n in ENTORNO_ANTERIOR and not orden.startswith("VOYNICH_BARAJADO_ANTERIOR=1"):
                orden = "VOYNICH_BARAJADO_ANTERIOR=1 " + orden
            ordenes.append(orden)
    titulo_es = HES.get(n, ES.get(n, ("", ""))[0])
    titulo_es = mayuscula(titulo_es)
    titulo_en = mayuscula(HEN.get(n, ""))
    filas.append({
        "prueba": n,
        "titulo_es": titulo_es,
        "title_en": titulo_en,
        "veredicto_es": limpiar(ES.get(n, ("", ""))[1]),
        "verdict_en": limpiar(EN.get(n, ("", ""))[1]),
        "fecha": FECHA_FIJA.get(n) or fecha_de(i),
        "scripts": " ".join(scripts),
        "semillas": " ".join(semillas),
        "resultados": " ".join(r for r in res if r not in faltan),
        "prediccion_registrada": " ".join(prediccion),
        "orden": " ; ".join(dict.fromkeys(ordenes)),
        "apartado_registro": LINEAS[i].lstrip("# ").strip(),
        "informe_es": f"informes/informe_voynich_es.html#p{n}",
        "informe_en": f"informes/informe_voynich_en.html#p{n}",
        "propuesta_por": PROPUESTAS.get(n, ""),
    })

(ROOT / "docs").mkdir(exist_ok=True)
with open(ROOT / "docs" / "pruebas.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0]))
    w.writeheader()
    w.writerows(filas)
print(f"docs/pruebas.csv: {len(filas)} pruebas")
