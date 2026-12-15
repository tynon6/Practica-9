"""Maquinas de prueba de la maquina universal: archivos .jff, codificaciones <M, w> y tablas.

Uso:
    python scripts/codificaciones.py              imprime las tablas en Markdown
    python scripts/codificaciones.py --archivos   escribe los .jff y casos/practica9/codificaciones.txt
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import codificacion_mtu as cm  # noqa: E402
import simulacion_turing as st  # noqa: E402
import turing as tu  # noqa: E402
from disposicion import aristas_en_renglones, posiciones_iniciales  # noqa: E402
from jflap_bloques import leer_archivo_bloques  # noqa: E402

MAQUINAS = RAIZ / "automatas" / "practica9"
CODIFICACIONES = RAIZ / "casos" / "practica9" / "codificaciones.txt"
MTU = MAQUINAS / "mtu-yazdankhah.jff"
LIMITE_MTU = 1_000_000

# nombre: (tipo, descripcion, [(w, esperado)])
CASOS = {
    "palindromos": ("Reconocedor de formato", "Cadenas sobre {a, b} que se leen igual al derecho y al revés.",
                    [("abba", "acepta"), ("aba", "acepta"), ("b", "acepta"),
                     ("ab", "rechaza"), ("abb", "rechaza"), ("baa", "rechaza")]),
    "ceros-unos": ("Lenguaje regular", "L = 0*1*: primero ceros y después unos.",
                   [("0011", "acepta"), ("0001", "acepta"), ("11", "acepta"),
                    ("10", "rechaza"), ("0110", "rechaza"), ("1101", "rechaza")]),
    "suma-binaria": ("Operación aritmética", "Suma x+y en binario; deja el resultado en la cinta. "
                     "Rechaza las entradas mal formadas.",
                     [("11+1", "acepta"), ("10+1", "acepta"), ("1+1", "acepta"),
                      ("10+", "rechaza"), ("+11", "rechaza"), ("1+1+1", "rechaza")]),
}


def cargar(nombre: str) -> tu.MaquinaTuring:
    return tu.leer_archivo(MAQUINAS / f"{nombre}.txt")


def cargar_mtu() -> tu.MaquinaTuring:
    # En JFLAP la salida es A o R en la cinta; aqui solo el bloque accept cuenta como aceptacion.
    return leer_archivo_bloques(MTU, finales={"accept"})


def posiciones(m: tu.MaquinaTuring) -> dict:
    aristas = aristas_en_renglones([(t.estado, t.etiqueta, t.destino) for t in m.transiciones])
    pos = posiciones_iniciales(m.estados, m.inicial, aristas, 700, 320)
    return {q: (x * 1.6, y * 1.4) for q, (x, y) in pos.items()}


def lineas_codificaciones() -> list[str]:
    lineas = ["# maquina | w | resultado esperado | <M, w>",
              "# Γ de cada maquina en el orden de sus codigos, el primero es el blanco"]
    for nombre in CASOS:
        lineas.append(f"#   {nombre}: {', '.join(cm.orden_simbolos(cargar(nombre)))}")
    for nombre, (_, _, casos) in CASOS.items():
        m = cargar(nombre)
        for w, esperado in casos:
            lineas.append(f"{nombre} | {w} | {esperado} | {cm.codificar(m, w)}")
    return lineas


def escribir_archivos() -> list[Path]:
    rutas = []
    for nombre in CASOS:
        m = cargar(nombre)
        ruta = MAQUINAS / f"{nombre}.jff"
        ruta.write_text(tu.escribir_jff_texto(m, posiciones(m)), encoding="utf-8")
        rutas.append(ruta)
    CODIFICACIONES.parent.mkdir(parents=True, exist_ok=True)
    CODIFICACIONES.write_text("\n".join(lineas_codificaciones()) + "\n", encoding="utf-8")
    return rutas + [CODIFICACIONES]


def tabla_delta(m: tu.MaquinaTuring) -> str:
    encabezado = ["δ"] + [f"`{s}`" for s in m.cinta]
    filas = []
    for q in m.estados:
        celdas = []
        for s in m.cinta:
            t = m.delta(q, (s,))
            celdas.append(f"({t.destino}, {t.escribe[0]}, {t.mueve[0]})" if t else "—")
        marca = ("→" if q == m.inicial else "") + ("*" if q in m.aceptacion else "")
        filas.append([f"{marca}{q}"] + celdas)
    lineas = ["| " + " | ".join(encabezado) + " |", "|" + "---|" * len(encabezado)]
    return "\n".join(lineas + ["| " + " | ".join(f) + " |" for f in filas])


def tabla_codigos(m: tu.MaquinaTuring) -> str:
    q, g = cm.orden_estados(m), cm.orden_simbolos(m)
    filas = [f"| estado `{e}` | `{'1' * (i + 1)}` |" for i, e in enumerate(q)]
    filas += [f"| símbolo `{s}` | `{'1' * (i + 1)}` |" for i, s in enumerate(g)]
    return "\n".join(["| Elemento | Código |", "|---|---|"] + filas + ["| movimiento `L` | `1` |",
                                                                      "| movimiento `R` | `11` |"])


def informe(nombre: str, mtu: tu.MaquinaTuring | None = None) -> str:
    tipo, descripcion, casos = CASOS[nombre]
    m = cargar(nombre)
    mtu = mtu or cargar_mtu()
    partes = [f"**Tipo:** {tipo}. {descripcion}", "", f"`{m.tupla()}`", "", tabla_delta(m), "",
              "Códigos:", "", tabla_codigos(m), "", "⟨M⟩ (todo lo que va después de w):", "",
              "```text", cm.codificar_maquina(m), "```", "",
              "| w | Código de w | ⟨M, w⟩ | Esperado | Directo | Cinta final | MTU | Pasos de la MTU |",
              "|---|---|---|---|---|---|---|---|"]
    completas = []
    for w, esperado in casos:
        codigo = cm.codificar(m, w)
        r = cm.comparar(mtu, codigo, cm.orden_simbolos(m), limite_mtu=LIMITE_MTU)
        partes.append(f"| `{w}` | `{cm.codificar_entrada(m, w)}` | código de w + ⟨M⟩ ({len(codigo)} símbolos) | "
                      f"{esperado} | {r.directo.resultado} | `{st.ver(r.directo.cinta_final())}` | "
                      f"{r.universal.resultado} | {r.universal.numero_pasos} |")
        completas.append(f"{w}: {codigo}")
    partes += ["", "<details><summary>Cadenas ⟨M, w⟩ completas</summary>", "", "```text", *completas, "```", "",
               "</details>"]
    return "\n".join(partes) + "\n"


if __name__ == "__main__":
    if "--archivos" in sys.argv:
        for ruta in escribir_archivos():
            print(ruta.relative_to(RAIZ))
    else:
        maquina_universal = cargar_mtu()
        for n in CASOS:
            print(f"## {n}\n\n{informe(n, maquina_universal)}")
