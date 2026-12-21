# Erdős #357 — cuaderno de trabajo (sesión «cálculo», 21-12-2026)

## Selección (por qué este problema)

- Catálogo teorth/erdosproblems (615 problemas abiertos/decidibles/falsables/verificables). Los «decidable» (#19, #506,
  #580, #742, #848) y casi todos los «falsifiable/verifiable» están muy trabajados (p. ej. #848 con una docena de
  repositorios «all N»; #552 con tres envíos en diciembre; #835 con ocho envíos en 48 h).
- Se cruzaron los problemas abiertos con sus sucesiones OEIS marcadas «more/hard» para localizar «siguiente
  término desconocido».
- **#817 descartado** (g_3(8), A399720): prototipo `problems/817/g3search.c` correcto hasta n = 6 pero ≈10^15
  nodos para n = 8.
- **#357 elegido**: A364132 conocido hasta a(29) = 79 (Frontier Atlas, 30-10-2026, «next cell A364132(30) ≥ 80»,
  catalogado allí como «open-easy» pero sin hacer a 21-12-2026); búsqueda publicada de ≈2·10^11 nodos por
  término, al alcance de la torre. Sin envíos de lectores en erdosproblemaday.com/problem/357.

## Novedad (comprobada el 21-12-2026)

- OEIS A364132 (consulta JSON del día): último término a(29) = 79.
- github.com/techno-optimist/erdos-frontier-atlas, `certificates/erdos-357/README.md` y `views/…`: A364132(30)
  abierto (≥ 80). Último commit del certificado: 02-11-2026.
- Búsqueda de código en GitHub «A364132»: nada posterior. Repos «erdos 357»: cotas asintóticas en Lean
  (grigiq, KitaKen1), valores exactos solo hasta n ≤ 53 de N (chy4pro), nada sobre a(30).
- **Volver a mirar OEIS y la página del sitio justo antes de enviar.**

## Programas

| archivo | qué es |
|---|---|
| `seg_fwd.c`, `seg_tab.c`, `seg_fast.c` | motores «básicos» (poda de sitio + tope), mismo árbol que `segsum.c` del Atlas |
| `seg_bwd.c` | motor básico construyendo desde el término mayor (árbol ≈15× mayor; solo para casos pequeños) |
| `seg_chain_v1.c`, `seg_chain.c` | motor A, regla de cadena (v1: ruta de 128 bits; versión final: añade ruta de 64 bits) |
| `seg_chain_ref.c` | motor B, misma regla, ingenuo (tablas de bytes) |
| `seg_chain_js.mjs` | motor C, misma regla en JavaScript |
| `verify.py`, `build_manifest.py` | verificador independiente y generador del manifiesto |

Idea de la poda nueva: el perfil del motor básico en (25, 62) mostró que el 57 % de los nodos morían por
«falta de sitio» y casi todos los supervivientes tenían holgura 0–1. La regla de cadena exige una cadena de
r valores libres con sumas de pares adyacentes nuevas (programación dinámica sobre los valores libres) y
además t_1 + t_2 ∉ B. Reduce el árbol ×23–28. Probé extenderla a ternas/cuaternas (prototipo en Python):
solo un 5 % adicional, descartado.

## Validación

- Motores básicos = recuentos publicados (RESULT.json del Atlas, motor `segsum.c`), nodo a nodo:
  (10,17) 330; (13,24) 4116; (16,32) 70558; (19,40) 895132; (20,46) 12851475; (21,49) 31641628;
  (22,51) 46355697; (23,55) 186084296; (24,59) 711795858; (25,62) 1655411905.
- Motores de cadena A = B = C (= réplica Python hasta (19,40)): (6,9) 27; (10,17) 216; (13,24) 1385;
  (16,32) 11762; (19,40) 82645; (20,46) 892202; (22,51) 2430128; (23,55) 9120605; (24,59) 33341497;
  (25,62) 71891379; (26,66) 253658369.
- Prototipo Python con regla «K niveles» (scratch): K = 2 reproduce exactamente los recuentos de cadena.

## Ejecuciones en la torre (`/root/357-calculo`, Ryzen 7 5800X3D, 12 hilos, sin GPU)

Huellas sha256 del código: `seg_chain_v1.c` bdd829cf…e262; `seg_chain.c` eaca65a8…4f5d;
`seg_chain_ref.c` 2d3f374b…84a9. Compilación: `gcc -O3 -march=native -fopenmp` (A), `gcc -O2 -fopenmp` (B).

| hora (CET) | orden | resultado |
|---|---|---|
| 12:24–12:28 | `seg_chain 29 76` (v1) | none, 3 533 597 438 nodos |
| 12:28–12:35 | `seg_chain 29 77` (v1) | none, 5 671 207 018 |
| 12:35–12:45 | `seg_chain 29 78` (v1) | none, 9 432 423 566 (publicado con regla básica: 229 068 256 751) |
| 12:45–12:46 | `seg_chain 29 79` | found (testigo distinto del publicado) |
| 12:46–12:51 | `seg_chain 30 80` | none, 11 392 468 101 |
| 12:51–12:59 | `seg_chain 30 81` | **none, 18 263 820 402** |
| 12:59–13:06 | `seg_chain 30 82` | **found**: 5 8 11 12 17 37 43 46 47 51 52 56 59 60 61 63 64 67 68 69 70 72 73 74 75 76 78 79 81 82 |
| 13:06–13:14 | `seg_chain 31 83` | none, 22 084 071 987 |
| 13:16–14:18 | `seg_chain_ref 30 81` (motor B; A en pausa con SIGSTOP) | **none, 18 263 820 402**; 1378 tareas idénticas a las de A |
| 14:22–14:30 | `regress.sh` (171 ejecuciones: básicos en los casos publicados n = 3…27; cadena A/B en a(n) − 1 y a(n), n = 3…28) | todo coincide (`results/regress.txt`) |
| 14:18–15:36 (pausa 14:22–14:30) | `seg_chain_ref 31 83` (motor B) | **none, 22 084 071 987**; 1431 tareas idénticas a las de A |
| 15:36–15:56 | `seg_chain 31 84` | none, 36 149 755 644 |
| 15:56–16:21 | `seg_chain 31 85` | none, 57 479 954 859 |
| 16:21–16:49 | `seg_chain 31 86` | **found**: 8 10 11 22 28 38 45 53 54 56 57 59 60 62 63 64 65 67 68 70 73 74 75 76 77 78 80 81 84 85 86 |
| 16:52–19:17 | `nice -n 10 seg_chain_ref 31 85` (motor B; cadena parada, n = 32 abandonado sin registro) | **none, 57 479 954 859**; 1540 tareas idénticas a las de A |

Portátil: `node seg_chain_js.mjs 30 81 20` se detuvo a los 15 min (≈7·10^5 nodos/s, habría tardado ≈7 h);
las 45 tareas que terminó (6,7·10^8 nodos) coinciden una a una con el motor A (`results/C_30_81.partial.txt`).

Intento previo abortado: `seg_fwd 29 78` (motor básico, control contra los 229 068 256 751 nodos publicados)
se cortó a los 20 min para liberar la torre; no se usa.

Los registros se trajeron con `ssh … cat` y sus sha256 coinciden con los de la torre (`results/tower_sha.txt`).
Ojo: traer archivos con caracteres no ASCII por ese canal los altera (pasó con `seg_chain_v1.c`); usar
`base64 -w0` en la torre y `base64 -d` aquí.

## Revisión adversarial

- **Gemini 4 Neon** (puente `neon.ps1`, caso `erdos357-cadena`, solo lectura, 386 s; salida en
  `~\.claude\neon\salidas\20261221_133725.md`): sin errores fatales; lema, recurrencia de B, ventanas de bits,
  tope de L y ruta de 64 bits correctos; equivalencia de los cuatro programas; consecuencias correctas. Objeciones:
  (31, 83) con un solo motor → repetición con B lanzada y el teorema separa ese añadido; verificador sin JS, sin
  exigir los casos del teorema, parseo laxo → corregido; redacción → corregida.
- **Subagente Claude** (19 min, scripts en `%TEMP%\claude-scratch\rev357\`): no pudo refutar. Fuerza bruta
  propia frente a su propia regla de cadena, conjuntos completos de soluciones para n ≤ 10, N ≤ 20: ninguna
  solución perdida; port línea a línea de `seg_chain.c` a Python contrastado en 45 624 nodos aleatorios (ambas
  rutas de bits); 19 tareas de los registros reproducidas (875 000 nodos); `seg_chain_js` con sus recuentos en 116
  casos. Objeción seria: el WRITEUP citaba evidencia que aún no estaba en la carpeta (registro del motor B,
  regresión) → ya está (`B_30_81.log`, `regress.txt`) y `verify.py` la comprueba.

## Para quien siga

- Cuando termine B(31, 83): `cat /root/357-calculo/chain2.log`; copiar `B_31_83.log` a `results/`,
  `python build_manifest.py`, poner `(31, 83, 2)` en `THEOREM_NONE` de `verify.py`, `python verify.py`, y quitar
  «one engine so far» de WRITEUP/SUBMISSION.
- Si A encuentra A364132(31) (`RESULT found m 31 N` en `chain2.log`): pausar la cadena, repetir con B la
  búsqueda (31, N − 1) (≈5× el tiempo de A) y ampliar el teorema.
- Para parar todo en la torre: `pkill -f chain2.sh; pkill seg_chain; pkill seg_chain_ref`.
- Motor básico en (30, 81) como contraste extra de la regla: `OMP_NUM_THREADS=12 ./seg_fast 30 81` (≈5·10^11
  nodos, unas 2–3 h).
