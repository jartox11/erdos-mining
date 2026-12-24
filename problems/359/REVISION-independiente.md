# Erdős #359 — revisión independiente y adversarial

Fecha: 23-12-2026. Revisor: subagente independiente (Claude Fable 5.2). Antes de escribir y ejecutar mi programa y
de redactar la sección 1 solo leí `WRITEUP.md` (secciones 1 a 3) y `CLAIM.md`; `sieve359.mjs` y `check359.py` se
abrieron al final (sección 4).

## 1. Los dos lemas (escrito antes de abrir `sieve359.mjs`)

**Lectura del enunciado.** Formal Conjectures (`FormalConjectures/ErdosProblems/359.lean`, `IsGoodFor A 1`) pide
`A 0 = 1`, `StrictMono A` y que `A (j+1)` sea el menor `m > A j` distinto de toda suma `∑_{i ∈ Icc a b} A i` con
`Icc a b ⊆ Iic j`. Eso incluye las sumas de un solo término (a = b) y la suma vacía (0, inocua porque m > A j ≥ 1).
La versión literal («menor entero positivo que no es suma de términos consecutivos anteriores») no exige `m > A j`,
pero la primera mitad del Lema 1 demuestra que el mínimo literal ya es mayor que a_i, así que las dos lecturas dan la
misma sucesión para a_1 = 1 (el test del propio archivo: {1, 2, 4, 5, 8, 10, 14, 15}). El índice de Lean empieza en 0;
no afecta a los límites. erdosproblemaday.com/problem/359 da el mismo enunciado en palabras y la misma OEIS A002048.
El problema original es para a_1 = n general («¿qué se puede decir de la densidad?»); el WRITEUP solo trata n = 1,
que es el caso de las dos preguntas concretas. Conviene decirlo en una línea.

**Lema 1: correcto.** Comprobado paso a paso:
- Las sumas de un término son imprescindibles en la definición (sin ellas a_2 sería 1) y la demostración las usa
  bien: Σ_i contiene a_1..a_i, de ahí a_{i+1} ∉ {a_1..a_i}, y en el recíproco «la suma tiene al menos dos términos
  porque N no es término».
- Monotonía: para i = 1 la frase «todo entero menor que a_i está en Σ_{i−1}» es vacía (Σ_0 = ∅, a_1 = 1); para
  i ≥ 2 es la minimalidad de a_i. Correcto.
- N = 2: es término y no es suma de bloque (la menor suma de bloque es 1 + 2 = 3). N = 3 = 1 + 2: no es término.
  La restricción N ≥ 2 sobra (para N = 1 la equivalencia también vale), pero no molesta.
- Detalles que faltan, todos menores: (a) «ℕ» debe ser «enteros positivos» (con 0 ∈ ℕ el mínimo de ℕ \ Σ_i sería 0);
  (b) la existencia de i con a_i < N < a_{i+1} usa que la sucesión es infinita y no acotada (Σ_i es finito y la
  sucesión es estrictamente creciente): es inmediato pero no se dice; (c) «consecutivos en la enumeración creciente
  de S» = «consecutivos en el índice» usa la monotonía recién demostrada; el orden de la demostración es el correcto.

**Lema 2: correcto**, con desigualdades bien puestas:
- v no es el primero del bloque: el bloque contiene pred(v), y pred(v) ≥ P porque P es un término < T ≤ v. Suma
  ≥ v + P ≥ T + P.
- v es el primero: el bloque contiene succ(v) ≥ v + 1, suma ≥ 2T + 1 > T + P porque P < T. Cubre los bloques cuyo
  primer término es ≥ T.
- La hipótesis T ≥ 3 no hace falta (basta que exista P, es decir T ≥ 2); con T ≥ 3 se garantiza N ≥ 3 en el
  corolario, que tampoco hace falta.
- El corolario usa el Lema 1 y que los términos < T son un segmento inicial de S (consecutivos entre ellos =
  consecutivos en S). Correcto. La frontera es ajustada: T + P puede ser suma del bloque (P, succ(P)) solo si
  succ(P) = T, así que el intervalo [T, T + P) es semiabierto por necesidad.

**Lo que los lemas no cubren (sección 3 del WRITEUP).** La frase «los términos que lee están por debajo de T y no se
escriben durante la etapa» es una afirmación sobre el programa, no una consecuencia de los lemas. Al deslizar un
bloque cuyo último término es P, el siguiente término es succ(P) ≥ T, que durante la etapa todavía no es definitivo
en el mapa de bits; lo mismo al calcular la suma de los m primeros términos para decidir si entra una longitud nueva.
El programa tiene que parar ANTES de leer ese término. El argumento que falta en el texto es: «si el bloque siguiente
necesita un término ≥ T, su suma es ≥ T + P (Lema 2) y no hace falta producirlo en esta etapa». Lo compruebo en el
código en la sección 4.

## 2. Mi programa y por qué es independiente

Carpeta `independent/`. Tres piezas, escritas sin ver `sieve359.mjs`:

- `lit359.py` (Python + numpy): la definición literal, sin ningún lema. Mantiene el conjunto Σ de todas las sumas de
  uno o más términos consecutivos (cada término nuevo añade las sumas de los bloques que terminan en él) y toma el
  menor entero positivo ausente con un puntero que solo avanza. 100.000 términos, a(100000) = 448386.
- `seg359_indep.mjs` (Node 22): criba hasta 2^33 inclusive. Diferencias con el método de la sección 3 del WRITEUP:
  (1) enumera los bloques por índice de inicio (dos punteros: para cada inicio, el menor final con suma ≥ lo, y se
  alarga a la derecha mientras suma < hi), no por longitud; (2) lee los términos de una lista de diferencias de
  1 byte, no del mapa de bits; (3) cada hilo es dueño de una ventana de palabras disjunta: no hay escritura
  concurrente ni Atomics; (4) las etapas son [T, T + min(P, ⌊T/2⌋)), con fronteras distintas de las T + P del cálculo
  principal; (5) arranca de los términos 1 y 2 (T = 3), sin tabla inicial; (6) el recuento final es una pasada aparte
  sobre el mapa de bits, y se comprueba que coincide con el recuento por etapas.
- `count_below.mjs`: cuenta en el mapa de bits volcado los términos por debajo de fronteras arbitrarias.

Lo común con el cálculo principal: los Lemas 1 y 2 (revisados arriba), el lenguaje y la idea de mapa de bits.
Ejecución: 2^24 en 1 s, 2^30 en 110 s, 2^33 en 892 s (3 hilos, `nice -n 19`); unos 17 minutos de cálculo en total.
16.240.149.485 marcas hasta 2^33; mayor diferencia entre términos consecutivos por debajo de 2^33: 133.

## 3. Comparaciones (no hay ninguna discrepancia)

1. **OEIS.** b-file `https://oeis.org/A002048/b002048.txt` (105.693 bytes, SHA-256
   `66f5025ce95a2c1c262175e636a9a90e9041a8a7b6ab80a1c58cba6092ac65f1`, descargado a la carpeta temporal): sus 10.000
   términos coinciden con la definición literal y con mi criba (a(10000) = 39129).
2. **`results/first_100000_terms.txt`**: idéntico byte a byte a los 100.000 términos de la definición literal
   (SHA-256 `bf51785a…2882b78`) y a los de mi criba.
3. **`results/census_2^24.txt`**: A(2^k) para k = 0..23 y a(10^j) para j = 0..6 coinciden todos (A(2^20) = 225073,
   A(2^23) = 1645848, a(10^6) = 4982192; «terms below 2^24» = 3193854).
4. **`results/sieve_log_2^36.txt`**: las 21 líneas existentes coinciden. Para cada etapa comprobé con mi mapa de bits
   `terms_below`, que P es término y el mayor por debajo de T, y que T' − T ≤ P. Las últimas:

   | frontera T' | términos < T' (log) | míos |
   |---|---|---|
   | 1073028015 | 172761622 | 172761622 |
   | 2146056025 | 337016882 | 337016882 |
   | 4292112038 | 657992324 | 657992324 |
   | 8584224070 | 1286057271 | 1286057271 |

   **Cota exacta de coincidencia: todos los recuentos del cálculo hasta la frontera 8.584.224.070 (≈ 2^33 − 5,7·10^6).**
5. Valores míos que el censo final tendrá que reproducir (`independent/tabla_independiente.txt`):
   A(2^24) = 3193855, A(2^25) = 6196993, A(2^26) = 12035223, A(2^27) = 23401760, A(2^28) = 45543169,
   A(2^29) = 88702156, A(2^30) = 172872604, A(2^31) = 337232914, A(2^32) = 658414961, A(2^33) = 1286885574;
   a(10^7) = 55317745, a(10^8) = 608124103, a(10^9) = 6618205600. Comparación automática:
   `python independent/compara_censo.py results/census_2^36.txt independent/tabla_independiente.txt`.
6. Potencias de 2 que son términos (k ≤ 33): k = 0, 1, 2, 3, 4, 6, 8, 9, 10, 20, 24. En ellas «términos ≤ 2^k» y
   «términos < 2^k» difieren en 1; el censo corto cuenta bien el caso k = 20 (225073 = 225072 + 1).
7. a(n) / (n ln n / ln ln n) en n = 10^4 … 10^9: 0,9433; 0,9516; 0,9469; 0,9541; 0,9618; 0,9681. Sube despacio y no
   es monótono; es compatible con el límite 1 de Andrews pero no lo distingue de otra constante cercana.

## 4. `sieve359.mjs` (leído al final)

No encuentro ningún error que afecte al resultado. Revisado punto por punto:

- **Aritmética.** Índices de palabra con `Math.floor(x / 32)` y bit con `x − i·32` o `P % 32`; no hay `>>>` ni `|`
  sobre valores ≥ 2^32 (los `v >>> 5` son del arranque, v < 4096, y de la lista de los primeros términos,
  v ≤ 448386). `1 << 31` da −2^31 y se guarda bien en un `Int32Array`. `ctz` funciona con entradas con y sin signo,
  incluido 0x80000000. Sumas < 2^37: exactas. Los bits < 2^36 caen en palabras de índice ≤ 2^31 − 1.
- **`nextTerm`.** Devuelve el menor bit a cero en (x, T), o T. Si la palabra que contiene a T tiene bits ≥ T sin
  decidir, el filtro `y < T ? y : T` los descarta; como el menor bit a cero ≥ b que encuentre es el que decide, una
  lectura no atómica que compita con un OR sobre bits ≥ T de esa palabra no cambia el resultado.
- **Parada con término desconocido.** `w2 = nextTerm(G, w, T); if (w2 >= T) break;` sale antes de adoptar el bloque
  siguiente, así que el estado guardado solo contiene términos < T. El bloque que no se produce suma ≥ T + P ≥ Tnext
  (Lema 2). En la etapa siguiente ese bloque parado se vuelve a marcar (repetido e inocuo) y continúa. Correcto.
- **Entrada de longitudes.** Entra m mientras el término m-ésimo sea < T y la suma de los m primeros sea < Tnext; el
  estado inicial es el primer bloque, de modo que cada longitud recorre todos sus bloques desde el principio (en la
  primera etapa remarca sumas < 4096 ya puestas por el arranque). `MCAP` = ⌈√(2·LIMIT)⌉ + 8 basta porque la suma de
  los m primeros términos es ≥ m(m+1)/2.
- **Reparto entre hilos.** `2 + ((id - 2 % NW) + NW) % NW` se evalúa como id − (2 % NW) por precedencia. Lo he
  enumerado: para NW = 1, 2 y NW ≥ 3 los arranques son exactamente {2, …, NW + 1}, cada longitud m ≥ 2 pertenece a un
  solo hilo. Funciona, pero conviene escribir `(id - 2) % NW` con sus paréntesis.
- **Atomics.** Las escrituras son `Atomics.or` sobre palabras compartidas; el main solo lee después de recibir el
  mensaje de cada hilo. Bien.
- **Recuento A(2^k).** `count − (nextPow === t ? 0 : 1)` da términos ≤ 2^k tanto si 2^k es término como si no, y el
  `while` cubre varias potencias entre dos términos. La última potencia (2^LOG) no se emite: el bit 2^LOG no se
  decide (las etapas son [T, Tnext) con Tnext ≤ LIMIT) y el censo dice «terms below 2^LOG». Correcto.
- **Recuento a(10^j).** `count === nextTen` al contar cada término. Correcto. a(10^10) ≈ 7,1·10^10 queda fuera de
  2^36 ≈ 6,87·10^10: el censo final acabará en a(10^9), que ya confirmo.

Objeciones (ninguna cambia números):

1. **El censo no da A(2^36).** El título del WRITEUP («counted exactly up to 2^36») y el CLAIM («A(2^k) para cada k»)
   deben decir A(2^k) para k ≤ 35 y «términos < 2^36». Que 2^36 sea o no término no sale de este cálculo, y la
   diferencia es real: 2^20 y 2^24 son términos.
2. **La frase de la sección 3** «the terms it reads lie below T and are not written during the stage» no es exacta:
   sí se reescriben bits < T (el bloque parado al empezar cada etapa y el recorrido inicial de la primera), pero ya
   estaban a 1. Lo cierto es «ningún bit < T cambia durante la etapa». Falta también la frase que justifica la parada
   (final de la sección 1).
3. **`marks` del log incluye repeticiones**, así que no es el número de pares (bloque, suma). Coherencia aproximada:
   el log acumula 16.229.165.426 hasta 8.584.224.070 y yo cuento 16.240.149.485 hasta 2^33; la diferencia,
   10.984.059 en 5.710.523 enteros, es la densidad esperada (≈ 1,9 marcas por entero).
4. **Fuga de listeners.** `wk.once('error', rej)` se añade en cada etapa y no se quita: de ahí los
   `MaxListenersExceededWarning` de `results/run_2^36.out`. Cosmético.
5. **`check359.py` con el censo corto.** Con `census_2^24.txt` y B = 24 (por defecto) falla con `KeyError: 24`, porque
   ese censo solo llega a k = 23. Con `census_2^36.txt` irá bien. Lo ejecuté con B = 20: pasa. Su «definición
   literal» busca desde a[-1] + 1 (usa la monotonía) y llega a 1.500 términos; mi `lit359.py` no usa la monotonía y
   llega a 100.000.
6. **No hay volcado del mapa de bits ni punto de reanudación**; `first_100000_terms.txt` y el log (en modo añadir) se
   reescriben en cada ejecución. Si el cálculo se relanza, el log tendrá líneas duplicadas.

## 5. Novedad y literatura

- **OEIS A002048 / A002049** (consultadas el 23-12-2026): b-files de 10.000 términos (Chai Wah Wu; 1..7836 de
  R. J. Mathar en A002048). Ningún comentario habla de cálculos mayores ni de evidencia numérica. El programa en C de
  Samuel B. Reid (26-01-2020) es una criba con bitset de 64 bits cuyo límite se pasa por argumento; no tiene
  comentarios y **no dice hasta dónde llegó**.
- **arXiv** («segmented numbers», «prime numbers of measurement»): nada sobre esta sucesión. **Zenodo** («A002048»,
  «prime numbers of measurement», «Erdős Problem 359», «segmented numbers» en título): 0 registros.
- **GitHub**: `przchojecki/agentic-erdos` (notes/ep359.md) calcula 2.400 términos; `Animish-Sharma/Erdos`
  (359-final, julio de 2026) es una «demostración condicional» del #359 bajo dos hipótesis de criba abiertas, con
  numérica hasta K ≤ 4000 (cociente con la fórmula de Andrews entre 0,86 y 0,94); `lefttosolve2/open-math-agents`
  tiene reducciones parciales en Lean; `techno-optimist/erdos-frontier-atlas` clasifica el problema como «no tiene
  forma de hueco» y dice que alargar la tabla «no es un récord». No he encontrado ningún censo más allá de 10.000
  términos ni tablas de A(2^k) o a(10^j).
- **erdosproblemaday.com/problem/359**: OPEN; SKIPPED el 28-07-2026 **porque erdosproblems.com mostraba trabajo de
  un tercero**; sin envíos. El CLAIM dice solo «el sitio no lo intentó»: conviene añadir el motivo. Por fechas, ese
  trabajo puede ser el de Sharma, pero no lo he verificado (no he leído erdosproblems.com).
- **Porubský (1977)**, Nieuw Arch. Wisk. (3) 25, 403–408, no leído; citado de segunda mano (copias en GitHub del
  texto y del foro del sitio, y Guy 1981): para todo ε > 0 hay infinitos k con a_k < (log k)^ε · k log k / log log k
  (es decir, liminf a_k log log k / (k log^{1+ε} k) = 0, válido para toda sucesión creciente en la que cada entero
  positivo es suma de términos consecutivos), y limsup A(x)/π(x) ≥ 1/log 2. Ninguno decide los dos límites.
- Valoración: el dato es nuevo como tabla, pero de poco peso matemático (no acerca ninguno de los dos límites); el
  WRITEUP debería decirlo así y citar a Sharma y la numérica previa (2.400 y 4.000 términos).

## 6. Qué queda sin comprobar

- A(2^34), A(2^35), «términos < 2^36» y las etapas posteriores a la frontera 8.584.224.070: mi criba llega a 2^33.
- Riesgo de plataforma, no de algoritmo: el mapa de bits del cálculo principal ocupa 8 GB; los desplazamientos de
  byte ≥ 2^31 (bits ≥ 2^34) y ≥ 2^32 (bits ≥ 2^35) solo se ejercitan en las dos últimas etapas, justo donde no llego.
  Comprobación barata que propongo para el final: elegir unas 20 N al azar en [2^35, 2^36) y decidir cada una con dos
  punteros sobre los términos < N leídos del mapa de bits (¿existe un bloque de al menos dos términos consecutivos
  con suma N?); cada N cuesta una pasada de unos 5·10^9 términos y prueba un bit concreto por un camino distinto.
- Los artículos de Porubský (1977) y Andrews (1975) no se han leído; erdosproblems.com tampoco (regla del proyecto).
- Mis mapas de bits (2^30 y 2^33, SHA-256 del segundo `4121044e…6559fa`) están en
  una carpeta temporal fuera del repositorio; son temporales. La tabla y los recuentos en las
  fronteras del log están copiados en `independent/tabla_independiente.txt`.


## Nota de la sesión principal tras la revisión (23-12-2026)

- El censo final se hizo con `sieve359.c` hasta 2^38 (`results/c38_*`). El registro de la versión de Node que se
  revisó aquí (`results/sieve_log_2^36.txt` en este informe) es ahora `results/js_log.txt`; el censo de prueba
  `census_2^24.txt` no se publica.
- Objeción 1 (A(2^36) sin decidir): el censo publicado da A(2^k) para k ≤ 37 y «términos por debajo de 2^38».
- Objeción 2: `WRITEUP.md` §6 cita el trabajo condicional de julio de 2026 y las notas con 2.400 y 4.000 términos.
- Objeción 4: corregida la frase de la sección 3 y añadida la justificación de la parada.
- `check359.py` ya no falla con un censo que no llegue a 2^B.
- El programa de esta revisión se volvió a pasar hasta 2^36 (`independent/tabla_independiente_2_36.txt`,
  `independent/etapas_independientes_2_36.txt`): mismos A(2^k) para k ≤ 36 y mismos a(10^j) hasta 10^9 que el censo.
- Sigue sin comprobación independiente el tramo (2^36, 2^38).
- 24-12-2026: el mismo programa, pasado hasta 2^37 (`independent/tabla_independiente_2_37.txt`), confirma A(2^37) y
  a(10^10). Queda sin comprobación independiente solo el tramo (2^37, 2^38).
