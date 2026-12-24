# #359: resultado (23-12-2026)

**Parcial computacional.** No demuestra a_k/k → ∞ ni a_k/k^{1+c} → 0.

- Censo exacto de los números segmentados de MacMahon (A002048) por debajo de 2^38: 37.114.425.144 términos;
  A(2^k) para todo k ≤ 37 (A(2^37) = 18.921.707.957) y a(10^j) hasta a(10^10) = 71.261.950.339. Lo publicado eran
  10.000 términos (OEIS).
- Frente a la conjetura de Andrews: a(n)·ln ln n/(n ln n) sube de 0,943 (10^4) a 0,971 (10^10). Compatible, no decide.
- Método: lema de frontera (conocida la sucesión bajo T queda decidida bajo T + P) y un bloque deslizante por
  longitud. `sieve359.c` en la torre: 65 minutos con 6 hilos, 34 GB.
- Comprobado: 10.000 términos de OEIS; definición literal y criba densa (`check359.py`); la versión de Node da las
  mismas 21 líneas de etapa hasta 8.584.224.070; programa independiente de otro agente (ver WRITEUP §5).
- El teorema de la línea paralela (lím inf a_k/k ≥ 3/2, archivos `*-teorema.md`) NO es nuevo: es el argumento
  conocido del problema #867 (Coppersmith–Phillips 1996 dan 2/3 − 1/512). Va solo como observación con cita. Los
  archivos `*-teorema.md`, `NOTAS-mejora.md` y `revision_teorema/` no se publican.
- El programa independiente, pasado hasta 2^36 (109 minutos en el portátil), da los mismos A(2^k) para k ≤ 36 y los
  mismos a(10^j) hasta 10^9. Por encima de 2^36 solo hay la ejecución en C.
- Estado final: enviado el 23-12-2026, referencia UG5W4M; pendiente de veredicto.
- 24-12-2026, 00:34: el programa independiente terminó su pasada hasta 2^37 (4,5 horas, 8 hilos): A(2^37) = 18.921.707.957 y
  a(10^10) = 71.261.950.339, iguales a los del censo. Solo queda con una única ejecución el tramo (2^37, 2^38).
