# Revisión adversarial de WRITEUP.md (Erdős #176)

Hecha el 22-12-2026 por un **subagente de IA** (Claude), no por una persona. No equivale a una revisión por pares.
Encargo: refutar el escrito. No se ha modificado ni WRITEUP.md ni check176.py.

## Veredicto

**No he podido refutar ningún teorema ni corolario.** Las demostraciones de A, B, C(i), C(ii), la cota explícita y los
Corolarios 1-3 son correctas tal como están, salvo detalles de redacción. Las objeciones serias son de **alcance y crédito**:
el logaritmo del Teorema A se quita con un resultado publicado en 2021, el escrito no lo cita, y la tabla solo enseña
las filas favorables. Recomiendo no enviarlo hasta corregir 1, 2 y 3.

## Objeciones

### 1. GRAVE (alcance y crédito). El Teorema A se mejora citando a Fox-Xu-Zhou: el factor ln l sobra
Fox, Xu y Zhou (arXiv:2104.03929, Corolario 2.3) prueban que para todo X de m elementos en Z_n hay un signo chi: X -> {-1,1} con
|chi(A ∩ X)| <= c m^(1/2) (log(en/m))^(1/2) para toda progresión A de Z_n. De ahí sale, en pocas líneas:

- Sea q potencia de 2, n = q, X = H = {0,...,q/2-1}. Se pone f = chi en H, f(x+q/2) = -f(x), y periodo q.
- Si A es una progresión de Z_q sin repeticiones, f(A) = chi(A ∩ H) - chi((A+q/2) ∩ H), y A+q/2 también es progresión. Así |f(A)| <= C sqrt(q).
- La reducción del propio Teorema A deja la suma de k términos en una suma de r <= L/2 términos consecutivos, que es una A de ese tipo.
- Tomando q la mayor potencia de 2 con C sqrt(q) < l (y q = 1 si no hay otra): **N(k,l) >= c' (k-1) l^2 + 1 para todo k, l >= 2**, con c' > 0 absoluta.

Es mejor en orden que (k-1) l^2/(8 ln l). El Teorema A conserva la constante explícita y la prueba elemental, pero no debe
presentarse como el mejor orden que se obtiene. «Not claimed: sharpness of the logarithms» no basta, porque el resultado que lo
mejora está publicado. La deducción es mía, comprobada a mano: conviene que la repase quien firme.

*Corrección:* añadir esta versión como teorema o nota, con la cita, y rebajar A a «versión explícita y elemental».

### 2. MEDIA (crédito). Falta citar el antecedente de la técnica
Colorear Z_n al azar y acotar todas las progresiones por C sqrt(n log n) es el Teorema 13.1.1 de Alon-Spencer, *The Probabilistic
Method*, según lo cita Fox-Xu-Zhou; la discrepancia en Z_p la estudiaron Hebbinghaus y Srivastav. El Teorema A es ese argumento
más la antiperiodicidad y la repetición. Tampoco se dice en el texto que Perez-Valseca formalizó N(p,2) >= p(p-1)+2 ni que
probó N(k,2) <= k^2: solo aparece en la bibliografía, sin explicar para qué.
*Corrección:* una frase con esas citas.

### 3. MEDIA (presentación sesgada). La tabla omite los casos en que el Teorema C queda lejos
Crick publica también estos valores; en ellos el Teorema C es mucho peor:

| (k,l) | Teorema C | Crick |
|---|---|---|
| (7,5) | 49 | = 176 |
| (9,5) | 90 | >= 154 |
| (11,5) | 132 | >= 172 |
| (8,6) | 79 | >= 975 |
| (10,6) | 119 | >= 190 |
| (12,6) | 177 | >= 255 |

La tabla actual solo tiene l = 3, 4 y da impresión de casi exactitud. *Corrección:* añadir al menos (7,5) y (8,6), o decir
que C es fuerte solo para l <= 4 y que para l >= 5 los testigos de Crick lo superan con mucho.

### 4. MEDIA (alcance). No se dice dónde aporta algo el Teorema A
Para k grande, si l >= 5 k^0.2625 sqrt(ln k), el Corolario 1 da ya ~k^2, que supera a A mientras l^2 < 8 k ln l. Más arriba manda
Matousek-Spencer (l^4). A solo es la mejor de estas cotas, en orden, para l por debajo de k^0.2625 aproximadamente. La
comparación «A es mayor que l^4 mientras...» es cierta, pero sugiere un rango útil hasta sqrt k que no tiene.
*Corrección:* decirlo en una frase en «Comparison».

### 5. MENOR (novedad moderada de C y del Corolario 1)
- C(i) es la coloración conocida para N(p,2) >= p(p-1)+2 más la observación de que añadir o quitar j términos cambia la suma en
  j como mucho. C(ii) es la coloración por bloques conocida más lo mismo. Son observaciones cortas; «as a general statement» es exacto, pero conviene decir que son consecuencia directa.
- Para k primo, N(k,l) >= k(k-1)+2 para todo l >= 2 ya era conocido por monotonía. Lo nuevo del Corolario 1 es pasar a **todo** k.
  Con C(i) y Baker-Harman-Pintz solo se llegaría a l >= k^0.525 + 2; el azar del Teorema B es lo que permite bajar de sqrt k. Decirlo así refuerza el escrito.

### 6. MENOR (redacción de la prueba de B, caso p < k)
«(a,d) and (a+(k-1)d,-d) give the same sum, so at most p(p-1)/2 sets matter»: la suma total coincide, pero el conjunto S **no**:
en un sentido son los j últimos términos y en el otro los j primeros. El argumento vale porque basta controlar un representante
de cada par (el orden de lectura es libre). *Corrección:* «fix one representative of each pair and define S from it».

### 7. MENOR (definición y casos límite)
- Si l > k no existe N: N(k,l) es infinito. Falta decir la convención (o suponer l <= k), porque los enunciados dicen «all k, l >= 2».
- En los Corolarios l puede no ser entero (c sqrt k). Falta «N(k,x) = N(k,⌈x⌉)».
- El Teorema A admite q = 1 (la hipótesis se cumple, ln(1/2) < 0), pero su prueba usa q/2. Es trivial; falta decirlo como en C(ii).
- «N(k,4) >= k^2+1 if k+1 is prime»: vale ya con l = 3, como dice C(i). Es el mismo número por paridad (k es par), salvo k = 2. Conviene enunciarlo con l = 3.

## Qué se comprobó

**A mano, paso a paso, sin encontrar error:**
- Longitudes: q(k-1) enteros dan d < q; p(k-1)+1 enteros dan d <= p, y d = p solo con inicio 0. Los «+1» y «+2» son correctos.
- A: antiperiodo L/2; r <= L/2; puntos distintos módulo q/2 (independencia); d = q/2 aparte; grupo de orden 4 sin puntos fijos; q(q-2)/4 sucesos; desigualdad estricta.
- Cota explícita: x > 2 desde l = 3, q > x/2, caso l = 2.
- B: j >= 1 obliga a l > 2; j < p garantiza un solo múltiplo de p en la cola; k = p-j con 1 + |S|; Hoeffding sin reemplazo con media 0 da 2/p^2 por suceso; unión (p-1)/p < 1; |S| < t <= l-2 estricto.
- C(i) con j = 0 y con j >= p; C(ii) con k < q, k múltiplo de L y q = 1.
- Corolario 1: Baker-Harman-Pintz bien usado, p(k-1)+2 >= k^2 - k^1.525 - k. Corolario 2: J < k, p > k, p < 2k, y el o(1) es uniforme en l para e fijo. Corolario 3: correcto si lo es la cota superior ajena, que no he verificado.
- Comparación: Matousek-Spencer da c_0 l^4; Spencer da N(k,2) = N(k,1) = 2k-1 si k = 2 mod 4.

**Con `independent176.py`** (escrito desde los enunciados, sin copiar funciones; 33 s; todo pasa):
- C(i): todas las disposiciones equilibradas para p = 3, 5, 7 con 2 <= k <= 2p+3, y para p = 11 con ocho valores de k (2424 casos).
- C(ii): q = 1, ..., 64 y 42 valores de k (294 casos).
- A: q <= 16 y 2 <= k <= 2q+2: formas lineales, independencia, número de órbitas, cota de la unión exacta y existencia. Constante explícita hasta l = 3000.
- B: colas hipergeométricas exactas para p < 120 y todo j < p (3095 casos), más seis coloraciones explícitas, todas con l menor que el que exige C(i).
- Búsqueda completa: N(3,3) = 9, N(5,3) = 22, N(6,4) = 42, N(8,4) = 66. Ninguna cota del escrito las supera.

`check176.py` pasa en 2,4 s y comprueba lo que dice.

## Novedad (búsqueda breve)

Mirado: Fox-Xu-Zhou (texto completo, secciones 1 y 2), repositorios de thpvz1437, Ivaj1 y Perez-Valseca (búsqueda de cotas
inferiores en sus textos), PDF de Crick, `gh search`, Zenodo, arXiv, MathOverflow y web. No se entró en erdosproblems.com.

- **No he encontrado** cotas de N(k,l) para l intermedio ni N(k, c sqrt k) >= (1-o(1)) k^2.
- thpvz1437 e Ivaj1 dan solo (c/C)^4 k^2 por Matousek-Spencer, más los casos k = 2^t, 2^t-1 y k primo con l = 2.
- Fox-Xu-Zhou no menciona N(k,l), pero implica la mejora de la objeción 1.
- Límites: en arXiv y MathOverflow solo miré los títulos de los resultados (ninguno trata longitud fija k con umbral l) y la búsqueda de Zenodo devolvió casi solo ruido; que no aparezca no prueba que no exista.

## Respuesta (sesión r4-aditiva, después de esta revisión)
Aplicadas las siete. 1: añadido el Teorema A' con su prueba, tras leer el Corolario 2.3 en el fuente de arXiv. 2: citas añadidas. 3: filas (7,5) y (8,6)
y aviso de que C solo es bueno para ℓ ≤ 4. 4: dicho en «Comparison». 5: dicho en «What is known». 6 y 7: corregidas.
El texto del Teorema A' es posterior a la revisión: lo ha repasado la sesión, no otro revisor.
