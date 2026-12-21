# Erdős #9 — revisión independiente (21-12-2026)

Revisor: sesión de teoría de números, en papel de revisor independiente. Material: `WRITEUP.md`, `SUBMISSION.md`,
`RESULTADO.md`, `p9.c` (leído entero), `results/c_0..c_299.txt`, `members_ge1.txt`, `members_ge0.txt`,
`b156695.txt`, `windows_checked.txt`. **No he abierto `check9.py` ni `brute9.py`**: mi código
(`revision_independiente_9.py`) está escrito sin verlos. No he modificado ningún archivo de la sesión autora.

## Veredicto

**Correcto, con dos erratas de presentación** (objeciones 1 y 2). No he encontrado ningún error en la lista ni en
el programa. La pertenencia de los 508 números queda probada con certificados de factores; la completitud por
encima de 10¹² sigue sin certificado, pero la apoyan ahora tres controles nuevos e independientes (recuento de
primos exacto hasta 3·10¹², recuento en seis tramos sueltos y ventanas sin criba).

## Objeciones

1. **[Media — presentación de lo conocido] La conjetura del 255 ya está refutada y no se dice.**
   `WRITEUP.md:12` y `:84-85` y `SUBMISSION.md` presentan «todo elemento > 5 es múltiplo de 255» como extensión
   de la observación de OEIS. Existe un contraejemplo público: **275984581255575** (15 cifras, ≡ 15 mod 255),
   con prueba en Lean aceptada en el registro Left to Solve (`lefttosolve2/open-math-agents`,
   `proofs/oeis-a156695.lean`, que lo llama «the published counterexample»; ficha `oeis-a156695` del
   17-12-2026). Lo he comprobado con mi código: no es múltiplo de 3 ni de 17 y no es representable. La frase
   del texto es cierta en su rango, pero hay que añadir que la conjetura es falsa y que el menor elemento no
   múltiplo de 255 está en (3·10¹², 2,76·10¹⁴]. Sin esa cita el lector entiende que el cálculo apoya una
   conjetura abierta.
2. **[Menor] Trabajo relacionado sin citar:** Yi Yu, Zenodo 10.5281/zenodo.24739275 (02-12-2026), muchas
   excepciones en intervalos cortos, convención de exponentes ≥ 0. No da listas ni tablas; no afecta a la
   novedad de este cálculo. `RESULTADO.md` reconoce que no se buscó en arXiv: mi búsqueda allí («two powers of
   two» + prime) no da nada nuevo aparte de Ding–Sun–Zhao, ya citado.
3. **[Menor] Comentario erróneo en `p9.c:9`**: «a proof below 3.3e24»; la cota correcta para las 12 primeras
   bases es 3,18·10²³ (el texto lo dice bien). Sin efecto: todos los argumentos caben en 64 bits.
4. **[Menor] `p9.c:56`** es código muerto (ya lo cubre el relleno de `hi`); y la condición `p*p>=top` de la
   línea 81 usa un `top` que en el último segmento puede pasar de HI en hasta 2²⁶, mientras que los primos de
   la criba solo llegan a √HI + 2. No hay fallo: los bits por encima de `hi` no se leen (los desplazamientos
   solo traen bits de índices menores y el recorrido acaba en `i1`). Convendría un comentario.
5. **[Menor] Las 35 ventanas de `windows_checked.txt` son de 6000 números**; 23 están centradas en miembros ya
   encontrados. Sirven para la pertenencia, muy poco para la completitud. El texto lo llama «spot check», lo
   cual es honrado; mis controles de abajo son más fuertes y se pueden citar.

## Novedad

- OEIS A156695 consultado hoy: b-file de Resta con 233 términos (< 10¹²), sin ampliación; ningún comentario da
  términos mayores salvo construcciones sueltas.
- Página del problema en erdosproblemaday: solo el informe propio del 26-07-2026; ningún envío de terceros.
- GitHub (repositorios «erdos 9», «erdos-9», «erdos9», «A156695»; código «A156695»): ninguna tabla más allá
  de 10¹² ni lista para exponentes ≥ 0. Lo único relevante es el contraejemplo de la objeción 1.
- Zenodo y arXiv: lo dicho en la objeción 2.
- Conclusión: los 275 términos de (10¹², 3·10¹²) y la lista con exponentes ≥ 0 son, hasta donde he podido
  ver, nuevos. No he usado erdosproblems.com.

## Qué he comprobado

**(1) Pertenencia de los 508 números, sin Miller–Rabin.** Para cada n de `members_ge1.txt` y cada par
a ≥ b ≥ 1 con 2^a + 2^b < n he buscado un divisor propio de n − 2^a − 2^b por división entre los primos de una
criba propia hasta 1,74·10⁶ (> √(3·10¹²)): **390 239 restas distintas mayores que 1, las 390 239 con factor
propio; ninguna es prima**. Cubre los 508, no una muestra. La lista está ordenada, sin repetidos y es idéntica
a la unión de las líneas `MEMBER` de los 300 tramos.

**(1b) Las dos convenciones.** El argumento de `WRITEUP.md:29-34` es correcto (n impar y un exponente nulo
obligan a p = 2, o a n − 2 primo si los dos son nulos). Derivando A por la definicion, con mi primalidad,
obtengo 450 números, idénticos a `members_ge0.txt`; los 58 que salen tienen todos n − 2 primo. Recuentos de la
tabla (5/21/45/233/391/508 y 2/17/39/206/343/450) reproducidos; 1117175145 = 255·4381079; el mayor es
2995418271855; 505 de 505 mayores que 5 son múltiplos de 255 y 415 de 257.

**(2) Completitud.**
- *Lectura de `p9.c`.* La criba segmentada es correcta (primer múltiplo impar ≥ p², paso p en índices, ventana
  desde lo − 2²¹ + 1, que es exactamente lo que necesitan los dos desplazamientos de hasta 2²⁰); los rellenos de
  `shift_up` son conservadores (0 para C, 1 para S: solo pueden añadir supervivientes); un error que perdiera
  miembros exigiría un bit de P puesto en un compuesto. `is_member` aplica la definición exacta.
  **Defecto latente:** solo se alcanza si un segmento empieza exactamente en 2²¹, es decir, LO + j·2²⁶ = 2²¹,
  lo que obliga a LO = 2²¹. Con LO múltiplo de 10¹⁰ no ocurre nunca. Confirmado.
- *Cobertura.* 300 archivos, ids 0..299, cada uno con una única línea `DONE i·10¹⁰ (i+1)·10¹⁰` al final y sus
  `MEMBER` dentro del tramo; sin huecos ni solapes.
- *Recuento de primos con código propio* (método de Lucy_Hedgehog, sin relación con su criba):
  π(10¹⁰) = 455052511, π(10¹²) = 37607912018 y **π(3·10¹²) = 108340298703**, es decir, 108 340 298 702 primos
  impares: **exactamente la suma de los 300 tramos**, que el texto daba como «recorded, not checked». Además,
  en seis tramos al azar por encima de 10¹² (i = 135, 147, 168, 195, 218, 256) π((i+1)·10¹⁰) − π(i·10¹⁰)
  coincide con el `primes=` del tramo (357971593, 356878328, 355214708, 353349502, 351952359, 349977066), y
  el acumulado hasta 1,35·10¹² también. Esto fija que el conjunto de primos de la criba es el correcto, que es
  de lo que depende no perder miembros.
- *Ventanas sin criba* (cada impar decidido directamente: descarte por 3, 5, 7, 11, 13, Fermat en base 2 y
  Miller–Rabin determinista de 7 bases solo para confirmar el primo hallado):
  - **24 ventanas, 4 000 000 de impares en total, 0 miembros, y la lista tampoco tiene ninguno en ellas**:
    16 ventanas al azar de 4·10⁵ en (10¹², 3·10¹²), 4 de 2·10⁵ a caballo de fronteras de tramo (k·10¹⁰) y 4 a
    caballo de fronteras de segmento (k·10¹⁰ + j·2²⁶), que es donde fallaría un error de ventana o de relleno.
  - Cuatro tramos al azar de longitud 3·10⁹ restringidos a múltiplos de 255 (5 882 353 candidatos cada uno;
    empiezan en 1511386429731, 2234573873839, 2490554995188 y 2499247562516): **0 miembros en los cuatro, como
    en la lista**. (Restricción justificada solo empíricamente: todos los miembros hallados son múltiplos
    de 255.)
- *Controles de mi propio método:* [0, 3·10⁵) da {1, 3, 5}; [6·10⁶, 7·10⁶) da {6495105}; una ventana de
  2·10⁵ alrededor de 993678959415 da solo ese número.
- Por debajo de 10¹² la completitud queda además fijada por OEIS (punto 3), y el código no distingue rangos.

**(3) OEIS.** He bajado hoy el b-file de oeis.org: 233 términos, idéntico al `b156695.txt` de la carpeta, e
idéntico a los 233 primeros números de `members_ge1.txt` (el último, 993678959415).

## Lo que no he hecho

- No he compilado ni ejecutado `p9.c` (no hay compilador de C en este equipo), así que no he repetido ningún
  tramo ni el recuento de supervivientes.
- La completitud en (10¹², 3·10¹²) no queda certificada número a número: mis ventanas cubren una fracción
  ínfima. Lo que sostiene la lista es la corrección del programa, la igualdad exacta de los recuentos de
  primos y la coincidencia con OEIS en los 100 primeros tramos.

## Adenda: ampliación a n < 10¹³ (`members13_ge1.txt`, `members13_ge0.txt`, `results13/`, `SUBMISSION-1e13.md`)

**Veredicto: correcto.** Sin objeciones nuevas; `p9.c` no ha cambiado desde el commit del primer envío y el
contraejemplo a la conjetura del 255 ya figura en `SUBMISSION-1e13.md`. Mi verificador es el mismo, con la
criba propia ampliada a 3,2·10⁶ (> √10¹³); la primalidad determinista de 7 bases que uso vale hasta 3,4·10¹⁴.

1. **Pertenencia, los 1252 (incluidos los 744 nuevos).** 1 055 345 restas n − 2^a − 2^b distintas mayores que 1,
   **todas con divisor propio hallado por división; ninguna es prima.** La lista con exponentes ≥ 0 derivada por
   la definición tiene 1116 números y es idéntica a `members13_ge0.txt` (666 nuevos). Los 508 y 450 primeros
   coinciden con las listas ya enviadas. Recuentos de la tabla reproducidos (771/680 en 5·10¹², 1252/1116 en
   10¹³); mayor elemento 9997099291995; 1249 de 1249 mayores que 5 son múltiplos de 255 y 1062 de 257.
2. **Cobertura y primos.** 1000 archivos, ids 0..999, cada uno con su única línea `DONE i·10¹⁰ (i+1)·10¹⁰` al
   final y sus `MEMBER` dentro del tramo; la unión de `MEMBER` es exactamente `members13_ge1.txt`; los 300
   primeros archivos coinciden con los de `results/`. La suma de `primes=` es **346 065 536 838**, y mi recuento
   propio (Lucy_Hedgehog, sin relación con su criba) da **π(10¹³) = 346 065 536 839**, igual al valor publicado.
   Tramos sueltos al azar, con mi recuento: i = 490 (342216774), 565 (340567712), 597 (339923407) y 967 (334447261) coinciden
   con el `primes=` del tramo.
3. **Ventanas sin criba en (3·10¹², 10¹³):** 24 ventanas, 4 200 000 impares (18 al azar de 4·10⁵, 3 a caballo
   de fronteras de tramo y 3 de fronteras de segmento): **0 miembros, y la lista tampoco tiene ninguno en
   ellas.**

Límites, como antes: no he compilado ni ejecutado `p9.c`, y la completitud no queda certificada número a
número; descansa en el programa, en la igualdad exacta de los recuentos de primos y en las ventanas.
