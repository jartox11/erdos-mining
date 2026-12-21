# Erdős #600 — resultado parcial: las diferencias e(n,r+1) − e(n,r) no están acotadas

Estado: **PARCIAL**. Se demuestra `limsup = ∞` (con cota cuantitativa); la pregunta
original pide `lim = ∞` y **sigue abierta**.

## 0. Enunciado y notación

Todos los grafos son simples. Para un grafo G y una arista uv, b_G(uv) = |N_G(u) ∩ N_G(v)| es el número de triángulos
que contienen a uv. Para r ≥ 2 y n ≥ 1,

    𝒢_r(n) = { G con n vértices : 1 ≤ b_G(e) ≤ r−1 para toda arista e },
    F_r(n) = max { |E(G)| : G ∈ 𝒢_r(n) }.

(El grafo vacío está en 𝒢_r(n), así que F_r(n) ≥ 0.) Entonces e(n,r) = F_r(n) + 1, donde
e(n,r) es el mínimo m tal que todo grafo de n vértices con al menos m aristas, cada una
en algún triángulo, tiene una arista en al menos r triángulos. Por tanto

    D_r(n) := e(n,r+1) − e(n,r) = F_{r+1}(n) − F_r(n) ≥ 0

(𝒢_r(n) ⊆ 𝒢_{r+1}(n)). La pregunta de Erdős (problema #600, primera parte): ¿D_r(n) → ∞
para cada r ≥ 2 fijo?

Hechos conocidos que se usan:

- (RS-sup) Para r fijo, F_r(n) = o(n²). Para r = 2 es el teorema (6,3) de Ruzsa–Szemerédi
  (1978); para r general sale del lema de eliminación de triángulos: si G ∈ 𝒢_r(n) tiene m
  aristas y T triángulos, m/3 ≤ T ≤ (r−1)m/3 = o(n³), así que hay un conjunto S de o(n²)
  aristas que toca todos los triángulos; cada arista de S está en ≤ r−1 triángulos, luego
  (r−1)|S| ≥ T ≥ m/3 y m = o(n²). (La cota es uniforme en G: T ≤ (r−1)n²/6 depende solo de r y n.)
- (RS-inf) (Ruzsa–Szemerédi 1978, vía Behrend 1946.) Existe C > 0 tal que F_2(n) ≥ n²·exp(−C·√(log n)) para todo n grande (grafos
  en los que cada arista está en exactamente un triángulo, construidos con conjuntos de
  Behrend). Como 𝒢_2 ⊆ 𝒢_r, también F_r(n) ≥ F_2(n).

Para la versión débil `limsup = ∞` basta, en lugar de (RS-inf), que F_2(n)/n → ∞, que se
prueba sin Behrend en §4. (RS-sup) se usa siempre.

Este texto trata solo la primera pregunta del problema. No aporta nada a la segunda
(¿e(n,r+1)/e(n,r) → 1?).

## 1. Lema del gemelo

**Lema 1.** Sean r ≥ 2, G ∈ 𝒢_r(m) y v un vértice de G. Sea G' el grafo obtenido al
añadir un vértice nuevo x adyacente exactamente a los vértices de N_G(v) (x no es
adyacente a v). Entonces G' ∈ 𝒢_{r+1}(m+1) y |E(G')| = |E(G)| + d_G(v).

*Demostración.* Las aristas de G' son las de G y las xw con w ∈ N_G(v).

- Arista nueva xw, w ∈ N_G(v). N_{G'}(x) = N_G(v) y x ∉ N_G(v), luego
  N_{G'}(x) ∩ N_{G'}(w) = N_G(v) ∩ N_G(w), cuyo cardinal es b_G(vw) ∈ [1, r−1].
- Arista antigua ab. El único vértice nuevo es x, y x es vecino común de a y b si y solo
  si a, b ∈ N_G(v). Luego b_{G'}(ab) ∈ {b_G(ab), b_G(ab)+1} ⊆ [1, r].

Toda arista de G' está, pues, en entre 1 y r triángulos: G' ∈ 𝒢_{r+1}(m+1). ∎

**Corolario 2.** Para r ≥ 2 y n ≥ 2,

    F_{r+1}(n) ≥ F_r(n−1) + ⌈ 2·F_r(n−1)/(n−1) ⌉.

*Demostración.* Se aplica el Lema 1 a un grafo extremal G ∈ 𝒢_r(n−1) y a un vértice v de
grado máximo, que es al menos el grado medio 2F_r(n−1)/(n−1). ∎

## 2. Desigualdad de la suma de colas

Sea a_n = F_r(n) y c_n = a_n / (n(n+1)).

**Teorema 3.** Para r ≥ 2 y todo n ≥ 2,

    D_r(n) ≥ n(n+1)·(c_{n−1} − c_n).

En consecuencia, para todo n_1 ≥ 1,

    Σ_{n > n_1} D_r(n) / (n(n+1))  ≥  c_{n_1} = F_r(n_1) / (n_1(n_1+1)).        (★)

*Demostración.* Por el Corolario 2,
D_r(n) = F_{r+1}(n) − a_n ≥ a_{n−1}·(1 + 2/(n−1)) − a_n = a_{n−1}(n+1)/(n−1) − a_n.
Dividiendo entre n(n+1): D_r(n)/(n(n+1)) ≥ a_{n−1}/((n−1)n) − a_n/(n(n+1)) = c_{n−1} − c_n.
Sumando de n_1+1 a N (los términos de la izquierda son ≥ 0 y la derecha es telescópica):
Σ_{n=n_1+1}^{N} D_r(n)/(n(n+1)) ≥ c_{n_1} − c_N. Por (RS-sup), c_N → 0. ∎

## 3. Consecuencias

**Teorema 4.** Para todo r ≥ 2 fijo:

(a) limsup_{n→∞} (e(n,r+1) − e(n,r)) = ∞.

(b) Para todo ε > 0, e(n,r+1) − e(n,r) ≥ n^{1−ε} para infinitos n.

*Demostración.* (b) con ε ∈ (0,1) ⇒ (a). Para (b), supóngase que D_r(n) < n^{1−ε} para todo n > n_0, con n_0 ≥ 1.
Para cualquier n_1 ≥ n_0, (★) da

    c_{n_1} ≤ Σ_{n>n_1} n^{1−ε}/(n(n+1)) ≤ Σ_{n>n_1} n^{−1−ε} ≤ ∫_{n_1}^{∞} t^{−1−ε} dt = n_1^{−ε}/ε.

Pero por (RS-inf), c_{n_1} ≥ (n_1/(n_1+1))·exp(−C√(log n_1)) ≥ (1/2)·exp(−C√(log n_1)),
que es mayor que n_1^{−ε}/ε = exp(−ε·log n_1)/ε en cuanto n_1 es grande. Contradicción. ∎

**Observación 5 (forma cuantitativa, no optimizada).** El mismo cálculo con
g(n) = n·exp(−2C√(log n)) da D_r(n) ≥ n·exp(−2C√(log n)) para infinitos n: como
g(n)/(n(n+1)) ≤ exp(−2C√(log n))/n y t ↦ exp(−2C√(log t))/t es decreciente, con u = log t,
Σ_{n>n_1} g(n)/(n(n+1)) ≤ ∫_{log n_1}^{∞} e^{−2C√u} du = (1 + 2C√(log n_1))·e^{−2C√(log n_1)}/(2C²),
que es menor que (1/2)e^{−C√(log n_1)} para n_1 grande.

**Observación 5′ (versión localizada).** La suma finita da
Σ_{n_1<n≤N} D_r(n)/(n(n+1)) ≥ c_{n_1} − c_N. Por tanto, si c_{n_1} > 0 y c_N ≤ c_{n_1}/2 (lo que obliga a N > n_1), existe
n ∈ (n_1, N] con D_r(n) ≥ c_{n_1}·n / (2·ln((N+1)/(n_1+1))): en caso contrario la suma
sería < (c_{n_1}/(2L))·Σ_{n_1<n≤N} 1/(n+1) ≤ c_{n_1}/2, con L = ln((N+1)/(n_1+1)). Es
decir, hay un n «bueno» en cada tramo en el que la densidad normalizada cae a la mitad.

**Observación 6 (lo que NO se demuestra).** (★) acota inferiormente una suma ponderada de
las diferencias, así que estas no pueden ser pequeñas para *todo* n grande; no impide que
sean pequeñas en *algunos* n. El obstáculo exacto: el Corolario 2 da
F_{r+1}(n) ≥ a_{n−1}(n+1)/(n−1), y eso supera a a_n + k solo si la densidad normalizada
c_n cae al menos k/(n(n+1)) en el paso n. Como c_n → 0, eso ocurre infinitas veces, pero
no se sabe que c_n sea monótona (la propiedad «toda arista en un triángulo» no es
hereditaria: al borrar un vértice u quedan huérfanas las aristas ab ⊆ N(u) con
N(a) ∩ N(b) = {u}; el promedio sobre borrados solo da a_n ≤ a_{n−1}·n/(n−3) para n ≥ 4; no hay borrado en
cascada, porque una arista huérfana ab solo estaba en el triángulo abu. Incluso una
propiedad hereditaria daría solo a_n ≤ a_{n−1}·n/(n−2), más débil que lo necesario,
a_n ≤ a_{n−1}(n+1)/(n−1)). Para cerrar el
problema haría falta o bien una ganancia por vértice añadido mayor que el grado medio, o
bien control de los n en los que c_n no decrece.

## 4. Versión de (a) sin Behrend (sigue usando RS-sup)

Para (a) basta F_2(n)/n → ∞. Sea m ≥ 8 y A = {2^i : i ≥ 0 entero, 2^i < m/4}; A no contiene
progresiones aritméticas de 3 términos no triviales (2^i + 2^j = 2^{k+1} con i < j obliga
a que 1 + 2^{j−i} sea potencia de 2). Grafo tripartito sobre X = Y = Z = ℤ_m (copias
disjuntas): x∈X ~ y∈Y si y−x ∈ A; y∈Y ~ z∈Z si z−y ∈ A; x∈X ~ z∈Z si z−x ∈ 2A = {2a}.
Los elementos de A y de 2A son distintos módulo m y menores que m/2. Al ser tripartito, todo triángulo tiene un vértice en cada parte, y es
(x, x+a, x+a+b) con a, b ∈ A y a+b ≡ 2c (mod m), c ∈ A; como 0 < a+b, 2c < m/2, es
a+b = 2c en ℤ, luego a = b = c. Así cada arista está en exactamente un triángulo y hay
3m|A| aristas con 3m vértices: F_2(3m) ≥ 3m·|A| = 3m·⌈log₂(m/4)⌉, y como F_2 es no decreciente (se pueden añadir vértices aislados), F_2(n)/n → ∞.
Con esto, si D_r(n) ≤ k para todo n > n_0 (n_0 ≥ 1), (★) da c_{n_1} ≤ k/(n_1+1), es decir
F_r(n_1) ≤ k·n_1 para todo n_1 ≥ n_0, contradicción con F_r(n)/n → ∞. (La contradicción pasa por (★), que usa c_N → 0.)

## 5. Comprobaciones hechas

- `verify_600.py` (este directorio): (i) comprueba el Lema 1 por fuerza bruta sobre todos
  los grafos etiquetados de hasta 6 vértices, todos los vértices (comprueba la condición universal: el máximo de b sube a lo sumo 1 y
  el mínimo sigue siendo ≥ 1, que da el lema para todo r); (ii)
  recalcula F_r(n) para n ≤ 6 por enumeración y lo compara con la tabla publicada en
  erdosproblemaday.com/report/600; (iii) comprueba el Corolario 2 contra esa tabla para
  n ≤ 10; (iv) comprueba la construcción de §4 para varios m.
- La desigualdad del Corolario 2 frente a la tabla: se cumple en todas las entradas
  (holgura mínima 0). Aviso: solo n ≤ 6 se recalcula aquí de forma independiente; para
  n = 7..10 se confía en la tabla del sitio (enumeración con nauty-geng, no reproducida).
