"""Pruebas 44 y 45: DOS LENGUAS INVENTADAS DE LA ÉPOCA (ideas «locas» C1 y C2).

44. Las *voces magicae* del *Ars notoria* (oraciones con nombres «caldeos, griegos y hebreos» sin sentido, siglo XIII en
    adelante), en la traducción inglesa de Robert Turner (1657), que las deja sin traducir. OCR del Internet Archive.
45. La *Lingua ignota* de Hildegarda de Bingen (siglo XII): un glosario de unas mil palabras inventadas con su glosa
    latina y alemana, en la edición de Steinmeyer y Sievers, *Die althochdeutschen Glossen*, vol. III (OCR del Internet
    Archive).

Si el Voynich fuera una lengua inventada de este tipo, sus palabras se parecerían a las de estas listas en forma. Como
las dos fuentes son listas de palabras distintas (no textos seguidos con líneas propias), se comparan en el nivel del
vocabulario: muestras de N palabras distintas (N = tamaño de la lista), sacadas al azar del vocabulario de cada texto
(50 muestras): longitud media, h2 (entropía de una letra conocida la anterior, sobre las palabras unidas), % de palabras
con otra de la muestra a una letra de distancia, entropía de la primera y de la última letra, y % de palabras que
terminan en uno de los cinco finales de dos letras más comunes de la muestra. Para las *voces*, además, cuántas se repiten
(palabras distintas por palabra), frente a trozos seguidos del Voynich y de las lenguas del mismo tamaño.

Extracción:
  voces    tramos de palabras seguidas que no están ni en el diccionario inglés del sistema (/usr/share/dict/words,
           con terminaciones inglesas antiguas -eth, -est, -th...) ni en el vocabulario de César: tramos de 6 o más, o de
           3 o más con al menos la mitad en mayúscula inicial (como se imprimen los nombres). La «ſ» larga se lee «s».
           El OCR tiene errores; algunas palabras latinas o inglesas mal leídas se cuelan.
  ignota   líneas del glosario (pp. 390-404 del volumen) con la forma «Palabra [marcas] glosa_latina ab|a|b ...»; se
           corrigen «cb» → «ch» y «ii» → «ü» → «u», errores frecuentes del OCR.

Uso:  python3 -I analisis/prueba_lenguas_inventadas.py <carpeta_proyecto>
"""
import collections
import csv
import math
import random
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_cifrador as ec  # noqa: E402
import hipotesis_sin_significado as hs  # noqa: E402

pn, pe, h3 = ec.pn, ec.pe, ec.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
RAW = ROOT / "datos" / "raw"
DER = ROOT / "datos" / "derivados"
SEED = 20261244
MUESTRAS = 50


def plano(w):
    w = w.lower().replace("ſ", "s")
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss"), ("j", "i"), ("v", "u"), ("w", "uu"), ("k", "c"), ("y", "i")):
        w = w.replace(a, b)
    return re.sub(r"[^a-z]", "", w)


def voces():
    dic = {w.strip().lower() for w in open("/usr/share/dict/words", encoding="utf-8")}
    reales = {n: (f, d) for n, f, d in pe.REALES}
    lat = {w.lower() for w in h3.leer_texto(*reales["Latín (César)"])}
    t = (RAW / "ars_notoria" / "turner_1657_djvu.txt").read_text(encoding="utf-8").replace("ſ", "s")
    toks = re.findall(r"[A-Za-z]+", t)

    def conocida(w):
        x = w.lower()
        if len(x) <= 2 or x in dic or x in lat or x + "e" in dic:
            return True
        return any(x.endswith(s) and x[:-len(s)] in dic for s in ("s", "es", "ed", "eth", "est", "th", "e", "ing", "ly", "d", "n"))
    rara = [not conocida(w) for w in toks]
    out, i = [], 0
    while i < len(toks):
        if rara[i]:
            j = i
            while j < len(toks) and rara[j]:
                j += 1
            tramo = toks[i:j]
            if len(tramo) >= 6 or (len(tramo) >= 3 and sum(w[0].isupper() for w in tramo) >= len(tramo) / 2):
                out += tramo
            i = j
        else:
            i += 1
    return out


def ignota():
    L = (RAW / "lingua_ignota" / "diealthochdeutsc03steiuoft_djvu.txt").read_text(encoding="utf-8").split("\n")
    ini = next(i for i, x in enumerate(L) if x.strip().startswith("GLOSSAE  HILDEGARDIS"))
    fin = next(i for i in range(ini, len(L)) if "DCCCCXLIV" in L[i])
    r = re.compile(r"^\s*(?:\d{1,4}\s+)?([A-ZÄÖÜ][A-Za-zÄÖÜäöüß]+)[^\s]*\s+(?:[\^'*\"°,.]+\s+)*([A-Za-zäöü][a-zäöü\-]*)\S*\s+(ab|ah|a|b|h|/;)(\s|$)")
    out = []
    for x in L[ini:fin]:
        m = r.match(x)
        if m:
            out.append(m.group(1).replace("cb", "ch").replace("ii", "ü"))
    return out


def rasgos(tipos, rs):
    n = len(tipos)
    fin2 = collections.Counter(w[-2:] for w in tipos if len(w) >= 2)
    top5 = {k for k, _ in fin2.most_common(5)}

    def ent(c):
        t = sum(c.values())
        return -sum(v / t * math.log2(v / t) for v in c.values())
    por_long = collections.defaultdict(list)
    for w in tipos:
        por_long[len(w)].append(w)
    vec = 0
    for w in tipos:
        if any(hs.dist1(w, v) for k in (len(w) - 1, len(w), len(w) + 1) for v in por_long.get(k, [])):
            vec += 1
    return {"long_media": statistics.mean(len(w) for w in tipos), "h2": hs.h2(tipos), "vecinos_pct": 100 * vec / n,
            "h_primera": ent(collections.Counter(w[0] for w in tipos)), "h_ultima": ent(collections.Counter(w[-1] for w in tipos)),
            "finales_top5_pct": 100 * sum(w[-2:] in top5 for w in tipos) / n}


if __name__ == "__main__":
    h3.rs = random.Random(SEED)
    rs = random.Random(SEED + 1)
    V = [plano(w) for w in voces()]
    V = [w for w in V if len(w) >= 2]
    I = [plano(w) for w in ignota()]
    I = sorted({w for w in I if len(w) >= 2})
    DER.mkdir(exist_ok=True)
    (DER / "ars_notoria_voces.txt").write_text(" ".join(V) + "\n", encoding="utf-8")
    (DER / "lingua_ignota_palabras.txt").write_text("\n".join(I) + "\n", encoding="utf-8")
    tv = sorted(set(V))
    print(f"voces: {len(V)} palabras, {len(tv)} distintas; ignota: {len(I)} palabras distintas")

    fuentes = {"Voynich B": [w for _, L in ec.voynich("B")[0] + ec.voynich("B")[1] for w in L],
               "Voynich A": [w for _, L in ec.voynich("A")[0] for w in L]}
    for nombre, f, d in pe.REALES:
        fuentes[nombre] = [w for w in (pn.limpiar(x) for x in h3.leer_texto(f, d)) if len(w) >= 2]
    filas = []
    for prueba, lista, tam in (("44", tv, len(tv)), ("45", I, len(I))):
        m = rasgos(lista, rs)
        filas.append({"prueba": prueba, "tipo": "Lengua inventada", "texto": "Voces del Ars notoria" if prueba == "44" else "Lingua ignota",
                      "palabras_distintas": tam, **{k: m[k] for k in m}})
        for nombre, pal in fuentes.items():
            tipos = sorted({w for w in pal if len(w) >= 2})
            if len(tipos) < tam:
                continue
            ms = [rasgos(rs.sample(tipos, tam), rs) for _ in range(MUESTRAS)]
            filas.append({"prueba": prueba, "tipo": "Voynich" if nombre.startswith("Voynich") else "Lengua real", "texto": nombre,
                          "palabras_distintas": tam, **{k: statistics.mean(x[k] for x in ms) for k in m}})
        for r in filas[-len(fuentes) - 1:]:
            print(f"{prueba} {r['texto']:32} L={r['long_media']:.2f} h2={r['h2']:.2f} vec={r['vecinos_pct']:5.1f} "
                  f"H1={r['h_primera']:.2f} Hn={r['h_ultima']:.2f} fin5={r['finales_top5_pct']:5.1f}", flush=True)

    # repetición de las voces frente a trozos seguidos del mismo tamaño
    rep = [{"texto": "Voces del Ars notoria", "palabras": len(V), "distintas_por_palabra": len(set(V)) / len(V)}]
    for nombre, pal in fuentes.items():
        vals = []
        for _ in range(20):
            k = rs.randrange(len(pal) - len(V))
            trozo = pal[k:k + len(V)]
            vals.append(len(set(trozo)) / len(trozo))
        rep.append({"texto": nombre, "palabras": len(V), "distintas_por_palabra": statistics.mean(vals)})
    for r in rep[:3]:
        print(f"repetición {r['texto']:28} distintas/palabra={r['distintas_por_palabra']:.3f}")
    with (RES / "prueba_lenguas_inventadas.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    with (RES / "prueba_lenguas_inventadas_repeticion.csv").open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rep[0]))
        wr.writeheader()
        wr.writerows(rep)
    print("FIN")
