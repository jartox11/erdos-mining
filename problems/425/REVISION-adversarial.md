# Revisión adversarial — #425, tabla de F_3(n) para n ≤ 83

Fecha: 22-12-2026. Revisor con programas propios, escritos antes de leer los de la entrega.

## Veredicto

**La tabla es correcta en todo su rango (n = 1…83), hasta donde he podido comprobar.** Las 24 cotas superiores que hacen falta
(finales de meseta de longitud mayor que 1) salen iguales con un programa independiente. No hay errores en las reducciones de
`f3_search.c` ni en las cláusulas de `check.py`. Los defectos son de alcance de `check.py` y de documentación.

## 1. Qué cotas superiores hacen falta

F(n−1) ≤ F(n) ≤ F(n−1)+1, así que bastan los testigos de cada salto y la cota en el final de cada meseta de longitud > 1:
6, 8, 10, 12, 15, 18, 22, 24, 28, 36, 39, 42, 46, 48, 52, 54, 58, 60, 66, 70, 72, 78, 80 y **82**.
El 82 (meseta 81–82) faltaba en la lista de objetivos que recibí; `check.py` sí lo trata como final de meseta.

## 2. Programas propios (`review/`)

| Programa | Método | Reducciones por simetría o normalización |
|---|---|---|
| `rev_brute.c` | enumeración con la definición literal (productos de todos los tríos) | ninguna |
| `rev_dolls.c` | muñecas rusas elemento a elemento y grafo de conflictos dinámico, con cota por recubrimiento de cliques | ninguna; solo aparta los primos > n/2, que no están en ninguna relación |
| `rev_blocks.c` | el mismo grafo y las mismas cotas, por bloques para p² > n | múltiplo solitario (cuenta 1 y no entra en el estado) e intercambio de primos, en el orden contrario al de la entrega |
| `rev_blocks.js` | traducción de `rev_blocks.c` a JavaScript | las mismas |

`rev_blocks` comparte con la entrega los dos lemas (múltiplo solitario e intercambio), que he demostrado aparte; no comparte código,
cotas ni forma de ramificar. `rev_dolls` no usa ninguno de los dos.

### Rangos confirmados (todos coinciden con `table.json`)

| Método | n |
|---|---|
| Fuerza bruta con la definición | 1–34, todos |
| `rev_dolls` (sin normalizar) | 5–54, todos; 58, 60 y 66 |
| `rev_blocks` (C) | 5–58, todos; 60, 66, 70, 72, 78, 80 y 82 |
| `rev_blocks` (JavaScript) | 8, 20, 34, 42, 48, 54, 58, 60, 66, 80 y 82 |
| CNF de la entrega, con CaDiCaL 1.9.5 | 36, 39, 42, 46, 48, 52, 54, 58, 60 y 66: insatisfacible para F(n)+1 y satisfacible para F(n) |

- Valores obtenidos: F(54)=24, F(58)=25, F(60)=26, F(66)=27, F(70)=29, F(72)=30, F(78)=31, F(80)=32, F(82)=33.
- F(83)=34 se sigue de F(82)=33 y del testigo de la entrega.
- **Las cotas de 70, 72, 78, 80 y 82 dependen de los lemas de normalización en los dos programas**; hasta 66 hay confirmación sin ellos.
- Las versiones en C y JavaScript dan el mismo número de nodos en todos los n comunes (43 916 672 en n = 80; 20 329 111 en n = 82).
- En n = 54, los óptimos parciales por bloque de `rev_dolls` y `rev_blocks` coinciden.
- Todos los conjuntos que devuelven `rev_dolls` y `rev_blocks` se han comprobado con la definición.
- La ejecución CNF no guardó pruebas DRAT: es una segunda opinión del resolutor, no un certificado.

## 3. Auditoría de `f3_search.c`: sin errores

- **Forma disjunta** (|A| ≥ 5): correcta. Contrastada además con 300 000 subconjuntos aleatorios. Para n < 5 el programa no se usa.
- **Bloques y cota G[b−1]**: G[b−1] es el óptimo exacto con los primos menores y acota lo que falta. Correcto.
- **Múltiplo solitario → p**: un múltiplo único de p no está en ninguna relación, porque p dividiría un solo lado. Correcto.
- **Intercambio de primos**: con p² > n los múltiplos son cp con c < p, así que el intercambio es una permutación de {1..n} que conserva las
  relaciones. Imponer orden entre consecutivos basta.
- **Combinación**: el intercambio lleva «p solo» a «q solo», y las dos normalizaciones se pueden imponer a la vez.
- **Parada temprana**: el objetivo G[b−1] + tamaño del bloque es una cota trivial válida.
- **Marcas P2/P3**: `add` evita toda colisión antes de marcar y `del` borra justo lo marcado.
- **Tamaños y desbordamiento**: hasta n = 95 los productos no pasan de 95·94·93 = 830 490, frente a 27 000 000 posiciones. Las máscaras usan
  como mucho el bit 8. Ejecutado con detectores de errores de memoria y de comportamiento indefinido para n = 5–50 completo y 20 s de n = 95: sin avisos.
- El registro `search_log.txt` coincide con la tabla en 5–83 y sus conjuntos cumplen la definición.

## 4. Auditoría de `check.py`: cláusulas y codificación correctas

- `normal_clauses`: demostradas para todo conjunto máximo de suma mínima. Comprobadas también para n = 8–36, enumerando **todos** los máximos:
  0 violaciones. Con un solo elemento posible, la cláusula se reduce a «p ∈ A», que es correcto.
- `at_least`: exacta para todas las asignaciones con n ≤ 7 y todo k.
- `check_relation`: acepta solo 4 o 6 enteros distintos en rango con dos mitades de igual producto. Usar un subconjunto de relaciones es seguro.
- `search` y `brute`: correctos.

### Mutaciones (sobre una copia)

| Alteración | Resultado |
|---|---|
| Testigo con un elemento cambiado, fuera de rango o quitado | falla (bien) |
| F(37) o F(36) alterados; F(83) = 35 | falla (bien) |
| Relación falsa de 4 o de 6, repetida, fuera de rango o de 5 elementos | falla (bien) |
| **F(83) = 33 (demasiado bajo)** | **pasa** |
| **F(79)…F(83) rebajados en 1 de forma coherente** | **pasa** |
| **Relaciones de n = 54 vaciadas** | **pasa** |
| **Testigo alterado, con `python -O`** | **pasa** |

## 5. Defectos

**Graves:** ninguno.

**Medios**
1. `check.py` termina con «ALL CHECKS PASSED» aunque un valor de n > 66 sea demasiado bajo. Avisa de que esas cotas descansan en `f3_search.c`,
   pero no las compara con `search_log.txt`. Arreglo: leer el registro y exigir que coincida.
2. Para 46 ≤ n ≤ 66 solo dice «N relations valid». No avisa de que la cota exige refutar el CNF, y un archivo de relaciones vacío pasa.
   Arreglo: decirlo en la salida y fijar la huella SHA-256 de cada CNF o archivo de relaciones.

**Leves**
3. Todas las comprobaciones son `assert`: con `python -O` desaparecen. Arreglo: usar excepciones o rechazar `-O`.
4. `WRITEUP.md` es aún un borrador: quedan marcadores `@N@`, `@TABLE@`, `@JUMPS@`, `@MAXEX@` y `@LEVELS@`. El exceso máximo F_3(n) − π(n) es 11.
5. `WRITEUP.md` cita `results/drat_log.txt`, que no estaba en la carpeta al revisar. No he podido comprobar las pruebas DRAT.
6. El comentario de `f3_search.c` dice «n>=8» para la equivalencia; vale desde n = 5.

## 6. Límites de esta revisión

- No es una prueba formal: por encima de 66 la confirmación consiste en dos programas de búsqueda distintos que comparten dos lemas.
- No se ha revisado la novedad ni las citas externas.
- Hubo un corte de la máquina de cálculo; lo que quedó a medias se repitió entero. Solo se citan ejecuciones terminadas.

## Adenda (sesión autora, tras la revisión)

- Defectos 1–6 corregidos: `check.py` compara la tabla con `search_log.txt`, exige el paso +1 en cada primo, fija la SHA-256 de cada CNF
  contra `drat_log.txt`, dice qué cotas no comprueba él mismo y ya no usa `assert`; los textos están completos. Las mutaciones que
  antes pasaban (valores rebajados, relaciones vaciadas) ahora fallan, también F(97) rebajado.
- La tabla revisada llegaba a 83. Después se amplió a 97 con `f3_search.c`, y la sesión autora ejecutó `review/rev_blocks.c` en los finales de
  meseta nuevos: F(88)=34, F(94)=35, F(96)=36, iguales. Para pasar de n = 95 se subieron dos tamaños de tabla del programa
  (MX de 96 a 112 y pares por producto de 8 a 16); con el cambio, n = 60 da el mismo valor que antes.
- `drat_log.txt`: las diez pruebas verificadas con drat-trim.
