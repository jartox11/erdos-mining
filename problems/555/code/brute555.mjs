// Independent check: exhaustive search for a monochromatic C_{2m}, using only the colour matrix.
// Rebuilds the colourings from the text of WRITEUP.md, not from check555.py. No dependencies.
import { readFileSync } from 'node:fs';

function hasCycle(M, c, L) {              // is there a cycle of length L in colour c?
  const N = M.length, adj = M.map((r, u) => [...r.keys()].filter(v => v !== u && r[v] === c));
  const used = new Uint8Array(N);
  let nodes = 0;
  const rec = (start, u, len) => {        // start = smallest vertex of the cycle
    nodes++;
    if (len === L) return M[u][start] === c;
    for (const v of adj[u]) if (v > start && !used[v]) {
      used[v] = 1;
      if (rec(start, v, len + 1)) return true;
      used[v] = 0;
    }
    return false;
  };
  for (let s = 0; s < N; s++) if (rec(s, s, 1)) return [true, nodes];
  return [false, nodes];
}
function check(name, M, k, L) {
  let nodes = 0;
  M.forEach((r, u) => r.forEach((x, v) => { if (x !== M[v][u] || (u !== v && !(x >= 0 && x < k))) throw Error('matrix ' + name); }));
  for (let c = 0; c < k; c++) { const [f, n] = hasCycle(M, c, L); nodes += n; if (f) throw Error(`${name}: colour ${c} has a C_${L}`); }
  console.log(`${name}: ${M.length} vertices, ${k} colours, no monochromatic C_${L} (${nodes} search nodes)`);
}
const build = (V, f) => V.map((a, i) => V.map((b, j) => i === j ? -1 : i < j ? f(a, b) : f(b, a)));

function thm1(k, m) {                     // vertices {i,s} (i = 1..k-1, s = 0,1) then x, y
  const V = [];
  for (let i = 1; i < k; i++) for (let s = 0; s < 2; s++) for (let t = 1; t < m; t++) V.push({ i, s });
  V.push('x', 'y');
  return build(V, (a, b) => b === 'y' ? 0 : b === 'x' ? a.i : a.i === b.i ? (a.s === b.s ? a.i : 0) : a.s === b.s ? a.i : b.i);
}
function thm2(p, w) {                     // plane over Z_p, p prime; every point w times; then x_0..x_p
  const V = [];
  for (let x = 0; x < p; x++) for (let y = 0; y < p; y++) for (let t = 0; t < w; t++) V.push({ x, y });
  for (let c = 0; c <= p; c++) V.push(c);
  return build(V, (a, b) => {
    if (typeof a === 'number') return 0;
    if (typeof b === 'number') return b;
    if (a.x === b.x) return 0;            // vertical line, or two copies of one point
    for (let s = 0; s < p; s++) if (((b.y - a.y - s * (b.x - a.x)) % p + p) % p === 0) return s + 1;
  });
}
function thm2b() {                        // k = 5, m = 4: plane over GF(4) = {0,1,2,3}, addition = XOR
  const mul = (a, b) => a && b ? (a - 1 + b - 1) % 3 + 1 : 0;
  const cls = (a, b) => a.x === b.x ? 0 : [0, 1, 2, 3].find(s => mul(s, a.x ^ b.x) === (a.y ^ b.y)) + 1;
  const P = []; for (let x = 0; x < 4; x++) for (let y = 0; y < 4; y++) P.push({ x, y });
  const ok = T => T.every((a, i) => T.every((b, j) => j <= i || T.every((c, l) => l <= j || cls(a, b) !== cls(a, c))));
  const grow = (T, i) => T.length === 6 ? T : i === 16 ? null : (ok([...T, P[i]]) && grow([...T, P[i]], i + 1)) || grow(T, i + 1);
  const S = grow([], 0);                  // six points, no three on a line: these are doubled
  return build([...P, ...S, 0, 1, 2, 3, 4], (a, b) => typeof a === 'number' || a === b ? 0 : typeof b === 'number' ? b : cls(a, b));
}
const stored = readFileSync(new URL('../results/K22_four_colours_no_C8.txt', import.meta.url), 'utf8')
  .trim().split(/\s+/).map(r => [...r].map(x => x === '-' ? -1 : +x));
if (stored.length !== 22) throw Error('stored colouring');
check('stored colouring', stored, 4, 8);
check('Theorem 2, k=3, m=5', thm2(2, 4), 3, 10);
check('Theorem 2, k=4, m=4', thm2(3, 2), 4, 8);
check('Theorem 2(b), k=5, m=4', thm2b(), 5, 8);
for (const [k, m] of [[3, 3], [3, 4], [4, 3], [4, 4], [5, 3], [5, 4], [6, 3]]) check(`Theorem 1, k=${k}, m=${m}`, thm1(k, m), k, 2 * m);
// the search does find cycles when they exist: C_7 in the stored colouring, C_8 after adding a 23rd vertex as a twin
if (!hasCycle(stored, 0, 7)[0]) throw Error('control C_7');
const twin = [...stored.map(r => [...r, r[0]]), [...stored[0], -1]]; twin[0][22] = twin[22][0] = 0;
let hit = false; for (let c = 0; c < 4; c++) hit ||= hasCycle(twin, c, 8)[0];
if (!hit) throw Error('control C_8');
console.log('controls passed\nALL CHECKS PASSED');
