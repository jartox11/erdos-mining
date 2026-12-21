# Erdős #600 — cuaderno de investigación

Sesión `erdos-grafos` (Fable 5.2), 20-12-2026.

## Enunciado exacto

(erdosproblemaday.com/problem/600, formalización de Formal Conjectures; redacción
autoritativa en erdosproblems.com/600.)

> Sea e(n,r) el mínimo tal que todo grafo de n vértices con al menos e(n,r) aristas, cada
> una contenida en al menos un triángulo, tiene una arista contenida en al menos r
> triángulos. Sea r ≥ 2. ¿Es cierto que e(n,r+1) − e(n,r) → ∞ cuando n → ∞?

Variante en la misma página: ¿e(n,r+1)/e(n,r) → 1? Ruzsa y Szemerédi: e(n,r) = o(n²) para
r fijo. Origen: P. Erdős, *Some problems on finite and infinite graphs*, Contemp. Math. 65
(1987), 223–228. Estado en la base de datos: abierto. Relacionado: #80.

## Referencias

- I. Z. Ruzsa, E. Szemerédi, *Triple systems with no six points carrying three triangles*,
  Combinatorics (Keszthely 1976), Colloq. Math. Soc. János Bolyai 18 (1978), 939–945.
- F. A. Behrend, *On sets of integers which contain no three terms in arithmetical
  progression*, Proc. Nat. Acad. Sci. USA 32 (1946), 331–332.
- J. Fox, P.-S. Loh, *On a problem of Erdős and Rothschild on edges in triangles*,
  Combinatorica 32 (2012), 619–628 (arXiv:1106.0290) — problema de densidad (#80).
- Informe de trabajo del sitio (28-07-2026), erdosproblemaday.com/report/600: tabla
  exhaustiva de e(n,r) para n ≤ 10; fórmulas cerradas para r = n−2, n−3; identifica como
  «lema que falta» un empaquetamiento creciente de inserciones compatibles en un grafo
  extremal. No contiene la desigualdad del gemelo ni el resultado de limsup.

## Qué se ha obtenido (ver PROOF.md)

1. Lema del gemelo: añadir a G ∈ 𝒢_r un vértice no adyacente a v con el mismo vecindario
   que v da un grafo de 𝒢_{r+1}. De ahí F_{r+1}(n) ≥ F_r(n−1) + ⌈2F_r(n−1)/(n−1)⌉.
2. Suma de colas: Σ_{n>n_1} D_r(n)/(n(n+1)) ≥ F_r(n_1)/(n_1(n_1+1)).
3. Con Ruzsa–Szemerédi: limsup D_r(n) = ∞, y D_r(n) ≥ n^{1−ε} para infinitos n.

## Intentos fallidos / por qué no sale «para todo n»

- **Inserciones locales en el grafo extremal** (añadir una no-arista uv con
  1 ≤ codeg(u,v) ≤ r, o aristas de u hacia un conjunto X): exigen pares no adyacentes con
  codegrado pequeño. En grafos densos de 𝒢_r (n^{2−o(1)} aristas) el codegrado medio de un
  par no adyacente es ~d²/n ≫ r, y no se puede descartar que el extremal no tenga ningún
  par bueno (ejemplos finitos sin pares buenos: GQ(2,2) y GQ(2,4) para r = 2, octaedro para
  r = 3).
- **Borrar un vértice y reponerlo como gemelo** en el propio extremal de n vértices:
  ganancia d(v) − d(u) − o(u), con o(u) = n.º de aristas de N(u) cuyo único triángulo pasa
  por u. En un extremal casi regular es ≤ 0 (para r = 2, o(u) = d(u)/2).
- **m gemelos a la vez desde n−m**: la ganancia es ≈ la que conserva la densidad, con
  error O(ρ·m²); no da contradicción en los n donde la densidad normalizada no cae.
- **Monotonía de la densidad**: la propiedad no es hereditaria (aristas huérfanas); el
  promedio sobre borrados solo da F_r(n) ≤ F_r(n−1)·n/(n−3), insuficiente.
- Dato: en la tabla del sitio, e(n,3) − e(n,2) = (0,3,2,6,6,6,3,8) para n = 3..10; el
  valle en n = 9 coincide con un extremal muy simétrico (K₃□K₃). Es coherente con que la
  diferencia pueda ser pequeña en n «especiales», que es justo lo que el método no controla.

## Siguiente paso

- Para cerrar el problema: (a) probar que un extremal de 𝒢_r con n grande siempre admite
  ω(1) modificaciones locales compatibles, o (b) probar una monotonía aproximada de
  F_r(n)/(n(n+1)) con margen, o (c) encontrar una construcción en 𝒢_{r+1}(n) que no parta
  de un extremal de 𝒢_r. Para r = 2 el objeto es un sistema de ternas lineal (6,3)-libre;
  la vía (a) equivale a acotar los sistemas en los que todo par no colineal tiene ≥ 3
  vecinos comunes.
- Formalización en Lean: no hecha (no hay toolchain de Lean en la máquina). El Lema 1 y la
  suma telescópica son formalizables sin dificultad; (RS-sup) y (RS-inf) habría que
  tomarlos como hipótesis.
