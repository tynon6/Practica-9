# Ejercicio 1. Máquinas de Turing de una cinta en JFLAP (Lista 7, reactivos 393 a 406)

## Convenciones

Se sigue la notación de Hopcroft, Motwani y Ullman (2007, cap. 8):

- La máquina es **M = (Q, Σ, Γ, δ, q₀, B, F)**, con el blanco **B** ∈ Γ y B ∉ Σ.
- La cabeza empieza sobre el primer símbolo de la entrada. Con la entrada vacía, empieza sobre un
  blanco.
- La máquina se **detiene** cuando no hay transición para el estado y el símbolo leído:
  - si se detiene en un estado de F, **acepta**;
  - si se detiene en otro estado, **rechaza**.

  Ningún estado de aceptación tiene transiciones de salida, así que JFLAP y este criterio coinciden.
- Las **tablas δ** tienen una fila por estado y una columna por símbolo de cinta:
  - cada celda es (estado siguiente, símbolo escrito, movimiento);
  - «—» indica que no hay transición;
  - → marca el estado inicial y * los de aceptación.
- Las **descripciones instantáneas** se escriben como X₁⋯Xᵢ₋₁ q Xᵢ⋯Xₙ:
  - q está justo antes del símbolo que lee la cabeza;
  - se separa con espacios para que no se confunda con los símbolos;
  - los blancos de los extremos no se escriben, salvo el que está bajo la cabeza.
- Las máquinas que **calculan una función** dejan el resultado en la cinta y se detienen en un estado
  de aceptación. La columna *Cinta final* es el contenido entre el primer y el último símbolo que no
  es blanco.

### Movimiento S

Ninguna máquina de una cinta usa el movimiento **S** de JFLAP, que deja la cabeza en su lugar. Si se
necesitara, se obtiene el mismo efecto con L y R: una transición `a ; b, S` hacia p se cambia por:

1. `a ; b, R` hacia un estado auxiliar p′;
2. desde p′, para cada símbolo x de Γ, `x ; x, L` hacia p.

La cabeza va a la derecha y regresa sin modificar la cinta. Al importar un `.jff` con movimientos S,
el software hace este cambio automáticamente (`sin_quedarse`). Las máquinas multicinta sí usan S; se
documentan en el [Ejercicio 1b](02-maquinas-multicinta.md).

## Procedimiento en JFLAP 7.1

1. **Turing Machine** en el menú principal. Crear los estados, marcar el inicial y los de aceptación,
   y en cada transición escribir el símbolo leído, el escrito y el movimiento. Una celda vacía es el
   blanco □.

   Los archivos `.jff` de `automatas/practica8/` se pueden abrir directamente: tienen las mismas
   transiciones de las tablas de este documento, con B guardado como □.
2. **Input → Multiple Run**:
   - capturar las entradas de `casos/practica8/lista7-<n>.txt` (una fila vacía es λ);
   - en las máquinas que calculan, activar **View → Transducer mode** o ver la columna de salida para
     comparar la cinta final.
3. **Input → Step** con la cadena aceptada y la rechazada de cada máquina. Capturar la sucesión de
   configuraciones; deben coincidir con las descripciones instantáneas de este documento.
4. Las máquinas generadoras (402 y 403) no se detienen. En JFLAP se usa *Step* varias veces hasta que
   la cinta muestre las primeras cinco cadenas.

Los reportes de este documento los genera
[`scripts/maquinas_turing.py`](../../scripts/maquinas_turing.py) con el mismo simulador que usa el
software:

```bash
python scripts/maquinas_turing.py lista7-393
```

## Resumen

| Reactivo | Tipo | Estados | Transiciones | ¿Se detiene siempre? |
|---|---|---|---|---|
| 393 | Reconoce: tantos 0 como 1 | 5 | 18 | Sí: lenguaje recursivo |
| 394 | Reconoce: n ceros y n + 1 unos | 7 | 26 | Sí: lenguaje recursivo |
| 395 | Reconoce: aⁿbⁿcⁿ | 6 | 17 | Sí: lenguaje recursivo |
| 396 | Calcula n + 100₂ | 6 | 15 | Sí |
| 397 | Calcula n + 11₂ | 8 | 21 | Sí |
| 398 | Calcula w w′ | 7 | 32 | Sí |
| 399 | Unario a binario | 12 | 27 | Sí |
| 400 | Calcula wᴿ | 10 | 35 | Sí |
| 401 | Calcula n mod 3 | 5 | 7 | Sí |
| 402 | Genera a²ⁱ, i ≥ 1 | 14 | 27 | No: genera sin fin |
| 403 | Genera {0,1}* en orden | 15 | 48 | No: genera sin fin |
| 404 | Máquina dada (análisis) | 3 | 6 | Sí |
| 405 | Suma unaria | 5 | 7 | Sí |
| 406 | Reconoce paréntesis balanceados | 4 | 8 | Sí: lenguaje recursivo |

Las máquinas que reconocen un lenguaje y se detienen con toda entrada son **decisores**: sus
lenguajes no solo son recursivamente enumerables, son **recursivos**.

---

## 393. Misma cantidad de 0 y de 1

> Diseñe una Máquina de Turing que detecte los números binarios con la misma cantidad de 0's que de 1's.

Archivos: [`lista7-393.jff`](../../automatas/practica8/lista7-393.jff) ·
[`lista7-393.txt`](../../automatas/practica8/lista7-393.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-393.txt)

### Idea del procedimiento

Se emparejan los ceros y los unos de uno en uno, marcando cada 0 con X y cada 1 con Y:

1. En **q0** se busca de izquierda a derecha el primer símbolo sin marcar, saltando X y Y.
   - Si es 0, se marca con X y se pasa a **q1**, que busca a la derecha un 1 sin marcar.
   - Si es 1, se marca con Y y se pasa a **q2**, que busca un 0.
2. Al encontrar la pareja, se marca y **q3** regresa al inicio de la cinta.
3. Si q0 ya no encuentra símbolos sin marcar (llega al blanco), todos tienen pareja y pasa a **q4**,
   que acepta.
4. Si q1 o q2 llegan al blanco sin encontrar pareja, la máquina se detiene sin aceptar.

La cadena vacía tiene cero ceros y cero unos, así que se acepta.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3, q4}, Σ = {0, 1}, Γ = {0, 1, X, Y, B}, F = {q4}

### Función de transición

| δ | `0` | `1` | `X` | `Y` | `B` |
|---|---|---|---|---|---|
| →q0 | (q1, X, R) | (q2, Y, R) | (q0, X, R) | (q0, Y, R) | (q4, B, R) |
| q1 | (q1, 0, R) | (q3, Y, L) | (q1, X, R) | (q1, Y, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | (q2, Y, R) | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q3, Y, L) | (q0, B, R) |
| *q4 | — | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 1 | `λ` |
| `01` | acepta | 7 | `XY` |
| `10` | acepta | 7 | `YX` |
| `0011` | acepta | 19 | `XXYY` |
| `0110` | acepta | 17 | `XYYX` |
| `101010` | acepta | 31 | `YXYXYX` |
| `0` | rechaza | 1 | `X` |
| `1` | rechaza | 1 | `Y` |
| `00` | rechaza | 2 | `X0` |
| `011` | rechaza | 7 | `XYY` |
| `1110` | rechaza | 12 | `YY1X` |

11 entradas: 6 aceptadas, 5 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `0110`: 17 pasos; se detiene en un estado de aceptación: **acepta**.

```
  0  q0 0110
  1  X q1 110
  2  q3 XY10
  3  q3 BXY10
  4  q0 XY10
  5  X q0 Y10
  6  XY q0 10
  7  XYY q2 0
  8  XY q3 YX
  9  X q3 YYX
 10  q3 XYYX
 11  q3 BXYYX
 12  q0 XYYX
 13  X q0 YYX
 14  XY q0 YX
 15  XYY q0 X
 16  XYYX q0 B
 17  XYYXB q4 B
```

Entrada `011`: 7 pasos; se detiene en un estado que no es de aceptación: **rechaza**.

```
  0  q0 011
  1  X q1 11
  2  q3 XY1
  3  q3 BXY1
  4  q0 XY1
  5  X q0 Y1
  6  XY q0 1
  7  XYY q2 B
```

### Detención

Se detiene con toda entrada: cada vuelta marca al menos un símbolo y la cinta tiene una cantidad finita de ellos, así que el número de vueltas está acotado. El lenguaje es recursivo.

---

## 394. n ceros y n + 1 unos

> Diseñe una Máquina de Turing que detecte los números binarios con n 0's y n + 1 1's, para algún número natural n.

Archivos: [`lista7-394.jff`](../../automatas/practica8/lista7-394.jff) ·
[`lista7-394.txt`](../../automatas/practica8/lista7-394.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-394.txt)

### Idea del procedimiento

Primero se aparta un 1 y luego se usa el procedimiento del 393:

1. En **p0** se busca el primer 1 y se marca con **Z**, el 1 «de sobra». Si no hay ningún 1, se
   rechaza.
2. **p1** regresa al inicio.
3. Desde **q0**, el emparejamiento es el del 393, saltando también Z.
4. Se acepta si al final todos los símbolos quedaron marcados: hubo exactamente un 1 más que ceros.

M = (Q, Σ, Γ, δ, p0, B, F) con Q = {p0, p1, q0, q1, q2, q3, q4}, Σ = {0, 1}, Γ = {0, 1, X, Y, Z, B}, F = {q4}

### Función de transición

| δ | `0` | `1` | `X` | `Y` | `Z` | `B` |
|---|---|---|---|---|---|---|
| →p0 | (p0, 0, R) | (p1, Z, L) | — | — | — | — |
| p1 | (p1, 0, L) | — | — | — | — | (q0, B, R) |
| q0 | (q1, X, R) | (q2, Y, R) | (q0, X, R) | (q0, Y, R) | (q0, Z, R) | (q4, B, R) |
| q1 | (q1, 0, R) | (q3, Y, L) | (q1, X, R) | (q1, Y, R) | (q1, Z, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | (q2, Y, R) | (q2, Z, R) | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q3, Y, L) | (q3, Z, L) | (q0, B, R) |
| *q4 | — | — | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `1` | acepta | 4 | `Z` |
| `011` | acepta | 14 | `XZY` |
| `101` | acepta | 12 | `ZXY` |
| `110` | acepta | 12 | `ZYX` |
| `01101` | acepta | 26 | `XZYXY` |
| `λ` | rechaza | 0 | `λ` |
| `0` | rechaza | 1 | `0` |
| `01` | rechaza | 6 | `XZ` |
| `11` | rechaza | 4 | `ZY` |
| `0011` | rechaza | 18 | `XXZY` |

10 entradas: 5 aceptadas, 5 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `011`: 14 pasos; se detiene en un estado de aceptación: **acepta**.

```
  0  p0 011
  1  0 p0 11
  2  p1 0Z1
  3  p1 B0Z1
  4  q0 0Z1
  5  X q1 Z1
  6  XZ q1 1
  7  X q3 ZY
  8  q3 XZY
  9  q3 BXZY
 10  q0 XZY
 11  X q0 ZY
 12  XZ q0 Y
 13  XZY q0 B
 14  XZYB q4 B
```

Entrada `01`: 6 pasos; se detiene en un estado que no es de aceptación: **rechaza**.

```
  0  p0 01
  1  0 p0 1
  2  p1 0Z
  3  p1 B0Z
  4  q0 0Z
  5  X q1 Z
  6  XZ q1 B
```

### Detención

Se detiene con toda entrada: cada vuelta marca al menos un símbolo y la cinta tiene una cantidad finita de ellos, así que el número de vueltas está acotado. El lenguaje es recursivo.

---

## 395. aⁿbⁿcⁿ

> Diseñe una Máquina de Turing que detecte las palabras de la forma aⁿbⁿcⁿ para algún número natural n.

Archivos: [`lista7-395.jff`](../../automatas/practica8/lista7-395.jff) ·
[`lista7-395.txt`](../../automatas/practica8/lista7-395.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-395.txt)

### Idea del procedimiento

En cada vuelta se marcan una *a* (X), una *b* (Y) y una *c* (Z):

1. **q0** marca la primera *a* sin marcar.
2. **q1** avanza hasta la primera *b* y la marca.
3. **q2** avanza hasta la primera *c* y la marca.
4. **q3** regresa hasta la última X.

Cuando q0 encuentra una Y en lugar de una *a*, ya no quedan *a*. Entonces **q4** verifica que el resto
sean solo Y y Z hasta el blanco y acepta en **q5**. Cualquier símbolo fuera de orden deja a la máquina
sin transición y la rechaza. Se toma n ≥ 0, así que λ se acepta.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3, q4, q5}, Σ = {a, b, c}, Γ = {a, b, c, X, Y, Z, B}, F = {q5}

### Función de transición

| δ | `a` | `b` | `c` | `X` | `Y` | `Z` | `B` |
|---|---|---|---|---|---|---|---|
| →q0 | (q1, X, R) | — | — | — | (q4, Y, R) | — | (q5, B, R) |
| q1 | (q1, a, R) | (q2, Y, R) | — | — | (q1, Y, R) | — | — |
| q2 | — | (q2, b, R) | (q3, Z, L) | — | — | (q2, Z, R) | — |
| q3 | (q3, a, L) | (q3, b, L) | — | (q0, X, R) | (q3, Y, L) | (q3, Z, L) | — |
| q4 | — | — | — | — | (q4, Y, R) | (q4, Z, R) | (q5, B, R) |
| *q5 | — | — | — | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 1 | `λ` |
| `abc` | acepta | 8 | `XYZ` |
| `aabbcc` | acepta | 23 | `XXYYZZ` |
| `aaabbbccc` | acepta | 46 | `XXXYYYZZZ` |
| `aaaabbbbcccc` | acepta | 77 | `XXXXYYYYZZZZ` |
| `a` | rechaza | 1 | `X` |
| `ab` | rechaza | 2 | `XY` |
| `abcc` | rechaza | 7 | `XYZc` |
| `aabbc` | rechaza | 13 | `XXYYZ` |
| `acb` | rechaza | 1 | `Xcb` |
| `abcabc` | rechaza | 7 | `XYZabc` |

11 entradas: 5 aceptadas, 6 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `aabbcc`: 23 pasos; se detiene en un estado de aceptación: **acepta**.

```
  0  q0 aabbcc
  1  X q1 abbcc
  2  Xa q1 bbcc
  3  XaY q2 bcc
  4  XaYb q2 cc
  5  XaY q3 bZc
  6  Xa q3 YbZc
  7  X q3 aYbZc
  8  q3 XaYbZc
  9  X q0 aYbZc
 10  XX q1 YbZc
 11  XXY q1 bZc
 12  XXYY q2 Zc
 13  XXYYZ q2 c
 14  XXYY q3 ZZ
 15  XXY q3 YZZ
 16  XX q3 YYZZ
 17  X q3 XYYZZ
 18  XX q0 YYZZ
 19  XXY q4 YZZ
 20  XXYY q4 ZZ
 21  XXYYZ q4 Z
 22  XXYYZZ q4 B
 23  XXYYZZB q5 B
```

Entrada `aabbc`: 13 pasos; se detiene en un estado que no es de aceptación: **rechaza**.

```
  0  q0 aabbc
  1  X q1 abbc
  2  Xa q1 bbc
  3  XaY q2 bc
  4  XaYb q2 c
  5  XaY q3 bZ
  6  Xa q3 YbZ
  7  X q3 aYbZ
  8  q3 XaYbZ
  9  X q0 aYbZ
 10  XX q1 YbZ
 11  XXY q1 bZ
 12  XXYY q2 Z
 13  XXYYZ q2 B
```

### Detención

Se detiene con toda entrada: cada vuelta marca al menos un símbolo y la cinta tiene una cantidad finita de ellos, así que el número de vueltas está acotado. El lenguaje es recursivo.

---

## 396. n + 100₂

> Diseñe una Máquina de Turing que tome como entrada la representación binaria de un número natural n y deje en la cinta n + 100.

Archivos: [`lista7-396.jff`](../../automatas/practica8/lista7-396.jff) ·
[`lista7-396.txt`](../../automatas/practica8/lista7-396.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-396.txt)

### Idea del procedimiento

Sumar 100₂ = 4 es sumar 1 en el bit de peso 2²:

1. **q0** va al bit menos significativo.
2. **q1** y **q2** se mueven dos posiciones a la izquierda. Si la entrada es más corta, escriben 0
   en los blancos para completar.
3. **q3** suma 1 con acarreo: cambia los 1 por 0 hasta encontrar un 0 o un blanco, que se vuelve 1.
4. **q4** regresa al inicio y la máquina acepta en **q5** con la cabeza sobre el primer dígito.

Los ceros a la izquierda de la entrada se conservan: `0001` da `0101`, que también vale 5.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3, q4, q5}, Σ = {0, 1}, Γ = {0, 1, B}, F = {q5}

### Función de transición

| δ | `0` | `1` | `B` |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (q1, B, L) |
| q1 | (q2, 0, L) | (q2, 1, L) | (q2, 0, L) |
| q2 | (q3, 0, L) | (q3, 1, L) | (q3, 0, L) |
| q3 | (q4, 1, L) | (q3, 0, L) | (q4, 1, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (q5, B, R) |
| *q5 | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 5 | `100` |
| `0` | acepta | 6 | `100` |
| `1` | acepta | 6 | `101` |
| `101` | acepta | 9 | `1001` |
| `1111` | acepta | 11 | `10011` |
| `11100` | acepta | 13 | `100000` |

6 entradas: 6 aceptadas, 0 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `101`: 9 pasos; se detiene en un estado de aceptación: **acepta** y deja `1001`.

```
  0  q0 101
  1  1 q0 01
  2  10 q0 1
  3  101 q0 B
  4  10 q1 1
  5  1 q2 01
  6  q3 101
  7  q3 B001
  8  q4 B1001
  9  q5 1001
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 397. n + 11₂

> Diseñe una Máquina de Turing que a un número binario le sume 11 (equivalente a 3 en decimal).

Archivos: [`lista7-397.jff`](../../automatas/practica8/lista7-397.jff) ·
[`lista7-397.txt`](../../automatas/practica8/lista7-397.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-397.txt)

### Idea del procedimiento

Se suma 1 tres veces. Cada suma (**s1**, **s2**, **s3**) recorre el número desde el bit menos
significativo con acarreo, y **r1** y **r2** vuelven al extremo derecho antes de la siguiente suma.
Al terminar, **q4** regresa al inicio y se acepta en **q5**. Con la entrada vacía (0) el resultado es
`11`.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, s1, r1, s2, r2, s3, q4, q5}, Σ = {0, 1}, Γ = {0, 1, B}, F = {q5}

### Función de transición

| δ | `0` | `1` | `B` |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (s1, B, L) |
| s1 | (r1, 1, R) | (s1, 0, L) | (r1, 1, R) |
| r1 | (r1, 0, R) | (r1, 1, R) | (s2, B, L) |
| s2 | (r2, 1, R) | (s2, 0, L) | (r2, 1, R) |
| r2 | (r2, 0, R) | (r2, 1, R) | (s3, B, L) |
| s3 | (q4, 1, L) | (s3, 0, L) | (q4, 1, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (q5, B, R) |
| *q5 | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 10 | `11` |
| `1` | acepta | 12 | `100` |
| `10` | acepta | 15 | `101` |
| `101` | acepta | 15 | `1000` |
| `1101` | acepta | 17 | `10000` |
| `11111` | acepta | 27 | `100010` |

6 entradas: 6 aceptadas, 0 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `101`: 15 pasos; se detiene en un estado de aceptación: **acepta** y deja `1000`.

```
  0  q0 101
  1  1 q0 01
  2  10 q0 1
  3  101 q0 B
  4  10 s1 1
  5  1 s1 00
  6  11 r1 0
  7  110 r1 B
  8  11 s2 0
  9  111 r2 B
 10  11 s3 1
 11  1 s3 10
 12  s3 100
 13  s3 B000
 14  q4 B1000
 15  q5 1000
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 398. w w′

> Diseñe una Máquina de Turing que reciba una cadena binaria w y, al terminar el procedimiento, devuelva ww′, donde w′ es la palabra w escrita al revés.

Archivos: [`lista7-398.jff`](../../automatas/practica8/lista7-398.jff) ·
[`lista7-398.txt`](../../automatas/practica8/lista7-398.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-398.txt)

### Idea del procedimiento

Se copian los símbolos de w al final de la cinta, del último al primero:

1. **q1** busca, desde la derecha, el último símbolo de w que no se ha copiado. Lo marca: X si es 0,
   Y si es 1.
2. **q2** (para 0) o **q3** (para 1) llevan el símbolo al final de la cinta, donde se escribe como
   *a* o *b* para distinguir la copia del original.
3. Al copiar primero el último símbolo, la copia queda al revés: w′.
4. Cuando q1 llega al blanco de la izquierda, ya se copió todo. **q5** cambia X, Y, *a* y *b* por 0
   y 1, y **q6** regresa al inicio. Se acepta en **q7**.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3, q5, q6, q7}, Σ = {0, 1}, Γ = {0, 1, X, Y, a, b, B}, F = {q7}

### Función de transición

| δ | `0` | `1` | `X` | `Y` | `a` | `b` | `B` |
|---|---|---|---|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | — | — | — | — | (q1, B, L) |
| q1 | (q2, X, R) | (q3, Y, R) | (q1, X, L) | (q1, Y, L) | (q1, a, L) | (q1, b, L) | (q5, B, R) |
| q2 | (q2, 0, R) | (q2, 1, R) | (q2, X, R) | (q2, Y, R) | (q2, a, R) | (q2, b, R) | (q1, a, L) |
| q3 | (q3, 0, R) | (q3, 1, R) | (q3, X, R) | (q3, Y, R) | (q3, a, R) | (q3, b, R) | (q1, b, L) |
| q5 | — | — | (q5, 0, R) | (q5, 1, R) | (q5, 0, R) | (q5, 1, R) | (q6, B, L) |
| q6 | (q6, 0, L) | (q6, 1, L) | — | — | — | — | (q7, B, R) |
| *q7 | — | — | — | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 4 | `λ` |
| `0` | acepta | 12 | `00` |
| `1` | acepta | 12 | `11` |
| `01` | acepta | 24 | `0110` |
| `110` | acepta | 40 | `110011` |
| `1011` | acepta | 60 | `10111101` |

6 entradas: 6 aceptadas, 0 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `01`: 24 pasos; se detiene en un estado de aceptación: **acepta** y deja `0110`.

```
  0  q0 01
  1  0 q0 1
  2  01 q0 B
  3  0 q1 1
  4  0Y q3 B
  5  0 q1 Yb
  6  q1 0Yb
  7  X q2 Yb
  8  XY q2 b
  9  XYb q2 B
 10  XY q1 ba
 11  X q1 Yba
 12  q1 XYba
 13  q1 BXYba
 14  q5 XYba
 15  0 q5 Yba
 16  01 q5 ba
 17  011 q5 a
 18  0110 q5 B
 19  011 q6 0
 20  01 q6 10
 21  0 q6 110
 22  q6 0110
 23  q6 B0110
 24  q7 0110
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 399. Unario a binario

> Diseñe una Máquina de Turing que convierta un número en notación unaria a notación binaria.

Archivos: [`lista7-399.jff`](../../automatas/practica8/lista7-399.jff) ·
[`lista7-399.txt`](../../automatas/practica8/lista7-399.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-399.txt)

### Idea del procedimiento

Se lleva un contador binario a la izquierda de la entrada, separado por #, y se le suma 1 por cada
1 de la entrada:

1. **q1** escribe # a la izquierda de la entrada y **q2** escribe el contador inicial 0.
2. **q3** va al final de la cinta y **q4** busca desde la derecha un 1 sin tachar. Lo tacha con X.
3. **q5** vuelve al # y **q6** suma 1 al contador con acarreo; el contador puede crecer hacia la
   izquierda.
4. Cuando q4 llega al # sin encontrar 1, **q7** borra el # y las X, y **q8** a **q10** regresan al
   primer dígito del contador. Se acepta en **q11**.

Con la entrada vacía se escribe directamente 0.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11}, Σ = {1}, Γ = {0, 1, #, X, B}, F = {q11}

### Función de transición

| δ | `0` | `1` | `#` | `X` | `B` |
|---|---|---|---|---|---|
| →q0 | — | (q1, 1, L) | — | — | (q11, 0, L) |
| q1 | — | — | — | — | (q2, #, L) |
| q2 | — | — | — | — | (q3, 0, R) |
| q3 | (q3, 0, R) | (q3, 1, R) | (q3, #, R) | (q3, X, R) | (q4, B, L) |
| q4 | — | (q5, X, L) | (q7, B, R) | (q4, X, L) | — |
| q5 | — | (q5, 1, L) | (q6, #, L) | — | — |
| q6 | (q3, 1, R) | (q6, 0, L) | — | — | (q3, 1, R) |
| q7 | — | — | — | (q7, B, R) | (q8, B, L) |
| q8 | (q9, 0, L) | (q9, 1, L) | — | — | (q8, B, L) |
| q9 | (q9, 0, L) | (q9, 1, L) | — | — | (q10, B, R) |
| q10 | (q11, 0, L) | (q11, 1, L) | — | — | — |
| *q11 | — | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 1 | `0` |
| `1` | acepta | 21 | `1` |
| `11` | acepta | 38 | `10` |
| `111` | acepta | 56 | `11` |
| `11111` | acepta | 109 | `101` |
| `1111111111` | acepta | 310 | `1010` |

6 entradas: 6 aceptadas, 0 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `111`: 56 pasos; se detiene en un estado de aceptación: **acepta** y deja `11`.

```
  0  q0 111
  1  q1 B111
  2  q2 B#111
  3  0 q3 #111
  4  0# q3 111
  5  0#1 q3 11
  6  0#11 q3 1
  7  0#111 q3 B
  8  0#11 q4 1
  9  0#1 q5 1X
 10  0# q5 11X
 11  0 q5 #11X
 12  q6 0#11X
 13  1 q3 #11X
 14  1# q3 11X
 15  1#1 q3 1X
 16  1#11 q3 X
 17  1#11X q3 B
 18  1#11 q4 X
 19  1#1 q4 1X
 20  1# q5 1XX
 21  1 q5 #1XX
 22  q6 1#1XX
 23  q6 B0#1XX
 24  1 q3 0#1XX
 25  10 q3 #1XX
 26  10# q3 1XX
 27  10#1 q3 XX
 28  10#1X q3 X
 29  10#1XX q3 B
 30  10#1X q4 X
 31  10#1 q4 XX
 32  10# q4 1XX
 33  10 q5 #XXX
 34  1 q6 0#XXX
 35  11 q3 #XXX
 36  11# q3 XXX
 37  11#X q3 XX
 38  11#XX q3 X
 39  11#XXX q3 B
 40  11#XX q4 X
 41  11#X q4 XX
 42  11# q4 XXX
 43  11 q4 #XXX
 44  11B q7 XXX
 45  11BB q7 XX
 46  11BBB q7 X
 47  11BBBB q7 B
 48  11BBB q8 B
 49  11BB q8 B
 50  11B q8 B
 51  11 q8 B
 52  1 q8 1
 53  q9 11
 54  q9 B11
 55  q10 11
 56  q11 B11
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 400. wᴿ

> Construya una Máquina de Turing que, dada una cadena w ∈ {a, b}*, calcule wᴿ: (a) describa la idea, (b) escriba todos los elementos de la tupla y la función de transición, (c) muestre con un ejemplo pequeño su funcionamiento.

Archivos: [`lista7-400.jff`](../../automatas/practica8/lista7-400.jff) ·
[`lista7-400.txt`](../../automatas/practica8/lista7-400.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-400.txt)

### Idea del procedimiento

**(a) Idea.**

1. Se escribe # a la izquierda de w como tope (**q0**, **q1**).
2. Se repite: **q3** busca, de derecha a izquierda, el último símbolo de w que no se ha copiado; lo
   cambia por \* y **q4** (si era *a*) o **q5** (si era *b*) escriben una copia x o y al final de la
   cinta.
3. Al copiar del último al primero, la copia queda invertida.
4. Cuando q3 llega al #, **q6** borra el # y los \*, y **q7** convierte x en *a* y y en *b*.
5. **q9** regresa al inicio de wᴿ y se acepta en **q8**.

**(b) Tupla y función de transición.** Q = {q0, …, q9}, Σ = {a, b}, Γ = {a, b, #, \*, x, y, B},
q₀ = q0, el blanco es B y F = {q8}. La función δ completa es la tabla siguiente.

**(c) Ejemplo.** Las descripciones instantáneas de `ab` muestran cómo la cinta pasa de `ab` a `ba`.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3, q4, q5, q6, q7, q9, q8}, Σ = {a, b}, Γ = {a, b, #, *, x, y, B}, F = {q8}

### Función de transición

| δ | `a` | `b` | `#` | `*` | `x` | `y` | `B` |
|---|---|---|---|---|---|---|---|
| →q0 | (q1, a, L) | (q1, b, L) | — | — | — | — | (q1, B, L) |
| q1 | — | — | — | — | — | — | (q2, #, R) |
| q2 | (q2, a, R) | (q2, b, R) | — | — | — | — | (q3, B, L) |
| q3 | (q4, *, R) | (q5, *, R) | (q6, B, R) | (q3, *, L) | (q3, x, L) | (q3, y, L) | — |
| q4 | (q4, a, R) | (q4, b, R) | — | (q4, *, R) | (q4, x, R) | (q4, y, R) | (q3, x, L) |
| q5 | (q5, a, R) | (q5, b, R) | — | (q5, *, R) | (q5, x, R) | (q5, y, R) | (q3, y, L) |
| q6 | — | — | — | (q6, B, R) | (q7, a, R) | (q7, b, R) | (q8, B, R) |
| q7 | — | — | — | — | (q7, a, R) | (q7, b, R) | (q9, B, L) |
| q9 | (q9, a, L) | (q9, b, L) | — | — | — | — | (q8, B, R) |
| *q8 | — | — | — | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 5 | `λ` |
| `a` | acepta | 13 | `a` |
| `ab` | acepta | 24 | `ba` |
| `abb` | acepta | 39 | `bba` |
| `baab` | acepta | 58 | `baab` |
| `abbab` | acepta | 81 | `babba` |

6 entradas: 6 aceptadas, 0 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `ab`: 24 pasos; se detiene en un estado de aceptación: **acepta** y deja `ba`.

```
  0  q0 ab
  1  q1 Bab
  2  # q2 ab
  3  #a q2 b
  4  #ab q2 B
  5  #a q3 b
  6  #a* q5 B
  7  #a q3 *y
  8  # q3 a*y
  9  #* q4 *y
 10  #** q4 y
 11  #**y q4 B
 12  #** q3 yx
 13  #* q3 *yx
 14  # q3 **yx
 15  q3 #**yx
 16  q6 **yx
 17  q6 *yx
 18  q6 yx
 19  b q7 x
 20  ba q7 B
 21  b q9 a
 22  q9 ba
 23  q9 Bba
 24  q8 ba
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 401. n mod 3 en unario

> Diseñe una Máquina de Turing que calcule el residuo de la división de n por 3, para cualquier número natural n ≥ 1, escrito en unario.

Archivos: [`lista7-401.jff`](../../automatas/practica8/lista7-401.jff) ·
[`lista7-401.txt`](../../automatas/practica8/lista7-401.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-401.txt)

### Idea del procedimiento

Los estados **r0**, **r1** y **r2** llevan el residuo de lo leído hasta el momento. Cada 1 se borra
y el residuo avanza: r0 → r1 → r2 → r0. Al llegar al blanco, se escribe el dígito del residuo (0, 1 o
2), **q3** regresa la cabeza sobre él y se acepta en **q4**.

M = (Q, Σ, Γ, δ, r0, B, F) con Q = {r0, r1, r2, q3, q4}, Σ = {1}, Γ = {0, 1, 2, B}, F = {q4}

### Función de transición

| δ | `0` | `1` | `2` | `B` |
|---|---|---|---|---|
| →r0 | — | (r1, B, R) | — | (q3, 0, R) |
| r1 | — | (r2, B, R) | — | (q3, 1, R) |
| r2 | — | (r0, B, R) | — | (q3, 2, R) |
| q3 | — | — | — | (q4, B, L) |
| *q4 | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `1` | acepta | 3 | `1` |
| `11` | acepta | 4 | `2` |
| `111` | acepta | 5 | `0` |
| `1111` | acepta | 6 | `1` |
| `11111` | acepta | 7 | `2` |
| `1111111` | acepta | 9 | `1` |

6 entradas: 6 aceptadas, 0 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `1111`: 6 pasos; se detiene en un estado de aceptación: **acepta** y deja `1`.

```
  0  r0 1111
  1  r1 111
  2  r2 11
  3  r0 1
  4  r1 B
  5  1 q3 B
  6  q4 1
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 402. Generador de a²ⁱ

> Diseñe una Máquina de Turing que genere cadenas con un número par positivo de a's sobre Σ = {a}, es decir, L = {a²ⁱ | i ≥ 1}.

Archivos: [`lista7-402.jff`](../../automatas/practica8/lista7-402.jff) ·
[`lista7-402.txt`](../../automatas/practica8/lista7-402.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-402.txt)

### Idea del procedimiento

La máquina escribe las cadenas del lenguaje una tras otra, separadas por #. Cada bloque tiene dos
*a* más que el anterior:

1. **g0** a **g2** escriben `aa#`.
2. Para el siguiente bloque se copia el último bloque *a* por *a*:
   - **g4** marca con x la siguiente *a* del bloque;
   - **g5** agrega una *a* al final de la cinta;
   - **g6** y **g6b** regresan al bloque.
3. Al terminar la copia, **g7** a **g9** agregan `aa#`.
4. **g10** y **g11** restauran las x del bloque copiado, y **g12** pasa al bloque nuevo para repetir.

La máquina no tiene estados de aceptación y nunca se detiene. Mientras copia un bloque se ven sus x;
los bloques terminados quedan solo con *a*.

M = (Q, Σ, Γ, δ, g0, B, F) con Q = {g0, g1, g2, g3, g4, g5, g6, g6b, g7, g8, g9, g10, g11, g12}, Σ = {}, Γ = {a, x, #, B}, F = {}

### Función de transición

| δ | `a` | `x` | `#` | `B` |
|---|---|---|---|---|
| →g0 | — | — | — | (g1, a, R) |
| g1 | — | — | — | (g2, a, R) |
| g2 | — | — | — | (g3, #, L) |
| g3 | (g3, a, L) | — | — | (g4, B, R) |
| g4 | (g5, x, R) | (g4, x, R) | (g7, #, R) | — |
| g5 | (g5, a, R) | (g5, x, R) | (g5, #, R) | (g6, a, L) |
| g6 | (g6, a, L) | — | (g6b, #, L) | — |
| g6b | (g6b, a, L) | (g4, x, R) | — | — |
| g7 | (g7, a, R) | — | — | (g8, a, R) |
| g8 | — | — | — | (g9, a, R) |
| g9 | — | — | — | (g10, #, L) |
| g10 | (g10, a, L) | — | (g11, #, L) | — |
| g11 | — | (g11, a, L) | (g12, #, R) | (g12, B, R) |
| g12 | (g12, a, R) | — | (g4, #, R) | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | inconcluso | 900 | `aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#xxxxxxxxaaaa#aaaaaaa` |

1 entradas: 0 aceptadas, 0 rechazadas y 1 inconclusas (límite de 900 pasos).


### Cinta después de 900 pasos

```
aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#xxxxxxxxaaaa#aaaaaaa
```

Primeras descripciones instantáneas:

```
  0  g0 B
  1  a g1 B
  2  aa g2 B
  3  a g3 a#
  4  g3 aa#
  5  g3 Baa#
  6  g4 aa#
  7  x g5 a#
  8  xa g5 #
  9  xa# g5 B
 10  xa g6 #a
 11  x g6b a#a
 12  g6b xa#a
 13  x g4 a#a
 14  xx g5 #a
 15  xx# g5 a
 16  xx#a g5 B
 17  xx# g6 aa
 18  xx g6 #aa
 19  x g6b x#aa
 20  xx g4 #aa
 21  xx# g7 aa
 22  xx#a g7 a
 23  xx#aa g7 B
 24  xx#aaa g8 B
```

### Detención

No se detiene con ninguna entrada: produce cadenas sin fin. El resultado en el simulador es inconcluso al llegar al límite de pasos.

Después de 900 pasos se ven completas las primeras cinco cadenas: `aa`, `aaaa`, `aaaaaa`, `aaaaaaaa` y `aaaaaaaaaa`. El sexto bloque se está copiando: sus x se restauran después.

---

## 403. Generador de {0,1}* en orden

> Diseñe una Máquina de Turing que genere todas las cadenas de ceros y unos en orden lexicográfico (por longitud y luego con 0 < 1).

Archivos: [`lista7-403.jff`](../../automatas/practica8/lista7-403.jff) ·
[`lista7-403.txt`](../../automatas/practica8/lista7-403.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-403.txt)

### Idea del procedimiento

Las cadenas se escriben separadas por # y empiezan con λ (el espacio entre `##`). Cada cadena nueva
es la sucesora de la anterior en orden por longitud:

1. Se copia la última cadena al final de la cinta, símbolo por símbolo (**c3** a **c9**), marcando
   con x y y lo ya copiado. Después **c10** restaura las marcas.
2. **c11** va al final y **c12** le suma 1 a la copia como número binario:
   - cambia los 1 finales por 0 hasta encontrar un 0, que se vuelve 1 (**c13**);
   - si todos eran 1 (o la cadena era λ), todos quedaron en 0 y **c14** agrega un 0 más: la cadena
     siguiente es 0ⁿ⁺¹. Así, a `11` le sigue `000`.
3. Se escribe # y se repite. La máquina nunca se detiene.

M = (Q, Σ, Γ, δ, h0, B, F) con Q = {h0, h1, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12, c13, c14, c15}, Σ = {}, Γ = {0, 1, x, y, #, B}, F = {}

### Función de transición

| δ | `0` | `1` | `x` | `y` | `#` | `B` |
|---|---|---|---|---|---|---|
| →h0 | — | — | — | — | — | (h1, #, R) |
| h1 | — | — | — | — | — | (c3, #, L) |
| c3 | (c3, 0, L) | (c3, 1, L) | — | — | (c4, #, R) | — |
| c4 | (c5, x, R) | (c6, y, R) | (c4, x, R) | (c4, y, R) | (c7, #, L) | — |
| c5 | (c5, 0, R) | (c5, 1, R) | (c5, x, R) | (c5, y, R) | (c5, #, R) | (c8, 0, L) |
| c6 | (c6, 0, R) | (c6, 1, R) | (c6, x, R) | (c6, y, R) | (c6, #, R) | (c8, 1, L) |
| c7 | — | — | (c10, 0, L) | (c10, 1, L) | (c11, #, R) | — |
| c8 | (c8, 0, L) | (c8, 1, L) | — | — | (c9, #, L) | — |
| c9 | (c9, 0, L) | (c9, 1, L) | (c4, x, R) | (c4, y, R) | — | — |
| c10 | — | — | (c10, 0, L) | (c10, 1, L) | (c11, #, R) | — |
| c11 | (c11, 0, R) | (c11, 1, R) | — | — | (c11, #, R) | (c12, B, L) |
| c12 | (c13, 1, R) | (c12, 0, L) | — | — | (c14, #, R) | — |
| c13 | (c13, 0, R) | (c13, 1, R) | — | — | — | (c3, #, L) |
| c14 | (c14, 0, R) | — | — | — | — | (c15, 0, R) |
| c15 | — | — | — | — | — | (c3, #, L) |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | inconcluso | 250 | `##0#1#00#01#10#11#000#001#001` |

1 entradas: 0 aceptadas, 0 rechazadas y 1 inconclusas (límite de 250 pasos).


### Cinta después de 250 pasos

```
##0#1#00#01#10#11#000#001#001
```

Primeras descripciones instantáneas:

```
  0  h0 B
  1  # h1 B
  2  c3 ##
  3  # c4 #
  4  c7 ##
  5  # c11 #
  6  ## c11 B
  7  # c12 #
  8  ## c14 B
  9  ##0 c15 B
 10  ## c3 0#
 11  # c3 #0#
 12  ## c4 0#
 13  ##x c5 #
 14  ##x# c5 B
 15  ##x c8 #0
 16  ## c9 x#0
 17  ##x c4 #0
 18  ## c7 x#0
 19  # c10 #0#0
 20  ## c11 0#0
 21  ##0 c11 #0
 22  ##0# c11 0
 23  ##0#0 c11 B
 24  ##0# c12 0
```

### Detención

No se detiene con ninguna entrada: produce cadenas sin fin. El resultado en el simulador es inconcluso al llegar al límite de pasos.

Después de 250 pasos se ven λ, `0`, `1`, `00`, `01`, `10`, `11`, `000` y `001`. La última cadena es la copia que se está por incrementar.

---

## 404. Análisis de la máquina dada

> Analice el comportamiento de la Máquina de Turing descrita por las quíntuplas (q0,0,q0,0,R), (q0,1,q1,0,R), (q0,B,q2,B,R), (q1,0,q1,0,R), (q1,1,q0,1,R), (q1,B,q2,B,R). ¿Qué realiza esta máquina cuando recibe una cadena binaria como entrada?

Archivos: [`lista7-404.jff`](../../automatas/practica8/lista7-404.jff) ·
[`lista7-404.txt`](../../automatas/practica8/lista7-404.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-404.txt)

### Idea del procedimiento

La máquina recorre la cadena una sola vez de izquierda a derecha:

- los 0 no se modifican y no cambian el estado;
- en **q0**, un 1 se cambia por 0 y la máquina pasa a **q1**;
- en **q1**, un 1 se deja igual y la máquina regresa a **q0**.

El estado indica si se ha leído una cantidad par (q0) o impar (q1) de unos. Por lo tanto, **cambia por 0
el 1.º, 3.º, 5.º, … unos de la cadena y deja los de posición par**. Por ejemplo, `1101` se vuelve
`0100`.

Al llegar al blanco, desde cualquiera de los dos estados pasa a **q2** y se detiene. Si se toma q2 como
estado de aceptación (el enunciado no lo indica), acepta toda cadena binaria. Como transductor,
calcula la función descrita. Al terminar, la paridad de la cantidad de unos ya no se distingue,
porque los dos estados llevan a q2.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2}, Σ = {0, 1}, Γ = {0, 1, B}, F = {q2}

### Función de transición

| δ | `0` | `1` | `B` |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q1, 0, R) | (q2, B, R) |
| q1 | (q1, 0, R) | (q0, 1, R) | (q2, B, R) |
| *q2 | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 1 | `λ` |
| `0` | acepta | 2 | `0` |
| `1` | acepta | 2 | `0` |
| `11` | acepta | 3 | `01` |
| `1101` | acepta | 5 | `0100` |
| `10111` | acepta | 6 | `00101` |
| `0110` | acepta | 5 | `0010` |

7 entradas: 7 aceptadas, 0 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `1101`: 5 pasos; se detiene en un estado de aceptación: **acepta** y deja `0100`.

```
  0  q0 1101
  1  0 q1 101
  2  01 q0 01
  3  010 q0 1
  4  0100 q1 B
  5  0100B q2 B
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 405. Suma unaria

> Diseñe una Máquina de Turing que sume dos enteros representados en notación unaria.

Archivos: [`lista7-405.jff`](../../automatas/practica8/lista7-405.jff) ·
[`lista7-405.txt`](../../automatas/practica8/lista7-405.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-405.txt)

### Idea del procedimiento

La entrada es 1ᵐ+1ⁿ:

1. **q0** avanza hasta el + y lo cambia por 1, así que quedan m + n + 1 unos seguidos.
2. **q1** va al final y **q2** borra el último 1.
3. **q3** regresa al inicio y se acepta en **q4** con 1ᵐ⁺ⁿ en la cinta.

Una entrada sin + (`11`) o con dos (`1+1+1`) deja a la máquina sin transición y se rechaza.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3, q4}, Σ = {1, +}, Γ = {1, +, B}, F = {q4}

### Función de transición

| δ | `1` | `+` | `B` |
|---|---|---|---|
| →q0 | (q0, 1, R) | (q1, 1, R) | — |
| q1 | (q1, 1, R) | — | (q2, B, L) |
| q2 | (q3, B, L) | — | — |
| q3 | (q3, 1, L) | — | (q4, B, R) |
| *q4 | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `+` | acepta | 4 | `λ` |
| `1+` | acepta | 6 | `1` |
| `+1` | acepta | 6 | `1` |
| `11+111` | acepta | 14 | `11111` |
| `111+11` | acepta | 14 | `11111` |
| `11` | rechaza | 2 | `11` |
| `1+1+1` | rechaza | 3 | `111+1` |

7 entradas: 5 aceptadas, 2 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `11+1`: 10 pasos; se detiene en un estado de aceptación: **acepta** y deja `111`.

```
  0  q0 11+1
  1  1 q0 1+1
  2  11 q0 +1
  3  111 q1 1
  4  1111 q1 B
  5  111 q2 1
  6  11 q3 1
  7  1 q3 11
  8  q3 111
  9  q3 B111
 10  q4 111
```

Entrada `11`: 2 pasos; se detiene en un estado que no es de aceptación: **rechaza**.

```
  0  q0 11
  1  1 q0 1
  2  11 q0 B
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 406. Paréntesis balanceados

> Diseñe una Máquina de Turing que permita comprobar si una cadena está conformada por paréntesis balanceados: (a) explique cómo funciona, (b) escriba la tupla.

Archivos: [`lista7-406.jff`](../../automatas/practica8/lista7-406.jff) ·
[`lista7-406.txt`](../../automatas/practica8/lista7-406.txt) (definición) ·
[`casos`](../../casos/practica8/lista7-406.txt)

### Idea del procedimiento

**(a) Funcionamiento.**

1. **q0** avanza a la derecha hasta el primer `)` sin marcar y lo marca con X.
2. **q1** retrocede hasta el `(` sin marcar más cercano y también lo marca: es su pareja.
3. Si q1 llega al blanco sin encontrar `(`, sobra un `)` y la cadena se rechaza.
4. Cuando q0 llega al final, **q2** recorre la cinta hacia la izquierda. Si encuentra un `(` sin
   marcar, sobra un `(` y se rechaza; si llega al blanco, todo estaba emparejado y se acepta en
   **q3**.

**(b) Tupla.** M = ({q0, q1, q2, q3}, {(, )}, {(, ), X, B}, δ, q0, B, {q3}), con δ dada por la tabla
siguiente.

M = (Q, Σ, Γ, δ, q0, B, F) con Q = {q0, q1, q2, q3}, Σ = {(, )}, Γ = {(, ), X, B}, F = {q3}

### Función de transición

| δ | `(` | `)` | `X` | `B` |
|---|---|---|---|---|
| →q0 | (q0, (, R) | (q1, X, L) | (q0, X, R) | (q2, B, L) |
| q1 | (q0, X, R) | — | (q1, X, L) | — |
| q2 | — | — | (q2, X, L) | (q3, B, R) |
| *q3 | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta final |
|---|---|---|---|
| `λ` | acepta | 2 | `λ` |
| `()` | acepta | 8 | `XX` |
| `(())` | acepta | 18 | `XXXX` |
| `()()` | acepta | 14 | `XXXX` |
| `()((()))` | acepta | 38 | `XXXXXXXX` |
| `(` | rechaza | 2 | `(` |
| `)` | rechaza | 1 | `X` |
| `)(` | rechaza | 1 | `X(` |
| `(()` | rechaza | 8 | `(XX` |
| `())()` | rechaza | 7 | `XXX()` |

10 entradas: 5 aceptadas, 5 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `(())`: 18 pasos; se detiene en un estado de aceptación: **acepta**.

```
  0  q0 (())
  1  ( q0 ())
  2  (( q0 ))
  3  ( q1 (X)
  4  (X q0 X)
  5  (XX q0 )
  6  (X q1 XX
  7  ( q1 XXX
  8  q1 (XXX
  9  X q0 XXX
 10  XX q0 XX
 11  XXX q0 X
 12  XXXX q0 B
 13  XXX q2 X
 14  XX q2 XX
 15  X q2 XXX
 16  q2 XXXX
 17  q2 BXXXX
 18  q3 XXXX
```

Entrada `())`: 7 pasos; se detiene en un estado que no es de aceptación: **rechaza**.

```
  0  q0 ())
  1  ( q0 ))
  2  q1 (X)
  3  X q0 X)
  4  XX q0 )
  5  X q1 XX
  6  q1 XXX
  7  q1 BXXX
```

### Detención

Se detiene con toda entrada: cada vuelta marca al menos un símbolo y la cinta tiene una cantidad finita de ellos, así que el número de vueltas está acotado. El lenguaje es recursivo.

---

## Capturas de JFLAP

Van en `evidencias/practica8/jflap/`. Para cada reactivo `<n>`:

| Archivo | Contenido |
|---|---|
| `lista7-<n>-01-diagrama.png` | Máquina en JFLAP |
| `lista7-<n>-02-multiple-run.png` | Multiple Run con la lista de entradas (con la salida en las que calculan) |
| `lista7-<n>-03-step-acepta.png` | Step de la cadena aceptada (o de la entrada de ejemplo) |
| `lista7-<n>-04-step-rechaza.png` | Step de la cadena rechazada, en las que reconocen |
