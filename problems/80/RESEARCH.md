# RESEARCH — Erdős #80 (cuaderno, en castellano)

Sesión `erdos-tablas`, 21-12-2026.

## Novedad (21-12-2026)
- /problem/80: solo el informe del sitio (12-08-2026, M_k(n) hasta n = 9). Sin envíos de terceros.
- /report/600 del sitio: e(n,r) hasta n = 10 y dice de n = 11, 12 «I did not run either». e(n,r) = M_{r−1}(n) + 1.
  /problem/600 tiene dos envíos (el nuestro y el de Alcántara, asintótico, sin tablas nuevas).
- **k = 1 tocado:** OEIS A400028 (Albayrak, 23-11-2026; hasta n = 25) y github.com/alpalbayrak91-boop/erdos-kucuk-degerler
  (e(n,2), n ≤ 14, CP-SAT). M_1(n) = 3·a(n).
- k ≥ 2 en n = 11: no encontrado en la primera búsqueda. **Corrección tras la revisión de Neon:** para k = 4..8
  M_k(11) = ex(11, B_{k+1}) (números de Turán de libros), publicados en Yan–Zhan arXiv:2010.09973
  (40, 42, 45, 48, 50; y n = 10: 31, 33, 36, 40, 40). Nuevo de verdad: solo M_2(11) = 30 y M_3(11) = 36.
- nyapicom/erdos80-books y similares: Lean de la parte (i) (Fox–Loh); sin valores pequeños.

## Qué se ejecutó en la torre (`/root/80-nauty/`)
| Hora (CET) | Comando | Resultado |
|---|---|---|
| 16:40 | `geng -q n \| ./mk_geng` y `./mk_labelled n`, n = 3..8 | máximos y recuentos etiquetados por booksize idénticos; = sitio |
| 16:45 | `geng -q 9, 10 \| ./mk_geng` | n = 9: 0,18,21,27,28,30,32,36 (65.249 clases admisibles); n = 10: 0,18,26,31,33,36,40,40,45 |
| 16:47 | `./mk_check` n = 3..10 | idéntico a mk_geng en todas las estadísticas |
| 16:48–17:08 | n = 11: `geng -q 11 r/120 \| tee >(mk_check) \| mk_geng noaut`, 3 trabajadores, nice 10 | 1.018.997.864 grafos; 0,21,30,36,40,42,45,48,50,55; ambos idénticos; 280.531.697 clases admisibles |

sha256: `mk_geng.c` 392c71f6…71cb996a; `mk_check.c` 08ed8c49…b49d747d1; `mk_labelled.c` 3cb76922…f3300732b;
`merge80.py` b2a8c0a9…bfb69e1cb. nauty 2.9.3, gcc 13.3.0.

## Notas
- Se intentó una comprobación SAT propia (contadores secuenciales, ruptura de simetría lexicográfica): los UNSAT
  de n = 8, 9 tardaban minutos a prioridad baja y con simetría iba peor; se retiró el script. No se usa.
- El turno se cortó a las ~17:06 mientras esperaba; la pasada de la torre terminó sola (17:08) y se fusionó después.
