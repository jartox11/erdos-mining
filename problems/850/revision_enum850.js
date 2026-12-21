// Revision independiente #850: enumeracion propia de todos los m <= Y+2 con rad(m) <= B
// (escrita sin mirar check850.py; el reparto entre procesos es propio y distinto del de rad3.c).
// Cuenta los m y calcula la suma mod 2^64 de (m*0x9E3779B97F4A7C15 mod 2^64) XOR rad(m), que es la definicion
// de 'chk' en el WRITEUP.  Ademas escribe una muestra (1 de cada SAMPLE) de pares "m rad" para el control en Python.
// uso: node revision_enum850.js Y K NW w  [SAMPLE]
const Y = BigInt(process.argv[2]), K = BigInt(process.argv[3]);
const NW = parseInt(process.argv[4]), w = parseInt(process.argv[5]);
const SAMPLE = parseInt(process.argv[6] || '0');
// B = menor entero con B^3 >= 2KY
let t = 2n * K * Y, B = BigInt(Math.floor(Math.cbrt(Number(t))));
while (B * B * B < t) B++; while (B > 1n && (B - 1n) ** 3n >= t) B--;
const Bn = Number(B), LIM = Y + 2n;
const sieve = new Uint8Array(Bn + 1), primes = [];
for (let i = 2; i <= Bn; i++) { if (!sieve[i]) { primes.push(i); for (let j = i * i; j <= Bn; j += i) sieve[j] = 1; } }
const C = 0x9E3779B97F4A7C15n, MASK = (1n << 64n) - 1n;
let count = 0n, chk = 0n, seen = 0;
const out = [];
function visit(m, r) {
  count++; chk = (chk + (((m * C) & MASK) ^ BigInt(r))) & MASK;
  if (SAMPLE && (++seen % SAMPLE) === 0) out.push(m.toString() + ' ' + r);
}
function rec(idx, r, m) {            // m ya visitado; anade primos mayores que primes[idx-1]
  for (let i = idx; i < primes.length; i++) {
    const p = primes[i], rp = r * p;
    if (rp > Bn) break;
    const pb = BigInt(p);
    let mm = m * pb;
    while (mm <= LIM) { visit(mm, rp); rec(i + 1, rp, mm); mm *= pb; }
  }
}
if (w === 0) visit(1n, 1);
for (let i0 = 0; i0 < primes.length; i0++) {
  const p = primes[i0], pb = BigInt(p);
  let m = pb;
  while (m <= LIM) {
    if (i0 % NW === w) visit(m, p);                       // m = p^e
    for (let i1 = i0 + 1; i1 < primes.length; i1++) {     // subarbol (p^e, q)
      const q = primes[i1], rq = p * q;
      if (rq > Bn) break;
      if ((i0 * 7919 + i1) % NW !== w) continue;
      const qb = BigInt(q);
      let mm = m * qb;
      while (mm <= LIM) { visit(mm, rq); rec(i1 + 1, rq, mm); mm *= qb; }
    }
    m *= pb;
  }
}
if (SAMPLE) require('fs').writeFileSync(`rev_sample_${w}.txt`, out.join('\n') + '\n');
console.log(`REV Y=${Y} K=${K} B=${B} NW=${NW} w=${w} count=${count} chk=${chk}`);
