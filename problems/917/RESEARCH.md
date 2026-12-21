# RESEARCH — Erdős #917 (cuaderno, en castellano)

Sesión `erdos-tablas`, 21-12-2026.

## Novedad (21-12-2026)
- Ficha del sitio: solo su informe (27-07-2026). Ningún envío de terceros (mirado 13:20 y 14:30).
- El valor 47 ya aparece en el informe del sitio, leído del catálogo de McKay/Lalonde (17.036 grafos
  6-críticos de orden 12), sin promoverlo a la tabla. No hay artículo ni OEIS con f_6(12). Lo que se
  aporta es la regeneración independiente por geng, que el informe dice no haber hecho.
- El sitio usa la lectura literal (se permiten vértices aislados → máximo acumulado, f_6(7) = 15).

## Qué se ejecutó en la torre (`/root/917-nauty/`)
| Hora (CET) | Comando | Resultado |
|---|---|---|
| 13:58 | `geng -q -c -d5 n \| ./critA 6` y `./critB 6`, n = 6..11 | 1, 0, 1, 2, 22, 393 críticos; salidas idénticas |
| 14:14 | `geng -q -c -d5 12 47:66 > g12.g6` | 68.931.147 grafos; sha256 f7901597…e3a92649 |
| 14:17 | `./critA 6 < g12.g6` | `12 68931147 56949858 1`, `edges 47: 1` → ``KCp`f~}~v~^u`` |
| 14:21–14:33 | `./critB 6 < g12.g6` | `12 68931147 56949858 1`, `edges 47: 1`; salida idéntica a la de critA (`cmp` 0) |

sha256: `critA.c` 02f5d331…fdd5bc39e; `critB.c` 1ec69836…13c2dd78. nauty 2.9.3, gcc 13.3.0.
En el portátil: `python code/check_witness.py` → PASS (C5 ∨ C7, no 5-coloreable, 47 borrados 5-coloreables).
