"""Codificacion de maquinas de Turing en binario y maquina universal (MTU).

Codificacion de Hopcroft, Motwani y Ullman (2007, sec. 9.1.2), extendida a
cualquier alfabeto de cinta:
- estados q1, q2, ...: q1 es el inicial y q2 el de aceptacion;
- simbolos X1, X2, ...: primero los de entrada, luego los demas y al final el blanco
  (con Σ = {0, 1} queda X1 = 0, X2 = 1, X3 = B, como en el libro);
- movimientos D1 = L, D2 = R.
La transicion δ(qi, Xj) = (qk, Xl, Dm) se escribe 0^i 1 0^j 1 0^k 1 0^l 1 0^m, las
transiciones se separan con 11 y la entrada va despues de 111, cada simbolo como
0^j separado por 1.

La MTU sigue el esquema de tres cintas del libro (sec. 9.2.3): la cinta 1 guarda
el codigo de M, la cinta 2 la cinta simulada en codigo y la cinta 3 el estado 0^i.
En cada paso busca en la cinta 1 la transicion que empieza con 0^i 1 0^j 1.
Trabaja solo con ceros y unos; los nombres originales solo se usan al mostrar el
resultado.
"""

from __future__ import annotations

from dataclasses import dataclass

from turing import ErrorTuring, MaquinaTuring, TransicionMT

MOV = {"L": 1, "R": 2, "S": 3}
MOV_INV = {v: k for k, v in MOV.items()}


@dataclass
class Codificacion:
    codigo: str
    estados: dict[str, int]
    simbolos: dict[str, int]

    def entrada(self, w: str) -> str:
        return "1".join("0" * self.simbolos[s] for s in w)

    def con_entrada(self, w: str) -> str:
        return self.codigo + "111" + self.entrada(w)

    def nombre_estado(self, i: int) -> str:
        return next((q for q, k in self.estados.items() if k == i), f"q{i}")

    def nombre_simbolo(self, j: int) -> str:
        return next((s for s, k in self.simbolos.items() if k == j), f"X{j}")


def codificar(m: MaquinaTuring) -> Codificacion:
    if m.cintas != 1:
        raise ErrorTuring("Solo se codifican maquinas de una cinta.")
    salen = {t.estado for t in m.transiciones}
    finales = [q for q in m.estados if q in m.aceptacion]
    if m.inicial in m.aceptacion:
        raise ErrorTuring("El estado inicial no puede ser de aceptacion en esta codificacion.")
    if len(finales) > 1 and any(q in salen for q in finales):
        raise ErrorTuring("Con varios estados de aceptacion, ninguno debe tener transiciones de salida.")
    estados = {m.inicial: 1}
    for q in finales:
        estados[q] = 2
    siguiente = 3
    for q in m.estados:
        if q not in estados:
            estados[q] = siguiente
            siguiente += 1
    orden = list(m.entrada) + sorted(set(m.cinta) - set(m.entrada) - {m.blanco}) + [m.blanco]
    simbolos = {s: k for k, s in enumerate(orden, start=1)}
    bloques = ["1".join("0" * n for n in (estados[t.estado], simbolos[t.lee[0]], estados[t.destino],
                                          simbolos[t.escribe[0]], MOV[t.mueve[0]]))
               for t in m.transiciones]
    return Codificacion("11".join(bloques), estados, simbolos)


def separar(codigo_completo: str) -> tuple[str, str]:
    if set(codigo_completo) - {"0", "1"}:
        raise ErrorTuring("El codigo solo puede tener ceros y unos.")
    if "111" not in codigo_completo:
        return codigo_completo, ""
    k = codigo_completo.index("111")
    return codigo_completo[:k], codigo_completo[k + 3:]


def transiciones_del_codigo(codigo: str) -> list[tuple[int, int, int, int, int]]:
    lista = []
    for bloque in codigo.split("11"):
        partes = bloque.split("1")
        if len(partes) != 5 or any(not p or set(p) != {"0"} for p in partes):
            raise ErrorTuring(f"Transicion mal formada en el codigo: {bloque or '(vacia)'}.")
        lista.append(tuple(len(p) for p in partes))
    return lista


def decodificar(codigo: str, cod: Codificacion | None = None) -> MaquinaTuring:
    """Maquina de una cinta a partir de su codigo; usa los nombres originales si se conocen."""
    trans = transiciones_del_codigo(codigo)
    estado = cod.nombre_estado if cod else (lambda i: f"q{i}")
    simbolo = cod.nombre_simbolo if cod else (lambda j: f"X{j}")
    n_est = max(max(t[0], t[2]) for t in trans)
    n_sim = max(max(t[1], t[3]) for t in trans)
    blanco = simbolo(n_sim) if not cod else simbolo(max(cod.simbolos.values()))
    nombres = [estado(i) for i in range(1, max(n_est, 2) + 1)]
    gamma = [simbolo(j) for j in range(1, (max(cod.simbolos.values()) if cod else n_sim) + 1)]
    lista = [TransicionMT(estado(i), (simbolo(j),), estado(k), (simbolo(x),), (MOV_INV[d],)) for i, j, k, x, d in trans]
    entrada = [s for s in gamma if s != blanco]
    return MaquinaTuring(nombres, entrada, gamma, blanco, estado(1), {estado(2)}, lista, 1, "decodificada")


@dataclass
class PasoMTU:
    indice: int
    cinta1_inicio: int
    cinta2: str
    cabeza2: int
    cinta3: str
    celdas_revisadas: int


@dataclass
class ResultadoMTU:
    resultado: str
    pasos: list[PasoMTU]
    cinta_simulada: list[int]
    cabeza: int
    revisadas: int

    def cinta_final(self, cod: Codificacion | None, blanco_codigo: int) -> str:
        nombre = cod.nombre_simbolo if cod else (lambda j: f"X{j}")
        celdas = list(self.cinta_simulada)
        while celdas and celdas[0] == blanco_codigo:
            celdas.pop(0)
        while celdas and celdas[-1] == blanco_codigo:
            celdas.pop()
        return "".join(nombre(j) for j in celdas)


def cinta_en_codigo(celdas: list[int]) -> str:
    return "1".join("0" * j for j in celdas)


def ejecutar(codigo_completo: str, blanco: int | None = None, limite: int = 1000) -> ResultadoMTU:
    """Ejecuta la MTU sobre M111w. blanco es el numero del simbolo blanco (por defecto, el mayor del codigo)."""
    codigo, w = separar(codigo_completo)
    trans = transiciones_del_codigo(codigo)
    blanco = blanco or max(max(t[1], t[3]) for t in trans)
    celdas = [len(p) for p in w.split("1")] if w else [blanco]
    if any(j == 0 for j in celdas):
        raise ErrorTuring("La entrada codificada tiene simbolos vacios (dos 1 seguidos).")
    inicio, cabeza, estado, revisadas = 0, 0, 1, 0
    pasos = [PasoMTU(0, -1, cinta_en_codigo(celdas), cabeza, "0" * estado, 0)]
    while len(pasos) <= limite:
        simbolo = celdas[cabeza - inicio]
        # Busqueda en la cinta 1: se recorre bloque por bloque hasta hallar 0^i 1 0^j 1.
        encontrada, posicion = None, 0
        for t in trans:
            if t[0] == estado and t[1] == simbolo:
                encontrada = t
                revisadas += t[0] + t[1] + 2
                break
            revisadas += sum(t) + 6
            posicion += sum(t) + 6
        if encontrada is None:
            return ResultadoMTU("acepta" if estado == 2 else "rechaza", pasos, celdas, cabeza - inicio, revisadas)
        _, _, estado, escribe, mueve = encontrada
        celdas[cabeza - inicio] = escribe
        cabeza += {1: -1, 2: 1, 3: 0}[mueve]
        if cabeza < inicio:
            celdas.insert(0, blanco)
            inicio -= 1
        elif cabeza - inicio >= len(celdas):
            celdas.append(blanco)
        pasos.append(PasoMTU(len(pasos), posicion, cinta_en_codigo(celdas), cabeza - inicio, "0" * estado, revisadas))
    return ResultadoMTU("inconcluso", pasos, celdas, cabeza - inicio, revisadas)
