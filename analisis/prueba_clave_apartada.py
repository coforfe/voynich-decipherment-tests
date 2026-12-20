"""Prueba 19: ¿la «clave» del descifrado verboso sirve en páginas que no ha visto?

En las pruebas 14 (alemánico) y 15 (turco) el Voynich superó en algunos casos a la autocopia sin significado. Una clave
de verdad debe funcionar también en texto que no se usó para encontrarla; una clave que sólo se ha ajustado al ruido
pierde los aciertos fuera de su muestra. Aquí cada texto se parte en bloques alternos de 400 palabras (pares:
entrenamiento, impares: prueba). En la mitad de entrenamiento se aprenden las uniones de letras (BPE) y la clave con
el mismo código de hipotesis_verbosa.py; después se aplican, sin tocarlas, a la mitad apartada. El número de uniones
se elige por los aciertos en la mitad de entrenamiento, nunca por los de la apartada.

Textos por semilla: el control (texto real cifrado con un código verboso), Voynich A, Voynich B, dos Voynich falsos
(Markov de letras) y dos autocopias G4 (prueba 5). Lenguas: turco anatolio y alemánico (alemán alpino). Tres semillas.
Una unidad que no aparece en la mitad de entrenamiento se descifra como «?» (palabra fallada).

Uso:  python3 -I analisis/prueba_clave_apartada.py <carpeta_proyecto>
Escribe resultados/prueba_clave_apartada.csv.
"""
import collections
import csv
import random
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
SEMILLAS = [20261210, 20261216, 20261217]
LENGUAS = ["turco_anatolio", "aleman_alpino"]
BLOQUE = 400
G4 = dict(p_nueva=0.45, p_exacta=0.85, p_local=0.3, p_linea=0.0, ventana=300, p_ini=0.5)  # prueba 5


def definiciones(fichero, marca, argv):
    src = (AQUI / fichero).read_text(encoding="utf-8")
    sys.argv = argv
    ns = {"__name__": "definiciones", "__file__": str(AQUI / fichero)}
    exec(compile(src[:src.index(marca)], fichero, "exec"), ns)
    return ns


ha = definiciones("hipotesis_autocopia.py", "# Calibración", ["x", str(ROOT)])


def bpe_aprender(palabras, n_merges):
    """Las mismas uniones que hipotesis_verbosa.bpe, devueltas como lista ordenada."""
    vocab = collections.Counter(tuple(w) for w in palabras)
    uniones = []
    for _ in range(n_merges):
        pares = collections.Counter()
        for w, c in vocab.items():
            for a, b in zip(w, w[1:]):
                pares[(a, b)] += c
        if not pares:
            break
        a, b = max(pares, key=pares.get)
        uniones.append((a, b))
        nuevo = collections.Counter()
        for w, c in vocab.items():
            nuevo[aplicar_una(w, a, b)] += c
        vocab = nuevo
    return uniones


def aplicar_una(w, a, b):
    out, i = [], 0
    while i < len(w):
        if i + 1 < len(w) and w[i] == a and w[i + 1] == b:
            out.append(a + b)
            i += 2
        else:
            out.append(w[i])
            i += 1
    return tuple(out)


def bpe_aplicar(palabras, uniones):
    cache = {}
    out = []
    for p in palabras:
        if p not in cache:
            w = tuple(p)
            for a, b in uniones:
                w = aplicar_una(w, a, b)
            cache[p] = w
        out.append(cache[p])
    return out


def partir(palabras):
    bloques = [palabras[i:i + BLOQUE] for i in range(0, len(palabras), BLOQUE)]
    return ([w for b in bloques[0::2] for w in b], [w for b in bloques[1::2] for w in b])


def aciertos(dec, frec, minimo):
    largas = [w for w in dec if len(w) >= 3]
    t = max(1, len(largas))
    ok = [w for w in largas if "?" not in w and frec.get(w, 0) >= minimo]
    return 100 * len(ok) / t, 100 * sum(len(w) >= 5 for w in ok) / t


if __name__ == "__main__":
    filas = []
    t0 = time.time()
    for lengua in LENGUAS:
        hv = definiciones("hipotesis_verbosa.py", "# Experimento", ["x", str(ROOT), lengua])
        np, N = hv["np"], hv["N_PRUEBA"]
        vms = hv["leer_voynich"]()
        entreno, prueba = hv["LENGUAS"][lengua]
        frec = dict(collections.Counter(entreno))
        # comprobación: las uniones aprendidas dan la misma segmentación que hipotesis_verbosa.bpe
        muestra = vms["B"][:3000]
        assert bpe_aplicar(muestra, bpe_aprender(muestra, 40)) == hv["bpe"](muestra, 40)
        LP3 = hv["modelo_trigramas"](entreno)
        f1 = collections.Counter(c for w in entreno for c in w)
        P1 = np.array([0] + [f1[c] + 1 for c in hv["ALFA"][1:]], float)
        P1 = P1 / P1[1:].sum()
        for semilla in SEMILLAS:
            rs = random.Random(semilla)
            textos = {"Control: texto real cifrado": hv["cifrar"](prueba[:N], hv["codigo_verboso"](entreno, rs), rs),
                      "Voynich A": vms["A"], "Voynich B": vms["B"][:N]}
            for i in range(2):
                textos[f"Voynich falso {i + 1}"] = hv["markov_nulo"](vms["B"], N, rs)
            for i in range(2):
                textos[f"Autocopia G4 {i + 1}"] = ha["autocopia"](N, random.Random(semilla + 100 + i), **G4)[0]
            for nombre, txt in textos.items():
                ent, apa = partir(txt)
                mejor = None
                for nm in hv["MERGES"]:
                    uniones = bpe_aprender(ent, nm)
                    s_ent = bpe_aplicar(ent, uniones)
                    clave, _ = hv["resolver_homofono"](s_ent, LP3, P1, rs)
                    s_apa = bpe_aplicar(apa, uniones)
                    d_ent = ["".join(clave.get(u, "?") for u in w) for w in s_ent]
                    d_apa = ["".join(clave.get(u, "?") for u in w) for w in s_apa]
                    r = {}
                    for minimo, etq in ((1, "todas"), (2, "estricto")):
                        r[f"ent_{etq}"], r[f"ent_{etq}_5mas"] = aciertos(d_ent, frec, minimo)
                        r[f"apa_{etq}"], r[f"apa_{etq}_5mas"] = aciertos(d_apa, frec, minimo)
                    r["unidades_nuevas_apartada"] = len({u for w in s_apa for u in w} - set(clave))
                    if mejor is None or r["ent_todas"] > mejor[1]["ent_todas"]:
                        mejor = (nm, r)
                nm, r = mejor
                filas.append({"lengua": lengua, "semilla": semilla, "texto": nombre, "uniones_bpe": nm,
                              **{k: round(v, 2) for k, v in r.items()}})
                print(f"[{time.time() - t0:5.0f}s] {lengua:15} {semilla} {nombre:28} nm={nm:2} "
                      f"entreno {r['ent_todas']:5.1f} / apartada {r['apa_todas']:5.1f}   "
                      f"estricto {r['ent_estricto']:5.1f} / {r['apa_estricto']:5.1f}", flush=True)

    with (ROOT / "resultados" / "prueba_clave_apartada.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=filas[0].keys())
        w.writeheader()
        w.writerows(filas)
