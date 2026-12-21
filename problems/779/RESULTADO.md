# RESULTADO — Erdős #779 (Deaconescu)

**Veredicto: resultado PARCIAL verificado. No es una solución: el problema para todo n sigue abierto.**

## Qué queda demostrado

Para todo 2 ≤ n ≤ 600 existe un primo p con p_n < p < P_n = p_1···p_n tal que P_n + p es primo.
`witnesses.jsonl` da un p explícito por cada n y un certificado que **demuestra** la primalidad de p y de P_n + p
(n ≤ 12: división por tentativa; n ≥ 13: test N − 1 de Brillhart–Lehmer–Selfridge con p = Q·k + 1,
Q = p_1···p_j, Q³ ≥ P). El enunciado del teorema y su demostración (10 líneas) están en `WRITEUP.md`.

## Qué es nuevo y qué no

- Antes: el informe del sitio (27-07-2026) certifica con APRCL solo n ≤ 100. Deaconescu (n ≤ 1000) y la tabla de
  A005235 (n ≤ 4600) usan el menor desplazamiento y primos probables. **Estos datos previos los tomo del informe
  del sitio y de una búsqueda web; no he abierto las fuentes primarias.**
- Nuevo: prueba (no primalidad probable) para 101 ≤ n ≤ 600, y un método que hace barata la certificación.
- No aborda la expectativa de Erdős de que el menor p es n^{O(1)}: aquí p ≈ P^{1/3}.

## Verificación

| Qué | Dónde | Resultado |
|---|---|---|
| `verify779.py witnesses.jsonl` por tramos 2–300 (con `--selftest`), 301–450, 451–540, 541–600 | torre, 21-12-2026 13:17–13:24 | 0 fallos en los cuatro; selftest PASS |
| `verify779.py witnesses.jsonl 2 120 --selftest` sobre el archivo ya descargado | portátil | 0 fallos; selftest PASS |
| Subagente adversarial (sin mi veredicto) | — | Lemas A y B correctos; no logró que se aceptara ningún compuesto (fuerza bruta x ≤ 30000); 8 registros (n ≤ 40) recomprobados con código propio. Halló un hueco de validación (p no entero en la rama `trial`) y fallos de robustez: corregidos |
| Gemini 4 Neon, solo lectura | `~\.claude\neon\salidas\20261221_124510.md` | Mismos defectos de validación; teorema y rama BLS correctos |
| Novedad en el sitio | /problem/779 y /submissions, 21-12-2026 13:16 | Ningún envío sobre #779 |

**No comprobado:** el rango 121–600 no se ha vuelto a verificar en el portátil (va ~10× lento hoy); la
verificación completa es la de la torre, con el mismo `verify779.py` (misma huella). Tras corregir el verificador
no se ha repetido la revisión adversarial sobre la versión final. Sin Lean ni revisión humana.

## Huellas (sha256)

- `witnesses.jsonl` bafc8f47e36fa1d1de759f3707e8809d46447a56de94557171e2828696df7ba0 (599 líneas, n = 2..600)
- `verify779.py` 08f146aee17ff56a9ded0c58ad4b94c183f7195d522be82bd6c5f1a54e81e5dc
- `search779.py` 202b1feb352c30540ff2018878316f602de9404e33add05592e77b93d1fa7364

## Torre

`/root/779-cerrar`: `python3 search779.py 2 1000 10 w.jsonl` (12:37, luego 4 procesos desde 12:42);
verificación con `finish.sh` (13:17). La búsqueda sigue corriendo con 4 procesos hacia n = 1000; lo que pase de 600
no está verificado ni forma parte de este resultado.

## Archivos

`WRITEUP.md` (inglés), `SUBMISSION.md` (por campos; nada enviado), `witnesses.jsonl`, `verify779.py`,
`search779.py`, `CLAIM.md`.

## Ampliación (21-12-2026, tarde): 2 ≤ n ≤ 700

- La búsqueda siguió hasta tener contiguo n ≤ 717 y **la paré** (15:38): en n ≈ 716 cada valor cuesta 18–37 min de
  CPU, n = 1000 no era alcanzable hoy. `w.jsonl` de la torre conserva hasta n = 720 (701–717 sin verificar).
- `witnesses700.jsonl` (699 líneas, n = 2..700; sha256
  13d6cc4a0b0313ebd81dd8d9250156e7124cf98646d630995aa7c40cfc043d48). Sus primeras 599 líneas son idénticas a
  `witnesses.jsonl`.
- Verificación del tramo nuevo en la torre con el mismo `verify779.py` (misma huella): 601–630 (con selftest),
  631–655, 656–678, 679–700: 0 fallos en los cuatro, 15:38–15:42. El tramo 2–600 es el ya verificado por la mañana;
  **no** he vuelto a pasar 2..700 de una sola vez ni nada de 601–700 en el portátil.
- Segundo envío posible: `SUBMISSION-700.md` (nada enviado). Novedad: a las 15:38 no había ningún envío sobre #779
  publicado en el sitio.
