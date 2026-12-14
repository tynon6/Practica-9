# Puntaje adicional. Máquina de Turing universal

El software puede **codificar** una máquina de una cinta como una cadena de ceros y unos y ejecutarla
con una **máquina universal (MTU)** que solo recibe ese código y la entrada codificada. El código está
en [`src/universal.py`](../../src/universal.py) y la interfaz en la sección **Turing → Máquina de
Turing universal**.

## Codificación

Se sigue Hopcroft, Motwani y Ullman (2007, sección 9.1.2), extendida a cualquier alfabeto de cinta:

| Elemento | Número |
|---|---|
| Estados | q₁ es el inicial y q₂ el de aceptación; los demás, q₃, q₄, … en el orden de la definición. Si hay varios estados de aceptación sin transiciones de salida, todos se vuelven q₂ |
| Símbolos | X₁, X₂, …: primero los de Σ, después los demás de Γ y al final el blanco. Con Σ = {0, 1} queda X₁ = 0, X₂ = 1, X₃ = B, exactamente como en el libro |
| Movimientos | D₁ = L, D₂ = R |

La transición δ(qᵢ, Xⱼ) = (qₖ, Xₗ, Dₘ) se escribe como **0ⁱ 1 0ʲ 1 0ᵏ 1 0ˡ 1 0ᵐ**. Las transiciones
se separan con **11**, y la entrada va después de **111**, con cada símbolo Xⱼ escrito como 0ʲ y los
símbolos separados por 1. Como ninguna parte tiene dos unos seguidos, el código se puede leer sin
ambigüedad.

### Ejemplo: la máquina del reactivo 404

Numeración: q0 = q₁, q2 = q₂ (aceptación), q1 = q₃; 0 = X₁, 1 = X₂, B = X₃.

| Transición | i, j, k, l, m | Código |
|---|---|---|
| `q0, 0 > q0, 0, R` | 1, 1, 1, 1, 2 | `0101010100` |
| `q0, 1 > q1, 0, R` | 1, 2, 3, 1, 2 | `0100100010100` |
| `q0, B > q2, B, R` | 1, 3, 2, 3, 2 | `010001001000100` |
| `q1, 0 > q1, 0, R` | 3, 1, 3, 1, 2 | `00010100010100` |
| `q1, 1 > q0, 1, R` | 3, 2, 1, 2, 2 | `00010010100100` |
| `q1, B > q2, B, R` | 3, 3, 2, 3, 2 | `00010001001000100` |

Código completo de M (93 símbolos), seguido de `111` y de la entrada `1101` = X₂X₂X₁X₂ =
`00 1 00 1 0 1 00`:

```
010101010011010010001010011010001001000100110001010001010011000100101001001100010001001000100 111 0010010100
```

## Funcionamiento de la MTU

La MTU sigue el esquema de tres cintas del libro (sección 9.2.3):

| Cinta | Contenido |
|---|---|
| 1 | El código de M; no se modifica |
| 2 | La cinta simulada de M, en código: cada celda es 0ʲ y las celdas se separan con 1 |
| 3 | El estado actual qᵢ, escrito como 0ⁱ |

En cada paso:

1. Se lee el estado 0ⁱ de la cinta 3 y el símbolo 0ʲ que está bajo la cabeza de la cinta 2.
2. Se recorre la cinta 1, transición por transición, hasta encontrar una que empiece con
   **0ⁱ 1 0ʲ 1**.
3. Si no hay ninguna, M se detiene: la MTU acepta si i = 2 y rechaza si no.
4. Si la hay, se escribe 0ˡ en la celda de la cinta 2, se mueve la cabeza según Dₘ (agregando una
   celda en blanco si llega a un extremo) y la cinta 3 pasa a 0ᵏ.

La MTU no usa los nombres de los estados ni de los símbolos: trabaja solo con ceros y unos. Los nombres
originales se usan únicamente para mostrar la cinta final. La MTU también puede ejecutar un código
pegado a mano, sin máquina cargada. En ese caso muestra la cinta con los nombres X₁, X₂, …

En el software, la MTU es un programa que sigue este algoritmo sobre las tres cintas codificadas; no
es una tabla de transiciones de una máquina de Turing. Además del resultado, informa cuántas celdas de
la cinta 1 tuvo que revisar en total. Ese número muestra el costo de buscar en el código en cada
paso: aunque M da 5 pasos con `1101`, la MTU revisa 284 celdas.

Recorrido de `1101` en la máquina 404:

| Paso | Cinta 3 (estado) | Cinta 2 (cinta simulada) | Celda bajo la cabeza | Celdas revisadas en la cinta 1 (acumulado) |
|---|---|---|---|---|
| 0 | `0` (q₁) | `0010010100` | 0 | 0 |
| 1 | `000` (q₃) | `010010100` | 1 | 17 |
| 2 | `0` (q₁) | `010010100` | 2 | 84 |
| 3 | `0` (q₁) | `010010100` | 3 | 88 |
| 4 | `000` (q₃) | `010010101000` | 4 | 105 |
| 5 | `00` (q₂) | `0100101010001000` | 5 | 189 |

En el paso 5, M ya está en q₂ y no tiene transiciones: la MTU revisa el código completo sin encontrar
ninguna que empiece con `00 1 000 1`, llega a 284 celdas y **acepta**. La cinta 2 decodificada es
`0100`, igual que en la simulación directa.

## Ejemplos

| Máquina | Entrada | MTU | Simulación directa | Celdas revisadas en la cinta 1 |
|---|---|---|---|---|
| 404 (cambia los unos de posición impar) | `1101` | acepta en 5 pasos, cinta `0100` | acepta en 5 pasos, cinta `0100` | 284 |
| 405 (suma unaria) | `11+1` | acepta en 10 pasos, cinta `111` | acepta en 10 pasos, cinta `111` | 687 |
| 393 (tantos 0 como 1) | `01` | acepta en 7 pasos, cinta `XY` | acepta en 7 pasos, cinta `XY` | 1 326 |

La prueba `test_universal_coincide_con_la_simulacion_directa` ejecuta todas las máquinas de una cinta
del Ejercicio 1 con todas sus entradas de prueba. En cada caso verifica que la MTU dé el mismo
resultado, el mismo número de pasos y la misma cinta final que la simulación directa. Para las
generadoras, en las dos el resultado es inconcluso.

## Uso en el software

1. Cargar una máquina de una cinta y escribir una entrada.
2. Abrir **Máquina de Turing universal** y pulsar **Codificar la máquina con la entrada**. Aparecen la
   numeración de estados, símbolos y movimientos, y el código completo M111w en el cuadro de texto.
3. Pulsar **Ejecutar en la MTU**. La tabla muestra:
   - el resultado y los pasos simulados;
   - las celdas revisadas en la cinta 1;
   - el contenido final de las cintas 2 y 3;
   - la cinta decodificada y la comparación con la simulación directa.
4. También se puede pegar cualquier código M111w en el cuadro y ejecutarlo sin cargar ninguna máquina.

![MTU en el software con la máquina 404](../../evidencias/practica8/sw-08-404-mtu.png)
