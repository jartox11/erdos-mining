# Revisión adversarial del #555 (22-12-2026)

Subagente separado, con programa propio (dos caminos de longitud m entre vértices opuestos; contrastado con un DFS ingenuo en
400 grafos aleatorios). **Veredicto: no pudo refutar las matemáticas.** Leyó las demostraciones línea a línea y no halló
monocromáticos en 27 coloraciones, hasta 42 vértices, incluidos k = m = 4, k = 5 con m = 4 y m = 5, y casos con S ≠ ∅. La
aritmética de las tablas y la comparación con el survey se comprobaron con un script (k < 150, m < 200).

| objeción | arreglo |
|---|---|
| Se atribuía de más la idea del vértice de corte (Yi Yu usa un argumento parecido para k = 2m) | Citado en WRITEUP §2 y en SUBMISSION |
| Los controles negativos de `check555.py` no podían fallar | Ahora se exigen con `require` |
| Si k−1 divide a 2m−1, el plano afín clásico supera al Teorema 1 | Dicho en WRITEUP §4 y en SUBMISSION |
| La fuerza bruta no cubría el caso (b) | Añadido k = 5, m = 4 (27 vértices) |
| Menores: falta «v > 2»; etiquetas (a)/(b) confusas en el código | Corregidos |

Después de la revisión, los dos programas se ejecutaron de nuevo en una copia limpia. Las correcciones no las ha vuelto a leer el revisor.

Laguna que queda: el artículo de Sun, Yang, Xu y Li (2006) es de pago y no se ha leído; se conoce por el survey y por citas.
El survey (2026), Knierim–Su (2018) y el wiki de plasma-ai (2026) le atribuyen exactamente 2(k−1)(m−1)+2 o su asintótica.
