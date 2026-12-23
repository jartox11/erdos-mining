// Erdős #334 — least negative pseudosquares, computed from scratch (independent of the smooth-number census).
//
// L(y) = least m > 0 with m = 7 (mod 8) and -m a nonzero square modulo every odd prime p <= y  (OEIS A045535).
// By Lemma A of the WRITEUP, L(y) is not a sum of two y-smooth numbers, so G(y) <= L(y).
//
// usage: node pseudosq334.mjs [ymax=139] [limit=1.1e12]  ->  prints "y L(y)" for every prime y <= ymax
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const YMAX = Number(process.argv[2] || 139), LIMIT = Number(process.argv[3] || 1.1e12);
const primes = [];
for (let i = 3; i <= YMAX; i++) { let ok = true; for (let d = 2; d * d <= i; d++) if (i % d === 0) { ok = false; break; } if (ok) primes.push(i); }
// good[i][a] = 1 iff -a is a nonzero square modulo primes[i]
const good = primes.map(p => { const g = new Uint8Array(p); for (let x = 1; x < p; x++) g[(p - (x * x) % p) % p] = 1; return g; });
const res = new Map([[2, 7]]);                         // y = 2: only the condition modulo 8
let idx = 0;                                           // primes[idx] is the next prime whose L is wanted
const feed = (m, from) => {                            // m passes primes[0..from-1]; how much further?
  let j = from;
  while (j < primes.length && good[j][m - primes[j] * Math.floor(m / primes[j])]) j++;
  while (idx < j) { res.set(primes[idx], m); idx++; }
};
// naive part
const NAIVE = 1e7;
for (let m = 7; m < NAIVE && idx < primes.length; m += 8) feed(m, 0);
// wheel part: residues modulo W = 8*3*5*7*11*13*17 that pass the primes <= 17
const wp = primes.filter(p => p <= 17), W = 8 * wp.reduce((a, b) => a * b, 1);
if (idx < primes.length) {
  if (primes[idx] <= 17) throw new Error('the naive part must cover the primes <= 17');
  const R = [];
  for (let r = 7; r < W; r += 8) { let ok = true; for (let i = 0; i < wp.length; i++) if (!good[i][r % wp[i]]) { ok = false; break; } if (ok) R.push(r); }
  const from = wp.length;
  for (let k = Math.floor(NAIVE / W); idx < primes.length; k++) {
    const b = k * W;
    if (b > LIMIT) break;
    for (let i = 0; i < R.length; i++) {
      const m = b + R[i];
      if (m < NAIVE) continue;
      const p = primes[from];
      if (good[from][m - p * Math.floor(m / p)]) { feed(m, from); if (idx >= primes.length) break; }
    }
  }
}
const lines = ['# y L(y) = least m = 7 mod 8 with -m a nonzero square modulo every odd prime <= y (computed by pseudosq334.mjs)'];
for (const y of [2, ...primes]) lines.push(`${y} ${res.has(y) ? res.get(y) : '> ' + LIMIT}`);
console.log(lines.join('\n'));
const out = path.join(path.dirname(fileURLToPath(import.meta.url)), 'results', `pseudosquares_y${YMAX}.txt`);
fs.writeFileSync(out, lines.join('\n') + '\n');
