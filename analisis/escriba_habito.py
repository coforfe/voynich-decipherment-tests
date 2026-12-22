"""Motor de la prueba 110: el escriba sin mensaje de la 105 (escriba_completo.py) con dos gestos nuevos que pueden dar muchas palabras de un solo uso.

  habito    h: al copiar piensa doce palabras de lo que tiene a la vista y prefiere las que le resultan familiares: peso min(veces escrita, tope)^h. Con el
  tope      tope, a partir de unas pocas veces todas le son igual de familiares: queda un fondo de palabras conocidas, y las raras se quedan en un uso;
  mitades   m: con probabilidad m junta el principio de la palabra que copia con el final de otra que tiene a la vista.
Los demás mandos son los de escriba_completo.py. Con h = m = 0 es aquel escriba.
"""
import collections
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escriba_completo as esc  # noqa: E402

CANDIDATAS = 12
_C = {}


def clase():
    if "c" in _C:
        return _C["c"]
    E = esc.entorno()
    h3 = E["pai"].h3

    class EscribaHabito(E["clase"]):
        def __init__(self, rs, letras, habito=0.0, tope=3, mitades=0.0, **kw):
            super().__init__(rs, letras, **kw)
            self.habito, self.tope, self.mitades, self.frec = habito, tope, mitades, collections.Counter()

        def apuntar(self, w):
            self.frec[w] += 1
            super().apuntar(w)

        def vista(self):
            v = self.todas[-self.ventana:]
            if not self.habito:
                return self.rs.choice(v)
            op = [self.rs.choice(v) for _ in range(CANDIDATAS)]
            return self.rs.choices(op, [max(1, min(self.tope, self.frec[w])) ** self.habito for w in op])[0]

        def _copia(self):
            if not (self.habito or self.mitades):
                return super()._copia()
            rs, pos = self.rs, len(self.L)
            previa = self.lineas[-1] if self.lineas else None
            if previa and rs.random() < self.p_local:
                w = previa[min(len(previa) - 1, max(0, pos + rs.choice([-1, 0, 0, 1])))]
            else:
                w = self.vista()
            if self.mitades and len(w) >= 2 and rs.random() < self.mitades:
                x = rs.choice(self.todas[-self.ventana:])
                if len(x) >= 2:
                    w = w[:(len(w) + 1) // 2] + x[len(x) // 2:]
            if rs.random() < self.p_retoque:
                w = h3.mutar(w, rs)
                while rs.random() < self.p_mut:
                    w = h3.mutar(w, rs)
            return w
    _C["c"] = EscribaHabito
    return EscribaHabito


def generar(texto, mandos, sem, n=10000):
    """Como esc.generar, con el escriba nuevo."""
    E, c = esc.entorno(), clase()
    E["pai"].h3.rs = random.Random(sem + 3)
    if texto[0] not in E["letras"]:
        E["letras"][texto[0]] = "".join(esc.psc.textos(E["pai"], [texto])[texto[0]])
    x = c(random.Random(sem + 1), E["letras"][texto[0]], **{**E["base36"], **mandos})
    return esc.pgc.con_parrafos(E["ec"].items_de(x.escribir(n + 300), n), E["largos"], random.Random(sem + 2))
