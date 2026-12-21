// Aritmética exacta en Z[zeta_m] y búsqueda de configuraciones pequeñas con muchos valores distintos de R.
// uso: node cyclo.js m n iters seed [maxTerms]
function cyclotomic(m) { // coeficientes de Phi_m (grado phi), monico, en orden creciente
  let polys = {};
  const polydiv = (num, den) => { num = num.slice(); const q = new Array(num.length - den.length + 1).fill(0); for (let i = num.length - den.length; i >= 0; i--) { const c = num[i + den.length - 1] / den[den.length - 1]; q[i] = c; for (let j = 0; j < den.length; j++) num[i + j] -= c * den[j]; } return q; };
  for (let d = 1; d <= m; d++) { if (m % d) continue; let p = new Array(d + 1).fill(0); p[0] = -1; p[d] = 1; for (let e = 1; e < d; e++) if (d % e === 0) p = polydiv(p, polys[e]); polys[d] = p; }
  return polys[m];
}
function makeField(m) {
  const phi = cyclotomic(m); const deg = phi.length - 1;
  const reduce = (v) => { // v: array longitud m (exponentes mod m) -> canónico longitud deg
    const a = v.slice(); for (let i = a.length - 1; i >= deg; i--) { const c = a[i]; if (c !== 0) { a[i] = 0; for (let j = 0; j < deg; j++) a[i - deg + j] -= c * phi[j]; } } return a.slice(0, deg); };
  const normKey = (v) => { // v: longitud m ; |z|^2 = z * conj(z)
    const p = new Array(m).fill(0); for (let i = 0; i < m; i++) if (v[i]) for (let j = 0; j < m; j++) if (v[j]) p[(i - j + m) % m] += v[i] * v[j]; return reduce(p).join(','); };
  const key = (v) => reduce(v).join(',');
  return { m, deg, reduce, normKey, key };
}
module.exports = { makeField };
if (require.main === module) {
  const [mS, nS, itS, seedS, mtS] = process.argv.slice(2); const m = +mS, n = +nS, iters = +itS; let seed = +seedS || 1; const maxTerms = +(mtS || 3);
  const F = makeField(m); const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }; const ri = k => Math.floor(rnd() * k);
  // pool: sumas de <= maxTerms raíces de la unidad (con signo implícito si m par)
  const pool = new Map(); const add = v => { const k = F.key(v); if (!pool.has(k)) pool.set(k, v.slice()); };
  const rec = (v, start, left) => { add(v); if (!left) return; for (let k = start; k < m; k++) { v[k]++; rec(v, k, left - 1); v[k]--; } };
  rec(new Array(m).fill(0), 0, maxTerms); if (m % 2) { const more = [...pool.values()]; for (const v of more) add(v.map(c => -c)); }
  const P = [...pool.values()]; const N = P.length;
  // tabla de claves de norma entre pares (perezosa)
  const ids = new Map(); const tbl = new Map();
  const dkey = (i, j) => { const a = i < j ? i * N + j : j * N + i; let t = tbl.get(a); if (t === undefined) { const d = P[i].map((c, k) => c - P[j][k]); const s = F.normKey(d); t = ids.get(s); if (t === undefined) { t = ids.size; ids.set(s, t); } tbl.set(a, t); } return t; };
  const score = (S) => { const vals = new Set(); const R = []; for (let i = 0; i < n; i++) { const s = new Set(); for (let j = 0; j < n; j++) if (j !== i) s.add(dkey(S[i], S[j])); vals.add(s.size); R.push(s.size); } return [vals.size, R]; };
  let best = 0, bestS = null, bestR = null; const restarts = 20, per = Math.floor(iters / restarts);
  const TARGET = +(process.argv[7] || (n - 2));
  for (let r = 0; r < restarts && best < TARGET; r++) {
    let S = []; const used = new Set(); while (S.length < n) { const x = ri(N); if (!used.has(x)) { used.add(x); S.push(x); } }
    let [cur] = score(S);
    for (let it = 0; it < per; it++) { const T = 0.6 * Math.pow(0.05, it / per); const i = ri(n); const x = ri(N); if (used.has(x)) continue; const old = S[i]; S[i] = x; const [s, R] = score(S);
      if (s >= cur || rnd() < Math.exp((s - cur) / T)) { used.delete(old); used.add(x); cur = s; if (s > best) { best = s; bestS = S.slice(); bestR = R; if (best >= TARGET) break; } } else S[i] = old; }
  }
  console.log(JSON.stringify({ m, n, pool: N, best, R: bestR, pts: bestS.map(i => F.reduce(P[i])) }));
}
