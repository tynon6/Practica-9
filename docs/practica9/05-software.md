# Ejercicio 3. Máquina universal en el software interactivo

Se agregó la sección **Universal** a la barra lateral y tres módulos sin dependencia de Flet:

| Archivo | Contenido |
|---|---|
| [`src/codificacion_mtu.py`](../../src/codificacion_mtu.py) | Codificar M y w con el esquema del Ejercicio 2, decodificar ⟨M, w⟩ con mensajes de error que indican la posición, comparar la ejecución directa con la de la MTU y leer el archivo de casos. |
| [`src/jflap_bloques.py`](../../src/jflap_bloques.py) | Importar máquinas de JFLAP con bloques y caracteres especiales (`~`, `!x`, `□`, transiciones que solo leen, movimiento S) y convertirlas en una `MaquinaTuring` normal. |
| [`src/afd_codigo.py`](../../src/afd_codigo.py) | Decisor del reactivo 461 (Ejercicio 1). |
| [`src/simulacion_turing.py`](../../src/simulacion_turing.py) | Se agregó `historial=False` a `simular` para corridas largas: guarda solo la primera y la última configuración. |
| [`scripts/codificaciones.py`](../../scripts/codificaciones.py) | Genera los `.jff` de las tres máquinas, `casos/practica9/codificaciones.txt` y las tablas de [04-simulaciones.md](04-simulaciones.md). |

## 3.1 Entrada ⟨M, w⟩ y reconstrucción de M

1. Elige un caso en **Caso de prueba** (los 18 del archivo de codificaciones) o escribe tu propia cadena
   en el campo **⟨M, w⟩**. Los espacios y saltos de línea se ignoran.
2. Opcional: en **Nombres de Γ** escribe los símbolos en el orden de sus códigos, empezando por el
   blanco (`B, a, b`). Si lo dejas vacío se usan `B, s2, s3, …`.
3. Pulsa **Decodificar**. El software muestra la tupla de M, la entrada w, el diagrama de transiciones
   y la tabla δ (una fila por estado y una columna por símbolo de cinta).

Si la cadena no es una codificación válida, se rechaza con un mensaje que dice qué falla y en qué
posición, y debajo se muestra el fragmento de la cadena con `^` bajo el carácter del error. Se revisa:

| Error | Ejemplo de mensaje |
|---|---|
| Cadena vacía | `la cadena esta vacia; se espera w, despues las transiciones D... y al final F.` |
| Carácter fuera de {0, 1, D, F} | `Posicion 5: el caracter 'x' no pertenece al alfabeto de la codificacion` |
| Falta F o hay más de una | `debe haber exactamente una F, que separa las transiciones de los estados finales.` |
| Transición después de F | `hay una transicion D despues de F; los estados finales van al final.` |
| Transición con más o menos de 5 campos | `Posicion 21: la transicion D10111010111 tiene 4 campos; debe tener 5 (...)` |
| Movimiento que no es L = 1 ni R = 11 | `el movimiento 111 no existe; L = 1 y R = 11.` |
| `0` repetido o campo vacío | `en la entrada w hay un 0 de mas o falta un numero en unario.` |
| Blanco dentro de w | `el simbolo 1 de w es el blanco (codigo 1); w solo puede usar Σ.` |
| Dos transiciones para el mismo estado y símbolo | `hay dos transiciones para δ(q0, B); la maquina debe ser determinista.` |
| Menos nombres de Γ que símbolos usados | `la codificacion usa 4 simbolos de cinta y solo se dieron 2 nombres para Γ.` |

## 3.2 Ejecución en la MTU importada

La lista **MTU** muestra los `.jff` con bloques de `automatas/`; por omisión se carga
`automatas/practica9/mtu-yazdankhah.jff`. Al cargarla se indica cuántos estados y transiciones quedaron
después de aplanar los bloques (169 estados y 1711 transiciones, contando los comodines expandidos y
los estados auxiliares que reemplazan al movimiento S).

- **Ejecutar M directamente y en la MTU** corre M con el simulador de la Práctica 8 (con su límite de
  pasos) y la MTU con la cadena ⟨M, w⟩ (con su propio límite). La tabla muestra para las dos el
  resultado, el número de pasos y la cinta final, y debajo si los resultados coinciden. Si alguna llega
  a su límite, el resultado es *inconcluso*. Las descripciones instantáneas de M quedan en la sección
  plegable de abajo.
- **Paso a paso de la MTU**: **Reiniciar** pone la cadena en la cinta; **+1**, **+10**, **+100**,
  **+1000** y **+10000** avanzan esa cantidad de pasos y **Hasta detenerse** corre hasta que la MTU se
  detiene o llega al límite. En cada momento se muestran el número de paso, el estado actual (con el
  nombre del bloque, por ejemplo `find_state/q1`), la posición de la cabeza, la operación, una ventana de
  la cinta alrededor de la cabeza, la cinta completa con `^` bajo la cabeza y los últimos pasos.

La MTU seleccionada es de una cinta, así que se muestra una sola cinta. El lector de bloques acepta
cualquier máquina de una cinta de JFLAP; si una MTU necesitara varias cintas se tendría que cargar con
la sección **Turing**, que ya maneja varias cintas.

## 3.3 Pruebas automatizadas

[`tests/test_universal_codificacion.py`](../../tests/test_universal_codificacion.py):

- los 18 casos: la decodificación reconstruye exactamente la máquina original (estados, Γ, inicial,
  finales y transiciones) y la entrada, y volver a codificar da la misma cadena;
- los 18 casos: el resultado de la MTU, el de la simulación directa y el esperado son iguales;
- el archivo de codificaciones y los `.jff` de las tres máquinas están al día con sus definiciones;
- 11 codificaciones mal formadas (una por tipo de error) se rechazan con el mensaje correcto, y la
  posición informada es la del error;
- el ejemplo del enunciado de la MTU termina con `A`;
- la importación de bloques: comodines, transiciones que solo leen, bloques sin definición;
- `simular(..., historial=False)` da el mismo resultado, pasos y cinta que la simulación completa.

[`tests/test_afd_codigo.py`](../../tests/test_afd_codigo.py) prueba el decisor del reactivo 461.

GitHub Actions ejecuta todas las pruebas con Python 3.11, 3.12 y 3.13
([`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml)). En local:

```bash
pytest -q tests/test_universal_codificacion.py tests/test_afd_codigo.py
```

## Capturas del software en funcionamiento

| Captura | Qué muestra |
|---|---|
| ![](../../evidencias/practica9/sw-01-decodificada.png) | `sw-01-decodificada.png`: caso *palíndromos, abba*. La cadena ⟨M, w⟩, la tupla reconstruida, el diagrama y la tabla δ. |
| ![](../../evidencias/practica9/sw-02-mtu-paso100.png) | `sw-02-mtu-paso100.png`: la MTU en el paso 100, dentro del módulo `init`, con la ventana de la cinta, la cinta completa y los últimos pasos. |
| ![](../../evidencias/practica9/sw-03-mtu-final.png) | `sw-03-mtu-final.png`: la MTU se detiene en el paso 120 389 en el bloque `accept`, con `A` al final de la cinta. |
| ![](../../evidencias/practica9/sw-04-comparacion.png) | `sw-04-comparacion.png`: M acepta `abba` en 15 pasos y la MTU también acepta; los resultados coinciden. |
| ![](../../evidencias/practica9/sw-05-suma.png) | `sw-05-suma.png`: suma binaria `11+1`; la simulación directa deja `100` en la cinta y la MTU acepta en 390 603 pasos. |
| ![](../../evidencias/practica9/sw-06-error.png) | `sw-06-error.png`: una transición con 4 campos se rechaza indicando la posición 21. |
