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

## Ampliación (24-12-2026): 2 ≤ n ≤ 1000

**Veredicto: PARCIAL verificado. Lo nuevo es 801 ≤ n ≤ 1000; el problema para todo n sigue abierto.**

- La búsqueda se retomó en la torre el 23-12-2026 (14 procesos en vez de 4): 718 y 723–800 de 20:48 a 21:18
  (701–717 y 719–722 ya estaban desde el 21-12) y 801–1000 de 21:18 a 03:08 del 24-12. Unas 67 horas de CPU para los 200 registros nuevos (9,2 millones de k que pasan la criba y se prueban); n = 835 es
  el más caro (2,8 horas de CPU).
- `witnesses1000.jsonl` (999 líneas, n = 2..1000; sha256
  5728b2f0d58e4837e7e8a2e547db07936d92c88ab1db5e92bb648ea7c90c08fb). Sus primeras 699 líneas son idénticas a
  `witnesses700.jsonl`. Una línea por n, solo las claves documentadas.
- En n = 1000: P + p tiene 3.393 cifras y p tiene 1.138 (j = 389, k = 389862). En 801–1000, k va de 291 (n = 808)
  a 1.354.673 (n = 989).

### Novedad

- **701–800 no es nuevo:** backlands420 lo publicó el 23-12-2026 (primer commit 18:44 UTC con 701–754, segundo
  20:13 UTC con 701–800; github.com/backlands420/erdos-779-proved-701-754), con este método y código propio. Nuestra
  búsqueda de ese tramo es independiente y coincide con la suya en el par (j, k) en 99 de 100 casos; en n = 795
  tenemos k = 253410 y ellos k = 1515845. No hemos ejecutado su archivo ni su comprobador.
- **801–1000:** el 24-12-2026 a las 03:30 no había nada publicado (página del problema, sus tres envíos, GitHub
  por «erdos 779» y «Erdos779», Zenodo). PedroFR91 tiene pruebas ECPP del testigo mínimo hasta n = 576.

### Verificación

| Qué | Dónde | Resultado |
|---|---|---|
| `verify779.py witnesses1000.jsonl` en 21 tramos que cubren 2..1000 (2–300 con `--selftest`) | portátil (la búsqueda fue en la torre), 24-12-2026 | 0 fallos en los 21; selftest PASS; unos 100 minutos de CPU |
| `revision_independiente_779.py witnesses1000.jsonl 6` | portátil | 999 registros válidos, rango contiguo 2..1000 |
| Revisor nuevo a ciegas, `revision_independiente_779_b.py` (no leyó los otros dos verificadores antes de escribir el suyo) | portátil | 300/300 registros de 701..1000 pasan su prueba BLS; p y P + p pasan su Miller–Rabin (bases 2, 3, 5) y Lucas fuerte en los 300 |
| Controles negativos del revisor nuevo | portátil | 250 de 251 mutaciones rechazadas (la aceptada es legítima: n = 13 por división real); 377 certificados de números de Carmichael y 1.154 compuestos que cumplen la parte de Pocklington, todos rechazados |
| Lectura de `verify779.py` por el revisor nuevo | — | Ningún camino para aceptar un registro inválido. Tolerancias: primos repetidos dentro de un grupo o entre grupos, claves desconocidas ignoradas, línea repetida para un mismo n (gana la última), `--selftest` con pocas mutaciones. No se ha tocado `verify779.py` para que siga siendo el archivo de los envíos anteriores |

**No comprobado:** el revisor nuevo solo pasó su verificador a 2..150 y 701..1000. No hay segunda biblioteca de
enteros grandes (todo descansa en `pow`, `gcd` e `isqrt` de Python). Sin Lean ni revisión humana. No se pasó 2..1000
en una sola orden (21 tramos; el `--selftest` fue con el tramo 2–300). Que la comprobación de Deaconescu hasta 1000
usara primos probables es una suposición nuestra: el informe del sitio no habla de ella; el dato n ≤ 1000 viene
del comentario del problema (Formal Conjectures lo recoge como TODO).

Huella de `revision_independiente_779_b.py`: 57051431fe8f40d379c7728630891bb06c23122153a0580fe85aa966889a5601.

Las huellas de `verify779.py` y `search779.py` dadas más arriba son de la copia local con finales CRLF; en GitHub
(finales LF) son otras: 81abbf0024fecc28460a92513f40c80e2312bbf9b234808863544c236110587c y 87f128296d464a421ddb1eabe325444aabaa2945630be87d063f57e9c7a02271.
Es el mismo blob de git desde el primer commit.
