# Revisión adversarial del #256 (22-12-2026)

Un subagente de Claude recibió el escrito y los programas con el encargo de romperlos, y escribió código propio. No es una revisión humana.
**Sin objeciones de fondo.**

## Objeciones y arreglo
| objeción | estado |
|---|---|
| Cifras seguidas de «…» redondeadas y no truncadas (f(3), f(4)², f(5)) | corregido: truncadas |
| El error del paso 3 es absoluto (~1e-15 por factor), no relativo | corregido en el texto y en el programa |
| Las comprobaciones eran `assert` y desaparecen con `python -O` | corregido: ahora detienen el programa siempre |
| «Salvo signos» debía decir «salvo signos y orden» | corregido |
| `check_small.py` no demuestra M(a*)² < r | dicho en el texto y en el programa |
| El tiempo de n = 5 era optimista | corregido: 4 a 12 minutos |

## Qué comprobó
- Demostraciones a mano: fórmula (1), teorema 1, lema 4, saturación de VB, cobertura del árbol, razones monótonas y formas cerradas.
- Árbol propio (`independent256.py`): 1, 14, 671 y 57404 toros y las mismas 2.110.651 tuplas con n = 5; también coincide en n = 2, 3 y 4.
- Fuerza bruta: exponentes hasta 300, 60, 30 y 25 para n = 2, 3, 4 y 5, y unas 47.000 tuplas grandes al azar. Ninguna mejora el mínimo.
- `key()` frente a clases propias en 600 toros al azar de cada tipo; Sturm frente a 3.000 polinomios al azar.

## Qué no comprobó
- La novedad. Sus comprobaciones de tuplas finales usan doble precisión, y la cota superior exacta r depende del Sturm de `verify.py`, que probó pero no reescribió.
