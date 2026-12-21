"""Sella una predicción registrada antes de comprobarla: huella SHA-256 y commit local solo con ella.

Uso:
  python3 -I analisis/sellar_prediccion.py <carpeta> <prueba> <archivo_prediccion> [otros archivos...]

Ejemplo (prueba 72, tras la fase «calibrar» y antes de «comprobar»):
  python3 -I analisis/sellar_prediccion.py . 72 resultados/prueba_x_prediccion.json resultados/prueba_x_al_registrar.py.txt

Qué hace:
  1. Comprueba que los archivos existen, están en resultados/ y no están ya en git sin cambios.
  2. Añade una fila por archivo a resultados/PREDICCIONES_SELLADAS.tsv (prueba, archivo, SHA-256, fecha, cómo se selló).
  3. Hace un commit local que solo contiene esos archivos y el registro, con la identidad local del repositorio.

El commit no se sube: se publica con la tanda siguiente, y su posición en el historial (antes del commit que trae los
resultados) muestra que la predicción iba primero. Mientras el repositorio sea privado, la fecha solo la certifica su
titular; si se hace público, cualquiera puede comprobar la huella del archivo frente a la del registro.
"""
import datetime
import hashlib
import subprocess
import sys
from pathlib import Path

if len(sys.argv) < 4:
    sys.exit(__doc__)
ROOT = Path(sys.argv[1]).resolve()
PRUEBA = int(sys.argv[2])
ARCHIVOS = [Path(a) for a in sys.argv[3:]]
REGISTRO = ROOT / "resultados" / "PREDICCIONES_SELLADAS.tsv"
CABECERA = "prueba\tarchivo\tsha256\tfecha\tsellado\n"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if git("config", "--local", "user.email").stdout.strip().endswith("@users.noreply.github.com") is False:
    sys.exit("La identidad local de git no es la noreply del proyecto: no se sella.")
rutas = []
for a in ARCHIVOS:
    p = (ROOT / a).resolve()
    if not p.is_file():
        sys.exit(f"No existe: {a}")
    rel = p.relative_to(ROOT).as_posix()
    if not rel.startswith("resultados/"):
        sys.exit(f"Solo se sellan archivos de resultados/: {rel}")
    if git("ls-files", "--error-unmatch", rel).returncode == 0 and not git("diff", "--quiet", "HEAD", "--", rel).returncode:
        sys.exit(f"Ya está en git sin cambios, no hay nada que sellar: {rel}")
    rutas.append(rel)

ahora = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
if not REGISTRO.exists():
    REGISTRO.write_text(CABECERA, encoding="utf-8")
with open(REGISTRO, "a", encoding="utf-8") as f:
    for rel in rutas:
        f.write(f"{PRUEBA}\t{rel}\t{sha256(ROOT / rel)}\t{ahora}\tcommit local propio, antes de comprobar\n")
registro_rel = REGISTRO.relative_to(ROOT).as_posix()

r = git("add", "--", *rutas, registro_rel)
if r.returncode:
    sys.exit(r.stderr)
mensaje = (f"Seal the prediction of test {PRUEBA} before checking it\n\n"
           + "\n".join(f"{sha256(ROOT / rel)}  {rel}" for rel in rutas)
           + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n")
r = git("commit", "-m", mensaje, "--", *rutas, registro_rel)
if r.returncode:
    sys.exit(r.stdout + r.stderr)
commit = git("rev-parse", "--short", "HEAD").stdout.strip()
print(f"Prueba {PRUEBA}: {len(rutas)} archivo(s) sellados en el commit local {commit} ({ahora}).")
for rel in rutas:
    print(f"  {sha256(ROOT / rel)}  {rel}")
print("Citar en el registro: «Predicción sellada en el commit " + commit + " antes de comprobarla».")
