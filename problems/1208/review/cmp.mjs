// Control written by the reviewing agent (not by the author of gg.mjs): compares the complete solution set of a
// plain brute force (brute.mjs: no symmetry, no candidate lists) with the output of ../gg.mjs.
//   node cmp.mjs 5,5 6,6 7,6 8,7 9,8 6,7 8,8
// For each k,n it checks: every gg.mjs solution is valid; gg.mjs returns exactly the valid sets whose first point
// is (0,c) with 2c <= k-1 and which avoid the 8 border segments; every symmetry class whose smallest first point
// is in row 0 is represented; every other class lies in the central square.
import { brute } from './brute.mjs';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const GG = fileURLToPath(new URL('../gg.mjs', import.meta.url));
function images(k, S) { // 8 images, each sorted, as arrays of indices
  const out = [];
  for (let g = 0; g < 8; g++) {
    out.push(S.map(p => { let r = (p / k) | 0, c = p % k; if (g & 1) r = k - 1 - r; if (g & 2) c = k - 1 - c; if (g & 4) [r, c] = [c, r]; return r * k + c; }).sort((a, b) => a - b));
  }
  return out;
}
const cases = process.argv.slice(2).map(s => s.split(',').map(Number));
let bad = 0;
for (const [k, n] of cases) {
  const all = brute(k, n, true).sols; const allset = new Set(all.map(s => s.join(',')));
  const out = join(tmpdir(), `erdos1208_out_${k}_${n}.json`);
  execFileSync('node', [GG, String(k), String(n), '8', '-1', out], { stdio: ['ignore', 'ignore', 'ignore'] });
  const J = JSON.parse(readFileSync(out, 'utf8'));
  const gg = J.sols.map(s => s.points.map(([r, c]) => r * k + c));
  const ggset = new Set(gg.map(s => s.join(',')));
  let notValid = 0, dup = gg.length - ggset.size, unsorted = 0;
  for (const s of gg) { if (!allset.has(s.join(','))) notValid++; for (let i = 1; i < s.length; i++) if (s[i] <= s[i - 1]) unsorted++; }
  // expected exact set: first point (0,c), 2c<=k-1, avoids the 8 segments
  let expN = 0, missExp = 0;
  for (const s of all) { const c = s[0]; if (c >= k || 2 * c > k - 1) continue;
    let ok = true; for (const p of s) { const r = (p / k) | 0, cc = p % k;
      if ((r === 0 || r === k - 1) && (cc < c || cc > k - 1 - c)) ok = false; if ((cc === 0 || cc === k - 1) && (r < c || r > k - 1 - c)) ok = false; }
    if (ok) { expN++; if (!ggset.has(s.join(','))) missExp++; } }
  // classes
  const seen = new Set(); let classes = 0, row0 = 0, missing = 0, inner = 0, innerBad = 0;
  for (const s of all) { const key = s.join(','); if (seen.has(key)) continue; const im = images(k, s); for (const x of im) seen.add(x.join(','));
    classes++; const mf = Math.min(...im.map(x => x[0]));
    if (mf < k) { row0++; if (!im.some(x => x[0] === mf && ggset.has(x.join(',')))) { missing++; if (missing <= 3) console.log('  MISSING class', JSON.stringify(s)); } }
    else { inner++; const r = (mf / k) | 0; if (!s.every(p => { const a = (p / k) | 0, b = p % k; return a >= r && a <= k - 1 - r && b >= r && b <= k - 1 - r; })) innerBad++; } }
  const okc = !notValid && !dup && !unsorted && !missExp && expN === gg.length && !missing && !innerBad && J.done === J.tasks && J.solutions === gg.length && J.sols.every(s => s.verified);
  if (!okc) bad++;
  console.log(`k=${k} n=${n}: brute=${all.length} classes=${classes} (row0=${row0}, inner=${inner}, innerNotCentral=${innerBad}) gg=${gg.length} expectedExact=${expN} missingFromExpected=${missExp} invalid=${notValid} dup=${dup} missingClasses=${missing} done/tasks=${J.done}/${J.tasks} ${okc ? 'OK' : 'FAIL'}`);
}
console.log(bad ? `FAILURES: ${bad}` : 'ALL OK');
