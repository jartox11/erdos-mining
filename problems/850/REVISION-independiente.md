# Erdős #850 — revisión independiente (21-12-2026)

Revisor: sesión de teoría de números, en papel de revisor independiente. Material revisado: `WRITEUP.md`,
`rad3.c` (versión publicada, leída entera), `results/` (400 unidades y `enum.log`) y la salida de
`collect850.py`. No he modificado ningún archivo de la sesión autora; solo añado este informe,
`revision_enum850.js` y `revision_independiente_850.py`.

## Veredicto

- **Corrección: correcto.** El argumento decide la afirmación y mi enumeración independiente completa coincide
  con la del autor en número de casos y en suma de control.
- **Novedad: el alcance 10¹⁸ para el Corolario NO es nuevo** (objeción 1). Sí parece propio el enunciado más
  fuerte rad(n(n+1)(n+2)) ≥ 3n y el criterio de recuento verificable.

## Objeciones

1. **[Grave — novedad] Cálculo previo público con el mismo método y la misma cota.**
   github.com/GeoYWang/erdos-850-458 (un solo commit, 20-12-2026 07:02 UTC, hecho con Claude) afirma:
   «complete search over all y ≤ 10^18 (any x < y). One of y, y+1, y+2 has rad(t)^3 < 2t; all such t are
   enumerated and the two neighbours are factored. Result: no solution», con registros y validación contra una
   criba directa. Es el Lema 1 de `WRITEUP.md:33-37` con K = 1 y da el Corolario de `WRITEUP.md:14` tal cual.
   `WRITEUP.md:20-27` («What was known») no lo menciona. Diferencias reales a favor de este trabajo: (a) la
   desigualdad con K = 3, que es más fuerte que «no hay solución» y es óptima (n = 2); (b) el criterio de
   prueba con recuento y suma de control comprobables, mientras que aquel repositorio se describe como
   «uncertified computations»; (c) verificación independiente. En la página del problema del sitio no figura
   ningún envío de terceros a día de hoy. *Corrección:* citar ese repositorio en «What was known» y presentar
   el resultado como «el mismo alcance, con una desigualdad más fuerte y un cálculo verificable», no como el
   primer cálculo hasta 10¹⁸. No he leído su código ni comprobado sus registros.
2. **[Menor — novedad] Otros trabajos de 2026 sin citar**, de menor alcance: Wilder (búsqueda hasta 4,6·10¹¹),
   Mujtaba (Zenodo 24641496; cotas 10¹⁴–10¹⁵ y exclusiones estructurales), Gao (Lean: cinco términos bastan),
   Chowdhury y Cebrian (ramas con divisibilidad). No afectan a la corrección.
3. **[Menor] El cálculo de 10¹⁸ se hizo con una versión anterior de `rad3.c`.** `WRITEUP.md:94-96` lo declara. No
   he visto esa versión; lo que he comprobado es que la versión publicada es correcta y que el resultado
   agregado de las 400 unidades (recuento y suma de control) coincide con una enumeración hecha con código
   mío. Eso garantiza que las unidades recorrieron exactamente los m correctos con el radical correcto; que la
   prueba de cada terna fuese la correcta en la versión antigua descansa en la palabra del autor y en que
   ambas versiones den lo mismo en las pruebas 1–4. Sería más limpio repetir al menos unas cuantas unidades
   con la versión publicada y comparar las líneas `DONE`.
4. **[Menor] La suma de control no detecta todo.** Dos errores que se compensen (un m omitido y otro repetido con
   la misma contribución) pasarían; es astronómicamente improbable, pero el texto podría decir «count and
   checksum» en vez de dar a entender una comparación elemento a elemento.
5. **[Estilo]** `WRITEUP.md:16-18`: el paso «rad(y(y+1)(y+2)) divides y − x and is therefore < y» usa x ≥ 1;
   decirlo. Y «larger member» conviene definirlo (y).

## Qué he comprobado

- **Argumento.** Lema 1 (R₀R₁R₂ = rad(y(y+1)(y+2))·(2 si y es par), luego el menor R_i cumple R_i³ < 2KY y por
  tanto R_i ≤ B); Lema 2 (c con a lo sumo tres factores primos > 31699 cuando n < 31700⁴; casos primo, q², q³ y
  la cota rad(c) ≥ √(31700·c) ≥ 178·⌊√c⌋); el Corolario. Sin errores. B = 1 817 121 es el menor entero con
  B³ ≥ 6·10¹⁸.
- **`rad3.c` (versión publicada), línea a línea.** `radlb`: división por 2 y por los primos impares ≤ 31699 con
  inverso modular, corte cuando p² > n (resto primo), y los cuatro casos del Lema 2; `triple`: rechaza solo
  cuando el producto de cotas inferiores alcanza K·y (o 2K·y si y es par), sin desbordamiento en 128 bits; los
  ceros de vecinos fuera de rango nunca entran en una terna válida; `test` examina y = m, m−1, m−2; `dfs`
  recorre todos los m ≤ Y+2 con rad(m) ≤ B una sola vez y el contador de tareas es el mismo en todos los
  procesos, así que las 400 unidades parten el trabajo sin solaparse. La guarda `Y+2 < 31700⁴` es exacta.
- **Recuento propio de `results/`.** 400 líneas `DONE`, ids 0..399, todas con Y = 10¹⁸, K = 3, B = 1 817 121,
  W = 400; suma de `tested` = 976 727 167; suma de `triples` = 2 930 181 498; suma de `chk` mod 2⁶⁴ =
  8542131950802759642; `hits` = 0 y `unresolved` = 0 en todas; ninguna otra línea. `collect850.py` imprime
  `RESULT: PROOF CRITERION MET`.
- **Enumeración independiente completa** (`revision_enum850.js`, Node con enteros exactos, reparto propio en 6
  procesos; validada contra fuerza bruta para Y = 10⁶): **976 727 167 números m ≤ 10¹⁸ + 2 con rad(m) ≤ B y suma
  de control 8542131950802759642**, idénticos a los del autor.
- **Fuerza bruta propia** (criba completa): los y ≤ 3·10⁶ con rad(y(y+1)(y+2)) < 60y son 40, como dice el
  texto, y con K = 3 no hay ninguno; el mínimo de rad/y es 3, en y = 2.
- **Control por muestreo de las ternas** (`revision_independiente_850.py muestra`): 244 180 pares (m, rad(m))
  tomados de mi enumeración (uno de cada 4000); para cada uno compruebo rad(m) y, con una rutina propia de
  cotas inferiores de radicales, que y = m, m−1, m−2 cumplen la desigualdad. **En curso al escribir esto** (Python a prioridad baja); sin fallos hasta el momento, resultado final pendiente.
- **Trabajo previo**: página del problema en erdosproblemaday (solo el informe de julio) y GitHub «erdos 850»
  (los repositorios de las objeciones 1 y 2). No he usado erdosproblems.com.
