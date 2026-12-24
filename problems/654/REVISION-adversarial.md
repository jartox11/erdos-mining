# Revisión adversarial del #654 (24-12-2026)

Revisor: un subagente de Claude sin contexto previo, que recibió solo el WRITEUP, el código y los resultados. No es una revisión humana.
**Veredicto: se sostiene con correcciones; ninguna objeción grave.** Las correcciones las aplicó después la sesión autora; el revisor no ha vuelto a leer el texto corregido.

## Qué comprobó
- Los nueve puntos con código propio (razón doble en Z[√−3]): las 9 filas de la tabla, 0 de 126 cuádruplas concíclicas o alineadas, 0 de 84 ternas alineadas.
- Definición, monotonía y criterio de Ptolomeo (con el caso alineado).
- Reescribió la búsqueda y la ampliación en JavaScript (`independent/`): mismos conjuntos con K = 3 para W = 6, 7 (sin paridad) y 12 (n = 8) y W = 6, 8, 9 (n = 9); mismos
  candidatos y ninguna ampliación; control 1566 de 1566 también para los conjuntos de nueve puntos.
- Fuentes citadas y novedad: no encontró ningún enunciado anterior de f(9) ≤ 5.

## Objeciones y arreglo
1. (media) Control «3280 de 3280» con 4 conjuntos repetidos → quitados: 406 conjuntos, 3248 de 3248.
2. (media) Dos pasadas con K = 3 sin paridad sin mencionar → añadidas.
3. (media) «No todas la misma mediatriz» sin prueba → demostración añadida.
4. (media) Salidas y órdenes de la ampliación sin archivar → `results/extensions.txt` y órdenes en el WRITEUP.
5. (menor) «at all» leído como toda la retícula → «these boxes contain no…».
6. (menor) El control no cubre n = 9 con T = 5 → dicho en el texto.
7. (menor) Los verificadores dependían de `assert` y con `python -O` no fallaban → cambiados; probado con un punto alterado y `-O`.
8. (menor) «Hence 4 ≤ f(9)» atribuible a nuestros puntos → separado lo ajeno.
9. (menor) Repositorios sin nombrar → nombrados.
10. (menor) Recuentos con copias congruentes → añadidas las 31 y 109 clases.
11. (menor) Verificador y certificados en español → traducidos. Los comentarios de `exhaust654.c` siguen en español.

## Sin comprobar por el revisor
Las cajas mayores (n = 9 con W = 10 a 12; n = 8 con W = 14 y 16; K = 7 con W = 10; K = 1 con W = 7 y 9; K = 5, 6 y 19; K = 11 con n = 8; K = 15, 23 y 35 con n = 9), solo hechas con
el programa en C, que no compiló. Las pruebas ajenas de f(7) ≥ 4 y f(8) ≥ 4. El foro de erdosproblems.com, que no leemos.
