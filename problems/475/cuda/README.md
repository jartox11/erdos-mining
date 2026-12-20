# #475 en la GPU (torre, RTX 4070 Ti)

`search475.cu` hace lo mismo que `../search.mjs --sym`, pero en CUDA:
- La GPU coge cada conjunto con 1 ∈ A, comprueba si es el representante canónico de su órbita e intenta
  ordenarlo con búsquedas aleatorias cortas. Toda ordenación encontrada la revisa `verify_order` en la
  propia GPU.
- Los conjuntos que no salen rápido van a la CPU, que los decide con búsqueda completa y vuelve a verificar.
  Un conjunto sin ordenación sale como contraejemplo.
- Al final la cobertura tiene que dar exactamente 2^(p−2) y no puede haber ningún error de verificación.
  Si no, el programa termina con error.

## Compilar (WSL2 Ubuntu-24.04 de la torre: usa el driver de Windows)
```
nvcc -O3 -arch=native -o search475 search475.cu
```
Hace falta el CUDA Toolkit dentro de WSL (paquete `cuda-toolkit` del repositorio wsl-ubuntu de NVIDIA,
o `nvidia-cuda-toolkit` de Ubuntu).

## Validar antes de fiarse
```
./search475 13 --cpu                # referencia en CPU
./search475 11 --forbid-zero        # debe dar failingSetsContaining1 = 47
./search475 13 --forbid-zero        # debe dar 158
./search475 23 && ./search475 29 && ./search475 31   # 0 fallos, setsSearched = 190745 / 9587579 / 35792567
./search475 37 --out p37-gpu.json   # comparar con ../results/p37-sym.json (setsSearched y bySize)
```
`setsSearched` y `bySize` no dependen del método de búsqueda, así que deben coincidir exactamente con los
de la versión en Node.

## Después
```
./search475 41 --out p41-gpu.json
./search475 43 --out p43-gpu.json
```
Mientras corre, la gráfica queda ocupada.
