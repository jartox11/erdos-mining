import { brute } from './brute.mjs';
for (let k = 1; k <= 9; k++) { let n = 1; const t = Date.now(); let last = 0;
  for (;;) { const r = brute(k, n + 1, false); if (r.count === 0) break; last = r.count; n++; }
  console.log(`k=${k} max=${n} (#sets of size max+1 = 0; #sets of size max = ${last || k*k}) t=${(Date.now()-t)/1000}s`); }
