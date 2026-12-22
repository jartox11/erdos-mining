# Revisión adversarial de la nota sobre #576

Hecha el 22-12-2026 por un subagente de IA (Claude) con el encargo de romper la nota. No es una revisión humana. No se ha modificado
ningún archivo revisado. Programa propio: `revision_adversarial_576.py` (biblioteca estándar, un hilo, unos 25 segundos).

## Veredicto

**El teorema, el corolario, la tabla, el lema (S), las dos construcciones y ex(16; Q_4) = 108 resisten.** No he encontrado ningún hueco en
los pasos 0 a 4. **Antes de enviar hay que corregir dos afirmaciones falsas del texto que rodea al teorema:** la cita de
Alon–Yuster (falta una raíz cuadrada, y con ella cambia «k ≥ 17» a «k ≥ 25») y la frase «so it fails from some t … on».
Ninguna afecta a la demostración; la primera, bien corregida, favorece a la nota.

## Objeciones, por gravedad

**1. (Grave, de cita) La hipótesis de Alon–Yuster está mal copiada.** La nota dice Δ(F) ≤ n/200. El teorema 1.1 de arXiv:1404.1182 pide
Δ(F) ≤ **√n**/200 (visto en el resumen de arXiv, en ar5iv y en el teorema tal como lo recogen Kostochka, McConvey y Yager). Al extraer el texto
del PDF se pierde el signo de la raíz, y de ahí puede venir el error. Consecuencias:
- Con n/200 el enunciado atribuido es falso: el propio artículo da un contraejemplo con Δ del orden de √(2n).
- Para F = Q_k hace falta √(2^k)/200 ≥ k, que se cumple desde **k = 25** (k = 24: 20,48 < 24; k = 25: 28,96 ≥ 25). El umbral «less than
  100000» está bien citado, pero para k = 17, …, 24 no se cumple la hipótesis de grado.
- «k ≥ 17» debe pasar a «k ≥ 25», y la parte nueva de t = 0 es 10 ≤ k ≤ 24, no 10 ≤ k ≤ 16.
- El mismo error está en `RESULTADO.md` y `SUBMISSION.md`.

**2. (Media, afirmación falsa) «So it fails from some t of size about 2^k/k on».** La segunda construcción solo prueba el fallo para
(2^k−2k+1)/(k−1) − 1 < t ≤ 2^k−2k−1, no para todo t posterior. Leída para k ≥ 3 es falsa: con k = 3 la fórmula da
23, 26, 30, **35, 41**, 48, 56 para n = 8, …, 14 y los valores de A402951 son 23, 27, 31, **35, 41**, 45, 50. Falla en t = 1 y 2, pero
vuelve a acertar en t = 3 y 4. La frase anterior, con su paréntesis, es correcta. Propuesta: «So it fails for all t between about 2^k/k and
2^k − 2k − 1». Para k fijo y n grande también falla, porque ex(n; Q_k) = o(n²). «The formula eventually fails», en «Not claimed», es correcto.
`RESULTADO.md` («falla para t del orden de 2^k/k») es aceptable.

**3. (Menor, antecedentes) Falta citar a Kostochka, McConvey y Yager**, *On a packing problem of Alon and Yuster*, Discrete Math. 339 (2016)
2785–2792. Amplían el teorema a e(G_1) ≤ n y Δ(G_2) ≤ √n/60 para n ≥ 10^9, con una condición sobre el vértice de grado máximo, y describen
los casos extremos. No cubre t ≥ 1: allí el complemento puede tener 2(2^k−k)−1 aristas, más de n = 2^k+1.

**4. (Menor, programa) `check_576.py` no comprueba «each inequality».** Faltan como comprobación explícita: el número de candidatos
a ≥ k−1+s−(b−1)(k+1), s' ≥ 1, m_R < τ(N−2qb), y las dos cotas de exclusión del paso 4 (kD por vértice, k(4τ−1) por posición). Sí
comprueba las demás y la copia final. Mi programa comprueba las que faltan, sin fallos. Basta escribir «asserting the main inequalities».

**5. (Menor, programa) Las comprobaciones usan `assert`**, que `python -O` desactiva. Conviene avisar de que no se ejecute con `-O`.

## Qué se ha comprobado y cómo

**Paso 0 (a mano).** Correcto. t = 0: no se borra nada y (1) queda m ≤ M−1. De Δ ≥ M sale m ≥ M y contradicción. s ≤ M da
M−1+ts ≤ τM−1.

**Paso 1 (a mano).** D+1 = 2qτ. b(D+1)+m_R ≤ m es exacto porque cada vértice borrado tiene grado residual ≥ D+1. (2) es estricta y m_R ≥ 0 da
b < N/(2q). v_1 es el primero en salir del grafo de N vértices, así que su grado es Δ. (3) usa m−Δ ≤ τs−1, que sale de (1).

**Paso 2 (a mano y por programa).** b = 0: vacío. b = 1: a ≥ k−1+s ≥ k, incluso con s = 1. Las c_i distintas existen porque q ≥ k (también q = k),
el código tiene al menos N/(2q) palabras y distancia ≥ 4, y por eso los N_Q(p_i) son disjuntos. Para v_i con i > 1 se usa grado total ≤ Δ:
correcto. 2q ≥ k+1 da s' ≥ 1. Al menos a−k+1 vértices tienen d ≥ g. La desigualdad final es estricta.

**Paso 3 (a mano).** Los recuentos cuadran (bk ≤ bq < N/2, |T| = N/2−b) y N−2qb > 0. g ≤ 4τ−1 es correcto.

**Paso 4 (a mano).** Los vértices de B están todos en posiciones impares, así que una arista de H entre dos de ellos no importa. Tampoco importa que v_j sea
adyacente en H a vértices de otro W_i: p_j no es vecina de esas posiciones. Hall: X no vacío, |Y| < |X| ≤ n' da una posición excluida para todo X. Correcto.
La suma da kτ(2q+4)−2k y, con b ≤ N/(2q)−1, exactamente (*). N/(2q) es entero porque q ≤ 2k−2 ≤ 2^{k−1}.

**Lema (S).** Inducción revisada caso a caso, con k = 3 incluido (no aparece el caso intermedio). Exhaustivo por programa para k = 2, 3, 4, 5
(con un vértice borrado fijo, por simetría) y 6.000 conjuntos hostiles para k = 6, …, 9. 2k−3 es óptimo: con 2k−2 falla para k = 3, 4, 5.

**Construcciones.** Tamaños, rangos y comparación correctos. Para k = 3, búsqueda exacta: la primera no contiene Q_3 en t = 0, …, 4 ni la segunda en
t = 0, 1. Por exhaustión propia, ex(8; Q_3) = 23 y ex(9; Q_3) = 27.

**Tabla y corolario.** Tabla recalculada con fracciones exactas: coincide. (*) falla para k ≤ 9. Corolario comprobado para 10 ≤ k < 1500, además de a mano.

**Grafos hostiles.** 29 familias para cada (k, t) = (10,0), (11,0), (11,1), (12,3), con el máximo de aristas permitido: bloques K_{D+1}, estrellas de
D y de D+1 hojas, muchos centros sobre las mismas hojas, centros de grado M−s con s desde 1 y el resto de aristas cargado sobre sus no vecinos,
circulantes. Con implementación propia y dos criterios de desempate (232 ejecuciones) y con `embed()` de la nota (116). Sin fallos. Se alcanzan casos
límite: s = 1, cero candidatos sobrantes, b = 31 (el máximo) en k = 10 y grado residual igual a D.

**`check_k4.py`.** Correcto.
- No puede fundir grafos no isomorfos: la forma canónica es la propia lista de aristas reetiquetada por una biyección, componente a componente.
  Una canonización imperfecta solo produciría duplicados.
- La generación no pierde grafos: todo grafo de e aristas sale de uno de e−1, y se contemplan 0, 1 o 2 vértices nuevos hasta 16.
- Comprobación independiente: el recuento de Burnside para 16 vértices y 0, …, 11 aristas da 1, 1, 2, 5, 11, 26, 68, 177, 497, 1474, 4601, **15144**.
  Coincide en todos los niveles, también en 9, 10 y 11, donde la nota no comparaba.
- La forma canónica no cambió en 3.000 grafos reetiquetados al azar.
- La búsqueda aleatoria solo aporta copias que luego se comprueban; si no encontrara una, no terminaría, pero no daría un falso positivo.

**Copia limpia.** Los dos programas terminan bien en una carpeta temporal limpia (2,5 s y 17 s) y su salida es idéntica a la de `results/`.

**Novedad.** Unas pocas búsquedas web (números de Turán de grafos casi generadores, empaquetamiento con pocas aristas, hipercubo) y la lectura de las partes
pertinentes de Alon–Yuster y de Kostochka–McConvey–Yager: nada da t ≥ 1. Lin y Yang (arXiv:2612.05794, diciembre de 2026) prueban un
teorema de empaquetamiento con (Δ_1+1)(Δ_2+1) ≤ n+1 y n grande; no se aplica, porque aquí Δ(H) puede ser casi n. Es una
búsqueda corta: no demuestra que el resultado sea nuevo.

**No comprobado.** El contenido de los repositorios que cita la nota, ni ex(n; Q_3) para n ≥ 10 (tomado de OEIS).

## Retoques de redacción

- «What was known», t = 0: «Δ(F) ≤ √n/200 … all k ≥ 25. Here t = 0 is covered for every k ≥ 10, so 10 ≤ k ≤ 24 seems to be new».
- «we prove it up to about 2^k/(8k²)»: según lo cerca que esté q de k, el límite va de 2^k/(8k²) a 2^k/(4k²). Mejor «at least about».
- «The generation is compared with A000664 up to 8 edges»: puede añadirse que el recuento de Burnside confirma los niveles 9, 10 y 11.
- Paso 4: convendría decir que las aristas de H dentro de B, o entre v_j y otros N_Q(p_i), no estorban.
- «The proof uses only that Q_k is a bipartite k-regular graph …»: añadir que las posiciones alejadas deben ser al menos N/(2q).

## Estado de las objeciones (nota de la sesión autora, 22-12-2026)

Resueltas las cinco: raíz cuadrada y rango k ≥ 25 corregidos en los tres textos (comprobado en el LaTeX de ar5iv), frase del rango de t reescrita,
Kostochka–McConvey–Yager citado, comprobaciones que faltaban añadidas a `check_576.py`, y aviso contra `python -O`. Los tres programas se
volvieron a ejecutar después en una copia limpia y terminan bien. Las citas de la nota que hace esta revisión son del texto anterior a los cambios.
