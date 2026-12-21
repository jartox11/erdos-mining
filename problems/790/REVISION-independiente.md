# Erdős #790 — revisión independiente (21-12-2026)

Revisor: sesión de teoría de números, en papel de revisor independiente. Material revisado: `WRITEUP.md`,
`prove790.py` (función `prune` y la estructura general), `independent/verify790.js` (cabecera y ejecución) y
los registros. No he modificado ningún archivo de la sesión autora; solo añado este informe y
`revision_independiente_790.py`.

## Veredicto

- **Teorema 2 (A₁₆ no tiene 6-subconjunto libre de sumas): correcto**, comprobado con código propio.
- **Teorema 1 (todo conjunto de 11 reales tiene un 5-subconjunto libre de sumas): la reducción y los lemas son
  correctos y el cálculo es reproducible**; he reejecutado el verificador exacto independiente y da el mismo
  veredicto. **No he escrito un tercer programa que redemuestre el Teorema 1**: lo que aporto es lectura de la
  reducción, reejecución y comprobaciones exhaustivas parciales con código propio (ver abajo).
- Corolario l(11) = … = l(16) = 5: se sigue correctamente de los dos teoremas.
- Sin objeciones graves. No he encontrado trabajo previo que dé estos valores.

## Objeciones

1. **[Menor] Los dos programas comparten la reducción.** `WRITEUP.md:179-181` lo declara. Es la debilidad real
   del Teorema 1: si la reducción a «átomos» fuera errónea, ambos programas errarían igual. La he revisado
   (§3.1) y es correcta: un contraejemplo es un vector estrictamente creciente en el que los 462 subconjuntos
   son malos; el Lema 2 (prueba de signo sobre generadores) y el Lema 4 (inducción sobre dim V) cierran el
   argumento. Mis búsquedas exhaustivas en cajas (abajo) no usan esa reducción y no la contradicen.
2. **[Menor] Recuento de nodos no determinista en el verificador con hilos.** `WRITEUP.md:175` da 2 127 301 nodos;
   mi reejecución con 8 hilos da 2 127 295 (y 121 082 845 programas lineales frente a «about 121 million»). La
   diferencia viene de carreras benignas en la tabla compartida (un mismo subespacio puede expandirse dos
   veces). El veredicto no cambia, pero conviene decir «≈ 2,13 millones de nodos; el número exacto depende del
   reparto entre hilos», porque el texto afirma en `WRITEUP.md:157` que «the search is deterministic» (cierto
   para `prove790.py`, no para el recuento de `verify790.js`).
3. **[Menor] El cero.** La definición formal (Formal Conjectures, `DistinctSubsetSumFree`) admite el 0 como
   elemento. El Teorema 1 trata reales distintos cualesquiera, así que lo cubre; el Teorema 2 usa un conjunto
   sin 0. No hay problema, pero una frase que lo diga evita la pregunta. (Con 0 permitido, mi búsqueda en
   [−10, 10] encuentra otros conjuntos extremos, p. ej. los pares de −10 a 8.)
4. **[Menor — fuentes] Valores previos.** `WRITEUP.md:12-14` toma l(1..10) y 4 ≤ l(n) ≤ 5 (11 ≤ n ≤ 14) del
   informe del sitio. Coincide con lo que muestra hoy la página del problema. Las referencias asintóticas
   (Choi–Komlós–Szemerédi; Korsky 2026, formalizado en JENW1N/erdos790-lean) no afectan a los valores pequeños.
5. **[Estilo]** `WRITEUP.md:37-38`: «the first n with l(n) ≥ k is C(k,2)+1 for k ≤ 5» es una observación; conviene
   marcarla como tal (no se usa en ninguna prueba).

## Qué he comprobado por mi cuenta

- **Lectura** de §3.1–3.2: recuento de átomos (3·C(11,3) + 4·C(11,4) + 5·C(11,5) = 4125; 55 por subconjunto);
  Lemas 1–4; puntiagudez tras el primer corte (todo átomo tiene suma de coeficientes 1 − |S| ≠ 0); y el criterio
  de poda de `prune` (`prove790.py:65-80`): g se descarta si otro generador h tiene Z(h) ⊇ Z(g); es correcto
  porque la cara mínima de g es {y ∈ K : Z(y) ⊇ Z(g)} y, si g es rayo extremo, esa cara es su propio rayo, de
  modo que ningún otro generador normalizado puede cumplirlo. Sin errores.
- **Código propio** (`revision_independiente_790.py`, escrito sin mirar los programas del autor; la definición
  de «libre de sumas» se implementa por enumeración directa de subconjuntos):
  - Teorema 2: de los 8008 seis-subconjuntos de A₁₆, **0** son libres de sumas; hay 279 cinco-subconjuntos
    libres (p. ej. {−11, −10, −8, −5, −4}).
  - Testigos de las cotas superiores conocidas: {−4,−3,−1,1,2,…,7} y {−3,−2,−1,1,…,7} no tienen 5-subconjunto
    libre; {−2,−1,1,2,3,4} no tiene 4-subconjunto libre; {1,2,3} no es libre.
  - Búsqueda exhaustiva en cajas (no usa la reducción a átomos): el mayor subconjunto de [−B, B] sin
    5-subconjunto libre de sumas tiene **10** elementos para B = 8, 10 y 12, así que todo conjunto de 11 enteros
    de [−12, 12] cumple el Teorema 1; el mayor subconjunto de [−10, 10] sin 4-subconjunto libre tiene 6
    (coherente con l(7) = 4); el mayor de [−10, 10] sin 6-subconjunto libre tiene **16** (coherente con la
    tabla de `WRITEUP.md:192-199`).
  - 3000 conjuntos aleatorios de 11 elementos (enteros en varios rangos y racionales): ningún contraejemplo.
- **Reejecución de los programas del autor**: `prove790.py 7 4` → UNSAT (433 llamadas, como dice el texto);
  `verify790.js 7 4` → TRUE; `verify790.js 10 5` → FALSE con contraejemplo; y
  **`node independent/verify790.js 11 5 --threads 8 --cap 25` → `VERDICT Q(11,5) = TRUE`** en 1518 s en un
  portátil cargado. No he vuelto a ejecutar `prove790.py 11 5` (varias horas de CPU).
- **Trabajo previo**: página del problema en el sitio (solo el informe de julio; ningún envío de terceros) y
  GitHub «erdos 790» (formalizaciones de la cota asintótica de Korsky; nada sobre l(11), …, l(16)).

## Lo que queda sin cubrir

Una redemostración del Teorema 1 con un programa que no comparta la reducción (o un registro de prueba
comprobable sin reejecutar) daría más garantía. Con lo hecho, no veo motivo para dudar del resultado.
