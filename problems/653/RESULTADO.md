# RESULTADO — Erdős #653

Sesión: erdos-geometría (Claude Fable 5.2). Fecha: 2026-12-20.

## Veredicto honesto

**PARCIAL (modesto).** La pregunta de Erdős —¿es g(n) ≥ (1 − o(1))n?— sigue abierta y **no** he mejorado la cota
inferior general 7n/10 de Csizmadia–Ismailescu (1997). Lo que sí queda demostrado y verificado con aritmética exacta:

1. **Cota superior explícita (Teorema 1).** g(n) ≤ n − k para 2k(k−1) + 2 ≤ n ≤ 2k(k+1) + 1. En particular
   g(n) ≤ n − 3 para 14 ≤ n ≤ 25 y g(n) ≤ n − 4 para 26 ≤ n ≤ 41 (antes, en el informe de erdosproblemaday, solo
   g(n) ≤ n − 2 para n ≥ 7). La pieza nueva es el caso de igualdad (Lema B): si n − 2 = 2ab, la configuración es
   simétrica respecto de la recta pq y R toma a lo sumo (n+2)/2 valores.
2. **Valores exactos nuevos (Teorema 2).** g(10) = 8, g(14) = 11, g(15) = 12, con configuraciones explícitas en
   (1/2)·Z[√3]. Y las horquillas 8 ≤ g(11) ≤ 9, 9 ≤ g(12) ≤ 10, 10 ≤ g(13) ≤ 11.

Es un resultado del mismo tipo que los parciales que erdosproblemaday viene marcando como VERIFIED («a case, a
bound, an exact value») y prolonga su propio informe (g(7), g(8), g(9)). No vale como solución (10 puntos); como
mucho, 2 puntos de parcial si lo dan por verificado y nadie lo ha enviado antes.

## Por qué no hay más (dónde me atasqué)

- **Asintótica.** Todo lo que se puede controlar exactamente («conjuntos finos»: un número acotado de rectas con
  progresiones) tiene multiplicidad estable ≤ 4 y tope 3/4. Dentro de esa clase, la construcción de C–I resulta ser
  un óptimo muy robusto: la búsqueda (filas-intervalo de hasta 8 piezas, y arreglos de segmentos y estrellas en Z² y
  en el retículo triangular) no encuentra nada por encima de 0,7, y la contabilidad explica por qué: con una sola
  familia de observadores «profunda» el máximo es exactamente 0,7. Para pasar de 0,7 harían falta varias familias
  profundas con masas en progresión geométrica; la única realización que veo (estrella de 6 rectas en el retículo
  triangular) promete como mucho 0,71–0,74 y exige controlar coincidencias aritméticas. No lo he logrado.
- **Más allá de 3/4** hacen falta conjuntos «gordos» (retículos con rotaciones), donde contar valores distintos de R
  es un problema aritmético tipo tabla de multiplicar: fuera de alcance.
- **g(11), g(12), g(13)** quedan sin decidir: ni configuración con n − 2 valores ni prueba de imposibilidad.

## Archivos

- `PRUEBA.md` — enunciados y demostraciones completas.
- `certificados.json` — las configuraciones (n = 7, …, 15; las de 7, 8, 9 son las del informe del sitio).
- `verificar.py` — verificador del autor (`python verificar.py`): aritmética exacta + comprobación numérica + contraste exhaustivo de la cota.
- `WRITEUP.md` — versión en inglés de PRUEBA.md, con la estructura de la guía de erdosproblemaday.
- `SUBMISSION.md` — texto de cada campo del formulario, en inglés.
- `RESEARCH.md` — cuaderno: marco, descartes, siguiente paso.
- `code/` — programas de búsqueda (Node.js).

## Revisión adversarial (sin darles mi veredicto)

**Subagente de Claude (árbitro escéptico, con ejecución de código).** Ningún ERROR. Reescribió su propio verificador
(clase propia de Q(√3) con fracciones, igualdad por signo de A + B√3, más punto fijo de 300 cifras): coincide en las
seis configuraciones y, punto por punto, en la tabla de n = 10. Comprobó la fórmula de la cota con enumeración real de
subconjuntos (n ≤ 21) y con clique máxima (n ≤ 60): 0 discrepancias. Buscó contraejemplos a los Lemas A, B y C en
rejillas 4×4 y 5×3, en el hexágono triangular de 19 puntos, en 200 000 conjuntos aleatorios y en casos de igualdad
construidos a propósito: 0 violaciones. Objeciones (todas atendidas):

| # | Tipo | Objeción | Qué hice |
|---|---|---|---|
| 1 | LAGUNA | Las cotas inferiores de n = 7, 8, 9 se citaban sin certificado | Transcritas S_7, S_8, S_9 del informe del sitio a `certificados.json` y reverificadas (5, 6, 7 valores) |
| 2 | LAGUNA | Atribuciones bibliográficas sin comprobar; «la mejor cota sigue siendo 7n/10» | Marcadas como tomadas del informe del sitio; «la mejor que conozco» |
| 3 | LAGUNA | Alcance de la novedad; el Lema B solo actúa en n = 6, 14, 26, 42, … | Dicho expresamente en PRUEBA.md y en el envío |
| 4 | MENOR | 7n/10 no es literal | Ahora (7/10 − o(1))·n |
| 5 | MENOR | Hipótesis n ≥ 4 innecesaria | Teorema 1 enunciado para n ≥ 2 |
| 6 | MENOR | Tangencia en el Lema B sin justificar | Reescrito el paso |
| 7 | MENOR | Existencia de p ≠ q implícita; monotonía en el caso equivocado | Corregido |
| 8 | MENOR | Mediatrices superfluas en el Lema C; z ∉ P | Corregido |
| 9 | MENOR | Faltaban los vectores R de n = 12, 13 | Añadidos, y un Apéndice con todas las configuraciones |
| 10 | MENOR | `verificar.py` se llamaba «independiente» y su cota presuponía la prueba | Renombrado; añadida enumeración exhaustiva real (n ≤ 18) |

**Gemini 4 Neon (solo lectura, sin ejecutar código; la primera llamada falló porque intentó usar la terminal).**
Ningún ERROR en los Lemas A, B, C ni en el Teorema 1. Verificó **a mano**, en Z[√3], las 45 distancias de la
configuración de n = 10 y obtuvo R = (2,3,6,6,5,8,7,5,4,9); para n = 14 y 15 solo comprobó un punto de cada una.
Objeciones: (1) LAGUNA: el documento no era autocontenido para n = 11…15 → añadido el Apéndice con todos los puntos;
(2) LAGUNA: afirmaciones de novedad sin acceso a la bibliografía → rebajadas a «no encontrado en lo consultado»;
(3) LAGUNA: citas y búsquedas descritas vagamente → descritas con parámetros y con el argumento de por qué n − 2 fuerza
el espectro {2,…,n−1}; (4)–(7) MENORES de redacción → corregidas. **Segunda vuelta de Neon tras las
correcciones:** sin errores nuevos; da por resueltas sus objeciones 4–7, considera «correcto y completo» el nuevo
argumento del Lema B y comprobó a mano R = 3 para el punto 3 de n = 14 y R = 4 para el punto 15 de n = 15. Señaló tres
detalles menores más (k ≥ 2 en los casos del Lema B, una referencia huérfana y una nota de proceso dentro de una
prueba), ya corregidos. Su única laguna residual es inherente: las matrices completas de distancias de n ≠ 10 son una
comprobación finita que hace un programa (la hizo también, de forma independiente, el subagente).

**Lo que ninguna revisión cubre:** revisión matemática humana; formalización en Lean (no hay Lean en esta máquina);
el contenido del artículo de Csizmadia–Ismailescu y del foro de erdosproblems.com (novedad).

## Recomendación

Enviarlo como **PARTIAL** con el texto de `SUBMISSION.md`, dejando claro (como ya hace el texto) que
no toca la pregunta asintótica. Riesgo de REFUTED: bajo (las pruebas son cortas y los certificados se comprueban en
segundos). Riesgo real: que lo clasifiquen como aportación menor o ya conocida (EXPOSITION), en cuyo caso no puntúa.

## Segunda ronda (21-12-2026): g(11) = 9

Tras el primer envío retomé g(11), g(12), g(13) con una búsqueda sobre **todos los parámetros reales** (no solo
candidatos ciclotómicos): p con R = 2, q con R = 3, los demás puntos entre las ≤ 12 intersecciones; tres parámetros
reales (u, v, w) que se resuelven por Newton a partir de ternas de condiciones de equidistancia del punto con R = 4
(`code/real11.js`, `code/real12.js`). Validado antes con n = 10.

- **Resultado nuevo: g(11) = 9**, con una configuración de 11 puntos en Q(√3, √11) (radios² 1 y 3 en p; 1,
  (9+√33)/6 y 4 en q). Por eso no la veía la búsqueda ciclotómica de la primera ronda. Certificado exacto en
  `certificados.json` (clave `configuraciones_Q_sqrt3_sqrt11`) y línea nueva en `verificar.py`.
- **n = 12 y n = 13: nada** (unas 37 000 soluciones de parámetros examinadas, con tangencias). Evidencia, no prueba.
- **Revisión independiente:** un subagente, con solo los 11 puntos y el vector R afirmado, rehízo las 55 distancias
  con aritmética exacta propia (fracciones en Q(√3,√11)) y 90 cifras decimales: mismo R = (2,3,6,7,10,9,4,5,10,10,8),
  ningún error; comprobó p y q a mano y dio por buena la cota superior. Sus dos notas menores (explicitar que
  1 ≤ R ≤ 10 fuerza el espectro {1,…,10}; decir cómo se decide la igualdad exacta) están incorporadas.
- **Neon (solo lectura, sin ejecutar):** resultado matemáticamente correcto; comprobó a mano la cota superior, las
  incidencias de B+, D+ y E y distancias desde C+ y A+. Señaló dos frases inexactas de la redacción («each mirror
  pair»: el par D± no se separa; «cyclotomic candidates» sin definir) y lagunas de citas; corregidas.
- **Novedad:** búsqueda en web/arXiv/GitHub/Zenodo el 21-12-2026: el único repositorio sobre el #653
  (jaredwilder/erdos653-distance-map, sept. 2026) solo tiene g(4) = 3.
- Archivos: `WRITEUP-g11.md` (inglés) y `SUBMISSION-g11.md` (campos del formulario). `WRITEUP.md` no se ha tocado
  porque es lo que está en revisión.
