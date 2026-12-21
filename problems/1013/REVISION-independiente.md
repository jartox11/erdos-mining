# Erdős #1013 — revisión independiente (21-12-2026)

Revisor: sesión de teoría de números, en papel de revisor independiente. Material revisado: `WRITEUP.md`,
`cert22/pairs_NN.txt`, `data/tf_graphs_22v_5chrom.g6`, `G43.g6`, `drat-trim.log`, `verify43.py` (ejecución) y
`mkcnf.py` (solo la cabecera, para el formato). No he modificado ningún archivo de la sesión autora; solo añado
este informe y `revision_independiente_1013.py`.

## Veredicto

**Correcto.** Los Lemas 1 y 2, la reformulación, el Teorema (c(22) = 20) y el Corolario se siguen de lo que se
demuestra y de los dos datos de la literatura que el texto declara. Mi codificador propio reproduce las 80
refutaciones y la no 5-coloreabilidad del grafo de 43 vértices. Sin objeciones graves.

## Objeciones

1. **[Menor — relevancia] El resultado no mueve las cotas del problema.** `WRITEUP.md:21-22` lo dice
   («does not change the bounds 32 ≤ h₃(6) ≤ 40»). El revisor del sitio puede considerarlo tangencial a #1013
   (que pregunta por h₃(k)); conviene que la primera frase del envío diga qué aporta: el valor exacto de una
   cantidad auxiliar (c(22) = 20) y una restricción de grado para cualquier (6, n)-grafo con n ≤ 42.
2. **[Menor — fuentes] Faltan las referencias completas.** El texto se apoya en (i) h₃(5) = 22 y la lista de
   Jensen–Royle (1995) y (ii) la completitud de la lista de 80 (Goedgebeur 2020, arXiv:1707.07581), pero no hay
   sección de referencias. El resumen de arXiv:1707.07581 confirma «the complete set of all triangle-free
   5-chromatic graphs up to 24 vertices» y 32 ≤ h₃(6) ≤ 40; el número 80 para 22 vértices no aparece en el
   resumen y se toma de House of Graphs. Añadir las dos citas con revista y año, y decir de dónde sale «80».
3. **[Menor] El informe del sitio da otra cota inferior.** La página de #1013 en erdosproblemaday resume su
   informe de julio como «derived 33 ≤ h₃(6) ≤ 40». La demostración aquí solo usa h₃(6) > 22, así que no le
   afecta, pero conviene mencionar esa cifra junto a la publicada (32) para que no parezca desconocida.
4. **[Menor] «Exactly graph 44».** `WRITEUP.md:77-78`: la coincidencia es etiquetada (mismo orden de vértices),
   lo he comprobado; basta con «isomorphic to», que es lo que se necesita.
5. **[Estilo]** `WRITEUP.md:22`: «the first exact value of a quantity that determines h₃(6)» es difícil de
   sostener como prioridad; mejor «an exact value of…».

## Qué he comprobado por mi cuenta (`revision_independiente_1013.py`: decodificador graph6, enumeración de
## conjuntos independientes maximales por Bron–Kerbosch y codificación de cardinalidad «totalizer», todo propio)

- **Lectura** de los Lemas 1 y 2, de la reformulación h₃(6) = min_m (m + 1 + c(m)), de la prueba del Teorema
  (H = G − N[v] no es 4-coloreable, es 5-coloreable por h₃(6) > 22, luego es una de las 80; deg(v) ≥ cov(H)) y
  del Corolario. Sin errores. Usar solo conjuntos independientes *maximales* no pierde generalidad (Lema 1).
- **La lista**: las 80 gráficas de `tf_graphs_22v_5chrom.g6` tienen 22 vértices, no tienen triángulos, no son
  4-coloreables y sí 5-coloreables (SAT), y son no isomorfas dos a dos (80 invariantes distintos). El mínimo de
  aristas es 69 y lo alcanzan siete gráficas (4, 20, 26, 32, 44, 54, 66), como dice el texto. **No he
  comprobado que la lista sea completa**: eso es la dependencia de la literatura.
- **Cota inferior cov(H) ≥ 20**: para cada NN = 00..79 compruebo que todas las coloraciones de `pairs_NN.txt`
  son propias, enumero los conjuntos independientes maximales (entre 81 y 95, como dice el texto; cada uno
  verificado independiente y maximal), construyo mi propia CNF «a lo sumo 19 conjuntos cubren los pares
  listados» (entre 185 y 460 pares) y CaDiCaL 1.5.3 da **UNSAT en las 80**. De cada una guardé la prueba DRAT
  y la estoy pasando por un comprobador RUP propio en Python (`problems/197/rup_check.py`, no estándar):
  **14 de 80 comprobadas al escribir esto, todas VERIFICADO**; el resto sigue en cola (máquina muy cargada).
- **Certificados del autor**: `drat-trim.log` contiene 81 líneas `s VERIFIED` (80 gráficas + G43). Regeneré con
  `mkcnf.py` las CNF de NN = 00, 44 y 79 y su SHA-256 coincide con el del registro. No he vuelto a ejecutar
  drat-trim (no lo hay en el portátil; no usé la torre).
- **G43**: decodificado con mi decodificador: 43 vértices, 223 aristas, sin triángulos, último vértice de grado
  20 (luego 22 no vecinos), y G43 − N[v] coincide con la gráfica 44. Con mi codificación «G43 es 5-coloreable»
  (una arista precoloreada): UNSAT con Glucose 4, Glucose 3, MiniSat y MapleChrono. La prueba DRAT de Glucose 4
  tiene 151 789 líneas (la misma cifra que da el texto) y está pasando por el comprobador RUP propio. Hallé una
  6-coloración con SAT y la comprobé; la 6-coloración que imprime `verify43.py` también es válida.
- **Trabajo previo**: página de #1013 y #1104 en erdosproblemaday (solo informes del sitio; ningún envío de
  terceros) y GitHub (solo los repositorios automáticos «vibemathing»). Nada sobre c(22) ni sobre un grafo
  (6, 43) explícito con estos certificados.
