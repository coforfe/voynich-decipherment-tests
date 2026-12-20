"""Prueba 66: ¿HAY ENLACE DE INICIALES EN LAS ETIQUETAS, LOS RADIOS Y LOS ANILLOS?

El enlace de las iniciales se ha medido solo en las líneas de párrafo. Si fuera una regla general de «cualquier secuencia
de unidades» que el escriba escribe una tras otra, aparecería también:
  - entre etiquetas seguidas de la misma página (loci L de la transliteración ZL: plantas, frascos, estrellas, ninfas);
  - entre los textos cortos de radios y sectores seguidos de los diagramas (loci R);
  - entre las vueltas seguidas de un mismo texto en anillo (loci C; el anillo sigue en la vuelta siguiente).
Se mide lo mismo que en las líneas: inicial de una unidad → inicial de la siguiente, con el barajado corregido dentro de
la página, y el porcentaje de «misma inicial» frente al esperado. Para comparar, las líneas de párrafo de las mismas
páginas. Límite: el orden de las etiquetas es el de la transliteración (de arriba abajo e izquierda a derecha, o
alrededor del círculo), que no tiene por qué ser el orden en que se escribieron. Las vueltas de anillo seguidas son muy
pocas (10 parejas): esa fila solo se informa.

Uso:  python3 -I analisis/prueba_etiquetas_anillos.py <carpeta_proyecto>
"""
import csv
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_iniciales_secciones as pis  # noqa: E402

ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261266
CLASES = {"L": "Etiquetas", "R": "Radios y sectores", "C": "Vueltas de anillo", "P": "Líneas de párrafo"}


def unidades():
    """[(folio, clase, abre, palabras, lengua)] en el orden de la transliteración."""
    out, folio, meta = [], None, {}
    for raw in pis.pcl.h3.RAW.read_text(encoding="ascii", errors="replace").splitlines():
        m = re.match(r"^<(f\w+)>\s+<!(.*)>", raw)
        if m:
            folio, meta = m.group(1), dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
            continue
        m = re.match(r"^<f\w+\.\d+,(.)([LRCP])\w*>\s+(.*)$", raw)
        if m and folio:
            ws = pis.pcl.h3.limpiar_eva(m.group(3))
            if ws:
                abre = m.group(1) in "@*" or "<%>" in m.group(3)
                out.append((folio, m.group(2), abre, ws, meta.get("L"), meta.get("I")))
    return out


def parejas(us, clase):
    paginas = {u[0] for u in us if u[1] == clase}
    out = []
    for i in range(len(us) - 1):
        a, b = us[i], us[i + 1]
        if a[1] != clase or b[1] != clase or a[0] != b[0]:
            continue
        if clase == "C" and b[2]:          # una vuelta nueva de otro anillo no sigue a la anterior
            continue
        if clase == "P" and (b[2] or a[0] not in paginas_mixtas):
            continue
        p = pis.Par((a[0], a[3][0][0], b[3][0][0]))
        p.ia, p.ib = i, i + 1
        out.append(p)
    return out, len(paginas)


paginas_mixtas = set()


def main():
    pis.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    us = unidades()
    paginas_mixtas.update(u[0] for u in us if u[1] in "LRC")
    filas = []
    for clase in "LRCP":
        par, npag = parejas(us, clase)
        m = pis.medir(par, rs)
        filas.append({"unidad": CLASES[clase] + (" (en páginas con etiquetas o diagramas)" if clase == "P" else ""),
                      "paginas": npag if clase != "P" else len({p[0] for p in par}), "parejas": m["parejas"],
                      "enlace_bits": m["info_bits"], "z": m["z"], "misma_pct": m["misma_pct"],
                      "misma_esperada_pct": m["esperado_pct"], "misma_dif": m["misma_pct"] - m["esperado_pct"],
                      "pareja_1": m.get("pareja_1", ""), "pareja_2": m.get("pareja_2", "")})
        f = filas[-1]
        print(f"{f['unidad']:62} páginas {f['paginas']:3} parejas {f['parejas']:4} enlace {f['enlace_bits']:+.3f} (z {f['z']:5.1f}) "
              f"misma {f['misma_pct']:4.1f}/{f['misma_esperada_pct']:4.1f} ({f['misma_dif']:+.1f})  {f['pareja_1']}", flush=True)
    with (RES / "prueba_etiquetas_anillos.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)


if __name__ == "__main__":
    main()
    print("FIN")
