// Independent check of the 14-point configurations (shares no code with the search programs).
// Usage: node verify_witness.mjs   (run from the review/ folder)
// Reads ../results/witness_k18_n14.txt and every "SOL" line of
// ../results/gpu-machine/gpu_k18_n14_c0.txt and checks, with integer arithmetic only, that each
// is a set of 14 distinct points of {0..17}^2 whose 91 squared distances are pairwise distinct.
import { readFileSync } from 'node:fs';
const K = 18, N = 14;
function ok(pts) {
  if (pts.length !== N) return false;
  for (const [r, c] of pts)
    if (!Number.isInteger(r) || !Number.isInteger(c) || r < 0 || r >= K || c < 0 || c >= K) return false;
  if (new Set(pts.map(([r, c]) => r * K + c)).size !== N) return false;
  const d = [];
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++)
    d.push((pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2);
  d.sort((a, b) => a - b);
  for (let i = 1; i < d.length; i++) if (d[i] === d[i - 1]) return false;
  return d.length === N * (N - 1) / 2;
}
let bad = 0;
const w = readFileSync(new URL('../results/witness_k18_n14.txt', import.meta.url), 'utf8')
  .split(/\r?\n/).filter(l => l.trim() && !l.startsWith('#')).map(l => l.trim().split(/\s+/).map(Number));
console.log('witness file:', ok(w) ? 'OK' : 'FAIL', JSON.stringify(w)); if (!ok(w)) bad++;
const lines = readFileSync(new URL('../results/gpu-machine/gpu_k18_n14_c0.txt', import.meta.url), 'utf8')
  .split(/\r?\n/).filter(l => l.startsWith('SOL'));
const seen = new Set(); let good = 0;
for (const l of lines) {
  const pts = [...l.matchAll(/\((\d+),(\d+)\)/g)].map(m => [Number(m[1]), Number(m[2])]);
  if (ok(pts)) good++; else { bad++; console.log('FAIL', l); }
  seen.add(pts.map(p => p.join(',')).sort().join(' '));
}
console.log(`SOL lines: ${lines.length}, valid: ${good}, distinct as sets: ${seen.size}`);
console.log('witness is one of the SOL lines:', seen.has(w.map(p => p.join(',')).sort().join(' ')));
console.log(bad ? 'FAILED' : 'ALL OK'); process.exit(bad ? 1 : 0);
