# Revisión adversarial del #1207 (22-12-2026)

Revisor: un subagente de Claude, con script propio y copia limpia de la carpeta. No es una revisión humana.

**Veredicto:** las demostraciones aguantan; revisión menor. Ningún error en el Teorema 1, el Lema 4 ni los corolarios.

| objeción | gravedad | qué se hizo |
|---|---|---|
| Para m = 4 lo conocido era grado 10 (argumento aparte de Kandipati), no 11 | grave (atribución) | corregido en los tres textos |
| Faltaba lo ya sabido con m = 3 (arXiv:2611.05421) | menor | citado; se dice que lo nuevo es m ≥ 4 |
| El crédito al método de Kandipati se quedaba corto | menor | se dice que se sigue su prueba paso a paso y qué cambia |
| «N_d(m) es polinómico» no está probado | menor | «entre dos polinomios» |
| El Corolario 3 se podía afinar | menor | afinado a 2⌊(s+1)/2⌋ |
| verify.py no calculaba |T_Y|² ni cubre el paso 2 | menor | añadido |T_Y|²; lo que no cubre queda dicho |
| Falta N ≥ m en el paso 2, y detalles de estilo | menor | corregido |

Comprobaciones propias del revisor: ejecutó la demostración del lema con tensores explícitos en 13 conjuntos (en cada paso la
suma dio |T_Y|² > 0); cota inferior por búsqueda exhaustiva para d = 1 a 7 y todo s; paso 2 por recuento exacto con m = 3 en 4 conjuntos.
Novedad: no encontró ninguna cota anterior de P_d(n) con n polinómico en d, salvo lo que se deduce del #1088 y el caso m = 3.

Los cambios posteriores a la revisión (los de la tabla) los hizo la sesión autora; el revisor no los ha vuelto a leer.
