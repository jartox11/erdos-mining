// Búsqueda exhaustiva estructurada: p=0 con R=2 (dos circunferencias c1,c2 centradas en 0), q con R=3,
// X = (n-2) puntos entre las <=12 intersecciones. Pool: sumas de <= maxTerms raíces m-ésimas de la unidad.
// uso: node cyclo3.js m maxTerms nmin nmax
const { makeField } = require('./cyclo.js');
const [mS, mtS, nminS, nmaxS] = process.argv.slice(2); const m = +mS, maxTerms = +mtS, nmin = +nminS, nmax = +nmaxS;
const F = makeField(m);
const pool = new Map(); const add = v => { const k = F.key(v); if (!pool.has(k)) pool.set(k, v.slice()); };
const rec = (v, start, left) => { add(v); if (!left) return; for (let k = start; k < m; k++) { v[k]++; rec(v, k, left - 1); v[k]--; } };
rec(new Array(m).fill(0), 0, maxTerms); if (m % 2) { for (const v of [...pool.values()]) add(v.map(c => -c)); }
const zero = new Array(m).fill(0); const zk = F.key(zero);
const all = [...pool.values()].filter(v => F.key(v) !== zk); const N = all.length;
const nk = all.map(v => F.normKey(v)); const classIds = new Map(); const cls = nk.map(k => { if (!classIds.has(k)) classIds.set(k, classIds.size); return classIds.get(k); });
const members = []; cls.forEach((c, i) => { (members[c] = members[c] || []).push(i); });
const dcache = new Map(); const dids = new Map();
const dist = (i, j) => { if (i === j) return -1; const a = i < j ? i * N + j : j * N + i; let t = dcache.get(a); if (t === undefined) { const s = F.normKey(all[i].map((c, k) => c - all[j][k])); t = dids.get(s); if (t === undefined) { t = dids.size; dids.set(s, t); } dcache.set(a, t); } return t; };
const d0 = i => 'o' + cls[i];
const found = {}; let checked = 0;
const C = members.length;
function* combos(arr, k, start = 0, cur = []) { if (cur.length === k) { yield cur.slice(); return; } for (let i = start; i <= arr.length - (k - cur.length); i++) { cur.push(arr[i]); yield* combos(arr, k, i + 1, cur); cur.pop(); } }
for (let c1 = 0; c1 < C; c1++) for (let c2 = c1 + 1; c2 < C; c2++) {
  const U = members[c1].concat(members[c2]); if (U.length < nmin - 1) continue;
  for (const q of U) {
    // clases de distancia desde q: la de 0 (=|q|) más dos más
    const groups = new Map(); for (const x of U) { if (x === q) continue; const d = dist(q, x); if (!groups.has(d)) groups.set(d, []); groups.get(d).push(x); }
    // distancia de q a 0 como id de dist: comparar claves de norma: |q|^2 = nk[q]; la clase de x a distancia |q| de q:
    const dq0 = dids.get(nk[q]); const base = (dq0 !== undefined && groups.has(dq0)) ? groups.get(dq0) : [];
    const others = [...groups.entries()].filter(e => e[0] !== dq0);
    // Caso A: 0 en una de las 3 clases (obligatorio): clases = {|q|} + dos de 'others'
    for (let a = 0; a < others.length; a++) for (let b = a + 1; b < others.length; b++) {
      const cand = base.concat(others[a][1], others[b][1]); if (cand.length < nmin - 2) continue;
      for (let n = nmin; n <= Math.min(nmax, cand.length + 2); n++) {
        for (const X of combos(cand, n - 2)) { checked++;
          const pts = [-1, q, ...X]; // -1 = origen
          const vals = new Set(); const R = [];
          for (let i = 0; i < n; i++) { const s = new Set(); for (let j = 0; j < n; j++) if (j !== i) { const u = pts[i], w = pts[j]; s.add(u === -1 ? 'o' + cls[w] : w === -1 ? 'o' + cls[u] : (() => { const key = F.normKey(all[u].map((c, k) => c - all[w][k])); return classIds.has(key) ? 'o' + classIds.get(key) : key; })()); } vals.add(s.size); R.push(s.size); }
          if (vals.size >= n - 2) { if (!found[n]) { found[n] = { n, R, pts: pts.map(i => i === -1 ? F.reduce(zero) : F.reduce(all[i])) }; console.log(JSON.stringify({ m, ...found[n] })); } }
        }
      }
    }
  }
}
console.log(JSON.stringify({ m, maxTerms, pool: N, checked, foundN: Object.keys(found) }));
