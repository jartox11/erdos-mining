# Erdős #790 — cuaderno (21-12-2026, sesión `erdos-aditiva`)

Todo se ejecutó en el portátil (Python 3.14, Node 22). No se usó la torre.

1. **Selección.** Cribados los ≈75 problemas abiertos de combinatoria aditiva / Sidon / bases / sucesiones del
   catálogo `teorth/erdosproblems`: intentos en erdosproblemaday.com y repositorios «erdos <n>» en GitHub.
   Casi todos tienen parciales de 2026. Sin tocar: #155 y #187 (sin vía), #336 (reclamado y liberado, ver
   `problems/336/CLAIM.md`). El #790 tenía una pregunta finita planteada por el propio sitio.
2. **Recocido** (`anneal790.js n k B semilla iters`): minimiza el número de k-subconjuntos sin sumas de un
   n-conjunto de [−B, B].
   - (11, 5): 8 semillas × 4 min, mínimo 1 (nunca 0) → apunta a l(11) = 5.
   - (15, 6) y (16, 6): coste 0 en segundos → conjuntos de 15 y 16 sin 6-subconjunto sin sumas.
   - (17, 6): 9 semillas, hasta 40 min, B entre 13 y 28: mínimo 1. (18, 6): 5. (19, 6): 14. (20, 6): 37.
3. **Demostrador exacto** (`prove790.py`): diseño en WRITEUP §3.
   - Pruebas: (3,3) SAT, (4,3) UNSAT, (6,4) SAT, (7,4) UNSAT 433 llamadas (el informe del sitio: 825 con su
     método), (8,4) UNSAT, (10,5) SAT en 17 135 llamadas.
   - (11,5), `--jobs 8`: UNSAT, 55/55 ramas, 3 568 489 llamadas, 5957 s de CPU
     (`logs/prove_11_5_jobs8_first_run.log`).
   - Repetido con el código final (`--jobs 10`): `logs/prove_11_5_final.log`, huella en
     `logs/prove_11_5_final.sha256`.
   - Una pasada secuencial (memo global) se lanzó la primera; es mucho más lenta por ir en un solo hilo y no
     se usa como evidencia (su salida quedó fuera del repositorio).
4. **Búsqueda exhaustiva en intervalos** (`exhaust790.js B k objetivo`): resultados en `logs/exhaust_*.json`.
5. **Revisión.**
   - Subagente: `independent/verify790.js` + `independent/REPORT.md` (símplex exacto, certificados). Dos
     intentos suyos previos abortados por lentos (memo por hilo; elección perezosa de Q), sin veredicto;
     los registros están en `independent/aborted_*`.
   - Gemini 4 Neon (solo lectura, caso `erdos-790`): sin hallazgos que invaliden; 2 «debilita» (marcadores
     sin rellenar y una etiqueta de la tabla, corregidos) y 5 cosméticos (aplicados 4; el aviso de
     `--jobs` con `--log` no).
6. **Novedad**: ver RESULTADO.md.
