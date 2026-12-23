// Revisión independiente del problema de Erdős #468.
// Programa del revisor, escrito SIN leer census468.mjs ni indep468.mjs.
//
// a(n) = |D_n \ U_{m<n} D_m|, D_n = sumas prefijo de los divisores > 1 de n (convención de Formal Conjectures).
//
// Método (definición literal, sin el lema 1 del autor: se prueban TODAS las sumas prefijo):
//  - trabajadores: por ventana de 2^16 enteros, tres barridos (contar divisores <= sqrt(n); escribir las sumas
//    prefijo de los divisores pequeños; escribir las de los grandes) dejan, para cada n, su lista ORDENADA de
//    sumas prefijo en un vector CSR. Luego se recorre n en orden creciente y se guardan las sumas cuyo bit está
//    a cero en el mapa congelado (el de todos los m <= T).
//  - hilo principal: recorre los bloques en orden y, dentro de cada uno, n creciente; pone el bit si está a cero y
//    apunta el estreno a n. Como los supervivientes van en orden creciente de n, el primero que pone el bit es el
//    menor n con esa suma: no hace falta tabla hash ni mínimo.
//  - los primeros N0 enteros se hacen en el hilo principal con la definición literal (división de prueba).
// Aritmética: enteros en doubles (< 2^53). El índice de palabra se calcula con (s/32)|0 (s/32 < 2^31) y el de bit
// con s - 32*w: ninguna operación de bits toca un valor >= 2^31.
//
// Uso: node rev468_bitmap.mjs <X> <hilos> <bloque> <carpeta de salida> [bytes.bin]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const W = 65536;

if (!isMainThread) {
  const { bmSab, survSab, cntSab, ndSab, BITS } = workerData;
  const bm = new Uint32Array(bmSab);
  const surv = new Float64Array(survSab);
  const cnt = new Uint8Array(cntSab);
  const nd = new Uint16Array(ndSab);
  const cs = new Uint16Array(W);
  const off = new Int32Array(W + 1);
  const pos = new Int32Array(W);
  const r = new Float64Array(W);
  let slots = new Float64Array(W * 48);
  parentPort.on('message', ({ lo, hi }) => {
    // bloque: n = lo+1 .. hi
    let k = 0, maxS = 0, pairs = 0;
    const cap = surv.length;
    for (let u = lo + 1; u <= hi; u += W) {
      const v = Math.min(hi, u + W - 1);
      const len = v - u + 1;
      let sq = Math.floor(Math.sqrt(v));
      while (sq * sq > v) sq--;
      while ((sq + 1) * (sq + 1) <= v) sq++;
      // pasada 1: número de divisores d con 2 <= d y d*d <= n
      cs.fill(0, 0, len);
      for (let d = 2; d <= sq; d++) {
        let m0 = d * d;
        if (m0 < u) { const rem = u % d; m0 = rem === 0 ? u : u + d - rem; }
        for (let i = m0 - u; i < len; i += d) cs[i]++;
      }
      // desplazamientos: tau(n) - 1 = 2*cs + 1 - [n cuadrado]
      let sr = Math.floor(Math.sqrt(u));
      while (sr * sr < u) sr++;
      while (sr > 1 && (sr - 1) * (sr - 1) >= u) sr--;
      let nextSq = sr * sr;
      let tot = 0;
      for (let i = 0; i < len; i++) {
        off[i] = tot; pos[i] = tot;
        let t = 2 * cs[i] + 1;
        if (u + i === nextSq) { t--; sr++; nextSq = sr * sr; }
        tot += t;
      }
      off[len] = tot;
      if (tot > slots.length) slots = new Float64Array(tot * 2);
      pairs += tot;
      // pasada 2: divisores pequeños en orden creciente
      r.fill(0, 0, len);
      for (let d = 2; d <= sq; d++) {
        let m0 = d * d;
        if (m0 < u) { const rem = u % d; m0 = rem === 0 ? u : u + d - rem; }
        for (let i = m0 - u; i < len; i += d) { const t = r[i] + d; r[i] = t; slots[pos[i]++] = t; }
      }
      // pasada 3: divisores grandes n/d con d*d < n, d decreciente (n/d creciente)
      for (let d = sq; d >= 1; d--) {
        let m0 = d * d + d;
        if (m0 < u) { const rem = u % d; m0 = rem === 0 ? u : u + d - rem; }
        let q = m0 / d;
        for (let i = m0 - u; i < len; i += d, q++) { const t = r[i] + q; r[i] = t; slots[pos[i]++] = t; }
      }
      // recorrido en orden creciente de n contra el mapa congelado
      const base = u - lo - 1;
      for (let i = 0; i < len; i++) {
        const b0 = off[i], e = off[i + 1];
        if (pos[i] !== e) throw new Error('CSR incoherente en n=' + (u + i));
        const top = r[i];
        if (!(top < BITS)) throw new Error('suma prefijo fuera del mapa: ' + top + ' en n=' + (u + i));
        if (top > maxS) maxS = top;
        if (k + (e - b0) > cap) throw new Error('capacidad de supervivientes agotada en n=' + (u + i));
        let c = 0;
        for (let j = b0; j < e; j++) {
          const s = slots[j];
          const w = (s * 0.03125) | 0;
          const b = s - w * 32;
          if (((bm[w] >>> b) & 1) === 0) { surv[k++] = s; c++; }
        }
        if (c > 255 || e - b0 > 65535) throw new Error('contador desbordado en n=' + (u + i));
        cnt[base + i] = c;
        nd[base + i] = e - b0;
      }
    }
    parentPort.postMessage({ k, maxS, pairs });
  });
} else {
  try { os.setPriority(os.constants.priority.PRIORITY_LOW); } catch (e) { /* sin prioridad */ }
  const X = Number(process.argv[2] || 1e6);
  const NW = Number(process.argv[3] || 3);
  const B = Number(process.argv[4] || 2e6);
  const outDir = process.argv[5] || '.';
  const bytesPath = process.argv[6] || null;
  const N0 = Math.min(X, 4096);
  // cota del mapa: sigma(n) < 5.6 n no hace falta suponerla; el trabajador aborta si una suma no cabe
  const BITS = Math.min(5.6e9, Math.max(1 << 20, 6 * X + 1024));
  const words = Math.ceil(BITS / 32);
  const bmSab = new SharedArrayBuffer(words * 4);
  const bm = new Uint32Array(bmSab);
  fs.mkdirSync(outDir, { recursive: true });
  const t0 = Date.now();

  // filas y puntos de control
  const rowSet = [];
  for (let p = 1; p < 1e6 && p <= X; p *= 10) for (let c = 1; c <= 9; c++) if (c * p <= X) rowSet.push(c * p);
  for (let m = 1e6; m <= X; m += 1e6) rowSet.push(m);
  if (rowSet[rowSet.length - 1] !== X) rowSet.push(X);
  const ckSet = [];
  for (let p = 1; p <= X; p *= 10) for (const c of [1, 2, 5]) if (c * p <= X) ckSet.push(c * p);
  if (ckSet[ckSet.length - 1] !== X) ckSet.push(X);
  let rowI = 0, ckI = 0;
  const rows = ['x\tU(x)\tzeros\tzeros_at_primes\tpi(x)\tmax_a'];
  const checkpoints = [];
  const records = [];
  const top = [];
  const TOPT = 55;

  let U = 0, Z = 0, Zp = 0, PI = 0, M = 0, pairs = 0, maxPrefix = 0;
  const hist = new Float64Array(256);
  const hash = createHash('sha256');
  const CH = 1 << 22;
  const abuf = Buffer.alloc(CH);
  let ab = 0;
  const fd = bytesPath ? fs.openSync(bytesPath, 'w') : -1;
  const tmp = new Float64Array(2048);

  function flush() {
    if (ab > 0) {
      const sl = abuf.subarray(0, ab);
      hash.update(sl);
      if (fd >= 0) fs.writeSync(fd, sl);
      ab = 0;
    }
  }
  function popcountUpTo(x) {
    // número de bits puestos en las posiciones 0..x
    const full = Math.floor((x + 1) / 32);
    let c = 0;
    for (let i = 0; i < full; i++) {
      let v = bm[i] | 0;
      v = v - ((v >>> 1) & 0x55555555);
      v = (v & 0x33333333) + ((v >>> 2) & 0x33333333);
      c += Math.imul((v + (v >>> 4)) & 0x0f0f0f0f, 0x01010101) >>> 24;
    }
    const rest = (x + 1) - full * 32;
    if (rest > 0) { const v = bm[full]; for (let b = 0; b < rest; b++) c += (v >>> b) & 1; }
    return c;
  }
  function account(n, a, ndn) {
    if (a > 255) throw new Error('a(n) > 255');
    abuf[ab++] = a;
    if (ab === CH) flush();
    U += a; hist[a]++; pairs += ndn;
    const prime = ndn === 1;
    if (prime) PI++;
    if (a === 0) { Z++; if (prime) Zp++; }
    if (a > M) { M = a; records.push({ n, a, debuts: Array.from(tmp.subarray(0, a)) }); }
    if (a >= TOPT) top.push([n, a]);
    if (n === rowSet[rowI]) { rows.push([n, U, Z, Zp, PI, M].join('\t')); rowI++; }
    if (n === ckSet[ckI]) {
      flush();
      const h = [];
      let last = 0;
      for (let i = 0; i < 256; i++) if (hist[i] > 0) last = i;
      for (let i = 0; i <= last; i++) h.push(hist[i]);
      checkpoints.push({ x: n, U, zeros: Z, zeroPrimes: Zp, primes: PI, max: M, covered: popcountUpTo(n),
        largestPrefixSum: maxPrefix, pairs, sha256: hash.copy().digest('hex'), hist: h });
      ckI++;
    }
  }
  // fase literal: n <= N0 con la definición tal cual
  for (let n = 1; n <= N0; n++) {
    let s = 0, a = 0, ndn = 0;
    for (let d = 2; d <= n; d++) {
      if (n % d !== 0) continue;
      s += d; ndn++;
      const w = Math.floor(s / 32), b = s - 32 * w, m = 1 << b;
      if ((bm[w] & m) === 0) { bm[w] |= m; tmp[a++] = s; }
    }
    if (s > maxPrefix) maxPrefix = s;
    account(n, a, ndn);
  }

  const workers = [];
  const selfPath = fileURLToPath(import.meta.url);
  for (let i = 0; i < NW; i++) {
    const survSab = new SharedArrayBuffer(8 * (3 * B + 4096));
    const cntSab = new SharedArrayBuffer(B);
    const ndSab = new SharedArrayBuffer(2 * B);
    const w = new Worker(selfPath, { workerData: { bmSab, survSab, cntSab, ndSab, BITS } });
    workers.push({ w, surv: new Float64Array(survSab), cnt: new Uint8Array(cntSab), nd: new Uint16Array(ndSab) });
  }
  function run(wk, lo, hi) {
    return new Promise((res, rej) => {
      wk.w.once('message', res);
      wk.w.once('error', rej);
      wk.w.postMessage({ lo, hi });
    });
  }
  let T = N0, tWork = 0, tMerge = 0, lastLog = Date.now(), dupInRound = 0;
  while (T < X) {
    // la ronda no cruza un punto de control y no abarca más que (T, 1.75 T]
    let limit = X;
    while (ckSet[ckI] <= T) ckI++;
    if (ckSet[ckI] < limit) limit = ckSet[ckI];
    const bs = Math.min(B, Math.max(256, Math.floor(T / 4)));
    const jobs = [];
    let lo = T;
    for (let i = 0; i < NW && lo < limit; i++) {
      const hi = Math.min(limit, lo + bs);
      jobs.push({ lo, hi, wk: workers[i] });
      lo = hi;
    }
    const ta = Date.now();
    const res = await Promise.all(jobs.map(j => run(j.wk, j.lo, j.hi)));
    for (const j of jobs) j.wk.w.removeAllListeners('error');
    const tb = Date.now();
    tWork += tb - ta;
    // el máximo de las sumas prefijo de la ronda entera, antes de cruzar ningún punto de control (están al final)
    for (const rr of res) if (rr.maxS > maxPrefix) maxPrefix = rr.maxS;
    for (let jj = 0; jj < jobs.length; jj++) {
      const { lo, hi, wk } = jobs[jj];
      const { surv, cnt, nd } = wk;
      const len = hi - lo;
      let p = 0;
      for (let i = 0; i < len; i++) {
        const c = cnt[i];
        let a = 0;
        for (let j = 0; j < c; j++) {
          const s = surv[p++];
          const w = (s * 0.03125) | 0;
          const b = s - w * 32;
          const m = 1 << b;
          const x = bm[w];
          if ((x & m) === 0) { bm[w] = x | m; tmp[a++] = s; } else dupInRound++;
        }
        account(lo + 1 + i, a, nd[i]);
      }
      if (p !== res[jj].k) throw new Error('recuento de supervivientes incoherente');
    }
    tMerge += Date.now() - tb;
    T = lo;
    if (Date.now() - lastLog > 15000 || T >= X) {
      lastLog = Date.now();
      console.log(`n<=${T} U=${U} zeros=${Z} max=${M} pairs/n=${(pairs / T).toFixed(2)} work=${(tWork / 1000).toFixed(0)}s merge=${(tMerge / 1000).toFixed(0)}s total=${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
  }
  flush();
  if (fd >= 0) fs.closeSync(fd);
  for (const wk of workers) await wk.w.terminate();
  const totalPop = popcountUpTo(words * 32 - 1);
  const final = { X, U, zeros: Z, zeroPrimes: Zp, primes: PI, max: M, pairs, largestPrefixSum: maxPrefix,
    bitmapPopcount: totalPop, duplicatesInsideRounds: dupInRound, sha256: hash.digest('hex'),
    seconds: (Date.now() - t0) / 1000, workers: NW, block: B, window: W };
  fs.writeFileSync(path.join(outDir, 'rev_table.tsv'), rows.join('\n') + '\n');
  fs.writeFileSync(path.join(outDir, 'rev_checkpoints.json'), JSON.stringify({ X, checkpoints }, null, 1));
  fs.writeFileSync(path.join(outDir, 'rev_records.json'), JSON.stringify({ X, records }, null, 1));
  fs.writeFileSync(path.join(outDir, 'rev_top.json'), JSON.stringify({ X, threshold: TOPT, n_and_a: top }));
  fs.writeFileSync(path.join(outDir, 'rev_final.json'), JSON.stringify(final, null, 1));
  console.log('final', JSON.stringify(final));
  if (totalPop !== U) { console.log('ERROR: popcount != U'); process.exit(1); }
}
