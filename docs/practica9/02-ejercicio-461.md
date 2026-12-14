# Ejercicio 1 (continuación). Reactivo 461 de la Lista 8

> Demuestre que L = {⟨M, x⟩ | M es un AFD y M se detiene con x} es recursivo.

## Idea

Un AFD lee un símbolo en cada paso, siempre se mueve a la derecha y nunca escribe. Por eso **se detiene
con cualquier x después de, a lo más, |x| pasos**: cuando lee el último símbolo (o cuando falta una
transición, si el AFD es incompleto) ya no tiene qué hacer. Entonces la pregunta "¿M se detiene con x?"
siempre tiene respuesta *sí* cuando M es un AFD, y el lenguaje se reduce a revisar que la cadena sea la
codificación de un AFD seguida de una entrada:

L = {⟨M, x⟩ | ⟨M, x⟩ está bien formada y M es un AFD}.

## Algoritmo que siempre se detiene

Entrada: una cadena c sobre {0, 1, D, F} con el formato del [Ejercicio 1](01-analisis-repositorios.md#11-cómo-se-representa-el-afd-y-su-entrada).

1. **Revisar el formato.** Recorrer c una vez y comprobar que tiene la forma x (D t)* F f, donde x y f
   son bloques de unos separados por un solo 0 y cada t tiene exactamente tres bloques (q, a, p). Si no,
   **rechazar**.
2. **Revisar que sea determinista.** Comparar las parejas (q, a) de todas las transiciones; si una se
   repite, M no es un AFD: **rechazar**. Son a lo más k² comparaciones para k transiciones.
3. **Simular con un contador.** Empezar en el estado 1 con un contador n = 0. Mientras n < |x|: buscar
   δ(q, xₙ₊₁) entre las k transiciones; si no existe, M se detuvo antes de tiempo, ir al paso 4; si
   existe, cambiar de estado y aumentar n.
4. **Aceptar.** M se detuvo (después de n ≤ |x| pasos).

El paso 3 no es necesario para decidir L (por la idea de arriba, todo AFD bien codificado se detiene),
pero muestra el argumento con el que se justifica la cota y permite reportar además si M acepta x.

## Por qué siempre termina

- Los pasos 1 y 2 recorren una cadena finita un número finito de veces.
- El ciclo del paso 3 da a lo más |x| vueltas, porque n aumenta en cada vuelta y se detiene en |x|; cada
  vuelta revisa a lo más k transiciones.
- Ninguna parte depende de que M se detenga "por su cuenta": la cota |x| se conoce antes de empezar.

En total el algoritmo hace O(|c| + k² + |x| · k) operaciones y siempre se detiene, aceptando o
rechazando. Una máquina de Turing de varias cintas puede hacer lo mismo (copia x a una cinta para usarla
como contador, guarda el estado actual en otra y recorre las transiciones en la de entrada), y una de
varias cintas se puede simular con una de una cinta (Hopcroft et al., 2007, sección 8.4.2). Por lo
tanto existe una MT que acepta L y se detiene con toda entrada: **L es recursivo**. ∎

## Comparación con el problema de la detención

El mismo lenguaje con "M es una máquina de Turing" en lugar de "M es un AFD" es el problema de la
detención, que no es recursivo (Turing, 1937; Sipser, 2013, teorema 5.1). La diferencia está en la cota:
para un AFD el número de pasos está acotado por |x|, mientras que una MT puede volver a leer y escribir
celdas sin límite y no hay forma general de saber de antemano cuántos pasos dará. Las máquinas del
Ejercicio 1 aprovechan esa cota: siempre terminan, y por eso no son universales.

## Implementación

El algoritmo está en [`src/afd_codigo.py`](../../src/afd_codigo.py) (`decidir`) y se prueba en
[`tests/test_afd_codigo.py`](../../tests/test_afd_codigo.py) con el ejemplo del repositorio de
Kolesnikov, con AFD incompletos y con cadenas mal formadas. En todos los casos la función regresa una
decisión y el número de pasos simulados nunca pasa de |x|.
