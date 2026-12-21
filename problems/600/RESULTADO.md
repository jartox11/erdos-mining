# RESULTADO — sesión `erdos-grafos` (grafos / Ramsey / hipergrafos), 20-12-2026

## Veredicto: PARCIAL (Erdős #600). Ninguna solución completa.

**Problema #600.** ¿e(n,r+1) − e(n,r) → ∞ para r ≥ 2 fijo? (e(n,r) = mínimo número de
aristas que, en un grafo de n vértices con toda arista en algún triángulo, fuerza una
arista en ≥ r triángulos.)

**Demostrado** (PROOF.md):

1. Desigualdad del gemelo: e(n,r+1) − 1 ≥ (e(n−1,r) − 1)·(1 + 2/(n−1)).
2. Σ_{n>n_1} (e(n,r+1) − e(n,r)) / (n(n+1)) ≥ (e(n_1,r) − 1)/(n_1(n_1+1)) para todo n_1.
3. Con Ruzsa–Szemerédi: limsup (e(n,r+1) − e(n,r)) = ∞ y, para todo ε > 0, la diferencia
   es ≥ n^{1−ε} para infinitos n. Versión localizada: hay un n así en cada tramo en que
   la densidad normalizada cae a la mitad.

**No demostrado:** que la diferencia tienda a infinito (para *todo* n grande), que es lo
que pregunta Erdős. El método no puede darlo: la ganancia del gemelo es exactamente la
que conserva la densidad, y no se sabe que la densidad normalizada sea monótona. Tampoco
se aporta nada a la segunda pregunta (cociente → 1).

**Comprobado:** `verify_600.py` (lema por fuerza bruta en todos los grafos de ≤ 6
vértices; F_r(n) recalculado para n ≤ 6; desigualdad contrastada con la tabla exhaustiva
del sitio hasta n = 10, que para n = 7..10 no se ha reproducido aquí). Revisión
adversarial de un subagente: «correcto con erratas», 8 objeciones menores, todas
incorporadas. Revisión de Gemini 4 Neon (2.ª vuelta; la 1.ª llegó vacía):
«correcto con erratas», 5 objeciones menores o de estilo, todas incorporadas. Ninguna
objeción abierta. Ambos revisores coinciden en que no responde a la pregunta original y
en que el texto lo dice.
No formalizado en Lean.

**Valoración honesta.** Es una observación corta y elemental (duplicar un vértice y
telescopar). Ni el informe del sitio (28-07-2026) ni la búsqueda bibliográfica del
revisor la contienen, pero puede ser folclore. Como envío sería tipo PARTIAL; el riesgo
es que lo califiquen de avance menor, no que lo refuten.

## Lo que no salió

- **#84** (número de conjuntos de longitudes de ciclos; falta f(n)/2^{n/2} → ∞): muchas
  horas sin resultado. Conclusión heurística, no demostrada: la reducción a conjuntos de
  diferencias (camino con vértice central) probablemente solo da Θ(2^{n/2}), así que esa
  vía no puede cerrar el problema. Detalle en NOTAS_84.md.
- Descartados tras mirarlos: #1035 (umbral τ_4: enumeración inviable sin nauty), #617
  (r = 5: lo trabaja Kawane; holgura de 30 aristas), #614, #616, #1032.

## Archivos

CLAIM.md · PROOF.md · verify_600.py · RESEARCH.md · NOTAS_84.md · SUBMISSION.md
