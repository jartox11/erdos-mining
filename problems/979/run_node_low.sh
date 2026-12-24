#!/bin/sh
# Node.js census of [0, 10^16) in decade segments (one output file per segment).
# Usage: sh run_node_low.sh [threads]
T=${1:-4}
set -e
node enum4.mjs 0 1000000000000 results/node_0_1e12.jsonl $T
node enum4.mjs 1000000000000 10000000000000 results/node_1e12_1e13.jsonl $T
node enum4.mjs 10000000000000 100000000000000 results/node_1e13_1e14.jsonl $T
node enum4.mjs 100000000000000 1000000000000000 results/node_1e14_1e15.jsonl $T
node enum4.mjs 1000000000000000 10000000000000000 results/node_1e15_1e16.jsonl $T
