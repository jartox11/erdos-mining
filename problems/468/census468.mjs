// Erdős #468 — exact census of the debut counts a(n) = |D_n \ U_{m<n} D_m| for all n <= X.
//
// D_n = set of prefix sums d_1, d_1+d_2, ... of the divisors 1 < d_1 < d_2 < ... <= n of n (n itself included).
// A value s "debuts" at n if s is in D_n and in no D_m with m < n.
//
// Method (WRITEUP.md, sections 2 and 3):
//  * Lemma 1 (primitive cuts): the prefix sum of n cut at the divisor d can debut at n only if d >= Q(n), the
//    largest prime power exactly dividing n.  Only those cuts are generated ("probes").
//  * Divisors are never listed.  In a window of consecutive n, an ascending sweep over d adds the divisors
//    d <= sqrt(n) to a running sum, and a descending sweep over d adds the cofactors n/d > sqrt(n); the running sum
//    after each addition is a prefix sum.
//  * Probes are bucketed by value (slabs of the bitmap) so that the bitmap is read with locality.
//  * Lemma 2 (two phases): workers read a frozen bitmap of U_{m<=T} D_m and return the probes whose bit is clear,
//    keeping the least n for each value inside a block; the main thread merges the blocks in increasing order and
//    the first block to claim a value owns it.  So a(n) is exact although the blocks are computed in parallel.
// All integers stay below 2^53 (values are < 6X <= 6e10), so double arithmetic is exact.
//
// usage: node census468.mjs <X> [workers=3] [block=5000000] [outdir=results] [scratch dir for big files] [nolemma]
//   X must be a multiple of block.  Files: <outdir>/table468.tsv, major468.json, records468.json, run468.log;
//   <scratch>/abytes.bin holds a(1..X), one byte each (used for the SHA-256 digests and by compare tools).
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SLABLOG = 23, SLAB = 2 ** SLABLOG, SLABBYTES = SLAB / 8, INV = 1 / SLAB;   // slab = 2^23 bits = 1 MiB
const CHLOG = 12, CH = 1 << CHLOG, CHM = CH - 1;                                 // bucket chunk = 4096 probes

function isqrt(x) { let r = Math.floor(Math.sqrt(x)); while (r * r > x) r--; while ((r + 1) * (r + 1) <= x) r++; return r; }

if (!isMainThread) {
  const { sab, X, BN, NOLEMMA, SUBLOG, PPN } = workerData;
  const bm = new Uint8Array(sab);
  const CAP = bm.length * 8, NB = CAP / SLAB;
  const S = 1 << SUBLOG;
  const RMAX = isqrt(X);
  // primes up to sqrt(X)
  const comp = new Uint8Array(RMAX + 1); const primes = [];
  for (let i = 2; i <= RMAX; i++) { if (!comp[i]) { primes.push(i); for (let j = i * i; j <= RMAX; j += i) comp[j] = 1; } }
  const run = new Float64Array(S), Q = new Float64Array(S), prod = new Float64Array(S);
  const NCH = Math.ceil(BN * PPN / CH) + NB + 2;
  const OFF = new Uint32Array(NCH * CH), IDX = new Uint32Array(NCH * CH);
  const chunkNext = new Int32Array(NCH), first = new Int32Array(NB), wp = new Int32Array(NB);
  let tOff = new Uint32Array(1 << 16), tIdx = new Uint32Array(1 << 16), tab = new Int32Array(1 << 16);
  let nextFree = 1;
  function alloc(b, p) {
    const c = nextFree++;
    if (c >= NCH) throw new Error('bucket pool exhausted: raise PPN');
    if (p === 0) first[b] = c; else chunkNext[(p >>> CHLOG) - 1] = c;
    return c << CHLOG;
  }

  function doBlock(lo, hi) {
    const bn = hi - lo + 1;
    const isP = new Uint8Array(bn);
    wp.fill(0); nextFree = 1;
    let probes = 0, maxSum = 0;
    for (let sub = lo; sub <= hi; sub += S) {
      const shi = Math.min(sub + S - 1, hi), len = shi - sub + 1, base = sub - lo;
      const dmax = isqrt(shi);
      // largest exact prime power Q(n), and the product of the prime powers p^a || n with p <= sqrt(shi)
      Q.fill(1, 0, len); prod.fill(1, 0, len);
      for (let t = 0; t < primes.length; t++) {
        const p = primes[t]; if (p > dmax) break;
        for (let q = p; q <= shi; q *= p) {
          let i = Math.ceil(sub / q) * q - sub;
          if (i >= len) break;                // no multiple of q here, hence none of p*q either
          for (i = i | 0; i < len; i += q) { prod[i] *= p; if (q > Q[i]) Q[i] = q; }
          if (q > shi / p) break;
        }
      }
      for (let i = 0; i < len; i++) {
        const n = sub + i, pr = prod[i];
        if (pr !== n) {                       // cofactor n/pr is 1 < prime > sqrt(shi)   (pr = 1 for n = 1: skip)
          if (n > 1) { const c = n / pr; if (c > Q[i]) Q[i] = c; if (pr === 1) isP[base + i] = 1; }
        } else if (n <= RMAX && !comp[n] && n > 1) isP[base + i] = 1;
      }
      if (NOLEMMA) Q.fill(1, 0, len);
      run.fill(0, 0, len);
      // ascending sweep: divisors d with 2 <= d, d*d <= n
      for (let d = 2; d <= dmax; d++) {
        let k = Math.ceil(sub / d); if (k < d) k = d;
        let i = k * d - sub;
        for (i = i | 0; i < len; i += d) {
          const r = run[i] + d; run[i] = r;
          if (d >= Q[i]) {
            const b = Math.floor(r * INV);
            let p = wp[b]; if ((p & CHM) === 0) p = alloc(b, p);
            OFF[p] = r - b * SLAB; IDX[p] = base + i; wp[b] = p + 1; probes++;
          }
        }
      }
      // descending sweep: cofactors e = n/d with d*d < n, in increasing order of e (d = 1 gives e = n)
      for (let d = dmax; d >= 1; d--) {
        let e = Math.ceil(sub / d); if (e < d + 1) e = d + 1;
        let i = e * d - sub;
        for (i = i | 0; i < len; i += d, e++) {
          const r = run[i] + e; run[i] = r;
          if (e >= Q[i]) {
            const b = Math.floor(r * INV);
            if (b >= NB) throw new Error('prefix sum beyond the bitmap: ' + r);
            let p = wp[b]; if ((p & CHM) === 0) p = alloc(b, p);
            OFF[p] = r - b * SLAB; IDX[p] = base + i; wp[b] = p + 1; probes++;
          }
        }
      }
      for (let i = 0; i < len; i++) if (run[i] > maxSum) maxSum = run[i];   // full sums sigma(n) - 1
    }
    // read the frozen bitmap slab by slab; keep the least n of each new value (hash table per slab)
    let cap = Math.ceil(bn * 1.3) + 4 * CH, candS = new Float64Array(cap), candI = new Uint32Array(cap), out = 0;
    for (let b = 0; b < NB; b++) {
      const endPos = wp[b]; if (endPos === 0) continue;
      const sl = bm.subarray(b * SLABBYTES, (b + 1) * SLABBYTES), baseVal = b * SLAB;
      const lastChunk = (endPos - 1) >>> CHLOG;
      let nc = 0;
      for (let c = first[b]; ; c = chunkNext[c]) {
        if (nc + CH > tOff.length) {
          const o2 = new Uint32Array(tOff.length * 2), i2 = new Uint32Array(tOff.length * 2);
          o2.set(tOff.subarray(0, nc)); i2.set(tIdx.subarray(0, nc)); tOff = o2; tIdx = i2;
        }
        const a = c << CHLOG, z = (c === lastChunk) ? endPos : a + CH;
        for (let p = a; p < z; p++) {
          const off = OFF[p];
          if (sl[off >>> 3] & (1 << (off & 7))) continue;
          tOff[nc] = off; tIdx[nc] = IDX[p]; nc++;
        }
        if (c === lastChunk) break;
      }
      if (nc === 0) continue;
      if (out + nc > cap) {
        while (out + nc > cap) cap *= 2;
        const s2 = new Float64Array(cap), i2 = new Uint32Array(cap);
        s2.set(candS.subarray(0, out)); i2.set(candI.subarray(0, out)); candS = s2; candI = i2;
      }
      let lg = 4; while ((1 << lg) < 2 * nc) lg++;
      const size = 1 << lg, mask = size - 1, sh = 32 - lg;
      if (tab.length < size) tab = new Int32Array(size);
      tab.fill(-1, 0, size);
      for (let j = 0; j < nc; j++) {
        const off = tOff[j], v = baseVal + off;
        let h = Math.imul(off, 0x9E3779B1) >>> sh;
        for (;;) {
          const t = tab[h];
          if (t === -1) { tab[h] = out; candS[out] = v; candI[out] = tIdx[j]; out++; break; }
          if (candS[t] === v) { if (tIdx[j] < candI[t]) candI[t] = tIdx[j]; break; }   // same new value twice
          h = (h + 1) & mask;
        }
      }
    }
    return { lo, hi, candS: candS.slice(0, out), candI: candI.slice(0, out), isP, probes, maxSum };
  }
  parentPort.on('message', (t) => {
    const r = doBlock(t.lo, t.hi);
    parentPort.postMessage(r, [r.candS.buffer, r.candI.buffer, r.isP.buffer]);
  });
} else {
  const X = Number(process.argv[2] || 1e7);
  const NW = Number(process.argv[3] || 3);
  const BN = Number(process.argv[4] || 5e6);
  const here = path.dirname(fileURLToPath(import.meta.url));
  const outdir = path.resolve(here, process.argv[5] || 'results');
  const scratch = path.resolve(process.argv[6] || outdir);
  const NOLEMMA = process.argv[7] === 'nolemma';
  if (X % BN !== 0) throw new Error('X must be a multiple of the block size');
  fs.mkdirSync(outdir, { recursive: true }); fs.mkdirSync(scratch, { recursive: true });
  const CAP = Math.ceil(6 * X / SLAB + 1) * SLAB;          // bits; every prefix sum is checked against it
  const SUBLOG = X > 2e9 ? 18 : 17;
  const PPN = NOLEMMA ? 32 : 20;
  const CK_MS = Number(process.env.CK_SEC || 480) * 1000;   // a checkpoint every 8 minutes (bitmap and state)
  const logf = path.join(outdir, 'run468.log');
  const log = (s) => { console.log(s); fs.appendFileSync(logf, s + '\n'); };

  const ckState = path.join(scratch, 'state.json'), ckBits = path.join(scratch, 'bitmap.bin'), aFile = path.join(scratch, 'abytes.bin');
  const sab = new SharedArrayBuffer(CAP / 8);
  const bm = new Uint8Array(sab);
  let st;
  if (fs.existsSync(ckState)) {
    st = JSON.parse(fs.readFileSync(ckState, 'utf8'));
    if (st.X !== X || st.BN !== BN || st.NOLEMMA !== NOLEMMA) throw new Error('checkpoint belongs to another run');
    const fd = fs.openSync(ckBits, 'r'); const STEP = 2 ** 30;
    for (let o = 0; o < bm.length; o += STEP) fs.readSync(fd, bm, o, Math.min(STEP, bm.length - o), o);
    fs.closeSync(fd); fs.truncateSync(aFile, st.done);
    log(`resumed at n = ${st.done}`);
  } else {
    st = { X, BN, NOLEMMA, done: 0, U: 0, zeros: 0, zeroPrimes: 0, primes: 0, max: 0, probes: 0, maxSum: 0, cover: 0,
           hist: [], rows: [], major: [], records: [], secs: 0 };
    fs.writeFileSync(aFile, '');
    fs.writeFileSync(logf, '');
    log(`census468: X=${X} workers=${NW} block=${BN} bitmap=${CAP} bits lemma=${!NOLEMMA} node=${process.version}`);
  }
  // sig[n] = sigma(n) - 1 (sum of the divisors > 1) for n <= BN, only to report the largest prefix sum at the checkpoints inside the first block
  let sig = null;
  if (st.done === 0) { sig = new Float64Array(BN + 1); for (let d = 2; d <= BN; d++) for (let m = d; m <= BN; m += d) sig[m] += d; }
  // debuts (s, n) of the first block by t = max(s, n), to get the coverage R(x) at checkpoints inside it
  let tcount = st.done === 0 ? new Uint32Array(BN + 1) : null;

  const isMajor = (x) => { let y = x; while (y % 10 === 0) y /= 10; return y === 1 || y === 2 || y === 5; };
  const isRow = (x) => { if (x % 1e6 === 0) return true; let y = x; while (y % 10 === 0) y /= 10; return y < 10; };
  const POP = new Uint8Array(256); for (let i = 1; i < 256; i++) POP[i] = POP[i >> 1] + (i & 1);
  function popcountUpTo(x) {                 // number of set bits with index in [0, x]
    let c = 0; const full = Math.floor((x + 1) / 8);
    for (let i = 0; i < full; i++) c += POP[bm[i]];
    const rem = (x + 1) - full * 8; if (rem) c += POP[bm[full] & ((1 << rem) - 1)];
    return c;
  }

  const workers = [];
  for (let i = 0; i < NW; i++) workers.push(new Worker(fileURLToPath(import.meta.url), { workerData: { sab, X, BN, NOLEMMA, SUBLOG, PPN } }));
  const afd = fs.openSync(aFile, 'a');
  let tStart = Date.now(), lastCk = Date.now(), runningMaxSum = st.maxSum;

  function merge(r) {
    const { lo, hi, candS, candI, isP } = r, bn = hi - lo + 1, nc = candS.length;
    const cnt = new Uint8Array(bn), acc = new Uint8Array(nc);
    let curB = -1, sl = null, baseVal = 0;
    for (let j = 0; j < nc; j++) {
      const s = candS[j], b = Math.floor(s * INV);
      if (b !== curB) { curB = b; sl = bm.subarray(b * SLABBYTES, (b + 1) * SLABBYTES); baseVal = b * SLAB; }
      const off = s - baseVal, by = off >>> 3, mk = 1 << (off & 7);
      if (sl[by] & mk) continue;             // claimed by an earlier block of the same round
      sl[by] |= mk; acc[j] = 1;
      const i = candI[j], c = cnt[i] + 1; if (c > 255) throw new Error('a(n) > 255');
      cnt[i] = c;
      if (tcount) { const t = Math.max(s, lo + i); if (t <= BN) tcount[t]++; }
    }
    fs.writeSync(afd, cnt);
    st.probes += r.probes;
    let cov = 0;
    for (let i = 0; i < bn; i++) {
      const n = lo + i, c = cnt[i];
      st.hist[c] = (st.hist[c] || 0) + 1; st.U += c;
      if (isP[i]) st.primes++;
      if (c === 0) { st.zeros++; if (isP[i]) st.zeroPrimes++; }
      if (c > st.max) {
        st.max = c; const vals = [];
        for (let j = 0; j < nc; j++) if (candI[j] === i && acc[j]) vals.push(candS[j]);
        vals.sort((a, b) => a - b);
        if (vals.length !== c) throw new Error('record certificate mismatch');
        st.records.push({ n, a: c, debuts: vals });
      }
      if (sig) { if (sig[n] > runningMaxSum) runningMaxSum = sig[n]; }
      if (tcount) cov += tcount[n];
      if (isRow(n)) {
        st.rows.push([n, st.U, st.zeros, st.zeroPrimes, st.primes, st.max]);
        if (isMajor(n)) {
          let R, ms;
          if (n === hi) {
            R = popcountUpTo(n); ms = Math.max(runningMaxSum, r.maxSum);
            if (tcount && R !== cov) throw new Error('coverage mismatch between popcount and debut list');
          } else if (tcount) { R = cov; ms = runningMaxSum; } else continue;
          st.major.push({ x: n, U: st.U, zeros: st.zeros, zeroPrimes: st.zeroPrimes, primes: st.primes, max: st.max,
                          covered: R, largestPrefixSum: ms, hist: Array.from(st.hist, (v) => v || 0) });
        }
      }
    }
    if (r.maxSum > runningMaxSum) runningMaxSum = r.maxSum;
    st.maxSum = runningMaxSum;
    if (sig) {                               // control: the worker's largest prefix sum against a plain sigma sieve
      let m = 0; for (let k = 2; k <= BN; k++) if (sig[k] > m) m = sig[k];
      if (m !== r.maxSum) throw new Error(`largest prefix sum of the first block disagrees with the sigma sieve: ${m} vs ${r.maxSum}`);
    }
    sig = null; tcount = null;
    st.done = hi;
  }

  function writeResults(final) {
    let t = 'x\tU(x)\tzeros\tzeros_at_primes\tpi(x)\tmax_a\n';
    for (const r of st.rows) t += r.join('\t') + '\n';
    fs.writeFileSync(path.join(outdir, 'table468.tsv'), t);
    fs.writeFileSync(path.join(outdir, 'major468.json'), JSON.stringify({ X: st.done, checkpoints: st.major }, null, 1));
    fs.writeFileSync(path.join(outdir, 'records468.json'), JSON.stringify({ X: st.done, records: st.records }, null, 1));
    if (final) {
      const total = popcountUpTo(CAP - 1);
      if (total !== st.U) throw new Error(`bitmap popcount ${total} != U ${st.U}`);
      log(`final: X=${st.done} U=${st.U} zeros=${st.zeros} zeroPrimes=${st.zeroPrimes} primes=${st.primes} max=${st.max} probes=${st.probes} largestPrefixSum=${st.maxSum} bitmapPopcount=${total} secs=${st.secs.toFixed(1)}`);
    }
  }
  function checkpoint() {
    fs.fsyncSync(afd);
    const fd = fs.openSync(ckBits + '.tmp', 'w'); const STEP = 2 ** 30;
    for (let o = 0; o < bm.length; o += STEP) fs.writeSync(fd, bm, o, Math.min(STEP, bm.length - o), o);
    fs.closeSync(fd); fs.renameSync(ckBits + '.tmp', ckBits);
    fs.writeFileSync(ckState + '.tmp', JSON.stringify(st)); fs.renameSync(ckState + '.tmp', ckState);
    writeResults(false);
    log(`checkpoint at n = ${st.done}`);
  }

  while (st.done < X) {
    const tasks = [];
    for (let w = 0; w < NW; w++) { const lo = st.done + w * BN + 1; if (lo > X) break; tasks.push({ lo, hi: lo + BN - 1 }); }
    const t0 = Date.now();
    const res = await Promise.all(tasks.map((t, w) => new Promise((resolve, reject) => {
      const wk = workers[w];
      wk.once('error', reject); wk.once('message', (m) => { wk.removeAllListeners('error'); resolve(m); });
      wk.postMessage(t);
    })));
    const t1 = Date.now();
    res.sort((a, b) => a.lo - b.lo);
    for (const r of res) merge(r);
    const t2 = Date.now();
    st.secs += (t2 - t0) / 1000;
    log(`n<=${st.done} U=${st.U} mean=${(st.U / st.done).toFixed(6)} zeros=${st.zeros} max=${st.max} probes/n=${(st.probes / st.done).toFixed(2)} round: work ${((t1 - t0) / 1000).toFixed(1)}s merge ${((t2 - t1) / 1000).toFixed(1)}s total ${st.secs.toFixed(0)}s`);
    if (Date.now() - lastCk > CK_MS && st.done < X) { checkpoint(); lastCk = Date.now(); }
  }
  for (const wk of workers) await wk.terminate();
  fs.closeSync(afd);
  writeResults(true);
  fs.writeFileSync(ckState, JSON.stringify(st));
  log(`wall ${((Date.now() - tStart) / 1000).toFixed(1)}s`);
}
