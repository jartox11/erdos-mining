# Revisión adversarial del #530 (17 reales sin Sidon de 6 ⇒ progresión; ℓ(18) = 6)

Fecha: 22-12-2026. Revisor: otro agente de IA (Claude), distinto del que escribió la demostración. No es una revisión
humana ni una formalización.

**Veredicto: el resultado se sostiene. Ninguna objeción grave; cuatro menores, de redacción.** Un segundo programa,
escrito aparte, llega al mismo resultado para N = 17 y prueba además N = 18 directamente, sin pasar por el corolario.

## 1. Verificador independiente (`independent530.py`)

Python, solo biblioteca estándar, enteros exactos de precisión arbitraria. Qué cambia respecto a `search530.js`:

| punto | `search530.js` | `independent530.py` |
|---|---|---|
| formas lineales | vectores de valores en los rayos | un solo entero con campos de 64 bits; suma, igualdad y signo son operaciones enteras |
| corte del cono | doble descripción con test de adyacencia | todos los pares positivo × negativo; después se quitan los generadores redundantes (dejar alguno no afectaría a la corrección) |
| coincidencias | diferencias x_a − x_b = x_c − x_d | solo x_i + x_l = x_j + x_k con i < j ≤ k < l |
| subconjuntos de Sidon | listas de índices, se recalculan | máscaras de bits, filtradas por las relaciones que valen |
| poda de candidatos | relaciones posibles en el cono | además usa las relaciones ya excluidas |
| poda extra | no | v no puede ser el siguiente si menos de N − n − 1 candidatos pueden superarlo |

Lo que **no** es independiente: comparte el esquema (de izquierda a derecha, alrededor del Sidon voraz T) y se escribió
después de leer el otro programa. Por eso ese esquema se revisó a mano (apartado 3) y contra fuerza bruta (apartado 2).

| K | N | nodos | supervivientes | tiempo |
|---|---|---|---|---|
| 4 | 6 | 25 | 1, la progresión | < 1 s |
| 4 | 7 | 13 | 0 | < 1 s |
| 5 | 11 | 1.712 | 1, la progresión | < 1 s |
| 5 | 12 | 1.161 | 0 | < 1 s |
| **6** | **17** | **1.353.357** | **1, (0, 1, …, 16)** | 131 s con 4 procesos (372 s de CPU) |
| **6** | **18** | **1.196.677** | **0** | 95 s con 4 procesos (279 s de CPU) |

La salida de K = 6, N = 17 está en `results/independent_K6_N17.txt`. La de N = 18 no se guardó en la carpeta; se repite con
`python independent530.py 6 18 4`. Coordenada máxima en los cortes: 118; máximo de generadores: 8 (igual que el otro programa).

## 2. Contrastes

Con N = 17 solo hay un superviviente, así que un programa que perdiera casos podría pasar inadvertido. Por eso se compararon
casos con muchos supervivientes.

1. **Listas completas, K = 6.** N = 16: 17 conjuntos en ambos programas, los mismos. N = 15: 180 en ambos, los mismos.
   Las dos listas son cerradas por reflexión, como debe ser (ninguno de los programas usa esa simetría).
2. **Contra fuerza bruta.** Una tercera búsqueda, sin conos, lista los conjuntos enteros con mínimo 0 y mcd 1: en {0,…,23}
   para N = 16 salen los mismos 17; en {0,…,22} para N = 15, los mismos 180. Las ventanas contienen todos los
   supervivientes (longitud máxima 17 y 22).
3. **Familias con parámetros.** (K, N) = (3,3), (4,4), (4,5), (5,5), (5,9), (5,10), (5,11), (5,12): listas idénticas, rayos
   incluidos. En (5,6), (5,7) y (5,8) difieren en 1, 17 y 1 entradas. Se comprobó con fracciones exactas que las 19 son
   conjuntos sueltos contenidos en una familia que el otro programa sí da: es distinto orden de ramificación, no pérdida.
4. **Rutina `cut`.** 1.500 conos al azar (2 a 4 parámetros, hasta 5 igualdades sucesivas) contra la enumeración ingenua de
   rayos extremos: 0 discrepancias. Los cortes estrictos (h > 0) no entran en esta prueba; los cubren los puntos 1 a 3.
5. **Búsqueda de contraejemplos.** Escalada aleatoria que minimiza el número de Sidon de 6 elementos. En enteros, 104
   intentos con N = 17: 77 llegan a cero y los 77 son progresiones. Con N = 16 encuentra 131 veces conjuntos que no son
   progresiones, así que el método tiene capacidad de detectarlos. En conjuntos de ℤ² y ℤ³ proyectados a ℤ (44 intentos
   con N = 17) nunca baja de 330 subconjuntos de Sidon. Es un indicio, no una prueba.

## 3. Revisión del argumento

- **Fact 1.** Correcto. El interior relativo son las combinaciones positivas de todos los rayos extremos, y tras cortar por
  h = 0 con h de ambos signos sigue siendo la intersección. Los parámetros pueden ser reales cualesquiera: solo se usan signos.
- **Adyacencia.** El criterio es válido para la lista de rayos extremos sin repetidos, que es lo que `cut` mantiene. La fila
  nueva en el corte estricto no altera el test: ningún par positivo/negativo la tiene activa.
- **Fact 2.** Correcto, incluido s = s′ (2s = x + u).
- **Paso A.** Los índices a < c, b < d cubren todas las coincidencias, también las que comparten un punto (a = d, es decir,
  progresiones de tres términos). Dos diferencias iguales con un extremo común en el mismo lado son la misma.
- **Exclusiones.** En la rama i se excluyen h₁,…,h_{i−1}: cada A cae en la primera que se anula. Descartar formas
  proporcionales a una excluida es correcto. Que T siga siendo Sidon queda garantizado por las relaciones excluidas al
  añadir cada elemento.
- **Paso B.** Formas distintas pueden tomar el mismo valor en un A concreto; entonces A aparece en varias ramas, sin perderse.
  Una forma idéntica a x_n se descarta bien, porque los elementos son distintos.
- **Paso C.** El recuento es correcto: elementos distintos exigen formas distintas, y una forma descartada no puede ser
  elemento de A en ningún punto del cono. Solo se cuenta con |T| = K − 1; con |T| < K − 1 se conserva siempre la rama libre.
- **Desbordamientos.** Medido en una copia instrumentada: coordenada máxima 118 (también en las filas añadidas sin corte) y
  producto máximo en `sameUpToScale` 800. Muy lejos de 2⁵³.
- **Claves de memo.** Base 32 con índices ≤ 16: sin colisiones. Las máscaras de 32 bits bastan para n ≤ 17.
- **Reparto en shards.** Cada tarea de n = 7 va a exactamente un shard; con 4 shards en vez de 32 salen el mismo total y el
  mismo superviviente. Si un shard falla, no se imprime PASS y el código de salida es 1.
- **Corolario.** Correcto: 0, 1, 4, 10, 12, 17 es de Sidon y las dos progresiones comparten 16 términos. La cota superior
  hasta N = 25 y el recíproco del teorema también (`check530.py`: 5, 6 y 6 para 17, 18 y 25 enteros seguidos).
- **Grupos abelianos sin torsión.** Correcto: la inmersión de ℤʳ en ℝ es un homomorfismo inyectivo, conserva las relaciones en
  ambos sentidos y también «ser progresión». Para la cota superior el grupo debe ser no trivial.
- **Trabajo previo.** Se leyó el README del repositorio citado: los valores para N ≤ 17, las cotas para 18–25, la unicidad con
  6 y 11, la búsqueda en {0,…,60} y la estimación de casos están bien atribuidos. No se revisó de nuevo la novedad.

## 4. Objeciones

**Graves:** ninguna.

**Menores:**

1. *Número de estados.* 2.360.536 cuenta dos veces los 7.693 estados donde se reparte el trabajo (al recogerlos y al
   reanudarlos). Los distintos son 2.352.843. O se corrige, o se dice «contando dos veces los del reparto».
2. *Desbordamiento.* «The program stops with an error if any product exceeds 2⁵²» no es exacto: solo lo vigila `cut`, no
   los productos de `sameUpToScale` ni las sumas al añadir filas. Es inocuo (máximo real 800), pero la frase debe ajustarse.
3. *Alcance de `--follow`.* Comprueba que no se pierde una rama por conjunto, tomando N igual a su tamaño; no comprueba que
   la lista final sea completa. Las comparaciones del apartado 2 cubren ese hueco y conviene citarlas.
4. *Frase final de la demostración.* «are therefore exactly among those of the final states» es ambigua. Lo que se
   demuestra y se necesita es la inclusión: todo A con la propiedad pertenece a algún estado final.

## 5. Límites de esta revisión

La demostración sigue dependiendo de ordenador. Los dos programas comparten el esquema general y ninguno está verificado
formalmente. Los programas auxiliares del apartado 2 y la copia instrumentada fueron desechables y no se incluyen.

---
*Nota del autor, posterior a la revisión:* las cuatro objeciones menores están corregidas en `WRITEUP.md` y `SUBMISSION.md`, y la
salida de K = 6, N = 18 se guardó después en `results/independent_K6_N18.txt`.
