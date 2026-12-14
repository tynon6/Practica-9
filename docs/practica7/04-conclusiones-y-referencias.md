# Conclusiones y referencias

## Conclusiones

1. **Las dos conversiones son constructivas.**
   - De una gramática se obtiene un autómata de pila de tres estados que simula sus derivaciones por la
     izquierda.
   - De un autómata se obtiene una gramática cuyas variables [p,X,q] describen lo que lleva de p a q
     quitando X de la pila.

   La equivalencia queda justificada por la construcción. Las pruebas con cadenas solo la respaldan:
   en todos los casos hubo 0 discrepancias entre resultados concluyentes, en las listas del
   repositorio y en todas las cadenas hasta longitud 8.
2. **La conversión de ADP a GIC produce muchas producciones inútiles.** Una transición que mete k
   símbolos aporta |Q|ᵏ producciones, y muchas usan variables que nunca generan una cadena.
   - En el reactivo 368 quedaron 13 de 22 producciones.
   - En el 369 quedaron 11 de 28.
   - En `anbn` de la Práctica 6, que acepta por estado final y primero se pasa a pila vacía, quedaron
     9 de 93.

   Eliminar los símbolos inútiles no cambia el lenguaje y hace legible el resultado. En el ejemplo de
   clase, una simplificación a mano lleva a S → aC | λ, C → aCb | b.
3. **El criterio de aceptación importa.**
   - La construcción de ADP a GIC necesita aceptación por pila vacía. Un autómata que acepta por estado
     final debe pasarse antes a pila vacía, con un fondo nuevo para que vaciar la pila original no
     cuente como aceptación.
   - El autómata que se obtiene de una gramática acepta por los dos criterios a la vez.
4. **JFLAP exige una forma normalizada.** Para que JFLAP convierta un autómata a gramática, hay que
   llevarlo a una forma con un solo estado final, en la que cada transición saca un símbolo y mete cero
   o dos. Los archivos `*-normalizado.jff` cumplen esas condiciones y aceptan lo mismo que el original.
5. **No determinismo y límites de exploración.** El autómata de una gramática es no determinista por
   naturaleza: en cada variable con varias producciones debe probar todas. Con recursión por la
   izquierda (reactivo 380), la exploración ya no termina por sí sola: sin un criterio adicional, los
   rechazos quedan **inconclusos**. Por eso el reporte distingue *acepta*, *rechaza* e *inconcluso*.
   Una poda que se justifica a partir de la gramática decide todos los casos sin cambiar ningún
   resultado.
6. **El analizador de Earley evita depender del simulador.** Comparar el autómata solo contra otro
   autómata no detectaría un error común a ambos. Earley trabaja directamente sobre la gramática, sin
   formas normales, y da la derivación que se muestra junto al recorrido.

## Referencias

Aycock, J., & Horspool, R. N. (2002). Practical Earley parsing. *The Computer Journal, 45*(6),
620–630. https://doi.org/10.1093/comjnl/45.6.620

Earley, J. (1970). An efficient context-free parsing algorithm. *Communications of the ACM, 13*(2),
94–102. https://doi.org/10.1145/362007.362035

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3rd ed.). Pearson Addison-Wesley.

Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*.
Jones and Bartlett.

Sipser, M. (2013). *Introduction to the theory of computation* (3rd ed.). Cengage Learning.
