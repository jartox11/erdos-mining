// Como cyclo2 pero el origen tiene R = a (a clases de norma) y objetivo configurable.
// uso: node cyclo4.js m n iters seed maxTerms a target
const { makeField } = require('./cyclo.js');
const [mS, nS, itS, seedS, mtS, aS, tS] = process.argv.slice(2); const m = +mS, n = +nS, iters = +itS; let seed = +seedS || 1; const maxTerms = +(mtS || 3), A = +(aS || 3), TARGET = +(tS || n - 3);
const F = makeField(m); const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }; const ri = k => Math.floor(rnd() * k);
const pool = new Map(); const add = v => { const k = F.key(v); if (!pool.has(k)) pool.set(k, v.slice()); };
const rec = (v, start, left) => { add(v); if (!left) return; for (let k = start; k < m; k++) { v[k]++; rec(v, k, left - 1); v[k]--; } };
rec(new Array(m).fill(0), 0, maxTerms); if (m % 2) { for (const v of [...pool.values()]) add(v.map(c => -c)); }
const all = [...pool.values()]; const zero = new Array(m).fill(0); const zn = F.normKey(zero);
const byNorm = new Map(); for (const v of all) { const k = F.normKey(v); if (k === zn) continue; if (!byNorm.has(k)) byNorm.set(k, []); byNorm.get(k).push(v); }
const classes = [...byNorm.values()].filter(e => e.length >= 4);
let best = 0, bestOut = null; const tries = 300; const per = Math.floor(iters / tries);
for (let tr = 0; tr < tries && best < TARGET; tr++) {
  const ch = new Set(); while (ch.size < A) ch.add(ri(classes.length)); let P = [zero]; for (const c of ch) P = P.concat(classes[c]); const N = P.length; if (N < n) continue;
  const tbl = new Map(), ids = new Map();
  const dkey = (i, j) => { const a = i < j ? i * N + j : j * N + i; let t = tbl.get(a); if (t === undefined) { const d = P[i].map((c, k) => c - P[j][k]); const s = F.normKey(d); t = ids.get(s); if (t === undefined) { t = ids.size; ids.set(s, t); } tbl.set(a, t); } return t; };
  const score = (S) => { const vals = new Set(); const R = []; for (let i = 0; i < n; i++) { const s = new Set(); for (let j = 0; j < n; j++) if (j !== i) s.add(dkey(S[i], S[j])); vals.add(s.size); R.push(s.size); } return [vals.size, R]; };
  let S = [0]; const used = new Set([0]); while (S.length < n) { const x = 1 + ri(N - 1); if (!used.has(x)) { used.add(x); S.push(x); } }
  let [cur] = score(S);
  for (let it = 0; it < per; it++) { const T = 0.5 * Math.pow(0.05, it / per); const i = 1 + ri(n - 1); const x = 1 + ri(N - 1); if (used.has(x)) continue; const old = S[i]; S[i] = x; const [s, R] = score(S);
    if (s >= cur || rnd() < Math.exp((s - cur) / T)) { used.delete(old); used.add(x); cur = s; if (s > best) { best = s; bestOut = { R, pts: S.map(i => F.reduce(P[i])) }; if (best >= TARGET) break; } } else S[i] = old; }
}
console.log(JSON.stringify({ m, n, a: A, best, target: TARGET, ...bestOut }));
