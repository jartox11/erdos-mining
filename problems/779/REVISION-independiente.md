# Erdős #779 — revisión independiente (21-12-2026)

Revisor: sesión de teoría de números, en papel de revisor independiente. Material revisado: `WRITEUP.md`,
`witnesses.jsonl` (sha256 `bafc8f47…`, 599 líneas, n = 2..600) y `verify779.py`. No he modificado ningún archivo
de la sesión autora; solo añado este informe y `revision_independiente_779.py`.

## Veredicto

**Correcto.** El teorema (2 ≤ n ≤ 600) queda demostrado por los certificados: los 599 registros pasan un
verificador BLS/Pocklington escrito por mí sin mirar el del autor. Las demostraciones de los Lemas A y B son
correctas. Objeciones solo menores, casi todas de presentación de la novedad.

Alcance: esta revisión cubre n ≤ 600, que es lo que afirma el write-up. Lo que la torre esté calculando por
encima de 600 no lo he visto.

## Objeciones

1. **[Menor — novedad] El rango ya estaba «comprobado» por Deaconescu.** `WRITEUP.md:16` reconoce que Deaconescu
   comprobó n ≤ 1000. Lo nuevo no es el enunciado para n ≤ 600 sino que ahora hay *demostración* de primalidad
   (y un método barato). El título y `WRITEUP.md:22` lo dicen, pero la frase «the statement was proved only for
   n ≤ 100» descansa en que el cálculo de Deaconescu usara primos probables, cosa que nadie ha leído en la fuente
   primaria (`RESULTADO.md` lo admite). Conviene escribirlo como suposición: «we have not seen how that
   verification was done; for numbers of this size a 1990s check would have been a probable-prime test».
2. **[Menor — novedad] No se descarta que existan pruebas de primalidad públicas para los testigos mínimos**
   (p. ej. certificados ECPP en factordb para P_n + m con el número de Fortune m). No he encontrado ninguna
   tabla que lo haga de forma sistemática, pero tampoco se ha buscado ahí. Una línea de cautela bastaría.
3. **[Menor] Referencia imprecisa.** `WRITEUP.md:96`: la cita de Deaconescu («problem cited in R. K. Guy's
   column») no da año ni página. Formal Conjectures remite a doi:10.2307/2975810, p. 120.
4. **[Estilo]** `WRITEUP.md:32-33`: «both numbers (below 10^13)» es cierto (P_12 + 61 ≈ 7,42·10¹²) pero justo;
   mejor «below 7.5·10^12».
5. **[Estilo]** `WRITEUP.md:45`: el Lema B permite r = 0 en el enunciado (0 ≤ r < 2F), pero R impar y 2F par
   hacen r impar; se puede decir para evitar la duda.
6. **[Observación, no defecto]** El selftest del autor dice rechazar «swapped certificates». En mi verificador el
   registro n = 40 con los dos certificados intercambiados sigue siendo válido, porque ambas listas de bases
   sirven para los dos números. No afecta a la corrección (lo que cuenta es que cada certificado pruebe su
   número), pero indica que ese control negativo depende del registro elegido.

## Qué he comprobado por mi cuenta

- **Lectura línea a línea** de los Lemas A y B y de su aplicación: en el Lema A, d | x−1 y d ∤ (x−1)/q dan
  q^e | d; en el Lema B, R = abF + a + b, R impar ⇒ ab par ⇒ a + b ≡ r (mod 2F), el caso a + b ≥ 2F da
  x ≥ 2F³ + F² + 1, y si a + b = r entonces ab = 2s y r² − 8s = (a − b)². Aplicación: F ⊇ Q, x < 2P ≤ 2Q³ ≤ 2F³.
  Sin errores.
- **`python verify779.py`** sobre el archivo parcial que había al empezar (n ≤ 318): 0 fallos salvo los n que
  aún no estaban.
- **Verificador propio** (`revision_independiente_779.py`, solo biblioteca estándar): para cada registro
  reconstruye P_n y Q con su propia criba, comprueba p_n < p < P_n y, para p y para P_n + p, extrae F y R,
  comprueba F par, gcd(F, R) = 1, x ≤ 2F³, la condición «s = 0 o r² − 8s no cuadrado», que los grupos cubren
  exactamente p_1, …, p_j, que a^{x−1} ≡ 1 y que gcd(∏(a^{(x−1)/q} − 1), x) = 1. Los 11 registros `trial` se
  comprueban por división entre todos los primos hasta la raíz.
  **Resultado: 599 registros, 599 válidos, rango contiguo 2..600, sin huecos** (10 min 41 s, 5 procesos).
- **Controles negativos de mi verificador** sobre el registro n = 40: k+1, j−1, un primo quitado y base 1 se
  rechazan; un compuesto de la forma Q·k + 1 no se certifica con ninguna base de 2 a 39.
- **Trabajo previo**: página del problema en el sitio (solo el informe de julio, APRCL para n ≤ 100; ningún
  envío de terceros), GitHub «erdos 779» (ningún repositorio) y búsqueda web. Nada que dé certificados para
  n > 100.

## Adenda: versión final de `verify779.py` (sha256 `08f146ae…`)

- **Lectura completa del código.** `proved_prime` exige 2 entre los primos conocidos, que cada primo listado
  divida a x − 1, x ≤ 2F³, la condición sobre r² − 8s, que cada par sea `[a, grupo]` con a entero ≥ 2 y el grupo
  dentro de los primos conocidos, y que los grupos cubran todos los primos; `condition_I` comprueba a^{x−1} ≡ 1
  mediante la potencia q-ésima de cada a^{(x−1)/q} y un único gcd del producto de los (a^{(x−1)/q} − 1). Es
  exactamente la hipótesis del Lema B. Los casos límite que busqué son correctos: a ≡ 0 o 1 (mod x) se
  rechaza; a ≡ −1 solo puede pasar para q = 2 con (x − 1)/2 impar, que es una instancia legítima de la
  condición; un grupo con primos repetidos no rompe la corrección; los booleanos y los flotantes se rechazan;
  cualquier excepción dentro de un registro se trata como fallo; los registros `trial` solo valen para n ≤ 12 y
  la división por tentativa lanza error si el número supera el alcance de la criba.
- **Contraste con una prueba de primalidad independiente** (Miller–Rabin propio): 118 800 registros sintéticos
  con n = 13…45, k aleatorio y bases 2, 3, 5 → 24 aceptados por `check_record`, y en los 24 p y P_n + p son
  primos y p_n < p < P_n; 15 487 compuestos de la forma F·R + 1 con F producto de primos pequeños → ninguno
  aceptado con las bases 2, 3, 5, 7, 11, 13.
- **Pasada completa en el portátil:** `python verify779.py witnesses.jsonl 2 600 --selftest` → `selftest: PASS`,
  `checked n = 2..600: 0 failures`, `RESULT: ALL VERIFIED`. Con esto el rango 121–600, que `RESULTADO.md` daba
  como no repetido fuera de la torre, queda verificado también aquí con el verificador del autor y con el mío.

## Adenda 2: ampliación a n ≤ 700 (`witnesses700.jsonl`, sha256 `13d6cc4a…`)

- El archivo tiene 699 registros, n = 2..700, sin repetidos. Los 599 registros con n ≤ 600 son **idénticos byte
  a byte** a los de `witnesses.jsonl`, ya verificados arriba.
- Los 100 registros nuevos (n = 601..700) pasan mi verificador propio (`revision_independiente_779.py`):
  **100 de 100 válidos**, sin huecos. Con esto el rango contiguo verificado por mí es 2..700.
- No he vuelto a ejecutar `verify779.py` sobre 601..700 (su versión final ya está revisada en la adenda anterior).
- Las objeciones de presentación de la novedad (Deaconescu ya «comprobó» n ≤ 1000; cita sin año ni página)
  siguen valiendo para el texto ampliado.
