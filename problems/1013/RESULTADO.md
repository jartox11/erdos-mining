# Erdős #1013 (y #1104) — RESULTADO: parcial certificado, sin mejorar las cotas de h_3(6)

**Veredicto honesto:** no se ha encontrado un grafo sin triángulos 6-cromático de 39 vértices; las cotas
32 ≤ h_3(6) ≤ 40 siguen igual. Sí hay un resultado exacto nuevo y pequeño, con certificados comprobables:

> **Teorema.** Si G no tiene triángulos y no es 5-coloreable, y un vértice v tiene exactamente 22 no vecinos
> (el mínimo posible), entonces grado(v) ≥ 20 y |V(G)| ≥ 43. Se alcanza: `G43.g6`.
>
> **Corolario.** Todo grafo sin triángulos 6-cromático con n ≤ 42 vértices tiene grado máximo ≤ n − 24.

En términos del «número de extensión» c(m) (mínimo número de vecinos que hay que colgar de un vértice nuevo sobre
un grafo 5-cromático de m vértices para llegar a 6 colores), h_3(6) = mín_m (m + 1 + c(m)) y **c(22) = 20**
(Mycielski da 22).

## Qué está certificado

- cov(H) ≥ 20 para los 80 grafos (5,22): 80 refutaciones DRAT (Glucose 4) de un CNF generado por `mkcnf.py`
  (Python puro, sin resolutor), **las 80 verificadas con drat-trim** en la torre (21-12-2026, 13:33). Control
  negativo: quitando una cláusula, drat-trim rechaza.
- G43 (43 vértices, 223 aristas, sin triángulos, vértice de grado 20 cuyo resto es el grafo n.º 44): no
  5-coloreable por DRAT verificado y, aparte, por búsqueda exhaustiva DSATUR en C; 6-coloración explícita.
- `test_mkcnf.py`: la codificación de cardinalidad y la enumeración de independientes maximales coinciden con
  fuerza bruta (7 172 + 200 pruebas, 0 discrepancias).

Depende de la literatura: la lista de 80 grafos (5,22) es completa (Jensen–Royle, Goedgebeur) y h_3(6) > 22.

## Qué no

- Distribución exacta de cov sobre los 80 (1 con 20, 11 con 21, 68 con 22): calculada dos veces, sin certificado.
- Censo de los 315 457 grafos (5,23) (daría Δ ≤ n − 25 para n ≤ 40): solo 12 de muestra, todos con cov ≥ 17.
  El censo completo pide > 10 h en el portátil compartido. Código listo en `exploratorio/lpcov.py`.
- Búsqueda de 39 vértices: recocido sobre el número de coloraciones (`anneal.c`, no baja de e^17) y paseo
  aleatorio sobre restos H con extensión exacta (`walk.py`, 35 min × 20 procesos, 15 movimientos aceptados):
  nada. Los subgrafos críticos de los restos del grafo de 40 tienen 22–24 vértices y cov demasiado alto.

## Novedad (21-12-2026)

OEIS A292528 sigue en 32 ≤ a(6) ≤ 40; sin envíos en MathMining ni repositorios para #1013/#1104; el sitio solo
tiene sus informes de julio. El método de descomposición es el de Goedgebeur (§2.2, «maximum degree extension»),
que lo usó de forma exhaustiva solo en el rango de la cota inferior y por muestras en la superior; el valor exacto
c(22) = 20 y el grafo de 43 explícito no aparecen (él cita que Droogendijk anunció grafos de 43 sin publicarlos).
**Es un parcial modesto**: no mueve la sucesión, da un dato exacto sobre la estructura de los grafos mínimos.

## Torre

`/root/1013-refutar/` (solo CPU, sin GPU): `colcount.c`, `anneal.c` y `chk/` con los 81 pares CNF+DRAT
(sha256 del paquete d30dcc9f…dcd1). Nada en ejecución.

## Revisión adversarial (21-12-2026)

- Subagente Claude: reimplementó decodificador, independientes maximales y codificación; UNSAT con d = 19 y SAT con
  d = 22 para los 80 (CaDiCaL + totalizer; MiniSat y Glucose 3 en tres); G43 no 5-coloreable con tres resolutores;
  los 80 grafos son sin triángulos, 5-cromáticos y no isomorfos dos a dos. Veredicto: se sostiene. Correcciones de
  redacción aplicadas (registro de drat-trim con huellas, instrucciones de verificación, «proof lines», novedad).
- Gemini 4 Neon (solo lectura): sin fallos fatales; se sostiene. Correcciones aplicadas (condicional del censo de 23,
  base de confianza completa, instrucciones separadas). Salida en `~/.claude/neon/salidas/20261221_134336.md`.
- Revisión independiente (`REVISION-independiente.md`, 21-12-2026): **correcto**, sin objeciones graves; codificador propio, UNSAT en los 80 y G43 no 5-coloreable con cuatro resolutores. Sus retoques menores (referencias, origen del «80», cota 33 del sitio, «isomorphic to», «an exact value») están aplicados.
