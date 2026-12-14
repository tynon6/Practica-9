"""Codificacion <M, w> de la maquina universal de Yazdankhah (CS 154, SJSU) y su verificacion.

Todo se escribe en unario con 1 y se separa con 0:
    w                     codigos de Γ separados por 0 (vacio si w = λ)
    D q 0 x 0 p 0 y 0 d   una transicion δ(q, x) = (p, y, d); L = 1, R = 11
    F f1 0 f2 ...         estados finales (puede no haber ninguno)
El primer estado (codigo 1) es el inicial y el primer simbolo de Γ (codigo 1) es el blanco.
La codificacion no incluye Σ, por eso al reconstruir M se toma Σ = Γ - {blanco}.
"""

from __future__ import annotations

from dataclasses import dataclass

import simulacion_turing as st
from turing import MaquinaTuring, TransicionMT

MOVIMIENTO = {"L": "1", "R": "11"}
DE_CODIGO = {1: "L", 2: "R"}


class ErrorCodificacion(ValueError):
    def __init__(self, mensaje: str, posicion: int):
        super().__init__(f"Posicion {posicion}: {mensaje}")
        self.posicion = posicion


@dataclass
class Decodificada:
    maquina: MaquinaTuring
    entrada: list[str]
    codigo: str

    @property
    def cadena(self) -> str:
        return "".join(self.entrada)


def orden_estados(m: MaquinaTuring) -> list[str]:
    return [m.inicial] + [q for q in m.estados if q != m.inicial]


def orden_simbolos(m: MaquinaTuring) -> list[str]:
    return [m.blanco] + [s for s in m.cinta if s != m.blanco]


def unario(n: int) -> str:
    return "1" * n


def codificar_entrada(m: MaquinaTuring, w: str | list[str]) -> str:
    gamma = orden_simbolos(m)
    return "0".join(unario(gamma.index(s) + 1) for s in w)


def codificar_maquina(m: MaquinaTuring) -> str:
    if m.cintas != 1 or any(t.mueve[0] not in MOVIMIENTO for t in m.transiciones):
        raise ValueError("Esta codificacion solo admite maquinas de una cinta con movimientos L y R.")
    q, g = orden_estados(m), orden_simbolos(m)
    partes = []
    for t in m.transiciones:
        campos = [unario(q.index(t.estado) + 1), unario(g.index(t.lee[0]) + 1), unario(q.index(t.destino) + 1),
                  unario(g.index(t.escribe[0]) + 1), MOVIMIENTO[t.mueve[0]]]
        partes.append("D" + "0".join(campos))
    finales = "0".join(unario(q.index(f) + 1) for f in q if f in m.aceptacion)
    return "".join(partes) + "F" + finales


def codificar(m: MaquinaTuring, w: str | list[str]) -> str:
    return codificar_entrada(m, w) + codificar_maquina(m)


def _numeros(texto: str, inicio: int, que: str) -> list[int]:
    """Lee '1..1 0 1..1 0 ...' y regresa la longitud de cada bloque de unos."""
    if texto == "":
        return []
    numeros, pos = [], inicio
    for bloque in texto.split("0"):
        if bloque == "":
            raise ErrorCodificacion(f"en {que} hay un 0 de mas o falta un numero en unario.", pos)
        numeros.append(len(bloque))
        pos += len(bloque) + 1
    return numeros


def nombre_estado(i: int) -> str:
    return f"q{i - 1}"


def nombres_simbolos(n: int, nombres: list[str] | None = None, blanco: str = "B") -> list[str]:
    nombres = list(nombres or [])
    if nombres and len(nombres) < n:
        raise ErrorCodificacion(f"la codificacion usa {n} simbolos de cinta y solo se dieron {len(nombres)} "
                                f"nombres para Γ.", 0)
    if nombres:
        return nombres[:n]
    return [blanco] + [f"s{k}" for k in range(2, n + 1)]


def decodificar(codigo: str, simbolos: list[str] | None = None) -> Decodificada:
    """Reconstruye M y w. 'simbolos' da nombre a Γ en el orden de los codigos (el primero es el blanco)."""
    texto = "".join(codigo.split())
    if not texto:
        raise ErrorCodificacion("la cadena esta vacia; se espera w, despues las transiciones D... y al final F.", 1)
    for i, c in enumerate(texto, start=1):
        if c not in "01DF":
            raise ErrorCodificacion(f"el caracter '{c}' no pertenece al alfabeto de la codificacion {{0, 1, D, F}}.", i)
    if texto.count("F") != 1:
        donde = texto.find("F", texto.find("F") + 1) + 1 if "F" in texto else len(texto)
        raise ErrorCodificacion("debe haber exactamente una F, que separa las transiciones de los estados finales.",
                                donde)
    pos_f = texto.index("F")
    if "D" in texto[pos_f:]:
        raise ErrorCodificacion("hay una transicion D despues de F; los estados finales van al final.",
                                texto.index("D", pos_f) + 1)
    antes, finales_txt = texto[:pos_f], texto[pos_f + 1:]
    w_txt, *trans_txt = antes.split("D")
    w = _numeros(w_txt, 1, "la entrada w")
    for k, s in enumerate(w):
        if s == 1:
            raise ErrorCodificacion(f"el simbolo {k + 1} de w es el blanco (codigo 1); w solo puede usar Σ.",
                                    1 + sum(x + 1 for x in w[:k]))
    tuplas, pos = [], len(w_txt) + 1
    for t in trans_txt:
        numeros = _numeros(t, pos + 1, "una transicion")
        if len(numeros) != 5:
            raise ErrorCodificacion(f"la transicion D{t} tiene {len(numeros)} campos; debe tener 5 "
                                    f"(estado, lee, destino, escribe, movimiento).", pos)
        if numeros[4] not in DE_CODIGO:
            raise ErrorCodificacion(f"el movimiento {unario(numeros[4])} no existe; L = 1 y R = 11.",
                                    pos + len(t) - numeros[4] + 1)
        tuplas.append((pos, numeros))
        pos += len(t) + 1
    finales = _numeros(finales_txt, pos_f + 2, "los estados finales")
    n_estados = max([1] + finales + [x for _, n in tuplas for x in (n[0], n[2])])
    n_simbolos = max([1] + w + [x for _, n in tuplas for x in (n[1], n[3])])
    gamma = nombres_simbolos(n_simbolos, simbolos)
    if len(set(gamma)) != len(gamma):
        raise ErrorCodificacion("los nombres de Γ estan repetidos.", 0)
    vistas, lista = {}, []
    for p, (q, x, r, y, d) in tuplas:
        if (q, x) in vistas:
            raise ErrorCodificacion(f"hay dos transiciones para δ({nombre_estado(q)}, {gamma[x - 1]}); "
                                    f"la maquina debe ser determinista.", p)
        vistas[(q, x)] = p
        lista.append(TransicionMT(nombre_estado(q), (gamma[x - 1],), nombre_estado(r), (gamma[y - 1],),
                                  (DE_CODIGO[d],)))
    estados = [nombre_estado(i) for i in range(1, n_estados + 1)]
    m = MaquinaTuring(estados, gamma[1:], gamma, gamma[0], estados[0], {nombre_estado(f) for f in finales},
                      lista, nombre="M")
    return Decodificada(m, [gamma[s - 1] for s in w], texto)


@dataclass
class Comparacion:
    directo: st.ResultadoMT
    universal: st.ResultadoMT

    @property
    def coinciden(self) -> bool:
        return self.directo.resultado == self.universal.resultado


def resultado_universal(mtu: MaquinaTuring, codigo: str, limite: int) -> st.ResultadoMT:
    return st.simular(mtu, "".join(codigo.split()), limite, historial=False)


def comparar(mtu: MaquinaTuring, codigo: str, simbolos: list[str] | None = None, limite: int = 1000,
             limite_mtu: int = 500_000) -> Comparacion:
    d = decodificar(codigo, simbolos)
    return Comparacion(st.simular(d.maquina, d.entrada, limite), resultado_universal(mtu, d.codigo, limite_mtu))


@dataclass
class Caso:
    maquina: str
    w: str
    esperado: str
    codigo: str
    simbolos: list[str]


def leer_casos(texto: str) -> list[Caso]:
    """Archivo 'maquina | w | esperado | <M, w>' con renglones '#   maquina: Γ' para nombrar los simbolos."""
    gammas, casos = {}, []
    for renglon in texto.splitlines():
        limpio = renglon.strip()
        if limpio.startswith("#") and ":" in limpio and "|" not in limpio:
            nombre, lista = limpio.lstrip("# ").split(":", 1)
            gammas[nombre.strip()] = [s.strip() for s in lista.split(",") if s.strip()]
        elif limpio and not limpio.startswith("#"):
            maquina, w, esperado, codigo = (p.strip() for p in limpio.split("|"))
            casos.append(Caso(maquina, w, esperado, codigo, gammas.get(maquina, [])))
    return casos
