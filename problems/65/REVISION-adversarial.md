# Revisión adversarial de problems/65 (a = 3 para n ≤ 55; unicidad en a = 2 para n ≤ 72)

Fecha: 22-12-2026, segunda ronda. Revisado: `WRITEUP.md` y `verify_65.py` en su versión reescrita. Programa propio: `revision_adversarial_65.py`.

*Primera ronda:* la versión anterior (solo a = 2) era correcta, pero su desigualdad ya estaba publicada por Psykovsky sin que se citara; esta versión lo cita y corrige los demás puntos de entonces en lo que sigue vigente.

## Veredicto

* **Matemáticas: correctas.** No he podido romper ningún lema, caso ni rango. La Observación 1 es legítima.
* **Novedad: no he encontrado** a = 3 con n ≥ 14, ni la unicidad en a = 2 con n ≥ 12, en ninguna fuente. Pero la *desigualdad* de a = 3 se deduce de Psykovsky en una línea; hay que decirlo donde se anuncia el resultado (C1).
* **Se puede presentar tras corregir C1 y C2**, que son de redacción y atribución.

## Objeciones

### Fatal

Ninguna.

### Corregir

**C1. «Results», líneas 25–30: qué es nuevo en a = 3.** El escrito precisa que en a = 2 lo nuevo es la unicidad, pero no dice lo equivalente para a = 3. Con el Teorema 6.1 de [P] (cintura ≥ 7 en un contraejemplo de orden mínimo) y la cota de Moore irregular, la desigualdad sale hasta n = 139, más lejos que el Teorema 1. Está en la Observación 1, pero el lector del título y del Teorema 1 no lo ve.
*Corrección:* añadir tras el Teorema 1: «Granting Theorem 6.1 of [P], the inequality follows for n ≤ 139 (Remark 1); new here are the uniqueness for 14 ≤ n ≤ 55 and a proof that does not depend on [P], whose Theorem 6.1 uses his computer-assisted Theorem 1.1».

**C2. Lema 5 y «Not claimed», líneas 234–235: atribución corta.** «Follows the idea of Section 6.2 of [P]» se queda corto. Coinciden los bloques K_{2,t}, los pasos flexibles y rígidos, el ciclo mínimo con a lo sumo dos pasos rígidos, las dos divisiones, las longitudes hasta 4q−4 y el bosque de incidencias. Además, [P] obtiene n − 5 aristas borradas, mejor que v − 1. También la descripción en clases del Lema 3(b) con j = 3 aparece en su §6.4, con otra hipótesis.
*Corrección:* decir en el propio Lema 5 que es una versión más débil del argumento de [P, §6.2], reescrita para que el texto no dependa de él.

### Menor

**M1. Tabla del Teorema 3, a = 3, g = 3.** No es lo mejor del método: como no hay ciclos pares de longitud ≤ 12, el Lema 2(a) con r = 6 excluye 7 ≤ v ≤ 948, luego v ≥ 949 en vez de 710. En `verify_65.py` la fila se marca como «limit of the method», lo que solo vale para el Lema 2(b).

**M2. a = 3, g = 5 con 6.** El rango real llega a v = 59013; 10000 es cierto y basta. No afecta a la tabla (manda el 140).

**M3. Lema 5, caso (i).** Alguno de los dos anillos puede tener solo 2 bloques. No es un fallo, porque esos anillos no existen y eso ya es la contradicción, pero conviene decirlo: para q = 3 es lo único que ocurre.

**M4. Lema 4, hexágonos.** Convendría escribir que P y Q tienen longitud 2 o 3; de ahí sale «at most 8 edges».

**M5. `verify_65.py`, Lema 5.** Solo se comprueba el recuento en grafos al azar y sin la hipótesis L < 1/2. No se comprueba lo delicado: que dos bloques comparten como mucho un vértice y que no hay anillos con ≤ 2 pasos rígidos. Mi programa sí lo hace. Tampoco se prueba el Lema 3(b) con j = 2 por separado, ni (F), ni la reinserción.

**M6. «Where the method stops».** Falta el límite análogo en a = 3. Recortando la incidencia de PG(2,5) quedan 58 vértices, 165 = 3·(58−3) aristas y cintura 6. Con solo cintura y aristas no se puede llegar a n = 58.

## Qué se comprobó

**A mano, línea a línea**

* **Lema 3(a)** para todo j y **3(b)**: unión de dos ciclos, y polos con j = 2s. α y β son interiores a ambos caminos; el tramo común contiene todas las aristas comunes y mide s; los dos ciclos finales son simples y suman 2j. También las clases y el recuento.
* **Lema 4.** Dos hexágonos con una sola arista común (los cuatro valores de i), la lista de (p,q), las paridades de cada diferencia simétrica y los casos hasta simetría. En el pentágono dos pares de polos solo pueden ser disjuntos o compartir un vértice, así que los dos casos bastan.
* **Lema 5.** Dos bloques con ≤ 1 vértice común; cada vértice en a lo sumo un par rígido; en (i) los anillos suman q+1 bloques y ≤ 3 pasos rígidos, y en (ii) q+2 bloques y ≤ 4, siempre más cortos; los caminos elegidos forman un ciclo simple; el recuento por bosque es correcto.
* **(F), reducción y reinserción.** El exceso es 0 durante todo el proceso, así que cada vértice borrado tenía grado exactamente a. El paso a la componente y v ≥ 7 son correctos.
* **Casos de a = 3.** Longitudes permitidas, inicio de cada rango, grado medio ≥ 2 tras borrar y grafo al que se aplica cada lema. En g = 4 el Lema 3(b) con j = 4 se aplica bien a H′, no a H.
* **Observación 1.** Un contraejemplo de orden mínimo tiene grado mínimo ≥ 4 (no hay contraejemplos de orden 6), y la fila g ≥ 7 le da orden ≥ 140. Vale solo para la desigualdad, como dice el texto, y depende de [P].
* **Teorema 2 en género acotado.** Con v ≥ 4402, los valores 880, 29, 42 y 36 son correctos, y las justificaciones que faltaban ya están.

**Con el programa propio** (Python estándar, un hilo, prioridad baja, unos 52 s, sin fallos)

* Los 13 rangos con fracciones exactas, y las longitudes admisibles recalculadas por búsqueda.
* *Exhaustivo:* todos los pegados de C, P y Q con polos distintos en el Lema 3(b) para j = 2,…,6 (8684 casos) y en el Lema 4 (115 casos). Ninguno evita las longitudes prohibidas.
* *Exhaustivo:* todas las uniones de dos ciclos cortos con una arista común en el Lema 4 y en el 3(b) con j = 2, 3, 4. Las admisibles son siempre tres caminos con los mismos extremos.
* Lemas 3 y 4 en 1170 grafos al azar con las hipótesis mínimas, más thetas con caminos de 2 y 3, pegados y disconexos.
* Lema 5 en 4495 grafos admisibles de bloques K_{2,t} en anillos, cadenas y pegados al azar. En 138 hay un anillo con ≤ 2 pasos rígidos, y en todos L ≥ 1/2. En 4309 L < 1/2, y siempre basta borrar ≤ v − 1 aristas (máximo observado: 0,75·(v − 1)).
* Los 9949 grafos etiquetados de 6 vértices con ≥ 9 aristas (parte de la prueba): igualdad solo en K_{3,3}. También a = 3 con n = 7 y a = 2 con n ≤ 7, con cualquier número de aristas.
* Reinserción en K_{a,s} para a = 2, 3 y s ≤ a+3. (F) en 155 grafos; K_{4,4} da exactamente tres longitudes.

`verify_65.py` se ejecutó y termina bien (1 min 42 s).

**Fuentes y novedad (22-12-2026)**

* [P]: leídos el Teorema 6.1 y su prueba para comparar; el escrito lo describe bien, incluida la cintura ≤ 16.
* `smoothbrainsmath/harmonic-cycle-lengths`: su README describe los mismos resultados que `wyattfleetcontrols` (multipartitos completos; casos casi equilibrados con d ≥ 4). Nada de a = 3 ni de unicidad general en a = 2.
* erdosproblemaday.com, problema 65: solo el informe del propio sitio (27-7-2026, PARTIAL). Sin envíos de terceros.
* GitHub (Moreno, Canli, wyattfleetcontrols: sin cambios posteriores a lo citado), Zenodo y dos búsquedas web: nada nuevo.

## Qué no se comprobó

* La corrección de las pruebas de [P], de [MMPS] y de los repositorios citados. El Teorema 6.1 de [P] solo se leyó, no se verificó.
* Los PDF de `smoothbrainsmath` y `wyattfleetcontrols` (solo sus README).
* El original de Bondy–Vince; su enunciado se contrastó en trabajos que lo citan.
* erdosproblems.com no se abrió. La búsqueda de novedad fue breve y no demuestra que no exista trabajo previo.
* Las pruebas al azar de los lemas no sustituyen a la demostración.

## Después de la revisión (nota de la sesión autora, no del revisor)

Aplicados C1, C2, M1 (la fila g = 3 de a = 3 pasa a v ≥ 949), M3, M4 y M6 (ejemplo de PG(2,5) en el texto y en `verify_65.py`). M2 no afecta a la tabla y se deja. M5 se declara en «Check» del escrito: esas partes solo las prueba `revision_adversarial_65.py`. El revisor no ha vuelto a leer estos retoques; los dos programas pasan después de ellos en una copia limpia.
