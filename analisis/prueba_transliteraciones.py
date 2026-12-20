"""Prueba 21: ¿la huella del Voynich depende de la transliteración?

Todas las pruebas anteriores usan la transliteración ZL (Zandbergen-Landini, alfabeto EVA). Aquí se repiten las
medidas principales de la huella (pruebas 3 y 17) con otras dos transliteraciones independientes del mismo
manuscrito, en el mismo formato IVTFF y con los mismos atributos de página:

  - IT2a: Takahashi (1999), también en EVA, versión IVTFF 2a de R. Zandbergen.
  - GC2a: Glen Claston, alfabeto v101: distingue más glifos que EVA (unos 70 signos: cifras, mayúsculas y símbolos)
    y escribe con un solo signo grupos que en EVA son varias letras (p. ej. «ch» o «iin»).

Las palabras se separan por «.» y «,» (espacio dudoso) como en ZL; se quitan comentarios y marcas, se toma la
primera lectura de las alternativas «[a:b]», y se descartan las palabras con lecturas ilegibles («?»). En v101 los
signos raros «@nnn;» se tratan como un signo propio y se distinguen mayúsculas y minúsculas.

Medidas (las de las pruebas 3 y 17), en ventanas de 10.000 palabras de párrafo por lengua de Currier (A, B) y de
2.500 palabras por escriba: entropía condicional de letras (h2), repeticiones seguidas, vecinos parecidos, orden en
la línea de la prueba 3, orden controlado (prueba 17), orden sin parecidas, letras de contacto y efecto de línea.

Uso:  python3 -I analisis/prueba_transliteraciones.py <carpeta_proyecto>
Escribe resultados/prueba_transliteraciones.csv (una fila por ventana) y prueba_transliteraciones_resumen.csv.
"""
import collections
import csv
import random
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_escribas as pe   # noqa: E402

h3 = pe.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261222
FICHEROS = {"ZL (EVA)": ROOT / "datos" / "raw" / "ZL3b-n.txt",
            "Takahashi IT2a (EVA)": ROOT / "datos" / "raw" / "alternativas" / "IT2a-n.txt",
            "Claston GC2a (v101)": ROOT / "datos" / "raw" / "alternativas" / "GC2a-n.txt"}


def limpiar_general(texto):
    """Como limpiar_eva, pero admite cualquier signo de glifo (v101) y trata «@nnn;» como un signo propio."""
    t = re.sub(r"<![^>]*>", "", texto)
    t = re.sub(r"<->", ".", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), t)
    return [w for w in re.split(r"[.,\s]+", t) if w and "?" not in w]


def lineas_con_meta(fichero, limpiar):
    out, meta, folio = [], None, None
    for raw in fichero.read_text(encoding="latin-1").splitlines():
        m = re.match(r"^<(f\w+)>\s+<!(.*)>", raw)
        if m:
            folio, meta = m.group(1), dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
            continue
        m = re.match(r"^<f\w+\.\d+,(.)P\w*>\s+(.*)$", raw)
        if m and meta is not None:
            ws = limpiar(m.group(2))
            if ws:
                out.append(({**meta, "folio": folio, "ini": m.group(1) in "@*" or "<%>" in m.group(2),
                             "fin": m.group(1) == "=" or "<$>" in m.group(2)}, ws))
    return out


if __name__ == "__main__":
    filas = []
    for nombre, fichero in FICHEROS.items():
        limpiar = h3.limpiar_eva if "EVA" in nombre else limpiar_general
        todas = lineas_con_meta(fichero, limpiar)
        h3.LARGOS_B = [len(L) for m, L in todas if m.get("L") == "B" and len(L) >= 3]
        signos = collections.Counter(c for _, L in todas for w in L for c in w)
        print(f"{nombre}: {sum(len(L) for _, L in todas)} palabras de párrafo, {len(signos)} signos distintos", flush=True)
        for w in (10000, 2500):
            h3.rs = random.Random(SEED + w)
            if w == 10000:
                grupos = {f"Voynich {x}": [m_L for m_L in todas if m_L[0].get("L") == x] for x in "AB"}
            else:
                grupos = {f"Escriba {e}": [m_L for m_L in todas if m_L[0].get("H") == e] for e in "123"}
            for g, lineas in grupos.items():
                items = [((m["folio"], m["ini"], m["fin"]), L) for m, L in lineas]
                for k, (pal, lin, pgs) in enumerate(pe.ventanas(items, w, None if w == 10000 else 4)):
                    fila = {"transliteracion": nombre, "grupo": g, "W": w, "ventana": k + 1,
                            "signos_distintos": len(set(c for x in pal for c in x)), **pe.medir(pal, lin),
                            **pe.medir_orden(lin, pgs)}
                    filas.append(fila)
                    print(f"  W={w:5} {g:10} v{k + 1} " + " ".join(
                        f"{c.replace('orden_', 'o_').replace('_bits', '')[:13]}={v:+.3f}" for c, v in fila.items()
                        if isinstance(v, float)), flush=True)

    with (RES / "prueba_transliteraciones.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    medidas = [c for c in filas[0] if c not in ("transliteracion", "grupo", "W", "ventana")]
    resumen = []
    for clave in dict.fromkeys((f["transliteracion"], f["W"], f["grupo"]) for f in filas):
        vs = [f for f in filas if (f["transliteracion"], f["W"], f["grupo"]) == clave]
        resumen.append({"transliteracion": clave[0], "W": clave[1], "grupo": clave[2], "ventanas": len(vs),
                        **{c: statistics.mean(f[c] for f in vs) for c in medidas}})
    with (RES / "prueba_transliteraciones_resumen.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(resumen[0]))
        wr.writeheader()
        wr.writerows(resumen)
