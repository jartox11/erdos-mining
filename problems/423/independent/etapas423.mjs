// Erdos #423 - revision independiente. Programa 3: criba por etapas escrita desde cero (sin leer sieve423*.mjs).
//
// Trabaja en el espacio de RANGOS: t(i) = i-esimo termino = i + c(i), con c(i) = #{j : g_j <= i} y
// g_j = h_j - j (h_0 < h_1 < ... los huecos conocidos). Para cada longitud m >= 2, S_m(i) = t(i) + ... + t(i+m-1)
// crece con i; el inicio en cada tramo se obtiene con una cota cerrada mas biseccion sobre una FORMULA CERRADA
// exacta de S_m(i) (comprobada despues: S_m(i) >= lo y S_m(i-1) < lo), y luego se avanza con
// S_m(i+1) - S_m(i) = m + c(i+m) - c(i), constante entre dos sucesos.
//
// Modo completo (recalcula todo desde 1, sin datos ajenos; etapas propias, que empiezan en T0 = 5000):
//   node etapas423.mjs completo <e: cota 2^e, se decide hasta 2^e inclusive> <salida_huecos.txt> [hilos=4]
// Modo ventanas (usa como DATO los huecos < X de un checkpoint {"T":..,"holes":[..]} y recalcula [X, X+W)):
//   node etapas423.mjs ventanas <checkpoint.json> <hilos> X1:W1 X2:W2 ...
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { readFileSync, writeFileSync, appendFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const WB = 2 ** 23;            // enteros por subventana (1 MiB de mapa de bits)

// ---------------------------------------------------------------------------------------------------------
// Nucleo: dado el conjunto de huecos < X (hs, ordenados), devuelve los huecos de [lo, hi), X <= lo < hi <= X + P.
function cribaTramo(hs, X, lo, hi) {
  const K = hs.length;
  for (let j = 0; j < K; j++) if (!(hs[j] < X) || (j > 0 && !(hs[j] > hs[j - 1]))) throw new Error('lista de huecos mal formada');
  const g = new Float64Array(K + 1);
  const HS = new BigInt64Array(K + 1);                 // HS[j] = h_0 + ... + h_{j-1}
  for (let j = 0; j < K; j++) { g[j] = hs[j] - j; HS[j + 1] = HS[j] + BigInt(hs[j]); }
  g[K] = Infinity;
  const n = X - 1 - K;                                 // numero de terminos < X
  const c = (i) => {                                   // #{j : g_j <= i}
    let a = 0, b = K;
    while (a < b) { const mid = (a + b) >>> 1; if (g[mid] <= i) a = mid + 1; else b = mid; }
    return a;
  };
  const P = n + c(n);                                  // mayor termino < X
  if (!(P < X) || !(lo >= X) || !(hi <= X + P) || !(lo < hi)) throw new Error(`tramo fuera del lema de frontera: X=${X} P=${P} lo=${lo} hi=${hi}`);
  if (hi > 2 ** 50) throw new Error('cota demasiado alta para la aritmetica en doble precision');

  // suma exacta del bloque de m terminos que empieza en el rango i (1 <= i, i+m-1 <= n)
  const Sval = (m, i) => {
    const ja = c(i), jb = c(i + m - 1);
    const b = i + ja, e = i + m - 1 + jb;              // primer y ultimo termino; huecos dentro: indices ja..jb-1
    const dentro = Number(HS[jb] - HS[ja]);
    const prod = (b + e) * (e - b + 1);                // = 2 * (suma + huecos de dentro)
    if (!(prod < 2 ** 53)) throw new Error('producto fuera de 2^53');
    return prod / 2 - dentro;
  };

  // longitudes utiles: S_m(1) < hi y m <= n
  let mMax = 1;
  {
    let s1 = 0, v = 0, hp = 0;
    for (let m = 1; m <= n; m++) {
      v++;
      while (hp < K && hs[hp] === v) { v++; hp++; }
      s1 += v;                                         // s1 = S_m(1)
      if (m >= 2) { if (s1 >= hi) break; mMax = m; }
    }
  }
  const I = new Float64Array(mMax + 1);                // rango inicial del bloque en curso
  const S = new Float64Array(mMax + 1).fill(Infinity); // su suma (Infinity = longitud agotada)
  const PA = new Int32Array(mMax + 1);                 // c(i)
  const PB = new Int32Array(mMax + 1);                 // c(i + m)
  for (let m = 2; m <= mMax; m++) {
    const iMax = n - m + 1;
    if (iMax < 1) continue;
    const base = m * (m - 1) / 2;
    const cq0 = Math.ceil((lo - base) / m);
    let upper = Math.min(Math.max(cq0, 1) + 1, iMax);
    if (Sval(m, upper) < lo) {
      if (upper !== iMax) throw new Error('cota superior falsa');
      continue;                                        // ningun bloque de longitud m llega a lo
    }
    const cu = c(upper + m - 1);
    let a = Math.max(1, cq0 - cu - 1);
    let b = upper;
    while (a < b) {
      const mid = Math.floor((a + b) / 2);
      if (Sval(m, mid) >= lo) b = mid; else a = mid + 1;
    }
    const sa = Sval(m, a);
    if (!(sa >= lo) || (a > 1 && !(Sval(m, a - 1) < lo))) throw new Error(`inicio mal calculado m=${m}`);
    I[m] = a; S[m] = sa; PA[m] = c(a); PB[m] = c(a + m);
  }

  const bm = new Uint32Array(WB / 32);
  const found = [];
  let marks = 0;
  for (let wlo = lo; wlo < hi; wlo += WB) {
    const whi = Math.min(wlo + WB, hi);
    bm.fill(0);
    for (let m = 2; m <= mMax; m++) {
      let s = S[m];
      if (!(s < whi)) continue;
      let i = I[m], pa = PA[m], pb = PB[m];
      const iMax = n - m + 1;
      while (s < whi) {
        let p = (s - wlo) | 0;
        bm[p >>> 5] |= 1 << (p & 31);
        marks++;
        if (i >= iMax) { s = Infinity; break; }
        const d = m + pb - pa;                         // t(i+m) - t(i), valido mientras i < iEnd
        let iEnd = g[pa];
        const e2 = g[pb] - m;
        if (e2 < iEnd) iEnd = e2;
        if (iMax < iEnd) iEnd = iMax;
        const steps = iEnd - i;                        // >= 1
        const cap = Math.floor((whi - 1 - s) / d) + 1; // pasos hasta salir de la subventana
        const kk = steps < cap ? steps : cap;
        const di = d | 0;
        p += di;
        for (let q = 1; q < kk; q++, p += di) bm[p >>> 5] |= 1 << (p & 31);
        marks += kk - 1;
        i += kk;
        s += kk * d;
        while (g[pa] <= i) pa++;
        while (g[pb] <= i + m) pb++;
      }
      I[m] = i; S[m] = s; PA[m] = pa; PB[m] = pb;
    }
    const nbits = whi - wlo;
    const nw = Math.ceil(nbits / 32);
    for (let w = 0; w < nw; w++) {
      let x = ~bm[w];
      if (x === 0) continue;
      for (let bit = 0; bit < 32; bit++) {
        if ((x >>> bit) & 1) { const pos = w * 32 + bit; if (pos < nbits) found.push(wlo + pos); }
      }
    }
  }
  return { found, marks, P, mMax };
}

// ---------------------------------------------------------------------------------------------------------
if (!isMainThread) {
  const { hs, X, lo, hi } = workerData;
  const r = cribaTramo(hs, X, lo, hi);
  parentPort.postMessage(r);
} else {
  const self = fileURLToPath(import.meta.url);
  const run = (hs, X, lo, hi) => new Promise((res, rej) => {
    const w = new Worker(self, { workerData: { hs, X, lo, hi } });
    w.once('message', res); w.once('error', rej);
  });
  const mode = process.argv[2];

  if (mode === 'completo') {
    const E = Number(process.argv[3]);
    const out = process.argv[4];
    const NW = Number(process.argv[5] || 4);
    const LIMIT = 2 ** E + 1;
    const logf = out + '.log';
    // base: definicion literal con mapa de candidatos hasta T0 (igual que denso423.mjs, en pequeno)
    const T0 = 5000;
    let holes = [];
    {
      const cand = new Uint8Array(T0); cand[1] = 1; cand[2] = 1;
      const terms = [];
      for (let e = 1; e < T0; e++) {
        if (!cand[e]) { holes.push(e); continue; }
        terms.push(e);
        let s = e;
        for (let k = terms.length - 2; k >= 0; k--) { s += terms[k]; if (s >= T0) break; cand[s] = 1; }
      }
    }
    let X = T0;
    const t0 = Date.now();
    while (X < LIMIT) {
      let P = X - 1, hp = holes.length - 1;
      while (hp >= 0 && holes[hp] === P) { P--; hp--; }
      const hi = Math.min(X + P, LIMIT);
      const hs = Float64Array.from(holes);
      const size = hi - X;
      const parts = size >= 2 ** 26 ? NW : 1;
      const jobs = [];
      for (let k = 0; k < parts; k++) {
        const a = X + Math.floor(size * k / parts), b = X + Math.floor(size * (k + 1) / parts);
        jobs.push(run(hs, X, a, b));
      }
      const res = await Promise.all(jobs);
      let marks = 0, nuevos = 0;
      for (const r of res) {
        if (r.P !== P) throw new Error('P distinto');
        marks += r.marks; nuevos += r.found.length;
        for (const h of r.found) holes.push(h);
      }
      const line = `etapa [${X}, ${hi}): P=${P} marcas=${marks} huecos_nuevos=${nuevos} total=${holes.length} seg_acum=${((Date.now() - t0) / 1000).toFixed(1)}`;
      console.log(line); appendFileSync(logf, line + '\n');
      X = hi;
      writeFileSync(out + '.parcial.json', JSON.stringify({ T: X, holes }));
    }
    for (let j = 1; j < holes.length; j++) if (!(holes[j] > holes[j - 1])) throw new Error('lista no creciente');
    const text = holes.join('\n') + '\n';
    console.log(`decidido 1..${X - 1}; huecos=${holes.length}; sha256(lista)=${createHash('sha256').update(text).digest('hex')}`);
    const rows = []; let p = 0;
    for (let k = 1; k <= E; k++) { while (p < holes.length && holes[p] <= 2 ** k) p++; rows.push(`${k}:${p}`); }
    console.log('H(2^k): ' + rows.join(' '));
    writeFileSync(out, text);
  } else if (mode === 'ventanas') {
    const ck = JSON.parse(readFileSync(process.argv[3], 'utf8'));
    const NW = Number(process.argv[4]);
    const all = Float64Array.from(ck.holes);
    const tasks = process.argv.slice(5).map((t) => t.split(':').map(Number));
    let next = 0, bad = 0;
    const lowerBound = (x) => { let a = 0, b = all.length; while (a < b) { const m = (a + b) >>> 1; if (all[m] < x) a = m + 1; else b = m; } return a; };
    const one = async () => {
      while (next < tasks.length) {
        const [X, W] = tasks[next++];
        if (X + W > ck.T) { console.log(`ventana [${X}, ${X + W}) fuera del checkpoint (T=${ck.T}): omitida`); continue; }
        const ja = lowerBound(X), jb = lowerBound(X + W);
        const t0 = Date.now();
        const r = await run(all.slice(0, ja), X, X, X + W);
        const esperado = Array.from(all.subarray(ja, jb));
        const igual = esperado.length === r.found.length && esperado.every((h, k) => h === r.found[k]);
        if (!igual) {
          bad++;
          const sa = new Set(esperado), sb = new Set(r.found);
          console.log(`DISCREPANCIA en [${X}, ${X + W}): solo en checkpoint: ${esperado.filter((h) => !sb.has(h)).join(',')} | solo en revision: ${r.found.filter((h) => !sa.has(h)).join(',')}`);
        }
        console.log(`ventana [${X}, ${X + W}) W=${W} huecos_checkpoint=${esperado.length} huecos_revision=${r.found.length} ${igual ? 'IGUAL' : 'DISTINTO'} marcas=${r.marks} mMax=${r.mMax} seg=${((Date.now() - t0) / 1000).toFixed(1)}`);
      }
    };
    await Promise.all(Array.from({ length: NW }, one));
    console.log(bad === 0 ? 'RESUMEN: todas las ventanas coinciden' : `RESUMEN: ${bad} ventanas con discrepancias`);
  } else {
    console.log('modo desconocido');
  }
}
