# Ejercicio 1. Máquinas de Turing que simulan AFD

Se analizaron dos repositorios con máquinas de Turing de JFLAP que reciben un AFD codificado junto con
una cadena y responden si el AFD la acepta:

| | DFAtoTuringMachine | Turing-Machine-TM-that-simulates-DFA |
|---|---|---|
| Autor | Kolesnikov (2017) | Nguyen (2021) |
| Archivo principal | `FinalRelease.jff` | `block_machine_new.jff` |
| Organización | 48 bloques; los módulos (`block1` … `block13c`) se guardan también como `.jff` aparte | 3 bloques: `input`, `output_new` y un estado final |
| Modo de uso | Transductor de JFLAP: la salida es `A` o `R` al final de la cinta | Igual |
| Pruebas incluidas | `test data/AYF17TestData.txt` (casos *Accept* y *Reject*) | `Accept_input.txt`, `Reject_input.txt`, `MoreTests.txt` |

## 1.1 Cómo se representa el AFD y su entrada

Los dos repositorios usan la misma idea (es el proyecto del curso CS 154 de la Universidad Estatal de
San José), todo en unario con `1` y con `0` como separador:

| Parte | Forma | Ejemplo (AFD de bⁿaᵐ con m ≤ 1, w = bba) |
|---|---|---|
| Entrada w | código de cada símbolo separado por `0` (a = 1, b = 11, …); vacía si w = λ | `1101101` |
| Transición δ(qᵢ, x) = qⱼ | `D` + código de qᵢ + `0` + código de x + `0` + código de qⱼ | `D101101` = δ(q₂, b) = q₂ |
| Estados finales | `F` + códigos separados por `0` (puede no haber ninguno) | `F1011` |

```text
1101101 D101101 D101011 D110110111 D11010111 D1110110111 D111010111 F1011
   w    └──────────────────────── δ ───────────────────────────────┘ └ F ┘
```

- El estado inicial siempre tiene el código `1`; por eso no se escribe aparte.
- Q y Σ tampoco se escriben: basta con los códigos que aparecen en δ, w y F.
- Los dos suponen que la cadena viene bien formada y no revisan errores.

## 1.2 Cómo procesan la entrada

**Kolesnikov.** Guarda el estado actual en una zona de trabajo y en cada vuelta:

1. busca la primera transición `D` cuyo estado coincide con el actual (bloques 7, 13a–13c), comparando
   unos con marcas `z` y `x`;
2. compara el símbolo de entrada actual con el símbolo de esa transición (bloques 1, 2, 8b–8d), marcando
   con `a` y `y`; si no coincide, borra las marcas y prueba con la siguiente transición (bloques 3, 10 y 11);
3. si coincide, marca el símbolo de w como consumido y copia el estado destino;
4. cuando ya no quedan símbolos de w (bloque 12), el bloque 6 compara el estado actual con cada estado
   de F y escribe `A` o `R`.

**Nguyen.** Hace lo mismo con dos módulos: `input` busca la transición del estado actual con el símbolo
leído y actualiza el estado; `output_new` compara el estado final con la lista F y escribe la respuesta.
La entrada consumida se va marcando, así que cada vuelta corresponde a un paso del AFD.

En los dos casos la cabeza viaja de w a δ y de regreso en cada paso: para k transiciones y |w| símbolos
el número de movimientos crece aproximadamente con |w| · (longitud del código), aunque el AFD solo da
|w| pasos.

### Verificación en el software

Las dos máquinas se importaron con el lector de bloques de JFLAP del software (`src/jflap_bloques.py`,
sección 3 del [Ejercicio 3](05-software.md)) y se corrieron con sus propios casos de prueba:

| Máquina | Casos | Resultado |
|---|---|---|
| Nguyen, `block_machine_new.jff` | 48 *accept* y 46 *reject* | Las 94 terminan con la respuesta esperada (`A` o `R`). |
| Kolesnikov, `FinalRelease.jff` | 9 *reject* y 11 *accept* | No se pudo reproducir: varios bloques (`block1`, `block2`, …) no tienen estado final y desde un mismo bloque salen dos transiciones con el mismo símbolo, así que su comportamiento depende de cómo JFLAP elige la salida de un bloque. El propio README advierte que la máquina tiene errores. |

## 1.3 ¿Qué hace que una máquina sea universal?

Una máquina de Turing **universal** (MTU) es una máquina U que recibe la descripción ⟨M, w⟩ de
**cualquier** máquina de Turing M junto con una entrada w, y se comporta como M sobre w: acepta si M
acepta, rechaza (se detiene sin aceptar) si M rechaza y no se detiene si M no se detiene
(Turing, 1937; Sipser, 2013, sección 4.2; Hopcroft et al., 2007, sección 9.2.3). En símbolos:

L(U) = L_u = { ⟨M, w⟩ | M es una máquina de Turing y w ∈ L(M) }.

Para lograrlo, U necesita:

1. una codificación que pueda describir cualquier MT: estados, alfabeto de cinta con blanco, escritura
   y movimiento a la izquierda o a la derecha;
2. una forma de guardar la cinta de M, que puede crecer sin límite hacia los dos lados y en la que M
   puede escribir;
3. un ciclo que repita sin cota fija: buscar la transición del estado y símbolo actuales, escribir,
   mover la cabeza y cambiar de estado. U no puede saber de antemano cuántos pasos dará M.

## 1.4 ¿Son máquinas universales? No.

Ninguna de las dos es universal, aunque las dos sean "programables" (reciben la máquina como dato):

- **Solo describen AFD.** Una transición `D q 0 a 0 p` no tiene símbolo a escribir ni dirección de
  movimiento, así que no se puede codificar una MT que escriba o que se mueva a la izquierda.
- **La cinta simulada es de solo lectura y se lee una vez.** Cada símbolo de w se consume y nunca se
  vuelve a visitar; no hay forma de que M escriba ni de que use celdas fuera de w.
- **Siempre se detienen.** Hacen exactamente |w| vueltas del ciclo y luego revisan F. Una MTU debe
  poder no detenerse cuando M no se detiene; una máquina que siempre se detiene no puede aceptar L_u,
  porque L_u no es recursivo (Hopcroft et al., 2007, teorema 9.8).
- **Su lenguaje es recursivo**: es precisamente el lenguaje del [ejercicio 461](02-ejercicio-461.md),
  mientras que L_u es recursivamente enumerable pero no recursivo.

Son, más bien, **simuladores universales de AFD**: deciden L_AFD = {⟨B, w⟩ | B es un AFD que acepta w},
el lenguaje A_DFA que Sipser (2013, teorema 4.1) demuestra decidible. La diferencia con una MTU es la
clase de máquinas que pueden simular, no la técnica, que es la misma (buscar la transición en el
código y actualizar el estado).
