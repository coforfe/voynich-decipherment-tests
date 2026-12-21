"""Huellas SHA-256 de los resultados y repetición de pruebas en una copia aparte.

Uso:
  python3 -I analisis/verificar_resultados.py <carpeta> huellas          # escribe resultados/SHA256SUMS
  python3 -I analisis/verificar_resultados.py <carpeta> comprobar        # compara resultados/ con SHA256SUMS
  python3 -I analisis/verificar_resultados.py <carpeta> repetir 70 71    # repite esas pruebas y compara

`huellas` se ejecuta al cerrar cada tanda publicada; el archivo sigue el formato de `shasum -a 256`, así que también
se comprueba sin Python con `cd resultados && shasum -a 256 -c SHA256SUMS`.

`repetir` copia analisis/, resultados/ y figuras/ a una carpeta temporal, enlaza datos/raw y datos/referencia (solo se
leen) y copia datos/derivados, ejecuta allí las órdenes de docs/pruebas.csv y compara las huellas de los archivos de
resultados de cada prueba con SHA256SUMS. No escribe nada en la carpeta del proyecto. Los registros `*_log.txt` pueden
llevar tiempos de ejecución y se informan aparte, sin contar como fallo. Con la variable VOYNICH_CONSERVAR_COPIA=<carpeta>
se guarda en <carpeta>/ultima_repeticion una copia de los resultados repetidos, para compararlos a mano.
"""
import csv
import hashlib
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
MODO = sys.argv[2] if len(sys.argv) > 2 else "comprobar"
RES = ROOT / "resultados"
SUMAS = RES / "SHA256SUMS"
# Registros que cambian al sellar una predicción: llevan sus propias huellas y no entran en SHA256SUMS.
FUERA = {"SHA256SUMS", "PREDICCIONES_SELLADAS.tsv"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


TOLERANCIA = 1e-12


def iguales_salvo_redondeo(a, b):
    """Dos CSV con las mismas celdas de texto y números que solo difieren en el redondeo (relativo ≤ 1e-12).

    Algunos scripts suman en el orden en que Python recorre conjuntos o diccionarios de cadenas, que cambia de una
    ejecución a otra (PYTHONHASHSEED); eso mueve la última cifra decimal sin cambiar ningún resultado."""
    if a.suffix != ".csv":
        return False
    la = a.read_text(encoding="utf-8").splitlines()
    lb = b.read_text(encoding="utf-8").splitlines()
    if len(la) != len(lb):
        return False
    for fa, fb in zip(csv.reader(la), csv.reader(lb)):
        if len(fa) != len(fb):
            return False
        for x, y in zip(fa, fb):
            if x == y:
                continue
            try:
                fx, fy = float(x), float(y)
            except ValueError:
                return False
            if abs(fx - fy) > TOLERANCIA * max(abs(fx), abs(fy), 1e-300):
                return False
    return True


def leer_sumas():
    out = {}
    for l in SUMAS.read_text(encoding="utf-8").splitlines():
        if l.strip():
            h, nombre = l.split(maxsplit=1)
            out[nombre.lstrip("*")] = h
    return out


def huellas():
    nombres = sorted(p.name for p in RES.iterdir() if p.is_file() and p.name not in FUERA)
    with open(SUMAS, "w", encoding="utf-8") as f:
        for n in nombres:
            f.write(f"{sha256(RES / n)}  {n}\n")
    print(f"resultados/SHA256SUMS: {len(nombres)} archivos")


def comprobar():
    sumas = leer_sumas()
    distintos = [n for n, h in sumas.items() if (RES / n).exists() and sha256(RES / n) != h]
    faltan = [n for n in sumas if not (RES / n).exists()]
    nuevos = sorted(p.name for p in RES.iterdir() if p.is_file() and p.name not in sumas and p.name not in FUERA)
    print(f"{len(sumas)} archivos con huella; distintos {len(distintos)}, faltan {len(faltan)}, sin huella {len(nuevos)}")
    for etiqueta, lista in (("DISTINTO", distintos), ("FALTA", faltan), ("SIN HUELLA", nuevos)):
        for n in lista:
            print(f"  {etiqueta}: {n}")
    return not distintos and not faltan


def preparar_copia(dest):
    for d in ("analisis", "resultados", "figuras"):
        if (ROOT / d).exists():
            shutil.copytree(ROOT / d, dest / d, ignore=shutil.ignore_patterns("__pycache__"))
    (dest / "datos").mkdir()
    for d in ("raw", "referencia"):
        os.symlink(ROOT / "datos" / d, dest / "datos" / d)
    shutil.copytree(ROOT / "datos" / "derivados", dest / "datos" / "derivados")
    shutil.copy2(ROOT / "informe_voynich.md", dest / "informe_voynich.md")


def ejecutar(orden, cwd):
    entorno = dict(os.environ)
    partes = shlex.split(orden)
    while partes and "=" in partes[0] and not partes[0].startswith("python"):
        k, v = partes.pop(0).split("=", 1)
        entorno[k] = v
    if partes and partes[0] == "python3":
        partes[0] = sys.executable
    return subprocess.run(partes, cwd=cwd, env=entorno, capture_output=True, text=True)


def repetir(pruebas):
    sumas = leer_sumas()
    filas = {r["prueba"]: r for r in csv.DictReader(open(ROOT / "docs" / "pruebas.csv", encoding="utf-8"))}
    print(f"Python {platform.python_version()} en {platform.system()} {platform.machine()}")
    bien = True
    conservar = os.environ.get("VOYNICH_CONSERVAR_COPIA")
    with tempfile.TemporaryDirectory(prefix="voynich_repetir_", dir=conservar) as tmp:
        dest = Path(tmp)
        preparar_copia(dest)
        for n in pruebas:
            fila = filas.get(str(n))
            if not fila or not fila["orden"]:
                print(f"Prueba {n}: sin orden en docs/pruebas.csv")
                bien = False
                continue
            t0 = time.time()
            for orden in fila["orden"].split(" ; "):
                r = ejecutar(orden, dest)
                if r.returncode != 0:
                    print(f"Prueba {n}: falló «{orden}»\n{r.stderr[-2000:]}")
                    bien = False
                    break
            iguales, redondeo, distintos, registros, sin_huella = [], [], [], [], []
            for ruta in fila["resultados"].split():
                nombre = Path(ruta).name
                if nombre not in sumas:
                    sin_huella.append(nombre)
                elif sha256(dest / ruta) == sumas[nombre]:
                    iguales.append(nombre)
                elif (ROOT / ruta).exists() and sha256(ROOT / ruta) == sumas[nombre] \
                        and iguales_salvo_redondeo(ROOT / ruta, dest / ruta):
                    redondeo.append(nombre)
                elif nombre.endswith("_log.txt"):
                    registros.append(nombre)
                else:
                    distintos.append(nombre)
            print(f"Prueba {n} ({time.time() - t0:.0f} s): {len(iguales)} idénticos"
                  + (f", {len(redondeo)} iguales salvo redondeo (≤{TOLERANCIA:g} relativo)" if redondeo else "")
                  + f", {len(distintos)} distintos"
                  + (f", {len(registros)} registros distintos" if registros else "")
                  + (f", {len(sin_huella)} sin huella" if sin_huella else ""))
            for nombre in distintos:
                print(f"  DISTINTO: {nombre}")
            bien = bien and not distintos
        if conservar:
            destino = Path(conservar) / "ultima_repeticion"
            shutil.rmtree(destino, ignore_errors=True)
            shutil.copytree(dest / "resultados", destino)
            print(f"Resultados repetidos copiados en {destino}")
    return bien


if MODO == "huellas":
    huellas()
elif MODO == "comprobar":
    sys.exit(0 if comprobar() else 1)
elif MODO == "repetir":
    sys.exit(0 if repetir([int(x) for x in sys.argv[3:]]) else 1)
else:
    sys.exit(__doc__)
