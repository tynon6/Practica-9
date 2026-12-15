"""Ejercicio 461: el decisor siempre termina y coincide con las pruebas de los repositorios analizados."""
import pytest

from afd_codigo import decidir

# Ejemplo del repositorio DFAtoTuringMachine: L = b^n a^m con m = 0 o 1, w = bba.
EJEMPLO = "1101101D101101D101011D110110111D11010111D1110110111D111010111F1011"


def test_ejemplo_del_readme():
    d = decidir(EJEMPLO)
    assert d.pertenece and d.pasos == 3 and d.acepta_x is True


@pytest.mark.parametrize("x, acepta", [("", True), ("11", True), ("1", True), ("11011", True),
                                       ("101", False), ("1011", False)])
def test_siempre_se_detiene_en_a_lo_mas_x_pasos(x, acepta):
    d = decidir(x + EJEMPLO[EJEMPLO.index("D"):])
    assert d.pertenece
    assert d.pasos <= (x.count("0") + 1 if x else 0)
    assert d.acepta_x is acepta


@pytest.mark.parametrize("codigo", ["", "11D101", "11F1D101101", "1001D101101F1", "11D1011F1",
                                    "11D101011D1010111F1", "1a1D101101F1"])
def test_codigos_que_no_son_afd(codigo):
    assert not decidir(codigo).pertenece


def test_afd_incompleto_tambien_se_detiene():
    d = decidir("11D101011F1")
    assert d.pertenece and d.acepta_x is False and d.pasos == 0
