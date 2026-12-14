"""Decisor del ejercicio 461: L = {<M, x> | M es un AFD y M se detiene con x}.

Se usa la codificacion de los repositorios que simulan AFD con una MT:
    x en unario separado por 0, transiciones D q 0 a 0 p y al final F con los estados finales.
El algoritmo revisa el formato y despues simula a lo mas |x| pasos, asi que siempre termina.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Decision:
    pertenece: bool
    motivo: str
    pasos: int = 0
    acepta_x: bool | None = None


def _unarios(texto: str) -> list[int] | None:
    if texto == "":
        return []
    bloques = texto.split("0")
    return None if any(b == "" or set(b) != {"1"} for b in bloques) else [len(b) for b in bloques]


def decidir(codigo: str) -> Decision:
    texto = "".join(codigo.split())
    # 1. Formato: termina porque recorre la cadena una sola vez.
    if set(texto) - set("01DF") or texto.count("F") != 1 or "D" in texto[texto.find("F"):]:
        return Decision(False, "la cadena no tiene la forma x D... F...")
    antes, finales_txt = texto.split("F")
    x_txt, *reglas = antes.split("D")
    x, finales = _unarios(x_txt), _unarios(finales_txt)
    if x is None or finales is None:
        return Decision(False, "x o F no estan en unario separados por 0")
    delta = {}
    for r in reglas:
        partes = _unarios(r)
        if partes is None or len(partes) != 3:
            return Decision(False, f"la transicion D{r} no tiene la forma q 0 a 0 p")
        if (partes[0], partes[1]) in delta:
            return Decision(False, "hay dos transiciones con el mismo estado y simbolo: no es un AFD")
        delta[(partes[0], partes[1])] = partes[2]
    # 2. Simulacion acotada: un AFD da exactamente un paso por simbolo, a lo mas |x| pasos.
    q, pasos = 1, 0
    for a in x:
        if (q, a) not in delta:
            # Sin transicion el AFD se detiene antes (rechaza), pero se detiene.
            return Decision(True, "M se detiene sin transicion (rechaza x)", pasos, False)
        q, pasos = delta[(q, a)], pasos + 1
    return Decision(True, f"M se detiene despues de {pasos} = |x| pasos", pasos, q in finales)
