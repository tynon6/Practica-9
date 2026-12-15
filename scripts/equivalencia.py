"""Conversiones entre gramaticas y automatas de pila: archivos .jff y reportes en Markdown.

Uso, desde la raiz del repositorio:
    python scripts/equivalencia.py                 reporte de todos los ejercicios
    python scripts/equivalencia.py lista6-368      reporte de uno
    python scripts/equivalencia.py --archivos      vuelve a escribir los .jff derivados

Un nombre es un automata si existe automatas/practica7/<nombre>.jff y una gramatica si
existe gramaticas/practica7/<nombre>.txt. Las cadenas se leen de casos/practica7/<nombre>.txt.
"""

from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import automata_pila as ap_  # noqa: E402
import conversion_pila as cp  # noqa: E402
import gramatica_libre as gl  # noqa: E402
import simulacion_pila as sp  # noqa: E402
from comparacion import Modelo, comparar, reporte_md  # noqa: E402
from disposicion import aristas_en_renglones, posiciones_iniciales  # noqa: E402

AUTOMATAS = RAIZ / "automatas" / "practica7"
GRAMATICAS = RAIZ / "gramaticas" / "practica7"
CASOS = RAIZ / "casos" / "practica7"
BASES = ["clase-anbn", "lista6-368", "lista6-369", "extra-balanceadas",
         "lista6-377", "lista6-378", "lista6-379", "lista6-380"]


def chip(n: int) -> str:
    return f"{cp.color(n)[0]} {n}" if n else "⬜ 0"


def casos(nombre: str) -> list[tuple[str, bool]]:
    ruta = CASOS / f"{nombre}.txt"
    return ap_.leer_casos(ruta.read_text(encoding="utf-8"))[1] if ruta.exists() else []


def es_automata(nombre: str) -> bool:
    return (AUTOMATAS / f"{nombre}.jff").exists()


def preparar(nombre: str) -> dict:
    """Modelos de partida y resultados de las conversiones."""
    if es_automata(nombre):
        ap = ap_.leer_archivo(AUTOMATAS / f"{nombre}.jff")
        conv = cp.adp_a_gic(ap)
        nombres = cp.letras(conv.gramatica, set(ap.alfabeto_pila) | set(ap.estados))
        g = conv.gramatica.renombrar(nombres)
        g.nombre = f"{nombre}-gic"
        vuelta = cp.gic_a_adp(g)
        vuelta.automata.nombre = f"{nombre}-gic-adp"
        return {"tipo": "adp", "automata": ap, "conversion": conv, "nombres": nombres, "gramatica": g,
                "vuelta": vuelta, "modelos": [Modelo("ADP original", ap), Modelo("GIC obtenida", g),
                                              Modelo("ADP de la GIC", vuelta.automata, vuelta)]}
    g = gl.leer_archivo(GRAMATICAS / f"{nombre}.txt")
    conv = cp.gic_a_adp(g)
    conv.automata.nombre = f"{nombre}-adp"
    modelos = [Modelo("GIC", g), Modelo("ADP", conv.automata, conv)]
    if cp.es_fng(g):
        fng = cp.fng_a_adp(g)
        fng.automata.nombre = f"{nombre}-fng-adp"
        modelos.append(Modelo("ADP desde la FNG", fng.automata))
    return {"tipo": "gic", "gramatica": g, "conversion": conv, "modelos": modelos}


def posiciones(ap: ap_.AutomataPila) -> dict:
    aristas = aristas_en_renglones([(t.origen, t.etiqueta, t.destino) for t in ap.transiciones])
    pos = posiciones_iniciales(ap.estados, ap.inicial, aristas, 600, 300)
    return {q: (x * 1.5, y * 1.3) for q, (x, y) in pos.items()}


def escribir_archivos(nombre: str, automatas: Path = AUTOMATAS, gramaticas: Path = GRAMATICAS) -> list[Path]:
    datos = preparar(nombre)
    rutas = []

    def guardar(ruta: Path, texto: str):
        ruta.write_text(texto, encoding="utf-8")
        rutas.append(ruta)

    if datos["tipo"] == "adp":
        normal = cp.normalizar_jflap(datos["automata"])
        guardar(automatas / f"{nombre}-normalizado.jff", ap_.escribir_jff_texto(normal, posiciones(normal)))
        guardar(gramaticas / f"{nombre}-gic.jff", gl.escribir_jff_texto(datos["gramatica"]))
        vuelta = datos["vuelta"].automata
        guardar(automatas / f"{nombre}-gic-adp.jff", ap_.escribir_jff_texto(vuelta, posiciones(vuelta)))
    else:
        guardar(gramaticas / f"{nombre}.jff", gl.escribir_jff_texto(datos["gramatica"]))
        adp = datos["conversion"].automata
        guardar(automatas / f"{nombre}-adp.jff", ap_.escribir_jff_texto(adp, posiciones(adp)))
        if cp.es_fng(datos["gramatica"]):
            fng = cp.fng_a_adp(datos["gramatica"]).automata
            guardar(automatas / f"{nombre}-fng-adp.jff", ap_.escribir_jff_texto(fng, posiciones(fng)))
    return rutas


def tabla(encabezados: list[str], filas: list[list[str]]) -> str:
    lineas = ["| " + " | ".join(encabezados) + " |", "|" + "---|" * len(encabezados)]
    return "\n".join(lineas + ["| " + " | ".join(f) + " |" for f in filas])


def codigo(texto: str) -> str:
    return f"`{texto}`"


def recorrido(ap: ap_.AutomataPila, cadena: str, numeros: dict, descartar=None) -> str:
    r = sp.simular(ap, cadena, descartar=descartar)
    filas = [["", codigo(r.inicio.estado), codigo(r.inicio.pendiente(cadena)), codigo(r.inicio.texto_pila),
              "configuracion inicial"]]
    for m in r.camino:
        d, t = m.despues, m.transicion
        filas.append([chip(numeros[t]), codigo(d.estado), codigo(d.pendiente(cadena)), codigo(d.texto_pila),
                      f"{codigo(t.etiqueta)} · {sp.describir(t)}"])
    return (f"Recorrido de `{ap_.ver(cadena)}` en {ap.nombre}: **{sp.veredicto(r)}**\n\n"
            + tabla(["#", "Estado", "Entrada pendiente", "Pila (tope a la derecha)", "Transicion"], filas))


def derivacion(g: gl.Gramatica, cadena: str) -> str:
    a = gl.analizar(g, cadena)
    if not a.aceptada:
        return f"La gramatica no genera `{ap_.ver(cadena)}`."
    formas = a.derivacion()
    arbol = "\n".join(gl.dibujar_arbol(a.arbol))
    return (f"Derivacion por la izquierda de `{ap_.ver(cadena)}` ({len(formas) - 1} pasos):\n\n"
            f"```\n{gl.texto_derivacion(formas)}\n```\n\nArbol de derivacion:\n\n```\n{arbol}\n```")


def cadena_ejemplo(nombre: str) -> str:
    aceptadas = [w for w, e in casos(nombre) if e]
    return max(aceptadas[:4], key=len) if aceptadas else ""


def reporte_adp(nombre: str, datos: dict) -> str:
    ap, conv, g = datos["automata"], datos["conversion"], datos["gramatica"]
    prep = conv.preparado
    salida = [f"## {nombre}: ADP a GIC", "", ap.tupla(), "", "### Transiciones numeradas", ""]
    salida += [tabla(["#", "Transicion", "Notacion δ"],
                     [[chip(k), codigo(f"{t.origen} --{t.etiqueta}--> {t.destino}"), cp.describir_transicion(t)]
                      for k, t in enumerate(prep.transiciones, start=1)]), ""]
    salida += [f"- {n}" for n in conv.notas] + ([""] if conv.notas else [])
    salida += ["Producciones del simbolo inicial: " + ", ".join(codigo(str(p)) for p in conv.inicio), ""]
    quedan = set(conv.gramatica.producciones)
    salida += ["### Producciones que aporta cada transicion", ""]
    salida += [tabla(["#", "Transicion", "Producciones que aporta", "Quedan"],
                     [[chip(a.numero), codigo(a.transicion.etiqueta),
                       "<br>".join(codigo(str(p)) for p in a.producciones),
                       str(sum(p in quedan for p in a.producciones))] for a in conv.aportes]), ""]
    s = conv.simplificacion
    salida += ["### Simplificacion", ""]
    salida += [f"Gramatica completa: {len(conv.completa.producciones)} producciones. "
               f"No generan cadenas: {', '.join(s.no_generadoras) or 'ninguna'}. "
               f"Inalcanzables: {', '.join(s.inalcanzables) or 'ninguna'}. "
               f"Se eliminan {s.eliminadas} producciones y quedan {len(s.gramatica.producciones)}.", ""]
    salida += [tabla(["Variable", "Nombre corto"], [[codigo(v), codigo(c)] for v, c in datos["nombres"].items()]),
               ""]
    salida += [tabla(["#", "Produccion simplificada", "Con nombres cortos"],
                     [[chip(conv.numero_de(p)), codigo(str(p)), codigo(str(q))]
                      for p, q in zip(conv.gramatica.producciones, g.producciones)]), ""]
    salida += ["```", g.texto(), "```", ""]
    return "\n".join(salida)


def reporte_gic(nombre: str, datos: dict) -> str:
    g, conv = datos["gramatica"], datos["conversion"]
    salida = [f"## {nombre}: GIC a ADP", "", g.tupla(), "", "```", g.texto(), "```", ""]
    if conv.nombres:
        salida += ["Variables renombradas: " + ", ".join(f"{a} → {b}" for a, b in conv.nombres.items()), ""]
    salida += ["### Transiciones del automata", ""]
    salida += [tabla(["#", "Paso", "Origen", "Transicion"],
                     [[chip(p.numero), cp.TIPOS[p.tipo], codigo(p.origen),
                       codigo(f"{p.transicion.origen} --{p.transicion.etiqueta}--> {p.transicion.destino}")]
                      for p in conv.pasos]), ""]
    if cp.es_fng(g):
        fng = cp.fng_a_adp(g)
        salida += ["### ADP directo desde la FNG", "",
                   "Cada produccion A → aα lee a y cambia A por α en una sola transicion.", ""]
        salida += [tabla(["#", "Paso", "Origen", "Transicion"],
                         [[chip(p.numero), cp.TIPOS[p.tipo], codigo(p.origen),
                           codigo(f"{p.transicion.origen} --{p.transicion.etiqueta}--> {p.transicion.destino}")]
                          for p in fng.pasos]), ""]
    return "\n".join(salida)


def informe(nombre: str, cadenas: list[str] | None = None) -> str:
    datos = preparar(nombre)
    partes = [reporte_adp(nombre, datos) if datos["tipo"] == "adp" else reporte_gic(nombre, datos)]
    w = cadena_ejemplo(nombre) if not cadenas else cadenas[0]
    g = datos["gramatica"]
    partes.append("### Derivacion\n\n" + derivacion(g, w))
    if datos["tipo"] == "adp":
        ap = datos["automata"]
        partes.append("### Recorrido en el ADP original\n\n"
                      + recorrido(ap, w, {t: k for k, t in enumerate(datos["conversion"].preparado.transiciones, 1)}))
        vuelta = datos["vuelta"]
    else:
        vuelta = datos["conversion"]
    numeros = {p.transicion: p.numero for p in vuelta.pasos}
    titulo = "### Recorrido en el ADP de la GIC" if datos["tipo"] == "adp" else "### Recorrido en el ADP"
    partes.append(titulo + "\n\n" + recorrido(vuelta.automata, w, numeros, cp.poda(vuelta, w)))
    lista = cadenas or [c for c, _ in casos(nombre)]
    if lista:
        filas = comparar(datos["modelos"], lista)
        esperado = dict(casos(nombre))
        jflap = [("acepta" if esperado[f.cadena] else "rechaza") for f in filas if f.cadena in esperado]
        partes.append("### Comparacion de resultados\n\n" + reporte_md(datos["modelos"], filas))
        if len(jflap) == len(filas):
            coinciden = sum(j == f.resultados[0] for j, f in zip(jflap, filas))
            partes.append(f"Coincidencias con la lista de JFLAP: {coinciden} de {len(filas)}.")
    return "\n\n".join(partes) + "\n"


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    if argumentos == ["--archivos"]:
        for base in BASES:
            for ruta in escribir_archivos(base):
                print(ruta.relative_to(RAIZ))
    elif argumentos:
        print(informe(argumentos[0], [("" if c == "λ" else c) for c in argumentos[1:]] or None))
    else:
        for base in BASES:
            print(informe(base))
