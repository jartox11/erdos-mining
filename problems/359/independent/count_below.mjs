// Consulta del mapa de bits volcado por seg359_indep.mjs (bit N = 1 si N NO es término).
// Uso: node count_below.mjs <bitmap.bin> <K> <B1> <B2> ...
//   Para cada frontera B (<= 2^K + 1) escribe: B, número de términos < B, y si B es término.
import fs from 'node:fs';

const file = process.argv[2];
const K = parseInt(process.argv[3], 10);
const END = 2 ** K + 1;
const bounds = process.argv.slice(4).map(Number).sort((a, b) => a - b);
for (const b of bounds) if (!(Number.isInteger(b) && b >= 1 && b <= END)) throw new Error(`frontera fuera de rango: ${b}`);

function pop32(x) {
  x = x - ((x >>> 1) & 0x55555555);
  x = (x & 0x33333333) + ((x >>> 2) & 0x33333333);
  x = (x + (x >>> 4)) & 0x0F0F0F0F;
  return Math.imul(x, 0x01010101) >>> 24;
}

const fd = fs.openSync(file, 'r');
const CHW = 1 << 22; // palabras por trozo
const buf = Buffer.alloc(CHW * 4);
let pos = 0;         // palabra global del principio del trozo
let terms = 0;       // términos < pos*32
let bi = 0;
for (;;) {
  const got = fs.readSync(fd, buf, 0, CHW * 4, pos * 4);
  if (got <= 0) break;
  const nw = got >>> 2;
  const w = new Uint32Array(buf.buffer, buf.byteOffset, nw);
  let wi = 0;
  while (bi < bounds.length && bounds[bi] < (pos + nw) * 32) {
    const B = bounds[bi];
    const bw = Math.floor(B / 32) - pos;
    for (; wi < bw; wi++) terms += 32 - pop32(w[wi]);
    const r = B - (pos + bw) * 32; // bits de la palabra bw por debajo de B
    const zeros = (~w[bw]) >>> 0;
    const below = r === 0 ? 0 : pop32(zeros & ((2 ** r) - 1));
    const isTerm = ((w[bw] >>> r) & 1) === 0 && B < END;
    console.log(`${B} terms_below=${terms + below} is_term=${B < END ? isTerm : 'fuera'}`);
    bi++;
  }
  for (; wi < nw; wi++) terms += 32 - pop32(w[wi]);
  pos += nw;
  if (bi >= bounds.length) break;
}
fs.closeSync(fd);
