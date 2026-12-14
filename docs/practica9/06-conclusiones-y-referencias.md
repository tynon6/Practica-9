# Conclusiones y referencias

## Conclusiones

1. **Recibir una máquina como dato no basta para ser universal.** Las máquinas del Ejercicio 1 leen un
   AFD codificado y lo simulan, pero su codificación no puede describir escritura ni movimientos y
   siempre se detienen después de |w| vueltas. Deciden un lenguaje recursivo (el del reactivo 461); una
   MTU, en cambio, acepta L_u, que no es recursivo, y por eso tiene que poder no detenerse.
2. **La cota de pasos es lo que separa lo decidible de lo indecidible.** Para un AFD se sabe de antemano
   que se detiene en a lo más |x| pasos, y con eso se construye un algoritmo que siempre termina. Para
   una máquina de Turing no existe esa cota en general, y preguntar si se detiene es el problema de la
   detención.
3. **La codificación determina qué máquinas se pueden simular.** De las dos MTU revisadas, la de
   Copstein no codifica el blanco ni los estados finales, así que no puede ejecutar máquinas que borran
   símbolos o que distinguen aceptar de rechazar. La de lyhng sí, y con ella las 18 simulaciones dieron
   el mismo resultado que la ejecución directa.
4. **Simular cuesta mucho más que ejecutar.** La MTU da entre 3 202 y 390 603 pasos para simular a lo
   más 19 pasos de M, porque en cada paso recorre el código de todas las transiciones y desplaza la cinta
   al escribir códigos de distinta longitud. El poder de la MTU está en que una sola máquina fija ejecuta
   cualquier otra, no en su eficiencia.
5. **Un formato bien definido permite validar.** Al escribir la gramática de la codificación
   (w, transiciones de cinco campos, `F` y finales) el software puede rechazar una cadena mal formada e
   indicar en qué posición falla, algo que la MTU de JFLAP no hace porque supone que la entrada es
   correcta.

## Referencias

Copstein, R. (2017). *universal-turing-machine* [Repositorio de código]. GitHub.
https://github.com/rcopstein/universal-turing-machine

Hopcroft, J. E., Motwani, R. y Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y
computación* (3.ª ed.). Pearson Educación.

Kolesnikov, D. (2017). *DFAtoTuringMachine* [Repositorio de código]. GitHub.
https://github.com/dankolesnikov/DFAtoTuringMachine

lyhng. (2018). *universal-tm* [Repositorio de código]. GitHub. https://github.com/lyhng/universal-tm

Nguyen, T. (2021). *Turing-Machine-TM-that-simulates-DFA* [Repositorio de código]. GitHub.
https://github.com/HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA

Rodger, S. H. y Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*.
Jones and Bartlett.

Sipser, M. (2013). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem.
*Proceedings of the London Mathematical Society, s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230

Yazdankhah, A. (2018). *CS 154 term project: Universal Turing machine* [Enunciado del proyecto].
San José State University. Incluido en el repositorio universal-tm.
