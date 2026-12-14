"""Simulacion paso a paso de maquinas de Turing. No depende de Flet.

La cinta es una tupla con el indice de su primera celda, asi que puede crecer
hacia ambos lados. La cabeza empieza sobre el primer simbolo de la entrada. La
maquina se detiene cuando no hay transicion para el estado y los simbolos leidos:
acepta si el estado es de aceptacion y rechaza si no. Si se alcanza el limite de
pasos sin detenerse, el resultado es inconcluso.
"""

from __future__ import annotations

from dataclasses import dataclass

from turing import MOVIMIENTOS, MaquinaTuring, TransicionMT

LIMITE = 1000
DESPLAZAMIENTO = {"L": -1, "R": 1, "S": 0}


@dataclass(frozen=True)
class Cinta:
    inicio: int
    celdas: tuple[str, ...]

    @property
    def fin(self) -> int:
        return self.inicio + len(self.celdas) - 1

    def leer(self, pos: int, blanco: str) -> str:
        k = pos - self.inicio
        return self.celdas[k] if 0 <= k < len(self.celdas) else blanco

    def cubrir(self, pos: int, blanco: str) -> Cinta:
        """Agrega celdas en blanco hasta que pos quede dentro de la cinta."""
        if pos < self.inicio:
            return Cinta(pos, (blanco,) * (self.inicio - pos) + self.celdas)
        if pos > self.fin:
            return Cinta(self.inicio, self.celdas + (blanco,) * (pos - self.fin))
        return self

    def escribir(self, pos: int, simbolo: str, blanco: str) -> Cinta:
        c = self.cubrir(pos, blanco)
        k = pos - c.inicio
        return Cinta(c.inicio, c.celdas[:k] + (simbolo,) + c.celdas[k + 1:])

    def contenido(self, blanco: str) -> str:
        """Simbolos entre el primero y el ultimo que no son blancos."""
        simbolos = list(self.celdas)
        while simbolos and simbolos[0] == blanco:
            simbolos.pop(0)
        while simbolos and simbolos[-1] == blanco:
            simbolos.pop()
        return "".join(simbolos)


@dataclass(frozen=True)
class ConfiguracionMT:
    estado: str
    cintas: tuple[Cinta, ...]
    cabezas: tuple[int, ...]

    def leidos(self, blanco: str) -> tuple[str, ...]:
        return tuple(c.leer(p, blanco) for c, p in zip(self.cintas, self.cabezas))


@dataclass(frozen=True)
class PasoMT:
    indice: int
    configuracion: ConfiguracionMT
    transicion: TransicionMT | None


@dataclass
class ResultadoMT:
    entrada: str
    pasos: list[PasoMT]
    resultado: str
    limite: int
    blanco: str

    @property
    def final(self) -> ConfiguracionMT:
        return self.pasos[-1].configuracion

    @property
    def numero_pasos(self) -> int:
        return self.pasos[-1].indice

    def cinta_final(self, k: int = 0) -> str:
        return self.final.cintas[k].contenido(self.blanco)

    def descripciones(self) -> list[str]:
        return [descripcion(p.configuracion, self.blanco) for p in self.pasos]


def inicial(m: MaquinaTuring, entrada: str | list[str]) -> ConfiguracionMT:
    simbolos = tuple(entrada) if entrada else ()
    primera = Cinta(0, simbolos or (m.blanco,))
    vacias = tuple(Cinta(0, (m.blanco,)) for _ in range(m.cintas - 1))
    return ConfiguracionMT(m.inicial, (primera,) + vacias, (0,) * m.cintas)


def siguiente(m: MaquinaTuring, c: ConfiguracionMT) -> tuple[ConfiguracionMT, TransicionMT] | None:
    t = m.delta(c.estado, c.leidos(m.blanco))
    if t is None:
        return None
    cintas, cabezas = [], []
    for cinta, pos, escribe, mueve in zip(c.cintas, c.cabezas, t.escribe, t.mueve):
        nueva = pos + DESPLAZAMIENTO[mueve]
        cintas.append(cinta.escribir(pos, escribe, m.blanco).cubrir(nueva, m.blanco))
        cabezas.append(nueva)
    return ConfiguracionMT(t.destino, tuple(cintas), tuple(cabezas)), t


def simular(m: MaquinaTuring, entrada: str, limite: int = LIMITE, historial: bool = True) -> ResultadoMT:
    """Sin historial solo se guardan la configuracion inicial y la ultima (para corridas largas)."""
    for s in entrada:
        if s not in m.entrada:
            # Un simbolo fuera de Σ no es una entrada valida: se rechaza sin dar pasos.
            return ResultadoMT(entrada, [PasoMT(0, inicial(m, ""), None)], "rechaza", limite, m.blanco)
    c = inicial(m, entrada)
    pasos = [PasoMT(0, c, None)]
    n = 0
    while n < limite:
        avance = siguiente(m, c)
        if avance is None:
            resultado = "acepta" if c.estado in m.aceptacion else "rechaza"
            return ResultadoMT(entrada, pasos, resultado, limite, m.blanco)
        c, t = avance
        n += 1
        paso = PasoMT(n, c, t)
        if historial or len(pasos) == 1:
            pasos.append(paso)
        else:
            pasos[-1] = paso
    return ResultadoMT(entrada, pasos, "inconcluso", limite, m.blanco)


def descripcion(c: ConfiguracionMT, blanco: str) -> str:
    """X1...Xi-1 q Xi...Xn por cinta, sin los blancos de los extremos salvo el de la cabeza."""
    partes = []
    for cinta, pos in zip(c.cintas, c.cabezas):
        ocupadas = [i for i in range(cinta.inicio, cinta.fin + 1) if cinta.leer(i, blanco) != blanco]
        a = min(ocupadas + [pos])
        b = max(ocupadas + [pos])
        izquierda = "".join(cinta.leer(i, blanco) for i in range(a, pos))
        derecha = "".join(cinta.leer(i, blanco) for i in range(pos, b + 1))
        partes.append(f"{izquierda} {c.estado} {derecha}".strip())
    return " | ".join(partes)


def operacion(t: TransicionMT | None) -> str:
    if t is None:
        return "configuracion inicial"
    acciones = [f"escribe {b} y mueve {'a la ' + MOVIMIENTOS[d] if d != 'S' else 'sin mover'}"
                for b, d in zip(t.escribe, t.mueve)]
    if len(acciones) == 1:
        return f"lee {t.lee[0]}, {acciones[0]}"
    return "; ".join(f"cinta {k + 1}: lee {a}, {x}" for k, (a, x) in enumerate(zip(t.lee, acciones)))


@dataclass
class FilaReporte:
    entrada: str
    resultado: str
    pasos: int
    cinta: str


def reporte(m: MaquinaTuring, cadenas: list[str], limite: int = LIMITE) -> list[FilaReporte]:
    filas = []
    for w in cadenas:
        r = simular(m, w, limite)
        filas.append(FilaReporte(w, r.resultado, r.numero_pasos, r.cinta_final(m.cintas - 1 if m.cintas > 1 else 0)))
    return filas


def ver(cadena: str) -> str:
    return cadena if cadena else "λ"


def reporte_md(m: MaquinaTuring, filas: list[FilaReporte], limite: int = LIMITE) -> str:
    cinta = "Cinta final" if m.cintas == 1 else f"Cinta {m.cintas} final"
    lineas = [f"| Entrada | Resultado | Pasos | {cinta} |", "|---|---|---|---|"]
    lineas += [f"| `{ver(f.entrada)}` | {f.resultado} | {f.pasos} | `{ver(f.cinta)}` |" for f in filas]
    cuenta = {r: sum(f.resultado == r for f in filas) for r in ("acepta", "rechaza", "inconcluso")}
    return ("\n".join(lineas) + f"\n\n{len(filas)} entradas: {cuenta['acepta']} aceptadas, {cuenta['rechaza']} "
            f"rechazadas y {cuenta['inconcluso']} inconclusas (limite de {limite} pasos).\n")


def leer_casos(texto: str) -> list[tuple[str, str, str | None]]:
    """Renglones 'entrada resultado [cinta final]'; λ es la cadena vacia y - omite la cinta."""
    casos = []
    for renglon in texto.splitlines():
        partes = renglon.split()
        if not partes or renglon.startswith("#") or partes[1:2] == [] or partes[1] not in (
                "acepta", "rechaza", "inconcluso"):
            continue
        entrada = "" if partes[0] == "λ" else partes[0]
        cinta = None if len(partes) < 3 or partes[2] == "-" else ("" if partes[2] == "λ" else partes[2])
        casos.append((entrada, partes[1], cinta))
    return casos
