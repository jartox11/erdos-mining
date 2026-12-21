# Revisión adversarial — Erdős #80 (21-12-2026)

Dos revisores, ambos «CORRECTO CON ERRATAS» menores; ningún valor cambió. Lo importante fue el alcance.

| # | Hallazgo | Quién | Estado |
|---|---|---|---|
| 1 | Las celdas densas k = 4..8 no usan la condición de triángulos: M_k(11) = ex(11, B_{k+1}) | Neon | comprobado en la literatura: publicados en Yan–Zhan, arXiv:2010.09973 (40, 42, 45, 48, 50; y n = 10: 31, 33, 36, 40, 40). **La novedad se redujo a M_2(11) = 30 y M_3(11) = 36** en WRITEUP y SUBMISSION |
| 2 | Pruebas a mano de las cotas de k = 8 y k = 4 | Neon | verificadas línea a línea e incluidas (§3a) |
| 3 | Pruebas a mano de k = 5, 6, 7 (análisis por grado mínimo del complemento) y de k = 1 | Neon | no rederivadas por nosotros; se citan como tales. Texto original en `~/.claude/neon/salidas/20261221_173646.md` (no publicado); k = 6, 7, 8 también las obtuvo el subagente a mano |
| 4 | F(11,E): «1 for E ≤ 21» → 0 para E = 0; «E edges» → «at least E edges» | Neon y subagente | corregido |
| 5 | #600 pregunta por todo r ≥ 2, no solo r = 2; e(11,10) = 56 es vacuo | Neon y subagente | aclarado |
| 6 | `run11.sh` sin `pipefail`: una parte truncada pasaría inadvertida | Neon y subagente | `merge80.py` exige ahora el total de A000088; en nuestra pasada: 120 partes y 1.018.997.864 grafos en ambos programas |
| 7 | `check_witnesses.py` no comprobaba que M_k fuese el máximo acumulado; control negativo trivial | Neon | añadida la comprobación; el docstring dice que el control es débil |
| 8 | `mk_check.c` no valida el rango de los caracteres graph6; cabecera `>>graph6<<` | Neon | no cambiado (código tal como se ejecutó; inocuo con `geng -q`) |
| 9 | `labelled=0` en `mg11.txt` es un marcador | subagente | aclarado en el WRITEUP |

Comprobaciones independientes del subagente (código propio): enumeración etiquetada de n = 6, 7; todos los
testigos de `mg3..mg11`; cotas superiores de n = 11 para k = 6, 7, 8 a mano y para k = 4, 6, 7, 8 por MILP
(HiGHS); M_2(8) ≤ 18, M_3(9) ≤ 27, M_7(10) ≤ 40 por MILP; recocido simulado para k = 2..8 que alcanza y no
supera la tabla. **Sin cota independiente: k = 2, 3 (los dos valores nuevos) y k = 5** (este último publicado).
Neon: descripciones de los extremales (triangulación de RP² con 11 vértices; K_{3,4,4} menos un
emparejamiento), verificadas por máquina.

Pendiente: revisión independiente de la sesión «erdos-pruebas».
