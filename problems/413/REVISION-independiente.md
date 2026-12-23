# Erdős #413 — revisión independiente y adversarial

Fecha: 23-12-2026. Revisor: sesión independiente (no escribió nada de `problems/413/` salvo este archivo y la
carpeta `independent/`). No se ha tocado ningún archivo del autor.

## Veredicto: sostiene con correcciones

**Discrepancias numéricas: ninguna.** Todas las cifras del WRITEUP y de la SUBMISSION que he podido recalcular
coinciden, y el dato nuevo (el censo de Ω hasta 10^11) lo he recontado entero con un método distinto: misma
lista, elemento a elemento. La demostración del teorema 1 es correcta tal como está escrita y el teorema de criba
citado dice lo que el autor dice que dice (lo he leído en el PDF de Ford).

Las correcciones son de citas y de redacción (lista exacta en la sección 6). La única que toca a una afirmación
matemática es la C2: «el exponente local tiene que tender a infinito» no se sigue del corolario; lo que se sigue es
que no puede quedarse acotado.

## 1. Lectura del WRITEUP, paso a paso

Enunciado. Coincide con Formal Conjectures (`IsBarrier f n := ∀ m < n, m + f m ≤ n`, con m = 0 incluido y
ω(0) = Ω(0) = 0 en Mathlib). En Lean n = 0 es barrera por vacuidad; el WRITEUP cuenta n ≥ 1 y lo dice. La variante
de Lean «la mayor barrera de Ω bajo 10^5 es 99840» coincide con la tabla 1. No hay lectura alternativa que cambie
nada: el teorema acota ω(n−k) ≤ k y Ω entra por ω ≤ Ω.

- Lema 1 (forma local), lema 2 (ventana; 12 primos distintos dan 7.420.738.134.810 > 2^40; Ω(m) ≤ 39 bajo 2^40),
  lema 3: correctos. El apartado (b) usa f(n−1) ≥ 0, cierto.
- Lema 4 (cofactor por suma de logaritmos redondeados): rehecho a mano. Error de redondeo ≤ 19,5 < 20; con c = 1 la
  suma queda por encima de 256·log₂ a − 22 y el umbral es ≤ 256·log₂ a − 512; con c > 1 queda por debajo de
  256·log₂ a − 3152 y el umbral es ≥ 256·log₂ a − 513. Los campos del registro no se desbordan (suma ≤ 10.260 < 2^18,
  Ω ≤ 39 < 256, ω ≤ 11).
- Paso 1: la mayor potencia p^e ‖ s(m) es ≥ s(m)^{1/K} > z² con p ≤ z, luego e ≥ 3; el recuento 3x/√T es correcto.
- Paso 2: s_k ≤ Y < n − k obliga a t_k > 1 y a ω(s_k) ≤ k − 1; las congruencias fijan a lo sumo una clase módulo
  S ≤ x^{1/2}; |I_p| = K porque p > K y p ∤ S.
- Paso 3: he abierto las notas de Ford (https://ford126.web.illinois.edu/sieve2023.pdf, pág. 18). El **teorema 2.4**
  dice literalmente S(A, z) ≤ O_{κ₀,B₀}(X·V(z)) + Σ_{d ≤ z, μ²(d)=1} |r_d| bajo (g), (r), (V) y la condición (Ω) en
  forma de producto, que es la que el WRITEUP comprueba en forma logarítmica. La constante depende solo de κ₀ y B₀,
  aquí de K, no de σ. La cota del resto, la del producto (Bernoulli, primos de S con p > 2K y con K < p ≤ 2K) y la
  de la longitud (lcm·Π mcd ≥ producto; mcd(s_i, s_j) | j − i) son correctas. Para tuplas incompatibles el
  recuento es 0, así que restringir la cota S ≥ s_1⋯s_K/c₅ a las compatibles no deja hueco.
- Paso 4: G multiplicativa, Σ_e G(p^e) = (1/p)(1 − 1/p)^{−2K−1}, Σ_{ω(s)=i} G(s) ≤ Λ^i/i!,
  Σ_{i ≤ k−1} Λ^i/i! ≤ (1 + Λ)^{k−1}: correcto. Los términos restantes (|𝒮| ≤ Y^{K−1} ≤ x^{1/2}, n ≤ Y + K, E₁) son
  de orden menor.
- Corolario 2: correcto (K = ⌈A⌉ + 1).
- Observaciones (1) y (2): correctas. La (3) es heurística y está marcada; el exponente 1/4 sale de la cuenta de
  Poisson.

No he encontrado ningún caso límite que rompa la prueba. Lo único que no he podido verificar es el número
«teorema 2.2» de Halberstam–Richert (el autor ya avisa de que va de memoria).

## 2. Recálculo independiente (escrito antes de leer su código)

Dos programas míos, en `independent/`. Cálculo total: unos 19,5 minutos de reloj con 3 hilos a prioridad baja.

**a) `rev413_Omega12.mjs`: censo COMPLETO de Ω en (10^6, 10^11], 130 s.** No factoriza cada entero. Usa que una
barrera de Ω mayor que 8 es múltiplo de 12 (demostrado en la cabecera del programa) y, con n = 12t: criba de
bytes para «12t−1 y 6t−1 primos», criba de Ω con producto exacto sobre las progresiones 4t−1 y 3t−1, y división
por tentativa exacta de 12t−k (k = 5..36) solo para los supervivientes. Los n ≤ 10^6 van por la definición literal.

| qué | autor | revisor |
|---|---|---|
| B_Ω(10^11) | 3.265.504 | 3.265.504 |
| B_Ω(10^10), B_Ω(10^9) | 505.147; 81.733 | 505.147; 81.733 |
| mayor barrera de Ω ≤ 10^9, 10^10, 10^11 | 999.998.424; 9.999.980.700; 99.999.985.200 | iguales |
| siguiente barrera de Ω tras 10^9, 10^10 | 1.000.028.280; 10.000.003.200 | iguales |
| 100.000 subbloques de 10^6 (recuento y suma de posiciones de Ω) | — | 0 discrepancias |
| acumulados de Ω en cada múltiplo de 10^9 (100 valores) | — | 0 discrepancias |
| mayor hueco entre barreras de Ω | 442.800 tras 80.740.649.520 | igual |
| niveles de Ω 0 y 3..36 en (10^6, 10^11] | 3.264.963; 85.163.248; 25.145.093; 440.823; 1.013.399; 1.213; 441.267; 10.447; 208; nivel 12: 14.312; 15: 8; 16: 961; 24: 9 | iguales |
| SHA-256 de la lista de Ω 1..10^9 | cbe636ba…5082 | igual |
| lista completa de Ω (contra sus volcados, ver abajo) | 3.264.963 elementos > 10^6 | idéntica, elemento a elemento |

SHA-256 de la lista completa de barreras de Ω, 1..10^11, una por línea: `de9873dc5b14df5e21c4d8996349e6fc3d7fba2ceed5514e6dfd9fb818ccfc33`
(la misma con mi lista y con la suya).

**b) `rev413.mjs`: ω y Ω, niveles, exceso y estructura en 26·10^9 enteros (26 % del rango).** Criba segmentada
con contador y producto exacto en double (sin logaritmos, sin rueda, sin división); la barrera se decide por la
definición (máximo acumulado) y el nivel se calcula aparte, con aserción de que coinciden. Cubre todo (0, 11·10^9]
y los bloques de 10^9 que empiezan en 18, 23, 27, 37, 45, 51, 59, 66, 70, 79, 83, 88, 95, 97 y 98 (·10^9).

- 26.000 subbloques (17.722.728 barreras de ω y 992.372 de Ω), cuatro cifras cada uno: 0 discrepancias.
- Tablas de niveles de ω y de Ω acumuladas en 10^6, 10^7, 10^8, 10^9 y **10^10**: idénticas. Con ellas, la tabla 3
  hasta la fila 10^10 (N_1..N_6 = 455.062.597; 29.345.016; 12.376.241; 8.924.958; 8.815.687; 8.653.561) y «ningún
  nivel mayor que 6 hasta 10^10».
- Histograma del exceso (ω y Ω) hasta 10^6, 10^7, 10^8, 10^9, y hasta 3·10^9 contra `indep413_range_0_3e9.json`:
  idénticos.
- Tabla 1 hasta 10^10 (recuentos, mayor barrera y siguiente, ω y Ω): idéntica. Primeras barreras de ω tras 10^9 y
  10^10: 1.000.000.008 y 10.000.000.890.
- Estructura de las décadas 7 a 10 (n−1 primo, primo seguro, potencia propia): idéntica; década 10:
  7.364.958 barreras, todas con n−1 primo, 3.603.276 con primo seguro (0,4892). Las 18 barreras con n−1 potencia
  propia de primo son las únicas en todo lo que cubrí.
- El mayor hueco de ω, 36.030 tras 98.622.754.500, sale en mi bloque 98.
- En mis 16 bloques por encima de 10^10 hay 10 enteros de nivel 7 y 1 de nivel 8 (el total del autor es 66 y 13 en
  90 bloques).

**c) Sin recalcular (`check_tables.py`).** El nivel 1 de ω y de Ω en 10^6..10^11 sale de valores clásicos de π(x):
N_1(10^11) = π(10^11) + (potencias propias de primo ≤ 10^11) + 2 = 4.118.054.813 + 28.156 + 2 = 4.118.082.971, y
lo mismo en las otras cinco filas. La aritmética de las tablas 2 y 3 (α, ρ, cuotas) coincide con `census413.json`.

**d) Contra los archivos intermedios del autor** (`compare_with_author_scratch.py`; estaban en una carpeta
temporal del autor, subcarpetas `prod` y `dump`, no en `results/`):

- Histogramas de niveles por bloque de 10^9, recuentos, primera y última barrera y estructura: 26 bloques
  comparados (16 de ellos de la última década), 0 discrepancias.
- He recalculado con otra implementación el hash FNV de 64 bits de su lista completa de ω (60.042.133 barreras,
  última 99.999.993.294): `1235966bffa39e45`, el que publica backlands420 en `results/check_1e11.txt` (lo he leído
  en su repositorio, junto con sus recuentos por década y su hueco máximo: todo igual).
- Sus listas volcadas reproducen los 100.000 subbloques de `results/subblocks413.csv.gz`.

Con lo publicado: OEIS A005236 y A068597 (por el SHA de la lista de Ω hasta 10^9 y los recuentos), Signifer
(`data/omega_barriers_1e9.SUMMARY.md` y `.ANALYSIS.txt`, leídos por mí: 1.288.604 líneas con el 0, mayor
999.998.424, mismo SHA-256, mismas cifras por década y de primos seguros) y backlands420. El informe del sitio
solo tiene el SKIPPED.

## 3. Lectura de su código

`census413.mjs`, `aggregate413.py`, `indep413.py`, `check413.py`, `controls413.py`, `hash413.mjs`, leídos enteros
después de mi recálculo. No he encontrado errores.

- Desbordamientos: los contadores Int32 por bloque no pasan de 10^9; los desplazamientos de las zancadas grandes
  van en Float64; el registro empaquetado no acarrea entre campos.
- Bordes: el primer segmento de un bloque empieza 64 enteros antes y solo cuenta n > lo; las posiciones con m ≤ 0
  del bloque inicial se leen como «ω = 1», que no falla ningún k ≥ 1, y n = 1, 2 salen como barreras. El paso de la
  ruta exacta (a < 2^25) a la empaquetada deja los 64 valores arrastrados con 0 o MASK en los bits bajos, que
  cualquier umbral descodifica bien.
- Paradas: el bucle de ω llega a k = 12 (bastan 10) y el de Ω a k = 40 (bastan 38).
- Recuentos: el nivel 1 se obtiene por resta; lo he contrastado con π(x) (2c).
- Nota sin efecto en las tablas: el recuento de «primo seguro» exige ω(n−2) = 2 y deja fuera n = 6 (n−1 = 5 = 2·2+1);
  solo afecta a la primera década, que no se tabula.

## 4. Novedad, por mi cuenta (23-12-2026)

- erdosproblemaday.com/problem/413 y /report/413: solo el SKIPPED del 28-07-2026; ningún envío.
- `gh search repos` («erdos 413», «erdos_413», «erdos-413», «omega barriers»): conglu1997, Signifer, vibemathing
  (plantilla) y backlands420. Este último, creado hoy a las 18:21 UTC: solo ω hasta 10^11; no trata Ω, ni niveles,
  ni cotas.
- `gh search code` («Erdos413», «erdos_413»): formalizaciones y fichas (xccElephant, left-to-solve, daedalus,
  Jaaaayden, lean-genius, formal-papers, mathdb-lean, FormalConjectures-Bench, conjectures-io con 0
  contribuciones). Nada con recuentos ni cotas.
- Signifer, `paper/main.tex` (commit 487709a, 22-09-2026): la cota O(x/log² x) y la frase «not available to us»
  están; **el número es teorema 4.2 y observación 4.3, no 5.2** (C1). Ω certificado hasta 10^8, sin recuentos más
  allá.
- OEIS A005236, A068597, A400430 y búsqueda de las cifras (1288603, 60042133, 3265504, 81733 505147): ninguna
  sucesión de recuentos.
- Zenodo: a mí la API sí me respondió. Un registro sobre el #413: 10.5281/zenodo.24765171 (3-12-2026),
  formalización en Lean 4 de la parte (ii) según Lau; su página no tiene cotas del número de barreras ni recuentos.
- arXiv (API) y búsqueda web extendida de «número de barreras ≤ x/(log x)^A»: nada.
- **Trabajo relacionado que el autor no cita:** 1337isnot1337/solved-conjectures, `results/erdos-barrier-heights`
  (publicado el 14-12-2026, issue #1503). Trata la «altura» H_f(n) = max_{m<n}(m + f(m)) − n, que es exactamente el
  «exceso» del WRITEUP: ley límite de Gumbel y tamaño típico log log n + (1+o(1))·√(log log n · log log log n). No
  cuenta barreras, no da cotas de su número ni histogramas. No quita novedad al teorema ni a los censos, pero hay
  que citarlo junto al histograma del exceso (C3).
- lean4human, issue del 20-12-2026 «Short-gap restrictions for Erdős 413 barriers»: barreras impares de la forma
  2^a + 1; nada de recuentos.

Conclusión: no he encontrado publicado ni el teorema, ni el corolario, ni los recuentos de Ω por encima de 10^8, ni
las tablas de niveles. El teorema es una aplicación directa de una criba estándar; es nuevo como enunciado sobre
barreras, y conviene presentarlo así.

## 5. Comprobador corto en copia limpia

Copia de los archivos del autor (sin `independent/`) en una carpeta temporal; `python check413.py`:
**ALL CHECKS PASSED** en 177 s (máquina cargada; el autor da 78 a 129 s). SHA-256 de la tabla de subbloques sin
comprimir: f72d4062…5124.

## 6. Correcciones pedidas

- **C1 (cita).** WRITEUP línea 26, CLAIM línea 14 y RESULTADO línea 10: «Theorem 5.2» → «Theorem 4.2» (sección 4,
  «The Barrier Count», de `paper/main.tex`, commit 487709a); la frase «not available to us» está en la
  observación 4.3.
- **C2 (afirmación no demostrada).** WRITEUP líneas 28–30 («the local exponent must tend to infinity») y 222
  («α_ω and α_Ω must tend to infinity»), SUBMISSION líneas 29–31 («has to tend to infinity»). El corolario da:
  para cada α fijo, B(x)·(log x)^α/x → 0; de ahí, si α_k ≤ A para todo k ≥ k₀ con D_{k₀} > 0, entonces
  D_k ≥ D_{k₀}·10^{k−k₀}(k₀/k)^A, que contradice el corolario. Es decir: los exponentes locales **no pueden quedarse
  acotados** mientras siga habiendo barreras (lim sup = ∞). Que tiendan a infinito no está probado. Poner eso.
- **C3 (trabajo relacionado).** Añadir en §5 «Excess» y en §7 «Known» la referencia a
  1337isnot1337/solved-conjectures `results/erdos-barrier-heights` (14-12-2026) y a Erdős 1979, pág. 72, donde se
  define la altura; presentar el histograma como dato que acompaña a esa ley, no como primer estudio del exceso.
  Añadir a «Known» el registro de Zenodo 10.5281/zenodo.24765171. Sustituir la frase «Zenodo's search API refused
  our requests…» (WRITEUP §7 y SUBMISSION «Zenodo only through a web search») por: la API se consultó el
  23-12-2026 en la revisión; un registro sobre el #413 (parte ii en Lean), nada sobre recuentos ni cotas.
- **C4 («Not checked» de Ω, ya superado).** WRITEUP §7 y SUBMISSION: sustituir «8.4 % of the sub-blocks … the rest
  of the Ω census rests on one program» por el recuento independiente completo (`independent/rev413_Omega12.mjs`:
  misma lista de 3.265.504 barreras). Añadir a `results/` el SHA-256 de la lista completa de Ω (arriba) y, mejor,
  la lista (unos 38 MB sin comprimir): es el dato nuevo y hoy `results/` solo trae recuento y suma por subbloque.
- **C5 (tabla de niveles en 10^11).** Publicar en `results/` los histogramas de niveles por bloque de 10^9 (salen de
  `prod/blocks.jsonl`); con lo publicado hoy nadie puede comprobar por muestreo la fila 10^11 de la tabla 3 ni el
  «66 y 13». Y decir en «Not checked» qué respaldo tiene esa fila: N_1 por π(x), B_ω por la lista ajena, y niveles
  2 a 8 recalculados por la revisión en 16 de los 90 bloques de la última década (más todo hasta 1,1·10^10); los
  otros 74 bloques descansan en un programa.
- **C6 (opcional).** Quitar el número «Theorem 2.2» de Halberstam–Richert o dejarlo como «cf. Chapter 2»; el
  enunciado de Ford está comprobado contra el PDF y basta.

## 7. Lo que no he comprobado

- Los niveles de ω (N_2..N_6 y los 66 + 13 enteros de niveles 7 y 8) en 74 de los 90 bloques de (10^10, 10^11].
- La lista de ω por encima de 1,1·10^10 solo la he recalculado en 15 bloques; el resto lo respalda el hash de
  backlands420, que he recalculado sobre los volcados del autor, no sobre una lista mía.
- La numeración de Halberstam–Richert. La prueba sigue sin lectura humana ni formalización; mi lectura es la de
  otra sesión de IA.
- No he ejecutado `controls413.py`, `indep413.py` ni `hash413.mjs` del autor; he rehecho sus comparaciones con
  programas míos.

## 8. Archivos de la revisión

- `independent/rev413_Omega12.mjs` — censo completo de Ω por la progresión n = 12t.
- `independent/rev413.mjs` — ω y Ω por producto exacto y definición, con niveles, exceso y estructura.
- `independent/compare_Omega12.py`, `compare_rev413.py`, `compare_with_author_scratch.py`, `check_tables.py` —
  comparaciones con `results/` y con los archivos intermedios del autor.
- `independent/salidas/` — salidas de esas comparaciones y `registros_rev413.json` (mis registros por bloque sin
  las tablas de subbloques, con el SHA-256 de la lista completa de Ω).

Reproducir (3 hilos, prioridad baja; `<tmp>` es una carpeta temporal):

    nice -n 19 node independent/rev413_Omega12.mjs <tmp>/o12 3 900
    python independent/compare_Omega12.py <tmp>/o12
    nice -n 19 node independent/rev413.mjs <tmp>/out 3 3000 g:1,2,3,4,5,6,7,8,9,10,18,23,27,37,45,51,59,66,70,79,83,88,95,97,98
    python independent/compare_rev413.py <tmp>/out
    python independent/check_tables.py

## Nota tras la revisión (23-12-2026)

Añadida por la sesión de cierre, no por el revisor. Ninguna cifra ha cambiado y no se ha rehecho ningún cálculo.
Lo de arriba es el informe del revisor tal como lo dejó, salvo dos rutas de una carpeta temporal (secciones 2d
y 5), sustituidas por texto neutro. Los números de línea que cita son los de la versión que revisó.

- **C1, aplicada.** «Theorem 5.2» → teorema 4.2 de `paper/main.tex` (commit 487709a) y observación 4.3 para la
  frase «not available to us», en WRITEUP (introducción y referencias), RESULTADO, CLAIM y SUBMISSION.
- **C2, aplicada.** «must tend to infinity» sustituido en la introducción y bajo la tabla 2 del WRITEUP, en
  RESULTADO y en SUBMISSION por: los exponentes locales no pueden quedarse acotados mientras siga habiendo barreras
  (lim sup = ∞), con el argumento D_k ≥ D_{k₀}·10^{k−k₀}(k₀/k)^A bajo la tabla 2; se dice expresamente, también en
  «Not checked», que el límite infinito no está demostrado.
- **C3, aplicada.** WRITEUP §5 «Excess», §7 «Known» y referencias: la altura H_f(n) de Erdős (1979, pág. 72) y
  1337isnot1337/solved-conjectures `results/erdos-barrier-heights` (14-12-2026); el histograma pasa a ser «dato
  numérico» en «New» y deja de presentarse como estudio del exceso. Añadido a «Known» el registro de Zenodo
  10.5281/zenodo.24765171. La frase sobre la API de Zenodo, sustituida por la propuesta. Lo mismo en RESULTADO,
  CLAIM y SUBMISSION. En el cierre se abrieron los dos sitios: dicen lo que dice la revisión.
- **C4, aplicada.** «8.4 % of the sub-blocks … rests on one program» sustituido en WRITEUP §7 y SUBMISSION por el
  recuento independiente completo. Publicadas en `results/` la lista completa de las 3.265.504 barreras de Ω
  (`bigOmega_barriers_1e11.txt.gz`, 13 MB) y su SHA-256 (`lists413.json`): es de9873dc…ccfc33, el mismo de la
  sección 2. Salen de los volcados del autor con el programa nuevo `lists413.py`, que no calcula nada.
- **C5, aplicada.** Publicados los recuentos de niveles por bloque de 10^9 (`results/levels_by_block413.json`,
  copiados de los registros de producción; sus sumas dan las tablas de niveles y el «66 y 13»). «Not checked» dice
  ahora qué respaldo tiene la fila 10^11 de la tabla 3: N_1 por π(x), B_ω por la lista ajena, niveles 2 a 8
  recalculados por la revisión en 16 de los 90 bloques de la última década y en todo hasta 1,1·10^10; los otros
  74 bloques, un solo programa.
- **C6, aplicada.** Quitado el número «Theorem 2.2» de Halberstam–Richert: queda «cf. Chapter 2» en el paso 3 y, en
  «Not checked» y en las referencias, que ese libro no se ha consultado.
- **Conclusión de la sección 4, aplicada.** WRITEUP (introducción y «New»), RESULTADO, CLAIM y SUBMISSION dicen que
  el teorema es una aplicación directa de una criba estándar y que lo nuevo es el enunciado sobre barreras.
- **Nota de la sección 3 (primo seguro y n = 6), aplicada.** Una frase bajo la tabla 2 del WRITEUP.
- **Sección 7 (lo no comprobado), recogida.** WRITEUP §6 tiene un apartado «Independent review» con lo que
  recalculó el revisor y lo que dejó sin comprobar; lo mismo, resumido, en RESULTADO y en SUBMISSION.
- **Duración del comprobador (sección 5).** `check413.py` tiene un paso 5 nuevo, que comprueba la lista de Ω
  publicada (SHA-256, los 100.000 subbloques, la tabla y los términos de los pasos 1 y 4) y las tablas de niveles
  por bloque. En copia limpia, a prioridad baja: ALL CHECKS PASSED en 142 s y, repetido con la carpeta ya
  cerrada, en 108 s. WRITEUP da ahora esas dos cifras junto a «about two minutes»; RESULTADO, «unos 2 minutos» en
  lugar de «78 s a 129 s».
- **Sin aplicar:** nada. No se han recalculado los niveles de ω de los 74 bloques restantes ni la lista de ω fuera
  de los bloques del revisor: siguen en «Not checked».
- **Para rehacer `compare_with_author_scratch.py`:** los archivos intermedios que usa no se publican (la lista de
  ω ocupa 700 MB); se regeneran con las órdenes `run_prod` y `run_lists` de WRITEUP §8.
- **Novedad, repetida en el cierre (21:50):** página del problema, `gh search repos`, `gh search code` y el espejo
  del foro en przchojecki/agentic-erdos: nada nuevo de terceros desde la sección 4.
