# Revisión adversarial — Erdős #1017 (21-12-2026)

Dos revisores, ambos «CORRECTO CON ERRATAS»; ninguna cifra de las tablas cambió.

| # | Hallazgo | Quién | Estado |
|---|---|---|---|
| 1 | El salto no monótono de n = 7 está en K₇ menos dos aristas, no tres | Neon y subagente | corregido en WRITEUP §3.3 |
| 2 | Prueba a mano de ν₃ ≤ 7 incompleta (solo el caso de 6 triángulos con hub) | Neon y subagente | corregido: t₁ ≤ 6, t₁ + 3t₂ ≤ 10 ⇒ t₁ + t₂ ≤ 7 |
| 3 | Titular «the odd range fails at n = 9» suena a contraejemplo de un teorema | Neon y subagente | reescrito; se dice expresamente que no contradice nada |
| 4 | `check_certs.py`: no detecta un k sin grafos, acepta graph6 con relleno, sale 0 con FAIL | Neon | corregido; controles negativos añadidos |
| 5 | La identidad de recuento solo prueba completitud si no hay isomorfos repetidos | Neon | nuevo `check_noniso.py` (forma canónica propia); PASS en n = 8 y 9 |
| 6 | `negative_controls.py`: docstring, línea muerta, no ejercitaba el modo «solo extremales» | Neon y subagente | corregido; 11 controles, todos rechazados |
| 7 | §5 no generaba `certs7.txt`; faltaban `certs9.txt` y salidas n = 5, 6 en `results/` | Neon y subagente | añadidos (`certs9.txt.gz`) |
| 8 | `cp_geng.c` no valida longitud de línea ni cabecera `>>graph6<<` | Neon | no cambiado: inocuo con `geng -q`; la validación la hace `check_certs.py` |

Comprobaciones independientes del subagente (programas propios): DP numpy de todos los grafos etiquetados de
n = 7 y 8; ILP sobre las 28 filas, `certs7.txt` entero y 400 líneas de `certs8.txt`; n = 9 sin nauty para
k ≥ 27. Todo coincide. Sin comprobar por él: F(9,k) para 21 ≤ k ≤ 26 (lo cubren los certificados + Python).

Pendiente: la sesión «erdos-pruebas» hará su revisión independiente.
