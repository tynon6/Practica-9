"""Codificacion <M, w>, importacion de la MTU de JFLAP con bloques y comparacion con la simulacion directa."""
import importlib.util
from pathlib import Path

import pytest

import codificacion_mtu as cm
import simulacion_turing as st
import turing as tu
from jflap_bloques import leer_archivo_bloques, leer_jff_bloques

RAIZ = Path(__file__).resolve().parent.parent
P9 = RAIZ / "automatas" / "practica9"
_spec = importlib.util.spec_from_file_location("script_codificaciones", RAIZ / "scripts" / "codificaciones.py")
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

CASOS = cm.leer_casos((RAIZ / "casos" / "practica9" / "codificaciones.txt").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def mtu():
    return leer_archivo_bloques(P9 / "mtu-yazdankhah.jff", finales={"accept"})


def test_hay_18_casos_6_por_maquina():
    assert len(CASOS) == 18
    for nombre in script.CASOS:
        de_m = [c for c in CASOS if c.maquina == nombre]
        assert len(de_m) == 6
        assert sum(c.esperado == "acepta" for c in de_m) == 3


def test_archivo_de_codificaciones_al_dia():
    actual = (RAIZ / "casos" / "practica9" / "codificaciones.txt").read_text(encoding="utf-8")
    assert actual == "\n".join(script.lineas_codificaciones()) + "\n"


@pytest.mark.parametrize("nombre", list(script.CASOS))
def test_jff_de_las_maquinas_coincide_con_el_txt(nombre):
    m = script.cargar(nombre)
    desde_jff = tu.leer_jff_texto((P9 / f"{nombre}.jff").read_text(encoding="utf-8"), entrada=m.entrada)
    assert set(desde_jff.transiciones) == set(m.transiciones)
    assert desde_jff.aceptacion == m.aceptacion


@pytest.mark.parametrize("caso", CASOS, ids=lambda c: f"{c.maquina}-{c.w}")
def test_decodificar_reconstruye_m_y_w(caso):
    original = script.cargar(caso.maquina)
    d = cm.decodificar(caso.codigo, caso.simbolos)
    assert d.cadena == caso.w
    assert d.maquina.estados == original.estados
    assert d.maquina.cinta == cm.orden_simbolos(original)
    assert d.maquina.inicial == original.inicial
    assert d.maquina.aceptacion == original.aceptacion
    assert set(d.maquina.transiciones) == set(original.transiciones)
    assert cm.codificar(d.maquina, d.entrada) == caso.codigo


@pytest.mark.parametrize("caso", CASOS, ids=lambda c: f"{c.maquina}-{c.w}")
def test_mtu_y_simulacion_directa_coinciden(caso, mtu):
    r = cm.comparar(mtu, caso.codigo, caso.simbolos, limite_mtu=script.LIMITE_MTU)
    assert r.directo.resultado == caso.esperado
    assert r.universal.resultado == caso.esperado
    assert r.coinciden


def test_suma_binaria_deja_el_resultado():
    m = script.cargar("suma-binaria")
    for w, suma in [("11+1", "100"), ("10+1", "11"), ("1+1", "10"), ("101+11", "1000")]:
        assert st.simular(m, w).cinta_final() == suma


def test_ejemplo_del_enunciado_de_la_mtu(mtu):
    r = st.simular(mtu, "110111D1011010111011D1011101011101D10101101011F11", 100_000, historial=False)
    assert r.resultado == "acepta"
    assert r.cinta_final().endswith("A")


@pytest.mark.parametrize("codigo, fragmento", [
    ("", "vacia"),
    ("1101x1D1011F1", "caracter 'x'"),
    ("110111D1011010111011", "exactamente una F"),
    ("11D10101101011F11F1", "exactamente una F"),
    ("11F11D10101101011", "despues de F"),
    ("110111D1011010111011D10111010111F11", "4 campos"),
    ("11D10101010111F11", "movimiento"),
    ("101D10101101011F11", "blanco"),
    ("1100111D10101101011F11", "0 de mas"),
    ("11D10101101011D1010101011F11", "determinista"),
    ("11D10101101011F110", "0 de mas"),
])
def test_codificaciones_mal_formadas(codigo, fragmento):
    with pytest.raises(cm.ErrorCodificacion) as e:
        cm.decodificar(codigo)
    assert fragmento in str(e.value)


def test_posicion_del_error():
    with pytest.raises(cm.ErrorCodificacion) as e:
        cm.decodificar("110111D1011010111011D10111010111D10101101011F11")
    assert e.value.posicion == 21


def test_nombres_de_gamma_insuficientes():
    with pytest.raises(cm.ErrorCodificacion):
        cm.decodificar("110111D10101101011F11", ["B", "a"])


def test_sin_historial_da_el_mismo_resultado():
    m = script.cargar("palindromos")
    for w in ("abba", "ab", "babab"):
        completo, corto = st.simular(m, w), st.simular(m, w, historial=False)
        assert (completo.resultado, completo.numero_pasos, completo.cinta_final()) == \
               (corto.resultado, corto.numero_pasos, corto.cinta_final())
        assert len(corto.pasos) <= 2


BLOQUES = """<structure><type>turing</type><automaton>
<block id="0" name="ir"><tag>Machine0</tag><initial/></block>
<state id="1" name="fin"><final/></state>
<Machine0><state id="0" name="a"><initial/></state><state id="1" name="b"><final/></state>
<transition><from>0</from><to>0</to><read>!</read><write>~</write><move>R</move></transition>
<transition><from>0</from><to>1</to><read></read><write>X</write><move>L</move></transition>
</Machine0>
<transition><from>0</from><to>1</to><read>!y</read></transition>
</automaton></structure>"""


def test_bloques_y_comodines():
    m = leer_jff_bloques(BLOQUES, entrada=["x", "y"])
    assert "ir/a" in m.estados and m.inicial == "ir/a"
    r = st.simular(m, "xyx")
    assert r.resultado == "acepta"
    assert r.cinta_final() == "xyxX"
    # Termina dentro del bloque (en su estado final interno), que no es final de la maquina completa.
    assert st.simular(m, "y").resultado == "rechaza"


def test_bloque_que_no_existe():
    texto = BLOQUES.replace("<tag>Machine0</tag>", "<tag>otro.jff</tag>")
    with pytest.raises(tu.ErrorTuring):
        leer_jff_bloques(texto)


def test_maquina_multicinta_no_se_codifica():
    m = tu.leer_texto("estados: q0\nentrada: a\ncinta: a, B\nblanco: B\ninicial: q0\naceptacion: q0\ncintas: 2\n")
    with pytest.raises(ValueError):
        cm.codificar_maquina(m)
