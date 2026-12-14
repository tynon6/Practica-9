# Conclusiones y referencias

## Conclusiones

1. **La técnica de marcar y regresar resuelve casi todos los reconocedores.** Las máquinas que
   reconocen lenguajes (393, 394, 395 y 406) marcan un símbolo y buscan su pareja en cada vuelta. En
   cada vuelta se marca al menos un símbolo y la entrada es finita, así que siempre se detienen. Por
   eso sus lenguajes, además de recursivamente enumerables, son **recursivos**. 395 reconoce aⁿbⁿcⁿ,
   que no es independiente del contexto: con esta máquina se ve que las máquinas de Turing van más allá
   de los autómatas de pila de las prácticas 6 y 7.
2. **Calcular una función es dejar el resultado en la cinta.** En 396 a 401, 404 y 405 lo importante es
   el contenido final, no solo si se acepta. La cinta tiene que poder crecer hacia ambos lados: el
   contador de 399 y los acarreos de 396 y 397 escriben a la izquierda de la entrada.
3. **Una máquina puede no detenerse, y eso no es un rechazo.** Los generadores 402 y 403 corren sin
   fin a propósito. Por eso el simulador tiene un límite de pasos configurable y distingue *acepta*,
   *rechaza* e *inconcluso*. Un resultado inconcluso no dice nada del lenguaje: la máquina podría
   detenerse más adelante. Esta es la diferencia práctica entre los lenguajes recursivos y los
   recursivamente enumerables.
4. **Las varias cintas simplifican el diseño sin agregar poder.** En 407 y 408, una segunda cinta
   permite copiar y comparar sin ir y venir sobre la misma cinta. Cualquier máquina multicinta se puede
   simular con una de una cinta (Hopcroft et al., 2007, sección 8.4.2), con más pasos. Lo mismo pasa
   con el movimiento S, que se reemplaza por R y L.
5. **La máquina universal ejecuta cualquier máquina a partir de su código.** La MTU solo trabaja con
   ceros y unos y obtiene los mismos resultados que la simulación directa, pero revisa cientos de
   celdas del código para dar unos cuantos pasos. Esto muestra el costo de interpretar una máquina en
   lugar de ejecutarla. La codificación es además la base para hablar de máquinas que reciben otras
   máquinas como entrada (Hopcroft et al., 2007, cap. 9).

## Referencias

Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introduction to automata theory, languages, and
computation* (3rd ed.). Pearson Addison-Wesley.

Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*.
Jones and Bartlett.

Sipser, M. (2013). *Introduction to the theory of computation* (3rd ed.). Cengage Learning.

Turing, A. M. (1937). On computable numbers, with an application to the Entscheidungsproblem.
*Proceedings of the London Mathematical Society, s2-42*(1), 230–265.
https://doi.org/10.1112/plms/s2-42.1.230
