# Ejercicio 1b. De gramática a autómata de pila (GIC a ADP)

## Casos trabajados

| Caso | Gramática | Autómata obtenido | Cadenas |
|---|---|---|---|
| Ejemplo de clase: la gramática obtenida en el Ejercicio 1a | [`clase-anbn-gic.jff`](../../gramaticas/practica7/clase-anbn-gic.jff) | [`clase-anbn-gic-adp.jff`](../../automatas/practica7/clase-anbn-gic-adp.jff) | [`clase-anbn.txt`](../../casos/practica7/clase-anbn.txt) |
| Lista 6, reactivo 377 (gramática en FNG) | [`lista6-377.txt`](../../gramaticas/practica7/lista6-377.txt) · [`.jff`](../../gramaticas/practica7/lista6-377.jff) | [`lista6-377-adp.jff`](../../automatas/practica7/lista6-377-adp.jff) y [`lista6-377-fng-adp.jff`](../../automatas/practica7/lista6-377-fng-adp.jff) | [`lista6-377.txt`](../../casos/practica7/lista6-377.txt) |
| Lista 6, reactivo 378 | [`lista6-378.txt`](../../gramaticas/practica7/lista6-378.txt) · [`.jff`](../../gramaticas/practica7/lista6-378.jff) | [`lista6-378-adp.jff`](../../automatas/practica7/lista6-378-adp.jff) | [`lista6-378.txt`](../../casos/practica7/lista6-378.txt) |
| Lista 6, reactivo 379 | [`lista6-379.txt`](../../gramaticas/practica7/lista6-379.txt) · [`.jff`](../../gramaticas/practica7/lista6-379.jff) | [`lista6-379-adp.jff`](../../automatas/practica7/lista6-379-adp.jff) y [`lista6-379-fng-adp.jff`](../../automatas/practica7/lista6-379-fng-adp.jff) | [`lista6-379.txt`](../../casos/practica7/lista6-379.txt) |
| Lista 6, reactivo 380 | [`lista6-380.txt`](../../gramaticas/practica7/lista6-380.txt) · [`.jff`](../../gramaticas/practica7/lista6-380.jff) | [`lista6-380-adp.jff`](../../automatas/practica7/lista6-380-adp.jff) | [`lista6-380.txt`](../../casos/practica7/lista6-380.txt) |

Los reactivos 378 a 380 piden aceptación **por pila vacía**. Todos los autómatas de este documento
aceptan por pila vacía y, además, por estado final, porque la transición de salida lleva al estado
final q2 con la pila vacía.

## Procedimiento

El autómata simula las **derivaciones por la izquierda** de la gramática (Hopcroft et al., 2007,
sección 6.3.1). Tiene tres estados y cuatro clases de transiciones. Cada una se muestra por separado,
con su propio número y color:

| Clase | Transición | Qué hace |
|---|---|---|
| Transición inicial | q0 `λ, Z ; SZ` → q1 | Coloca el símbolo inicial S sobre el fondo Z |
| Una por cada producción A → α | q1 `λ, A ; α` → q1 | Si en el tope hay una variable, la cambia por el lado derecho de una de sus producciones sin leer nada. Con α = λ, la variable solo se saca |
| Una por cada terminal a | q1 `a, a ; λ` → q1 | Si en el tope hay un terminal, debe coincidir con el siguiente símbolo de la entrada; se lee y se saca |
| Salida | q1 `λ, Z ; λ` → q2 | Cuando reaparece Z, la derivación terminó; se saca Z y se llega a q2 |

**Por qué se conserva el lenguaje.** En todo momento se cumple que

> (parte ya leída de la entrada) + (contenido de la pila del tope hacia abajo, sin Z)

es una forma sentencial de una derivación por la izquierda desde S:

- expandir la variable del tope equivale a un paso de derivación;
- leer un terminal solo pasa ese símbolo de la pila a la parte leída.

Por eso el autómata vacía su pila al leer w si y solo si S ⇒* w (Hopcroft et al., 2007, teorema 6.13).
El software muestra esa forma sentencial en cada paso de la simulación.

**Gramáticas en Forma Normal de Greibach.** Las gramáticas de los reactivos 377 y 379 están en FNG:
cada producción empieza con un terminal seguido solo de variables. En ese caso hay una construcción
más corta, con una transición por producción que lee y expande al mismo tiempo:

> A → aα da q1 `a, A ; α` → q1

No hacen falta transiciones de lectura, y el autómata consume un símbolo en cada transición de
producción. Se incluye como segundo modelo (`*-fng-adp.jff`).

### En JFLAP

1. Abrir la gramática `.jff` y comprobar con **Input → Multiple Brute Force Parse** la lista de cadenas
   del caso.
2. **Convert → Convert CFG to PDA (LL)**. JFLAP genera el autómata con la misma estructura de este
   documento: inicial, una transición por producción, una por terminal y salida. Capturar el
   resultado y guardarlo. Puede variar en los nombres de los estados o en la forma de la salida; las
   transiciones por producción y por terminal deben ser las mismas.
3. **Input → Multiple Run** del autómata obtenido con la misma lista. Al preguntar el criterio, elegir
   *empty stack*.

---

## Ejemplo de clase: la gramática de vuelta a autómata

Se parte de la gramática que se obtuvo del autómata de clase en el Ejercicio 1a. Así se tienen los
**tres modelos** que pide el enunciado: el ADP original, la GIC obtenida y el ADP construido desde esa
GIC. Los tres aceptan λ, `ab` y `aabb`, y rechazan `abab` y `aabbab`.

```
S → E | B
B → aCF
C → aCD | b
D → b
E → λ
F → λ
```

| # | Paso | Origen | Transición |
|---|---|---|---|
| 🟥 1 | Transición inicial | `coloca S sobre Z` | `q0 --λ, Z ; SZ--> q1` |
| 🟧 2 | Producción | `S → E` | `q1 --λ, S ; E--> q1` |
| 🟨 3 | Producción | `S → B` | `q1 --λ, S ; B--> q1` |
| 🟩 4 | Producción | `B → aCF` | `q1 --λ, B ; aCF--> q1` |
| 🟦 5 | Producción | `C → aCD` | `q1 --λ, C ; aCD--> q1` |
| 🟪 6 | Producción | `C → b` | `q1 --λ, C ; b--> q1` |
| 🟫 7 | Producción | `D → b` | `q1 --λ, D ; b--> q1` |
| ⬛ 8 | Producción | `E → λ` | `q1 --λ, E ; λ--> q1` |
| 🟥 9 | Producción | `F → λ` | `q1 --λ, F ; λ--> q1` |
| 🟧 10 | Lectura de terminal | `terminal a` | `q1 --a, a ; λ--> q1` |
| 🟨 11 | Lectura de terminal | `terminal b` | `q1 --b, b ; λ--> q1` |
| 🟩 12 | Salida | `saca Z y acepta` | `q1 --λ, Z ; λ--> q2` |

El recorrido de `aaabbb` en este autómata y la comparación de los tres modelos están en el
[Ejercicio 1a](01-adp-a-gic.md), en la sección del ejemplo de clase. En la captura, el paso 9 del recorrido usa
🟪 6 (C → b), y la forma sentencial `aaabDDF` es la parte leída `aaa` más la pila `bDDF` leída desde
el tope:

![Paso 9 de aaabbb en el ADP de la gramática](../../evidencias/practica7/sw-04-clase-adp-de-la-gic-paso9.png)

---

## Reactivo 377

G = ({a, b, c, d}, {S, A, B}, S, P) está en Forma Normal de Greibach y genera
L = {aⁿ x cⁿ | n ≥ 0, x ∈ b⁺ ∪ {d}}:

- S → aSB agrega una *a* al inicio y una B (que se vuelve *c*) al final;
- el centro es una o más *b* (S → bA | b, A → bA | b) o una sola *d*.

![GIC a ADP del reactivo 377 en el software](../../evidencias/practica7/sw-01-gic-377-conversion.png)

G = (V, Σ, P, S) con V = {S, A, B}, Σ = {a, b, c, d} y 7 producciones

```
S → aSB | bA | b | d
A → bA | b
B → c
```

### Transiciones del autómata

| # | Paso | Origen | Transición |
|---|---|---|---|
| 🟥 1 | Transición inicial | `coloca S sobre Z` | `q0 --λ, Z ; SZ--> q1` |
| 🟧 2 | Producción | `S → aSB` | `q1 --λ, S ; aSB--> q1` |
| 🟨 3 | Producción | `S → bA` | `q1 --λ, S ; bA--> q1` |
| 🟩 4 | Producción | `S → b` | `q1 --λ, S ; b--> q1` |
| 🟦 5 | Producción | `S → d` | `q1 --λ, S ; d--> q1` |
| 🟪 6 | Producción | `A → bA` | `q1 --λ, A ; bA--> q1` |
| 🟫 7 | Producción | `A → b` | `q1 --λ, A ; b--> q1` |
| ⬛ 8 | Producción | `B → c` | `q1 --λ, B ; c--> q1` |
| 🟥 9 | Lectura de terminal | `terminal a` | `q1 --a, a ; λ--> q1` |
| 🟧 10 | Lectura de terminal | `terminal b` | `q1 --b, b ; λ--> q1` |
| 🟨 11 | Lectura de terminal | `terminal c` | `q1 --c, c ; λ--> q1` |
| 🟩 12 | Lectura de terminal | `terminal d` | `q1 --d, d ; λ--> q1` |
| 🟦 13 | Salida | `saca Z y acepta` | `q1 --λ, Z ; λ--> q2` |

### ADP directo desde la FNG

Cada producción A → aα lee a y cambia A por α en una sola transición.

| # | Paso | Origen | Transición |
|---|---|---|---|
| 🟥 1 | Transición inicial | `coloca S sobre Z` | `q0 --λ, Z ; SZ--> q1` |
| 🟧 2 | Producción | `S → aSB` | `q1 --a, S ; SB--> q1` |
| 🟨 3 | Producción | `S → bA` | `q1 --b, S ; A--> q1` |
| 🟩 4 | Producción | `S → b` | `q1 --b, S ; λ--> q1` |
| 🟦 5 | Producción | `S → d` | `q1 --d, S ; λ--> q1` |
| 🟪 6 | Producción | `A → bA` | `q1 --b, A ; A--> q1` |
| 🟫 7 | Producción | `A → b` | `q1 --b, A ; λ--> q1` |
| ⬛ 8 | Producción | `B → c` | `q1 --c, B ; λ--> q1` |
| 🟥 9 | Salida | `saca Z y acepta` | `q1 --λ, Z ; λ--> q2` |


### Derivación

Derivación por la izquierda de `bbb` (3 pasos):

```
S ⇒ bA ⇒ bbA ⇒ bbb
```

Árbol de derivación:

```
S
├─ b
└─ A
   ├─ b
   └─ A
      └─ b
```

### Recorrido en el ADP

Recorrido de `bbb` en lista6-377-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `bbb` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `bbb` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟨 3 | `q1` | `bbb` | `ZAb` | `λ, S ; bA` · transición λ, se cambia S por bA |
| 🟧 10 | `q1` | `bb` | `ZA` | `b, b ; λ` · se desapila b al leer b |
| 🟪 6 | `q1` | `bb` | `ZAb` | `λ, A ; bA` · transición λ, se apila b |
| 🟧 10 | `q1` | `b` | `ZA` | `b, b ; λ` · se desapila b al leer b |
| 🟫 7 | `q1` | `b` | `Zb` | `λ, A ; b` · transición λ, se cambia A por b |
| 🟧 10 | `q1` | `λ` | `Z` | `b, b ; λ` · se desapila b al leer b |
| 🟦 13 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | GIC (GIC) | ADP (ADP) | ADP desde la FNG (ADP) | Resultado |
|---|---|---|---|---|
| `b` | acepta | acepta | acepta | coinciden |
| `d` | acepta | acepta | acepta | coinciden |
| `bbb` | acepta | acepta | acepta | coinciden |
| `abc` | acepta | acepta | acepta | coinciden |
| `adc` | acepta | acepta | acepta | coinciden |
| `aabbcc` | acepta | acepta | acepta | coinciden |
| `aadcc` | acepta | acepta | acepta | coinciden |
| `abbbc` | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | coinciden |
| `a` | rechaza | rechaza | rechaza | coinciden |
| `c` | rechaza | rechaza | rechaza | coinciden |
| `ab` | rechaza | rechaza | rechaza | coinciden |
| `ac` | rechaza | rechaza | rechaza | coinciden |
| `abcc` | rechaza | rechaza | rechaza | coinciden |
| `dd` | rechaza | rechaza | rechaza | coinciden |
| `bd` | rechaza | rechaza | rechaza | coinciden |

16 cadenas: 16 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 16 de 16.

![Simulación de bbb en el ADP del reactivo 377](../../evidencias/practica7/sw-02-gic-377-simulacion.png)

---

## Reactivo 378

S → 0S1 | E y E → 1E0 | S | λ. Como S → E y E → S, las dos variables generan el mismo lenguaje: las
cadenas de longitud par en las que cada símbolo es distinto de su simétrico, w[i] ≠ w[n−1−i]. Por
ejemplo, `0011` y `0101` pertenecen y `1001` no.

Las producciones S → E y E → S forman un ciclo unitario. El autómata puede cambiar S por E y E por S
indefinidamente sin leer nada, pero la simulación no repite configuraciones, así que no se queda
atorada. La producción E → λ se vuelve una transición que solo saca E de la pila (🟪 6).

G = (V, Σ, P, S) con V = {S, E}, Σ = {0, 1} y 5 producciones

```
S → 0S1 | E
E → 1E0 | S | λ
```

### Transiciones del autómata

| # | Paso | Origen | Transición |
|---|---|---|---|
| 🟥 1 | Transición inicial | `coloca S sobre Z` | `q0 --λ, Z ; SZ--> q1` |
| 🟧 2 | Producción | `S → 0S1` | `q1 --λ, S ; 0S1--> q1` |
| 🟨 3 | Producción | `S → E` | `q1 --λ, S ; E--> q1` |
| 🟩 4 | Producción | `E → 1E0` | `q1 --λ, E ; 1E0--> q1` |
| 🟦 5 | Producción | `E → S` | `q1 --λ, E ; S--> q1` |
| 🟪 6 | Producción | `E → λ` | `q1 --λ, E ; λ--> q1` |
| 🟫 7 | Lectura de terminal | `terminal 0` | `q1 --0, 0 ; λ--> q1` |
| ⬛ 8 | Lectura de terminal | `terminal 1` | `q1 --1, 1 ; λ--> q1` |
| 🟥 9 | Salida | `saca Z y acepta` | `q1 --λ, Z ; λ--> q2` |


### Derivación

Derivación por la izquierda de `0011` (4 pasos):

```
S ⇒ 0S1 ⇒ 00S11 ⇒ 00E11 ⇒ 0011
```

Árbol de derivación:

```
S
├─ 0
├─ S
│  ├─ 0
│  ├─ S
│  │  └─ E
│  │     └─ λ
│  └─ 1
└─ 1
```

### Recorrido en el ADP

Recorrido de `0011` en lista6-378-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `0011` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `0011` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟧 2 | `q1` | `0011` | `Z1S0` | `λ, S ; 0S1` · transición λ, se cambia S por 0S1 |
| 🟫 7 | `q1` | `011` | `Z1S` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟧 2 | `q1` | `011` | `Z11S0` | `λ, S ; 0S1` · transición λ, se cambia S por 0S1 |
| 🟫 7 | `q1` | `11` | `Z11S` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟨 3 | `q1` | `11` | `Z11E` | `λ, S ; E` · transición λ, se cambia S por E |
| 🟪 6 | `q1` | `11` | `Z11` | `λ, E ; λ` · transición λ, se desapila E |
| ⬛ 8 | `q1` | `1` | `Z1` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| ⬛ 8 | `q1` | `λ` | `Z` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| 🟥 9 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | GIC (GIC) | ADP (ADP) | Resultado |
|---|---|---|---|
| `λ` | acepta | acepta | coinciden |
| `01` | acepta | acepta | coinciden |
| `10` | acepta | acepta | coinciden |
| `0011` | acepta | acepta | coinciden |
| `0101` | acepta | acepta | coinciden |
| `1010` | acepta | acepta | coinciden |
| `1100` | acepta | acepta | coinciden |
| `000111` | acepta | acepta | coinciden |
| `0` | rechaza | rechaza | coinciden |
| `1` | rechaza | rechaza | coinciden |
| `00` | rechaza | rechaza | coinciden |
| `11` | rechaza | rechaza | coinciden |
| `1001` | rechaza | rechaza | coinciden |
| `0110` | rechaza | rechaza | coinciden |
| `010` | rechaza | rechaza | coinciden |
| `0001` | rechaza | rechaza | coinciden |

16 cadenas: 16 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 16 de 16.

---

## Reactivo 379

S → aEE y E → aE | bE | a. E genera las cadenas de *a* y *b* que terminan en *a*, así que el lenguaje
son las cadenas que empiezan y terminan con *a* y tienen al menos tres *a*. La gramática también está
en FNG, por lo que se incluye el autómata directo.

G = (V, Σ, P, S) con V = {S, E}, Σ = {a, b} y 4 producciones

```
S → aEE
E → aE | bE | a
```

### Transiciones del autómata

| # | Paso | Origen | Transición |
|---|---|---|---|
| 🟥 1 | Transición inicial | `coloca S sobre Z` | `q0 --λ, Z ; SZ--> q1` |
| 🟧 2 | Producción | `S → aEE` | `q1 --λ, S ; aEE--> q1` |
| 🟨 3 | Producción | `E → aE` | `q1 --λ, E ; aE--> q1` |
| 🟩 4 | Producción | `E → bE` | `q1 --λ, E ; bE--> q1` |
| 🟦 5 | Producción | `E → a` | `q1 --λ, E ; a--> q1` |
| 🟪 6 | Lectura de terminal | `terminal a` | `q1 --a, a ; λ--> q1` |
| 🟫 7 | Lectura de terminal | `terminal b` | `q1 --b, b ; λ--> q1` |
| ⬛ 8 | Salida | `saca Z y acepta` | `q1 --λ, Z ; λ--> q2` |

### ADP directo desde la FNG

Cada producción A → aα lee a y cambia A por α en una sola transición.

| # | Paso | Origen | Transición |
|---|---|---|---|
| 🟥 1 | Transición inicial | `coloca S sobre Z` | `q0 --λ, Z ; SZ--> q1` |
| 🟧 2 | Producción | `S → aEE` | `q1 --a, S ; EE--> q1` |
| 🟨 3 | Producción | `E → aE` | `q1 --a, E ; E--> q1` |
| 🟩 4 | Producción | `E → bE` | `q1 --b, E ; E--> q1` |
| 🟦 5 | Producción | `E → a` | `q1 --a, E ; λ--> q1` |
| 🟪 6 | Salida | `saca Z y acepta` | `q1 --λ, Z ; λ--> q2` |


### Derivación

Derivación por la izquierda de `aaaa` (4 pasos):

```
S ⇒ aEE ⇒ aaEE ⇒ aaaE ⇒ aaaa
```

Árbol de derivación:

```
S
├─ a
├─ E
│  ├─ a
│  └─ E
│     └─ a
└─ E
   └─ a
```

### Recorrido en el ADP

Recorrido de `aaaa` en lista6-379-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `aaaa` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `aaaa` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟧 2 | `q1` | `aaaa` | `ZEEa` | `λ, S ; aEE` · transición λ, se cambia S por aEE |
| 🟪 6 | `q1` | `aaa` | `ZEE` | `a, a ; λ` · se desapila a al leer a |
| 🟨 3 | `q1` | `aaa` | `ZEEa` | `λ, E ; aE` · transición λ, se apila a |
| 🟪 6 | `q1` | `aa` | `ZEE` | `a, a ; λ` · se desapila a al leer a |
| 🟦 5 | `q1` | `aa` | `ZEa` | `λ, E ; a` · transición λ, se cambia E por a |
| 🟪 6 | `q1` | `a` | `ZE` | `a, a ; λ` · se desapila a al leer a |
| 🟦 5 | `q1` | `a` | `Za` | `λ, E ; a` · transición λ, se cambia E por a |
| 🟪 6 | `q1` | `λ` | `Z` | `a, a ; λ` · se desapila a al leer a |
| ⬛ 8 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | GIC (GIC) | ADP (ADP) | ADP desde la FNG (ADP) | Resultado |
|---|---|---|---|---|
| `aaa` | acepta | acepta | acepta | coinciden |
| `aaaa` | acepta | acepta | acepta | coinciden |
| `aaba` | acepta | acepta | acepta | coinciden |
| `abaa` | acepta | acepta | acepta | coinciden |
| `ababa` | acepta | acepta | acepta | coinciden |
| `abbaba` | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | coinciden |
| `a` | rechaza | rechaza | rechaza | coinciden |
| `aa` | rechaza | rechaza | rechaza | coinciden |
| `aba` | rechaza | rechaza | rechaza | coinciden |
| `abba` | rechaza | rechaza | rechaza | coinciden |
| `baaa` | rechaza | rechaza | rechaza | coinciden |
| `aaab` | rechaza | rechaza | rechaza | coinciden |
| `b` | rechaza | rechaza | rechaza | coinciden |

14 cadenas: 14 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 14 de 14.

---

## Reactivo 380

S → E1 | S0 | 1S0, E → 0F0 | 1E | 1, F → 1 | 0 | SE.

La producción S → S0 es **recursiva por la izquierda**. En el autómata, la transición 🟨 3
(`λ, S ; S0`) deja otra vez S en el tope, así que se puede aplicar sin fin sin leer nada. Cada vez
crece la pila con un 0 más. Para una cadena rechazada, la búsqueda nunca se queda sin opciones: llega
al límite de exploración y el resultado es **inconcluso**.

Para resolverlo, el software usa una **poda segura**: en la pila, cada terminal se tiene que leer y
cada variable que no es anulable produce al menos un terminal. Si la pila tiene más de esos símbolos
que la entrada pendiente, la configuración ya no puede aceptar y se descarta. Con la poda todas las
cadenas quedan decididas:

| Sin poda | Con poda |
|---|---|
| ![Sin poda: rechazos inconclusos](../../evidencias/practica7/sw-09-lista6-380-sin-poda-inconcluso.png) | ![Con poda: todas decididas](../../evidencias/practica7/sw-08-lista6-380-con-poda.png) |

La poda no cambia ningún resultado concluyente. Lo verifica la prueba
`test_poda_no_cambia_los_resultados_concluyentes`, y la discusión está en el
[Ejercicio 2](03-software.md#22-simulación-y-comparación).

G = (V, Σ, P, S) con V = {S, E, F}, Σ = {0, 1} y 9 producciones

```
S → E1 | S0 | 1S0
E → 0F0 | 1E | 1
F → 1 | 0 | SE
```

### Transiciones del autómata

| # | Paso | Origen | Transición |
|---|---|---|---|
| 🟥 1 | Transición inicial | `coloca S sobre Z` | `q0 --λ, Z ; SZ--> q1` |
| 🟧 2 | Producción | `S → E1` | `q1 --λ, S ; E1--> q1` |
| 🟨 3 | Producción | `S → S0` | `q1 --λ, S ; S0--> q1` |
| 🟩 4 | Producción | `S → 1S0` | `q1 --λ, S ; 1S0--> q1` |
| 🟦 5 | Producción | `E → 0F0` | `q1 --λ, E ; 0F0--> q1` |
| 🟪 6 | Producción | `E → 1E` | `q1 --λ, E ; 1E--> q1` |
| 🟫 7 | Producción | `E → 1` | `q1 --λ, E ; 1--> q1` |
| ⬛ 8 | Producción | `F → 1` | `q1 --λ, F ; 1--> q1` |
| 🟥 9 | Producción | `F → 0` | `q1 --λ, F ; 0--> q1` |
| 🟧 10 | Producción | `F → SE` | `q1 --λ, F ; SE--> q1` |
| 🟨 11 | Lectura de terminal | `terminal 0` | `q1 --0, 0 ; λ--> q1` |
| 🟩 12 | Lectura de terminal | `terminal 1` | `q1 --1, 1 ; λ--> q1` |
| 🟦 13 | Salida | `saca Z y acepta` | `q1 --λ, Z ; λ--> q2` |


### Derivación

Derivación por la izquierda de `0001` (3 pasos):

```
S ⇒ E1 ⇒ 0F01 ⇒ 0001
```

Árbol de derivación:

```
S
├─ E
│  ├─ 0
│  ├─ F
│  │  └─ 0
│  └─ 0
└─ 1
```

### Recorrido en el ADP

Recorrido de `0001` en lista6-380-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `0001` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `0001` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟧 2 | `q1` | `0001` | `Z1E` | `λ, S ; E1` · transición λ, se cambia S por E1 |
| 🟦 5 | `q1` | `0001` | `Z10F0` | `λ, E ; 0F0` · transición λ, se cambia E por 0F0 |
| 🟨 11 | `q1` | `001` | `Z10F` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟥 9 | `q1` | `001` | `Z100` | `λ, F ; 0` · transición λ, se cambia F por 0 |
| 🟨 11 | `q1` | `01` | `Z10` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟨 11 | `q1` | `1` | `Z1` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟩 12 | `q1` | `λ` | `Z` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| 🟦 13 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | GIC (GIC) | ADP (ADP) | Resultado |
|---|---|---|---|
| `11` | acepta | acepta | coinciden |
| `110` | acepta | acepta | coinciden |
| `111` | acepta | acepta | coinciden |
| `0001` | acepta | acepta | coinciden |
| `0101` | acepta | acepta | coinciden |
| `1100` | acepta | acepta | coinciden |
| `10001` | acepta | acepta | coinciden |
| `11110` | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | coinciden |
| `0` | rechaza | rechaza | coinciden |
| `1` | rechaza | rechaza | coinciden |
| `01` | rechaza | rechaza | coinciden |
| `10` | rechaza | rechaza | coinciden |
| `000` | rechaza | rechaza | coinciden |
| `1001` | rechaza | rechaza | coinciden |
| `1101` | rechaza | rechaza | coinciden |

16 cadenas: 16 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 16 de 16.

## Capturas de JFLAP

Van en `evidencias/practica7/jflap/`. Para cada caso de este documento (`clase-anbn-gic`,
`lista6-377`, `lista6-378`, `lista6-379`, `lista6-380`):

| Archivo | Contenido |
|---|---|
| `<caso>-01-gramatica.png` | Gramática y Multiple Brute Force Parse con la lista de cadenas |
| `<caso>-02-convert-ll.png` | Resultado de Convert CFG to PDA (LL) |
| `<caso>-03-multiple-run.png` | Multiple Run del autómata obtenido (*empty stack*) |
