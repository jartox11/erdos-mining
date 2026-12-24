# #417: resultado (24-12-2026)

**Parcial computacional.** No decide si existe lim V(x)/V'(x).

- Valores exactos nuevos de V'(x) = #{φ(m) : m ≤ x}: V'(10^9) = 127.008.756, V'(10^10) = 1.190.430.236,
  V'(10^11) = 11.230.263.028 (lo publicado llegaba a 10^8), y V' en los 270 puntos de la rejilla por encima de 10^8.
- Extremos exactos de V/V' sobre todos los enteros de cada década hasta 10^11. En [10^10, 10^11] el cociente
  está entre 1,101432 y 1,101736; sube despacio de década en década (1,1000 en 10^7, 1,1017 en 10^11).
- Menores preimágenes M(v) de los 12.372.781.988 totientes ≤ 10^11: N_1 y N_2 en 10^9, 10^10 y 10^11
  (N_2(10^11) = 1194), y lista completa de los 99.619 totientes con M(v) > 2v (nuevos como lista los 99.486 que
  hay por encima de 10^8). El récord de M(v)/v, 2,0434471 en v = 387383296, coincide con OEIS A393265, que ya lo
  daba hasta 1,2·10^11: es confirmación, no novedad.
- Reparto por clase del totiente (2 mod 4, 4 mod 8, 0 mod 8) y distribución de M(v)/v.
- Método: lema de captura del informe del propio sitio (φ(n) ≤ X ⇒ n ≤ X·R(X); para 10^11, n ≤ 654.226.970.908) y criba segmentada de φ con
  confirmación determinista. `sieve417.c`, 4040 s con 10 hilos.
- Comprobado: todos los valores publicados (A221283, A143510, datos del sitio hasta 10^8 y récord hasta 10^9);
  fuerza bruta en pequeño; recálculo completo e independiente a 10^10 y 10^11 con otro programa (idéntico en
  todo); inverso del totiente sobre los 99.619 pares.
- No es nuestro: 1 < liminf ≤ limsup < ∞ (OpenAI, Pollack–Pomerance–Treviño, Ford), el lema de captura y la
  reformulación (informe del sitio), la idea del cálculo (wiki de plasma-ai), los récords (A393265), ni los datos
  hasta 10^8.
- Estado: enviado el 24-12-2026.
