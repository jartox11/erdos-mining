# Erdős #334 — revisión independiente (23-12-2026)

Revisor: otra sesión del mismo modelo de IA (Claude Fable 5.2), en papel de revisor adversarial. Independiente como
sesión y como programa, no como autor humano. Material revisado: `WRITEUP.md`, `SUBMISSION.md`, `results/` y, después
de escribir y ejecutar mi programa, `cover334.mjs`, `verify334_np.py`, `check334.py`, `pseudosq334.mjs` y
`fetch_oeis.py`. No he modificado ningún archivo del autor; solo añado este informe y la carpeta `independent/`.

## Veredicto

**Sostiene con correcciones** (dos, ninguna numérica: una frase matemática falsa tal como está escrita y la duración
del comprobador; ver «Correcciones pedidas»). Los cinco valores nuevos, la tabla y las estadísticas se sostienen.

## Discrepancias numéricas

**Ninguna.** Todo lo que he recalculado coincide cifra a cifra con `results/` y con lo publicado (OEIS A062241 y
A045535, informe del sitio):

| qué | autor | revisor | resultado |
|---|---|---|---|
| pseudocuadrados negativos, 34 primos y ≤ 139 | `table_y139.txt`, `pseudosquares_y139.txt` | rueda propia hasta 1,1·10^12 | 34 de 34 iguales; iguales también al b-file de A045535 |
| G(y) literal, y ≤ 61 (18 primos) | tabla | autoconvolución por FFT de todo n < 2^24 | 18 de 18 iguales (= A062241(1..18)) |
| n sin representación en [2^24, 2570169839], etapas 67 a 89 | {98538359}, {120293879}, {131486759}, {508095719}, {2570169839} | censo completo propio de ese tramo | idénticos (= A062241(19..29)) |
| líneas (y, superbloque) de `blocks_y139.txt`: U, H, sumT, maxT, argn | 15560 líneas | 498 líneas recalculadas | 498 de 498 iguales en los cinco números |
| de ellas, en las cuatro etapas nuevas (113, 131, 137, 139) | 15518 líneas | 456 (118, 72, 143, 123) | 0 discrepancias |
| n sin representación en lo recalculado de las etapas nuevas | 328878692999, 513928659191, 844276851239, 1043702750999 | los mismos cuatro, y ninguno más | iguales |
| nº de y-lisos t ≤ n/2 «probados» en las 9 búsquedas exhaustivas | 360448, 444638, 572182, 1237914, 4742040, 60424903, 81820669, 113208861, 136904168 | recuento en mi lista global de lisos | 9 de 9 iguales |
| 5 sumas puntuales (t y su carácter de mínimo) | `pointwise_y139.txt` | división directa | 5 de 5 iguales, y t es el mínimo en los cinco casos |
| 12 récords (t_min ≥ 2^24) | `records_y139.txt` | t_min literal sobre todos los lisos t ≤ 2^25 | 12 de 12 iguales |
| sumas por etapa de la tabla del WRITEUP (enteros, U, H, máximo, dónde) | WRITEUP §4 | sumadas por mí desde `blocks_y139.txt` | iguales; 15560 líneas, 14957 con maxT > 0, 4905 hasta la etapa 113, 1043635642144 enteros |

## Correcciones pedidas

1. **[Menor, pero es una afirmación falsa tal como está] Equivalencia entre f y G.**
   `WRITEUP.md:12-13` dice: «"Every n is a sum of two f(n)-smooth numbers" is the same as "n < G(f(n)) for every n",
   so the table of G is the table of the inverse of the best f.» Eso solo vale para f no decreciente. Contraejemplo
   con la mejor f puntual, F: 2^32 = 2^31 + 2^31 es suma de dos 2-lisos, F(2^32) = 2, y G(2) = 7 < 2^32. (El informe
   del sitio lo escribe bien: G(y) = min{n ≥ 2 : F(n) > y}.) Texto que propongo:

   > For a nondecreasing f, "every n is a sum of two f(n)-smooth numbers" is the same as "n < G(f(n)) for every n"
   > (if m <= n then f(m) <= f(n)), so the table of G is the table of the inverse of the best nondecreasing f,
   > which is max over m <= n of F(m).

   La misma frase está en `SUBMISSION.md` («"Every n is a sum of two f(n)-smooth numbers" means n < G(f(n)), so G is
   the inverse of the best f.»); cambiarla por: «For nondecreasing f, "every n is a sum of two f(n)-smooth numbers"
   means n < G(f(n)), so G is the inverse of the best nondecreasing f.»

2. **[Menor] Duración del comprobador corto.** `WRITEUP.md:192`, `WRITEUP.md:243`, `SUBMISSION.md:81` y
   `check334.py:2` dicen «4 to 8 minutes». En mi copia limpia tardó 669 s (11 min 15 s) con el portátil cargado.
   Cambiar por «4 to 12 minutes» en los cuatro sitios.

No pido ningún otro cambio. Sugerencias opcionales, que no condicionan el veredicto:

- En «Not checked» del WRITEUP se puede añadir que una revisión independiente recalculó con otro método el 2,9 % de
  las etapas nuevas (456 superbloques, incluidos los bordes de etapa y los 12 récords) y todo lo anterior a
  2570169839, sin discrepancias; y quitar «sin revisión adversarial» de `RESULTADO.md`.
- `cover334.mjs` lleva en `STAGES` los valores 4306732833311 y 8402847753431 (etapas 149 y 151). Coinciden con el
  b-file de A045535, pero `pseudosq334.mjs` no llega a ellos (límite 1,1·10^12) y no se usan en `run 139`. Está
  declarado; no afecta.

## Revisión del texto (paso 1)

- **Lema A.** Correcto. M ≡ 3 (mód 4) da (p/M) = (−1/p)(M/p) = (−M/p) = 1; M ≡ 7 (mód 8) da (2/M) = 1; todo y-liso a es
  coprimo con M (M no tiene factores ≤ y porque −M no es 0 módulo p y M es impar), luego (a/M) = 1; y
  (b/M) = (−1/M)(a/M) = −1. M no tiene por qué ser primo: el símbolo es el de Jacobi. Es el mismo lema del informe
  del sitio con otra demostración.
- **Lema B.** Correcto, incluido n = p = 2 (1 + 1) y el uso por etapas: la inducción necesita todo m < n, y los m de
  etapas anteriores son sumas de y'-lisos con y' < y.
- **Lemas C, D y E.** Correctos. En D he comprobado los índices con desplazamientos negativos (s < base) contra el
  código: `off = (o - 1) >> 1` u `o >> 1` con desplazamiento aritmético, y guarda de PW64 + 4 palabras por debajo.
- **Teorema y tabla.** Para los primos intermedios (41, 47, 53, 61, 79, 97 a 109, 127) el valor sale de la cota
  inferior de la etapa (con el menor primo del grupo) y del lema A con el mayor. Correcto.
- **Lectura del enunciado.** Formal Conjectures no tiene el #334 (`334.lean` da 404; la página del sitio dice
  «Statement in Lean: not yet»). La normalización del sitio y la de OEIS son con sumandos positivos, que es la del
  WRITEUP. Con sumandos 0 o negativos el problema sería otro; no hay ambigüedad que afecte a la tabla. A062241 cuenta
  a(0) = 3 («1 como primo cero»), así que a(k) = G(prime(k)) y a(30) = G(113), como dice el autor.
- **Aritmética en dobles.** Cierto que todo queda por debajo de 2^41 y que los productos l·m redondeados no cruzan A
  ni B cuando superan 2^53. La prueba de divisibilidad `Math.floor(n / p) * p === n` es exacta en ese rango.

## Recálculo propio (paso 2)

Programa: `independent/rev334.py` (Python 3.14.6, numpy 2.5.2, scipy 1.18.1), escrito antes de abrir el código del
autor. Salidas en `independent/salida/`. Método:

- **Lisos de una ventana:** criba multiplicativa (P[x] = producto de las potencias de primos ≤ y que dividen a x;
  x es liso si P[x] = x). Sin generador por productos.
- **Método A (el más distinto):** convolución por FFT de la indicatriz de lisos de la ventana con la de los lisos
  t < 2^20. Da el número exacto de representaciones con t < 2^20 de todo n, par o impar (error de redondeo máximo
  observado 2,8·10^-13; en la autoconvolución de la parte literal, 2,9·10^-11). No hay mapas de bits.
- **Método B (para llegar más lejos; menos distinto):** lista global de los 190216031 enteros 139-lisos ≤ 1,05·10^12
  con su mayor factor primo, y OR de un patrón de bits por cada liso de la ventana. Se contrasta con A en 16
  superbloques (los ocho bordes de etapa): idénticos.
- **Recorrido:** t_min de todos los n que quedan abiertos, también los pares y los que tienen un factor primo ≤ y.
  En lo recalculado no uso el lema B: los 27175248 enteros abiertos (4644679 pares y 3222600 impares con factor
  pequeño incluidos) tienen representación con t ≤ 2^25, salvo los pseudocuadrados.
- **Pseudocuadrados:** rueda módulo 8·3·5·7·11·13·17·19 y filtro primo a primo. Por debajo de 1,1·10^12 solo
  1043702750999 pasa todos los primos hasta 139.
- **Parte literal:** autoconvolución completa por FFT (número de representaciones de todo n < 2^24) para los 34
  primos. Para y ≥ 67 no hay ningún n < 2^24 sin representación.

Qué se recalculó:

1. Todo n de [2, 2570169839] (literal hasta 2^24 y censo completo desde ahí): reproduce A062241(1..29) sin leer OEIS.
2. Los dos últimos superbloques de cada etapa nueva y los dos primeros de la siguiente, con A y con B.
3. Los 12 superbloques de los récords.
4. 107 rachas de 4 superbloques consecutivos elegidas al azar (semilla 20261223334) en la partición de las etapas
   113 a 139, y 2 superbloques sueltos con el método A.

En total 498 líneas (y, superbloque), 32841932576 enteros, el 3,15 % de [2, 1043702750999]; en las etapas nuevas,
456 líneas, el 2,9 %.

Tiempo: pseudocuadrados 44 s, lista 110 s, parte literal 573 s y sumas puntuales 85 s con un hilo; censo 848 s con
3 hilos; todo a prioridad baja. Son unos 59 minutos-hilo, dentro de 20 minutos × 3 hilos, pero 28 minutos de reloj y
no 20, porque la parte literal fue con un solo hilo y el portátil estaba cargado. Durante unos 3 minutos hubo un
cuarto proceso mío (el recuento de lisos) a la vez que los 3 del censo.

**Límite de este recálculo.** Es una muestra. Que no haya otro n sin representación en el 97 % restante de
[2570169839, 1043702750999) descansa en los dos programas del autor, que sí lo recorren entero. Mi muestra dice
que la salida de `cover334.mjs` es exacta en todos los superbloques mirados, bordes incluidos.

## Revisión del código (paso 3)

Leído entero `cover334.mjs`; sin errores encontrados. Puntos mirados uno a uno:

- Núcleo WebAssembly: el acarreo entre palabras de 64 bits se hace como (x >>> 1) >>> (63 − sh), que da 0 con sh = 0;
  `steps = PW64/2 + 1` vuelca el acarreo de la última palabra; las guardas de ceros alrededor de los patrones y del
  mapa bastan (lectura de 24 bytes tras el patrón, escritura hasta CW64 + PW64 + 1 palabras).
- Bordes: el tramo de lisos empieza en cLo − 2^28, así que cubre el pase de bits (s > base − 2^20) y el recorrido
  (t < 2^28) también al principio de cada tarea de 2^30; los superbloques están alineados con las tareas.
- Los límites de etapa [M_(k−1), M_k] están incluidos en las dos etapas vecinas, y la condición `ok` exige que la
  lista de fallos sea exactamente {M_k}: si M_(k−1) no fuera suma de dos y_k-lisos saldría «UNEXPECTED».
- Bits a cero: `x & -x` con x = 0x80000000 y `Math.clz32` dan el bit 31 bien; el filtro `n < nlo || n >= nhi` evita
  contar fuera del tramo.
- Recuentos: U incluye los impares con factor pequeño y el pseudocuadrado; H excluye ambos. Coincide con lo que
  reproduzco.
- `Float64Array.prototype.sort` es numérico (no hay orden lexicográfico).
- Parte literal (`simpleStage`): t recorre los lisos con 2t ≤ n; llega hasta 2^26 − 1 y el censo empieza en 2^26: sin
  hueco.

`verify334_np.py` y `check334.py`: leídos; sin errores. El primero comparte con el censo la tabla de etapas (que es
dato, y la he recalculado) y nada de código.

## Novedad (paso 4)

Buscado por mi cuenta el 23-12-2026 entre las 21:15 y las 21:40. No encuentro a(30) ni posteriores publicados.

- https://erdosproblemaday.com/problem/334 y /report/334: sin envíos de terceros; el informe del sitio llega a
  G(73) = G(79) = 131486759.
- OEIS A062241 (JSON): revisión 31 del 06-03-2026, 30 términos, «a(30) > 2570169839», a(23)-a(29) de Donovan Johnson
  (2010). Búsqueda en OEIS de los cuatro números: A045535, A402315, A402322 y, para 513928659191, A133435, A147970 y
  A147972; ninguna es de sumas de lisos.
- `gh search code` de los cuatro números: 328878692999 solo en `gmp/demos/qcn.c` (pseudocuadrado clásico) y en
  techno-optimist/erdos-frontier-atlas `views/graph/P334.md`, que da A062241(30) como hueco con cotas
  2570169839 < a(30) ≤ 328878692999; 513928659191 en copias de OEIS y en elder-plinius/V3R1T4S (menor no residuo,
  A000229); los otros dos, nada.
- `gh search repos` («erdos 334», «erdos334», «erdos-334», «A062241», «smooth summands», «sum of two smooth
  numbers», «erdos problem 334»): firesh/erdos334-smooth-summands-audit (hasta 508095720, 18-09-2026),
  Ghuffy1/erdos-334 y dos lean4human (asintótico), vibemathing (plantilla). `gh search code` «A062241», «Erdos334»,
  «erdos_334»: vzsky/OEIS-compute (`log` y `log_fft` acaban en 131486759 y 98538359), wustep/maths (y ≤ 79), Lean de
  terceros con el enunciado, fichas sin tabla.
- arXiv (API): solo 2611.21136 (asintótico). Zenodo (API) por los números, por «A062241» y por el nombre: solo
  10.5281/zenodo.24805184 y 24803223 (intervalos junto a potencias).
- Búsqueda web general (normal y extendida, sin erdosproblems.com): PR 1036 de TheJustinSunPrize/awards, el
  repositorio de firesh, OEIS y el informe del sitio; nada más allá de OEIS.

No he leído erdosproblems.com; lo que haya en su foro no está visto.

## Comprobador del autor (paso 5)

`python check334.py` en una copia limpia (solo los cinco programas y los cuatro archivos de `results/` que lee), a
prioridad baja: **ALL CHECKS PASSED (13 superblocks recomputed, 669 s)**. Los tres SHA-256 que imprime (tabla,
bloques, récords) son los mismos que los de `results/check334_output.txt`. Salida completa en
`independent/salida/check334_copia_limpia.txt`. Tardó 11 min 15 s de reloj, más que los «4 to 8 minutes» que dice
el texto (corrección 2).

## Archivos de esta revisión

- `independent/rev334.py`: mi programa (modos `pseudo`, `list`, `literal`, `run`, `compare`, `points`).
- `independent/salida/`: `pseudo.json`, `literal.json`, `blocks.jsonl` (150 tareas), `compare.txt`, `points.txt`,
  `run.log`, `check334_copia_limpia.txt`. La lista global de lisos (1,7 GB) no se guarda; se regenera con
  `python rev334.py list <carpeta>` en unos dos minutos.

## Nota tras la revisión (23-12-2026)

Escrita por la sesión que cierra el resultado, no por el revisor. No se ha cambiado ninguna cifra ni se ha añadido
ningún resultado. Los números de línea de «Correcciones pedidas» son los de la versión revisada.

- Corrección 1, `WRITEUP.md` §1: la frase sobre f y G se sustituye por el texto propuesto (solo para f no decreciente;
  la mejor f no decreciente es el máximo de F(m) con m ≤ n), con la definición de F(n) y el contraejemplo 2^32.
- Corrección 1, `SUBMISSION.md`: la misma frase se sustituye por la propuesta («For nondecreasing f, …»).
- Corrección 2, duración del comprobador: «4 to 12 minutes» en `WRITEUP.md` §5 (punto 7) y §7, en `SUBMISSION.md` y
  en la cabecera de `check334.py`; «4 a 12 minutos» en `RESULTADO.md`.
- Sugerencia opcional 1: nuevo punto 8 en `WRITEUP.md` §5 (qué recalculó esta revisión y qué no) y un punto en «Not
  checked, limits»; lo mismo, más breve, en `SUBMISSION.md` y `RESULTADO.md`; quitado «sin revisión adversarial» de
  `RESULTADO.md`; estado de `CLAIM.md` actualizado.
- Sugerencia opcional 2: en «Not checked, limits» del WRITEUP se dice que `cover334.mjs` lleva los finales de etapa de
  149 y 151, que `pseudosq334.mjs` no llega a ellos y que no se reclama nada más allá de y = 139.
- Rebaja no pedida por el revisor: F(2570169839) = 113 pasa de «New» a «Known» (se deduce de OEIS: a(29) y
  «a(30) > 2570169839»; solo se añade la suma explícita). En «Known» se cita además F(131486759) = 83, del informe
  del sitio, y en «New» se dice que el foro de erdosproblems.com no se ha leído (solo dos espejos en GitHub).
- Saneado: en `RESULTADO.md`, «la carpeta temporal de la sesión …» pasa a «una carpeta temporal»;
  `independent/salida/run.log` se pasa de cp1252 a UTF-8, con el mismo contenido. No había nombres de persona,
  correos, rutas locales, direcciones IP ni nombres de máquina en el resto.
- Carpeta pública: no hay archivos de más de 20 MB, temporales, subcarpeta `data/` ni nombres con «^»; no se ha movido
  nada fuera de la carpeta.
- Comprobador corto, otra vez en una copia limpia (la carpeta sin `CLAIM.md` ni `SUBMISSION.md`), `python check334.py`
  a prioridad baja, un proceso: **ALL CHECKS PASSED (13 superblocks recomputed, 385 s)**, 6 min 27 s de reloj, con los
  mismos tres SHA-256. Con las dos ejecuciones anteriores (475 s y 669 s) queda dentro de «4 to 12 minutes».
- Novedad repetida el 23-12-2026 a las 21:52: la página del problema en erdosproblemaday.com sigue sin envíos de
  terceros; `gh search repos "erdos 334"` y `gh search code "Erdos334"` (y de los cuatro números) no dan nada nuevo;
  el espejo del foro przchojecki/agentic-erdos `notes/ep334.md` (consultado por ellos el 08-05-2026) no tiene términos
  de la tabla; OEIS A062241 sigue en la revisión 31, con 30 términos. No se ha leído erdosproblems.com.
- `SUBMISSION.md` rehecho con el formato de campos del formulario; el cuerpo tiene 4493 caracteres.
