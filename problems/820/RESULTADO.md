# Erdős #820 — RESULTADO (23-12-2026)

Etiqueta: **PARCIAL, de cálculo.** No toca la pregunta abierta (¿H(n) = 3 infinitas veces?) ni la asintótica.

## Enunciado

H(n) = el menor l tal que algún k con 2 <= k < l cumple mcd(k^n - 1, l^n - 1) = 1 (definición de Formal Conjectures).
k(n) = el menor k que sirve para l = H(n).

**Tabla exacta y certificada de H(n) y k(n) para todo 1 <= n <= 10 000** (`results/H820.txt`, SHA-256
`fd686a05…7ee318`), más cinco valores sueltos en los n muy compuestos siguientes: 10080, 15120, 20160, 25200 y 27720
(`results/H820_extra.txt`). Ya eran públicos: H(1..10) (Formal Conjectures); H(n) y su menor k para los 144
valores de n <= 160 con H(n) <= 700 (búsqueda directa de przchojecki/agentic-erdos, `data/ep820.json`, marzo de
2026, que deja 16 valores de n <= 160 sin determinar); y H(36) = 1406 (fuerza bruta hasta n = 36 en
mnn31/erdos-notes). H(n) no está en OEIS. Lo nuevo son los valores de 161 <= n <= 10 000 y los de n = 60, 72, 84,
90, 96, 108, 112, 120, 126, 132, 138, 140, 144, 150 y 156 (9855 valores de n), los certificados de todos y los
cinco sueltos.

Cifras de la ejecución final (las imprime `table820.py`):

- 2442 valores distintos; H(n) = 3 en 4089 casos; H(n) > 10^12 en 184; máximo H(8400) = 5542740624129370153604711543.
- 31 récords; los últimos: H(5040) = 1233066517243919615911010, H(6480) = 1544840344641302261490795,
  H(7560) = 578574452669751421623317578, H(8400).
- k(n) = 2 (es decir, H(n) = K(n) = A260119(n)) en 5341 casos; en los otros 4659, H(n) < K(n).
- H(n) coincide con el suelo F(n) que da Fermat por sí solo en 5744 casos. Contando todos los n hubo que excluir
  79 990 pares candidatos por debajo de (k(n), H(n)): 74 893 con l < H(n) (todos en los 4256 valores de n con
  H(n) > F(n)) y 5097 con l = H(n) y k < k(n). Como mucho 4075 en un mismo n (n = 6930).
- H(n)/sqrt(P(n)), con P(n) = producto de los primos p con p - 1 | n: como mucho 1,446 si P tiene >= 15 primos
  (177 valores de n), 1,0064 con >= 20 (53), 1,00026 con >= 25 (7); mínimo 1,000001975 en n = 8400.
- c(n) = loglog H(n) · loglog n / log n llega a 1,0127 en n = 8400 (y a 1,0485 en n = 15120), por encima de log 2.
  Es un dato, no dice nada de n grande.
- Fuera de la tabla: H(10080) = 820178472870604146058137730585, H(15120) = 27305029378674109409205488693964029870,
  H(20160) = 823482848337929219654001491840577290, H(25200) = 2884129310775876908635173234316672328685510,
  H(27720) = 29065388964916309129459501996642950543.

## Lemas (demostrados en WRITEUP.md)

1. (Fermat, conocido) si el mcd es 1, cada primo p con p - 1 | n divide a k o a l; equivale a A(l) | k con
   A(l) = P / mcd(l, P). De ahí H(n)^2 > P(n) y H(n) >= el mayor de esos primos.
3. Testigo: un entero q > 1 con k^n = l^n = 1 (mod q) prueba que el mcd no es 1.
4. Los pares candidatos con l <= L son, biyectivamente, l = u·B, k = t·P/B con B | P, mcd(u, P/B) = 1, u·B^2 > P,
   u·B <= L: se enumeran todos, por l creciente, con los divisores de P en ventanas estrechas (encuentro en el medio).
4'. Los mismos pares, por su producto k·l = m·P (lo usa el segundo programa).
5. d | n implica H(d) <= H(n).   6. H(n) y k(n) nunca son potencias perfectas.

## Comprobación

| qué | cómo | resultado |
|---|---|---|
| segundo programa | `second820.mjs`, Node con BigInt, otra enumeración (por el producto) y rutina de mcd propia | mismos H(n), k(n) y número de pares excluidos en los 10 000 n y en los 5 sueltos |
| comprobador corto | `check820.py`, biblioteca estándar, un hilo; en tres ejecuciones, de 160 a 259 s para la tabla y de 269 a 356 s con los cinco sueltos, según la carga del equipo; no busca: recalcula el mcd exacto y vuelve a listar todos los pares menores, cada uno con testigo | pasa (la última vez, en copia limpia de la carpeta pública: 354 s de reloj, unos 3,5 minutos de CPU) |
| definición literal | todos los pares, sin lemas, n <= 59 | coincide |
| valores publicados | H(1..10) de Formal Conjectures, H(36) = 1406 | coinciden |
| OEIS (descarga con SHA-256) | {n : H(n) = 3} = A263647 hasta 10^4; H(n) <= A260119(n) con igualdad justo cuando k(n) = 2 | 4089 y 5340 valores, sin excepción |
| lemas 5 y 6 sobre la tabla | | sin excepción |
| revisión independiente (otro agente; `REVISION-independiente.md`, `independent/`) | programa propio `indep820.py` (coprimalidad por piezas ciclotómicas, testigos propios), escrito antes de leer el del autor | mismos H(n), k(n) y número de pares excluidos en los 10 000 n y en los 5 sueltos; mismas cifras estadísticas |
| definición literal hasta l = 2048 (revisor) | `literal820.py`, sin el lema de Fermat ni enumeración por divisores | H(n) y k(n) iguales en los 7698 n con H(n) <= 2048; H(n) > 2048 establecido en los otros 2302 |
| valores de terceros | `data/ep820.json` de przchojecki/agentic-erdos (commit cafb5b9b), comparado una vez a mano el 23-12-2026 | los 144 valores de H(n) y de k coinciden; en los 16 que deja abiertos la tabla da H(n) entre 973 y 61 061 (> 700) |

Tiempos en el portátil, a prioridad baja, para n <= 10 000: búsqueda 183 s de CPU; segundo programa, un cuarto de
hora de CPU; comprobador, de 160 a 259 s de reloj. Los cinco valores sueltos: 144 s la búsqueda, unos 20 minutos de
CPU el segundo programa, de 89 a 196 s el comprobador. El comprobador se probó además en copias limpias de la
carpeta (269 s el revisor; 354 s la del cierre, con el equipo ocupado en otros cálculos) y con tablas estropeadas a
propósito (tres del autor y seis del revisor: las rechaza todas).

## Qué no está comprobado

- Sin Lean. La validez descansa en la aritmética entera exacta de tres programas en dos entornos (CPython y V8)
  que coinciden.
- No se leyó erdosproblems.com, ni el manuscrito de Price, ni los PDF de las notas de Zenodo (solo resúmenes).
  De la página y del foro del problema solo se conoce el espejo de przchojecki/agentic-erdos (`notes/ep820.md`,
  acceso del 8 de mayo de 2026).
- La revisión independiente está hecha (veredicto: sostiene con correcciones de redacción, ya aplicadas). No
  cubre: para los 2302 n con H(n) > 2048 la minimalidad descansa en los lemas 1–4 y en enumeraciones que
  coinciden en tres programas, pero `indep820.py` comparte con `h820.py` la parametrización (u, B, t) del lema 4.
- El tramo 10 001–15 120 que calculó el revisor (`independent/salida/indep_10001_15120.txt`) es de un solo
  programa, no lo ha comprobado nadie más y no forma parte del resultado. Según ese tramo hay un récord en
  n = 12600, entre los de 10080 y 15120: los cinco sueltos no son la lista de récords.
- Los dos programas del autor son de la misma sesión de IA: cambian el lenguaje, la enumeración y la rutina de
  mcd, pero no son dos autores independientes. El revisor es otro agente de IA, no una persona.
- La búsqueda de novedad del autor y la del revisor no dieron con przchojecki/agentic-erdos (no sale con los
  términos de búsqueda usados en GitHub); se encontró en la última pasada. Puede haber más datos así.
- Ningún matemático ha revisado el texto ni los programas.

## Archivos

`h820.py` (búsqueda), `table820.py` (tabla y estadísticas), `second820.mjs` (segundo programa), `check820.py`
(comprobador), `fetch_oeis.py` (descarga de los b-files), `results/H820.txt`, `results/H820_extra.txt`,
`results/second820.txt`, `WRITEUP.md`, `REVISION-independiente.md`, `independent/` (programas y salidas del
revisor).
