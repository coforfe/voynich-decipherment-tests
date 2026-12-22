"""Prueba 94: ¿HAY SIGNOS EQUIVALENTES QUE SE ELIGEN POR HOJA O POR PLIEGO? (PREDICCIÓN SELLADA)

Las pruebas 84 a 91 vieron que el texto cambia de pliego en pliego, sobre todo en la forma de las palabras: en la 88, 42 de
66 parejas de signos variaban por pliegos (8 tras Bonferroni). Una explicación de criptógrafo: algunos signos serían dos
maneras de escribir lo mismo (homófonos, variantes de letra) y quien escribía elegía una u otra por costumbre o por una
clave que cambiaba de una sesión a otra. Si es así, (1) habrá parejas de signos que se sustituyen en las mismas palabras y
cuya preferencia se mantiene en toda la hoja, en palabras distintas; (2) si la sesión es el pliego, las dos hojas del pliego
compartirán la preferencia; y (3) al unir esos signos, el parecido de texto entre las hojas de un pliego (prueba 84) bajará.

Medida (para cada pareja x, y de signos con al menos un 0,5 % de los signos; ch, sh y las «gallows» con pedestal cuentan como
un signo): se buscan los MARCOS, palabras con un hueco donde caben x e y y dan dos palabras que existen. Cada aparición es una
elección (x o y) en una hoja; se le resta la proporción de su marco en su grupo (cuadernillo, escriba de Davis y lengua de
Currier). Los marcos se reparten al azar en dos mitades, y se mide la correlación, entre las hojas de cada grupo, de la
preferencia en una mitad con la de la otra: si una hoja prefiere x en unas palabras y también en otras, la preferencia es
de la hoja y no de cada palabra. Media de cuatro repartos; nulo: 2.000 permutaciones de las hojas dentro de cada grupo.
Pareja EQUIVALENTE si p < 0,05 / número de parejas medidas (Bonferroni, una cola) y con al menos 300 elecciones.

Para las parejas equivalentes: ¿comparten la preferencia las dos hojas de un pliego? (correlación de la preferencia de las
dos hojas frente a emparejamientos al azar en su grupo, como en la 84). ¿Cuánto baja el parecido de pliego de la prueba 84
(medida A, representación «ambas», con la distancia descontada) al unirlas, frente a unir parejas de signos al azar con
frecuencias parecidas? La bajada se mide sobre el exceso de la medida respecto a su nulo.

Controles (sin mirar el Voynich): cinco textos reales colocados en las mismas hojas, grupos y pliegos que el Voynich, con el
mismo número de palabras por hoja: Dante, Boccaccio, Muntaner, Curial e Güelfa y los Nibelungos. Positivos: tres letras
frecuentes reciben un signo gemelo; cada pliego tiene su costumbre (proporción del gemelo, Beta(2, 2), o más débil, Beta(5, 5)).
Negativos: los mismos textos sin gemelos (parejas que se marcan sin serlo).

Fases: calibrar (controles y predicción) y comprobar (Voynich).
Uso:  python3 -I analisis/prueba_signos_equivalentes.py <carpeta_proyecto> calibrar|comprobar
"""
import collections
import csv
import datetime
import hashlib
import json
import math
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prueba_texto_pliegos as p84  # noqa: E402

h3 = p84.pis.pcl.h3
ROOT = Path(sys.argv[1]).resolve()
RES = ROOT / "resultados"
FASE = sys.argv[2] if len(sys.argv) > 2 else "calibrar"
SEED = 20261294
PRED = RES / "prueba_signos_equivalentes_prediccion.json"
COPIA = RES / "prueba_signos_equivalentes_al_registrar.py.txt"
GLIFOS = [("cth", "T"), ("ckh", "K"), ("cph", "P"), ("cfh", "F"), ("ch", "C"), ("sh", "S")]
MIN_FREC, MIN_ELEC, MIN_HOJAS, REPARTOS, PERM, RONDAS = 0.005, 300, 20, 4, 2000, 8
VECES_84 = 4000
AZAR_UNION = 40
TEXTOS = [("Dante", "dante_texto.txt"), ("Boccaccio", "boccaccio_texto.txt"), ("Muntaner", "muntaner_texto.txt"),
          ("Curial e Güelfa", "curial_texto.txt"), ("Nibelungos", "nibelunge_texto.txt")]
GEMELOS = 3
PROCESOS = 10


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def fusionar(w):
    for a, b in GLIFOS:
        w = w.replace(a, b)
    return w


# ------------------------------------------------------------------------------------------------ datos
def hojas_voynich():
    H = p84.cargar()
    for h in H:
        h["pal"] = [fusionar(w) for w in h["caras"]["r"] + h["caras"]["v"]]
    return H


def hojas_texto(H, nombre, rng, gemelos=None, beta=(2, 2), por="pliego"):
    """Las mismas hojas (grupo, pliego, número de palabras), con palabras seguidas de un texto real.
    gemelos: letras que reciben un gemelo (su mayúscula) con una costumbre por pliego (o por hoja)."""
    pal = (h3.REF / ".." / "derivados" / nombre).read_text(encoding="utf-8").split()
    pal = [w for w in pal if w.isalpha() and w.isascii()]
    inicio = int(rng.integers(0, len(pal) - sum(len(h["pal"]) for h in H) - 1))
    costumbre = {}
    out, i = [], inicio
    for h in H:
        n = len(h["pal"])
        ws = pal[i:i + n]
        i += n
        if gemelos:
            clave = (h["q"], h["b"]) if por == "pliego" else h["n"]
            if clave not in costumbre:
                costumbre[clave] = {c: rng.beta(*beta) for c in gemelos}
            p = costumbre[clave]
            ws = ["".join(c.upper() if c in p and rng.random() < p[c] else c for c in w) for w in ws]
        out.append({**{k: h[k] for k in ("n", "q", "b", "h", "l")}, "pal": ws})
    return out


def elegir_gemelos(H, rng):
    c = collections.Counter(ch for h in H for w in h["pal"] for ch in w)
    orden = [x for x, _ in c.most_common()]
    return sorted(rng.choice(orden[3:12], GEMELOS, replace=False).tolist())


# ------------------------------------------------------------------------------------------------ medida
class Libro:
    def __init__(self, H):
        self.H = H
        self.D = p84.Diseno([{**h, "caras": {"r": h["pal"], "v": []}} for h in H])
        self.grupo = np.full(len(H), -1)
        for g, ii in enumerate(self.D.grupos.values()):
            self.grupo[ii] = g
        self.vocab = collections.Counter(w for h in H for w in h["pal"])
        c = collections.Counter(ch for w, k in self.vocab.items() for ch in w for _ in range(k))
        tot = sum(c.values())
        self.signos = sorted(x for x, k in c.items() if k / tot >= MIN_FREC)
        self.frec = {x: c[x] / tot for x in c}

    def elecciones(self, x, y):
        """Por cada aparición en un marco válido: (hoja, marco, 1 si x)."""
        marcos = {}
        for w in self.vocab:
            for i, ch in enumerate(w):
                if ch in (x, y):
                    otra = w[:i] + (y if ch == x else x) + w[i + 1:]
                    if otra in self.vocab:
                        marcos.setdefault(w, []).append((w[:i] + "_" + w[i + 1:], ch == x))
        hoja, marco, esx = [], [], []
        ids = {}
        for k, h in enumerate(self.H):
            if self.grupo[k] < 0:
                continue
            for w in h["pal"]:
                for m, ex in marcos.get(w, ()):
                    hoja.append(k)
                    marco.append(ids.setdefault(m, len(ids)))
                    esx.append(ex)
        return np.array(hoja, int), np.array(marco, int), np.array(esx, float), len(ids)

    def permutaciones(self, rng):
        """PERM permutaciones de las hojas dentro de cada grupo (las que no tienen grupo se quedan en su sitio)."""
        P = np.tile(np.arange(len(self.H)), (PERM, 1))
        for g in range(self.grupo.max() + 1):
            m = np.nonzero(self.grupo == g)[0]
            P[:, m] = rng.permuted(np.tile(m, (PERM, 1)), axis=1)
        return P

    def residuos(self, hoja, marco, esx):
        """Elección menos la proporción de su marco dentro de su grupo."""
        g = self.grupo[hoja]
        clave = marco * 100 + g
        u, inv = np.unique(clave, return_inverse=True)
        media = np.bincount(inv, esx) / np.bincount(inv)
        return esx - media[inv]

    def preferencia(self, hoja, r, peso_min=3):
        n = np.bincount(hoja, minlength=len(self.H))
        s = np.bincount(hoja, r, minlength=len(self.H))
        return np.where(n >= peso_min, s / np.maximum(n, 1), np.nan), n

    def coherencia(self, x, y, rng):
        hoja, marco, esx, nm = self.elecciones(x, y)
        fila = {"x": x, "y": y, "elecciones": len(hoja), "marcos": nm,
                "prop_x": float(esx.mean()) if len(esx) else float("nan")}
        if len(hoja) < MIN_ELEC or nm < 4:
            return fila
        r = self.residuos(hoja, marco, esx)
        obs, nul = [], []
        P = self.permutaciones(rng)               # las mismas permutaciones en los cuatro repartos
        for _ in range(REPARTOS):
            mitad = rng.integers(0, 2, nm)[marco]
            a, _ = self.preferencia(hoja[mitad == 0], r[mitad == 0])
            b, _ = self.preferencia(hoja[mitad == 1], r[mitad == 1])
            ok = ~np.isnan(a) & ~np.isnan(b) & (self.grupo >= 0)
            if ok.sum() < 8:
                return fila
            ac, bc = np.zeros(len(self.H)), np.zeros(len(self.H))
            for g in np.unique(self.grupo[ok]):     # centrar dentro de cada grupo; las hojas sin dato valen 0
                m = ok & (self.grupo == g)
                ac[m] = a[m] - a[m].mean()
                bc[m] = b[m] - b[m].mean()
            den = np.linalg.norm(ac) * np.linalg.norm(bc) or 1.0
            obs.append(float(ac @ bc / den))
            nul.append(bc[P] @ ac / den)
            idx = np.nonzero(ok)[0]
        nul = np.mean(np.array(nul), axis=0)
        o = float(np.mean(obs))
        z = (o - nul.mean()) / (nul.std() or 1)
        fila.update(correlacion=o, nulo_medio=float(nul.mean()), z=float(z),
                    p=(float((nul >= o - 1e-12).sum()) + 1) / (len(nul) + 1), p_normal=0.5 * math.erfc(z / math.sqrt(2)),
                    hojas=int(len(idx)))
        return fila

    def pliego(self, x, y, rng):
        """¿Comparten la preferencia por x las dos hojas de cada pliego? Nulo: emparejamientos al azar en el grupo."""
        hoja, marco, esx, _ = self.elecciones(x, y)
        r = self.residuos(hoja, marco, esx)
        s, n = self.preferencia(hoja, r, peso_min=5)
        conj = [p for p in self.D.reales() if not np.isnan(s[p[0]]) and not np.isnan(s[p[1]])]
        if len(conj) < 5:
            return {"pliegos": len(conj)}
        Z = np.full((len(s), len(s)), np.nan)
        for ii in self.D.grupos.values():
            ii = np.array([i for i in ii if not np.isnan(s[i])])
            if len(ii) < 2:
                continue
            v = (s[ii] - s[ii].mean()) / (s[ii].std() or 1)
            Z[np.ix_(ii, ii)] = np.outer(v, v)
        a, b = np.array(conj).T
        obs = float(np.nanmean(Z[a, b]))
        Na, Nb = self.D.emparejamientos(PERM, rng)
        nul = np.nanmean(Z[Na, Nb], axis=1)
        return {"pliegos": len(conj), "pliego_valor": obs, "pliego_nulo": float(np.nanmean(nul)),
                "pliego_p": (float((nul >= obs - 1e-12).sum()) + 1) / (len(nul) + 1)}

    def senal_84(self, uniones, rng):
        """Medida A de la prueba 84 (representación «ambas», distancia descontada) con los signos unidos."""
        def unir(w):
            for x, y in uniones:
                w = w.replace(y, x)
            return w
        textos = [[unir(w) for w in h["pal"]] for h in self.H]
        Hs = [{**h, "caras": {"r": t, "v": []}} for h, t in zip(self.H, textos)]
        E = p84.Espacio(Hs)
        v, nul, p, n, _ = p84.prueba_A(self.D, E.mat(textos, "ambas"), self.D.reales(), VECES_84, rng)
        return v, float(nul.mean()), p


def unir_en(H, x, y):
    return [{**h, "pal": [w.replace(y, x) for w in h["pal"]]} for h in H]


def medir_libro(a):
    """Rondas: se miden todas las parejas, se une la más fuerte de las equivalentes y se vuelve a medir, hasta que no quede
    ninguna (una pareja que contiene un signo con costumbre propia hereda esa costumbre: por eso se une de una en una)."""
    nombre, H, semilla, union = a
    rng = np.random.default_rng(semilla)
    filas, eq, Hr = [], [], H
    for ronda in range(1, RONDAS + 1):
        L = Libro(Hr)
        pares = [(x, y) for i, x in enumerate(L.signos) for y in L.signos[i + 1:]]
        fr = []
        for x, y in pares:
            f = L.coherencia(x, y, rng)
            f.update(libro=nombre, ronda=ronda)
            fr.append(f)
        medidas = [f for f in fr if "p" in f and f["hojas"] >= MIN_HOJAS]
        alfa = 0.05 / max(len(medidas), 1)
        for f in medidas:
            f["equivalente"] = f["p_normal"] < alfa and f["p"] <= 1 / (PERM + 1) + 1e-12
        filas += fr
        sig = [f for f in medidas if f["equivalente"]]
        if not sig:
            break
        mejor = max(sig, key=lambda f: (f["z"], f["x"], f["y"]))
        mejor["unida"] = True
        mejor.update(L.pliego(mejor["x"], mejor["y"], rng))
        eq.append((mejor["x"], mejor["y"]))
        Hr = unir_en(Hr, mejor["x"], mejor["y"])
    L = Libro(H)
    res = {"libro": nombre, "parejas_medidas_ronda_1": sum(1 for f in filas if f["ronda"] == 1 and "p" in f),
           "rondas": ronda, "equivalentes": eq}
    if union:
        v0, n0, p0 = L.senal_84([], rng)
        res.update(senal_84=v0, senal_84_nulo=n0, senal_84_p=p0)
        if eq:
            v1, n1, p1 = L.senal_84(eq, rng)
            azar = []
            for _ in range(AZAR_UNION):
                elegidas, usados = [], set()
                for x, y in eq:      # parejas al azar con frecuencias parecidas, sin repetir signo
                    cand = sorted((abs(math.log(L.frec[a] / L.frec[x])) + abs(math.log(L.frec[b] / L.frec[y])), a, b)
                                  for a in L.signos for b in L.signos if a < b and {a, b}.isdisjoint(usados)
                                  and (a, b) not in eq)[:12]
                    _, a2, b2 = cand[int(rng.integers(len(cand)))]
                    elegidas.append((a2, b2))
                    usados |= {a2, b2}
                azar.append(L.senal_84(elegidas, rng)[0])
            res.update(senal_84_unidas=v1, senal_84_unidas_p=p1, senal_84_azar_media=float(np.mean(azar)),
                       senal_84_azar_p=(float((np.array(azar) <= v1 + 1e-12).sum()) + 1) / (len(azar) + 1),
                       baja=1 - (v1 - n0) / (v0 - n0) if v0 > n0 else float("nan"),
                       baja_azar=1 - (float(np.mean(azar)) - n0) / (v0 - n0) if v0 > n0 else float("nan"))
    return filas, res


def escribir(nombre, filas):
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with (RES / nombre).open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=campos)
        wr.writeheader()
        wr.writerows(filas)


def controles(H):
    rng = np.random.default_rng(SEED)
    tareas = []
    for k, (nombre, f) in enumerate(TEXTOS):
        base = hojas_texto(H, f, np.random.default_rng(SEED + k))
        gem = elegir_gemelos(base, rng)
        tareas.append((f"{nombre} · sin gemelos", base, SEED + 10 + k, True))
        for j, (beta, por) in enumerate((((2, 2), "pliego"), ((5, 5), "pliego"), ((2, 2), "hoja"))):
            Hg = hojas_texto(H, f, np.random.default_rng(SEED + k), gemelos=gem, beta=beta, por=por)
            tareas.append((f"{nombre} · gemelos {'+'.join(gem)} · Beta{beta} por {por}", Hg, SEED + 100 * (j + 1) + k, j == 0))
    return tareas


def calibrar():
    if PRED.exists():
        raise SystemExit(f"{PRED} ya existe: la predicción no se sobrescribe")
    t = time.time()
    H = hojas_voynich()
    tareas = controles(H)
    with ProcessPoolExecutor(PROCESOS) as ex:
        res = list(ex.map(medir_libro, tareas))
    filas = [f for fs, _ in res for f in fs]
    resumen = []
    for (nombre, Hc, _, _), (_, r) in zip(tareas, res):
        gem = nombre.split("gemelos ")[1].split(" ·")[0].split("+") if "gemelos " in nombre else []
        verdad = {(c.upper(), c) if c.upper() < c else (c, c.upper()) for c in gem}
        eq = set(map(tuple, r["equivalentes"]))
        r.update(gemelos="+".join(gem), aciertos=len(eq & verdad), falsos=len(eq - verdad), equivalentes=" ".join("/".join(p) for p in sorted(eq)))
        resumen.append(r)
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    escribir("prueba_signos_equivalentes_calibracion.csv", filas)
    escribir("prueba_signos_equivalentes_calibracion_resumen.csv", resumen)

    def tipo(r):
        return "negativo" if not r["gemelos"] else r["libro"].split(" · ")[-1]
    pot = collections.defaultdict(list)
    for r in resumen:
        pot[tipo(r)].append(r)
    doc = {"prueba": 94, "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "script_sha256": sha(__file__),
           "controles": {k: {"libros": len(v), "gemelos_encontrados": sum(r["aciertos"] for r in v),
                             "gemelos_puestos": GEMELOS * len(v) if k != "negativo" else 0,
                             "parejas_falsas": sum(r["falsos"] for r in v),
                             "baja_senal_84_media": float(np.mean([r["baja"] for r in v if "baja" in r])) if any("baja" in r for r in v) else None}
                         for k, v in pot.items()},
           "informativa": bool(sum(r["aciertos"] for r in pot["Beta(2, 2) por pliego"]) >= 0.8 * GEMELOS * len(pot["Beta(2, 2) por pliego"])
                                and sum(r["falsos"] for r in pot["negativo"]) <= len(pot["negativo"])),
           "lo_ya_visto": "Prueba 88: de 66 parejas de signos, 42 varían por pliegos con p < 0,05 y 8 resisten Bonferroni; las que "
                          "más, «ey», «ok» y las que llevan e. Pruebas 84 y 85: el texto se parece por pliegos (z 6,7). Prueba 37: A y B "
                          "difieren en la ortografía interna. Se sabe por la bibliografía que k y t, p y f, ch y sh se han propuesto como "
                          "variantes (NO VERIFICADO aquí). No se ha medido ninguna pareja de signos del Voynich con este método.",
           "regla": "Una pareja es equivalente si p < 0,05 / parejas medidas (aproximación normal, una cola) y ninguna permutación la "
                    "iguala, con al menos 300 elecciones. La prueba es informativa si en los controles Beta(2, 2) por pliego se "
                    "encuentra al menos el 80 % de los gemelos y en los negativos hay como mucho una pareja falsa por libro de media. "
                    "Para cada pareja equivalente del Voynich se informa si la comparten las dos hojas del pliego (p < 0,05). Unirlas "
                    "«explica» el parecido de pliego si el exceso de la medida A de la 84 sobre su nulo baja al menos a la mitad y más "
                    "que con uniones al azar (p < 0,05).",
           "prediccion": ["Se encuentra al menos una pareja equivalente en el Voynich (la preferencia se mantiene en toda la hoja).",
                          "Entre ellas está k/t (o ok/ot, por la prueba 88).",
                          "Unirlas no explica el parecido de pliego: el exceso de la medida A de la 84 baja menos de la mitad.",
                          "No se predice si las dos hojas del pliego comparten la preferencia."],
           "segundos": round(time.time() - t)}
    PRED.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copy2(__file__, COPIA)
    print(json.dumps(doc["controles"], ensure_ascii=False, indent=1))


def comprobar():
    doc = json.loads(PRED.read_text(encoding="utf-8"))
    assert sha(__file__) == doc["script_sha256"] == sha(COPIA), "el script cambió tras registrar"
    H = hojas_voynich()
    filas, r = medir_libro(("Voynich", H, SEED + 1, True))
    for f in filas:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items() if k not in ("libro",)}, flush=True)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    escribir("prueba_signos_equivalentes.csv", filas)
    escribir("prueba_signos_equivalentes_resumen.csv", [{**r, "equivalentes": " ".join("/".join(p) for p in r["equivalentes"])}])


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[FASE]()
