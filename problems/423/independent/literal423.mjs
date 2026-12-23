// Erdos #423 - revision independiente. Programa 1: definicion LITERAL de la sucesion de Hofstadter (A005243).
//
//   a_1 = 1, a_2 = 2; para k >= 3, a_k = menor entero > a_{k-1} que es suma de al menos dos terminos
//   consecutivos anteriores.
//
// En cada paso se recalcula el minimo DESDE CERO sobre todos los bloques de terminos anteriores (dos punteros
// sobre las sumas prefijas): no se guarda ningun conjunto de candidatos de un paso a otro, no se usa ningun lema.
// Coste O(k) por termino, O(k^2) en total.
//
// Uso:  node literal423.mjs <numero_de_terminos> <salida_huecos.txt>
import { writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

const NT = Number(process.argv[2] || 100000);
const out = process.argv[3] || null;

const a = new Float64Array(NT + 1);      // a[1..k]
const P = new Float64Array(NT + 1);      // P[k] = a[1] + ... + a[k]
a[1] = 1; a[2] = 2; P[1] = 1; P[2] = 3;
let k = 2;
while (k < NT) {
  const last = a[k];
  // para cada inicio i (1 <= i <= k-1) el menor final j >= i+1 con a_i + ... + a_j > last
  let best = Infinity;
  let j = 2;
  for (let i = 1; i <= k - 1; i++) {
    if (j < i + 1) j = i + 1;
    const base = P[i - 1];
    while (j <= k && P[j] - base <= last) j++;
    // no puede ocurrir: a_i + ... + a_k >= a_{k-1} + a_k > last para todo i <= k-1
    if (j > k) throw new Error('bloque maximo no supera al ultimo termino: k=' + k + ' i=' + i);
    const s = P[j] - base;
    if (s < best) best = s;
  }
  if (!(best < Infinity)) throw new Error('sin candidato en k=' + k);
  k++;
  a[k] = best;
  P[k] = P[k - 1] + best;
  if (P[k] > 2 ** 52) throw new Error('prefijo fuera de 2^52');
}
// huecos por debajo del ultimo termino
const holes = [];
let v = 1;
for (let i = 1; i <= NT; i++) {
  while (v < a[i]) { holes.push(v); v++; }
  v = a[i] + 1;
}
const text = holes.join('\n') + '\n';
const sha = createHash('sha256').update(text).digest('hex');
console.log(`terminos=${NT} ultimo=a_${NT}=${a[NT]} huecos_por_debajo=${holes.length} sha256(lista)=${sha}`);
console.log('primeros terminos: ' + Array.from(a.subarray(1, 21)).join(', '));
console.log('primeros huecos: ' + holes.slice(0, 20).join(', '));
if (out) writeFileSync(out, text);
