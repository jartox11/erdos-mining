# #468: resultado (23-12-2026)

**Parcial, solo cálculo (evidencia numérica, ningún teorema asintótico).** Censo exacto de a(n) = |D_n \ ∪_{m<n} D_m|
para **todo n ≤ 10^9**, mil veces más allá de lo publicado (10^6: informe del sitio y vinnor).

Con U(x) = Σ_{n≤x} a(n), Z(x) = nº de n ≤ x con a(n) = 0, M(x) = máx a(n), R(x) = nº de N ≤ x con f(N) ≤ x:

| x | U(x) | U(x)/x | Z(x) | Z(x)/x | M(x) | R(x)/x |
|---|---|---|---|---|---|---|
| 10^6 (publicado) | 811.945 | 0,811945 | 532.169 | 0,532169 | 32 | 0,67649 |
| 10^7 | 7.969.334 | 0,796933 | 5.425.168 | 0,542517 | 39 | 0,66961 |
| 10^8 | 78.543.929 | 0,785439 | 54.987.469 | 0,549875 | 57 | 0,66416 |
| 10^9 | 776.649.757 | 0,776650 | 555.640.762 | 0,555641 | 68 | 0,66006 |

- **13 récords nuevos** de a(n) tras el 32 de 942480: 33 (2.827.440), 36 (3.603.600), 37 (6.224.400), 39 (7.207.200),
  41 (17.907.120), 42 (18.673.200), 43 (20.420.400), 44 (32.432.400), 46 (35.380.800), 53 (56.019.600),
  57 (74.692.800), 61 (216.770.400) y **68 (563.603.040 = 2^5·3^2·5·7·11·13·17·23)**, cada uno con su lista de
  valores debutantes en `results/records468.json`.
- La media sigue bajando despacio (media local en (5·10^8, 10^9]: 0,77422; baja 0,0130, 0,0105 y 0,0081 por década):
  compatible con un límite positivo, que los datos no fijan (extrapolaciones entre 0,71 y 0,75). La cota demostrada
  por terceros es limsup ≤ 0,97733.
- Más de la mitad de los enteros no estrenan nada (55,56 % hasta 10^9), y tampoco el 55,27 % de los primos.
- El 33,99 % de los N ≤ 10^9 no tiene testigo m ≤ 10^9 (incluye los N sin ningún testigo, como 1 y 4, para los que
  f no está definida; 31,279 % en 10^5, dato de Kovač, reproducido).
- M(x)/ln x pasa de 2,32 (10^6) a 3,28 (10^9): el máximo crece más deprisa que log x en este rango; las cotas
  inferiores demostradas son del orden de √(log x).
- Histograma completo en 10^9, tabla en cada múltiplo de 10^6, lista de los 40 n con a(n) ≥ 55 y SHA-256 de
  a(1..10^9) (`ccd40bd4…f0c6`) en `results/`.

## Cómo está comprobado

1. Reproduce todo lo publicado: el SHA-256 de a(1..10^6) es el que publica el informe del sitio (coincidencia
   término a término con sus dos algoritmos), los b-files de A387502 y A387503 hasta 10^4 (`compare_oeis468.py`,
   descarga con SHA-256), el 31,279 % de Kovač y π(10^k).
2. Segundo programa independiente (`indep468.mjs`: factoriza, lista de divisores por mezcla, todas las sumas prefijo,
   un hilo, secuencial): archivo a(1..10^9) idéntico byte a byte (1828 s).
3. Variante del programa principal sin el lema 1 y con otra partición (2 hilos, bloques de 2·10^6): archivo idéntico;
   generó 19.877.697.634 sumas prefijo = Σ(τ(n) − 1), exacto.
4. Repetición del programa principal: idéntico. Popcount del mapa de bits = U(10^9).
5. `check468.py` (biblioteca estándar): tercer algoritmo (barrido global de divisores) hasta 10^7 en unos 3 min contra
   tabla, histogramas, récords con sus listas y SHA; el lema 1 contra la definición literal; coherencia de las 1054
   filas. Pasa también en copia limpia de la carpeta (23-12-2026, prioridad baja: límite 10^6 en 11 a 99 s según la
   carga del equipo; límite 10^7 en 188 s).
6. Revisión independiente y adversarial (`REVISION-independiente.md`, veredicto «sostiene con correcciones», todas de
   texto). El revisor, otro agente de IA, escribió antes de leer el código un tercer programa completo
   (`independent/rev468_bitmap.mjs`: definición literal, sin el lema 1, las 19.877.697.634 sumas prefijo; 3 hilos,
   597 s): archivo a(1..10^9) idéntico byte a byte, y con él las 1054 filas, los 28 puntos de control con sus
   histogramas, los 28 SHA-256, los 27 récords con sus listas y los 40 enteros con a(n) ≥ 55. Su segundo programa
   (`independent/rev468_owner.py`, Python + numpy, por mínimo, sin orden ni mapa de bits) llega a 10^8 en 191 s y
   coincide en los 25 SHA-256 y en 154 filas. Revisó los lemas 1 a 3 y leyó los dos programas: ningún error.

## Qué no

- Ningún enunciado asintótico: ni límite de la media, ni densidad de ceros, ni orden del máximo.
- Por encima de 10^8 (hasta ahí llega el programa en numpy; el comprobador corto, hasta 10^7) la corrección descansa
  en la coincidencia de tres programas completos en JavaScript (dos del autor y el del revisor, dos agentes de IA) y
  una variante, todos en el mismo portátil, no en un certificado corto (no hay certificado barato de que un valor NO
  aparece antes).
- El revisor no repitió los 10^9 con los programas del autor: desde copia limpia los ejecutó hasta 5·10^7 y 2·10^7.
- El archivo de 1 GB con a(1..10^9) no va al repositorio (sí sus SHA-256); los tres programas lo regeneran.
- Los nombres de los autores citados para las partes ii y iii no se han comprobado en los artículos.
- Sin revisión humana (la revisión adversarial es de otro agente de IA).

## Novedad (estrecha: es dato, decirlo al enviar)

La teoría de la parte i está muy ocupada (vinnor, jackanderson, Zhang, Lopez el mismo 23-12, Palomar) y las partes ii
y iii están resueltas. Lo nuevo aquí es solo el dato entre 10^6 y 10^9; el lema 1 es la compresión por mcm ya
publicada. No se ha leído erdosproblems.com: una tabla que solo estuviera allí se nos habría escapado. La copia del
hilo del foro que trae przchojecki/agentic-erdos es del 8-05-2026 (datos de Kovač hasta 10^5). Novedad vuelta a mirar
el 23-12-2026 por la noche (página del sitio, búsquedas en GitHub): sin envíos ni tablas de terceros.
