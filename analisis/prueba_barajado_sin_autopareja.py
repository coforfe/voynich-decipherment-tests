"""Prueba 59: AUDITORÍA DEL BARAJADO DE LAS INICIALES (UNA LÍNEA NO PUEDE SER SU PROPIA SIGUIENTE).

Desde la prueba 39, el enlace entre iniciales de líneas seguidas se mide frente a un barajado que reparte las líneas
de abajo entre las parejas de la misma página. Ese barajado podía dar a una pareja su propia línea de arriba como línea
de abajo (la línea i es la de abajo de la pareja i-1 y la de arriba de la pareja i). Una línea siempre empieza igual que
sí misma, así que el % esperado de «misma inicial» salía inflado y el enlace (información mutua menos la del barajado)
algo desinflado; más en páginas con pocas líneas. Se detectó en la prueba 56, donde la palabra de abajo «debía» ser la
misma que la de arriba un 7 % de las veces y en latín, español o inglés salía la misma evitación que en el Voynich.

Corrección (prueba_iniciales_secciones.barajar_abajo): el barajado nunca empareja una línea consigo misma. Esta prueba
mide con los dos barajados, con el mismo código, todo lo que se comparó con él:
  - el Voynich: los tres tramos que sirvieron de objetivo (pruebas 50, 51 y 55), los cinco grupos escriba-sección y
    Currier A y B enteros;
  - las lenguas en líneas (el control de las pruebas 39-54);
  - los modelos de escriba que mejor se acercaron: E7b (prueba 50), C2 (prueba 51) y T2 (prueba 55), con los 5 escribas
    y César y Dante.
Las predicciones registradas de las pruebas 51 y 55 no se tocan: allí se compararon modelo y Voynich con la misma
medida, de modo que el sesgo afectaba a los dos lados; aquí se ve si la comparación se sostiene con la medida corregida.

Uso:  python3 -I analisis/prueba_barajado_sin_autopareja.py <carpeta_proyecto>
"""
import collections
import csv
import json
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_iniciales_robustez as pir  # noqa: E402
import prueba_sustitutos_comunes as psc  # noqa: E402

pis = psc.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261259


def medir(its, rs, permitir):
    pis.PERMITIR_AUTOPAREJA = permitir
    pai = sys.modules["prueba_alternancia_iniciales"]
    a1 = pis.medir(pis.parejas(its), rs)
    a2 = pis.medir(pis.parejas(its, 2), rs)
    sb, sz = pai.enlace_sin_iguales(its, rs)
    pis.PERMITIR_AUTOPAREJA = False
    return {"parejas": a1["parejas"], "enlace_bits": a1["info_bits"], "enlace_z": a1["z"], "misma_pct": a1["misma_pct"],
            "misma_esperada_pct": a1["esperado_pct"], "misma_dif": a1["misma_pct"] - a1["esperado_pct"],
            "a2_bits": a2["info_bits"], "a2_z": a2["z"], "sin_iguales_bits": sb, "sin_iguales_z": sz}


def main():
    pai, ec, pes, tb, EscribaComun = psc.modulos()
    pai.h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    fuentes = []
    for x in "AB":
        for i, its in enumerate(ec.voynich(x)):
            fuentes.append(("Voynich", f"Voynich {x}, tramo {i + 1} (objetivo de las pruebas 50-55)", its))
    V = psc.items_voynich()
    for g in psc.GRUPOS:
        fuentes.append(("Voynich", psc.nombre(g), V[g]))
    for lg in "AB":
        its = [((m["folio"], m["ini"], m["fin"]), L) for m, L in pis.pcl.todas if m.get("L") == lg]
        fuentes.append(("Voynich", f"Currier {lg} entero", its))
    for nombre, f, d in pir.pe.REALES:
        its = [((m["folio"], False, False), L) for m, L in pir.lineas_lengua(f, d)]
        if len(pis.parejas(its)) >= 100:
            fuentes.append(("Lengua real", nombre, its))
    reg51 = json.loads((RES / "prueba_sustitutos_prediccion.json").read_text(encoding="utf-8"))
    reg55 = json.loads((RES / "prueba_tabla_todas_prediccion.json").read_text(encoding="utf-8"))
    import prueba_tabla_todas_lineas as ptt
    correr55 = ptt.preparar()[-1]
    cand, tx = psc.candidatos(pes), psc.textos(pai, psc.TEXTOS_CAL)
    for c, p in cand.items():
        for t, pal in tx.items():
            sem = SEED + 100 + 10 * int(c) + len(t)
            fuentes.append(("Modelo E7b", f"E7b, escriba {c}, {t}",
                            pai.generar(p, {"p_cambio": 0.75, "p_ini": 0.0}, pal, random.Random(sem))))
            fuentes.append(("Modelo C2", f"C2, escriba {c}, {t}",
                            psc.correr(EscribaComun, ec, p, pal, random.Random(sem), reg51["tabla_pesos_escriba_1"],
                                       reg51["variantes"]["C2"]["p_cambio"] if "p_cambio" in reg51["variantes"]["C2"] else 0.75)))
            fuentes.append(("Modelo T2", f"T2, escriba {c}, {t}",
                            correr55(p, pal, random.Random(sem), reg55["tabla_unica_escriba_1"], reg55["variantes"]["T2"]["q"])))
    filas = []
    for tipo, nombre, its in fuentes:
        for permitir, etiqueta in ((True, "anterior (con autoparejas)"), (False, "corregido (sin autoparejas)")):
            filas.append({"tipo": tipo, "fuente": nombre, "barajado": etiqueta, **medir(its, rs, permitir)})
        a, b = filas[-2], filas[-1]
        print(f"{tipo:11} {nombre[:48]:48} enlace {a['enlace_bits']:+.3f}→{b['enlace_bits']:+.3f}  "
              f"misma−esperada {a['misma_dif']:+.1f}→{b['misma_dif']:+.1f}  sin iguales {a['sin_iguales_bits']:+.3f}→{b['sin_iguales_bits']:+.3f}"
              f"  a2 {a['a2_bits']:+.3f}→{b['a2_bits']:+.3f}", flush=True)
    with (RES / "prueba_barajado_auditoria.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    # resumen: ¿siguen los modelos en el rango de los tres tramos del Voynich con la medida corregida?
    resumen = []
    obj = [f for f in filas if f["fuente"].startswith("Voynich") and "tramo" in f["fuente"]]
    for et in ("anterior (con autoparejas)", "corregido (sin autoparejas)"):
        o = [f for f in obj if f["barajado"] == et]
        rango = {k: (min(f[k] for f in o), max(f[k] for f in o)) for k in ("enlace_bits", "misma_dif", "sin_iguales_bits")}
        for tipo in ("Lengua real", "Modelo E7b", "Modelo C2", "Modelo T2"):
            s = [f for f in filas if f["tipo"] == tipo and f["barajado"] == et]
            fila = {"barajado": et, "grupo": tipo, "n": len(s)}
            for k, (lo, hi) in rango.items():
                mu = statistics.mean(f[k] for f in s)
                fila[f"{k}_media"] = mu
                fila[f"{k}_voynich"] = f"{lo:.3f} a {hi:.3f}" if k != "misma_dif" else f"{lo:.1f} a {hi:.1f}"
                fila[f"{k}_en_rango"] = lo <= mu <= hi
            resumen.append(fila)
            print(et[:9], tipo, {k: round(v, 3) if isinstance(v, float) else v for k, v in fila.items() if k not in ("barajado", "grupo")})
    with (RES / "prueba_barajado_resumen.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(resumen[0]))
        wr.writeheader()
        wr.writerows(resumen)


if __name__ == "__main__":
    main()
    print("FIN")
