"""Gramaticas independientes del contexto: definicion, lectura, simplificacion y analisis.

Cada produccion tiene una sola variable a la izquierda. Una variable es una letra
mayuscula o un nombre entre corchetes ([AXB]) o entre angulos (<expr>); los demas
simbolos son terminales de un caracter. El analizador es el de Earley, que acepta
cualquier gramatica independiente del contexto, con producciones lambda y ciclos
unitarios incluidos.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass

LAMBDA = "λ"
VACIOS = {"λ", "ε", "ϵ", "eps", "lambda"}
FLECHAS = ("::=", "->", "→")


class ErrorGramatica(ValueError):
    pass


def es_variable(simbolo: str) -> bool:
    return (len(simbolo) == 1 and simbolo.isupper()) or simbolo[:1] in "[<" and len(simbolo) > 2


def ver_simbolos(simbolos: tuple[str, ...] | list[str]) -> str:
    return "".join(simbolos) if simbolos else LAMBDA


@dataclass(frozen=True)
class Produccion:
    izquierda: str
    derecha: tuple[str, ...]

    def __str__(self) -> str:
        return f"{self.izquierda} → {ver_simbolos(self.derecha)}"


class Gramatica:
    def __init__(self, producciones: list[Produccion], inicial: str | None = None, nombre: str = ""):
        if not producciones:
            raise ErrorGramatica("La gramatica no tiene producciones.")
        self.producciones = list(dict.fromkeys(producciones))
        self.inicial = inicial or self.producciones[0].izquierda
        self.nombre = nombre
        izquierdas = list(dict.fromkeys(p.izquierda for p in self.producciones))
        usadas = [s for p in self.producciones for s in p.derecha if es_variable(s)]
        self.variables = list(dict.fromkeys(izquierdas + usadas))
        if self.inicial not in self.variables:
            raise ErrorGramatica(f"El simbolo inicial '{self.inicial}' no tiene producciones.")
        self.terminales = sorted({s for p in self.producciones for s in p.derecha if not es_variable(s)})
        self._por_variable = {v: [p for p in self.producciones if p.izquierda == v] for v in self.variables}

    def de(self, variable: str) -> list[Produccion]:
        return self._por_variable.get(variable, [])

    def texto(self) -> str:
        """Una linea por variable con sus alternativas separadas por |."""
        return "\n".join(f"{v} → " + " | ".join(ver_simbolos(p.derecha) for p in self.de(v))
                         for v in self.variables if self.de(v))

    def tupla(self) -> str:
        return (f"G = (V, Σ, P, {self.inicial}) con V = {{{', '.join(self.variables)}}}, "
                f"Σ = {{{', '.join(self.terminales)}}} y {len(self.producciones)} producciones")

    def renombrar(self, nombres: dict[str, str]) -> Gramatica:
        cambiar = lambda s: nombres.get(s, s)  # noqa: E731
        return Gramatica([Produccion(cambiar(p.izquierda), tuple(cambiar(s) for s in p.derecha))
                          for p in self.producciones], cambiar(self.inicial), self.nombre)


def _simbolos(texto: str, renglon: int) -> tuple[str, ...]:
    texto = texto.strip()
    if texto in VACIOS or texto == "":
        return ()
    simbolos, i = [], 0
    while i < len(texto):
        c = texto[i]
        if c.isspace():
            i += 1
        elif c in "[<":
            cierre = texto.find("]" if c == "[" else ">", i)
            if cierre == -1:
                raise ErrorGramatica(f"Renglon {renglon}: falta cerrar '{c}'.")
            simbolos.append(texto[i:cierre + 1])
            i = cierre + 1
        elif c in "λεϵ":
            i += 1
        else:
            simbolos.append(c)
            i += 1
    return tuple(simbolos)


def leer_texto(texto: str, nombre: str = "", inicial: str | None = None) -> Gramatica:
    """Un renglon por variable: S -> aSb | λ. Tambien se aceptan → y ::=."""
    producciones = []
    for n, renglon in enumerate(texto.splitlines(), start=1):
        renglon = renglon.split("#", 1)[0].strip()
        if not renglon:
            continue
        flecha = next((f for f in FLECHAS if f in renglon), None)
        if flecha is None:
            raise ErrorGramatica(f"Renglon {n}: falta la flecha (->, → o ::=).")
        izquierda, derecha = renglon.split(flecha, 1)
        lado = _simbolos(izquierda, n)
        if len(lado) != 1 or not es_variable(lado[0]):
            raise ErrorGramatica(f"Renglon {n}: el lado izquierdo debe ser una sola variable "
                                 f"(mayuscula o nombre entre corchetes) y es '{izquierda.strip()}'.")
        for alternativa in derecha.split("|"):
            producciones.append(Produccion(lado[0], _simbolos(alternativa, n)))
    return Gramatica(producciones, inicial, nombre)


def leer_jff_texto(texto: str, nombre: str = "") -> Gramatica:
    try:
        raiz = ET.fromstring(texto.strip())
    except ET.ParseError as e:
        raise ErrorGramatica(f"El archivo .jff no es XML valido: {e}") from e
    if raiz.findtext("type", default="").strip() != "grammar":
        raise ErrorGramatica("El archivo .jff no es una gramatica.")
    producciones = [Produccion(p.findtext("left").strip(), tuple((p.findtext("right") or "").strip()))
                    for p in raiz.iter("production")]
    return Gramatica(producciones, nombre=nombre)


def letras_para_jflap(g: Gramatica) -> dict[str, str]:
    """JFLAP solo admite variables de una letra mayuscula; S se reserva para el simbolo inicial."""
    largas = [v for v in g.variables if len(v) > 1]
    if not largas:
        return {}
    ocupadas = {v for v in g.variables if len(v) == 1} | set(g.terminales)
    libres = [c for c in "SABCDEFGHIJKLMNOPQRTUVWXYZ" if c not in ocupadas]
    if len(largas) > len(libres):
        raise ErrorGramatica(f"La gramatica tiene {len(g.variables)} variables y JFLAP admite a lo mas 26.")
    if g.inicial in largas:
        largas.remove(g.inicial)
        largas.insert(0, g.inicial)
    return dict(zip(largas, libres))


def escribir_jff_texto(g: Gramatica) -> str:
    g = g.renombrar(letras_para_jflap(g))
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "grammar"
    orden = sorted(g.producciones, key=lambda p: p.izquierda != g.inicial)
    for p in orden:
        nodo = ET.SubElement(raiz, "production")
        ET.SubElement(nodo, "left").text = p.izquierda
        ET.SubElement(nodo, "right").text = "".join(p.derecha) or None
    ET.indent(raiz, space="  ")
    return '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n' + ET.tostring(raiz, encoding="unicode") + "\n"


def leer_archivo(ruta) -> Gramatica:
    from pathlib import Path
    ruta = Path(ruta)
    texto = ruta.read_text(encoding="utf-8")
    if ruta.suffix == ".jff":
        return leer_jff_texto(texto, ruta.stem)
    return leer_texto(texto, ruta.stem)


def anulables(g: Gramatica) -> set[str]:
    nulas: set[str] = set()
    cambio = True
    while cambio:
        cambio = False
        for p in g.producciones:
            if p.izquierda not in nulas and all(s in nulas for s in p.derecha):
                nulas.add(p.izquierda)
                cambio = True
    return nulas


def generadoras(g: Gramatica) -> set[str]:
    utiles: set[str] = set()
    cambio = True
    while cambio:
        cambio = False
        for p in g.producciones:
            if p.izquierda not in utiles and all(not es_variable(s) or s in utiles for s in p.derecha):
                utiles.add(p.izquierda)
                cambio = True
    return utiles


def alcanzables(g: Gramatica) -> set[str]:
    vistas, pendientes = {g.inicial}, [g.inicial]
    while pendientes:
        for p in g.de(pendientes.pop()):
            for s in p.derecha:
                if es_variable(s) and s not in vistas:
                    vistas.add(s)
                    pendientes.append(s)
    return vistas


@dataclass
class Simplificacion:
    gramatica: Gramatica
    no_generadoras: list[str]
    inalcanzables: list[str]
    eliminadas: int


def simplificar(g: Gramatica) -> Simplificacion:
    """Quita las variables que no generan cadenas y luego las inalcanzables; el lenguaje no cambia."""
    gen = generadoras(g)
    if g.inicial not in gen:
        raise ErrorGramatica("El simbolo inicial no genera ninguna cadena: el lenguaje es vacio.")
    paso1 = Gramatica([p for p in g.producciones
                       if p.izquierda in gen and all(not es_variable(s) or s in gen for s in p.derecha)],
                      g.inicial, g.nombre)
    alc = alcanzables(paso1)
    paso2 = Gramatica([p for p in paso1.producciones if p.izquierda in alc], g.inicial, g.nombre)
    return Simplificacion(paso2, [v for v in g.variables if v not in gen],
                          [v for v in paso1.variables if v not in alc],
                          len(g.producciones) - len(paso2.producciones))


@dataclass
class Nodo:
    simbolo: str
    hijos: list[Nodo]


@dataclass
class Analisis:
    cadena: str
    aceptada: bool
    arbol: Nodo | None

    def derivacion(self) -> list[tuple[str, ...]]:
        return derivacion_izquierda(self.arbol) if self.arbol else []


def analizar(g: Gramatica, cadena: str) -> Analisis:
    """Earley con el ajuste de Aycock y Horspool para variables anulables."""
    n = len(cadena)
    nulas = anulables(g)
    prods = g.producciones
    columnas: list[list[tuple[int, int, int]]] = [[] for _ in range(n + 1)]
    vistos: list[set] = [set() for _ in range(n + 1)]

    def agregar(i: int, item: tuple[int, int, int]):
        if item not in vistos[i]:
            vistos[i].add(item)
            columnas[i].append(item)

    for k, p in enumerate(prods):
        if p.izquierda == g.inicial:
            agregar(0, (k, 0, 0))
    for i in range(n + 1):
        j = 0
        while j < len(columnas[i]):
            k, punto, origen = columnas[i][j]
            j += 1
            derecha = prods[k].derecha
            if punto < len(derecha):
                s = derecha[punto]
                if es_variable(s):
                    for k2, p2 in enumerate(prods):
                        if p2.izquierda == s:
                            agregar(i, (k2, 0, i))
                    if s in nulas:
                        agregar(i, (k, punto + 1, origen))
                elif i < n and cadena[i] == s:
                    agregar(i + 1, (k, punto + 1, origen))
            else:
                a = prods[k].izquierda
                for k2, punto2, origen2 in list(columnas[origen]):
                    d2 = prods[k2].derecha
                    if punto2 < len(d2) and d2[punto2] == a:
                        agregar(i, (k2, punto2 + 1, origen2))

    completos: dict[tuple[str, int], set[int]] = {}
    for i in range(n + 1):
        for k, punto, origen in columnas[i]:
            if punto == len(prods[k].derecha):
                completos.setdefault((prods[k].izquierda, origen), set()).add(i)
    for v in nulas:
        for i in range(n + 1):
            completos.setdefault((v, i), set()).add(i)

    aceptada = n in completos.get((g.inicial, 0), set())
    arbol = _arbol(g, cadena, completos, g.inicial, 0, n, set()) if aceptada else None
    return Analisis(cadena, aceptada, arbol)


def _arbol(g, cadena, completos, variable, i, j, en_curso) -> Nodo | None:
    """Reconstruye un arbol de derivacion de variable sobre cadena[i:j] a partir de la tabla de Earley."""
    clave = (variable, i, j)
    if clave in en_curso:
        return None
    en_curso = en_curso | {clave}
    for p in g.de(variable):
        hijos = _repartir(g, cadena, completos, p.derecha, 0, i, j, en_curso)
        if hijos is not None:
            return Nodo(variable, hijos)
    return None


def _repartir(g, cadena, completos, derecha, k, i, j, en_curso) -> list[Nodo] | None:
    if k == len(derecha):
        return [] if i == j else None
    s = derecha[k]
    if not es_variable(s):
        if i < j and cadena[i] == s:
            resto = _repartir(g, cadena, completos, derecha, k + 1, i + 1, j, en_curso)
            return None if resto is None else [Nodo(s, [])] + resto
        return None
    for fin in sorted(completos.get((s, i), set()), reverse=True):
        if fin > j:
            continue
        resto = _repartir(g, cadena, completos, derecha, k + 1, fin, j, en_curso)
        if resto is None:
            continue
        hijo = _arbol(g, cadena, completos, s, i, fin, en_curso)
        if hijo is not None:
            return [hijo] + resto
    return None


def derivacion_izquierda(arbol: Nodo) -> list[tuple[str, ...]]:
    """Formas sentenciales de la derivacion por la izquierda que describe el arbol."""
    formas = [(arbol.simbolo,)]
    frontera: list[Nodo] = [arbol]
    while True:
        k = next((i for i, x in enumerate(frontera) if es_variable(x.simbolo)), None)
        if k is None:
            return formas
        frontera = frontera[:k] + frontera[k].hijos + frontera[k + 1:]
        formas.append(tuple(x.simbolo for x in frontera))


def texto_derivacion(formas: list[tuple[str, ...]]) -> str:
    return " ⇒ ".join(ver_simbolos(f) for f in formas)


def dibujar_arbol(nodo: Nodo, prefijo: str = "", ultimo: bool = True, raiz: bool = True) -> list[str]:
    lineas = [nodo.simbolo if raiz else prefijo + ("└─ " if ultimo else "├─ ") + nodo.simbolo]
    hijos = nodo.hijos or ([Nodo(LAMBDA, [])] if es_variable(nodo.simbolo) else [])
    for k, h in enumerate(hijos):
        extension = "" if raiz else ("   " if ultimo else "│  ")
        lineas += dibujar_arbol(h, prefijo + extension, k == len(hijos) - 1, False)
    return lineas
