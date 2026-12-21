# Erdős #790 — RESULTADO

**Veredicto: parcial nuevo y verificado. l(n) = 5 para 11 ≤ n ≤ 16.** No resuelve las preguntas
asintóticas del problema (que tienen trabajo de terceros: Korsky, sept. 2026, l(n) ≫ n/log² n).

## Qué se ha demostrado

l(n) = mayor m tal que todo conjunto de n enteros contiene un subconjunto «sin sumas» de tamaño m
(ningún elemento es suma de dos o más elementos distintos del resto del subconjunto).

1. **Teorema 1 (asistido por ordenador, exacto).** Todo conjunto de 11 números reales distintos contiene
   un subconjunto sin sumas de 5 elementos. Responde que sí a la pregunta que el informe de
   erdosproblemaday.com (28-07-2026) dejó planteada como siguiente paso finito.
2. **Teorema 2 (ejemplo explícito).** {−11,−10,−8,−6,−5,−4,−3,−2,−1,1,2,3,4,5,7,9} (16 elementos) no
   contiene ningún subconjunto sin sumas de 6 elementos.
3. **Corolario.** l(11) = l(12) = l(13) = l(14) = l(15) = l(16) = 5. Antes: 4 ≤ l(n) ≤ 5 para 11 ≤ n ≤ 14
   y nada publicado para 15 y 16. La tabla exacta pasa de n ≤ 10 a n ≤ 16.
4. **Observación.** Los umbrales (primer n con l(n) ≥ k) eran 1, 2, 4, 7, 11 = C(k,2)+1; el siguiente
   no es 16, es ≥ 17.

## Qué NO se ha demostrado

- l(17) ∈ {5, 6}. Búsqueda exhaustiva: ningún subconjunto de 17 elementos de [−B, B] carece de
  6-subconjuntos sin sumas para B ≤ 15 (ver `logs/`), y el recocido no
  baja de un 6-subconjunto sin sumas. Es evidencia, no prueba, de l(17) = 6. Probarlo con el mismo método
  (n = 17, k = 6) no parece viable: el árbol de (11,5) ya tiene millones de nodos.
- Nada sobre la asintótica.

## Cómo se ha comprobado

- `prove790.py 11 5 --jobs J`: búsqueda exacta (aritmética entera, sin coma flotante ni caja acotada)
  sobre conos O ∩ V; cierra las 55 ramas de la raíz, 3 568 489 llamadas, coordenada máxima 112.
  Reproduce los valores conocidos: (4,3) y (7,4) ciertos; (3,3), (6,4) y (10,5) falsos con contraejemplo.
- `independent/verify790.js`: verificador escrito por un subagente sin ver el código anterior, con otro
  método de factibilidad (símplex exacto con certificados de Farkas comprobados en enteros) y memo por
  forma escalonada: Q(11,5) cierto, 2 127 301 nodos, 121 millones de PL exactos; repetido sin la simetría.
- `check_examples.py`: fuerza bruta sobre los 8008 6-subconjuntos del ejemplo (y otros cuatro ejemplos).
- Gemini 4 Neon (solo lectura): revisó lemas y código; ningún hallazgo que invalide; sus observaciones de
  redacción y de código muerto están aplicadas.
- Sin Lean. Ningún humano ha revisado las matemáticas.

## Novedad (comprobada el 21-12-2026)

- erdosproblemaday.com/problem/790: único intento, el informe del sitio del 28-07-2026 (tabla hasta
  n = 10, cotas 4–5 para 11–14).
- erdosproblems.com/790 y su foro: solo la asintótica (Korsky).
- GitHub: `JENW1N/erdos790-lean` y `Ghuffy1/erdos790-jsp`, ambos asintóticos; nada sobre valores exactos.
- Volver a mirar la página del sitio justo antes de enviar.

## Antes de esto (descartado en la misma sesión)

- #336 (orden exacto de bases aditivas): reclamado y liberado; el límite 1/3 ya está reclamado en Lean por
  terceros. Ver `problems/336/CLAIM.md`.
- #155, #187: sin vía creíble. El resto del área (≈75 problemas abiertos) tiene ya parciales en el sitio
  o repositorios de terceros.
