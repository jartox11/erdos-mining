# Revisión adversarial de la nota sobre ex(2r+2; K_{r,r})

Fecha: 22-12-2026. La hizo un subagente de IA distinto del que escribió la nota; no es una revisión humana. Se revisó la versión de `WRITEUP.md` en la que
r ≤ 9 se demuestra con `check_small_r.py` y nauty queda solo como contraste.

## Veredicto

**El teorema se sostiene.** No se encontró ningún error grave ni medio en la demostración, ni ningún fallo de los programas que les haga
aprobar algo falso. Las objeciones son menores: redacción, reproducibilidad y robustez de los scripts.

## Qué se comprobó

**Lectura del texto, línea a línea**
- Construcción: 2β ≤ N ≤ min(2r+2, 2β+3βλ), los tres tipos de borrado y el caso r = 2, donde N = 2r+2 y no hay vértices aislados.
- Fórmula (2), paso 1 (voraz, r ≥ 29) y paso 2 (r ≥ 24): umbrales y sentido de las desigualdades.
- Paso 3: β ≤ 0, lazos, hilos paralelos, hilos sin vértices interiores, un solo vértice de ramificación, árboles colgantes, N = 2r+2 y segunda
  partición vacía. No usa r ≥ 10 en ningún sitio: basta N ≤ 2r+2, β ≥ 1 y λ ≥ 0. **Vale para todo r ≥ 2.**
- Las comprobaciones A y B usan las hipótesis del texto y cubren exactamente 10 ≤ r ≤ 28 y 10 ≤ r ≤ 23. Para r ≥ 10 y
  N = 2r+2 la segunda partición no existe (haría falta r−s−1 ≤ 0), así que saltarse ese caso es correcto.

**`check_small_r.py`**
- *Cobertura.* Si H es bueno, m ≤ r+2+s y falla el paso 1 o el 2, sus órdenes dan una excepción de la lista. Es correcto.
- *Presupuesto de ciclos.* En el paso 1, κ−(r−s) sale de (2). En el paso 2, «al menos r−s+β partes» también, y los ciclos de las
  demás componentes solo añaden partes. El rango de β sobra.
- *Conjuntos vacíos.* El único tipo vacío que se consulta es (1 vértice, 1 ciclo), que de verdad no existe. No hay aprobado en falso.
- *Generación.* Árbol más aristas da todos los grafos conexos. Unir S2 sobre todos los pares u, v es legítimo, porque basta un par.
- *Control.* Con una arista más de presupuesto, el programa falla en r = 3, como debe (hay otros grafos buenos).

**`types.cpp`, `knapsack.py`, `direct.c`** (solo lectura; no se volvieron a ejecutar, no había compilador ni nauty)
- La poda por dominancia es monótona, truncar a r+1 bits no pierde nada, el bucle de multiplicidad visita V en orden creciente y los
  vértices aislados se tratan bien.
- Las podas de `direct.c` (vértices restantes, y A contiene el primer vértice usado) son correctas.

**Script propio, `revision_adversarial_714.py`** (no importa nada de la nota ni usa nauty; todo PASS)

| Prueba | Alcance |
|---|---|
| Búsqueda completa sobre grafos etiquetados | r = 2, 3 con n = 2r, 2r+1, 2r+2: faltan 2, 4, 8 y 3, 5, 9 aristas |
| Todos los grafos con r+2+s aristas, salvo isomorfía | r = 4, 5, 6, 7: 1103, 4191, 14 775 y 190 443 grafos; el total coincide con el recuento de Pólya |
| Excepciones de los pasos 1 y 2, con otro generador | r = 2, …, 9: mismo número de excepciones que la nota y ningún H bueno |
| Construcción | 2 ≤ r ≤ 60; todos los repartos para r ≤ 8 y repartos al azar después |
| Afirmaciones A y B, otra enumeración | A para 10 ≤ r ≤ 30, B para 10 ≤ r ≤ 25 |
| Desigualdad del paso 3 y cota por hilo | todos los conexos de 3 a 10 aristas (92 cumplen las hipótesis) y 677 al azar que las cumplen, con lazos, hilos paralelos y árboles |
| Voraz del paso 1 | 300 000 particiones al azar, 29 ≤ r ≤ 90 |

Fuera de la hipótesis N ≤ 2r+2 la desigualdad del paso 3 falla en 1472 de los grafos pequeños: la hipótesis hace falta y la prueba no es vacía.
Los recuentos de Pólya para r = 4, 5, 6 coinciden con los de `geng` en `results/`.

## Objeciones

**Graves:** ninguna. **Medias:** ninguna.

**Menores**

1. *Salida de `exhaust.sh`.* La nota dice que queda en `results/exhaust_11_5_6.txt`, pero el script escribe `counts.txt`, `knapsack.txt` y
   `direct.txt`, y deja `types.txt`, `cnt` y dos binarios en la carpeta. Hay que corregir una de las dos cosas.
2. *`exhaust.sh` no detecta fallos.* Sin `set -e -o pipefail`, si `geng` falta o se corta, `direct` imprime «graphs=0 … complements=0», que
   parece un resultado favorable. Conviene comparar los totales con los de Pólya (24, 221, 1103, 4191, 14 775). Solo afecta al contraste.
3. *Dependencia de `assert`.* Con `python -O`, `check_small_r.py` y las partes C, D y E de `check_714.py` aprueban sin comprobar nada. Además, si A o B
   fallan, `check_714.py` imprime FAIL y sigue, con código de salida 0. Mejor errores explícitos.
4. *Paso 2, caso M = 1.* «S + i = 2r» cuenta dos veces la parte M si todas valen 1. El caso es trivial; basta decir «si M = 1 es inmediato».
5. *Construcción, «s ≤ r+1».* Se afirma sin razón. Para s ≥ 4 sale de q(s−1) ≥ s+1 y q(s−1) ≤ r+2; para s = 3, de r ≥ 2.
6. *Paso 1, voraz.* «At most the largest part added since» debería incluir la propia parte y. La conclusión d ≤ y₂ es correcta,
   porque las partes van en orden decreciente.
7. *Nota interna.* `RESULTADO.md` menciona la ruta de una máquina propia. Conviene quitarla antes de publicar.

## Redacción y alcance

No hay exageración sobre el problema: la nota dice que es parcial, que no toca la pregunta asintótica, que no clasifica los extremales y qué
parte es cálculo. La novedad y las citas externas (ficha del sitio, OEIS, bibliografía) **no se han comprobado** en esta revisión.

## Reproducir

```
python3 revision_adversarial_714.py        # alrededor de un minuto
python3 revision_adversarial_714.py 7      # añade r = 7 completo; varios minutos
```

## Respuesta a las objeciones (22-12-2026)

Corregidas las siete: textos de `WRITEUP.md` (puntos 1, 4, 5 y 6), aviso y código de salida en los comprobadores de Python (3),
comprobación de `geng` y de sus recuentos en `exhaust.sh` (2; esta versión del script no se ha vuelto a ejecutar con nauty) y
ruta retirada de `RESULTADO.md` (7).
