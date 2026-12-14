# Ejercicio 1b. Máquinas de Turing multicinta (Lista 7, reactivos 407 y 408)

Una máquina de k cintas lee un símbolo de cada cinta, escribe uno en cada una y mueve cada cabeza por
separado (L, R o S). La entrada se escribe en la cinta 1; las demás empiezan en blanco con la cabeza en
la posición 0. En las tablas, cada columna es una combinación de símbolos leídos y cada celda indica el
estado siguiente, los símbolos escritos y los movimientos, cinta por cinta.

**Uso de S.** Aquí sí se usa S, porque es natural en varias cintas: una cabeza espera mientras la otra
avanza. JFLAP lo admite. Con solo L y R, cada transición que deja una cabeza en S se parte en dos con un
estado auxiliar: la cabeza va a la derecha y después regresa a la izquierda sin escribir nada distinto,
mientras la otra cabeza no se mueve en el segundo paso. El efecto es el mismo y solo se duplica el
número de pasos de esas transiciones.

**JFLAP.** En **Turing Machine** se elige el número de cintas al crear la máquina, o con
*Preferences → Number of tapes*. Los archivos `.jff` de estos dos reactivos guardan las dos cintas en
el formato de JFLAP (`<tapes>2</tapes>` y un `tape="…"` por cinta en cada transición). Si la versión de
JFLAP del equipo no los abre, hay que capturar las transiciones a mano con las tablas de este
documento.

---

## 407. Multiplicación en unario

> Diseñe una Máquina de Turing Multicinta que permita multiplicar dos números naturales representados
> en notación unaria. Ilustre su funcionamiento con un ejemplo de entrada válida y otro de entrada mal
> formada, que la máquina debe rechazar.

Archivos: [`lista7-407.jff`](../../automatas/practica8/lista7-407.jff) ·
[`lista7-407.txt`](../../automatas/practica8/lista7-407.txt) ·
[`casos`](../../casos/practica8/lista7-407.txt)

### Idea del procedimiento

La entrada en la cinta 1 es 1ᵐ\*1ⁿ y el resultado 1ᵐⁿ queda en la cinta 2.

1. **Validación** (**m0** a **m2**): la cinta 1 debe tener la forma 1\*\*1\* con exactamente un \*.
   - Si no hay \*, o hay un segundo \*, la máquina se detiene sin aceptar.
   - Si la forma es correcta, m2 regresa al inicio.
2. **Multiplicación.** Por cada 1 del primer factor:
   - **p0** lo marca con X;
   - **p1** avanza hasta el segundo factor;
   - **p2** lo recorre y escribe un 1 en la cinta 2 por cada 1, avanzando las dos cabezas;
   - **p3** regresa a la última X.
3. Cuando p0 encuentra el \*, ya no quedan unos en el primer factor: se acepta en **qf**.

La cinta 2 recibió n unos m veces.

M = (Q, Σ, Γ, δ, m0, B, F) con Q = {m0, m1, m2, p0, p1, p2, p3, qf}, Σ = {1, *}, Γ = {1, *, X, B}, F = {qf}; 2 cintas

### Función de transición

| δ | `1 B` | `* B` | `B B` | `X B` |
|---|---|---|---|---|
| →m0 | (m0, 1 B, R S) | (m1, * B, R S) | — | — |
| m1 | (m1, 1 B, R S) | — | (m2, B B, L S) | — |
| m2 | (m2, 1 B, L S) | (m2, * B, L S) | (p0, B B, R S) | — |
| p0 | (p1, X B, R S) | (qf, * B, S S) | — | — |
| p1 | (p1, 1 B, R S) | (p2, * B, R S) | — | — |
| p2 | (p2, 1 1, R R) | — | (p3, B B, L S) | — |
| p3 | (p3, 1 B, L S) | (p3, * B, L S) | — | (p0, X B, R S) |
| *qf | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta 2 final |
|---|---|---|---|
| `*` | acepta | 5 | `λ` |
| `1*` | acepta | 12 | `λ` |
| `11*111` | acepta | 39 | `111111` |
| `111*11` | acepta | 48 | `111111` |
| `11*11` | acepta | 33 | `1111` |
| `λ` | rechaza | 0 | `λ` |
| `11` | rechaza | 2 | `λ` |
| `1*1*1` | rechaza | 3 | `λ` |

8 entradas: 5 aceptadas, 3 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `11*11`: 33 pasos; se detiene en un estado de aceptación: **acepta** y deja `1111`.

```
  0  m0 11*11 | m0 B
  1  1 m0 1*11 | m0 B
  2  11 m0 *11 | m0 B
  3  11* m1 11 | m1 B
  4  11*1 m1 1 | m1 B
  5  11*11 m1 B | m1 B
  6  11*1 m2 1 | m2 B
  7  11* m2 11 | m2 B
  8  11 m2 *11 | m2 B
  9  1 m2 1*11 | m2 B
 10  m2 11*11 | m2 B
 11  m2 B11*11 | m2 B
 12  p0 11*11 | p0 B
 13  X p1 1*11 | p1 B
 14  X1 p1 *11 | p1 B
 15  X1* p2 11 | p2 B
 16  X1*1 p2 1 | 1 p2 B
 17  X1*11 p2 B | 11 p2 B
 18  X1*1 p3 1 | 11 p3 B
 19  X1* p3 11 | 11 p3 B
 20  X1 p3 *11 | 11 p3 B
 21  X p3 1*11 | 11 p3 B
 22  p3 X1*11 | 11 p3 B
 23  X p0 1*11 | 11 p0 B
 24  XX p1 *11 | 11 p1 B
 25  XX* p2 11 | 11 p2 B
 26  XX*1 p2 1 | 111 p2 B
 27  XX*11 p2 B | 1111 p2 B
 28  XX*1 p3 1 | 1111 p3 B
 29  XX* p3 11 | 1111 p3 B
 30  XX p3 *11 | 1111 p3 B
 31  X p3 X*11 | 1111 p3 B
 32  XX p0 *11 | 1111 p0 B
 33  XX qf *11 | 1111 qf B
```

Entrada `1*1*1`: 3 pasos; se detiene en un estado que no es de aceptación: **rechaza**.

```
  0  m0 1*1*1 | m0 B
  1  1 m0 *1*1 | m0 B
  2  1* m1 1*1 | m1 B
  3  1*1 m1 *1 | m1 B
```

### Detención

Se detiene con toda entrada: cada recorrido procesa un símbolo de la entrada o un dígito y el número de recorridos está acotado por la longitud de la entrada.

---

## 408. aⁱbaⁱ con dos cintas

> Diseñe una Máquina de Turing Multicinta que acepte el lenguaje {aⁱbaⁱ | i ≥ 0}. Describa su
> funcionamiento y represente el diseño mediante un diagrama de estados. Ilustre su funcionamiento con
> una cadena aceptada y otra rechazada.

Archivos: [`lista7-408.jff`](../../automatas/practica8/lista7-408.jff) ·
[`lista7-408.txt`](../../automatas/practica8/lista7-408.txt) ·
[`casos`](../../casos/practica8/lista7-408.txt)

### Idea del procedimiento

1. **s0** copia a la cinta 2 cada *a* que lee antes de la *b*, avanzando las dos cabezas.
2. Al leer la *b*, pasa a **s1**: la cabeza 1 sigue a la derecha y la cabeza 2 retrocede a la última
   *a* copiada.
3. En **s1**, cada *a* de la cinta 1 debe coincidir con una *a* de la cinta 2. Las dos cabezas se
   mueven en sentidos opuestos, así que se cuentan las *a* de la derecha contra las de la izquierda.
4. Si las dos cabezas llegan al blanco al mismo tiempo, hay el mismo número de *a* a cada lado y se
   acepta en **qf**.
5. Cualquier otro caso deja a la máquina sin transición:
   - sobran *a* a la derecha (`abaa`) o a la izquierda;
   - hay una segunda *b*;
   - falta la *b* (λ, `a`).

### Diagrama de estados

En el diagrama del software, cada etiqueta indica lo que se lee, escribe y mueve en cada cinta,
separado por |:

![Diagrama y simulación de 408 en el software](../../evidencias/practica8/sw-10-408-dos-cintas.png)

```
          a ; a, R | B ; a, R            a ; a, R | a ; a, L
              ┌──┐                           ┌──┐
              ▼  │                           ▼  │
    ──▶ ( s0 ) ──┘ ── b ; b, R | B ; B, L ──▶ ( s1 ) ──┘ ── B ; B, S | B ; B, S ──▶ (( qf ))
```

M = (Q, Σ, Γ, δ, s0, B, F) con Q = {s0, s1, qf}, Σ = {a, b}, Γ = {a, b, B}, F = {qf}; 2 cintas

### Función de transición

| δ | `a B` | `b B` | `a a` | `B B` |
|---|---|---|---|---|
| →s0 | (s0, a a, R R) | (s1, b B, R L) | — | — |
| s1 | — | — | (s1, a a, R L) | (qf, B B, S S) |
| *qf | — | — | — | — |

### Pruebas

| Entrada | Resultado | Pasos | Cinta 2 final |
|---|---|---|---|
| `b` | acepta | 2 | `λ` |
| `aba` | acepta | 4 | `a` |
| `aabaa` | acepta | 6 | `aa` |
| `aaabaaa` | acepta | 8 | `aaa` |
| `aaaabaaaa` | acepta | 10 | `aaaa` |
| `λ` | rechaza | 0 | `λ` |
| `a` | rechaza | 1 | `a` |
| `ab` | rechaza | 2 | `a` |
| `aab` | rechaza | 3 | `aa` |
| `abaa` | rechaza | 3 | `a` |
| `abab` | rechaza | 3 | `a` |
| `bb` | rechaza | 1 | `λ` |

12 entradas: 5 aceptadas, 7 rechazadas y 0 inconclusas (límite de 1000 pasos).


### Descripciones instantáneas

Entrada `aabaa`: 6 pasos; se detiene en un estado de aceptación: **acepta**.

```
  0  s0 aabaa | s0 B
  1  a s0 abaa | a s0 B
  2  aa s0 baa | aa s0 B
  3  aab s1 aa | a s1 a
  4  aaba s1 a | s1 aa
  5  aabaa s1 B | s1 Baa
  6  aabaa qf B | qf Baa
```

Entrada `abaa`: 3 pasos; se detiene en un estado que no es de aceptación: **rechaza**.

```
  0  s0 abaa | s0 B
  1  a s0 baa | a s0 B
  2  ab s1 aa | s1 a
  3  aba s1 a | s1 Ba
```

### Detención

Se detiene con toda entrada: cada vuelta marca al menos un símbolo y la cinta tiene una cantidad finita de ellos, así que el número de vueltas está acotado. El lenguaje es recursivo.

## Capturas de JFLAP

En `evidencias/practica8/jflap/`, con los mismos nombres que en el Ejercicio 1a
(`lista7-407-01-diagrama.png`, etc.).
