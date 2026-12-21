# Revisión adversarial — Erdős #917 (21-12-2026)

Dos revisores, ambos «CORRECTO CON ERRATAS» (de redacción); el resultado no cambió.

| # | Hallazgo | Quién | Estado |
|---|---|---|---|
| 1 | El graph6 del testigo contiene un acento grave y rompía el Markdown | Neon | corregido (doble acento grave) |
| 2 | «No shared code» inexacto: critA y critB comparten lectura graph6 y bucle de aristas | Neon y subagente | texto corregido; nueva nota «What the two checkers share» |
| 3 | «agree on all 68,931,147 inputs» excede lo comparado | subagente | corregido: recuentos agregados y fichero de salida idénticos |
| 4 | §5 no ejecutaba critB ni `cmp` | Neon | corregido |
| 5 | Faltaban `cB6..11.g6` en `results/` | subagente | añadidos; `cmp` idéntico en n = 6..12 |
| 6 | El tramo 48–53 aristas descansa solo en la ejecución de geng | subagente | declarado en «Trust boundary» |
| 7 | Scripts de ejecución con una línea ajena (#1017); docstring roto en `check_witness.py` | subagente | scripts retirados de `code/`; docstring corregido |
| 8 | critA/critB no validan cabecera `>>graph6<<` ni rango de n | Neon | no cambiado (el código ejecutado se deja tal cual); declarado en el WRITEUP |
| 9 | Enunciado general de #917 (fórmula para k ≥ 6) mal matizado | Neon | se quitó la fórmula general del WRITEUP; solo se cita f₆(n) ∼ n²/4 |

Comprobaciones independientes del subagente (Python propio, sin geng): testigo = C5 ∨ C7 y 6-crítico; los
22 y 393 grafos de `cA10.g6`/`cA11.g6` son 6-críticos y no isomorfos; réplica de los recuentos de n = 8, 9,
10 (46/11/1, 1165/164/2, 108376/9617/22); ningún 6-crítico entre las 58.326 clases de orden 12 con ≥ 54
aristas. Neon: demostración a mano de la exactitud de ambos solvers y del criterio de criticidad; intento
fallido de construir un 6-crítico de orden 12 con ≥ 48 aristas (joins, Hajós).

Pendiente: revisión independiente de la sesión «erdos-pruebas».
