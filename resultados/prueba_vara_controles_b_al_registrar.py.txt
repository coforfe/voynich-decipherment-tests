"""Prueba 139: LA VARA, PROBADA SOLO CON TEXTOS DE LOS QUE SABEMOS LA VERDAD (PREDICCIÓN SELLADA)

Primer paso del replanteo: una sola vara para todas las explicaciones. Explicar es comprimir: cada palabra se predice con un modelo de capas (capas.py) y la nota es lo que cuesta
escribirla en pliegos que el modelo no ha visto. La capa de ESCRITURA recoge lo que depende de la página y de la mano (sitio en la línea, copia y retoque de lo ya escrito, forma de la
palabra anterior). La capa de IDENTIDAD recoge lo que depende de cuáles son las palabras de antes y tiene dos partes: el ORDEN (qué palabras siguen a cuáles, aprendido en otros pliegos) y el
ASUNTO (qué palabras aparecen cerca de cuáles). La ganancia de cada parte es lo que baja la nota al añadirla.

LA VARA ES LA GANANCIA DE ORDEN. En la calibración la del asunto también sube en textos sin mensaje (el galimatías de los voluntarios llega a 0,08 bits en el formato del herbario: cada
persona repite sus propias palabras), así que el asunto se da al lado y no decide nada.

Antes de mirar el Voynich hay que saber qué ve esta vara. Aquí solo hay textos de control, puestos en el formato de tres bloques del Voynich de una sola mano (estrellas, herbario A y
balneológica; del Voynich solo se usa el tamaño de cada página y su pliego):
  sin mensaje   relleno solo (el generador de la 130 sin texto), los escribas de las pruebas 78, 105, 110 y 131 y el galimatías de 38 voluntarios;
  con mensaje   un texto real cifrado palabra a palabra con relleno copiado entre medias: 10, 20, 50 y 100 % de palabras con mensaje, con el cifrado completo (cada palabra conserva su
                identidad) y con el abreviado (tres letras como mucho, sin vocales de dentro, a veces con un signo nulo: muchas palabras se confunden);
  lengua llana  textos reales sin cifrar y manuscritos latinos con sus líneas.

Regla: la vara DISTINGUE una parte de mensaje con un cifrado si, en los tres formatos, la ganancia de orden de todos los textos con esa parte queda por encima de la mayor ganancia de orden
de los textos sin mensaje. La puerta anunciada era el 20 %. Se calibra con cuatro textos y se comprueba con otros cinco, con semillas nuevas.

Segundo sello. El primero (prueba_vara_controles_prediccion.json, commit 1fb83bc) no se llegó a comprobar: el programa se paraba al leer como lengua llana dos de los textos nuevos
(Descartes y Plinio), antes de escribir ningún resultado. Se corrigió esa lectura en capas_controles.py y la misma predicción se volvió a registrar con otro nombre, sin tocar el primer sello.

Uso:  python3 -I analisis/prueba_vara_controles.py <carpeta_proyecto> calibrar|comprobar      (calibrar --sin-sellar: escribe la calibración y no registra la predicción)
"""
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capas  # noqa: E402
import capas_controles as cc  # noqa: E402

td = cc.td
SEED, NOMBRE, PROCESOS = 20261339, "prueba_vara_controles", 6
PARTES = [0.1, 0.2, 0.5, 1.0]
VARA = "ganancia_orden"
SELLO = NOMBRE + "_b"


def casos(fase):
    T, b = (cc.CAL, SEED) if fase == "calibrar" else (cc.NUEVOS, SEED + 100)
    C = [("mezcla", n, c, f, b + 1) for n in T for c in ("completo", "abreviado") for f in PARTES]
    C += [("mezcla", T[i % len(T)], "completo", 0.0, b + 10 + i) for i in range(4 if fase == "calibrar" else 6)]
    C += [("escriba", e, b + 20 + i) for e in cc.ESCRIBAS for i in range(2 if fase == "calibrar" else 3)]
    C += [("llano", n, b + 30) for n in T + ([] if fase == "calibrar" else cc.OTRAS)]
    return C + [("galimatías",), ("manuscritos",)]


def correr(fase):
    A = [(c, blo, SEED) for blo in capas.BLOQUES for c in casos(fase)]
    if td.PILOTO:
        A = A[::9]
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = []
        for k, f in enumerate(ex.map(cc.medir, A)):
            F.append(f)
            if k % 20 == 0:
                print(f"{k + 1} de {len(A)}", flush=True)
    return F


def grupo(f):
    return ("sin mensaje", "", "") if f["familia"] in cc.SIN_MENSAJE else ("lengua llana", "", "") if f["familia"] in ("llano", "manuscritos") else ("mensaje cifrado", f["cifrado"], f["mensaje_pedido"])


def resumir(F):
    R = []
    for blo in capas.BLOQUES:
        G = [f for f in F if f["formato"] == blo]
        techo = max(f[VARA] for f in G if grupo(f)[0] == "sin mensaje")
        for g in dict.fromkeys(map(grupo, G)):
            x = [f for f in G if grupo(f) == g]
            R.append({"formato": blo, "grupo": g[0], "cifrado": g[1], "mensaje_pedido": g[2], "textos": len(x), "orden_min": min(f[VARA] for f in x), "orden_media": statistics.mean(f[VARA] for f in x),
                      "orden_max": max(f[VARA] for f in x), "asunto_min": min(f["ganancia_asunto"] for f in x), "asunto_media": statistics.mean(f["ganancia_asunto"] for f in x), "asunto_max": max(f["ganancia_asunto"] for f in x),
                      "mayor_sin_mensaje": techo, "por_encima": sum(f[VARA] > techo for f in x), "distingue": bool(g[0] != "sin mensaje" and all(f[VARA] > techo for f in x))})
        for fam in cc.SIN_MENSAJE:
            x = [f for f in G if f["familia"] == fam]
            if x:
                R.append({"formato": blo, "grupo": f"sin mensaje: {fam}", "cifrado": "", "mensaje_pedido": "", "textos": len(x), "orden_min": min(f[VARA] for f in x), "orden_media": statistics.mean(f[VARA] for f in x),
                          "orden_max": max(f[VARA] for f in x), "asunto_min": min(f["ganancia_asunto"] for f in x), "asunto_media": statistics.mean(f["ganancia_asunto"] for f in x), "asunto_max": max(f["ganancia_asunto"] for f in x)})
    return R


def distingue(R, grupo_, cif="", parte=""):
    return all(r["distingue"] for r in R if (r["grupo"], r["cifrado"], r["mensaje_pedido"]) == (grupo_, cif, parte))


def veredictos(R):
    return {"completo 100 %": distingue(R, "mensaje cifrado", "completo", 1.0), "completo 50 %": distingue(R, "mensaje cifrado", "completo", 0.5), "completo 20 %": distingue(R, "mensaje cifrado", "completo", 0.2),
            "completo 10 %": distingue(R, "mensaje cifrado", "completo", 0.1), "abreviado 100 %": distingue(R, "mensaje cifrado", "abreviado", 1.0), "abreviado 50 %": distingue(R, "mensaje cifrado", "abreviado", 0.5),
            "abreviado 20 %": distingue(R, "mensaje cifrado", "abreviado", 0.2), "lengua llana": distingue(R, "lengua llana")}


def calibrar():
    F = correr("calibrar")
    R = resumir(F)
    td.mostrar(R)
    v = veredictos(R)
    print(v)
    if td.PILOTO:
        return
    td.pog.escribir(f"{NOMBRE}_calibracion.csv", F)
    td.pog.escribir(f"{NOMBRE}_calibracion_resumen.csv", R)
    if "--sin-sellar" in sys.argv:
        return
    td.registrar(139, SELLO, __file__, capas_sha256=td.pog.sha(capas.__file__), controles_sha256=td.pog.sha(cc.__file__), script_130_sha256=td.pog.sha(cc.p130.__file__), script_131_sha256=td.pog.sha(cc.p131.__file__),
                 en_la_calibracion=v, lo_ya_visto=VISTO, regla=__doc__.split("Regla: ")[1].split("\n\nUso")[0], prediccion=PREDICCION, esperado=ESPERADO)


VISTO = ("Los cuatro textos de calibrar, en los tres formatos: ahí se han elegido los componentes del modelo (se añadieron la copia de dos palabras seguidas y la forma conjunta de la anterior, para bajar la ganancia del relleno solo) "
         "y se ha decidido que la vara sea la ganancia de orden y no la de orden más asunto, porque el asunto sube en el galimatías de los voluntarios. "
         "Los cinco textos nuevos, las semillas nuevas y las otras seis lenguas no se han medido. Del Voynich no se ha leído ninguna palabra: solo el tamaño de sus páginas y sus pliegos.")
PREDICCION = ["Con el cifrado completo y todas las palabras con mensaje, la vara lo distingue de los textos sin mensaje.", "La lengua llana (textos sin cifrar y manuscritos) también se distingue.",
              "La puerta anunciada no se pasa: con el 20 % de palabras con mensaje, la vara no lo distingue, con ningún cifrado.", "Con el cifrado abreviado y todas las palabras con mensaje también lo distingue.",
              "Los cuatro escribas sin mensaje se quedan por debajo de 0,005 bits de orden por palabra en los tres formatos."]
ESPERADO = {"completo 100 %": True, "lengua llana": True, "completo 20 %": False, "abreviado 20 %": False, "abreviado 100 %": True}


def comprobar():
    d = td.abrir(SELLO, __file__)
    assert td.pog.sha(capas.__file__) == d["capas_sha256"] and td.pog.sha(cc.__file__) == d["controles_sha256"], "cambió el modelo de capas"
    F = correr("comprobar")
    R = resumir(F)
    v = veredictos(R)
    esc = max(f[VARA] for f in F if f["familia"] == "escriba")
    cumple = [v["completo 100 %"], v["lengua llana"], not v["completo 20 %"] and not v["abreviado 20 %"], v["abreviado 100 %"], esc < 0.005]
    for i, c in enumerate(cumple):
        R[i].update(prediccion=i + 1, se_cumple=bool(c))
    R[0].update(**{f"distingue, {k}": x for k, x in v.items()}, mayor_escriba=esc)
    td.pog.escribir(f"{NOMBRE}.csv", F)
    td.pog.escribir(f"{NOMBRE}_resumen.csv", R)
    td.mostrar(R)
    print(v, cumple, esc)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[td.FASE]()
