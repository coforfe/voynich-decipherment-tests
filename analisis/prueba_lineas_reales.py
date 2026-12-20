"""Pruebas 62 y 63: EL ENLACE DE LAS INICIALES EN LÍNEAS REALES DE OTROS TEXTOS.

Hasta ahora las lenguas de control se cortaban en líneas artificiales (las longitudes de línea del Voynich sobre un texto
corrido). Aquí se mide el enlace en líneas que alguien escribió de verdad así:
  62. COPISTAS MEDIEVALES. Los manuscritos latinos de CREMMA (siglos XII-XVI; 21 carpetas del repositorio), transcritos línea a línea, con sus
      abreviaturas y su paso de página. Si los copistas también evitaran empezar dos líneas seguidas por la misma letra,
      o prefirieran ciertas parejas, la regla del Voynich sería una costumbre general de copista.
  63. VERSO. Siete textos en verso con sus versos reales: Dante, los Nibelungos, los trovadores (Lommatzsch y Peire
      Raimon), Hafez, el turco anatolio en verso y las gacelas de Atayi. Las estrofas (separadas por líneas en blanco)
      hacen de párrafo y cada 40 versos de página. Control de que la medida ve la estructura del verso: la rima (última
      letra de un verso → última del siguiente, y a dos versos, para la terza rima de Dante y los pareados del gazal).
Medidas como en las pruebas 52-59, con el barajado corregido: enlace (información mutua entre iniciales de líneas
seguidas menos la del barajado dentro de la página), misma inicial frente a lo esperado, enlace sin parejas iguales y
a dos líneas.

Uso:  python3 -I analisis/prueba_lineas_reales.py <carpeta_proyecto>
"""
import collections
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_alternancia_iniciales as pai  # noqa: E402
import prueba_iniciales_secciones as pis  # noqa: E402
import prueba_latin_abreviado as pla  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
DER = ROOT / "datos" / "derivados"
SEED = 20261262
VERSO = [("Italiano antiguo (Dante)", "dante_texto.txt"), ("Alemán medio (Nibelungos)", "nibelunge_texto.txt"),
         ("Occitano (trovadores, Lommatzsch)", "lommatzsch_texto.txt"), ("Occitano (Peire Raimon)", "peire_raimon_texto.txt"),
         ("Persa (Hafez)", "hafez_divan_texto.txt"), ("Turco anatolio en verso", "turco_verso_texto.txt"),
         ("Chagatai (gacelas de Atayi)", "atayi_gazeller_texto.txt")]
PAGINA_VERSO = 40


def verso(nombre):
    """Versos reales: ((página, inicio de estrofa, fin de estrofa), palabras)."""
    filas = DER.joinpath(nombre).read_text(encoding="utf-8").splitlines()
    filas = [f for f in filas if not f.startswith("*** ")]
    items, nuevo, n = [], True, 0
    for f in filas:
        ws = [w for w in (pai.pn.limpiar(t) for t in f.split()) if w]
        if not ws:
            nuevo = True
            continue
        if nuevo and items:
            items[-1] = ((items[-1][0][0], items[-1][0][1], True), items[-1][1])
        items.append(((f"p{n // PAGINA_VERSO}", nuevo, False), ws))
        nuevo, n = False, n + 1
    return items


def al_reves(items):
    """Cada línea al revés, letra a letra: su «inicial» pasa a ser la última letra de la línea (para medir la rima)."""
    return [(k, [w[::-1] for w in reversed(L)]) for k, L in items]


def medir(its, rs):
    a1 = pis.medir(pis.parejas(its), rs)
    a2 = pis.medir(pis.parejas(its, 2), rs)
    sb, sz = pai.enlace_sin_iguales(its, rs)
    return {"lineas": len(its), "parejas": a1["parejas"], "enlace_bits": a1["info_bits"], "enlace_z": a1["z"],
            "misma_pct": a1["misma_pct"], "misma_esperada_pct": a1["esperado_pct"], "misma_dif": a1["misma_pct"] - a1["esperado_pct"],
            "a2_bits": a2["info_bits"], "a2_z": a2["z"], "sin_iguales_bits": sb, "sin_iguales_z": sz}


def main():
    pai.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    filas = []

    def anotar(prueba, tipo, nombre, its, rima=False):
        m = medir(its, rs)
        f = {"prueba": prueba, "tipo": tipo, "fuente": nombre, **m}
        if rima:
            r = medir(al_reves(its), rs)
            f.update({"rima_bits": r["enlace_bits"], "rima_z": r["enlace_z"], "rima_a2_bits": r["a2_bits"], "rima_a2_z": r["a2_z"]})
        filas.append(f)
        print(f"{prueba} {tipo:12} {nombre[:44]:44} líneas {m['lineas']:5} enlace {m['enlace_bits']:+.3f} (z {m['enlace_z']:5.1f}) "
              f"misma {m['misma_pct']:4.1f}/{m['misma_esperada_pct']:4.1f} ({m['misma_dif']:+.1f}) sin iguales {m['sin_iguales_bits']:+.3f} "
              f"(z {m['sin_iguales_z']:4.1f}) a2 {m['a2_bits']:+.3f}" + (f"  rima {f['rima_bits']:+.3f} (z {f['rima_z']:.1f}) a2 {f['rima_a2_bits']:+.3f} (z {f['rima_a2_z']:.1f})" if rima else ""), flush=True)

    for x in "AB":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas if m.get("L") == x]
        anotar("62-63", "Voynich", f"Voynich, Currier {x}", its, rima=True)
    # 62: CREMMA, manuscrito a manuscrito y todos juntos
    todo = pla.corpus()
    por_ms = collections.defaultdict(list)
    for k, L in todo:
        por_ms[k[0].rsplit("/", 1)[0].split("/")[-1]].append((k, L))
    for ms, its in sorted(por_ms.items()):
        if len(pis.parejas(its)) >= 150:
            anotar("62", "Manuscrito", ms, its)
    anotar("62", "Manuscritos juntos", "CREMMA, todos los manuscritos juntos", todo, rima=True)
    # 63: verso
    for nombre, fichero in VERSO:
        anotar("63", "Verso", nombre, verso(fichero), rima=True)
    with (RES / "prueba_lineas_reales.csv").open("w", newline="", encoding="utf-8") as fh:
        campos = list(dict.fromkeys(k for f in filas for k in f))
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
