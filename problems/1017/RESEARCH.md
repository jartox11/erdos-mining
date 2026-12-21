# RESEARCH — Erdős #1017 (cuaderno, en castellano)

Sesión `erdos-tablas`, 21-12-2026.

## Novedad (21-12-2026)
- Ficha del sitio: solo el informe propio del sitio (29-07-2026, tabla hasta n = 7); ningún envío de terceros.
- github.com/plasma-ai/erdos-1017 (creado 02-11-2026, último push 20-12-2026; Palomar
  PALOMAR-2026-11-11-000003): asintótica f(n,k) = n²B(k/n²) + o(n²) en Lean. Sin tablas exactas.
  Rebaja el interés del parcial; se cita en la primera frase del WRITEUP.
- OEIS: nada (A007268, A007269, A263341, A115196 no son esta sucesión). `gh search code`: nada.

## Qué se ejecutó en la torre (`/root/1017-nauty/`)
| Hora (CET) | Comando | Resultado |
|---|---|---|
| 13:25 | `./dp_labelled 5..8` | dp5..dp8.txt; n = 8 tarda 60 s |
| 13:25 | `geng -q n \| ./cp_geng` n = 5..9 | geng5..geng9.txt; n = 9 tarda 39 s, máx. 2.220.655 estados memo |
| 13:28–14:26 | `geng -q 10 26:45 r/120 \| ./cp_geng26 26` ×120 partes (6 hilos, luego 3) | **abandonado**: 79 partes de 120; en las partes densas la tabla memo (2^26 entradas) se desborda («memo table full»). n = 10 exigiría un solver con ramificación y poda. No se usa nada de esta pasada. |
| 13:31 | `./cp_geng_c 0 certsN.txt` n = 7, 8, 9 | certificados; salida idéntica a la primera pasada |
| 13:33 | `python3 check_certs.py certsN.txt --exact N` | n = 7 (1 s), n = 8 (19 s), n = 9 (≈10 min): PASS |

Huellas sha256: `dp_labelled.c` 60d143d5…6300e02; `cp_geng.c` (versión con certificados) 4423434a…8f129e2fd;
`check_certs.py` bb252cff…c713dea; `certs9.txt` f2edd708…da8f3341. nauty 2.9.3, gcc 13.3.0.

## Notas
- La primera versión de `check_certs.py` fallaba con el grafo vacío (línea sin bloques); corregido.
- Ojo al ver salidas por ssh en consola: los `~~` pueden mostrarse duplicados; los archivos traídos a
  `results/` son la referencia.
- El testigo de F(9,28) = 13 es K̄₃ ∨ (K₅ ∪ K₁): familia «mixta» del README de plasma-ai.

## Revisión adversarial (21-12-2026)
- Gemini 4 Neon (solo lectura, 422 s): «correcto con erratas». Aplicado: errata del salto en n = 7 (es K₇ menos
  dos aristas), prueba a mano de ν₃ ≤ 7 completada (t₁ ≤ 6, t₁ + 3t₂ ≤ 10), tono del punto sobre Győri,
  `check_certs.py` endurecido (longitud graph6, todos los k presentes, código de salida), nuevo
  `check_noniso.py` (forma canónica propia: no-isomorfismo por pares sin nauty), más controles negativos,
  §5 con `certs7.txt`.
- Tras las correcciones, en el portátil (Python 3.14): `check_certs.py certs8.txt --exact 8` PASS;
  `check_certs.py certs9.txt --exact 8` PASS; `check_noniso.py` PASS para n = 8 (12.346) y n = 9 (274.668);
  `negative_controls.py` PASS (11 de 11 rechazados).
- Subagente Claude (revisión ciega, 35 min): «correcto con erratas»; mismas erratas que Neon (ya corregidas).
  Comprobó con programas propios (en `%TEMP%\claude-scratch\rev1017\`): DP numpy sobre todos los grafos
  etiquetados de n = 7 y n = 8 (histogramas idénticos, 169 celdas); ILP (scipy/HiGHS) sobre las 28 filas de
  las tablas, las 1044 líneas de `certs7.txt` y 400 aleatorias de `certs8.txt` (0 discrepancias); n = 9 sin
  nauty para k ≥ 27 (recuentos de clases y F(9,27..36) coinciden). No comprobó de forma independiente
  F(9,k) para 21 ≤ k ≤ 26 (solo los testigos). Añadido a raíz de su informe: `certs9.txt.gz` y salidas
  n = 5, 6 en `results/`.
