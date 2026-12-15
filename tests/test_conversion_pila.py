"""Conversiones GIC a ADP y ADP a GIC, y comparacion de resultados entre modelos."""
import sys
from itertools import product
from pathlib import Path

import pytest

import automata_pila as ap_
import comparacion as cmp
import conversion_pila as cp
import gramatica_libre as gl
import simulacion_pila as sp
from automata_pila import TransicionPila, desde_texto
from gramatica_libre import analizar, leer_texto

RAIZ = Path(__file__).resolve().parent.parent
P6 = RAIZ / "automatas" / "practica6"
P7 = RAIZ / "automatas" / "practica7"
G7 = RAIZ / "gramaticas" / "practica7"
CASOS = RAIZ / "casos" / "practica7"
sys.path.insert(0, str(RAIZ / "scripts"))
import equivalencia  # noqa: E402

GRAMATICAS = {
    "lista6-377": ("abcd", 5), "lista6-378": ("01", 8), "lista6-379": ("ab", 8), "lista6-380": ("01", 7)}
AUTOMATAS = {
    "lista6-368": (P7, "01", 8), "lista6-369": (P7, "01", 8), "clase-anbn": (P7, "ab", 8),
    "extra-balanceadas": (P7, "ab", 8), "anbn": (P6, "ab", 7), "palindromos-par": (P6, "ab", 6)}


def cadenas(alfabeto: str, n: int) -> list[str]:
    return ["".join(t) for k in range(n + 1) for t in product(alfabeto, repeat=k)]


def acepta_adp(conv: cp.GicAAdp, w: str) -> str:
    return sp.clasificar(sp.simular(conv.automata, w, descartar=cp.poda(conv, w)))


def test_gic_a_adp_tiene_un_paso_por_produccion_y_terminal():
    g = gl.leer_archivo(G7 / "lista6-377.txt")
    conv = cp.gic_a_adp(g)
    tipos = [p.tipo for p in conv.pasos]
    assert tipos == ["inicial"] + ["produccion"] * 7 + ["lectura"] * 4 + ["salida"]
    assert [p.numero for p in conv.pasos] == list(range(1, 14))
    assert conv.pasos[0].transicion == TransicionPila("q0", "", "Z", "SZ", "q1")
    assert conv.pasos[1].transicion == TransicionPila("q1", "", "S", "aSB", "q1")
    assert conv.pasos[1].origen == "S → aSB"
    assert TransicionPila("q1", "c", "c", "", "q1") in conv.automata.transiciones
    assert conv.pasos[-1].transicion == TransicionPila("q1", "", "Z", "", "q2")
    assert conv.automata.criterio == "vacia" and conv.automata.finales == {"q2"}
    assert conv.numero(conv.pasos[5].transicion) == 6


def test_produccion_lambda_saca_la_variable():
    conv = cp.gic_a_adp(leer_texto("S -> 0S1 | E\nE -> 1E0 | S | λ"))
    assert TransicionPila("q1", "", "E", "", "q1") in conv.automata.transiciones


def test_gic_a_adp_renombra_variables_largas_y_z():
    conv = cp.gic_a_adp(leer_texto("S -> a[X1]Z | λ\n[X1] -> b\nZ -> c"))
    assert set(conv.nombres) == {"[X1]", "Z"}
    assert not any("[" in t.saca + t.mete for t in conv.automata.transiciones)
    assert [p.tipo for p in conv.pasos if p.transicion.saca == "Z"] == ["inicial", "salida"]
    assert acepta_adp(conv, "abc") == "acepta" and acepta_adp(conv, "ab") == "rechaza"


@pytest.mark.parametrize("nombre", sorted(GRAMATICAS))
def test_gic_y_su_adp_aceptan_lo_mismo(nombre):
    alfabeto, n = GRAMATICAS[nombre]
    g = gl.leer_archivo(G7 / f"{nombre}.txt")
    conv = cp.gic_a_adp(g)
    for w in cadenas(alfabeto, n):
        assert acepta_adp(conv, w) == ("acepta" if analizar(g, w).aceptada else "rechaza"), w


def test_poda_no_cambia_los_resultados_concluyentes():
    for nombre in ("lista6-377", "lista6-378", "lista6-379"):
        alfabeto, _ = GRAMATICAS[nombre]
        conv = cp.gic_a_adp(gl.leer_archivo(G7 / f"{nombre}.txt"))
        for w in cadenas(alfabeto, 4):
            sin = sp.clasificar(sp.simular(conv.automata, w))
            if sin != "inconcluso":
                assert sin == acepta_adp(conv, w), (nombre, w)


def test_recursion_por_la_izquierda_sin_poda_queda_inconclusa():
    conv = cp.gic_a_adp(gl.leer_archivo(G7 / "lista6-380.txt"))
    r = sp.simular(conv.automata, "0000")
    assert sp.clasificar(r) == "inconcluso"
    assert acepta_adp(conv, "0000") == "rechaza"


@pytest.mark.parametrize("nombre", sorted(AUTOMATAS))
def test_adp_y_su_gramatica_aceptan_lo_mismo(nombre):
    carpeta, alfabeto, n = AUTOMATAS[nombre]
    ap = ap_.leer_archivo(carpeta / f"{nombre}.jff")
    conv = cp.adp_a_gic(ap)
    for w in cadenas(alfabeto, n):
        assert analizar(conv.gramatica, w).aceptada == sp.simular(ap, w).aceptada, w


def test_cada_transicion_aporta_estados_a_la_k_producciones():
    ap = ap_.leer_archivo(P7 / "lista6-368.jff")
    conv = cp.adp_a_gic(ap)
    assert len(conv.inicio) == 2
    for a in conv.aportes:
        assert len(a.producciones) == 2 ** len(a.transicion.mete) if a.transicion.mete else 1
    assert len(conv.completa.producciones) == 2 + sum(len(a.producciones) for a in conv.aportes)


def test_produccion_de_una_transicion_que_apila():
    conv = cp.adp_a_gic(ap_.leer_archivo(P7 / "extra-balanceadas.jff"))
    (aporte,) = [a for a in conv.aportes if a.transicion.mete == "AZ"]
    assert aporte.producciones == (gl.Produccion("[q0,Z,q0]", ("a", "[q0,A,q0]", "[q0,Z,q0]")),)
    assert conv.gramatica.texto() == ("S → [q0,Z,q0]\n[q0,Z,q0] → a[q0,A,q0][q0,Z,q0] | λ\n"
                                      "[q0,A,q0] → a[q0,A,q0][q0,A,q0] | b")
    assert conv.numero_de(gl.Produccion("[q0,A,q0]", ("b",))) == 3


def test_criterio_de_estado_final_se_convierte_a_pila_vacia():
    ap = ap_.leer_archivo(P6 / "anbn.jff")
    conv = cp.adp_a_gic(ap)
    assert ap.criterio == "final" and conv.preparado.criterio == "vacia"
    assert any("estado final" in n for n in conv.notas)


def test_transiciones_que_no_sacan_se_reparten_por_simbolo():
    ap = ap_.leer_archivo(P6 / "palindromos-par.jff")
    preparado = cp.un_simbolo_por_tope(ap)
    assert all(len(t.saca) == 1 for t in preparado.transiciones)
    assert TransicionPila("q0", "a", "b", "ab", "q0") in preparado.transiciones


def test_sacar_varios_simbolos_usa_estados_intermedios():
    ap = desde_texto("p, f", "p", "f", "p, a, Z, ABZ, p\np, b, AB, λ, p\np, λ, Z, Z, f")
    preparado = cp.un_simbolo_por_tope(ap)
    assert all(len(t.saca) == 1 for t in preparado.transiciones)
    assert len(preparado.estados) == 3
    for w in cadenas("ab", 6):
        assert sp.simular(preparado, w).aceptada == sp.simular(ap, w).aceptada


@pytest.mark.parametrize("nombre", sorted(AUTOMATAS))
def test_normalizado_para_jflap(nombre):
    carpeta, alfabeto, n = AUTOMATAS[nombre]
    ap = ap_.leer_archivo(carpeta / f"{nombre}.jff")
    normal = cp.normalizar_jflap(ap)
    assert normal.simbolo_inicial == "Z" and normal.criterio == "final" and len(normal.finales) == 1
    assert all(len(t.saca) == 1 and len(t.mete) in (0, 2) for t in normal.transiciones)
    for w in cadenas(alfabeto, min(n, 6)):
        assert sp.simular(normal, w).aceptada == sp.simular(ap, w).aceptada, w


def test_a_pila_vacia_conserva_el_lenguaje():
    ap = ap_.leer_archivo(P6 / "anbn.jff")
    vacia = cp.a_pila_vacia(ap)
    assert vacia.criterio == "vacia" and not vacia.finales
    for w in cadenas("ab", 7):
        assert sp.simular(vacia, w).aceptada == sp.simular(ap, w).aceptada


def test_ejemplo_de_clase_tres_modelos():
    datos = equivalencia.preparar("clase-anbn")
    filas = cmp.comparar(datos["modelos"], ["", "ab", "aabb", "abab", "aabbab"])
    assert [f.resultados for f in filas] == [["acepta"] * 3] * 3 + [["rechaza"] * 3] * 2
    assert all(f.veredicto == "coinciden" for f in filas)


def _casos():
    for ruta in sorted(CASOS.glob("*.txt")):
        for w, esperado in ap_.leer_casos(ruta.read_text(encoding="utf-8"))[1]:
            yield pytest.param(ruta.stem, w, esperado, id=f"{ruta.stem}-{w or 'λ'}")


@pytest.mark.parametrize("nombre, cadena, esperado", list(_casos()))
def test_todos_los_modelos_coinciden_con_jflap(nombre, cadena, esperado):
    datos = equivalencia.preparar(nombre)
    (fila,) = cmp.comparar(datos["modelos"], [cadena])
    assert fila.resultados == ["acepta" if esperado else "rechaza"] * len(datos["modelos"])


@pytest.mark.parametrize("nombre", equivalencia.BASES)
def test_archivos_derivados_estan_al_dia(nombre, tmp_path):
    for ruta in equivalencia.escribir_archivos(nombre, tmp_path, tmp_path):
        guardado = (P7 if (P7 / ruta.name).exists() else G7) / ruta.name
        assert ruta.read_text(encoding="utf-8") == guardado.read_text(encoding="utf-8"), ruta.name


def test_jff_derivados_se_cargan():
    for ruta in sorted(P7.glob("*.jff")):
        assert ap_.leer_archivo(ruta).transiciones
    for ruta in sorted(G7.glob("*.jff")):
        assert gl.leer_archivo(ruta).producciones


def test_veredicto_de_cada_fila():
    assert cmp.Fila("a", ["acepta", "acepta"]).veredicto == "coinciden"
    assert cmp.Fila("a", ["acepta", "rechaza"]).veredicto == "discrepancia"
    assert cmp.Fila("a", ["acepta", "inconcluso"]).veredicto == "sin decidir"
    assert cmp.Fila("a", ["inconcluso", "inconcluso"]).veredicto == "sin decidir"
    assert cmp.Fila("a", ["acepta", "inconcluso", "rechaza"]).veredicto == "discrepancia"


def test_reporte_markdown():
    g = leer_texto("S -> aSb | λ")
    conv = cp.gic_a_adp(g)
    modelos = [cmp.Modelo("GIC", g), cmp.Modelo("ADP", conv.automata, conv)]
    texto = cmp.reporte_md(modelos, cmp.comparar(modelos, ["", "ab", "ba"]))
    assert "| `λ` | acepta | acepta | coinciden |" in texto
    assert "| `ba` | rechaza | rechaza | coinciden |" in texto
    assert "3 coinciden, 0 con discrepancia" in texto


def test_reporte_marca_las_discrepancias():
    g = leer_texto("S -> aSb | λ")
    otra = cp.gic_a_adp(leer_texto("S -> aSb | ab"))
    modelos = [cmp.Modelo("GIC", g), cmp.Modelo("ADP", otra.automata, otra)]
    texto = cmp.reporte_md(modelos, cmp.comparar(modelos, ["", "ab"]))
    assert "**DISCREPANCIA**" in texto and "refuta la equivalencia" in texto


def test_separar_cadenas():
    assert cmp.separar_cadenas("λ, ab  aabb\nabab") == ["", "ab", "aabb", "abab"]


def test_colores_se_repiten_en_ciclo():
    assert cp.color(1) == cp.color(1 + len(cp.COLORES))
    assert cp.color(1) != cp.color(2)


def test_fng_a_adp_lee_al_expandir():
    g = gl.leer_archivo(G7 / "lista6-377.txt")
    assert cp.es_fng(g) and not cp.es_fng(leer_texto("S -> SS | a"))
    conv = cp.fng_a_adp(g)
    assert len(conv.pasos) == 1 + len(g.producciones) + 1
    assert TransicionPila("q1", "a", "S", "SB", "q1") in conv.automata.transiciones
    assert TransicionPila("q1", "c", "B", "", "q1") in conv.automata.transiciones
    for w in cadenas("abcd", 5):
        assert sp.simular(conv.automata, w).aceptada == analizar(g, w).aceptada, w


def test_fng_a_adp_exige_fng():
    with pytest.raises(cp.ErrorConversion, match="Greibach"):
        cp.fng_a_adp(leer_texto("S -> aSb | λ\nA -> Sa"))
