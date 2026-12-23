// Revisión independiente del #359 (A002048, números segmentados de MacMahon).
//
// Método (distinto del de sieve359.mjs, que no se ha leído al escribir esto):
//   * enumeración POR ÍNDICE DE INICIO con dos punteros: para cada inicio i se busca el menor
//     final j >= i+1 con suma >= lo y se alarga el bloque hacia la derecha mientras suma < hi;
//   * los términos se leen de una lista de diferencias (gaps, 1 byte), no del mapa de bits;
//   * cada hilo es dueño de una ventana de palabras disjunta del mapa de bits: no hay escrituras
//     concurrentes sobre la misma palabra y no se usa Atomics;
//   * etapas [T, R) con R = T + min(P, floor(T/2)), P = mayor término < T (fronteras distintas).
//   Arranque desde los términos 1, 2 (T = 3); sin tabla precalculada.
//
// Uso: node seg359_indep.mjs <K> <hilos> <carpeta_salida> [log2 bits de ventana]
//   Calcula todos los términos <= 2^K. Escribe en <carpeta_salida>:
//     tabla_2^K.txt   (k A(2^k); n a(n) para n = 10^j)   bitmap_2^K.bin (bit N = 1 si N NO es término)
//     terms_first_100000.txt   stages_2^K.txt (T, R, términos < R)
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import fs from 'node:fs';
import path from 'node:path';

// Marca en `words` todas las sumas s de bloques t[i..j] (j >= i+1, j < n) con lo <= s < hi.
// t[0] = 1, t[k] = t[k-1] + g[k].  Devuelve el número de marcas.
function sweep(words, g, n, lo, hi) {
  if (n < 2) return 0;
  const baseWord = Math.floor(lo / 32);
  const base = baseWord * 32;
  let i = 0, ti = 1;
  let j = 1, tj = 1 + g[1];
  let s = ti + tj;
  let marks = 0;
  for (;;) {
    while (s < lo) {
      if (j + 1 >= n) return marks; // t[i..n-1] < lo, y los inicios siguientes suman menos
      j++; tj += g[j]; s += tj;
    }
    if (s < hi) {
      let jj = j, tjj = tj, ss = s;
      do {
        const off = ss - base;
        words[baseWord + (off >>> 5)] |= (1 << (off & 31));
        marks++;
        jj++;
        if (jj >= n) break;
        tjj += g[jj]; ss += tjj;
      } while (ss < hi);
    } else if (j === i + 1) {
      return marks; // t[i] + t[i+1] >= hi: ningún bloque posterior cabe
    }
    s -= ti; i++; ti += g[i];
    if (j === i) {
      if (j + 1 >= n) return marks;
      j++; tj += g[j]; s += tj;
    }
  }
}

if (!isMainThread) {
  const words = new Uint32Array(workerData.bitSab);
  const g = new Uint8Array(workerData.gapSab);
  parentPort.on('message', (m) => {
    const marks = sweep(words, g, m.n, m.lo, m.hi);
    parentPort.postMessage({ id: m.id, marks });
  });
} else {
  const K = parseInt(process.argv[2], 10);
  const NT = parseInt(process.argv[3], 10);
  const outDir = process.argv[4];
  const WLOG = parseInt(process.argv[5] || '27', 10);
  const LIMIT = 2 ** K;          // se deciden todos los N <= LIMIT
  const END = LIMIT + 1;         // exclusivo
  const WBITS = 2 ** WLOG;
  const nWords = Math.floor(LIMIT / 32) + 2;
  const bitSab = new SharedArrayBuffer(nWords * 4);
  const words = new Uint32Array(bitSab);
  // términos guardados: los < CUT, con CUT = LIMIT/2 + 2^20 (un bloque con un término >= CUT suma > LIMIT)
  const CUT = Math.min(END, LIMIT / 2 + 2 ** 20);
  const gapCap = Math.max(1024, Math.ceil(CUT / 4));
  const gapSab = new SharedArrayBuffer(gapCap);
  const g = new Uint8Array(gapSab);

  const workers = [];
  for (let w = 0; w < NT; w++) workers.push(new Worker(new URL(import.meta.url), { workerData: { bitSab, gapSab } }));
  function runTasks(tasks) {
    return new Promise((resolve) => {
      let next = 0, done = 0, marks = 0;
      if (tasks.length === 0) { resolve(0); return; }
      const give = (wk) => {
        if (next < tasks.length) { const t = tasks[next]; t.id = next; next++; wk.postMessage(t); }
      };
      for (const wk of workers) {
        wk.removeAllListeners('message');
        wk.on('message', (m) => {
          marks += m.marks; done++;
          if (done === tasks.length) resolve(marks); else give(wk);
        });
      }
      for (const wk of workers) give(wk);
    });
  }

  // estado: términos 1 y 2 conocidos; 0 y 3 marcados (0 no cuenta; 3 = 1+2 se marcará en la etapa)
  words[0] |= 1;                 // N = 0 no es término
  let nStored = 2; g[1] = 1;     // t[0] = 1, t[1] = 2
  let count = 2;                 // términos < T
  let last = 2;                  // P = mayor término < T
  let T = 3;
  let maxGap = 1;
  let totalMarks = 0;
  const t0 = Date.now();
  const stageLines = [];
  while (T < END) {
    const P = last;
    const R = Math.min(END, T + Math.min(P, Math.floor(T / 2)));
    if (!(R > T && R - T <= P)) throw new Error(`frontera inválida T=${T} P=${P} R=${R}`);
    // ventanas alineadas a múltiplos de WBITS (palabras disjuntas entre ventanas)
    const tasks = [];
    for (let wb = Math.floor(T / WBITS) * WBITS; wb < R; wb += WBITS) {
      tasks.push({ n: nStored, lo: Math.max(T, wb), hi: Math.min(R, wb + WBITS) });
    }
    totalMarks += await runTasks(tasks);
    // lectura de la etapa: los bits a cero de [T, R) son los términos
    const w0 = Math.floor(T / 32), w1 = Math.floor((R - 1) / 32);
    for (let wi = w0; wi <= w1; wi++) {
      let z = ~words[wi];
      const wbase = wi * 32;
      if (wbase < T) z &= (0xFFFFFFFF << (T - wbase));
      if (wbase + 32 > R) { const keep = R - wbase; z &= (keep >= 32 ? 0xFFFFFFFF : ((2 ** keep) - 1)); }
      z >>>= 0;
      while (z !== 0) {
        const lowbit = (z & -z) >>> 0;
        const N = wbase + (31 - Math.clz32(lowbit));
        z = (z ^ lowbit) >>> 0;
        const gap = N - last;
        if (gap > maxGap) maxGap = gap;
        if (last < CUT) {       // se guarda mientras el anterior sea < CUT (cubre el margen)
          if (gap > 255) throw new Error(`gap > 255 en N=${N}`);
          if (nStored >= gapCap) throw new Error('gapCap insuficiente');
          g[nStored] = gap; nStored++;
        }
        last = N; count++;
      }
    }
    stageLines.push(`${T} ${R} ${count}`);
    if (R - T > 2 ** 24) console.log(`etapa [${T}, ${R}) terminos<R=${count} marcas=${totalMarks} maxgap=${maxGap} t=${((Date.now() - t0) / 1000).toFixed(1)}s`);
    T = R;
  }
  for (const wk of workers) await wk.terminate();

  // pasada final independiente de las etapas: recuentos A(2^k), a(10^j), primeros términos
  const lines = [];
  const first = [];
  let c = 0, nextPow = 0, nextTen = 1;
  const tens = [];
  const pows = [];
  for (let wi = 0; wi < nWords; wi++) {
    const wbase = wi * 32;
    // fronteras 2^k dentro de esta palabra se tratan bit a bit
    let z = (~words[wi]) >>> 0;
    if (wbase + 32 > END) { const keep = END - wbase; z = keep <= 0 ? 0 : (z & ((2 ** keep) - 1)) >>> 0; }
    while (z !== 0) {
      const lowbit = (z & -z) >>> 0;
      const N = wbase + (31 - Math.clz32(lowbit));
      z = (z ^ lowbit) >>> 0;
      while (nextPow <= K && 2 ** nextPow < N) { pows.push([nextPow, c]); nextPow++; }
      c++;
      if (c <= 100000) first.push(N);
      if (c === nextTen) { tens.push([c, N]); nextTen *= 10; }
    }
  }
  while (nextPow <= K) { pows.push([nextPow, c]); nextPow++; }
  if (c !== count) throw new Error(`recuento final ${c} != recuento por etapas ${count}`);
  lines.push(`# A002048 por criba independiente (seg359_indep.mjs), todos los N <= 2^${K}`);
  lines.push(`# marcas=${totalMarks} maxgap=${maxGap} terminos=${c} ultimo=${last}`);
  lines.push('# k  A(2^k)');
  for (const [k, v] of pows) lines.push(`${k} ${v}`);
  lines.push('# n  a(n)');
  for (const [n, v] of tens) lines.push(`${n} ${v}`);
  fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(path.join(outDir, `tabla_2^${K}.txt`), lines.join('\n') + '\n');
  fs.writeFileSync(path.join(outDir, `stages_2^${K}.txt`), stageLines.join('\n') + '\n');
  fs.writeFileSync(path.join(outDir, 'terms_first_100000.txt'), first.map((v, i) => `${i + 1} ${v}`).join('\n') + '\n');
  // volcado del mapa de bits por trozos
  const fd = fs.openSync(path.join(outDir, `bitmap_2^${K}.bin`), 'w');
  const bytes = new Uint8Array(bitSab);
  const CH = 1 << 26;
  for (let o = 0; o < bytes.length; o += CH) fs.writeSync(fd, bytes, o, Math.min(CH, bytes.length - o));
  fs.closeSync(fd);
  console.log(lines.join('\n'));
  console.log(`total ${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
