// independent brute force: no symmetry, no candidate lists, coordinates only.
// usage: node brute.mjs k n [dump.json]  -> counts all n-subsets with distinct distances (row-major increasing)
import { writeFileSync } from 'node:fs';
export function brute(k, n, collect) {
  const xs = new Int32Array(n), ys = new Int32Array(n);
  const used = new Uint8Array(2 * k * k + 2); let count = 0; const sols = [];
  const newd = []; for (let i = 0; i < n; i++) newd.push(new Int32Array(n));
  function rec(m, start) {
    if (m === n) { count++; if (collect) sols.push(Array.from(xs, (x, i) => x * k + ys[i])); return; }
    for (let idx = start; idx <= k * k - (n - m); idx++) {
      const x = (idx - idx % k) / k, y = idx % k; const nd = newd[m]; let ok = true, j = 0;
      for (; j < m; j++) { const dx = x - xs[j], dy = y - ys[j], d = dx * dx + dy * dy; if (used[d]) { ok = false; break; } used[d] = 1; nd[j] = d; }
      if (ok) { xs[m] = x; ys[m] = y; rec(m + 1, idx + 1); }
      for (let q = 0; q < j; q++) used[nd[q]] = 0;
    }
  }
  rec(0, 0); return { count, sols };
}
if (process.argv[1].endsWith('brute.mjs')) {
  const k = +process.argv[2], n = +process.argv[3]; const t = Date.now();
  const r = brute(k, n, !!process.argv[4]);
  console.log(`k=${k} n=${n} count=${r.count} t=${(Date.now() - t) / 1000}s`);
  if (process.argv[4]) writeFileSync(process.argv[4], JSON.stringify(r.sols));
}
