# Revisión adversarial del parcial sobre Erdős #626

Fecha: 22-12-2026. Se han leído solo `WRITEUP.md` y `verify_626.py`.

## Veredicto

- **Matemáticas: correctas.** No he encontrado ningún hueco en las demostraciones ni ningún número erróneo.
- **Presentación: arreglable, pero hay que corregirla antes de enviar.** La frase de la sección 5 «we found no source that states a constant better than those in the table» es **falsa** para la cota inferior: hay al menos una fuente que da $1/(2\log(k-1))$, mejor que todas las de la tabla. La cota nueva $1/\log\nu_k$ sigue siendo estrictamente mejor que ella, pero la ganancia anunciada baja de un factor 4 a un factor 2 cuando $k\to\infty$.

## Objeciones

### O1. Existe una cota inferior previa mejor que las citadas (GRAVE para la novedad, no para la prueba)

Lugar: tabla, párrafo «As $k\to\infty$…» y sección 5 («New…»).

- E. Treviño (con D. Bath y Z. Li), transparencias *Bounds on graphs with high girth and high chromatic number*, INTEGERS 2013: <https://campus.lakeforest.edu/trevino/Integers2013.pdf>. Con $n(r,k)$ = menor orden de un grafo de número cromático $>r$ y circunferencia (girth) $>k$, enuncian $r^{k/2}\le n(r,k)<r^{2k+1}$, atribuyen la cota superior a Erdős (1959) y preguntan por el límite de $\log n(r,k)/(k\log r)$, entre 1/2 y 2.
- Traducido a esta notación ($r=k-1$, y su $k$ es $m$): $N_k(m)<(k-1)^{2m+1}$, es decir, $\liminf g_k(n)/\log n\ge 1/(2\log(k-1))$.
- Cautela: son transparencias, no un artículo. Erdős formula su $h(k,l)>l^{1+1/2k}$ para $l$ grande con $k$ fijo, que no es el régimen de aquí ($k$ fijo y girth creciente). No he podido comprobar una prueba completa para todo $r$. Aun así, es un enunciado publicado con una constante mejor y hay que citarlo.

| $k$ | mejor de la tabla | $1/(2\log(k-1))$ | nueva $1/\log\nu_k$ |
|---|---|---|---|
| 4 | 0.2404 | 0.4551 | 0.6684 |
| 5 | 0.1603 | 0.3607 | 0.4632 |
| 6 | 0.1603 | 0.3107 | 0.3849 |
| 7 | 0.1374 | 0.2791 | 0.3417 |
| 10 | 0.1202 | 0.2276 | 0.2784 |

He comprobado $\nu_k<(k-1)^2$ para $4\le k<10^5$; para $k$ grande es inmediato, por $\nu_k<2k\log k$. Con esta referencia, el cociente superior/inferior previo era $4+o(1)$, no $8+o(1)$, y para $k=4$ era 6.3, no 16.

**Arreglo:** añadir la columna y la cita, reescribir «four times», «$8+o(1)$» y «from 16 to 3.5», y retirar la frase falsa.

### O2. Pruebas formales recientes que ya dan implícitamente más que $1/(4\log k)$ (MEDIA)

Lugar: sección 5. Las pruebas Lean de la cota de Kostochka usan el mismo método (grafo aleatorio disperso y borrado) y prueban más de lo que enuncian:

- [ChironTheCentaur/formal-conjectures-proofs](https://github.com/ChironTheCentaur/formal-conjectures-proofs/blob/main/FormalConjecturesProofs/Erdos626GirthChromaticFC.lean), 6-12-2026: toma grado medio $d=5k^2$ y obtiene pendiente $1/\log(5k^2)$ (0.2282 para $k=4$), que es $(1+o(1))/(2\log k)$.
- [lefttosolve2/open-math-agents](https://github.com/lefttosolve2/open-math-agents/blob/main/proofs/Erdos626.erdos_626.variants.kostochka.lean): su lema `core` da $m\le g_k(n)$ si $4m(24(k-1)^2)^m\le n$, o sea $1/\log(24(k-1)^2)$ (0.1860 para $k=4$), también $(1+o(1))/(2\log k)$.

Ninguna enuncia esas constantes como teorema. Ambas superan a $1/(3\log k)$ para $k$ grande.

### O3. Falta atribuir el umbral de no colorabilidad (MEDIA)

Lugar: sección 2, «The comparisons» y sección 5. El primer momento en el modelo de configuración y la condición $d>(2k-3)\log(k-1)$ para que un grafo aleatorio $d$-regular no sea $(k-1)$-coloreable son de Molloy y Reed (1992); los recogen Kemkes, Pérez-Giménez y Wormald, <https://arxiv.org/abs/0812.2937>. Es justo la cantidad $(2k-3)\log(k-1)$ del teorema. Debe citarse.

### O4. Antecedente no leído: Bollobás 1978 (MEDIA)

*Chromatic number, girth and maximal degree*, Discrete Math. 24, 311–314 (<https://digitalcommons.memphis.edu/facpubs/4359/>). El resumen dice que limitar el grado máximo a $\Delta(k)$ no parece frenar el crecimiento de la girth máxima de un grafo $k$-cromático de orden $n$ cuando $n\to\infty$. Es exactamente la cantidad estudiada, así que el texto podría contener una constante explícita. **No he podido leerlo** (la editorial devolvió 403). También es pertinente Kostochka y Mazurova (1977, en ruso), no leído. Hay que leerlos o decir en el texto que no se han leído.

### O5. Alcance de «$\nu_k$ is optimal» (LEVE)

Lugar: sección 4, primer punto. Es cierto solo para el primer momento sobre todas las coloraciones con $c>c_k$. La frase siguiente ya lo matiza, pero convendría decir que para tres colores se conocen umbrales mejores en $G(n,p)$ que el del primer momento simple.

### O6. Órdenes $k^{4m}$ de la sección 3 (LEVE)

La cota citada es asintótica ($1/(4\log k)-o(1)$); no certifica un grafo con $k^{4m}$ vértices para $m=10$. Conviene escribir «the orders suggested by». Con O1, la comparación justa sería $(k-1)^{2m+1}$: $1.0\cdot10^{10}$ para $m=10$ y $3.6\cdot10^{19}$ para $m=20$, todavía mayores que $4\cdot10^8$ y $1.6\cdot10^{15}$.

### O7. Detalles (LEVES)

- Lema 1: si las dos continuaciones acaban por la misma arista, el paseo cerrado retrocede al final; falta decir «tras recortar el final común».
- Tabla: algunas cotas están redondeadas al más próximo y no hacia el lado seguro (inferior: 0.384854 → 0.3849, 0.278378 → 0.2784; superior: 1.307408 → 1.3074, 0.920330 → 0.9203). Basta avisarlo.
- `verify_626.py`: el encabezado dice «about a minute» y «Section 5»; son unos diez segundos y la sección 3.
- Sección 4, segundo punto: el teorema de Kostochka y Stiebitz es para $k$ suficientemente grande. «For large $k$» ya lo recoge.

## Comprobación línea a línea

- **Definiciones.** Mayor $m$ sin ciclos de longitud $\le m$; $r=\lfloor m/2\rfloor$ y $m\le2r+1$. Bien.
- **Lema 1.** Estacionariedad, entropía y extremos distintos: correctos.
- **Kostochka–Yancey.** Comprobado en el [arXiv:1209.1050](https://arxiv.org/abs/1209.1050), teorema 3: si $k\ge4$ y $G$ es $k$-crítico, $|E|\ge\frac{(k+1)(k-2)|V|-k(k-3)}{2(k-1)}$. Coincide.
- **Lema 2.** Convexidad ($f''=(x-2)/(x-1)^2\ge0$), $L(2)=0$, monotonía de $L(d)/d$, $d_k\in[k-1,k]$ y los pesos $\alpha_k$ y $1-\alpha_k$: correctos.
- **Lema 3.** $\Pr(A\mid C)\le\Pr(A)/\Pr(C)$, moda de la multinomial en $(S_a)$, número de resultados y monotonía de la binomial en $p$: todas las desigualdades van en el sentido debido. Los lazos cuentan como monocromáticos en los dos lados.
- **Lema 4.** Correcto también para $i=1$ y $i=2$ con el factor $1/(2i)$.
- **Borrado y cota de unión.** Las aristas monocromáticas tocan un vértice borrado: a lo sumo $(\delta+1)X$. Markov da probabilidad $\ge1/2$ y el suceso malo tiende a 0. Correcto.
- **Sucesiones de grados y paso a todo $n$.** Con $c=a/b$ basta $n$ múltiplo de $2b$; huecos acotados. Correcto, también si $c_k$ fuera entero.
- **Número cromático exacto.** Quitar un vértice lo baja a lo sumo en 1; añadir vértices aislados no lo cambia. Correcto.
- **$k\to\infty$ y $k>200$.** $Q_k>4(k-2)^2-3$ y $c_k<2k\log k$ bastan. Comprobado además hasta $k=3000$.
- **Traducción a $N_k(m)$.** Correcta: $1.533675$ y $4.463946$ para $k=4$.
- **Sección 4.** [Kostochka y Stiebitz (2000)](https://kostochk.web.illinois.edu/docs/2000/jctb2000Sti.pdf), teorema 1: grado medio al menos $2k-o(k)$ sin triángulos, y dicen que hay grafos $k$-críticos de girth arbitraria con grado medio a lo sumo $2(k-2)$. El texto lo cita bien.
- **Exoo y Goedgebeur** ([arXiv:1805.06713](https://arxiv.org/abs/1805.06713)). La frase sobre la cota de Moore y el orden 66 para girth 6 son fieles.

## Qué se ha ejecutado

Todo con `nice -n 19` y un solo hilo, desde una copia limpia en una carpeta temporal.

1. `verify_626.py`: salida 0, «ALL CHECKS PASSED», 9 s. Órdenes: 3.991E+8, 1.589E+15 y 2.000E+67 para $k=4$ y $m=10,20,100$.
2. `revision_adversarial_626.py` (propio, no importa nada del otro): salida 0, 20 s.

```
[ok] table, and every comparison for 4 <= k <= 3000
[ok] Kostochka-Yancey and Lemma 2 on 600 Hajos graphs (46 re-checked critical); min gap -0.0885
[ok] Lemma 3, q=3, 669 colour-size triples, S <= 60; max lhs/rhs = 8.62e-04
  i   simulated mean   exact expectation   Lemma 4 bound
  1        2.220            2.235               2.235
  2        5.015            4.976               5.002
  3       14.793           14.726              14.959
  4       48.428           48.860              50.420
  5      172.535          172.322             181.605
[ok] Lemma 4: 300 degree sequences exactly, and simulation (n=200)
  girth > 10:  3.3576E+8  (grado medio 5.98)
  girth > 20:  1.3367E+15 (grado medio 5.68)
  girth > 100: 1.7825E+67 (grado medio 5.47)
```

El hueco mínimo negativo del lema 2 es el término $\varepsilon_k(N)=O(1/N)$, como debe ser. Los órdenes explícitos salen algo menores que los anunciados porque se usa el término binomial exacto en vez de Chernoff: los del texto quedan confirmados. Lo que no se ha comprobado por cálculo es la no colorabilidad de un grafo concreto; descansa en la prueba.

## Novedad

- **Cota inferior $1/\log\nu_k$:** no la he encontrado enunciada. Sí hay una intermedia, $1/(2\log(k-1))$ (O1), y dos implícitas (O2). Los ingredientes son estándar (O3) y O4 está sin leer, así que «folklore» es una lectura razonable.
- **Cota superior $2/\log\Lambda_k$:** no he encontrado ningún enunciado mejor que $2/\log(k-2)$. Exoo y Goedgebeur (2019) dan la de Moore con grado mínimo $k-1$ como la mejor conocida para girth grande, y el teorema 3 de Kostochka y Yancey es posterior a los artículos clásicos. Es la parte más claramente nueva.
- **Zenodo:** tres preprints de diciembre de 2026 sobre el #626 ([24732927](https://zenodo.org/records/24732927), [24766066](https://zenodo.org/records/24766066), [24802060](https://zenodo.org/records/24802060)) reducen el problema a grafos hamiltonianos con expansión. Según sus resúmenes no cambian las constantes; no he leído los PDF.
- **GitHub:** Formal Conjectures, los dossiers de Left to Solve, el repositorio de [Lean4Human](https://github.com/lean4human/L4H-20261216-093724-F5B2-FixedChromaticMaximumGirthLimit) y una [propuesta de respuesta](https://github.com/CGandGameEngineLearner/goldbach-proofs/issues/7907) citan solo las cotas clásicas.
- **No consultado:** erdosproblems.com (no admite agentes), el texto de Kostochka 1988, el de Bollobás 1978 y los libros de Bollobás (*Extremal Graph Theory*, *Random Graphs*) y de Jensen y Toft. No puedo descartar que alguno contenga una cota del tipo $(Ck\log k)^{m}$, que ya daría $(1+o(1))/\log k$.

## Recomendación

Se puede enviar tras corregir O1 y O3 y mencionar O2 y O4. El enunciado honesto es: mejora la cota inferior en un factor asintótico 2 sobre $1/(2\log(k-1))$ (4 sobre la de Kostochka) y mejora la superior para cada $k$ fijo, sin cambiar su término principal cuando $k\to\infty$.

## Respuesta de la sesión (22-12-2026)

- O1, corregida: columna y cita de Treviño, comparaciones rehechas (factor 2 y no 4; cociente de 4 a 2; k = 4: de 6,3 a 3,5) y frase falsa retirada.
- O2, O3 y O4: citadas en el escrito. Bollobás 1978 sigue sin leerse (403) y se declara como tal.
- O5, O6 y O7: corregidas (alcance de «óptimo», comparación con (k−1)^{2m+1}, recorte del final común, redondeo hacia el lado seguro, encabezado del programa).
- `verify_626.py` se ha vuelto a ejecutar tras los cambios. La revisión se hizo sobre la versión anterior de los textos.
