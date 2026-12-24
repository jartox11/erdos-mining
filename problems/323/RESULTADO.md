# #323: resultado (24-12-2026)

**Parcial computacional.** Nada demostrado. Las dos preguntas del problema están reclamadas por terceros (Liu,
diciembre de 2026, en Lean y condicionadas a un preprint de OpenAI sin arbitrar); sigue abierta la variante
«¿f_{k,k}(x) = o(x) para k > 2?», que es a la que apuntan los datos.

- Tablas exactas de f_{k,k}(x) para k = 5, 6, 7, 8 hasta 10^15 (f_{5,5}(10^15) = 5478635015632), con
  el número exacto de tuplas T y de coincidencias T − f. Lo publicado: siete valores de f_{5,5} hasta 8·10^6
  (agentic-erdos) y uno de Roy; nada de k = 6, 7, 8.
- Observación: la densidad f/x baja de década en década, pero al ritmo de T/x, que tiende a c_k > 0; la
  proporción f/T se mantiene por encima de 0,990 (k = 5, 6) y de 0,9996 (k = 7, 8). Nada en el rango sugiere
  f_{k,k}(x) = o(x), aunque el rango discrimina poco.
- Tablas exactas para m < k con m ≥ 4 hasta 10^14: (5,4), (6,5), (7,6), (6,4); el cociente con el término
  principal reclamado baja hacia 1 y el resto es del orden x^{(m−1)/k}.
- Tres potencias (no es nuevo, es comprobación): f_{5,3} hasta 10^16 y f_{6,3} hasta 10^18 por ordenación; las
  listas de enteros con dos representaciones (811 y 193) son idénticas a las de Moore (2009-2010) y a los b-files
  de OEIS A345010 y A116643. Corrección: el f_{6,3}(10^16) publicado en agentic-erdos (15162394) está mal por 1451;
  el exacto es 15163844 (causa reproducida: sumas en doble precisión por encima de 2^53).
- Método: mapa de bits por ventanas sobre tuplas no decrecientes (CPU y dos versiones para la gráfica) y
  ordenación para m = 3.
- Comprobado: valores de OEIS para (3,3), (4,4), (4,3); tres programas entre sí; recálculo independiente completo
  hasta 10^13; revisión del código de la gráfica; recálculo independiente de 10^13 a 10^14 completo en los
  11 pares; muestras de 3.001 a 3.296 bloques (de 90.000) entre 10^14 y 10^15 para k = 5, 6, 7 y 8; tuplas T
  recontadas en todas esas tablas. 111.622 bloques en total, sin diferencias.
- Sin comprobar: por encima de 10^14, el resto de los bloques (cerca del 96,5 % de cada tabla) descansa en una sola
  pasada de la gráfica.
