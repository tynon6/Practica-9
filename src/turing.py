"""Maquinas de Turing de una o varias cintas: definicion, validacion y archivos.

Notacion de Hopcroft, Motwani y Ullman: M = (Q, Σ, Γ, δ, q0, B, F). Cada transicion
lee un simbolo por cinta, escribe uno por cinta y mueve cada cabeza a la izquierda
(L) o a la derecha (R). S (quedarse) solo se admite en las maquinas multicinta y al
importar de JFLAP, donde se reemplaza por R y luego L.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

MOVIMIENTOS = {"L": "izquierda", "R": "derecha", "S": "sin mover"}


class ErrorTuring(ValueError):
    pass


@dataclass(frozen=True)
class TransicionMT:
    estado: str
    lee: tuple[str, ...]
    destino: str
    escribe: tuple[str, ...]
    mueve: tuple[str, ...]

    @property
    def etiqueta(self) -> str:
        """Como en JFLAP: leido ; escrito, movimiento (una parte por cinta)."""
        return " | ".join(f"{a} ; {b}, {d}" for a, b, d in zip(self.lee, self.escribe, self.mueve))

    def __str__(self) -> str:
        return f"{self.estado}, {' '.join(self.lee)} > {self.destino}, {' '.join(self.escribe)}, {' '.join(self.mueve)}"


def _lista(texto: str) -> list[str]:
    return [s.strip() for s in texto.replace(";", ",").split(",") if s.strip()]


@dataclass
class MaquinaTuring:
    estados: list[str]
    entrada: list[str]
    cinta: list[str]
    blanco: str
    inicial: str
    aceptacion: set[str]
    transiciones: list[TransicionMT]
    cintas: int = 1
    nombre: str = ""
    _delta: dict = field(default_factory=dict, repr=False)

    def __post_init__(self):
        self.estados = list(dict.fromkeys(self.estados))
        self.entrada = list(dict.fromkeys(self.entrada))
        self.cinta = list(dict.fromkeys(self.cinta))
        self.aceptacion = set(self.aceptacion)
        errores = self.errores()
        if errores:
            raise ErrorTuring(" ".join(errores))
        self._delta = {(t.estado, t.lee): t for t in self.transiciones}

    def errores(self) -> list[str]:
        errores = []
        if not self.estados:
            errores.append("Defina al menos un estado.")
        if self.inicial not in self.estados:
            errores.append(f"El estado inicial '{self.inicial}' no esta en la lista de estados.")
        for q in sorted(self.aceptacion - set(self.estados)):
            errores.append(f"El estado de aceptacion '{q}' no esta en la lista de estados.")
        if self.blanco not in self.cinta:
            errores.append(f"El blanco '{self.blanco}' debe pertenecer al alfabeto de cinta.")
        if self.blanco in self.entrada:
            errores.append(f"El blanco '{self.blanco}' no puede pertenecer al alfabeto de entrada.")
        for s in self.entrada:
            if s not in self.cinta:
                errores.append(f"El simbolo de entrada '{s}' no esta en el alfabeto de cinta.")
        vistas = {}
        for t in self.transiciones:
            for q in dict.fromkeys((t.estado, t.destino)):
                if q not in self.estados:
                    errores.append(f"La transicion {t} usa el estado '{q}', que no esta definido.")
            if not (len(t.lee) == len(t.escribe) == len(t.mueve) == self.cintas):
                errores.append(f"La transicion {t} no tiene un simbolo y un movimiento por cada una de las "
                               f"{self.cintas} cintas.")
                continue
            for s in t.lee + t.escribe:
                if s not in self.cinta:
                    errores.append(f"La transicion {t} usa el simbolo '{s}', que no esta en el alfabeto de cinta.")
            for d in t.mueve:
                if d not in MOVIMIENTOS or (d == "S" and self.cintas == 1):
                    errores.append(f"La transicion {t} tiene el movimiento '{d}'; use L o R.")
            clave = (t.estado, t.lee)
            if clave in vistas:
                errores.append(f"Hay dos transiciones para el estado {t.estado} con {' '.join(t.lee)}: "
                               f"{vistas[clave]} y {t}.")
            vistas[clave] = t
        return errores

    def delta(self, estado: str, lee: tuple[str, ...]) -> TransicionMT | None:
        return self._delta.get((estado, lee))

    def tupla(self) -> str:
        f = ", ".join(q for q in self.estados if q in self.aceptacion)
        texto = (f"M = (Q, Σ, Γ, δ, {self.inicial}, {self.blanco}, F) con Q = {{{', '.join(self.estados)}}}, "
                 f"Σ = {{{', '.join(self.entrada)}}}, Γ = {{{', '.join(self.cinta)}}}, F = {{{f}}}")
        return texto + (f"; {self.cintas} cintas" if self.cintas > 1 else "")


def leer_transicion(renglon: str, n: int = 0) -> TransicionMT:
    """Formato: estado, simbolo > destino, escribe, movimiento. Con varias cintas, simbolos separados por espacios."""
    if ">" not in renglon:
        raise ErrorTuring(f"Renglon {n}: falta '>' (estado, simbolo > destino, escribe, movimiento).")
    izquierda, derecha = renglon.split(">", 1)
    a, b = [p.strip() for p in izquierda.split(",")], [p.strip() for p in derecha.split(",")]
    if len(a) != 2 or len(b) != 3 or not all(a + b):
        raise ErrorTuring(f"Renglon {n}: se esperaba 'estado, simbolo > destino, escribe, movimiento' "
                          f"y se encontro '{renglon.strip()}'.")
    return TransicionMT(a[0], tuple(a[1].split()), b[0], tuple(b[1].split()), tuple(b[2].upper().split()))


def desde_texto(estados: str, entrada: str, cinta: str, blanco: str, inicial: str, aceptacion: str,
                transiciones: str, cintas: int = 1, nombre: str = "") -> MaquinaTuring:
    lista = []
    for n, renglon in enumerate(transiciones.splitlines(), start=1):
        if renglon.strip() and not renglon.strip().startswith("//"):
            lista.append(leer_transicion(renglon, n))
    nombres = _lista(estados) or list(dict.fromkeys([inicial.strip()] + [q for t in lista
                                                                          for q in (t.estado, t.destino)]))
    blanco = blanco.strip() or "B"
    simbolos = _lista(cinta) or sorted({s for t in lista for s in t.lee + t.escribe} | {blanco})
    return MaquinaTuring(nombres, _lista(entrada), simbolos, blanco, inicial.strip(), set(_lista(aceptacion)),
                         lista, cintas, nombre)


CAMPOS = ("estados", "entrada", "cinta", "blanco", "inicial", "aceptacion", "cintas")


def leer_texto(texto: str, nombre: str = "") -> MaquinaTuring:
    """Archivo de definicion: encabezados 'campo: valor' y despues una transicion por renglon."""
    campos, renglones = {}, []
    for renglon in texto.splitlines():
        limpio = renglon.strip()
        if not limpio or limpio.startswith("//"):
            continue
        clave = limpio.split(":", 1)[0].strip().lower()
        if ":" in limpio and clave in CAMPOS:
            campos[clave] = limpio.split(":", 1)[1].strip()
        else:
            renglones.append(limpio)
    return desde_texto(campos.get("estados", ""), campos.get("entrada", ""), campos.get("cinta", ""),
                       campos.get("blanco", "B"), campos.get("inicial", ""), campos.get("aceptacion", ""),
                       "\n".join(renglones), int(campos.get("cintas", "1")), nombre)


def escribir_texto(m: MaquinaTuring, comentario: str = "") -> str:
    lineas = [f"// {r}" for r in comentario.splitlines()] + [
        f"estados: {', '.join(m.estados)}", f"entrada: {', '.join(m.entrada)}", f"cinta: {', '.join(m.cinta)}",
        f"blanco: {m.blanco}", f"inicial: {m.inicial}",
        f"aceptacion: {', '.join(q for q in m.estados if q in m.aceptacion)}"]
    if m.cintas > 1:
        lineas.append(f"cintas: {m.cintas}")
    return "\n".join(lineas + [str(t) for t in m.transiciones]) + "\n"


def campos_editor(m: MaquinaTuring) -> dict[str, str]:
    return {"estados": ", ".join(m.estados), "entrada": ", ".join(m.entrada), "cinta": ", ".join(m.cinta),
            "blanco": m.blanco, "inicial": m.inicial,
            "aceptacion": ", ".join(q for q in m.estados if q in m.aceptacion),
            "transiciones": "\n".join(str(t) for t in m.transiciones)}


def escribir_jff_texto(m: MaquinaTuring, posiciones: dict | None = None) -> str:
    """El blanco se escribe como elemento vacio, que JFLAP muestra como □."""
    posiciones = posiciones or {q: (100 + 150 * i, 200) for i, q in enumerate(m.estados)}
    raiz = ET.Element("structure")
    ET.SubElement(raiz, "type").text = "turing"
    if m.cintas > 1:
        ET.SubElement(raiz, "tapes").text = str(m.cintas)
    nodo = ET.SubElement(raiz, "automaton")
    ids = {q: str(i) for i, q in enumerate(m.estados)}
    for q in m.estados:
        e = ET.SubElement(nodo, "state", id=ids[q], name=q)
        ET.SubElement(e, "x").text = f"{posiciones[q][0]:.1f}"
        ET.SubElement(e, "y").text = f"{posiciones[q][1]:.1f}"
        if q == m.inicial:
            ET.SubElement(e, "initial")
        if q in m.aceptacion:
            ET.SubElement(e, "final")
    sin_blanco = lambda s: None if s == m.blanco else s  # noqa: E731
    for t in m.transiciones:
        x = ET.SubElement(nodo, "transition")
        ET.SubElement(x, "from").text = ids[t.estado]
        ET.SubElement(x, "to").text = ids[t.destino]
        for k in range(m.cintas):
            atributos = {"tape": str(k + 1)} if m.cintas > 1 else {}
            ET.SubElement(x, "read", atributos).text = sin_blanco(t.lee[k])
            ET.SubElement(x, "write", atributos).text = sin_blanco(t.escribe[k])
            ET.SubElement(x, "move", atributos).text = t.mueve[k]
    ET.indent(raiz, space="  ")
    return '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n' + ET.tostring(raiz, encoding="unicode") + "\n"


def _parece_de_entrada(s: str) -> bool:
    return s.islower() or s.isdigit() or s in "()+*"


def leer_jff_texto(texto: str, nombre: str = "", blanco: str = "B", entrada: list[str] | None = None) -> MaquinaTuring:
    """Importa una maquina de Turing de JFLAP. El .jff no guarda Σ; si no se da, se propone con los
    simbolos leidos que parecen de entrada (minusculas, digitos y parentesis) y se puede corregir."""
    try:
        raiz = ET.fromstring(texto.strip())
    except ET.ParseError as e:
        raise ErrorTuring(f"El archivo .jff no es XML valido: {e}") from e
    if raiz.findtext("type", default="").strip() != "turing":
        raise ErrorTuring("El archivo .jff no es una maquina de Turing.")
    cintas = int(raiz.findtext("tapes", default="1").strip() or 1)
    nodo = raiz.find("automaton") if raiz.find("automaton") is not None else raiz
    ids, estados, finales, inicial = {}, [], set(), None
    for e in nodo.iter("state"):
        nom = e.get("name") or f"q{e.get('id')}"
        ids[e.get("id")] = nom
        estados.append(nom)
        if e.find("initial") is not None:
            inicial = nom
        if e.find("final") is not None:
            finales.add(nom)
    if inicial is None:
        raise ErrorTuring("El archivo no declara estado inicial (<initial/>).")

    def por_cinta(t, etiqueta):
        nodos = t.findall(etiqueta)
        if cintas > 1:
            nodos = sorted(nodos, key=lambda n: int(n.get("tape", "1")))
        return tuple((n.text or "").strip() or blanco for n in nodos)

    lista = []
    for t in nodo.iter("transition"):
        mueve = tuple(m if m != blanco else "S" for m in por_cinta(t, "move"))
        lista.append(TransicionMT(ids[t.findtext("from").strip()], por_cinta(t, "read"),
                                  ids[t.findtext("to").strip()], por_cinta(t, "write"), mueve))
    simbolos = sorted({s for t in lista for s in t.lee + t.escribe} - {blanco}) + [blanco]
    if entrada is None:
        entrada = sorted({s for t in lista for s in t.lee if s != blanco and _parece_de_entrada(s)})
    if cintas == 1 and any("S" in t.mueve for t in lista):
        return sin_quedarse(estados, entrada, simbolos, blanco, inicial, finales, lista, nombre)
    return MaquinaTuring(estados, entrada, simbolos, blanco, inicial, finales, lista, cintas, nombre)


def sin_quedarse(estados, entrada, simbolos, blanco, inicial, finales, lista, nombre="") -> MaquinaTuring:
    """Cambia cada movimiento S por R hacia un estado auxiliar que regresa con L sin modificar la cinta."""
    nuevas, auxiliares = [], {}
    for t in lista:
        if t.mueve != ("S",):
            nuevas.append(t)
            continue
        if t.destino not in auxiliares:
            aux = f"{t.destino}'"
            while aux in estados or aux in auxiliares.values():
                aux += "'"
            auxiliares[t.destino] = aux
            nuevas += [TransicionMT(aux, (s,), t.destino, (s,), ("L",)) for s in simbolos]
        nuevas.append(TransicionMT(t.estado, t.lee, auxiliares[t.destino], t.escribe, ("R",)))
    return MaquinaTuring(estados + list(auxiliares.values()), entrada, simbolos, blanco, inicial, finales,
                         nuevas, 1, nombre)


def leer_archivo(ruta) -> MaquinaTuring:
    ruta = Path(ruta)
    texto = ruta.read_text(encoding="utf-8")
    if ruta.suffix == ".jff":
        definicion = ruta.with_suffix(".txt")
        entrada = leer_texto(definicion.read_text(encoding="utf-8")).entrada if definicion.exists() else None
        return leer_jff_texto(texto, ruta.stem, entrada=entrada)
    return leer_texto(texto, ruta.stem)


def es_archivo_turing(ruta: Path) -> bool:
    try:
        texto = ruta.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    if ruta.suffix == ".jff":
        return "<type>turing</type>" in texto
    return ruta.suffix == ".txt" and "\ninicial:" in "\n" + texto and ">" in texto
