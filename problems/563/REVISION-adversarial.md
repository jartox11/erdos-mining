# Revisión adversarial — Erdős #563 (21-12-2026)

Dos revisores, ambos «CORRECTO CON ERRATAS»; ningún valor de la tabla cambió.

| # | Hallazgo | Quién | Estado |
|---|---|---|---|
| 1 | El WRITEUP no decía que casi todas las cotas superiores nuevas son triviales (cadena de promedios desde q(n,n)); solo q(8,6) ≤ 6 y q(10,6) ≤ 5 necesitan más | subagente | añadido como punto 6 de §3 («the honest scope») |
| 2 | Pruebas a mano de q(8,6) ≤ 6 y de que los extremales de (9,7), (9,8) son los 16 grafos 4-regulares | Neon | verificadas línea a línea e incluidas (§3a) |
| 3 | «Trust boundary»: las cotas de n = 9 no dependen de geng (salen de n = 8 por monotonía) | subagente | corregido |
| 4 | `merge.py` podía perder el testigo o tragarse `classes=0` de una semilla; no comprobaba orden ni partes truncadas | Neon y subagente | reescrito: ignora `classes=0`, exige testigo, comprueba orden y que cada parte esté completa, suma el total etiquetado |
| 5 | `run11.sh`: recuento de clases a la mitad; semillas 6:5, 7:8, 8:12 sin demostrar; carrera entre `tee >(…)` y `merge` | Neon | `merge.py --double`; las semillas son valores alcanzados por grafos concretos y el programa sin semillas es el principal; la fusión se repite a mano tras comprobar que todas las partes están completas |
| 6 | Dominio de las fórmulas (3 ≤ m ≤ n; n ≥ k), columna 11 vacía | Neon | corregido |
| 7 | Faltaban `f3..f6.txt`; la suma etiquetada de n = 10 no era reproducible desde `results/` | Neon y subagente | añadidos; `g10.txt` lleva ahora `labelled_total` (= 2^45) |
| 8 | Docstring de los controles negativos de `check_witnesses.py`; no comparaba el nº de clases entre ficheros | Neon | corregido |
| 9 | `qtab_geng.c`: `labx` desbordaría con n = 12; `qfast.c` no valida caracteres graph6; `sat_upper.py` falla si L > C(m,2) | Neon | no cambiado (no afecta a n ≤ 11); anotado aquí |
| 10 | §6 decía «no SAT» habiendo ya `sat_upper.py`; comentario a medias en `qtab_labelled.c` | subagente | corregido |

Comprobaciones independientes del subagente (código propio): enumeración etiquetada de n = 6, 7 (valores y
recuentos); n = 8 por SAT con dos codificaciones (UNSAT en q+1 y SAT en q para m = 4..8); n = 9, m = 4, 5 por
SAT; los 36 testigos; identidades de recuento (C(28,14), C(36,18), 4-regulares de 9 vértices); todas las
deducciones de §3. Sin comprobar por él: q(10,6) ≤ 5 y los recuentos de clases de n = 8.
Neon: exactitud de la recurrencia, la poda y el contador de Sinz; `HEhbtjK` = grafo torre 3×3 a mano.

## Segunda vuelta de Neon (versión final con n = 11, 152 s): «correcto con erratas» menores

- Puntos de la primera vuelta: resueltos. Fila n = 11 y todo lo deducido (F(11,α), R_α(7), R_α(8), r₇(13,13),
  r₈(16,16), cadena 27, 22, 17, 13, 9): coherente y exacto. Ruptura de simetría de `sat_upper.py`: correcta.
- Aportó una prueba a mano de q(11,8) ≤ 12 (verificada línea a línea, incluida en §3a). Queda dependiendo
  solo de búsqueda: q(10,6) ≤ 5 (dos programas + SAT) y q(11,7) ≤ 8 (dos programas).
- Retoques pedidos y hechos: frase que faltaba para «(9,8) extremal ⇒ 4-regular»; §6 actualizado; la lista
  de corridas SAT del WRITEUP ajustada a `results/sat/summary.txt`; aviso de que `run11.sh` lleva rutas de
  nuestra máquina. No cambiado: cláusula unitaria duplicada en `sat_upper.py` (inocua).
- La fila n = 11 la revisó solo Neon (el subagente revisó hasta n = 10).

Pendiente: revisión independiente de la sesión «erdos-pruebas».
