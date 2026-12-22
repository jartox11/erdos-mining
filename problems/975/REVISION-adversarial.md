# Erdős #975 — revisión adversarial (22-12-2026)

Revisor: subagente de Claude sin el veredicto, con el escrito, el código y los resultados, y el encargo de romperlo.
Escribió su propio código (división por tentativa, Pollard rho, Miller–Rabin) sin compartir nada con la carpeta.

## Lo que comprobó y aguantó
- Argumento del cofactor (1, p, p², pq; atajo c < (X+1)²): correcto. 3000 n al azar factorizados por completo con su
  código: 0 discrepancias con `is_prime13` y `bpsw`.
- Raíces: A = B = fuerza bruta para todo primo < 6000 y en 1500 primos al azar de [10⁶, 10⁸]; recuento independiente de
  los 5.760.344 pares. B no usa el criterio cúbico.
- Primalidad: `is_prime13` rechaza ψ₁₂ y acepta ψ₁₃ (como debe); cota y cita de Sorenson–Webster correctas;
  el Lucas fuerte de B reproduce los pseudoprimos de Lucas fuertes conocidos < 10⁵.
- Valores de referencia propios: T(100), T(10³), T(10⁴), T(2·10⁴), T(3·10⁴), T(5·10⁴), T(10⁵) y τ(n³+2) para todo
  n ≤ 10⁵ coinciden; τ = 8192 en n = 46.068.202 (factorización completa), y otros cinco n cerca de 10⁸.
- Fórmulas: factores de Euler, κ, R en [0,507395873125; 0,507395888347] (recalculado), álgebra de la heurística,
  las 13 filas de la tabla contra el JSON, estadísticas de cofactores que suman 10⁸, ρ(q) por fuerza bruta.
- `python code/check_975.py` en una copia limpia: PASS en 53 s.

## Objeciones y qué se hizo
1. BLOQUEANTE: el texto afirmaba la pasada completa de B antes de que terminara, y RESEARCH citaba un registro que no
   existía. → Se esperó al final de B; `results/log_B_1e8.txt` y `results/B_1e8.json` están en la carpeta (ver abajo).
2. «Cuatro décadas más» era falso (son 2,7). → Corregido.
3. «T/(X log X) sigue decreciendo» es falso punto a punto. → «tiende a bajar; no es monótono».
4. «Acuerdo de 0,001·X» exageraba: los datos quedan por encima de 0,5605 en 82 de 91 puntos (desviación media +0,0007,
   0,0035 en 10⁷). → El escrito lo dice así y admite que los datos no fijan la constante 2C₀ − 3R.
5. «Conjetura» para una heurística estándar que presupone la parte abierta. → «Heuristic prediction», con esa advertencia.
6. Caché de raíces de A sin X en el nombre (podía reutilizar una tabla corta en silencio; la ejecución enviada no estaba
   afectada). → El nombre del archivo lleva X. Cambio posterior a la ejecución; reprobado con X = 30.000.
7–10. Menores: «R a 8 cifras» → R = 0,50739588 ± 10⁻⁸; 0,5640 frente a 0,56397; el tope real del método es 1,49·10⁸;
   tiempos del comprobador y `--tmp`. → Corregidos.
11. Publicación: `problems/975` no está en la lista blanca de `.gitignore`; RESEARCH.md y RESULTADO.md son notas internas.
   → Para la sesión principal: añadir `!problems/975/` y excluir esos dos archivos, como en otros problemas.
12. No verificable por el revisor: que el informe del sitio tenga esas ocho filas y ese intervalo de R (leído por la sesión
   en la página el 22-12), y que 8192 sea el máximo (solo sale del programa A; el escrito lo dice así).

## Objeciones abiertas
Ninguna que afecte a los números. Queda como límite declarado que el resultado es evidencia numérica y no un teorema.
