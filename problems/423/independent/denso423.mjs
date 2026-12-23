// Erdos #423 - revision independiente. Programa 2: criba densa de UNA sola pasada, "por termino final".
//
// Es la definicion de la sucesion ejecutada tal cual, con el conjunto de candidatos guardado en un mapa de bits:
//   - el bit s esta puesto  <=>  s es suma de un bloque (>= 2 terminos consecutivos) de terminos YA aceptados;
//   - el siguiente termino es el primer bit puesto por encima del ultimo termino aceptado;
//   - al aceptar un termino e se ponen los bits de todas las sumas de bloques que TERMINAN en e
//     (e + anterior, e + anterior + el anterior a ese, ...), hasta la cota.
// No usa el lema de frontera, ni etapas, ni ventanas, ni biseccion, ni la enumeracion por longitudes.
// Todas las sumas son < 2 * cota <= 2^35.
//
// Uso:  node denso423.mjs <exponente e, cota = 2^e, e <= 34> <salida_huecos.txt> [fronteras.json]
//   fronteras.json (opcional): lista creciente de enteros B; se imprime el numero de bloques con suma en cada
//   tramo [B_r, B_{r+1}) (para comparar con el recuento "marks" por etapa del registro del programa revisado).
import { writeFileSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

const E = Number(process.argv[2] || 28);
const out = process.argv[3] || null;
const L = 2 ** E;                                  // se deciden los enteros 1 .. L-1
if (!(E >= 6 && E <= 34)) throw new Error('exponente fuera de rango');
const bm = new Uint32Array(L / 32);

let bnd = process.argv[4] ? JSON.parse(readFileSync(process.argv[4], 'utf8')).filter((x) => x < L) : [];
bnd = Float64Array.from([...bnd, Infinity]);
const cnt = new Float64Array(bnd.length + 1);       // cnt[r] = marcas con suma en [bnd[r-1], bnd[r])

function criba(bm, bnd, cnt, L) {
  const t0 = Date.now();
  bm[0] |= (1 << 1) | (1 << 2);                       // a_1 = 1, a_2 = 2 (semillas; no son sumas de bloques)
  let holes = new Float64Array(1 << 16);
  let nh = 0;
  let marks = 0;
  const half = L / 2;                                 // e + (e-1) >= L  <=>  e > L/2
  let nextReport = 2 ** 26;

  for (let e = 2; e < L; e++) {                    // e = 2: bloque (a_1, a_2), suma 3
    if (e === nextReport) {
      process.stderr.write(`  ${e} (2^${Math.log2(e)}) huecos=${nh} marcas=${marks} seg=${((Date.now() - t0) / 1000).toFixed(0)}\n`);
      nextReport *= 2;
    }
    if (((bm[(e / 32) | 0] >>> (e & 31)) & 1) === 0) {   // e no es suma de ningun bloque de terminos anteriores
      if (nh === holes.length) { const h2 = new Float64Array(nh * 2); h2.set(holes); holes = h2; }
      holes[nh++] = e;
      continue;
    }
    if (e > half) continue;                              // e es termino, pero toda suma que termina en e es >= L
    // e es termino: sumas de los bloques que terminan en e, bajando por los terminos anteriores
    let s = e;
    let u = e - 1;                                       // siguiente entero que mirar hacia abajo
    let hp = nh - 1;                                     // holes[hp] = mayor hueco < u+1 aun no saltado
    let r = 0;
    let c = 0;
    walk:
    while (u >= 1) {
      const low = hp >= 0 ? holes[hp] + 1 : 1;           // los enteros low..u son todos terminos
      for (; u >= low; u--) {
        s += u;
        if (s >= L) break walk;
        bm[(s / 32) | 0] |= 1 << (s & 31);
        while (s >= bnd[r]) r++;
        cnt[r]++;
        c++;
      }
      u = low - 2;                                       // se salta el hueco low-1
      hp--;
    }
    marks += c;
  }
  return { holes, nh, marks, t0 };
}
const { holes, nh, marks, t0 } = criba(bm, bnd, cnt, L);
const sec = (Date.now() - t0) / 1000;

// salida
const list = Array.from(holes.subarray(0, nh));
const text = list.join('\n') + '\n';
const sha = createHash('sha256').update(text).digest('hex');
console.log(`cota=2^${E}=${L} huecos<cota=${nh} marcas(bloques con suma<cota)=${marks} seg=${sec.toFixed(1)}`);
console.log(`sha256(lista de huecos, uno por linea, LF final)=${sha}`);
// H(2^k) = numero de huecos <= 2^k
const rows = [];
let p = 0;
for (let k = 1; k <= E; k++) {
  const x = 2 ** k;
  while (p < nh && list[p] <= x) p++;
  rows.push(`${k}:${p}${k === E ? '(solo < 2^' + E + '; 2^' + E + ' no decidido)' : ''}`);
}
console.log('H(2^k): ' + rows.join(' '));
if (bnd.length > 1) {
  console.log('bloques por tramo [B_r, B_{r+1}):');
  for (let r = 1; r < bnd.length - 1; r++) console.log(`  [${bnd[r - 1]}, ${bnd[r]}): ${cnt[r]}`);
  console.log(`  [${bnd[bnd.length - 2]}, cota): ${cnt[bnd.length - 1]} (tramo incompleto si cota < siguiente frontera)`);
}
if (out) writeFileSync(out, text);
