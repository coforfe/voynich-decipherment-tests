"""Prueba 72: ¿TIENEN LAS ESTRELLAS DEL ESCRIBA 3 UNA TABLA DE INICIALES PROPIA? (predicción registrada)

En la prueba 70, las cuatro comparaciones de la tabla de las estrellas (escriba 3, Currier B) con las de los otros
grupos salieron algo bajas (z de −2,3 a −1,4) y, frente a los otros cuatro grupos juntos, p 0,083; ninguna sobrevive a la
corrección por comparaciones. Aquí se busca una prueba con texto que no se ha usado para hacer ninguna tabla.

Si la tabla de las estrellas es del escriba 3 (y no ruido ni de la sección), el escriba 3 fuera de ese grupo (estrellas
en Currier A, 73 parejas, y herbario B, 52) debe seguir mejor la tabla de las estrellas que la del resto; las líneas de
otros escribas que tampoco están en ningún grupo (escribas 1, 2, 4 y 5 en secciones pequeñas, 359 parejas) no.

MEDIDA (sirve para muestras pequeñas). Para una tabla T (residuos de las parejas de inicial distinta, casillas con
esperado ≥ 2, divididos por su desviación típica; el resto vale 0) y un conjunto X de parejas de líneas seguidas:
  S_T(X) = media de T(a, b) en las parejas reales de X  −  la misma media esperada al barajar las líneas de abajo
           dentro de la página (valor exacto, sin dar a una pareja su propia línea de arriba, como en la prueba 59).
  Δ(X)   = S_estrellas(X) − S_resto(X): cuánto mejor sigue X la tabla de las estrellas que la del resto (escribas 1 y 2
           en sus cuatro grupos de la prueba 51).
  G      = Δ(escriba 3 fuera) − Δ(control): la diferencia de las dos tablas descuenta lo que favorezca a una de ellas
           por tener más o menos ruido.
  p      = parte de 2000 repartos al azar de las páginas de los dos conjuntos (mismo número de páginas) con G ≥ el real.

FASES
  calibrar   Potencia, sin mirar los conjuntos reales: 300 simulaciones en las que el «escriba 3 fuera» son páginas de
             las estrellas con unas 125 parejas (quitadas de la tabla de las estrellas) y el control, páginas de los
             otros grupos con unas 359 (quitadas de la tabla del resto). Potencia = parte con p < 0,05 (200 repartos cada
             una). Guarda la predicción en resultados/prueba_tabla_estrellas_prediccion.json y una copia del script.
  comprobar  Mide G y p con los conjuntos reales y aplica la regla registrada.

Uso:  python3 -I analisis/prueba_tabla_estrellas.py <carpeta_proyecto> {calibrar|comprobar}
"""
import collections
import csv
import datetime
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_tabla_escriba2 as pte  # noqa: E402

psc, pis = pte.psc, pte.pis
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "comprobar"
SEED = 20261272
ESTRELLAS = ("3", "S", "B")
RESTO = [g for g in psc.GRUPOS if g != ESTRELLAS]
REPARTOS = 2000
SIMULACIONES = 300
REPARTOS_SIM = 200
UMBRAL_POTENCIA = 0.5
ALFA = 0.05
PRED = RES / "prueba_tabla_estrellas_prediccion.json"
COPIA = RES / "prueba_tabla_estrellas_al_registrar.py.txt"


def es_tres_fuera(g):
    return g[0] == "3" and g != ESTRELLAS


def es_control(g):
    return g[0] in ("1", "2", "4", "5") and g not in psc.GRUPOS


def parejas_de(V, grupos, paginas=None, excluir=None):
    """Parejas de líneas seguidas de varios grupos (cada uno por separado), con índices de línea únicos."""
    out, base = [], 0
    for g in sorted(grupos, key=str):
        its = [it for it in V[g] if (paginas is None or it[0][0] in paginas) and (excluir is None or it[0][0] not in excluir)]
        for p in pis.parejas(its):
            q = pis.Par(p)
            q.ia, q.ib = p.ia + base, p.ib + base
            out.append(q)
        base += len(its) + 1
    return out


def tabla_tipificada(par):
    R, Ee = pte.tabla(par)
    k = [c for c in R if Ee.get(c, 0) >= 2.0]
    sd = statistics.pstdev([R[c] for c in k])
    return {c: R[c] / sd for c in k}


def pesos_barajado(par):
    """Para cada pareja, probabilidad de cada inicial de abajo al barajar en la página (como pte.esperado_exacto)."""
    por_pag = collections.defaultdict(list)
    for p in par:
        por_pag[p[0]].append(p)
    out = []
    for ps in por_pag.values():
        abajo = collections.Counter(p[2] for p in ps)
        valor_b = {p.ib: p[2] for p in ps}
        n = len(ps)
        for p in ps:
            quita = valor_b.get(p.ia)
            m = n - (quita is not None)
            w = {}
            if m > 0:
                for b, k in abajo.items():
                    k2 = k - (b == quita)
                    if k2 > 0:
                        w[b] = k2 / m
            out.append((p, w))
    return out


def contribuciones(par, T):
    """Por página: (suma de T en las parejas reales − suma esperada al barajar, número de parejas)."""
    por_pag = collections.defaultdict(lambda: [0.0, 0])
    for p, w in pesos_barajado(par):
        a = p[1]
        obs = T.get((a, p[2]), 0.0)
        esp = sum(q * T.get((a, b), 0.0) for b, q in w.items())
        por_pag[p[0]][0] += obs - esp
        por_pag[p[0]][1] += 1
    return dict(por_pag)


def delta_por_pagina(par, T_est, T_res):
    ce, cr = contribuciones(par, T_est), contribuciones(par, T_res)
    return {pg: (ce[pg][0] - cr[pg][0], ce[pg][1]) for pg in ce}


def delta(contrib, paginas):
    s = sum(contrib[pg][0] for pg in paginas)
    n = sum(contrib[pg][1] for pg in paginas)
    return s / n if n else float("nan")


def g_y_p(contrib, pags_3, pags_c, rs, repartos):
    real = delta(contrib, pags_3) - delta(contrib, pags_c)
    todas = sorted(pags_3) + sorted(pags_c)
    nul = []
    for _ in range(repartos):
        orden = rs.sample(todas, len(todas))
        nul.append(delta(contrib, orden[:len(pags_3)]) - delta(contrib, orden[len(pags_3):]))
    p = (1 + sum(x >= real for x in nul)) / (1 + len(nul))
    return real, p, statistics.mean(nul), statistics.stdev(nul)


def paginas_hasta(rs, pags_con_n, objetivo):
    """Páginas al azar hasta reunir unas `objetivo` parejas."""
    orden = rs.sample(sorted(pags_con_n), len(pags_con_n))
    out, n = [], 0
    for pg in orden:
        if n >= objetivo:
            break
        out.append(pg)
        n += pags_con_n[pg]
    return out


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def conjuntos_reales(V):
    tres = [g for g in V if g[0] is not None and es_tres_fuera(g)]
    ctrl = [g for g in V if g[0] is not None and es_control(g)]
    return tres, ctrl


def fase_calibrar():
    if PRED.exists():
        sys.exit(f"Ya existe {PRED.name}: la predicción no se sobrescribe.")
    rs = random.Random(SEED)
    V = psc.items_voynich()
    tres, ctrl = conjuntos_reales(V)
    n3 = len(parejas_de(V, tres))
    nc = len(parejas_de(V, ctrl))
    est_n = collections.Counter(p[0] for p in parejas_de(V, [ESTRELLAS]))
    res_n = collections.Counter(p[0] for p in parejas_de(V, RESTO))
    sims = []
    for i in range(SIMULACIONES):
        f3 = paginas_hasta(rs, est_n, n3)
        fc = paginas_hasta(rs, res_n, nc)
        T_est = tabla_tipificada(parejas_de(V, [ESTRELLAS], excluir=set(f3)))
        T_res = tabla_tipificada(parejas_de(V, RESTO, excluir=set(fc)))
        par = parejas_de(V, [ESTRELLAS], paginas=set(f3)) + parejas_de(V, RESTO, paginas=set(fc))
        contrib = delta_por_pagina(par, T_est, T_res)
        g, p, _, _ = g_y_p(contrib, f3, fc, rs, REPARTOS_SIM)
        sims.append((g, p))
        if (i + 1) % 50 == 0:
            print(f"72 calibrar {i + 1}/{SIMULACIONES}: potencia hasta ahora {sum(p < ALFA for _, p in sims) / len(sims):.2f}",
                  flush=True)
    potencia = sum(p < ALFA for _, p in sims) / len(sims)
    filas = [{"simulacion": i + 1, "G": g, "p": p} for i, (g, p) in enumerate(sims)]
    with (RES / "prueba_tabla_estrellas_calibracion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    informativa = potencia >= UMBRAL_POTENCIA
    pred = {
        "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "script_sha256": sha256(Path(__file__)),
        "conjuntos": {"escriba_3_fuera": [list(g) for g in sorted(tres, key=str)],
                      "control": [list(g) for g in sorted(ctrl, key=str)],
                      "parejas_escriba_3_fuera": n3, "parejas_control": nc},
        "lo_ya_visto": ("Prueba 70: tabla de las estrellas algo distinta, sin significación. Los conjuntos de esta "
                        "prueba no se han usado para hacer ninguna tabla; la prueba 47 midió el enlace de los grupos con "
                        "150 parejas o más (2TB), no su tabla."),
        "potencia": potencia,
        "G_simulado_mediana": statistics.median(g for g, _ in sims),
        "regla": (f"Si la potencia es ≥ {UMBRAL_POTENCIA}: p < {ALFA} apoya que la tabla de las estrellas es del escriba 3; "
                  f"p ≥ {ALFA} apoya una sola tabla (la diferencia de la prueba 70 sería ruido o de la sección). Si la "
                  f"potencia es < {UMBRAL_POTENCIA}, la prueba se declara no informativa, dé lo que dé."),
        "informativa": informativa,
        "prediccion": ("una sola tabla: p ≥ 0,05 (hipótesis preferida por las pruebas 51, 61 y 70)" if informativa
                       else "no informativa por falta de potencia"),
    }
    PRED.write_text(json.dumps(pred, ensure_ascii=False, indent=1), encoding="utf-8")
    COPIA.write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
    print(f"72 calibrar: escriba 3 fuera {n3} parejas, control {nc}; potencia {potencia:.2f} "
          f"({'informativa' if informativa else 'NO informativa'}); predicción guardada")


def fase_comprobar():
    pred = json.loads(PRED.read_text(encoding="utf-8"))
    if pred["script_sha256"] != sha256(COPIA):
        sys.exit("La copia del script no coincide con la huella registrada.")
    rs = random.Random(SEED + 1)
    V = psc.items_voynich()
    tres, ctrl = conjuntos_reales(V)
    T_est = tabla_tipificada(parejas_de(V, [ESTRELLAS]))
    T_res = tabla_tipificada(parejas_de(V, RESTO))
    filas = []

    def medir(etiqueta, g3, gc):
        par3, parc = parejas_de(V, g3), parejas_de(V, gc)
        contrib = delta_por_pagina(par3 + parc, T_est, T_res)
        p3, pc = sorted({p[0] for p in par3}), sorted({p[0] for p in parc})
        g, p, mu, sd = g_y_p(contrib, p3, pc, rs, REPARTOS)
        fila = {"comparacion": etiqueta, "parejas_escriba_3": len(par3), "paginas_escriba_3": len(p3),
                "parejas_control": len(parc), "paginas_control": len(pc),
                "delta_escriba_3": delta(contrib, p3), "delta_control": delta(contrib, pc), "G": g,
                "G_repartos_media": mu, "z": (g - mu) / sd, "p": p}
        filas.append(fila)
        print(f"72 {etiqueta:58} Δ3 {fila['delta_escriba_3']:+.3f}  Δcontrol {fila['delta_control']:+.3f}  "
              f"G {g:+.3f} (z {fila['z']:+.1f}, p {p:.3f})", flush=True)

    medir("registrada: escriba 3 fuera de las estrellas B frente al control", tres, ctrl)
    medir("descriptiva: solo el herbario B del escriba 3", [g for g in tres if g[1] == "H"], ctrl)
    medir("descriptiva: solo las estrellas en Currier A", [g for g in tres if g[1] == "S"], ctrl)
    principal = filas[0]
    if not pred["informativa"]:
        veredicto = "no informativa (potencia insuficiente, registrado antes de mirar)"
    elif principal["p"] < ALFA:
        veredicto = "la tabla de las estrellas parece del escriba 3 (contra la predicción)"
    else:
        veredicto = "una sola tabla: se cumple la predicción"
    for f in filas:
        f["potencia_registrada"] = pred["potencia"]
        f["veredicto"] = veredicto if f is principal else ""
    with (RES / "prueba_tabla_estrellas.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    print(f"72 veredicto: {veredicto}")


if __name__ == "__main__":
    {"calibrar": fase_calibrar, "comprobar": fase_comprobar}[FASE]()
    print("FIN")
