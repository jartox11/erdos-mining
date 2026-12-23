# Erdős #820 — revisión independiente y adversarial (23-12-2026)

Revisor: subagente distinto del autor del resultado. No se ha tocado ningún archivo del autor; lo mío está en
`independent/`. No se leyó erdosproblems.com.

## Veredicto: **sostiene con correcciones** (de redacción; ninguna cifra de la tabla cambia)

## 1. Discrepancias numéricas

**Ninguna en los valores.** H(n) y k(n) coinciden en los 10 000 n de la tabla y en los 5 sueltos, y también el
número de pares menores excluidos, n por n (suma 79 990).

Una frase sí está mal contada (WRITEUP §4, RESULTADO y SUBMISSION): «H(n) = F(n) en 5744 n; *para el resto*,
79 990 pares menores excluidos». Los 79 990 son de **todos** los n, no del resto:

| | n | pares excluidos |
|---|---|---|
| H(n) = F(n) y ningún par excluido | 5184 | 0 |
| H(n) = F(n) pero k(n) no es el menor k candidato en l = H(n) | 560 | 1566 |
| H(n) > F(n) | 4256 | 78 424 |
| total | 10 000 | 79 990 |

De los 79 990, 74 893 tienen l < H(n) y 5097 tienen l = H(n) con k < k(n) (estos últimos en 1826 n). El
comprobador del autor lo dice bien («79990 smaller pairs…; 5744 values of n have none with l < H(n)»); es la
frase del texto la que mezcla las dos cosas.

## 2. Recálculo independiente (escrito antes de leer el código del autor)

Tres programas en `independent/`, salidas en `independent/salida/`:

**a) `indep820.py` — búsqueda propia de H(n) y k(n)** (no usa ni los valores ni los testigos del autor).
- Coprimalidad exacta por piezas ciclotómicas: k^n − 1 = ∏_{d|n} Φ_d(k), y mcd = 1 ⟺ para todo d | n,
  mcd(Φ_d(k), l^n mod Φ_d(k) − 1) = 1. Nunca se forma l^n − 1 ni se llama al mcd con los dos números completos
  (el autor usa `math.gcd` sobre los dos enteros, y un Lehmer propio en Node).
- Divisores de P(n) en una ventana: sumas de logaritmos en coma flotante con numpy (dos mitades intercaladas,
  `searchsorted` con holgura 1e-9) y confirmación con enteros exactos; el autor usa bisección entera exacta.
- Testigos propios (primos q = j·d + 1, d | n, j ≤ 400); si no hay, mcd exacto ciclotómico.
- Autocontrol (`selftest_indep.py`): ciclotómico frente a `math.gcd` directo en 4000 casos, 0 fallos;
  ∏Φ_d(k) = k^n − 1; ventana de divisores frente a lista completa en 300 intervalos; definición literal n ≤ 35.

Resultado, 1 ≤ n ≤ 10 000 (80 s, 3 procesos, prioridad baja) — `salida/indep_table.txt`:
- H(n) y k(n): **0 discrepancias** con `results/H820.txt` (SHA-256 `fd686a05…7ee318`, comprobado) y con
  `results/second820.txt`. Número de pares excluidos: igual en los 10 000 n (79 990).
- Cifras recalculadas con `compare820.py`, todas iguales a las del autor: 2442 valores distintos; H = 3 en 4089
  (3355 impares, 734 pares); H > 10^6 en 843, > 10^12 en 184, > 10^20 en 24; máximo H(8400) =
  5542740624129370153604711543; 31 récords (misma lista de n, de 1 a 8400); k(n) = 2 en 5341 (máximo H = 29 en
  9095); H = F en 5744; máximo de pares excluidos 4075 en n = 6930; H² > P sin excepción; razón H/√P máxima
  40,5935 (n = 9886) y mínima 1,0000019747 (n = 8400); ω ≥ 15: 177 n, máx. 1,44587; ω ≥ 20: 53 n, máx. 1,006327
  (8736); ω ≥ 25: 7 n, máx. 1,000253 (9240); ω = 28 en 7560 y 8400; n impar: H ≤ 48, en 5355 y 5985; n + 1 primo:
  1229, con H = n + 1 en 463; c(n) máx. 1,01268 en 8400 y c > log 2 en 754 n; lemas 5 y 6 sin excepción.
- Los 5 sueltos (`salida/indep_extra.txt`, columnas n, H, k, pares excluidos, mcd exactos > 1, ω, F(n), excluidos con l < H, tiempo; 3 s, 9 s, 15 s, 83 s y 108 s en orden de n): mismos H y k, y mismos pares excluidos
  (69, 378, 1848, 55, 14). H/√P − 1 = 1,12e-6; 2,15e-7; 2,1e-6; 4,05e-9; 9,67e-9 y c = 1,0198; 1,0485; 1,0218;
  1,0472; 1,0132: iguales. Bits de H^n − 1: 802 241 (n = 9660) y 3 554 438 (n = 25200): iguales.

**b) `literal820.py` — sin el lema de Fermat y sin enumerar por divisores.** Para cada n recorre todos los pares
2 ≤ k < l ≤ L (L = 64, 512, 2048); un par solo se descarta con un primo q explícito con k^n ≡ l^n ≡ 1 (mod q)
(criba por matriz y producto de Gram), y los supervivientes se deciden con `math.gcd(k**n − 1, l**n − 1)` literal
(456 de ellos dieron mcd > 1). Resultado (185 s, 2 procesos) — `salida/literal_table.txt`: H(n) y k(n) hallados
para **7698** n (todos los que tienen H(n) ≤ 2048), idénticos a la tabla; para los otros **2302** queda
establecido H(n) > 2048, y en la tabla los 2302 son > 2048. El autor tenía la definición literal solo hasta n = 59.

**c) Publicado.** Formal Conjectures H(1..10) y H(36) = 1406: coinciden. OEIS, b-files descargados por mí
(SHA-256 iguales a los que fija `fetch_oeis.py`): {n ≤ 10^4 : H(n) = 3} = A263647 hasta 10^4 (4089 términos);
H(n) ≤ A260119(n) para 2 ≤ n ≤ 10^4 con igualdad exactamente cuando k(n) = 2 (5340). Aviso menor: A260119(1) = 1
en OEIS y K(1) = 2 en Formal Conjectures; no afecta (el control empieza en n = 2).

**Independencia real.** Al leer después `h820.py` vi que mi enumeración usa la misma parametrización (u, B, t)
del lema 4 (es la natural); cambian la localización de los divisores, las ventanas, los testigos y la prueba de
coprimalidad. La segunda del autor (por el producto k·l = m·P) y la literal mía sí son de otra forma. Para los
2302 n con H > 2048 la minimalidad descansa en los lemas 1–4 y en tres enumeraciones que dan el mismo recuento.

**De propina (un solo programa, el mío; no lo ha comprobado nadie más):** `salida/indep_10001_15120.txt`, todos
los n de 10 001 a 15 120 (216 s). Los récords en ese tramo son n = 10080, **12600** y 15120:
H(12600) = 197918597035608107691333660251746, k = 197914168346029143520639621084305 (ω = 31). Es decir, H(10080)
y H(15120) sí serían récords, y hay uno intermedio que el autor no tiene. {H = 3} en ese tramo coincide con
A263647 (2027 términos). No contradice nada de lo afirmado (el autor dice que no calculó los intermedios).

## 3. Lemas y enunciado

Revisados uno a uno; **no encuentro ningún fallo**.
- Lema 1: k ≥ 2 hace positivos los dos números; correcto. Lema 2: usa que P es libre de cuadrados; correcto.
- Lema 4: la biyección está bien (B = mcd(l, P) queda determinado porque mcd(u, P/B) = 1); la condición u·B² > P
  es redundante (se sigue de t ≥ 1 y k < l) pero no estorba. Borde A = 1 (B = P): k = t ≥ 2, bien tratado en los
  dos programas y en el comprobador. Borde P = 2 (n impar): el primer l es 3, correcto.
- Lema 4′: e = mcd(l, m) y l/e | P; correcto. Lema 5: correcto.
- Lema 6: los tres casos (k < m, k > m, k = m) están cubiertos; el caso k = m solo da mcd 1 con m = 2, n = 1,
  y ahí el par (2, 4) no es mínimo. Correcto.
- F(n) ≥ máx 𝒫(n) y H(n) ≥ n + 1 si n + 1 es primo: correcto.

Otras lecturas del enunciado:
- Con k ≥ 1 solo cambia H(1) (sería 2); la restricción k ≥ 2 de Formal Conjectures es la que da H(1) = 3.
- Existe otra función con el mismo nombre en una nota de Zenodo (Yi Yu, 10.5281/zenodo.24738381: «el menor h con
  mcd(2^n − 1, …, h^n − 1) = 1»), que su propio autor corrige en 10.5281/zenodo.24804879 (esa función es ≤ n + 1 y
  no es la de Erdős). La tabla es de la función de Formal Conjectures (un par coprimo); conviene que el texto no
  dé pie a confundirlas, y no lo da.

## 4. Código del autor (leído después de escribir el mío)

- `h820.py`: enumeración directa (P < 10^9) y por ventanas con encuentro en el medio; cotas enteras
  (⌊lo/a⌋ + 1 ≤ b ≤ ⌊hi/a⌋, B > isqrt(⌊P/u⌋) ⟺ u·B² > P) correctas; ventanas contiguas desde isqrt(P); el
  flotante solo fija el primer paso. El primer mcd = 1 en orden (l, k) da el menor l y el menor k. Sin errores.
- `second820.mjs`: `powmod` con números de doble precisión es exacto (q ≤ 200·27720 + 1 < 2^23, productos < 2^46);
  la criba cubre IMAX·NMAX; `gcdBig` aplica matrices de determinante ±1 (identidad inicial, cada paso cambia el
  signo), así que el resultado es el mcd aunque las estimaciones de cabeza fallen; deduplicación de pares
  repetidos por (b, e) correcta. Sin errores.
- `check820.py`: no confía en nada de la tabla (comprueba cada testigo con `pow`), y un H demasiado grande o
  demasiado pequeño, o un k equivocado, hacen fallar A o B. Seis tablas estropeadas por mí (k(12), H(120) + 1,
  un testigo de n = 6 quitado, otro par en n = 16, H(11) = 7, k(90)) son rechazadas las seis.
- `table820.py`: los recuentos salen bien; el desliz está solo en la frase del texto (punto 1).
- **Reproducción:** en la copia limpia, `h820.py 10000` (59 s con 3 procesos) + `table820.py` regeneran
  `H820.txt` **idéntico byte a byte** (mismo SHA-256), con 23 mcd exactos > 1 y 802 241 bits en n = 9660, como
  dice el texto.

## 5. Comprobador del autor en copia limpia

Copia en una carpeta temporal solo con sus programas y `results/`; `fetch_oeis.py` descargó los
dos b-files con el SHA esperado. `python check820.py results/H820.txt --second results/second820.txt --extra
results/H820_extra.txt --oeis oeis_dl` → **ALL CHECKS PASSED [269 s]**, salida en
`independent/salida/check820_copia_limpia.txt` (C, D, A, B con 79 990 pares y 5744, E, F con 4089 y 5340, H en
los cinco sueltos con 69, 378, 1848, 55 y 14 pares, G con 10 005 valores).

## 6. Novedad (por mi cuenta, 23-12-2026, 19:25–19:45)

- erdosproblemaday.com/problem/820 y /report/820 (dos peticiones, 200): abierto, sin envíos; informe SKIPPED.
- OEIS, 12 búsquedas por términos (prefijo de H, tramos interiores, récords, compañeros k, valores grandes): todas
  `null`. A263647 y A260119 existen (10 000 términos cada una); H(n) no está.
- `gh search repos` («erdos 820», «erdos_820», «erdos-820», «erdos820», «A263647»): Svyable/erdos-820,
  Svyable/explicit-formula-core, vibemathing/problem-um-ep-820… (plantilla sin cálculo). Nada nuevo.
- `gh search code` («Erdos820», «erdos_820»): además de lo que lista el autor aparecen
  daedalus/alphaproof-nexus (enunciado, 622 bytes) y Atlas-did/lehmer-phi-lean (nota sobre la variante
  erdos_lower); miradas las dos, sin valores de H. Por valores (1406 8463 13505; 8463 13505 14497; 83485772237;
  3108062086262364595; 5542740624129370153604711543; 820178472870604146058137730585; el prefijo hasta 65): nada.
- mnn31/erdos-notes results/0820: leídos WRITEUP y `checks/fermat.py`: fuerza bruta n ≤ 36, solo cita H(36) = 1406.
- Zenodo (API, 7 consultas): las siete notas de Yi Yu y la de Nájera Ramírez, las mismas que cita el autor;
  miré los archivos adjuntos (pdf y tex de 8–15 kB; el zip de Nájera es de {n : H(n) = 3}): por tamaño y resumen
  ninguna contiene una tabla de H(n). No leí los PDF.
- arXiv (API, esta vez respondió 200; 10 búsquedas y una consulta por identificador): Ailon–Rudnick, Fan–Pollack 2510.14167 y Nguyen-Dang
  2606.07959 (sucesión mcd(a^n − 1, b^n − 1)); ninguna tabla de H(n).

Conclusión: no encuentro publicada la tabla de H(n) más allá de n ≤ 10 y de la fuerza bruta hasta 36.

## 7. Cambios pedidos

1. **Corregir la frase de los 79 990** en WRITEUP §4, RESULTADO.md y SUBMISSION.md. Propuesta:
   «H(n) = F(n) for 5744 values of n. Over all n, 79 990 candidate pairs below (k(n), H(n)) had to be excluded:
   74 893 with l < H(n) (all at the 4256 values of n with H(n) > F(n)) and 5097 with l = H(n), k < k(n).»
2. WRITEUP §6 dice «eight searches» en OEIS; CLAIM.md documenta 14 (8 + 6). Unificar.
3. Opcional: añadir al apartado de comprobación esta revisión (tercer programa, coprimalidad ciclotómica, mismos
   valores y recuentos; definición literal sin lemas para los 7698 n con H(n) ≤ 2048 y H(n) > 2048 en los demás).
4. Opcional: si se quiere hablar de récords por encima de 10 000, calcular con `h820.py` y `second820.mjs` el
   tramo 10 001–15 120; mi programa da récords en 10080, 12600 y 15120 (el de 12600 no está entre los sueltos).
   Mientras no se haga, dejar el texto como está («single values»).

## 8. Lo que no he comprobado

- No leí los PDF de Zenodo ni el manuscrito de Price; tampoco erdosproblems.com (regla).
- Sin Lean. Para los n con H(n) > 2048 la minimalidad depende de los lemas 1–4 (revisados a mano) y de la
  enumeración, que coincide en tres programas pero comparte la idea matemática.
- El tramo 10 001–15 120 es de un solo programa.
- Tiempo de cálculo propio: unos 13 minutos de reloj (tabla 80 s, sueltos 220 s, literal 185 s, tramo extra
  216 s), siempre con 3 hilos o menos y a prioridad baja.

## Nota tras la revisión (23-12-2026)

Escrita por el agente que cerró la carpeta, no por el revisor. Ninguna cifra de la tabla ha cambiado y no se ha
añadido ningún resultado; lo único calculado al cerrar es la comparación con datos de terceros del último párrafo
y una ejecución más del comprobador en copia limpia (ALL CHECKS PASSED, 354 s).

- Cambio 1 (frase de los 79 990): corregida con el texto propuesto en WRITEUP §4, RESULTADO.md y SUBMISSION.md
  (74 893 con l < H(n), todos en los 4256 n con H(n) > F(n), y 5097 con l = H(n) y k < k(n)).
- Cambio 2 (búsquedas en OEIS): WRITEUP §6 dice ahora «fourteen searches» (8 + 6, como CLAIM.md) y añade las doce
  del revisor.
- Cambio 3 (mencionar esta revisión): añadido como punto 7 de WRITEUP §5, en la tabla de comprobación de
  RESULTADO.md y en el texto de SUBMISSION.md: qué recalculó `indep820.py` (H, k y pares excluidos en los 10 000 n
  y en los 5 sueltos; cifras estadísticas), qué hizo `literal820.py` (7698 n con H(n) <= 2048 iguales; H(n) > 2048
  en los otros 2302), la reproducción byte a byte de `H820.txt`, las seis tablas estropeadas, y qué quedó sin
  comprobar (los 2302 n dependen de los lemas 1–4 y de enumeraciones con la misma parametrización en dos de los
  tres programas; sin Lean; tramo 10 001–15 120 de un solo programa).
- Cambio 4 (récords por encima de 10 000): **no hecho**, porque exige calcular el tramo 10 001–15 120 con
  `h820.py` y `second820.mjs`. El texto sigue diciendo «single values» y ahora avisa de que los cinco sueltos no
  son la lista de récords (récord en n = 12600 según el tramo del revisor, que no forma parte del resultado).
- Aviso de §2c (A260119(1) = 1 frente a K(1) = 2): añadido como paréntesis en WRITEUP §5, punto 5.
- Aviso de §3 (otra función llamada H en una nota de Zenodo): añadido en WRITEUP §6, atribuido a esta revisión.
- Duraciones: el WRITEUP daba 160 s para la tabla y 356 s en total; el revisor midió 180 s y 269 s. Ahora se dan
  los intervalos de las tres ejecuciones (160–259 s la tabla, 269–356 s todo) en WRITEUP §5 y §7 y en
  RESULTADO.md, y la salida pegada en WRITEUP §5 es la de la copia limpia del cierre (354 s, con el equipo
  ocupado en otros cálculos).
- RESULTADO.md: quitada la línea «Falta la revisión adversarial» y puesto qué cubre y qué no cubre la revisión.
- Límites: WRITEUP §6 dice ahora que el tercer programa es de otro agente de IA (no de una persona) y que
  comparte con `h820.py` la parametrización del lema 4.
- Saneado: en §5 de este archivo la ruta de la copia limpia se ha sustituido por «una carpeta temporal». Es el
  único cambio hecho en el texto del revisor.

**Novedad encontrada después de la revisión (afecta a §6 y a su conclusión).** En la pasada final de novedad se
leyó `przchojecki/agentic-erdos` (`notes/ep820.md`, `data/ep820.json`, generado el 1-3-2026, commit cafb5b9b), que
ni el autor ni el revisor habían encontrado: búsqueda directa de H(n) para n <= 160 con l <= 260, ampliada a
l <= 700. Da H(n) y el menor k en 144 valores de n <= 160 (su nota cita H(48) = 455, H(66) = 469, H(80) = 510) y
deja 16 sin determinar (36, 60, 72, 84, 90, 96, 108, 112, 120, 126, 132, 138, 140, 144, 150, 156). Comparado una
vez a mano con `results/H820.txt`: los 144 coinciden en H y en k, y en los 16 la tabla da H(n) entre 973 y 61 061.
Por tanto la frase de §6 «no encuentro publicada la tabla de H(n) más allá de n <= 10 y de la fuerza bruta hasta
36» ya no vale tal cual: lo publicado llega a 145 valores de n <= 160. WRITEUP §1, §5 (punto 8) y §6, RESULTADO.md
y SUBMISSION.md lo citan y reducen lo que se declara nuevo a los 9855 valores restantes (161 <= n <= 10 000 y
quince n <= 160) y a los certificados. El mismo archivo ajeno trae el comentario del foro (van Doorn) con la cota
inferior exp(n^(c/log log n)) por Adleman–Pomerance–Rumely, citado ahora en WRITEUP §6.
