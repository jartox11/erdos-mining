# Erdős #790 — revisión adversarial (21-12-2026)

Cuatro revisiones, todas por IA; ningún humano ha revisado las matemáticas. Ninguna encontró nada que
invalide los Teoremas 1 y 2 ni el corolario l(11) = … = l(16) = 5.

## 1. Verificador independiente (subagente de Claude)

- Encargo: decidir Q(11,5) desde el enunciado, sin leer `prove790.py` y sin usar doble descripción. Se le dijo
  cuál era la afirmación a decidir (no cómo se había obtenido).
- Entrega: `independent/verify790.js`, `independent/REPORT.md` y salidas `independent/out_*.txt`.
- Resultado: Q(11,5) cierto, 2 127 301 nodos, 121 millones de PL exactos con certificado comprobado en
  enteros; repetido sin la simetría de reflexión (2 143 483 nodos). Casos de control correctos:
  (4,3), (7,4) ciertos; (3,3), (6,4), (10,5) falsos con contraejemplo.
- Debilidades que él mismo señala: no guarda certificados (auditar = volver a ejecutar); comparte con el
  original la reducción por ramificación sobre átomos.

## 2. Revisor a ciegas (subagente de Claude)

- Encargo: buscar errores en WRITEUP, SUBMISSION, `prove790.py`, ejemplos y registros, sin leer RESULTADO,
  RESEARCH ni `independent/`, y sin decirle que hubiera otras revisiones ni su resultado.
- Comprobó con código propio: el Teorema 2 (8008 subconjuntos) y los demás conjuntos explícitos; que no hay
  contraejemplo de 11 elementos en [−B, B] para B = 8, 10, …, 20 (exhaustivo) ni en rejillas de dos escalas;
  `build()` (4125 átomos, 55 por subconjunto); `prune(cut())` y `classify()` contra un cálculo exacto propio en
  unos 660 nodos y 17 800 clasificaciones, sin discrepancias; los veredictos del programa para k ≤ 4, n ≤ 9 y
  k = 5, n ≤ 10; 8 de las 55 ramas de (11,5) reejecutadas con los mismos recuentos; cifras de los documentos
  contra los registros.
- No comprobó: la ejecución completa de (11,5); el 178 de B = 12 (llegó a 138 antes de su límite de tiempo);
  las filas B = 13, 14; los textos externos (informe del sitio, erdosproblems.com).
- Hallazgos (ninguno invalida) y qué se hizo:

| hallazgo | gravedad | estado |
|---|---|---|
| El recocido para n = 17 no tenía registro en `logs/` | debilita (menor) | añadidos `logs/anneal/*.txt` (nueve ejecuciones, mínimo 1) |
| l(17) ≤ 6 se afirmaba sin la línea l(n+1) ≤ l(n)+1 | debilita (menor) | añadida en WRITEUP §1 |
| «CPU time» era tiempo de reloj sumado; SUBMISSION mezclaba las dos pasadas | cosmético | corregido |
| «run twice»: la primera pasada usó el programa antes de tres retoques, sin huella | cosmético | ya se decía en §3.4; se mantiene |
| 3 568 489 llamadas incluyen aciertos de memo | cosmético | aclarado (505 139 aciertos) |
| `exhaust_B15` vacío | cosmético | la búsqueda terminó después: 0 conjuntos, tabla actualizada a B ≤ 15 |
| «triple loop», «non-minimal» | cosmético | corregido |
| citas al informe del sitio no verificables por él | — | el informe se leyó en esta sesión (erdosproblemaday.com/report/790) |

## 3. Gemini 4 Neon, dos vueltas (solo lectura, sin ejecutar nada)

- Vuelta 1 (lemas y `prove790.py`): lemas 1–4 correctos; `build`, `cut`, `prune`, `canon/reflect`,
  `classify`, `solve` y `--jobs` implementan lo que dice el texto. Dos «debilita» de redacción (marcadores sin
  rellenar, etiqueta de una tabla) y cinco cosméticos; aplicados salvo el aviso de `--jobs` con `--log`.
- Vuelta 2 (documentos contra registros y `verify790.js`): cifras coherentes; certificados de infactibilidad
  y memo compartida del verificador, sólidos. Un «debilita»: el comando de reproducción del verificador
  necesitaba `--cap` (la tabla por defecto se llena). Corregido a `--cap 22` y vuelto a ejecutar tal cual:
  ver `logs/verify790_11_5_cap22_rerun.txt`.
- Salidas completas de Neon fuera del repositorio (`~/.claude/neon/salidas/`, caso `erdos-790`).

## 4. Sesión «erdos-pruebas»

Hace su propia revisión independiente (`revision_independiente_790.py` en esta carpeta es suyo); su informe
va aparte.

## Lo que sigue sin estar cubierto

- No hay prueba formal (Lean) ni registro de certificados: la confianza descansa en dos programas
  independientes en código y en el test de factibilidad, que comparten la misma reducción matemática.
- l(17) queda abierto.
