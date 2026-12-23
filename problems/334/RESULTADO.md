# #334: resultado (23-12-2026)

**Parcial, cálculo exacto (tabla finita).** G(y) = menor n ≥ 2 que no es suma de dos enteros positivos y-lisos
(OEIS A062241, a(k) = G(prime(k))). No dice nada de la pregunta asintótica (la mejor f(n)).

## Enunciado obtenido

Para todo primo y ≤ 139, G(y) coincide con el menor pseudocuadrado negativo para los primos impares ≤ y (A045535).
Términos nuevos (OEIS se quedaba en a(29) = G(109) = 2570169839, de 2010):

| k | primo | G = A062241(k) |
|---|---|---|
| 30, 31 | 113, 127 | 328878692999 |
| 32 | 131 | 513928659191 |
| 33 | 137 | 844276851239 |
| 34 | 139 | 1043702750999 |

Es decir: todo n con 2 ≤ n < 1043702750999 es suma de dos 139-lisos (y, por tramos, de dos 113-, 131- y 137-lisos), y
los cuatro números de la tabla no lo son. La coincidencia A062241(k) = A045535(k−1) por la que pregunta OEIS se mantiene
hasta k = 34. De paso se recalculan a(24..29) = 2570169839, que las auditorías de 2026 tomaban de OEIS.

Valores puntuales: F(2570169839) = 113, F(328878692999) = 131, F(513928659191) = 137, F(844276851239) = 139,
F(1043702750999) = 149 (con las sumas explícitas en `results/pointwise_y139.txt`). El primero ya se deducía de OEIS
(a(29) y «a(30) > 2570169839»); lo único que se añade ahí es la suma explícita.

Dato adicional: fuera de los pseudocuadrados, todo n entre 2^26 y 1043702750999 sin factores primos ≤ y tiene una representación
con sumando menor ≤ 20510710 (el peor es n = 776626803367, etapa y = 137); solo 12 enteros necesitan t ≥ 2^24.

## Cómo

- Cota superior: lema del pseudocuadrado negativo (conocido; demostración corta en el WRITEUP con el símbolo de Jacobi
  módulo M).
- Cota inferior: censo de todos los n por etapas (`cover334.mjs`, Node 22). Solo n impares y, de los que el primer pase
  deja abiertos, solo los que no tienen factores primos ≤ y (lema B). Primer pase en paralelo de bits: para cada liso s
  de la ventana se hace OR del patrón de lisos t < 2^20 desplazado (núcleo de 60 bytes en WebAssembly, 128 bits por
  paso). Los que quedan se resuelven recorriendo los lisos hacia atrás con una tabla de bits; si no sale, búsqueda
  exhaustiva. Los lisos de cada ventana salen como productos de dos listas ordenadas (primos ≤ 23 y primos > 23).
- Tiempo: 775 s de reloj con 3 hilos a prioridad baja (unos 1,3·10^9 enteros por segundo), 23-12-2026 de 18:52 a 19:05.

## Comprobado

1. La ejecución reproduce sola los 29 términos publicados (control) y da exactamente un n no representable por etapa.
2. No representabilidad de las cotas por cuatro vías: lema A, búsqueda exhaustiva en la etapa, segunda búsqueda
   exhaustiva con el mayor primo del grupo (60 a 137 millones de lisos probados) y la rutina propia del programa numpy.
3. `pseudosq334.mjs`: los pseudocuadrados calculados desde cero (solo residuos cuadráticos) coinciden fila a fila.
4. `selftest`: recorrido simple sin pase de bits contra el pase de bits en cinco tramos: coinciden.
5. Núcleo WebAssembly contra núcleo JavaScript en dos tramos de 2^28: idénticos.
6. Segundo programa `verify334_np.py` (Python + numpy, otra disposición de datos, sin código común): rehízo los cinco
   estadísticos de TODOS los 15560 superbloques de 2^26 (todo n desde 2^26 hasta 1043702750999) y la parte literal:
   0 discrepancias, y encuentra los mismos nueve n no representables. 3,2 horas de CPU en seis procesos.
7. `check334.py` (biblioteca estándar, 4 a 12 minutos según la carga): lema A, G(y) para y ≤ 61 con la definición literal, 14957 + 12
   testigos, cobertura de las líneas y 13 superbloques recalculados con una tercera implementación. ALL CHECKS PASSED.
8. Revisión independiente (`REVISION-independiente.md`, otra sesión del mismo modelo de IA, programa propio
   `independent/rev334.py` con criba multiplicativa y convolución por FFT): veredicto «sostiene con correcciones» (dos,
   de texto, ya aplicadas; ninguna numérica). Recalculó sin discrepancias los 34 pseudocuadrados, todo n de
   [2, 2570169839], 498 de las 15560 líneas de superbloque (456 en las etapas nuevas, el 2,9 %, con los bordes de etapa
   y los 12 récords), las cinco sumas puntuales y los nueve recuentos de lisos de las búsquedas exhaustivas.

## No comprobado / límites

- Los dos programas los ha escrito la misma IA en la misma sesión: independientes como programas, no como autores.
- Los dos primeros procesos del segundo programa (partes 1/3 y 2/3 de las etapas hasta 113) arrancaron antes de añadirle
  la opción `--seed`, que no cambia el cálculo; por eso su cabecera en el registro es más corta.
- Sin Lean y sin revisión humana. La revisión independiente es otra sesión del mismo modelo de IA, no otro autor.
- La revisión independiente recalculó una muestra de las etapas nuevas (el 2,9 %). Que no haya otro n sin
  representación en el 97 % restante de [2570169839, 1043702750999) descansa en los dos programas del autor
  (`cover334.mjs` y `verify334_np.py`), que sí lo recorren entero.
- Una sola ejecución del censo en un portátil para las etapas 131 a 139; las etapas hasta 113 se ejecutaron dos veces.
- La lista de etapas de `cover334.mjs` recibió dos líneas más (149 y 151) después de la primera ejecución; `run 139` no
  las usa. Con el código final se repitió `run 113` (2 hilos, 634 s): las 4905 líneas de superbloque, los récords y la
  tabla salen idénticos (`results/run_log_rerun_y113.txt`).

## Etapa y = 149, sin terminar

Se empezó la etapa siguiente (n hasta 4306732833311, que daría a(35)) y se paró por tiempo (con la carga del portátil
iba a pasar de la hora): quedaron hechos 639 de los 3039 tramos, seguidos desde el principio, sin ningún n no
representable, o sea que todo n < 1729798078464 sería suma de dos 149-lisos. Es una sola ejecución, no la ha repetido
el segundo programa y no se reclama ni se usa en nada de lo anterior. El avance (`progress.jsonl`) queda en una carpeta
temporal (no se publica) y se reanuda con `node cover334.mjs run 149 3 results <carpeta de avance>` (unos 30 a 45
minutos más con 3 hilos, según la carga).

## Archivos

`cover334.mjs`, `verify334_np.py`, `check334.py`, `pseudosq334.mjs`, `fetch_oeis.py`, y en `results/`:
`table_y139.txt` (34 filas), `blocks_y139.txt` (una línea por superbloque de 2^26), `records_y139.txt`,
`pointwise_y139.txt`, `pseudosquares_y139.txt`, `selftest_y139.txt`, `run_log_y139.txt`, `run_log_rerun_y113.txt`,
`check334_output.txt`, `verify_np_y139.txt`. La revisión: `REVISION-independiente.md` e `independent/` (`rev334.py` y
sus salidas en `independent/salida/`).
