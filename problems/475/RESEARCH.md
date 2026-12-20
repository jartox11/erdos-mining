# Erdős #475 — ordenaciones con sumas parciales distintas en F_p

## Enunciado
Sea p primo y A ⊆ F_p \ {0} finito, |A| = t. ¿Existe siempre una ordenación a_1, …, a_t de A
tal que las sumas parciales a_1 + … + a_m (1 ≤ m ≤ t) sean distintas dos a dos?
(Graham demostró el caso t = p − 1.) Estado en teorth/erdosproblems: **decidable**, abierto, sin premio.

## Lo que se sabe (según erdosproblemaday.com/problem/475; referencias por confirmar en fuente)
- Cierto para t ≤ 12 (Costa–Pellegrini) y para p − 3 ≤ t ≤ p − 1 (Hicks–Ollis–Schmitt).
- Cierto para p suficientemente grande (Kravitz; Bedert–Kravitz; Costa–Della Fiore; Pham–Sauermann;
  BBKMM; Müyesser–Pokrovskiy), sin umbral explícito.
- Comprobado por ordenador: n ≤ 25 (Archdeacon–Dinitz–Mattern–Stinson), grupos abelianos de orden ≤ 27
  (Costa et al., citado en arXiv:1809.02684).
- Antoine Menauges (envío del 30-11-2026, veredicto PARTIAL): todos los p ≤ 31, búsqueda aleatoria en C,
  código no publicado. La web solo pudo recomprobar p ≤ 13; p = 29 y 31 dependen de su ejecución.
- La web dice expresamente que p = 37 es factible y no está hecho.

## Nuestro trabajo
`search.mjs` (Node 22, worker_threads):
- Reducción por escala: basta con conjuntos que contienen 1 (2^(p−2) conjuntos).
- `--sym`: un representante por órbita multiplicativa (el de máscara mínima entre los a⁻¹A, a ∈ A).
  Cobertura **exacta**: cada representante cuenta |A|/|Estab(A)| conjuntos y el total debe dar 2^(p−2)
  (se comprueba en cada ejecución).
- Búsqueda en profundidad aleatorizada con presupuesto creciente y, si falla, búsqueda completa sin
  presupuesto (decide el caso: un conjunto sin ordenación se informa como contraejemplo).
- Cada ordenación encontrada la revisa `verifyOrdering`, una rutina aparte: permutación de A y sumas
  parciales distintas. Se comprobó que rechaza ordenaciones falsas.
- Se comprueban **todos** los tamaños t = 1..p−1, sin apoyarse en resultados conocidos.

Controles:
- `check_small.py` (Python, código independiente, búsqueda completa): 0 fallos para p = 5, 7, 11, 13.
  Con `--forbid-zero` fallan exactamente los conjuntos de suma cero: 2, 5, 47 (p = 5, 7, 11), que es lo
  esperado porque la última suma parcial es 0.
- `search.mjs` reproduce esos números en modo completo y con `--sym` (47 para p = 11 y 158 para p = 13
  ponderando por órbitas).
- Los modos completo y `--sym` coinciden para p ≤ 19.

## Resultados (portátil, Ryzen AI 9 HX 370, 24 hilos)
| p  | conjuntos con 1 | buscados (`--sym`) | fallos | tiempo |
|----|-----------------|--------------------|--------|--------|
| 23 | 2^21 | 190.745 | 0 | 1 s |
| 29 | 2^27 | 9.587.579 | 0 | 13 s |
| 31 | 2^29 | 35.792.567 | 0 | 28 s |
| 37 | 2^35 | en curso en Node (portátil) | | |

Versión CUDA (`cuda/search475.cu`, torre: RTX 4070 Ti, nvcc 13.1 en WSL2):
| p  | buscados | fallos | errores de verificación | tiempo GPU |
|----|----------|--------|-------------------------|------------|
| 31 | 35.792.567 | 0 | 0 | 0,9 s |
| 37 | 1.908.881.899 | 0 | 0 | 42 s |
| 41, 43 | en curso | | | |

Controles de la versión CUDA: el número de conjuntos buscados coincide exactamente con el de Node en todos
los primos hasta 31, y en p = 31 `bySize` es idéntico. Con prohibición del 0 da 47 (p = 11) y 158 (p = 13).
La ruta en CPU (`g++`) da lo mismo. En p = 31 y 37, `bySize[t]` = C(p−2, t−1), como debe ser.

Los JSON están en `results/`.

## Siguiente paso
1. Terminar p = 37 y guardar `results/p37-sym.json`.
2. Revisión adversarial independiente (subagente y Neon) del razonamiento de cobertura y del código.
3. Repositorio público con el código y los resultados. Envío a erdosproblemaday.com/submit como resultado
   parcial.
4. Después, p = 41 y 43 (×16 y ×64): CPU de una noche o versión CUDA en la torre (RTX 4070 Ti).
