# Ejercicio 1a. De autómata de pila a gramática (ADP a GIC)

## Casos trabajados

| Caso | Autómata de partida | Gramática obtenida | ADP de la gramática | Para JFLAP (Convert to Grammar) | Cadenas |
|---|---|---|---|---|---|
| Ejemplo de clase: aⁿbⁿ, n ≥ 0 | [`clase-anbn.jff`](../../automatas/practica7/clase-anbn.jff) | [`clase-anbn-gic.jff`](../../gramaticas/practica7/clase-anbn-gic.jff) | [`clase-anbn-gic-adp.jff`](../../automatas/practica7/clase-anbn-gic-adp.jff) | [`clase-anbn-normalizado.jff`](../../automatas/practica7/clase-anbn-normalizado.jff) | [`clase-anbn.txt`](../../casos/practica7/clase-anbn.txt) |
| Lista 6, reactivo 368 | [`lista6-368.jff`](../../automatas/practica7/lista6-368.jff) | [`lista6-368-gic.jff`](../../gramaticas/practica7/lista6-368-gic.jff) | [`lista6-368-gic-adp.jff`](../../automatas/practica7/lista6-368-gic-adp.jff) | [`lista6-368-normalizado.jff`](../../automatas/practica7/lista6-368-normalizado.jff) | [`lista6-368.txt`](../../casos/practica7/lista6-368.txt) |
| Lista 6, reactivo 369 | [`lista6-369.jff`](../../automatas/practica7/lista6-369.jff) | [`lista6-369-gic.jff`](../../gramaticas/practica7/lista6-369-gic.jff) | [`lista6-369-gic-adp.jff`](../../automatas/practica7/lista6-369-gic-adp.jff) | [`lista6-369-normalizado.jff`](../../automatas/practica7/lista6-369-normalizado.jff) | [`lista6-369.txt`](../../casos/practica7/lista6-369.txt) |
| Puntaje adicional: cadenas balanceadas | [`extra-balanceadas.jff`](../../automatas/practica7/extra-balanceadas.jff) | [`extra-balanceadas-gic.jff`](../../gramaticas/practica7/extra-balanceadas-gic.jff) | [`extra-balanceadas-gic-adp.jff`](../../automatas/practica7/extra-balanceadas-gic-adp.jff) | [`extra-balanceadas-normalizado.jff`](../../automatas/practica7/extra-balanceadas-normalizado.jff) | [`extra-balanceadas.txt`](../../casos/practica7/extra-balanceadas.txt) |

En cada caso se comparan **tres modelos** con la misma lista de cadenas: el autómata de partida, la
gramática obtenida y el autómata que se construye a partir de esa gramática (Ejercicio 1b).

## Convenciones

- **Notación de las transiciones.** Se usa la de JFLAP: `lee, saca ; mete`. En *mete* el primer símbolo
  queda en el tope. Así, la etiqueta `1, 0/00` de la Lista 6 es `1, 0 ; 00`: lee un 1, saca el 0 del
  tope y mete `00`; el efecto neto es apilar un 0. En las tablas de recorrido la pila se escribe con el
  **tope a la derecha**, como en la Práctica 6.
- **Símbolo inicial de pila.** La Lista 6 lo llama α₀. JFLAP siempre usa `Z`, así que en los archivos
  α₀ se escribe `Z`.
- **Criterio de aceptación.** Los diagramas de los reactivos 368 y 369 no marcan estados finales. Por
  eso se interpretan con **aceptación por pila vacía**, que es el criterio de la construcción
  (Hopcroft et al., 2007, sección 6.3.2). El reactivo 370 usa el mismo autómata que el 369, pero con B
  final; ese es otro ejercicio.
- **Numeración y color.** Cada transición del autómata tiene un número y un color: 🟥 1, 🟧 2, 🟨 3,
  🟩 4, 🟦 5, 🟪 6, 🟫 7, ⬛ 8, y los colores se repiten a partir del 9. Cada producción de la gramática
  lleva el número y el color de la transición que la aportó. Las producciones del símbolo inicial S
  llevan ⬜ 0, porque no vienen de ninguna transición. El software usa los mismos colores en el lienzo y
  en las tablas.

## Procedimiento

La construcción es la de Hopcroft et al. (2007, sección 6.3.2).

**Requisito.** Cada transición debe sacar **exactamente un** símbolo de la pila. Los autómatas de esta
práctica ya lo cumplen. Si una transición no saca nada (`saca = λ`), se reemplaza por una transición
por cada símbolo X de la pila, con `saca = X` y `mete = mete + X`. Si saca varios símbolos, se reparte
en varias transiciones con estados intermedios. El software lo hace con `un_simbolo_por_tope`.

**Criterio.** La construcción produce el lenguaje que el autómata acepta **por pila vacía**. Si el
autómata acepta por estado final, primero se pasa a pila vacía (Hopcroft et al., 2007, sección 6.2.4):

- un fondo nuevo impide que la pila se vacíe por accidente;
- desde cada estado final se vacía toda la pila.

El software lo hace con `a_pila_vacia`.

**Variables.** La variable **[p,X,q]** representa las cadenas que llevan al autómata del estado p al
estado q y que, en total, quitan de la pila el símbolo X (lo que se apile encima en el camino también
se quita).

**Producciones.**

1. **Símbolo inicial:** S → [q₀,Z,p] para cada estado p. La cadena debe vaciar la pila desde la
   configuración inicial, y puede terminar en cualquier estado.
2. **Por cada transición** δ(q, a, X) ∋ (r, Y₁Y₂…Yₖ), con a ∈ Σ ∪ {λ}:
   - si k = 0: [q,X,r] → a;
   - si k ≥ 1: [q,X,rₖ] → a [r,Y₁,r₁][r₁,Y₂,r₂]…[rₖ₋₁,Yₖ,rₖ], para **cada** elección de los estados
     r₁, …, rₖ. Al leer *a*, X se cambia por Y₁…Yₖ, y después hay que quitar Y₁, luego Y₂, y así
     hasta Yₖ, pasando por estados intermedios que no se conocen de antemano; por eso se prueban todos.

   Una transición que mete k símbolos aporta |Q|ᵏ producciones.
3. **Simplificación sin cambiar el lenguaje:**
   - se eliminan las variables que no generan ninguna cadena de terminales y las producciones que las
     usan;
   - luego se eliminan las variables inalcanzables desde S.

   Por último, las variables [p,X,q] se renombran con letras, porque JFLAP solo acepta variables de
   una letra. Se evitan las letras que ya son estados o símbolos de pila, para no confundirlas.

**Por qué se conserva el lenguaje.** Por inducción sobre la longitud de los recorridos y de las
derivaciones se demuestra que [p,X,q] ⇒* w si y solo si (p, w, X) ⊢* (q, λ, λ) (Hopcroft et al., 2007,
teorema 6.14). Con X = Z y p = q₀, la gramática genera w exactamente cuando el autómata vacía su pila al
leer w. La simplificación solo quita variables que no aparecen en ninguna derivación completa, así que
tampoco cambia el lenguaje.

### En JFLAP

JFLAP convierte un autómata de pila en gramática con **Convert → Convert to Grammar**, pero exige que:

- el autómata tenga un solo estado final;
- cada transición saque exactamente un símbolo y meta cero o dos.

Los archivos `*-normalizado.jff` ya cumplen esas condiciones (`normalizar_jflap`) y aceptan por estado
final lo mismo que el original acepta por pila vacía:

| Paso | Transiciones que se agregan |
|---|---|
| Fondo nuevo | Estado inicial `s` con `λ, Z ; XZ`: el α₀ original pasa a llamarse `X` y `Z` queda debajo como fondo nuevo |
| Meter un solo símbolo | `a, X ; Y` se parte en dos: `a, X ; MY` hacia un estado intermedio `nᵢ` y `λ, M ; λ` de regreso, con la marca `M` |
| Aceptación | Desde cada estado original, `λ, Z ; λ` hacia el estado final `f`: solo se llega con la pila del original vacía |

Pasos:

1. Abrir `*-normalizado.jff` y comprobar con **Input → Multiple Run** (criterio *final state*) que
   acepta las mismas cadenas que el original con *empty stack*.
2. **Convert → Convert to Grammar**. JFLAP muestra cada transición y las producciones que le
   corresponden. Seleccionar las transiciones en orden y capturar la tabla. Con **Show All** se
   completa la gramática y con **Export** se abre en una ventana de gramática.
3. En la gramática exportada, **Input → Multiple Brute Force Parse** con la lista de cadenas del caso.

JFLAP nombra las variables con otras letras y no elimina las inútiles, así que su gramática se ve
distinta. La equivalencia se comprueba con las cadenas: deben dar los mismos resultados que la columna
*GIC obtenida* de las tablas de este documento.

---

## Ejemplo de clase: aⁿbⁿ, n ≥ 0

El autómata tiene dos estados y acepta por pila vacía:

- en **q** apila una A por cada *a*;
- con la primera *b* pasa a **p**, donde cada *b* desapila una A;
- en cualquiera de los dos, `λ, Z ; λ` vacía la pila.

Acepta λ, `ab` y `aabb`, y rechaza `abab` y `aabbab`, como pide el enunciado.

![ADP a GIC del ejemplo de clase en el software](../../evidencias/practica7/sw-03-clase-adp-a-gic.png)

M = (Q, Σ, Γ, δ, q, Z, F) con Q = {q, p}, Σ = {a, b}, Γ = {A, Z}, F = { }; acepta por pila vacía

### Transiciones numeradas

| # | Transición | Notación δ |
|---|---|---|
| 🟥 1 | `q --a, Z ; AZ--> q` | δ(q, a, Z) ∋ (q, AZ) |
| 🟧 2 | `q --a, A ; AA--> q` | δ(q, a, A) ∋ (q, AA) |
| 🟨 3 | `q --b, A ; λ--> p` | δ(q, b, A) ∋ (p, λ) |
| 🟩 4 | `p --b, A ; λ--> p` | δ(p, b, A) ∋ (p, λ) |
| 🟦 5 | `q --λ, Z ; λ--> q` | δ(q, λ, Z) ∋ (q, λ) |
| 🟪 6 | `p --λ, Z ; λ--> p` | δ(p, λ, Z) ∋ (p, λ) |

Producciones del símbolo inicial: `S → [q,Z,q]`, `S → [q,Z,p]`

### Producciones que aporta cada transición

| # | Transición | Producciónes que aporta | Quedan |
|---|---|---|---|
| 🟥 1 | `a, Z ; AZ` | `[q,Z,q] → a[q,A,q][q,Z,q]`<br>`[q,Z,p] → a[q,A,q][q,Z,p]`<br>`[q,Z,q] → a[q,A,p][p,Z,q]`<br>`[q,Z,p] → a[q,A,p][p,Z,p]` | 1 |
| 🟧 2 | `a, A ; AA` | `[q,A,q] → a[q,A,q][q,A,q]`<br>`[q,A,p] → a[q,A,q][q,A,p]`<br>`[q,A,q] → a[q,A,p][p,A,q]`<br>`[q,A,p] → a[q,A,p][p,A,p]` | 1 |
| 🟨 3 | `b, A ; λ` | `[q,A,p] → b` | 1 |
| 🟩 4 | `b, A ; λ` | `[p,A,p] → b` | 1 |
| 🟦 5 | `λ, Z ; λ` | `[q,Z,q] → λ` | 1 |
| 🟪 6 | `λ, Z ; λ` | `[p,Z,p] → λ` | 1 |

### Simplificación

Gramática completa: 14 producciones. No generan cadenas: [q,A,q], [p,Z,q], [p,A,q]. Inalcanzables: ninguna. Se eliminan 6 producciones y quedan 8.

| Variable | Nombre corto |
|---|---|
| `[q,Z,p]` | `B` |
| `[q,A,p]` | `C` |
| `[p,A,p]` | `D` |
| `[q,Z,q]` | `E` |
| `[p,Z,p]` | `F` |

| # | Producción simplificada | Con nombres cortos |
|---|---|---|
| ⬜ 0 | `S → [q,Z,q]` | `S → E` |
| ⬜ 0 | `S → [q,Z,p]` | `S → B` |
| 🟥 1 | `[q,Z,p] → a[q,A,p][p,Z,p]` | `B → aCF` |
| 🟧 2 | `[q,A,p] → a[q,A,p][p,A,p]` | `C → aCD` |
| 🟨 3 | `[q,A,p] → b` | `C → b` |
| 🟩 4 | `[p,A,p] → b` | `D → b` |
| 🟦 5 | `[q,Z,q] → λ` | `E → λ` |
| 🟪 6 | `[p,Z,p] → λ` | `F → λ` |

```
S → E | B
B → aCF
C → aCD | b
D → b
E → λ
F → λ
```


### Derivación

Derivación por la izquierda de `aaabbb` (8 pasos):

```
S ⇒ B ⇒ aCF ⇒ aaCDF ⇒ aaaCDDF ⇒ aaabDDF ⇒ aaabbDF ⇒ aaabbbF ⇒ aaabbb
```

Árbol de derivación:

```
S
└─ B
   ├─ a
   ├─ C
   │  ├─ a
   │  ├─ C
   │  │  ├─ a
   │  │  ├─ C
   │  │  │  └─ b
   │  │  └─ D
   │  │     └─ b
   │  └─ D
   │     └─ b
   └─ F
      └─ λ
```

### Recorrido en el ADP original

Recorrido de `aaabbb` en clase-anbn: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q` | `aaabbb` | `Z` | configuración inicial |
| 🟥 1 | `q` | `aabbb` | `ZA` | `a, Z ; AZ` · se apila A al leer a |
| 🟧 2 | `q` | `abbb` | `ZAA` | `a, A ; AA` · se apila A al leer a |
| 🟧 2 | `q` | `bbb` | `ZAAA` | `a, A ; AA` · se apila A al leer a |
| 🟨 3 | `p` | `bb` | `ZAA` | `b, A ; λ` · se desapila A al leer b |
| 🟩 4 | `p` | `b` | `ZA` | `b, A ; λ` · se desapila A al leer b |
| 🟩 4 | `p` | `λ` | `Z` | `b, A ; λ` · se desapila A al leer b |
| 🟪 6 | `p` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Recorrido en el ADP de la GIC

Recorrido de `aaabbb` en clase-anbn-gic-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `aaabbb` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `aaabbb` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟨 3 | `q1` | `aaabbb` | `ZB` | `λ, S ; B` · transición λ, se cambia S por B |
| 🟩 4 | `q1` | `aaabbb` | `ZFCa` | `λ, B ; aCF` · transición λ, se cambia B por aCF |
| 🟧 10 | `q1` | `aabbb` | `ZFC` | `a, a ; λ` · se desapila a al leer a |
| 🟦 5 | `q1` | `aabbb` | `ZFDCa` | `λ, C ; aCD` · transición λ, se cambia C por aCD |
| 🟧 10 | `q1` | `abbb` | `ZFDC` | `a, a ; λ` · se desapila a al leer a |
| 🟦 5 | `q1` | `abbb` | `ZFDDCa` | `λ, C ; aCD` · transición λ, se cambia C por aCD |
| 🟧 10 | `q1` | `bbb` | `ZFDDC` | `a, a ; λ` · se desapila a al leer a |
| 🟪 6 | `q1` | `bbb` | `ZFDDb` | `λ, C ; b` · transición λ, se cambia C por b |
| 🟨 11 | `q1` | `bb` | `ZFDD` | `b, b ; λ` · se desapila b al leer b |
| 🟫 7 | `q1` | `bb` | `ZFDb` | `λ, D ; b` · transición λ, se cambia D por b |
| 🟨 11 | `q1` | `b` | `ZFD` | `b, b ; λ` · se desapila b al leer b |
| 🟫 7 | `q1` | `b` | `ZFb` | `λ, D ; b` · transición λ, se cambia D por b |
| 🟨 11 | `q1` | `λ` | `ZF` | `b, b ; λ` · se desapila b al leer b |
| 🟥 9 | `q1` | `λ` | `Z` | `λ, F ; λ` · transición λ, se desapila F |
| 🟩 12 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | ADP original (ADP) | GIC obtenida (GIC) | ADP de la GIC (ADP) | Resultado |
|---|---|---|---|---|
| `λ` | acepta | acepta | acepta | coinciden |
| `ab` | acepta | acepta | acepta | coinciden |
| `aabb` | acepta | acepta | acepta | coinciden |
| `aaabbb` | acepta | acepta | acepta | coinciden |
| `abab` | rechaza | rechaza | rechaza | coinciden |
| `aabbab` | rechaza | rechaza | rechaza | coinciden |
| `a` | rechaza | rechaza | rechaza | coinciden |
| `b` | rechaza | rechaza | rechaza | coinciden |
| `ba` | rechaza | rechaza | rechaza | coinciden |
| `aab` | rechaza | rechaza | rechaza | coinciden |
| `abb` | rechaza | rechaza | rechaza | coinciden |

11 cadenas: 11 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 11 de 11.

### Simplificación a mano

La gramática que queda después de quitar las variables inútiles todavía tiene producciones λ y
unitarias, pero se puede simplificar más sin cambiar el lenguaje:

```
S → E | B        E → λ, así que S → λ | B
B → aCF          F → λ, así que B → aC
C → aCD | b      D → b, así que C → aCb | b
```

Resultado:

```
S → aC | λ
C → aCb | b
```

C genera aⁿbⁿ⁺¹ para n ≥ 0, así que aC genera aⁿ⁺¹bⁿ⁺¹. Junto con λ, la gramática genera
exactamente aⁿbⁿ con n ≥ 0, que es el lenguaje del autómata.

![Recorrido de aaabbb en el ADP original](../../evidencias/practica7/sw-05-clase-adp-original-aceptada.png)

---

## Reactivo 368

Las transiciones se tomaron del diagrama de la Lista 6:

![Autómata del reactivo 368 en el software, con la comparación de los tres modelos](../../evidencias/practica7/sw-07-lista6-368-tres-modelos.png)

M = (Q, Σ, Γ, δ, A, Z, F) con Q = {A, B}, Σ = {0, 1}, Γ = {0, 1, Z}, F = { }; acepta por pila vacía

### Transiciones numeradas

| # | Transición | Notación δ |
|---|---|---|
| 🟥 1 | `A --0, Z ; 0--> A` | δ(A, 0, Z) ∋ (A, 0) |
| 🟧 2 | `A --1, Z ; 1--> A` | δ(A, 1, Z) ∋ (A, 1) |
| 🟨 3 | `A --0, 1 ; λ--> A` | δ(A, 0, 1) ∋ (A, λ) |
| 🟩 4 | `A --1, 0 ; 00--> B` | δ(A, 1, 0) ∋ (B, 00) |
| 🟦 5 | `A --0, 1 ; λ--> B` | δ(A, 0, 1) ∋ (B, λ) |
| 🟪 6 | `B --0, 0 ; λ--> B` | δ(B, 0, 0) ∋ (B, λ) |
| 🟫 7 | `B --1, 1 ; λ--> B` | δ(B, 1, 1) ∋ (B, λ) |
| ⬛ 8 | `B --0, 1 ; 10--> A` | δ(B, 0, 1) ∋ (A, 10) |
| 🟥 9 | `B --1, 0 ; 01--> A` | δ(B, 1, 0) ∋ (A, 01) |

Producciones del símbolo inicial: `S → [A,Z,A]`, `S → [A,Z,B]`

### Producciones que aporta cada transición

| # | Transición | Producciónes que aporta | Quedan |
|---|---|---|---|
| 🟥 1 | `0, Z ; 0` | `[A,Z,A] → 0[A,0,A]`<br>`[A,Z,B] → 0[A,0,B]` | 1 |
| 🟧 2 | `1, Z ; 1` | `[A,Z,A] → 1[A,1,A]`<br>`[A,Z,B] → 1[A,1,B]` | 2 |
| 🟨 3 | `0, 1 ; λ` | `[A,1,A] → 0` | 1 |
| 🟩 4 | `1, 0 ; 00` | `[A,0,A] → 1[B,0,A][A,0,A]`<br>`[A,0,B] → 1[B,0,A][A,0,B]`<br>`[A,0,A] → 1[B,0,B][B,0,A]`<br>`[A,0,B] → 1[B,0,B][B,0,B]` | 1 |
| 🟦 5 | `0, 1 ; λ` | `[A,1,B] → 0` | 1 |
| 🟪 6 | `0, 0 ; λ` | `[B,0,B] → 0` | 1 |
| 🟫 7 | `1, 1 ; λ` | `[B,1,B] → 1` | 1 |
| ⬛ 8 | `0, 1 ; 10` | `[B,1,A] → 0[A,1,A][A,0,A]`<br>`[B,1,B] → 0[A,1,A][A,0,B]`<br>`[B,1,A] → 0[A,1,B][B,0,A]`<br>`[B,1,B] → 0[A,1,B][B,0,B]` | 2 |
| 🟥 9 | `1, 0 ; 01` | `[B,0,A] → 1[A,0,A][A,1,A]`<br>`[B,0,B] → 1[A,0,A][A,1,B]`<br>`[B,0,A] → 1[A,0,B][B,1,A]`<br>`[B,0,B] → 1[A,0,B][B,1,B]` | 1 |

### Simplificación

Gramática completa: 22 producciones. No generan cadenas: [A,0,A], [B,1,A], [B,0,A]. Inalcanzables: ninguna. Se eliminan 9 producciones y quedan 13.

| Variable | Nombre corto |
|---|---|
| `[A,Z,B]` | `C` |
| `[A,Z,A]` | `D` |
| `[A,1,A]` | `E` |
| `[A,0,B]` | `F` |
| `[A,1,B]` | `G` |
| `[B,0,B]` | `H` |
| `[B,1,B]` | `I` |

| # | Producción simplificada | Con nombres cortos |
|---|---|---|
| ⬜ 0 | `S → [A,Z,A]` | `S → D` |
| ⬜ 0 | `S → [A,Z,B]` | `S → C` |
| 🟥 1 | `[A,Z,B] → 0[A,0,B]` | `C → 0F` |
| 🟧 2 | `[A,Z,A] → 1[A,1,A]` | `D → 1E` |
| 🟧 2 | `[A,Z,B] → 1[A,1,B]` | `C → 1G` |
| 🟨 3 | `[A,1,A] → 0` | `E → 0` |
| 🟩 4 | `[A,0,B] → 1[B,0,B][B,0,B]` | `F → 1HH` |
| 🟦 5 | `[A,1,B] → 0` | `G → 0` |
| 🟪 6 | `[B,0,B] → 0` | `H → 0` |
| 🟫 7 | `[B,1,B] → 1` | `I → 1` |
| ⬛ 8 | `[B,1,B] → 0[A,1,A][A,0,B]` | `I → 0EF` |
| ⬛ 8 | `[B,1,B] → 0[A,1,B][B,0,B]` | `I → 0GH` |
| 🟥 9 | `[B,0,B] → 1[A,0,B][B,1,B]` | `H → 1FI` |

```
S → D | C
C → 0F | 1G
D → 1E
E → 0
F → 1HH
G → 0
H → 0 | 1FI
I → 1 | 0EF | 0GH
```


### Derivación

Derivación por la izquierda de `01011001` (9 pasos):

```
S ⇒ C ⇒ 0F ⇒ 01HH ⇒ 010H ⇒ 0101FI ⇒ 01011HHI ⇒ 010110HI ⇒ 0101100I ⇒ 01011001
```

Árbol de derivación:

```
S
└─ C
   ├─ 0
   └─ F
      ├─ 1
      ├─ H
      │  └─ 0
      └─ H
         ├─ 1
         ├─ F
         │  ├─ 1
         │  ├─ H
         │  │  └─ 0
         │  └─ H
         │     └─ 0
         └─ I
            └─ 1
```

### Recorrido en el ADP original

Recorrido de `01011001` en lista6-368: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `A` | `01011001` | `Z` | configuración inicial |
| 🟥 1 | `A` | `1011001` | `0` | `0, Z ; 0` · se cambia Z por 0 al leer 0 |
| 🟩 4 | `B` | `011001` | `00` | `1, 0 ; 00` · se apila 0 al leer 1 |
| 🟪 6 | `B` | `11001` | `0` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟥 9 | `A` | `1001` | `10` | `1, 0 ; 01` · se cambia 0 por 01 al leer 1 |
| 🟩 4 | `B` | `001` | `100` | `1, 0 ; 00` · se apila 0 al leer 1 |
| 🟪 6 | `B` | `01` | `10` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟪 6 | `B` | `1` | `1` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟫 7 | `B` | `λ` | `λ` | `1, 1 ; λ` · se desapila 1 al leer 1 |

### Recorrido en el ADP de la GIC

Recorrido de `01011001` en lista6-368-gic-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `01011001` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `01011001` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟨 3 | `q1` | `01011001` | `ZC` | `λ, S ; C` · transición λ, se cambia S por C |
| 🟩 4 | `q1` | `01011001` | `ZF0` | `λ, C ; 0F` · transición λ, se cambia C por 0F |
| 🟫 15 | `q1` | `1011001` | `ZF` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| ⬛ 8 | `q1` | `1011001` | `ZHH1` | `λ, F ; 1HH` · transición λ, se cambia F por 1HH |
| ⬛ 16 | `q1` | `011001` | `ZHH` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| 🟧 10 | `q1` | `011001` | `ZH0` | `λ, H ; 0` · transición λ, se cambia H por 0 |
| 🟫 15 | `q1` | `11001` | `ZH` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟪 14 | `q1` | `11001` | `ZIF1` | `λ, H ; 1FI` · transición λ, se cambia H por 1FI |
| ⬛ 16 | `q1` | `1001` | `ZIF` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| ⬛ 8 | `q1` | `1001` | `ZIHH1` | `λ, F ; 1HH` · transición λ, se cambia F por 1HH |
| ⬛ 16 | `q1` | `001` | `ZIHH` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| 🟧 10 | `q1` | `001` | `ZIH0` | `λ, H ; 0` · transición λ, se cambia H por 0 |
| 🟫 15 | `q1` | `01` | `ZIH` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟧 10 | `q1` | `01` | `ZI0` | `λ, H ; 0` · transición λ, se cambia H por 0 |
| 🟫 15 | `q1` | `1` | `ZI` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟨 11 | `q1` | `1` | `Z1` | `λ, I ; 1` · transición λ, se cambia I por 1 |
| ⬛ 16 | `q1` | `λ` | `Z` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| 🟥 17 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | ADP original (ADP) | GIC obtenida (GIC) | ADP de la GIC (ADP) | Resultado |
|---|---|---|---|---|
| `10` | acepta | acepta | acepta | coinciden |
| `0100` | acepta | acepta | acepta | coinciden |
| `01011001` | acepta | acepta | acepta | coinciden |
| `01110010` | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | coinciden |
| `0` | rechaza | rechaza | rechaza | coinciden |
| `1` | rechaza | rechaza | rechaza | coinciden |
| `01` | rechaza | rechaza | rechaza | coinciden |
| `00` | rechaza | rechaza | rechaza | coinciden |
| `11` | rechaza | rechaza | rechaza | coinciden |
| `1010` | rechaza | rechaza | rechaza | coinciden |
| `0101` | rechaza | rechaza | rechaza | coinciden |
| `1001` | rechaza | rechaza | rechaza | coinciden |

13 cadenas: 13 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 13 de 13.

![ADP a GIC del reactivo 368 en el software](../../evidencias/practica7/sw-06-lista6-368-adp-a-gic.png)

Al explorar todas las cadenas de 0 y 1 hasta longitud 8, el autómata acepta solo `10`, `0100`,
`01011001` y `01110010`, y la gramática genera exactamente las mismas. La primera transición cambia α₀
por el símbolo leído, así que desde ese momento la pila solo tiene ceros y unos, y se vacía cuando
todos se emparejan.

---

## Reactivo 369

M = (Q, Σ, Γ, δ, A, Z, F) con Q = {A, B}, Σ = {0, 1}, Γ = {0, 1, Z}, F = { }; acepta por pila vacía

### Transiciones numeradas

| # | Transición | Notación δ |
|---|---|---|
| 🟥 1 | `A --0, Z ; 0--> A` | δ(A, 0, Z) ∋ (A, 0) |
| 🟧 2 | `A --1, Z ; 1--> A` | δ(A, 1, Z) ∋ (A, 1) |
| 🟨 3 | `A --1, 1 ; λ--> A` | δ(A, 1, 1) ∋ (A, λ) |
| 🟩 4 | `A --0, 0 ; λ--> A` | δ(A, 0, 0) ∋ (A, λ) |
| 🟦 5 | `A --1, 0 ; 00--> B` | δ(A, 1, 0) ∋ (B, 00) |
| 🟪 6 | `A --0, 1 ; 11--> B` | δ(A, 0, 1) ∋ (B, 11) |
| 🟫 7 | `B --1, 0 ; 1--> B` | δ(B, 1, 0) ∋ (B, 1) |
| ⬛ 8 | `B --0, 1 ; 0--> B` | δ(B, 0, 1) ∋ (B, 0) |
| 🟥 9 | `B --1, 1 ; 11--> A` | δ(B, 1, 1) ∋ (A, 11) |
| 🟧 10 | `B --0, 0 ; 00--> A` | δ(B, 0, 0) ∋ (A, 00) |

Producciones del símbolo inicial: `S → [A,Z,A]`, `S → [A,Z,B]`

### Producciones que aporta cada transición

| # | Transición | Producciónes que aporta | Quedan |
|---|---|---|---|
| 🟥 1 | `0, Z ; 0` | `[A,Z,A] → 0[A,0,A]`<br>`[A,Z,B] → 0[A,0,B]` | 1 |
| 🟧 2 | `1, Z ; 1` | `[A,Z,A] → 1[A,1,A]`<br>`[A,Z,B] → 1[A,1,B]` | 1 |
| 🟨 3 | `1, 1 ; λ` | `[A,1,A] → 1` | 1 |
| 🟩 4 | `0, 0 ; λ` | `[A,0,A] → 0` | 1 |
| 🟦 5 | `1, 0 ; 00` | `[A,0,A] → 1[B,0,A][A,0,A]`<br>`[A,0,B] → 1[B,0,A][A,0,B]`<br>`[A,0,A] → 1[B,0,B][B,0,A]`<br>`[A,0,B] → 1[B,0,B][B,0,B]` | 1 |
| 🟪 6 | `0, 1 ; 11` | `[A,1,A] → 0[B,1,A][A,1,A]`<br>`[A,1,B] → 0[B,1,A][A,1,B]`<br>`[A,1,A] → 0[B,1,B][B,1,A]`<br>`[A,1,B] → 0[B,1,B][B,1,B]` | 1 |
| 🟫 7 | `1, 0 ; 1` | `[B,0,A] → 1[B,1,A]`<br>`[B,0,B] → 1[B,1,B]` | 1 |
| ⬛ 8 | `0, 1 ; 0` | `[B,1,A] → 0[B,0,A]`<br>`[B,1,B] → 0[B,0,B]` | 1 |
| 🟥 9 | `1, 1 ; 11` | `[B,1,A] → 1[A,1,A][A,1,A]`<br>`[B,1,B] → 1[A,1,A][A,1,B]`<br>`[B,1,A] → 1[A,1,B][B,1,A]`<br>`[B,1,B] → 1[A,1,B][B,1,B]` | 1 |
| 🟧 10 | `0, 0 ; 00` | `[B,0,A] → 0[A,0,A][A,0,A]`<br>`[B,0,B] → 0[A,0,A][A,0,B]`<br>`[B,0,A] → 0[A,0,B][B,0,A]`<br>`[B,0,B] → 0[A,0,B][B,0,B]` | 1 |

### Simplificación

Gramática completa: 28 producciones. No generan cadenas: [A,Z,B], [A,0,B], [A,1,B], [B,0,B], [B,1,B]. Inalcanzables: ninguna. Se eliminan 17 producciones y quedan 11.

| Variable | Nombre corto |
|---|---|
| `[A,Z,A]` | `C` |
| `[A,1,A]` | `D` |
| `[A,0,A]` | `E` |
| `[B,0,A]` | `F` |
| `[B,1,A]` | `G` |

| # | Producción simplificada | Con nombres cortos |
|---|---|---|
| ⬜ 0 | `S → [A,Z,A]` | `S → C` |
| 🟥 1 | `[A,Z,A] → 0[A,0,A]` | `C → 0E` |
| 🟧 2 | `[A,Z,A] → 1[A,1,A]` | `C → 1D` |
| 🟨 3 | `[A,1,A] → 1` | `D → 1` |
| 🟩 4 | `[A,0,A] → 0` | `E → 0` |
| 🟦 5 | `[A,0,A] → 1[B,0,A][A,0,A]` | `E → 1FE` |
| 🟪 6 | `[A,1,A] → 0[B,1,A][A,1,A]` | `D → 0GD` |
| 🟫 7 | `[B,0,A] → 1[B,1,A]` | `F → 1G` |
| ⬛ 8 | `[B,1,A] → 0[B,0,A]` | `G → 0F` |
| 🟥 9 | `[B,1,A] → 1[A,1,A][A,1,A]` | `G → 1DD` |
| 🟧 10 | `[B,0,A] → 0[A,0,A][A,0,A]` | `F → 0EE` |

```
S → C
C → 0E | 1D
D → 1 | 0GD
E → 0 | 1FE
F → 1G | 0EE
G → 0F | 1DD
```


### Derivación

Derivación por la izquierda de `010000` (7 pasos):

```
S ⇒ C ⇒ 0E ⇒ 01FE ⇒ 010EEE ⇒ 0100EE ⇒ 01000E ⇒ 010000
```

Árbol de derivación:

```
S
└─ C
   ├─ 0
   └─ E
      ├─ 1
      ├─ F
      │  ├─ 0
      │  ├─ E
      │  │  └─ 0
      │  └─ E
      │     └─ 0
      └─ E
         └─ 0
```

### Recorrido en el ADP original

Recorrido de `010000` en lista6-369: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `A` | `010000` | `Z` | configuración inicial |
| 🟥 1 | `A` | `10000` | `0` | `0, Z ; 0` · se cambia Z por 0 al leer 0 |
| 🟦 5 | `B` | `0000` | `00` | `1, 0 ; 00` · se apila 0 al leer 1 |
| 🟧 10 | `A` | `000` | `000` | `0, 0 ; 00` · se apila 0 al leer 0 |
| 🟩 4 | `A` | `00` | `00` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟩 4 | `A` | `0` | `0` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟩 4 | `A` | `λ` | `λ` | `0, 0 ; λ` · se desapila 0 al leer 0 |

### Recorrido en el ADP de la GIC

Recorrido de `010000` en lista6-369-gic-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `010000` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `010000` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟧 2 | `q1` | `010000` | `ZC` | `λ, S ; C` · transición λ, se cambia S por C |
| 🟨 3 | `q1` | `010000` | `ZE0` | `λ, C ; 0E` · transición λ, se cambia C por 0E |
| 🟦 13 | `q1` | `10000` | `ZE` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟫 7 | `q1` | `10000` | `ZEF1` | `λ, E ; 1FE` · transición λ, se apila 1F |
| 🟪 14 | `q1` | `0000` | `ZEF` | `1, 1 ; λ` · se desapila 1 al leer 1 |
| 🟩 12 | `q1` | `0000` | `ZEEE0` | `λ, F ; 0EE` · transición λ, se cambia F por 0EE |
| 🟦 13 | `q1` | `000` | `ZEEE` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟪 6 | `q1` | `000` | `ZEE0` | `λ, E ; 0` · transición λ, se cambia E por 0 |
| 🟦 13 | `q1` | `00` | `ZEE` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟪 6 | `q1` | `00` | `ZE0` | `λ, E ; 0` · transición λ, se cambia E por 0 |
| 🟦 13 | `q1` | `0` | `ZE` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟪 6 | `q1` | `0` | `Z0` | `λ, E ; 0` · transición λ, se cambia E por 0 |
| 🟦 13 | `q1` | `λ` | `Z` | `0, 0 ; λ` · se desapila 0 al leer 0 |
| 🟫 15 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | ADP original (ADP) | GIC obtenida (GIC) | ADP de la GIC (ADP) | Resultado |
|---|---|---|---|---|
| `00` | acepta | acepta | acepta | coinciden |
| `11` | acepta | acepta | acepta | coinciden |
| `010000` | acepta | acepta | acepta | coinciden |
| `101111` | acepta | acepta | acepta | coinciden |
| `0111110` | acepta | acepta | acepta | coinciden |
| `1000001` | acepta | acepta | acepta | coinciden |
| `λ` | rechaza | rechaza | rechaza | coinciden |
| `0` | rechaza | rechaza | rechaza | coinciden |
| `01` | rechaza | rechaza | rechaza | coinciden |
| `10` | rechaza | rechaza | rechaza | coinciden |
| `0000` | rechaza | rechaza | rechaza | coinciden |
| `1111` | rechaza | rechaza | rechaza | coinciden |
| `0110` | rechaza | rechaza | rechaza | coinciden |

13 cadenas: 13 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 13 de 13.

En el 369 todas las variables que terminan en B (`[A,Z,B]`, `[A,0,B]`, etc.) resultan no generadoras:
para vaciar la pila hay que terminar en A, porque desde B no hay transiciones que desapilen. Solo
quedan las variables que regresan a A.

---

## Puntaje adicional: otro autómata convertido a mano

Se usa el autómata `balanceadas` de la Práctica 6 (copiado como `extra-balanceadas.jff`). Es distinto
del ejemplo de clase y acepta por pila vacía las cadenas de *a* y *b* bien balanceadas (*a* abre, *b*
cierra).

### Conversión a mano

Como solo tiene el estado q0, todas las variables son de la forma [q0,X,q0]. Hay una por cada símbolo
de pila:

- X = [q0,Z,q0]: cadenas que vacían la pila desde Z;
- Y = [q0,A,q0]: cadenas que quitan una A de la pila.

| # | Transición | Razonamiento | Producción |
|---|---|---|---|
| ⬜ 0 | — | La cadena debe quitar Z desde q0 | S → X |
| 🟥 1 | `a, Z ; AZ` | Lee *a*; ahora hay que quitar A y después Z | X → aYX |
| 🟧 2 | `a, A ; AA` | Lee *a*; para quitar la A original hay que quitar dos A | Y → aYY |
| 🟨 3 | `b, A ; λ` | Lee *b* y la A desaparece | Y → b |
| 🟩 4 | `λ, Z ; λ` | Z desaparece sin leer | X → λ |

Gramática:

```
S → X
X → aYX | λ
Y → aYY | b
```

### Justificación de la equivalencia

Sea nivel(u) = (número de *a*) − (número de *b*) en u.

- **Y genera** las cadenas u con nivel(u) = −1 en las que **todo prefijo propio** tiene nivel ≥ 0:
  quitan una A sin quitar antes nada que esté debajo. Por inducción: `b` cumple; y si u₁ y u₂ cumplen,
  a·u₁·u₂ también, porque la *a* sube el nivel a 1 y cada uᵢ lo baja en 1 sin bajar antes.
- **X genera** λ y las concatenaciones a·u·x, con u generada por Y y x generada por X. Esas son
  exactamente las cadenas balanceadas: la primera *a* se cierra con la *b* en la que el nivel vuelve
  a 0, y lo que sigue es otra cadena balanceada.

Así, L(G) es el lenguaje de cadenas balanceadas, que es el que el autómata acepta por pila vacía
(Práctica 6). El software obtiene la misma gramática, con B y C en lugar de X y Y, y la comparación con
todas las cadenas hasta longitud 8 confirma que coinciden.

M = (Q, Σ, Γ, δ, q0, Z, F) con Q = {q0}, Σ = {a, b}, Γ = {A, Z}, F = { }; acepta por pila vacía

### Transiciones numeradas

| # | Transición | Notación δ |
|---|---|---|
| 🟥 1 | `q0 --a, Z ; AZ--> q0` | δ(q0, a, Z) ∋ (q0, AZ) |
| 🟧 2 | `q0 --a, A ; AA--> q0` | δ(q0, a, A) ∋ (q0, AA) |
| 🟨 3 | `q0 --b, A ; λ--> q0` | δ(q0, b, A) ∋ (q0, λ) |
| 🟩 4 | `q0 --λ, Z ; λ--> q0` | δ(q0, λ, Z) ∋ (q0, λ) |

Producciones del símbolo inicial: `S → [q0,Z,q0]`

### Producciones que aporta cada transición

| # | Transición | Producciónes que aporta | Quedan |
|---|---|---|---|
| 🟥 1 | `a, Z ; AZ` | `[q0,Z,q0] → a[q0,A,q0][q0,Z,q0]` | 1 |
| 🟧 2 | `a, A ; AA` | `[q0,A,q0] → a[q0,A,q0][q0,A,q0]` | 1 |
| 🟨 3 | `b, A ; λ` | `[q0,A,q0] → b` | 1 |
| 🟩 4 | `λ, Z ; λ` | `[q0,Z,q0] → λ` | 1 |

### Simplificación

Gramática completa: 5 producciones. No generan cadenas: ninguna. Inalcanzables: ninguna. Se eliminan 0 producciones y quedan 5.

| Variable | Nombre corto |
|---|---|
| `[q0,Z,q0]` | `B` |
| `[q0,A,q0]` | `C` |

| # | Producción simplificada | Con nombres cortos |
|---|---|---|
| ⬜ 0 | `S → [q0,Z,q0]` | `S → B` |
| 🟥 1 | `[q0,Z,q0] → a[q0,A,q0][q0,Z,q0]` | `B → aCB` |
| 🟧 2 | `[q0,A,q0] → a[q0,A,q0][q0,A,q0]` | `C → aCC` |
| 🟨 3 | `[q0,A,q0] → b` | `C → b` |
| 🟩 4 | `[q0,Z,q0] → λ` | `B → λ` |

```
S → B
B → aCB | λ
C → aCC | b
```


### Derivación

Derivación por la izquierda de `aabb` (6 pasos):

```
S ⇒ B ⇒ aCB ⇒ aaCCB ⇒ aabCB ⇒ aabbB ⇒ aabb
```

Árbol de derivación:

```
S
└─ B
   ├─ a
   ├─ C
   │  ├─ a
   │  ├─ C
   │  │  └─ b
   │  └─ C
   │     └─ b
   └─ B
      └─ λ
```

### Recorrido en el ADP original

Recorrido de `aabb` en extra-balanceadas: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `aabb` | `Z` | configuración inicial |
| 🟥 1 | `q0` | `abb` | `ZA` | `a, Z ; AZ` · se apila A al leer a |
| 🟧 2 | `q0` | `bb` | `ZAA` | `a, A ; AA` · se apila A al leer a |
| 🟨 3 | `q0` | `b` | `ZA` | `b, A ; λ` · se desapila A al leer b |
| 🟨 3 | `q0` | `λ` | `Z` | `b, A ; λ` · se desapila A al leer b |
| 🟩 4 | `q0` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Recorrido en el ADP de la GIC

Recorrido de `aabb` en extra-balanceadas-gic-adp: **La cadena se ACEPTA**

| # | Estado | Entrada pendiente | Pila (tope a la derecha) | Transición |
|---|---|---|---|---|
|  | `q0` | `aabb` | `Z` | configuración inicial |
| 🟥 1 | `q1` | `aabb` | `ZS` | `λ, Z ; SZ` · transición λ, se apila S |
| 🟧 2 | `q1` | `aabb` | `ZB` | `λ, S ; B` · transición λ, se cambia S por B |
| 🟨 3 | `q1` | `aabb` | `ZBCa` | `λ, B ; aCB` · transición λ, se apila aC |
| 🟫 7 | `q1` | `abb` | `ZBC` | `a, a ; λ` · se desapila a al leer a |
| 🟩 4 | `q1` | `abb` | `ZBCCa` | `λ, C ; aCC` · transición λ, se apila aC |
| 🟫 7 | `q1` | `bb` | `ZBCC` | `a, a ; λ` · se desapila a al leer a |
| 🟦 5 | `q1` | `bb` | `ZBCb` | `λ, C ; b` · transición λ, se cambia C por b |
| ⬛ 8 | `q1` | `b` | `ZBC` | `b, b ; λ` · se desapila b al leer b |
| 🟦 5 | `q1` | `b` | `ZBb` | `λ, C ; b` · transición λ, se cambia C por b |
| ⬛ 8 | `q1` | `λ` | `ZB` | `b, b ; λ` · se desapila b al leer b |
| 🟪 6 | `q1` | `λ` | `Z` | `λ, B ; λ` · transición λ, se desapila B |
| 🟥 9 | `q2` | `λ` | `λ` | `λ, Z ; λ` · transición λ, se desapila Z |

### Comparación de resultados

| Cadena | ADP original (ADP) | GIC obtenida (GIC) | ADP de la GIC (ADP) | Resultado |
|---|---|---|---|---|
| `λ` | acepta | acepta | acepta | coinciden |
| `ab` | acepta | acepta | acepta | coinciden |
| `aabb` | acepta | acepta | acepta | coinciden |
| `abab` | acepta | acepta | acepta | coinciden |
| `aababb` | acepta | acepta | acepta | coinciden |
| `a` | rechaza | rechaza | rechaza | coinciden |
| `b` | rechaza | rechaza | rechaza | coinciden |
| `ba` | rechaza | rechaza | rechaza | coinciden |
| `aab` | rechaza | rechaza | rechaza | coinciden |
| `abba` | rechaza | rechaza | rechaza | coinciden |

10 cadenas: 10 coinciden, 0 con discrepancia, 0 sin decidir. Las coincidencias respaldan los casos probados; la construcción justifica la equivalencia.


Coincidencias con la lista de JFLAP: 10 de 10.

## Capturas de JFLAP

Van en `evidencias/practica7/jflap/`. Para cada caso de este documento (`clase-anbn`, `lista6-368`,
`lista6-369`, `extra-balanceadas`):

| Archivo | Contenido |
|---|---|
| `<caso>-01-adp.png` | Autómata original con sus transiciones |
| `<caso>-02-multiple-run.png` | Multiple Run del original (*empty stack*) con la lista de cadenas |
| `<caso>-03-normalizado.png` | Autómata `*-normalizado.jff` y su Multiple Run (*final state*) |
| `<caso>-04-convert-to-grammar.png` | Tabla de Convert to Grammar con las producciones por transición |
| `<caso>-05-gramatica.png` | Gramática exportada y Multiple Brute Force Parse con la misma lista |
