#!/bin/bash
# usage: exhaust.sh GENG EMAX RMAX RDIRECT     (needs nauty's geng, g++, gcc, python3)
command -v "$1" >/dev/null || { echo "geng not found: $1"; exit 1; }
set -o pipefail
KNOWN=(1 1 1 3 5 12 30 79 227 710 2322 8071)   # OEIS A002905, 0..11 edges: detects a truncated list
G=$1; EMAX=$2; RMAX=$3; RD=$4
g++ -O2 -o types types.cpp; gcc -O2 -o direct direct.c; mkdir -p results; : > types.txt; : > results/counts.txt
for e in $(seq 1 $EMAX); do t=0; for n in $(seq 2 $((e+1))); do
  [ $((n*(n-1)/2)) -lt $e ] && continue
  $G -c -q $n $e:$e | ./types >> types.txt 2> cnt; t=$((t+$(cat cnt))); done; echo "connected graphs with $e edges: $t" | tee -a results/counts.txt
 [ $e -gt 11 ] || [ $t = ${KNOWN[$e]} ] || { echo "WRONG COUNT"; exit 1; }; done
python3 knapsack.py types.txt $EMAX $RMAX | tee results/knapsack.txt
: > results/direct.txt
for r in $(seq 2 $RD); do f=$(python3 -c "import check_714 as c;print(c.f($r))"); n=$((2*r+2))
 for m in $((f-1)) $f; do [ $m = $f ] && [ $r -gt 6 ] && continue
  echo "m=$m $($G -q $n $m:$m | ./direct $r 2>/dev/null)" | tee -a results/direct.txt || { echo "geng or direct FAILED"; exit 1; }; done; done
rm -f types direct types.txt cnt
