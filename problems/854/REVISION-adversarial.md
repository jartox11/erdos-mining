# Erdős #854 — revisión adversarial

Fecha: 22-12-2026. Revisor: agente independiente (no escribió la nota ni el comprobador).

Versiones revisadas (sha256, primeros 12 caracteres). `WRITEUP.md` cambió en disco durante la revisión (22:11:58);
los números de línea de abajo son de la versión final indicada aquí.

| archivo | sha256 |
|---|---|
| `WRITEUP.md` | `cf2930673af4` |
| `verify_854.py` | `dca74e309754` |
| `find_covers.py` | `22cf869c9bf6` |
| `certs/covers_r1_1000.txt` | `1508896e5f63` |

## 1. Veredicto

**ACEPTAR CON CAMBIOS.** No he encontrado ningún error matemático que invalide el Teorema 1, el Teorema 2 ni los
Corolarios 3 y 4, y todo lo que se puede recalcular lo he recalculado con código propio y coincide. Los cambios
obligatorios son de texto: una cifra falsa en §5(b), una fuente mal citada para k = 13, una atribución que falta
y dos justificaciones mal acotadas en §5(c).

## 2. Errores que invalidan algo

Ninguno en los enunciados ni en las demostraciones.

Hay una afirmación de hecho falsa en el texto (no afecta a la prueba):

- **§5(b), línea 136:** «the largest shift needed is 8». Es falso. El propio comprobador imprime
  `largest |c - floor(r/2)| used: 4`, y mi recálculo independiente da lo mismo. El 8 es el ancho de la ventana de
  búsqueda (`SHIFT = 8`), no el desplazamiento usado.
  **Arreglo:** «c = ⌊r/2⌋ works for all but 2223 of the 1 998 999 values of r; the largest shift used is 4».
  Reparto que he medido (primer centro que funciona, en el orden h, h+1, h−1, …):
  0 → 1 996 776; 1 → 2151; 2 → 55; 3 → 6; 4 → 11.

## 3. Lagunas o imprecisiones que hay que corregir

### Obligatorias

1. **§1 líneas 26-27, §2 línea 64 y §7 línea 219 — fuente de F(13).** La nota dice que la igualdad en
   k = 10, 11, 13 sale de «the published values of A389839», y tres párrafos después que A389839 llega «to k = 12».
   He abierto la OEIS: A389839 tiene 11 términos, n = 2..12 (6, 8, 12, 16, 20, 28, 32, 42, 48, 60, 68). El valor de
   k = 13 no está ahí.
   **Arreglo:** citar la Tabla 1 de Ziller (N_min(10) = 46, N_min(11) = 58, N_min(13) = 74; F = N_min + 2), o mejor
   quitar el «not rechecked here»: una búsqueda exhaustiva de cubrimientos da F(9..13) = 42, 48, 60, 68, 76 en 23 s
   (la he hecho, ver §4.H). Bastaría alargar la parte 1 del comprobador con la búsqueda de cubrimientos hasta k = 13.

2. **§2 líneas 54-56 y 73-74 — atribución a la nota de GPT 5.6 Sol.** He leído el PDF
   (`DottedCalculator/ai-math`, `Erdos_854_GPT_5.6_Sol.pdf`, 19-08-2026). Dos piezas de esta nota ya están allí:
   - su Proposición 2.1 es el Lema 1 de aquí **incluido el argumento de que el hueco cae dentro de [1, P_k − 1]**
     (Ziller sólo trata la lista periódica infinita y k ≥ 2);
   - su Proposición 4.1 es el segundo paso del Teorema 1: dar a cada posición sin cubrir un primo grande distinto.
     El resumen de esa nota lo llama «a deterministic completion using distinct primes in (h, p_k]».

   Por tanto «Theorem 1 itself: a two-line deterministic construction replacing the probabilistic and sieve
   arguments» vende de más. Lo nuevo es más estrecho y hay que decirlo así: (i) la primera fase determinista
   b_p ≡ c en lugar del cubrimiento aleatorio, y (ii) usar los primos de (r/2, p_k] (cada posición excluye a lo
   sumo dos) en vez de los de (r, p_k], que es lo que permite llegar a r = p_{k−1}.
   **Arreglo:** en el encabezado del Lema 1 poner «(essentially Ziller, Corollary 3.2; the finite-list form is
   Proposition 2.1 of the GPT 5.6 Sol note)», y en «New here» reescribir el segundo punto con (i) y (ii) y citar
   la Proposición 4.1 como origen del paso de completado.

3. **§5(c), líneas 182-183 — rango de la monotonía.** «ψ(x)/x^{0.1961} is increasing for x ≥ e^{3.3}» se
   justifica con ψ′/ψ = N′/N − … y N′/N ≥ (1/x)(1 − 1/log x). Esa cota usa 0 < N(x) ≤ 3x/(5 log x), y N(x) < 0
   hasta x ≈ 829 (N(e^{3.3}) ≈ −69). La conclusión sólo se usa para x ≥ 5·10⁸, donde es correcta.
   **Arreglo:** «is increasing for x ≥ 5·10⁸ (there N(x) > 0 and 1/log x ≤ 0.3039)».

4. **§5(c), línea 159 — el signo «=» del truco de Rankin.** `|T| ≤ 2·Σ_N (m/N)^{1/2} = 2·√m·E·∏…` sólo es una
   igualdad si la suma recorre **todos** los N = 2^a·b con b compuesto de primos de 𝔅, no sólo los N ≤ m. Tal como
   está escrito (acaba de decir 1 ≤ N ≤ m) el lector entiende la suma finita y el «=» es falso.
   **Arreglo:** `|T| ≤ 2·Σ_{N ≤ m} 1 ≤ 2·Σ_{all N} (m/N)^{1/2} = 2·√m·E·∏…`.

5. **§5(b), línea 136 — «The smallest value of σ − |T| − 2 is 0 (at r = 1003)».** Es la holgura en el primer centro
   que funciona, no el mínimo sobre r de la mejor holgura. Hay 15 valores de r con holgura 0 en ese centro.
   **Arreglo:** «at the first centre that works, the smallest slack σ − |T| − 2 is 0 (first at r = 1003, c = 501)».

### Recomendadas

6. **Línea 4:** «it answers a question left open in Ziller's paper». Ziller no plantea una pregunta; escribe una
   conjetura de pasada («Perhaps these are the only exceptions…»). Mejor «confirms a guess stated in Ziller's paper».
7. **Línea 52:** «He conjectures the stronger F(k) > H(k − 1)». El propio Ziller dice que su conjetura es más
   fuerte que la de de Polignac sólo «except for small prime numbers» (2p_{k−1} < h(k−1) para k > 18 con los valores
   conocidos). Añadir «(stronger for k > 18 on the known values of H)».
8. **§2:** falta decir que Ziller (Proposición 1.6) ya prueba 2p_{k−1} ∈ G_k y H(k) ≥ 2p_{k−1}. El extremo
   r = p_{k−1} del Teorema 2 no es nuevo.
9. **Línea 76:** «Theorem 1 gives all even numbers up to (4 − o(1))·p_k» no se demuestra en la nota. Es plausible
   (mismo argumento que (c) con primos en (r/2, p_k]), pero o se añade una línea de prueba o se escribe
   «(not proved here)».
10. **Título y línea 1:** falta «k ≥ 3» (para k = 2 la lista finita es {1, 5} y 2 ∉ G_2).
11. **Líneas 121-122:** «possible since p ≥ 3 has at least three residues, or p | r and then only one is excluded».
    El «or» confunde. Basta «at most two residues are excluded and p ≥ 3».
12. **Línea 140-142:** conviene decir que [h − 74, h] tiene 75 enteros; es lo que hace que 74 baste.
13. **`verify_854.py`, parte 3b:** la lista `sample` incluye 1999993 y 1999999, que el filtro
    `r < RTOP - 15` descarta siempre, y `constructive_check` devuelve `False` en silencio si p_k cae fuera de la
    criba. El número de casos (44) sólo se imprime. **Arreglo:** cribar hasta `R0 + 200`, quitar el filtro y poner
    `assert done == len(set(sample))`.
14. **`verify_854.py`, parte 3a:** no imprime cuántos r usan c = ⌊r/2⌋, así que «works for most r» no lo respalda la
    salida. Añadir el histograma de desplazamientos al log.
15. **§6:** el comprobador no comprueba la desigualdad de Rosser–Schoenfeld (la nota lo dice en §7) ni la
    monotonía de ψ salvo en una rejilla. Un test numérico de R–S hasta 10⁶ cuesta medio segundo (ver §4.G) y daría
    al revisor una comprobación de cordura de la cita.

## 4. Qué comprobé de forma independiente

Código propio en una carpeta temporal local, no publicada (`review_854.py`,
`edge_854.py`). No importa ni copia el del autor. Todo en un solo hilo y a prioridad baja.

### Lectura de las demostraciones

- **Lema 1.** Correcto en los dos sentidos. El paso x + 2r ≤ P_k − 1 es correcto: si no, P_k − 1 y P_k + 1 obligan a
  x = P_k − 1 y r = 1. El hueco 2 con x = P_k/2 − 4 es correcto (k = 3 da 11, 13).
- **Lema 2.** Correcto.
- **Teorema 1.** m ≥ (r − 2)/2 con m entero da q ≥ m + 1 ≥ r/2 en las dos paridades; el único múltiplo de q en
  [1, r − 1] es q, así que cada t excluye a lo sumo q = t y q = r − t. La cuenta σ − (i − 1) − 2 ≥ 1 es correcta
  con σ ≥ s + 2. A mano: r = 2 (c = 1, T = {1}, hace falta k ≥ 4), r = 3 (k ≥ 5), r = 4 (k ≥ 6); en ningún caso la
  hipótesis se cumple con la conclusión falsa.
- **Descripción de T** (líneas 40-42): correcta cuando p_k > m.
- **Teorema 2 (c).** Rangos correctos: c ∈ [h − 74, h] ⇒ 1 ≤ c ≤ r/2 ⇒ m = r − 1 − c ≤ ⌈r/2⌉ − 1 + 74 ≤ x + 74;
  π(⌈r/2⌉ − 1) = π(x) en las dos paridades; σ = k − π(m) > 3x/(5 log x) − 72; 𝔅 ⊂ primos ≥ 17 y su producto
  divide a c(r − c) ≤ r²/4; D_j acota el producto porque (1 − p^{−1/2})^{−1} decrece. La derivada de ψ está bien
  para x > e². El caso r ≥ 10⁹ es correcto con la salvedad del punto 3 de arriba.
- **Corolarios 3 y 4.** Correctos (p_5 = 11 ⇒ k ≥ 6; p_7 = 17 ⇒ k ≥ 8; Bertrand).

### Ejecuciones

| orden | resultado |
|---|---|
| `python verify_854.py --quick` | `ALL CHECKS PASSED`, 10 s |
| `python verify_854.py` | `ALL CHECKS PASSED`, 137 s; parte 3a: desplazamiento máximo 4, holgura mínima 0 en r = 1003; parte 3b: 44 casos |
| `python review_854.py A 9` | **Fuerza bruta sobre los enteros**, k = 3..9 (hasta P_9 = 223 092 870). F = 8, 12, 16, 20, 28, 32, 42; \|G_k\| = 3, 5, 7, 10, 13, 16, 20. De los 75 pares (r, k) con r ≤ p_{k−1}, fallan exactamente (10, 6) y (16, 8). Cubre r ≤ 19 sin usar el Lema 1 |
| `python review_854.py B certs\covers_r1_1000.txt` | Analizador propio: las 1000 líneas son válidas (cubrimiento con máscaras de bits; x por CRT; 1 ≤ x, x + 2r ≤ P_k − 1; todos los mcd). k = k(r) salvo (10, 7) y (16, 9). P_k llega a 422 cifras |
| `python review_854.py C` | r = 1001..3000: construyo el cubrimiento con el Teorema 1 marcando posiciones y lo verifico con el entero x real. 0 fallos; desplazamiento máximo 4; holgura mínima 0 en r = 1003, c = 501 |
| `python review_854.py D` | 300 valores aleatorios de r en (1000, 300000), semilla 20261222. 𝒢, T y σ desde la definición, para los 17 centros. **Ningún r sin centro válido.** Primer centro: desplazamiento 0 en 298 casos, 1 en 2. Cubrimiento construido y verificado en cada centro válido. \|T\| por marcado coincide con el recuento de números lisos en los 5100 pares (r, c) |
| `python review_854.py I` | Recálculo completo de 1000 < r < 2·10⁶ con mi propio recuento: 0 fallos, 325 s. Histograma arriba (§2) |
| `python review_854.py E` | **Constante 74**, por otro método (fuerza bruta de todos los pares de clases con máscaras, 630 × 4290 combinaciones): ventana de 74 cubrible (1 solución), de 75 y 76 no. Además, sólo con las clases 0 y r: la racha más larga sobre los 15015 valores de r mod 15015 es 74 (r ≡ 344). La constante es exacta incluso para el uso concreto de la prueba |
| `python review_854.py F` | Umbrales con enteros: Q_9, Q_10, Q_11 ≤ r²/4 desde r = 9 050 050, 65 885 357, 506 075 029. Filas: ψ = 43.3538, 83.2477, 198.9289, 493.2646 frente a 37.0248, 43.3478, 50.2501, 57.7713. En 10⁹: θ = 0.196087, ψ = 669.808, cota 346.888, cociente 1.9309. ψ creciente en rejilla (e², 10¹²) |
| `python review_854.py G` | Rosser–Schoenfeld en (20.5, 10⁶], evaluando los límites por la izquierda en cada punto de salto: 0 violaciones, margen mínimo 0.534 (x → 23.5⁻). Falla en x = 20.49 (4 < 4.071): el umbral 20.5 está citado con exactitud |
| `python review_854.py H` | Búsqueda exhaustiva de cubrimientos: F(3..13) = 8, 12, 16, 20, 28, 32, 42, 48, 60, 68, 76. Igualdad F = 2p_{k−1} + 2 en k = 3, 4, 5, 7, 10, 11, 13, como dice la nota |
| `python edge_854.py` | Teorema 1 en la caja r ≤ 60, k ≤ 25, todo c (40 710 ternas): la hipótesis se cumple en 4524; en todas hay cubrimiento (búsqueda exhaustiva para r ≤ 34) y la construcción de la prueba funciona con la cuenta de candidatos que afirma |

### Cita de Rosser–Schoenfeld

La búsqueda web devuelve el PDF de Project Euclid (Illinois J. Math. 6 (1962), 64-94) con el Corolario 3:
cota inferior 3x/(5 log x) para x ≥ 20½ y superior 7x/(5 log x) para x > 1. Coincide con lo citado y con mi test
numérico. El texto del escaneo es OCR; no he leído una copia limpia.

### Novedad

- **Ziller, arXiv:2007.01808** (leído entero): Corolario 3.2, Proposición 2.7 y Corolario 2.8 están citados bien.
  La frase «Perhaps these are the only exceptions» es literal. La tabla llega a k = 44 y cumple N_min(k) ≥ 2p_{k−1}
  salvo en k = 6, 8. No demuestra nada para todo k más allá de N_min(k) ≥ 2k.
- **GPT 5.6 Sol** (leído entero): Teorema 1.1 sólo para k suficientemente grande, c sin explicitar. No menciona
  2p_{k−1} ni las excepciones. Ver punto 2 de §3 sobre lo que sí comparte con esta nota.
- **Zenodo 24767144** (página del registro): «for all sufficiently large k», a nivel k + ⌈M_k^0.811⌉. Sin umbral.

Ninguna de las tres da el enunciado para todo k con excepciones explícitas. La afirmación de novedad del
Corolario 3 se sostiene frente a estas fuentes.

## 5. Qué no pude comprobar

- La numeración exacta «Corollary 3 of Theorem 2» en una copia limpia de Rosser–Schoenfeld.
- El informe de erdosproblemaday.com (cota e^γ k log log k, valores hasta k = 13), el archivo Lean de
  lefttosolve2/open-math-agents, el repositorio 1337isnot1337/solved-conjectures, la PR hasta k = 16 y el Zenodo
  21897424. Tampoco las fechas de la pestaña de reclamaciones. Sólo sé de ellos lo que dice la nota.
- Que no exista otra fuente con el mismo resultado: no hice búsqueda de novedad propia más allá de las tres
  fuentes pedidas y la OEIS.
- `find_covers.py`: leído, no ejecutado. El comprobador no lo usa.
- Los archivos `SUBMISSION.md`, `RESULTADO.md` y `results/`, que aparecieron durante la revisión, no están
  revisados.
- La aritmética de la parte 4 es de coma flotante, tanto en el comprobador como en mi recálculo. El margen
  mínimo es 17 %.

## Respuesta del autor (22-12-2026)

Aplicados los seis cambios obligatorios y los recomendados: desplazamiento máximo 4 (no 8) y holgura precisada; igualdad en k = 10, 11, 13 atribuida a la Tabla 1 de Ziller; atribución a la nota de GPT 5.6 Sol (Prop. 2.1 y 4.1) reconocida en §2 y en SUBMISSION; rango de monotonía x ≥ 5·10⁸; desigualdad de Rankin escrita con ≤; título con k ≥ 3; «(4 − o(1))·p_k» marcado como no demostrado. En `verify_854.py`: histograma de desplazamientos, `assert` del tamaño de la muestra (46, sin saltos silenciosos) y prueba numérica de Rosser–Schoenfeld hasta 10⁶. Comprobador completo repetido en copia limpia tras los cambios: `ALL CHECKS PASSED` (115 s; salida en `results/verify_854_output.txt`). Sin objeciones abiertas.
