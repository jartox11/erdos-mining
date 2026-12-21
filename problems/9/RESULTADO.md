# RESULTADO — Erdős #9 (impares que no son p + 2^k + 2^l)

**Veredicto: resultado PARCIAL computacional. No toca la pregunta de densidad del problema.**

## Qué queda establecido

Lista completa por debajo de 3·10^12: 508 elementos con exponentes ≥ 1 (OEIS A156695) y 450 con exponentes ≥ 0
(convención del sitio). El menor elemento > 3 con exponentes ≥ 0 es 1117175145. Todos los > 5 del rango son múltiplos de 255, pero la
conjetura general es FALSA (contraejemplo 275984581255575 ≡ 15 mod 255; lo recomprobé con `check9.py`).

## Qué es nuevo y qué no

- No nuevo: los 233 términos < 10^12 con exponentes ≥ 1 están en OEIS (Resta). El sitio ya probó A ∩ [1, 10^9] = {1, 3}.
- Nuevo: los 275 términos de (10^12, 3·10^12) y la lista explícita para exponentes ≥ 0 (no encontré ninguna publicada).
- Novedad mirada: sitio (/problem/9, /report/9, /submissions a las 17:37: ningún envío), `gh search repos "erdos 9"`,
  `gh search code "erdos_9"` y `"A156695"`, OEIS. No busqué en arXiv más allá de lo que citan OEIS y el informe.

## Verificación

| Qué | Resultado |
|---|---|
| `check9.py collect` sobre los 300 tramos (torre y portátil) | TODO CORRECTO: 508/508 miembros re-demostrados; 233 idénticos a OEIS; primos = π − 1 en 10^10, 10^11, 10^12 |
| Ventanas con el segundo método (sin criba), 35 en (10^12, 3·10^12) | 35 coinciden |
| Fuerza bruta hasta 2·10^7; ventanas en 0, 6495105, 993678959415 | coinciden |
| Subagente (con porte propio de la criba a Python) y Neon | sin defecto fatal; menores corregidos o documentados |

**No comprobado / límites:**
- La completitud por encima de 10^12 no tiene certificado independiente: descansa en el programa, las 35 ventanas
  y las revisiones. El recuento de primos hasta 3·10^12 (108.340.298.702) ya está contrastado: la revisora
  obtuvo π(3·10^12) = 108340298703 con un método Lucy independiente.
- Defecto latente documentado en `p9.c` (un segmento que empiece exactamente en 2^21); no alcanzable aquí. No he tocado
  el código para que el publicado sea el ejecutado; su comentario cita mal la cota de Miller–Rabin (es 3,18·10^23).
- `check9.py` se retocó después de la revisión adversarial (comparación OEIS más estricta, sumas parciales de π).
- El cálculo se hizo una sola vez. Sin Lean ni revisión humana.

## Huellas (sha256)

- `p9.c` 767ccdffe12806b3cd782345d6d370c7f20dcf95de2cd74cb712323189a95849
- `check9.py` 8c243d171cc6cf62b1d1d2646851cdc27f3347f55e8be416e507b345c6c198c1
- `members_ge1.txt` e12d2262e81505ae4729265b4ba5fff92ebfab80b7580f232cc138e3f7e269b0
- `members_ge0.txt` c98f8301e338a1c439f53973d5e12e0592ac1806c6a1d548e0d1d42b51877c66
- 300 tramos (tar.gz en la torre) 1693fb945217570979bf26a6833a169110347fcf0ed880a8791e779b6c3e4af6

## Torre

`/root/9-cerrar`: `runall.sh` (8 procesos, nice 5) **sigue corriendo** hacia 10^13 (338 de 1000 tramos a las 17:36).
Lo que pase de 3·10^12 no forma parte de este resultado.

## Corrección tras la revisión independiente (21-12-2026)

- La revisora dio el resultado por correcto (`REVISION-independiente.md`) con una errata obligatoria: yo presentaba la
  divisibilidad por 255 como ampliación de la observación de OEIS sin saber que la conjetura ya estaba refutada.
  Corregido en WRITEUP y SUBMISSION. Las referencias (repositorio lefttosolve2/open-math-agents y Zenodo de Yi Yu)
  me las dio ella; no las abrí (GitHub devolvía 429), solo comprobé el contraejemplo.
- `p9.c` no se ha tocado (ni el comentario erróneo de la cota de Miller–Rabin); queda anotado en el WRITEUP.
- `check9.py` añade π(3·10^12) a su tabla; nueva huella abajo.

## Ampliación a 10^13 (21-12-2026, 18:34)

- Terminaron los 1000 tramos; ya no queda nada mío corriendo en la torre.
- Bajo 10^13: 1252 elementos con exponentes ≥ 1 y 1116 con exponentes ≥ 0; mayor: 9997099291995; todos los > 5 siguen
  siendo múltiplos de 255 (el menor que no lo sea está en (10^13, 275984581255575]).
- `check9.py collect` sobre los 1000 tramos (torre): TODO CORRECTO; primos = π − 1 en 10^10, 10^11, 10^12, 3·10^12 y
  10^13; 1252/1252 re-demostrados; 233 idénticos a OEIS. 50 ventanas nuevas en (3·10^12, 10^13) con el segundo método:
  coinciden. Los 300 primeros tramos son idénticos byte a byte a los del primer envío.
- En el portátil solo comprobé que las listas nuevas empiezan por las antiguas y la igualdad de los 300 tramos; **no**
  he repetido `collect` de 10^13 en el portátil.
- `results/` (300 tramos, primer envío) se conserva; `results13/` tiene los 1000. Las listas del primer envío
  (`members_ge1.txt`, `members_ge0.txt`) siguen en su sitio; las nuevas son `members13_*.txt`.
- Segundo envío posible: `SUBMISSION-1e13.md` (nada enviado). Sin revisión adversarial nueva para la ampliación.
- Huellas: `members13_ge1.txt` 51ef23142c0ef8026f094af037893491c18f78f3ef8ee291af6f8f122aaef623;
  `members13_ge0.txt` 8742c2264bf2f223aa2470a6306cfd4ec812ba1da37dc4f66168c80e4c1ee556;
  1000 tramos (tar.gz en la torre) 28252123c4ae31ca5b87b9a7ed1a20c285625ec7284795571487903c4b1195d9.
