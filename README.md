**[English version ↓](#english-version)**

# Práctica 9

## Datos generales

- **Unidad de Aprendizaje:** Teoría de la Computación
- **Carrera:** Ingeniería en Sistemas Computacionales
- **Profesor:** Gabriel Hurtado Aviles
- **Fecha de entrega:** la indicada en Classroom

## Nombre del alumno

- Ángel Saúl Hernández Aguilar

---

## Contenido de la práctica

**Máquina de Turing universal: análisis de simuladores de AFD, selección y documentación de una MTU en
JFLAP y extensión del software interactivo para recibir ⟨M, w⟩ y ejecutar la MTU.**

| Ejercicio | Documento | Archivos |
|---|---|---|
| 1. Análisis de las máquinas que simulan AFD; ¿son universales? | [docs/practica9/01-analisis-repositorios.md](docs/practica9/01-analisis-repositorios.md) | |
| 1. Reactivo 461 de la Lista 8 (demostración y algoritmo) | [docs/practica9/02-ejercicio-461.md](docs/practica9/02-ejercicio-461.md) | `src/afd_codigo.py` |
| 2. Selección de la MTU, esquema de codificación y funcionamiento | [docs/practica9/03-mtu-y-codificacion.md](docs/practica9/03-mtu-y-codificacion.md) | [`automatas/practica9/mtu-yazdankhah.jff`](automatas/practica9/mtu-yazdankhah.jff) |
| 2. Tres máquinas de prueba y 18 simulaciones | [docs/practica9/04-simulaciones.md](docs/practica9/04-simulaciones.md) | [`automatas/practica9/`](automatas/practica9/) · [`casos/practica9/codificaciones.txt`](casos/practica9/codificaciones.txt) |
| 3. Entrada ⟨M, w⟩, ejecución de la MTU y pruebas en el software | [docs/practica9/05-software.md](docs/practica9/05-software.md) | `src/codificacion_mtu.py`, `src/jflap_bloques.py`, `src/app.py` |
| Conclusiones y referencias (APA) | [docs/practica9/06-conclusiones-y-referencias.md](docs/practica9/06-conclusiones-y-referencias.md) | |

### Índice de evidencias

| Evidencia | Ubicación |
|---|---|
| Representación del AFD, procesamiento y respuesta sobre la universalidad | [Ejercicio 1](docs/practica9/01-analisis-repositorios.md) |
| Demostración del reactivo 461 | [Reactivo 461](docs/practica9/02-ejercicio-461.md) |
| Esquema de codificación y funcionamiento de la MTU | [Ejercicio 2](docs/practica9/03-mtu-y-codificacion.md) |
| Descripción, tabla δ, ⟨M⟩ y tabla de seis entradas de cada máquina | [Simulaciones](docs/practica9/04-simulaciones.md) |
| MTU y máquinas en `.jff` | [`automatas/practica9/`](automatas/practica9/) |
| Las 18 codificaciones ⟨M, w⟩ | [`casos/practica9/codificaciones.txt`](casos/practica9/codificaciones.txt) |
| Capturas de JFLAP | [`evidencias/practica9/jflap/`](evidencias/practica9/jflap/) |
| Capturas del simulador: decodificación, paso a paso de la MTU, comparación, suma y error de formato | [`evidencias/practica9/`](evidencias/practica9/) · descritas en el [Ejercicio 3](docs/practica9/05-software.md#capturas-del-software-en-funcionamiento) |
| Resultados de las pruebas | [Pruebas del Ejercicio 3](docs/practica9/05-software.md#33-pruebas-automatizadas) y pestaña **Actions** |

Herramienta de apoyo: [`scripts/codificaciones.py`](scripts/codificaciones.py) genera los `.jff` de las
tres máquinas, el archivo de codificaciones y las tablas de las simulaciones.

Prácticas anteriores: [docs/practica8/](docs/practica8/) · [docs/practica7/](docs/practica7/) ·
[docs/practica6/](docs/practica6/) · [docs/practica5/](docs/practica5/) · [docs/practica4/](docs/practica4/).

---

## Cómo usar el software

### Requisitos

- Python 3.11, 3.12 o 3.13, **o** Docker Desktop.
- Git, o descargar el repositorio desde **Code → Download ZIP**.

### Opción 1. En tu computadora

Windows (PowerShell), desde la carpeta del repositorio:

```powershell
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src\app.py
```

Linux o macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src/app.py
```

`flet[all]` agrega el componente de escritorio y abre la aplicación en una ventana. Para abrirla en el
navegador, en PowerShell ejecuta `$env:FLET_FORCE_WEB_SERVER="true"` (en Linux:
`export FLET_FORCE_WEB_SERVER=true`) antes de `python src/app.py` y abre <http://localhost:8550>.

### Opción 2. Con Docker

Desde la carpeta `entorno/`:

```bash
docker compose build
docker compose up py312
```

Abre <http://localhost:8550>. Los detalles, los requisitos y la solución de problemas están en
[DOCKER.md](DOCKER.md).

### Opción 3. Desde GitHub, sin instalar nada

En la página del repositorio: **Code → Codespaces → Create codespace on main**. Al terminar de preparar
el entorno, ejecuta `python src/app.py` en la terminal y abre el puerto 8550 cuando aparezca el aviso.

### Cargar autómatas

El software no abre un diálogo para elegir archivos de tu computadora, porque también funciona en el
navegador y en contenedores. Para usar un archivo tuyo, cópialo a `automatas/` y pulsa **↻** junto a
la lista de archivos de la sección. Las secciones de autómatas finitos solo muestran autómatas
finitos, las secciones **Pila** y **Equivalencia** muestran autómatas de pila (`.jff` de tipo *pda* o `.json` de pila), **Equivalencia** también muestra gramáticas (`.txt` de `gramaticas/` o `.jff` de tipo *grammar*), y
**Turing** muestra máquinas de Turing (definiciones `.txt` y `.jff` de tipo *turing*).

Todo lo que exporta el software se guarda en `salidas/`.


### Sección Turing (Práctica 8)

1. En la barra lateral, abre **Turing**. Se carga la máquina del reactivo 393 como ejemplo.
2. Para usar otra, elígela en la lista (definiciones `.txt` o `.jff` de JFLAP) y pulsa **Cargar**, o
   abre **Definir o editar la máquina** y escribe los estados, Σ, Γ, el blanco, el estado inicial, los
   de aceptación y una transición por renglón con el formato `q0, a > q1, X, R`. Luego pulsa
   **Aplicar definición**: si un símbolo no está en Γ, si el blanco está en Σ o si hay dos
   transiciones para el mismo estado y símbolo, el software lo indica. **Guardar .txt y .jff** lo
   guarda en `salidas/turing/`.
3. Escribe una entrada, ajusta el **límite de pasos** y pulsa **Iniciar**. Avanza o retrocede con
   **◀ ▶**, salta con **|◀ ▶|** o pulsa **Ejecutar de corrido**. En cada paso se muestran el estado, la
   operación (símbolo escrito y movimiento), la cinta con la cabeza resaltada, el estado y la
   transición en el diagrama, y las descripciones instantáneas. Si se alcanza el límite, el resultado
   es *inconcluso*.
4. En **Procesar varias entradas**, escribe las entradas separadas por comas y pulsa **Procesar**: cada
   una da *acepta*, *rechaza* o *inconcluso*, con el número de pasos y la cinta final. **Guardar
   reporte** lo escribe en `salidas/turing/`.
5. En **Máquina de Turing universal**, **Codificar la máquina con la entrada** muestra el código
   binario M111w y **Ejecutar en la MTU** lo ejecuta solo a partir del código.

Las secciones **Equivalencia** (Práctica 7), **Pila** (Práctica 6) y **Visualizar** (Práctica 5) siguen
disponibles.

### Funciones nuevas: sección Universal

1. En la barra lateral, abre **Universal**. Se carga el primer caso (palíndromos con `abba`).
2. Elige otro en **Caso de prueba** y pulsa **Cargar caso**, o escribe tu propia cadena ⟨M, w⟩ en el
   campo grande. En **Nombres de Γ** escribe los símbolos en el orden de sus códigos, empezando por el
   blanco (por ejemplo `B, a, b`); puedes dejarlo vacío.
3. Pulsa **Decodificar**: aparecen la tupla de M, el diagrama y la tabla δ. Si la cadena está mal
   formada, se muestra el error con su posición y una marca `^` en el fragmento.
4. Pulsa **Ejecutar M directamente y en la MTU**: se comparan el resultado, los pasos y la cinta final
   de las dos ejecuciones. Ajusta los límites de pasos si hace falta.
5. En **Paso a paso de la MTU**, pulsa **Reiniciar** y avanza con **+1** … **+10000** o **Hasta
   detenerse**. Se muestran el estado, la posición de la cabeza, la cinta y los últimos pasos.

La sección **Turing** también puede abrir `.jff` con bloques, como la MTU.

### Ejecutar las pruebas

```bash
pytest -q
```

En Docker: `docker compose run --rm py311 pytest -q` (y `py312`, `py313`). En GitHub, la pestaña
**Actions** las ejecuta con Python 3.11, 3.12 y 3.13 en cada *push*.

Las pruebas de esta práctica decodifican los 18 casos de `casos/practica9/codificaciones.txt`, los
ejecutan directamente y en la MTU y revisan que las codificaciones mal formadas se rechacen. Para ver las
tablas o volver a generar los archivos:

```bash
python scripts/codificaciones.py
python scripts/codificaciones.py --archivos
```

---

## Estructura del repositorio

```
.
├── README.md  DOCKER.md  requirements.txt  pytest.ini  main.py  pyproject.toml
├── .github/workflows/pruebas.yml     pruebas en Python 3.11, 3.12 y 3.13
├── entorno/                          Dockerfile y compose.yml
├── src/
│   ├── lenguajes.py  automata.py  formatos.py  conversiones.py  expresiones.py  ...
│   ├── automata_pila.py  simulacion_pila.py  gramatica_libre.py  conversion_pila.py  comparacion.py
│   ├── turing.py                     maquina de Turing y archivos .txt/.jff (sin Flet)
│   ├── simulacion_turing.py          cinta, pasos, descripciones instantaneas y reporte (sin Flet)
│   ├── universal.py                  codificacion binaria y maquina universal (sin Flet)
│   ├── codificacion_mtu.py           codificacion <M, w> de la MTU, validacion y comparacion (sin Flet)
│   ├── jflap_bloques.py              importar .jff con bloques y comodines de JFLAP (sin Flet)
│   ├── afd_codigo.py                 decisor del reactivo 461 (sin Flet)
│   ├── disposicion.py  dibujo.py     posiciones y dibujo en el lienzo
│   └── app.py                        interfaz
├── tests/                            pruebas con pytest
├── automatas/practica9/              MTU y maquinas de prueba (.jff y definiciones .txt)
├── casos/practica9/                  las 18 codificaciones <M, w>
├── scripts/                          codificaciones.py, maquinas_turing.py, equivalencia.py, ...
├── docs/practica9/                   reporte de la Practica 9
└── evidencias/practica9/             capturas del software y de JFLAP
```

---

<a id="english-version"></a>

# English version

# Lab 9

## General information

- **Course:** Theory of Computation
- **Degree program:** Computer Systems Engineering
- **Professor:** Gabriel Hurtado Aviles
- **Due date:** as posted in Classroom

## Student

- Ángel Saúl Hernández Aguilar

---

## Lab contents

**Universal Turing machine: analysis of DFA simulators, selection and documentation of a UTM in JFLAP,
and extension of the interactive software to take ⟨M, w⟩ and run the UTM.**

| Exercise | Document | Files |
|---|---|---|
| 1. Analysis of the machines that simulate DFAs; are they universal? | [docs/practica9/01-analisis-repositorios.md](docs/practica9/01-analisis-repositorios.md) | |
| 1. Problem 461 of List 8 (proof and algorithm) | [docs/practica9/02-ejercicio-461.md](docs/practica9/02-ejercicio-461.md) | `src/afd_codigo.py` |
| 2. UTM selection, encoding scheme and how it works | [docs/practica9/03-mtu-y-codificacion.md](docs/practica9/03-mtu-y-codificacion.md) | [`automatas/practica9/mtu-yazdankhah.jff`](automatas/practica9/mtu-yazdankhah.jff) |
| 2. Three test machines and 18 simulations | [docs/practica9/04-simulaciones.md](docs/practica9/04-simulaciones.md) | [`automatas/practica9/`](automatas/practica9/) · [`casos/practica9/codificaciones.txt`](casos/practica9/codificaciones.txt) |
| 3. ⟨M, w⟩ input, UTM execution and tests in the software | [docs/practica9/05-software.md](docs/practica9/05-software.md) | `src/codificacion_mtu.py`, `src/jflap_bloques.py`, `src/app.py` |
| Conclusions and references (APA) | [docs/practica9/06-conclusiones-y-referencias.md](docs/practica9/06-conclusiones-y-referencias.md) | |

### Evidence index

| Evidence | Location |
|---|---|
| DFA representation, processing and the answer on universality | [Exercise 1](docs/practica9/01-analisis-repositorios.md) |
| Proof for problem 461 | [Problem 461](docs/practica9/02-ejercicio-461.md) |
| Encoding scheme and how the UTM works | [Exercise 2](docs/practica9/03-mtu-y-codificacion.md) |
| Description, δ table, ⟨M⟩ and six-input table for each machine | [Simulations](docs/practica9/04-simulaciones.md) |
| UTM and machines as `.jff` | [`automatas/practica9/`](automatas/practica9/) |
| The 18 ⟨M, w⟩ encodings | [`casos/practica9/codificaciones.txt`](casos/practica9/codificaciones.txt) |
| JFLAP screenshots | [`evidencias/practica9/jflap/`](evidencias/practica9/jflap/) |
| Simulator screenshots: decoding, UTM step by step, comparison, addition and format error | [`evidencias/practica9/`](evidencias/practica9/) · described in [Exercise 3](docs/practica9/05-software.md#capturas-del-software-en-funcionamiento) |
| Test results | [Exercise 3 tests](docs/practica9/05-software.md#33-pruebas-automatizadas) and the **Actions** tab |

Supporting tool: [`scripts/codificaciones.py`](scripts/codificaciones.py) writes the `.jff` files of the
three machines, the encodings file and the simulation tables.

Previous labs: [docs/practica8/](docs/practica8/) · [docs/practica7/](docs/practica7/) ·
[docs/practica6/](docs/practica6/) · [docs/practica5/](docs/practica5/) · [docs/practica4/](docs/practica4/).

The lab documents are written in Spanish.

---

## How to use the software

### Requirements

- Python 3.11, 3.12 or 3.13, **or** Docker Desktop.
- Git, or download the repository with **Code → Download ZIP**.

### Option 1. On your computer

Windows (PowerShell), from the repository folder:

```powershell
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src\app.py
```

Linux or macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install "flet[all]==0.86.5"
python src/app.py
```

`flet[all]` adds the desktop component and opens the app in a window. To open it in the browser instead,
run `$env:FLET_FORCE_WEB_SERVER="true"` in PowerShell (Linux: `export FLET_FORCE_WEB_SERVER=true`)
before `python src/app.py`, then open <http://localhost:8550>.

### Option 2. With Docker

From the `entorno/` folder:

```bash
docker compose build
docker compose up py312
```

Open <http://localhost:8550>. Details, requirements and troubleshooting are in [DOCKER.md](DOCKER.md).

### Option 3. From GitHub, with nothing to install

On the repository page: **Code → Codespaces → Create codespace on main**. When the environment is ready,
run `python src/app.py` in the terminal and open port 8550 when prompted.

### Loading automata

The software does not open a file picker for your computer, because it also runs in the browser and in
containers. To use your own file, copy it into `automatas/` and press **↻** next to the section's file
list. The finite automata sections only list finite automata, the **Pila** and **Equivalencia** sections list
pushdown automata (`.jff` files of type *pda* or pushdown `.json` files), **Equivalencia** also lists grammars
(`.txt` files in `gramaticas/` or `.jff` files of type *grammar*), and **Turing** lists Turing machines
(`.txt` definitions and `.jff` files of type *turing*).

Everything the software exports is saved in `salidas/`.



### The Turing section (Lab 8)

1. In the side bar, open **Turing**. The machine from problem 393 is loaded as an example.
2. To use another one, pick it from the list (`.txt` definitions or JFLAP `.jff` files) and press
   **Cargar**, or open **Definir o editar la maquina** and enter the states, Σ, Γ, the blank, the
   initial state, the accepting states and one transition per line in the format `q0, a > q1, X, R`.
   Then press **Aplicar definicion**: the software reports any symbol outside Γ, a blank inside Σ, or
   two transitions for the same state and symbol. **Guardar .txt y .jff** saves it in `salidas/turing/`.
3. Type an input, set the **step limit** and press **Iniciar**. Step forward or back with **◀ ▶**, jump
   with **|◀ ▶|**, or press **Ejecutar de corrido** to run continuously. Each step shows the state, the
   operation (symbol written and move), the tape with the head highlighted, the state and transition
   on the diagram, and the instantaneous descriptions. If the limit is reached, the result is
   *inconcluso* (inconclusive).
4. In **Procesar varias entradas**, type the inputs separated by commas and press **Procesar**: each
   one gets *acepta* (accept), *rechaza* (reject) or *inconcluso*, with its step count and final tape.
   **Guardar reporte** saves the report in `salidas/turing/`.
5. In **Maquina de Turing universal**, **Codificar la maquina con la entrada** shows the binary code
   M111w and **Ejecutar en la MTU** runs it from the code alone.

The **Equivalencia** (Lab 7), **Pila** (Lab 6) and **Visualizar** (Lab 5) sections are still available.

### New features: the Universal section

1. In the side bar, open **Universal**. The first case (palindromes with `abba`) is loaded.
2. Pick another one in **Caso de prueba** and press **Cargar caso**, or type your own ⟨M, w⟩ string in
   the large field. In **Nombres de Γ** type the symbols in the order of their codes, starting with the
   blank (for example `B, a, b`); it may be left empty.
3. Press **Decodificar**: M's tuple, diagram and δ table appear. If the string is malformed, the error is
   shown with its position and a `^` mark under the fragment.
4. Press **Ejecutar M directamente y en la MTU**: the result, steps and final tape of both runs are
   compared. Change the step limits if needed.
5. In **Paso a paso de la MTU**, press **Reiniciar** and advance with **+1** … **+10000** or **Hasta
   detenerse**. The state, head position, tape and latest steps are shown.

The **Turing** section can also open `.jff` files with blocks, such as the UTM.

### Running the tests

```bash
pytest -q
```

With Docker: `docker compose run --rm py311 pytest -q` (and `py312`, `py313`). On GitHub, the
**Actions** tab runs them with Python 3.11, 3.12 and 3.13 on every push.

This lab's tests decode the 18 cases in `casos/practica9/codificaciones.txt`, run them directly and on
the UTM, and check that malformed encodings are rejected. To see the tables or rewrite the files:

```bash
python scripts/codificaciones.py
python scripts/codificaciones.py --archivos
```

---

## Repository layout

```
.
├── README.md  DOCKER.md  requirements.txt  pytest.ini  main.py  pyproject.toml
├── .github/workflows/pruebas.yml     tests on Python 3.11, 3.12 and 3.13
├── entorno/                          Dockerfile and compose.yml
├── src/
│   ├── lenguajes.py  automata.py  formatos.py  conversiones.py  expresiones.py  ...
│   ├── automata_pila.py  simulacion_pila.py  gramatica_libre.py  conversion_pila.py  comparacion.py
│   ├── turing.py                     Turing machine and .txt/.jff files (no Flet)
│   ├── simulacion_turing.py          tape, steps, instantaneous descriptions and report (no Flet)
│   ├── universal.py                  binary encoding and universal machine (no Flet)
│   ├── codificacion_mtu.py           UTM <M, w> encoding, validation and comparison (no Flet)
│   ├── jflap_bloques.py              import JFLAP .jff files with blocks and wildcards (no Flet)
│   ├── afd_codigo.py                 decider for problem 461 (no Flet)
│   ├── disposicion.py  dibujo.py     layout and canvas drawing
│   └── app.py                        user interface
├── tests/                            pytest tests
├── automatas/practica9/              UTM and test machines (.jff and .txt definitions)
├── casos/practica9/                  the 18 <M, w> encodings
├── scripts/                          codificaciones.py, maquinas_turing.py, equivalencia.py, ...
├── docs/practica9/                   Lab 9 report
└── evidencias/practica9/             software and JFLAP screenshots
```
