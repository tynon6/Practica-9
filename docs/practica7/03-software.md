# Ejercicio 2. Extensión del software interactivo

Se agregó la sección **Equivalencia** a la aplicación. Reutiliza el modelo y el simulador de autómatas
de pila de la Práctica 6, el lienzo interactivo de la Práctica 5 y el dibujo de la pila. Toda la lógica
de gramáticas, conversiones y comparación está en módulos que no dependen de Flet.

## Organización del código

| Archivo | Capa | Contenido |
|---|---|---|
| [`src/gramatica_libre.py`](../../src/gramatica_libre.py) | Modelo (sin Flet) | Gramáticas independientes del contexto: lectura de texto y `.jff`, validación, anulables, generadoras, alcanzables, simplificación, **analizador de Earley**, árbol y derivación por la izquierda |
| [`src/conversion_pila.py`](../../src/conversion_pila.py) | Conversión (sin Flet) | GIC a ADP (`gic_a_adp`, `fng_a_adp`), ADP a GIC (`adp_a_gic`), cambio de criterio (`a_pila_vacia`), normalización para JFLAP (`normalizar_jflap`), poda segura, colores y números |
| [`src/comparacion.py`](../../src/comparacion.py) | Comparación (sin Flet) | Resultado de cada modelo por cadena (acepta, rechaza o inconcluso), veredicto por renglón y reporte en Markdown |
| [`src/automata_pila.py`](../../src/automata_pila.py), [`src/simulacion_pila.py`](../../src/simulacion_pila.py) | Práctica 6 | Mismo modelo y mismo simulador. Se agregaron `clasificar` (acepta, rechaza o inconcluso) y el parámetro opcional `descartar` de `simular` para la poda |
| [`src/disposicion.py`](../../src/disposicion.py), [`src/dibujo.py`](../../src/dibujo.py) | Dibujo | Cada renglón de una etiqueta puede tener su propio color; el lienzo se recorre y crece para que las etiquetas largas no queden fuera |
| [`src/app.py`](../../src/app.py) | Interfaz | Sección Equivalencia (`vista_equivalencia`) |
| [`scripts/equivalencia.py`](../../scripts/equivalencia.py) | Herramienta | Genera los `.jff` derivados y los reportes en Markdown del Ejercicio 1 |

## 2.1 Definición y conversión

### Introducir una gramática

En **Modelo de partida → Gramática**, la gramática se elige de la lista (`.txt` de `gramaticas/` o
`.jff` de tipo *grammar*) o se escribe en el cuadro de texto, un renglón por variable:

```
S -> aSB | bA | b | d
A -> bA | b
B -> c
```

- La flecha puede ser `->`, `→` o `::=` (la del reactivo 377).
- λ se escribe `λ`, `ε`, `ϵ`, `eps` o se deja vacía la alternativa.
- Las variables son letras mayúsculas o nombres entre corchetes o ángulos (`[q,Z,p]`, `<expr>`), como
  en BNF. Los demás caracteres son terminales.
- **El lado izquierdo debe ser una sola variable.** Si no lo es, el software lo indica con el número
  de renglón: *«Renglón 1: el lado izquierdo debe ser una sola variable»*.

**Convertir a ADP** construye el autómata con `gic_a_adp`. El autómata es un `AutomataPila` de la
Práctica 6, así que se simula con el mismo código.

### Correspondencia entre producciones y transiciones

La tabla *Correspondencia entre producciones y transiciones* muestra cada transición con su número y
su color, su clase y su origen:

| Clase | Origen | Transición |
|---|---|---|
| Transición inicial | coloca S sobre Z | `q0 --λ, Z ; SZ--> q1` |
| Producción | una por cada A → α | `q1 --λ, A ; α--> q1` (**transición λ**) |
| Lectura de terminal | una por cada terminal | `q1 --a, a ; λ--> q1` |
| Salida | saca Z y acepta | `q1 --λ, Z ; λ--> q2` |

Arriba de la tabla se indica el **criterio de aceptación**: el autómata acepta por pila vacía y, como la
salida lleva al estado final q2, también por estado final.

En el lienzo, cada renglón de las etiquetas tiene el número y el color de su transición. Así, por
ejemplo, la producción 🟧 2 de la tabla es el renglón naranja `2: λ, S ; aSB` del bucle de q1.

## 2.2 Simulación y comparación

### Analizador de la gramática

Para saber si la gramática genera una cadena se usa el **analizador de Earley** (Earley, 1970), con
el ajuste de Aycock y Horspool (2002) para variables anulables. Funciona con cualquier gramática
independiente del contexto, sin pasarla antes a una forma normal: con producciones λ, con ciclos
unitarios como S → E, E → S del reactivo 378, y con recursión por la izquierda como S → S0 del 380.

Si la cadena se acepta, se reconstruye un árbol de derivación a partir de la tabla de Earley y se
muestra la **derivación por la izquierda**, por ejemplo:

```
S => bA => bbA => bbb
```

El analizador no usa el autómata, así que su resultado es independiente del simulador. Las pruebas lo
comparan con verificadores escritos a mano para cada lenguaje y con una búsqueda por fuerza bruta.

### Simulación en el lienzo

Debajo de la comparación está la simulación paso a paso del autómata elegido en *Autómata en el lienzo
y en la simulación*. Si se partió de un autómata, se puede elegir entre el **ADP de la gramática** y el
**ADP original**. Igual que en la Práctica 6:

- **|◀ ◀ ▶ ▶|** avanzan o retroceden una transición;
- se resaltan el estado y la transición usada;
- se muestran el número y el color de la transición, el estado, la **entrada pendiente**, el **tope**
  y el **contenido de la pila**, con la pila dibujada en vertical y el tope resaltado;
- la tabla del recorrido crece paso a paso, con el número y el color de cada transición;
- en el ADP de una gramática se muestra además la **forma sentencial**: la parte leída más la pila sin
  el fondo, leída desde el tope. Coincide en cada paso con la derivación por la izquierda que sigue el
  autómata.

### Alternativas, transiciones λ y aceptación

El simulador explora **todas** las alternativas cuando hay varias transiciones aplicables. En el ADP
de una gramática esto pasa en cada variable con varias producciones. La búsqueda va por niveles y no
repite configuraciones. Las transiciones λ no avanzan en la entrada.

La cadena se acepta si **al menos un recorrido** consume toda la entrada y cumple el criterio. En el
recorrido paso a paso se muestra el que acepta o, si la cadena se rechaza, el que llegó más lejos.

### Reporte por cadena

En *Comparación de resultados por cadena*:

1. Escribir las cadenas separadas por comas (λ es la vacía). Al cargar un caso, se llenan con su lista
   de `casos/practica7/`.
2. Pulsar **Comparar**.

Cada modelo da uno de tres resultados:

| Resultado | Significado |
|---|---|
| **acepta** | Algún recorrido (o derivación) acepta la cadena |
| **rechaza** | Se exploraron todas las alternativas y ninguna acepta |
| **inconcluso** | No se encontró aceptación, pero se alcanzó un límite de exploración (400 niveles, 20 000 configuraciones o una pila de más de 2·\|w\| + 20 símbolos), así que no se puede afirmar que la rechace |

Y cada renglón tiene un veredicto:

| Veredicto | Cuándo |
|---|---|
| **coinciden** | Todos los resultados son concluyentes e iguales |
| **discrepancia** | Hay un *acepta* y un *rechaza*: **esto refuta la equivalencia** |
| **sin decidir** | Los resultados concluyentes coinciden, pero algún modelo quedó inconcluso |

Al final se muestra un resumen. Las coincidencias **respaldan** los casos probados; lo que **justifica**
la equivalencia para todas las cadenas es la construcción. **Guardar reporte** escribe el reporte en
`salidas/equivalencia/<nombre>.md`, con la gramática, la tabla de correspondencia y los resultados.

### Poda segura

En una gramática con recursión por la izquierda, como S → S0 en el reactivo 380, el ADP puede aplicar
la misma transición λ sin fin. Las cadenas rechazadas quedan **inconclusas**, como se ve en la captura
*sin poda*. La casilla **Poda segura en el ADP de la gramática** descarta una configuración cuando en
la pila hay más terminales y variables no anulables que entrada pendiente:

- cada terminal de la pila se tiene que leer;
- cada variable no anulable produce al menos un terminal.

Por eso esas configuraciones nunca aceptan. La poda no cambia ningún resultado concluyente; solo
convierte inconclusos en rechazos.

## 2.3 Pruebas automatizadas

| Archivo | Pruebas | Qué verifica |
|---|---|---|
| `tests/test_gramatica_libre.py` | 32 | Lectura con `->`, `→` y `::=`; λ con sus sinónimos; variables entre corchetes; **error si el lado izquierdo no es una sola variable**; `.jff` de ida y vuelta, con renombrado a letras y límite de 26 variables; anulables, generadoras y alcanzables; simplificación sin cambio de lenguaje. **Analizador de Earley contra verificadores escritos a mano** de aⁿbⁿ, cadenas balanceadas y los reactivos 377, 378 y 379, en todas las cadenas hasta longitud 6 a 10, y contra **fuerza bruta** en el 380. Cada paso de la **derivación por la izquierda** usa una producción de la gramática y termina en la cadena. Ciclos unitarios sin ciclarse |
| `tests/test_conversion_pila.py` | 153 | **GIC a ADP**: una transición inicial, una por producción, una por terminal y la salida, con números consecutivos; la producción λ solo saca la variable; renombrado de variables largas y de Z; la GIC y su ADP aceptan lo mismo en todas las cadenas hasta longitud 5 a 8 en los reactivos 377 a 380. La FNG produce un autómata que lee al expandir. **ADP a GIC**: \|Q\|ᵏ producciones por transición; el ADP y su gramática aceptan lo mismo en 368, 369, el ejemplo de clase, el puntaje adicional y tres autómatas de la Práctica 6, incluido uno que acepta por estado final y uno que no saca símbolos. **Normalización para JFLAP** con sus restricciones y sin cambio de lenguaje. **Comparación**: los tres modelos del ejemplo de clase aceptan λ, `ab` y `aabb` y rechazan `abab` y `aabbab`; **cada cadena de `casos/practica7/` da en todos los modelos el resultado de JFLAP** (109 casos); veredictos coinciden, discrepancia y sin decidir; la recursión por la izquierda sin poda queda **inconclusa**; la poda no cambia resultados; los `.jff` del repositorio coinciden con los que genera el script |

Todas las pruebas, incluidas las de prácticas anteriores, aprueban con Python 3.11, 3.12 y 3.13 en la
integración continua (`.github/workflows/pruebas.yml`) y en los contenedores del curso.

### Comparación con JFLAP

Los archivos de `casos/practica7/` tienen, para cada cadena, el resultado que debe dar JFLAP:

- **Multiple Run** en los autómatas (criterio *empty stack*);
- **Multiple Brute Force Parse** en las gramáticas.

La prueba `test_todos_los_modelos_coinciden_con_jflap` verifica que todos los modelos del software den
ese mismo resultado. Al capturar las pantallas de JFLAP del Ejercicio 1 se confirma que JFLAP coincide
con la lista.

## Puntaje adicional: conversión inversa en el software

Con **Modelo de partida → Autómata de pila**, el software convierte el autómata en gramática con
`adp_a_gic` y muestra en *ADP de partida y gramática obtenida*:

1. las transiciones numeradas y coloreadas, con las producciones [p,X,q] que aporta cada una y cuántas
   quedan después de simplificar;
2. las producciones del símbolo inicial;
3. las variables que no generan cadenas y las inalcanzables, que se eliminan;
4. la gramática simplificada, con cada producción marcada con el número y el color de su transición y
   con los nombres cortos que se pasan al editor.

La gramática obtenida se convierte de nuevo en autómata, así que la comparación incluye **tres
modelos**: ADP original, GIC obtenida y ADP de la GIC.

**Tratamiento del criterio de aceptación.** La construcción de variables [p,X,q] describe lo que vacía
la pila, así que necesita un autómata que acepte **por pila vacía**:

- **Si el autómata de entrada acepta por pila vacía**, se usa tal cual.
- **Si acepta por estado final**, primero se construye un equivalente por pila vacía con `a_pila_vacia`
  (Hopcroft et al., 2007, sección 6.2.4):
  1. un estado inicial nuevo pone un **fondo nuevo** debajo del símbolo inicial, para que vaciar la pila
     del autómata original no cuente como aceptación;
  2. desde cada estado final, transiciones λ llevan a un **estado de vaciado** que saca todos los
     símbolos, incluido el fondo nuevo.

  Así, la pila se vacía exactamente cuando el original llega a un estado final con toda la entrada
  leída.
- **Si alguna transición no saca exactamente un símbolo**, se reparte antes con `un_simbolo_por_tope`.

Las notas de la conversión indican qué ajustes se aplicaron. Las pruebas lo comprueban con `anbn` de
la Práctica 6, que acepta por estado final, y con `palindromos-par`, que tiene transiciones que no
sacan nada.

## Capturas del software en funcionamiento

**GIC a ADP del reactivo 377:** gramática, tabla de correspondencia y autómata con los renglones del
bucle coloreados según la tabla. Abajo, la comparación de las 16 cadenas:

![GIC a ADP del reactivo 377](../../evidencias/practica7/sw-01-gic-377-conversion.png)

**Simulación de `bbb` en el ADP del 377, paso 4:** transición 🟪 6 (A → bA), entrada pendiente `bb`,
pila `ZAb` con `b` en el tope, forma sentencial `bbA` y la derivación de Earley `S => bA => bbA =>
bbb`:

![Simulación paso a paso](../../evidencias/practica7/sw-02-gic-377-simulacion.png)

**ADP a GIC del ejemplo de clase:** producciones que aporta cada transición, simplificación y
gramática con nombres cortos:

![ADP a GIC](../../evidencias/practica7/sw-03-clase-adp-a-gic.png)

**Paso 9 de `aaabbb` en el ADP de la gramática del ejemplo de clase**, con la forma sentencial
`aaabDDF`:

![ADP de la GIC](../../evidencias/practica7/sw-04-clase-adp-de-la-gic-paso9.png)

**El mismo `aaabbb` en el ADP original:** se acepta con la pila vacía:

![ADP original](../../evidencias/practica7/sw-05-clase-adp-original-aceptada.png)

**Reactivo 368:** conversión a gramática con las producciones de cada transición:

![ADP a GIC del 368](../../evidencias/practica7/sw-06-lista6-368-adp-a-gic.png)

**Reactivo 368:** autómata original dibujado como en la Lista 6 y comparación de los tres modelos:

![Tres modelos del 368](../../evidencias/practica7/sw-07-lista6-368-tres-modelos.png)

**Reactivo 380 con poda:** todas las cadenas decididas:

![380 con poda](../../evidencias/practica7/sw-08-lista6-380-con-poda.png)

**Reactivo 380 sin poda:** las cadenas rechazadas quedan **inconclusas** por la recursión por la
izquierda, y el veredicto es *sin decidir*:

![380 sin poda](../../evidencias/practica7/sw-09-lista6-380-sin-poda-inconcluso.png)
