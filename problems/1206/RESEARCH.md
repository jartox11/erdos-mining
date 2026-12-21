# Erdős #1206 — cuaderno

## Enunciado

¿Contiene {1, 2³, …, N³} un conjunto de Sidon de tamaño ≫ N? (Todas las sumas de dos elementos, iguales o no,
distintas.) Sea a(N) el tamaño máximo: OEIS A401479. El problema asintótico está abierto.

## Qué se sabía (comprobado el 21-12-2026)

- erdosproblemaday, informe del 29-07-2026: tabla exacta para N ≤ 191. Sin envíos de terceros en la página.
- OEIS A401479 (Leandre Jack, 26-10-2026): a(N) para N ≤ 300, a(300) = 244.
- Hua Tu et al., github.com/thpvz1437/erdos-1206-cube-sidon (02-12-2026, MIT): a(N) exacto para N ≤ 374,
  a(374) = 301, con certificados de ramificación con duales enteros/10⁶ y Lean en N = 320, 360, 370.
- GitHub «erdos 1206»: solo ese repositorio. No he encontrado nada posterior a N = 374.

## Reformulación

Como x³ + y³ = 2z³ no tiene soluciones con x ≠ y, dos sumas iguales implican cuatro bases distintas.
a(N) = N − τ(N), con τ(N) = mínimo transversal del hipergrafo 4-uniforme de «cuádruplas» {a,b,c,d} ⊆ [1,N] con
a³ + b³ = c³ + d³. τ es no decreciente y sube como mucho 1 por paso. Hasta N = 600 el hipergrafo es conexo
(361 cuádruplas en N = 374, 566 en N = 500).

## Método

- `hitting.py`: τ(N) con HiGHS (scipy.optimize.milp) y testigo. No es certificado.
- `certify.py`: para cada salto, árbol de ramificación (vértice dentro/fuera) con hojas cerradas por una
  solución dual del LP de recubrimiento redondeada a enteros/10⁶. Regla de ramificación: entre los vértices con
  valor LP fraccionario, el de mayor grado (la primera versión ramificaba en el de mayor valor LP y era
  inutilizable).
- `check_cert.py`: comprobador con biblioteca estándar y aritmética entera; recalcula las cuádruplas por su
  cuenta. `lower` verifica τ(N) ≥ T; `upper` verifica que el testigo es Sidon.
- Como τ es monótona, basta certificar la cota inferior en cada salto y dar un testigo en cada N.

## Intentos fallidos

- MaxSAT (RC2 de python-sat): no termina en 10 minutos ni para N = 300.
- SAT con restricción de cardinalidad + DRAT: descartado por lo mismo.

## Registro de cálculos

Todo en el portátil (24 hilos); la torre no se ha usado. Ver `data/log_milp_*.txt` y `certs/log_N*.txt`.
