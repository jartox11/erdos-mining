// Second checker, different language and method (plain adjacency matrices; no bitsets, no shared code).
// node code/check2.mjs   -- for every witness: naive edge-by-edge embedding search in both colours;
// the two circulants are rebuilt from their connection sets and compared with the graph6 strings;
// K2 v C5 is also tested through common neighbourhoods of edges, K5 through cliques.
import { readFileSync } from 'node:fs';
const res = new URL('../results/', import.meta.url);
function dec(s) { const n = s.charCodeAt(0) - 63, a = Array.from({ length: n }, () => Array(n).fill(false)); let k = 0;
  for (let j = 1; j < n; j++) for (let i = 0; i < j; i++, k++) { const c = s.charCodeAt(1 + Math.floor(k / 6)) - 63; if ((c >> (5 - k % 6)) & 1) a[i][j] = a[j][i] = true; } return a; }
const circ = (n, D) => Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => D.includes(Math.min((i - j + n) % n, (j - i + n) % n))));
const flip = a => a.map((r, i) => r.map((x, j) => i !== j && !x));
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
// walk the pattern by breadth-first search from its last vertex, following adjacency lists of the host
function embeds(H, G) { const p = H.length, n = G.length, seen = [p - 1]; for (let q = 0; q < seen.length; q++) for (let w = 0; w < p; w++) if (H[seen[q]][w] && !seen.includes(w)) seen.push(w);
  if (seen.length !== p) throw Error('pattern not connected');
  const adj = G.map(r => r.flatMap((x, j) => x ? [j] : [])), f = Array(p).fill(-1), used = Array(n).fill(false); let nodes = 0;
  const go = i => { nodes++; if (i === p) return true; const v = seen[i], nb = seen.slice(0, i).filter(w => H[v][w]);
    for (const x of i ? adj[f[nb[0]]] : G.keys()) { if (used[x] || !nb.every(w => G[x][f[w]])) continue; used[x] = true; f[v] = x; if (go(i + 1)) return true; used[x] = false; } return false; };
  return go(0); }
function edgeC5(G) { const n = G.length; for (let u = 0; u < n; u++) for (let v = u + 1; v < n; v++) if (G[u][v]) { const C = [...G.keys()].filter(x => G[u][x] && G[v][x]);
    for (const a of C) for (const b of C) if (G[a][b]) for (const c of C) if (c !== a && G[b][c]) for (const d of C) if (d !== a && d !== b && G[c][d]) for (const e of C) if (e !== b && e !== c && G[d][e] && G[e][a]) return true; } return false; }
const P37 = circ(37, [1, 3, 4, 7, 9, 10, 11, 12, 16]), C33 = circ(33, [1, 3, 8, 10, 11, 12, 14]);
const best = {}; let ok = true; const say = (t, x) => { console.log(x ? 'ok  ' : 'FAIL', t); ok &&= x; };
say('K2 v C5 absent from P37 (common neighbourhoods)', !edgeC5(P37) && !edgeC5(flip(P37)));
say('control: K2 v C5 found in K7 and in the complement of 5 disjoint K8', edgeC5(circ(7, [1, 2, 3])) && edgeC5(flip(circ(40, [5, 10, 15, 20]))));
for (const line of readFileSync(new URL('witnesses.txt', res), 'utf8').trim().split('\n')) { const [p, g] = line.trim().split(' '), G = dec(g), H = dec(p);
  if (G.length === 37) say('graph6 = Paley 37', same(G, P37)); if (G.length === 33) say('graph6 = circulant 33', same(G, C33));
  say(`${p} absent from both colours on ${G.length} vertices`, !embeds(H, G) && !embeds(H, flip(G)));
  best[p] = Math.max(best[p] ?? 0, G.length);
  const K = circ(H.length, H.map((_, i) => i).slice(1)); say(`  control: ${p} found in K_${H.length}`, embeds(H, K)); }
// Chvatal-Harary colouring on 28 vertices for K1 v Moser: 4 red K7, blue between
const M = dec('GQjRv{'), four7 = circ(28, [4, 8, 12]); say('K1 v Moser absent from 4 x K7 and its complement', !embeds(M, four7) && !embeds(M, flip(four7)));
// the witness file must cover exactly what the write-up claims
const nine = readFileSync(new URL('critical9.g6', res), 'utf8').trim().split('\n').map(s => s.trim());
say('coverage: K5 and K2vC5 on 37, K1vF12 on 34, 13 of the 21 graphs of order 9 on >= 33', best['D~{'] === 37 && best['FUZ~w'] === 37 && best['GEnbv{'] === 34 && nine.length === 21 && nine.filter(s => best[s] >= 33).length === 13);
console.log(ok ? 'ALL OK' : 'SOMETHING FAILED'); process.exit(ok ? 0 : 1);
