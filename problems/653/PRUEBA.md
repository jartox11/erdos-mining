# Erdős #653 — resultado parcial: cota superior explícita y valores exactos g(10), g(14), g(15)

## Definiciones

P ⊂ R² conjunto de n puntos distintos. Para x ∈ P,
R(x) = #{ |x − y| : y ∈ P, y ≠ x } (número de distancias distintas desde x).
El *espectro* de P es S(P) = { R(x) : x ∈ P } ⊂ {1,…,n−1}, y g(n) = máx_P |S(P)|.

La pregunta de Erdős (#653) es si g(n) ≥ (1 − o(1))·n. **Este documento no la resuelve.** Prueba una
cota superior explícita para todo n y determina g(n) para n = 10, 14, 15.

## Teorema 1 (cota superior explícita)

Sea n ≥ 2 y sea b = b(n) el menor entero b ≥ 2 con 2b(b−1) > n − 2. Entonces g(n) ≤ n + 1 − b(n).

Equivalentemente: para cada k ≥ 1, si 2k(k−1) + 2 ≤ n ≤ 2k(k+1) + 1, entonces g(n) ≤ n − k.
En particular g(n) ≤ n − 2 para 6 ≤ n ≤ 13, g(n) ≤ n − 3 para 14 ≤ n ≤ 25, g(n) ≤ n − 4 para 26 ≤ n ≤ 41.

### Lema A (dos centros)
Si p ≠ q son puntos de P con R(p) = a y R(q) = b, entonces n − 2 ≤ 2ab.

(Se permite a = b; solo se usa p ≠ q. Todos los radios son positivos porque los puntos de P son distintos, así que
las C_i y D_j son circunferencias genuinas.)

*Prueba.* Los puntos de P∖{p} están en a circunferencias C_1,…,C_a centradas en p (una por cada distancia),
y los de P∖{q} en b circunferencias D_1,…,D_b centradas en q. Todo x ∈ P∖{p,q} está en exactamente un C_i
y exactamente un D_j. Como p ≠ q, C_i ≠ D_j, y dos circunferencias distintas se cortan en a lo sumo 2 puntos.
Luego |P∖{p,q}| ≤ 2ab. ∎

### Lema B (caso de igualdad)
En la situación del Lema A, si n − 2 = 2ab, entonces |S(P)| ≤ ab + 2 = (n + 2)/2.

*Prueba.* Los conjuntos C_i ∩ D_j (1 ≤ i ≤ a, 1 ≤ j ≤ b) son disjuntos dos a dos (un punto determina su i y su j),
cada uno tiene a lo sumo 2 puntos y su unión contiene a P∖{p,q}, que tiene 2ab puntos. Por tanto cada
C_i ∩ D_j tiene exactamente 2 puntos y P∖{p,q} es la unión de todos ellos. Sea σ la reflexión respecto de la
recta ℓ = pq. Como σ fija p y q, σ(C_i) = C_i y σ(D_j) = D_j, luego σ(C_i ∩ D_j) = C_i ∩ D_j. Llamemos u, v a los dos puntos de C_i ∩ D_j
(conjunto σ-invariante). Si u ∈ ℓ, entonces σ(u) = u y, como σ permuta {u, v}, también σ(v) = v, es decir, v ∈ ℓ.
Pero C_i corta a ℓ exactamente en los dos puntos situados a distancia igual a su radio de p, simétricos respecto de p, y D_j en dos puntos
simétricos respecto de q; si ambas circunferencias compartieran sus dos puntos de ℓ, el punto medio de {u, v} sería
a la vez p y q, contra p ≠ q. Así que ninguno de los dos puntos de C_i ∩ D_j está en ℓ, y σ los intercambia.
Luego σ(P) = P, y como
σ es una isometría, R(σx) = R(x) para todo x ∈ P. Los 2ab puntos de P∖{p,q} forman ab pares {x, σx} con el
mismo valor de R, de modo que |S(P)| ≤ ab + 2. ∎

### Prueba del Teorema 1
La función b ↦ 2b(b−1) es estrictamente creciente para b ≥ 1 y 2n(n−1) > n − 2, luego b(n) ≤ n y
n + 1 − b(n) ≥ 1. Sea P con n ≥ 2 puntos y S = S(P). Si |S| = 1 no hay nada que probar. Si |S| ≥ 2, sean a < b'
los dos elementos más pequeños de S. Como S ⊂ {a} ∪ {b', b'+1, …, n−1}, se tiene |S| ≤ n − b' + 1.

Como a ≠ b', hay puntos distintos p, q ∈ P con R(p) = a y R(q) = b'. Por el Lema A, 2ab' ≥ n − 2, y como
a ≤ b' − 1, 2b'(b'−1) ≥ n − 2.

* Si 2b'(b'−1) > n − 2, entonces b' ≥ b(n) por minimalidad de b(n) (b' ≥ 2 porque a ≥ 1), y
  |S| ≤ n − b' + 1 ≤ n + 1 − b(n).
* Si 2b'(b'−1) = n − 2, entonces 2ab' ≥ n − 2 = 2b'(b'−1) fuerza a = b' − 1 y 2ab' = n − 2: estamos en el caso de
  igualdad del Lema B, luego |S| ≤ ab' + 2 = b'(b'−1) + 2. Además b(n) = b' + 1 (porque 2b'(b'−1) = n − 2 no es
  > n − 2, tampoco lo es para ningún b < b' por monotonía, y 2(b'+1)b' > n − 2). Hay que ver que b'(b'−1) + 2 ≤ n + 1 − b(n) = 2b'(b'−1) + 2 − b', es decir,
  b' ≤ b'(b'−1), cierto para b' ≥ 2. (b' ≥ 2 porque a ≥ 1.)

En ambos casos |S| ≤ n + 1 − b(n). ∎

*Equivalencia con la forma «n − k».* Si 2k(k−1) + 2 ≤ n ≤ 2k(k+1) + 1, entonces 2k(k−1) ≤ n − 2 (así que
b = k no sirve, ni ningún b menor) y 2(k+1)k ≥ n − 1 > n − 2, luego b(n) = k + 1 y la cota es n − k.

*Comparación y alcance de la novedad.* El Lema A con (a,b) = (1,2) es el argumento del informe de
erdosproblemaday de 28-07-2026 (g(n) ≤ n − 2 para n ≥ 7). Aplicarlo a todos los pares (a,b) ya da g(n) ≤ n − k
salvo en los n de la forma n = 2k(k−1) + 2 con k ≥ 2 (n = 6, 14, 26, 42, …), que son exactamente los casos en que hace falta
el Lema B (para n = 6 da g(6) ≤ 4, valor que el informe del sitio atribuye a Csizmadia–Ismailescu). Así, lo que
aporta esta nota (y que no he encontrado en lo que he podido consultar; véase la última sección) es: la formulación
general, el Lema B y, sobre todo, su consecuencia g(14) ≤ 11. Asintóticamente, como para b ≥ 1 la desigualdad 2b(b−1) > n − 2 equivale a
b > (1 + √(2n−3))/2, se tiene b(n) = √(n/2) + O(1) y la cota es g(n) ≤ n − (1+o(1))·√(n/2), más débil que la cota n − c·n^{2/3} que la página del problema (según el informe del
sitio) atribuye a Csizmadia–Ismailescu; no he podido consultar ese artículo ni sé si su constante es explícita.

## Teorema 2 (valores exactos)

g(10) = 8,  g(14) = 11,  g(15) = 12.

Además 8 ≤ g(11) ≤ 9, 9 ≤ g(12) ≤ 10, 10 ≤ g(13) ≤ 11.

*Prueba.* Las cotas superiores son el Teorema 1 (b(10) = 3, b(14) = b(15) = 4; b(11) = b(12) = b(13) = 3).
Las cotas inferiores son las configuraciones explícitas de `certificados.json`. Todos los puntos tienen
coordenadas en (1/2)·Z[√3]:  (x, y) = ((u0 + u1√3)/2, (v0 + v1√3)/2). Se listan como (u0,u1 | v0,v1).

**n = 10** (espectro {2,…,9}, 8 valores):

| punto | (u0,u1 \| v0,v1) | R |
|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |
| 2 | (1,−1 \| −1,1) | 3 |
| 3 | (2,−1 \| 1,0) | 6 |
| 4 | (−1,0 \| −2,1) | 6 |
| 5 | (1,−1 \| −3,1) | 5 |
| 6 | (−1,1 \| −3,1) | 8 |
| 7 | (2,−2 \| 0,0) | 7 |
| 8 | (1,0 \| −2,1) | 5 |
| 9 | (2,−1 \| −1,0) | 4 |
| 10 | (3,−1 \| 1,−1) | 9 |

**n = 14** (espectro {3,…,13}, 11 valores) y **n = 15** (espectro {3,…,14}, 12 valores): véase
`certificados.json`; `verificar.py` imprime los vectores R completos:

- n = 14: R = (9,5,3,6,11,7,12,12,4,7,8,8,13,10).
- n = 15: R = (14,8,9,6,11,5,13,9,10,7,11,10,12,3,4).
- n = 11: R = (6,10,4,5,9,8,7,9,7,3,7) → 8 valores (redundante: ya se sigue de g(10) = 8 y el Lema C).
- n = 12: R = (7,9,5,8,4,8,11,9,10,6,10,3) → 9 valores.
- n = 13: R = (11,9,8,4,3,5,9,12,6,11,10,8,7) → 10 valores.

La igualdad de distancias se decide exactamente: 4·|p − q|² = (Δu)² + (Δv)² ∈ Z[√3], con
(a + b√3)² = (a² + 3b²) + 2ab√3, y a + b√3 = a' + b'√3 ⇔ (a,b) = (a',b') porque √3 es irracional.
Dos distancias son iguales si y solo si lo son sus cuadrados. Aquí Δu, Δv son las diferencias de u0 + u1√3 y
v0 + v1√3 entre los dos puntos. Todas las configuraciones (n = 7, …, 15), con el valor de R de cada punto, están
escritas en el Apéndice; el cálculo de las n(n−1)/2 distancias de cada una es una comprobación finita que
realiza `verificar.py`. ∎

## Lema C (monotonía), para completar la tabla

g(n+1) ≥ g(n) para n ≥ 2. *Prueba.* Dado P con n puntos, sea z ∉ P un punto que no está en ninguna circunferencia
centrada en un x ∈ P de radio |x − y|, y ∈ P∖{x} (unión finita de circunferencias y puntos: su complemento es no
vacío). En P ∪ {z}, para cada x ∈ P la distancia |x − z| es distinta de todas las que x ya tenía, así que R(x)
aumenta exactamente en 1 para todos los puntos de P y el número de valores distintos entre ellos no cambia. ∎

## Tabla resultante

| n | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g(n) | 3 | 4 | 4 | 5 | 6 | 7 | **8** | 8–9 | 9–10 | 10–11 | **11** | **12** | 12–13 |

Procedencia: las cotas superiores de toda la tabla salen del Teorema 1. Cotas inferiores: n = 4, 5, 6 son los
valores que el informe del sitio atribuye a Csizmadia–Ismailescu (no los he recalculado aquí; n = 4 y 5 son
elementales); n = 7, 8, 9 son las configuraciones S_7, S_8, S_9 del informe de erdosproblemaday, que he transcrito
a `certificados.json` y **reverificado** con `verificar.py` (R = (1,5,4,4,3,5,6), (2,6,4,5,3,6,7,7),
(2,7,5,5,3,6,7,8,4)); en negrita, los valores que aporta esta nota. Para n = 16 la cota inferior sale de g(15) y el Lema C, y la superior del Teorema 1 (b(16) = 4).


## Apéndice: todas las configuraciones, punto por punto

Formato: (u0,u1 | v0,v1) representa (x, y) = ((u0 + u1√3)/2, (v0 + v1√3)/2). Los puntos de cada configuración son
distintos dos a dos (las cuaternas (u0,u1,v0,v1) lo son, y la representación en la base {1, √3} es única). El valor R
de cada punto es el número de valores distintos de 4·|p − q|² = (Δu)² + (Δv)², donde Δu y Δv son las diferencias de
u0 + u1√3 y de v0 + v1√3 (es decir, el doble de Δx y Δy).


**n = 7** — R = (1,5,4,4,3,5,6); valores distintos: 5 = {1,3,4,5,6}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 1 |   | 5 | (0,0 \| 4,0) | 3 |
| 2 | (4,0 \| 0,0) | 5 |   | 6 | (0,−2 \| 2,0) | 5 |
| 3 | (0,2 \| 2,0) | 4 |   | 7 | (−4,0 \| 0,0) | 6 |
| 4 | (2,0 \| 0,2) | 4 |   |  | |  |


**n = 8** — R = (2,6,4,5,3,6,7,7); valores distintos: 6 = {2,3,4,5,6,7}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |   | 5 | (0,0 \| 4,0) | 3 |
| 2 | (4,0 \| 0,0) | 6 |   | 6 | (0,−2 \| 2,0) | 6 |
| 3 | (0,2 \| 2,0) | 4 |   | 7 | (−4,0 \| 0,0) | 7 |
| 4 | (2,0 \| 0,2) | 5 |   | 8 | (−2,2 \| 6,2) | 7 |


**n = 9** — R = (2,7,5,5,3,6,7,8,4); valores distintos: 7 = {2,3,4,5,6,7,8}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |   | 6 | (0,−2 \| 2,0) | 6 |
| 2 | (4,0 \| 0,0) | 7 |   | 7 | (−4,0 \| 0,0) | 7 |
| 3 | (0,2 \| 2,0) | 5 |   | 8 | (−2,2 \| 6,2) | 8 |
| 4 | (2,0 \| 0,2) | 5 |   | 9 | (−2,0 \| 0,2) | 4 |
| 5 | (0,0 \| 4,0) | 3 |   |  | |  |


**n = 10** — R = (2,3,6,6,5,8,7,5,4,9); valores distintos: 8 = {2,3,4,5,6,7,8,9}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (0,0 \| 0,0) | 2 |   | 6 | (−1,1 \| −3,1) | 8 |
| 2 | (1,−1 \| −1,1) | 3 |   | 7 | (2,−2 \| 0,0) | 7 |
| 3 | (2,−1 \| 1,0) | 6 |   | 8 | (1,0 \| −2,1) | 5 |
| 4 | (−1,0 \| −2,1) | 6 |   | 9 | (2,−1 \| −1,0) | 4 |
| 5 | (1,−1 \| −3,1) | 5 |   | 10 | (3,−1 \| 1,−1) | 9 |


**n = 11** — R = (6,10,4,5,9,8,7,9,7,3,7); valores distintos: 8 = {3,4,5,6,7,8,9,10}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (2,−1 \| −3,0) | 6 |   | 7 | (0,−1 \| −3,0) | 7 |
| 2 | (2,−1 \| −1,2) | 10 |   | 8 | (1,−2 \| −2,−1) | 9 |
| 3 | (1,−1 \| −1,1) | 4 |   | 9 | (3,0 \| −2,1) | 7 |
| 4 | (2,−1 \| −1,0) | 5 |   | 10 | (2,0 \| −2,0) | 3 |
| 5 | (3,−1 \| 1,1) | 9 |   | 11 | (0,0 \| −2,0) | 7 |
| 6 | (1,0 \| −2,−1) | 8 |   |  | |  |


**n = 12** — R = (7,9,5,8,4,8,11,9,10,6,10,3); valores distintos: 9 = {3,4,5,6,7,8,9,10,11}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (1,1 \| −1,−1) | 7 |   | 7 | (−2,−1 \| 1,2) | 11 |
| 2 | (4,1 \| −1,0) | 9 |   | 8 | (2,2 \| −2,0) | 9 |
| 3 | (1,1 \| 1,1) | 5 |   | 9 | (2,1 \| −1,−2) | 10 |
| 4 | (−1,0 \| 0,1) | 8 |   | 10 | (2,1 \| −1,0) | 6 |
| 5 | (0,1 \| −1,0) | 4 |   | 11 | (1,2 \| −2,−1) | 10 |
| 6 | (0,0 \| −2,0) | 8 |   | 12 | (0,0 \| 0,0) | 3 |


**n = 13** — R = (11,9,8,4,3,5,9,12,6,11,10,8,7); valores distintos: 10 = {3,4,5,6,7,8,9,10,11,12}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (−1,−2 \| 0,1) | 11 |   | 8 | (−1,1 \| 3,1) | 12 |
| 2 | (−3,0 \| 2,1) | 9 |   | 9 | (−3,0 \| 0,1) | 6 |
| 3 | (−2,−1 \| −1,2) | 8 |   | 10 | (0,1 \| −1,2) | 11 |
| 4 | (−2,0 \| 0,2) | 4 |   | 11 | (−4,0 \| 0,2) | 10 |
| 5 | (−1,0 \| 0,1) | 3 |   | 12 | (−1,0 \| −2,1) | 8 |
| 6 | (−1,0 \| 2,1) | 5 |   | 13 | (−1,−1 \| 1,1) | 7 |
| 7 | (0,0 \| 0,2) | 9 |   |  | |  |


**n = 14** — R = (9,5,3,6,11,7,12,12,4,7,8,8,13,10); valores distintos: 11 = {3,4,5,6,7,8,9,10,11,12,13}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (3,0 \| 2,−1) | 9 |   | 8 | (2,−2 \| 2,0) | 12 |
| 2 | (1,−1 \| 1,−1) | 5 |   | 9 | (1,−1 \| −1,−1) | 4 |
| 3 | (3,0 \| 0,−1) | 3 |   | 10 | (2,−1 \| 1,0) | 7 |
| 4 | (1,0 \| 0,−1) | 6 |   | 11 | (2,0 \| −2,−2) | 8 |
| 5 | (−1,−1 \| −1,−1) | 11 |   | 12 | (2,−1 \| −1,−2) | 8 |
| 6 | (2,0 \| 0,0) | 7 |   | 13 | (1,0 \| 2,1) | 13 |
| 7 | (4,0 \| 0,−2) | 12 |   | 14 | (3,0 \| −2,−1) | 10 |


**n = 15** — R = (14,8,9,6,11,5,13,9,10,7,11,10,12,3,4); valores distintos: 12 = {3,4,5,6,7,8,9,10,11,12,13,14}

| # | (u0,u1 \| v0,v1) | R |   | # | (u0,u1 \| v0,v1) | R |
|---|---|---|---|---|---|---|
| 1 | (1,0 \| −4,1) | 14 |   | 9 | (4,0 \| 0,0) | 10 |
| 2 | (2,1 \| 1,0) | 8 |   | 10 | (3,0 \| −2,1) | 7 |
| 3 | (1,1 \| 1,−1) | 9 |   | 11 | (−2,1 \| −1,0) | 11 |
| 4 | (0,1 \| −1,0) | 6 |   | 12 | (3,0 \| 0,−1) | 10 |
| 5 | (0,1 \| −1,2) | 11 |   | 13 | (1,2 \| −2,1) | 12 |
| 6 | (1,1 \| −1,1) | 5 |   | 14 | (2,0 \| 0,0) | 3 |
| 7 | (0,2 \| 2,0) | 13 |   | 15 | (2,1 \| −1,0) | 4 |
| 8 | (2,−1 \| 1,0) | 9 |   |  | |  |


## Qué NO se afirma

- Nada sobre la pregunta asintótica g(n) ≥ (1 − o(1))n; la mejor cota inferior general que conozco sigue siendo
  (7/10 − o(1))·n (10N + 5 puntos con 7N − 4 valores, Csizmadia–Ismailescu según el informe del sitio).
- No se decide g(11), g(12), g(13). Para estos n, tener n − 2 valores obliga a que el espectro sea {2, 3, …, n−1}
  (falta un solo valor de {1,…,n−1}; por el Lema A no caben a la vez 1 y 2, ni 1 y 3 si n ≥ 9), luego hay un punto
  p con R = 2, otro q con R = 3 y los demás están entre las ≤ 12 intersecciones de sus circunferencias. Se hizo una
  búsqueda exhaustiva con esa estructura (`code/cyclo3.js`) dentro de conjuntos finitos de candidatos —sumas de a lo
  sumo t raíces m-ésimas de la unidad, con (m,t) ∈ {(8,3),(10,3),(12,3),(12,4),(14,2),(16,2),(18,2),(20,2),(24,2),(30,2)}—
  y recocidos largos (`code/cyclo.js`, 2·10⁷ iteraciones × 6 semillas por n): ninguna configuración con n − 2 valores
  para n = 11, 12, 13. Es evidencia dentro de esas familias, no una prueba.
- No se reclama prioridad ni novedad como hecho: «nuevo» significa aquí «no lo he encontrado en lo que he podido
  consultar» (página del problema en erdosproblemaday y su informe de julio de 2026, Formal Conjectures, búsqueda web
  y en arXiv el 20-12-2026). No he podido leer el artículo de Csizmadia–Ismailescu (1997) ni el foro de
  erdosproblems.com, de modo que no puedo descartar que el Lema B o alguno de estos valores estén ya allí. Las
  atribuciones a Csizmadia–Ismailescu se toman del informe del sitio, sin verificar en la fuente.
