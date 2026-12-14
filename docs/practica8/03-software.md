# Ejercicio 2. Simulación de máquinas de Turing en el software interactivo

Se agregó la sección **Turing** a la aplicación. Dibuja sobre el lienzo de la Práctica 5
(`LienzoInteractivo`, con arrastre de estados y resaltado). La lógica de la máquina está en módulos
que no dependen de Flet, y no se usan bibliotecas externas para simular ni para dibujar.

## Organización del código

| Archivo | Capa | Contenido |
|---|---|---|
| [`src/turing.py`](../../src/turing.py) | Modelo (sin Flet) | Máquina de una o varias cintas, lectura del formato `q0, a > q1, X, R`, validación, archivos de definición `.txt`, lectura y escritura de `.jff` (una y varias cintas) y cambio del movimiento S por R y L |
| [`src/simulacion_turing.py`](../../src/simulacion_turing.py) | Simulación (sin Flet) | Cinta que crece hacia ambos lados, paso a paso, descripciones instantáneas, límite de pasos, resultados acepta, rechaza e inconcluso, y reporte de varias entradas |
| [`src/universal.py`](../../src/universal.py) | Puntaje adicional (sin Flet) | Codificación binaria y máquina universal |
| [`src/app.py`](../../src/app.py) | Interfaz | Sección Turing (`vista_turing`) |
| [`scripts/maquinas_turing.py`](../../scripts/maquinas_turing.py) | Herramienta | Genera los `.jff`, las listas de casos y los reportes del Ejercicio 1 |

## 2.1 Definición de la máquina

En **Definir o editar la máquina** se captura cada elemento de la tupla:

| Campo | Ejemplo (393) |
|---|---|
| Estados | `q0, q1, q2, q3, q4` |
| Alfabeto de entrada Σ | `0, 1` |
| Alfabeto de cinta Γ | `0, 1, X, Y, B` |
| Blanco | `B` |
| Inicial | `q0` |
| Aceptación | `q4` |
| Cintas | `1` |
| Transiciones, una por renglón | `q0, 0 > q1, X, R` |

El formato de las transiciones es el de la práctica: `estado_actual, símbolo_cinta > estado_siguiente,
símbolo_escribir, dirección_movimiento`, con dirección L o R. Con varias cintas se escribe un símbolo y
un movimiento por cinta, separados por espacios (`s0, a B > s0, a a, R R`).

**Aplicar definición** valida la máquina antes de dibujarla. Si hay errores, los muestra todos juntos:

| Verificación | Mensaje |
|---|---|
| Cada símbolo leído o escrito pertenece a Γ | *La transición q0, 0 > q2, Z, R usa el símbolo 'Z', que no está en el alfabeto de cinta.* |
| El blanco pertenece a Γ y **no** a Σ | *El blanco 'B' no puede pertenecer al alfabeto de entrada.* |
| Σ ⊆ Γ | *El símbolo de entrada 'c' no está en el alfabeto de cinta.* |
| **No hay dos transiciones para el mismo estado y el mismo símbolo** | *Hay dos transiciones para el estado q0 con 0: q0, 0 > q1, X, R y q0, 0 > q2, Z, R.* |
| Movimiento L o R en una cinta | *La transición … tiene el movimiento 'S'; use L o R.* |
| Estados definidos e inicial y de aceptación en Q | *… usa el estado 'z', que no está definido.* |
| Formato del renglón | *Renglón 3: se esperaba 'estado, símbolo > destino, escribe, movimiento'…* |

**Importar desde JFLAP.** La lista de archivos muestra las definiciones `.txt` y los `.jff` de tipo
*turing*. Al cargar un `.jff`:

- **el blanco**: JFLAP lo guarda como una celda vacía (□) y el software lo convierte en el blanco B;
- **el alfabeto Σ**: el `.jff` no lo guarda. Se toma del `.txt` del mismo nombre si existe; si no, se
  propone con los símbolos leídos que parecen de entrada y se puede corregir en el editor;
- **el movimiento S**: en una cinta, se cambia por R y L con un estado auxiliar (ver el
  [Ejercicio 1a](01-maquinas-una-cinta.md#movimiento-s)).

**Guardar .txt y .jff** escribe la máquina en `salidas/turing/`. El `.jff` lleva las posiciones del
lienzo.

## 2.2 Simulación gráfica

- **Entrada**: se escribe la cadena (λ es la vacía) y se pulsa **Iniciar**.
- **Avance**: los botones **|◀ ◀ ▶ ▶|** van al inicio, retroceden un paso, avanzan un paso o van al
  final. **Ejecutar de corrido** avanza solo, un paso cada 0.12 s, hasta que la máquina se detiene o
  se pulsa ⏸.
- **En cada paso** se muestran:
  - el **estado actual**;
  - la **operación**: el símbolo leído, el **símbolo escrito** y el **movimiento** («lee 0, escribe X y
    mueve a la derecha»), y la transición usada;
  - la **cinta**, con la celda de la cabeza resaltada en naranja y marcada con ^. Debajo de cada celda
    está su posición. La cinta **crece hacia ambos lados**: cuando la cabeza llega a una celda que no
    existía, se agrega en blanco, y las posiciones pueden ser negativas. Con varias cintas, se dibuja
    una fila por cinta.
- **El diagrama**:
  - cada transición tiene la etiqueta `leído ; escrito, movimiento`, como en JFLAP, con varias
    transiciones entre los mismos estados en renglones;
  - se resaltan el **estado** y la **transición** del paso actual;
  - los estados se pueden arrastrar.
- **Descripciones instantáneas**: debajo está la sucesión del recorrido hasta el paso actual, en la
  forma X₁⋯Xᵢ₋₁ q Xᵢ⋯Xₙ, con la actual en naranja.
- **Límite de pasos**: se configura junto a la entrada (1 000 por omisión). Si se alcanza sin que la
  máquina se detenga, el resultado es **inconcluso**, no rechazo: *«La máquina no se detuvo en 1000
  pasos: resultado INCONCLUSO»*.

## 2.3 Verificación y reporte

**Criterio de resultado:**

| Resultado | Cuándo |
|---|---|
| **acepta** | La máquina se detiene en un estado de aceptación |
| **rechaza** | La máquina se detiene en un estado que no es de aceptación, o la entrada tiene un símbolo fuera de Σ |
| **inconcluso** | La máquina no se detuvo dentro del límite de pasos |

En **Procesar varias entradas** se escriben las entradas separadas por comas y se pulsa **Procesar**.
La tabla muestra, para cada una:

- el resultado;
- el número de pasos;
- el contenido final de la cinta (en las máquinas multicinta, el de la última cinta, donde queda la
  salida).

Abajo aparece un resumen. **Guardar reporte** lo escribe en `salidas/turing/reporte-<nombre>.md`. Al
cargar una máquina del Ejercicio 1, la lista se llena con las entradas que se probaron en JFLAP.

## 2.4 Pruebas automatizadas

`tests/test_turing.py` (197 pruebas):

| Qué cubre | Pruebas |
|---|---|
| **Máquinas del Ejercicio 1 con las mismas cadenas que en JFLAP**: cada renglón de `casos/practica8/*.txt` (resultado y cinta final) | `test_coincide_con_los_casos_de_jflap` (114 casos) |
| Cada máquina que reconoce un lenguaje, contra un verificador escrito a mano, en **todas** las cadenas hasta longitud 7 u 8 | `test_reconocedoras_coinciden_con_el_lenguaje` |
| Cada máquina que calcula, contra la función calculada en Python, en todas las entradas hasta longitud 6 a 14 | `test_funciones_calculan_bien`, `test_operaciones_unarias_y_entradas_mal_formadas` |
| Las generadoras muestran las primeras cinco cadenas | `test_generador_de_pares_de_a`, `test_generador_lexicografico` |
| **Ampliación de la cinta por ambos lados**: posiciones negativas y descripciones instantáneas exactas | `test_cinta_crece_hacia_ambos_lados`, `test_cinta_se_amplia_al_llegar_a_un_blanco` |
| **Validación de las transiciones**: símbolo fuera de Γ, blanco en Σ, Σ ⊄ Γ, transición repetida, movimiento inválido, estados no definidos, formato | `test_validacion` (10 casos), `test_formato_invalido` |
| **Máquina que nunca se detiene → inconcluso**, y límite configurable | `test_maquina_que_nunca_se_detiene_es_inconclusa`, `test_limite_configurable` |
| Archivos: `.jff` de una y dos cintas de ida y vuelta, blanco como celda vacía, importación con S, Σ propuesto, `.jff` y listas al día | `test_jff_*`, `test_importar_*`, `test_archivos_al_dia` |
| Máquina universal | `test_codificacion_*`, `test_universal_*` |

Todas las pruebas, incluidas las de prácticas anteriores, aprueban con Python 3.11, 3.12 y 3.13 en la
integración continua (`.github/workflows/pruebas.yml`).

## Capturas del software en funcionamiento

**Reactivo 393 y su tabla δ.** Se arrastró q4 hacia abajo para que no se enciman las etiquetas:

![Tabla de transición](../../evidencias/practica8/sw-01-393-tabla-delta.png)

**Paso 5 de `0110` en el 393.** Estado q0, transición `X ; X, R` resaltada, cinta con la cabeza sobre
Y (posición 1) y las primeras seis descripciones instantáneas:

![Paso 5](../../evidencias/practica8/sw-02-393-paso5.png)

**`0110` aceptada en q4:**

![Acepta](../../evidencias/practica8/sw-03-393-acepta.png)

**`011` rechazada.** La máquina se queda en q1 buscando un 1 que ya no existe:

![Rechaza](../../evidencias/practica8/sw-04-393-rechaza.png)

**Reactivo 399 con `111`.** La cinta creció hasta la posición −5 por la izquierda, donde quedó el
contador. Resultado `11`:

![Función unario a binario](../../evidencias/practica8/sw-05-399-funcion.png)

**Reactivo 402.** El generador no se detiene: al llegar al límite de 900 pasos el resultado es
**inconcluso**, y la cinta muestra las primeras cinco cadenas:

![Inconcluso](../../evidencias/practica8/sw-06-402-inconcluso.png)

**Reactivo 404 importado desde su `.jff`** y simulado con `1101`, que da `0100`:

![Importado de JFLAP](../../evidencias/practica8/sw-07-404-importado-jff.png)

**Validación.** Se agregó `q0, 0 > q2, Z, R` a la máquina 393. Se reportan los dos errores: Z no está
en Γ, y ya había otra transición para (q0, 0):

![Validación](../../evidencias/practica8/sw-09-validacion.png)

**Reactivo 408 con dos cintas**, paso 2 de `aba`: una fila por cinta y la operación de cada cabeza:

![Dos cintas](../../evidencias/practica8/sw-10-408-dos-cintas.png)
