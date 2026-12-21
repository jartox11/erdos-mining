# Erdős #1206 — RESULTADO

**Veredicto: PARCIAL (computacional).** a(N) exacto para N = 375, …, 400 (26 términos nuevos de OEIS A401479),
con certificados comprobables. La pregunta asintótica (¿a(N) ≫ N?) no se toca.

- Antes: tabla exacta hasta 191 (informe del sitio), 300 (OEIS, L. Jack) y 374 (Hua Tu et al., 02-12-2026, con
  certificados y Lean en tres puntos). Sin envíos de terceros en erdosproblemaday a 21-12-2026.
- Ahora: a(375) = 301, …, a(400) = 323. Cotas inferiores: conjuntos de Sidon explícitos. Cotas superiores:
  árboles de ramificación con duales enteros (saltos en 375, 378, 384 —condicional— y 393).
- Verificación: `python verify_table.py 375 400` (biblioteca estándar) y un segundo comprobador escrito por un
  subagente a partir de la especificación (`independent/`), que llega al mismo rango.
- No certificado: N ≥ 401 (hay testigos hasta 460, pero faltan las cotas superiores; los certificados de los
  saltos 401 y 405 seguían calculándose al cerrar). Sin Lean. Sin revisión humana.
- Coste: todo en el portátil; la torre no se usó.

Archivos: `WRITEUP.md` (inglés), `SUBMISSION.md`, `table_375_400.csv`, `data/`, `certs/`, `hitting.py`,
`certify.py`, `check_cert.py`, `verify_table.py`, `independent/`, `RESEARCH.md`, `CLAIM.md`.
