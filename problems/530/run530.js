// node run530.js [WORKERS]   runs search530.js for K = 6, N = 17 in shards and adds up the results
'use strict';
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const W = +(process.argv[2] || 4), SHARDS = 32, out = [], t0 = Date.now();
let next = 0, running = 0, failed = false;
function launch() {
  while (running < W && next < SHARDS && !failed) {
    const i = next++; running++; let buf = '';
    const p = spawn(process.execPath, [path.join(__dirname, 'search530.js'), '6', '17', String(i), String(SHARDS)], { stdio: ['ignore', 'pipe', 'inherit'] });
    p.stdout.on('data', d => { buf += d; });
    p.on('close', code => { running--; if (code) { failed = true; console.log('shard', i, 'FAILED'); process.exitCode = 1; return; } out.push(JSON.parse(buf)); launch(); if (!running && next === SHARDS) finish(); });
  }
}
function finish() {
  out.sort((a, b) => a.shard - b.shard);
  const sum = f => out.reduce((a, o) => a + f(o), 0), sizes = {};
  for (const o of out) for (const k in o.sizes) sizes[k] = (sizes[k] || 0) + o.sizes[k];
  const survivors = out.flatMap(o => o.survivors), distinct = [...new Set(survivors)];
  const ok = out.length === SHARDS && distinct.length === 1 && distinct[0] === [...Array(17).keys()].join(' ');
  console.log(JSON.stringify({ K: 6, N: 17, shards: SHARDS, tasks: out[0].tasks, nodes: sum(o => o.nodes), closed: sum(o => o.closed), sizes, survivors,
    maxAbs: Math.max(...out.map(o => o.maxAbs)), maxRays: Math.max(...out.map(o => o.maxRays)), cpuSeconds: Math.round(sum(o => o.seconds)) }));
  console.log(ok ? 'PASS: the only 17-element sets with no 6-element Sidon subset are arithmetic progressions' : 'FAIL');
  if (!ok) process.exitCode = 1;
}
launch();
