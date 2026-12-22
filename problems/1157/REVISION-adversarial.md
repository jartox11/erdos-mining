# Revisión adversarial del #1157 (22-12-2026)

**Veredicto: el teorema, la demostración, las consecuencias y el programa son correctos. Hay que corregir una atribución antes de enviar.**

## Objeciones

### Error
1. **Atribución falsa a Brown, Erdős y Sós (sección «What was known», q = 1).** El texto dice que Letzter y Sgueglia
   «credit the observation to Brown, Erdős and Sós (1973)». No es así: escriben «as already observed in [4]», y su [4] es
   Glock, Joos, Kim, Kühn, Lichev y Pikhurko (arXiv:2209.14177); Brown, Erdős y Sós es su [1]. Las otras dos fuentes tampoco
   atribuyen el caso a 1973. Redacción propuesta: «Letzter and Sgueglia give the short argument and credit the observation to
   Glock, Joos, Kim, Kühn, Lichev and Pikhurko (arXiv:2209.14177), who state the limit and the extremal examples».

### Hueco
Ninguno en la demostración.

### Redacción (menores)
2. **r = 2.** Griggs, Simonovits y Thomas remiten también a J. R. Griggs y G. R. Thomas, *Maximum size graphs with k-subgraphs of
   size at most k−2* (actas de Kalamazoo 1992, Wiley, 1995, pp. 1147–1154), donde dicen que hay una demostración y además la
   estructura de los grafos extremales. Conviene citarlo: es el precedente más cercano. El nombre aparece como «Gol'berg» en su bibliografía.
3. **Notación.** Letzter–Sgueglia y Chao–Huang–Liu usan k para aristas y s para vértices, al revés que la nota. Una frase evitaría confusiones.
4. **μ(∅).** μ se define para conjuntos no vacíos y luego se usa μ(∅) = 0. Ya se aclara entre paréntesis; basta definirlo para todo conjunto.
5. **Cota inferior para r < k ≤ (r−1)s.** Se cita sin referencia concreta. Letzter–Sgueglia la enuncian para s > r (su notación), que es justo k > r aquí.

## Comprobado a mano
- Equivalencia (2), con n ≥ k (incluido n = k) y vértices aislados.
- (3) y a ≤ s−1: la última componente, incompleta, aporta como mucho 1, y 1 ≤ q. Vale aunque las aristas compartan muchos vértices.
- Existencia de u, u ≥ q+g+1, c_{q+g} ≤ c y el recuento final; q+g ≤ t porque u ≤ t. Vale con A vacío y con g = 0.
  La cota superior no usa que las aristas sean distintas, así que las repetidas no la rompen. Para k ≤ r sí hace falta que el hipergrafo sea simple.
- Construcción: el primer árbol tiene al menos c aristas, las q mayores suman s−1 y las aristas son distintas también con r = 2.
- Fórmula cerrada: con m mod D = 0 el último término es max(0, ⌊−1/(r−1)⌋) = 0 y x = c·m/D. Con c = 1, r = 2, s = 2, q = s−1 y n = k (da s−1) también cuadra.
- «O(n) si y solo si k > (r−1)s»: para k ≤ r se tiene k ≤ (r−1)s y el valor C(n, r) no es O(n); para r < k ≤ (r−1)s el exponente es
  al menos s/(s−1); para k ≥ rs el valor es s−1. No falla con s = 2.
- C(k, r) ≥ k−r+1 = (r−1)(s−1)+q ≥ s−1, y los dos ejemplos con r = 3.

## Comprobado por cálculo
- `revision_adversarial_1157.py` (unos 90 s; salida en `results/revision_adversarial_1157.txt`): calcula ex desde la definición, con
  ramificación sobre los r-subconjuntos reales de [n] y un contador por cada k-subconjunto. Da 551 valores exactos con r de 2 a 5, sin
  discrepancias ni casos abandonados; 212 están en el rango principal con ex > s−1. Incluye k ≤ r y k ≥ rs.
- El mismo programa halla por fuerza bruta sobre particiones el número mínimo de árboles y coincide con (1) en 2925 ternas (e, s, q), e ≤ 26.
- `check_1157.py` se ha vuelto a ejecutar y pasa (unos 8 s). La lógica de A–D es correcta y las cifras citadas coinciden con la salida.
- La parte D ejercita de verdad el caso difícil: en 6000 grafos de prueba, 3494 tienen A no vacío y 575 tienen 0 < a < s junto con árboles.

## Novedad
- Leídas las partes pertinentes de los tres arXiv y de Griggs–Simonovits–Thomas, sección 2.1(a). «Elementary and completely understood» (p. 2 de Chao–Huang–Liu,
  t = 1, citando a Glock y otros) y «not hard» son fieles.
- Las búsquedas web no dan ningún enunciado del valor exacto para r ≥ 3, ni del límite para r ≥ 3 y q ≥ 2. No es prueba de ausencia.
- Sin consultar: el texto completo de Gol'berg–Gurvich (1987, en ruso) y el de Griggs–Thomas (1995). No se sabe si comentan el caso de hipergrafos.
- El valor es modesto: la extensión es directa, como ya reconoce la nota.

## Respuesta del autor (22-12-2026)
Corregidas las objeciones 1 a 5 en `WRITEUP.md`, `SUBMISSION.md` y `RESULTADO.md`. No queda ninguna abierta.
Después de la revisión se encontró y citó Wang–Liu (Axioms 2024, 544); no contiene el teorema para r ≥ 3.
