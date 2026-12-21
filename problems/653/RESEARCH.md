# Erdős #653 — cuaderno de investigación

Sesión: erdos-geometría (Fable 5.2). Inicio: 2026-12-20.

## Enunciado exacto

Sean x_1,…,x_n ∈ R² puntos distintos y R(x_i) = #{ |x_j − x_i| : j ≠ i } (número de distancias
distintas desde x_i). Sea g(n) el máximo, sobre todas las configuraciones de n puntos, del número de
valores distintos que toman R(x_1),…,R(x_n). **¿Es g(n) ≥ (1 − o(1))·n?**

Formal Conjectures (`ErdosProblems/653.lean`, etiqueta `research open`):
`∃ o = o(1), ∀ᶠ n, (1 − o n)·n ≤ maximalDistinctDistancesFrom n`.

## Referencias y estado conocido

- P. Erdős, P. C. Fishburn, *Distinct distances in finite planar sets*, Discrete Math. 175 (1997) 97–132:
  cota inferior 3n/8 (según la página del problema).
- G. Csizmadia, D. Ismailescu, *Maximum number of different distance counts*, Bolyai Soc. Math. Stud. 6
  (Intuitive Geometry, 1997) 301–309: construcción de 10N+5 puntos con 7N−4 valores distintos
  (cociente 7/10) y cota superior g(n) < n − c·n^{2/3}.
- Informe de erdosproblemaday.com (28-07-2026, IA del sitio): g(n) ≤ n − 2 para n ≥ 7; g(7)=5, g(8)=6, g(9)=7.
  Busca bibliográfica del sitio: nada posterior que mejore 0,7.
- Mi búsqueda (20-12-2026, web): no aparece ningún preprint que mejore 7/10 ni que resuelva la pregunta.
  El catálogo teorth/erdosproblems marca 3 «proof claims» en el foro de erdosproblems.com (no legible por
  agentes); en erdosproblemaday no hay ningún envío externo.

## Marco de trabajo (lo que se ha entendido)

1. **Ahorro.** s(p) = n − 1 − R(p) = Σ_{círculos centrados en p} (|círculo ∩ P| − 1).
2. **Retículo rectangular genérico** Λ = Z × ηZ con η² irracional: |v| = |v'| ⇔ (|v_x|,|v_y|) = (|v'_x|,|v'_y|).
   Todo se vuelve combinatoria exacta: R(p) = nº de pares (|dx|,|dy|) distintos. Multiplicidad ≤ 4 ⇒ R ≥ (n−1)/4,
   tope 3n/4 para cualquier construcción dentro de Λ.
3. **Filas-intervalo.** P = unión de intervalos horizontales en pocas filas (alturas enteras). Para el
   observador (a, b): R = Σ_{dy} |∪_{filas a distancia dy} pliegue_a(J_fila)| − 1, donde
   pliegue_a([l,u]) = {|x − a|}. Es lineal a trozos en a, con pendientes enteras: cada fila de observadores
   da progresiones aritméticas de valores; el juego es entrelazar residuos (truco de la paridad:
   centros desplazados medio paso).
4. **Reconstrucción de Csizmadia–Ismailescu** (encontrada por la búsqueda y entendida a mano): filas
   0 y 2 de longitud 4N+2, fila 1 centrada de longitud 2N+1, y un punto suelto en altura 3 que desplaza
   en 1 los valores de una de las filas largas. Ahorros: fila central cubre [5N,7N] (pendiente 2, perfecto);
   filas largas, zona central: [2N,5N] (pendiente 3, 4 progresiones → 3 residuos); zonas exteriores:
   [0,2N] (pendiente 2, 4 progresiones → 2 residuos). Total 7N de 10N.
5. **Familias de observadores 1D (conjuntos «finos») no pasan de multiplicidad 4** de forma estable, luego
   su tope es 3/4. Superar 3/4 exige conjuntos «gordos» (2D), donde R es bilineal en (a,b) y contar
   valores distintos es un problema tipo tabla de multiplicar (densidad → 0): no demostrable de forma limpia.
6. Para (1 − o(1))n harían falta ~ (n²/2)·ln(1/ε) triángulos isósceles: compatible con retículos, pero el
   control aritmético exacto no está al alcance.

## Intentos fallidos / descartes

- Recocido genérico sobre subconjuntos de retículos (rect, cuadrado, triangular), n = 60: ≈ 0,55. Inútil sin estructura.
- Rectángulos W×H: R = producto ⇒ ≤ n/4 valores (simetría 4 a 1) y tabla de multiplicar.
- Diseños anidados simétricos de 5 filas: solapan rangos, ~0,6.
- Estrellas de rectas por un punto, rejillas log-polares, módulos ciclotómicos de rango 1: o multiplicidad ≤ 2
  o coincidencias aritméticas incontrolables.

## Resultados (20-12-2026)

### A. Pregunta asintótica: sin avance demostrable
- La búsqueda por recocido sobre configuraciones filas-intervalo (3 a 8 piezas, n ≈ 150–250, 24 procesos,
  4·10⁶ iteraciones por proceso) devuelve siempre la construcción de Csizmadia–Ismailescu (≈ 0,695 a esa escala,
  0,7 en el límite). Nada por encima.
- **Observación (contabilidad, no teorema):** si solo UNA familia de observadores (de masa m) ve casi todo con
  multiplicidad 4 y el resto ve a lo sumo multiplicidad 2, entonces el ahorro máximo es
  mín(n/2 + m, 3n/4 − m/4), óptimo en m = n/5 → 0,7n. C–I alcanza exactamente ese óptimo. Para superar 0,7 hacen
  falta varias familias «profundas» a la vez.
- Con una jerarquía de familias de masas en progresión geométrica (razón 2, 4 o 5 según cuánto vean las grandes a
  las pequeñas) la contabilidad da 3/4 − ε. Realizarla geométricamente exige que cada familia pequeña vea a las
  grandes como pares de espejos plegados; con rectas concurrentes eso solo cierra en la estrella de 4 rectas de Z²
  (contabilidad ideal ≤ 0,708) o en la de 6 rectas del retículo triangular (ideal ≤ 0,742), y aparecen coincidencias
  aritméticas (ternas pitagóricas, ecuaciones tipo Pell) que rompen el entrelazado exacto de residuos.
- Búsqueda sobre arreglos de segmentos y estrellas en Z² y A2 (n ≈ 150–240, 8·10⁴ iteraciones): ≤ 0,69.
- Conjuntos «finos» (número acotado de rectas): multiplicidad estable ≤ 4 ⇒ tope 3/4. Conjuntos «gordos»:
  R es bilineal o aritmético; contar valores distintos es tipo tabla de multiplicar.

### B. Resultado parcial demostrado (ver PRUEBA.md)
- **Teorema 1:** g(n) ≤ n + 1 − b(n), b(n) = mín{b ≥ 2 : 2b(b−1) > n − 2}; es decir g(n) ≤ n − k para
  2k(k−1)+2 ≤ n ≤ 2k(k+1)+1. Clave nueva: caso de igualdad n − 2 = 2ab ⇒ P simétrico respecto de la recta pq
  ⇒ a lo sumo (n+2)/2 valores.
- **Teorema 2:** g(10) = 8, g(14) = 11, g(15) = 12; 8 ≤ g(11) ≤ 9, 9 ≤ g(12) ≤ 10, 10 ≤ g(13) ≤ 11.
  Configuraciones exactas en (1/2)Z[√3] (enteros ciclotómicos de orden 12), halladas por recocido sobre sumas de
  ≤ 3–4 raíces duodécimas de la unidad. Certificados: `certificados.json`; verificador: `verificar.py`.
- Para n = 11, 12, 13 la búsqueda exhaustiva estructurada (R = 2 en el origen, R = 3 en q, resto entre las ≤ 12
  intersecciones) sobre m ∈ {8,10,12,14,16,18,20,24,30} no encuentra n − 2 valores. Para n ≥ 16 el recocido no
  llega a n − 3 (llega a n − 4).

### C. Segunda ronda (21-12-2026)
- Búsqueda en parámetros reales (`code/real11.js`, `real12.js`): **g(11) = 9** con una configuración en Q(√3,√11),
  (u,v,w) = (3, (9+√33)/6, 4). Otras soluciones numéricas para n = 11: (1/3, 1/3, 2,12409…), (2, 2−√3, 3,22303…),
  (2+√3, 2, 4,83873…) y variantes. Para n = 12, 13: ninguna.
- Lección: los candidatos ciclotómicos no bastan; las coincidencias pueden vivir en cuerpos como Q(√33).

## Código

- `code/anneal.js`: recocido sobre subconjuntos de un retículo.
- `code/rows.js`: evaluador exacto de configuraciones filas-intervalo (retículo rectangular genérico).
- `code/rowsearch.js`: búsqueda con reinicios sobre filas-intervalo.

- `code/segs.js`: arreglos de segmentos / estrellas en Z² y A2 (fuerza bruta exacta).
- `code/cyclo.js`, `cyclo2.js`, `cyclo3.js`, `cyclo4.js`: aritmética exacta en Z[ζ_m] y búsquedas de configuraciones pequeñas.
- `verificar.py`: verificador independiente de los certificados (solo biblioteca estándar).

## Siguiente paso

1. (g(11) = 9 ya decidido en la segunda ronda.) Decidir g(12), g(13): o bien encontrar una configuración con espectro {2,…,n−1}, o bien probar que no
   existe. Planteamiento: p = (0,0), q = (1,0), radios² (1,u) en p y (1,v,w) en q; los demás puntos están entre las
   12 intersecciones; cada observador que no está en la recta pq nunca equidista de un par de espejos. Haría falta
   eliminación algebraica en (u,v,w) caso por caso (demasiados casos para hacerlo a ciegas; hay que podar).
2. Valores exactos para 16 ≤ n ≤ 25 (harían falta configuraciones con n − 3 valores, espectro {3,…,n−1} o
   {2,4,5,…,n−1} para n ≤ 17).
3. Asintótica: la única vía que veo hacia > 0,7 es la estrella de 6 rectas del retículo triangular con longitudes
   en progresión y condiciones de congruencia para matar las coincidencias aritméticas. Ganancia esperada pequeña
   (0,71–0,74) y prueba laboriosa.
