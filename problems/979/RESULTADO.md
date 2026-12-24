# #979: resultado (23-12-2026; segunda pasada de la década alta, 24-12-2026)

**Parcial y modesto, de rango verificado.** k = 4 (primer exponente abierto; k = 2 es de Erdős y k = 3 ya está
demostrado: Lean de K. Kitamura, 17-08-2026, y Wang–Zhang, arXiv:2608.19262). U(n) = nº de cuádruplas de primos
p ≤ q ≤ r ≤ s con p^4 + q^4 + r^4 + s^4 = n.

- **U(n) ≤ 4 para todo n < 10^17.** El sitio tenía n < 5,2·10^12: el rango es 19.000 veces más largo.
  Dicho de otro modo, M_4(5) ≥ 10^17 (sigue sin saberse si existe un n con cinco representaciones).
- Censo completo: 525.968.766.317 cuádruplas con suma < 10^17; 623.705.926 enteros con exactamente 2
  representaciones, 773.153 con 3 y **1037 con 4** (lista entera, con sus cuádruplas, en `results/multi4.txt`;
  lo publicado eran 5 por debajo de la cota antigua y 6 en total). Tabla por décadas en el WRITEUP.
- Búsqueda **no exhaustiva** por encima (solo las tres clases módulo 221 donde se concentran las representaciones,
  un 6 % de las cuádruplas, y solo primos ≥ 7): ningún n con cinco representaciones de ese tipo en
  [10^17, 1,1·10^18) (240.935.518.965 cuádruplas en esas clases; 552.809.025 enteros con dos,
  916.943 con tres y 1.249 con cuatro).
  Es **una sola pasada**; los enteros de cuatro representaciones que lista no están certificados uno a uno.
  **No prueba nada**: ni de las otras 218 clases ni de las tres miradas.
  El programa (`search5.mjs`) está validado por debajo de 5,2·10^12 y sobre [10^16, 10^17): pasado sobre esa
  década (`results/search_valid_1e16_1e17.jsonl`, 269 bloques sin huecos, unos 9 minutos con 6 hilos) lista
  exactamente los 334 enteros de `results/multi4.txt` de la década que caen en las tres clases, ni uno más ni
  uno menos, y ninguno con cinco. Por encima de 10^17 no hay con qué compararlo.
- **No se ha encontrado ningún n con cinco representaciones.** Era el objetivo fuerte y no ha salido. Con las
  razones del censo (≈ 1,2–1,3·10^-3 entre multiplicidades sucesivas) lo esperado por debajo de 10^17 era
  alrededor de uno; el primero debería estar entre 10^17 y 10^19 (heurística).

## Qué era público y de quién
- Informe del sitio (28-07-2026): M_4(1..4) y U(n) ≤ 4 para n < 5.212.641.500.689.
- OEIS A385316 y A401035 (Sponaugle) son de **tres cubos**, no de cuartas potencias. A349764 (Branicky, 2021) da
  199898912404 para primos distintos.
- GitHub jeffsponaugle/Mathpub: n potencias n-ésimas distintas para n = 5 a 11 y tres cuartas potencias hasta
  10^18. **Su programa público `pp` admite el caso de cuatro cuartas potencias distintas**, pero no hay ninguna
  pasada publicada (mirado otra vez el 23-12-2026; último cambio del repositorio, 13-12-2026). Quien lo lance
  rehace este censo en minutos: la novedad es real pero poco profunda.
- bivex/erdos-979-solver (julio de 2026): primos ≤ 1500, seis enteros con 4 representaciones.

## Cómo está comprobado
- Los tres programas del autor (`enum4.py`, `enum4.mjs`, `enum4_mod.py`) y también `reps4.py`, `spotcheck.py` y
  `search5.*` **comparten la misma descomposición** (par bajo + par alto con j ≤ k): son implementaciones
  separadas de una misma idea, no métodos independientes.
- [0, 10^16): dos censos completos, `enum4.py` (numpy, ventanas de valor, ordenación) y `enum4.mjs` (Node,
  cursores y tabla hash); coinciden en el número de cuádruplas, en la suma de control de todas las sumas y, para
  cada multiplicidad, en el número de enteros y en su suma de control, y en la lista de 302.
- [10^16, 10^17): **dos censos completos**, `enum4.mjs` (1075 bloques) y `enum4.py` (1850 ventanas sin huecos,
  9.970 s con 8 procesos, terminado el 24-12-2026; `results/census_np_1e16_1e17.jsonl`). Las fronteras de
  ventana de los dos programas son distintas, así que se compara el agregado de la década, no bloque a bloque:
  coinciden N = 456.596.265.894, T = 16598488446062188738, c[1..4] = 455.562.292.681, 516.088.495, 597.761 y
  735, las cuatro sumas de control S[1..4] y la lista de 735; multiplicidad máxima 4 en los dos. Antes, 30 de
  los 1075 bloques de Node, elegidos al azar (2,7 %), se habían rehecho con `enum4.py` y coincidían
  (`results/sample_check.txt`).
- Tercer programa por clases de restos módulo 499 (`enum4_mod.py`), sobre [0, 10^15): coincide con el de Node.
- `spotcheck.py`: el generador de numpy contra una enumeración en Python puro en 10 ventanas al azar por debajo
  de 10^17.
- Los 1037 enteros con 4 representaciones: recalculadas todas sus representaciones con `reps4.py` (biblioteca
  estándar) y son exactamente 4.
- **Comprobación de método realmente distinto: la del revisor** (`REVISION-independiente.md`, programas en
  `independent/`; otra instancia del mismo modelo de IA, no una persona), con dos descomposiciones propias
  (3 + 1; pares sin orden con identidad de pesos):
  - censo 3 + 1 completo de [0, 10^14): idéntico (N, T, c[m], S[m] y la lista de 31);
  - número de cuádruplas y suma de control de **los 1223 bloques** de [0, 10^17) recalculados por recuento: los
    1223 coinciden;
  - los 1037 enteros recomprobados: 0 fallos;
  - 20 ventanas al azar en [10^16, 10^17) (0,05 % de la década): ningún entero con 4 o más.
- `verify.py` (biblioteca estándar): control de M_4(1..4) por enumeración directa, certificados y coherencia de
  los censos (también el acuerdo de las dos pasadas de [10^16, 10^17) y la validación de `search5.mjs`). Pasa en la carpeta y en copia limpia (144 s en la copia limpia del 24-12-2026, con las comprobaciones nuevas; 220 s en la del 23-12; 403 s y 455 s en otras dos con el portátil cargado).

## Lo que no está comprobado con otro método, o solo una vez
- **[10^16, 10^17) tiene dos pasadas completas** (Node y numpy) que coinciden en N, T, c[1..4], S[1..4] y en la
  lista de 735. **Las dos comparten la descomposición par bajo + par alto** y son del mismo autor: un error
  común a los dos programas no se vería al compararlos. En esa década la comprobación con método distinto
  sigue siendo solo la del revisor: N y T de cada uno de los 1075 bloques (que no comprueba el recuento de
  multiplicidades) y 20 ventanas al azar (0,05 % de la década).
- La búsqueda por encima de 10^17: una sola pasada, no exhaustiva; no prueba nada.
- Ninguna persona matemática ha revisado nada de esto.

## Qué no es
- No hay valor nuevo de M_4: solo una cota inferior de M_4(5) y un censo.
- No dice nada de la conjetura (lím sup = ∞).
