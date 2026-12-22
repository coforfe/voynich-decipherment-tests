"""Prueba 111, ANÁLISIS AÑADIDO TRAS VER EL RESULTADO (no es una comprobación registrada).

En el Voynich las palabras únicas son retoques o pegadas de palabras comunes 12-13 puntos más de lo que dan palabras falsas; en los textos reales, 4 como mucho.
1. ¿Es solo que las reglas de la palabra del Voynich van más allá de tres letras? Palabras falsas hechas con cuatro letras seguidas en vez de tres.
2. ¿Hace falta copiar? El mismo escriba sin copiar nada: solo la tabla de cifrado de Naibbe (letras al azar), que es también lo que daría un texto cifrado con ella.
3. PEGADAS: ¿son dos palabras sin el espacio? Si lo son, sus dos trozos deberían salir seguidos, como dos palabras, en otros sitios más que otros emparejados al azar
   (trozos de las pegadas, cambiando la segunda mitad de una por la de otra).

Uso:  python3 -I analisis/prueba_palabras_unicas_adicional.py <carpeta_proyecto>
"""
import collections
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_palabras_unicas as p111  # noqa: E402

SIN_COPIA = "tabla de Naibbe sin copiar"
NOMBRES = ["Voynich B", "Voynich A", "Romanche (Chiampel)", "Alemán medio (Nibelungos)", "Alemánico (Justinger)", "Italiano antiguo (Dante)", "Latín (César)", "Hebreo (Albo)", "Persa (Hafez)",
           "escriba de la 78", "escriba de la 105", "escriba de la 110", SIN_COPIA]


def falsas(voc, largos, rs, k):
    tr, vo = collections.defaultdict(list), set(voc)
    for w in voc:
        x = "^" * k + w + "$"
        for i in range(k, len(x)):
            tr[x[i - k:i]].append(x[i])
    falta, out = collections.Counter(largos), []
    for _ in range(300 * len(largos)):
        if not falta:
            break
        w = "^" * k
        while w[-1] != "$" and len(w) < 25 + k:
            w += rs.choice(tr[w[-k:]])
        w = w[k:].rstrip("$")
        if falta.get(len(w)) and w not in vo:
            out.append(w)
            falta[len(w)] -= 1
            falta += collections.Counter()
    return out


def uno(a):
    k, nom = a
    if nom == SIN_COPIA:
        its = p111.eh.generar(p111.esc.pgi.NUEVOS[1], {"p_copia": 0.0, "p_abrev": 0.0}, p111.SEED, p111.N)
    else:
        its = p111.cargar(nom)
    rs = random.Random(p111.SEED + 500 + k)
    pal = [w for _, L in its for w in L]
    c, letras = collections.Counter(pal), sorted(set("".join(pal)))
    com, uni = {w for w, n in c.items() if n >= p111.COMUN}, [w for w, n in c.items() if n == 1]
    cl = {w: p111.clase(w, com, letras) for w in uni}
    f = {"texto": nom, "palabras": len(pal), "distintas": len(c), "unicas": len(uni), "comunes": len(com), "explicadas": 100 * sum(x != "propia" for x in cl.values()) / len(uni)}
    for orden, m in ((2, "tres letras"), (3, "cuatro letras")):
        x = [p111.clase(w, com, letras) for _ in range(3) for w in falsas(sorted(c), [len(w) for w in uni], rs, orden)]
        f[f"falsas, {m}"] = 100 * sum(y != "propia" for y in x) / len(x)
        f[f"exceso, {m}"] = f["explicadas"] - f[f"falsas, {m}"]
    seg = collections.Counter((x, y) for _, L in its for x, y in zip(L, L[1:]))
    cortes = [[(w[:i], w[i:]) for i in range(2, len(w) - 1) if w[:i] in com and w[i:] in com] for w, x in cl.items() if x == "pegada"]
    f["pegadas"], f["pegadas_pct"] = len(cortes), 100 * len(cortes) / len(uni)
    v = statistics.mean(any(p in seg for p in q) for q in cortes)
    nul = []
    for _ in range(1000):
        o = [rs.choice(q) for q in cortes]
        b = [y for _, y in o]
        rs.shuffle(b)
        nul.append(statistics.mean((x, y) in seg for (x, _), y in zip(o, b)))
    # para comparar igual, un solo corte por palabra también en lo observado
    obs = [statistics.mean(rs.choice(q) in seg for q in cortes) for _ in range(200)]
    f.update(trozos_seguidos_alguna_vez=100 * v, trozos_seguidos=100 * statistics.mean(obs), trozos_al_azar=100 * statistics.mean(nul),
             p_trozos=(1 + sum(x >= statistics.mean(obs) for x in nul)) / 1001)
    return f


if __name__ == "__main__":
    with ProcessPoolExecutor(9) as ex:
        filas = list(ex.map(uno, enumerate(NOMBRES)))
    p111.pog.escribir("prueba_palabras_unicas_adicional.csv", filas)
    for f in filas:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})
