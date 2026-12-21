# RESEARCH — Erdős #563 (cuaderno, en castellano)

Sesión `erdos-tablas`, 21-12-2026.

## Novedad (21-12-2026)
- Ficha del sitio: solo su informe (27-07-2026: tabla q(n,m) hasta n = 7; dice que n = 8 y 9 no se intentaron).
  Ningún envío de terceros (15:00).
- github.com/vibemathing/problem-um-ep-563-…: andamiaje vacío (sin resultados).
- Formal Conjectures 563.lean: solo el enunciado. teorth/erdosproblems: sin issue.
- **Solape:** q(n,k) ≥ l ⇔ n < r_k(C(k,2)−l+1, C(k,2)−l+1), con r_k los «set Ramsey numbers» de
  Bolze–Harborth. Guo–Wan arXiv:2610.29584, Tabla 5 (base: Harborth 1993), da la diagonal de k = 5:
  r₅(s,s) = 5,5,5,5,5,6,10,14,22,43–46 (s = 1..10) ⇒ q(n,5) = 4 (6 ≤ n ≤ 9), 3 (10 ≤ n ≤ 13), 2 (14 ≤ n ≤ 21).
  La columna m = 4 sale del teorema R_α(4) del informe. Luego m ≤ 5 es conocido; m ≥ 6 no se ha encontrado.
  Sin poder leer: Harborth–Mengersen (1991) ni Brandes–Gronau–Harborth–Schwahn (1994).

## Qué se ejecutó en la torre (`/root/563-nauty/`)
| Hora (CET) | Comando | Resultado |
|---|---|---|
| 15:05 | `geng -q n \| ./qtab_geng`, `./qtab_labelled n`, n = 3..8 | tabla del sitio reproducida; n = 8: 0,0,2,4,6,10,14 |
| 15:06 | `geng -q 9 \| ./qtab_geng` | 274.668 grafos; 2,4,6,10,14,18; Σ n!/|Aut| = 2^36 |
| 15:08 | `geng -q n \| ./qfast`, n = 7, 8, 9 | mismos valores y recuentos de clases |
| 15:09–15:14 | n = 10 en 60 partes, `tee` a ambos programas, 3 hilos | 12.005.168 grafos; 1,3,5,9,13,17,22; idénticos; Σ = 2^45 |
| 15:12 | `qtab_geng2` (con recuento etiquetado de extremales), n = 3..9 | = `qtab_labelled` celda a celda para n = 5..8 |
| 15:11–15:13 | n = 11 con `qfast` sin semillas | **abortado**: 0,5 % en 2 min (≈ 7 h). La poda sin semilla no descarta empates. |
| 15:15–16:08 | n = 11: `geng -q 11 0:27 r/120 \| tee >(qfast con semillas) \| qtab_geng2 noaut`, 3 trabajadores | 509.498.932 grafos (mitad exacta de 1.018.997.864); 0,1,3,5,8,12,17,22,27; ambos programas idénticos en valor y nº de clases; las 240 salidas parciales completas; fusión repetida a mano con `merge.py --double` |

sha256: `qtab_labelled.c` dfc526be…2b567fed; `qtab_geng.c` 6f50bf71…2d954220 (versión con recuento etiquetado de
extremales; n = 10 se calculó con la anterior, b284d791…b106ee61, que solo difiere en esa columna de salida);
`qfast.c` 62294a2e…33420a35a (versión con semillas; n ≤ 10 se calculó con la anterior, 0bb8f57e…1f86bd1e, sin
semillas; ambas dan salidas idénticas en n = 7, 8, 9). nauty 2.9.3, gcc 13.3.0.

## Notas
- Semillas de `qfast`: son seguras si el valor sembrado lo alcanza algún grafo de ese orden (cota inferior
  de q). Control: con semillas exactas o por debajo, la salida de n = 9 es idéntica a la de sin semillas;
  con una semilla demasiado alta (6:7) el resultado sale con `classes=0`.
- n = 11: 55 aristas posibles (impar) ⇒ ningún grafo es isomorfo a su complemento con el mismo número de
  aristas; las clases con ≤ 27 aristas son exactamente la mitad (509.498.932) y b_G es invariante por complemento.

## SAT (portátil, PySAT/CaDiCaL 1.5.3, prioridad baja) — `code/sat_upper.py`, salidas en `results/sat/summary.txt`
- UNSAT: (n,m,L) = (7,6,8), (8,6,7), (9,6,7), (10,7,10) [14 s], **(10,6,6) [760 s]**. SAT en L−1 en todos los casos.
- (10,8,14) y (10,9,18) (demostrables por promedio) no terminaron en minutos y se pararon: los argumentos de
  recuento son duros para CDCL. (11,7,9) se paró sin veredicto tras ~15 min a prioridad baja; (11,8,13) se paró
  al llegar la prueba a mano de q(11,8) ≤ 12.

## Revisión adversarial
Ver `REVISION-adversarial.md`. Neon (356 s) y subagente (≈ 11 min): «correcto con erratas». Lo más útil:
la prueba a mano de q(8,6) ≤ 6 (Neon) y el alcance honesto de las cotas superiores (subagente).
