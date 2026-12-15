"""Maquinas de Turing: definicion, validacion, simulacion, archivos y maquina universal."""
import importlib.util
from itertools import product
from pathlib import Path

import pytest

import simulacion_turing as st
import turing as tu
import universal as un
from turing import ErrorTuring, TransicionMT, desde_texto

RAIZ = Path(__file__).resolve().parent.parent
P8 = RAIZ / "automatas" / "practica8"
CASOS = RAIZ / "casos" / "practica8"
# El script se carga por su ruta para no depender de sys.path.
_spec = importlib.util.spec_from_file_location("script_turing", RAIZ / "scripts" / "maquinas_turing.py")
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

UNA_CINTA = [n for n in script.INFO if tu.leer_archivo(P8 / f"{n}.txt").cintas == 1]


def maquina(nombre: str) -> tu.MaquinaTuring:
    return tu.leer_archivo(P8 / f"{nombre}.txt")


def todas(simbolos, n: int) -> list[str]:
    return ["".join(t) for k in range(n + 1) for t in product(simbolos, repeat=k)]


def simple(transiciones: str, aceptacion: str = "f", entrada: str = "a, b", cinta: str = "a, b, X, B"):
    estados = sorted({p.strip() for r in transiciones.splitlines() if r.strip()
                      for p in (r.split(",")[0], r.split(">")[1].split(",")[0])} | {"q0", "f"})
    return desde_texto(", ".join(estados), entrada, cinta, "B", "q0", aceptacion, transiciones)


def test_formato_de_transicion():
    t = tu.leer_transicion("q0, a > q1, X, R")
    assert t == TransicionMT("q0", ("a",), "q1", ("X",), ("R",))
    assert str(t) == "q0, a > q1, X, R" and t.etiqueta == "a ; X, R"
    assert tu.leer_transicion("q0, a B > q1, a a, r s").mueve == ("R", "S")


@pytest.mark.parametrize("renglon", ["q0, a q1, X, R", "q0 a > q1, X, R", "q0, a > q1, X", ", a > q1, X, R"])
def test_formato_invalido(renglon):
    with pytest.raises(ErrorTuring, match="Renglon 1"):
        tu.leer_transicion(renglon, 1)


@pytest.mark.parametrize("cambio, mensaje", [
    ({"transiciones": "q0, c > f, a, R"}, "'c', que no esta en el alfabeto de cinta"),
    ({"transiciones": "q0, a > f, Z, R"}, "'Z', que no esta en el alfabeto de cinta"),
    ({"entrada": "a, B"}, "no puede pertenecer al alfabeto de entrada"),
    ({"cinta": "a, b, X"}, "debe pertenecer al alfabeto de cinta"),
    ({"entrada": "a, b, c"}, "'c' no esta en el alfabeto de cinta"),
    ({"transiciones": "q0, a > f, a, R\nq0, a > q0, b, L"}, "Hay dos transiciones para el estado q0 con a"),
    ({"transiciones": "q0, a > f, a, S"}, "use L o R"),
    ({"transiciones": "q0, a > z, a, R"}, "'z', que no esta definido"),
    ({"inicial": "p"}, "inicial 'p'"),
    ({"aceptacion": "g"}, "aceptacion 'g'"),
])
def test_validacion(cambio, mensaje):
    campos = {"estados": "q0, f", "entrada": "a, b", "cinta": "a, b, X, B", "blanco": "B", "inicial": "q0",
              "aceptacion": "f", "transiciones": "q0, a > f, a, R"}
    campos.update(cambio)
    with pytest.raises(ErrorTuring, match=mensaje):
        desde_texto(**campos)


def test_cinta_crece_hacia_ambos_lados():
    m = simple("q0, a > q1, X, L\nq1, B > q2, B, L\nq2, B > q3, b, R\nq3, B > q4, B, R\nq4, X > q5, X, R\n"
               "q5, B > q6, a, R\nq6, B > f, B, R")
    r = st.simular(m, "a")
    assert r.resultado == "acepta"
    cinta = r.final.cintas[0]
    assert cinta.inicio == -2 and cinta.fin >= 2
    assert r.cinta_final() == "bBXa"
    assert r.descripciones() == ["q0 a", "q1 BX", "q2 BBX", "b q3 BX", "bB q4 X", "bBX q5 B", "bBXa q6 B",
                                 "bBXaB f B"]


def test_cinta_se_amplia_al_llegar_a_un_blanco():
    m = simple("q0, a > q0, a, R\nq0, B > f, B, R")
    r = st.simular(m, "aa")
    tamaños = [p.configuracion.cintas[0].fin for p in r.pasos]
    assert tamaños == sorted(tamaños) and tamaños[-1] == 3


def test_maquina_que_nunca_se_detiene_es_inconclusa():
    m = simple("q0, a > q0, a, R\nq0, B > q0, B, R", aceptacion="")
    r = st.simular(m, "a", limite=50)
    assert r.resultado == "inconcluso" and r.numero_pasos == 50
    ida_y_vuelta = simple("q0, a > q1, a, R\nq1, B > q0, B, L", aceptacion="")
    assert st.simular(ida_y_vuelta, "a", limite=200).resultado == "inconcluso"


def test_limite_configurable():
    m = maquina("lista7-393")
    assert st.simular(m, "0011", limite=5).resultado == "inconcluso"
    assert st.simular(m, "0011", limite=1000).resultado == "acepta"


def test_rechazo_al_detenerse_fuera_de_aceptacion():
    r = st.simular(maquina("lista7-393"), "011")
    assert r.resultado == "rechaza" and r.final.estado not in maquina("lista7-393").aceptacion


def test_simbolo_fuera_del_alfabeto_de_entrada():
    r = st.simular(maquina("lista7-393"), "012")
    assert r.resultado == "rechaza" and r.numero_pasos == 0


def test_descripciones_y_operacion():
    r = st.simular(maquina("lista7-406"), "(())")
    assert r.descripciones()[:4] == ["q0 (())", "( q0 ())", "(( q0 ))", "( q1 (X)"]
    assert st.operacion(r.pasos[3].transicion) == "lee ), escribe X y mueve a la izquierda"
    assert st.operacion(None) == "configuracion inicial"


def test_descripcion_de_dos_cintas():
    r = st.simular(maquina("lista7-408"), "aba")
    assert r.descripciones()[0] == "s0 aba | s0 B"
    assert r.descripciones()[1] == "a s0 ba | a s0 B"


def _casos():
    for ruta in sorted(CASOS.glob("*.txt")):
        texto = ruta.read_text(encoding="utf-8")
        limite = int(texto.split("limite:")[1].split()[0])
        for entrada, resultado, cinta in st.leer_casos(texto):
            yield pytest.param(ruta.stem, entrada, resultado, cinta, limite, id=f"{ruta.stem}-{entrada or 'λ'}")


@pytest.mark.parametrize("nombre, entrada, resultado, cinta, limite", list(_casos()))
def test_coincide_con_los_casos_de_jflap(nombre, entrada, resultado, cinta, limite):
    m = maquina(nombre)
    r = st.simular(m, entrada, limite)
    assert r.resultado == resultado
    if cinta is not None:
        assert r.cinta_final(m.cintas - 1) == cinta


def test_casos_cubren_cinco_y_cinco():
    for nombre, (tipo, *_rest) in script.INFO.items():
        casos = st.leer_casos((CASOS / f"{nombre}.txt").read_text(encoding="utf-8"))
        if tipo == "reconoce":
            assert sum(r == "acepta" for _, r, _ in casos) >= 5 and sum(r == "rechaza" for _, r, _ in casos) >= 5
            assert any(w == "" for w, _, _ in casos), nombre
        elif tipo == "calcula":
            assert sum(r == "acepta" for _, r, _ in casos) >= 5


def contar(w: str, s: str) -> int:
    return w.count(s)


def balanceada(w: str) -> bool:
    nivel = 0
    for c in w:
        nivel += 1 if c == "(" else -1
        if nivel < 0:
            return False
    return nivel == 0


@pytest.mark.parametrize("nombre, simbolos, oraculo, n", [
    ("lista7-393", "01", lambda w: w.count("0") == w.count("1"), 8),
    ("lista7-394", "01", lambda w: w.count("1") == w.count("0") + 1, 8),
    ("lista7-395", "abc", lambda w: len(w) % 3 == 0 and w == "a" * (len(w) // 3) + "b" * (len(w) // 3)
     + "c" * (len(w) // 3), 7),
    ("lista7-406", "()", balanceada, 8),
    ("lista7-408", "ab", lambda w: w.count("b") == 1 and set(w) <= {"a", "b"}
     and w.index("b") == len(w) - 1 - w.index("b"), 8),
])
def test_reconocedoras_coinciden_con_el_lenguaje(nombre, simbolos, oraculo, n):
    m = maquina(nombre)
    for w in todas(simbolos, n):
        assert st.simular(m, w, 20000).resultado == ("acepta" if oraculo(w) else "rechaza"), w


def binario(w: str) -> int:
    return int(w, 2) if w else 0


def impares_a_cero(w: str) -> str:
    salida, impar = [], True
    for c in w:
        if c == "1":
            salida.append("0" if impar else "1")
            impar = not impar
        else:
            salida.append(c)
    return "".join(salida)


@pytest.mark.parametrize("nombre, simbolos, n, correcto", [
    ("lista7-396", "01", 7, lambda w, s: binario(s) == binario(w) + 4),
    ("lista7-397", "01", 7, lambda w, s: binario(s) == binario(w) + 3),
    ("lista7-398", "01", 6, lambda w, s: s == w + w[::-1]),
    ("lista7-399", "1", 14, lambda w, s: s == bin(len(w))[2:]),
    ("lista7-400", "ab", 6, lambda w, s: s == w[::-1]),
    ("lista7-401", "1", 12, lambda w, s: s == str(len(w) % 3)),
    ("lista7-404", "01", 7, lambda w, s: s == impares_a_cero(w)),
])
def test_funciones_calculan_bien(nombre, simbolos, n, correcto):
    m = maquina(nombre)
    for w in todas(simbolos, n):
        r = st.simular(m, w, 50000)
        assert r.resultado == "acepta" and correcto(w, r.cinta_final()), (w, r.cinta_final())


@pytest.mark.parametrize("nombre, separador, operacion", [
    ("lista7-405", "+", lambda a, b: a + b), ("lista7-407", "*", lambda a, b: a * b)])
def test_operaciones_unarias_y_entradas_mal_formadas(nombre, separador, operacion):
    m = maquina(nombre)
    for w in todas("1" + separador, 7):
        r = st.simular(m, w, 50000)
        if w.count(separador) != 1:
            assert r.resultado == "rechaza", w
            continue
        a, b = (len(x) for x in w.split(separador))
        assert r.resultado == "acepta" and r.cinta_final(m.cintas - 1) == "1" * operacion(a, b), w


def test_generador_de_pares_de_a():
    r = st.simular(maquina("lista7-402"), "", script.INFO["lista7-402"][2])
    assert r.resultado == "inconcluso"
    assert r.cinta_final().split("#")[:5] == ["a" * 2 * i for i in range(1, 6)]


def test_generador_lexicografico():
    r = st.simular(maquina("lista7-403"), "", script.INFO["lista7-403"][2])
    esperadas = ["", "0", "1", "00", "01", "10", "11", "000", "001", "010", "011", "100"]
    obtenidas = r.cinta_final().split("#")[1:-1]
    assert obtenidas[:len(esperadas)] == esperadas[:len(obtenidas)] and len(obtenidas) >= 5


def test_jff_de_una_cinta_ida_y_vuelta():
    for nombre in UNA_CINTA:
        m = maquina(nombre)
        otra = tu.leer_jff_texto(tu.escribir_jff_texto(m), entrada=m.entrada)
        assert (otra.estados, otra.inicial, otra.aceptacion, otra.transiciones) == \
               (m.estados, m.inicial, m.aceptacion, m.transiciones)


def test_jff_multicinta_ida_y_vuelta():
    m = maquina("lista7-407")
    texto = tu.escribir_jff_texto(m)
    assert "<tapes>2</tapes>" in texto and 'tape="2"' in texto
    otra = tu.leer_jff_texto(texto, entrada=m.entrada)
    assert otra.cintas == 2 and otra.transiciones == m.transiciones


def test_jff_guarda_el_blanco_como_vacio():
    texto = tu.escribir_jff_texto(maquina("lista7-405"))
    assert "<read />" in texto and ">B<" not in texto


def test_importar_jff_propone_el_alfabeto_de_entrada():
    m = tu.leer_jff_texto(tu.escribir_jff_texto(maquina("lista7-393")))
    assert m.entrada == ["0", "1"]
    assert tu.leer_archivo(P8 / "lista7-399.jff").entrada == ["1"]


def test_importar_movimiento_s_de_jflap():
    texto = """<structure><type>turing</type><automaton>
      <state id="0" name="q0"><initial/></state><state id="1" name="q1"/><state id="2" name="f"><final/></state>
      <transition><from>0</from><to>1</to><read>a</read><write>b</write><move>S</move></transition>
      <transition><from>1</from><to>2</to><read>b</read><write>b</write><move>R</move></transition>
    </automaton></structure>"""
    m = tu.leer_jff_texto(texto)
    assert "q1'" in m.estados and all("S" not in t.mueve for t in m.transiciones)
    r = st.simular(m, "a")
    assert r.resultado == "acepta" and r.cinta_final() == "b"


def test_jff_que_no_es_de_turing():
    with pytest.raises(ErrorTuring, match="no es una maquina de Turing"):
        tu.leer_jff_texto("<structure><type>pda</type></structure>")


def test_texto_ida_y_vuelta():
    for nombre in script.INFO:
        m = maquina(nombre)
        otra = tu.leer_texto(tu.escribir_texto(m, "comentario"))
        assert otra.transiciones == m.transiciones and otra.entrada == m.entrada and otra.cintas == m.cintas


@pytest.mark.parametrize("nombre", list(script.INFO))
def test_archivos_al_dia(nombre, tmp_path):
    for ruta in script.escribir_archivos(nombre, tmp_path, tmp_path):
        guardado = (P8 if ruta.suffix == ".jff" else CASOS) / ruta.name
        assert ruta.read_text(encoding="utf-8") == guardado.read_text(encoding="utf-8"), ruta.name


def test_reporte_de_varias_cadenas():
    m = maquina("lista7-405")
    filas = st.reporte(m, ["11+1", "11", ""])
    assert [(f.resultado, f.cinta) for f in filas] == [("acepta", "111"), ("rechaza", "11"), ("rechaza", "")]
    texto = st.reporte_md(m, filas)
    assert "| `11+1` | acepta |" in texto and "1 aceptadas, 2 rechazadas y 0 inconclusas" in texto


def test_codificacion_como_en_el_libro():
    cod = un.codificar(maquina("lista7-404"))
    assert cod.simbolos == {"0": 1, "1": 2, "B": 3}
    assert cod.estados == {"q0": 1, "q2": 2, "q1": 3}
    # δ(q0, 0) = (q0, 0, R)  ->  0 1 0 1 0 1 0 1 00
    assert cod.codigo.startswith("0101010100" + "11")
    assert cod.con_entrada("10") == cod.codigo + "111" + "00" + "1" + "0"


def test_decodificar_recupera_la_maquina():
    m = maquina("lista7-404")
    cod = un.codificar(m)
    otra = un.decodificar(cod.codigo, cod)
    assert set(otra.transiciones) == set(m.transiciones)
    sin_nombres = un.decodificar(cod.codigo)
    assert sin_nombres.inicial == "q1" and "X3" in sin_nombres.cinta


@pytest.mark.parametrize("nombre", UNA_CINTA)
def test_universal_coincide_con_la_simulacion_directa(nombre):
    m = maquina(nombre)
    cod = un.codificar(m)
    blanco = cod.simbolos[m.blanco]
    limite = script.INFO[nombre][2]
    for w in script.entradas(nombre):
        directa = st.simular(m, w, limite)
        universal = un.ejecutar(cod.con_entrada(w), blanco, limite)
        assert universal.resultado == directa.resultado
        assert len(universal.pasos) - 1 == directa.numero_pasos
        assert universal.cinta_final(cod, blanco) == directa.cinta_final()


def test_universal_sin_nombres_y_codigo_mal_formado():
    cod = un.codificar(maquina("lista7-404"))
    r = un.ejecutar(cod.con_entrada("1101"))
    assert r.resultado == "acepta" and r.cinta_final(None, 3) == "X1X2X1X1"
    with pytest.raises(ErrorTuring, match="ceros y unos"):
        un.ejecutar("0102")
    with pytest.raises(ErrorTuring, match="mal formada"):
        un.ejecutar("0101011" + "111")


def test_universal_cinta_y_estado_en_codigo():
    cod = un.codificar(maquina("lista7-405"))
    r = un.ejecutar(cod.con_entrada("1+1"), cod.simbolos["B"])
    assert r.pasos[0].cinta2 == "010010" and r.pasos[0].cinta3 == "0"
    assert r.pasos[-1].cinta3 == "00" and r.revisadas > 0


def test_codificar_exige_una_cinta():
    with pytest.raises(ErrorTuring, match="una cinta"):
        un.codificar(maquina("lista7-408"))
