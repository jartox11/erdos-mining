// Erdős #468 — second, independent program for the debut counts a(n) = |D_n \ U_{m<n} D_m|, n <= X.
//
// Written apart from census468.mjs and sharing no code with it.  Differences of method:
//  * every n is factored (trial sieve of the block), its divisors are produced as a sorted list by merging, and
//    ALL prefix sums are used (the primitive-cut lemma is not used);
//  * single thread, strictly sequential: the pairs (prefix sum, n) of a block are sorted by a stable counting
//    sort on the high bits of the sum, and then each pair is tested against the bitmap and the bit is set at
//    once.  Pairs with the same sum stay in increasing order of n, so the first one to arrive is the debut.
// It writes a(1..X), one byte each, to <scratch>/abytes_indep.bin and a table to <scratch>/table_indep.tsv.
//
// usage: node indep468.mjs <X> <scratch dir> [block=1000000]
import fs from 'node:fs';
import path from 'node:path';

const X = Number(process.argv[2]);
const dir = path.resolve(process.argv[3]);
const BN = Number(process.argv[4] || 1e6);
if (X % BN !== 0) throw new Error('X must be a multiple of the block');
fs.mkdirSync(dir, { recursive: true });
const HB = 23, W = 2 ** HB;                                   // sort key = floor(sum / 2^23)
const NKEY = Math.ceil(6 * X / W) + 1;
const bits = new Uint8Array(NKEY * (W / 8));
const fileA = path.join(dir, 'abytes_indep.bin'), fileT = path.join(dir, 'table_indep.tsv');
const fileS = path.join(dir, 'indep_state.json'), fileB = path.join(dir, 'indep_bitmap.bin');

let root = Math.floor(Math.sqrt(X)); while (root * root > X) root--; while ((root + 1) * (root + 1) <= X) root++;
const small = new Uint8Array(root + 1), primes = [];
for (let i = 2; i <= root; i++) if (!small[i]) { primes.push(i); for (let j = i * i; j <= root; j += i) small[j] = 1; }

let st = { X, BN, done: 0, U: 0, zeros: 0, max: 0, hist: [], pairs: 0 };
if (fs.existsSync(fileS)) {
  st = JSON.parse(fs.readFileSync(fileS, 'utf8'));
  if (st.X !== X || st.BN !== BN) throw new Error('state of another run');
  const fd = fs.openSync(fileB, 'r');
  for (let o = 0; o < bits.length; o += 2 ** 30) fs.readSync(fd, bits, o, Math.min(2 ** 30, bits.length - o), o);
  fs.closeSync(fd); fs.truncateSync(fileA, st.done);
  const keep = fs.readFileSync(fileT, 'utf8').split('\n').filter((l) => l && (l.startsWith('x') || Number(l.split('\t')[0]) <= st.done));
  fs.writeFileSync(fileT, keep.join('\n') + '\n');
  console.log('resumed at', st.done);
} else { fs.writeFileSync(fileA, ''); fs.writeFileSync(fileT, 'x\tU(x)\tzeros\tmax_a\n'); }

const MAXF = 12;                                              // an integer below 2e11 has at most 10 prime factors
const rest = new Float64Array(BN), nfac = new Uint8Array(BN), facP = new Float64Array(BN * MAXF), facE = new Uint8Array(BN * MAXF);
let capPairs = BN * 30;
let pv = new Float64Array(capPairs), po = new Uint32Array(capPairs), sv = new Uint32Array(capPairs), so = new Uint32Array(capPairs);
const keyCount = new Uint32Array(NKEY + 1);
let da = new Float64Array(8192), db = new Float64Array(8192), dc = new Float64Array(8192);
const fa = fs.openSync(fileA, 'a');
let lastSave = Date.now(); const t0 = Date.now();

while (st.done < X) {
  const lo = st.done + 1, hi = st.done + BN;
  for (let i = 0; i < BN; i++) { rest[i] = lo + i; nfac[i] = 0; }
  for (const p of primes) {
    if (p * p > hi) break;
    for (let m = Math.ceil(lo / p) * p; m <= hi; m += p) {
      const i = m - lo; let r = rest[i], e = 0;
      do { r /= p; e++; } while (r % p === 0);
      rest[i] = r; const k = nfac[i]++; facP[i * MAXF + k] = p; facE[i * MAXF + k] = e;
    }
  }
  keyCount.fill(0);
  let np = 0;
  for (let i = 0; i < BN; i++) {
    if (rest[i] > 1) { const k = nfac[i]++; facP[i * MAXF + k] = rest[i]; facE[i * MAXF + k] = 1; }
    // sorted divisor list in da[0..nd)
    let nd = 1; da[0] = 1;
    for (let k = 0; k < nfac[i]; k++) {
      const p = facP[i * MAXF + k], e = facE[i * MAXF + k], L = nd;
      for (let t = 0; t < L; t++) dc[t] = da[t];             // the list before this prime
      let pk = 1;
      for (let j = 1; j <= e; j++) {
        pk *= p;                                             // merge da[0..nd) with pk * dc[0..L) into db
        let x = 0, y = 0, z = 0;
        while (x < nd && y < L) { const u = da[x], v = dc[y] * pk; if (u < v) { db[z++] = u; x++; } else { db[z++] = v; y++; } }
        while (x < nd) db[z++] = da[x++];
        while (y < L) db[z++] = dc[y++] * pk;
        nd = z; const tmp = da; da = db; db = tmp;
      }
    }
    if (np + nd > capPairs) throw new Error('pair buffer too small');
    let s = 0;
    for (let t = 1; t < nd; t++) { s += da[t]; pv[np] = s; po[np] = i; np++; keyCount[Math.floor(s / W) + 1]++; }
    // range guard (added after the independent review; it only throws): s is now the largest prefix sum of n
    if (s >= NKEY * W) throw new Error('prefix sum beyond the bitmap: ' + s);
  }
  for (let k = 0; k < NKEY; k++) keyCount[k + 1] += keyCount[k];
  const pos = keyCount.slice(0, NKEY);
  for (let j = 0; j < np; j++) { const s = pv[j], k = Math.floor(s / W), q = pos[k]++; sv[q] = s - k * W; so[q] = po[j]; }
  const a = new Uint8Array(BN);
  for (let k = 0; k < NKEY; k++) {
    const from = keyCount[k], to = keyCount[k + 1]; if (from === to) continue;
    const base = k * (W / 8);
    for (let q = from; q < to; q++) {
      const off = sv[q], by = base + (off >>> 3), mk = 1 << (off & 7);
      if ((bits[by] & mk) === 0) { bits[by] |= mk; if (++a[so[q]] === 255) throw new Error('a(n) reached 255'); }
    }
  }
  fs.writeSync(fa, a);
  let rows = '';
  for (let i = 0; i < BN; i++) {
    const c = a[i]; st.U += c; st.hist[c] = (st.hist[c] || 0) + 1; if (c === 0) st.zeros++; if (c > st.max) st.max = c;
    const n = lo + i; let y = n; while (y % 10 === 0) y /= 10;
    if (n % 1e6 === 0 || y < 10) rows += `${n}\t${st.U}\t${st.zeros}\t${st.max}\n`;
  }
  fs.appendFileSync(fileT, rows);
  st.done = hi; st.pairs += np;
  if (hi % (20 * BN) === 0) console.log(`n<=${hi} U=${st.U} zeros=${st.zeros} max=${st.max} pairs/n=${(st.pairs / hi).toFixed(2)} sec=${((Date.now() - t0) / 1000).toFixed(0)}`);
  if (Date.now() - lastSave > Number(process.env.CK_SEC || 480) * 1000 && hi < X) {
    fs.fsyncSync(fa);
    const fd = fs.openSync(fileB + '.tmp', 'w');
    for (let o = 0; o < bits.length; o += 2 ** 30) fs.writeSync(fd, bits, o, Math.min(2 ** 30, bits.length - o), o);
    fs.closeSync(fd); fs.renameSync(fileB + '.tmp', fileB);
    fs.writeFileSync(fileS + '.tmp', JSON.stringify(st)); fs.renameSync(fileS + '.tmp', fileS);
    lastSave = Date.now(); console.log('saved at', hi);
  }
}
fs.closeSync(fa);
fs.writeFileSync(fileS, JSON.stringify(st));
console.log(`final: X=${X} U=${st.U} zeros=${st.zeros} max=${st.max} pairs=${st.pairs} sec=${((Date.now() - t0) / 1000).toFixed(0)}`);
console.log('hist', JSON.stringify(st.hist.map((v) => v || 0)));
