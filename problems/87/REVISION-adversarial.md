# Revisión adversarial — #87 (22-12-2026)

Un subagente de Claude, con código propio (Node, sin nauty). Veredicto: no encuentra ningún error matemático.

| # | Hallazgo | Estado |
|---|---|---|
| 1 | `results/check2.txt` era anterior al último cambio de `witnesses.txt` | regenerado |
| 2 | Ningún programa comprobaba el circulante de 33 frente a K₁∨F₁₂ y `` HCp`f~~ ``, ni que contenga los 8 grafos excepcionales | añadido a `check87.py` y a los testigos |
| 3 | `check87.py` usaba `assert` (inútil con `python -O`); `check2.mjs` no exigía que estuvieran todos los testigos | cambiado a errores explícitos; añadida la comprobación de cobertura |
| 4 | Redacción: la conexión de H es lo que excluye la copia roja; describir F₁₂ | corregido |
| 5 | Exageraciones | ninguna |

Lo que rehízo por su cuenta: clasificación de los 5-críticos con h ≤ 8 (34, 156, 1044 y 12346 grafos en total) y
de los 21 de orden 9; todos los testigos en los dos colores, con copias plantadas como control; las
identificaciones de los grafos; que el circulante de 33 contiene exactamente los 8 excepcionales; y que ningún
circulante de 29 a 33 vértices evita K₁∨Moser.

No comprobó: el texto del survey de Radziszowski (lo buscó la sesión en la revisión 18: solo aparecen K₂+Cₙ
frente a libros, sin cota diagonal), las búsquedas SAT del §4 ni los artículos clásicos citados.

Después de los arreglos: `check87.py` termina en ALL CHECKS PASSED y `check2.mjs` en ALL OK. Los arreglos no los
ha vuelto a revisar el subagente.
