"""Maquinas de Turing de la Practica 8: archivos .jff, listas de casos y reportes en Markdown.

Uso, desde la raiz del repositorio:
    python scripts/maquinas_turing.py                  reporte de todas las maquinas
    python scripts/maquinas_turing.py lista7-393       reporte de una
    python scripts/maquinas_turing.py --archivos       vuelve a escribir los .jff y las listas de casos

La definicion de cada maquina esta en automatas/practica8/<nombre>.txt.
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import simulacion_turing as st  # noqa: E402
import turing as tu  # noqa: E402
import universal as un  # noqa: E402
from disposicion import aristas_en_renglones, posiciones_iniciales  # noqa: E402

MAQUINAS = RAIZ / "automatas" / "practica8"
CASOS = RAIZ / "casos" / "practica8"

# tipo, entradas de prueba, limite de pasos, cadenas para las descripciones instantaneas
INFO = {
    "lista7-393": ("reconoce", "λ 01 10 0011 0110 101010 0 1 00 011 1110", 1000, ["0110", "011"]),
    "lista7-394": ("reconoce", "1 011 101 110 01101 λ 0 01 11 0011", 1000, ["011", "01"]),
    "lista7-395": ("reconoce", "λ abc aabbcc aaabbbccc aaaabbbbcccc a ab abcc aabbc acb abcabc", 1000,
                   ["aabbcc", "aabbc"]),
    "lista7-396": ("calcula", "λ 0 1 101 1111 11100", 1000, ["101"]),
    "lista7-397": ("calcula", "λ 1 10 101 1101 11111", 1000, ["101"]),
    "lista7-398": ("calcula", "λ 0 1 01 110 1011", 1000, ["01"]),
    "lista7-399": ("calcula", "λ 1 11 111 11111 1111111111", 1000, ["111"]),
    "lista7-400": ("calcula", "λ a ab abb baab abbab", 1000, ["ab"]),
    "lista7-401": ("calcula", "1 11 111 1111 11111 1111111", 1000, ["1111"]),
    "lista7-402": ("genera", "λ", 900, []),
    "lista7-403": ("genera", "λ", 250, []),
    "lista7-404": ("calcula", "λ 0 1 11 1101 10111 0110", 1000, ["1101"]),
    "lista7-405": ("calcula", "+ 1+ +1 11+111 111+11 11 1+1+1", 1000, ["11+1", "11"]),
    "lista7-406": ("reconoce", "λ () (()) ()() ()((())) ( ) )( (() ())()", 1000, ["(())", "())"]),
    "lista7-407": ("calcula", "* 1* 11*111 111*11 11*11 λ 11 1*1*1", 1000, ["11*11", "1*1*1"]),
    "lista7-408": ("reconoce", "b aba aabaa aaabaaa aaaabaaaa λ a ab aab abaa abab bb", 1000, ["aabaa", "abaa"]),
}

DETIENE = {
    "reconoce": "Se detiene con toda entrada: cada vuelta marca al menos un simbolo y la cinta tiene "
                "una cantidad finita de ellos, asi que el numero de vueltas esta acotado. El lenguaje es recursivo.",
    "calcula": "Se detiene con toda entrada: cada recorrido procesa un simbolo de la entrada o un digito "
               "y el numero de recorridos esta acotado por la longitud de la entrada.",
    "genera": "No se detiene con ninguna entrada: produce cadenas sin fin. El resultado en el simulador es "
              "inconcluso al llegar al limite de pasos.",
}


def entradas(nombre: str) -> list[str]:
    return [("" if w == "λ" else w) for w in INFO[nombre][1].split()]


def cargar(nombre: str) -> tu.MaquinaTuring:
    return tu.leer_archivo(MAQUINAS / f"{nombre}.txt")


def posiciones(m: tu.MaquinaTuring) -> dict:
    aristas = aristas_en_renglones([(t.estado, t.etiqueta, t.destino) for t in m.transiciones])
    pos = posiciones_iniciales(m.estados, m.inicial, aristas, 700, 320)
    return {q: (x * 1.6, y * 1.4) for q, (x, y) in pos.items()}


def texto_casos(nombre: str) -> str:
    m = cargar(nombre)
    tipo, _, limite, _ = INFO[nombre]
    lineas = [f"# {nombre} · {tipo} · limite: {limite}",
              "# entrada (λ = vacia), resultado esperado en JFLAP y contenido final de la cinta"
              + (f" {m.cintas}" if m.cintas > 1 else "")]
    for w, f in zip(entradas(nombre), st.reporte(m, entradas(nombre), limite)):
        cinta = st.ver(f.cinta) if tipo != "reconoce" else "-"
        lineas.append(f"{st.ver(w):<14}{f.resultado:<12}{cinta}")
    return "\n".join(lineas) + "\n"


def escribir_archivos(nombre: str, carpeta_jff: Path = MAQUINAS, carpeta_casos: Path = CASOS) -> list[Path]:
    m = cargar(nombre)
    rutas = [carpeta_jff / f"{nombre}.jff", carpeta_casos / f"{nombre}.txt"]
    rutas[0].write_text(tu.escribir_jff_texto(m, posiciones(m)), encoding="utf-8")
    rutas[1].write_text(texto_casos(nombre), encoding="utf-8")
    return rutas


def tabla_delta(m: tu.MaquinaTuring) -> str:
    """Una fila por estado y una columna por simbolo de cinta (por combinacion leida si hay varias cintas)."""
    if m.cintas == 1:
        columnas = [(s,) for s in m.cinta]
    else:
        columnas = list(dict.fromkeys(t.lee for t in m.transiciones))
    encabezado = ["δ"] + [" ".join(c) for c in columnas]
    filas = []
    for q in m.estados:
        celdas = []
        for c in columnas:
            t = m.delta(q, c)
            celdas.append(f"({t.destino}, {' '.join(t.escribe)}, {' '.join(t.mueve)})" if t else "—")
        marca = ("→" if q == m.inicial else "") + ("*" if q in m.aceptacion else "")
        filas.append([f"{marca}{q}"] + celdas)
    lineas = ["| " + " | ".join(f"`{h}`" if i else h for i, h in enumerate(encabezado)) + " |",
              "|" + "---|" * len(encabezado)]
    return "\n".join(lineas + ["| " + " | ".join(f) + " |" for f in filas])


def descripciones(m: tu.MaquinaTuring, w: str, limite: int, maximo: int = 60) -> str:
    r = st.simular(m, w, limite)
    ids = r.descripciones()
    numeradas = [f"{k:>3}  {d}" for k, d in enumerate(ids)]
    if len(numeradas) > maximo:
        numeradas = numeradas[:40] + [f"     ... ({len(numeradas) - 55} descripciones omitidas)"] + numeradas[-15:]
    detalle = {"acepta": "se detiene en un estado de aceptacion: **acepta**",
               "rechaza": "se detiene en un estado que no es de aceptacion: **rechaza**",
               "inconcluso": f"no se detiene en {limite} pasos: **inconcluso**"}[r.resultado]
    salida = f" y deja `{st.ver(r.cinta_final(m.cintas - 1))}`" if r.resultado == "acepta" and INFO[m.nombre][0] == "calcula" else ""
    return (f"Entrada `{st.ver(w)}`: {r.numero_pasos} pasos; {detalle}{salida}.\n\n```\n"
            + "\n".join(numeradas) + "\n```")


def informe(nombre: str) -> str:
    m = cargar(nombre)
    tipo, _, limite, trazas = INFO[nombre]
    partes = [f"## {nombre}", m.tupla(), "### Funcion de transicion", tabla_delta(m),
              "### Pruebas", st.reporte_md(m, st.reporte(m, entradas(nombre), limite), limite)]
    if trazas:
        partes.append("### Descripciones instantaneas")
        partes += [descripciones(m, w, limite) for w in trazas]
    else:
        r = st.simular(m, "", limite)
        partes += ["### Cinta despues de " + str(limite) + " pasos",
                   f"```\n{r.cinta_final()}\n```",
                   "Primeras descripciones instantaneas:\n\n```\n"
                   + "\n".join(f"{k:>3}  {d}" for k, d in enumerate(r.descripciones()[:25])) + "\n```"]
    partes += ["### Detencion", DETIENE[tipo]]
    return "\n\n".join(partes) + "\n"


def informe_mtu(nombre: str, w: str) -> str:
    m = cargar(nombre)
    cod = un.codificar(m)
    r = un.ejecutar(cod.con_entrada(w), cod.simbolos[m.blanco])
    directa = st.simular(m, w)
    estados = ", ".join(f"{q} = q{i}" for q, i in cod.estados.items())
    simbolos = ", ".join(f"{s} = X{j}" for s, j in cod.simbolos.items())
    return (f"Maquina {nombre} con entrada `{st.ver(w)}`\n\n- Estados: {estados}\n- Simbolos: {simbolos}\n"
            f"- Codigo de M ({len(cod.codigo)} simbolos): `{cod.codigo}`\n- Entrada codificada: "
            f"`{cod.entrada(w) or 'λ'}`\n- MTU: {r.resultado} en {len(r.pasos) - 1} pasos simulados, "
            f"{r.revisadas} celdas revisadas en la cinta 1, cinta final "
            f"`{st.ver(r.cinta_final(cod, cod.simbolos[m.blanco]))}`\n"
            f"- Simulacion directa: {directa.resultado} en {directa.numero_pasos} pasos, cinta final "
            f"`{st.ver(directa.cinta_final())}`\n")


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    if argumentos == ["--archivos"]:
        for nombre in INFO:
            for ruta in escribir_archivos(nombre):
                print(ruta.relative_to(RAIZ))
    elif argumentos:
        print(informe(argumentos[0]))
    else:
        for nombre in INFO:
            print(informe(nombre))
