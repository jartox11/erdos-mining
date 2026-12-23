# #423: resultado (23-12-2026)

**Parcial computacional.** No dice nada demostrado sobre a_n = n + o(n).

- Lista exacta de los enteros que omite la sucesión de Hofstadter (A005243) por debajo de 2^42: 782.897 huecos.
  Lo publicado llegaba a 2^37 (Alexeev, foro, 16-01-2026; 157.677 huecos, que coinciden con los nuestros). Nuevo:
  los 625.220 huecos de (2^37, 2^42), H(2^38) = 216.539, H(2^39) = 297.373, H(2^40) = 410.816, H(2^41) = 566.312,
  a(10^12) = 1.000.000.394.273.
- Forma de los huecos: el 90,06 % es 2^v·p con p primo > 2^{v+1}; las únicas potencias de 2 que son huecos son
  2^2, 2^6, 2^7 y 2^12; H(x) ≈ 10,9·√x/ln x entre 2^32 y 2^42 (observación, no teorema).
- Método: lema de frontera y bloques deslizantes por longitud. `sieve423.c` en la torre, 2,5 horas con 14 hilos.
- Comprobado: idéntico a Alexeev hasta 2^37 y a OEIS hasta 10^8; la versión de Node (portátil) da la misma lista
  hasta 2^40; el programa del revisor independiente recalcula todo hasta 2^36 y 189 ventanas al azar hasta 2^42;
  `check423.py` pasa sobre la lista entera en 3 minutos.
- Sin comprobación independiente completa por encima de 2^40 (solo ventanas).
- Estado final: enviado el 23-12-2026, referencia 6ANVXN; pendiente de veredicto.
