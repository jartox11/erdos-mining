# #979 (k = 4): revisión independiente y adversarial

Fecha: 23-12-2026. Revisor: otra instancia de IA, con programas propios escritos **antes** de leer
`enum4.*`, `reps4.py`, `verify.py` y `search5.*` (solo había leído WRITEUP, RESULTADO y SUBMISSION, y mirado
el formato de los `.jsonl`). Programas y salidas en `independent/` e `independent/out/`.

**Veredicto: sostiene con correcciones.** No he encontrado ninguna discrepancia numérica ni ningún error en
el código. Las correcciones son de texto (apartado 7) y queda una salvedad real, ya declarada por el autor y
ahora más acotada: en [10^16, 10^17) el recuento de multiplicidades solo tiene una pasada completa.

## 1. Enunciado y convención

Coinciden las tres fuentes y el WRITEUP; no hay diferencia de convención.

- Formal Conjectures (`ErdosProblems/979.lean`): `solutionSet n k` = multiconjuntos de ℕ de cardinal k,
  todos primos, con suma de k-ésimas potencias n; se cuenta su cardinal. Es decir: no ordenadas, con
  repetición, cualquier primo (el 2 incluido).
- erdosproblemaday.com/report/979 (informe de trabajo, 28-07-2026, estado PARTIAL): trabaja con
  U_4(n) = #{p ≤ q ≤ r ≤ s primos : p^4 + q^4 + r^4 + s^4 = n}, primos repetidos y el 2 admitidos
  (64 = 4·2^4), y M_4(r) = min{n : U_4(n) ≥ r}. Da M_4(1..4) = 64, 726724, 141339844, 199898912404 (primos
  ≤ 668, 9.381.251 cuádruplas) y **M_4(5) ≥ 5.212.641.500.689 = 1511^4** (primos < 1511, 139.389.580
  cuádruplas), con «M_4(5) = ∞» permitido. No da recuentos de enteros con 2, 3 o 4 representaciones.
- Ojo, ya bien dicho en el WRITEUP: OEIS A349764, A374230 y A374272 son de primos **distintos** y «exactamente
  n formas»; coinciden con M_4(4) porque las cuatro representaciones de 199898912404 no repiten primo.

10^17 / 1511^4 = 19.184: «unas 19.000 veces» es correcto.

## 2. Qué recalculé y hasta dónde coincide

Dos programas, con dos descomposiciones distintas de la del autor (que en sus tres programas es «par bajo +
par alto con j ≤ k»):

- `census31.py`: **3 + 1**. Tabla ordenada de todas las ternas (p ≤ q ≤ r) con el índice de r; para cada
  primo s y cada ventana, el tramo de la tabla con suma en [lo − s^4, hi − s^4), filtrado por r ≤ s.
- `pairs22.py`: **par × par sin condición de orden**. Se generan todos los pares no ordenados {X, Y} de
  sumas de pares; una cuádrupla sale 3, 2, 2, 1 o 1 veces según su patrón (abcd, aabc, aabb, aaab, aaaa), y
  con las cuádruplas de primo repetido enumeradas aparte se tiene la identidad exacta
  3·U(n) = cnt(n) + pesos(n) (se comprueba la divisibilidad). No aparece «j ≤ k» en ningún sitio.

### 2.1 Censo completo de [0, 10^14) (`census31.py`)

Idéntico al del autor en todo lo que informan sus archivos (N, T, c[m], S[m] y lista), en 10^12, 10^13 y 10^14:

| X | cuádruplas | exactamente 1 | 2 | 3 | 4 | T (suma de sumas mód 2^64) |
|---|---:|---:|---:|---:|---:|---:|
| 10^12 | 25.700.275 | 25.444.879 | 126.691 | 666 | 4 | 11581859388501146349 |
| 10^13 | 180.722.378 | 179.367.832 | 673.110 | 2.766 | 7 | 2399245472398974884 |
| 10^14 | 1.272.462.004 | 1.265.437.967 | 3.496.451 | 10.337 | 31 | 17710766512427692004 |

También coinciden las cuatro S[m] en cada cota y la lista de los 31 enteros con 4 representaciones.
`pairs22.py win` sobre [0, 10^12) da otra vez lo mismo (prueba del segundo método, con primos 2, 3, 5 y
repetidos incluidos).

No llegué a 10^15 con el censo completo: el portátil estaba saturado (mis procesos, a prioridad mínima,
recibían un 40 % de un núcleo) y lo corté en 1,49·10^14. En el tramo de más, [10^14, 1,49·10^14), mis seis
enteros con 4 representaciones son los seis de `multi4.txt` y no hay ninguno con 5; ahí no puedo comparar
recuentos porque los bloques del autor no caen en mis cotas.

### 2.2 Número de cuádruplas y suma de control de **todos** los bloques hasta 10^17 (`pairs22.py count`)

Para cada uno de los 1223 bloques [lo, hi) del censo de Node (`node_*.jsonl`, que cubren [0, 10^17) sin
huecos) calculé N y T sin generar las sumas: diferencias de posiciones en la lista ordenada de sumas de pares,
sumas prefijas exactas y la identidad de pesos. **Los 1223 coinciden en N y en T** con lo que guarda el autor
(`out/count_all_node_blocks.txt`). Acumulados:

| X | cuádruplas (mío) | WRITEUP |
|---|---:|---:|
| 10^15 | 9.246.081.077 | igual |
| 10^16 | 69.372.500.423 | igual |
| 10^17 | 525.968.766.317 | igual |

Esto cubre el 100 % de la década [10^16, 10^17) (1075 bloques, 456.596.265.894 cuádruplas) y es lo que más
pesa de esta revisión: en `enum4.mjs` T se calcula a partir de los mismos desplazamientos ya repartidos en
cubetas que luego se cuentan, así que N y T correctos bloque a bloque dicen que la generación (cotas de los
bucles, primos, bordes de ventana y de bloque, aritmética por encima de 2^53, reparto por cubetas) es correcta
en toda la década. **No** comprueba el recuento de multiplicidades (tabla hash): c[2], c[3], c[4] y la
ausencia de un 5.

Columnas «exactamente 2, 3, 4» de la tabla: verificadas por mí hasta 10^14; de 10^15 a 10^17 descansan en los
programas del autor (tres en 10^15, dos en 10^16, uno más muestreo en 10^17).

## 3. Los 1037 enteros de `results/multi4.txt`

`pairs22.py certs` (todas las representaciones de cada n, por pares × pares sin orden, forma canónica y
conjunto): **1037 líneas, 0 fallos** (`out/certs_multi4.txt`). Cada n tiene exactamente 4 representaciones;
las cuádruplas listadas son exactamente las mías, ordenadas y con suma exacta; la lista es estrictamente
creciente (ordenada y sin repetidos) y todo está por debajo de 10^17. Comprobado además sobre el archivo:
todos ≡ 4 (mód 240), ninguno usa 2, 3 o 5; 5 tienen una representación con primo repetido (318417970324,
128435104599844, 208155984708004, 36182933359052164, 64698034303269124); 936 son ≡ 1, 3, 9 (mód 13), 507 son
≡ 0 (mód 17) y 460 ambas cosas; por décadas 4, 7, 31, 96, 302, 1037; 5 por debajo de 1511^4. Todo como en el
WRITEUP. El modelo ρ^4 da 90,5 % y 50,7 %, y ρ^5 da 59,5 % para las tres clases mód 221, que reciben el
6,25 % de las cuádruplas: también como en el texto.

## 4. Muestreo en [10^16, 10^17)

20 ventanas de anchura 2^41 en posiciones al azar (semilla 20261223, `make_windows.py`; cotas arbitrarias, no
alineadas con las del autor), censo exacto con `pairs22.py win` (`out/sample20.jsonl`, con la lista de los
enteros de 3 representaciones):

- 228.644.216 cuádruplas (0,050 % de la década); 265.658 enteros con 2 representaciones, 297 con 3,
  **ninguno con 4 o más**.
- `multi4.txt` no tiene ningún entero dentro de esas ventanas: coherente (lo esperado era 0,4), pero por eso
  mismo la comprobación «los de 4 están en la lista» queda vacía.
- Los archivos del autor no guardan los enteros de 3 representaciones ni recuentos por ventana, así que no hay
  comparación exacta posible. Estadísticamente cuadra: con la proporción de la década se esperaban 299 de 3.

Es una muestra pequeña; añade poco al 2,7 % que el autor rehízo con numpy. Lo que cubre la década entera es 2.2.

## 5. Código del autor

`python verify.py` en una copia limpia: **ALL CHECKS PASSED**, 455 s (`out/verify_clean_copy.log`).

Leído entero: `enum4.mjs`, `enum4.py`, `enum4_mod.py`, `reps4.py`, `verify.py`, `search5.mjs`,
`sample_check.py`, `aggregate.py`, `spotcheck.py`, `make_certs.py`. No encuentro errores.

- **2^53 en Node.** Las sumas nunca se guardan en un double: van en dos limbos de 30 bits (pares) y las
  comparaciones con las cotas son por limbos. Lo único en coma flotante es
  `off = (L3[x3] - tH) * B30 + (L3[x3+1] - tL)` = a + b − lo. Si el valor verdadero es < 2^53 el resultado
  es exacto (producto por potencia de dos y una suma con resultado representable). Puede ser ≥ 2^53 (la primera
  entrada tras el cursor puede quedar hasta ~10^17 por encima de lo): entonces se redondea, pero solo se
  compara con W ≤ 2^44 y la comparación sigue siendo correcta; nunca se almacena. El comentario «exact» de
  esa línea no es literalmente cierto en ese caso; es inofensivo. Los desplazamientos guardados son < 2^44, se
  les suma 2^52 y se leen los bits de la mantisa (supone máquina little-endian: x86 y ARM lo son). Las sumas de
  control van en BigInt. La comprobación 2.2 confirma N y T en los 15 bloques de Node que pasan de 2^53
  dentro de [0, 10^16) y en los 1075 de la década alta.
- **numpy.** Todo en uint64, sin mezclar con float (búsquedas con escalares `np.uint64`, restas con envoltura
  solo donde luego se descartan); 4·P^4 < 2^64 comprobado con `assert`.
- **Primos y cotas.** Los tres programas toman todos los primos ≤ ⌊X^(1/4)⌋ con criba propia; el 2, el 3 y el
  5 no tienen trato aparte. Para 10^17 son los 2039 primos hasta 17.761 (17.783^4 > 10^17). Confirmado por 2.2.
- **Primos repetidos.** i ≤ j ≤ k ≤ l con j ≤ k (igualdad admitida) da cada multiconjunto una sola vez. Mis
  dos programas no usan esa condición y coinciden.
- **Bordes.** Ventanas [lo, hi) consecutivas; los cursores de Node se recolocan por búsqueda binaria exacta al
  empezar cada bloque. 2.2 comprueba cada bloque por separado; mis ventanas de 4 tienen cotas arbitrarias.
- **Tabla hash.** Direccionamiento abierto con comparación exacta de la clave de 32 bits dentro de cada
  cubeta de 2^32: una colisión de hash no puede fundir dos enteros. Carga ≤ 25 %. El contador de 8 bits y la
  capacidad de ventana tienen comprobación que lanza error (la de capacidad es posterior a la escritura, pero
  `cnt` sigue contando y el error salta igual).
- **Sumas de control.** T y S[m] son sumas mód 2^64. S[1] y c[1] se deducen de T, N y de los m ≥ 2 en los
  programas de ventanas: que coincidan no añade información a T, N y S[m ≥ 2].
- **`search5.mjs`** (búsqueda no exhaustiva): misma estructura, con un cursor por clase; cotas 2^62 y
  W ≤ 2^49 correctas para X1 = 1,1·10^18. Las tres clases 68, 170, 204 son las correctas. No lo he ejecutado.

Objeciones:

1. **Los tres programas del autor comparten la descomposición** par bajo + par alto con j ≤ k (también
   `reps4.py`, `spotcheck.py` y `search5`). Son implementaciones separadas de la misma idea, escritas por el
   mismo autor; «independent» y «pairs differently» (WRITEUP 4 y 7) dicen más de lo que hay.
2. **Década [10^16, 10^17): el recuento de multiplicidades tiene una sola pasada** (`enum4.mjs`) más el 2,7 %
   rehecho con numpy y mi 0,05 %. Tras 2.2 el riesgo queda reducido a la etapa de recuento y a un fallo de
   máquina que altere el recuento sin alterar N ni T. Es el mismo código que en [10^15, 10^16), donde el
   agregado coincide con numpy, con ventanas de 2^43 como en 870 de los 1075 bloques altos; los 203 bloques
   de más arriba usan ventanas de 2^44, régimen que por debajo de 10^16 no aparece y que solo cubren los 5
   bloques de ese tipo que entraron en la muestra del autor. Lo creo improbable, pero el enunciado «U(n) ≤ 4
   para todo n < 10^17» y los recuentos de esa década no están comprobados dos veces. Recomendado antes de
   enviar, no imprescindible si la salvedad se mantiene tan visible como está: la segunda pasada con
   `enum4.py` (unas 6 horas).
3. **`search5.mjs` solo está validado por debajo de 5,2·10^12**, donde no hay nada por encima de 2^53. Hay una
   validación barata y fuerte que falta: ejecutarlo sobre [10^16, 10^17) (el 6 % de la década, pocos minutos)
   y exigir que liste exactamente los 334 enteros de `multi4.txt` de esa década que caen en las tres clases
   (460 sobre [0, 10^17)).
4. Las cifras de la búsqueda están desfasadas: el WRITEUP dice que se paró en 5,9·10^17; el 23-12 a las 22:06
   `search_4e17_11e17.jsonl` llegaba, contiguo, a 919.602.807.007.870.976 (9,2·10^17) y seguía creciendo, sin
   ninguna multiplicidad ≥ 5. Las cifras del texto para el tramo hasta 589.714.134.302.982.144
   (124.710.092.869 cuádruplas; 301.751.933, 527.537 y 738) sí salen de los archivos.

## 6. Novedad

No encuentro publicado ni el censo de cuatro cuartas potencias de primos por encima de 1511^4 ni ningún n con
cinco representaciones. Mirado el 23-12-2026:

- erdosproblemaday.com/problem/979 y /report/979: solo el informe del sitio; ningún envío de terceros.
- OEIS: A349764, A374230, A374272 (llegan a 199898912404, primos distintos), A374270 y A374271 (2 y 3
  formas), A385316 y A401035 (cubos). Búsqueda por valores (726724; 141339844; 228696341524; 318417970324;
  955118369284; 1215633611284; pares consecutivos) y por texto: no existe la sucesión «menor suma de cuatro
  cuartas potencias de primos en n formas» ni ninguna con los siguientes valores de `multi4.txt`.
- github jeffsponaugle/Mathpub (último cambio 13-12-2026): `A385316/NOTES.md` y `pp/runs/` tienen tres cubos,
  tres cuartas potencias (S = 3, E = 4 hasta 10^18) y n potencias n-ésimas distintas para n = 5 a 11; **no hay
  pasada S = 4, E = 4**. Su programa `pp` sí admite ese caso con primos distintos (lo usa para reproducir
  A349764(4)) y va a ~7·10^8 conjuntos por segundo: quien lo lance rehace este censo en minutos. La novedad es
  real pero poco profunda.
- github bivex/erdos-979-solver (26-07-2026): primos ≤ 1500, seis enteros con 4 representaciones, nada más.
- `gh search repos` («erdos 979», «erdos979», «fourth powers of primes») y `gh search code` («Erdos979»,
  «199898912404», «228696341524», «A349764», «A374272», «fourth powers of primes»): formalizaciones y el
  repositorio del caso k = 3; ningún cálculo de k = 4.
- plasma-ai/erdos (E0979): abierto; cuatro fichas (Erdős 1937 y 1965, Kitamura, Wang–Zhang); nada numérico.
- Espejo del hilo del foro (przchojecki/agentic-erdos, `notes/ep979.md`, leído por su autor el 08-05-2026):
  12 comentarios, todos de cubos o generales; el cálculo local de ese repositorio llega a 5·10^8. El espejo es
  antiguo: no veo los comentarios posteriores.
- arXiv:2608.19262 (Wang–Zhang, 18-08-2026): k = 3 demostrado y lím sup F_4 ≥ 2; sin cálculos.
- Zenodo (quince consultas): solo 22030832 (A385316, cubos) y un trabajo ajeno sobre números amigos.
- Web: nada sobre M_4(5) ni sobre cinco representaciones.

No he leído erdosproblems.com.

## 7. Correcciones que pido

WRITEUP.md

1. §2, primer punto: añadir que k = 3 ya tiene demostración (Lean de K. Kitamura, 17-08-2026, enlazado como
   prueba formal en Formal Conjectures; Wang–Zhang, Teorema 1.1). Ahora solo dice que Erdős «said he could
   prove k = 3».
2. §2, último punto de «Known before»: separar las fuentes. OEIS A385316 y A401035 son de tres cubos; lo de n
   potencias n-ésimas distintas (n = 5 a 11) y lo de tres cuartas potencias está en github
   jeffsponaugle/Mathpub (en OEIS, A374270 a A374272 llegan a n = 7, 5 y 4). Añadir que su programa público
   cubre el caso de cuatro cuartas potencias distintas, aunque no hay pasada publicada.
3. §4 («They share no code, and differ in…») y §7 («which pairs differently»): decir que los tres programas
   usan la misma descomposición par bajo + par alto con j ≤ k, y que la revisión independiente usa otras dos
   (3 + 1; pares sin orden con identidad de pesos).
4. §4, aritmética: «exact doubles below 2^53 for differences» → precisar que una diferencia puede superar
   2^53 solo en la entrada que cierra la ventana, donde únicamente se compara con W. Corregir en ese sentido
   el comentario «a + b - lo, exact» de `enum4.mjs` y `search5.mjs`.
5. §5 y §7: añadir lo que aporta esta revisión: censo 3 + 1 de [0, 10^14) idéntico; N y T de los 1223 bloques
   de [0, 10^17) recalculados por recuento y coincidentes; los 1037 certificados rehechos; 20 ventanas en la
   década alta sin ningún entero de 4 o más. Y dejar en §7 que el recuento de multiplicidades de
   [10^16, 10^17) sigue con una sola pasada completa.
6. §3.4 y RESULTADO.md: poner la cota y los recuentos finales de la búsqueda cuando termine (ahora dicen
   5,9·10^17 y «was stopped»), y hacer antes la validación del punto 3 del apartado 5.
7. §5, punto 5: hay un salto de línea suelto («about / 10^4 sums each»). §6: `verify.py` tarda 7 u 8 minutos.

SUBMISSION.md

1. «Large computations exist … (Sponaugle, OEIS A385316, A401035)»: misma separación de fuentes que en el
   punto 2 de arriba.
2. Línea de la búsqueda mód 221: cota final y «single run; the program was validated only below 5.2·10^12»
   (o la validación sobre la década alta, si se hace).
3. «Three programs with no common code»: añadir «all three use the same low pair / high pair split».
4. CHECKS: añadir un punto con la revisión independiente (lo del punto 5 de arriba), y en «Which AI did what»
   que la revisión la hizo otra instancia del mismo modelo con programas propios, no una persona.
5. Los dos enlaces no existen todavía: `problems/979/` está excluida por `.gitignore` (`problems/*` con lista
   de excepciones). Hay que añadir la excepción y publicar antes de enviar.
6. Nada exagerado en lo demás: separa bien lo del sitio y de terceros, lo nuevo y lo no comprobado dos veces
   (la frase en mayúsculas de la década alta debe quedarse).

## 8. Cálculo usado

Un portátil, como mucho 3 procesos a prioridad mínima. Reloj: censo 3 + 1 unos 8 minutos (cortado), pruebas 3,
certificados 4,5, recuento de bloques 11,5, muestreo 2, y `verify.py` del autor 7,5 en un hilo (en paralelo
con el muestreo). Con la máquina saturada, el tiempo de procesador fue menos de la mitad del de reloj.

Reproducir (desde `independent/`):

```
python census31.py 1e14 out.jsonl 3 1e12 && python tally.py out.jsonl
python pairs22.py count out.txt 3 ../results/node_*.jsonl
python pairs22.py certs ../results/multi4.txt certs.txt 3
python make_windows.py 20261223 20 41 > w.json && python pairs22.py win w.json sample.jsonl 2
```

## Nota tras la revisión (23-12-2026)

Añadida por la sesión que cierra la carpeta (otra instancia del mismo modelo), no por el revisor. Una línea por corrección.

- WRITEUP 1 (k = 3): §2 dice ahora que k = 3 está demostrado (Lean de K. Kitamura, 17-08-2026, enlazado en Formal Conjectures; Wang–Zhang, Teorema 1.1). También en RESULTADO y SUBMISSION.
- WRITEUP 2 (fuentes): §2 separa OEIS A385316 y A401035 (tres cubos) del GitHub jeffsponaugle/Mathpub (n potencias n-ésimas distintas, n = 5 a 11; tres cuartas potencias), y dice que su programa público `pp` admite cuatro cuartas potencias distintas sin pasada publicada. También en RESULTADO y SUBMISSION.
- WRITEUP 3 (misma descomposición): §4, §5 y §7 dicen que los tres programas, `reps4.py`, `spotcheck.py` y `search5.*` comparten par bajo + par alto con j ≤ k, y que el método distinto es el del revisor (3 + 1; pares sin orden con identidad de pesos). Quitado «independent» de §5.1 y «which pairs differently» de §7.
- WRITEUP 4 (2^53): §4 precisa que el desplazamiento solo puede pasar de 2^53 en la entrada que cierra la ventana, donde solo se compara con W y no se guarda. Corregidos el comentario «a + b - lo, exact» de `enum4.mjs` y `search5.mjs` y el párrafo de cabecera de `enum4.mjs` (solo comentarios; `node --check` pasa).
- WRITEUP 5 (lo que aporta la revisión): nuevo punto 7 en §5 (censo 3 + 1 de [0, 10^14) idéntico; N y T de los 1223 bloques de [0, 10^17) coincidentes; 1037 certificados rehechos; 20 ventanas en la década alta sin ningún entero de 4 o más), y en §7, en mayúsculas, que el recuento de multiplicidades de [10^16, 10^17) sigue con una sola pasada completa.
- WRITEUP 6 (búsqueda): §2, §3.4 y RESULTADO llevan las cifras finales. La búsqueda terminó el 23-12-2026 a las 22:28 en su cota superior: [10^17, 1,1·10^18) cubierto sin huecos (533 + 1244 bloques), 240.935.518.965 cuádruplas en las tres clases, 552.809.025 enteros con dos representaciones de ese tipo, 916.943 con tres, 1.249 con cuatro y ninguno con cinco o más. Dicho como una sola pasada, no exhaustiva, que no prueba nada.
- WRITEUP 6, segunda parte (validación de `search5.mjs` sobre [10^16, 10^17) contra los 334 enteros de `multi4.txt`): **no hecha**. El texto dice que el programa solo está validado por debajo de 5,2·10^12 y que esa validación falta.
- WRITEUP 7 (forma): arreglado el salto de línea de §5.5; `verify.py` figura como «4 to 8 minutes» (220 s en la copia limpia final de esta sesión, con el equipo libre; 403 s en otra con la búsqueda en marcha; 455 s en la del revisor).
- SUBMISSION 1 a 4: fuentes separadas; línea de la búsqueda con la cota final y «single pass; the program was validated only below 5.2e12; it proves nothing»; «all three use the same low pair / high pair split»; punto (5) con la revisión independiente, y en «Which AI did what» que la hizo otra instancia del mismo modelo, no una persona.
- SUBMISSION 5 (enlaces): **pendiente**. `problems/979/` sigue excluida por `.gitignore`; hay que añadir la excepción y publicar antes de enviar. Esta sesión no toca `.gitignore` ni publica.
- SUBMISSION 6: la frase en mayúsculas de la década alta se mantiene, ahora precisada (lo que tiene una sola pasada completa es el recuento de multiplicidades).
- Objeción 2 del apartado 5 (segunda pasada completa de [10^16, 10^17) con `enum4.py`, unas 6 horas): **no hecha**; la salvedad queda en mayúsculas en WRITEUP, RESULTADO y SUBMISSION.
- Ninguna cifra del censo ha cambiado. La «criba del menú» que estaba al final de RESULTADO.md, ajena al #979, se ha sacado de la carpeta pública.
- Novedad mirada otra vez al cerrar (23-12-2026, 22:15): sin cambios respecto del apartado 6 (página del problema, `gh search repos` y `gh search code`, espejo del hilo del foro, jeffsponaugle/Mathpub con último cambio el 13-12-2026 y sin pasada de cuatro cuartas potencias).
- **Añadido el 24-12-2026: las objeciones 2 y 3 del apartado 5 quedan atendidas** (esta línea sustituye a las dos «no hecha» de arriba; los apartados 1 a 8 son del revisor y siguen como los escribió el 23-12). Objeción 2: segunda pasada completa de [10^16, 10^17) con `enum4.py` (1850 ventanas que cubren la década sin huecos, 9.970 s con 8 procesos; `results/census_np_1e16_1e17.jsonl`); sumada sobre la década coincide con la de Node en N = 456.596.265.894, T = 16598488446062188738, c[1..4] = 455.562.292.681, 516.088.495, 597.761 y 735, en S[1..4] y en la lista de 735, con multiplicidad máxima 4. Las fronteras de ventana de los dos programas son distintas: se compara el agregado de la década, no bloque a bloque. Las dos pasadas comparten la descomposición par bajo + par alto (objeción 1, que sigue en pie); con método distinto, en esa década sigue habiendo solo lo del revisor (2.2 y 4). Objeción 3: `search5.mjs` pasado sobre [10^16, 10^17) (`results/search_valid_1e16_1e17.jsonl`, 269 bloques sin huecos) lista exactamente los 334 enteros de `multi4.txt` de la década que caen en las tres clases, y ninguno con cinco; la búsqueda por encima de 10^17 sigue siendo una sola pasada, no exhaustiva, que no prueba nada. `verify.py` comprueba las dos cosas (C3b y C5). La frase en mayúsculas de WRITEUP, RESULTADO y SUBMISSION se ha sustituido por esto; ninguna otra cifra ha cambiado.
