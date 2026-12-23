# Revisión adversarial de WRITEUP.md (Erdős #177)

Fecha: 23 de diciembre de 2026. Revisión hecha por un agente de IA; ninguna persona ha comprobado las matemáticas.

## Veredicto

* **Matemáticas: correctas.** No he podido romper el teorema, los corolarios 1 a 3 ni el ejemplo. Hay una frase falsa en la
  demostración, que se arregla cambiando unas palabras, y dos huecos en la observación final (Remark), que no afecta a los resultados.
* **Novedad: la desigualdad (1) y las constantes 1/√3 y 1 no las he encontrado publicadas.** Pero la frase «I found no explicit constant for this
  version of the problem» **hay que corregirla**: existe una, 1/100, en una demostración Lean pública, y las constantes clásicas para N^{1/4} se
  trasladan a esta versión. Todas las que he visto son bastante peores que 1/√3.
* **No he podido leer** Roth (1964) ni Beck–Spencer (1984): el servidor de los PDF devolvió 403. La reserva que ya hace el texto sobre ambos debe quedarse.

## 1. Errores y puntos débiles, por gravedad

### Graves
Ninguno.

### Medios (corregir antes de publicar)

**M1. Sección 4, «I found no explicit constant for this version of the problem in the sources I could read».**
El repositorio público `lefttosolve2/open-math-agents`, archivo `proofs/erdos-177.lean`, teorema `lower`, demuestra justo la forma del corolario 1 con c = 1/100:
para todo f y todo M ≥ 1 hay d ≤ M para el que falla la cota (1/100)√M. El enunciado solo dice «existe c > 0»; el 1/100 está en la demostración. Hay que citarlo
y decir que 1/√3 ≈ 0,577 lo mejora. También conviene citar las constantes clásicas de la sección 3.

**M2. Sección 2, primer párrafo: «All quantities averaged below are bounded in terms of N».** Es falso para (T(x) − c)², que está acotado por D(d)²/4, y D(d) depende de f,
no solo de N. Por lo mismo, el error de desplazamiento no es O_N(1/X), sino O_{N,f}(1/X). No daña la prueba, porque N y f están fijos cuando X → ∞ y D(d) < ∞.
Arreglo: «bounded in terms of N and max_{d<N} D(d)».

### Leves

**L1. Remark, «steps 2 and 3 prove Σ (N−d) csc²(πdθ) ≥ N(N²−1)/6».** Falta un paso. Los pasos 2 y 3 acotan Σ_d (N−d)(4/N²) Σ_m (N−m) sin²(πmdθ)/sin²(πdθ). Para pasar a csc² hace falta
(4/N²) Σ_m (N−m) sin²(πmα) = 1 − |Σ_{j<N} e(jα)|²/N² ≤ 1. Es una línea, pero no está. La desigualdad es cierta, y hay igualdad en θ = k/p con N = p.

**L2. Remark, «Step 1 is D(d)² ≥ ∫ csc²(πdθ) dμ(θ), with μ the spectral measure of f».** No es literal por tres motivos. (a) Los promedios r(n) pueden no converger: μ solo existe tras pasar a una subsucesión.
(b) El paso 1, con N fijo, da la integral con el factor 1 − |Σ e(jdθ)|²/N²; para quitarlo hay que tomar una ventana interior de longitud L → ∞, independiente de N, y usar Fatou.
(c) Hay que descartar masa de μ donde dθ es entero (se sigue de D(d) < ∞). El hecho es cierto, incluso con Q(D(d)) en lugar de D(d)².

**L3. Remark, última frase.** Es correcta para «this pair of facts», pero puede despistar: si N = p es impar, el propio teorema ya mejora el corolario 1. Con el término extra,
max_{d<N} Q(D(d)) ≥ ((N+1)/3)(1 + (N−2)/N²). La mejora tiende a 1/3 y no cambia la constante 1/√3.

**L4. Sección 4, casos pequeños: «they include the Example above and stronger small cases (for instance D ≤ 2 already forces m ≤ 3)».** Lo del paréntesis no es más fuerte: es el propio Example.
Los casos más fuertes de ese repositorio son D ≤ 3 ⇒ m ≤ 4 y D ≤ 4 ⇒ m ≤ 7. Conviene decir que para m pequeño el teorema es mucho más débil: con D ≤ 3, el corolario 1 solo da m ≤ 25.

**L5. Sección 5.** «2046 words … and N ≤ 8» suena a más de lo que es para (1): solo 494 de los 2046·7 = 14322 pares (palabra, N) tienen todos los D(d) finitos. En los demás, (1) se cumple porque
el lado izquierdo es infinito. Las 400 palabras antiperiódicas aportan otros 2727 pares no triviales. Debería decirse.

### Comprobado y correcto
* **Punto medio único por clase.** Las sumas parciales T de una clase difieren entre sí en sumas de progresiones, así que caben en un intervalo de extremos enteros y longitud h. Si una clase oscila menos, vale cualquier intervalo que las contenga.
* **Signos y varianza.** S_i(x) = T(x+id) − T(x) es correcto. La varianza no cambia al trasladar y no supera el momento de orden 2 respecto de c.
* **h par.** c es entero y T cambia de paridad en cada paso. La mitad de los términos cumple |T−c| ≤ h/2 y la otra mitad |T−c| ≤ h/2 − 1. La media sale (h²−2h+2)/4. El caso h = 0 no se da.
* **Identidades.** c_k = C(N−k+1, 3), Σ c_k = C(N+1, 4) y C(N+1, 4) = C(N+1, 3)(N−2)/4. El total (N²/4)C(N+1, 3) + δC(N+1, 4) es correcto.
* **Rango de d.** Solo se usan correlaciones r(kd) con k ≤ N−2 y d ≤ N−1, un número finito con N fijo. No se sale de donde los promedios están controlados. En el paso 3 se intercambian los papeles: d hace de índice y k de diferencia, y eso es legítimo para cada k.
* **Término extra para N impar.** Vale 4C(N+1, 4)/N² ~ N²/6, y basta para vencer el O(N) del corolario 2.
* **Corolario 2.** El caso D(d₁) = ∞ está bien: da infinitos múltiplos con D = ∞. Q es entero, así que la negación de «Q ≥ d+1 infinitas veces» es «Q ≤ d desde un d₀».
* **Corolario 3.** Correcto. Solo da √d, no √(qd), y el texto no pretende más.
* **Ejemplo.** 10·2 = 20 < 20 + 60/25. Q(1) = 1 y Q(2) = 2, así que vale para D ≤ 2.

## 2. Comprobación independiente

`independent177.py` se escribió antes de abrir `check177.py`, aunque después de leer WRITEUP.md, demostración incluida. Usa solo la biblioteca estándar y aritmética exacta, y tarda unos 4 s.

Prueba **solo la desigualdad final (1), con el término extra para N impar**, en palabras periódicas con todos los D(d) finitos para d < N:
* D(d) rápido contra la definición por fuerza bruta;
* todas las palabras antiperiódicas de semiperiodo P = 1, 2, 4, 6, 8, 10 y 12, y todas las palabras de suma cero y periodo par ≤ 12;
* búsqueda local que minimiza (izquierda − derecha), con N hasta 31.

No prueba el paso 1 por separado, ni palabras no periódicas, ni los corolarios 2 y 3. Salida real (abreviada en la tabla final):

```
D(d) fast = brute force: 1170 cases
exhaustive part: inequalities tested 35902
plus all balanced words of period <= 12: 37808
search P= 8 N=13: min slack 3163/13, left/right = 1.628
search P=16 N= 9: min slack 5768/27, left/right = 2.639
search P=24 N= 9: min slack 6173/27, left/right = 2.754
search P=16 N=16: min slack 1152, left/right = 2.694
search P=24 N=16: min slack 320, left/right = 1.471
search P=40 N=16: min slack 1792, left/right = 3.635
search P=16 N=25: min slack 73383/25, left/right = 2.089
search P=32 N=25: min slack 163608/25, left/right = 3.428
search P=48 N=31: min slack 467893/31, left/right = 3.954
total inequalities tested: 348453 - no counterexample
smallest slack found for each N (all D(d) finite, d < N):
  N= 2  slack=0          left/right=1.000  (exh P=1)
  N= 3  slack=5/9        left/right=1.125  (exh P=2)
  N= 4  slack=0          left/right=1.000  (exh P=2)
  N= 5  slack=63/5       left/right=1.562  (exh P=4)
  N= 6  slack=25         left/right=1.714  (exh P=4)
  N= 7  slack=177/7      left/right=1.410  (exh P=4)
  N= 8  slack=32         left/right=1.381  (exh P=4)
  ...
  N=16  slack=320        left/right=1.471  (exh P=8)
```

* **Hay igualdad en N = 2 y N = 4** (en N = 4, con D = 2, 1, 2 y la palabra ++−−: 3·2 + 2·1 + 1·2 = 10 = C(5, 3)). Esos casos detectarían un error en Q(1), en Q(2) o en el lado derecho para N par.
* Para N ≥ 5 no he encontrado nada por debajo de 1,38 veces el lado derecho. Ahí la prueba numérica es poco exigente, y las búsquedas con P grande son claramente flojas.
* Aparte, en coma flotante y sin guardar el programa: Σ_{d<N}(N−d)csc²(πdθ) dividido por N(N²−1)/6, para 2 ≤ N < 60 y 3000 valores de θ por cada N. Mínimo observado: 1,00000000003.

**Qué prueba `check177.py`** (ejecutado: pasa en 1,3 s): las identidades para N ≤ 300; el paso 1; la cadena «Σ(N−d)·4·E Var ≥ lado derecho» y (1), en palabras de periodo ≤ 10 y en 400 antiperiódicas; las cuentas del ejemplo
y la media de csc² en k/p para seis primos. La cadena central se comprueba en todos los pares, también cuando D = ∞, así que es la parte más útil.
**Qué no prueba:** la desigualdad csc² para θ general, los corolarios 2 y 3, los errores o(1), sucesiones no periódicas, N > 9 en (1), ni casos buscados cerca de la igualdad. Además, el paso 1 se cumple sin más cuando D(d) = ∞.

## 3. Novedad

### Constantes explícitas encontradas, trasladadas a «max_{d≤m} D(d) ≥ c√m»

Las traslaciones son mías. c es el valor para m grande.

| Fuente | Lo que dice | c |
|---|---|---|
| WRITEUP, corolario 1 | √((m+2)/3) | 0,577 |
| `open-math-agents`, `proofs/erdos-177.lean` | (1/100)√M, algún d ≤ M | 0,01 |
| Roth, según lo cita Vijay | (1/20)n^{1/4}, con d ≤ √(6n) | 0,032 |
| Lovász, teorema 5.16 | (1/14)n^{1/4}, con d ≤ 8k y longitud k = √(n/8) | 0,042 |
| Lovász, su cota L² sin la pérdida por dar la vuelta | media de cuadrados ≥ k/16, m = 8k | 0,088 |
| Dirichlet + D(d)² ≥ ∫csc² (argumento estándar, cuenta mía) | Σ_{d≤m} D(d)² ≥ (m+1)²/π² | 1/π ≈ 0,318 |

El último argumento también da lim sup D(d)/√d ≥ √2/π ≈ 0,450. Es la comparación justa: con las herramientas de siempre, en pocas líneas, ya sale una constante razonable. Lo que aporta el texto es pasar de 0,318 a 0,577 y de 0,450 a 1
gracias a los pesos N−d y al intercambio del paso 3. No es una mejora de orden, y el texto no lo pretende.

### Qué no he encontrado
Ni la desigualdad (1), ni «lim sup D(d)/√d ≥ 1» o una constante mayor, ni la desigualdad Σ(N−d)csc²(πdθ) ≥ N(N²−1)/6. Esta última es corta y elemental (núcleo de Fejér), así que podría estar como lema o ejercicio en algún sitio.
No conviene presentarla como novedad, y el texto no lo hace.

### Leído
* Vijay, «On the discrepancy of quasi-progressions» (arXiv math/0604511): páginas 1 a 3.
* Lovász, «Semidefinite programs and combinatorial optimization» (notas): sección 5.2, enunciado y demostración completos.
* Fox–Xu–Zhou (arXiv 2104.03929): solo una búsqueda de «Roth» y «constant» en el texto. Dicen que no optimizan constantes.
* `lefttosolve2/open-math-agents`, `proofs/erdos-177.lean`: la demostración de `lower` completa; no la he compilado.
* `1337isnot1337/solved-conjectures`: hilo #1346 y parte de SOURCES.md; de la página de entropía, un resumen automático. Contiene la desigualdad espectral ∫dμ/‖dt‖² ≤ 2π²C²g(d)², pariente del paso 1 con peor constante. El resumen no recoge ninguna cota inferior explícita para D(d).
* `backlands420/erdos-177-small-bounds`: README y RESEARCH. Casos exactos pequeños; nada asintótico.
* `AItoBit/erdos-177-lean`: lista de teoremas (cota d! y no acotación). `oneski/left-to-solve-dossiers`: ficha del 177. `ProofFleet/prooffleet` y `rjwalters/lean-genius`: búsqueda de términos; la cota de Roth aparece sin constante.
* Korsky: solo un resumen automático de la página de presentación. Cita a Roth como cota de orden √d; no aparece constante.

### Solo visto citado, o no accesible
* Roth (1964), Acta Arith. 9, 257–260: PDF con error 403. La constante 1/20 la conozco por Vijay.
* Beck–Spencer (1984), Acta Arith. 43, 287–294: PDF con error 403. **Es el hueco más importante**: por el título trata progresiones largas, justo esta versión.
* Libros de Matoušek y Chazelle, capítulo de Beck–Sós, Montgomery, Valkó y Beck (2017): no leídos.
* Página de Polymath sobre el teorema de Roth: error 404. Las búsquedas en web de Polymath5 no dieron nada útil.
* No se ha abierto erdosproblems.com ni se ha recorrido erdosproblemaday.com.

## 4. Cambios recomendados

1. Reescribir la frase de novedad (M1): citar el 1/100 de la demostración Lean, el 1/20 de Roth (vía Vijay) y el 1/14 de Lovász, y decir «mejora las constantes explícitas que he encontrado».
2. Corregir «bounded in terms of N» (M2).
3. Añadir la línea que falta y la subsucesión en el Remark (L1, L2), y aclarar L3.
4. Corregir la descripción de los casos pequeños (L4) y dar los recuentos no triviales (L5).
5. Si se puede, leer Beck–Spencer y Roth antes de afirmar novedad sin reservas.

**Confianza:** en la corrección del teorema y los corolarios, muy alta (cerca del 99 %). En que la desigualdad (1) y la constante 1 no estén publicadas, media (en torno al 75 %), sobre todo por Beck–Spencer y los libros no leídos.
