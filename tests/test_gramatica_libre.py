"""Gramaticas independientes del contexto: lectura, simplificacion y analizador de Earley."""
from itertools import product

import pytest

import gramatica_libre as gl
from gramatica_libre import ErrorGramatica, Produccion, analizar, leer_texto


def cadenas(alfabeto: str, n: int) -> list[str]:
    return ["".join(t) for k in range(n + 1) for t in product(alfabeto, repeat=k)]


def es_anbn(w: str) -> bool:
    k = len(w) // 2
    return w == "a" * k + "b" * k


def es_balanceada(w: str) -> bool:
    nivel = 0
    for c in w:
        nivel += 1 if c == "a" else -1
        if nivel < 0:
            return False
    return nivel == 0


def es_378(w: str) -> bool:
    return len(w) % 2 == 0 and all(w[i] != w[-1 - i] for i in range(len(w) // 2))


def es_379(w: str) -> bool:
    return w[:1] == "a" and w[-1:] == "a" and w.count("a") >= 3 and set(w) <= {"a", "b"}


def es_377(w: str) -> bool:
    n = len(w) - len(w.lstrip("a"))
    medio, final = w[n:len(w) - n], w[len(w) - n:]
    return final == "c" * n and (medio == "d" or (medio != "" and set(medio) == {"b"}))


@pytest.mark.parametrize("texto", ["S -> aSb | λ", "S → aSb | ε", "S ::= a S b | eps", "S -> aSb |"])
def test_lectura_con_distintas_notaciones(texto):
    g = leer_texto(texto)
    assert g.producciones == [Produccion("S", ("a", "S", "b")), Produccion("S", ())]
    assert g.variables == ["S"] and g.terminales == ["a", "b"]


def test_variables_entre_corchetes_y_angulos():
    g = leer_texto("<expr> -> <expr>+[T] | [T]\n[T] -> x")
    assert g.inicial == "<expr>"
    assert g.de("<expr>")[0].derecha == ("<expr>", "+", "[T]")
    assert g.terminales == ["+", "x"]


@pytest.mark.parametrize("texto, mensaje", [
    ("S aSb", "flecha"), ("SA -> a", "una sola variable"), ("a -> b", "una sola variable"),
    ("[S -> a", "cerrar"), ("", "no tiene producciones")])
def test_errores_de_lectura(texto, mensaje):
    with pytest.raises(ErrorGramatica, match=mensaje):
        leer_texto(texto)


def test_texto_agrupa_alternativas():
    g = leer_texto("S -> aSB | bA | b | d\nA -> bA | b\nB -> c")
    assert g.texto() == "S → aSB | bA | b | d\nA → bA | b\nB → c"
    assert leer_texto(g.texto()).producciones == g.producciones


def test_jff_ida_y_vuelta_con_variables_largas():
    g = leer_texto("S -> [q,Z,q] | λ\n[q,Z,q] -> a[q,A,q][q,Z,q] | λ\n[q,A,q] -> b")
    texto = gl.escribir_jff_texto(g)
    otra = gl.leer_jff_texto(texto)
    assert all(len(v) == 1 for v in otra.variables)
    assert [w for w in cadenas("ab", 6) if analizar(otra, w).aceptada] == \
           [w for w in cadenas("ab", 6) if analizar(g, w).aceptada]


def test_jff_rechaza_mas_de_26_variables():
    texto = "\n".join(f"[V{k}] -> a" for k in range(27)) + "\n"
    g = leer_texto("S -> " + " | ".join(f"[V{k}]" for k in range(27)) + "\n" + texto)
    with pytest.raises(ErrorGramatica, match="26"):
        gl.escribir_jff_texto(g)


def test_jff_que_no_es_gramatica():
    with pytest.raises(ErrorGramatica, match="no es una gramatica"):
        gl.leer_jff_texto("<structure><type>pda</type></structure>")


def test_anulables_generadoras_y_alcanzables():
    g = leer_texto("S -> AB | C\nA -> aA | λ\nB -> A\nC -> cC\nD -> d")
    assert gl.anulables(g) == {"S", "A", "B"}
    assert gl.generadoras(g) == {"S", "A", "B", "D"}
    assert gl.alcanzables(g) == {"S", "A", "B", "C"}


def test_simplificar_quita_inutiles_sin_cambiar_el_lenguaje():
    g = leer_texto("S -> aSb | C | λ\nC -> cC\nD -> d")
    s = gl.simplificar(g)
    assert s.no_generadoras == ["C"] and s.inalcanzables == ["D"]
    assert s.gramatica.texto() == "S → aSb | λ"
    for w in cadenas("abcd", 4):
        assert analizar(g, w).aceptada == analizar(s.gramatica, w).aceptada


def test_simplificar_lenguaje_vacio():
    with pytest.raises(ErrorGramatica, match="vacio"):
        gl.simplificar(leer_texto("S -> aS"))


@pytest.mark.parametrize("texto, alfabeto, oraculo, n", [
    ("S -> aSb | λ", "ab", es_anbn, 10),
    ("S -> SS | aSb | λ", "ab", es_balanceada, 10),
    ("S -> 0S1 | E\nE -> 1E0 | S | λ", "01", es_378, 10),
    ("S -> aEE\nE -> aE | bE | a", "ab", es_379, 9),
    ("S ::= a S B | b A | b | d\nA ::= b A | b\nB ::= c", "abcd", es_377, 6),
])
def test_earley_coincide_con_el_lenguaje(texto, alfabeto, oraculo, n):
    g = leer_texto(texto)
    for w in cadenas(alfabeto, n):
        assert analizar(g, w).aceptada == oraculo(w), w


def generar_sin_lambda(g, n: int) -> set[str]:
    """Cadenas de longitud <= n por fuerza bruta; sin producciones λ las formas nunca se acortan."""
    vistas, pendientes, cadenas_ = set(), [(g.inicial,)], set()
    while pendientes:
        forma = pendientes.pop()
        k = next((i for i, s in enumerate(forma) if gl.es_variable(s)), None)
        if k is None:
            cadenas_.add("".join(forma))
            continue
        for p in g.de(forma[k]):
            nueva = forma[:k] + p.derecha + forma[k + 1:]
            if len(nueva) <= n and nueva not in vistas:
                vistas.add(nueva)
                pendientes.append(nueva)
    return cadenas_


def test_earley_coincide_con_fuerza_bruta_en_380():
    g = leer_texto("S -> E1 | S0 | 1S0\nE -> 0F0 | 1E | 1\nF -> 1 | 0 | SE")
    generadas = generar_sin_lambda(g, 7)
    assert {w for w in cadenas("01", 7) if analizar(g, w).aceptada} == generadas


@pytest.mark.parametrize("texto, cadena", [
    ("S -> aSb | λ", "aaabbb"), ("S -> aSb | λ", ""), ("S -> SS | aSb | λ", "abaabb"),
    ("S -> 0S1 | E\nE -> 1E0 | S | λ", "0101"), ("S -> aEE\nE -> aE | bE | a", "abbaba"),
    ("S -> E1 | S0 | 1S0\nE -> 0F0 | 1E | 1\nF -> 1 | 0 | SE", "10001")])
def test_derivacion_por_la_izquierda_es_valida(texto, cadena):
    g = leer_texto(texto)
    a = analizar(g, cadena)
    formas = a.derivacion()
    assert formas[0] == (g.inicial,) and "".join(formas[-1]) == cadena
    for antes, despues in zip(formas, formas[1:]):
        k = next(i for i, s in enumerate(antes) if gl.es_variable(s))
        cuerpo = despues[k:len(despues) - (len(antes) - k - 1)]
        assert Produccion(antes[k], cuerpo) in g.producciones
        assert antes[:k] == despues[:k] and antes[k + 1:] == despues[len(despues) - (len(antes) - k - 1):]


def test_cadena_rechazada_no_tiene_arbol():
    a = analizar(leer_texto("S -> aSb | λ"), "abab")
    assert not a.aceptada and a.arbol is None and a.derivacion() == []


def test_ciclo_unitario_no_se_cicla():
    g = leer_texto("S -> E | a\nE -> S | b")
    assert analizar(g, "b").derivacion() == [("S",), ("E",), ("b",)]


def test_texto_de_derivacion_y_arbol():
    g = leer_texto("S -> aSb | λ")
    a = analizar(g, "ab")
    assert gl.texto_derivacion(a.derivacion()) == "S ⇒ aSb ⇒ ab"
    assert gl.dibujar_arbol(a.arbol) == ["S", "├─ a", "├─ S", "│  └─ λ", "└─ b"]
