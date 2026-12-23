# Erdős #413 — resultado (sesión r7b-413, 23-12-2026)

Estado: parcial revisado por una sesión independiente (veredicto «sostiene con correcciones», ver
`REVISION-independiente.md`) y cerrado con esas correcciones aplicadas el 23-12-2026. Etiqueta: PARTIAL.

## Qué se ha obtenido

1. **Teorema (demostrado en WRITEUP §3).** Para cada K ≥ 1 fijo,
   #{K < n ≤ x : ω(n−k) ≤ k, k = 1..K} ≤ C_K · x (log log x)^{K(K−1)/2} / (log x)^K.
   **Corolario:** el número de barreras de ω y de Ω hasta x es O_A(x/(log x)^A) para todo A.
   Lo publicado era O(x/log² x) (Mian–Siddique, Signifer, `paper/main.tex`, teorema 4.2), con la nota (observación
   4.3) de que un exponente mayor que 2 «no está disponible». La prueba: parte z-lisa de cada n−k (con z = x^{1/(4K²)}), a lo sumo k−1 primos en ella,
   criba de dimensión K en la progresión que fijan las partes lisas (teorema 2.4 de las notas de Ford, criba de
   Brun–Hooley) y suma sobre las tuplas. Consecuencia: ningún ajuste C/(log n)^α con α fijo (el 3,76 de Lu) puede
   ser la ley verdadera; los exponentes locales no pueden quedarse acotados mientras siga habiendo barreras
   (lim sup = ∞). Que tiendan a infinito no está demostrado. El teorema es una aplicación directa de una criba
   estándar: lo nuevo es el enunciado sobre barreras, no la técnica.

2. **Censo exacto hasta 10^11** (cuenta n ≥ 1):

   | k | B_ω(10^k) | mayor barrera de ω | B_Ω(10^k) | mayor barrera de Ω |
   |---|---|---|---|---|
   | 9 | 1.288.603 | 999.998.424 | **81.733** | **999.998.424** |
   | 10 | 8.653.561 | 9.999.998.784 | **505.147** | **9.999.980.700** |
   | 11 | 60.042.133 | 99.999.993.294 | **3.265.504** | **99.999.985.200** |

   Nuevo: las columnas de Ω desde 10^9 (lo publicado llegaba a 10^8). Las de ω en 10^10 y 10^11 **no son
   novedad**: backlands420 las publicó el mismo día a las 18:21 UTC (nuestro cálculo terminó a las 18:09 UTC y
   estaba en verificación); coinciden década a década. La lista completa de las 3.265.504 barreras de Ω está en
   `results/bigOmega_barriers_1e11.txt.gz` (SHA-256 del texto sin comprimir de9873dc…ccfc33).

3. **Tablas de niveles** (primer k con ω(n−k) > k, para todo n ≤ 10^11): N_3(10^11) = 92.717.408,
   N_4 = 63.223.553, N_5 = 61.944.283, N_6 = 60.042.212; los niveles 7 y 8 aparecen por primera vez entre 10^10 y
   10^11 (66 y 13 enteros). Exponente local: 3,65 → 3,71 → 3,78 (ω); 4,45 → 4,45 → 4,49 (Ω). En (10^9, 10^11]
   ninguna barrera de ω tiene n−1 potencia propia de primo. Los recuentos de niveles por bloque de 10^9 están en
   `results/levels_by_block413.json`.

4. **Exceso** max_{m<n}(m+ω(m)) − n para n ≤ 10^9 (y 3·10^9): histograma en `results/`. Solo es un dato numérico:
   el exceso es la «altura» H_f(n) de Erdős (1979, pág. 72) y su ley límite (Gumbel, tamaño típico
   log log n + (1+o(1))·√(log log n · log log log n)) está publicada desde el 14-12-2026 en
   1337isnot1337/solved-conjectures, `results/erdos-barrier-heights`.

## Qué está comprobado y cómo

- Controles con lo publicado (`controls413.py`): b-files de A005236 y A068597 término a término; lista de Lu
  (200.211) término a término; el SHA-256 de nuestra lista 0..10^9 es el que publica Signifer para la suya
  (ec35ba17…2b4e1); sus recuentos por década, sus 18 casos de potencia de primo, sus primos seguros y sus
  mayores barreras de Ω certificadas en Lean; 99.840 de Selfridge; recuentos y mayores barreras de backlands420.
- Dentro del programa, dos pruebas (definición por máximo acumulado y criterio local) coinciden para todo
  n ≤ 3·10^9.
- Segundo programa (`indep413.py`, numpy, división exacta, sin logaritmos): 8.408 subbloques distintos de los
  100.000 de 10^6 (todo (0, 3·10^9], todo (99·10^9, 10^11] y 4.500 sorteos al azar), sin discrepancias.
- Comprobador corto (`check413.py`, biblioteca estándar, unos 2 minutos según la carga: 108 s y 142 s a prioridad
  baja en el cierre, 78 a 177 s antes de añadir el último paso; probado en una copia limpia de la carpeta): definición
  hasta 2·10^6, coherencia de tablas, «mayor barrera ≤ 10^k» para k = 7..11, 24 subbloques al azar y, desde el cierre, la lista publicada de
  Ω (SHA-256, los 100.000 subbloques, la tabla y los términos hallados en los pasos anteriores) y las tablas de
  niveles por bloque. ALL CHECKS PASSED.
- El archivo final `census413.mjs` (tras renombrar los volcados y retocar comentarios) reproduce seis bloques de
  producción (los tres primeros y los tres últimos) con cifras idénticas.
- Lista completa de ω (60.042.133 barreras) contra backlands420: mismo hash de 64 bits de la lista ordenada
  (1235966bffa39e45) y mismo hueco máximo (36.030 tras 98.622.754.500); `results/hash413.json`. Ojo: su constante
  inicial no es la FNV estándar (le falta una cifra); se usa la de su código.
- El censo completo se ha ejecutado dos veces (la segunda con volcado de listas, 672 s): registros idénticos.
  Toda barrera de Ω está en la lista de ω y, desde 12, es múltiplo de 12.
- **Revisión independiente** (otra sesión de IA, con dos programas propios escritos antes de leer los nuestros;
  `independent/`): censo COMPLETO de Ω hasta 10^11 con otro método (progresión n = 12t), misma lista elemento a
  elemento (3.265.504 barreras, mismo SHA-256), mismos 100.000 subbloques, acumulados, hueco máximo y niveles de Ω;
  y ω y Ω con niveles, exceso y estructura en 26·10^9 enteros (todo (0, 1,1·10^10] y 15 bloques de 10^9 más):
  26.000 subbloques, tablas de niveles hasta 10^10, histogramas del exceso, tabla 1 hasta 10^10 y estructura de
  las décadas 7 a 10, sin discrepancias. El nivel 1 hasta 10^11 lo contrastó con valores clásicos de π(x). Leyó la
  prueba paso a paso y el teorema 2.4 en el PDF de Ford: sin errores en la prueba.

## Qué no está comprobado

- La prueba del teorema no la ha leído una persona ni está formalizada (la ha leído una segunda sesión de IA); se
  apoya en un teorema de criba citado (leído en las notas de Ford; el enunciado equivalente de Halberstam–Richert
  no se ha consultado y ya no se cita por número). Constantes C_K sin calcular.
- Que los exponentes locales tiendan a infinito: no está demostrado (solo que no se quedan acotados).
- Niveles de ω (N_2..N_6 en 10^11 y los 66 + 13 enteros de niveles 7 y 8): la revisión los recalculó en 16 de los
  90 bloques de (10^10, 10^11] y en todo hasta 1,1·10^10; los otros 74 bloques descansan en un solo programa.
  N_1 está contrastado con π(x) y B_ω con la lista ajena.
- La lista de ω por encima de 1,1·10^10 solo está recalculada por la revisión en 15 bloques; el resto lo respalda
  el hash de 64 bits de backlands420 (hash, no lista contra lista).
- El censo de Ω ya no está en esta lista: la revisión lo recontó entero con otro método (antes solo tenía segundo
  programa en el 8,4 % de los subbloques).
- La revisión no ejecutó `controls413.py`, `indep413.py` ni `hash413.mjs`; rehízo sus comparaciones con programas
  propios.
- Zenodo: la API no respondió en la primera pasada (403); en la revisión sí: un registro sobre el #413
  (10.5281/zenodo.24765171, parte ii en Lean según Lau), nada sobre recuentos ni cotas.

## Incidencias

- Windows no distingue mayúsculas en nombres de archivo: `omega_<lo>.txt` y `Omega_<lo>.txt` eran el mismo
  archivo y el segundo volcado pisaba al primero. Lo cazó una aserción del agregador; los volcados se llaman ahora
  `list_omega_*` y `list_bigOmega_*`. No afectó a la producción (sin volcados).
- A `nice -n 19` los hilos compiten con otros cálculos de la misma máquina: el censo tardó
  985 s de reloj con 3 hilos (2.941 s de hilo); la velocidad por bloque osciló entre 17 y 70 s.

## Recomendación

Enviar como PARTIAL con el teorema por delante (presentado como aplicación de una criba estándar), el censo de Ω
como dato nuevo y las tablas de niveles. No presentar como novedad ni el recuento de ω ni el estudio del exceso.
