// Erdős #359 — MacMahon's segmented numbers (OEIS A002048), exact census below 2^LOG.
//
// S = {1} ∪ {N >= 2 : N is not the sum of two or more consecutive terms of S}.
// Shared bitmap G: bit N is set  <=>  N is the sum of a block (at least two consecutive terms).  Terms are the
// zero bits.  Frontier lemma (WRITEUP §2): if S is known below T and P is its largest term below T, every block
// containing a term >= T has sum >= T + P, so [T, T + P) is decided by blocks of terms < T.
//
// For every block length m the current block (first term u, last term w, sum) is kept for the whole run and slid
// one term at a time; no block is ever looked up.  Worker j owns the lengths m ≡ j (mod workers).
//
// usage: node sieve359.mjs <log2 limit> [workers=4]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

const ctz = (z) => 31 - Math.clz32(z & -z);

// least y > x with bit y clear and y < T; returns T if there is none
function nextTerm(G, x, T) {
  let y = x + 1;
  if (y >= T) return T;
  let i = Math.floor(y / 32);
  const b = y - i * 32;
  let z = (~G[i]) >>> b;
  if (z !== 0) { y = i * 32 + b + ctz(z); return y < T ? y : T; }
  const iend = Math.floor((T - 1) / 32);
  for (i++; i <= iend; i++) {
    z = ~G[i];
    if (z !== 0) { y = i * 32 + ctz(z); return y < T ? y : T; }
  }
  return T;
}

if (!isMainThread) {
  const { gbuf, sbuf, id, NW } = workerData;
  const G = new Int32Array(gbuf);
  const ST = new Float64Array(sbuf);                 // ST[3m], ST[3m+1], ST[3m+2] = u, w, sum
  parentPort.on('message', ({ T, Tnext, mmax }) => {
    let marks = 0;
    for (let m = 2 + ((id - 2 % NW) + NW) % NW; m <= mmax; m += NW) {
      let u = ST[3 * m], w = ST[3 * m + 1], S = ST[3 * m + 2];
      while (S < Tnext) {
        const i = Math.floor(S / 32);
        Atomics.or(G, i, 1 << (S - i * 32));
        marks++;
        const w2 = nextTerm(G, w, T);
        if (w2 >= T) break;                           // the next block needs a term that is not known yet
        const u2 = nextTerm(G, u, T);
        S += w2 - u; u = u2; w = w2;
      }
      ST[3 * m] = u; ST[3 * m + 1] = w; ST[3 * m + 2] = S;
    }
    parentPort.postMessage({ marks });
  });
} else {
  const LOG = Number(process.argv[2] || 30);
  const NW = Number(process.argv[3] || 4);
  const LIMIT = 2 ** LOG;
  const dir = fileURLToPath(new URL('./results/', import.meta.url));
  fs.mkdirSync(dir, { recursive: true });
  const logf = dir + `sieve_log_2^${LOG}.txt`;
  const gbuf = new SharedArrayBuffer(LIMIT / 8 + 8);
  const G = new Int32Array(gbuf);
  const MCAP = Math.ceil(Math.sqrt(2 * LIMIT)) + 8;
  const sbuf = new SharedArrayBuffer(3 * 8 * MCAP);
  const ST = new Float64Array(sbuf);
  G[0] = 1;                                           // 0 is not a positive integer: never a term

  // start: dense sieve below T0 by last term
  const T0 = 1 << 12;
  { const terms = [];
    const isSum = new Uint8Array(T0 + 1);
    for (let v = 1; v < T0; v++) {
      if (isSum[v]) continue;
      let s = v;
      for (let i = terms.length - 1; i >= 0; i--) { s += terms[i]; if (s >= T0) break; isSum[s] = 1; }
      terms.push(v);
    }
    for (let v = 1; v < T0; v++) if (isSum[v]) G[v >>> 5] |= (1 << (v & 31));
  }
  const workers = [];
  for (let id = 0; id < NW; id++) workers.push(new Worker(fileURLToPath(import.meta.url), { workerData: { gbuf, sbuf, id, NW } }));

  let T = T0, mmax = 1;
  let firstCount = 1, firstLast = 1, firstSum = 1;     // the first `firstCount` terms end at firstLast and sum to firstSum
  // census state
  let count = 0, scanned = 1;                          // terms below `scanned`
  const pow2 = [], tens = []; let nextPow = 1, nextTen = 1;
  const census = (upto) => {                           // count terms in [scanned, upto)
    for (let v = scanned; v < upto; ) {
      const i = Math.floor(v / 32), b = v - i * 32;
      let z = (~G[i]) >>> b;
      const room = Math.min(32 - b, upto - v);
      if (room < 32) z &= (2 ** room - 1);
      while (z !== 0) {
        const t = v + ctz(z); z &= z - 1; count++;
        if (count === nextTen) { tens.push([count, t]); nextTen *= 10; }
        while (nextPow <= t) { pow2.push([nextPow, count - (nextPow === t ? 0 : 1)]); nextPow *= 2; }
      }
      v += room;
    }
    scanned = upto;
  };
  const t00 = Date.now();
  while (T < LIMIT) {
    let P = T - 1; while ((G[Math.floor(P / 32)] >>> (P % 32)) & 1) P--;
    const Tnext = Math.min(T + P, LIMIT);
    // new block lengths whose first block lies below the new frontier
    for (;;) {
      const t = nextTerm(G, firstLast, T);
      if (t >= T) break;                               // the (firstCount+1)-th term is not known yet
      if (firstSum + t >= Tnext) break;
      firstCount++; firstLast = t; firstSum += t;
      const m = firstCount;
      if (m > mmax) { if (m >= MCAP) throw new Error('MCAP'); ST[3 * m] = 1; ST[3 * m + 1] = t; ST[3 * m + 2] = firstSum; mmax = m; }
    }
    const t0 = Date.now();
    let marks = 0;
    await Promise.all(workers.map((wk) => new Promise((res, rej) => {
      wk.once('error', rej);
      wk.once('message', (r) => { marks += r.marks; res(); });
      wk.postMessage({ T, Tnext, mmax });
    })));
    census(Tnext);
    const line = `stage [${T}, ${Tnext}): P=${P} mmax=${mmax} marks=${marks} terms_below=${count} sec=${((Date.now() - t0) / 1000).toFixed(1)}`;
    console.log(line); fs.appendFileSync(logf, line + '\n');
    T = Tnext;
  }
  for (const wk of workers) await wk.terminate();
  // every 2^k below the limit has been passed by the census except possibly the limit itself
  let out = `# A002048 below 2^${LOG}: A(x) = number of terms <= x\nk  A(2^k)\n`;
  for (const [p, c] of pow2) out += `${Math.round(Math.log2(p))}  ${c}\n`;
  out += `terms below 2^${LOG}: ${count}\n\nn  a(n)\n`;
  for (const [n, t] of tens) out += `${n}  ${t}\n`;
  fs.writeFileSync(dir + `census_2^${LOG}.txt`, out);
  // first terms, for comparison with the OEIS b-file
  const first = []; for (let v = 1; first.length < 100000 && v < LIMIT; v++) if (!((G[v >>> 5] >>> (v & 31)) & 1)) first.push(v);
  fs.writeFileSync(dir + 'first_100000_terms.txt', first.join('\n') + '\n');
  console.log(out); console.log(`total sec ${((Date.now() - t00) / 1000).toFixed(1)}`);
}
