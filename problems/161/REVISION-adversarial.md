# Revisión adversarial — Erdős #161, F^(t)(n, α) con n fijo y α → 1/2

Fecha: 23-12-2026. Revisión hecha con IA (Claude), separada de la redacción. No es una revisión humana.

## Veredicto

**Matemáticamente correcto: no he encontrado ningún error en las demostraciones.** Es publicable como parcial **pequeño** si antes se corrigen cuatro puntos de atribución y alcance (C1–C4). Ninguno afecta a las pruebas.

La aportación es modesta. El Teorema 1 es, en lo esencial, un diccionario entre F y las mitades de diseños completos, más un resultado de diseños ya conocido. Responde a una lectura del problema (n fijo) que no es la que pregunta Erdős.

## Objeciones fatales

Ninguna.

## A corregir

**C1. Falta reconocer que el método del Teorema 3 ya está en `backlands420/erdos-161-triples`.** Su `RESEARCH.md` (22-12-2026) usa para n = 11 la misma identidad de segundos momentos y el mismo argumento de paridad (sumas de 9, 45 y 165 signos, todas impares, luego cada cuadrado ≥ 1). También trae la misma reducción por promedios y la misma notación a(n, m). El texto solo lo cita por la tabla de valores. Debe decir que el Teorema 3 generaliza ese argumento a todo n, m, t. La forma cerrada sí es un añadido.

**C2. «We found no source that connects it with F» necesita un matiz.** Hay un antecedente cercano sin citar: A. Gyárfás, *Large sets of t-designs and a Ramsey-type problem*, Integers 18 (2018), A53. Demuestra que un número de tipo Ramsey para coloraciones de r-conjuntos con r+1 colores equivale a la existencia de conjuntos grandes de diseños t-(v, t+1, 1), pasando al complementario, como en el Lema 1. No trata F, ni dos colores, ni mitades, así que no quita el resultado. Pero la idea «problema de tipo Ramsey ↔ conjuntos grandes de diseños» ya estaba publicada.

**C3. «The results describe its last step for all n» exagera.** Solo es cierto para t = 2 y t = 3. Para t general, (a) da una cota inferior, (b) cubre los n con M ≥ n−2 y no da el extremo exacto del escalón salvo si M ≥ n−1 (Teorema 2), y (d) es una reformulación. Propuesta: «…its last step completely for t = 2, 3, and for general t when M ≥ n−2».

**C4. Conviene avisar arriba de que n fijo no es la pregunta de Erdős.** El problema trata del orden de crecimiento cuando n → ∞. Para un n concreto F es escalonada por fuerza, y `plasma-ai/erdos` (ficha E0161) llama «degenerate» a esa lectura. El «Status» dice que no se tratan los órdenes, pero no que esa sea la pregunta. Falta una frase.

## Menores

1. **Equivalencia con Hartman sin demostrar.** «By (d), … is the same as the conjecture of Hartman» usa que C(n−i, t−i) es par para 0 ≤ i ≤ r si y solo si C(m, t) lo es para n−r ≤ m ≤ n. Es cierto: C(n−i, t) = Σ_j (−1)^j C(i, j) C(n−j, t−j), sistema triangular con diagonal ±1. Pero solo aparece como comprobación del programa. Basta añadir esa línea.
2. **«At least» o «more than».** Según `plasma-ai/erdos`, Erdős (1990) exige *más de* α·C(|X|, t). El texto usa «al menos». Con la versión estricta los extremos cambian de lado (F = M+1 exactamente para α₀ ≤ α < 1/2). Merece una nota, porque el texto presume de «exactly».
3. **El teorema de Ajoodani-Namini puede citarse con más seguridad.** El resumen de su tesis (Caltech, 1998) dice que prueba la conjetura para t = 2, y el resumen indexado del artículo dice lo mismo. Ya no hace falta «only know from its title». La tesis anuncia además que para t = 3 vale con infinitos k, y que para k = t+1 es «asintóticamente correcta». Esto último toca directamente a F^(t) con diseños de fuerza t−1 y debería mencionarse.
4. **Lema 3 conocido.** El texto ya lo reconoce, sin cita. Pueden citarse el teorema para t = 2 y arXiv:1901.10179, que recoge varias construcciones de mitades (2, 3, v).
5. **Símbolo J con dos usos** en el Teorema 3: conjunto de índices en el enunciado y subconjunto en la prueba.
6. **«Empty if n = M, which is excluded here»** (prueba de (c), t = 3) se lee mal. Mejor: «n ≥ M+1 because n ≢ 3».
7. **a(11, 8) = 26 depende de un solucionador SAT** sin certificado DRAT, según su autor. Conviene decirlo junto a «sharp except at m = 8».
8. **α₀ = 0 cuando M = t** (t = 3, n = 4, 5, 6): la parte «F ≤ M para α ≤ α₀» es vacía. No es un error; ayudaría un paréntesis.

## Comprobación a mano

- **Promedios.** Correcto: la densidad de cada color en un conjunto grande es la media sobre sus m-subconjuntos.
- **Lema 1.** Las dos fórmulas de inclusión–exclusión son inversas. El factor C(|Y|−t, m−t) es ≥ 1 porque |Y| ≥ m ≥ t. El caso r ≥ t se excluye bien.
- **Lema 2.** El intercambio T → T−u+v es inyectivo, así que algún T tiene imagen fuera de H, y la suma de cuadrados baja.
- **Teorema 2.** e − ⌈te/n⌉ no decrece porque t/n < 1. La segunda clase, con E o E+1 conjuntos, también tiene grados que difieren en 1 como mucho, y la monotonía cierra el caso impar. Correcto también para n = t+1.
- **1(a), 1(b).** Correctos en M = n, n−1 y n−2. En el último, C(n−1, t−1) es par y tE/n es entero.
- **Lema 3.** Revisados todos los tipos de par: antiguos; {p, j} para j = 1, 2, 3, 4; {2,3}, {1,4} y los otros cuatro. Suma de grados: 2k(2k+1) + (2k+2)·2k = 2k(4k+3), el doble de las aristas. Σσ = −2 y h existe porque n es par. El paso 2 → 6 (k = 0) es válido.
- **1(c).** La tabla es correcta en los cuatro residuos. n = 3, 4, 5 caen donde deben (t = 2: N = 5 para n = 4, 5; t = 3: N = 6 para n = 4, 5, 6). El valor en M es (C(M, t)−1)/2 y da el «exactamente».
- **1(d).** Correcto, incluidos r = 0 y r = −1. Siempre r ≤ t−1.
- **Teorema 3.** Vandermonde, paridad y paso a α correctos. La forma cerrada se deduce de la identidad indicada; exige m ≤ n−t, como dice el texto.
- **t = 4, 8 ≤ n ≤ 11.** M = 7, C(7, 4) = 35, α₀ = 17/35. Correcto.

## Comprobación con programas

**`verify_161.py`** pasa en unos 3 segundos y comprueba lo que dice el apartado «Check». Límites, que no contradicen el texto:
- La cota superior de a(n, n−1) solo se comprueba en los casos exhaustivos; el bloque C solo ve que el valor se alcanza.
- La construcción de t = 2 (grafo regular) no se prueba de forma directa para n > 7.
- El caso 17/35 se deduce de S = ±x(R), sin contar en cada n = 8, …, 11.

**`revision_adversarial_161.py`** (código propio, unos 5 segundos, todo correcto):
- a(n, m) por fuerza bruta con código de Gray: t = 1 (n ≤ 10), t = 2 (n ≤ 7), t = 3 (n ≤ 6), (5,4), (6,4), (6,5), (7,5), (7,6). Coincide con los Teoremas 1, 2 y 3.
- Lema 2, y Teorema 2 con las dos clases, para t ≤ 4 y n ≤ 9.
- Lema 3 desde el texto, con otro grafo G (circulante más emparejamiento) y otra h, para n = 6, 10, …, 34.
- 1(c) contando cada conjunto tras restringir a [n]: t = 3 con 4 ≤ n ≤ 19 y t = 2 con 3 ≤ n ≤ 22. En los residuos con M = n solo se comprueba la tabla; ahí basta el Teorema 2.
- Paridad de Hartman ⇔ M+1 = n−r, para t ≤ 16 y n < 140.
- Las siete mitades del certificado, y a(n, 7) = 17 con equilibrio total por encima para n = 8, …, 11.
- Teorema 3: identidad, forma cerrada y lista de n = 11.
- Fuerza del Teorema 3 (t = 3): para n < 40 nunca es peor que la cota trivial (paridad más promedios), y la mejora en muchos m para n = 11, 15, 19 y 23.

## Novedad

Búsqueda breve; no encontrar algo no prueba que no exista.

- **No he encontrado publicado** el valor de F junto a 1/2 para todo n con t = 3, ni su relación con mitades de diseños, ni la fórmula general de a(n, n−1).
- `backlands420/erdos-161-triples`: función completa para t = 3 y 7 ≤ n ≤ 11. El último escalón coincide con 1(c). No menciona diseños. Véase C1.
- Informe de erdosproblemaday.com: n = t+2 completo, lo que incluye m = n−1 en ese caso. El Teorema 2 lo extiende a todo n. Sin diseños.
- `imperialsailren-netizen/erdos-161-lean`, `patators-commits/erdos-161-nikiforov-unconditional` y Mubayi (arXiv:2611.33108): órdenes de crecimiento, según sus README y el resumen.
- Los dos repositorios de vibemathing: el README describe una plantilla de trabajo; no vi resultados. No los leí enteros.
- Zenodo: aparecen los dos registros de Lean y el artículo de Gyárfás (C2). Las dos consultas a la API de arXiv no devolvieron resultados y no cuentan como búsqueda negativa.
- **Conjetura de Hartman:** confirmada en arXiv:1901.10179: existe una mitad (t, k, v) si y solo si C(v−i, k−i) es par para 0 ≤ i ≤ t.
- **Ajoodani-Namini (1998):** confirmado para t = 2 por el resumen de la tesis, el resumen indexado del artículo y arXiv:1411.7181. Crossref confirma Discrete Math. 179, 27–35.

## ¿Es demasiado trivial?

- **Teorema 1(a), (b), (d):** observaciones cortas. Lo útil es formular la conexión.
- **Teorema 1(c):** respuesta limpia para todo n, pero las mitades de ternas ya se conocían; con ese dato la prueba ocupa unas líneas.
- **Teorema 2:** ejercicio de grados casi regulares. Correcto y completo.
- **Teorema 3:** segundo momento estándar, con precedente en C1. El texto ya admite que para m del orden de n es más débil que los resultados de tipo Erdős–Spencer.

En conjunto es una nota correcta y ordenada, no un avance sobre la pregunta central. El tono es contenido, salvo la frase de C3.

## Qué no se comprobó

- Los artículos originales de Erdős (1990), Hartman (1987) y Ajoodani-Namini (1998), ni el texto de la tesis (el servidor no respondió).
- Los trabajos asintóticos (Mubayi y las versiones en Lean) ni los valores de `backlands420`, incluido a(11, 8) = 26.
- erdosproblems.com, que no se abrió.

## Fuentes

- https://github.com/backlands420/erdos-161-triples (`RESEARCH.md`)
- https://github.com/imperialsailren-netizen/erdos-161-lean
- https://github.com/patators-commits/erdos-161-nikiforov-unconditional
- https://github.com/vibemathing/problem-erdosproblems-161 y https://github.com/vibemathing/problem-um-ep-161-erd-s-problem-161-20d0e99f
- https://github.com/plasma-ai/erdos (`wiki/problems/discrepancy/E0161`)
- https://erdosproblemaday.com/report/161
- https://zenodo.org/records/10677768 (Gyárfás, Integers 18, A53)
- https://arxiv.org/abs/1901.10179, https://arxiv.org/abs/1411.7181, https://arxiv.org/abs/2611.33108
- https://thesis.caltech.edu/13585/ (resumen)
- https://search.isc.ac/inventory/10/951340.htm y https://api.crossref.org/works/10.1016%2FS0012-365X%2897%2900024-1

## Después de la revisión (nota de la sesión autora, no del revisor)

Aplicadas las cuatro correcciones y los ocho puntos menores en `WRITEUP.md`, y las mismas atribuciones en `SUBMISSION.md` y `RESULTADO.md`. El revisor no ha vuelto a leer estos retoques.
