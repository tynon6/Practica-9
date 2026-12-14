# Ejercicio 2. Máquina de Turing universal en JFLAP

## 2.1 Revisión de las dos MTU

| | universal-tm (lyhng, 2018) | universal-turing-machine (Copstein, 2017) |
|---|---|---|
| Archivo | `src/main.jff` con 8 módulos en bloques | `Universal Turing Machine.jff` |
| Cintas | 1 | 4 (código de M, cinta simulada, estado, auxiliar) |
| Codificación | la del proyecto CS 154 (Yazdankhah, 2018): w, transiciones `D…`, `F` y estados finales | tuplas (estado, leído, escrito, destino, movimiento) en ceros separados por `1`, `11` entre transiciones y `111` antes de w |
| ¿Codifica el blanco? | Sí: el símbolo 1 de Γ es siempre □ | No: los símbolos de la cinta solo pueden ser los que aparecen en w |
| ¿Codifica estados finales? | Sí, después de `F` | No: la máquina se considera "aceptada" cuando se detiene después de leer w |
| Salida | `A` o `R` al final de la cinta | estado final del bloque de la MTU |
| Pruebas incluidas | `test/test_batch.txt` (52 casos), reportes de errores corregidos | ejemplos en `Report.pdf` |

### Pruebas

JFLAP no se ejecutó dentro de este repositorio; las dos máquinas se importaron con el lector de bloques
del software (`src/jflap_bloques.py`), que reproduce las reglas de JFLAP: bloques guardados dentro del
archivo, transiciones de bloque que solo leen (dejan el símbolo y no mueven la cabeza), `~` (cualquier
símbolo; al escribir, el mismo que se leyó), `!x` (cualquiera menos x), `!` solo (cualquiera menos □) y
el movimiento S.

**lyhng.** De los 52 casos de `test_batch.txt`, 50 dan la respuesta que indica el archivo. Los otros dos
(`ad` y `bb` del reporte `bug_report_3.txt`) son de una máquina cuyo estado q1 es final y no tiene
transiciones: después de leer `a`, M se detiene en un estado final. Con la definición de Hopcroft et al.
(2007), que es la que usa el simulador, M **acepta** `ad`; la lista los marca como *R* porque su autor
esperaba que M leyera toda la entrada. Es decir, la MTU es correcta y la diferencia está en la lista. La
máquina resultó determinista (ninguna pareja estado-símbolo tiene dos transiciones), así que su ejecución
no depende de cómo JFLAP explore ramas.

**Copstein.** Con los cuatro ejemplos del reporte la ejecución determinista termina en el estado `G2`,
que no es final, incluso en los casos que el reporte marca como aceptados. Además la máquina tiene
transiciones que se traslapan (por ejemplo, en `F1` hay una para (cualquiera, 0) y otra para
(0, cualquiera)), así que en JFLAP funciona como no determinista. Explorando todas las ramas, los cuatro
ejemplos llegan a un estado final, también el que el reporte marca como "ejecución interrumpida". La
razón de fondo es que su codificación no puede describir el blanco ni los estados finales, así que no
sirve para las máquinas pedidas: los palíndromos y la suma necesitan escribir □ y distinguir aceptación
de rechazo.

**Selección: la MTU de lyhng** ([`automatas/practica9/mtu-yazdankhah.jff`](../../automatas/practica9/mtu-yazdankhah.jff),
copia sin cambios de `src/main.jff` del repositorio; el crédito está en [`ORIGEN.md`](../../automatas/practica9/ORIGEN.md)). Es de una cinta,
determinista, codifica cualquier MT de una cinta con movimientos L y R, y sus resultados coinciden con
los de la simulación directa en los 18 casos de la sección 2.4.

## 2.2 Esquema de codificación

Todos los elementos se escriben en **unario** (k unos para el elemento k) y se separan con `0`:

| Elemento | Regla | Ejemplo |
|---|---|---|
| Estados | el inicial es `1`, los demás `11`, `111`, … en cualquier orden | q0 = `1`, q6 = `1111111` |
| Símbolos de cinta | el blanco es siempre `1`; los demás `11`, `111`, … | □ = `1`, a = `11`, b = `111` |
| Movimientos | L = `1`, R = `11` (no hay S) | |
| Separador de campos | `0` | |
| Transición δ(q, x) = (p, y, d) | `D` + q `0` x `0` p `0` y `0` d | δ(q0, a) = (q1, □, R) → `D101101011` |
| Separador de transiciones | la `D` con la que empieza cada una | |
| Separador entre M y w | w va **antes** de la primera `D`; los estados finales van al final después de `F` | |
| Entrada w | código de cada símbolo separado por `0`; vacía si w = λ | `abba` → `1101110111011` |
| Estados finales | `F` + códigos separados por `0`; puede no haber ninguno | `F1111111` |

La cadena completa es:

```text
⟨M, w⟩ = w  D t₁  D t₂  …  D tₖ  F f₁ 0 f₂ …
```

Ejemplo del enunciado de la MTU: M con δ(q5, a) = (q5, b, R), δ(q5, b) = (q5, b, L),
δ(q5, □) = (q2, □, R), F = {q2} y w = ab:

```text
110111 D1011010111011 D1011101011101 D10101101011 F11
  w     δ(q5,a)        δ(q5,b)        δ(q5,□)      F
```

Observaciones:

- La codificación no incluye Σ. Al reconstruir M el software toma Σ = Γ − {□}.
- Los nombres de los estados y símbolos se pierden; al decodificar se usan q0, q1, … (en el orden de
  los códigos) y los nombres de Γ que se den en el orden de sus códigos (por ejemplo `B, a, b`).
- Un `0` repetido, un campo vacío, un movimiento distinto de `1` o `11`, una `D` después de `F` o un
  símbolo de w igual al blanco hacen que la cadena no sea una codificación válida.

## 2.3 Cómo trabaja la MTU

La MTU usa una sola cinta con todo junto. Durante la ejecución la cinta se ve así (caso del enunciado,
después de algunos ciclos):

```text
111 h 111 DX0YY0S0www011 NX0YY101011101 NX0Y01101011 F11 C1
└─w─┘ ↑   └──────────── transiciones marcadas ─────────┘ └F┘ └estado actual
      cabeza simulada
```

- `h` marca la posición de la cabeza de M dentro de w (va justo antes del símbolo que M está leyendo).
- `C` seguido del código del estado actual de M se agrega al final.
- Las demás letras son marcas temporales que se borran en cada ciclo: `X`, `Y` para los unos ya
  comparados, `N` para las transiciones descartadas, `S` y `w` para lo que se va a escribir, `f` y `z`
  al revisar los estados finales.

Los módulos de `main.jff` forman el ciclo de un paso de M:

| Módulo | Qué hace |
|---|---|
| `init` | Pone `h` antes del primer símbolo de w y escribe `C1` al final (estado inicial). |
| `find_state` | Compara el estado de cada transición `D q 0 …` con el que está después de `C`, uno por uno, marcando los unos con `X`. Las que no coinciden se marcan con `N`. |
| `find_input` | Entre las transiciones que quedan, compara el símbolo leído (el que sigue a `h`) con el segundo campo. Si encuentra una, sigue con `write_state`; si no queda ninguna, M no tiene transición y pasa a `final`. |
| `write_state` | Copia el estado destino (tercer campo) después de `C`. |
| `write_tape` | Reemplaza el símbolo que sigue a `h` por el cuarto campo. Como los códigos tienen distinta longitud, recorre el resto de la cinta para hacer espacio o cerrar el hueco. |
| `move_head` | Mueve `h` un símbolo a la izquierda o a la derecha según el quinto campo. Si sale de w, agrega un blanco (`1`) en ese extremo, así que la cinta de M crece hacia los dos lados. |
| `reset` | Quita las marcas `X`, `Y`, `N` y regresa al inicio para el siguiente paso. |
| `final` | Compara el estado actual con cada estado después de `F`. Escribe `A` si es final y `R` si no, y termina en el bloque `accept` o `reject`. |

Por lo tanto la MTU repite *buscar transición → escribir estado → escribir cinta → mover cabeza → limpiar*
hasta que `find_input` no encuentra transición. Si M nunca se detiene, la MTU tampoco: en ese caso el
simulador reporta *inconcluso* al llegar al límite de pasos.

En JFLAP los dos bloques de salida son finales y la respuesta se lee en la cinta. En el software solo el
bloque `accept` cuenta como estado de aceptación, para que el resultado de la MTU (*acepta*/*rechaza*)
se compare directamente con el de M.

## 2.4 Máquinas de prueba

Las tres máquinas están en [`automatas/practica9/`](../../automatas/practica9/) (`.jff` y
definición `.txt`). Las 18 codificaciones ⟨M, w⟩ están en
[`casos/practica9/codificaciones.txt`](../../casos/practica9/codificaciones.txt), un renglón por caso
con el formato `máquina | w | resultado esperado | ⟨M, w⟩`. Las tablas con la tupla, δ, los códigos, ⟨M⟩
y los seis casos de cada máquina están en [04-simulaciones.md](04-simulaciones.md).

| Máquina | Tipo | Idea |
|---|---|---|
| `palindromos` | Reconocedor de formato | Borra el primer símbolo, recorre hasta el final y borra el último si es igual; repite. Acepta cuando no queda nada o queda un símbolo. |
| `ceros-unos` | Lenguaje regular 0*1* | Avanza sobre ceros, luego sobre unos; acepta al llegar al blanco. Un 0 después de un 1 no tiene transición. |
| `suma-binaria` | Operación aritmética | Revisa que la entrada tenga la forma `[01]+ + [01]+`. Después repite: restar 1 a y (de derecha a izquierda), sumar 1 a x; cuando y era 0 la borra junto con `+` y deja x + y. Las entradas mal formadas no pasan la revisión y se rechazan. |

### Capturas de JFLAP

Las capturas de JFLAP de las tres máquinas y de la MTU van en
[`evidencias/practica9/jflap/`](../../evidencias/practica9/jflap/) con los nombres
`palindromos.png`, `ceros-unos.png`, `suma-binaria.png` y `mtu-<máquina>-<w>.png` (por ejemplo
`mtu-palindromos-abba.png`, abriendo `mtu-yazdankhah.jff` en modo transductor con la cadena del archivo
de codificaciones).
