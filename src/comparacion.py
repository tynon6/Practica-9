"""Comparacion de resultados entre gramaticas y automatas de pila para una lista de cadenas.

Cada modelo responde acepta, rechaza o inconcluso. Una discrepancia entre resultados
concluyentes refuta la equivalencia; las coincidencias solo respaldan los casos probados.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import simulacion_pila as sp
from automata_pila import AutomataPila, ver
from conversion_pila import GicAAdp, poda
from gramatica_libre import Gramatica, analizar


@dataclass
class Modelo:
    nombre: str
    objeto: Gramatica | AutomataPila
    conversion: GicAAdp | None = None

    @property
    def tipo(self) -> str:
        return "GIC" if isinstance(self.objeto, Gramatica) else "ADP"

    def evaluar(self, cadena: str) -> str:
        if isinstance(self.objeto, Gramatica):
            return "acepta" if analizar(self.objeto, cadena).aceptada else "rechaza"
        descartar = poda(self.conversion, cadena) if self.conversion else None
        return sp.clasificar(sp.simular(self.objeto, cadena, descartar=descartar))


@dataclass
class Fila:
    cadena: str
    resultados: list[str]
    veredicto: str = field(init=False)

    def __post_init__(self):
        concluyentes = {r for r in self.resultados if r != "inconcluso"}
        if len(concluyentes) > 1:
            self.veredicto = "discrepancia"
        elif len(concluyentes) == len(set(self.resultados)):
            self.veredicto = "coinciden"
        else:
            self.veredicto = "sin decidir"


def comparar(modelos: list[Modelo], cadenas: list[str]) -> list[Fila]:
    return [Fila(w, [m.evaluar(w) for m in modelos]) for w in cadenas]


def resumen(filas: list[Fila]) -> str:
    cuenta = {v: sum(f.veredicto == v for f in filas) for v in ("coinciden", "discrepancia", "sin decidir")}
    texto = (f"{len(filas)} cadenas: {cuenta['coinciden']} coinciden, {cuenta['discrepancia']} con discrepancia, "
             f"{cuenta['sin decidir']} sin decidir.")
    if cuenta["discrepancia"]:
        return texto + " Una discrepancia entre resultados concluyentes refuta la equivalencia."
    return texto + " Las coincidencias respaldan los casos probados; la construccion justifica la equivalencia."


def reporte_md(modelos: list[Modelo], filas: list[Fila]) -> str:
    encabezado = ["Cadena"] + [f"{m.nombre} ({m.tipo})" for m in modelos] + ["Resultado"]
    lineas = ["| " + " | ".join(encabezado) + " |", "|" + "---|" * len(encabezado)]
    for f in filas:
        marca = {"coinciden": "coinciden", "discrepancia": "**DISCREPANCIA**", "sin decidir": "sin decidir"}
        lineas.append("| " + " | ".join([f"`{ver(f.cadena)}`", *f.resultados, marca[f.veredicto]]) + " |")
    return "\n".join(lineas) + "\n\n" + resumen(filas) + "\n"


def separar_cadenas(texto: str) -> list[str]:
    """Cadenas separadas por comas, espacios o renglones; λ es la cadena vacia."""
    partes = texto.replace(",", " ").split()
    return [("" if p in ("λ", "ε", "eps") else p) for p in partes]
