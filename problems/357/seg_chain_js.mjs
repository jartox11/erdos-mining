// Erdős #357 — engine C ("chain, JavaScript"): the search rule of seg_chain.c, written independently in
// JavaScript with plain typed arrays (no bitsets, no shared code).  Node counts must equal those of the
// C engines task by task.
//
// Rule.  Node = valid prefix s_1 < ... < s_j (all segment sums distinct), r = n - j.
//   used[v] = 1 iff v is a segment sum of the prefix;  P = prefix sums.
//   blocked(b)  iff  P_j - P_a + b is used for some a in 0..j.
//   C = values v in (s_j, N] that are not used.
//   L(u), u in C = length of the longest chain u = c_1 < c_2 < ... in C with c_i + c_{i+1} not used.
//   children:  r = 1: x in C, not blocked;
//              r >= 2: x in C, not blocked, with some v in C, v > x, (x + v) not blocked, L(v) >= r - 1.
// Usage: node seg_chain_js.mjs n N [threads] [stopAtFirst=1]
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import os from 'node:os';

function makeSearch(n, N) {
  const used = new Uint8Array((n + 3) * N + 8);
  const P = new Int32Array(n + 2), s = new Int32Array(n + 1);
  const Cs = [], Ls = [], Ch = [];
  for (let d = 0; d <= n; d++) { Cs.push(new Int32Array(N + 1)); Ls.push(new Int32Array(N + 1)); Ch.push(new Int32Array(N + 1)); }
  let nodes = 0, found = null;
  function blocked(j, b) {
    const pj = P[j] + b;
    for (let a = 0; a <= j; a++) if (used[pj - P[a]]) return true;
    return false;
  }
  function push(j, x) { P[j + 1] = P[j] + x; s[j] = x; const t = P[j + 1]; for (let a = 0; a <= j; a++) used[t - P[a]] = 1; }
  function pop(j) { const t = P[j + 1]; for (let a = 0; a <= j; a++) used[t - P[a]] = 0; }
  function children(j) {             // fills Ch[j], returns count
    const r = n - j, last = j ? s[j - 1] : 0, C = Cs[j], L = Ls[j], out = Ch[j];
    let m = 0, nc = 0;
    for (let v = last + 1; v <= N; v++) if (!used[v]) C[m++] = v;
    if (r === 1) { for (let i = 0; i < m; i++) if (!blocked(j, C[i])) out[nc++] = C[i]; return nc; }
    for (let i = m - 1; i >= 0; i--) {
      let best = 0; const u = C[i];
      for (let k = i + 1; k < m; k++) if (L[k] > best && !used[u + C[k]]) best = L[k];
      L[i] = best + 1;
    }
    for (let i = 0; i < m; i++) {
      const x = C[i];
      if (blocked(j, x)) continue;
      for (let k = i + 1; k < m; k++) if (L[k] >= r - 1 && !blocked(j, x + C[k])) { out[nc++] = x; break; }
    }
    return nc;
  }
  function dfs(j, stopFirst) {
    nodes++;
    if (j === n) { found = Array.from(s.subarray(0, n)); return; }
    const nc = children(j), out = Ch[j];
    for (let i = 0; i < nc; i++) {
      push(j, out[i]); dfs(j + 1, stopFirst); pop(j);
      if (found && stopFirst) return;
    }
  }
  return {
    frontier() {                     // depth-2 tasks and the number of nodes at depths 0 and 1
      const tasks = []; let top = 1;
      const n0 = children(0), c0 = Array.from(Ch[0].subarray(0, n0));
      for (const x1 of c0) {
        top++; push(0, x1);
        const n1 = children(1);
        for (let i = 0; i < n1; i++) tasks.push([x1, Ch[1][i]]);
        pop(0);
      }
      return { tasks, top };
    },
    runTask(x1, x2, stopFirst) {
      nodes = 0; found = null;
      push(0, x1); push(1, x2); dfs(2, stopFirst); pop(1); pop(0);
      return { nodes, found };
    },
  };
}

if (isMainThread) {
  const n = +process.argv[2], N = +process.argv[3];
  const threads = +(process.argv[4] || os.availableParallelism());
  const stopFirst = process.argv[5] === undefined ? 1 : +process.argv[5];
  if (!(n >= 3 && N >= n && N <= 126)) { console.error('usage: node seg_chain_js.mjs n N [threads] [stopAtFirst]'); process.exit(2); }
  const { tasks, top } = makeSearch(n, N).frontier();
  console.log(`seg_chain_js n=${n} N=${N} tasks=${tasks.length} top_nodes=${top} threads=${threads}`);
  let next = 0, total = top, done = 0, wit = null, stop = false, alive = 0;
  const finish = () => {
    if (wit) console.log(`RESULT found m ${n} ${N} nodes>=${total} : ${wit.join(' ')}`);
    else console.log(`RESULT none m ${n} ${N} ${total}`);
  };
  if (tasks.length === 0) finish();
  for (let t = 0; t < Math.min(threads, tasks.length); t++) {
    const w = new Worker(new URL(import.meta.url), { workerData: { n, N, stopFirst } });
    alive++;
    const give = () => { if (stop || next >= tasks.length) { w.postMessage(null); return; } w.postMessage(tasks[next++]); };
    w.on('message', (msg) => {
      console.log(`task ${msg.x1} ${msg.x2} ${msg.nodes} ${msg.found ? 'FOUND' : 'none'}`);
      total += msg.nodes; done++;
      if (msg.found && !wit) { wit = msg.found; if (stopFirst) stop = true; }
      give();
    });
    w.on('exit', () => { if (--alive === 0) finish(); });
    give();
  }
} else {
  const { n, N, stopFirst } = workerData;
  const S = makeSearch(n, N);
  parentPort.on('message', (task) => {
    if (task === null) { process.exit(0); }
    const r = S.runTask(task[0], task[1], stopFirst);
    parentPort.postMessage({ x1: task[0], x2: task[1], nodes: r.nodes, found: r.found });
  });
}
