"""Prueba 48: EL ESCRIBA AJUSTADO, FRENTE A CADA SECCIÓN Y CON RASGOS QUE NO SE USARON PARA AJUSTARLO.

La prueba 36 ajustó ocho parámetros del escriba (cifrado con clave que vuelve a empezar en cada línea, nulas copiadas,
abreviatura final...) para que doce rasgos cayeran dentro de unas bandas sacadas de tres ventanas de 10.000 palabras
(A #1, B #1, B #2). Aquí se le ponen dos exámenes que no vio:

A. Secciones. Las tres secciones grandes, cada una de un solo escriba de Davis (2020): herbario A (escriba 1),
   estrellas B (escriba 3) y balneológica B (escriba 2), con sus primeras 6.000 palabras. Banda de cada sección = su
   valor ± 2 desviaciones típicas del ruido de muestreo (30 muestras de 6.000 palabras de páginas de B al azar). Se
   cuenta cuántos de los 12 rasgos caen en la banda de cada sección: para los 5 escribas de la prueba 36 cifrando César
   y Dante (6.000 palabras), para César sin cifrar y, como referencia, para las otras dos secciones reales.
B. Rasgos nuevos, en ventanas de 10.000 palabras: el enlace entre iniciales de línea seguidas (pruebas 39 y 47) y a dos
   líneas, la diferencia entre el % de líneas seguidas con la misma inicial y el esperado, el orden controlado sin
   palabras parecidas y la información de la primera y la última pareja de letras de la palabra. Para los escribas, las
   tres ventanas del Voynich y las 25 lenguas sin cifrar.

Uso:  python3 -I analisis/prueba_escriba_secciones.py <carpeta_proyecto>
"""
import csv
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402
import prueba_iniciales_secciones as pis  # noqa: E402
import prueba_tablero_busqueda as tb  # noqa: E402

pcp, pn, pcl, pe, h3 = ec.pcp, ec.pn, ec.pcl, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
SEED = 20261248
TAM = 6000
RASGOS = tb.RASGOS
SECCIONES = [(("1", "H", "A"), "Herbario A (escriba 1)"), (("3", "S", "B"), "Estrellas B (escriba 3)"),
             (("2", "B", "B"), "Balneológica B (escriba 2)")]
PARAMS = ["p_copia", "ventana", "p_local", "p_ini", "p_retoque", "encaje", "p_abrev", "p_unigrama", "modo"]
pis.VECES = 100


def cortar(items, n):
    out, k = [], 0
    for pg, L in items:
        if k >= n:
            break
        out.append((pg, L[:n - k]))
        k += len(out[-1][1])
    return out


def ruido(rs):
    paginas = {}
    for m, L in pcl.todas:
        if m.get("L") == "B" and L:
            paginas.setdefault(m["folio"], []).append(((m["folio"], m["ini"], m["fin"]), L))
    orden, medidas = list(paginas), []
    for _ in range(30):
        sel, n = set(), 0
        for p in rs.sample(orden, len(orden)):
            sel.add(p)
            n += sum(len(L) for _, L in paginas[p])
            if n >= TAM:
                break
        medidas.append(pcp.medir(cortar([it for p in orden if p in sel for it in paginas[p]], TAM), rs))
    return {r: statistics.stdev(m[r] for m in medidas) for r in RASGOS}


def nuevos(items, rs):
    a1 = pis.medir(pis.parejas(items), rs)
    a2 = pis.medir(pis.parejas(items, 2), rs)
    m = pcp.medir(items, rs)
    return {"iniciales_bits": a1["info_bits"], "iniciales_a2_bits": a2["info_bits"],
            "misma_inicial_dif": a1["misma_pct"] - a1["esperado_pct"],
            "orden_sin_parecidas_bits": m["orden_controlado_sin_parecidas_bits"],
            "primera_pareja_bits": m["primera_pareja_letras_bits"], "ultima_pareja_bits": m["ultima_pareja_letras_bits"]}


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    sd = ruido(random.Random(SEED + 2))
    # los cinco escribas de la prueba 36
    cand = {}
    for r in csv.DictReader((RES / "prueba_busqueda_comprobacion.csv").open(encoding="utf-8")):
        cand.setdefault(r["candidato"], {k: (r[k] if k == "modo" else int(r[k]) if k in ("ventana", "encaje") else float(r[k]))
                                         for k in PARAMS})
    reales = {n: (f, d) for n, f, d in pe.REALES}
    textos = {t: [w for w in (pn.limpiar(w) for w in h3.leer_texto(*reales[n])[:9000]) if w]
              for t, n in (("César", "Latín (César)"), ("Dante", "Italiano antiguo (Dante)"))}
    salidas = {}
    for c, p in cand.items():
        for t, pal in textos.items():
            salidas[(f"Escriba ajustado {c}", t)] = tb.generar(p, pal, random.Random(SEED + 100 + 10 * int(c) + len(t)))
    cesar_plano = ec.items_de(h3.en_lineas(textos["César"]), TAM + 500)

    # --- A. secciones
    sec_items = {}
    for clave, nombre in SECCIONES:
        sec_items[nombre] = cortar([((m["folio"], m["ini"], m["fin"]), L) for m, L in pcl.todas
                                    if (m.get("H"), m.get("I"), m.get("L")) == clave], TAM)
    sec_med = {n: pcp.medir(its, rs) for n, its in sec_items.items()}
    filas_a = []
    candidatos = [(f"{c} · {t}", "Escriba ajustado", pcp.medir(cortar(its, TAM), rs)) for (c, t), its in salidas.items()]
    candidatos += [("Latín (César) sin cifrar", "Lengua real", pcp.medir(cortar(cesar_plano, TAM), rs))]
    candidatos += [(n, "Otra sección del Voynich", m) for n, m in sec_med.items()]
    for sec, ref in sec_med.items():
        for nombre, tipo, m in candidatos:
            if nombre == sec:
                continue
            dentro = [r for r in RASGOS if abs(m[r] - ref[r]) <= 2 * sd[r]]
            filas_a.append({"seccion": sec, "sistema": nombre, "tipo": tipo, "dentro": len(dentro),
                            "fuera": ",".join(r for r in RASGOS if r not in dentro)})
        print(sec, flush=True)
        for tipo in ("Escriba ajustado", "Lengua real", "Otra sección del Voynich"):
            v = [f["dentro"] for f in filas_a if f["seccion"] == sec and f["tipo"] == tipo]
            print(f"   {tipo:26} dentro {min(v)}-{max(v)} de 12 (media {statistics.mean(v):.1f})")
    with (RES / "prueba_escriba_secciones.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas_a[0]))
        wr.writeheader()
        wr.writerows(filas_a)
    with (RES / "prueba_escriba_secciones_valores.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=["sistema", "tipo", *RASGOS])
        wr.writeheader()
        for nombre, tipo, m in candidatos:
            wr.writerow({"sistema": nombre, "tipo": tipo, **{r: m[r] for r in RASGOS}})
        wr.writerow({"sistema": "Ruido (1 desviación típica)", "tipo": "Ruido", **sd})

    # --- B. rasgos nuevos
    filas_b = []
    for x in "AB":
        for i, its in enumerate(ec.voynich(x)):
            filas_b.append({"tipo": "Voynich", "texto": f"Voynich {x} #{i + 1}", **nuevos(its, rs)})
    for (c, t), its in salidas.items():
        filas_b.append({"tipo": "Escriba ajustado", "texto": f"{c} · {t}", **nuevos(its, rs)})
    for nombre, f, d in pe.REALES:
        pal = [w for w in (pn.limpiar(w) for w in h3.leer_texto(f, d)[:10600]) if w]
        filas_b.append({"tipo": "Lengua real", "texto": nombre, **nuevos(ec.items_de(h3.en_lineas(pal), min(10000, len(pal) - 300)), rs)})
    for tipo in ("Voynich", "Escriba ajustado", "Lengua real"):
        sub = [f for f in filas_b if f["tipo"] == tipo]
        print(tipo, {k: f"{min(f[k] for f in sub):.3f}..{max(f[k] for f in sub):.3f}" for k in sub[0] if k not in ("tipo", "texto")})
    with (RES / "prueba_escriba_rasgos_nuevos.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas_b[0]))
        wr.writeheader()
        wr.writerows(filas_b)
    print("FIN")
