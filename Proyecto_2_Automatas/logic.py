import re


# ===== AST =====
class Const:
    def __init__(self, v): self.v = int(v)

    def __repr__(self): return str(self.v)


class Var:
    def __init__(self, nombre): self.nombre = nombre.upper()

    def __repr__(self): return self.nombre


class Not:
    def __init__(self, x): self.x = x

    def __repr__(self):
        if isinstance(self.x, (And, Or)): return f"({self.x})'"
        return f"{self.x}'"


class And:
    def __init__(self, cosas):
        self.cosas = tuple(cosas)

    def __repr__(self):
        partes = []
        for c in self.cosas:
            s = str(c)
            if isinstance(c, Or): s = f"({s})"
            partes.append(s)
        return "*".join(partes)


class Or:
    def __init__(self, cosas): self.cosas = tuple(cosas)

    def __repr__(self): return "+".join(str(c) for c in self.cosas)


# ===== normalizador + parser =====
simbolos = {"∨": "+", "|": "+", "+": "+", "·": "*", "∙": "*", "∧": "*", "&": "*", "*": "*", "¬": "'", "~": "'",
            "!": "'"}


def normalizar(txt: str) -> str:
    for k, v in simbolos.items(): txt = txt.replace(k, v)
    txt = re.sub(r"\s+", "", txt)
    # inserta * implícito: A(, )A, A'B, )(
    txt = re.sub(r"([A-Za-z0-9)'])(?=[A-Za-z(])", r"\1*", txt)
    return txt


class ParseError(Exception): pass


def parsear(txt: str):
    txt = normalizar(txt)
    if txt == "": raise ParseError("Expresión vacía")

    def strip_outer(s: str):
        if not (s.startswith("(") and s.endswith(")")): return s
        bal = 0
        for i, ch in enumerate(s):
            if ch == "(":
                bal += 1
            elif ch == ")":
                bal -= 1
            if bal == 0 and i != len(s) - 1: return s
        return s[1:-1]

    def p(s: str):
        s = strip_outer(s.strip())
        if s == "": raise ParseError("Expresión incompleta")

        bal = 0
        for i in range(len(s) - 1, -1, -1):
            ch = s[i]
            if ch == ")":
                bal += 1
            elif ch == "(":
                bal -= 1
            elif bal == 0 and ch == "+":
                return Or([p(s[:i]), p(s[i + 1:])])

        bal = 0
        for i in range(len(s) - 1, -1, -1):
            ch = s[i]
            if ch == ")":
                bal += 1
            elif ch == "(":
                bal -= 1
            elif bal == 0 and ch == "*":
                return And([p(s[:i]), p(s[i + 1:])])

        if s.endswith("'"):
            n = len(s) - len(s.rstrip("'"))
            core = s[:-n]
            if core == "": raise ParseError("Negación sin operando")
            node = p(core)
            for _ in range(n): node = Not(node)
            return node

        if s in ("0", "1"): return Const(s)
        if re.fullmatch(r"[A-Za-z]", s): return Var(s)
        if s.startswith("(") and s.endswith(")"): return p(strip_outer(s))
        raise ParseError(f"Expresión inválida: {s}")

    return p(txt)


# ===== util =====
def K(x): return repr(x)


def es_comp(a, b):
    return (isinstance(a, Not) and K(a.x) == K(b)) or (isinstance(b, Not) and K(b.x) == K(a))


def flat_and(lst):
    out = []
    for t in lst:
        if isinstance(t, And):
            out.extend(t.cosas)
        else:
            out.append(t)
    return out


def flat_or(lst):
    out = []
    for t in lst:
        if isinstance(t, Or):
            out.extend(t.cosas)
        else:
            out.append(t)
    return out


def uniq(xs):
    seen = set()
    out = []
    for t in xs:
        r = K(t)
        if r not in seen:
            seen.add(r)
            out.append(t)
    return out


# ===== reglas (una sola transformación por llamado) =====
def R_negaciones(e):
    if isinstance(e, Not) and isinstance(e.x, Not):
        return e.x.x, "Ley de Doble Negación"
    if isinstance(e, Not) and isinstance(e.x, Or):
        return And(tuple(Not(t) for t in e.x.cosas)), "Ley de De Morgan"
    if isinstance(e, Not) and isinstance(e.x, And):
        return Or(tuple(Not(t) for t in e.x.cosas)), "Ley de De Morgan"
    if isinstance(e, Not) and isinstance(e.x, Const):
        return Const(0 if e.x.v == 1 else 1), "Constante negada"
    return e, ""


def R_asociativa(e):
    if isinstance(e, Or):
        planos = flat_or(list(e.cosas))
        if len(planos) != len(e.cosas): return Or(tuple(planos)), "Ley Asociativa (+)"
    if isinstance(e, And):
        planos = flat_and(list(e.cosas))
        if len(planos) != len(e.cosas): return And(tuple(planos)), "Ley Asociativa (*)"
    return e, ""


def R_idempotencia(e):
    if isinstance(e, Or):
        u = uniq(list(e.cosas))
        if len(u) != len(e.cosas):
            return (u[0] if len(u) == 1 else Or(tuple(u))), "Ley de Idempotencia (+)"
    if isinstance(e, And):
        u = uniq(list(e.cosas))
        if len(u) != len(e.cosas):
            return (u[0] if len(u) == 1 else And(tuple(u))), "Ley de Idempotencia (*)"
    return e, ""


def R_neutro_anulador(e):
    if isinstance(e, Or):
        t = list(e.cosas)
        if any(isinstance(x, Const) and x.v == 1 for x in t): return Const(1), "Anulador (+)"
        t = [x for x in t if not (isinstance(x, Const) and x.v == 0)]
        if len(t) != len(e.cosas):
            return (Const(0) if len(t) == 0 else (t[0] if len(t) == 1 else Or(tuple(t)))), "Neutro (+)"
    if isinstance(e, And):
        t = list(e.cosas)
        if any(isinstance(x, Const) and x.v == 0 for x in t): return Const(0), "Anulador (*)"
        t = [x for x in t if not (isinstance(x, Const) and x.v == 1)]
        if len(t) != len(e.cosas):
            return (Const(1) if len(t) == 0 else (t[0] if len(t) == 1 else And(tuple(t)))), "Neutro (*)"
    return e, ""


def R_complemento(e):
    if isinstance(e, Or):
        t = uniq(list(e.cosas))
        for i in range(len(t)):
            for j in range(i + 1, len(t)):
                if es_comp(t[i], t[j]): return Const(1), "Complemento (+)"
    if isinstance(e, And):
        t = uniq(list(e.cosas))
        for i in range(len(t)):
            for j in range(i + 1, len(t)):
                if es_comp(t[i], t[j]): return Const(0), "Complemento (*)"
    return e, ""


def R_absorcion_or(e):
    if not isinstance(e, Or): return e, ""
    t = uniq(list(e.cosas))
    simples = {K(x): x for x in t if not isinstance(x, And)}
    keep = []
    ch = False
    for x in t:
        if isinstance(x, And):
            facs = {K(f) for f in flat_and([x])}
            if any(s in facs for s in simples):
                ch = True
            else:
                keep.append(x)
        else:
            keep.append(x)
    if ch:
        return (keep[0] if len(keep) == 1 else Or(tuple(keep))), "Absorción (+)"
    return e, ""


def R_absorcion_and(e):
    if not isinstance(e, And): return e, ""
    t = uniq(list(e.cosas))
    simples = {K(x): x for x in t if not isinstance(x, Or)}
    keep = []
    ch = False
    for x in t:
        if isinstance(x, Or):
            opciones = {K(o) for o in flat_or([x])}
            if any(s in opciones for s in simples):
                ch = True
            else:
                keep.append(x)
        else:
            keep.append(x)
    if ch:
        return (keep[0] if len(keep) == 1 else And(tuple(keep))), "Absorción (*)"
    return e, ""


def R_consenso_or(e):
    # X + X'Y -> X + Y (Y puede ser producto)
    if not isinstance(e, Or): return e, ""
    t = uniq(flat_or(list(e.cosas)))
    ch = False
    for i, x in enumerate(t):
        if isinstance(x, (And, Or)): continue
        for j, y in enumerate(t):
            if i == j or not isinstance(y, And): continue
            fac = flat_and([y])
            if any(es_comp(x, f) for f in fac):
                resto = [f for f in fac if not es_comp(x, f)]
                t[j] = (Const(1) if not resto else (resto[0] if len(resto) == 1 else And(tuple(resto))))
                ch = True
    if ch: return Or(tuple(t)), "Teorema del Consenso (+)"
    return e, ""


def R_consenso_and(e):
    # X*(X'+Y) -> X*Y
    if not isinstance(e, And): return e, ""
    t = uniq(flat_and(list(e.cosas)))
    simples = [s for s in t if not isinstance(s, Or)]
    out = []
    ch = False
    for x in t:
        if isinstance(x, Or):
            ops = flat_or([x])
            for s in simples:
                if any(es_comp(s, o) for o in ops):
                    ops = [o for o in ops if not es_comp(s, o)]
                    ch = True
            if not ops:
                out.append(Const(1))
            elif len(ops) == 1:
                out.append(ops[0])
            else:
                out.append(Or(tuple(ops)))
        else:
            out.append(x)
    if ch: return And(tuple(out)), "Teorema del Consenso (*)"
    return e, ""


def R_prod_sumas_comun(e):
    # (C+X)*(C+X') -> C
    if not isinstance(e, And): return e, ""
    ors = [t for t in e.cosas if isinstance(t, Or) and len(t.cosas) == 2]
    otros = [t for t in e.cosas if not isinstance(t, Or)]
    n = len(ors)
    for a in range(n):
        a1, a2 = ors[a].cosas
        for b in range(a + 1, n):
            b1, b2 = ors[b].cosas
            for (c, x, d, y) in ((a1, a2, b1, b2), (a1, a2, b2, b1), (a2, a1, b1, b2), (a2, a1, b2, b1)):
                if K(c) == K(d) and es_comp(x, y):
                    resto = otros + [c]
                    return (resto[0] if len(resto) == 1 else And(tuple(resto))), "Producto de sumas (común/complemento)"
    return e, ""


def R_pos_consenso(e):
    # (S+P)*(S+Q) -> S + P*Q  (consenso en POS)
    if not isinstance(e, And): return e, ""
    ors = [t for t in e.cosas if isinstance(t, Or)]
    for i in range(len(ors)):
        for j in range(i + 1, len(ors)):
            A = set(K(x) for x in flat_or([ors[i]]))
            B = set(K(x) for x in flat_or([ors[j]]))
            comunes = list(A & B)
            if comunes:
                def pick(cl):
                    for x in flat_or([ors[i]]):
                        if K(x) == cl: return x
                    for x in flat_or([ors[j]]):
                        if K(x) == cl: return x

                S = pick(sorted(comunes)[0])
                Pi = [x for x in flat_or([ors[i]]) if K(x) != K(S)]
                Qj = [x for x in flat_or([ors[j]]) if K(x) != K(S)]
                P = Const(1) if not Pi else (Pi[0] if len(Pi) == 1 else And(tuple(Pi)))
                Q = Const(1) if not Qj else (Qj[0] if len(Qj) == 1 else And(tuple(Qj)))
                PQ = (P if K(P) == K(Q) else And((P, Q)) if not (isinstance(P, Const) and P.v == 1) or not (
                            isinstance(Q, Const) and Q.v == 1) else Const(1))
                # reconstruir: s + (resto_and * PQ)
                resto = [x for x in e.cosas if x not in (ors[i], ors[j])]
                base = And(tuple(resto)) if resto else Const(1)
                out = Or((S, And((base, PQ)) if not (isinstance(base, Const) and base.v == 1) else PQ))
                return out, "Consenso POS ((S+P)(S+Q)→S+P*Q)"
    return e, ""


def R_factor_comun_or(e):
    if not isinstance(e, Or): return e, ""
    ands = [t for t in e.cosas if isinstance(t, And)]
    for i in range(len(ands)):
        for j in range(i + 1, len(ands)):
            A = flat_and([ands[i]])
            B = flat_and([ands[j]])
            sa = {K(x) for x in A}
            sb = {K(x) for x in B}
            comun = sorted(sa & sb)
            if comun:
                def pick(cl):
                    for x in A:
                        if K(x) == cl: return x
                    for x in B:
                        if K(x) == cl: return x

                comunes = [pick(cl) for cl in comun]
                Ra = [x for x in A if K(x) not in comun]
                Rb = [x for x in B if K(x) not in comun]
                izq = (Const(1) if not Ra else (Ra[0] if len(Ra) == 1 else And(tuple(Ra))))
                der = (Const(1) if not Rb else (Rb[0] if len(Rb) == 1 else And(tuple(Rb))))
                dentro = (izq if K(izq) == K(der) else Or((izq, der)))
                pref = (comunes[0] if len(comunes) == 1 else And(tuple(comunes)))
                nuevo = And((pref,) + (() if (isinstance(dentro, Const) and dentro.v == 1) else (dentro,)))
                otros = [x for x in e.cosas if x not in (ands[i], ands[j])]
                return Or(tuple(otros + [nuevo])), "Ley Distributiva (factor común)"
    return e, ""


def R_expansion_and(e):
    # Z*(X+Y) -> Z*X + Z*Y  (expandir 1 OR dentro del AND)
    if not isinstance(e, And): return e, ""
    partes = list(e.cosas)
    idx = next((i for i, t in enumerate(partes) if isinstance(t, Or)), None)
    if idx is None: return e, ""
    ornode = partes[idx]
    otros = [partes[i] for i in range(len(partes)) if i != idx]
    nuevos = []
    for term in flat_or([ornode]):
        prod = flat_and(otros + [term])
        nuevos.append(And(tuple(prod)) if len(prod) > 1 else prod[0])
    return Or(tuple(nuevos)), "Ley Distributiva (expansión)"


# orden de reglas (las más seguras primero)
REGLAS = [
    R_negaciones,
    R_asociativa,
    R_neutro_anulador,
    R_complemento,
    R_idempotencia,
    R_absorcion_or,
    R_absorcion_and,
    R_consenso_or,
    R_consenso_and,
    R_prod_sumas_comun,
    R_pos_consenso,
    R_factor_comun_or,
    R_expansion_and,
]


# ===== motor: un paso bottom-up =====
def _un_paso(e):
    # 1) intenta simplificar hijos primero
    if isinstance(e, Not):
        nuevo, pasos = _un_paso(e.x)
        if pasos: return Not(nuevo), pasos
    elif isinstance(e, And):
        for i, c in enumerate(e.cosas):
            nuevo, pasos = _un_paso(c)
            if pasos:
                nl = list(e.cosas)
                nl[i] = nuevo
                return And(tuple(nl)), pasos
    elif isinstance(e, Or):
        for i, c in enumerate(e.cosas):
            nuevo, pasos = _un_paso(c)
            if pasos:
                nl = list(e.cosas)
                nl[i] = nuevo
                return Or(tuple(nl)), pasos

    # 2) intenta transformar el nodo actual
    for regla in REGLAS:
        antes = repr(e)
        e2, nombre = regla(e)
        despues = repr(e2)
        if nombre and despues != antes:
            return e2, [(antes, nombre, despues, "")]
    return e, []


# ===== api esperada por tu UI =====
def simplificar_paso(e):
    return _un_paso(e)


def simplificar_expresion(texto):
    try:
        expr = parsear(texto)
    except Exception as err:
        return "error", [("entrada", "error parseo", str(err), "")]
    pasos = []
    actual = expr
    for _ in range(200):
        nuevo, p = _un_paso(actual)
        if not p: break
        pasos.extend(p)
        actual = nuevo
    return repr(actual), pasos


def representar(e):
    if isinstance(e, str): return e
    try:
        return str(e)
    except Exception:
        return f"{e}"
