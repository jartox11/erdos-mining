# Erdős #423 — revisión independiente y adversarial

Revisor: subagente independiente (Claude Fable 5.2), 23-12-2026, 17:40–18:35. La sección 1 se escribió y los programas
propios se ejecutaron ANTES de abrir `sieve423.mjs`; `sieve423_simple.mjs` no se ha abierto. El cálculo revisado
seguía en marcha: lo revisado es el checkpoint en dos instantáneas, T = 137.405.399.041 (157.647 huecos) y
T = 274.810.798.081 = 2^38 − 67.108.863 (216.503 huecos, SHA-256 de la lista `82d1711f…244e739`). **El tramo
[274.810.798.081, 2^40] no existía al revisar y queda sin comprobar.**

## 0. Resumen: objeciones abiertas primero

1. **Novedad mucho menor de lo que dice `CLAIM.md`.** El censo ya está publicado hasta 2^37, no hasta 10^8:
   Boris Alexeev publicó el 16-01-2026 la lista completa de huecos ≤ 2^37 (157.677 términos) en
   `plby/lean-proofs`, commit `19d3230`, `other/b048973.txt`, y la tabla H(2^k) para k = 2…37; Wolfram Bernhardt la
   confirmó hasta 10^10. El artículo de Tang (arXiv:2603.09939v3, agradecimientos) cita esos datos. Detalle y fuentes
   en la sección 6. Lo nuevo sería solo el tramo (2^37, 2^40] y H(2^38), H(2^39), H(2^40).
2. **H(2^40) no queda decidido por el programa.** La última etapa termina en `LIMIT = 2^LOG` excluido, así que la
   tabla final cuenta los huecos < 2^40 y el propio 2^40 no se decide (el comentario de la línea 183 lo reconoce).
   Las potencias de 2 no tienen ninguna representación como suma de enteros consecutivos y son huecos varias veces
   (2^2, 2^6, 2^7, 2^12), así que no se puede dar por hecho. Hay que decidir 2^40 aparte (una etapa hasta
   2^40 + 1, o `independent/directo423.py`, función `decide`).
3. **Sin discrepancias numéricas.** Ningún hueco de más ni de menos en nada de lo comparado (sección 3 y 4), y no he
   encontrado ningún error en `sieve423.mjs` (sección 5). Los dos lemas son correctos (sección 1).
4. Imprecisiones del WRITEUP y del CLAIM que conviene corregir (sección 5.3 y 6.3).

## 1. Los dos lemas (escrito antes de leer el código revisado)

**Lema 1 — correcto y completo.** Comprobado paso a paso:

- «Bloque» es «al menos dos términos consecutivos en la enumeración creciente de A» (índices consecutivos); la
  demostración no usa en ningún punto que los términos sean enteros consecutivos, así que los bloques que saltan
  huecos (3 + 5, 6 + 8 + 10…) quedan cubiertos.
- (⇒) Si N ∈ A y N ≥ 3 entonces N = a_k con k ≥ 3 (a_1 = 1 y a_2 = 2 son los únicos términos < 3) y por definición
  es suma de un bloque de términos anteriores. a_1 y a_2 quedan fuera del lema a propósito: no son sumas de bloques
  (la menor suma de bloque es 1 + 2 = 3).
- (⇐) La sucesión está bien definida y es infinita porque a_{k−2} + a_{k−1} > a_{k−1} siempre es candidato (k ≥ 3).
  Existe el menor k con a_k > N; k ≥ 3 porque a_2 = 2 < 3 ≤ N; a_{k−1} ≤ N por minimalidad de k y ≠ N porque N ∉ A.
  Un bloque tiene al menos dos términos positivos, luego cada término es < N < a_k y su índice es ≤ k − 1: es un
  bloque de términos anteriores en el paso k. N es entonces candidato con a_{k−1} < N < a_k: contradicción con que
  a_k sea el menor candidato. Sin huecos lógicos.
- Casos pequeños mirados a mano: N = 3 (1 + 2), N = 4 (no hay bloque: 1 + 2 = 3, 2 + 3 = 5, 1 + 2 + 3 = 6), N = 5.
- En la práctica: `literal423.mjs` (definición recalculada desde cero en cada paso, sin lema) y `denso423.mjs`
  (candidatos acumulados) dan los mismos 10^5 primeros términos.

**Lema 2 — correcto y completo.**

- T ≥ 3 garantiza que P existe (P ≥ 2) y que el Lema 1 se aplica a todo N ≥ T.
- Si v ≥ T no es el primer término del bloque, el bloque contiene al predecesor de v en A, que es ≥ P porque P ∈ A
  y P < T ≤ v; suma ≥ v + P ≥ T + P. Si v es el primero, el bloque contiene a su sucesor v' ≥ v + 1 y la suma es
  ≥ 2T + 1 > T + P. No hay más casos.
- La consecuencia usa el Lema 1 en los dos sentidos y que «consecutivos en A ∩ [1, T)» es lo mismo que
  «consecutivos en A» (A ∩ [1, T) es un segmento inicial). Correcto.
- La desigualdad N < T + P es exacta y no se puede relajar: si T ∈ A, el bloque (P, T) suma T + P y tiene un término
  ≥ T. Por eso las etapas tienen que ser semiabiertas [T, T + P); el programa y el registro las tratan así.
- Si T − 1 es hueco, P < T − 1 y la etapa es más corta; el lema lo cubre sin cambios (hay huecos consecutivos:
  12–13, 26–27–28, así que P puede ser T − 3 o T − 4). La frase del WRITEUP «P ≥ T − 2 in every stage that
  occurred» es una observación empírica, no parte de la demostración; en el registro P = T − 1 en todas las etapas.
- Lo que el lema no da y había que mirar en el código: (a) la base (A por debajo del primer T) tiene que ser
  correcta por otro medio; (b) hay que enumerar todos los bloques con términos < T, incluido el que termina en P,
  y ninguno con un término ≥ T. Las dos cosas están bien en `sieve423.mjs` (sección 5).

Observación menor (sección 1 del WRITEUP): «a_n = n + o(n) equivale a H(x) = o(x)» es correcto (a_n − n = H(a_n)).

## 2. Programas propios (`independent/`) y por qué son independientes

| Programa | Método | Qué comparte con la sección 3 del WRITEUP |
|---|---|---|
| `literal423.mjs` | Definición literal: en cada paso recalcula desde cero el menor candidato sobre todos los bloques (dos punteros sobre sumas prefijas). 10^5 términos. | Nada: ni lemas, ni mapa de bits. |
| `denso423.mjs` | Criba densa de una pasada «por término final»: el bit s está puesto si s es suma de un bloque de términos ya aceptados; al aceptar e se marcan todas las sumas de bloques que terminan en e. Hasta 2^30. | Nada: sin Lema 2, sin etapas, sin ventanas, sin bisección, sin enumerar por longitudes. Es la definición ejecutada. |
| `etapas423.mjs` | Criba por etapas escrita desde cero en el espacio de rangos: t(i) = i + c(i), g_j = h_j − j; inicio por cota cerrada + bisección sobre una fórmula cerrada exacta de S_m(i), verificada (S_m(i) ≥ lo y S_m(i−1) < lo); avance S_m(i+1) − S_m(i) = m + c(i+m) − c(i). Etapas propias desde T0 = 5000 (fronteras distintas de las del programa revisado), subventanas de 2^23, cota 2^36 + 1. Modo `ventanas`: recalcula [X, X+W) con los huecos < X como dato. | La matemática (Lema 2 y enumeración por longitud m). Código, representación (rangos, no valores), fronteras de etapa, tamaño de subventana y aritmética de inicio son distintos. |
| `directo423.py` | Prueba directa entero a entero en numpy int64: para cada longitud m resuelve por bisección si algún bloque suma exactamente N, con otra fórmula cerrada; el testigo se vuelve a comprobar con enteros de Python sobre valores. | Nada de la criba; usa la lista de huecos < N como dato. |
| `compara423.py` | Descarga del b-file de OEIS con SHA-256 y comparación de listas. | — |

Limitación honesta: por encima de 2^30 la comprobación completa (`etapas423.mjs`) usa la misma idea matemática que el
programa revisado; la independencia ahí es de código y de representación, más las pruebas directas por muestreo.

## 3. Coincidencia de listas (números exactos)

| Comparación | Cota | Huecos | Resultado |
|---|---|---|---|
| `literal423.mjs` frente a `denso423.mjs` | 10^5 términos, a_100000 = 100.637 | 637 | iguales (SHA-256 `45b6b8dc…47dabe34`) |
| `denso423.mjs` frente a OEIS b048973.txt (85.608 bytes, SHA-256 `bdc8405fb28aa582d5e447d88b9f8d3f64489fe5658101c6d9e857ba30ec357c`) | < 10^8 | 6.564 (máximo 99.802.624) | iguales |
| checkpoint frente a OEIS | < 10^8 | 6.564 | iguales |
| `denso423.mjs` frente a checkpoint | < 2^30 = 1.073.741.824 | 17.738 | iguales; SHA-256 de mi lista `79bee456dcf2808053e03ca7af3de1b8fa92918789d0ad791386b8e1cf3d26ec` |
| `etapas423.mjs` frente a `denso423.mjs` | < 2^30 | 17.738 | iguales |
| **`etapas423.mjs` (recálculo completo) frente a checkpoint** | **≤ 2^36 = 68.719.476.736** | **115.173** | **iguales**; SHA-256 de mi lista `62e6c2ab46b7043a2b371a7aac1a78357cf7d6b3b639710a9af95c06c87d208c` |
| `etapas423.mjs` frente a la lista de Alexeev | ≤ 2^36 | 115.173 | iguales |
| checkpoint frente a la lista de Alexeev (SHA-256 del archivo `11516215f03acd03dcd42a704ebcbca2efe51c3f00490803e8d39c14c54f3f76`) | ≤ 2^37 = 137.438.953.472 | 157.677 | iguales; SHA-256 de la lista común `2c58ee2d20e13290b6f6e17466b7cfc141151e23a67274a8e429835b743aa631` |

(Las listas se resumen como un hueco por línea, con salto de línea final, SHA-256 del texto.)

H(2^k) con mi recálculo, k = 1…36:
0, 1, 2, 6, 12, 26, 42, 66, 99, 143, 183, 238, 298, 371, 461, 555, 689, 849, 1059, 1308, 1637, 2056, 2610, 3326, 4302,
5595, 7423, 9965, 13260, 17738, 23802, 32378, 44460, 60621, 83836, 115173. Coincide con lo publicado (143, 1308,
3326, 4302), con la tabla de Alexeev entera y con el checkpoint. H(2^37) = 157.677 (checkpoint = Alexeev).
Potencias de 2 que son huecos hasta 2^37: solo 2^2, 2^6, 2^7 y 2^12.

Recuento de bloques (campo `marks` del registro):
- `denso423.mjs` cuenta, sin ninguna relación con las etapas, los bloques con suma en cada tramo: coincide exactamente
  con `marks` en las 18 etapas de [4096, 8191) a [536.739.841, 1.073.479.681) (última: 5.447.443.185).
- Agregado hasta 2^36 con fronteras distintas: Σ `marks` del registro en [4096, 68.702.699.521) = 817.170.683.183;
  más los 207.977.559 bloques de [68.702.699.521, 2^36] = 817.378.660.742. Mis etapas en [5000, 2^36] suman
  817.378.657.711; más los 3.031 bloques de [4096, 5000) = 817.378.660.742. Igual.

## 4. Muestras en rangos altos

Ventanas recalculadas con `etapas423.mjs ventanas` (huecos < X del checkpoint como dato), todas **iguales** al
checkpoint:

- Tanda A, etapa [68.702.699.521, 137.405.399.041): 24 ventanas de 2^28 (una a caballo de 2^36 y de la frontera de
  etapa, otra que termina exactamente en T, 22 al azar con semilla 423): 6.442.450.944 enteros, 3.869 huecos.
- Tanda B, etapa [137.405.399.041, 274.810.798.081) (la única sin datos de terceros): 85 ventanas — una de 2^28 a
  caballo del inicio de etapa y de 2^37, otra que termina exactamente en T, 23 de 2^26 centradas en las 23
  fronteras entre tareas del programa revisado (T + j·342·2^24) y 60 de 2^28 al azar (semilla 4232). Cubren
  15.778.125.915 enteros distintos de la etapa (11,48 %), 7.712 huecos comparados.
- Cada ventana de 2^28 contiene 16 fronteras de subventana (2^24) del programa revisado.

Prueba directa (`directo423.py`): validada exhaustivamente contra la lista para N = 3…5999 y en 321 enteros < 2^24
(0 discrepancias). En la etapa [137.405.399.041, 274.810.798.081), tres muestras (semillas 11, 12, 13; huecos al
azar más los 5 mayores, enteros al azar, vecinos h ± 1, y r·2^a con r impar pequeño): 3 × 81 = 243 pruebas en
  [137.438.953.472, 274.810.003.456] (2^37 incluido, y los 5 huecos mayores en las tres), 90 confirmaciones de hueco
  (ningún bloque de ninguna longitud suma N) y 153 de no-hueco (testigo recomprobado con enteros de Python),
  **0 discrepancias**.
La primera muestra, de unos 500 enteros en [2^34, 2^37), se interrumpió sin resultado por tiempo (la máquina estaba
saturada por otros procesos y cada entero costaba 5–7 s); ese tramo queda cubierto por el recálculo completo hasta
2^36 y por la lista de Alexeev hasta 2^37.

## 5. `sieve423.mjs` (leído al final)

### 5.1 Lo que he comprobado y está bien

- `block`: el punto fijo w = u + m − 1 + #huecos(u, w] se alcanza desde abajo, luego es el menor y w es término;
  la suma (a/2)·len o a·(len/2) elige el factor par, es exacta y vale «suma + huecos de dentro» (≈ sublo + m·c,
  muy por debajo de 2^53, también en la bisección, porque el extremo b se acota con la fórmula sin huecos).
- Bisección: sobre el valor de inicio u0 ∈ [1, b]; S(u0) es monótona (con Infinity cuando el bloque sale de [1, T));
  el extremo b = ⌈(sublo − m(m−1)/2)/m⌉ garantiza S ≥ sublo y además se comprueba (`throw`).
- Avance: r = min(hu − u − 1, hw − w − 1, T − 1 − w) y paso w − u + 1 son correctos; n = min(r, ⌈(subhi − S)/paso⌉)
  no marca fuera de la subventana ni avanza más de r; el bloque no marcado se conserva para la subventana
  siguiente; al saltar huecos se actualizan bien los dos punteros; `w2 >= T` corta (ningún bloque con término ≥ T) y
  el bloque que termina en P sí se marca.
- Bordes: cada entero cae en una sola subventana y en una sola tarea; un hueco en el borde se detecta (bits más allá
  de `subhi` se descartan con `v < subhi`). Las longitudes que entran en una subventana posterior tienen
  S_m(1) ≥ sublo, así que no pierden marcas anteriores. Confirmado además con las 23 ventanas sobre las fronteras
  de tarea y con las fronteras de etapa.
- Índices: d < 2^24 en `d >>> 5` y `1 << (d & 31)`; `lowerBound` usa `>>> 1` con K < 2^31; `mcap` basta
  (m(m+1)/2 ≤ S_m(1) < hi). Ningún índice de bit ≥ 2^31 ni negativo. Todo entero < 2^42.
- Base: criba literal hasta T0 = 4096 (igual en idea a mi `denso423.mjs`); huecos < 4096 = 237, coherente.
- Reanudación: checkpoint escrito con archivo temporal y `rename`; al reanudar se rehace la etapa entera desde T;
  una etapa recortada por un `LIMIT` anterior no estorba (el Lema 2 vale para cualquier T).

### 5.2 Objeciones

- **H(2^LOG)** (objeción 2 del resumen): `next = min(T + P, LIMIT)` deja 2^LOG sin decidir y
  `lowerBound(holes, K, x + 1)` cuenta entonces los huecos < 2^LOG. Para k < LOG la tabla es correcta.
- El registro se añade antes de escribir el checkpoint: una caída entre las dos escrituras duplica una línea de
  etapa al reanudar (solo cosmético, pero el «recuento por etapas» sale del registro).
- El checkpoint no lleva suma de comprobación y la reanudación se fía de él sin validarlo (orden creciente,
  todos < T). Recomendable publicar el SHA-256 de la lista final.
- Un error dentro de un worker rechaza la promesa y aborta el proceso: no hay fallo silencioso.

### 5.3 Imprecisiones del WRITEUP (no afectan al resultado)

- §3: el «producto intermedio» no es 2·(suma + huecos) sino (suma + huecos), y tampoco hay valores mayores que
  2^53 en la bisección; la frase sobra o debe corregirse.
- §2: «P ≥ T − 2 in every stage that occurred» → en el registro P = T − 1 siempre.
- §3: `sieve423_simple.mjs` no lo he revisado; es del mismo autor, así que no cuenta como comprobación independiente.

## 6. Novedad

### 6.1 Lo que ya está publicado (encontrado el 23-12-2026)

- `gh search code "A048973"` → `przchojecki/agentic-erdos`, `notes/ep423.md`, que reproduce el hilo de comentarios
  del problema. Ahí consta (17:28 del 16-01-2026) que Boris Alexeev publicó «the terms of A048973 up to 2^37» en
  `https://raw.githubusercontent.com/plby/lean-proofs/19d32306834b18984114d24ca5acd1a934ef8721/other/b048973.txt`
  y la tabla de huecos hasta cada potencia de 2, de 4 a 137.438.953.472 (…, 2^25: 4302, 2^30: 17738, 2^33: 44460,
  2^35: 83836, 2^36: 115173, 2^37: 157677); y (19-01-2026) que Wolfram Bernhardt confirmó los datos hasta 10^10.
  He descargado el archivo (157.677 líneas, ya no está en HEAD del repositorio, sí en ese commit) y coincide con el
  checkpoint (sección 3). `CLAIM.md` cita esa misma nota pero dice que «remite al b-file de Noe»: se pasó por alto.
- arXiv:2603.09939v3 (Tang, publicado en J. Integer Seq.): su parte numérica es solo b_n para n ≤ 30.000
  (figura 1), pero los agradecimientos citan a Alexeev y Bernhardt por «the numerical data posted in the comments
  section». No trae un censo propio.
- `neelsomani/gpt-erdos`, `data/solutions/423/candidate_solution.md` cita H(2^33) = 44460 de esa misma discusión.
- `erichou1/erdos-open-problems`, `forum_threads/423.html` y `.json`: copia del hilo de erdosproblems.com. **No lo
  he abierto** (regla de no leer erdosproblems.com); quien pueda debería mirar si hay datos posteriores a enero.
- OEIS A048973: sigue con el b-file de Noe (6.564 términos, < 10^8) y el comentario de 2007; A005243: b-file de
  1.000 términos; ninguno enlaza un censo mayor.
- Zenodo: 19021757 (Sothanaphan, 14-03-2026, exponente 688/413), 24694639 (Koch, 30-11-2026, exponente
  1,4746…), 21459840 (Wang, 20-07-2026, «Lucas–Pell obstructions…», cálculos exactos hasta 400.000 términos).
  Ninguno es un censo de huecos. Búsquedas «A048973», «A005243», «consecutive-sum sequence», «erdos problem 423».
- GitHub: `gh search repos` («erdos 423», «hofstadter consecutive sum», «A048973», «A005243») y `gh search code`
  («A048973», «A005243», «erdos423», «Erdos Problem 423», «b048973», «157677 115173», «137438437376»): solo
  enunciados en Lean, copias de OEIS y las notas citadas. No he encontrado ningún censo más allá de 2^37.

### 6.2 Conclusión de novedad

Publicado: lista completa ≤ 2^37 y H(2^k) hasta k = 37 (Alexeev, enero de 2026). Nuevo en este trabajo, si el cálculo
termina: los huecos de (2^37, 2^40] y H(2^38), H(2^39), H(2^40) (este último con la salvedad de la objeción 2). El
informe de erdosproblemaday (H hasta 2^25) no es el estado del arte. No he podido descartar datos posteriores en el
hilo de erdosproblems.com.

### 6.3 Datos de `CLAIM.md` que hay que actualizar

- «Lo publicado» (10^8 y 2^25) → 2^37.
- La cota superior de Tang (4175/2506) está superada: 688/413 (Sothanaphan, citado en la v3 de Tang) y 1,4746…
  (Koch, Zenodo 24694639).

## 7. Qué queda sin comprobar

- Todo lo que el cálculo produzca por encima de T = 274.810.798.081 (≈ 2^38): no existía al revisar.
- En [2^37, 274.810.798.081) la comprobación es por muestreo: 11,48 % de los enteros recalculados por ventanas y
  las pruebas directas de la sección 4; el 88,5 % restante de esa etapa no tiene segunda comprobación.
- En (2^36, 2^37] la comprobación completa es la coincidencia con la lista de Alexeev (tercero independiente), más
  un 9 % recalculado por ventanas; mi recálculo completo propio llega a 2^36.
- Si 2^40 es hueco (objeción 2).
- `sieve423_simple.mjs`, los archivos finales `holes_below_2^40.txt` y `H_table_2^40.txt` (aún no existen) y las
  secciones 4 a 6 del WRITEUP (vacías).
- El hilo de erdosproblems.com y su copia en GitHub (no leídos).

## 8. Coste

Unos 43 minutos de reloj (17:49–18:32, algo por encima de los 40 previstos) con 4 hilos como máximo a prioridad baja: criba densa 2^30 (727 s, 1 hilo),
recálculo completo a 2^36 (996 s, 3 hilos), ventanas (≈ 35 min-hilo), pruebas directas. Temporales, b-file de OEIS,
lista de Alexeev e instantáneas del checkpoint en `%TEMP%\claude-scratch\r7-423-rev\`.


## Nota de la sesión principal tras la revisión (23-12-2026)

- Objeción 1 (novedad): aceptada. `WRITEUP.md` y el envío declaran como publicado todo lo que hay hasta 2^37
  (Alexeev, Bernhardt) y como nuevo solo el tramo (2^37, 2^42); `compare_alexeev.py` repite la comparación.
- Objeción 2 (H de la cota final): la tabla da H(2^k) para k ≤ 41 y «huecos por debajo de 2^42».
- Objeción 3: el cálculo siguió en C (`sieve423.c`, torre) hasta 2^42 y en Node (portátil) hasta 2^40; las dos
  listas coinciden por debajo de 2^40. Con `etapas423.mjs ventanas` de esta revisión se recalcularon además 40
  ventanas al azar de 2^28 enteros en [2^40, 2^41) y otras 40 en [2^41, 2^42): todas iguales
  (`independent/ventanas_2e40_2e41.txt`, `independent/ventanas_2e41_2e42.txt`).
- Objeción 4: corregidas las cotas citadas.
- El registro de la versión de Node es ahora `results/js_log.txt`; el checkpoint no se publica (la lista completa
  está en `results/holes_below_2e42.txt`).
