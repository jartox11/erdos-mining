# #468: revisión independiente y adversarial (23-12-2026)

**Veredicto: sostiene con correcciones** (todas de texto; ninguna cifra cambia).

## 1. Discrepancias numéricas

**Ninguna.** Recalculé a(n) para **todo n ≤ 10^9** con un programa propio, escrito antes de leer el código del
autor, y el archivo de bytes a(1..10^9) es idéntico al suyo (`cmp` y SHA-256
`ccd40bd439d7cb474907f6b5524534d12fd6b814f55c8bea36c25997a144f0c6`).

## 2. Recálculo independiente

### 2.1 `independent/rev468_bitmap.mjs` (Node, todo el rango)

Método, distinto de los dos programas del autor:

- definición literal, **sin el lema 1**: se prueban las 19.877.697.634 sumas prefijo;
- por ventana de 2^16 enteros, tres barridos dejan para cada n su lista **ordenada** de sumas prefijo en un vector
  CSR (el autor no guarda listas en el principal y factoriza y mezcla en el segundo);
- los trabajadores recorren n en orden creciente contra el mapa congelado; el hilo principal pone los bits en orden
  creciente de n, así que no hay tabla hash ni mínimo, ni reparto por valor;
- mapa en palabras de 32 bits con índice `(s/32)|0` (el autor usa bytes en losas de 2^23 bits);
- los primeros 4096 enteros, por división de prueba en el hilo principal.

Ejecución: 3 hilos a prioridad baja, 597 s. Resultado:

| cifra | revisor | autor |
|---|---|---|
| U(10^9) | 776.649.757 | igual |
| ceros Z(10^9) | 555.640.762 | igual |
| ceros en primos | 28.104.174 de 50.847.534 | igual |
| máximo | 68, solo en 563.603.040 (valores de 110.742.586 a 2.853.107.711) | igual |
| R(10^9) | 660.062.620 | igual |
| mayor suma prefijo | 5.079.674.879 | igual |
| sumas prefijo generadas | 19.877.697.634 = Σ(τ(n) − 1) por la hipérbola | igual que su variante sin lema |
| bits puestos al final | 776.649.757 = U | igual |
| SHA-256 de a(1..10^9) | ccd40bd4…f0c6 | igual |

`independent/compare468.py` compara todo lo demás (salida en `independent/out/compare9.log`):

- las 1054 filas de `table468.tsv` (x, U, ceros, ceros en primos, π, máximo) y las 1054 de `table_indep468.tsv`;
- los 28 puntos de control de `major468.json`: U, ceros, ceros en primos, π, máximo, R(x), mayor suma prefijo e
  histograma completo;
- los 28 SHA-256 de `sha468.json`;
- los 27 récords de `records468.json` con sus listas de valores debutantes;
- los 40 enteros con a(n) ≥ 55 de `top468.json`;
- las 19 filas de la tabla 4.1, las 27 de la tabla 4.2, el histograma de 4.3 y el SHA final del WRITEUP, rehechos
  con mis datos: aparecen literalmente.

Todo coincide.

### 2.2 `independent/rev468_owner.py` (Python + numpy, hasta 10^8)

Otro lenguaje y otro principio: sin orden y sin mapa de bits. Guarda owner[s] = mín{n : s ∈ D_n} (la f(s) del
enunciado truncada) con actualización por mínimo, y al final a(n) = #{s : owner[s] = n}. Enteros de 64 bits.

- 191 s, un hilo. U(10^8) = 78.543.929, 54.987.469 ceros, máximo 57 en 74.692.800, mayor suma 487.710.719,
  1.757.511.568 pares = Σ(τ(n) − 1).
- Los 25 SHA-256 de `sha468.json` hasta 10^8 coinciden (10^8: `df6e1ac0…9efb`), y 154 filas de la tabla.

Esto sube de 10^7 a 10^8 el contraste en un lenguaje que no es JavaScript.

### 2.3 Contra lo publicado (descargado por mí)

- Informe del sitio (28-07-2026): mismo SHA-256 de a(1..10^6) (`d23bc507…7169`), mismo histograma en 10^6, misma
  mayor suma 4.390.847, mismas listas de debut de 240240 y 942480.
- b-files de A387502 y A387503 (10.000 términos cada uno): iguales a mis bytes y a sus sumas parciales.
- R(10^5) = 68.721, es decir, el 31,279 % que cita przchojecki/agentic-erdos como dato de Kovač.
- Mayor suma prefijo: σ(994.593.600) − 1 = 5.079.674.879, hallado aparte recorriendo los enteros 37-lisos.

### 2.4 Tiempo de cálculo

Unos 17 minutos en total: 1,5 de pruebas, 10 del programa completo, 3,5 de numpy y 1,5 de las ejecuciones cortas
de los programas del autor. Nunca más de 3 hilos, siempre a prioridad baja.

## 3. Lemas y lecturas del enunciado

- **Lema 1.** Correcto. E no es vacío (d ∈ E), L | n, p^a ∤ L porque todo e ∈ E es menor que p^a, y los divisores de
  L en [2, d] son exactamente E. Se usa solo para saltar trabajo; mi recálculo no lo usa y da lo mismo.
- **Corolario.** Correcto.
- **Lema 2.** Correcto, incluidos n = 1 (no recibe nada) y los cuadrados (√n entra solo en el primer barrido).
- **Lema 3.** Correcto. El programa añade el mínimo dentro del bloque y la fusión en orden creciente de bloques.
- **Aritmética.** El argumento de ⌈u/d⌉ con división en coma flotante es correcto para u < 2^53.
- **Otras lecturas.** Con el divisor 1 incluido (convención del #1054 y de A167485) todo se desplaza en 1: los
  recuentos son los mismos para n ≥ 2 y solo cambia a(1) = 1. La lectura sin el divisor n no es la de Formal
  Conjectures (D_12 = {2, 5, 9, 15, 27}) ni la de OEIS.

## 4. Código del autor (leído después de escribir el mío)

No encontré errores. Lo que busqué:

- **Desbordamiento de 32 bits.** Las sumas pasan de 2^31 desde n ≈ 4,2·10^8 y de 2^32 desde n ≈ 8,5·10^8. Ningún
  programa aplica operaciones de bits a la suma: el índice de losa sale de `Math.floor(r / 2^23)` y solo se
  desplaza el resto (< 2^23). Los `| 0` actúan sobre desplazamientos dentro de la ventana.
- **Bordes.** Cuadrados, n = 1, primos menores que √X, cofactor primo mayor que √v, último bloque: bien.
- **Guardas.** `census468.mjs` no comprueba el rango de la losa en el barrido ascendente, pero la suma final de
  cada n (corte d = n ≥ Q(n)) sí pasa por la guarda del descendente, así que abortaría.
- **Recuentos.** R(x) dentro del primer bloque sale de la lista de debuts y se contrasta con el popcount; los
  puntos de control posteriores caen todos en final de bloque.
- **Versión actual.** Ejecuté `census468.mjs` (con CK_SEC) hasta 5·10^7 e `indep468.mjs` hasta 2·10^7 desde una
  copia limpia: mismos bytes que los míos. Los 10^9 no los repetí con esa versión.

Una observación sin efecto: `indep468.mjs` no tiene guarda si una suma superase 6X + 2^23 (la escritura fuera de
rango se perdería en silencio). No ocurre: la mayor es 5,08·X.

## 5. Comprobador corto en copia limpia

Copié la carpeta (sin `independent/`) a temporales y ejecuté `python check468.py`: **PASS** en 21 s (10^6, 55
filas, 19 puntos de control, 14 récords, 19 resúmenes, los 27 récords con cortes ≥ Q(n), coherencia de las 1054
filas, recuento del log). `compare_oeis468.py`: sin diferencias.

## 6. Novedad, por mi cuenta

No encontré ninguna tabla más allá de 10^6.

- **Sitio.** /problem/468: un intento, el informe propio del 28-07-2026. /report/468: tabla hasta 10^6.
- **OEIS.** A387502 y A387503 sin cambios desde septiembre de 2025, b-files hasta 10^4. Las búsquedas por los
  récords (2, 12, 36, …), por sus valores (1, 3, 4, 6, …) y por U(10^k) no devuelven ninguna otra secuencia.
- **GitHub.** Los repositorios del autor más dos que no estaban en su lista, ambos sin datos:
  `vibemathing/problem-um-ep-468-erd-s-problem-468-d3175151` (andamiaje vacío) y
  `CGandGameEngineLearner/goldbach-proofs`, issue 7710 (fórmula por particiones, comprobada hasta n = 12.000).
  vinnor llega a 10^6; Javilop, jackanderson y Palomar no traen tablas.
- **Zenodo.** 0 resultados para el número, las secuencias y el objeto.
- **arXiv.** El autor lo dejó como no mirado. Con `https://export.arxiv.org/api/query` la API responde (consulta
  de control con resultados) y no hay nada sobre el #468 ni sobre sumas prefijo de divisores. Por `http://`
  devuelve vacío, que es lo que le pasó al autor.
- **Web.** Dos búsquedas: nada más allá de 10^6.

Huecos que quedan:

- No leí erdosproblems.com (regla). `erichou1/erdos-open-problems` guarda una copia del hilo del foro
  (`forum_threads/468.html`); no la abrí por la misma regla. La copia de przchojecki habla de 7 comentarios con
  datos de Kovač hasta 10^5.
- Una búsqueda web resume que MathWorld atribuye a Zhang (2026) la no acotación «respondiendo a la primera
  pregunta». No abrí la página.

## 7. Correcciones pedidas

1. **WRITEUP §6 y CLAIM.md, arXiv.** «We found no table beyond 10^6 in OEIS, GitHub, Zenodo or arXiv» no estaba
   respaldado para arXiv cuando se escribió. Ahora lo está por la búsqueda de esta revisión. Cambiar en CLAIM.md la
   fila «arXiv (API, varias consultas): 0 resultados» por: «arXiv: la API por http devolvió vacío; el revisor la
   consultó por https con consulta de control válida: nada sobre el #468».
2. **WRITEUP §2 y §3, tamaño del mapa.** No es «6·10^9 + 2^23» ni «6·10^9 bits (750 MB)»: son 6.014.631.936 bits
   (717 losas de 2^23, 717 MiB), como dice `run468.log`.
3. **WRITEUP §5 y §6, SUBMISSION y RESULTADO, verificación.** Añadir el tercer programa completo (el del revisor,
   sin lema 1, bytes idénticos hasta 10^9) y el de numpy hasta 10^8. Quitar «Sin revisión adversarial» y cambiar
   «el otro lenguaje solo llega a 10^7» por 10^8.
4. **Opcional, redacción de R(x).** «33.99 % of the N ≤ 10^9 have f(N) > 10^9» incluye los N sin ningún testigo
   (1, 4, …), para los que f no está definida. Mejor: «have no witness m ≤ 10^9».
5. **Opcional, «stays open».** Decir «is still listed as open» y remitir a §6, donde ya consta que la no
   acotación está demostrada por terceros.
6. **Opcional, `indep468.mjs`.** Añadir la guarda de rango de la clave.

## 8. Qué sigue sin comprobar

- Por encima de 10^8 la corrección descansa en tres programas de JavaScript (dos autores) y una variante, todos
  en este portátil. No hay certificado corto.
- Los nombres de los autores citados para las partes ii y iii (Chae, Fraiture, Hou, Kudeba, Shakov, Vidal, Xu) no
  los comprobé.
- Sin revisión humana.

## 9. Archivos

- `independent/rev468_bitmap.mjs`: programa completo del revisor.
- `independent/rev468_owner.py`: programa numpy por mínimo, hasta 10^8.
- `independent/compare468.py`: comparación con `results/` y con el WRITEUP.
- `independent/out/`: mis tablas, puntos de control, récords, lista de a(n) ≥ 55 y los tres registros.
- Bytes a(1..10^9) del revisor (1 GB, fuera del repositorio): `rev_abytes.bin`, en una carpeta temporal.

## Nota tras la revisión (23-12-2026)

Añadida al cerrar la carpeta, por otra sesión. Ninguna cifra ha cambiado.

- Corrección 1 (arXiv): fila de CLAIM.md sustituida por el texto propuesto; el WRITEUP §6 dice que la búsqueda en
  arXiv es la del revisor (https, con consulta de control) y que la del autor por http devolvió vacío.
- Corrección 2 (tamaño del mapa): WRITEUP §2, §3 y «To reproduce» dicen 6.014.631.936 bits (717 losas de 2^23 bits,
  717 MiB); la SUBMISSION, «717 MiB bitmap».
- Corrección 3 (verificación): WRITEUP §5 punto 7 nuevo, RESULTADO punto 6 y SUBMISSION «CHECKS» recogen el tercer
  programa completo (el del revisor, sin lema 1, bytes idénticos hasta 10^9) y el de numpy hasta 10^8; quitado «Sin
  revisión … adversarial»; «por encima de 10^7» pasa a 10^8 en RESULTADO y en WRITEUP §6.
- Corrección 4 (R(x)): «have no witness m ≤ 10^9» en WRITEUP §4.4 y SUBMISSION; «no tiene testigo m ≤ 10^9» en
  RESULTADO.
- Corrección 5 («stays open»): «is still listed as open», con remisión a la §6, en WRITEUP y SUBMISSION.
- Corrección 6 (guarda en `indep468.mjs`): añadida, una línea que solo lanza error si la mayor suma prefijo de n
  cae fuera del mapa. El programa con la guarda se ejecutó hasta 2·10^7 (26 s): los SHA-256 de a(1..10^6),
  a(1..10^7) y a(1..2·10^7) son los de `results/sha468.json` y las 74 filas de su tabla coinciden. Los 10^9 no se
  repitieron con la guarda; el WRITEUP §5 punto 2 lo dice.
- §8 (lo que sigue sin comprobar): llevado a WRITEUP §6, a RESULTADO «Qué no» y a la SUBMISSION: por encima de 10^8
  solo hay programas en JavaScript en un mismo portátil; el revisor no repitió los 10^9 con los programas del
  autor; los nombres de los autores de las partes ii y iii no están comprobados; el hilo del foro y la página de
  MathWorld siguen sin abrir; sin revisión humana.
- §6 (repositorios que no estaban en la lista): vibemathing y CGandGameEngineLearner/goldbach-proofs citados en
  WRITEUP §6, junto con daedalus/alphaproof-nexus (esqueleto Lean vacío, visto al cerrar).
- Duraciones: `check468.py` en copia limpia a prioridad baja: PASS con límite 10^6 en 11 a 99 s (cuatro ejecuciones;
  la de 99 s, con el equipo cargado) y con límite 10^7 en 188 s. WRITEUP §5 punto 6 y RESULTADO decían «20 to 40 s»
  y «2.5 min»: corregidos.
- Saneado: en la §9 de este informe, la ruta local del archivo de bytes del revisor se ha sustituido por «una
  carpeta temporal». Es el único cambio hecho en el texto del revisor.
- WRITEUP §7: la tabla de archivos incluye este informe e `independent/`.
- Novedad vuelta a mirar el 23-12-2026 a las 21:52 (página del sitio, `gh search repos`, `gh search code` y la copia
  del hilo en przchojecki/agentic-erdos, que es del 8-05-2026): ningún envío ni tabla de terceros más allá de 10^6.
