"""Importa maquinas de Turing de JFLAP construidas con bloques y caracteres especiales.

JFLAP permite que un estado sea un bloque (otra maquina guardada dentro del archivo o en
un .jff aparte), transiciones que solo leen (dejan el simbolo y no mueven la cabeza) y los
comodines '~' (cualquier simbolo; al escribir, el mismo que se leyo) y '!x' (cualquiera
menos x). Aqui todo eso se traduce a una MaquinaTuring normal: los bloques se copian con
el prefijo 'bloque/' y los comodines se cambian por una transicion por cada simbolo.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from turing import ErrorTuring, MaquinaTuring, TransicionMT, sin_quedarse

ETIQUETAS = ("state", "block", "transition", "note")


@dataclass
class Plano:
    estados: list[str]
    inicial: str
    finales: set[str]
    transiciones: list[tuple[str, str, str, str, str, int]]


def _automata(nodo: ET.Element) -> ET.Element:
    interno = nodo.find("automaton")
    return interno if interno is not None else nodo


def _simbolo(texto: str | None, blanco: str) -> str:
    """JFLAP guarda el blanco como elemento vacio o como el caracter □."""
    texto = (texto or "").strip().replace("□", blanco)
    return texto or blanco


def _aplanar(nodo: ET.Element, carpeta: Path | None, prefijo: str, blanco: str, salir: str, nivel: int = 0,
             heredadas: dict | None = None) -> Plano:
    if nivel > 20:
        raise ErrorTuring("Los bloques del archivo se contienen a si mismos.")
    # Las definiciones de bloques de niveles superiores tambien se pueden usar aqui.
    definiciones = dict(heredadas or {})
    definiciones.update({c.tag: c for c in nodo if c.tag not in ETIQUETAS})
    ids, estados, entradas, salidas, transiciones = {}, [], {}, {}, []
    inicial, finales = None, set()
    for e in list(nodo.findall("state")) + list(nodo.findall("block")):
        nombre = prefijo + (e.get("name") or f"q{e.get('id')}")
        if nombre in ids.values():
            nombre = f"{nombre}#{e.get('id')}"
        ids[e.get("id")] = nombre
        sub = None
        etiqueta = (e.findtext("tag") or "").strip()
        if e.tag == "block" and etiqueta:
            if etiqueta in definiciones:
                # Una definicion vacia (MachineN sin contenido) es un estado comun.
                sub = _automata(definiciones[etiqueta]) if len(definiciones[etiqueta]) else None
            elif carpeta is not None and (carpeta / etiqueta).exists():
                sub = _automata(ET.parse(carpeta / etiqueta).getroot())
            elif etiqueta.endswith(".jff"):
                raise ErrorTuring(f"No se encontro la definicion del bloque '{etiqueta}'.")
        if sub is not None:
            interno = _aplanar(sub, carpeta, nombre + "/", blanco, salir, nivel + 1, definiciones)
            estados += interno.estados
            entradas[nombre] = interno.inicial
            salidas[nombre] = set(interno.estados) if salir == "detenerse" else interno.finales
            transiciones += interno.transiciones
        else:
            estados.append(nombre)
            entradas[nombre], salidas[nombre] = nombre, {nombre}
        if e.find("initial") is not None:
            inicial = nombre
        if e.find("final") is not None:
            finales.add(nombre)
    if inicial is None:
        raise ErrorTuring("El archivo no declara estado inicial (<initial/>).")
    for t in nodo.findall("transition"):
        origen, destino = ids[t.findtext("from").strip()], ids[t.findtext("to").strip()]
        lee = _simbolo(t.findtext("read"), blanco)
        # Una transicion de bloque que solo lee conserva el simbolo y no mueve la cabeza.
        escribe = _simbolo(t.findtext("write"), blanco) if t.find("write") is not None else "~"
        mueve = (t.findtext("move") or "S").strip() or "S"
        for q in sorted(salidas[origen]):
            transiciones.append((q, lee, escribe, mueve, entradas[destino], nivel))
    return Plano(estados, entradas[inicial], {q for f in finales for q in salidas[f]}, transiciones)


def _coincide(patron: str, simbolo: str, blanco: str) -> bool:
    if patron == "~":
        return True
    if patron.startswith("!"):
        # '!' solo significa "cualquiera menos el blanco".
        return simbolo != (patron[1:] or blanco)
    return patron == simbolo


def leer_jff_bloques(texto: str, nombre: str = "", carpeta: Path | None = None, blanco: str = "B",
                     entrada: list[str] | None = None, finales: set[str] | None = None,
                     salir: str = "finales") -> MaquinaTuring:
    """Una cinta. 'finales' permite elegir cuales estados finales cuentan como aceptacion.

    salir = "detenerse": se sale de un bloque cuando su maquina se detiene (no tiene transicion);
    salir = "finales": solo se sale desde los estados finales del bloque. En los dos casos una
    transicion del bloque tiene prioridad sobre las de los niveles de afuera.
    """
    try:
        raiz = ET.fromstring(texto.strip())
    except ET.ParseError as e:
        raise ErrorTuring(f"El archivo .jff no es XML valido: {e}") from e
    if int(raiz.findtext("tapes", default="1").strip() or 1) != 1:
        raise ErrorTuring("Solo se importan con bloques las maquinas de una cinta.")
    plano = _aplanar(_automata(raiz), carpeta, "", blanco, salir)
    literales = {s for t in plano.transiciones for s in t[1:3] if s != "~" and not s.startswith("!")}
    literales |= {t[1][1:] for t in plano.transiciones if t[1].startswith("!") and len(t[1]) > 1}
    simbolos = sorted((literales | set(entrada or [])) - {blanco}) + [blanco]
    lista, vistas = [], {}
    for q, lee, escribe, mueve, destino, nivel in sorted(plano.transiciones, key=lambda t: -t[5]):
        for s in simbolos:
            if not _coincide(lee, s, blanco):
                continue
            nueva = TransicionMT(q, (s,), destino, (s if escribe == "~" else escribe,), (mueve,))
            previa = vistas.get((q, s))
            if previa is not None:
                if previa[0] != nueva and previa[1] == nivel:
                    raise ErrorTuring(f"La maquina no es determinista: {previa[0]} y {nueva}.")
                continue
            vistas[(q, s)] = (nueva, nivel)
            lista.append(nueva)
    if entrada is None:
        entrada = [s for s in simbolos if s != blanco]
    aceptacion = plano.finales if finales is None else {q for q in plano.finales if q in finales}
    return sin_quedarse(plano.estados, entrada, simbolos, blanco, plano.inicial, aceptacion, lista, nombre)


def tiene_bloques(texto: str) -> bool:
    return "<block" in texto or "~" in texto or "<read>!" in texto


def leer_archivo_bloques(ruta, **opciones) -> MaquinaTuring:
    ruta = Path(ruta)
    return leer_jff_bloques(ruta.read_text(encoding="utf-8"), ruta.stem, ruta.parent, **opciones)
