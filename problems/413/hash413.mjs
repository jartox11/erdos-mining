// Erdős #413 — list-level comparison with the third-party census of omega-barriers below 10^11
// (backlands420/erdos-413-omega-barriers-1e11, checks/chk413.c), which publishes
//   h = 1469598103934665603 (the constant in their source; it is not the standard FNV offset basis);
//   for every barrier n >= 13 in increasing order:  h = (h XOR n) * 1099511628211 mod 2^64
// and the largest gap between consecutive barriers >= 13.
//
// usage: node hash413.mjs <dir with list_omega_<lo>.txt written by census413.mjs ... dump=1> [HI=1e11] [BLK=1e9]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = process.argv[2], HI = Number(process.argv[3] || 1e11), BLK = Number(process.argv[4] || 1e9);
const M = (1n << 64n) - 1n, P = 1099511628211n;
let h = 1469598103934665603n, count = 0, prev = 0, gap = 0, gapAfter = 0, last = 0;
let countW = 0, prevW = 0, gapW = 0, gapAfterW = 0;
for (let lo = 0; lo < HI; lo += BLK) {
  const a = fs.readFileSync(path.join(dir, `list_omega_${lo}.txt`), 'utf8').split('\n');
  for (const s of a) {
    if (!s) continue;
    const n = Number(s);
    if (n <= last) throw new Error('list not increasing');
    last = n; count++;
    if (n >= 13) {
      if (prev >= 13 && n - prev > gap) { gap = n - prev; gapAfter = prev; }
      h = ((h ^ BigInt(n)) * P) & M;
    }
    prev = n;
  }
  const inOmegaList = new Set(a);
  const b = fs.readFileSync(path.join(dir, `list_bigOmega_${lo}.txt`), 'utf8').split('\n');
  for (const s of b) {
    if (!s) continue;
    const n = Number(s);
    // every barrier of Omega is a barrier of omega (Lemma 3), and is a multiple of 12 once n > 8
    // (n - 1 is a prime > 3 and n - 2 is twice a prime > 3)
    if (!inOmegaList.has(s)) throw new Error(`Omega-barrier ${n} is not in the omega list`);
    if (n > 8 && n % 12 !== 0) throw new Error(`Omega-barrier ${n} is not a multiple of 12`);
    countW++;
    if (prevW >= 13 && n - prevW > gapW) { gapW = n - prevW; gapAfterW = prevW; }
    prevW = n;
  }
}
const out = {
  range: [1, HI], omega_barriers: count, omega_last: last,
  fnv64_of_omega_barriers_ge_13: h.toString(16).padStart(16, '0'),
  fnv64_published_by_backlands420: '1235966bffa39e45',
  omega_largest_gap: gap, omega_largest_gap_after: gapAfter,
  published_largest_gap: 36030, published_largest_gap_after: 98622754500,
  Omega_barriers: countW, Omega_barriers_all_in_omega_list_and_multiples_of_12: true, Omega_last: prevW, Omega_largest_gap: gapW, Omega_largest_gap_after: gapAfterW,
};
out.agree = out.fnv64_of_omega_barriers_ge_13 === out.fnv64_published_by_backlands420 && gap === 36030 && gapAfter === 98622754500;
console.log(JSON.stringify(out, null, 1));
const here = path.dirname(fileURLToPath(import.meta.url));
fs.writeFileSync(path.join(here, 'results', 'hash413.json'), JSON.stringify(out, null, 1) + '\n');
