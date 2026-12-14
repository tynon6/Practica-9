"""Conversiones entre gramaticas independientes del contexto y automatas de pila.

GIC a ADP: automata de tres estados que simula derivaciones por la izquierda.
ADP a GIC: construccion de las variables [p,X,q] (Hopcroft, Motwani y Ullman, 6.3).
No depende de Flet.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from automata_pila import AutomataPila, TransicionPila, ver
from gramatica_libre import Gramatica, Produccion, Simplificacion, anulables, es_variable, simplificar

# Color de cada numero de transicion: emoji para Markdown y codigo para la interfaz.
COLORES = [("🟥", "#D32F2F"), ("🟧", "#EF6C00"), ("🟨", "#B58900"), ("🟩", "#2E7D32"),
           ("🟦", "#1565C0"), ("🟪", "#7B1FA2"), ("🟫", "#6D4C41"), ("⬛", "#455A64")]


# Simbolos de pila nuevos: se toman del final del alfabeto para no confundirlos con estados como A o B.
RESERVA = "XWVUTRQPONMLKJIHGFEDCBA"


class ErrorConversion(ValueError):
    pass


def color(numero: int) -> tuple[str, str]:
    return COLORES[(numero - 1) % len(COLORES)]


def _libres(ocupados: set[str], candidatos: str = "ABCDEFGHIJKLMNOPQRTUVWXY") -> list[str]:
    return [c for c in candidatos if c not in ocupados]


def _estado_nuevo(ocupados: set[str], base: str) -> str:
    k = 0
    while f"{base}{k}" in ocupados:
        k += 1
    ocupados.add(f"{base}{k}")
    return f"{base}{k}"


@dataclass(frozen=True)
class Paso:
    numero: int
    tipo: str
    origen: str
    transicion: TransicionPila


@dataclass
class GicAAdp:
    gramatica: Gramatica
    nombres: dict[str, str]
    automata: AutomataPila
    pasos: list[Paso]

    def numero(self, t: TransicionPila) -> int:
        return next(p.numero for p in self.pasos if p.transicion == t)


TIPOS = {"inicial": "Transicion inicial", "produccion": "Produccion", "lectura": "Lectura de terminal",
         "salida": "Salida"}


def gic_a_adp(g: Gramatica, fondo: str = "Z") -> GicAAdp:
    """q0 coloca S sobre el fondo, q1 expande variables y consume terminales, q2 acepta.

    Al salir se saca el fondo, asi que el automata acepta por pila vacia y tambien por estado final.
    """
    largas = [v for v in g.variables if len(v) > 1 or v == fondo]
    nombres = dict(zip(largas, _libres(set(g.variables) | set(g.terminales) | {fondo})))
    if len(nombres) < len(largas):
        raise ErrorConversion("No hay letras libres para renombrar las variables.")
    g = g.renombrar(nombres)
    if fondo in g.terminales:
        raise ErrorConversion(f"El simbolo de fondo '{fondo}' tambien es un terminal de la gramatica.")

    pasos = [Paso(1, "inicial", f"coloca {g.inicial} sobre {fondo}",
                  TransicionPila("q0", "", fondo, g.inicial + fondo, "q1"))]
    for p in g.producciones:
        pasos.append(Paso(len(pasos) + 1, "produccion", str(p),
                          TransicionPila("q1", "", p.izquierda, "".join(p.derecha), "q1")))
    for a in g.terminales:
        pasos.append(Paso(len(pasos) + 1, "lectura", f"terminal {a}", TransicionPila("q1", a, a, "", "q1")))
    pasos.append(Paso(len(pasos) + 1, "salida", f"saca {fondo} y acepta",
                      TransicionPila("q1", "", fondo, "", "q2")))
    ap = AutomataPila(["q0", "q1", "q2"], "q0", {"q2"}, [p.transicion for p in pasos], fondo, "vacia",
                      f"{g.nombre}-adp" if g.nombre else "adp")
    return GicAAdp(g, nombres, ap, pasos)


def es_fng(g: Gramatica) -> bool:
    """Forma Normal de Greibach: cada produccion es A -> aα con α solo de variables (S -> λ se permite)."""
    return all((not p.derecha and p.izquierda == g.inicial)
               or (p.derecha and not es_variable(p.derecha[0]) and all(es_variable(s) for s in p.derecha[1:]))
               for p in g.producciones)


def fng_a_adp(g: Gramatica, fondo: str = "Z") -> GicAAdp:
    """Para una gramatica en FNG: cada produccion A -> aα lee a y cambia A por α en un solo paso."""
    if not es_fng(g):
        raise ErrorConversion("La gramatica no esta en Forma Normal de Greibach.")
    base = gic_a_adp(g, fondo)
    g = base.gramatica
    pasos = [base.pasos[0]]
    for p in g.producciones:
        lee = p.derecha[0] if p.derecha else ""
        pasos.append(Paso(len(pasos) + 1, "produccion", str(p),
                          TransicionPila("q1", lee, p.izquierda, "".join(p.derecha[1:]), "q1")))
    pasos.append(Paso(len(pasos) + 1, "salida", base.pasos[-1].origen, base.pasos[-1].transicion))
    ap = AutomataPila(["q0", "q1", "q2"], "q0", {"q2"}, [p.transicion for p in pasos], fondo, "vacia",
                      f"{g.nombre}-fng-adp" if g.nombre else "fng-adp")
    return GicAAdp(g, base.nombres, ap, pasos)


def poda(conversion: GicAAdp, cadena: str):
    """Poda segura para el automata de una gramatica.

    Cada terminal en la pila se tiene que leer, y cada variable que no es anulable produce al menos un
    terminal; si hay mas de esos simbolos que entrada pendiente, la configuracion ya no puede aceptar.
    """
    g = conversion.gramatica
    minimos = set(g.terminales) | (set(g.variables) - anulables(g))

    def descartar(c) -> bool:
        return sum(1 for s in c.pila if s in minimos) > len(cadena) - c.posicion
    return descartar


def a_pila_vacia(ap: AutomataPila) -> AutomataPila:
    """Equivalente por pila vacia de un automata que acepta por estado final.

    Un fondo nuevo B impide vaciar la pila por accidente; desde cada estado final se vacia todo.
    """
    gamma = ap.alfabeto_pila
    fondo = _libres(set(gamma), RESERVA)[0]
    estados = set(ap.estados)
    inicio, vaciado = _estado_nuevo(estados, "i"), _estado_nuevo(estados, "v")
    nuevas = [TransicionPila(inicio, "", fondo, ap.simbolo_inicial + fondo, ap.inicial)] + list(ap.transiciones)
    for f in [q for q in ap.estados if q in ap.finales]:
        for y in gamma + [fondo]:
            nuevas.append(TransicionPila(f, "", y, "", vaciado))
    for y in gamma + [fondo]:
        nuevas.append(TransicionPila(vaciado, "", y, "", vaciado))
    return AutomataPila([inicio, *ap.estados, vaciado], inicio, set(), nuevas, fondo, "vacia", ap.nombre)


def un_simbolo_por_tope(ap: AutomataPila) -> AutomataPila:
    """Cada transicion saca exactamente un simbolo, como pide la construccion de [p,X,q]."""
    gamma = ap.alfabeto_pila
    estados = set(ap.estados)
    nuevas, extra = [], []
    for t in ap.transiciones:
        if len(t.saca) == 1:
            nuevas.append(t)
        elif not t.saca:
            nuevas += [TransicionPila(t.origen, t.lee, x, t.mete + x, t.destino) for x in gamma]
        else:
            actual = t.origen
            for k, x in enumerate(t.saca):
                ultimo = k == len(t.saca) - 1
                siguiente = t.destino if ultimo else _estado_nuevo(estados, "m")
                if not ultimo:
                    extra.append(siguiente)
                nuevas.append(TransicionPila(actual, t.lee if k == 0 else "", x, t.mete if ultimo else "",
                                             siguiente))
                actual = siguiente
    return AutomataPila([*ap.estados, *extra], ap.inicial, ap.finales, nuevas, ap.simbolo_inicial,
                        ap.criterio, ap.nombre)


def normalizar_jflap(ap: AutomataPila) -> AutomataPila:
    """Forma que exige Convert to Grammar de JFLAP: fondo Z, un solo estado final y cada transicion
    saca un simbolo y mete cero o dos. Acepta por estado final lo que el original acepta por pila vacia."""
    base = un_simbolo_por_tope(ap if ap.criterio == "vacia" else a_pila_vacia(ap))
    gamma = set(base.alfabeto_pila)
    cambio = {}
    if "Z" in gamma:
        cambio["Z"] = _libres(gamma, RESERVA)[0]
        gamma.add(cambio["Z"])
    marca = _libres(gamma, "MNOPQRTUVWXY")[0]
    renombrar = lambda s: "".join(cambio.get(c, c) for c in s)  # noqa: E731
    estados = set(base.estados) | {"s", "f"}
    nuevas = [TransicionPila("s", "", "Z", renombrar(base.simbolo_inicial) + "Z", base.inicial)]
    for t in base.transiciones:
        saca, mete = renombrar(t.saca), renombrar(t.mete)
        if len(mete) in (0, 2):
            nuevas.append(TransicionPila(t.origen, t.lee, saca, mete, t.destino))
            continue
        # Se apilan los simbolos de abajo hacia arriba con una marca encima y al final se quita la marca.
        actual = _estado_nuevo(estados, "n")
        nuevas.append(TransicionPila(t.origen, t.lee, saca, marca + mete[-1], actual))
        for y in reversed(mete[:-1]):
            siguiente = _estado_nuevo(estados, "n")
            nuevas.append(TransicionPila(actual, "", marca, marca + y, siguiente))
            actual = siguiente
        nuevas.append(TransicionPila(actual, "", marca, "", t.destino))
    for q in base.estados:
        nuevas.append(TransicionPila(q, "", "Z", "", "f"))
    intermedios = sorted(estados - set(base.estados) - {"s", "f"}, key=lambda q: int(q[1:]))
    return AutomataPila(["s", *base.estados, *intermedios, "f"], "s", {"f"}, nuevas, "Z", "final",
                        f"{ap.nombre}-normalizado" if ap.nombre else "normalizado")


@dataclass(frozen=True)
class Aporte:
    numero: int
    transicion: TransicionPila
    producciones: tuple[Produccion, ...]


@dataclass
class AdpAGic:
    original: AutomataPila
    preparado: AutomataPila
    notas: list[str]
    inicio: tuple[Produccion, ...]
    aportes: list[Aporte]
    completa: Gramatica
    simplificacion: Simplificacion

    @property
    def gramatica(self) -> Gramatica:
        return self.simplificacion.gramatica

    def numero_de(self, p: Produccion) -> int:
        """0 para las producciones del simbolo inicial."""
        return next((a.numero for a in self.aportes if p in a.producciones), 0)


def variable(p: str, x: str, q: str) -> str:
    return f"[{p},{x},{q}]"


def adp_a_gic(ap: AutomataPila) -> AdpAGic:
    """Una variable [p,X,q] genera lo que lleva de p a q sacando X de la pila."""
    notas = []
    preparado = ap
    if ap.criterio == "final":
        preparado = a_pila_vacia(ap)
        notas.append("El automata acepta por estado final; primero se construyo su equivalente por pila "
                     f"vacia con el fondo nuevo {preparado.simbolo_inicial} y el estado de vaciado "
                     f"{preparado.estados[-1]}.")
    if any(len(t.saca) != 1 for t in preparado.transiciones):
        preparado = un_simbolo_por_tope(preparado)
        notas.append("Las transiciones que no sacaban exactamente un simbolo se reemplazaron por "
                     "transiciones que sacan uno.")
    estados = preparado.estados
    inicio = tuple(Produccion("S", (variable(preparado.inicial, preparado.simbolo_inicial, p),))
                   for p in estados)
    aportes = []
    for n, t in enumerate(preparado.transiciones, start=1):
        lee = tuple(t.lee)
        producciones = []
        k = len(t.mete)
        if k == 0:
            producciones.append(Produccion(variable(t.origen, t.saca, t.destino), lee))
        else:
            for secuencia in product(estados, repeat=k):
                previos = (t.destino,) + secuencia[:-1]
                cuerpo = tuple(variable(r, y, s) for r, y, s in zip(previos, t.mete, secuencia))
                producciones.append(Produccion(variable(t.origen, t.saca, secuencia[-1]), lee + cuerpo))
        aportes.append(Aporte(n, t, tuple(producciones)))
    completa = Gramatica(list(inicio) + [p for a in aportes for p in a.producciones], "S",
                         f"{ap.nombre}-gic" if ap.nombre else "gic")
    return AdpAGic(ap, preparado, notas, inicio, aportes, completa, simplificar(completa))


def letras(g: Gramatica, evitar: set[str] = frozenset()) -> dict[str, str]:
    """Nombres de una letra para las variables [p,X,q], en el orden en que aparecen.

    evitar sirve para no repetir los simbolos de pila del automata original y no confundirlos.
    """
    largas = [v for v in g.variables if len(v) > 1]
    libres = _libres(set(g.variables) | set(g.terminales) | set(evitar), "ABCDEFGHIJKLMNOPQRTUVWXY")
    if len(largas) > len(libres):
        return {}
    return dict(zip(largas, libres))


def describir_transicion(t: TransicionPila) -> str:
    return f"δ({t.origen}, {ver(t.lee)}, {ver(t.saca)}) ∋ ({t.destino}, {ver(t.mete)})"


def es_triple(simbolo: str) -> bool:
    return es_variable(simbolo) and simbolo.startswith("[") and simbolo.count(",") == 2
