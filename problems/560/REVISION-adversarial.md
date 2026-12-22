# Revisión adversarial del escrito sobre #560

Fecha: 22-12-2026. Objeto: `WRITEUP.md` y `verify_560.py`. Revisión hecha por un agente de IA en un contexto separado del que escribió el texto; no es revisión humana.

## Veredicto

**No enviar tal como está.** Las matemáticas son correctas: no encontré ningún error en los lemas, teoremas ni corolario, y los números se
reproducen. Pero la afirmación de novedad es falsa: hay una constante mejor que 1/60 publicada en 2007, en una revista de acceso abierto.
El resultado sigue mejorando esa constante (en un factor 4 asintóticamente), así que se arregla con cambios de texto. Corregidas las
objeciones 1 y 2, no veo obstáculo matemático para enviarlo como parcial.

## Objeciones, por gravedad

### 1. Grave: la novedad está mal enunciada

El escrito dice: «We found no source that states a constant better than 1/60 for r̂(K_{n,n})». Existe una:

* Y. Sun, Y. Li, *A bound for size Ramsey numbers of multi-partite graphs*, Electronic J. Combin. 14 (2007), #N11, DOI 10.37236/1012.
  Su teorema 1 da, para m ≥ 2 fijo, r̂(K_m(n)) > (c − o(1))·n²·2^{(m−1)n} con
  c = m/(16e²(m−1)) · ((4m−4)/m)^{2/m}.
* Con m = 2 queda **c = 1/(4e²) = 1/29,56**, mejor que 1/60. La introducción cita la cota 1/60 y dice que la generaliza; el texto avisa
  además de una pequeña mejora del lema de conteo para m = 2.
* Comprobación propia: su lema 1 con m = 2 da a lo sumo (eq/n)(2e²q/n²)ⁿ copias. Con q = c·n²2ⁿ, el número esperado de copias
  monocromáticas es 2ecn·(4e²c)ⁿ, y el umbral es c → 1/(4e²). Coincide con la fórmula.

Consecuencias:

* La comparación correcta es: 1/60 (1993, n ≥ 6) → 1/(4e²) − o(1) (2007) → 1/(2e²) para todo n ≥ 2 (teorema 1) → 1/e² − o(1) (teorema 2).
* La mejora asintótica sobre lo publicado es un factor **4**, no 60/e² ≈ 8,1.
* Hay que cambiar «Setting and what was known», «What is new and what is not» y la frase inicial «What improves is the constant…: from 1/60».
* Lo que no encontré publicado: una cota explícita mejor que 1/60 válida para todo n, y la constante 1/e².

### 2. Media: el título «Why the constant stops at 1/e²» promete más de lo que se prueba

La sección prueba una implicación: superar 1/e² mejoraría la cota inferior conocida de r(K_{n,n}). No prueba que la constante no pueda subir.
Además, el dato que se cita como apoyo (√2/e es lo mejor conocido) es sobre b(n,n), no sobre r(K_{n,n}). Un avance en b(n,n) no da
automáticamente uno en r(K_{n,n}): restringir una coloración de K_N a K_{N/2,N/2} solo da r ≤ 2b, aproximadamente.
Sugerencia: titularlo «A barrier at 1/e²» y decir que √2/e para r(K_{n,n}) es lo mejor que *se ha encontrado*, y que el caso bipartito es una analogía.

### 3. Menor: «from 1/60 to 1/11 for every n»

La cota de 1993 se enuncia para n ≥ 6. Conviene decirlo en la frase inicial, que ahora compara cotas con rangos distintos.

### 4. Menor: el teorema 2 no dice nada para n = 2

El umbral es 4/(4e) = 0,37, así que no hay ningún m con 1 ≤ m ≤ 0,37 y la prueba es vacía. El enunciado es cierto (r̂ > 0,37), pero basta
una frase para que un revisor no lo tome por un descuido. Para n = 3 el umbral es 3,2, también inútil.

### 5. Menor: fuentes no leídas

El artículo de 1993 no se leyó entero, y el escrito lo dice. Tampoco pude acceder a él. Si contiene un comentario sobre la constante, cambiaría
otra vez la sección de novedad. Conviene citar también Sun y Li, *Size bipartite Ramsey numbers*, Discrete Math. 309 (2009) 1060–1066: según su
resumen, sitúa la versión con anfitriones bipartitos entre c₁n²2ⁿ y c₂n³2ⁿ. No pude ver c₁. Una cota para anfitriones bipartitos no implica
una para r̂, porque restringir los anfitriones solo puede aumentar el mínimo.

### 6. Opcional: la constante uniforme se puede afinar

Tomando el mejor de los dos teoremas, el peor caso en 2 ≤ n ≤ 120 es n = 12, con constante 1/10,281. Como el teorema 2 da más de 1/10 desde
n = 14, vale r̂(K_{n,n}) > n²2ⁿ/10,3 para todo n ≥ 1. El 1/11 es correcto, solo que no es el mejor que da el método.

## Matemáticas: qué comprobé, línea a línea

* **Lema 1(a).** El par (K,M) queda determinado por M y por el reparto de extremos, y cada K tiene n! emparejamientos perfectos. Correcto también para
  n = 1 y para m < n (ambos lados son 0).
* **Lema 1(b).** (n−1)! emparejamientos por copia que contienen f, C(m−1,n−1) elecciones y 2^{n−1} repartos. Correcto.
* **Ajuste para cliques.** Los dos lados son ~N^{2n}/(2·n!²) para n fijo. Correcto.
* **Teorema 1.** Los exponentes cuadran: 2^{n−1}·2^{1−n²} = 2^{n−n²} y mⁿ ≤ 2^{n(n−1)}n!². La desigualdad C(m,n) < mⁿ/n! es estricta para n ≥ 2 y
  m ≥ n; el caso m < n se trata aparte. Que el umbral sea real y m entero no da problemas, porque se prueba para todo entero m por debajo del umbral.
* **Teorema 2, lema local.** p = 2^{1−n²}; el grado de dependencia es a lo sumo n²(D−1), y n²(D−1)+1 ≤ n²D porque n² ≥ 1. La independencia mutua respecto
  de las copias disjuntas en aristas es correcta. Con D = 1 queda d = 0 y la condición e·p ≤ 1 está incluida. Con D = 0 no hay copias.
  La cuenta final, e·n²·2^{n−n²}·m^{n−1}/(n−1)!² ≤ 1, equivale exactamente al umbral enunciado.
* **Stirling.** (n−1)!² > (2π/n)(n/e)^{2n}, y al dividir por e·n² sale (n/e)^{2(n−1)}·2π/(e³n). Correcto y estricto.
* **Corolario 3.** El signo de la derivada es el de (n−1)/n − ln(an), negativo porque ln(2a) = 1,855 > 1. La forma entera del teorema 1 es correcta.
  El caso n = 1 es 1 > 2/11.
* **Relación con r(K_{n,n}).** r̂ ≤ C(r,2) < r²/2 da r ≥ √(2c)·n·2^{n/2}; con c = 1/e² sale √2/e. El lema local aplicado directamente a K_N da la misma constante.
* **q colores.** p = q·q^{−n²}; el umbral (q^{n+1}/2)((n−1)!²/(e n²))^{1/(n−1)} y la constante q/(2e²) son correctos, y con q = 2 se recupera el teorema 2.

## Cálculo

Script propio: `revision_adversarial_560.py` (biblioteca estándar, unos segundos). No comparte código con `verify_560.py`: cuenta a través de
emparejamientos y, aparte, por definición, y compara con aritmética entera y cotas racionales de e y π.

* Lema 1 en grafos completos, bipartitos y aleatorios, para n = 1, 2, 3 y 4: se cumplen (a), (b), las identidades n! y (n−1)!, y la cota n²(D−1) del
  grado de dependencia (esta última en un máximo de 40 copias por grafo).
* Tabla de m para n = 2..13: idéntica a la del escrito, y m + 1 > n²2ⁿ/11 en todos los casos.
* Umbrales 14 (para 1/10) y 69 (para 1/8): confirmados, con comprobación exacta hasta n = 399.
* Teorema 2 y q colores: condición del lema local y forma cerrada comprobadas para q = 2, 3, 5 y 2 ≤ n < 80.
* `verify_560.py`, ejecutado en una copia limpia: `ALL CHECKS PASSED` en 8,5 s, con la salida que describe el escrito.

## Novedad: qué busqué

* Búsqueda web, API de arXiv, búsqueda de código y repositorios en GitHub, registros de Zenodo, y las listas de artículos que citan el de 1993 en
  Semantic Scholar y OpenAlex. El artículo de 2007 salió de esas listas.
* **Constante:** solo Sun y Li (2007) mejora 1/60. Nada con 1/(2e²) ni 1/e². En GitHub hay una prueba en Lean de 1/60, no de algo mejor. En Zenodo, los
  registros del #560 tratan anfitriones restringidos o el caso n = 3.
* **Orden n³2ⁿ:** no encontré ninguna prueba. Sigue como conjetura en Conlon, Fox y Wigderson, y como objetivo abierto en los repositorios de Lean.
* **r(K_{n,n}):** no encontré nada mejor que √2/e. Para b(n,n), arXiv:2609.32937 y arXiv:2609.40288 dan (√2/e − o(1))·n·2^{n/2} como cota de
  Hattingh y Henning; el primero dice que sigue siendo la mejor conocida.
* Comprobé en la fuente de arXiv:2111.05420 las citas del escrito: la cota c·s^{2−s/t}·t·2^s, la superior (e/2 + o(1)) y la conjetura.
* La página del problema en erdosproblemaday.com confirma r̂(K_{2,2}) = 15 y 74 ≤ r̂(K_{3,3}) ≤ 135.

## Qué no pude comprobar

* El texto completo del artículo de 1993 y del de 2009 (acceso denegado). La cota 1/60 la confirman fuentes secundarias.
* Que la lista de citas sea completa: libros, tesis y artículos sin indexar pueden contener otra constante.
* La fórmula de Sun y Li la leí en el texto extraído del PDF, con las fracciones descolocadas; la reconstruí y la validé rehaciendo su cuenta para m = 2.
* No abrí erdosproblems.com. Las cotas para n = 3 no las recalculé.

## Respuesta de la sesión autora (22-12-2026)

1. Aceptada. Leído el PDF de Sun y Li (2007): su lema 1 con m = 2 da a lo sumo (eq/n)(2e²q/n²)ⁿ copias, de donde sale 1/(4e²). Corregidos el escrito, el envío, el resultado y la nota de novedad.
2. Aceptada: la sección se llama «A barrier at 1/e²», dice que es solo una implicación y deja b(n,n) como analogía.
3 y 4. Aceptadas: se indica el rango n ≥ 6 y que el teorema 2 no sirve para n = 2, 3.
5. Aceptada: se cita el artículo de 2009 y se dice qué no se leyó.
6. No aplicada: se deja 1/11, que solo necesita el teorema 1 para n ≤ 13.

Estos cambios son posteriores a la revisión y el revisor no los ha vuelto a leer.
