"""Prueba 107: ¿SE PARECEN UNOS PLIEGOS A OTROS SIGUIENDO ALGÚN ORDEN? (PREDICCIÓN SELLADA)

Si la costumbre de escribir fue cambiando poco a poco, los pliegos forman una cadena: cada uno se parece más al que se escribió justo antes o
después. Ese orden puede no ser el de hoy (la 90 vio que con el orden de hoy no va). Conjunto: los 23 pliegos del herbario A de la 90 y la 106.

1. CONTROL. ¿Recupera el método un orden conocido? Libros de textos reales cuyos pliegos se escribieron en un orden que se sabe: una obra que se
   va convirtiendo en otra (GRADUAL) y una sola obra copiada seguida (SEGUIDO). El orden se recupera por seriación espectral, y se compara con el
   verdadero (correlación de rangos, sin signo). Al azar, 23 pliegos dan 0,17 de media y 0,41 en el 5 % más alto.
2. CADENA. ¿Hay un cambio gradual, sí o no? Bosque aleatorio con GRADUAL frente a ESTADOS y PROPIO, con los rasgos de cadena (herradura, bajada del
   parecido con la distancia). Cortes al 5 % de error, como en la 106.
   Piloto (sin el Voynich): esto solo se reconoce el 15 % de las veces, y tiene una razón: unos pliegos repartidos al azar entre dos costumbres y
   otros escritos mientras se pasaba de una a otra dejan los mismos parecidos. Por eso un «no sale» aquí no será prueba de que no haya orden.
3. DE A HACIA B. Una idea conocida es que la escritura evolucionó del tipo A al tipo B. Si los pliegos A se escribieron por el camino, sus
   diferencias irán en la dirección que separa el herbario A del B. Medida: parte de la variación entre pliegos en esa dirección. Nulo: 300 libros
   fabricados con diferencias en direcciones al azar. Control: esos libros con hasta un 10, 20 o 40 % de palabras del herbario B, de menos a más.
   p < 0,05, una cola.

Uso:  python3 -I analisis/pliegos_fabricados.py <carpeta_proyecto> generar
      python3 -I analisis/prueba_orden_pliegos.py <carpeta_proyecto> calibrar|comprobar
"""
import datetime
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_pocas_costumbres as p106  # noqa: E402

pf, p90, p84, RES = p106.pf, p106.p90, p106.p84, p106.RES
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261307
PRED = RES / "prueba_orden_pliegos_prediccion.json"
COPIA = RES / "prueba_orden_pliegos_al_registrar.py.txt"


def azar_orden():
    rng = np.random.default_rng(SEED)
    x = np.array([pf.rho(rng.permutation(23), np.arange(23)) for _ in range(20000)])
    return float(x.mean()), float(np.quantile(x, .95))


def direccion(filas):
    F = [f for f in filas if f["clase"] == "PROPIO" and f["juego"] == "examen"]
    nul = np.array([float(f["hacia_b_0.0"]) for f in F])
    corte = float(np.quantile(nul, .95))
    return nul, corte, {str(x): float(np.mean([float(f[f"hacia_b_{x}"]) > corte for f in F])) for x in pf.PARTES_B}


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t0, filas = time.time(), pf.leer()
    fuerza = pf.voynich()[0]["fuerza"]
    media, q95 = azar_orden()
    rec = []
    for juego, clase in (("examen", "GRADUAL"), ("real", "GRADUAL"), ("real", "SEGUIDO")):
        x = np.array([float(f["acierto_orden"]) for f in filas if f["juego"] == juego and f["clase"] == clase])
        rec.append({"parte": "recuperar el orden", "libros": "fabricados" if juego == "examen" else "textos reales", "clase": clase, "n": len(x), "acierto_medio": float(x.mean()),
                    "acierto_mediano": float(np.median(x)), "supera_el_azar": float((x > q95).mean()), "acierto_alto_0,7": float((x > .7).mean())})
    si, no, exa = p106.examinar(filas, fuerza, clase="GRADUAL")
    nul, corte, pot = direccion(filas)
    tabla = rec + [{"parte": "cadena: sí o no", "corte_si": si, "corte_no": no, **f} for f in exa]
    tabla += [{"parte": "de A hacia B", "palabras_de_B": x, "n": len(nul), "dice_si": v} for x, v in pot.items()]
    for f in tabla:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in f.items()})
    print("azar", round(media, 2), round(q95, 2), "| corte hacia B", round(corte, 3), "|", round(time.time() - t0), "s")
    if "--piloto" in sys.argv:
        return
    p84.escribir("prueba_orden_pliegos_calibracion.csv", tabla)
    doc = {"prueba": 107, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": p84.sha(__file__),
           "script_106_sha256": p84.sha(p106.__file__), "motor_sha256": p84.sha(pf.__file__), "libros_sha256": p84.sha(pf.LIBROS), "corte_si": si, "corte_no": no,
           "orden_al_azar": {"media": media, "q95": q95}, "recupera": rec, "corte_hacia_b": corte, "potencia_hacia_b": pot,
           "lo_ya_visto": "Pruebas 84 y 90: el parecido no va con el orden de hoy. Prueba 100: las costumbres de cada hoja no van juntas. Del Voynich, "
                          "aquí solo se ha mirado la fuerza de la unidad de pliego.",
           "regla": "Cadena: sí si la nota llega a corte_si y también en al menos una de las otras dos transliteraciones; no si no pasa de corte_no; entre medias, sin "
                    "decidir. Como reconoce menos de la mitad de las cadenas, si no sale sí no se dirá que no hay orden. Solo si sale sí se da el orden recuperado como posible orden de escritura. De A hacia B: sí si la parte supera corte_hacia_b.",
           "prediccion": ["No sale un sí a la cadena.", "La variación entre pliegos no va de A hacia B más que en direcciones al azar."], "segundos": round(time.time() - t0)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert p84.sha(__file__) == doc["script_sha256"] == p84.sha(COPIA), "el script cambió tras registrar"
    assert p84.sha(p106.__file__) == doc["script_106_sha256"], "cambió el script de la 106"
    assert p84.sha(pf.__file__) == doc["motor_sha256"] and p84.sha(pf.LIBROS) == doc["libros_sha256"], "cambiaron el motor o los libros"
    filas, si, no = pf.leer(), doc["corte_si"], doc["corte_no"]
    out = [{"parte": "cadena", **f, "dice": "sí" if f["nota"] >= si else "no" if f["nota"] <= no else "sin decidir"} for f in p106.notas(filas, ("GRADUAL",))]
    f, K = pf.voynich()
    nul, corte, _ = direccion(filas)
    v = f["hacia_b_0.0"]
    out.append({"parte": "de A hacia B", "version": "ZL (EVA)", "nota": v, "p": float((1 + (nul >= v).sum()) / (1 + len(nul))), "dice": "sí" if v > corte else "no"})
    E, o = p90.base(), pf.orden_recuperado(K.copy())
    rng = np.random.default_rng(SEED)
    hoy = np.arange(23)
    obs = pf.rho(o, hoy)
    az = np.array([pf.rho(rng.permutation(23), hoy) for _ in range(20000)])
    out.append({"parte": "orden recuperado frente al de hoy", "version": "ZL (EVA)", "nota": obs, "p": float((1 + (az >= obs).sum()) / 20001), "dice": ""})
    otras = [x["dice"] for x in out[2:4]]
    out[0].update(prediccion=1, se_cumple=not (out[0]["dice"] == "sí" and "sí" in otras))
    out[4].update(prediccion=2, se_cumple=out[4]["dice"] == "no")
    p84.escribir("prueba_orden_pliegos.csv", out)
    a = [{"puesto": int(o[i]) + 1, "pliego": f"{q} f{x}-f{y}"} for i, (q, x, y, _) in enumerate(E["P"])]
    p84.escribir("prueba_orden_pliegos_seriacion.csv", sorted(a, key=lambda z: z["puesto"]))
    for x in out:
        print({k: (round(z, 3) if isinstance(z, float) else z) for k, z in x.items()})
    print(", ".join(z["pliego"] for z in sorted(a, key=lambda z: z["puesto"])))


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
