"""Prueba 77 (añadido tras ver los datos): ACIERTOS POR LONGITUD EN LAS LENGUAS DONDE EL VOYNICH SUPERA A LOS NULOS.

Con el diccionario estricto, el Voynich supera a los ocho textos sin significado en las tres semillas con el alemán
medieval, el occitano medieval, el italiano y el chagatai. En la prueba 15 (turco) ese exceso eran cadenas de tres
letras. Aquí se ejecuta el mismo desglose por longitud (3, 4 y 5 o más letras) con el código de
`prueba_turco_aciertos.py` sin cambiarlo: se lee su texto, se sustituye solo la lengua y el nombre de los archivos de
salida, y se ejecuta.

Uso:  python3 -I analisis/prueba_aciertos_longitud.py <carpeta_proyecto> <lengua>
Escribe resultados/prueba_aciertos_longitud_<lengua>.csv y resultados/prueba_aciertos_longitud_<lengua>_palabras.json.
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LENGUA = sys.argv[2]
src = (AQUI / "prueba_turco_aciertos.py").read_text(encoding="utf-8")
for viejo, nuevo in (('LENGUA = "turco_anatolio"', f"LENGUA = {LENGUA!r}"),
                     ('"prueba_turco_aciertos.csv"', f'"prueba_aciertos_longitud_{LENGUA}.csv"'),
                     ('"prueba_turco_aciertos_palabras.json"', f'"prueba_aciertos_longitud_{LENGUA}_palabras.json"')):
    assert src.count(viejo) == 1, viejo
    src = src.replace(viejo, nuevo)
sys.argv = sys.argv[:2]
exec(compile(src, str(AQUI / "prueba_turco_aciertos.py"), "exec"), {"__name__": "__main__", "__file__": str(AQUI / "prueba_turco_aciertos.py")})
