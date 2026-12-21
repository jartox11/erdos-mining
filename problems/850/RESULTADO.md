# RESULTADO — Erdős #850 (Erdős–Woods, tres términos)

**Veredicto: resultado PARCIAL verificado. No es una solución: el problema sigue abierto.**

## Qué queda demostrado

Para todo 1 ≤ n ≤ 10^18, rad(n(n+1)(n+2)) ≥ 3n. Por el lema de divisibilidad del informe del sitio
(rad(y(y+1)(y+2)) divide a y − x), no hay solución de #850 con y ≤ 10^18.

## Qué es nuevo y qué no (corregido el 21-12-2026 tras la revisión independiente)

- **El alcance y ≤ 10^18 NO es nuevo.** github.com/GeoYWang/erdos-850-458 (20-12-2026, hecho con Claude) ya tiene una
  búsqueda completa hasta 10^18 con el mismo lema (uno de y, y+1, y+2 tiene rad(t)³ < 2t), validada contra criba
  hasta 10^7 y descrita como «uncertified computations»; sin envío en el sitio. Lo encontró la revisora; yo
  comprobé con `gh` que el repositorio existe y leí su README y la lista de archivos, no su código.
  **Mi comprobación de novedad falló:** miré el sitio y una búsqueda web, pero no busqué «erdos 850» en GitHub.
- También previos según la revisora, sin abrir por mí: Wilder (4,6·10^11), Mujtaba (10^14–10^15), Gao (10^15).
- Lo que sí aporta esto: (1) la desigualdad más fuerte con constante 3 (óptima, n = 2) en todo el rango, que exige
  enumerar ~2,5 veces más números; (2) una recomputación independiente del mismo rango con criterio de prueba
  (recuento y suma de control reproducidos por un segundo programa) y prueba de la cota del radical.
- El lema de divisibilidad es del informe del sitio; el Lema 1 con K = 1 coincide con el del repositorio citado.
- Valor esperable: verificación independiente y enunciado algo más fuerte; el sitio puede puntuarlo menos que un
  rango nuevo.

## Verificación

| Qué | Resultado |
|---|---|
| Cálculo principal, torre, 21-12-2026 13:35–16:08, 400 unidades | hits = 0 y unresolved = 0 en las 400; 2.930.181.498 ternas |
| `collect850.py` (torre y portátil, sobre `results/`) | CRITERIO CUMPLIDO: tested = 976.727.167 y chk = 8542131950802759642 coinciden con `check850.py enum` (Python puro, torre) |
| Fuerza bruta (`brute.py`) frente a `rad3`, y ≤ 3·10^6, K = 60 | mismos 40 valores (1 y 3 trabajadores) |
| Segunda implementación (`check850.py full`), y ≤ 2·10^8, K = 40 | mismos 28 valores |
| `radlb_test`, 62.585 números de todas las formas del Lema 2 | 0 fallos |
| Subagente adversarial (sin mi veredicto) | Sin defecto fatal. Portó `dfs()` a Python y comprobó que la unión de trabajadores cubre la enumeración sin duplicados; halló la constante de guarda errónea, el criterio de prueba incompleto y un caso sin enunciar del Lema 2: corregidos |
| Gemini 4 Neon, solo lectura | Sin defecto fatal; mismos puntos |
| Novedad en el sitio, 21-12-2026 15:38 | Ningún envío sobre #850 |

**No comprobado / límites:**
- El cálculo de 10^18 se hizo **una sola vez** y con la primera versión de `rad3.c`
  (sha256 9a2bfaa646290d16241d096621900b94ea051390d7774732ec52da056acc0753). La publicada difiere solo en la
  constante de guarda (31700⁴ exacto), la validación de argumentos y comentarios, que el cálculo de 10^18 no toca;
  la publicada reproduce las pruebas pequeñas y el caso 10^12 unidad a unidad, pero no se ha repetido 10^18 con ella.
- La suma de control certifica qué (m, rad m) se visitaron, no lo que `radlb`/`triple` hicieron con los vecinos;
  eso descansa en las comparaciones a escala pequeña y en `radlb_test`.
- La revisión adversarial fue sobre el código antes de los retoques finales. Sin Lean ni revisión humana.

## Huellas (sha256)

- `rad3.c` (publicada) 265dfc64cb72adbdc7abba478993d55327fdc0ce6e6c9fc03610e8a3c91066f1
- `check850.py` c4f5cf034fae2cb8b06a4c902f975f168b3589e6e0596525dedda6822a024878
- `collect850.py` 5665969a95ceba46a5514351d4280d500aa785e433234409dbdee89eb05a0d55
- `results/` (400 unidades, tar.gz en la torre) f809c10d32105630eba84f8cf5e3d945fa724be372eb7b82750f1835b97ef701

## Torre

`/root/850-cerrar`: `runall.sh` (4 procesos, `./rad3 1000000000000000000 3 400 ID`), `check850.py enum` en
segundo plano, versión corregida y pruebas en `v2/`. Ya no queda nada corriendo.

## Archivos

`WRITEUP.md` (inglés), `SUBMISSION.md` (por campos; nada enviado), `rad3.c`, `check850.py`, `collect850.py`,
`brute.py`, `radlb_test.c`, `gen_radlb_tests.py`, `radlb_tests.txt`, `results/`, `CLAIM.md`.
